#!/bin/bash
# tour.sh <name> <seconds> [flags]: the scripted player goes through the moving city demo, silent and hidden, then the log is summed up.
cd "$(dirname "$0")/.."; n=$1; s=$2; shift 2; bash Tools/run.sh $n $s -wctour=1 -wcpics -wcset=$n "$@"
grep -hE "TOUR|PERF" Saved/$n.out | sed 's/^.*LogWC: Display: //' | cut -c1-430
