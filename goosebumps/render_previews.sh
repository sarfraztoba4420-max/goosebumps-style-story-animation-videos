S=$1; for s in muscle pull macro field fur; do echo $s; done | xargs -P 3 -I{} sh -c "python3 scene.py {} $S/f/{}.png 67 28 > $S/f/{}.log 2>&1"
