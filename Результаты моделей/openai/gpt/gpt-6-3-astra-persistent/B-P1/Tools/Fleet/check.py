"""Offline geometry and traversal checks, using only the published game files.

Pass --preview to test a replacement mesh or manifest in Saved/Tests/Fleet.
Any unchanged inputs are read from Content/Forge.
"""

import itertools
import json
import struct
import sys
from functools import lru_cache
from math import ceil, cos, radians, sin
from pathlib import Path

import numpy as np
from console import DIALS

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "Content" / "Forge"
SCRATCH = ROOT / "Saved" / "Tests" / "Fleet"
DETAILS = {
    "cabin": 0,
    "plane": 2,
    "boat": 3,
    "boat_cabin": 0,
    "boat_yoke": 0,
    "rover": 3,
    "rover_cabin": 0,
    "rover_yoke": 0,
    "wheel": 3,
    "vtol": 3,
    "vtol_cabin": 0,
    "rotor": 3,
    "needle": 0,
    "vfx_rover": 0,
    "vfx_boat": 0,
    "vfx_vtol": 0,
    "vfx_plume": 0,
    "vfx_wash": 0,
    "wreck_bow": 3,
    "wreck_stern": 3,
    "station": 3,
    "dish": 3,
    "dart": 3,
    "dart_front": 3,
    "dart_rear": 3,
    "dart_arm": 3,
    "dart_shock": 3,
    "dart_fork": 3,
    "dart_axle": 3,
    "dart_stand": 3,
    "dart_segment": 0,
    "vfx_dart": 0,
}


def source(filename):
    candidate = SCRATCH / ("fleet_" + filename)
    if "--preview" in sys.argv and candidate.exists():
        return candidate
    return ART / ("fleet_" + filename)


@lru_cache(maxsize=36)
def mesh(name):
    data = source(name + ".rip").read_bytes()
    magic, nv, nf = struct.unpack_from("<4sII", data)
    assert magic == b"RIP1" and nv and nf and len(data) == 12 + 52 * nv + 12 * nf, name
    v = np.frombuffer(data, dtype=[("d", "<12f"), ("c", "u1", 4)], count=nv, offset=12)
    f = np.frombuffer(data, dtype="<u4", offset=12 + 52 * nv).reshape(nf, 3)
    a = v["d"]
    assert np.isfinite(a).all() and f.max() < nv and np.all(v["c"][:, 3] == 255), name
    assert np.allclose(np.linalg.norm(a[:, 3:6], axis=1), 1.0, atol=0.00002), name
    assert np.all((a[:, 8:10] >= 0) & (a[:, 8:10] <= 1)) and (a[:, 10] >= 0).all(), name
    assert np.isin(a[:, 11], np.arange(8)).all(), name
    tris = a[f, :3].astype(float)
    cross = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    positive = np.einsum("ij,ij->i", cross, a[f, 3:6].sum(axis=1))
    assert np.all(positive > 0), (name, np.sum(positive <= 0), tris[positive <= 0][:2])
    assert np.isfinite(a[:, 6:8].astype("f2")).all(), name
    if "--duplicates" in sys.argv:
        pos = np.ascontiguousarray(a[:, :3]).view("V12")
        idx = np.unique(pos, return_inverse=True)[1].reshape(-1)[f]
        sign = np.sum(idx < np.roll(idx, 1, 1), axis=1) % 2
        ident = np.column_stack((np.sort(idx, axis=1), sign))
        _, i, c = np.unique(ident, axis=0, return_index=True, return_counts=True)
        assert c.max() == 1, (name, "coincident triangles", np.sum(c - 1), np.round(tris[i[c > 1][:4]].mean(1), 4))
    return a[:, :3], f


