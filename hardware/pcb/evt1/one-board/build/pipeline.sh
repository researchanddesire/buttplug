#!/bin/zsh
# layout -> DSN -> Freerouting -> import -> GND stitching -> DRC
set -e
cd "$(dirname "$0")/.."
K="$BACKPLANE_KICAD_CLI"; J=/private/tmp/compass-one-board-tools/jdk-25.0.5+8-jre/Contents/Home/bin/java
FR=/private/tmp/compass-one-board-tools/freerouting-2.5.0.jar
TAG=${1:-run}
python3 -I build/plan.py | tail -1
python3 -I compact_layout.py
"$K" pcb export specctra -o build/$TAG.dsn compass-one-board.kicad_pcb >/dev/null
python3 -I build/prep_dsn.py build/$TAG.dsn build/$TAG-route.dsn
( cd build/router && "$J" -Xmx4g -jar "$FR" -de ../$TAG-route.dsn -do ../$TAG.ses --router.autorouter.max_passes=${PASSES:-80} > ../$TAG-freerouting.log 2>&1 ) || true
grep -v "^\s*-\|^\s*\*" build/$TAG-freerouting.log | grep -i "Auto-routing stage completed" | tail -1 | cut -c60-220
grep -A20 "could not be routed" build/$TAG-freerouting.log | grep "^\s*-" || true
python3 -I build/import_ses.py compass-one-board.kicad_pcb build/$TAG.ses
python3 -I build/stitch_gnd.py compass-one-board.kicad_pcb
"$K" pcb drc --severity-error --refill-zones --format json -o build/$TAG-drc.json compass-one-board.kicad_pcb | tail -1
python3 -I build/drc_summary.py build/$TAG-drc.json
