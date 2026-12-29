#!/bin/bash
# quick look: t.sh [flags]  -> Saved/sheet.jpg
cd "$(dirname "$0")/.."; rm -rf Saved/Shots; LINES_MAX=${L:-4} bash Tools/run.sh tour 42 -wcfresh -wcshots=2.5 ${*:--wcgive=3}; python Tools/sheet.py Saved/sheet.jpg 2 960 Saved/Shots/shot_0[1-8].png
