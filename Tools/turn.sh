#!/bin/bash
# turn.sh take <who> | drop <who> | who
# One builder at a time: hold the turn while changing Source, compiling, importing, packaging or running the editor.
cd "$(dirname "$0")/.."; L=Saved/turn.lock
case $1 in
take) for i in $(seq 1 110); do if mkdir $L 2>/dev/null; then echo "$2" > $L/who; echo "turn: $2"; exit 0; fi; [ "$(cat $L/who 2>/dev/null)" = "$2" ] && { echo "turn: $2 (already)"; exit 0; }; sleep 5; done; echo "still held by $(cat $L/who 2>/dev/null)"; exit 1;;
drop) [ "$(cat $L/who 2>/dev/null)" = "$2" ] && { rm $L/who; rmdir $L; echo dropped; } || { echo "not yours: $(cat $L/who 2>/dev/null)"; exit 1; };;
*) cat $L/who 2>/dev/null || echo free;;
esac
