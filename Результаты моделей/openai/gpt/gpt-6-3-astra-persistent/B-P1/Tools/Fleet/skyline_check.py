"""Offline mechanical, traversal, geometry and LOD checks for SKYLINE.

Run with --preview to use staged files from Saved/Tests/Fleet. --duplicates
enables the coincident, same-facing triangle scan in the common RIP reader.
"""

import json
import sys
from functools import lru_cache
from itertools import pairwise, product

import numpy as np
import skyline_stage as p
from check import Layout, clip_z, intersects_disk, mesh, ray_distance, source
from dart_stage import apply
from silhouettes import mask


def binary():
    count = 0
    size = 0
    for part, maximum in p.DETAIL.items():
        scores = []
        for lod in range(maximum + 1):
            name = p.name_at(part, lod)
            vertices, triangles = mesh(name)
            assert len(np.unique(triangles)) == len(vertices), ("unused vertices", name)
            scores.append(len(triangles))
            count += 1
            size += source(name + ".rip").stat().st_size
        assert all(lo < hi for hi, lo in pairwise(scores)), (part, scores)
        print(part, tuple(scores))
    assert count == 27
    print(f"{count} meshes, {size / 1048576:.2f} MiB in RIP1")
    return json.loads(source("skyline.json").read_text())["fleet_skyline_terminal"]


def combine(parts, lod):
    vs, fs = [], []
    offset = 0
    for name, q in parts:
        v, f = mesh(p.name_at(name, lod))
        vs.append(apply(q, v))
        fs.append(f + offset)
        offset += len(v)
    return np.concatenate(vs), np.concatenate(fs)


@lru_cache(maxsize=8)
def assembly(station, lod):
    parts = p.station(2.56) if station else p.car(8.0, 1.723, 34.0, 0.0, 1.3, -1.7)
    v, f = combine(parts, lod)
    if station:
        f = f[v[f, 2].max(1) > 0.0]
        v[:, 2] = np.maximum(0.0, v[:, 2])
    return v, f


def check_pier_routes(data):
    layout = Layout("skyline_terminal", data)
    assert np.allclose(data["boarding"], [[0.0, y, p.D] for y in (0.0, -p.OUTSIDE, p.OUTSIDE)])
    assert np.allclose(data["cable"], [p.side(p.CONTACT, s) for s in (-1, 1)])
    assert np.allclose(data["drive"], [p.side(p.DRIVE, s) for s in (-1, 1)])
    assert np.allclose(data["floor"], [[0.0, s * p.TRACK, p.D] for s in (-1, 1)])
    assert np.allclose(data["eye"], p.EYE)
    keys = ("access", "boarding", "cable", "drive", "loot")
    assert [len(data[k]) for k in keys] == [3, 3, 2, 2, 6]
    for route in data["access"]:
        assert np.isclose(route[0][2], 0.24)
        layout.walk(route)
        layout.walk([route[-1], [p.DECK_END - 0.12, route[-1][1], p.D]])
    for at in data["loot"] + data["boarding"]:
        layout.stand(np.array(at))
    for sign in (-1, 1):
        # Both channels at grade are traversable under a berthed cabin.
        y = sign * p.TRACK
        path = [np.array([x, y, 0.0]) for x in (-10.64, 6.37)]
        nearby = layout.nearby(*path)
        for q in np.linspace(*path, 111):
            layout.mesh_clearance(nearby, q)
            hazard = (layout.xy_distance(q) < 0.343) & (layout.top > 0.39) & (layout.base < 1.79)
            assert not hazard.any(), ("ground channel", sign, q)
        # A temporary, level car floor links the two walkable piers. Check
        # actual render triangles, including the moving panels, for clearance.
        floor = [0.0, y, p.D - 0.144, 3.638, 2.708, 0.288, 0.0]
        shadow = Layout("skyline_terminal", dict(data, boxes=data["boxes"] + [floor]))
        v, f = combine(p.car(opening=1.0, glass=True), 0)
        tri = v[f] + p.side(p.CONTACT, sign)
        shadow.tri = np.concatenate((shadow.tri, tri))
        shadow.lo = shadow.tri.min(1)
        shadow.hi = shadow.tri.max(1)
        shadow.stand(np.array([0.0, y, p.D]))
        for x in (-0.247, 0.0, 0.247):
            shadow.walk([[x, 0.0, p.D], [x, y, p.D], [x, sign * p.OUTSIDE, p.D]])
    print(f"{len(data['boxes'])} colliders. Both lanes, all boarding piers, exits, loot and headroom verified.")


