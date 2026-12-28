"""Fail when the same changelog entry appears in more than one place.

A changelog entry describes one change, so its bullet belongs to exactly one
`## [x.y.z]` section. Nothing verified that, and it stopped being true twice in
Systema-Sanscriticum alone:

  * `a85acd81` (PR #684) inserted one bullet **52 times** in a single commit --
    once per `### Added` heading in the file, because the edit was anchored on a
    heading that repeats once per release. Repaired by PR #827.
  * `27ad957a` (PR #506) wrote the same bullet into two sections at once; it sat
    unnoticed for three weeks until this check was switched on.

Both were invisible to review: the duplicate lines are byte-identical to a
legitimate one, so no single section reads as wrong, and only a diff of the
*repair* makes them visible.

  python scripts/changelog_duplicate_bullets.py           # check (exit 1 if dupes)
  python scripts/changelog_duplicate_bullets.py --json    # machine-readable
  python scripts/changelog_duplicate_bullets.py --staged  # staged blob, not working tree
  python scripts/changelog_duplicate_bullets.py --ref <sha>  # pushed blob at <sha>:CHANGELOG.md

--staged and --ref read the changelog via `git show`, so a pre-push hook can
check the content actually being pushed (a rebase or a different worktree can
leave the working-tree file out of sync with what a given sha carries) the
same way changelog_released_headings.py's `--staged` mode does; the working-
tree read stays the default so pre-commit / ad-hoc runs are unaffected.
`--staged` reads the index copy (`:CHANGELOG.md`), which equals the HEAD copy
when nothing is staged — so its "no index copy" skip fires only for an
untracked/new changelog, never for a tracked clean one.

THE UNIT OF COMPARISON IS THE ENTRY, NOT THE BULLET LINE

An entry is a top-level bullet plus its indented continuation, and the whole
block is the key. Comparing first lines alone is wrong here: several repos open
an entry with a header naming the file touched --
`- **[`build_klammerdiagramm.py`](url)** --` -- and put the substance below, so
the same script changed across five releases yields five identical first lines
and five different entries. Measured 29-07-2026, first-line comparison called
every claude-config finding (4) and the VisualDCS one (1) a duplicate; all five
were false. It costs nothing on the real cases: the Systema fan-out and the H881
duplicate were single-line entries, still caught.

WHAT IS **NOT** A DUPLICATE (measured across 79 repos, not guessed)

Running an early version org-wide flagged 13 repos, and most were false
positives. Three shapes legitimately repeat and are excluded:

  1. Placeholder bullets -- `- None`, `- (none in this release)`, `- n/a`.
     Repos that stamp one into every empty subsection carry several per release
     by design (csl-devanagari, prefaces_ieg).
  2. Nested-list labels -- a bullet whose next non-blank line is an indented
     *bullet* is a heading for a sub-list, not an entry; its text repeats across
     entries by design (RussianRamayana's `- **Созданы JSON-данные**:`).
     "Indented" alone is NOT the test: this org's changelogs routinely wrap one
     entry's prose across indented continuation lines, and the looser rule
     silenced two repos that really were duplicating entries.
  3. Anything listed in an optional `.changelog-dupe-allow` file at the repo
     root (one substring per line, `#` comments ignored) -- for genuinely
     repeating lines such as a per-release verification line stating the same
     test count in consecutive patch releases (ORS-FAQ).

There is deliberately no `--fix`. Which copy survives is decided by tag
ancestry, not position: `git log -S"<text>" -- <changelog>` finds the commit
that introduced the bullet, and `git tag --contains <sha> --sort=creatordate`
names the release that shipped it. A script that guessed would quietly delete
the real entry and keep the stray, so the report prints that recipe instead.

Scope: top-level bullets (`- ` at column 0) inside `##` sections. A level-2
heading may omit the space after the hashes (`##[1.0.0]`), so the section
regex accepts `##` followed by anything except a third `#`; `###` subheadings
are still not sections. Indented continuation lines are part of their parent
entry.
"""

