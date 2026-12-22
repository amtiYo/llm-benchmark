#!/bin/zsh
# quiet.sh <cmd...>: run a command while this project's bakes are paused, including ones started meanwhile (they resume afterwards, always)
H=${0:A:h}; uv run -q --with psutil python $H/bakes.py stop >/dev/null 2>&1
nohup uv run -q --with psutil python $H/bakes.py hold $$ >/dev/null 2>&1 &!
"$@"
