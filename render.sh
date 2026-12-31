#!/bin/bash
# full render of a reel into REEL/render: ./render.sh REEL "A B C4 ..."   (4 workers; safe to stop and start again)
# a number behind a shot = samples per pixel (3 if missing; 4 for shots with faces)
cd "$(dirname "$0")"; export MB=${MB:-2}; mkdir -p $1/render
for w in 0 1 2 3; do (for q in $2; do s=${q:0:1}; n=${q:1}; python3 $1/anim.py $s $w 4 $1/render ${SC:-60} ${n:-3} > $1/render/$s$w.log 2>&1 || echo "FAILED $1 $s $w"; done) & done; wait
echo "$1: $(ls $1/render/f*.png | wc -l) frames"
