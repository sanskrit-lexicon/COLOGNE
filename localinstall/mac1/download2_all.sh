#!/bin/sh
set -eu

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)

for dictlo in \
  acc ae ap90 ben bhs bop bor bur cae ccs gra gst ieg inm krm mci md mw mw72 \
  mwe pe pgn pui pwg pw sch shs skd snp stc vcp vei wil yat lan armh pwkvn lrv
do
  sh "${SCRIPT_DIR}/download2.sh" "$dictlo"
done
