"""Formers, shell sampling and maritime rescue livery for HALCYON 82."""

from bisect import bisect_right
from itertools import pairwise

import numpy as np
from drydock import (
    NZ,
    P,
    Z,
    add,
    cross,
    light,
    mix,
    move,
    scale,
    sub,
    unit,
)

# Direct body colors. The hull and leading-edge anti-ice panels are enamel.
# The wearing surfaces on the underside have a coarser finish.
shell = P("dfded1", 0.39, 0.24)
fairing = P("c7cdc7", 0.45, 0.29)
edge = P("abaea2", 0.51, 0.32)
tough = P("b6b9b0", 0.53, 0.39, tex=4, freq=0.76)
red = P("df4924", 0.41, 0.25)
coral = P("fa6123", 0.39, 0.22)
apricot = P("fa8927", 0.39, 0.24)
saffron = P("ffb735", 0.4, 0.22)
flare = P("fcd984", 0.47, 0.16)
spine = P("203b43", 0.46, 0.42)
sea = P("2d4d55", 0.41, 0.31)
glacier = P("427477", 0.44, 0.36)
weave = P("273842", 0.53, 0.56, tex=3, freq=1.19)
titanium = P("7c8380", 0.36, 0.79, tex=4)
sill = P("4e5e62", 0.54, 0.48, tex=4)
slate = P("525e61", 0.57, 0.32)
pitchblack = P("171f23", 0.54, 0.29)
inside = P("222f30", 0.76, 0.18, tex=4)
lens = P("1d4655", 0.108, 0.63, tex=5)
smoke = P("13232a", 0.123, 0.51, tex=5)
sky = P("396472", 0.12, 0.54, tex=5)
wick = light("ffac4a", 5.5)
bulb = light("ffd495", 8.5)
spot = light("f9fcff", 12.5)
pearl = light("cee9e4", 4.3)
redice = light("ff5333", 6.4)
greenice = light("60fcca", 5.7)


def reflected(p, hand):
    return p[0], p[1] * hand, p[2]


def span(seq, start, end):
    return [start, *(x for x in seq if start < x < end), end]


def sample(seq, value):
    index = max(0, min(len(seq) - 2, bisect_right(seq, value) - 1))
    fraction = (value - seq[index]) / (seq[index + 1] - seq[index])
    return index, fraction


class Skin:
    """A lofted half-shell, with tangent frames for flush paint and hardware.

    First coordinate runs through body stations. The second runs along the
    section from the keel to the crown, or around a wing. All details use
    the same sampled surface, keeping them attached at reduced detail.
    """

    def __init__(self, stations, indices, sections, orientation=1):
        self.x = stations
        self.t = indices
        self.sections = sections
        self.orientation = orientation
        self.vertices = {}
        self.normals = {}

    def point(self, x, t):
        found = self.vertices.get((x, t))
        if found is not None:
            return found
        i, f = sample(self.x, x)
        k, g = sample(self.t, t)
        a, b = self.sections[i : i + 2]
        p = mix(mix(a[k], a[k + 1], g), mix(b[k], b[k + 1], g), f)
        self.vertices[x, t] = p
        return p

    def tangents(self, x, t):
        p = self.point(x, t)
        # Average incident unit tangents. A narrow damper around the join
        # keeps the lighting continuous over unequal former spacing.
        dx = 0.004
        dt = 0.004
        a = unit(add(unit(sub(p, self.point(x - dx, t))), unit(sub(self.point(x + dx, t), p))))
        b = unit(add(unit(sub(p, self.point(x, t - dt))), unit(sub(self.point(x, t + dt), p))))
        return a, b

    def normal(self, x, t):
        found = self.normals.get((x, t))
        if found is not None:
            return found
        a, b = self.tangents(x, t)
        normal = scale(unit(cross(b, a)), self.orientation)
        self.normals[x, t] = normal
        return normal

    def on(self, x, t, lift=0.0):
        return move(self.point(x, t), self.normal(x, t), lift)

    def frame(self, x, t, lift=0.0, side=1):
        p = reflected(self.on(x, t, lift), side)
        u = reflected(self.tangents(x, t)[0], side)
        n = reflected(self.normal(x, t), side)
        u = scale(u, side)
        v = unit(cross(u, n))
        return p, u, v, n

    def panel(self, d, xx, tt, mat, lift=0.0, smooth=True):
        for x, y in pairwise(xx):
            for a, b in pairwise(tt):
                paint = mat(x, y, a, b) if callable(mat) else mat
                if paint is None:
                    continue
                pair = ((x, a), (y, a), (y, b), (x, b))
                ps = [self.on(i, k, lift) for i, k in pair]
                normals = [self.normal(i, k) for i, k in pair] if smooth else None
                out = self.normal(0.5 * (x + y), 0.5 * (a + b))
                d.face(ps, paint, out, normals=normals)

    def cover(self, d, mat):
        self.panel(d, self.x, self.t, mat)

    def strip(self, d, x0, x1, t0, t1, mat, lift=0.018, smooth=True):
        self.panel(d, span(self.x, x0, x1), span(self.t, t0, t1), mat, lift, smooth)

    def rail(self, d, x0, x1, t0, t1, r, mat, n=6, lift=0.012):
        values = span(self.x, x0, x1) if x0 != x1 else span(self.t, t0, t1)
        if x0 != x1:
            points = [self.on(x, t0 + (t1 - t0) * (x - x0) / (x1 - x0), lift) for x in values]
        else:
            points = [self.on(x0, t, lift) for t in values]
        d.hose(points, r, mat, n)

    def seal(self, d, x0, x1, t0, t1, r, mat):
        for x in (x0, x1):
            self.rail(d, x, x, t0, t1, r, mat)
        for t in (t0, t1):
            self.rail(d, x0, x1, t, t, r, mat)


