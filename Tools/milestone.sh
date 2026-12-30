#!/bin/bash
# milestone.sh <tag> <folder>: package into DemoCity, DemoCityNext or DemoCityThird, then run every packaged check. One line per check at the end.
# Hold the turn while it packages. Use the folder the desktop shortcut does NOT point at, so a copy being played is left alone.
cd "$(dirname "$0")/.."; tag=$1; export DEMO=${2:-DemoCityNext}
busy() { powershell -NoProfile -Command "(Get-CimInstance Win32_Process | Where-Object { \$_.Name -like 'WrongCaliber*' -and \$_.CommandLine -like '*\\$DEMO\\*' } | Measure-Object).Count" | tr -d '\r'; }
while [ "$(busy)" != 0 ]; do sleep 10; done
case $DEMO in DemoCity) B=package.bat;; DemoCityThird) B=package-third.bat;; *) B=package-next.bat;; esac
nice -n 15 cmd //c ".\\Tools\\$B"      # low priority: somebody may be playing
grep -q "BUILD SUCCESSFUL" Saved/Reports/package.log || { echo "PACKAGE FAILED"; grep -E "error|Error:" Saved/Reports/package.log | head -20; exit 1; }
echo PACKAGED; bash Tools/turn.sh drop claude
D="$LOCALAPPDATA/WrongCaliber/Saved/Checks"
bash Tools/demo.sh ${tag}s 80 -wccal=1 -wcship -wcset=${tag}s | head -1
bash Tools/demo.sh ${tag}w 84 -wccal=1 -wcwheel -wcset=${tag}w | head -1
bash Tools/demo.sh ${tag}c 92 -wcclick -wcset=${tag}c | head -1
bash Tools/demo.sh ${tag}b 75 -wccal=1 -wcbelt -wcset=${tag}b | head -1
bash Tools/demo.sh ${tag}o 236 -wccal=1 -wcorder -wcset=${tag}o | head -1
bash Tools/demo.sh ${tag}k 60 -wccal=1 -wccorner -wcset=${tag}k | head -1
bash Tools/demo.sh ${tag}p 200 -wccal=1 -wcsplice -wcset=${tag}p | head -1
bash Tools/demo.sh ${tag}j 160 -wccal=1 -wcfrom=6 -wcskip -wcset=${tag}j | head -1
bash Tools/demo.sh ${tag}q 110 -wccal=1 -wcfrom=7 -wcskip -wcset=${tag}q | head -1
bash Tools/demo.sh ${tag}r 110 -wccal=1 -wcfrom=8 -wcskip -wcset=${tag}r | head -1
bash Tools/demo.sh ${tag}n 110 -wccal=1 -wcfrom=9 -wcskip -wcset=${tag}n | head -1
bash Tools/demo.sh ${tag}y 110 -wccal=1 -wcfrom=10 -wcskip -wcset=${tag}y | head -1
bash Tools/demo.sh ${tag}x 170 -wccal=1 -wccrane -wcset=${tag}x | head -1
bash Tools/demo.sh ${tag}v 106 -wccal=0 -wcsilo -wcset=${tag}v | head -1
bash Tools/demo.sh ${tag}u 84 -wccal=0 -wctwin -wcset=${tag}u | head -1
bash Tools/demo.sh ${tag}l 130 -wccal=0 -wclane -wcset=${tag}l | head -1
bash Tools/demo.sh ${tag}f 100 -wccal=1 -wcfence -wcset=${tag}f | head -1
bash Tools/demo.sh ${tag}z 110 -wccal=1 -wcfrom=11 -wcskip -wcset=${tag}z | head -1
bash Tools/demo.sh ${tag}g 250 -wccal=1 -wcwide -wcset=${tag}g | head -1
bash Tools/demo.sh ${tag}d 260 -wccal=1 -wctown -wcset=${tag}d | head -1
bash Tools/demo.sh ${tag}e 110 -wccal=1 -wcfrom=12 -wcskip -wcset=${tag}e | head -1
bash Tools/demo.sh ${tag}a 90 -wccal=1 -wcguns -wcset=${tag}a | head -1
bash Tools/demo.sh ${tag}i 260 -wccal=1 -wcrigs -wcset=${tag}i | head -1
bash Tools/demo.sh ${tag}h 120 -wccal=1 -wcfrom=13 -wcskip -wcset=${tag}h | head -1
bash Tools/demo.sh ${tag}m 280 -wccal=1 -wcfrom=14 -wctower -wcset=${tag}m | head -1
bash Tools/demo.sh ${tag}2 160 -wccal=1 -wcfrom=15 -wcworks -wcset=${tag}2 | head -1
bash Tools/demo.sh ${tag}t 385 -wctour=1 -wcset=${tag}t | head -1
for k in s w c b o k p j q r n y x v u l f z g d e a i h m 2 t; do f="$D/$tag$k.txt"; echo "$tag$k: ok $(grep -cE '(SHIP|WHEEL|INPUT|BELT|ORDER|CORNER|SPLICE|LANE|FENCE|TWIN|SILO|CRANE|WIDE|TOWN|STATION|RIG|TOWER|WORKS|TOUR).* ok' "$f") fail $(grep -c FAIL "$f") $(grep -oE 'worst [0-9.]+' "$f" | sort -k2 -n | tail -1) ms, lowest $(grep -oE '[0-9.]+ fps' "$f" | sort -n | head -1)"; grep FAIL "$f" | cut -c1-200; done