def data_check():
    counts = []
    for group, levels in DETAILS.items():
        numbers = []
        for level in range(levels + 1):
            name = group + (f"_lod{level}" if level else "")
            v, f = mesh(name)
            counts.append((len(v), len(f)))
            numbers.append(len(f))
        assert all(a > b for a, b in itertools.pairwise(numbers)), group
        print(f"{group:16s}" + " ".join(f"{n:6d}" for n in numbers))
    vertices, triangles = np.sum(counts, axis=0)
    print(f"{len(counts)} files, {vertices:,} vertices, {triangles:,} triangles, including all LODs.")


def clip_z(poly, limit, direction):
    if not poly:
        return []
    result = []
    prev = poly[-1]
    inside = lambda p: (p[2] - limit) * direction >= 0.0
    for q in poly:
        if inside(q) != inside(prev):
            result.append(prev + (q - prev) * (limit - prev[2]) / (q[2] - prev[2]))
        if inside(q):
            result.append(q)
        prev = q
    return result


def intersects_disk(poly, radius):
    # Convex polygon vs a centered disk, including the case where the
    # whole disk lies inside one projected triangle.
    xy = np.array(poly)[:, :2]
    dx = np.roll(xy, -1, axis=0) - xy
    t = np.clip(-np.sum(xy * dx, axis=1) / np.maximum(1e-22, np.sum(dx**2, axis=1)), 0.0, 1.0)
    near = xy + dx * t[:, None]
    if np.min(np.sum(near**2, axis=1)) < radius**2:
        return True
    sig = xy[:, 0] * dx[:, 1] - xy[:, 1] * dx[:, 0]
    return np.all(sig > 0) or np.all(sig < 0)


def rotor_check():
    radius = 1.383
    margin = 0.041
    for level in ("", "_lod1", "_lod2", "_lod3"):
        vertices, _ = mesh("rotor" + level)
        assert np.max(np.linalg.norm(vertices[:, :2], axis=1)) <= radius
        # The motor projects above the blade plane at the hub.
        tips = np.linalg.norm(vertices[:, :2], axis=1) > 0.40
        assert np.max(abs(vertices[tips, 2])) <= margin
        for body in ["vtol", "vtol_cabin"] if not level else ["vtol" + level]:
            v, f = mesh(body)
            for s in (-1, 1):
                tri = v[f] - np.array([0.0, 3.05 * s, 1.89])
                extent = np.array([radius, radius, margin])
                near = tri[(tri.min(1) <= extent).all(1) & (tri.max(1) >= -extent).all(1)]
                for part in near:
                    p = clip_z(clip_z(list(part), margin, -1), -margin, 1)
                    assert not p or not intersects_disk(p, radius), (body, "rotor clearance", s, part)
    print("Kite fan volumes clear on both sides, including the pilot view.")


def wheel_check():
    # Test the entire rubber annulus, allowing the drive axle at the hub.
    # At half a degree between samples the tire moves by at most 4.7 mm.
    # Pad the outer cylinder and shrink its hollow center by at least 5 mm.
    radius, margin, hub = 0.500, 0.186, 0.230
    for level in ("", "_lod1", "_lod2", "_lod3"):
        tire, _ = mesh("wheel" + level)
        r = np.linalg.norm(tire[:, [0, 2]], axis=1)
        assert r.max() <= radius - 0.005 and np.abs(tire[r > 0.235, 1]).max() <= margin - 0.005
    for name in ("rover", "rover_lod1", "rover_lod2", "rover_lod3", "rover_cabin"):
        vertices, f = mesh(name)
        for front in (1, -1):
            for side in (-1, 1):
                position = np.array([front * 1.52, side * 0.95, 0.49])
                tri = vertices[f] - position
                extent = np.array([0.54, 0.54, radius])
                tri = tri[(tri.min(1) <= extent).all(1) & (tri.max(1) >= -extent).all(1)]
                for yaw in range(-26, 27) if front > 0 else [0]:
                    s, c = sin(radians(yaw)), cos(radians(yaw))
                    local = tri @ np.array([[c, 0, -s], [s, 0, c], [0, 1, 0]])
                    lo, hi = local.min(1), local.max(1)
                    near = np.maximum(np.maximum(lo, -hi), 0.0)
                    keep = (near[:, 2] <= margin) & (np.sum(near[:, :2] ** 2, axis=1) < radius**2)
                    keep &= np.sum(local[:, :, :2] ** 2, axis=2).max(1) > hub**2
                    for part in local[keep]:
                        p = clip_z(clip_z(list(part), margin, -1), -margin, 1)
                        if not p or np.linalg.norm(np.array(p)[:, :2], axis=1).max() <= hub:
                            continue
                        assert not intersects_disk(p, radius), (name, "wheel clearance", side, front, yaw, part)
    print("Jackal tire travel clear on both axles and at full steering lock.")


