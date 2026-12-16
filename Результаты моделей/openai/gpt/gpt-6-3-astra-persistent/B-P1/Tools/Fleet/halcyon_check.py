"""Geometry, moving clearances, transfer alignment and LOD tests for HALCYON."""

import struct
import sys
from functools import lru_cache
from itertools import combinations, pairwise

import numpy as np
from check import ART, clip_z, intersects_disk, mesh, ray_distance, source
from dart_stage import apply, pitch
from halcyon_stage import (
    AFT,
    DETAILS,
    FRONT,
    LAMP,
    RELEASE,
    ROTOR,
    cargo,
    flight,
    mirror,
    name_at,
    parts,
    projector,
    pulse,
)
from silhouettes import mask


@lru_cache(maxsize=1)
def crate():
    """Only take bounds and the supporting surface from the existing pickup."""
    raw = (ART / "town_chest.rip").read_bytes()
    _, nv, nf = struct.unpack_from("<4sII", raw)
    a = np.frombuffer(raw, count=nv * 13, offset=12, dtype="<f4").reshape(nv, 13)
    f = np.frombuffer(raw, dtype="<u4", offset=12 + 52 * nv).reshape(nf, 3)
    return a[:, :3], f


def data():
    budget = np.zeros(4, dtype=int)
    total = 0
    count = 0
    copies = {name: 0 for name in DETAILS}
    for name, _ in parts():
        if name in DETAILS:
            copies[name] += 1
    for name, levels in DETAILS.items():
        numbers = []
        for level in range(levels + 1):
            ident = name_at(name, level)
            _, fs = mesh(ident)
            numbers.append(len(fs))
            total += source(ident + ".rip").stat().st_size
            count += 1
        assert all(a > b for a, b in pairwise(numbers)), (name, numbers)
        budget += copies[name] * np.array([numbers[min(i, levels)] for i in range(4)])
        print(f"{name:20s} x{copies[name]}", numbers)
    print(f"{count} files, {total:,} bytes. Assembled triangles excluding the existing pickup", budget, flush=True)
    assert np.all(budget < [56000, 19000, 6700, 2400]), budget


def disk_hit(tris, radius, lo, hi):
    """Clip candidates to a plane-parallel slab before radial testing."""
    corner = np.array([radius, radius, hi])
    lower = np.array([-radius, -radius, lo])
    possible = tris[(tris.min(1) <= corner).all(1) & (tris.max(1) >= lower).all(1)]
    for triangle in possible:
        poly = clip_z(clip_z(list(triangle), hi, -1), lo, 1)
        if poly and intersects_disk(poly, radius):
            return triangle
    return None


