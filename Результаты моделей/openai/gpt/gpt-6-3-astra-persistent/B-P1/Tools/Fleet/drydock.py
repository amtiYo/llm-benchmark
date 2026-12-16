"""Small surface modeler for the original Riptide fleet. Coordinates are UE meters.

The helpers retain split planar UVs, per-corner normals and material channels.
Mirroring includes winding correction. Final vertices are deduplicated after
ambient occlusion and surface variations. Embree is only used during authoring.
"""

from __future__ import annotations

import itertools
import os
import random
import struct
import sys
from contextlib import contextmanager
from dataclasses import dataclass, replace
from math import cos, pi, radians, sin, sqrt, tau
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "Content" / "Forge"
TMP = ROOT / "Saved" / "Tests" / "Fleet"
sys.path.insert(0, str(TMP / "package"))

X = (1.0, 0.0, 0.0)
Y = (0.0, 1.0, 0.0)
Z = (0.0, 0.0, 1.0)
NX = (-1.0, 0.0, 0.0)
NY = (0.0, -1.0, 0.0)
NZ = (0.0, 0.0, -1.0)
ORIGIN = (0.0, 0.0, 0.0)
ID = (X, Y, Z)


def add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def scale(a, f):
    return (a[0] * f, a[1] * f, a[2] * f)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def norm2(a):
    return dot(a, a)


def norm(a):
    return sqrt(dot(a, a))


def unit(a, backup=Z):
    d = norm(a)
    return scale(a, 1 / d) if d > 1e-10 else backup


def mid(a, b):
    return scale(add(a, b), 0.5)


def move(a, b, s):
    return (a[0] + b[0] * s, a[1] + b[1] * s, a[2] + b[2] * s)


def mix(a, b, f):
    return move(a, sub(b, a), f)


def coord(p, u, a, v, b):
    return move(move(p, u, a), v, b)


def centroid(points):
    k = 1 / len(points)
    return tuple(sum(c) * k for c in zip(*points))


def transform(m, a):
    x, y, z = a
    u, v, w = m
    return (u[0] * x + v[0] * y + w[0] * z, u[1] * x + v[1] * y + w[1] * z, u[2] * x + v[2] * y + w[2] * z)


def mmul(a, b):
    return tuple(transform(a, c) for c in b)


def rot_x(deg):
    a = radians(deg)
    c = cos(a)
    s = sin(a)
    return (X, (0, c, s), (0, -s, c))


def rot_y(deg):
    a = radians(deg)
    c = cos(a)
    s = sin(a)
    return ((c, 0, -s), Y, (s, 0, c))


def rot_z(deg):
    a = radians(deg)
    c = cos(a)
    s = sin(a)
    return ((c, s, 0), (-s, c, 0), Z)


def radial(n, reference=None):
    if reference is None:
        reference = X if abs(n[0]) < 0.9 else Y
    a = unit(cross(n, reference))
    return cross(a, n), a


def aligned(x, z=Z):
    x = unit(x)
    if abs(dot(x, z)) > 0.999:
        z = Y
    y = unit(cross(z, x))
    return x, y, cross(x, y)


def color(value):
    return tuple(bytes.fromhex(value.replace("#", ""))) if isinstance(value, str) else value


@dataclass(frozen=True)
class Surface:
    c: tuple
    rough: float = 0.51
    metal: float = 0.28
    emit: float = 0
    tex: int = 0
    freq: float = 1.0

    def __post_init__(self):
        if isinstance(self.c, str):
            object.__setattr__(self, "c", color(self.c))

    def shade(self, f):
        return replace(self, c=tuple(min(255, max(0, round(i * f))) for i in self.c))

    def tint(self, c, t):
        return replace(self, c=tuple(round((1 - t) * i + t * j) for i, j in zip(self.c, color(c))))


