#!/bin/bash
# side 2, fifth version: the page (HTML, PDF), its pictures and the InDesign package
# usage: SIDE2_WORK=<work folder> ./build4.sh <package folder>
set -e; H=$(cd "$(dirname "$0")"; pwd); W=${SIDE2_WORK%/}; mkdir -p "$W/fin" "$W/pack/links" "$1"
python3 "$H/page4.py" "$W/fin/p4.html"
node "$H/pdf.js" "$W/fin/p4.html" "$W/fin/p4.pdf"
node "$H/shots4.js" "$W/fin/p4.json" "$W/fin/p4.html" "$W/fin" "$W/pack/links" "" all
python3 "$H/idml4.py" "$1"
cp "$W/fin/p4.pdf" "$1/Granada_side_2.pdf"
