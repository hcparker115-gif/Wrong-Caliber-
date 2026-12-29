#!/bin/bash
# milestone.sh <tag>: package into DemoCityNext, then run every packaged check. Ends with one line per check.
# Needs the source tree to stay still only while packaging (about 90 s). Waits for any running copy to close first.
cd "$(dirname "$0")/.."; tag=$1; export DEMO=DemoCityNext
while tasklist | grep -qi "WrongCaliber"; do sleep 5; done
cmd //c ".\\Tools\\package-next.bat"
grep -q "BUILD SUCCESSFUL" Saved/Reports/package.log || { echo "PACKAGE FAILED"; grep -E "error|Error:" Saved/Reports/package.log | head -20; exit 1; }
echo PACKAGED
D="$LOCALAPPDATA/WrongCaliber/Saved/Checks"
bash Tools/demo.sh ${tag}w 84 -wccal=1 -wcwheel -wcset=${tag}w | head -1
bash Tools/demo.sh ${tag}c 92 -wcclick -wcset=${tag}c | head -1
bash Tools/demo.sh ${tag}t 345 -wctour=1 -wcset=${tag}t | head -1
for k in w c t; do f="$D/$tag$k.txt"; echo "$tag$k: ok $(grep -cE '(WHEEL|INPUT|TOUR).* ok' "$f") fail $(grep -c FAIL "$f") worst $(grep -oE 'worst [0-9.]+' "$f" | sort -k2 -n | tail -1) lowest $(grep -oE '[0-9.]+ fps' "$f" | sort -n | head -1)"; grep FAIL "$f" | cut -c1-200; done
