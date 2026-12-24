#!/bin/bash
# start a reel when another one has all its frames: ./after.sh OTHER NFRAMES "REEL|A B C4"
cd "$(dirname "$0")"; while [ "$(ls $1/render 2>/dev/null | grep -c '^f.*png')" -lt "$2" ]; do sleep 5; done; shift 2; exec ./queue.sh "$@"