# Industrial marine palette. Special markings and LED phosphor lack surface grit.
P = Surface
shadow = P("131b20", 0.69, 0.2, tex=5)
seal = P("20272b", 0.79, 0.03)
tire = P("2f3230", 0.83, 0.04, tex=3)
rubber = P("363d3f", 0.68, 0.04)
graph = P("2c393f", 0.48, 0.46)
iron = P("445056", 0.49, 0.62, tex=4)
alloy = P("657278", 0.44, 0.68, tex=0)
steel = P("a0a9a7", 0.38, 0.83)
bright = P("c3c9c7", 0.26, 0.94)
faded = P("8d9996", 0.55, 0.29, tex=4)
bone = P("c7c8b9", 0.48, 0.22)
white = P("e6e3d3", 0.44, 0.21)
teal = P("246368", 0.49, 0.34)
petrol = P("1f4147", 0.5, 0.36)
ochre = P("e6a233", 0.48, 0.15)
amber = P("f8bd3d", 0.43, 0.17)
red = P("bc3925", 0.47, 0.26)
orange = P("ed5d23", 0.43, 0.22)
canvas = P("6a746b", 0.77, 0.04, tex=3, freq=2)
brass = P("ba9153", 0.41, 0.7)
glass = P("16303a", 0.14, 0.55, tex=5)
opaque = P("233e47", 0.19, 0.41, tex=5)
ink = P("e8e4d7", 0.6, 0.03, tex=5)
black = P("1b2428", 0.66, 0.08, tex=5)


def light(c="fff4d8", b=5):
    return P(c, 0.35, 0.08, b, 5)


led = light()
mint = light("79ffff", 6)
blue = light("48c4ff", 6)
stop = light("ff3313", 8)
caution = light("ff891a", 6)
go = light("4bffc1", 6)


def corner_rect(hw, hh, k=0):
    if k <= 0:
        return [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)]
    k = min(hw * 0.999, hh * 0.999, k)
    return [
        (-hw + k, -hh),
        (hw - k, -hh),
        (hw, -hh + k),
        (hw, hh - k),
        (hw - k, hh),
        (-hw + k, hh),
        (-hw, hh - k),
        (-hw, -hh + k),
    ]


def rounded_rect(hw, hh, r, n=4):
    r = min(hw * 0.999, hh * 0.999, r)
    return [
        (x * (hw - r) + r * cos((j + i / n) * pi / 2), y * (hh - r) + r * sin((j + i / n) * pi / 2))
        for j, (x, y) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)))
        for i in range(n + 1)
    ]


def inset(poly, amount):
    out = []
    orient = 1 if sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(poly, poly[1:] + poly[:1])) > 0 else -1
    for i, b in enumerate(poly):
        a, c = poly[i - 1], poly[(i + 1) % len(poly)]
        x, y = b[0] - a[0], b[1] - a[1]
        z, w = c[0] - b[0], c[1] - b[1]
        d = max(1e-10, sqrt(x * x + y * y))
        e = max(1e-10, sqrt(z * z + w * w))
        x /= d
        y /= d
        z /= e
        w /= e
        s = amount * orient / max(0.25, 1 + x * z + y * w)
        out.append((b[0] - s * (y + w), b[1] + s * (x + z)))
    return out


def earclip(points):
    """Small, planar, simple polygons. Convex surfaces usually take a fan."""
    area = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
    ids = list(range(len(points)))
    sign = 1 if sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(points, points[1:] + points[:1])) >= 0 else -1
    while len(ids) > 3:
        for i, k in enumerate(ids):
            previous, following = ids[i - 1], ids[(i + 1) % len(ids)]
            a, b, c = points[previous], points[k], points[following]
            if sign * area(a, b, c) <= 1e-13:
                continue
            if any(
                min(sign * area(a, b, points[t]), sign * area(b, c, points[t]), sign * area(c, a, points[t])) >= -1e-13
                for t in ids
                if t != k and t != previous and t != following
            ):
                continue
            yield previous, k, following
            ids.pop(i)
            break
        else:
            return
    if sign * area(*(points[i] for i in ids)) > 1.0e-13:
        yield tuple(ids)


