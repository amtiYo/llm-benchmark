"""MV Caldera, a broken island freighter.

Each section has a local origin in the breach. Unit lengths are meters. The
same geometry definitions generate flat-yaw collision, loot, and entry routes.
"""

from __future__ import annotations

import itertools
import json
import os
import random
import sys
from math import atan2, ceil, cos, degrees, pi, radians, sin, tau

import numpy as np
from drydock import (
    ART,
    NX,
    NY,
    NZ,
    ORIGIN,
    TMP,
    Dock,
    P,
    X,
    Y,
    Z,
    add,
    alloy,
    amber,
    canvas,
    coord,
    corner_rect,
    cross,
    glass,
    go,
    graph,
    iron,
    light,
    mix,
    move,
    norm,
    opaque,
    red,
    rot_x,
    rot_y,
    rot_z,
    rubber,
    scale,
    seal,
    shadow,
    steel,
    sub,
    tire,
    transform,
    unit,
)

D = 5.20
W = 10.4
H = 2.59
L = 12.18
B = 2.44
SWIM = -0.68
GANGWAY = 11.72
DISTANCE = 0.60
STEPS = 24
START = 7.3
END = START + DISTANCE * STEPS

indigo = P("17343f", 0.59, 0.31, tex=4, freq=0.73)
marine = P("23616a", 0.58, 0.29, tex=4, freq=0.78)
deep = P("17414a", 0.64, 0.24, tex=4, freq=0.72)
bluegrey = P("56686a", 0.67, 0.31, tex=4, freq=0.83)
keel = P("9d3525", 0.69, 0.13, tex=4, freq=0.67)
scum = P("444333", 0.72, 0.09, tex=6, freq=0.81)
plank = P("685848", 0.81, 0.02, tex=2, freq=1.79)
rivets = P("847e70", 0.63, 0.43, tex=4, freq=1.36)
deck = P("606966", 0.75, 0.28, tex=4, freq=0.96)
grip = P("444b47", 0.69, 0.15, tex=7, freq=1.12)
grime = P("333d3b", 0.76, 0.11, tex=4, freq=1.14)
oxide = P("8c4026", 0.81, 0.06, tex=4, freq=1.47)
pitted = P("aa5b32", 0.81, 0.09, tex=4, freq=1.34)
rust = P("662d20", 0.78, 0.09, tex=4, freq=1.23)
aft = P("ddcdb0", 0.69, 0.14, tex=4, freq=0.83)
ivory = P("c8caba", 0.63, 0.16, tex=4, freq=1.03)
yellow = P("e9aa31", 0.57, 0.14, tex=4, freq=0.88)
safety = P("f6c746", 0.49, 0.14, tex=4, freq=0.87)
rescue = P("df491f", 0.52, 0.23, tex=4, freq=0.97)
faded_white = P("dfddc3", 0.69, 0.11, tex=4, freq=1.47)
offblack = P("242d30", 0.65, 0.53, tex=4, freq=0.83)
wire = P("343533", 0.52, 0.58, tex=0, freq=0.81)
chrome = P("a3a099", 0.33, 0.87, tex=0, freq=0.92)
nav = light("fe430d", 5.3)
acid = light("73fff1", 3.3)
lamps = light("ffda93", 3.4)

PROFILES = {
    "bow": [
        (1.8, W),
        (37, W),
        (42, 10.18),
        (46, 9.73),
        (50, 8.94),
        (54, 7.77),
        (57, 6.42),
        (59, 5.25),
        (61, 3.83),
        (62.5, 2.52),
        (63.4, 1.42),
        (64, 0.34),
    ],
    "stern": [(1.8, W), (47, W), (52, 10.20), (56, 9.81), (59, 9.12), (60.5, 8.17), (61, 7.18)],
}


def saturate(k):
    return min(1.0, max(0.0, k))


def intervals(a, b, step):
    n = max(1, ceil(abs(b - a) / step))
    return [(a + (b - a) * i / n, a + (b - a) * (i + 1) / n) for i in range(n)]


class Offshore(Dock):
    """Geometry shared by offshore structures, decks and navigable props."""

    def __init__(self, lod, seed):
        super().__init__(lod, seed)
        self.rail_posts = set()
        self.manifest = {"size": [], "boxes": [], "loot": [], "access": []}

    def collision(self, center, size, yaw=0):
        direction = self.vec(rot_z(yaw)[0])
        assert abs(direction[2]) < 1e-6
        turn = degrees(atan2(direction[1], direction[0]))
        self.manifest["boxes"].append([round(v, 5) for v in (*self.point(center), *size, turn)])

    def solid(self, p, size, mat, k=0, edge=None, omit=()):
        self.collision(p, size)
        self.box(p, size, mat, k if self.lod == 0 else 0, edge, omit)

    def drop(self, x, y, h=D):
        self.manifest["loot"].append([round(v, 5) for v in self.point((x, y, h))])

    def inscription(self, p, n, text, h, mat=faded_white, up=Z, **kwargs):
        """Keep outdoor lettering readable on either mirrored half."""
        pos, normal, v = self.point(p), self.vec(n), self.vec(up)
        u = unit(cross(normal, v))
        w = tuple(zip(*self.w))
        with self.at(scale(transform(w, self.o), -1), w):
            if text == "///":
                self.logo(pos, u, v, h, mat)
            else:
                self.label(pos, u, v, text, h, mat, **kwargs)

    def conn(self, p, q, size, mat):
        """Slender structural tubing."""
        self.rod(p, q, size, mat, 6 if self.lod == 0 else 4, caps=False)

    def line(self, a, b, sag, r, mat=wire, wind=0, n=7):
        # Keep the bend radius large enough for a continuous sweep.
        span = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2
        sag = min(sag, span / (18 * r))
        n = n if self.lod == 0 else 4
        t = [j / n for j in range(n + 1)]
        self.hose(
            [add(mix(a, b, x), (0, wind * 4 * x * (1 - x), -sag * 4 * x * (1 - x))) for x in t],
            r,
            mat,
            5 if self.lod == 0 else 3,
            False,
        )


class Ship(Offshore):
    def __init__(self, section, lod):
        super().__init__(lod, 24510 if section == "bow" else 58152)
        self.section = section
        self.bow = section == "bow"
        self.sign = 1 if self.bow else -1
        self.profile = PROFILES[section]
        self.length = self.profile[-1][0]

    def width(self, x):
        for (u, y), (v, t) in zip(self.profile, self.profile[1:]):
            if x <= v:
                return y + (t - y) * saturate((x - u) / (v - u))
        return self.profile[-1][1]

    def skin(self, x, z, s=1, offset=0):
        """Shell with flared topsides and a pronounced cutwater."""
        f = saturate((x - (40.0 if self.bow else 49.0)) / (self.length - (40.0 if self.bow else 49.0)))
        width = self.width(x)
        dz = D - z
        retract = dz * f * f * (0.412 if self.bow else 0.318)
        side = width * (1 - 0.00023 * max(0, dz - 3.3) ** 2 - 0.0151 * dz * f)
        crush = saturate((4.27 - x) / 2.47) ** 2 * saturate(dz * 3.1)
        flank = crush * (0.31 * sin(z * 3.91) + 0.14 * sin(z * 1.12))
        buckle = crush * (0.44 * sin(z * 4.86) + 0.42 * sin(z * 1.71))
        return (x - retract + buckle, s * (side + offset + flank), z)


def coating(a):
    """Spatial paint bleaching, oxidized areas, deck foot traffic and splash."""
    x, y, z = a[:, :3].T
    c = a[:, 12:]
    painted = (a[:, 11] == 4) & (a[:, 10] == 0)
    f = np.sin(1.37 * x + 0.61 * y - 1.09 * z) * 0.24 + np.sin(0.729 * x - 2.21 * y + 0.247 * z) * 0.16
    f += np.sin(5.61 * x + 0.69 * y + 1.12 * z) * 0.17 + np.sin(0.38 * x + 3.33 * y - 0.743 * z) * 0.16
    f += np.cos(21.3 * x + 12.6 * y + 2.158 * z) * 0.13 + np.sin(15.15 * x - 1.34 * y + 0.476 * z) * 0.14
    down = np.abs(a[:, 5]) < 0.61
    stain = np.clip((0.56 * f + 0.054) * down + (f * 0.27) * (~down), 0, 0.41) * painted
    splash = np.exp(-np.maximum(0, z - 0.2) * 1.61)
    corrosion = np.clip(stain + splash * 0.32 * painted, 0, 0.68)
    tint = np.array([0.89, 0.5, 0.28], np.float32) * np.maximum(66, c.max(1))[:, None]
    c[:] += (tint - c) * corrosion[:, None]
    mud = 0.10 * np.exp(-np.abs(z - D) * 4.65) * down
    c[:] *= (1 + (0.218 * f - 0.34 * splash - mud) * painted)[:, None]


def shell(d, levels, s):
    """Adapt each welded strake to localized stains and the tide line.

    Weathering is interpolated in the plating itself. No detached rust decals
    or projected material, and no new shader permutations, even at close range.
    """
    r = random.Random(4377 + d.sign * 39 + s * 37723)
    stains = []
    xs = {1.8, d.length}
    for (a, w), (b, t) in zip(d.profile, d.profile[1:]):
        xs.update(q for p, q in intervals(a, b, 1.97 if d.lod == 0 else 6.77 if d.lod == 1 else 999))
    if d.lod <= 1:
        for i in range(49 if d.lod == 0 else 14):
            forced = i in range(5)
            x = [4.7, 11.8, 25.44, 38.85, 43.89][i] if forced else r.uniform(2.07, d.length - 0.13)
            width = 0.182 if forced else r.uniform(0.054, 0.225)
            top = 4.46 if forced else r.choice((5.15, 5.1, 4.84, 4.81, 4.33, 2.02, 1.74, 1.4))
            length = r.uniform(1.78, 4.27) if forced else r.uniform(0.29, 2.96)
            stains.append((x, top, width, length, 0.89 if forced else r.uniform(0.39, 1.0)))
            xs.update(
                max(1.8, min(d.length, x + width * t))
                for t in ((-1.6, -0.39, 0.12, 1.39) if not d.lod else (-1.7, 0, 1.7))
            )
        for x in (4.7, 11.8, 25.44, 38.85, 43.89):
            stains.append((x - 0.27, 4.53, 0.088, 1.75, 0.95))
    if not d.lod:
        levels = [
            (-3.3, oxide),
            (-0.11, scum),
            (0.17, keel),
            (0.26, keel),
            (0.48, keel),
            (0.87, keel),
            (1.4, indigo),
            (1.73, deep),
            (2.03, marine),
            (2.62, marine),
            (3.34, marine),
            (3.87, marine),
            (4.33, marine),
            (4.47, marine),
            (4.83, deep),
            (5.09, indigo),
            (D, None),
        ]
    xs = sorted(xs)
    levels_z = [z for z, m in levels]
    cols = []
    for x in xs:
        col = []
        candidates = [q for q in stains if abs(q[0] - x) < 0.72]
        for j, z in enumerate(levels_z):
            if 0.01 < z < 0.51:
                z += sin(x * 2.7) * 0.043 + sin(x * 14.61) * 0.05
            elif z in (2.62, 3.34, 3.87):
                z += r.uniform(-0.17, 0.17)
            strength = 0.0
            for cx, top, w, length, impact in candidates:
                t = (top - z) / length
                if -0.04 < t < 1.17:
                    a = (x - cx + w * 0.31 * sin(z * 5.7 + cx)) / (w * (1.0 - t * 0.52))
                    f = impact * max(0.0, 1.02 - 0.84 * t) * min(1.0, 1.65 / (1.0 + a * a * 2.0))
                    strength = max(strength, f)
            strength = saturate(strength * (1.07 + 0.19 * sin(x * 22.16 + z)))
            hue = r.choice((oxide, oxide, pitted, rust, rust)).c
            luma = (0.84 + 0.16 * r.random()) if z < 0.54 else 0.93 + r.random() * 0.145
            if -0.16 < z < 0.36:
                hue = scum.shade(r.uniform(0.72, 1.24)).c
                strength = max(strength, 1.0 if z < 0.2 else 0.65)
            col.append((d.skin(x, z, s), (x, z), strength, hue, luma))
        cols.append(col)
    for i, (a, b) in enumerate(itertools.pairwise(cols)):
        variation = 0.958 + 0.065 * r.random()
        for j, (z, m) in enumerate(levels[:-1]):
            corners = (a[j], b[j], b[j + 1], a[j + 1])
            base = len(d.v)
            d.face([q[0] for q in corners], m, scale(Y, s), uv=[q[1] for q in corners])
            if len(d.v) == base:
                continue
            for k, (_, _, t, h, f) in enumerate(corners):
                c = [(u * (1 - t) + v * t) * f * variation for u, v in zip(m.c, h)]
                d.v[base + k] = (*d.v[base + k][:12], *c)


