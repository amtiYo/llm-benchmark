"""Solo Blender inspection of the three active exterior trim assemblies."""

from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from fleet_studio import camera, floor, instance, lamp, prepare, sun
from instrument_stage import NAMES, SPEED, State, frame
from trim_stage import asset, parts


REAR = (
    ((-3.98, 1.53, 2.013), (-2.03, 0.123, 1.466), 58.),
    ((-4.817, 2.156, 0.633), (-3.384, 1.09, 0.287), 39.),
    ((-4.87, 4.601, -0.475), (-0.496, 3.151, 1.373), 47.),
)
CHASE = (
    ((-6.64, -3.25, 2.748), (-0.674, 0.05, 0.94), 51.),
    ((-8.546, -4.46, 2.718), (-0.784, 0.04, 1.083), 53.),
    ((-9.78, -6.21, 0.207), (-0.426, 0.06, 1.603), 59.),
)
BELOW = (
    ((-3.38, -1.623, 0.95), (-2.054, -0.524, 1.562), 49.),
    ((-5.464, -0.865, 0.222), (-3.682, -1.102, 0.332), 61.),
    ((-1.447, -4.703, -1.412), (-0.351, -3.544, 1.337), 48.),
)


def view(argv):
    model = argv[0] if argv else "vtol"
    shot = argv[1] if len(argv) > 1 else "rear"
    width = int(argv[2]) if len(argv) > 2 else 800
    samples = int(argv[3]) if len(argv) > 3 else 2
    kind = NAMES.index(model)
    level = int(shot[-1]) if shot.startswith("lod") else 0
    desc = CHASE if shot in ("chase", "lod1", "lod2", "dusk") else BELOW if shot == "below" else REAR
    state = State(kind) if shot == "idle" else State(kind, steer=0.914, speed=SPEED[kind], pitch=-9., climb=14.)
    prepare("trim_"+model+"_"+shot, width, samples, shot == "dusk")
    cam, target, fov = desc[kind]
    camera(cam, target, fov)
    instance(asset(model, level), frame())
    if kind == 2:
        for i in (-1, 1):
            instance(asset("rotor", level), frame(0., 3.05*i, 1.89, turn=17.*i))
    if kind == 0:
        for i in (-1, 1):
            for x in (-1.52, 1.52):
                turn = 26.*state.steer*(x > 0) + (180. if i < 0 else 0.)
                instance(asset("wheel", level), frame(x, 0.95*i, 0.49, turn=turn))
    for part, pose in parts(state):
        instance(asset(part, level), pose)
    floor(kind != 0)
    if kind == 2:
        bpy.context.object.location.z -= 3.
    sign = 1. if cam[1] < 0 else -1.
    if shot == "dusk":
        sun((0.55, sign*0.71, -0.211), 1.98, (1., 0.483, 0.234), 0.04)
    else:
        sun((0.523, sign*0.536, -0.653), 4.3, (1., 0.935, 0.823), 0.064)
    if kind == 2 and desc is not CHASE:
        lamp((-1.119, -3.54*sign, -1.315), 67., (0.672, 0.824, 1.), 2.205)
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    view(sys.argv[sys.argv.index("--")+1:])