class Dock:
    def __init__(self, lod=0, seed=1729):
        self.lod = lod
        self.rng = random.Random(seed)
        self.w = ID
        self.o = ORIGIN
        self.flip = False
        self.v = []
        self.f = []

    @contextmanager
    def at(self, center=ORIGIN, basis=ID):
        w, o, flip = self.w, self.o, self.flip
        self.o = add(o, transform(w, center))
        self.w = mmul(w, basis)
        self.flip = dot(cross(self.w[0], self.w[1]), self.w[2]) < 0
        try:
            yield self
        finally:
            self.w = w
            self.o = o
            self.flip = flip

    def point(self, p):
        return add(self.o, transform(self.w, p))

    def vec(self, v):
        return transform(self.w, v)

    def vert(self, p, n, mat, uv):
        i = len(self.v)
        self.v.append(
            (
                *self.point(p),
                *self.vec(n),
                uv[0] * mat.freq,
                uv[1] * mat.freq,
                mat.rough,
                mat.metal,
                mat.emit,
                mat.tex,
                *mat.c,
            )
        )
        return i

    def tri(self, a, b, c, flip=False):
        self.f.append((a, c, b) if self.flip != flip else (a, b, c))

    def face(self, ps, mat, out=None, uv=None, normals=None, concave=False):
        if mat is None:
            return
        n = len(ps)
        if n < 3:
            return
        normal = ORIGIN
        for i in range(1, n - 1):
            normal = add(normal, cross(sub(ps[i], ps[0]), sub(ps[i + 1], ps[0])))
        if norm2(normal) < 1e-20:
            return
        flip = out is not None and dot(normal, out) < 0
        normal = unit(scale(normal, -1) if flip else normal)
        if uv is None:
            u = unit(sub(ps[1], ps[0]))
            v = cross(normal, u)
            uv = [(dot(p, u), dot(p, v)) for p in ps]
        if normals is None:
            normals = [normal] * n
        ix = [self.vert(p, h, mat, t) for p, h, t in zip(ps, normals, uv)]
        ft = earclip(uv) if concave and n > 3 else ((0, i, i + 1) for i in range(1, n - 1))
        for a, b, c in ft:
            self.tri(ix[a], ix[b], ix[c], flip)

    def patch(self, a, b, c, d, mat, normal=None, nx=1, ny=1):
        for i in range(nx):
            x0 = mix(a, b, i / nx)
            x1 = mix(a, b, (i + 1) / nx)
            y0 = mix(d, c, i / nx)
            y1 = mix(d, c, (i + 1) / nx)
            for j in range(ny):
                self.face(
                    [mix(x0, y0, j / ny), mix(x1, y1, j / ny), mix(x1, y1, (j + 1) / ny), mix(x0, y0, (j + 1) / ny)],
                    mat,
                    normal,
                )

    def box(self, p, size, mat, k=0, edge=None, omit=()):
        """Beveled box. k cuts back corners in meters. omit uses ±1 X, ±2 Y, ±3 Z."""
        k = min(k, *[s * 0.47 for s in size])
        if min(size) <= 0:
            return
        a = [s * 0.5 for s in size]
        b = [s - k for s in a]

        def q(i, s, j, t, last_axis, u):
            result = list(p)
            result[i] += s
            result[j] += t
            result[last_axis] += u
            return tuple(result)

        for i in range(3):
            j = (i + 1) % 3
            last_axis = (i + 2) % 3
            for s in (-1, 1):
                if s * (i + 1) in omit:
                    continue
                ps = [
                    q(i, s * a[i], j, x * b[j], last_axis, y * b[last_axis])
                    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))
                ]
                self.face(ps, mat, scale(ID[i], s))
        if k <= 0:
            return
        edge = edge or mat
        for i in range(3):
            j = (i + 1) % 3
            last_axis = (i + 2) % 3
            for x in (-1, 1):
                for y in (-1, 1):
                    ps = [
                        q(i, x * A, j, y * B, last_axis, z * b[last_axis])
                        for A, B, z in ((a[i], b[j], -1), (b[i], a[j], -1), (b[i], a[j], 1), (a[i], b[j], 1))
                    ]
                    self.face(ps, edge, add(scale(ID[i], x), scale(ID[j], y)))
        for x in (-1, 1):
            for y in (-1, 1):
                for z in (-1, 1):
                    ps = [
                        add(p, (x * A, y * B, z * C))
                        for A, B, C in ((a[0], b[1], b[2]), (b[0], a[1], b[2]), (b[0], b[1], a[2]))
                    ]
                    self.face(ps, edge, (x, y, z))

    def bar(self, a, b, w, h, mat, k=0, up=Z, edge=None):
        d = sub(b, a)
        with self.at(mid(a, b), aligned(d, up)):
            self.box(ORIGIN, (norm(d), w, h), mat, k, edge)

    def plate(self, p, u, v, poly, mat, concave=False):
        """One-sided mark. u=right & v=up as seen by a player in UE."""
        self.face([coord(p, u, a, v, b) for a, b in poly], mat, scale(cross(u, v), -1), uv=poly, concave=concave)

    def mark(self, p, u, v, w, h, mat, cut=0):
        self.plate(p, u, v, corner_rect(w * 0.5, h * 0.5, cut), mat)

    def prism(self, p, u, v, poly, d, mat, k=0, edge=None, back=None, cap=None, concave=False):
        n = unit(cross(u, v))
        if d < 1e-5:
            self.plate(p, u, v, poly, mat, concave)
            return
        k = min(k, d * 0.47)
        skin = edge or mat
        q = inset(poly, k) if k > 0 else poly
        rings = [(q, -d / 2), (poly, -d / 2 + k), (poly, d / 2 - k), (q, d / 2)] if k > 0 else [(q, -d / 2), (q, d / 2)]
        bands = [[move(coord(p, u, x, v, y), n, z) for x, y in shape] for shape, z in rings]
        self.loft(bands, mat, [skin, mat, skin] if k else None, caps=(back or mat, cap or mat), concave=concave)

    def loft(self, rings, mat, rows=None, caps=False, inside=False, concave=False, smooth=False, closed=True):
        """Join corresponding ring entries across stations. Bands can be materials,
        a list by row, or callable (row,index) -> material/None.
        """
        m = len(rings[0])
        n = len(rings)
        centers = [centroid(r) for r in rings]
        if isinstance(caps, bool):
            caps = (mat, mat) if caps else (None, None)
        for i, adj, material in ((0, 1, caps[0]), (-1, -2, caps[1])):
            if material:
                self.face(rings[i], material, sub(centers[i], centers[adj]), concave=concave)
        normals = {}
        faces = []
        for i in range(n - 1):
            a, b = rings[i : i + 2]
            center = mid(centers[i], centers[i + 1])
            for j in range(m if closed else m - 1):
                material = rows(i, j) if callable(rows) else rows[i] if rows else mat
                if material is None:
                    continue
                t = (j + 1) % m
                ps = [a[j], a[t], b[t], b[j]]
                out = sub(centroid(ps), center)
                if inside:
                    out = scale(out, -1)
                if not smooth:
                    self.face(ps, material, out)
                    continue
                normal = unit(cross(sub(ps[1], ps[0]), sub(ps[-1], ps[0])))
                if dot(normal, out) < 0:
                    normal = scale(normal, -1)
                keys = ((i, j), (i, t), (i + 1, t), (i + 1, j))
                for key in keys:
                    normals[key] = add(normals.get(key, ORIGIN), normal)
                faces.append((ps, material, out, keys))
        for ps, material, out, keys in faces:
            self.face(ps, material, out, normals=[unit(normals[key]) for key in keys])

    def lathe(self, p, axis, profile, mat, n=12, bands=None, caps=True, ref=None, offset=0):
        """Lathe (height,radius) pairs around axis through p. Profile goes from negative
        to positive height on exterior, and can continue around a closed tire profile.
        """
        axis = unit(axis)
        u, v = radial(axis, ref)
        dirs = [coord(ORIGIN, u, cos(tau * i / n + offset), v, sin(tau * i / n + offset)) for i in range(n + 1)]
        rings = [[coord(p, axis, h, t, r) for t in dirs] for h, r in profile]
        if caps:
            cap1, cap2 = (mat, mat) if caps is True else caps
            if cap1:
                self.face(rings[0][:-1], cap1, scale(axis, -1))
            if cap2:
                self.face(rings[-1][:-1], cap2, axis)
        pos = 0
        for i, (a, b) in enumerate(itertools.pairwise(rings)):
            material = bands[i] if bands else mat
            if material is None:
                continue
            ha, ra = profile[i]
            hb, rb = profile[i + 1]
            dh = hb - ha
            dr = rb - ra
            d = sqrt(dh * dh + dr * dr)
            if d < 1e-7:
                continue
            ib = len(self.v)
            for j, t in enumerate(dirs):
                normal = coord(ORIGIN, t, dh / d, axis, -dr / d)
                uu = j / n * tau * (ra + rb) * 0.5
                self.vert(a[j], normal, material, (uu, pos))
                self.vert(b[j], normal, material, (uu, pos + d))
            for j in range(n):
                base = ib + j * 2
                self.tri(base, base + 2, base + 3)
                self.tri(base, base + 3, base + 1)
            pos += d

    def rod(self, a, b, r, mat, n=10, k=0, edge=None, caps=True):
        axis = sub(b, a)
        h = norm(axis)
        if h < 1e-5 or r <= 0:
            return
        k = min(r * 0.7, k, h * 0.45)
        if k > 0:
            self.lathe(
                a, axis, [(0, r - k), (k, r), (h - k, r), (h, r - k)], mat, n, [edge or mat, mat, edge or mat], caps
            )
        else:
            self.lathe(a, axis, [(0, r), (h, r)], mat, n, caps=caps)

    def hose(self, pts, r, mat, n=8, caps=True):
        """Variable-curvature sweep using projecting parallel transport."""
        rings = []
        normals = []
        u = None
        for i, p in enumerate(pts):
            t = unit(sub(pts[min(i + 1, len(pts) - 1)], pts[max(i - 1, 0)]))
            u, v = radial(t, u)
            ns = [coord(ORIGIN, u, cos(tau * j / n), v, sin(tau * j / n)) for j in range(n)]
            rr = r[i] if isinstance(r, list) else r
            rings.append([move(p, k, rr) for k in ns])
            normals.append(ns)
        if caps:
            self.face(rings[0], mat, sub(pts[0], pts[1]))
            self.face(rings[-1], mat, sub(pts[-1], pts[-2]))
        for i, (a, b) in enumerate(itertools.pairwise(rings)):
            for j in range(n):
                k = (j + 1) % n
                ns = [normals[i][j], normals[i][k], normals[i + 1][k], normals[i + 1][j]]
                self.face([a[j], a[k], b[k], b[j]], mat, centroid(ns), normals=ns)

    def buckle(self, p, d, r=0.015, mat=steel, n=6):
        self.rod(p, move(p, d, r * 0.38), r, mat, n, caps=(None, mat))

    def label(self, p, u, v, s, h, mat=ink, spacing=0.17, width=0.65, slant=0):
        """Custom condensed maritime stencil. h is cap height."""
        w = width * h
        step = (width + spacing) * h
        for i, ch in enumerate(s):
            if ch == " ":
                continue
            for shape in glyphs[ch]:
                poly = [((x / 6 - 0.5) * w + slant * (y / 10 - 0.5) * h, (y / 10 - 0.5) * h) for x, y in shape]
                self.plate(move(p, u, step * (i - (len(s) - 1) * 0.5)), u, v, poly, mat, True)

    def logo(self, p, u, v, h, mat=orange):
        for i in (-1, 0, 1):
            self.plate(
                move(p, u, i * 0.49 * h),
                u,
                v,
                [(x * h, y * h) for x, y in ((-0.36, -0.5), (-0.065, -0.5), (0.36, 0.5), (0.065, 0.5))],
                mat,
            )

    def save(self, name, ao=48, occluders=None, ao_strength=0.71, grade=None, preview=False):
        a = np.array(self.v, dtype=np.float32)
        f = np.array(self.f, dtype=np.int32)
        # Filter collapsed and sub-pixel faces before the engine import.
        v = a[f, :3]
        normal = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
        area = np.linalg.norm(normal, axis=1)
        keep = area > 3e-9
        bad = np.flatnonzero((np.einsum("ij,ij->i", normal, a[f, 3:6].sum(axis=1)) < 0) & keep)
        if len(bad):
            if len(bad) > 0:
                print(f"  {len(bad)} reversed triangles corrected; first position {v[bad[0], 0]}")
            f[bad] = f[bad, ::-1]
        f = f[keep]
        if not np.all(np.isfinite(a)) or np.any(abs(np.linalg.norm(a[:, 3:6], axis=1) - 1) > 0.0005):
            raise ValueError("bad normals")
        used = np.unique(f)
        remap = np.zeros(len(a), dtype=np.int32)
        remap[used] = np.arange(len(used))
        f = remap[f]
        a = a[used]
        a[:, :8] = np.round(a[:, :8], 6)
        a[a == 0] = 0
        a, ix = np.unique(a.view(np.dtype((np.void, a.dtype.itemsize * a.shape[1]))).ravel(), return_inverse=True)
        a = a.view(np.float32).reshape(-1, 15)
        f = ix[f].astype(np.int32)
        if ao:
            occl = bake_ao(a, f, ao, occluders)
            a[:, 12:] *= 1 - ao_strength * occl[:, None] * (a[:, 10:11] < 0.1)
        if grade is not None:
            grade(a)
        # A deterministic slight micro-variation over painted vertices.
        xyz = a[:, :3]
        noise = np.cos(xyz @ np.array([5.1, 3.8, 11.3])) * 0.012 + np.sin(xyz @ np.array([17.1, 8.2, 5.3])) * 0.015
        a[:, 12:] *= 1 + noise[:, None] * (a[:, 11:12] != 5)
        a[:, 8] = np.clip(a[:, 8] + noise, 0, 1)
        out = np.zeros(len(a), dtype=[("data", "<12f"), ("c", "u1", 4)])
        out["data"] = a[:, :12]
        out["c"][:, :3] = np.clip(np.rint(a[:, 12:]), 0, 255).astype("u1")
        out["c"][:, 3] = 255
        path = (TMP if preview else ART) / (name + ".rip")
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".partial")
        with tmp.open("wb") as h:
            h.write(struct.pack("<4sII", b"RIP1", len(a), len(f)))
            h.write(out.tobytes())
            h.write(f.tobytes())
        os.replace(tmp, path)
        print(
            f"{name:24s}  {len(f):7d} tris  {len(a):7d} verts  bounds {xyz.min(axis=0).round(3)} / {xyz.max(axis=0).round(3)}"
        )
        return a, f


