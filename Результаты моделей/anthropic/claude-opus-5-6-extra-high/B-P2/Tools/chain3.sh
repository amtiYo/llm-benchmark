#!/bin/zsh
# import packs given as arguments, two halves so memory stays low
H=${0:A:h}; mkdir -p $H/../Logs
for g in "$@"; do N=900 $H/pylog.sh $H/import_art.py ${=g} > $H/../Logs/im_${g%% *}.txt; done
