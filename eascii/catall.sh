#!/bin/sh
set -eu

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
OUT_DIR="${OUT_DIR:-${SCRIPT_DIR}/eadata}"

for dictlo in acc ae ap90 ben bhs bop bor bur cae \
  ccs gra gst ieg inm krm mci md mw mw72 \
  mwe pe pgn pui pw pwg sch shs skd \
  snp stc vcp vei wil yat lan armh
do
  fileout="${OUT_DIR}/ea_${dictlo}.txt"
  if [ ! -f "$fileout" ]; then
    echo "ERROR: missing report file: $fileout" >&2
    exit 1
  fi
  echo "; ----------------------------------------"
  echo "; tags for ${dictlo}"
  echo "; ----------------------------------------"
  cat "$fileout"
done
