#!/bin/bash
# build and show only the first few distinct errors of each file
cd "$(dirname "$0")"; cmd //c ".\\build.bat $1" > ../Saved/Reports/build.log 2>&1
grep -E "error|Error:|Result:" ../Saved/Reports/build.log | grep -v "note:" | sort -u | sed 's/.*WrongCaliber.Game.//' | awk -F'[(]' '{c[$1]++; if(c[$1]<=12) print substr($0,1,260)}'
