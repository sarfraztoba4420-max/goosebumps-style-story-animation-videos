#!/bin/bash
# render several reels one after another: ./queue.sh "REEL|A B C4" "REEL2|A B" ...  (edits each one when its frames are done)
cd "$(dirname "$0")"; for q in "$@"; do r=${q%%|*}; ./render.sh $r "${q#*|}"; python3 edit.py $r; done