def no_triangle_in_box(tri, lo, hi, label):
    """Clip candidates against all six planes of the swept opening."""
    index = (tri.min(1) < hi).all(1) & (tri.max(1) > lo).all(1)
    for face in tri[index]:
        poly = list(face)
        for axis in range(3):
            cyc = [(axis + 1) % 3, (axis + 2) % 3, axis]
            inv = np.argsort(cyc)
            poly = [q[cyc] for q in poly]
            poly = clip_z(clip_z(poly, lo[axis], 1.0), hi[axis], -1.0)
            poly = [q[inv] for q in poly]
            if not poly:
                break
        assert not poly, (label, "triangle in swept volume", np.round(face, 5))


def dock_clearance(data):
    for lod in range(4):
        v, f = assembly(True, lod)
        assert np.linalg.norm(v[:, :2], axis=1).max() < 12.22
        assert v[:, 0].min() > -10.24 and v[:, 0].max() < 5.49 and np.abs(v[:, 1]).max() < 6.94
        assert v[:, 2].max() < 12.71
        tri = v[f]
        for s in (-1, 1):
            y = p.TRACK * s
            # The fixed inner length of rope is allowed inside the trolley.
            fixed = ((abs(tri[:, :, 1] - y) < 0.048) & (abs(tri[:, :, 2] - p.HEIGHT) < 0.048)).all(1)
            static = tri[~fixed]
            swept = ((-1.897, 1.405, 2.011, 5.984), (-1.543, 0.861, 5.92, 8.802), (-1.248, 0.47, 8.712, 10.621))
            for x, width, bottom, top in swept:
                no_triangle_in_box(static, np.array([x, y - width, bottom]), np.array([5.64, y + width, top]), (s, lod))
            for opening in (0.0, 0.43, 1.0):
                vc, _ = combine(p.car(opening=opening), lod)
                z = vc[:, 2] + p.HEIGHT
                occupied = np.zeros(len(vc), bool)
                for x, width, bottom, top in swept:
                    occupied |= (vc[:, 0] > x) & (abs(vc[:, 1]) < width) & (z > bottom) & (z < top)
                assert occupied.all(), (lod, s, "outside swept envelope", vc[~occupied][:3])
    print("Both full-length swept berth apertures remain clear at all four LODs.")


def clearance_tube(tri, radius, label):
    """Test the continuous cable swept along the local X axis."""
    # Include triangles crossing the origin, even without vertices in range.
    use = (tri[:, :, 1:].min(1) < radius).all(1) & (tri[:, :, 1:].max(1) > -radius).all(1)
    for face in tri[use]:
        assert not intersects_disk(face[:, [1, 2, 0]], radius), (label, "inside cable", face)


def rolling_gap(vertices, faces, height):
    """Closest point on every edge of the revolved axial profile."""
    radius = np.linalg.norm(vertices[:, [0, 2]], axis=1)
    profile = np.stack((vertices[:, 1], height - radius), axis=1)[faces]
    tangent = np.roll(profile, 1, axis=1) - profile
    along = -np.sum(profile * tangent, axis=2) / np.maximum(1.0e-16, np.sum(tangent**2, axis=2))
    contact = profile + np.clip(along, 0.0, 1.0)[:, :, None] * tangent
    return np.linalg.norm(contact, axis=2).min()


def mechanism():
    for slope, swing, sway in product((-34.0, 0.0, 34.0), (-9.0, 0.0, 9.0), (-6.0, 0.0, 6.0)):
        car = p.cabin(slope, 0.0, swing, sway)
        pin = p.pitch(slope) @ p.PIN
        assert np.allclose(apply(car, np.array(p.HOOK)), pin)
        v, f = mesh("skyline_car")
        high = f[v[f, 2].max(1) > 4.0]
        vertices = apply(car, v) @ p.pitch(slope)
        clearance_tube(vertices[high], 0.046, (slope, swing, sway))
        assert np.allclose(p.cabin(slope, 1.0, swing, sway), p.cabin(slope))
    for lod in range(4):
        vt, ft = mesh(p.name_at("skyline_trolley", lod))
        clearance_tube(vt[ft], 0.045, ("trolley", lod))
        v, f = mesh(p.name_at("skyline_wheel", lod))
        gap = rolling_gap(v, f, p.AXLE[2])
        assert np.isclose(gap, 0.046, atol=0.003), (lod, gap)
        for angle in np.linspace(0.0, 55.0, 27):
            vv = v @ p.pitch(angle).T + p.AXLE
            clearance_tube(vv[f], 0.043, ("wheel rim", lod, angle))
        v, f = mesh(p.name_at("skyline_drive", lod))
        r = np.linalg.norm(v[:, [0, 2]], axis=1)
        assert r.max() < 1.49 and np.max(np.abs(v[:, 1])) < 0.25
        if lod < 2:
            wire = rolling_gap(v, f, 1.45)
            assert abs(wire - 0.046) < 0.004
    print("Swept cable, pendulum pivot, drum and moving wheel clearances verified.")


