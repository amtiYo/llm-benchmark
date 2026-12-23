"""Generate or inspect the four wrecks and their detached debris."""
from wreck_land import apc_crash,wheel_piece,inspect_apc,jeep_crash,door_piece,inspect_jeep
from wreck_sea import boat_crash,cowl_piece,inspect_boat
from wreck_flight import heli_crash,blade_piece,inspect_heli
from wreck_core import view
import sys
PIPELINES={
    'APC':(apc_crash,wheel_piece,inspect_apc,'Wheel',(137,-212,85)),
    'Boat':(boat_crash,cowl_piece,inspect_boat,'Cowl',(-157,-228,82)),
    'Heli':(heli_crash,blade_piece,inspect_heli,'Blade',(127,-408,273)),
    'Jeep':(jeep_crash,door_piece,inspect_jeep,'Door',(138,-223,73))}
if __name__=='__main__':
    targets=[tag for tag in sys.argv[1:] if tag not in ('look','save')]
    for tag in (targets or PIPELINES):
        crash,fragment,inspect,piece,eye=PIPELINES[tag]
        if 'look' not in sys.argv:
            fragment()
            for full in (True,False):crash(full)
        if 'save' not in sys.argv:
            inspect()
            view('wreck'+piece.lower(),['Wreck'+piece],eye,(0,0,0),size=(760,485),fov=48,exposure=1.19)
