#!/bin/bash
# run.sh <name> <seconds> [flags]: one hidden, silent game run; log goes to Saved/Logs/<name>.log. Never more than 3 at once.
cd "$(dirname "$0")/.."; n=$(tasklist 2>/dev/null | grep -ciE "UnrealEditor|WrongCaliber-Win64"); [ "$n" -ge 3 ] && { echo "3 copies already running"; exit 1; }
name=$1; secs=$2; shift 2
"/c/Program Files/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "$(cygpath -w "$PWD/WrongCaliber.uproject")" -game -RenderOffscreen -unattended -nosplash -nosound -ResX=${W:-1920} -ResY=${H:-1080} -ForceRes -windowed -wcquit=$secs -log=$name.log -stdout "$@" > Saved/$name.out 2>&1
echo "exit $?"; grep -hE "PERF|WC RUN COMPLETE|Missing asset|Fatal|Assertion|Ensure|Error:" Saved/$name.out | sed 's/^\[[^]]*\]\[ *[0-9]*\]//' | grep -v "LogInit: Display" | sort | uniq -c | sort -rn | cut -c1-420 | head -${LINES_MAX:-30}
