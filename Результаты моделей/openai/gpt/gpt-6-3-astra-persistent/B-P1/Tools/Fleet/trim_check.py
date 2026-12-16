"""Cross-check exterior trim poses, dimensions, costs and visual LOD transitions."""

from collections import Counter
import itertools
from math import cos, sin
import sys

import numpy as np
from check import SCRATCH, mesh, source
from instrument_check import parity, publish
from instrument_stage import NAMES, SPEED, State, apply, frame
from trim_stage import ARM, RIG, asset, parts


def geometry(state, level, distance=0.):
    vertices, faces = [], []
    for stem, pose in parts(state, distance**2):
        v, f = mesh(asset(stem, level))
        faces.append(f + sum(map(len, vertices)))
        vertices.append(apply(pose, v))
    v, f = np.concatenate(vertices), np.concatenate(faces)
    return v, f


def files():
    amount = 0
    for name in RIG:
        counts = []
        for level in range(3):
            key = asset(name, level)
            counts.append(len(mesh(key)[1]))
            amount += source(key+".rip").stat().st_size
        assert counts[0] > counts[1] > counts[2], (name, counts)
        print(f"{name:18s} {counts}")
    assert amount < 900000, amount
    print(f"{len(RIG)*3} meshes, {amount:,} bytes")
    for k, name in enumerate(NAMES):
        delta = [len(geometry(State(k), level)[1]) for level in range(3)]
        batch = Counter(n for n, m in parts(State(k)))
        assert len(batch) == 2 and sum(batch.values()) == (2, 3, 5)[k]
        assert all(t <= b for t, b in zip(delta, (3000, 480, 200))), (name, delta)
        print(f"{name:8s} {sum(batch.values())} parts in {len(batch)} batches, triangles {delta}")


def motion():
    rotor_floor = min(mesh(asset("rotor", i))[0][:, 2].min() for i in range(4)) + 1.89
    wheel_top = max(np.linalg.norm(mesh(asset("wheel", i))[0][:, ::2], axis=1).max() for i in range(4)) + 0.49
    for k, name in enumerate(NAMES):
        v = mesh(name)[0]
        lo, hi = v.min(0), v.max(0)
        min_gap = 100.
        for i in range(257):
            state = State(k, 1.29*sin(2.189*i), speed=106.*cos(i*0.882), pitch=31.*sin(i*1.713), climb=33.*cos(i*1.17))
            active = list(parts(state))
            if k == 0:
                arm, wing = (pose for _, pose in active)
                assert np.allclose((arm @ frame(ARM))[:3, 3], wing[:3, 3])
            # Compare anchor points against frames rather than Euler angle
            # interpolation. This also checks the handedness at full throw.
            for stem, pose in active:
                basis = pose[:3, :3]
                assert np.allclose(basis.T @ basis, np.eye(3)) and np.linalg.det(basis) > 0.99999
            for level in range(3):
                pts, _ = geometry(state, level)
                assert np.all(pts >= lo) and np.all(pts <= hi), (name, level, pts.min(0), pts.max(0))
                if k == 0:
                    min_gap = min(min_gap, pts[:, 2].min() - wheel_top)
                if k == 2:
                    min_gap = min(min_gap, rotor_floor - pts[:, 2].max())
        print(f"{name} articulated envelope inside original body bounds over 771 poses")
        if k != 1:
            assert min_gap > 0.12, (name, min_gap)
            print(f"  Minimum vertical separation from the spin volume {min_gap*1000:.1f} mm")


def continuity(k):
    from silhouettes import assembly, mask

    views = list(itertools.product(range(0, 181, 30), (1, 25, -25))) + [(68, 84)]
    name = NAMES[k]
    states = (State(k), State(k, 1., speed=SPEED[k], pitch=-17.5, climb=14.))
    for level, distance in ((1, 24.), (2, 52.), (3, 110.)):
        # Only the trim toggles detail in this comparison. The same vehicle
        # and rotor or wheel silhouette occludes it before and after the switch.
        body = assembly(name, min(level, 2))
        center = 0.5*(body[0].min(axis=0)+body[0].max(axis=0))
        scale = 720./distance
        px = int(2.1*scale*np.linalg.norm(body[0] - center, axis=1).max()+16)
        ss = 4 if level == 1 else 8
        variants = [[geometry(st, i, 109.99 if level == 3 else distance) if i < 3 else None
                     for i in (level-1, level)] for st in states]
        delta = []
        for view in views:
            base = mask(*body, view, px, scale, center, ss)
            for pair in variants:
                cover = []
                for item in pair:
                    if item is None:
                        cover.append(base)
                    else:
                        v, f = item
                        if k == 1:
                            f = f[v[f, 2].max(axis=1) > 0.]
                            v[:, 2] = np.maximum(0., v[:, 2])
                        cover.append(np.maximum(base, mask(v, f, view, px, scale, center, ss)))
                changed = np.abs(cover[1]-cover[0]).sum()
                delta.append((changed/cover[0].sum(), changed))
        frac, area = np.array(delta).T
        print(f"{name} at {distance:g} m, mean silhouette change {frac.mean():.2%}, peak {frac.max():.2%}, "
              f"largest projected change {area.max():.1f} px")
        assert frac.mean() < 0.004 and frac.max() < 0.013, (name, level, frac.mean())
        if level == 3:
            assert area.max() < 6., (name, area.max())


def main():
    SCRATCH.mkdir(parents=True, exist_ok=True)
    files()
    parity(trim=True)
    motion()
    for k in range(3):
        continuity(k)
    if "--publish" in sys.argv:
        publish(trim=True)


if __name__ == "__main__":
    main()