def ray_distance(tri, origin, direction):
    v = tri[:, 1] - tri[:, 0]
    w = tri[:, 2] - tri[:, 0]
    h = np.cross(direction, w)
    det = np.einsum("ij,ij->i", v, h)
    inv = np.where(np.abs(det) > 1e-13, 1.0 / np.where(det != 0, det, 1.0), 0.0)
    offset = origin - tri[:, 0]
    u = inv * np.einsum("ij,ij->i", offset, h)
    q = np.cross(offset, v)
    b = inv * (q @ direction)
    t = inv * np.einsum("ij,ij->i", w, q)
    hit = (u >= 0) & (b >= 0) & (u + b <= 1) & (t > 1.0e-5)
    return t[hit].min(initial=np.inf)


def sight_check():
    for name, p, yaw, pitch in (
        ("cabin", (-1.05, 0, 1.63), 180.0, -8.0),
        ("rover_cabin", (-0.165, 0, 1.603), 0.0, -7.0),
        ("boat_cabin", (-0.864, 0, 1.751), 0.0, -7.0),
        ("vtol_cabin", (2.234, 0, 2.021), 0.0, -13.0),
    ):
        v, f = mesh(name)
        tri = v[f].astype(float)
        if name in DIALS:
            glass, faces = mesh("vfx_" + name.removesuffix("_cabin"))
            tri = np.concatenate((tri, glass[faces]))
            # The entire forward region, including between all the discrete
            # rays, should be clear of overlays and lens effects.
            low, high = (glass[faces] - p).min(axis=1), (glass[faces] - p).max(axis=1)
            center = np.maximum(0.0, high[:, 0]) * 0.177
            blocked = (high[:, 0] > 0.0) & (high[:, 1] >= -center) & (low[:, 1] <= center)
            assert not blocked.any(), (name, "glass center", np.sum(blocked))
        for turn in (-7.0, -4.0, 0.0, 4.0, 7.0):
            for tilt in (-2.0, 0.0, 2.0):
                a, b = radians(yaw + turn), radians(pitch + tilt)
                direction = np.array([cos(a) * cos(b), sin(a) * cos(b), sin(b)])
                dist = ray_distance(tri, np.array(p), direction)
                assert np.isinf(dist), (name, turn, tilt, dist)
    print("All default pilot views have a clear central field.")


def gauge_check():
    # Check that every dash has its cap aligned to the sweep axis, a clearance
    # between cap and screen and a readable rim at full pointer deflection.
    pointer, _ = mesh("needle")
    assert pointer[:, 0].max() < 0.001 and pointer[:, 0].min() > -0.0013
    r = np.linalg.norm(pointer[:, 1:], axis=1)
    assert r.min() < 0.08 * 0.138 and 0.08 * 0.64 < r.max() < 0.08 * 0.66
    for name, (x, y, z, angle, size) in DIALS.items():
        v, _ = mesh(name)
        for side in (-1, 1):
            c, s = cos(radians(side * angle)), sin(radians(side * angle))
            delta = v - [x, side * y, z]
            close = delta[np.linalg.norm(delta, axis=1) < size * 0.062]
            pts = close @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
            radius = np.linalg.norm(pts[:, 1:], axis=1) / size
            rim = pts[(radius > 0.0107) & (radius < 0.0113) & (abs(pts[:, 0]) < 0.003)]
            # The first vertex appears twice, once on each side of the UV seam.
            assert len(rim) > 20 and np.linalg.norm(rim[:, 1:].min(0) + rim[:, 1:].max(0)) < 0.00004, (
                name,
                "cap center",
            )
            sweep = (radius >= 0.0114) & (radius < 0.053)
            assert np.all(abs(pts[sweep, 0]) > 0.00139), (name, "pointer clearance")
    print("All six gauge pivots and needle sweeps clear.")


