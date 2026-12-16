"""Blender composition and articulation review from the gameplay meshes."""

from pathlib import Path
import sys

import bpy
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import helios_layout as ship
import helios_stage as stage
from fleet_studio import camera, floor, instance, lamp, prepare, sun


VIEWS = {
    "air": ((-81.15, 85.89, 80.82), (-6.93, -1.32, 7.13), 53.0),
    "loft": ((66.43, -101.5, 65.32), (3.8, 1.37, 6.68), 49.),
    "side": ((-2.27, -116.77, 14.5), (0., 0., 10.1), 54.),
    "port": ((62.68, -105.5, 15.77), (4.39, 0., 8.44), 54.),
    "starboard": ((-62.8, 103.5, 14.21), (-3.82, 0., 9.02), 54.),
    "bow": ((81.34, -45.64, 18.27), (12.52, -0.65, 8.93), 59.),
    "stern": ((-89.36, 46.86, 13.94), (-14.92, 0., 9.96), 63.),
    "afloat": ((-67.45, -32.28, 1.75), (-18.33, -0.41, 5.94), 69.),
    "transom": ((-71.74, 0.911, 2.331), (-46.02, 0., 6.41), 84.),
    "tunnel": ((-54.21, 0.36, 1.57), (-28.37, 0., 1.83), 89.),
    "swim": ((-56.07, 18.41, 0.611), (-42.19, 17.12, 2.16), 74.),
    "gangway": ((-51.71, -27.82, 3.78), (-40.82, -16.42, 3.03), 85.),
    "climb": ((-49.26, 17.25, 0.978), (-34.86, 17.47, 5.08), 92.),
    "boot": ((-7.87, 30.22, 1.45), (-4.2, 15.61, 3.05), 77.),
    "draft": ((44.18, 30.46, 1.23), (36.01, 15.5, 3.28), 83.),
    "wing": ((47.36, 0.11, 0.866), (2.31, 0.41, 3.84), 90.),
    "top": ((-2.05, 0.09, 139.46), (-2.01, 0.09, 6.71), 49.),
    "pad": ((-54.72, 19.8, 24.7), (-30.14, 0.03, 6.017), 65.),
    "approach": ((-68.82, -6.79, 10.54), (-12.6, -2.482, 7.93), 69.),
    "flight": ((-39.51, 2.79, 7.21), (-11.51, 0., 9.01), 93.),
    "ray": ((-25.69, 3.159, 7.21), (-32.89, 7.582, 6.89), 83.),
    "lift": ((-13.59, 9.81, 13.92), (-33.02, 2.41, 6.81), 74.),
    "supply": ((-27.18, -12.64, 7.21), (-16.82, -7.52, 7.38), 82.),
    "cross": ((2.65, -14.41, 7.21), (2.61, -2.81, 7.56), 83.),
    "aisle": ((-25.82, 13.47, 7.21), (12.65, 12.21, 8.78), 84.),
    "stair": ((-21.16, -12.34, 7.21), (-6.94, -10.21, 10.76), 83.),
    "bay": ((-20.72, -2.87, 7.21), (-3.67, -0.57, 8.49), 92.),
    "inside": ((-8.32, 1.118, 7.21), (9.13, 0.19, 8.13), 99.),
    "reverse": ((14.83, -1.48, 7.21), (-4.89, 0.37, 7.85), 96.),
    "lab": ((5.21, 3.614, 7.21), (11.4, 7.48, 6.79), 79.),
    "auv": ((8.36, -2.13, 7.21), (11.48, -6.71, 6.88), 73.),
    "deck": ((-9.78, -2.84, 12.97), (7.17, 0.65, 13.65), 92.),
    "roof": ((-18.11, 20.21, 22.72), (4.01, 0.41, 13.65), 72.),
    "bridge": ((5.781, -0.386, 12.97), (12.43, 0.163, 12.91), 98.),
    "bridgeaft": ((12.91, 1.08, 12.97), (6.34, -1.43, 12.62), 98.),
    "chart": ((7.51, 1.57, 12.97), (9.71, 3.95, 12.16), 81.),
    "radar": ((7.79, -2.08, 12.97), (9.35, -3.72, 12.32), 71.),
    "helm": ((12.21, -0.23, 12.97), (20.88, 0.58, 10.97), 95.),
    "mast": ((21.45, -10.79, 24.25), (9.39, 0.05, 20.59), 59.),
    "cutter": ((4.31, 26.28, 10.56), (-4.83, 16.32, 7.61), 67.),
    "bows": ((24.33, 2.02, 7.21), (38.78, 0.14, 9.09), 96.),
    "tow": ((37.62, 18.85, 14.72), (28.86, 8.78, 6.85), 74.),
    "salvage": ((59.49, 16.44, 13.89), (32.34, 1.42, 8.91), 67.),
    "probe": ((50.35, -3.51, 9.72), (42.54, 0.08, 8.31), 69.),
    "front": ((61.22, 2.26, 5.15), (33.51, 0., 8.78), 85.),
    "night": ((-64.13, -22.74, 10.95), (-16.12, 0.62, 9.73), 71.),
}


def parked(level):
    import ray_stage as ray
    from trim_stage import parts
    from instrument_stage import State

    def stand(berth):
        x, y, z, angle = berth
        return stage.frame(x, y, z, turn=angle)
    base = stand(ship.FLIGHT)
    suffix = f"_lod{level}" if level else ""
    instance("vtol"+suffix, base)
    for s in ship.SIDES:
        instance("rotor"+suffix, base @ stage.frame(0., s*3.05, 1.89, turn=61.*s))
    for name, pose in parts(State(2)):
        instance(name + (f"_lod{min(level, 2)}" if level else ""), base @ pose)
    base = stand(ship.LAUNCH)
    for name, pose in ray.parts():
        instance(ray.name_at(name, level), base @ pose)


def preview(args):
    shot = args[0] if args else "air"
    width = int(args[1]) if len(args) > 1 else 1120
    samples = int(args[2]) if len(args) > 2 else 4
    level = int(args[3]) if len(args) > 3 and args[3].isdigit() else 0
    twilight = shot == "night" or "dusk" in args
    time = next((float(s.split("=")[1]) for s in args if s.startswith("time=")), 17.49)
    at, aim, angle = VIEWS[shot]
    tag = "helios_" + (f"lod{level}_" if level else "") + shot
    if "loaded" in args:
        tag += "_loaded"
    prepare(tag, width, samples, twilight, 2.13 if shot in ("port", "side", "starboard") else 16/9)
    camera(at, aim, angle)
    for part, where in stage.parts(time):
        name = stage.asset(part, level)
        if "draft" in args:
            key = "fleet_"+name+".rip"
            if not (ship.STAGE/key).exists() and not (ship.ART/key).exists():
                continue
        instance(name, where)
    if "loaded" in args:
        parked(level)
    floor(True)
    pos = np.asarray(at)-np.asarray(aim)
    side = -1. if pos[1] > 0 else 1.
    front = -1. if pos[0] > 0 else 1.
    if twilight:
        sun((0.614, -0.661, -0.12), 1.772, (1., 0.455, 0.197), 0.061)
    else:
        sun((front*0.531, side*0.447, -0.727), 4.12, (1., 0.913, 0.773), 0.067)
    for i, p in enumerate(ship.LAMPS):
        lamp(p, 89. if i < 6 else 42., (1., 0.825, 0.641) if i < 6 else (0.723, 0.897, 1.), 0.37)
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    preview(sys.argv[sys.argv.index("--")+1:])
