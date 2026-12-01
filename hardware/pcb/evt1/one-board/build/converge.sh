#!/bin/zsh
set -e; cd "$(dirname "$0")/.."; K="$BACKPLANE_KICAD_CLI"; TAG=$1
drc() { "$K" pcb drc --severity-error --refill-zones --format json -o "$1" compass-one-board.kicad_pcb >/dev/null 2>&1 || true; }
for i in 1 2 3; do
  drc build/$TAG-drc-a.json
  python3 -I build/mini_route.py compass-one-board.kicad_pcb --drc build/$TAG-drc-a.json --in1 | grep -v "^routed\|^skip" || true
  python3 -I build/mini_route.py compass-one-board.kicad_pcb --drc build/$TAG-drc-a.json --in1 --gnd | grep -v "^routed\|^skip" || true
done
drc build/$TAG-drc.json
python3 -I build/drc_summary.py build/$TAG-drc.json
