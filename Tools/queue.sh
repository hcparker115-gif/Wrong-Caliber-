#!/bin/bash
# queue.sh: several editor checks on what is already compiled, one after the other, never while somebody is playing. Each argument: "set secs WORD flags..."
cd "$(dirname "$0")/.."; for q in "$@"; do set -- $q; s=$1; n=$2; w=$3; shift 3
while [ "$(powershell -NoProfile -ExecutionPolicy Bypass -File Tools/playing.ps1 | tr -d '\r')" = 1 ] || [ "$(tasklist | grep -ciE 'UnrealEditor|WrongCaliber-Win64')" -ge 2 ]; do sleep 20; done
W=1280 H=720 LINES_MAX=6 nice -n 10 bash Tools/run.sh $s $n "$@" -wcset=$s -nosound >/dev/null 2>&1; grep -hoE "($w (ok|FAIL|done).*|Fatal.*|Assertion.*|PERF.*)" Saved/Logs/$s.log | cut -c1-500 > Saved/$s.res; echo "$s ok $(grep -c "$w ok" Saved/$s.res) fail $(grep -c FAIL Saved/$s.res)"; grep -E "FAIL|Fatal|Assert" Saved/$s.res | cut -c1-400; done