def blades():
    # The disc clearance includes axial pitch, blade camber and loaded tips.
    # An additional 9 cm covers the change in tilt between 1 degree samples.
    radius = 6.9
    lo = -0.408
    hi = 0.751
    max_radius = 0.0
    for lod in range(4):
        root_start = np.inf
        for name in ("halcyon_left", "halcyon_right"):
            v, _ = mesh(name_at(name, lod))
            r = np.linalg.norm(v[:, 1:], axis=1)
            assert np.max(r) < radius - 0.09
            assert np.min(v[:, 0]) >= lo + 0.067 and np.max(v[:, 0]) <= hi - 0.09
            max_radius = max(max_radius, np.max(r))
            # The drive shaft enters the spinner. Blades and pitch links must
            # clear the rotating-pod shoulder throughout the full revolution.
            root_start = min(root_start, np.min(v[:, 0]) + ROTOR[0])
        pod, fs = mesh(name_at("halcyon_pod", lod))
        # Clip through the entire mount. Only the narrow central drive
        # shaft can reach the spinner, with 4 cm added axial clearance.
        for tri in pod[fs]:
            if np.max(tri[:, 0]) < root_start - 0.04:
                continue
            cut = clip_z(list(tri[:, [1, 2, 0]]), root_start - 0.04, 1.0)
            if cut:
                assert np.max(np.linalg.norm(np.array(cut)[:, :2], axis=1)) < 0.46, ("prop hub", lod, cut)
        verts, faces = mesh(name_at("halcyon", lod))
        for p in (FRONT, AFT):
            for side in (-1, 1):
                center = mirror(p, side)
                q = verts.astype(float) - center
                # Cull faces outside a box enclosing every tilted disc.
                f = q[faces]
                extent = np.array([8.11, 6.93, 8.11])
                f = f[(f.min(1) <= extent).all(1) & (f.max(1) >= -extent).all(1)]
                for angle in range(16, 72):
                    local = f @ pitch(angle) - ROTOR
                    hit = disk_hit(local[:, :, [1, 2, 0]], radius, lo, hi)
                    assert hit is None, ("disc intersection", side, p, lod, angle, hit)
    centers = [np.array(mirror(p, s)) for p in (FRONT, AFT) for s in (-1, 1)]
    spacing = min(np.linalg.norm(a - b) for a, b in combinations(centers, 2))
    bound = np.hypot(radius, ROTOR[0] + hi)
    assert spacing > 2.0 * bound
    print(
        f"Four swept rotor discs clear at 16–71 degrees. Radius {max_radius:.3f} m. "
        f"Minimum pivot spacing {spacing:.2f} m, expanded sweep diameter {2 * bound:.2f} m.",
        flush=True,
    )


def control():
    for t in np.arange(-8.0, 6.1, 0.125):
        for bank in (-38.0, 0.0, 38.0):
            for name, m in flight(t, 5.0 + t, bank):
                assert np.isclose(np.linalg.det(m[:3, :3]), 1.0)
                if name == "halcyon_pod":
                    tilt = np.degrees(np.arcsin(m[2, 0]))
                    assert 16.9 <= tilt <= 70.1
                elif name == "halcyon_flap":
                    q = apply(m, mesh(name)[0])
                    q[:, 1] = abs(q[:, 1])
                    assert q[:, 1].min() > 5.348 and q[:, 1].max() < 11.608
                    assert q[:, 0].max() < -11.54
                    # Even at maximum upward deflection, the trailing flap
                    # remains entirely behind the aft rotor plane.
                    for angle in (16.0, 71.0):
                        assert np.max(((q - AFT) @ pitch(angle))[:, 0]) < 0.0
    shell, indices = mesh("halcyon")
    static = shell[indices].astype(float)
    for x in (-900.0, -220.0, -69.0, 13.05, 90.0, 280.0, 900.0):
        for y in (-163.0, 0.0, 163.0):
            dest = np.array([x, y, -161.4])
            lamp = projector(dest)
            vector = lamp[:3, 0]
            assert vector[2] < -0.308
            origin = lamp[:3, 3] + vector * 0.81
            assert np.isinf(ray_distance(static, origin, vector)), ("lamp obstruction", dest)
            towards = dest - LAMP
            direction = towards / np.linalg.norm(towards)
            if direction[2] < -0.311:
                assert np.allclose(vector, direction)
    for t in np.arange(0.0, 3.36, 0.018):
        a, b = pulse(t), pulse(t + 0.84)
        assert 0.079 <= a <= 1.001 and min(a, b) < 0.091
    print("Flap travel, pod limits, alternating beacon pulses and searchlight tracking passed.", flush=True)


