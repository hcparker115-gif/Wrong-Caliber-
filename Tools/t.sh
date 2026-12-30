#!/bin/bash
# compile, run one named check, print its lines:  t.sh <set> <secs> <WORD> flags...
s=$1; n=$2; w=$3; shift 3
o=$(bash Tools/b.sh 2>&1 | grep -E "error|Result")
case "$o" in *Succeeded*) ;; *) echo "$o" | head -20; exit 1;; esac
while [ "$(powershell -NoProfile -ExecutionPolicy Bypass -File Tools/playing.ps1 | tr -d '\r')" = 1 ]; do sleep 20; done      # not while somebody is playing
W=1280 H=720 LINES_MAX=6 nice -n 10 bash Tools/run.sh $s $n "$@" -wcset=$s -nosound >/dev/null 2>&1
grep -hoE "($w (ok|FAIL|done).*|Fatal.*|Assertion.*)" Saved/Logs/$s.log | cut -c1-900