class Layout:
    def __init__(self, name, manifest):
        self.name = name
        boxes = np.array(manifest["boxes"], float)
        assert boxes.shape[1] == 7 and np.all(boxes[:, 3:6] > 0.0) and np.isfinite(boxes).all()
        self.c = boxes[:, :2]
        self.e = boxes[:, 3:5] * 0.5
        self.top = boxes[:, 2] + boxes[:, 5] * 0.5
        self.base = boxes[:, 2] - boxes[:, 5] * 0.5
        self.u = np.column_stack([np.cos(np.radians(boxes[:, 6])), np.sin(np.radians(boxes[:, 6]))])
        self.v = self.u[:, ::-1] * [-1, 1]
        vertices, f = mesh(name)
        self.tri = vertices[f].astype(float)
        self.lo = self.tri.min(1)
        self.hi = self.tri.max(1)
        assert np.allclose(self.hi.max(0) - self.lo.min(0), manifest["size"], atol=0.001)

    def xy_distance(self, p):
        t = p[:2] - self.c
        x = np.einsum("ij,ij->i", self.u, t)
        y = np.einsum("ij,ij->i", self.v, t)
        delta = np.maximum(0.0, np.abs(np.column_stack((x, y))) - self.e)
        return np.linalg.norm(delta, axis=1)

    def nearby(self, a, b):
        begin = np.minimum(a[:2], b[:2]) - 0.35
        end = np.maximum(a[:2], b[:2]) + 0.35
        return np.flatnonzero((self.lo[:, :2] <= end).all(1) & (self.hi[:, :2] >= begin).all(1))

    def mesh_clearance(self, nearby, p):
        # Check actual render geometry as well as gameplay boxes. A decorative
        # cable or brace crossing the head path would be missed by physics.
        upper = p + (0.32, 0.32, 1.79)
        lower = p + (-0.32, -0.32, 0.40)
        mask = (self.lo[nearby] <= upper).all(1) & (self.hi[nearby] >= lower).all(1)
        for i in nearby[mask]:
            poly = clip_z(clip_z(list(self.tri[i] - p), 0.40, 1), 1.79, -1)
            assert not poly or not intersects_disk(poly, 0.32), (self.name, "visible obstruction", p, self.tri[i])

    def stand(self, p, mesh_support=True):
        dist = self.xy_distance(p)
        overlap = dist <= 0.343
        blocking = overlap & (self.top > p[2] + 0.01) & (self.base < p[2] + 1.79)
        assert not blocking.any(), (self.name, p, "blocked by", np.flatnonzero(blocking))
        assert np.any((dist < 0.02) & (np.abs(self.top - p[2]) < 0.006)), (self.name, p, "no support")
        if mesh_support:
            self.mesh_clearance(self.nearby(p, p), p)
            origin = np.array(p) + np.array([0.0, 0.0, 1.61])
            mask = (self.lo[:, :2] <= p[:2]).all(1) & (self.hi[:, :2] >= p[:2]).all(1)
            distance = ray_distance(self.tri[mask], origin, np.array([0.0, 0.0, -1.0]))
            assert abs(distance - 1.61) < 0.081, (self.name, p, "visual support error", distance - 1.61)

    def walk(self, path, wet=False):
        z = -0.931 if wet else path[0][2]
        for a, b in itertools.pairwise(path):
            a, b = np.array(a), np.array(b)
            n = max(1, ceil(np.linalg.norm(b[:2] - a[:2]) / 0.118))
            nearby = self.nearby(a, b)
            for q in np.linspace(a, b, n + 1):
                dist = self.xy_distance(q)
                above = (self.top > z + 0.443) & (self.base < z + 1.79) & (dist <= 0.343)
                assert not above.any(), (self.name, "route blocked", q, z, np.flatnonzero(above))
                support = (self.top < z + 0.39) & (dist <= 0.32)
                if wet and not support.any():
                    continue
                floor = self.top[support].max(initial=-999.0)
                assert -0.392 < floor - z < 0.392, (self.name, "step", q, z, floor)
                z = floor
                wet = False
                self.mesh_clearance(nearby, np.array([q[0], q[1], z]))
        assert np.isclose(z, path[-1][-1]), (self.name, "route end", z)

    def stairs(self, sign, access):
        for path in access:
            _, y, _ = path[0]
            is_step = (np.abs(self.c[:, 1] - y) < 0.003) & (self.e[:, 0] < 0.35) & (self.e[:, 1] > 1.17)
            index = np.where(is_step)[0]
            sorted_steps = index[np.argsort(self.c[index, 0] * sign)]
            assert path[0][2] <= -0.53
            rise = np.diff([path[0][2], *self.top[sorted_steps]])
            assert len(rise) > 16 and rise.min() > 0 and rise.max() <= 0.39
            assert np.max(rise / (2 * self.e[sorted_steps, 0])) <= 0.45
            for i in sorted_steps:
                p = np.array([*self.c[i], self.top[i]])
                # Check visual support at each tread center. A player's radius
                # extends 43 millimeters over the next 0.6 m tread.
                origin = p + np.array([0.0, 0.0, 1.61])
                mask = (self.lo[:, :2] <= p[:2]).all(1) & (self.hi[:, :2] >= p[:2]).all(1)
                distance = ray_distance(self.tri[mask], origin, np.array([0.0, 0.0, -1.0]))
                assert abs(distance - 1.61) < 0.041, (self.name, "tread", p, distance)
            approach = [path[0][0], y + np.sign(y) * 2.12, -0.931]
            self.walk([approach, *path], wet=True)
            self.walk([[path[0][0] - sign * 1.52, y, -0.931], *path], wet=True)

    def berth(self, vehicle, at, sign, loot, swimmer_y=None):
        # Transforms from FMatch::Shipwreck in Caldera.cpp. The bow boat
        # points forward, both stern vehicles point aft. Allow for idle
        # waves and roll on the boat. Keep the aircraft skids on the pad.
        wet = vehicle == "boat"
        origin = np.asarray(at, float)
        vertices, _ = mesh(vehicle)
        points = vertices * [sign, sign, 1] + origin
        lo, hi = points.min(axis=0), points.max(axis=0)
        pad = np.array([0.48, 0.57, 0.53]) if wet else np.array([0.12, 0.12, -0.019])
        hit = ((self.hi >= lo - pad) & (self.lo <= hi + pad)).all(1)
        assert not hit.any(), (self.name, vehicle, "parked collision", self.tri[hit][:3])
        blocking = (self.top > origin[2] + 0.025) & (self.base < hi[2])
        assert self.xy_distance(origin)[blocking].min(initial=1000.0) > (1.38 if wet else 1.99)
        for loc in loot:
            assert np.any((loc < lo - 0.63) | (loc > hi + 0.63)), (self.name, vehicle, "covering loot", loc)
        if wet:
            # At the submerged entry both the swimmer and helm can pass
            # between the boat and the boarding platform.
            side = sign * 13.84 if swimmer_y is None else swimmer_y
            assert (lo[1] - side if side > 0 else side - hi[1]) > 0.70
        else:
            assert -0.001 < lo[2] - origin[2] < 0.011
            self.stand(origin)
            for side in (-1, 1):
                exit_point = origin + [0, side * 5.26, 0]
                self.stand(exit_point)
                assert np.min(np.abs(points[:, 1] - exit_point[1])) > 0.38


