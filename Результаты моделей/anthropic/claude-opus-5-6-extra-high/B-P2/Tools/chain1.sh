#!/bin/zsh
# first full art pass: textures -> parent materials -> meshes
H=${0:A:h}
W=300 N=200 $H/pylog.sh $H/import_art.py vfx core fxarr terarr > $H/../Logs/c1_tex.txt
$H/pylog.sh $H/make_mats_main.py > $H/../Logs/c1_main.txt
$H/pylog.sh $H/make_mats_fx.py > $H/../Logs/c1_fx.txt
cp $H/../Logs/py_import_art.log $H/../Logs/py_import_tex.log
N=400 $H/pylog.sh $H/import_art.py soldier nature core > $H/../Logs/c1_a.txt
N=400 $H/pylog.sh $H/import_art.py build > $H/../Logs/c1_b.txt
