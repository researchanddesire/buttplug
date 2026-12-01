#!/bin/zsh
# import a session (placement as routed), re-pose MOVED refs, close leftovers with the grid router, stitch ground, DRC
set -e
cd "$(dirname "$0")/.."
K="$BACKPLANE_KICAD_CLI"; SES=$1; TAG=$2
drc() { "$K" pcb drc --severity-error --refill-zones --format json -o "$1" compass-one-board.kicad_pcb >/dev/null 2>&1 || true; }
PLAN_SRC=${PLAN_SRC:-build/plan.py}
if [ -n "$ROUTED_PLAN" ]; then cp build/plan.py build/plan-new.py; cp "$ROUTED_PLAN" build/plan.py; fi
python3 -I compact_layout.py >/dev/null
python3 -I build/import_ses.py compass-one-board.kicad_pcb "$SES"
if [ -n "$ROUTED_PLAN" ]; then cp build/plan-new.py build/plan.py; python3 -I build/cut_nets.py compass-one-board.kicad_pcb ${=MOVED}; fi
drc build/$TAG-drc-0.json
python3 -I build/mini_route.py compass-one-board.kicad_pcb --drc build/$TAG-drc-0.json --in1 | grep -v "^routed" || true
python3 -I build/stitch_gnd.py compass-one-board.kicad_pcb 1.6 | cut -c1-60
python3 -I build/stitch_gnd.py compass-one-board.kicad_pcb grid
for i in 1 2 3; do
  drc build/$TAG-drc-a.json
  python3 -I build/mini_route.py compass-one-board.kicad_pcb --drc build/$TAG-drc-a.json --in1 | grep -v "^routed\|^skip" || true
  python3 -I build/mini_route.py compass-one-board.kicad_pcb --drc build/$TAG-drc-a.json --in1 --gnd | grep -v "^routed\|^skip" || true
done
drc build/$TAG-drc.json
python3 -I build/drc_summary.py build/$TAG-drc.json