import json
import os
import re
import subprocess
import sys
from collections import defaultdict

sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

SECTION_RE = re.compile(r'^##(?!#)')
BULLET_RE = re.compile(r'^- \S')
NESTED_BULLET_RE = re.compile(r'^[ \t]+[-*+] \S')
ALLOW_FILE = '.changelog-dupe-allow'

CHANGELOG_NAMES = ('CHANGELOG.md', 'changelog.md', 'Changelog.md')

# A bullet whose text reduces to one of these is a "nothing here" placeholder.
PLACEHOLDERS = {
    '', 'none', 'nothing', 'nothing yet', 'n/a', 'na', 'tbd', '-', '--', '—',
    'no changes', 'nothing in this release', 'none in this release',
    'nothing to report', 'initial release',
}


def _normalise(bullet):
    """Reduce a bullet to comparable prose: strip markup, punctuation, case."""
    t = bullet[2:]                                  # drop the leading "- "
    t = re.sub(r'[`*_]', '', t)                     # code/bold/italic marks
    t = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', t)  # links -> their text
    t = t.strip().strip('.:;').strip()
    t = re.sub(r'^\((.*)\)$', r'\1', t).strip()     # "(none in this release)"
    return t.lower()


def git_show(repo_root, spec):
    """Content of `spec` (e.g. `HEAD:CHANGELOG.md`), or None if unavailable."""
    try:
        res = subprocess.run(['git', 'show', spec], cwd=repo_root,  # noqa: S603, S607 (fixed argv, no shell)
                             check=False, capture_output=True, text=True,
                             encoding='utf-8', errors='replace', timeout=30)
    except Exception:  # noqa: BLE001 — git missing/broken = fail open (caller reports the skip)
        return None
    return res.stdout if res.returncode == 0 else None


def repo_root_of(start):
    try:
        res = subprocess.run(['git', 'rev-parse', '--show-toplevel'], cwd=start,  # noqa: S607 (fixed argv, no shell)
                             check=False, capture_output=True, text=True,
                             encoding='utf-8', errors='replace', timeout=30)
    except Exception:  # noqa: BLE001 — git missing/broken = fail open (caller falls back to its own dir)
        return None
    return res.stdout.strip() if res.returncode == 0 else None


def load_allowlist(repo_root):
    path = os.path.join(repo_root, ALLOW_FILE)
    if not os.path.isfile(path):
        return []
    out = []
    with open(path, encoding='utf-8') as fh:
        for line in fh:
            line = line.strip()
            if line and not line.startswith('#'):
                out.append(line)
    return out


def find_duplicates(text, allowlist=()):
    """-> ([(bullet, [(section, lineno), ...]), ...], skipped_counter)

    A bullet counts only if it is a real entry: not a placeholder, not the label
    of a nested list, not allow-listed.
    """
    lines = text.split('\n')
    section = None
    seen = defaultdict(list)
    skipped = defaultdict(int)

    for i, line in enumerate(lines):
        if SECTION_RE.match(line):
            section = line.strip()
            continue
        if not (section and BULLET_RE.match(line)):
            continue

        norm = _normalise(line)
        if norm in PLACEHOLDERS:
            skipped['placeholder'] += 1
            continue

        # Label of a nested list: the next non-blank line is an indented
        # *bullet*. It must NOT be enough for that line to merely be indented --
        # this org's changelogs routinely wrap one entry's prose across indented
        # continuation lines, and treating those as labels silenced two repos
        # that really were duplicating entries (claude-config 4 -> 0,
        # VisualDCS 1 -> 0). Sub-list vs. wrapped prose is the discriminator.
        nxt = next((lines[j] for j in range(i + 1, len(lines)) if lines[j].strip()), '')
        if nxt[:1] in (' ', '\t') and NESTED_BULLET_RE.match(nxt):
            skipped['nested-label'] += 1
            continue

        if any(a in line for a in allowlist):
            skipped['allowlisted'] += 1
            continue

        # Key on the WHOLE ENTRY -- the bullet line plus its indented
        # continuation -- not on the bullet line alone. Several repos here open
        # an entry with a header naming the file touched
        # (`- **[`build_klammerdiagramm.py`](url)** —`) and put the substance in
        # the lines below, so the same script changed in five releases yields
        # five identical FIRST LINES and five different entries. Comparing
        # first lines called all of those duplicates: measured 29-07-2026, that
        # was every finding in claude-config (4) and VisualDCS (1) -- false, all
        # of them. The unit that must be unique is the entry, so that is the key.
        entry = [line.rstrip()]
        for j in range(i + 1, len(lines)):
            nxt_line = lines[j]
            if not nxt_line.strip() or nxt_line.startswith(('- ', '#')):
                break
            entry.append(nxt_line.rstrip())
        seen['\n'.join(entry)].append((section, i + 1))

    dupes = sorted(((b, h) for b, h in seen.items() if len(h) > 1),
                   key=lambda item: -len(item[1]))
    return dupes, dict(skipped)


