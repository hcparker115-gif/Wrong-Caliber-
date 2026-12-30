#!/bin/bash
# cvars.sh <name> "<cvar=value,...>": one 110 s run of the development copy with those settings; counts frames over 150 ms and shows memory.
cd "$(dirname "$0")/.."; D=DemoDev/Windows/WrongCaliber/Saved/Checks; n=$1; : > $D/$n.txt
timeout 200 DemoDev/Windows/WrongCaliber/Binaries/Win64/WrongCaliber.exe -RenderOffscreen -unattended -nosplash -nosound -ResX=1280 -ResY=720 -ForceRes -windowed -wcquit=${SECS:-110} ${FLAGS:--wccal=1 -wcfrom=7 -wcskip} -wcset=$n ${2:+"-dpcvars=$2"} > Saved/$n.out 2>&1 < /dev/null
echo "$n [$2]: slow $(grep -c SLOW $D/$n.txt), worst $(grep -oE 'SLOW [0-9]+' $D/$n.txt | cut -c6- | sort -n | tail -1); fps/worst/mem $(grep -oE 'PERF [0-9.]+ fps avg, worst [0-9.]+ ms, mem [0-9]+' $D/$n.txt | awk '{printf "%d/%d/%d ",$2,$5,$8}')"