def wreck_check():
    data = json.loads(source("wreck.json").read_text())
    for longname, group in data.items():
        name = longname.removeprefix("fleet_")
        ship = Layout(name, group)
        for loc in group["loot"]:
            ship.stand(np.array(loc))
        sign = 1 if name.endswith("_bow") else -1
        ship.stairs(sign, group["access"])
        ship.berth("boat", [6.0 * sign, 16.0 * sign, 0.0], sign, group["loot"])
        lanes = [(10.02, -3.52), (24.67, 3.52)] if sign == 1 else [(9.46, 3.52), (24.1, -3.52)]
        for x, y in lanes:
            ship.walk([[sign * (x - 6.74), y, 5.2], [sign * (x + 6.74), y, 5.2]])
        if sign > 0:
            ship.walk([[25.54, 0.0, 5.2], [39.24, 0.0, 7.79]])
        else:
            ship.berth("vtol", [-49.5, 0.43, 13.36], -1, group["loot"])
            ship.walk([[-32.0, 8.51, 5.2], [-56.14, 8.51, 13.36], [-56.14, 1.51, 13.36], [-49.5, 0.43, 13.36]])
            ship.walk([[-33.0, 0.0, 5.2], [-53.82, 0.0, 5.2]])
            ship.walk(
                [
                    [-44.66, 8.51, 9.28],
                    [-44.66, 6.45, 9.28],
                    [-34.79, 6.45, 9.28],
                    [-34.79, -6.45, 9.28],
                    [-51.113, -6.45, 9.28],
                    [-51.113, 6.45, 9.28],
                    [-44.66, 6.45, 9.28],
                ]
            )
        print(
            f"{name} passed, {len(group['boxes'])} boxes, {len(group['loot'])} supported drops, both swim-up stairs and vehicle berths clear."
        )


