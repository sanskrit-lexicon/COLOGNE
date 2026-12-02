#!/bin/sh
set -eu

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
DICTS_DIR="${1:-${DICTS_DIR:-../../Cologne_localcopy}}"
cd "$SCRIPT_DIR"

for Val in acc ae ap ap90 ben bhs bop bor bur cae ccs gra gst ieg inm krm \
  mci md mw mw72 mwe pd pe pgn pui pw pwg sch shs skd snp stc vcp vei wil yat
do
  echo "Started ${Val} handling."
  python3 "${SCRIPT_DIR}/make_babylon.py" "$DICTS_DIR" "$Val"
done
