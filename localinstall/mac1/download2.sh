#!/bin/sh
# Download and unpack one CDSL dictionary web display bundle over HTTPS (with chmod 0755).
set -eu

if [ -z "${1:-}" ]; then
  echo "Usage: sh download2.sh <dictcode>" >&2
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

if [ -d "$dictlo" ]; then
  echo "$dictlo directory exists"
else
  echo "creating directory $dictlo"
  mkdir -p "$dictlo"
fi

# the download url has a 'year' parameter: e.g. MWScan/2020
# the 'year' for most of these is 2020 (as of June 2, 2023), except lrv (2022).
year=2020
if [ "$dictlo" = "lrv" ]; then
  year=2022
fi
echo "Using year = $year"

cd "$dictlo" || exit 1

zipfile="${dictlo}web1.zip"
if [ -f "$zipfile" ]; then
  echo "removing previous zipfile ($zipfile)"
  rm "$zipfile"
fi

url="https://www.sanskrit-lexicon.uni-koeln.de/scans/${dictup}Scan/${year}/downloads/${zipfile}"
echo "downloading $url ..."
curl -fSL "$url" -o "$zipfile"
unzip -tq "$zipfile" >/dev/null
echo "unzipping $zipfile"
unzip -qq -o "$zipfile"   #-q = quiet, -o overwrite without prompting
echo "$dictlo should be installed now"
pwd
cd .. || exit 1
echo "changing permissions to 0755 for $dictlo directory"
chmod -R 0755 "$dictlo"
echo "DONE with download2.sh $dictlo"
