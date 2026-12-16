"""Cross-LOD checks for the three original rides' moving trim and its mounts."""

import itertools
from pathlib import Path
import sys

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from check import mesh
from instrument_clearance import surface
from instrument_stage import NAMES, State, apply, frame
from trim_stage import KITE, asset, parts


def cases(kind):
    short = "--short" in sys.argv
    # JACKAL has two dependent pivots. Sweep the entire lift track and both
    # endpoints of the independent foil angle at every point on the track.
    if kind == 0:
        yield State(kind)
        n = 3 if short else 29
        for speed, turn in itertools.product(np.linspace(3.8, 34.2, n), (0., 0.5, 1.)):
            yield State(kind, turn, speed=speed, pitch=-18.*turn)
    else:
        # The independent vanes only rotate. Cover their angular limits
        # and all intermediate values over the accessible travel.
        for t in np.linspace(-1., 1., 3 if short else 49):
            if kind == 1:
                yield State(kind, t, speed=40., pitch=-18.*t)
            else:
                yield State(kind, t, speed=-58.*t, climb=18.*t, pitch=-18.*t)
                yield State(kind, -t, speed=-58.*t, climb=-18.*t, pitch=18.*t)


def pivot(kind, world):
    if kind == 2:
        return (round(float(world[0] / KITE[0])),
                round(float(world[1] / KITE[1])), np.sign(world[1] - np.sign(world[1]) * KITE[1]))
    return np.sign(world[1])


def contacts(poly, m, hit):
    v, f = mesh(poly)
    indices = np.unique([p for p, q in hit])
    local = v[f[indices]]
    return local, apply(m, local.reshape((-1, 3))).reshape((-1, 3, 3))


def test(kind, level, bodies):
    records, anchors = {}, set()
    vehicle = NAMES[kind]
    def report(key, arr):
        if len(arr) > records.get(key, (0,))[0]:
            records[key] = (len(arr), arr.min((0, 1)).round(4), arr.max((0, 1)).round(4))

    count = 0
    base = None
    for st in cases(kind):
        count += 1
        (root, pivot_m), *driven = list(parts(st))
        root = asset(root, level)
        if base is None or kind == 0:
            base = surface(root, pivot_m)
            for i, body in enumerate(bodies):
                hits = base.overlap(body)
                if hits:
                    local, world = contacts(root, pivot_m, hits)
                    anchors = {pivot(kind, v) for v in world.mean(1)}
                    if kind == 0:
                        # Both pins are partially embedded in the fixed lip.
                        report(f"base {i}", world[local[:, :, 0].min(axis=1) > 0.052])
                else:
                    anchors = set()
                if len(anchors) != (8 if kind == 2 else 2):
                    records[f"mounts {i}"] = (len(anchors), "mounted", anchors)
        for part, m in driven:
            key = asset(part, level)
            obj = surface(key, m)
            for i, body in enumerate(bodies):
                hits = obj.overlap(body)
                if hits:
                    report(f"body {i}", contacts(key, m, hits)[1])
            # Axles engage their bearings. The functional surfaces stay clear.
            hits = obj.overlap(base)
            if not hits:
                records["detached"] = (1, part)
            else:
                local, world = contacts(key, m, hits)
                if kind == 0:
                    keep = np.abs(local[:, :, 0]).min(axis=1) > 0.061
                elif kind == 1:
                    keep = local[:, :, 0].max(axis=1) < -0.051
                else:
                    keep = np.abs(local[:, :, 1]).max(axis=1) < 1.149
                report("away from bearings", world[keep])
    print(f"{vehicle} LOD {level} × {count} poses × {len(bodies)} vehicle levels", flush=True)
    for result, msg in records.items():
        print(f"  {result} {msg}", flush=True)
    return bool(records)


def main():
    failures = 0
    for k, name in enumerate(NAMES):
        surfaces = [surface(asset(name, level), frame()) for level in range(4)]
        for level in range(3):
            failures += test(k, level, surfaces)
    assert not failures, failures
    print("Moving surfaces clear at every LOD. All primary carriages meet their sockets.")


if __name__ == "__main__":
    main()
