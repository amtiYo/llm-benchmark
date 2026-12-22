#!/bin/zsh
# v.sh cols width prefix... : contact sheet of test shots -> ArtSrc/work/me/v.jpg
cd ${0:A:h}/..; c=$1 w=$2; shift 2; f=(); for p in "$@"; do f+=(Salient/Saved/Shots/$p*.png(N.on)); done; uv run -q --with pillow python Tools/sheet.py ArtSrc/work/me/v.jpg $c $w $f; print -l ${f:t}
