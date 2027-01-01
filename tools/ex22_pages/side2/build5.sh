#!/bin/bash
# side 2, sixth version: p5 = the upper half alone, p6 = with the lower half; the pictures and the InDesign package of p6
# usage: SIDE2_WORK=<work folder> ./build5.sh <package folder>      (out/h56s.jpg = out/h56.jpg of pic56.py at 4080 x 3373 pixels)
set -e; H=$(cd "$(dirname "$0")"; pwd); W=${SIDE2_WORK%/}; mkdir -p "$W/fin6" "$W/pack/links6" "$1"
python3 "$H/page5.py" "$W/fin6/p5.html"
for i in 5 6; do node "$H/pdf.js" "$W/fin6/p$i.html" "$W/fin6/p$i.pdf"; done
node "$H/shots4.js" "$W/fin6/p6.json" "$W/fin6/p6.html" "$W/fin6" "$W/pack/links6" "" all
python3 "$H/idml5.py" "$1"
cp "$W/fin6/p6.pdf" "$1/Granada_side_2.pdf"
