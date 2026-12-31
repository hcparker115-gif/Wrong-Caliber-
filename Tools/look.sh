#!/bin/bash
# look.sh <set> <secs> <WORD> "<flags>" <picture names...>: compile, run with pictures, contact sheet in Saved/Shots2/k1.jpg
s=$1; n=$2; w=$3; f=$4; shift 4; cd "$(dirname "$0")/.."; o=$(nice -n 10 bash Tools/b.sh 2>&1 | grep -E "error|Result" | sort -u | cut -c1-300); case "$o" in *Succeeded*) ;; *) echo "$o" | head -20; exit 1;; esac
bash Tools/queue.sh "$s $n $w $f -wcpics"; python Tools/sheets.py $s Saved/Shots2/k1.jpg "$@" 2>&1 | tail -1