def station_check():
    data = json.loads(source("station.json").read_text())
    assert list(data) == ["fleet_station"]
    group = data["fleet_station"]
    site = Layout("station", group)
    for loc in group["loot"]:
        site.stand(np.array(loc))
    site.stairs(1, group["access"])
    for s in (-1, 1):
        site.berth("boat", [-12.16, s * 21.34, 0.0], 1, group["loot"], 19.22 * s)
    d, u = 7.65, 11.97
    site.berth("vtol", [-28.0, 0.0, u], -1, group["loot"])
    for delta in (-0.653, 0.0, 0.653):
        for path in group["access"]:
            start = np.array(path[0]) + [0.0, delta, 0.0]
            end = np.array(path[1]) + [0.0, delta, 0.0]
            site.walk([start, end])
            site.walk([end, start])
        for route in (
            [[11.654, 7.61 + delta, d], [-2.8, 7.61 + delta, u], [-2.8, 0.2, u], [-28.0, 0.2, u]],
            [[-14.839, -7.61 + delta, d], [-0.8, -7.61 + delta, u], [-0.8, 0, u], [17.879, 0, u]],
            [[15, 5.997 + delta, d], [28.99, 5.997 + delta, u], [28.99, 0.1, u]],
        ):
            site.walk(route)
            site.walk(route[::-1])
    site.walk([[-15.0, 0.0, d], [28.0, 0.0, d]])
    site.walk([[-1.2, -12.0, d], [-1.2, 12.0, d]])
    site.walk([[-15.72, -11.78, d], [-15.72, 11.78, d], [15.72, 11.78, d], [15.72, -11.78, d], [-15.72, -11.78, d]])
    # Verify a clear horizontal slot along both parked boats and their escape paths.
    for sign in (-1, 1):
        inside = (site.hi[:, 1] >= sign * 21.34 - 1.94) & (site.lo[:, 1] <= sign * 21.34 + 1.94)
        below = (site.hi[:, 2] >= -1.12) & (site.lo[:, 2] < 2.91)
        assert not np.any(inside & below), ("shore launch", site.tri[inside & below][:3])
    # Actual boat-height passage under the lower deck plus space for waves.
    lo, hi = np.array([-39.0, -1.6, -1.2]), np.array([39.0, 1.6, 3.2])
    hit = (site.lo <= hi).all(axis=1) & (site.hi >= lo).all(axis=1)
    for tri in site.tri[hit]:
        shape = clip_z(clip_z(list(tri), hi[2], -1), lo[2], 1)
        if shape:
            y = np.asarray(shape)[:, 1]
            assert y.min() > hi[1] or y.max() < lo[1], ("boat channel", tri)
    touching = (site.top > lo[2]) & (site.base < hi[2])
    wings = abs(site.u[:, 1]) * site.e[:, 0] + abs(site.u[:, 0]) * site.e[:, 1]
    assert np.min((np.abs(site.c[:, 1]) - wings)[touching]) > hi[1]
    for lod in ("", "_lod1", "_lod2", "_lod3"):
        v, _ = mesh("dish" + lod)
        assert np.linalg.norm(v[:, :2], axis=1).max() < 10
        assert np.isclose(v[:, 2].min(), 0.0, atol=0.002)
        assert v[:, 2].max() < 17
        fixed, _ = mesh("station" + lod)
        assert np.max(abs(fixed[:, 0])) <= 38.0 and np.max(abs(fixed[:, 1])) <= 27.0
        # At any azimuth the fixed and rotating parts meet only at the bearing.
        high = fixed[fixed[:, 2] > 21.604]
        assert not len(high) or np.linalg.norm(high[:, :2] - [23.5, 0.0], axis=1).min() > 10.0
    print(
        f"Station passed, {len(group['boxes'])} boxes, {len(group['loot'])} drops, both swim stairs, three upper flights, channel, berths and antenna clear."
    )


