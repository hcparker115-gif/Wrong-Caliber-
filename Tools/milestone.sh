#!/bin/bash
# milestone.sh <tag> <folder>: package into DemoCity, DemoCityNext or DemoCityThird, then run every packaged check. One line per check at the end.
# Hold the turn while it packages. Use the folder the desktop shortcut does NOT point at, so a copy being played is left alone.
cd "$(dirname "$0")/.."; tag=$1; export DEMO=${2:-DemoCityNext}
busy() { powershell -NoProfile -Command "(Get-CimInstance Win32_Process | Where-Object { \$_.Name -like 'WrongCaliber*' -and \$_.CommandLine -like '*\\$DEMO\\*' } | Measure-Object).Count" | tr -d '\r'; }
# FIRST="s w c" packages, then runs only those: all of them take longer than two hours.
# ONLY="j q r" runs just those checks on what is already packaged.
chk() { local k=$1 s=$2; shift 2; [ -n "$ONLY" ] && [[ " $ONLY " != *" $k "* ]] && return; [ -n "$FIRST" ] && [[ " $FIRST " != *" $k "* ]] && return; echo "$k $(bash Tools/demo.sh $tag$k $s "$@" -wcset=$tag$k | head -1)"; }
if [ -z "$ONLY" ]; then
while [ "$(busy)" != 0 ]; do sleep 10; done
case $DEMO in DemoCity) B=package.bat;; DemoCityThird) B=package-third.bat;; *) B=package-next.bat;; esac
nice -n 15 cmd //c ".\\Tools\\$B"      # low priority: somebody may be playing
grep -q "BUILD SUCCESSFUL" Saved/Reports/package.log || { echo "PACKAGE FAILED"; grep -E "error|Error:" Saved/Reports/package.log | head -20; exit 1; }
echo PACKAGED; bash Tools/turn.sh drop claude
fi
D="$LOCALAPPDATA/WrongCaliber/Saved/Checks"
chk s 80 -wccal=1 -wcship
chk w 84 -wccal=1 -wcwheel
chk c 92 -wcclick
chk b 75 -wccal=1 -wcbelt
chk o 236 -wccal=1 -wcorder
chk k 60 -wccal=1 -wccorner
chk p 200 -wccal=1 -wcsplice
chk j 160 -wccal=1 -wcfrom=6 -wcskip
chk q 110 -wccal=1 -wcfrom=7 -wcskip
chk r 110 -wccal=1 -wcfrom=8 -wcskip
chk n 110 -wccal=1 -wcfrom=9 -wcskip
chk y 110 -wccal=1 -wcfrom=10 -wcskip
chk x 170 -wccal=1 -wccrane
chk v 106 -wccal=0 -wcsilo
chk u 84 -wccal=0 -wctwin
chk l 130 -wccal=0 -wclane
chk f 100 -wccal=1 -wcfence
chk z 110 -wccal=1 -wcfrom=11 -wcskip
chk g 250 -wccal=1 -wcwide
chk d 260 -wccal=1 -wctown
chk e 110 -wccal=1 -wcfrom=12 -wcskip
chk a 90 -wccal=1 -wcguns
chk i 260 -wccal=1 -wcrigs
chk h 120 -wccal=1 -wcfrom=13 -wcskip
chk m 280 -wccal=1 -wcfrom=14 -wctower
chk 2 160 -wccal=1 -wcfrom=15 -wcworks
chk 3 480 -wccal=1 -wcfrom=16 -wcup
chk 4 85 -wccal=1 -wcsave
chk 5 85 -wccal=1 -wcfrom=10 -wcsave
chk 6 85 -wccal=1 -wcfrom=16 -wcsave
chk 7 150 -wccal=1 -wcpress
chk 8 150 -wccal=1 -wcbucket
chk 9 150 -wccal=1 -wcfrom=16 -wcbucket
chk 0 140 -wccal=1 -wcforge
chk pt 70 -wccal=1 -wcpaint
chk tk 150 -wccal=1 -wctruck
chk dr 200 -wccal=1 -wcdrone
chk mp 150 -wccal=1 -wcmap
chk lo 100 -wccal=1 -wcloot
chk ld 130 -wccal=1 -wcland
chk ct 330 -wccal=1 -wccities
chk po 130 -wccal=1 -wcposts
chk ev 420 -wccal=1 -wcevents
chk od 620 -wccal=1 -wcfrom=16 -wcodds
chk co 300 -wccal=1 -wcfrom=16 -wccore
chk t 385 -wctour=1
for k in ${ONLY:-${FIRST:-s w c b o k p j q r n y x v u l f z g d e a i h m 2 3 4 5 6 7 8 9 0 pt tk dr mp ld lo ct po ev od co t}}; do f="$D/$tag$k.txt"; echo "$tag$k: ok $(grep -cE '(SHIP|WHEEL|INPUT|BELT|ORDER|CORNER|SPLICE|LANE|FENCE|TWIN|SILO|CRANE|WIDE|TOWN|STATION|RIG|TOWER|WORKS|ATTIC|PRESS|BUCKET|SAVE|FORGE|PAINT|OLD|TOUR|TRUCK|DRONE|MAP|LAND|LOOT|STREET|WALKERS|POSTS|WEATHER|ODDS|CORE).* ok' "$f") fail $(grep -c FAIL "$f") $(grep -oE 'worst [0-9.]+' "$f" | sort -k2 -n | tail -1) ms, lowest $(grep -oE '[0-9.]+ fps' "$f" | sort -n | head -1)"; grep FAIL "$f" | cut -c1-200; done