def rider():
    eye = np.array(p.EYE)
    v, f = combine(p.car(opening=0.0), 0)
    tri = v[f] + [0.0, 0.0, 7.2]
    targets = []
    for end in (-1, 1):
        for x in (-0.511, 0.0, 0.511):
            for z in (1.027, 1.446, 1.794):
                targets.append([x, end * 1.35, z])
        for y in (-0.795, 0.0, 0.795):
            for z in (1.065, 1.476, 1.914):
                targets.append([1.727 * end, y, z])
    targets.extend([x, y, -0.038] for x, y in product((-0.819, -0.447, 0.0, 0.447, 0.819), (-0.708, 0.0, 0.708)))
    for point in targets:
        assert np.isinf(ray_distance(tri, eye, np.array(point) - eye)), ("obstructed passenger view", point)
    pane, fp = mesh("skyline_glass")
    assert abs(ray_distance(pane[fp], eye, np.array([0.0, 0.0, -1.0])) - 1.608) < 0.002
    for sign in (-1, 1):
        assert np.isfinite(ray_distance(pane[fp], eye, np.array([sign, 0.0, 0.0])))
    # At zero the digits are 000. At speed the luminous strokes float
    # exactly 4 mm over the printed masks and never occlude the key prompt.
    for speed, progress, reading in ((0.0, 0.0, "000"), (36.0, 0.99, "130"), (-19.1, 1.0, "069")):
        rows = list(p.instruments(np.identity(4), speed, progress))
        assert len(rows) == 44
        for num, end in enumerate((-1, 1)):
            pose = p.matrix(r=p.yaw(0.0 if end > 0 else 180.0)) @ p.matrix(p.DISPLAY, p.pitch(19.0))
            inv = np.linalg.inv(pose)
            for i, ch in enumerate(reading):
                sample = rows[num * 22 + i * 7 : num * 22 + i * 7 + 7]
                bits = sum(1 << j for j, (part, q) in enumerate(sample) if (inv @ q)[0, 3] < 0.0)
                assert bits == (63, 6, 91, 79, 102, 109, 125, 7, 127, 111)[int(ch)]
                for part, q in sample:
                    if (inv @ q)[0, 3] < 0.0:
                        to = q[:3, 3] - eye
                        assert ray_distance(tri, eye, to) > 1.0, ("unreadable LCD", ch, q)
            at = inv @ rows[num * 22 + 21][1]
            assert np.isclose(at[1, 3], 0.106 + 0.505 * progress)
    print(f"{len(targets)} exterior sightlines, the glass floor and both live panels verified.")


def survey():
    for station in (False, True):
        kind = "terminal" if station else "gondola"
        loads = [len(assembly(station, lod)[1]) for lod in range(4)]
        print(kind, "combined triangles", loads)
        assert loads[0] < (72000 if station else 32000)
        assert loads[-1] < (2200 if station else 950)
        for lod in (1, 2, 3):
            old, new = assembly(station, lod - 1), assembly(station, lod)
            pivot = (old[0].min(0) + old[0].max(0)) * 0.5
            size = np.linalg.norm(old[0] - pivot, axis=1).max() * 2.0
            px = (171, 59, 20)[lod - 1]
            ss = (4, 8, 16)[lod - 1]
            moments = []
            views = [(y, h) for h in (1, 24, 53) for y in range(0, 181, 30)] + [(0, 86)]
            for view in views:
                left, right = (mask(v, f, view, px + 12, px / size, pivot, ss) for v, f in (old, new))
                moments.append((right.sum() / left.sum() - 1.0, abs(left - right).sum() / left.sum()))
            area, delta = np.array(moments).T
            worst = np.argmax(abs(area))
            print(
                f"  LOD{lod}, largest area change {area[worst]:+.2%} at {views[worst]}, mean delta {delta.mean():.2%}"
            )
            assert abs(area[worst]) < 0.095 and delta.mean() < 0.112, (kind, lod, area, delta)


if __name__ == "__main__":
    manifest = binary()
    check_pier_routes(manifest)
    dock_clearance(manifest)
    mechanism()
    rider()
    if "--fast" not in sys.argv:
        survey()
