#!/bin/bash
# quick look at some frames: ./try.sh REEL OUTDIR SCALE% "A:10,30 B:60,90"   (4 jobs at a time; use a new OUTDIR each time)
mkdir -p "$2"; for x in $4; do echo "${x%%:*} ${x##*:}"; done | xargs -P ${J:-4} -L 1 sh -c 'python3 '$1'/anim.py $0 0 1 '$2' '$3' 4 $1 > '$2'/$0_$1.log 2>&1 || tail -n 5 '$2'/$0_$1.log'
python3 sheet.py "$2/s.png" ${5:-6} $(ls $2/f*.png)
