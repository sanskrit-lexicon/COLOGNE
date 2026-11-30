#!/bin/sh
# Regenerate one dictionary's XML tag census report.
# Override CSL_ORIG (default: ../../../cologne/csl-orig relative to xmltag/) or OUT_DIR.
set -eu

if [ -z "${1:-}" ]; then
  echo "Usage: sh redo_one.sh <dictcode>" >&2
  exit 1
fi

dictlo=$(printf '%s' "$1" | tr '[:upper:]' '[:lower:]')
case "$dictlo" in
  *[!a-z0-9_]* | "")
    echo "ERROR: invalid dictionary code '$1'" >&2
    exit 1
    ;;
esac

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
CSL_ORIG="${CSL_ORIG:-${SCRIPT_DIR}/../../../cologne/csl-orig}"
OUT_DIR="${OUT_DIR:-${SCRIPT_DIR}}"

if [ -n "${PYTHON:-}" ]; then
  PY_BIN="$PYTHON"
elif command -v python3 >/dev/null 2>&1; then
  PY_BIN="python3"
elif command -v python >/dev/null 2>&1; then
  PY_BIN="python"
else
  echo "ERROR: python3/python not found in PATH" >&2
  exit 1
fi

filein="${CSL_ORIG}/v02/${dictlo}/${dictlo}.txt"
if [ ! -f "$filein" ]; then
  echo "ERROR: input file not found: $filein (override root with CSL_ORIG=...)" >&2
  exit 1
fi

mkdir -p "$OUT_DIR"
fileout="${OUT_DIR}/xmltag_${dictlo}.txt"
echo "dictionary=$dictlo"
echo "$PY_BIN ${SCRIPT_DIR}/xmltag.py $filein $fileout"
"$PY_BIN" "${SCRIPT_DIR}/xmltag.py" "$filein" "$fileout"