def bake_ao(a, f, samples, occluders):
    from embreex import rtcore_scene
    from embreex.mesh_construction import TriangleMesh

    scene = rtcore_scene.EmbreeScene()
    xyz = np.ascontiguousarray(a[:, :3], "f")
    normals = np.ascontiguousarray(a[:, 3:6], "f")
    meshes = [TriangleMesh(scene, xyz, f)]
    if occluders:
        for m, g in occluders:
            meshes.append(TriangleMesh(scene, np.ascontiguousarray(m[:, :3], "f"), np.ascontiguousarray(g, "i")))
    # Cosine-weighted Hammersley partial stratification. Short-range contact
    # shading only. Let the real-time environment handle key and sky illumination.
    i = np.arange(samples, dtype="f") + 0.5
    rr = np.sqrt(i / samples)
    ang = (i * 2.39996323).astype("f")
    offsets = np.stack([rr * np.cos(ang), rr * np.sin(ang), np.sqrt(1 - i / samples)], axis=1)
    v = np.cross(normals, np.where(abs(normals[:, 0:1]) < 0.9, np.array(X, "f"), np.array(Y, "f")))
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    u = np.cross(v, normals)
    basis = np.stack([u, v, normals], axis=1)
    occ = np.zeros(len(a), dtype="f")
    for start in range(0, len(a), 4000):
        seg = slice(start, start + 4000)
        org = np.repeat(xyz[seg] + normals[seg] * 0.003, samples, axis=0)
        dirs = (offsets @ basis[seg]).reshape(-1, 3)
        hit = scene.run(org, dirs, query="DISTANCE").reshape(-1, samples)
        hit = np.minimum(hit, 10.0)
        occ[seg] = np.mean(0.52 * np.exp(-hit * 3.1) + 0.48 * np.exp(-hit * 18.5), axis=1)
    return occ