def cargo_check():
    pickup = crate()[0]
    for level in range(4):
        hull, faces = mesh(name_at("halcyon", level))
        # Verify the static portal through the entire keel.
        near = hull[faces]
        box_min = np.array([-1.0, -0.711, -7.2])
        box_max = np.array([1.0, 0.711, -0.70])
        conflict = (near.min(1) < box_max).all(1) & (near.max(1) > box_min).all(1)
        assert not conflict.any(), ("cargo portal", level, near[conflict][:2])
        for t in np.linspace(-3.31, 3.3, 273):
            state = list(cargo(t))
            panels = [apply(m, mesh(name_at(name, level))[0]) for name, m in state[:2]]
            if len(state) == 2:
                assert t <= -3.2 or t >= 3.19
                continue
            hoist = apply(state[2][1], mesh(name_at(state[2][0], level))[0])
            cable = apply(state[3][1], mesh(state[3][0])[0])
            assert np.isclose(cable[:, 2].max(), 0.89)
            assert np.isclose(cable[:, 2].min(), state[2][1][2, 3] + 0.18)
            assert hoist[:, 2].min() <= cable[:, 2].min() < hoist[:, 2].max()
            assert (len(state) == 5) == (t < 0.0)
            payloads = [hoist, cable]
            if t < 0.0:
                cache = apply(state[4][1], pickup)
                payloads.append(cache)
                # The cradle lip frames the top edges of the real supply case.
                gap = hoist[(abs(hoist[:, 1]) < 0.443) & (abs(hoist[:, 0]) < 0.761), 2].min() - cache[:, 2].max()
                assert gap > -0.02, ("sling penetration", gap)
            for door, side in zip(panels, (-1, 1)):
                assert np.min(door[:, 1] * side) > 0.023
                for payload in payloads:
                    if door[:, 2].max() >= payload[:, 2].min():
                        assert np.min(door[:, 1] * side) > np.max(payload[:, 1] * side) + 0.02
        release = list(cargo(-0.001))
        assert np.allclose(release[4][1][:3, 3] + [0.0, 0.0, 0.32], RELEASE)
        assert np.isclose(release[2][1][2, 3], list(cargo(0.0))[2][1][2, 3])
        door = apply(release[0][1], mesh(name_at("halcyon_door", level))[0])
        box = apply(release[4][1], pickup)
        assert box[:, 2].min() < door[:, 2].min() - 0.741
    print(
        "Four detail levels, 273 times each. Cargo well, hull opening, doors, cable ends, transfer and payload passed.",
        flush=True,
    )


def assembly(level, t):
    xyz = []
    faces = []
    for name, m in parts(t, time=4.09, bank=0.0):
        v, f = crate() if name == "town_chest" else mesh(name_at(name, level))
        faces.append(f + sum(map(len, xyz)))
        xyz.append(apply(m, v))
    return np.concatenate(xyz), np.concatenate(faces)


def silhouettes():
    for moment, label in ((-9.0, "run"), (-0.09, "drop")):
        old = assembly(0, moment)
        center = (old[0].min(axis=0) + old[0].max(axis=0)) * 0.5
        diameter = 2.0 * np.linalg.norm(old[0] - center, axis=1).max()
        print(label, "bounds", old[0].min(axis=0).round(2), old[0].max(axis=0).round(2))
        for level in range(1, 4):
            new = assembly(level, moment)
            size = (171, 59, 20)[level - 1]
            ss = (4, 8, 16)[level - 1]
            views = [(y, p) for y in range(0, 181, 30) for p in (-1, -23, -57, 29)] + [(0, -87), (0, 87)]
            scores = []
            for view in views:
                a, b = (mask(v, f, view, size + 14, size / diameter, center, ss) for v, f in (old, new))
                scores.append((b.sum() / a.sum() - 1.0, abs(a - b).sum() / a.sum()))
            area, delta = np.array(scores).T
            i = abs(area).argmax()
            print(
                f"{label} LOD{level} at {size} pixels, area {area.mean():+.2%}, "
                f"worst {area[i]:+.2%} at {views[i]}, mean silhouette change {delta.mean():.2%}.",
                flush=True,
            )
            assert abs(area[i]) < 0.075 and delta.mean() < 0.094, (label, level)
            old = new


if __name__ == "__main__":
    data()
    if "--silhouettes" not in sys.argv:
        blades()
        control()
        cargo_check()
    if "--quick" not in sys.argv:
        silhouettes()
