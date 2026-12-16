"""Run dashboard sightline and motion sweeps on the actual driver meshes."""

import itertools
from functools import lru_cache
import struct
import sys
from pathlib import Path

import numpy as np
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import ART, mesh
import instrument_stage as rig


@lru_cache(maxsize=20)
def geometry(name):
    if not name.startswith("suit_"):
        return mesh(name)
    data = (ART / (name+".rip")).read_bytes()
    magic, n, k = struct.unpack_from("<4sII", data)
    assert magic == b"RIP1"
    a = np.frombuffer(data, dtype=[("d", "<12f"), ("c", "u1", 4)], count=n, offset=12)
    return a["d"][:, :3].astype(float), np.frombuffer(data, "u4", offset=12+n*52).reshape((-1, 3))


def surface(name, pose):
    v, f = geometry(name)
    return BVHTree.FromPolygons(rig.apply(pose, v).tolist(), f.tolist(), all_triangles=True)


def points(k):
    for s, text in ((-1, "hull"), (1, "boost")):
        m = rig.status(k, s)
        scale = rig.STATUS[k]
        yield text+" title", rig.apply(m, np.array([[-0.0014, scale*u, scale*0.071] for u in (-0.066, -0.02, 0.02)]))
        yield text, pixels(m @ rig.frame(y=-0.006, z=-0.002), scale)
    yield "speed", pixels(rig.display(k), rig.SCALE[k])
    if k == 2:
        yield "alt", pixels(rig.display(k, True), rig.SCALE[k])


def pixels(m, scale):
    return rig.apply(m, np.array([(-0.0029, y+(0. if up else v), z+(v if up else 0.))
                     for _, _, y, z, up in rig.segments(scale) for v in (-0.013*scale, 0., 0.013*scale)]))


def sample(tree, origin, q):
    v = q-origin
    return tree.ray_cast(origin, v, np.linalg.norm(v)-0.00008)[0]


def check(k):
    name = rig.NAMES[k]
    eye = np.asarray(rig.EYES[k])
    body = surface(name+"_cabin", rig.matrix())
    panel = dict(points(k))
    faults = {}
    for prop, pts in panel.items():
        bad = [i for i, p in enumerate(pts) if sample(body, eye, p) is not None]
        if bad:
            p = pts[bad[0]]
            print(name, prop, "occluded", len(bad), p.round(4), np.round(sample(body, eye, p), 4))
            faults[prop] = bad
    report, overlap, checked = {}, {}, 0
    sweep = np.linspace(-1., 1., 33)
    if k == 2:
        cases = itertools.product(sweep, (-1., 0., 1.), (-25., 0., 25.))
    elif k == 1:
        cases = itertools.product(sweep, (-1., 0., 1.), (0.,))
    else:
        cases = ((t, t, 0.) for t in sweep)
    for turn, flow, tilt in cases:
        st = rig.State(k, turn, flow, pitch=tilt)
        checked += 1
        moving = list(rig.hands(st))
        if k == 2:
            moving.extend([("panel_stick_l", rig.control(st, -1)), ("panel_stick_r", rig.control(st, 1))])
        else:
            moving.append((name+"_yoke", rig.control(st, 1)))
        if k == 1:
            moving.extend([("panel_trim", rig.trim(s, st)) for s in (-1, 1)])
        targets = [(part, surface(part, m), m) for part, m in moving]
        for part, tree, m in targets:
            contact = tree.overlap(body)
            if contact:
                v, f = geometry(part)
                group = rig.apply(m, v)[f[[i for i, j in contact]]]
                if part.endswith("_yoke"):
                    # Central bosses end inside the base of their column.
                    local = v[f[[i for i, j in contact]]]
                    group = group[local[:, :, 0].max(axis=1) < 0.053]
                elif part.startswith("panel_stick") or part == "panel_trim":
                    # The bearing and its moving axle occupy the same space.
                    local = v[f[[i for i, j in contact]]]
                    group = group[local[:, :, 2].min(axis=1) > 0.038]
                if len(group) > overlap.get(part, (0,))[0]:
                    overlap[part] = (len(group), turn, flow, tilt, group.min((0,1)).round(4), group.max((0,1)).round(4))
            for prop, pts in panel.items():
                bad = sum(sample(tree, eye, p) is not None for p in pts)
                key = (part, prop)
                if bad > report.get(key, (0,))[0]:
                    report[key] = (bad, round(float(turn), 3), flow, tilt)
    print(name, checked, "poses. Fixed occlusions", len(faults))
    for part, result in overlap.items():
        print("  touch", part, result)
    for key, result in report.items():
        print("  blocked", key, result)
    return faults, overlap, report


if __name__ == "__main__":
    failures = 0
    for kind in range(3):
        failures += sum(map(len, check(kind)))
    assert failures == 0, failures
    print("Moving controls, gloves and LED readouts all clear.")
