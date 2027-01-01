#!/bin/bash
# side 2, seventh version: the red column on the left, without the large red map
# usage: SIDE2_WORK=<work folder> ./build6.sh <package folder>      (out/h56s.jpg = out/h56.jpg of pic56.py at 4080 x 3373 pixels)
set -e; H=$(cd "$(dirname "$0")"; pwd); W=${SIDE2_WORK%/}; mkdir -p "$W/fin7" "$W/pack/links7" "$1"
python3 "$H/page6.py" "$W/fin7/p7.html"
node "$H/pdf.js" "$W/fin7/p7.html" "$W/fin7/p7.pdf"
node "$H/shots4.js" "$W/fin7/p7.json" "$W/fin7/p7.html" "$W/fin7" "$W/pack/links7" "" all
SHEET=7 python3 "$H/idml5.py" "$1"
cp "$W/fin7/p7.pdf" "$1/Granada_side_2.pdf"
