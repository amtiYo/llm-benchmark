"""Full-resolution interaction tests using Blender's bounding volume tree."""

import struct
import sys
from pathlib import Path

import numpy as np
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import ART, mesh
from ray_stage import LIFT, RUDDER, apply, grip, lever, matrix, mirror, pitch, yaw


def surface(p, f):
    return BVHTree.FromPolygons(p.tolist(), f.tolist(), all_triangles=True)


def glove(side):
    name = "suit_drive_l" if side < 0 else "suit_drive_r"
    data = (ART / (name + ".rip")).read_bytes()
    magic, n, k = struct.unpack_from("<4sII", data)
    assert magic == b"RIP1"
    a = np.frombuffer(data, dtype=[("d", "<12f"), ("c", "u1", 4)], count=n, offset=12)
    return a["d"][:, :3].astype(float), np.frombuffer(data, "u4", offset=12+n*52).reshape((-1, 3))


def test():
    decks = {}
    for name in ("ray", "ray_cabin"):
        v, f = mesh(name)
        decks[name] = surface(v, f)
    shaft, sf = mesh("ray_lever")
    sf = sf[(shaft[sf, 2].min(axis=1) > 0.091)]
    surfaces = 0
    for side in (-1, 1):
        palm, pf = glove(side)
        for k in range(-40, 41):
            turn = k / 40.0
            thrust = -turn * side
            stick = lever(side, turn, thrust)
            hand = grip(side, turn, thrust) @ matrix((-0.080, 0.061*side, 0.0))
            parts = (("control", apply(stick, shaft), sf), ("glove", apply(hand, palm), pf))
            for part, pts, faces in parts:
                tree = surface(pts, faces)
                for name, deck in decks.items():
                    contacts = tree.overlap(deck)
                    if contacts:
                        group = pts[faces[[i for i, j in contacts]]]
                        print("overlap", side, k, part, name, len(contacts),
                              group.min((0, 1)).round(4), group.max((0, 1)).round(4))
                        surfaces += 1
        tail, tf = mesh("ray_rudder")
        # Exclude only the axle that plugs into the fixed fork.
        tf = tf[np.max(abs(tail[tf, 2]), axis=1) < 0.585]
        for k in range(-31, 32):
            q = apply(matrix(mirror(RUDDER, side), yaw(k)), tail)
            overlap = surface(q, tf).overlap(decks["ray"])
            if overlap:
                print("rudder", side, k, len(overlap))
                surfaces += 1
    elevator, ef = mesh("ray_lift")
    # Hinge pins run coaxially through their fixed bearings.
    ef = ef[np.max(abs(np.abs(elevator[ef, 1])-0.804), axis=1) < 0.59]
    for k in range(-30, 31):
        q = apply(matrix(LIFT, pitch(k)), elevator)
        overlap = surface(q, ef).overlap(decks["ray"])
        if overlap:
            print("pitch", k, len(overlap))
            surfaces += 1
    assert not surfaces, surfaces
    print("Both driver gloves and control heads clear the housing across 81 poses.")
    print("Moving vanes clear the fixed brackets, hull and intake cowls.")


if __name__ == "__main__":
    test()
