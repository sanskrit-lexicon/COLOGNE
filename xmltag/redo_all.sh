#!/bin/sh
set -eu

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)

for dictlo in acc ae ap90 ap ben bhs bop bor bur cae \
  ccs gra gst ieg inm krm mci md mw mw72 \
  mwe pd pe pgn pui pw pwg sch shs skd \
  snp stc vcp vei wil yat lan armh \
  pwkvn lrv abch acph acsj fri
do
  sh "${SCRIPT_DIR}/redo_one.sh" "$dictlo"
done