def tire_volume(name, vertices, faces, pose, radius, half_width):
    """Test a closed tire annulus in the moving axle frame with a 3 mm pad."""
    import dart_stage as d

    local = d.apply(pose, vertices)[:, [0, 2, 1]]
    tri = local[faces]
    lo, hi = tri.min(1), tri.max(1)
    near = np.maximum(np.maximum(lo, -hi), 0.0)
    overlap = (near[:, 2] <= half_width) & (np.sum(near[:, :2] ** 2, axis=1) < radius**2)
    for polygon in tri[overlap]:
        if np.max(np.sum(polygon[:, :2] ** 2, axis=1)) <= 0.235**2:
            continue
        shape = clip_z(clip_z(list(polygon), half_width, -1), -half_width, 1)
        if not shape or np.max(np.linalg.norm(np.asarray(shape)[:, :2], axis=1)) <= 0.235:
            continue
        assert not intersects_disk(shape, radius), (name, "tread overlap", polygon)


def dart_wheels():
    import dart_stage as d

    for lod in ("", "_lod1", "_lod2", "_lod3"):
        for front in (True, False):
            axle = "dart_front" if front else "dart_rear"
            rim = mesh(axle + lod)[0]
            radii = np.linalg.norm(rim[:, [0, 2]], axis=1)
            radius = np.max(radii) + 0.003
            half = np.max(np.abs(rim[radii > 0.239, 1])) + 0.003
            assert radius < (0.37 if front else 0.354) and half < (0.071 if front else 0.086)
            for s in np.linspace(-1.0, 1.0, 9) if front else [0.0]:
                for t in (-0.06, -0.02, 0.0, 0.033, 0.06, 0.09, 0.105):
                    poses = dict(d.parts(s, t, t, vfx=False))
                    world_to_axle = np.linalg.inv(poses[axle])
                    parts = ("dart", "dart_axle", "dart_fork") if front else ("dart", "dart_arm", "dart_shock")
                    for part in parts:
                        # Lower slider and swingarm have fixed orientations relative
                        # to their respective axles before wheel spin is applied.
                        if (part == "dart_axle" and (s != 0 or t != 0)) or (part == "dart_arm" and t != 0):
                            continue
                        vertices, faces = mesh(part + lod)
                        tire_volume(part + lod, vertices, faces, world_to_axle @ poses[part], radius, half)
        parked = dict(d.parts(parked=True, vfx=False))
        support = d.apply(parked["dart_stand"], mesh("dart_stand" + lod)[0])
        assert abs(support[:, 2].min()) < 1.0e-5
    print("Dart tire sweeps clear at all four detail levels and through the full fork travel.")


