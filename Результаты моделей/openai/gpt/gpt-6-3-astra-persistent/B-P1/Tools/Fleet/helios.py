"""Generate and stage the HELIOS assembly. Use helios_check.py to publish."""

from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import helios_layout as ship
import helios_stage as stage
from helios_hull import build as hull
from helios_aft import build as aft
from helios_bay import build as bay
from helios_bow import build as bow
from helios_bridge import build as bridge
from helios_motion import MOVING
from helios_detail import metalwork
from ray import Bake

BUILD = {
    "helios": hull,
    "helios_aft": aft,
    "helios_bay": bay,
    "helios_bow": bow,
    "helios_bridge": bridge,
    **MOVING,
}
assert tuple(BUILD) == tuple(stage.DETAIL)


def save(d, name, level, occlusion):
    def grade(a):
        if occlusion is not None:
            occlusion(a)
        metalwork(a, name)
    stem = "fleet_"+stage.asset(name, level)
    d.save(stem, ao=0, grade=grade, preview=True)


def fabricate(names, count, level):
    # All static sections are expressed in the same frame and receive
    # contact shading from the same world BVH. A moving part has its own
    # local occluders, so the radar does not drag a baked shadow around.
    probes = (count, round(count*0.50), round(count*0.25), round(count*0.125))[level]
    active = [key for key in names if stage.DETAIL[key] >= level]
    fixed = [key for key in active if key in stage.STATIC]
    if fixed:
        layer = stage.STATIC if probes else fixed
        models = {n:BUILD[n](level) for n in layer}
        shade = None
        if probes:
            others = [(models[k], np.eye(4)) for k in layer[1:]]
            shade = Bake(models[layer[0]], probes, others, strength=0.683)
        for key in fixed:
            save(models[key], key, level, shade)
    for n in active:
        if n in fixed:
            continue
        model = BUILD[n](level)
        shade = Bake(model, probes) if probes and n == "helios_radar" else None
        save(model, n, level, shade)


def run(argv):
    count = int(argv[0]) if argv and argv[0].isdigit() else 64
    names = [name for name in BUILD if name in argv] or tuple(BUILD)
    start = time.perf_counter()
    for level in range(1 if "top" in argv else 4):
        print(f"HELIOS LOD{level} with {count} base probes", flush=True)
        fabricate(names, count, level)
    ship.stage()
    print(f"HELIOS staged in {time.perf_counter()-start:.1f} seconds.", flush=True)


if __name__ == "__main__":
    run(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:])
