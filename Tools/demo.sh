#!/bin/bash
# demo.sh <name> <seconds> [flags]: same as run.sh, but runs the packaged game.
cd "$(dirname "$0")/.."; copies() { tasklist 2>/dev/null | grep -ciE "UnrealEditor|WrongCaliber-Win64"; }; while [ "$(copies)" -ge 3 ]; do sleep 5; done      # never more than three; the little launcher does not count
# A second copy makes both stutter. Wait while somebody is really playing (their copy has no -wcquit).
playing() { powershell -NoProfile -Command "(Get-CimInstance Win32_Process | Where-Object { \$_.Name -like 'WrongCaliber-Win64*' -and \$_.CommandLine -notlike '*wcquit*' } | Measure-Object).Count" | tr -d '\r'; }
while [ "$(playing)" != 0 ]; do sleep 20; done
name=$1; secs=$2; shift 2
timeout $((secs+60)) ${DEMO:-DemoCity}/Windows/WrongCaliber/Binaries/Win64/WrongCaliber-Win64-Shipping.exe -RenderOffscreen -unattended -nosplash -nosound -ResX=${W:-1920} -ResY=${H:-1080} -ForceRes -windowed -wcquit=$secs -stdout -FullStdOutLogOutput "$@" > Saved/$name.out 2>&1
echo "exit $?"; grep -hE "PERF|WC RUN COMPLETE|Missing asset|Fatal|Assertion|Ensure|Error:" Saved/$name.out | sed 's/^\[[^]]*\]\[ *[0-9]*\]//' | sort | uniq -c | cut -c1-300 | head -${LINES_MAX:-30}
