"""First-person dashboard review. See INSTRUMENTS.md."""

import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import instrument_stage as rig
from fleet_studio import camera, cv, flip, floor, instance, lamp, prepare, sun


def view(argv):
    name = argv[0] if argv else "vtol"
    kind = rig.NAMES.index(name)
    shot = argv[1] if len(argv) > 1 else "seat"
    width = int(argv[2]) if len(argv) > 2 else 1200
    samples = int(argv[3]) if len(argv) > 3 else 4
    lens = (94., 99., 101.)[kind]
    eye = np.asarray(rig.EYES[kind])
    look, tilt, aspect = 0., -10., 16/9
    steer, flow, bank, att = 0.0, 0.65, 0., 0.
    charge, hull, speed, alt = 0.68, 0.94, rig.SPEED[kind]*0.79, 163.6
    climb = 2.
    boost = shot in ("turn", "bank", "low", "dusk")
    if shot == "rise":
        tilt = -8.
    if shot == "seat":
        tilt = -13.
    if shot == "lap":
        tilt = -62.
    if shot == "detail":
        tilt = (-28., -28., -36.)[kind]
        lens = (73., 87., 89.)[kind]
    if shot == "gauges":
        tilt = (-30., -30., -35.)[kind]
        lens = 46.
    if shot in ("port", "starboard"):
        look = 37. if shot == "starboard" else -37.
        tilt, lens = -29., 69.
    if shot == "bank":
        steer, flow, bank, att, climb = 1., 1., 31., 18., 15.
        tilt = -18.
    if shot == "turn":
        steer, flow, bank, att, climb = -1., 1., -26., -13., -12.
        tilt = -13.
    if shot == "low":
        tilt, charge, hull, speed, alt = -16., 0.093, 0.223, 4.055, 9.83
    if shot == "wide":
        tilt, aspect = -8., 21/9
    if shot == "mac":
        tilt, aspect = -13., 16/10
    if len(argv) > 4:
        steer = float(argv[4])
    if len(argv) > 5:
        tilt = float(argv[5])
    if len(argv) > 6:
        lens = float(argv[6])
    heading = 148.7 if shot == "bank" else -38. if shot == "turn" else 0.
    state = rig.State(kind, steer, flow, speed, charge, hull, att, bank, climb, alt, boost, heading)
    prepare("instrument_"+name+"_"+shot, width, samples, shot == "dusk", aspect)
    aim = eye + rig.yaw(look) @ rig.pitch(tilt) @ np.array([1., 0., 0.])
    cam = camera(eye, aim, lens)
    for part, pose in rig.parts(state):
        instance(part, pose)
    if kind == 2:
        for s in (-1, 1):
            instance("rotor", rig.frame(0., 3.05*s, 1.89, turn=17.*s))
    if kind == 0:
        for s in (-1, 1):
            instance("wheel", rig.frame(1.52, s*0.95, 0.49, turn=26.*steer+(180. if s<0 else 0.)))
    if shot not in ("gauges", "detail"):
        for (hand, transform), s in zip(rig.hands(state), (-1, 1)):
            instance(hand, transform)
            wrist = transform[:3, 3]
            elbow = eye + (-0.147, 0.374*s, -0.544)
            rotation = cv(wrist-elbow).to_track_quat("X", "Z").to_matrix()
            basis = flip[:3, :3] @ np.asarray(rotation) @ flip[:3, :3]
            instance("suit_arm_l" if s < 0 else "suit_arm_r", rig.matrix(wrist, basis, (0.778, 1., 1.)))
    floor(kind != 0)
    if kind == 2:
        # Rotate the entire flight deck, including the camera and hands.
        # A long, level sea horizon makes the bank cue easy to compare.
        air = Matrix(flip @ rig.frame(tilt=att, bank=bank) @ flip)
        sea = bpy.context.object
        sea.location.z -= alt
        sea.data.transform(Matrix.Scale(10., 4))
        cam.data.clip_end = 24500.
        bpy.context.view_layer.update()
        for obj in bpy.context.scene.objects:
            if obj != sea:
                obj.matrix_world = air @ obj.matrix_world
    if shot == "dusk":
        sun((-0.31, 0.74, -0.133), 1.79, (1.0, 0.492, 0.217), 0.034)
    else:
        sun((-0.45, 0.49, -0.703), 4.15, (1.0, 0.923, 0.807), 0.069)
    light = eye + (0.076, 0., 0.082)
    if kind == 2:
        light = rig.apply(rig.frame(tilt=att, bank=bank), light)
    lamp(light, 0.632, (0.681, 0.844, 1.0), 0.179)
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    view(sys.argv[sys.argv.index("--")+1:])
