#!/bin/zsh
H=${0:A:h}
$H/pylog.sh $H/make_mats_main.py emissive propmask rock > $H/../Logs/c2_main.txt
N=600 $H/pylog.sh $H/import_art.py nature build > $H/../Logs/c2_b.txt
N=600 $H/pylog.sh $H/import_art.py soldier guns_b guns_a veh_ground veh_air vfx audio > $H/../Logs/c2_g.txt
