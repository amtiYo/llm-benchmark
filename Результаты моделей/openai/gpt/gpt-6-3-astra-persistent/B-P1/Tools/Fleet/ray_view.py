"""Blender staging for the rescue craft. Usage in RAY.md."""

import sys
from pathlib import Path

import bpy
import numpy as np

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "Tools" / "Fleet"))
import ray_stage as poses
from fleet_studio import camera, cv, flip, floor, instance, lamp, prepare, sun

folder = root / "Saved" / "Tests" / "Fleet"
art = root / "Content" / "Forge"
args = sys.argv[sys.argv.index("--") + 1 :]
view = args[0] if args else "bow"
width = int(args[1]) if len(args) > 1 else 1200
samples = int(args[2]) if len(args) > 2 else 4
detail = int(args[3]) if len(args) > 3 else 0
sight = {
    "driver": (0.0, -7.0, 98.0), "hands": (0.0, -9.0, 98.0), "dash": (0.0, -28.0, 78.0),
    "bank": (-28.0, -18.0, 98.0), "turn": (0.0, -9.0, 96.0), "down": (8.0, -53.0, 97.0),
    "left": (-89.0, -19.0, 102.0), "right": (95.0, -26.0, 96.0), "back": (177.0, -4.0, 99.0),
}
series = {
    "bow": ((5.64, -5.23, 3.19), (0.01, 0.0, 0.914), 51.0),
    "rear": ((-6.12, 4.82, 2.78), (-0.164, 0.0, 1.017), 52.0),
    "top": ((-0.027, -0.003, 11.02), (0.0, 0.0, 0.921), 55.0),
    "aerial": ((6.263, 8.721, 10.722), (0.04, 0.03, 1.02), 36.0),
    "bridge": ((1.447, -2.043, 3.58), (-0.64, 0.19, 1.25), 67.0),
    "port": ((0.26, -8.13, 1.93), (0.01, 0.0, 1.042), 44.0),
    "starboard": ((0.989, 8.34, 1.396), (0.01, 0.0, 1.043), 44.0),
    "nose": ((6.64, 0.21, 1.357), (0, 0, 1.035), 49.0),
    "chase": ((-7.683, 0, 3.278), (0.4, 0, 0.762), 57.0),
    "tail": ((-6.947, -0.22, 1.808), (0.0, 0, 0.913), 55.0),
    "fan": ((-4.178, 1.352, 2.186), (-1.913, 0.727, 1.591), 72.0),
    "work": ((-2.962, -3.49, 3.051), (-0.364, -0.518, 1.712), 59.0),
    "gear": ((1.633, 3.53, 2.379), (-0.097, 0.371, 0.816), 61.0),
    "floor": ((1.832, 4.571, 0.264), (0.0, 0.418, 0.511), 62.0),
    "jump": ((-5.73, 4.12, 0.496), (-0.17, 0.0, 2.483), 57.0),
    "twilight": ((-4.924, -4.815, 1.531), (-0.064, 0.0, 1.212), 55.0),
    "beach": ((5.281, 4.594, 1.427), (-0.01, 0.0, 0.953), 58.0),
    "water": ((-4.319, -5.569, 2.049), (-0.217, 0.0, 1.083), 56.0),
    "sea": ((5.502, -4.457, 1.481), (-0.017, 0, 1.077), 56.0),
    "scar": ((-4.221, -5.803, 2.841), (-0.241, 0, 0.752), 55.0),
    "burn": ((5.472, 4.644, 2.749), (-0.025, 0, 0.737), 56.0),
    "list": ((-5.17, 5.547, 1.749), (-0.074, 0, 0.623), 56.0),
    "flood": ((4.87, -5.043, 2.642), (0.09, 0.0, 0.457), 56.0),
    "settle": ((0.38, 7.409, 1.354), (0.08, 0.0, 0.603), 46.0),
    "torn": ((-0.09, 0.01, 8.715), (0.0, 0.0, 0.46), 48.0),
    "fin": ((0.178, -1.623, 0.399), (0.0, 0.0, 0.0), 64.0),
    "impeller": ((-1.977, 0.494, 0.358), (0.0, 0.0, 0.0), 69.0),
}
cockpit = view in sight
if cockpit:
    yaw, pitch, angle = sight[view]
    at = np.array(poses.EYE)
    sightline = poses.yaw(yaw) @ poses.pitch(pitch) @ np.array((1., 0., 0.))
    aim = at + sightline
else:
    at, aim, angle = series[view]

tag = "ray" + (f"_lod{detail}" if detail else "")
prepare(f"{tag}_{view}", width, samples, view == "twilight")
camera(at, aim, angle)


def place(part, where):
    return instance(poses.name_at(part, detail), base @ where)


base = poses.matrix()
boost = view in ("jump", "twilight", "bank", "turn", "water")
flow = 0.865 if cockpit or boost else 0.0
steer = 0.926 if view in ("turn", "jump") else -0.844 if view in ("water", "bank") else 0.0
lift = 1.0 if view == "jump" else 0.0
if len(args) > 4:
    steer = float(args[4])
if len(args) > 5:
    flow = float(args[5])
if view == "jump":
    base = poses.matrix((0.0, 0.0, 1.287), poses.roll(10.0) @ poses.pitch(7.3)) @ poses.mount(lift)
if view in ("scar", "burn", "list", "flood", "settle", "torn"):
    if view == "flood":
        import json
        src = folder / "fleet_ray.json"
        if not src.exists():
            src = art / src.name
        base[2, 3] -= json.loads(src.read_text())["fleet_ray_scar"]["waterline"]
    place("ray_scar", poses.matrix())
elif view in ("fin", "impeller"):
    place("ray_" + view, poses.matrix())
else:
    for name, pose in poses.parts(steer, flow, 17.0, lift, 31.935, 0.694, cockpit, boost):
        place(name, pose)
if view in ("hands", "turn", "bank", "down"):
    for s in (-1, 1):
        palm = (0.080, -0.061*s, 0.0)
        hand = poses.grip(s, steer, flow) @ poses.matrix(-np.array(palm))
        place("suit_drive_l" if s < 0 else "suit_drive_r", hand)
        wrist = hand[:3, 3]
        delta = wrist - (np.array(poses.EYE) + (-0.11, 0.352*s, -0.529))
        rotation = cv(delta).to_track_quat("X", "Z").to_matrix()
        rotation = flip[:3, :3] @ np.asarray(rotation) @ flip[:3, :3]
        place("suit_arm_l" if s < 0 else "suit_arm_r", poses.matrix(wrist, rotation, (0.77, 1.0, 1.0)))
if view not in ("impeller", "fin"):
    floor(view in ("driver", "hands", "water", "sea", "jump", "flood", "turn", "twilight"))
if view == "twilight":
    sun((-0.31, 0.74, -0.133), 1.79, (1.0, 0.492, 0.217), 0.034)
    for s in (-1, 1):
        lamp((-2.234, s*0.804, 1.554), 1.163, (0.12, 0.876, 1.0), 0.578)
else:
    sun((-0.443 if at[0] > -2.746 else 0.473, (-0.48 if at[1] > 0 else 0.48), -0.704),
        4.15, (1.0, 0.923, 0.807), 0.069)
bpy.ops.render.render(write_still=True)