def sides(d):
    # Equally spaced paint layers simplify to the same silhouette at range.
    levels = [
        (-3.3, oxide),
        (-0.21, scum),
        (0.21, keel),
        (1.4, indigo),
        (1.73, deep),
        (2.03, marine),
        (4.33, marine),
        (4.83, deep),
        (5.09, indigo),
        (D, None),
    ]
    if d.lod == 1:
        levels = [(-3.3, keel), (1.4, indigo), (1.86, marine), (4.83, deep), (D, None)]
    elif d.lod >= 2:
        levels = [(-2.2, keel), (1.4, marine), (D, None)]
    n = (2.1, 7.0, 220.0, 220.0)[d.lod]
    r = random.Random(1741 + d.sign)
    pairs = []
    for (x0, w0), (x1, w1) in zip(d.profile, d.profile[1:]):
        pairs += intervals(x0, x1, n)
        cuts = intervals(x0, x1, 999)
        delta = 0.31 if x0 < 58 else 0.37
        if abs(w1 - w0) > delta:
            cuts = intervals(x0, x1, (x1 - x0) * delta / abs(w1 - w0))
        for xa, xb in cuts:
            d.collision(((xa + xb) / 2, 0, 1.1), (xb - xa, d.width((xa + xb) / 2) * 2, 2 * (D - 1.1)))
    for s in (-1, 1):
        shell(d, levels, s)
    for (z0, mat), (z1, _) in itertools.pairwise(levels):
        d.face([d.skin(d.length, z, s) for z, s in ((z0, -1), (z0, 1), (z1, 1), (z1, -1))], mat, X)
    # A segmented deck catches the baked contact shading under each stack.
    strips = (18, 6, 2, 1)[d.lod]
    for x0, x1 in pairs:
        m = deck.shade(r.uniform(0.938, 1.038))
        d.patch(
            (x0, -d.width(x0), D), (x1, -d.width(x1), D), (x1, d.width(x1), D), (x0, d.width(x0), D), m, Z, 1, strips
        )
    if d.lod >= 3:
        return
    # Segmented coamings with gaps for both access stair landings.
    for s in (-1, 1):
        with d.at(ORIGIN, (X, scale(Y, s), Z)):
            edge = [(2.1, W), (END - 0.15, W), (END + 3.02, W)] + d.profile[1:]
            for j, ((x, w), (u, v)) in enumerate(itertools.pairwise(edge)):
                if j == 1:
                    continue
                a, b = (x, w - 0.088, D + 0.106), (u, v - 0.088, D + 0.106)
                d.bar(a, b, 0.203, 0.32, bluegrey)
                if d.lod == 0:
                    d.bar(move(a, Z, 0.17), move(b, Z, 0.17), 0.222, 0.044, rivets)
                if d.lod >= 2:
                    continue
                # Broken stretches of lifeline indicate where the storm tore the rail out.
                for k, (lo, hi) in enumerate(intervals(0.0, 1.0, 2.85 / norm(sub(a, b)))):
                    if j == 0 and k in (0, 1, 3):
                        continue
                    if j == 2 and k in (1, 2, 5):
                        continue
                    if j > 2 and j % 5 == 4:
                        continue
                    pa, pb = mix(a, b, lo), mix(a, b, hi)
                    q1 = move(pa, Z, 0.85)
                    q2 = move(pb, Z, 0.85 if j or k > 1 else 0.49)
                    d.conn(pa, q1, 0.044, rivets)
                    d.conn(q1, q2, 0.04, ivory)
                    if d.lod == 0:
                        d.conn(mix(pa, q1, 0.55), mix(pb, q2, 0.55), 0.024, iron)
                        d.conn(pa, move(pa, Z, 0.31), 0.064, oxide)
            if d.lod <= 1:
                hull_details(d, s)


