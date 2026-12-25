#!/bin/bash
# renders every shot of a long video with 4 workers; run it again to go on where it stopped
# usage: bash long/render.sh VIDEO OUTDIR SECONDS [SCALE% SAMPLES]
cd "$(dirname "$0")/.."; V=$1; O=$2; mkdir -p "$O/alt" "$O/log"
python3 - "$V" "$O" <<'P' > "$O/todo.txt"
import json,sys,os
V,O=sys.argv[1:3]
for s in json.load(open(f'long/{V}/timeline.json'))['shots']:
    k=sum(os.path.exists(f"{O}/{s['id']}_{f:04d}.png") for f in range(s['n']))
    if k<s['n']:print(s['id'])
P
timeout "$3" xargs -P 4 -n1 sh -c 'python3 long/wide.py '"$V"' "$0" 0 1 '"$O"' '"${4:-60}"' '"${5:-4}"' > '"$O"'/log/$0.log 2>&1 || echo FAIL "$0"' < "$O/todo.txt"
