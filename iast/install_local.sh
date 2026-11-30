#!/bin/sh
# Copy canonical IAST/SLP1 transcoder XMLs into local PHP consumer repos.
# Override COLOGNE_ROOT for non-XAMPP layouts (defaults to /c/xampp/htdocs/cologne).
set -eu

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
COLOGNE_ROOT="${COLOGNE_ROOT:-/c/xampp/htdocs/cologne}"

APIDEV_DIR="${COLOGNE_ROOT}/csl-apidev/utilities/transcoder"
WEB_DIR="${COLOGNE_ROOT}/csl-websanlexicon/v02/makotemplates/web/utilities/transcoder"

for target in "$APIDEV_DIR" "$WEB_DIR"; do
  if [ ! -d "$target" ]; then
    echo "ERROR: target directory does not exist: $target" >&2
    echo "Set COLOGNE_ROOT to the directory containing csl-apidev and csl-websanlexicon." >&2
    exit 1
  fi
done

echo "installing in csl-apidev ($APIDEV_DIR)"
cp "${SCRIPT_DIR}/slp1_roman.xml" "${APIDEV_DIR}/slp1_roman.xml"
cp "${SCRIPT_DIR}/roman_slp1.xml" "${APIDEV_DIR}/roman_slp1.xml"

echo "installing in csl-websanlexicon ($WEB_DIR)"
cp "${SCRIPT_DIR}/slp1_roman.xml" "${WEB_DIR}/slp1_roman.xml"
cp "${SCRIPT_DIR}/roman_slp1.xml" "${WEB_DIR}/roman_slp1.xml"
