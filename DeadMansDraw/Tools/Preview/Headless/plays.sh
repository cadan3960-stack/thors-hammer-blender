#!/bin/bash
# Three full playthroughs at once: seeds 1 and 3 on computer rules, seed 2 on phone rules. Prints trouble and the summaries.
cd "$(dirname "$0")"; O=${TMPDIR:-/tmp}/dmd-plays; mkdir -p $O bin/play; cp -r bin/Release/net10.0/. bin/play/
for a in "1" "2 -touch" "3"; do timeout 115 dotnet bin/play/Headless.dll play $a > "$O/${a// /}.txt" 2>&1 & done; wait
for a in 1 2-touch 3; do echo "== $a"; grep "GAVE\|STUCK\|ERROR\|no idea\|DIED\|xception" $O/$a.txt | cut -c1-360 | tail -14; tail -10 $O/$a.txt | cut -c1-420; done
