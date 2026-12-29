#!/bin/bash
# import and summarize
cd "$(dirname "$0")"; cmd //c ".\\import.bat $*" > ../Saved/Reports/import.log 2>&1
grep -E "LogPython.*(WCIMPORT|Error)" ../Saved/Reports/import.log | grep -v LogInit | sed 's/.*LogPython: //; s/WCIMPORT //' | cut -c1-330 > ../Saved/Reports/import.txt
grep -vE "^(MESH|ANIM|CROWD)" ../Saved/Reports/import.txt | head -40; grep -c "^MESH" ../Saved/Reports/import.txt
exit 0
