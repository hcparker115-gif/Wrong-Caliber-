#!/bin/bash
# lab.sh [nobuild]: package the code as it is now into DemoLab (no cook), then measure slow frames in the packaged game.
cd "$(dirname "$0")/.."; [ "$1" = nobuild ] || { nice -n 15 cmd //c ".\\Tools\\package-lab.bat"; grep -q "BUILD SUCCESSFUL" Saved/Reports/package-lab.log || { echo FAILED; tail -20 Saved/Reports/package-lab.log; exit 1; }; }
export DEMO=DemoLab LINES_MAX=1 W=1280 H=720; D="$LOCALAPPDATA/WrongCaliber/Saved/Checks"
while read -r n s a; do [ -n "$ONLY" ] && [[ " $ONLY " != *" $n "* ]] && continue; : > "$D/$n.txt"; bash Tools/demo.sh $n $s $a -wcset=$n > /dev/null < /dev/null; echo "== $n: $(grep -c SLOW "$D/$n.txt") slow, $(grep -c FAIL "$D/$n.txt") fail"; grep -hE "SLOW|MEM" "$D/$n.txt" | cut -c1-420; done <<L
lq 110 -wccal=1 -wcfrom=7 -wcskip
lx 170 -wccal=1 -wccrane
lf 100 -wccal=1 -wcfence
lz 110 -wccal=1 -wcfrom=11 -wcskip
lu 480 -wccal=1 -wcfrom=16 -wcup
L
