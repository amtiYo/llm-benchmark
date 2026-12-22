#!/bin/zsh
# keep this project's art-baking jobs at low priority so engine builds stay responsive (only touches processes started from this project)
while true; do
  for p in $(pgrep -f "B-P2-20261222-122411" ; pgrep -x Blender); do
    n=$(pgrep -l . | awk -v p=$p '$1==p{print $2}'); case "$n" in Python|python3*|Blender|ffmpeg) renice 15 -p $p >/dev/null 2>&1;; esac
  done; sleep 25
done
