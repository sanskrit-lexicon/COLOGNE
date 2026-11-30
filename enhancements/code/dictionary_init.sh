#!/bin/sh
# Initialize a per-dictionary working environment from CDSL S3 blobs.
set -eu

if [ -z "${1:-}" ]; then
  echo "script requires a dictionary code as parameter" >&2
  echo "Usage: sh dictionary_init.sh <dictcode>" >&2
  echo "<dictcode> must be one of the dictionary codes" >&2
  echo "see https://www.sanskrit-lexicon.uni-koeln.de/" >&2
  exit 1
fi

DICT=$(printf '%s' "$1" | tr '[:upper:]' '[:lower:]')
case "$DICT" in
  *[!a-z0-9_]* | "")
    echo "ERROR: invalid dictionary code '$1' (expected lowercase alphanumeric)" >&2
    exit 1
    ;;
esac

for cmd in curl unzip; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "ERROR: required command '$cmd' not found in PATH" >&2
    exit 1
  fi
done

if [ -d "$DICT" ]; then
  # We require that a pre-existing directory '$DICT' be absent; back it up by date.
  echo "directory $DICT exists"
  DATE=$(date +%Y%m%d)
  SAVEDIR="${DICT}-${DATE}"
  if [ -d "$SAVEDIR" ]; then
    echo "ERROR: $SAVEDIR already exists. Please rename $DICT and rerun" >&2
    exit 1
  fi
  echo "moving directory $DICT to $SAVEDIR"
  if ! mv "$DICT" "$SAVEDIR"; then
    echo "ERROR moving directory $DICT to $SAVEDIR" >&2
    echo "Try renaming the directory $DICT, then rerun" >&2
    exit 1
  fi
else
  echo "directory $DICT DOES NOT exist"
  echo "proceeding to initialize $DICT from the cloud"
fi

mkdir -p "$DICT"
cd "$DICT" || exit 1

BASE_URL="${CDSL_BLOB_BASE_URL:-https://s3.amazonaws.com/sanskrit-lexicon/blobs}"

fetch_and_unpack() {
  zipfile=$1
  url="${BASE_URL}/${zipfile}"
  echo "downloading ${zipfile} from ${url} ..."
  curl -fSL "$url" -o "$zipfile"
  unzip -tq "$zipfile" >/dev/null
  unzip -q -o "$zipfile"
}

fetch_and_unpack "${DICT}web1.zip"
fetch_and_unpack "${DICT}_pywork.zip"
fetch_and_unpack "${DICT}_orig.zip"
