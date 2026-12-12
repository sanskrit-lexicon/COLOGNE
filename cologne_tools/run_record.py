"""Machine-readable run summaries for the batch tools.

Long dictionary runs are currently audited by eyeballing ``print`` output. A
run record turns that stdout into one structured JSON line that a caller (a
shell wrapper, a nightly watcher, a corpus-maintenance session) can diff
between runs: counts, durations, exit status, and the error text when the run
failed.

The contract is deliberately tiny:

- ``RunRecord.from_argv(...)`` builds it from the CLI facts every batch tool
  already has (script, positional arguments, plus keyword stats).
- ``record.finish(ok, **stats)`` stamps duration + status and returns the dict.
- ``emit(record)`` writes the canonical single-line JSON to ``sys.stdout``
  (after a leading blank marker ``@@RUN_RECORD@@`` so humans can grep it) and
  returns the line, so tests and callers can capture it without touching
  stdout.

Stdout prose is unchanged; the record rides at the end of a run.
"""

import json
import sys
import time

MARKER = "@@RUN_RECORD@@"


def from_argv(script, args, **stats):
    """Build a run record from the script name, its argument tuple and stats.

    Call this at the START of a run: ``start`` (and the private epoch stamp
    consumed by :func:`finish`) is the moment the record is created, so
    ``duration_sec`` covers the whole run, not just its tail.
    """
    return {
        "script": script,
        "args": [str(a) for a in args],
        "start": time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()),
        "_t0": time.time(),
        **{k: v for k, v in stats.items()},
    }


def finish(record, status, **stats):
    """Stamp duration and status on ``record``; extra stats land verbatim."""
    record = dict(record)
    # Prefer the sub-second epoch stamp from from_argv; fall back to parsing
    # the second-resolution ``start`` for records built by hand.
    t0 = record.pop("_t0", None)
    if t0 is None:
        t0 = _parse_start(record)
    record["status"] = status
    record["duration_sec"] = round(time.time() - t0, 3)
    record.update(stats)
    return record


def _parse_start(record):
    """Return the epoch seconds for ``record['start']`` (UTC, ISO-ish)."""
    import calendar

    return calendar.timegm(time.strptime(record["start"], "%Y-%m-%dT%H:%M:%S"))


def emit(record, stream=None):
    """Write the canonical one-line JSON run record after the grep marker."""
    line = json.dumps(record, ensure_ascii=False, sort_keys=True)
    stream = stream if stream is not None else sys.stdout
    print(MARKER, line, file=stream)
    return line
