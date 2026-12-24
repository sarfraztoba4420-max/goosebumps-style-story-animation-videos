#!/bin/bash
# New sound for a finished video, picture untouched: ./resound.sh REEL [name of the video without .mp4]
cd "$(dirname "$0")"; r=$1; v=$r/${2:-${r}_v1}; set -e
python3 - $r <<'P'
import sys;sys.path.insert(0,'.')
import sound,math
r=sys.argv[1];X={};exec(open(r+'/cues.py').read(),X);C=X['CUT'];sound.build(r+'/voice.wav',r+'/mix.wav',(round(C[-1]*24)+X.get('LOOP',0))/24,X['SFX'],C[1:] if X.get('LOOP') else C[1:-1],dip=X.get('DUCK',.45),loop=X.get('LOOP',0)>0)
P
ffmpeg -v error -y -i $v.mp4 -i $r/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -af loudnorm=I=-14:TP=-2 -ar 48000 -movflags +faststart -shortest $v.new.mp4
mv $v.new.mp4 $v.mp4
