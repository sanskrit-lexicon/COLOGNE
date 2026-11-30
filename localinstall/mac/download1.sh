#!/bin/sh
# Legacy Mac display installer (superseded by download2.sh for lrv/re-runs).
set -eu

if [ -z "${1:-}" ]; then
  echo "Usage: sh download1.sh <dictcode>" >&2
  exit 1
fi

dictlo=$(printf '%s' "$1" | tr '[:upper:]' '[:lower:]')
case "$dictlo" in
  *[!a-z0-9_]* | "")
    echo "ERROR: invalid dictionary code '$1'" >&2
    exit 1
    ;;
esac
dictup=$(printf '%s' "$dictlo" | tr '[:lower:]' '[:upper:]')

for cmd in curl unzip; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "ERROR: required command '$cmd' not found in PATH" >&2
    exit 1
  fi
done

echo "creating directory $dictlo"
mkdir -p "$dictlo"
cd "$dictlo" || exit 1
year=2020   # for lrv, use download2.sh (year=2022)
zipfile="${dictlo}web1.zip"
url="https://www.sanskrit-lexicon.uni-koeln.de/scans/${dictup}Scan/${year}/downloads/${zipfile}"
echo "downloading $url ..."
curl -fSL "$url" -o "$zipfile"
unzip -tq "$zipfile" >/dev/null
echo "unzipping $zipfile"
unzip -q "$zipfile"   #-q = quiet
echo "$dictlo should be installed now"
pwd
ls
echo "DONE with download1.sh $dictlo"