def main():
    argv = sys.argv[1:]
    as_json = '--json' in argv
    staged = '--staged' in argv
    ref = None
    if '--ref' in argv:
        i = argv.index('--ref')
        if i + 1 >= len(argv):
            print('--ref needs a revision', file=sys.stderr)
            return 2
        ref = argv[i + 1]

    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    repo = repo_root_of(here) or here
    name = next((n for n in CHANGELOG_NAMES
                 if os.path.isfile(os.path.join(repo, n))), None)
    if name is None:
        print(f'no changelog found in {repo} — nothing to check')
        return 0

    if staged:
        text = git_show(repo, f':{name}')
        if text is None:
            print(f'{name}: no index copy (untracked?) — nothing to check')
            return 0
    elif ref is not None:
        text = git_show(repo, f'{ref}:{name}')
        if text is None:
            # Shallow clone or the changelog is new at this revision — nothing
            # to compare is not the same as a real duplicate.
            print(f'{name}: no copy at {ref} — nothing to check')
            return 0
    else:
        with open(os.path.join(repo, name), encoding='utf-8') as fh:
            text = fh.read()

    allowlist = load_allowlist(repo)
    dupes, skipped = find_duplicates(text, allowlist)

    if as_json:
        print(json.dumps(
            {'file': name, 'skipped': skipped,
             'duplicates': [{'entry': b, 'bullet': b.split('\n')[0], 'count': len(h),
                             'sections': sorted({s for s, _ in h}),
                             'lines': [n for _, n in h]}
                            for b, h in dupes]},
            ensure_ascii=False, indent=2))
        return 1 if dupes else 0

    note = ''
    if skipped:
        pairs = ', '.join(f'{v} {k}' for k, v in sorted(skipped.items()))
        note = f'  (not compared: {pairs})'

    if not dupes:
        print(f'{name}: no duplicated entries{note}')
        return 0

    copies = sum(len(h) for _, h in dupes)
    print(f'{name}: {len(dupes)} entr(y/ies) duplicated, {copies} copies total{note}\n')
    for entry, hits in dupes:
        sections = sorted({s for s, _ in hits})
        head = entry.split('\n')[0]
        extra = entry.count('\n')
        print(f'{len(hits)}x across {len(sections)} section(s):')
        tail = '…' if len(head) > 120 else ''
        print(f'  {head[:120]}{tail}')
        if extra:
            print(f'  (+{extra} continuation line(s), identical in every copy)')
        for section, lineno in hits:
            print(f'    line {lineno:<6} {section}')
        print()

    print('Each entry belongs to exactly ONE section. To find which, take the')
    print('commit that introduced it and the earliest tag containing it:')
    print(f'  git log -S"<distinctive words>" --oneline -- {name}')
    print('  git tag --contains <sha> --sort=creatordate | head -1')
    print('Keep the copy in that version\'s section; delete the others.')
    print(f'If a line legitimately repeats, add a substring of it to {ALLOW_FILE}.')
    return 1


if __name__ == '__main__':
    sys.exit(main())