def weather(a, part):
    """Sun-faded paint, salt oxidation and a little cooling exhaust staining."""
    x, y, z = a[:, :3].T.astype(float)
    nz = a[:, 5].astype(float)
    c = a[:, 12:15]
    paint = (a[:, 10] < 0.1) & (a[:, 11] != 5)
    oxide = np.sin(x * 11.31 + y * 7.7 + z * 13.9) * 0.5 + np.cos(x * 7.17 - z * 17.82 - y * 1.25) * 0.5
    large = np.cos(x * 1.86 + z * 2.7 - y * 4.44) * 0.5 + np.sin(x * 6.9 + y * 1.02 + z * 1.1) * 0.5
    fade = (0.024 + 0.018 * large + 0.035 * np.maximum(nz, 0.0)) * paint
    c[:] += (201.0 - c) * fade[:, None]
    line = np.maximum(0.0, oxide - 0.43) ** 2
    oxidation = (0.036 * large - 0.22 * line) * paint
    c[:] *= 1.0 + oxidation[:, None]
    if part == "halcyon":
        streak = np.exp(-(((np.abs(y) - 3.91) / 1.01) ** 2) - ((x + 6.6) / 2.4) ** 2) * np.clip(-nz + 0.12, 0.0, 1.0)
        c[:] *= 1.0 - (0.133 * streak * paint)[:, None]
    elif part == "halcyon_pod":
        streak = np.clip((-x - 1.6) * 0.68, 0.0, 1.0) * (0.071 + 0.133 * (0.5 + 0.5 * oxide))
        c[:] *= 1.0 - (streak * paint)[:, None]
    a[:, 8] = np.clip(a[:, 8] + (0.035 * oxide + 0.047 * line) * paint, 0.0, 1.0)


def area(a, b, p):
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def clip_marking(poly, a, b, direction):
    """Clip a convex piece of the painted graphic to an airfoil edge."""
    out = []
    prev = poly[-1]
    d0 = area(a, b, prev) * direction
    for p in poly:
        d1 = area(a, b, p) * direction
        if (d0 > 0) != (d1 > 0):
            t = d0 / (d0 - d1)
            out.append((prev[0] + (p[0] - prev[0]) * t, prev[1] + (p[1] - prev[1]) * t))
        if d1 > 0:
            out.append(p)
        prev, d0 = p, d1
    return out


def conform_markings(d, h, shapes, mat, up):
    """Split the long curved decals at the exact wing triangles.

    Preserves the underlying airfoil normals and puts paint 1.8 mm above its
    surface, including the sharply curved leading edge and the canted fins.
    """
    from drydock import earclip

    pieces = []
    for shape in shapes:
        for i, j, k in earclip(shape):
            tri = [shape[i], shape[j], shape[k]]
            xx, yy = zip(*tri)
            pieces.append((min(xx), max(xx), min(yy), max(yy), tri))
    for x, y in pairwise(h.x):
        candidates = [p for p in pieces if p[3] > x and p[2] < y]
        if not candidates:
            continue
        for t, u in pairwise(h.t):
            if (t >= 6) != up:
                continue
            quad = ((x, t), (y, t), (y, u), (x, u))
            for ix in ((0, 1, 2), (0, 2, 3)):
                a, b, c = [h.point(*quad[i]) for i in ix]
                xmin = min(a[0], b[0], c[0])
                xmax = max(a[0], b[0], c[0])
                signed = area(a, b, c)
                if abs(signed) < 1.0e-10:
                    continue
                na, nb, nc = [h.normal(*quad[i]) for i in ix]
                for left, right, _, _, piece in candidates:
                    if left > xmax or right < xmin:
                        continue
                    p = piece
                    for start, end in ((a, b), (b, c), (c, a)):
                        p = clip_marking(p, start, end, signed)
                        if len(p) < 3:
                            break
                    if len(p) < 3:
                        continue
                    xyz = []
                    normals = []
                    for q in p:
                        w1 = area(a, q, c) / signed
                        w2 = area(a, b, q) / signed
                        w0 = 1.0 - w1 - w2
                        z = a[2] * w0 + b[2] * w1 + c[2] * w2
                        xyz.append((q[0], q[1], z + (0.0018 if up else -0.0018)))
                        normals.append(unit(add(scale(na, w0), add(scale(nb, w1), scale(nc, w2)))))
                    for i in range(1, len(xyz) - 1):
                        ix3 = (0, i, i + 1)
                        if abs(area(p[0], p[i], p[i + 1])) < 1.0e-7:
                            continue
                        d.face(
                            [xyz[q] for q in ix3],
                            mat,
                            Z if up else NZ,
                            uv=[p[q] for q in ix3],
                            normals=[normals[q] for q in ix3],
                        )