def hull_details(d, s):
    # Freeboard lettering, salt marks and draft boards.
    x = 32.4 if d.bow else 34.05
    d.inscription(
        d.skin(x, 3.294, 1, 0.013),
        Y,
        "CALDERA" if d.bow else "OROA 09",
        1.852,
        faded_white,
        width=0.62,
        spacing=0.135,
        slant=0.055,
    )
    d.inscription(d.skin(x - 6.64, 3.29, 1, 0.014), Y, "///", 1.625, rescue)
    if d.lod:
        return
    for p in (4.72, 36.69):
        for j in range(15):
            z = 0.31 + j * 0.135
            d.mark(d.skin(p, z, 1, 0.03), X, Z, 0.374 if j % 5 == 0 else 0.19, 0.045, ivory)
            if j % 5 == 0:
                d.inscription(d.skin(p + 0.424, z + 0.039, 1, 0.052), Y, str(3 + j // 5), 0.218, ivory)
    for x in (4.7, 11.8, 25.44, 38.85, 43.89):
        pos = d.skin(x, 4.58, 1, 0.02)
        d.mark(pos, X, Z, 0.78, 0.28, offblack, 0.107)
        d.mark(add(pos, (0, 0.022, 0.021)), X, Z, 0.58, 0.178, shadow, 0.075)
    for x in (2.2, 5.3, 26.9, 37.4):
        for q in (0, 0.28):
            d.mark(d.skin(x + q, 4.14, 1, 0.024), X, Z, 0.084, 1.22, bluegrey)
    for x in (8.4, 14.4, 20.4, 26.4, 32.4, 38.4):
        p = d.skin(x, 4.99, 1, 0.056)
        d.mark(p, X, Z, 0.82, 0.083, faded_white)


def deck_paint(d):
    if d.lod > 1:
        return
    r = random.Random(780)
    end = 42.4 if d.bow else 33.25
    for s in (-1, 1):
        for x0, x1 in intervals(2.14, end, 2.6):
            d.mark(
                ((x0 + x1) / 2, 7.78 * s, D + 0.002), Y, X, 0.087, x1 - x0 - 0.127, yellow.shade(r.uniform(0.62, 1.0))
            )
            if d.lod == 0:
                d.mark(((x0 + x1) / 2, 9.47 * s, D + 0.002), Y, X, 0.054, x1 - x0 - 0.108, ivory.shade(0.79))
        for x in (6.2, 12.41, 17.92, 24.4, 31.9):
            c = (x, 8.65 * s, D + 0.0026)
            d.plate(
                c,
                Y,
                X,
                [(-0.39, -0.29), (0, 0.03), (0.39, -0.29), (0.39, -0.06), (0, 0.29), (-0.39, -0.06)],
                yellow,
                True,
            )
            if d.lod == 0:
                d.plate(
                    move(c, X, -0.35),
                    Y,
                    X,
                    [(-0.39, -0.29), (0, 0.03), (0.39, -0.29), (0.39, -0.06), (0, 0.29), (-0.39, -0.06)],
                    faded_white,
                    True,
                )
    if d.lod:
        return
    for x0, x1 in intervals(2.0, d.length - 1.5, 2.67):
        w = d.width(x1) - 0.33
        d.mark((x1, 0, D + 0.0007), Y, X, w * 2, 0.031, grime)
        for y in range(-9, 10, 3):
            if abs(y) < w:
                d.mark(((x0 + x1) * 0.5, y, D + 0.0012), Y, X, 0.017, x1 - x0, grime)
        for j in range(4):
            x = r.uniform(x0, x1)
            y = r.uniform(-w, w)
            a = r.uniform(0.032, 0.19)
            d.plate(
                (x, y, D + 0.0015),
                Y,
                X,
                [(-a, 0), (0.73 * a, -0.27 * a), (2.3 * a, 0.7 * a), (0.26 * a, 1.12 * a)],
                r.choice((oxide, grime, iron, deck)),
            )
    for x in (3.77, 17.66, 31.97):
        for y in (-7.66, -1.62, 1.62, 7.66):
            a = 1 if y > 0 else -1
            d.mark((x, y, D + 0.0029), Y, X, 0.79, 0.147, safety)
            d.mark((x + 0.41, y - 0.315 * a, D + 0.0029), Y, X, 0.16, 0.68, safety)


def ripped_plate(d, p, q, r, t, m, normal):
    # The free edge is visibly bent. A second skin catches the reflected ocean fill.
    d.face([p, q, r, t], m, normal)
    d.face([t, r, q, p], m.shade(0.51), scale(normal, -1))
    if d.lod == 0:
        d.bar(q, r, 0.069, 0.053, pitted)


def breach(d):
    r = random.Random(6312 + d.sign * 33)
    # The bulkhead remains watertight. Everything forward of it is torn shell.
    d.collision((1.57, 0, 1.10), (0.46, 20.66, 8.2))
    d.face([(1.818, y, z) for z, y in ((-3.3, -10.13), (-3.3, 10.13), (D, W), (D, -W))], offblack, NX)
    if d.lod >= 3:
        return
    # Buckled lower ends of frame members and exposed stiffeners.
    for i in range(-5, 6):
        y = i * 1.94
        a = (1.74, y, -2.14)
        b = (1.54, y + r.uniform(-0.24, 0.24), r.uniform(1.3, 3.8))
        c = (1.48, y + 0.17, D - 0.15)
        d.bar(a, b, 0.26, 0.31, r.choice((oxide, iron, rust)))
        d.bar(b, c, 0.25, 0.32, r.choice((oxide, grime, iron)))
        if d.lod < 2:
            d.bar(add(b, (-0.13, 0, 0)), add(c, (-0.14, 0, 0)), 0.38, 0.093, oxide, up=NX)
            if i % 2 == 0:
                d.bar((1.68, y, 1.27), (0.84, y + 1.74, 2.18), 0.16, 0.19, grime)
                d.box((1.55, y + 1.09, 2.97), (0.43, 1.37, 1.38), r.choice((grime, oxide, iron)))
    if d.lod < 2:
        for i in (-1, 1):
            d.box((1.28, 5.1 * i, 2.09), (0.43, 9.98, 0.26), oxide)
            d.box((1.212, 5.1 * i, 4.52), (0.55, 9.98, 0.39), iron)
    for s in (-1, 1):
        with d.at(ORIGIN, (X, scale(Y, s), Z)):
            # Flared side sheets and stringers.
            points = []
            for j in range(13):
                z = -2.6 + j * 0.65
                w = 0.51 if j % 2 else 1.12
                x = 0.37 + r.uniform(-1.12, 0.74) * w
                if j == 6 or j == 9:
                    x = -1.52
                points.append((x, 10.41 + r.uniform(-0.99, 0.64), z))
            for j, (a, b) in enumerate(itertools.pairwise(points)):
                m = keel if j < 6 else marine
                p = d.skin(1.8, a[2])
                q = d.skin(1.8, b[2])
                ripped_plate(d, p, a, b, q, m.shade(r.uniform(0.72, 1.04)), Y)
                if j % 2 == 0:
                    d.bar(p, a, 0.13, 0.091, oxide)
            if d.lod == 0:
                d.conn((1.53, 10.01, 4.99), (-1.28, 9.42, 5.82), 0.068, ivory)
                d.line((1.84, 10.36, 5.51), (-1.27, 9.45, 5.81), 1.87, 0.047, wire)
                d.hose(
                    [(0.28, 9.79, 4.36), (-0.39, 9.01, 3.95), (-1.01, 8.67, 1.73), (-1.25, 8.67, -1.23)],
                    0.122,
                    oxide,
                    6,
                )
    y = -W
    while y < W - 0.01:
        b = min(W, y + r.uniform(0.42, 1.35))
        if b > W - 0.18:
            b = W
        edge = (r.uniform(0.12, 1.52), y, D + r.uniform(-1.39, 0.22))
        end = (r.uniform(-0.48, 1.34), b, D + r.uniform(-1.09, 0.21))
        ripped_plate(d, (1.807, y, D), edge, end, (1.807, b, D), r.choice((oxide, deck, deck, bluegrey)), Z)
        if d.lod <= 1:
            d.bar((2.02, b, D - 0.24), (end[0] - 0.21, b, end[2] - 0.22), 0.17, 0.23, oxide)
        y = b
    if d.lod > 1:
        return
    # Torn corrugated liners. Their etched pale stripe makes the split legible from a boat.
    for j in range(15):
        y = r.uniform(-9.92, 9.74)
        z = r.uniform(2.44, 4.81)
        w = r.uniform(0.31, 1.52)
        p0 = (1.24, y, z)
        p1 = (1.29, y + w, z + r.uniform(-0.29, 0.29))
        q0 = (r.uniform(-1.25, 0.84), y - 0.47, z - r.uniform(0.13, 2.14))
        q1 = (q0[0] + 0.12, y + w - 0.31, q0[2] + r.uniform(-0.48, 0.46))
        ripped_plate(d, p0, q0, q1, p1, r.choice((bluegrey, oxide, oxide, rust, iron)), NX)
        if d.lod == 0:
            d.bar(mix(p0, q0, 0.62), mix(p1, q1, 0.62), 0.068, 0.064, ivory.shade(0.62))
    for j in range(12):
        y = r.uniform(-9.01, 8.88)
        a = (1.146, y, r.uniform(3.21, 4.61))
        if j < 8:
            d.line(
                a,
                (0.371, y + r.uniform(-4.3, 4.3), r.uniform(1.86, 4.72)),
                r.uniform(0.54, 2.71),
                r.uniform(0.025, 0.079),
                wire,
                0.53,
            )
        else:
            d.hose(
                [
                    a,
                    (0.71, y + 0.08, a[2] - 0.18),
                    (-0.47, y - 0.24, a[2] - 0.88),
                    (-0.87, y + 0.12, 0.8),
                    (-1.27, y + 0.23, -1.0),
                ],
                r.uniform(0.048, 0.107),
                r.choice((wire, wire, oxide, bluegrey)),
                6,
                False,
            )


def stairwall(d, start, end, z0, z1, my, s, base, width):
    # The stair has a reinforced steel foundation. Its skin is sampled in
    # panels so contact shadows stay close to the diagonals and end posts.
    sea = base < 0
    run = end - start
    pitch = (z1 - z0) / run
    origin = start
    top = lambda x: z0 + (x - origin) * pitch - 0.067
    start = max(start, start + (base + 0.04 - top(start)) / pitch)
    mat = marine if sea else ivory
    n = ceil((end - start) / 2.75) if not d.lod else 3
    for j in range(n):
        a, b = start + (end - start) * j / n, start + (end - start) * (j + 1) / n
        xa, xb = top(a), top(b)
        for t, h, m in (
            (0, 0.17, keel if sea else marine),
            (0.17, 0.21, indigo),
            (0.21, 0.89, mat),
            (0.89, 1, bluegrey),
        ):
            v = [
                (a, my, base + t * (xa - base)),
                (b, my, base + t * (xb - base)),
                (b, my, base + h * (xb - base)),
                (a, my, base + h * (xa - base)),
            ]
            d.patch(*v, m.shade(0.964 + 0.062 * sin(j * 3.48)), scale(Y, s), 1 if d.lod else 3, 1 if d.lod else 2)
        d.face(
            [(a, my - s * 0.092, base), (b, my - s * 0.092, base), (b, my - s * 0.092, xb), (a, my - s * 0.092, xa)],
            grime,
            scale(Y, -s),
        )
        if d.lod:
            continue
        d.box((b, my - s * 0.039, (xb + base) * 0.5), (0.114, 0.162, xb - base), iron)
        if xb - base > 0.89:
            d.bar(
                (a, my + s * 0.041, base + 0.061),
                (b, my + s * 0.041, xb - 0.099),
                0.144,
                0.136,
                bluegrey if sea else oxide,
            )
        if xb - base > 1.82:
            d.bar(
                (b, my + s * 0.041, base + 0.063),
                (a, my + s * 0.041, xa - 0.115),
                0.148,
                0.134,
                bluegrey if sea else oxide,
            )
    if s == 1:
        h = z1 - 0.139 - base
        d.box((end - 0.079, my - width * 0.5, base + h * 0.5), (0.112, width, h), mat)
        if not d.lod:
            for j in range(3):
                d.mark((end - 0.011, my - width * 0.5, base + 0.39 + 0.29 * j), NY, Z, width - 0.31, 0.148, grime)
                d.mark((end - 0.008, my - width * 0.5, base + 0.45 + 0.29 * j), NY, Z, width - 0.31, 0.026, rivets)
    if not d.lod and z1 - base > 3.9:
        d.bar((start, my, base + 0.133), (end, my, base + 0.133), 0.238, 0.22, iron)
        for i in range(2):
            x = end - 1.42 - 2.58 * i
            h = top(x) - 0.638
            d.box((x, my + s * 0.103, h), (0.984, 0.087, 0.194), offblack)
            d.mark((x, my + s * 0.152, h), scale(X, s), Z, 0.796, 0.089, lamps if i == 0 else ivory)


def stairway(d, start, y, z0, z1, count, width, run=0.6, outer=(1,), sealed=None):
    """Walkable horizontal treads. A box can extend down to a solid underpinning."""
    rise = (z1 - z0) / count
    end = start + count * run
    assert 0 < rise <= 0.39 and rise / run <= 0.45
    for j in range(count):
        x = start + (j + 0.5) * run
        h = z0 + (j + 1) * rise
        floor = sealed if sealed is not None else h - 0.163
        d.collision((x, y, (h + floor) / 2), (run, width, h - floor))
        if d.lod == 0:
            d.box((x, y, h - 0.05), (run - 0.014, width, 0.10), bluegrey, omit=(-3,))
            d.mark((x, y, h + 0.0012), Y, X, width - 0.198, run - 0.112, grip)
            d.mark((x - run * 0.5 + 0.054, y, h + 0.0018), Y, X, width - 0.044, 0.091, yellow if j % 3 else faded_white)
            d.mark((x - run * 0.5 - 0.004, y, h - 0.046), Y, Z, width - 0.22, 0.075, yellow if j % 3 else faded_white)
            if j % 4 == 0:
                for s in (-1, 1):
                    d.mark((x, y + s * (width * 0.5 - 0.227), h + 0.0023), Y, X, 0.154, 0.302, lamps)
    if d.lod > 0:
        d.bar((start, y, z0 + 0.06), (end, y, z1 + 0.06), width, 0.124, bluegrey)
    for s in (-1, 1):
        my = y + s * width * 0.5
        a, b = (start, my, z0 - 0.093), (end, my, z1 - 0.093)
        d.bar(a, b, 0.117, 0.37, yellow if s in outer else iron)
        if d.lod >= 2:
            continue
        if sealed is not None:
            stairwall(d, start, end, z0, z1, my, s, sealed, width)
        if s not in outer:
            continue
        d.conn(move(a, Z, 1.12), move(b, Z, 1.12), 0.048, yellow)
        d.conn(move(a, Z, 0.74), move(b, Z, 0.74), 0.028, iron)
        for j in range(0, count + 1, 4):
            q = mix(a, b, j / count)
            d.conn(q, move(q, Z, 1.12), 0.051, yellow)
            if not d.lod:
                d.conn(q, move(q, Z, 0.358), 0.069, grime)
                d.conn(move(q, Z, 0.94), move(q, Z, 1.08), 0.055, ivory)
    return end


def gangway(d):
    # Both sides of the hull remain climbable at the trough of a wave.
    for s in (-1, 1):
        with d.at(ORIGIN, (X, scale(Y, s), Z)):
            path = [(START - 1.6, GANGWAY, SWIM), (END + 0.36, GANGWAY, D), (END + 1.14, 8.84, D)]
            d.manifest["access"].append([[round(k, 5) for k in d.point(p)] for p in path])
            d.solid((START - 1.17, GANGWAY, SWIM - 0.21), (2.34, 2.56, 0.42), iron)
            stairway(d, START, GANGWAY, SWIM, D, STEPS, 2.48, DISTANCE, outer=(1,), sealed=-1.07)
            d.solid((END + 1.48, 11.67, D - 0.145), (2.96, 2.644, 0.29), bluegrey, 0.054, rivets)
            if d.lod >= 2:
                continue
            d.box((END + 2.86, 11.667, D - 0.35), (0.19, 2.65, 0.42), yellow)
            d.box((END + 1.485, 12.96, D - 0.184), (2.942, 0.168, 0.37), yellow)
            for x in (END + 0.11, END + 2.82):
                d.conn((x, 12.94, D - 0.36), (x, 10.23, D - 2.99), 0.121, iron)
                d.conn((x, 12.94, D - 0.29), (x, 12.94, D + 1.41), 0.076, yellow)
                d.rod((x, 12.94, D + 1.12), (x, 12.94, D + 1.38), 0.117, acid, 7)
            d.conn((END, 12.94, D + 1.03), (END + 2.84, 12.94, D + 1.03), 0.048, yellow)
            for z in (0.47, 1.04):
                d.conn((END + 2.84, 10.29, D + z), (END + 2.84, 12.94, D + z), 0.041, yellow)
            # Entry beacons at shoulder height for players arriving from the water.
            for x in (9.13, 11.46):
                a = (x, 13.07, -0.41)
                b = (x, 13.07, 2.82)
                d.conn(a, b, 0.083, yellow)
                d.rod(move(b, Z, -0.33), b, 0.115, acid, 8)
            d.box((10.29, 13.07, 1.989), (2.67, 0.147, 1.189), indigo, 0.042, rivets)
            d.inscription((10.29, 13.16, 2.211), Y, "BOARD", 0.39, acid, width=0.694)
            if d.lod:
                continue
            for j in range(3):
                x = 9.35 + j * 0.944
                d.plate(
                    (x, 13.154, 1.657),
                    X,
                    Z,
                    [(-0.29, -0.12), (0.01, 0.08), (0.29, -0.12), (0.29, 0.06), (0.01, 0.26), (-0.29, 0.06)],
                    acid,
                    True,
                )
            for j in range(5):
                d.mark((END + 0.39 + j * 0.516, 11.64, D + 0.0013), Y, X, 2.344, 0.324, grip)
            d.inscription((END + 1.56, 11.5, D + 0.0028), Z, "UP", 0.62, yellow, up=NY)
            for x in (START, END - 1.12):
                d.conn((x, 10.29, 1.73), (x, 10.47, 5.28), 0.062, iron)


# Two broken bays on the afterbody. The foredeck's third bay is an access
# route to the higher tiers. Tunnel containers are open at both ends.
BAYS = {
    "bow": [(10.02, (2, 2, 0, 1, 3), 1), (24.67, (3, 2, 0, 1, 1), 3), (38.91, (1, 1, 1, 2, 2), -1)],
    "stern": [(9.46, (3, 1, 0, 2, 3), 3), (24.1, (2, 2, 0, 3, 1), 1)],
}
ROWS = (-6.08, -3.52, 0.0, 3.52, 6.08)
FREIGHT = tuple(
    P(c, 0.65, 0.23, tex=4, freq=0.94)
    for c in (
        "ab422f",
        "287582",
        "cb6234",
        "31505d",
        "c8caba",
        "dba03d",
        "39737d",
        "c4452a",
        "647f74",
        "3e6e81",
        "dee0cf",
        "bc6337",
        "7d3529",
        "23505a",
        "d18b2c",
        "386866",
    )
)
LIVERIES = {
    "bow": [
        ((7, 4), (1, 3), (), (11,), (12, 6, 5)),
        ((7, 5, 9), (3, 2), (), (1,), (4,)),
        ((5,), (6,), (2,), (8, 12), (1, 2)),
    ],
    "stern": [((3, 2, 6), (4,), (), (1, 14), (7, 10, 12)), ((11, 4), (6, 8), (), (5, 9, 7), (3,))],
}


def freight_side(d, m, index, visible, half):
    e = B * 0.5
    rim = m.shade(0.74).tint("8c5133", 0.22)
    if not visible or d.lod:
        d.mark((0, e - 0.041, H * 0.5), X, Z, half * 2, H - 0.055, m)
        if visible and d.lod == 1:
            for z in (0.063, H - 0.076):
                d.mark((0, e - 0.016, z), X, Z, half * 2, 0.128, rim)
            if index % 3:
                d.inscription((-half * 0.42, e, 1.52), Y, "///", 0.97, faded_white if index % 4 else indigo)
        return
    # Corrugations catch light across an oblique deck view. Each flute
    # returns to a darker valley inset from the perimeter rails.
    pitch = (2 * half - 0.24) / (29 if half > 5 else 14)
    x = -half + 0.12
    r = random.Random(107 * index + 413)
    while x < half - 0.125:
        flap = 0.009 * r.random()
        q = [
            (x + pitch * t, e - y - (flap if y < 0.05 else 0))
            for t, y in ((0, 0.079), (0.31, 0.079), (0.46, 0.018), (0.84, 0.018), (1, 0.079))
        ]
        for j, ((a, u), (b, v)) in enumerate(itertools.pairwise(q)):
            shade = (0.73, 0.91, 1.0, 0.86)[j] * r.uniform(0.918, 1.038)
            d.face([(a, u, 0.076), (b, v, 0.076), (b, v, H - 0.091), (a, u, H - 0.091)], m.shade(shade), Y)
        x += pitch
    for z in (0.064, H - 0.07):
        d.box((0, e - 0.052, z), (2 * half, 0.104, 0.129), rim, omit=(-1, 1, -2))
    for sign in (-1, 1):
        a = (half - 0.071) * sign
        d.box((a, e - 0.063, H * 0.5), (0.142, 0.126, H - 0.126), m.shade(0.73), omit=(-2, 3, -3))
        for z in (0.146, H - 0.146):
            d.mark((a, e + 0.007, z), X, Z, 0.086, 0.093, offblack, 0.022)
    # A manufacturer data plate has its own palette, warning bands and corner dog.
    x = half - 1.026
    d.mark((x, e + 0.002, H - 1.26), X, Z, 0.396, 0.396, yellow, 0.137)
    d.mark((x, e + 0.008, H - 1.26), X, Z, 0.30, 0.294, offblack, 0.112)
    d.inscription((x, e + 0.013, H - 1.26), Y, "7", 0.18, safety)
    d.mark((x, e + 0.009, H - 0.509), X, Z, 1.113, 0.354, grime)
    d.inscription((x, e + 0.018, H - 0.51), Y, f"{index:03d}", 0.246, faded_white)
    if index % 3:
        a = (1.143 if half < 4 else 2.81) * (-1 if index % 7 else 0)
        tx = ("PAC", "ORO", "TUA", "MERU")[index % 4]
        c = faded_white if sum(m.c) < 514 else indigo
        if index % 2 == 1 or half < 4:
            d.inscription((a, e + 0.006, 1.426), Y, "///", 0.992, c)
        else:
            d.mark((a, e + 0.004, 1.446), X, Z, 3.55, 1.128, m.shade(0.85), 0.116)
            d.inscription((a, e + 0.009, 1.443), Y, tx, 0.855, c, width=0.639, slant=0.113)
    for k in range(4):
        # Sparse runs of bare iron at failed paint seams.
        a = r.uniform(-half + 0.167, half - 0.23)
        h = r.uniform(0.09, 0.37)
        d.plate(
            (a, e + 0.011, H - 0.036),
            X,
            Z,
            [(-0.054, 0), (0.049, 0), (0.022, -h), (-0.064, -h * 0.48)],
            oxide.shade(0.78),
        )


def freight_end(d, m, index, door, walk, half):
    e = B * 0.5
    mark = m.tint("694131", 0.23).shade(0.77)
    if walk:
        for s in (-1, 1):
            d.mark((half + 0.007, (e - 0.077) * s, H * 0.5), NY, Z, 0.145, H, yellow)
            if not d.lod:
                for j in range(8):
                    d.plate(
                        (half + 0.012, (e - 0.077) * s, 0.246 + 0.3 * j),
                        NY,
                        Z,
                        [(-0.073, -0.098), (0.073, 0.021), (0.073, 0.148), (-0.073, 0.022)],
                        indigo,
                    )
        for z in (0.054, H - 0.082):
            d.mark((half + 0.009, 0, z), NY, Z, B - 0.23, 0.121, mark)
        d.mark((half + 0.013, 0, H - 0.075), NY, Z, 1.662, 0.074, acid)
        return
    d.mark((half - 0.012, 0, H * 0.5), NY, Z, B, H - 0.027, mark)
    if not door:
        if not d.lod:
            for j in range(8):
                y = -1.047 + 0.299 * j
                d.mark((half - 0.005, y, H * 0.5), NY, Z, 0.206, H - 0.248, m.shade(0.94))
                d.mark((half - 0.002, y - 0.094, H * 0.5), NY, Z, 0.012, H - 0.249, m.shade(1.13))
        return
    for s in (-1, 1):
        y = 0.546 * s
        d.mark((half, y, H * 0.5), NY, Z, 1.033, H - 0.266, m)
        for shift in (-0.367, 0.347):
            v = y + shift
            if not d.lod:
                d.conn((half + 0.031, v, 0.15), (half + 0.031, v, H - 0.151), 0.027, chrome)
                for z in (0.255, 1.18, 2.34):
                    d.mark((half + 0.067, v, z), NY, Z, 0.135, 0.078, iron)
                d.mark((half + 0.077, v + s * 0.11, 0.935), NY, Z, 0.26, 0.044, rivets)
            else:
                d.mark((half + 0.01, v, H * 0.5), NY, Z, 0.049, H - 0.318, rivets)
        if d.lod:
            continue
        for z in (0.448, 1.421, 2.14):
            d.mark((half + 0.033, 1.072 * s, z), NY, Z, 0.19, 0.075, grime)
    if d.lod:
        return
    if index % 2:
        d.mark((half + 0.018, -0.529, 1.92), NY, Z, 0.46, 0.39, yellow)
        d.mark((half + 0.026, -0.529, 1.965), NY, Z, 0.3, 0.028, offblack)
        d.mark((half + 0.026, -0.562, 1.913), NY, Z, 0.233, 0.026, offblack)
        d.mark((half + 0.021, 0.529, 0.516), NY, Z, 0.506, 0.258, ivory.shade(0.77))
    else:
        d.inscription((half + 0.015, -0.521, 2.061), X, "///", 0.255, ivory)
    for j in range(5):
        d.mark((half + 0.013, 0.537, 2.264 - 0.071 * j), NY, Z, 0.48 if j % 2 == 0 else 0.306, 0.03, faded_white)


def tunnel(d, m, half):
    if d.lod > 1:
        return
    e = B * 0.5
    d.mark((0, 0, 0.03), Y, X, B - 0.221, 2 * half, grip)
    d.mark((0, 0, H - 0.134), NY, X, B - 0.218, 2 * half, m.shade(0.57))
    for s in (-1, 1):
        with d.at(ORIGIN, (X, scale(Y, s), Z)):
            d.mark((0, e - 0.132, H * 0.5), NX, Z, 2 * half, H - 0.123, m.shade(0.631))
            if d.lod:
                continue
            for j in range(10):
                x = -half + 0.136 + (half * 2 - 0.272) * j / 9
                d.box((x, e - 0.148, H * 0.5), (0.09, 0.065, H - 0.098), m.shade(0.71), omit=(2, 3, -3))
                d.mark((x, e - 0.184, H - 0.41), NX, Z, 0.074, 0.138, acid if j % 3 == 0 else pale(m))
            for z in (0.229, H - 0.316):
                d.box((0, e - 0.165, z), (2 * half, 0.086, 0.058), ivory.shade(0.61), omit=(2, 1, -1))
            for j in range(8):
                q = -half + 0.82 + j * (half * 2 - 1.64) / 7
                d.mark((q, e - 0.284, 0.045), Y, X, 0.045, 1.034, yellow)
                d.mark((q, e - 0.273, H - 0.149), NY, X, 0.037, 0.953, lamps)
    if not d.lod:
        for j in range(24):
            d.mark((j * 0.505 - half + 0.22, 0, 0.038), Y, X, 1.726, 0.034, grime)


def pale(m):
    return m.tint("efdeb6", 0.59)


def container(d, m, index, visible=(True, True), roof=True, walk=False, half=L * 0.5):
    if d.lod >= 2:
        d.box((0, 0, H * 0.5), (half * 2 - 0.02, B - 0.034, H - 0.042), m, omit=(-3,))
        return
    for s in (-1, 1):
        with d.at(ORIGIN, (X, scale(Y, s), Z)):
            freight_side(d, m, index, visible[int(s > 0)], half)
        with d.at(ORIGIN, (scale(X, s), Y, Z)):
            freight_end(d, m, index, (s == 1) == (index % 2 == 0), walk, half)
    if roof:
        d.mark((0, 0, H), Y, X, B - 0.047, half * 2 - 0.113, m.shade(0.936))
        if not d.lod:
            for j in range(9):
                y = (j - 4) * 0.249
                d.mark((0, y, H + 0.009), Y, X, 0.139, half * 2 - 0.521, m.shade(0.79))
                d.mark((0, y - 0.055, H + 0.016), Y, X, 0.024, half * 2 - 0.516, m.shade(1.065))
            if index % 3 == 1:
                d.inscription((-half * 0.43, 0, H + 0.024), Z, "///", 1.25, ivory, up=Y)
    if walk:
        tunnel(d, m, half)


def cargo(d):
    for row, (x, heights, through) in enumerate(BAYS[d.section]):
        for i, k in enumerate(heights):
            if k == 0:
                continue
            y = ROWS[i]
            walk = i == through
            # Open at both ends, including the collision model of the side walls.
            if walk:
                for s in (-1, 1):
                    d.collision((x, y + s * (B * 0.5 - 0.076), D + H * 0.5), (L, 0.152, H))
                h = (k - 1) * H + 0.171
                d.collision((x, y, D + H * k - h * 0.5), (L, B, h))
            else:
                d.collision((x, y, D + H * k * 0.5), (L, B, H * k))
            for tier in range(k):
                visible = tuple(
                    i + j < 0 or i + j >= len(heights) or heights[i + j] <= tier or abs(ROWS[i] - ROWS[i + j]) > B + 0.4
                    for j in (-1, 1)
                )
                n = 173 + row * 27 + i * 5 + tier + int(d.bow) * 119
                m = FREIGHT[LIVERIES[d.section][row][i][tier]]
                with d.at((x, y, D + tier * H)):
                    container(d, m, n, visible, tier + 1 == k, walk and tier == 0)
            if walk:
                d.drop(x, y)
    if d.bow:
        stairway(d, 26.22, 0, D, D + H, 11, 1.896, outer=(), sealed=D)
        d.drop(38.91, 0, D + H)
        d.drop(35.31, 6.08, D + 2 * H)
        d.drop(7.5, 6.08, D + 3 * H)
        d.drop(17.42, -0.15)
        d.drop(31.99, 6.45)
        d.drop(23.4, -8.84)
        d.drop(10.23, 1.09)
        d.drop(42.51, 8.48)
    else:
        d.drop(24.1, 3.52, D + 3 * H)
        d.drop(8.16, -3.51, D + H)
        d.drop(12.22, 0.0)
        d.drop(16.81, 5.48)
        d.drop(23.02, 8.86)
        d.drop(31.28, 1.64)
        d.drop(8.09, -8.79)


def pipe_rail(d, a, b, material=yellow, h=0.946):
    if d.lod > 1:
        return
    top1, top2 = move(a, Z, h), move(b, Z, h)
    d.conn(top1, top2, 0.039, material)
    if not d.lod:
        d.conn(mix(a, top1, 0.5), mix(b, top2, 0.5), 0.024, rivets)
    n = ceil(norm(sub(a, b)) / (2.33 if not d.lod else 4.4))
    for j in range(n + 1):
        p = mix(a, b, j / n)
        q = move(p, Z, h)
        key = tuple(round(x, 3) for x in d.point(p)) + (h,)
        if key in d.rail_posts:
            continue
        d.rail_posts.add(key)
        d.conn(p, q, 0.038, material)


def striped(d, p, u, v, w, h, m1=yellow, m2=offblack, count=9):
    d.mark(p, u, v, w, h, m1)
    if d.lod:
        return
    center = move(p, unit(cross(v, u)), 0.005)
    pitch = w / count
    for j in range(count):
        c = move(center, u, pitch * (j + 0.5 - count * 0.5))
        d.plate(
            c,
            u,
            v,
            [(-pitch * 0.47, -h * 0.5), (0.08 * pitch, -h * 0.5), (0.48 * pitch, h * 0.5), (-0.07 * pitch, h * 0.5)],
            m2,
        )


def cylinder_panel(d, r, z0, z1, m, panels, base):
    for j in range(panels):
        with d.at(base, rot_z(360 * j / panels)):
            a, b = (r, 0, z0), (r, 0, z1)
            d.bar(a, b, 0.161, 0.119, m)


def derrick(d):
    x = 48.24
    # Fixed mounting and slewing drum set into a welded reinforcing plate.
    with d.at((x, 0.26, D)):
        n = (20, 12, 8, 6)[d.lod]
        d.collision((0, 0, 2.965), (3.406, 3.406, 5.93))
        if d.lod < 2:
            d.lathe(
                ORIGIN,
                Z,
                [
                    (0.003, 2.18),
                    (0.247, 2.18),
                    (0.263, 1.47),
                    (0.693, 1.47),
                    (0.693, 1.32),
                    (4.729, 1.32),
                    (4.813, 1.5),
                    (5.313, 1.5),
                    (5.395, 1.67),
                    (5.976, 1.67),
                ],
                yellow,
                n,
                [iron, bluegrey, oxide, offblack, yellow, rust, iron, grime, yellow],
            )
            if not d.lod:
                cylinder_panel(d, 1.326, 0.81, 4.61, yellow.shade(0.74), 10, ORIGIN)
                for j in range(12):
                    with d.at(ORIGIN, rot_z(j * 30)):
                        d.prism(ORIGIN, X, Z, [(1.36, 0.213), (2.14, 0.236), (1.38, 1.226)], 0.113, oxide)
                        d.rod((1.91, 0.336, 0.197), (1.91, 0.336, 0.326), 0.066, iron, 6)
                for y in (-0.351, 0.351):
                    d.conn((-1.51, y, 0.16), (-1.51, y, 5.66), 0.058, iron)
                for j in range(16):
                    d.conn((-1.522, -0.376, 0.47 + j * 0.33), (-1.522, 0.376, 0.47 + j * 0.33), 0.036, ivory)
        else:
            d.rod(ORIGIN, (0, 0, 6.1), 1.46, yellow, n)
    # The moving upper frame has buckled to port. The cab looks down the jib.
    with d.at((x, 0.26, D), rot_z(-111.6)):
        d.solid((-0.927, 0, 6.11), (7.562, 4.56, 0.566), iron, 0.091, oxide)
        d.solid((-1.553, 0, 7.605), (5.91, 3.757, 2.591), yellow, 0.128, yellow.shade(0.78))
        d.solid((0.831, -1.873, 7.676), (2.385, 1.564, 2.58), yellow, 0.121, iron)
        d.box((1.087, -1.916, 8.107), (2.569, 1.612, 1.352), glass, 0.082 if not d.lod else 0, indigo)
        d.box((1.078, -1.92, 8.925), (2.768, 1.831, 0.236), ivory, 0.062 if not d.lod else 0, oxide)
        d.box((-3.731, 0, 8.94), (1.582, 3.762, 0.393), offblack)
        if d.lod <= 1:
            for y in (-2.157, -1.549):
                d.box((2.389, y, 8.103), (0.058, 0.071, 1.442), steel)
            for x1 in (0.11, 1.32, 2.211):
                d.box((x1, -2.729, 8.087), (0.066, 0.06, 1.506), yellow)
            for s in (-1, 1):
                with d.at(ORIGIN, (X, scale(Y, s), Z)):
                    striped(d, (-1.01, 2.289, 6.136), X, Z, 6.246, 0.322, count=12)
                    d.mark((-3.583, 1.891, 7.578), X, Z, 1.296, 1.756, offblack)
                    d.inscription((-1.713, 1.896, 7.803), Y, "T09", 0.75, indigo)
                    if d.lod == 0:
                        for j in range(8):
                            d.box((-3.58, 1.917, 6.869 + 0.207 * j), (1.246, 0.125, 0.095), iron)
                        d.box((-1.912, 1.927, 6.936), (1.616, 0.091, 0.146), ivory)
                    pipe_rail(d, (-4.638, 2.2, 6.396), (-0.29, 2.2, 6.396))
                    pipe_rail(d, (-4.48, 1.859, 9.12), (-0.92, 1.859, 9.12), ivory, 0.718)
            striped(d, (-4.526, 0, 7.384), Y, Z, 3.582, 0.736, ivory, red, 8)
            d.conn((-3.667, -1.419, 8.965), (-3.667, -1.419, 10.12), 0.071, rivets)
            d.rod((-3.667, -1.419, 10.11), (-3.667, -1.419, 10.34), 0.141, nav, 7)
        # Main A-frame, cracked jib and loose fall lines.
        apex = (-0.346, 0, 14.611)
        root = (1.788, 0, 7.319)
        knuckle = (13.936, 0.16, 17.356)
        torn = (16.781, 2.446, 14.216)
        end = (25.924, 3.721, 2.792)
        for s in (-1, 1):
            top = move(apex, Y, 0.622 * s)
            d.bar((-4.08, 1.383 * s, 8.449), top, 0.32, 0.382, yellow)
            d.bar((1.345, 1.326 * s, 8.449), top, 0.357, 0.414, yellow.shade(0.84))
            if d.lod <= 1:
                d.line(top, move(knuckle, Y, s * 0.777), 0.242, 0.062, wire)
                d.line(top, move(end, Y, s * 0.471), 3.12, 0.041, wire, 0.12)
                if d.lod == 0:
                    d.line(
                        add(top, (0.081, 0.17 * s, 0.12)), add(knuckle, (0.128, s * 0.957, 0.932)), 0.27, 0.048, iron
                    )
                    d.conn((-2.796, 1.072 * s, 10.527), (0.38, 0.969 * s, 11.311), 0.133, bluegrey)
        d.rod(move(apex, Y, -0.83), move(apex, Y, 0.83), 0.364, iron, 8)
        d.bar(move(apex, Y, -0.72), move(apex, Y, 0.72), 0.389, 0.257, yellow)
        d.collision((-0.38, 0, 11.79), (0.96, 1.33, 5.803))
        for j, (a, b, depth, width) in enumerate(
            ((root, knuckle, 2.1, 1.786), (knuckle, torn, 1.91, 1.641), (torn, end, 1.51, 1.431))
        ):
            jib(d, a, b, depth, width, j)
        if d.lod <= 1:
            d.line(move(knuckle, Z, 0.88), move(end, Z, 0.71), 3.086, 0.072, wire)
            d.line(move(root, Z, 1.0), move(knuckle, Z, 1.337), 0.58, 0.087, bluegrey)
            d.line(torn, add(end, (1.76, -0.38, -4.133)), 1.54, 0.057, wire, 1.33)
            d.rod(move(knuckle, Y, -1.227), move(knuckle, Y, 1.27), 0.476, oxide, 10)
            d.rod(move(torn, Y, -1.16), move(torn, Y, 1.0), 0.371, iron, 10)
            for j in range(6):
                d.bar(
                    add(knuckle, (0.06, -0.89 + j * 0.34, 0.57)),
                    add(knuckle, (1.71 + sin(j * 3.71), -0.58 + j * 0.51, 0.98 + sin(j * 1.01))),
                    0.14,
                    0.139,
                    oxide,
                )
        block = add(end, (0.459, -0.63, -3.861))
        d.rod(move(end, Y, -1.01), move(end, Y, 0.982), 0.492, iron, 8)
        d.box(block, (0.839, 1.23, 0.847), yellow, 0.085 if d.lod == 0 else 0, oxide)
        for s in (-1, 1):
            d.conn(move(end, Y, s * 0.49), move(block, Y, s * 0.437), 0.043, wire)
        if d.lod <= 1:
            d.hose(
                [
                    add(block, (x, 0, z))
                    for x, z in (
                        (0, -0.335),
                        (-0.127, -0.718),
                        (-0.283, -0.934),
                        (-0.263, -1.338),
                        (0.018, -1.583),
                        (0.417, -1.548),
                        (0.61, -1.331),
                        (0.68, -1.05),
                    )
                ],
                0.119,
                iron,
                7,
            )
            d.line(add(block, (0.371, 0.14, -1.46)), add(block, (0.241, -0.49, -5.01)), 0.975, 0.047, wire, 0.327)
            for s in (-1, 1):
                striped(d, move(block, X, 0.425 * s), scale(NY, s), Z, 1.2, 0.548, count=4)
    d.drop(51.46, -2.63)
    d.drop(46.43, 4.61)


def jib(d, a, b, depth, width, idx):
    vec = sub(b, a)
    length = norm(vec)
    K = unit(vec)
    J = unit(cross(Z, K))
    N = unit(cross(K, J))

    def barpoint(t, s, z):
        scale_section = 1.0 - 0.091 * t
        return coord(mix(a, b, t), J, width * 0.5 * s * scale_section, N, depth * 0.5 * z * scale_section)

    # The steel is open lattice, with a matching row of horizontal collision boxes.
    count = max(1, ceil(abs(b[2] - a[2]) / 1.577))
    horiz = norm((vec[0], vec[1], 0))
    yaw = degrees(atan2(vec[1], vec[0]))
    for j in range(count):
        c = mix(a, b, (j + 0.5) / count)
        d.collision(c, (horiz / count + 0.063, width, depth), yaw)
    if d.lod >= 2:
        d.bar(a, b, width * 0.68, depth * 0.58, yellow)
        return
    n = max(1, round(length / 2.46))
    for s in (-1, 1):
        for z in (-1, 1):
            d.bar(barpoint(0, s, z), barpoint(1, s, z), 0.232, 0.237, yellow if z > 0 else yellow.shade(0.72))
        for j in range(n):
            u, v = j / n, (j + 1) / n
            sign = 1 if (j + idx) % 2 == 0 else -1
            d.bar(barpoint(u, s, sign), barpoint(v, s, -sign), 0.158, 0.173, oxide if idx == 1 else yellow.shade(0.78))
            if not d.lod:
                d.bar(barpoint(u, s, -1), barpoint(u, s, 1), 0.101, 0.103, iron)
                d.conn(barpoint(u, s, 1), barpoint(v, -s, 1), 0.069, iron)
                if s == 1:
                    d.conn(barpoint(u, s, -1), barpoint(u, -s, -1), 0.092, yellow)
    if d.lod == 0:
        for j in range(n + 1):
            c = barpoint(j / n, -1, -1)
            d.rod(c, move(c, J, -0.184), 0.143, iron, 6)
            d.rod(move(c, J, -0.184), move(c, J, -0.211), 0.083, chrome, 6)


def coil(d, p, r, turns, m, thick=0.032, warp=0.7):
    n = 18 * turns
    cable = []
    for i in range(n + 1):
        t = i * tau / 18
        s = r * (0.99 - 0.611 * i / n)
        cable.append(add(p, (s * cos(t), s * warp * sin(t), thick + 0.012 * sin(t * 2.613))))
    d.hose(cable, thick, m, 5)


def windlass(d):
    # Both chains run through recessed hawse plates below the bow lights.
    for s in (-1, 1):
        with d.at((54.613, 2.966 * s, D), (X, scale(Y, s), Z)):
            d.solid((0, 0, 0.273), (2.012, 2.378, 0.546), bluegrey, 0.054, rust)
            d.collision((0, 0, 0.99), (1.591, 2.381, 1.471))
            d.rod((0, -1.118, 1.067), (0, 1.121, 1.067), 0.693, grime, 12 if d.lod <= 1 else 6)
            if d.lod >= 2:
                continue
            for y in (-1.069, -0.62, 0.67, 1.113):
                d.rod((0, y - 0.071, 1.067), (0, y + 0.071, 1.067), 0.782, oxide, 12)
                d.box((0, y, 0.617), (1.324, 0.092, 0.97), iron)
            d.rod((0, 1.089, 1.067), (0, 1.291, 1.067), 0.344, chrome, 9)
            d.box((3.652, 0.718, 0.122), (1.39, 0.866, 0.239), iron)
            d.mark((3.652, 0.718, 0.252), Y, X, 0.71, 1.231, shadow, 0.269)
            d.hose(
                [
                    (0.331, 0.21, 1.093),
                    (0.628, 0.251, 0.872),
                    (0.839, 0.331, 0.236),
                    (1.378, 0.431, 0.167),
                    (3.244, 0.712, 0.171),
                    (3.561, 0.724, 0.162),
                    (3.65, 0.719, -0.194),
                ],
                0.123,
                wire,
                7,
            )
            if not d.lod:
                for j in range(8):
                    y = -0.516 + 0.146 * j
                    d.rod((0, y, 1.067), (0, y + 0.101, 1.067), 0.704, wire, 14)
                for j in range(12):
                    d.rod(
                        (0.92 + 0.207 * j, 0.248 + 0.032 * j, 0.16),
                        (0.92 + 0.207 * j, 0.488 + 0.032 * j, 0.16),
                        0.117,
                        oxide,
                        7,
                    )
                coil(d, (1.1, 2.217, 0), 0.789, 4, plank, 0.038)
    with d.at((59.39, 0, D)):
        d.solid((0, 0, 0.447), (1.376, 1.387, 0.894), deep, 0.088, oxide)
        d.collision((0, 0, 4.128), (0.453, 0.453, 6.58))
        d.rod((0, 0, 0.799), (0.08, 0, 7.35), 0.166, ivory, 9 if d.lod == 0 else 6)
        d.box((0.08, 0, 7.179), (0.316, 2.61, 0.147), oxide)
        d.rod((0.082, 0, 7.311), (0.082, 0, 7.672), 0.186, lamps, 8)
        if d.lod < 2:
            for s in (-1, 1):
                d.line((0.083, s * 1.14, 7.212), (-2.093, s * 5.033, 0.234), 0.164, 0.036, wire)
                d.conn((0.082, 0, 5.263), (0.08, 1.289 * s, 7.176), 0.068, ivory)
                d.rod((0.081, s * 1.167, 7.18), (0.081, s * 1.167, 7.477), 0.128, nav if s < 0 else go, 7)
            # Frayed storm pennant.
            flag = [
                (-0.11, 0, 7.04),
                (-0.66, 0.25, 6.91),
                (-1.14, 0.11, 6.77),
                (-1.83, 0.41, 6.84),
                (-2.31, 0.53, 6.79),
            ]
            for j, (p, q) in enumerate(itertools.pairwise(flag)):
                a = move(p, NZ, 0.813 - 0.069 * j)
                b = move(q, NZ, 0.746 - 0.069 * j)
                ripped_plate(d, p, q, b, a, rescue if j != 2 else ivory, Y)
        if not d.lod:
            coil(d, (-0.741, -1.441, 0.012), 1.1, 5, plank, 0.043)
    d.drop(57.16, -0.186)


def overboard(d):
    """A short box jammed against the torn lip. The collision uses slices of its rotated profile."""
    sign = -d.sign
    half = 3.046
    angle = radians(48.0)
    c, s = cos(angle), sin(angle)
    with d.at((3.19, sign * 11.877, 2.748), rot_z(-sign * 39.0)):
        with d.at(ORIGIN, rot_y(-48.0)), d.at((0, 0, -H * 0.5)):
            container(d, FREIGHT[7 if d.bow else 14], 911, half=half)
            d.mark((0, 0, 0.003), NY, X, B, half * 2, iron)
        radius = half * c + H * 0.5 * s
        for a, b in intervals(-radius, radius, 0.82):
            x = (a + b) * 0.5
            top = min((half - c * x) / s, (H * 0.5 + s * x) / c)
            bottom = max((-half - c * x) / s, (-H * 0.5 + s * x) / c)
            d.collision((x, 0, (bottom + top) * 0.5), (b - a, B, top - bottom))
    if d.lod <= 1:
        d.line((6.41, sign * 9.926, D + 0.21), (4.11, sign * 11.81, 5.91), 0.73, 0.049, wire)
        d.line((1.86, sign * 8.15, D - 0.23), (1.38, sign * 13.16, 2.191), 0.61, 0.062, wire, -0.22)


MID = 9.28
PAD = 13.36


def coaming(d, x, y, base, h=1.79):
    d.box((x, y, base + h * 0.5), (0.241, 0.341, h), yellow)
    if d.lod == 0:
        d.box((x, y, base + 0.25), (0.263, 0.362, 0.392), iron)
        d.box((x, y, base + h - 0.407), (0.266, 0.373, 0.338), offblack)
        d.box((x, y, base + h - 0.105), (0.273, 0.38, 0.136), acid)


def aircon(d):
    # A heat exchanger at the edge of the maintenance aisle.
    d.solid((0, 0, 0.775), (2.507, 1.08, 1.55), marine, 0.057, iron)
    d.box((0, 0, 1.592), (2.672, 1.171, 0.108), ivory)
    if d.lod:
        return
    for s in (-1, 1):
        with d.at(ORIGIN, (X, scale(Y, s), Z)):
            d.mark((0, 0.562, 0.809), X, Z, 2.351, 1.14, grime)
            for i in range(7):
                d.box((0, 0.592, 0.32 + i * 0.149), (2.285, 0.072, 0.062), iron, omit=(1, -1, -2))
            if s == 1:
                d.mark((1.276, 0, 0.95), NY, Z, 0.663, 0.471, offblack)
                for k in range(4):
                    d.mark((1.281, -0.214 + 0.14 * k, 0.968), NY, Z, 0.083, 0.234, acid if k < 3 else graph)
            d.box((0.84, 0.522, 0.844), (0.184, 0.164, 1.464), yellow)
            # Ceramic serial strip and amber warning diamonds.
            striped(d, (0, 0.592, 1.577), X, Z, 2.337, 0.084, count=12)
            d.mark((-0.57, 0.635, 0.83), X, Z, 0.64, 0.37, deep, 0.031)
            d.inscription((-0.57, 0.641, 0.83), Y, "AC", 0.209, ivory)
            d.mark((0.84, 0.613, 1.347), X, Z, 0.147, 0.071, acid)
    for x in (-0.794, 0.794):
        d.rod((x, 0, 1.62), (x, 0, 1.738), 0.314, iron, 10)
        d.rod((x, 0, 1.734), (x, 0, 1.761), 0.246, offblack, 10)
        d.rod((x, 0, 1.758), (x, 0, 1.793), 0.069, chrome, 8)
        for i in range(6):
            with d.at((x, 0, 1.764), rot_z(i * 60)):
                d.plate(
                    ORIGIN,
                    Y,
                    X,
                    [(-0.018, 0.058), (0.039, 0.063), (0.107, 0.179), (0.041, 0.223), (-0.03, 0.169)],
                    bluegrey,
                )


def machinery(d):
    y = 5.978
    cx = 42.734
    # Lower deck, open from both ends. Physical side walls and lintels.
    for s in (-1, 1):
        with d.at(ORIGIN, (X, scale(Y, s), Z)):
            d.solid((cx, y, 7.127), (15.58, 0.243, 3.854), ivory)
            d.box((cx, y, 5.612), (15.639, 0.28, 0.812), marine)
            for i in (-1, 1):
                x = cx + 7.61 * i
                d.solid((x, 3.983, 7.118), (0.356, 4.114, 3.836), ivory)
                d.box((x, 3.972, 5.616), (0.394, 4.133, 0.822), marine)
                coaming(d, x + i * 0.127, 1.956, D, 3.482)
                if d.lod < 2:
                    d.mark((x + 0.199 * i, 4.47, 7.667), scale(NY, i), Z, 1.793, 0.82, grime, 0.054)
                    for j in range(3):
                        d.mark((x + 0.213 * i, 3.89 + j * 0.58, 7.68), scale(NY, i), Z, 0.518, 0.689, opaque)
                if d.lod == 0:
                    d.mark((x + 0.206 * i, 4.66, 6.771), scale(NY, i), Z, 0.591, 0.413, oxide, 0.041)
                    d.inscription((x + 0.211 * i, 4.66, 6.775), scale(X, i), "///", 0.238, ivory)
            if d.lod > 1:
                continue
            for j in range(5):
                x = 36.784 + j * 3.072
                d.mark((x, y + 0.136, 7.419), X, Z, 1.397, 0.879, grime, 0.074)
                d.mark((x, y + 0.145, 7.437), X, Z, 1.273, 0.747, opaque, 0.053)
                if d.lod == 0:
                    d.box((x, y + 0.183, 6.937), (1.472, 0.141, 0.084), bluegrey)
                    d.box((x, y + 0.197, 7.942), (1.586, 0.278, 0.094), iron)
                    d.box((x, y + 0.175, 7.444), (0.08, 0.095, 0.861), ivory)
                    d.box((x, y - 0.189, 7.03), (0.139, 0.246, 3.511), bluegrey)
            if d.lod:
                continue
            # Bundled coolant pipework and closed inspection panels.
            for j in range(3):
                y1 = 5.637 - j * 0.277
                d.hose(
                    [
                        (35.916, y1, D + 0.076),
                        (35.916, y1, 7.441),
                        (36.143, y1, 7.763 + j * 0.194),
                        (36.641, y1, 7.88 + j * 0.194),
                        (48.854, y1, 7.88 + j * 0.194),
                        (49.493, y1, 7.687),
                        (49.68, y1, 7.39),
                        (49.68, y1, D + 0.208),
                    ],
                    0.116,
                    (iron, yellow, deep)[j],
                    7,
                )
            for index, x in enumerate((38.14, 41.97, 45.76, 48.32)):
                d.box((x, 5.685, 6.29), (0.652, 0.254, 1.972), grime)
                d.mark((x, 5.543, 6.41), NX, Z, 0.488, 1.395, bluegrey)
                d.mark((x, 5.538, 6.74), NX, Z, 0.331, 0.122, offblack)
                for j in range(4):
                    d.mark((x - 0.12 + j * 0.077, 5.531, 6.741), NX, Z, 0.044, 0.069, acid if j < 3 else nav)
                d.inscription((x, 5.536, 6.389), NY, f"{index + 1:02d}", 0.207, ivory)
                d.box((x, 5.505, 6.013), (0.278, 0.09, 0.054), yellow)
                for j in range(4):
                    d.mark((x, 5.542, 5.728 + j * 0.05), NX, Z, 0.36, 0.016, offblack)
                d.box((x, 5.262, 7.657), (0.125, 1.274, 0.137), iron)
            d.conn((35.8, 4.369, 8.635), (49.87, 4.369, 8.635), 0.14, marine)
            d.conn((35.8, 4.077, 8.628), (49.87, 4.077, 8.628), 0.083, iron)
            for x1 in (37.254, 42.781, 48.119):
                d.box((x1, 4.223, 8.69), (0.158, 0.629, 0.386), yellow)
                d.mark((x1, 4.228, 8.489), NY, X, 0.536, 0.091, lamps)
    d.solid((42.793, 0, MID - 0.166), (17.667, 14.567, 0.332), bluegrey, 0.062, oxide)
    for t in (-1, 1):
        with d.at((cx, 0, 0), (scale(X, t), Y, Z)):
            d.box((7.688, 0, 8.689), (0.359, 4.032, 0.486), indigo)
            d.collision((7.688, 0, 8.689), (0.359, 4.032, 0.486))
            if d.lod < 2:
                d.inscription((7.88, 0, 8.707), X, "ACCESS", 0.311, acid)
                d.inscription((7.498, 0, 8.705), NX, "EXIT", 0.267, acid)
                d.mark((8.914, 0, 9.169), NY, Z, 12.919, 0.089, yellow)
                d.mark((7.881, -1.2, 8.706), NY, Z, 0.623, 0.069, acid)
                d.mark((7.881, 1.2, 8.706), NY, Z, 0.623, 0.069, acid)
                if not d.lod:
                    for side in (-1, 1):
                        d.mark((7.495, side * 1.193, 8.708), Y, Z, 0.718, 0.066, acid)
                        striped(d, (7.412, side * 2.206, 6.977), Y, Z, 0.354, 2.973, count=2)
                        d.inscription((7.416, 3.713 * side, 7.157), NX, "PUMP", 0.516, deep, width=0.646)
    for s in (-1, 1):
        with d.at((cx + 2.32 * s, 2.48 * s, D), (X, scale(Y, s), Z)):
            aircon(d)
    if not d.lod:
        for i in range(8):
            x = 35.889 + i * 1.927
            d.box((x, 0, 8.89), (0.134, 11.685, 0.128), rivets)
            for s in (-1, 1):
                d.mark((x, s * 1.268, D + 0.002), Y, X, 0.068, 1.726, yellow)
                d.mark((x, s * 1.58, 8.812), NY, X, 0.78, 0.104, lamps)
        for t in (-1, 1):
            d.mark((42.775 + 7.674 * t, 0, D + 0.002), Y, X, 3.728, 0.39, yellow)
            for j in range(9):
                d.mark((42.775 + 7.674 * t, -1.6 + j * 0.4, D + 0.0028), Y, X, 0.188, 0.386, iron)
    d.drop(38.16, 2.76)
    d.drop(46.972, -2.14)
    d.drop(42.89, 0.12)
    d.drop(52.79, 1.771)


def cabin_windows(d, p, w, h, panes, normal, glass_m=opaque):
    u = unit(cross(normal, Z))
    d.mark(p, u, Z, w, h, offblack)
    if d.lod > 1:
        return
    pitch = w / panes
    for j in range(panes):
        q = move(move(p, normal, 0.014), u, pitch * (j + 0.5 - 0.5 * panes))
        d.mark(q, u, Z, pitch - 0.086, h - 0.112, glass_m.shade(0.951 + 0.081 * sin(j * 8.46)), 0.039)
        if not d.lod:
            d.mark(move(add(q, (0, 0, h * 0.36)), normal, 0.004), u, Z, pitch - 0.154, 0.062, bluegrey)
            d.bar(coord(q, normal, 0.032, Z, -h * 0.5), coord(q, normal, 0.032, Z, h * 0.5), 0.041, 0.039, rivets)


def gallery(d):
    d.solid((43.124, 0, 11.2), (15.116, 11.171, 3.84), aft, 0.147, ivory)
    for s in (-1, 1):
        with d.at(ORIGIN, (X, scale(Y, s), Z)):
            if d.lod < 2:
                for x in (36.714, 39.226, 41.738, 44.25, 46.761, 49.273):
                    cabin_windows(d, (x, 5.594, 11.297), 1.566, 0.943, 2, Y)
                    if d.lod == 0:
                        d.box((x, 5.713, 11.885), (1.861, 0.347, 0.092), ivory)
                        d.box((x, 5.651, 10.761), (1.718, 0.144, 0.069), oxide)
                        d.plate(
                            (x - 0.27, 5.61, 10.74),
                            X,
                            Z,
                            [(-0.061, 0), (0.028, 0), (0.015, -0.67), (-0.041, -0.42)],
                            oxide,
                        )
                d.box((43.124, 5.592, 9.638), (15.057, 0.059, 0.671), marine)
                for x in (38.27, 43.32, 48.366):
                    d.box((x, 5.677, 11.126), (0.134, 0.167, 3.673), ivory)
                    if not d.lod:
                        d.box((x, 5.879, 12.113), (0.53, 0.415, 0.221), iron)
                        d.mark((x, 6.09, 12.095), X, Z, 0.43, 0.143, lamps)
            if s == 1:
                pipe_rail(d, (34.078, 7.209, MID), (43.466, 7.209, MID), ivory)
                pipe_rail(d, (45.787, 7.209, MID), (51.54, 7.209, MID), ivory)
            else:
                pipe_rail(d, (34.078, 7.209, MID), (51.54, 7.209, MID), ivory)
            pipe_rail(d, (34.071, 0.01, MID), (34.071, 7.212, MID), ivory)
            pipe_rail(d, (51.54, 0.01, MID), (51.54, 7.209, MID), ivory)
            for t in (-1, 1):
                x = 35.544 if t < 0 else 50.689
                cabin_windows(d, (x, 3.411, 11.364), 3.149, 0.943, 3, scale(X, t))
                if d.lod <= 1:
                    d.box((x, 4.704, 11.953), (0.221, 2.516, 0.109), ivory)
            if d.lod == 0:
                for x in (34.08, 51.477):
                    d.mark((x, 3.323, MID + 0.002), Y, X, 5.912, 0.214, yellow)
                for x in (38.917, 46.38):
                    a, b = (x, 5.613, D + 1.24), (x, 7.281, MID - 0.238)
                    d.bar(a, b, 0.257, 0.185, bluegrey)
    if d.lod <= 1:
        d.box((35.498, 0, 11.293), (0.151, 3.349, 2.19), marine, 0.047 if not d.lod else 0, ivory)
        d.inscription((35.407, 0, 11.491), NX, "MV", 0.379, faded_white)
        d.inscription((35.406, 0, 10.736), NX, "CALDERA", 0.512, ivory)
        d.inscription((50.708, 0, 11.081), X, "///", 1.272, rescue)
        for x in (34.04, 51.391):
            d.box((x, 0, 9.358), (0.193, 14.526, 0.22), ivory)
    # Two flights lead from main deck to the flight deck. A middle landing
    # connects the encircling gallery on the bridge housing.
    y = 8.513
    end = stairway(d, 34.0, y, D, MID, 16, 2.393, sealed=D)
    d.solid((end + 1.026, y - 0.051, (D + MID) * 0.5), (2.052, 2.543, MID - D), bluegrey, 0.045, rivets)
    pipe_rail(d, (end, 9.718, MID), (end + 2.052, 9.718, MID))
    x = stairway(d, end + 2.052, y, MID, PAD, 16, 2.393, sealed=D)
    d.solid((x + 1.256, 8.453, PAD - 0.132), (2.512, 2.559, 0.264), bluegrey, 0.052, oxide)
    pipe_rail(d, (x, 9.718, PAD), (x + 2.512, 9.718, PAD))
    pipe_rail(d, (x + 2.512, 9.718, PAD), (x + 2.512, 6.861, PAD))
    if d.lod <= 1:
        d.box((x + 1.25, 9.694, PAD - 0.155), (2.51, 0.223, 0.324), yellow)
        for y1 in (7.7, 9.44):
            d.conn((x + 2.311, y1, PAD - 0.23), (x - 0.41, y1, PAD - 4.9), 0.121, iron)
    d.drop(41.319, 6.446, MID)
    d.drop(34.787, -3.93, MID)


def landing_pad(d):
    # Structural octagon with closed top. The approach strip on starboard
    # connects flush to the gangway even at the last corner.
    with d.at((49.5, 0.43, PAD)):
        d.collision((0, 0, -0.214), (16.812, 14.445, 0.428))
        d.prism(
            (0, 0, -0.215),
            X,
            Y,
            corner_rect(8.406, 7.223, 0.768),
            0.43,
            bluegrey,
            0.062 if not d.lod else 0,
            oxide,
            cap=grip,
        )
        if d.lod >= 3:
            return
        d.plate((0, 0, 0.001), Y, X, corner_rect(7.08, 8.243, 0.719), deep)
        # Compass ring, alignment marks and large marine H.
        n = 64 if d.lod == 0 else 24
        for j in range(n):
            a, b = tau * j / n, tau * (j + 1) / n
            sector = [(r * cos(t), r * sin(t), 0.002) for t, r in ((a, 5.91), (b, 5.91), (b, 6.324), (a, 6.324))]
            d.face(sector, faded_white.shade(0.92 + 0.079 * sin(j * 2.13)), Z)
            if d.lod <= 1:
                with d.at(ORIGIN, rot_z(j * 360 / n)):
                    d.mark((5.618, 0, 0.0027), Y, X, 0.12, 0.433 if j % 4 else 0.682, safety)
                    if j % (n // 12) == 0:
                        d.box((6.761, 0, 0.065), (0.23, 0.317, 0.113), offblack)
                        d.mark((6.761, 0, 0.126), Y, X, 0.244, 0.154, go)
        d.inscription((0, 0, 0.0024), Z, "H", 5.487, ivory, up=NX, width=0.742)
        if d.lod <= 1:
            for s in (-1, 1):
                d.mark((0, 6.991 * s, 0.003), Y, X, 0.183, 15.843, yellow)
                d.mark((8.104 * s, 0, 0.003), Y, X, 13.689, 0.185, yellow)
                d.mark((0.23, 4.239 * s, 0.003), Y, X, 0.429, 2.146, ivory)
            d.inscription((7.158, 0, 0.0025), Z, "09", 0.926, yellow, up=NX)
            d.inscription((-7.131, 0, 0.0025), Z, "///", 0.72, yellow, up=NX)
            for j in range(5):
                x = -6.684 + j * 3.353
                d.box((x, -7.244, -0.139), (0.422, 0.197, 0.172), iron)
                d.mark((x, -7.344, -0.141), NX, Z, 0.323, 0.119, lamps)
    for s in (-1, 1):
        y = s * 4.932
        d.solid((55.92, y, (D + PAD) * 0.5), (0.63, 0.661, PAD - D), bluegrey, 0.055, oxide)
        if d.lod >= 2:
            continue
        d.bar((55.92, y, D + 2.776), (52.676, y, PAD - 0.271), 0.266, 0.331, iron)
        d.bar((55.92, y, D + 3.12), (57.433, y, PAD - 0.277), 0.213, 0.316, iron)
        d.bar((55.92, y, D + 3.89), (55.92, y + s * 1.697, PAD - 0.278), 0.24, 0.354, bluegrey)
        d.box((55.92, y, D + 0.64), (0.702, 0.751, 1.233), yellow)
        for x in (52.42, 54.89, 57.22):
            d.box((x, y * 0.62, PAD - 0.529), (0.21, 7.275, 0.31), iron)
        if d.lod == 0:
            d.rod((55.92, y - 0.397, D + 1.25), (55.92, y + 0.397, D + 1.25), 0.138, rivets, 8)
    d.drop(55.557, -4.186, PAD)
    d.drop(43.527, 3.104, PAD)
    d.drop(56.661, -1.14)


def wheelhouse(d):
    # A cantilevered bridge with continuous fanned glazing. The front
    # windscreen leans outward above the service visor.
    d.solid((37.31, 0, PAD - 0.17), (7.562, 18.922, 0.34), bluegrey, 0.062, oxide)
    d.collision((37.72, 0, 15.151), (5.38, 16.162, 3.588))
    rows = [
        (13.316, 37.762, 2.553, 8.162),
        (13.704, 37.762, 2.617, 8.191),
        (14.611, 37.762, 2.623, 8.181),
        (14.761, 37.721, 2.734, 8.242),
        (16.329, 37.552, 2.957, 8.526),
        (16.64, 37.552, 2.974, 8.537),
    ]
    rings = [[(x + a, b, z) for a, b in corner_rect(w, h, 0.833)] for z, x, w, h in rows]
    d.loft(rings, ivory, [marine, aft, iron, glass, ivory], caps=True)
    d.solid((37.55, 0, 16.783), (6.653, 17.92, 0.337), ivory, 0.144, bluegrey)
    if d.lod >= 2:
        return
    # Glass mullions, eyebrows and partial glare.
    for j in range(8):
        a, b = rings[3][j], rings[3][(j + 1) % 8]
        c, e = rings[4][j], rings[4][(j + 1) % 8]
        length = norm(sub(a, b))
        n = ceil(length / 1.49)
        normal = unit(cross(sub(b, a), sub(c, a)))
        for k in range(n):
            p = mix(a, b, k / n)
            q = mix(c, e, k / n)
            d.bar(p, q, 0.107, 0.115, ivory, up=normal)
            if d.lod == 0:
                x = mix(c, e, (k + 0.08) / n)
                y = mix(c, e, (k + 0.91) / n)
                low = mix(x, p, 0.164)
                hi = mix(y, mix(a, b, (k + 0.91) / n), 0.164)
                d.face([move(v, normal, 0.012) for v in (x, y, hi, low)], opaque, normal)
        d.bar(c, e, 0.114, 0.184, marine, up=normal)
    for s in (-1, 1):
        with d.at(ORIGIN, (X, scale(Y, s), Z)):
            d.box((37.59, 8.514, 16.599), (6.12, 0.289, 0.199), marine)
            d.mark((37.72, 8.225, 14.18), X, Z, 3.159, 0.513, deep)
            d.inscription((37.72, 8.242, 14.181), Y, "DECK 3", 0.364, ivory)
            d.conn((36.09, 8.897, 16.76), (36.09, 8.897, 17.426), 0.085, iron)
            d.rod((36.09, 8.897, 17.372), (36.09, 8.897, 17.69), 0.148, nav if s < 0 else go, 7)
            d.box((37.266, 9.331, 13.376), (7.423, 0.159, 0.246), marine)
            pipe_rail(d, (33.659, 9.351, PAD), (40.941, 9.351, PAD), ivory)
            pipe_rail(d, (33.651, 0.02, PAD), (33.651, 9.337, PAD), ivory)
            pipe_rail(d, (40.91, 7.714, PAD), (40.91, 9.331, PAD), ivory)
            d.box((34.992, 6.122, 14.148), (0.29, 1.227, 0.248), bluegrey)
            d.mark((34.831, 6.122, 14.154), Y, Z, 1.116, 0.165, lamps)
            d.conn((37.016, 5.511, MID + 1.901), (37.016, 8.664, PAD - 0.314), 0.104, ivory)
            d.rod((37.81, 7.25, 16.927), (37.81, 7.25, 17.48), 0.412, marine, 9)
            # Compact dome receivers with a spun cap.
            d.lathe(
                (37.81, 7.25, 17.438),
                Z,
                [(0, 0.53), (0.401, 0.53), (0.594, 0.469), (0.785, 0.266), (0.853, 0.094)],
                ivory,
                10,
            )
            if d.lod == 0:
                for x in (34.68, 40.119):
                    d.box((x, 8.573, PAD - 0.342), (0.317, 0.766, 0.367), iron)
                    d.mark((x, 8.961, PAD - 0.34), X, Z, 0.266, 0.216, lamps)
                for i in range(3):
                    d.rod(
                        (35.91 + i * 0.655, 5.322, 16.853),
                        (35.91 + i * 0.655, 5.322, 17.4 + i * 0.223),
                        0.066,
                        alloy,
                        7,
                    )
                    d.conn(
                        (35.91 + i * 0.655, 5.322, 17.211),
                        (35.91 + i * 0.655, 5.322, 18.48 + i * 0.63),
                        0.028,
                        offblack,
                    )
    d.inscription((35.11, 0, 14.184), NX, "CALDERA", 0.669, deep, width=0.728)
    d.inscription((40.417, 0, 14.183), X, "///", 0.844, rescue)
    d.mark((34.186, 0, 16.818), Y, Z, 13.895, 0.12, marine)
    d.inscription((40.464, -3.488, 14.24), X, "CA 09", 0.494, deep)
    if d.lod == 0:
        for x in (35.572, 38.163):
            for y in (-3.81, 3.81):
                d.box((x, y, 17.007), (1.004, 1.781, 0.137), bluegrey, 0.042, oxide)
                d.mark((x, y, 17.081), Y, X, 1.253, 0.603, grime)
                for j in range(6):
                    d.mark((x, y - 0.523 + 0.209 * j, 17.089), Y, X, 0.089, 0.549, iron)


def radio_tower(d):
    base = (37.647, 0, 16.959)
    with d.at(base):
        d.collision((0, 0, 2.462), (1.941, 2.294, 4.924))
        d.collision((-0.216, 0, 7.082), (0.533, 0.612, 4.884))
        for s in (-1, 1):
            with d.at(ORIGIN, (X, scale(Y, s), Z)):
                d.bar((-1.179, 1.161, 0), (-0.467, 0.591, 4.706), 0.27, 0.303, ivory)
                d.bar((1.322, 1.161, 0), (0.329, 0.591, 4.706), 0.286, 0.282, yellow)
                d.bar((-0.467, 0.591, 4.706), (-0.218, 0.133, 8.68), 0.164, 0.167, ivory)
                if d.lod <= 1:
                    d.bar((-1.071, 1.063, 0.591), (0.766, 0.834, 2.581), 0.109, 0.112, iron)
                    d.bar((0.767, 0.834, 2.581), (-0.528, 0.645, 4.28), 0.11, 0.112, iron)
                    d.conn((-0.167, 0.13, 7.562), (-0.071, 2.387, 4.698), 0.072, iron)
                    d.line((-0.212, 0.213, 8.018), (-2.87, 8.331, 0.031), 0.157, 0.034, wire)
                    d.line((-0.182, 0.218, 7.988), (2.73, 8.376, 0.043), 0.43, 0.031, wire)
                    d.line((-0.211, 0.147, 8.434), (-1.936, 4.418, 0.077), 0.73, 0.024, wire)
                    d.rod((-0.171, 2.223, 4.633), (-0.171, 2.223, 5.312), 0.091, steel, 8)
                    d.rod((-0.171, 2.223, 5.3), (-0.171, 2.223, 5.53), 0.14, nav, 7)
                if not d.lod:
                    pipe_rail(d, (-1.16, 0.071, 4.75), (-1.16, 2.351, 4.75), ivory, 0.592)
                    d.rod((0.713, 0.974, 2.711), (0.713, 1.992, 2.711), 0.124, marine, 9)
                    d.rod((0.713, 1.448, 2.711), (0.713, 1.448, 3.289), 0.264, ivory, 8)
        d.box((-0.121, 0, 4.661), (2.165, 5.123, 0.207), bluegrey)
        d.box((-0.237, 0, 7.388), (0.746, 3.889, 0.167), ivory)
        d.rod((-0.195, 0, 7.391), (-0.195, 0, 9.372), 0.129, ivory, 7)
        d.rod((-0.195, 0, 9.367), (-0.195, 0, 9.662), 0.142, nav, 7)
        if d.lod < 2:
            with d.at((-0.37, 0, 5.936), rot_z(32)):
                d.rod((0, 0, -0.257), (0, 0, 0.273), 0.421, bluegrey, 9)
                d.box((0, 0, 0.436), (0.321, 5.712, 0.383), ivory, 0.057 if not d.lod else 0, steel)
                d.mark((-0.168, 0, 0.437), Y, Z, 5.501, 0.156, marine)
            d.rod((-0.19, 0, 2.091), (-0.19, 0, 4.591), 0.483, iron, 10)
        if not d.lod:
            for i in range(13):
                d.conn((-0.946, -0.372, 0.197 + i * 0.321), (-0.946, 0.372, 0.197 + i * 0.321), 0.038, steel)
            for s in (-1, 1):
                d.conn((-0.946, s * 0.36, 0), (-0.946, s * 0.36, 4.59), 0.052, yellow)
            # A shortened pennant with the worn company colors.
            pts = [
                (-0.09, 0.06, 8.97),
                (0.53, 0.19, 8.88),
                (1.14, 0.42, 8.671),
                (1.653, 0.326, 8.598),
                (2.388, 0.573, 8.704),
            ]
            for j, (a, b) in enumerate(itertools.pairwise(pts)):
                ripped_plate(
                    d,
                    a,
                    b,
                    move(b, NZ, 0.82 - 0.127 * j),
                    move(a, NZ, 0.931 - 0.127 * j),
                    [rescue, ivory, marine, marine][j],
                    Y,
                )


def funnel(d):
    with d.at((46.847, -8.512, D)):
        d.collision((0, 0, 4.541), (4.221, 2.701, 9.082))
        d.collision((0.76, 0, 11.917), (3.923, 2.921, 5.674))
        rows = [
            (-0.07, 0, 2.107, 1.316),
            (0.81, 0, 2.117, 1.32),
            (7.681, 0, 2.112, 1.323),
            (8.311, 0.116, 2.136, 1.369),
            (9.622, 0.434, 2.114, 1.384),
            (12.147, 1.032, 2.044, 1.38),
            (12.583, 1.25, 2.083, 1.419),
            (13.131, 1.469, 2.071, 1.386),
        ]
        rings = [[(x + a, b, z) for a, b in corner_rect(w, h, 0.44)] for z, x, w, h in rows]
        d.loft(rings, deep, [marine, ivory, bluegrey, offblack, rescue, grime, offblack], caps=True)
        for x in (0.394, 1.866):
            d.rod((x, 0, 12.989), (x, 0, 14.814), 0.523, iron, 9 if d.lod < 2 else 5)
            if d.lod < 2:
                d.rod((x, 0, 14.571), (x, 0, 14.892), 0.634, grime, 12)
                d.rod((x, 0, 14.883), (x, 0, 14.914), 0.519, shadow, 12)
        if d.lod >= 2:
            return
        for s in (-1, 1):
            d.inscription((0.746, 1.404 * s, 10.891), scale(Y, s), "///", 1.617, ivory)
        for z in (2.332, 5.768):
            d.mark((0, -1.34, z), NX, Z, 2.837, 2.259, offblack)
            if d.lod == 0:
                for j in range(7):
                    d.box((0, -1.387, z - 0.911 + j * 0.305), (2.93, 0.18, 0.116), bluegrey)
        if not d.lod:
            for x in (-1.428, 1.623):
                d.conn((x, -1.446, 0.124), (x, -1.446, 7.79), 0.064, oxide)
                d.conn((x, -1.446, 7.79), (x + 0.919, -1.446, 12.21), 0.056, iron)
        d.box((0, -1.356, 7.933), (3.383, 0.19, 0.218), yellow)


def lifeboat(d):
    # The last enclosed launch hangs in its davits on the lee side.
    with d.at((39.912, -10.71, 8.361)):
        d.collision((0.182, 0, 1.217), (7.484, 2.451, 2.436))
        stations = [
            (-3.799, 0.11, 0.744, 0.783),
            (-3.308, 0.731, 0.272, 1.449),
            (-2.327, 1.125, 0.073, 1.839),
            (-1.343, 1.277, 0.0, 2.463),
            (1.406, 1.281, 0.0, 2.328),
            (2.93, 1.076, 0.224, 1.687),
            (3.671, 0.797, 0.492, 1.311),
        ]
        hull = []
        for x, w, z, h in stations:
            pattern = [
                (-0.57, 0),
                (0.57, 0),
                (0.95, 0.259),
                (1, 0.505),
                (0.919, 0.661),
                (0.663, 0.892),
                (0.491, 1),
                (-0.491, 1),
                (-0.663, 0.892),
                (-0.919, 0.661),
                (-1, 0.505),
                (-0.95, 0.259),
            ]
            hull.append([(x, w * a, z + b * h) for a, b in pattern])

        def panels(i, j):
            if j in (0, 1, 11):
                return keel
            if j in (4, 8) and i in (2, 3):
                return glass
            if j in (6,) and i == 3:
                return ivory
            return rescue

        d.loft(hull, rescue, panels, True)
        if d.lod <= 1:
            for s in (-1, 1):
                for i in range(len(hull) - 1):
                    a, b = hull[i][3 if s > 0 else 10], hull[i + 1][3 if s > 0 else 10]
                    d.conn(a, b, 0.071, grime)
                if not d.lod:
                    d.inscription((0.041, s * 1.277, 1.22), scale(Y, s), "05", 0.314, ivory)
                    d.conn((-0.46, s * 1.157, 1.56), (-0.46, s * 0.832, 2.11), 0.038, ivory)
            d.box((-0.311, 0, 2.417), (1.442, 1.219, 0.208), rescue, 0.041 if not d.lod else 0, ivory)
            d.mark((-0.311, 0, 2.531), Y, X, 0.656, 1.011, ivory)
        for x in (-2.62, 2.681):
            d.bar((x, 3.712, -0.214), (x, 2.546, 3.56), 0.317, 0.323, bluegrey)
            d.bar((x, 2.546, 3.56), (x, -0.431, 3.56), 0.261, 0.302, ivory)
            if d.lod < 2:
                d.bar((x, 3.29, 1.268), (x, 1.403, 3.56), 0.166, 0.149, iron)
                d.conn((x, 0, 3.5), (x, -0.741, 1.349), 0.047, wire)
                d.conn((x, 0, 3.5), (x, 0.741, 1.349), 0.047, wire)
                d.rod((x - 0.144, 0, 3.417), (x + 0.147, 0, 3.417), 0.246, yellow, 9)
            if not d.lod:
                d.box((x, -0.334, 3.344), (0.403, 0.31, 0.327), iron)
                d.mark((x, -0.497, 3.326), NX, Z, 0.291, 0.143, lamps)
    if d.lod <= 1:
        # The station plate follows the transom angle.
        n = unit((1, 0, -0.318))
        v = unit((0.318, 0, 1))
        d.inscription(move(d.skin(61, 3.672, 0), n, 0.028), n, "CALDERA", 1.421, ivory, up=v)
        d.inscription(move(d.skin(61, 2.267, 0), n, 0.043), n, "OROA", 0.562, ivory, up=v)
        for s in (-1, 1):
            d.inscription(move(move(d.skin(61, 3.769, 0), Y, 5.73 * s), n, 0.018), n, "///", 1.036, rescue, up=v)
            d.conn((60.91, s * 6.817, D + 0.231), (60.91, s * 6.817, D + 2.142), 0.081, ivory)
            d.rod((60.91, s * 6.817, D + 2.121), (60.91, s * 6.817, D + 2.313), 0.14, nav, 7)
        pipe_rail(d, (60.87, -7.082, D + 0.175), (60.87, 7.082, D + 0.175), ivory)


def pallet(d, length, w):
    for y in (-w * 0.397, 0, w * 0.397):
        d.box((0, y, 0.094), (length, 0.129, 0.143), plank, omit=(-3, 3))
    for j in range(6):
        x = length * (j / 6 - 0.4167)
        d.box(
            (x, 0, 0.171),
            (length / 6 - 0.041, w, 0.063),
            P("92795a", 0.84, 0.04, tex=2, freq=1.48).shade(0.93 + 0.074 * sin(j)),
            omit=(-3,),
        )
    for x in (-length * 0.4, length * 0.4):
        d.box((x, 0, 0.026), (0.238, w, 0.051), plank, omit=(-3,))


def crate(d, c, yaw, m=plank):
    with d.at(c, rot_z(yaw)):
        length, w = 1.847, 1.281
        h = 1.348
        d.collision((0, 0, h * 0.5), (length, w, h))
        if d.lod:
            d.box((0, 0, h * 0.5), (length, w, h), m)
            return
        pallet(d, length, w)
        d.box((0, 0, 0.747), (1.682, 1.168, 1.097), m, 0.029, rust)
        for s in (-1, 1):
            with d.at(ORIGIN, (X, scale(Y, s), Z)):
                for z in (0.274, 1.241):
                    d.box((0, 0.584, z), (1.722, 0.084, 0.129), plank.shade(1.48))
                for x in (-0.773, 0.773):
                    d.box((x, 0.597, 0.747), (0.123, 0.092, 1.046), plank.shade(1.28))
                    d.box((x, 0.509, 1.263), (0.187, 0.23, 0.112), oxide)
                d.bar((-0.736, 0.603, 0.32), (0.719, 0.603, 1.189), 0.103, 0.143, plank.shade(1.35))
                d.box((0.49 * s, 0, 1.306), (0.083, 1.266, 0.039), yellow)
                d.mark((-0.357, 0.654, 1.03), X, Z, 0.404, 0.239, ivory)
                d.inscription((-0.357, 0.659, 1.03), Y, "///", 0.148, deep)
                for x in (-0.485, 0.485):
                    d.box((x, 0.631, 0.741), (0.078, 0.039, 1.111), iron)
                    d.mark((x, 0.653, 0.572), X, Z, 0.077, 0.113, amber)
            with d.at(ORIGIN, (scale(X, s), Y, Z)):
                d.bar((0.859, -0.479, 0.278), (0.859, 0.464, 1.208), 0.12, 0.115, plank.shade(1.28))
                d.mark((0.864, -0.21, 0.984), NY, Z, 0.328, 0.219, ivory)


def drum(d, c):
    with d.at(c):
        d.collision((0, 0, 0.628), (1.22, 1.22, 1.256))
        d.rod((0, 0, 0.093), (0, 0, 1.129), 0.513, wire, 12 if d.lod == 0 else 6)
        for z in (0.0, 1.129):
            d.rod((0, 0, z), (0, 0, z + 0.126), 0.677, plank.shade(1.39), 14 if d.lod == 0 else 6)
        if d.lod:
            return
        for j in range(11):
            d.rod((0, 0, 0.122 + 0.092 * j), (0, 0, 0.195 + 0.092 * j), 0.529, offblack if j % 4 else iron, 12)
        d.rod((0, 0, 1.238), (0, 0, 1.311), 0.218, steel, 10)
        d.rod((0, 0, 1.304), (0, 0, 1.326), 0.11, offblack, 10)
        for j in range(6):
            with d.at(ORIGIN, rot_z(60 * j)):
                d.rod((0.296, 0, 1.248), (0.296, 0, 1.293), 0.049, iron, 6)


def capstan(d):
    d.box((0, 0, 0.117), (1.163, 0.581, 0.219), iron, 0.037 if not d.lod else 0, oxide)
    for x in (-0.338, 0.338):
        d.rod((x, 0, 0.186), (x, 0, 0.442), 0.153, grime, 8)
        d.rod((x, 0, 0.438), (x, 0, 0.508), 0.219, oxide, 8)
        if not d.lod:
            d.rod((x, 0, 0.509), (x, 0, 0.519), 0.119, iron, 8)
            d.mark((x, 0, 0.521), Y, X, 0.071, 0.184, ivory)


def fender(d, x, z, side):
    with d.at((x, d.width(x) + 0.169, z), rot_x(side * 8)):
        d.lathe(
            ORIGIN,
            Y,
            [
                (-0.16, 0.41),
                (-0.143, 0.584),
                (-0.079, 0.637),
                (0.107, 0.637),
                (0.176, 0.544),
                (0.171, 0.379),
                (0.11, 0.336),
                (-0.132, 0.336),
                (-0.16, 0.41),
            ],
            rubber,
            14 if not d.lod else 8,
            [seal, rubber, seal, rubber, tire, rubber, seal, rubber],
            caps=False,
        )
        if d.lod:
            return
        for s in (-1, 1):
            d.line((0.347 * s, 0.117, 0.444), (0.636 * s, -0.306, D + 0.247 - z), 0.097, 0.037, wire, 0.096)
        for j in range(8):
            with d.at(ORIGIN, rot_y(45 * j)):
                d.mark((0.473, 0.1772, 0), X, Z, 0.112, 0.128, grime if j % 3 else ivory.shade(0.68))


def bundled(d, p, yaw):
    with d.at(p, rot_z(yaw)):
        d.collision((0, 0, 0.479), (1.997, 1.408, 0.958))
        if d.lod:
            d.box((0, 0, 0.455), (2, 1.34, 0.91), canvas)
            return
        pallet(d, 1.98, 1.438)
        r = random.Random(141)
        rings = []
        for i in range(14):
            x = -0.929 + i * 1.858 / 13
            bulge = sin(pi * i / 13) * 0.05
            ring = []
            for y, z in (
                (-0.619, 0.176),
                (-0.643, 0.483),
                (-0.637, 0.745),
                (-0.576, 0.876),
                (-0.379, 0.944),
                (0.13, 0.975),
                (0.483, 0.921),
                (0.604, 0.839),
                (0.66, 0.667),
                (0.627, 0.373),
                (0.621, 0.174),
            ):
                ring.append((x, y + r.uniform(-0.041, 0.041), z + r.uniform(-0.027, 0.023) + bulge))
            rings.append(ring)
        d.loft(rings, canvas, lambda i, j: canvas.shade(0.91 + 0.074 * sin(i * 1.913 + j * 0.972)), True)
        for x in (-0.634, 0.634):
            d.hose(
                [
                    (x, -0.69, 0.184),
                    (x, -0.698, 0.711),
                    (x, -0.592, 0.927),
                    (x, -0.31, 1.022),
                    (x, 0.101, 1.047),
                    (x, 0.53, 0.963),
                    (x, 0.698, 0.78),
                    (x, 0.699, 0.174),
                ],
                0.045,
                grime,
                5,
            )
            d.box((x, 0.693, 0.473), (0.128, 0.086, 0.173), yellow)


def salvage(d):
    if d.lod >= 2:
        return
    # A scatter of tied-down cargo. The central lanes remain traversable.
    if d.bow:
        crate(d, (5.184, -0.61, D), 16.7)
        drum(d, (6.971, -1.32, D))
        bundled(d, (20.429, 0.811, D), -18.0)
        crate(d, (23.826, -0.843, D), 8.6, plank.shade(1.3))
        drum(d, (46.93, -5.61, D))
        bundled(d, (50.581, 4.217, D), -34)
    else:
        bundled(d, (6.25, 1.073, D), 9.0)
        crate(d, (5.84, -1.168, D), -11.54)
        drum(d, (20.31, 1.206, D))
        crate(d, (24.018, -0.628, D), -17.24)
        crate(d, (25.614, 0.798, D), 3.7, plank.shade(1.24))
        bundled(d, (53.63, -3.37, D), 19.0)
        drum(d, (52.18, 4.25, D))
    for s in (-1, 1):
        with d.at(ORIGIN, (X, scale(Y, s), Z)):
            for x in (4.147, 28.368, 41.33 if d.bow else 31.68):
                with d.at((x, d.width(x) - 0.686, D)):
                    capstan(d)
            fender(d, 3.911 if d.bow else 4.938, 2.638, s)
            fender(d, 39.172 if d.bow else 41.714, 1.872, s)
            if not d.bow:
                fender(d, 43.91, 2.28, s)
            if not d.lod:
                # A few broken lines swing overboard from the remaining moorings.
                d.line((3.761, 9.814, D + 0.373), (2.116, 11.459, 1.371), 0.384, 0.049, wire, -0.168)
                d.line((28.783, 9.793, D + 0.432), (26.53, 10.914, 2.171), 0.73, 0.037, plank, 0.226)
                d.hose(
                    [
                        (3.81, 9.769, D + 0.169),
                        (3.36, 9.529, D + 0.057),
                        (2.95, 8.941, D + 0.053),
                        (2.788, 7.94, D + 0.048),
                        (2.852, 6.86, D + 0.065),
                        (2.47, 6.214, D + 0.069),
                        (1.971, 5.26, D + 0.083),
                        (0.713, 4.89, D - 0.351),
                        (-0.17, 4.214, 2.761),
                    ],
                    0.051,
                    wire,
                    6,
                )
    if d.lod:
        return
    coil(d, (3.09, 1.217, D + 0.015), 0.85, 4, plank, 0.042)
    coil(d, (28.421, -8.972, D + 0.024), 0.641, 3, grime, 0.041)
    cable = []
    for j in range(19):
        t = j / 18
        cable.append(
            (2.38 + 10.2 * t, 1.61 * sin(3.1 * t + 0.74) - 0.17 * sin(27.1 * t), D + 0.056 + 0.017 * sin(45.63 * t))
        )
    d.hose(cable, 0.045, wire, 6)
    d.hose([add(q, (-0.05, 0.132, 0.011)) for q in cable[:-3]], 0.036, plank, 6)
    for j in (0, 5, 11):
        q = cable[j]
        d.bar(add(q, (0.041, -0.052, 0.009)), add(q, (-0.041, 0.211, 0.039)), 0.082, 0.074, yellow)
    if not d.bow:
        coil(d, (57.772, 4.32, D + 0.015), 1.04, 5, plank, 0.041, 0.86)
        for j in range(4):
            q = (58.74, (-1) ** j * (4.867 if j < 2 else 1.327), D)
            with d.at(q):
                capstan(d)
        d.hose(
            [
                (58.63, 1.28, D + 0.413),
                (58.14, 1.831, D + 0.066),
                (58.03, 3.2, D + 0.058),
                (57.831, 3.872, D + 0.08),
                (57.326, 4.339, D + 0.115),
            ],
            0.049,
            plank,
            6,
        )


def basic(section, lod):
    d = Ship(section, lod)
    with d.at(ORIGIN, (scale(X, d.sign), Y, Z)):
        for f in (sides, deck_paint, breach, gangway, cargo, overboard, salvage) + (
            (derrick, windlass)
            if d.bow
            else (machinery, gallery, landing_pad, wheelhouse, radio_tower, funnel, lifeboat)
        ):
            f(d)
            if os.getenv("FLEET_COST"):
                print(f.__name__, len(d.f))
    return d


def export():
    preview = "preview" in sys.argv
    ao = int(sys.argv[1]) if len(sys.argv) > 1 else 56
    output = {}
    for section in ("bow", "stern"):
        if "bow" in sys.argv and section != "bow":
            continue
        if "stern" in sys.argv and section != "stern":
            continue
        for lod in (0, 1, 2, 3):
            if "hero" in sys.argv and lod:
                continue
            name = "fleet_wreck_" + section
            d = basic(section, lod)
            a, _f = d.save(
                name + (f"_lod{lod}" if lod else ""), ao=ao, ao_strength=0.74, grade=coating, preview=preview
            )
            if not lod:
                hi = a[:, :3].max(axis=0)
                lo = a[:, :3].min(axis=0)
                d.manifest["size"] = [round(float(k), 3) for k in hi - lo]
                output[name] = d.manifest
                print(" ", len(d.manifest["boxes"]), "OBBs,", len(d.manifest["loot"]), "loot positions")
    if len(output) == 2:
        path = (TMP if preview else ART) / "fleet_wreck.json"
        tmp = path.with_suffix(".partial")
        tmp.write_text(json.dumps(output, separators=(",", ":"), allow_nan=False) + "\n")
        os.replace(tmp, path)


if __name__ == "__main__":
    export()