# Glyph paths in a 6 x 10 design grid. Open bowls are stencil bridges.
glyphs = {}


def glyph(c, *paths):
    glyphs[c] = [[(int(x, 16), int(y, 16)) for x, y in path.split()] for path in paths]


glyph("0", "3a 1a 09 01 10 30 32 22 28 38", "3a 5a 69 61 50 30 32 42 48 38")
glyph("1", "03 04 28 2a 4a 40 20 26")
glyph("2", "00 04 47 48 28 27 07 09 1a 5a 69 66 23 22 62 60")
glyph("3", "00 02 42 44 24 26 46 48 08 0a 5a 69 66 55 64 61 50")
glyph("4", "40 43 03 05 2a 4a 15 45 47 67 60")
glyph("5", "00 02 42 44 04 0a 6a 68 28 26 56 65 61 50")
glyph("6", "02 22 28 58 6a 1a 09", "00 01 41 44 34 36 56 65 61 50")
glyph("7", "10 38 08 0a 6a 69 30")
glyph("8", "10 01 04 15 06 09 1a 2a 20", "40 4a 5a 69 66 55 64 61 50", "24 44 46 26", "21 41 42 22", "28 48 49 29")
glyph("9", "00 02 42 4a 5a 69 61 50", "44 14 05 09 1a 4a 48 28 26 46")
glyph("A", "00 2a 4a 60 40 35 25 20", "24 44 43 23")
glyph("B", "00 20 2a 0a", "30 50 61 64 55 66 69 5a 3a 38 48 46 36 34 44 42 32")
glyph("C", "5a 1a 09 01 10 50 61 63 43 42 22 28 48 47 67 69")
glyph("D", "00 20 2a 0a", "30 50 61 69 5a 3a 38 48 42 32")
glyph("E", "00 60 62 22 24 54 56 26 28 68 6a 0a")
glyph("F", "00 20 24 54 56 26 28 68 6a 0a")
glyph("G", "5a 1a 09 01 10 50 61 66 36 34 44 42 22 28 48 47 67 69")
glyph("H", "00 20 24 44 40 60 6a 4a 46 26 2a 0a")
glyph("I", "00 60 62 42 48 68 6a 0a 08 28 22 02")
glyph("J", "03 23 22 42 4a 6a 61 50 10 01")
glyph("K", "00 20 24 40 60 35 6a 4a 26 2a 0a")
glyph("L", "00 60 62 22 2a 0a")
glyph("M", "00 20 26 34 46 40 60 6a 4a 37 2a 0a")
glyph("N", "00 20 26 40 60 6a 4a 44 2a 0a")
glyph("O", "3a 1a 09 01 10 30 32 22 28 38", "3a 5a 69 61 50 30 32 42 48 38")
glyph("P", "00 20 2a 0a", "34 54 65 69 5a 3a 38 48 46 36")
glyph("Q", "1a 09 01 10 40 61 69 5a 48 42 22 28 48 5a", "33 43 60 50")
glyph("R", "00 20 2a 0a", "30 50 34 54 65 69 5a 3a 38 48 46 36")
glyph("S", "00 02 42 44 14 05 09 1a 6a 68 28 26 56 65 61 50")
glyph("T", "20 40 48 68 6a 0a 08 28")
glyph("U", "0a 01 10 50 61 6a 4a 42 22 2a")
glyph("V", "0a 20 40 6a 4a 35 25 2a")
glyph("W", "0a 10 20 33 40 50 6a 4a 44 36 24 2a")
glyph("X", "00 20 33 40 60 45 6a 4a 37 2a 0a 25")
glyph("Y", "20 40 44 6a 4a 36 2a 0a 24")
glyph("Z", "00 02 38 08 0a 6a 68 32 62 60")
glyph("-", "04 64 66 06")
glyph("/", "00 20 6a 4a")
glyph("+", "04 24 22 42 44 64 66 46 48 28 26 06")
glyph(".", "20 40 42 22")