def dart_contacts():
    import dart_stage as d

    worst = 0.0
    count = 0
    for steer in np.linspace(-1.0, 1.0, 7):
        for front, rear in itertools.product((-0.06, 0.0, 0.062, 0.105), repeat=2):
            for lean in (-36.0, -24.0, 0.0, 24.0, 36.0):
                poses = dict(d.parts(steer, front, rear, lean=lean, vfx=False))
                for axle, height, width in (("dart_front", 0.364, 0.056), ("dart_rear", 0.347, 0.071)):
                    m = poses[axle]
                    camber = m[2, 1]
                    height0 = width + (height - width) * np.sqrt(1.0 - camber**2)
                    worst = max(worst, abs(m[2, 3] - height0))
                # Both spring eyes stay on their attachment points.
                assert np.allclose(d.apply(poses["dart_arm"], d.LOW), poses["dart_shock"][:3, 3])
                assert np.allclose(d.apply(poses["dart"], d.HIGH), d.apply(poses["dart_shock"], [0.0, 0.0, 0.34]))
                count += 1
    assert worst < 0.00027, ("tire contact", worst)
    print(f"Dart suspension and lean passed {count} poses, maximum analytical contact error {worst * 1000:.3f} mm.")


def dart_sight():
    import dart_stage as d

    # In the cockpit, keep a central sightline even with the stem at full
    # lock. The camera, fork and steering share a single chassis frame.
    for steer in np.linspace(-1.0, 1.0, 9):
        pieces = list(d.parts(steer=steer, cockpit=True, kmh=113.0, charge=0.53))
        frame = np.linalg.inv(pieces[0][1])
        tri = []
        for name, pose in pieces:
            v, f = mesh(name)
            tri.append(d.apply(frame @ pose, v)[f])
        tri = np.concatenate(tri)
        near = tri - np.array(d.EYE)
        tri = tri[(near[:, :, 0].max(axis=1) > 0.0) & (near[:, :, 2].max(axis=1) > -0.451)]
        for yaw, tilt in itertools.product((-7.0, -4.0, 0.0, 4.0, 7.0), (-2.0, 0.0, 2.0)):
            u, p = radians(yaw), radians(-12.0 + tilt)
            ray = np.array([cos(u) * cos(p), sin(u) * cos(p), sin(p)])
            assert np.isinf(ray_distance(tri, np.array(d.EYE), ray)), ("Dart sight", steer, yaw, tilt)
    # Check all seven-segment positions against the opaque screen and
    # the needle spindle against the middle of the gauge.
    screen = d.matrix(d.DISPLAY, d.pitch(-31.0))
    v, f = mesh("dart_fork")
    local = d.apply(np.linalg.inv(screen), v)
    tri = local[f]
    for name, pose in d.lcd(188.0, 0.5):
        _, y, z = pose[:3, 3]
        if name == "needle":
            continue
        origin = np.array([-0.02, y, z])
        distance = ray_distance(tri, origin, np.array([1.0, 0.0, 0.0]))
        assert 0.0188 < distance < 0.021, ("Dart LCD backing", pose, distance)
    pts = local - [-0.0047, -0.076, 0.003]
    near = np.linalg.norm(pts[:, 1:], axis=1)
    cap = pts[(near > 0.00951) & (near < 0.00964) & (abs(pts[:, 0]) < 0.003)]
    assert len(cap) > 20 and np.linalg.norm(cap[:, 1:].min(0) + cap[:, 1:].max(0)) < 0.00004
    print("Dart steering, sightlines, 31 LCD segments and dial alignment passed.")


if __name__ == "__main__":
    data_check()
    rotor_check()
    wheel_check()
    sight_check()
    gauge_check()
    wreck_check()
    station_check()
    dart_wheels()
    dart_contacts()
    dart_sight()
