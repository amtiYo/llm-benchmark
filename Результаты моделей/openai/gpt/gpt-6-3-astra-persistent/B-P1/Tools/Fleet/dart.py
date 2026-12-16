"""DART 26 electric coastal enduro.

Ground contact is at Z=0. The fork, sliders and swingarm share the bike
origin in their neutral poses. The rims rotate about local Y and the shock
extends on local Z. See DartPoses.h for all runtime transformations.
"""

import itertools
import os
import sys
from math import cos, radians, sin, sqrt, tau

import numpy as np
from console import gauge
from drydock import (
    NX,
    NY,
    ORIGIN,
    Dock,
    P,
    X,
    Y,
    Z,
    add,
    alloy,
    amber,
    black,
    brass,
    bright,
    corner_rect,
    glass,
    graph,
    iron,
    led,
    light,
    mix,
    move,
    rot_y,
    rot_z,
    rubber,
    scale,
    seal,
    shadow,
    steel,
)
from optics import plane

FRONT = (0.792, 0.0, 0.364)
REAR = (-0.764, 0.0, 0.347)
HEAD = (0.414, 0.0, 1.049)
SWING = (-0.097, 0.0, 0.437)
LOW = (-0.342, 0.0, 0.509)
HIGH = (-0.211, 0.0, 0.816)
UP = (-0.45399049974, 0.0, 0.89100652419)
FORK = (0.89100652419, 0.0, 0.45399049974)
DISPLAY = (0.511, 0.0, 1.302)
EYE = (-0.276, 0.0, 1.659)
LAMP = (0.649, 0.0, 1.132)

# Lacquer, woven seat, dark composite, anodized aluminium, bare steel.
sapphire = P("1d55ad", 0.364, 0.44, tex=4, freq=2.13)
blue = P("307de3", 0.321, 0.35, tex=0, freq=2.4)
lapis = P("214287", 0.433, 0.461, tex=4, freq=2.381)
sky = P("51b3ed", 0.41, 0.336, tex=4, freq=2.081)
pearl = P("e9e9d8", 0.381, 0.265, tex=4, freq=1.77)
alabaster = P("b6beba", 0.483, 0.33, tex=4, freq=1.472)
azure = P("195866", 0.438, 0.294, tex=4, freq=1.74)
rescue = P("fe6b22", 0.412, 0.29, tex=0, freq=1.27)
burnt = P("b54223", 0.456, 0.359, tex=4, freq=2.61)
gold = P("e3a238", 0.31, 0.746, tex=0, freq=1.72)
titanium = P("777c7d", 0.35, 0.76, tex=0, freq=2.71)
anodized = P("323e4c", 0.383, 0.612, tex=0, freq=1.94)
powder = P("404853", 0.446, 0.432, tex=4, freq=2.44)
nickel = P("af9b77", 0.342, 0.741, tex=4, freq=1.85)
carbon = P("28313a", 0.412, 0.31, tex=3, freq=3.12)
woven = P("324049", 0.631, 0.114, tex=3, freq=3.9)
vinyl = P("222526", 0.683, 0.082, tex=3, freq=2.71)
slate = P("1a2131", 0.45, 0.372, tex=0, freq=2.82)
blackout = P("141a1d", 0.489, 0.149, tex=5)
tyre = P("2d3031", 0.733, 0.05, tex=3, freq=1.94)
grit = P("3b3b38", 0.759, 0.041, tex=4, freq=2.71)
silt = P("665c4d", 0.817, 0.038, tex=4, freq=2.97)
braid = P("202124", 0.612, 0.103, tex=3, freq=3.01)
cord = P("e59a36", 0.67, 0.092, tex=3, freq=3.72)
sack = P("424e57", 0.704, 0.073, tex=3, freq=2.98)
strap = P("4e5143", 0.778, 0.106, tex=3, freq=3.07)
letter = P("eee9d5", 0.592, 0.131, tex=5)
dial = P("092431", 0.216, 0.314, 0.273, 5)
dark = light("214d61", 0.458)
lit = light("85fcff", 3.64)
glint = light("c4f9ff", 6.37)
ice = light("66caff", 3.27)
beam = light("e2f9ff", 12.1)
hot = light("ff811f", 4.92)
tail = light("ff3214", 8.6)
stamp = light("a1f2ff", 1.33)


def mirror(s):
    return X, scale(Y, s), Z


def wear(a):
    """Salt haze and packed wet silt, concentrated at the lower panels."""
    x, y, z = a[:, :3].T
    pigment = a[:, 12:]
    painted = (a[:, 11] != 5) & (a[:, 10] == 0)
    splash = np.exp(-np.maximum(0.0, z - 0.264) * 5.31)
    f = np.sin(5.621 * x + 9.121 * y - 8.733 * z) * 0.253 + np.sin(12.139 * x + 20.51 * y + 0.954 * z) * 0.196
    f += 0.24 * np.cos(17.91 * x + 3.983 * y + 17.51 * z) + 0.187 * np.sin(32.124 * y - 41.043 * x + 28.61 * z)
    f += 0.139 * np.sin(79.12 * x + 40.12 * y + 83.9 * z) + 0.115 * np.sin(132.71 * x + 99.4 * y - 42.327 * z)
    stain = np.clip((0.544 * f + 0.123) * splash + 0.057 * f, 0.0, 0.463) * painted
    pigment[:] += (np.array([104.0, 93.0, 73.0], dtype="f") - pigment) * stain[:, None]
    pigment[:] *= (1.0 + painted * (0.098 * f - 0.012 * splash))[:, None]


def dust(a):
    """Use local angular noise to avoid baking a repeatable vertical seam."""
    x, y, z = a[:, :3].T
    p = a[:, 12:]
    r = np.hypot(x, z)
    factor = np.clip((r - 0.257) / 0.051, 0.0, 1.0) * (a[:, 11] != 5) * (a[:, 10] == 0)
    f = np.sin(17.36 * x - 36.63 * z) * 0.31 + np.cos(57.16 * x + 81.431 * z - 48.337 * y) * 0.291
    f += np.sin(133.1 * z + 67.6 * y + 31.7 * x) * 0.211 + np.cos(218.148 * x - 167.328 * y + 137.54 * z) * 0.235
    stain = np.clip(0.148 + 0.411 * f, 0.0, 0.55) * factor
    p[:] += (np.array([104.0, 91.0, 67.0], dtype="f") - p) * stain[:, None]


class Bike(Dock):
    def __init__(self, lod, seed=26211):
        super().__init__(lod, seed)
        self.n = (12, 8, 6, 5)[lod]
        self.hero = lod == 0
        self.near = lod < 2

    def tube(self, a, b, r, m, caps=False, n=None):
        self.rod(a, b, r, m, self.n if n is None else n, caps=caps)

    def pin(self, p, u, r=0.0088, m=steel):
        if not self.hero:
            return
        self.rod(p, move(p, u, r * 0.46), r, m, 6, caps=(None, m))
        self.rod(move(p, u, r * 0.46), move(p, u, r * 0.49), r * 0.48, shadow, 6, caps=(None, blackout))

    def flank(self, points, y, thick, m, edge=None, k=0.002, concave=False):
        self.prism((0, y, 0), X, Z, points, thick, m, k if self.hero else 0.0, edge, concave=concave)

    def letter(self, p, s, h, m=letter, width=0.654, slant=0.111):
        """Correct mirrored lettering without mirroring the complete body."""
        u = NX if self.flip else X
        if s == "26":
            self.race(p, u, Z, h, m, width, slant)
        else:
            self.label(p, u, Z, s, h, m, width=width, slant=slant)

    def race(self, p, u, v, h, m=letter, width=0.721, slant=0.171):
        # The two glyphs use a broad lower loop to stay legible in motion.
        shapes = (
            (
                -1,
                [
                    (0.0, 0.0),
                    (0.0, 0.341),
                    (0.689, 0.624),
                    (0.689, 0.79),
                    (0.34, 0.79),
                    (0.34, 0.672),
                    (0.0, 0.672),
                    (0.0, 0.902),
                    (0.103, 1.0),
                    (0.907, 1.0),
                    (1.0, 0.905),
                    (1.0, 0.527),
                    (0.313, 0.225),
                    (0.313, 0.194),
                    (1.0, 0.194),
                    (1.0, 0.0),
                ],
            ),
            (
                1,
                [
                    (0.0, 0.903),
                    (0.14, 1.0),
                    (0.911, 1.0),
                    (0.99, 0.901),
                    (0.99, 0.735),
                    (0.703, 0.735),
                    (0.703, 0.798),
                    (0.307, 0.798),
                    (0.307, 0.619),
                    (0.512, 0.619),
                    (0.512, 0.427),
                    (0.307, 0.427),
                    (0.307, 0.193),
                    (0.492, 0.193),
                    (0.492, 0.0),
                    (0.102, 0.0),
                    (0.0, 0.109),
                ],
            ),
            (
                1,
                [
                    (0.494, 0.0),
                    (0.494, 0.193),
                    (0.713, 0.193),
                    (0.713, 0.427),
                    (0.518, 0.427),
                    (0.518, 0.619),
                    (0.901, 0.619),
                    (1.0, 0.537),
                    (1.0, 0.1),
                    (0.906, 0.0),
                ],
            ),
        )
        for side, shape in shapes:
            self.plate(
                p,
                u,
                v,
                [
                    ((0.5 * side * (width + 0.093) + (a - 0.5) * width + (b - 0.5) * slant) * h, (b - 0.5) * h)
                    for a, b in shape
                ],
                m,
                True,
            )

    def arc(self, p, r0, r1, mat, start=0, span=tau, n=28):
        x, y, z = p
        for j in range(n):
            t = start + span * j / n
            u = start + span * (j + 1) / n
            self.face([(x + r * cos(a), y, z + r * sin(a)) for a, r in ((t, r0), (u, r0), (u, r1), (t, r1))], mat, Y)

    def lug(self, w, l, h, m, angle, lean):
        """A low trapezoidal shoulder block, in a radial tire frame."""
        root = [(-w, -l), (0.622 * w, -l), (w, -0.673 * l), (w, l), (-0.676 * w, l), (-w, 0.561 * l)]
        bottom = []
        top = []
        for a, b in root:
            bottom.append((-0.009, a, b + a * angle))
            top.append((h, a * 0.927, b * 0.872 + a * angle + lean))
        self.loft([bottom, top], tyre, caps=(None, m))

    def boot(self, p, m, r=0.032, h=0.061, axis=Y):
        self.lathe(
            p,
            axis,
            [(-0.5 * h, 0.854 * r), (-0.424 * h, r), (0.403 * h, r), (0.5 * h, 0.841 * r)],
            m,
            10,
            [iron, m, alloy],
            caps=(graph, graph),
        )


def tyre_case(d, R, W):
    n = (52, 32, 20, 12)[d.lod]
    if d.lod == 3:
        profile = [(-W * 0.41, R - 0.089), (-W, R - 0.049), (0.0, R), (W, R - 0.049), (W * 0.41, R - 0.089)]
        d.lathe(ORIGIN, Y, profile, tyre, n, caps=False)
        return
    lower = R - 0.098
    if d.lod == 2:
        profile = [
            (-W * 0.751, lower),
            (-W, R - 0.053),
            (-W * 0.721, R - 0.009),
            (0.0, R),
            (W * 0.721, R - 0.009),
            (W, R - 0.053),
            (W * 0.751, lower),
        ]
        d.lathe(ORIGIN, Y, profile, tyre, n, [blackout, tyre, grit, grit, tyre, blackout], False)
        return
    profile = [
        (-W * 0.71, lower),
        (-W * 0.913, R - 0.083),
        (-W, R - 0.057),
        (-W * 0.968, R - 0.042),
        (-W * 0.836, R - 0.029),
        (-W * 0.591, R - 0.016),
        (-W * 0.342, R - 0.012),
        (0.0, R - 0.009),
    ]
    if not d.hero:
        profile = [
            (-W * 0.741, lower),
            (-W, R - 0.058),
            (-W * 0.846, R - 0.027),
            (-W * 0.463, R - 0.012),
            (0.0, R - 0.006),
        ]
    profile += [(-a, b) for a, b in profile[-2::-1]]
    bands = [blackout, tyre, tyre, blackout, tyre, seal, seal] if d.hero else [tyre, tyre, blackout, grit]
    d.lathe(ORIGIN, Y, profile, tyre, n, bands + bands[::-1], False)
    # Opposite staggered rows make the contact patch broken up from above.
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            count = 36 if d.hero else 21
            for j in range(count):
                with d.at(ORIGIN, rot_y((j + 0.197 * s) * 360 / count)):
                    m = grit.tint("534f44", 0.35 * d.rng.random())
                    if d.hero:
                        with d.at((R - 0.0138, W * 0.338, 0), rot_z(11.0)):
                            d.lug(W * 0.393, 0.0186 if j % 2 else 0.0156, 0.0117, m, 0.221, 0.0025)
                        with d.at((R - 0.0297, W * 0.851, 0.0226), rot_z(39.0)):
                            d.lug(W * 0.254, 0.0141 if j % 2 else 0.0179, 0.0132, m, -0.329, 0.0023)
                    else:
                        d.box((R - 0.013, W * 0.479, 0.0), (0.022, W * 0.83, 0.044), m)
    if not d.hero:
        return
    # Molded lettering faces outwards from each sidewall.
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            d.arc((0, W * 1.011, 0), R - 0.0691, R - 0.0673, grit, n=48)
            for i in range(32):
                with d.at(ORIGIN, rot_y(i * 11.25)):
                    if i % 16 in (6, 7, 8, 9, 10):
                        continue
                    d.mark((R - 0.061, W * 1.007, 0), X, Z, 0.021, 0.005, seal)
                    d.mark((R - 0.061, W * 1.011, 0.012), X, Z, 0.012, 0.007, grit)
            for k in (-1, 1):
                with d.at(ORIGIN, rot_y(0.0 if k == 1 else 180.0)):
                    for j, ch in enumerate("TIDE AT"):
                        with d.at(ORIGIN, rot_y((j - 3) * s * 3.47)):
                            d.letter((0, W * 1.021, R - 0.058), ch, 0.0193, alabaster if k == 1 else grit, width=0.664)
                    for dx in (-0.086, 0.086):
                        d.mark((dx, W * 1.006, R - 0.072), X, Z, 0.016, 0.005, letter)


def spokes(d, R, W, m, rear):
    ring = R - 0.089
    n = (38, 22, 14, 9)[d.lod]
    if d.lod == 3:
        d.lathe(
            ORIGIN, Y, [(-0.029, ring + 0.004), (0.0, ring - 0.024), (0.029, ring + 0.004)], anodized, 10, caps=False
        )
        for i in range(6):
            with d.at(ORIGIN, rot_y(i * 60)):
                d.bar((0.067, 0, 0), (ring - 0.009, 0, -0.02), 0.044, 0.039, anodized)
        return
    if d.lod == 2:
        d.lathe(
            ORIGIN,
            Y,
            [(-0.021, ring - 0.023), (-W * 0.773, ring + 0.006), (W * 0.773, ring + 0.006), (0.021, ring - 0.023)],
            m,
            n,
            caps=False,
        )
    else:
        d.lathe(
            ORIGIN,
            Y,
            [
                (-W * 0.819, ring + 0.006),
                (-W * 0.837, ring - 0.007),
                (-W * 0.541, ring - 0.019),
                (W * 0.541, ring - 0.019),
                (W * 0.837, ring - 0.007),
                (W * 0.819, ring + 0.006),
            ],
            m,
            n,
            [m, anodized, carbon, anodized, m],
            False,
        )
    if d.hero:
        for s in (-1, 1):
            with d.at(ORIGIN, mirror(s)):
                d.arc((0, W * 0.843, 0), ring - 0.003, ring + 0.0011, sky if not rear else rescue, n=38)
                for i in range(3):
                    d.arc((0, W * 0.846, 0), ring - 0.011, ring - 0.003, pearl, tau * i / 3, 0.337, 4)
                    d.arc((0, W * 0.847, 0), ring - 0.011, ring - 0.003, gold, tau * i / 3 + 0.391, 0.091, 2)
    if d.near:
        # Six double spokes, tapering from a brushed hub into the rim.
        for j in range(6):
            with d.at(ORIGIN, rot_y(j * 60)):
                for s in (-1, 1):
                    end = (sqrt((ring - 0.012) ** 2 - 0.061**2), 0.001, -0.034 + 0.058 * s)
                    d.bar((0.074, 0.0, 0.014 * s), end, 0.025, 0.019 if d.hero else 0.028, anodized)
                    if d.hero:
                        d.bar((0.091, 0.011, 0.014 * s), add(end, (0, 0.0, 0)), 0.011, 0.008, alloy)
                        d.bar((0.091, -0.011, 0.014 * s), end, 0.011, 0.008, alloy)
                        d.box(move(end, X, 0.004), (0.033, 0.039, 0.037), m)
                if d.hero:
                    d.box((ring - 0.012, 0.0, 0.0), (0.026, 0.054, 0.022), nickel)
                d.box((0.082, 0, 0.0), (0.039, 0.039, 0.058), m)
    else:
        for i in range(7):
            with d.at(ORIGIN, rot_y(i * 360 / 7)):
                d.bar((0.059, 0, 0), (ring - 0.016, 0, -0.045), 0.039, 0.044, m)


def motor(d, W, rear):
    n = (24, 12, 8, 6)[d.lod]
    r = 0.124 if rear else 0.093
    width = W + 0.009
    if not d.near:
        d.rod((0, -width, 0), (0, width, 0), r, titanium, n)
        return
    d.lathe(
        ORIGIN,
        Y,
        [
            (-width, r * 0.513),
            (-width * 0.879, r * 0.86),
            (-width * 0.671, r),
            (0.671 * width, r),
            (width * 0.879, r * 0.86),
            (width, r * 0.513),
        ],
        iron,
        n,
        [alloy, graph, anodized, graph, alloy],
    )
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            d.rod((0, width * 0.854, 0), (0, width + 0.001, 0), r * 0.548, graph, n)
            d.rod((0, width, 0), (0, width + 0.01, 0), 0.031, nickel, 9 if d.hero else 5)
            if not d.hero:
                continue
            d.arc((0, width * 0.903, 0), r * 0.772, r * 0.896, gold if rear else sapphire, n=n)
            d.arc((0, width + 0.0014, 0), r * 0.421, r * 0.493, bright, n=n)
            for i in range(12):
                with d.at(ORIGIN, rot_y(i * 30)):
                    d.mark((r * 0.658, width * 0.951, 0), X, Z, r * 0.148, 0.012, blackout)
                    if i % 3 == 0:
                        d.mark((r * 0.896, width * 0.858, 0), X, Z, 0.021, 0.015, ice if rear else hot)
                    d.rod(
                        (r * 0.393, width + 0.0006, 0),
                        (r * 0.393, width + 0.0053, 0),
                        0.0041,
                        titanium,
                        5,
                        caps=(None, titanium),
                    )
    if d.hero:
        # A perforated steel annulus with the electric motor visible through it.
        side = 1 if rear else -1
        with d.at((0, width * 0.662 * side, 0), mirror(side)):
            d.lathe(
                ORIGIN,
                Y,
                [(0, 0.138), (0.004, 0.139), (0.004, 0.154), (0.0, 0.154), (0, 0.138)],
                titanium,
                32,
                caps=False,
            )
            for i in range(24):
                with d.at(ORIGIN, rot_y(i * 15)):
                    if i % 4 == 0:
                        d.bar((r * 0.781, 0.001, 0), (0.142, 0.001, 0.031), 0.005, 0.014, steel)
                        d.rod((0.134, 0.003, 0.026), (0.134, 0.007, 0.026), 0.0051, brass, 5)
                    d.mark((0.147, 0.0048, 0), X, Z, 0.006, 0.014, blackout)
                    d.mark((0.148, -0.0008, 0), NX, Z, 0.006, 0.014, blackout)


def wheel(lod, rear):
    d = Bike(lod, 8001 + int(rear))
    r, w = (0.347, 0.071) if rear else (0.364, 0.056)
    tyre_case(d, r, w)
    spokes(d, r, w, lapis if rear else sapphire, rear)
    motor(d, w, rear)
    return d


def guard(d, c, r, w, angles, hue):
    """Compound-curved fender with a folded dark underside and raised rib."""
    a, b = angles
    sections = (21, 12, 7, 5)[d.lod]
    if d.hero:
        profile = [
            (-1.0, -0.021),
            (-0.831, -0.004),
            (-0.212, 0.003),
            (-0.159, 0.006),
            (0.159, 0.006),
            (0.212, 0.003),
            (0.831, -0.004),
            (1.0, -0.021),
            (1.0, -0.028),
            (0.811, -0.013),
            (-0.811, -0.013),
            (-1.0, -0.028),
        ]
    else:
        profile = [(-1.0, -0.022), (-0.618, 0.002), (0.618, 0.002), (1.0, -0.022), (0.927, -0.029), (-0.927, -0.029)]
    rings = []
    for i in range(sections + 1):
        t = i / sections
        edge = min(1.0, t * 6.0, (1.0 - t) * 7.0)
        ring = []
        for side, offset in profile:
            q = radians(a + (b - a) * t + 3.1 * abs(side) * max(0.0, 1 - t * 6.0))
            h = r + offset + 0.017 * (1.0 - edge)
            ring.append(add(c, (cos(q) * h, w * side * (0.834 + 0.166 * edge), sin(q) * h)))
        rings.append(ring)
    d.loft(
        rings,
        hue,
        lambda i, j: (
            carbon
            if j >= len(profile) - 4
            else pearl
            if i == 0 and j != 0
            else lapis
            if d.hero and j in (0, 6)
            else sky
            if d.hero and j == 3
            else hue
        ),
        caps=(slate, carbon),
        concave=True,
    )
    if d.hero:
        for s in (-1, 1):
            for i in range(2, sections - 1):
                q0, q1 = radians(a + (b - a) * i / sections), radians(a + (b - a) * (i + 1) / sections)
                m = letter if i in (3, 4, 5, 7) else rescue if i in (6, 8) else sapphire
                coords = [(0.501, q0), (0.769, q0), (0.769, q1), (0.501, q1)]
                pts = [add(c, (cos(q) * (r - 0.001), k * w * s, sin(q) * (r - 0.001))) for k, q in coords]
                d.face(pts, m, (cos(q0), 0, sin(q0)))


def fork_position(offset, y=0.0, lead=0.0):
    return add(move(move(FRONT, UP, offset), FORK, lead), (0.0, y, 0.0))


def lower(lod):
    d = Bike(lod)
    guard(d, FRONT, 0.409, 0.087, (28.0, 146.0), pearl)
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            # Exposed, polished shafts slide inside the inverted fork housings.
            d.tube(fork_position(0.017, 0.106), fork_position(0.521, 0.106), 0.0217, bright)
            d.tube(fork_position(-0.037, 0.106), fork_position(0.126, 0.106), 0.0326, anodized, True)
            d.rod((0.792, 0.074, 0.364), (0.792, 0.142, 0.364), 0.0344, powder, d.n)
            if not d.near:
                d.bar(fork_position(0.038, 0.107, 0.041), fork_position(0.327, 0.108, 0.041), 0.047, 0.048, blue)
                continue
            d.rod((0.792, 0.139, 0.364), (0.792, 0.149, 0.364), 0.0246, gold, 8)
            d.rod((0.792, 0.148, 0.364), (0.792, 0.154, 0.364), 0.0141, steel, 6)
            d.tube(fork_position(0.091, 0.106), fork_position(0.138, 0.106), 0.0351, titanium, True)
            d.bar(
                fork_position(0.019, 0.106, 0.05),
                fork_position(0.331, 0.106, 0.05),
                0.058,
                0.026,
                sapphire,
                0.003 if d.hero else 0.0,
                up=FORK,
                edge=blue,
            )
            d.bar(fork_position(0.223, 0.106, -0.011), fork_position(0.403, 0.079, -0.036), 0.026, 0.018, carbon)
            d.bar(fork_position(0.123, 0.107, -0.024), fork_position(0.392, 0.083, 0.061), 0.018, 0.021, iron)
            if not d.hero:
                continue
            for z in (0.057, 0.091, 0.121):
                d.pin(fork_position(z, 0.142, 0.008), Y, 0.006)
            d.pin((0.792, 0.154, 0.364), Y, 0.009)
            with d.at(fork_position(0.178, 0.106, 0.011), (FORK, Y, UP)):
                d.box((0.008, 0, -0.038), (0.034, 0.051, 0.041), anodized, 0.003, iron)
                d.mark((0.0531, 0.0, 0), NY, Z, 0.041, 0.219, lapis)
                d.mark((0.0534, 0.0, 0.068), NY, Z, 0.039, 0.043, rescue)
                d.mark((0.0536, 0.0, 0.024), NY, Z, 0.027, 0.039, hot)
                for k in range(4):
                    d.mark((0.0538, 0.0, -0.073 + k * 0.019), NY, Z, 0.032, 0.011, pearl if k == 1 else sky)
                d.mark((0.036, 0.1355 - 0.106, 0.007), X, Z, 0.018, 0.213, blue)
                for i in range(4):
                    d.pin((0.038, 0.029, -0.107 + 0.065 * i), Y, 0.005, bright)
            d.tube(fork_position(0.232, 0.105, -0.027), fork_position(0.384, 0.086, -0.041), 0.006, sapphire, True, 6)
            d.mark((0.791, 0.1542, 0.365), X, Z, 0.018, 0.003, blackout)
    if d.near:
        # Single-sided regenerative hub lead and insulated socket.
        d.bar((0.777, -0.096, 0.389), (0.653, -0.09, 0.446), 0.037, 0.026, anodized)
        d.box((0.668, -0.085, 0.444), (0.073, 0.051, 0.081), rescue, 0.008 if d.hero else 0.0, burnt)
        if d.hero:
            d.hose(
                [
                    (0.674, -0.081, 0.485),
                    (0.669, -0.082, 0.514),
                    (0.677, -0.114, 0.562),
                    (0.706, -0.134, 0.583),
                    (0.721, -0.121, 0.585),
                    (0.713, -0.106, 0.586),
                ],
                0.0067,
                braid,
                6,
            )
            d.mark((0.669, -0.111, 0.446), NX, Z, 0.051, 0.042, slate)
            d.logo((0.667, -0.112, 0.445), NX, Z, 0.021, letter)
            d.pin((0.65, -0.111, 0.457), NY, 0.005)
    return d


def swingarm(lod):
    d = Bike(lod)
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            if lod == 3:
                d.bar(SWING[:1] + (0.122, 0.437), (-0.764, 0.122, 0.347), 0.071, 0.103, anodized)
                continue
            # Open spars are mounted outboard of the axle and spoke envelope.
            cheek = [
                (-0.829, 0.347),
                (-0.793, 0.389),
                (-0.421, 0.441),
                (-0.286, 0.482),
                (-0.159, 0.489),
                (-0.091, 0.504),
                (-0.046, 0.463),
                (-0.047, 0.399),
                (-0.262, 0.341),
                (-0.411, 0.327),
                (-0.796, 0.309),
            ]
            d.flank(cheek, 0.125, 0.047, anodized, alloy, 0.006, True)
            d.tube((-0.764, 0.071, 0.347), (-0.764, 0.163, 0.347), 0.0423, iron, True)
            if not d.near:
                continue
            d.rod((-0.764, 0.161, 0.347), (-0.764, 0.171, 0.347), 0.0312, sapphire, d.n)
            d.rod((-0.764, 0.169, 0.347), (-0.764, 0.178, 0.347), 0.0226, steel, 6)
            d.bar((-0.147, 0.128, 0.448), (-0.344, 0.129, 0.505), 0.041, 0.033, alloy)
            d.bar((-0.344, 0.129, 0.505), (-0.646, 0.123, 0.383), 0.034, 0.024, titanium)
            d.bar((-0.426, 0.129, 0.424), (-0.446, 0.109, 0.549), 0.019, 0.026, carbon)
            d.bar((-0.638, 0.122, 0.393), (-0.533, 0.111, 0.665), 0.019, 0.018, carbon)
            d.mark((-0.687, 0.149, 0.346), X, Z, 0.079, 0.046, titanium, 0.007)
            if not d.hero:
                continue
            d.pin((-0.764, 0.178, 0.347), Y, 0.014, bright)
            d.mark((-0.68, 0.1496, 0.347), X, Z, 0.038, 0.029, blackout, 0.004)
            d.pin((-0.684, 0.151, 0.346), Y, 0.009, steel)
            for x, z in ((-0.537, 0.377), (-0.291, 0.419), (-0.246, 0.427), (-0.192, 0.43)):
                d.pin((x, 0.151, z), Y, 0.007)
            d.plate(
                (0, 0.1491, 0), X, Z, [(-0.622, 0.348), (-0.558, 0.394), (-0.302, 0.442), (-0.348, 0.376)], titanium
            )
            d.plate((0, 0.1498, 0), X, Z, [(-0.569, 0.364), (-0.532, 0.391), (-0.339, 0.424), (-0.367, 0.386)], slate)
            for i in range(5):
                x = -0.543 + i * 0.031
                d.plate(
                    (x, 0.1504, 0.377 + 0.0044 * i),
                    X,
                    Z,
                    [(-0.008, -0.008), (0.004, 0.008), (0.015, 0.008), (0.003, -0.008)],
                    blue if i < 3 else amber,
                )
            d.plate((0, 0.1489, 0), X, Z, [(-0.233, 0.392), (-0.202, 0.438), (-0.082, 0.471), (-0.134, 0.391)], slate)
            d.letter((-0.179, 0.151, 0.412), "EV", 0.0269, blue)
            d.rod((-0.097, 0.129, 0.437), (-0.097, 0.157, 0.437), 0.065, graph, 10)
            d.pin((-0.097, 0.158, 0.437), Y, 0.038, titanium)
    d.tube((-0.342, -0.147, 0.509), (-0.342, 0.147, 0.509), 0.033, iron, True)
    if lod < 3:
        guard(d, REAR, 0.391, 0.101, (16.0, 59.0), carbon)
    if d.hero:
        for s in (-1, 1):
            d.pin((-0.342, 0.148 * s, 0.509), scale(Y, s), 0.019, bright)
        d.hose(
            [
                (-0.711, 0.146, 0.36),
                (-0.677, 0.137, 0.318),
                (-0.582, 0.146, 0.302),
                (-0.457, 0.134, 0.293),
                (-0.319, 0.131, 0.309),
                (-0.22, 0.13, 0.342),
                (-0.141, 0.135, 0.397),
            ],
            0.0128,
            vinyl,
            8,
        )
        d.hose(
            [
                (-0.753, 0.137, 0.367),
                (-0.719, 0.123, 0.31),
                (-0.582, 0.13, 0.288),
                (-0.457, 0.114, 0.277),
                (-0.338, 0.111, 0.296),
                (-0.219, 0.111, 0.323),
                (-0.137, 0.113, 0.391),
            ],
            0.009,
            cord,
            7,
        )
        for x, z in ((-0.581, 0.299), (-0.412, 0.296), (-0.253, 0.314)):
            d.box((x, 0.122, z), (0.028, 0.058, 0.041), graph, 0.003, steel)
            d.pin((x, 0.153, z), Y, 0.005)
    return d


def shock(lod):
    d = Bike(lod)
    if lod == 3:
        d.rod(ORIGIN, (0, 0, 0.34), 0.043, rescue, 4)
        return d
    for z in (0.0, 0.34):
        d.rod((0, -0.044, z), (0, 0.044, z), 0.037, anodized, d.n)
    d.rod(ORIGIN, (0, 0, 0.343), 0.0252, bright, d.n)
    d.rod((0, 0, 0.037), (0, 0, 0.107), 0.0317, gold, d.n)
    if d.hero:
        pts = [(0.046 * cos(tau * i / 12), 0.046 * sin(tau * i / 12), 0.071 + 0.205 * i / 90) for i in range(91)]
        d.hose(pts, 0.0091, rescue, 7)
    else:
        d.rod((0, 0, 0.071), (0, 0, 0.281), 0.0479, rescue, 8)
        if d.near:
            for i in range(7):
                low = 0.077 + 0.03 * i
                d.rod((0, 0, low), (0, 0, low + 0.014), 0.049, carbon, 8, caps=False)
    for z in (0.068, 0.281):
        d.rod((0, 0, z - 0.013), (0, 0, z + 0.013), 0.0529, iron, d.n)
        if d.hero:
            d.rod((0, 0, z - 0.003), (0, 0, z + 0.004), 0.0536, blue, d.n, caps=False)
    return d


def steering(d):
    # Twin inverted stanchions with the moving shaft in lower().
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            d.tube(fork_position(0.356, 0.106), fork_position(0.817, 0.106), 0.0312, gold, True)
            if d.lod == 3:
                continue
            for z0, z1, m in ((0.351, 0.404, anodized), (0.539, 0.582, powder), (0.748, 0.817, graph)):
                d.tube(fork_position(z0, 0.106), fork_position(z1, 0.106), 0.0344, m, True)
            d.tube(fork_position(0.817, 0.106), fork_position(0.834, 0.106), 0.0298, steel, True)
            if not d.hero:
                continue
            d.tube(fork_position(0.834, 0.106), fork_position(0.85, 0.106), 0.0175, blue, True, 6)
            d.tube(fork_position(0.849, 0.106), fork_position(0.854, 0.106), 0.0093, rescue, True)
            for x in (0.384, 0.396, 0.649, 0.662, 0.676, 0.806):
                d.tube(fork_position(x, 0.106), fork_position(x + 0.004, 0.106), 0.0349, bright, False)
            d.tube(fork_position(0.441, 0.106), fork_position(0.521, 0.106), 0.0322, blackout)
            for x in (0.444, 0.479, 0.488):
                d.tube(fork_position(x, 0.106), fork_position(x + 0.006, 0.106), 0.0326, hot if x == 0.479 else steel)
    if d.lod == 3:
        return
    # Lower yoke, upper crown, head bearing, accessory supports.
    for h in (0.611, 0.783):
        q = fork_position(h)
        with d.at(q, (FORK, Y, UP)):
            d.box((-0.022, 0, 0), (0.087, 0.246, 0.042), anodized, 0.007 if d.hero else 0.0, titanium)
            for s in (-1, 1):
                d.rod((0, 0.106 * s, -0.026), (0, 0.106 * s, 0.026), 0.0431, iron, d.n)
                if d.hero:
                    d.pin((-0.035, 0.106 * s, 0.0), NX, 0.009, steel)
                    d.pin((0.035, 0.106 * s, 0.0), X, 0.009, steel)
                    d.pin((-0.032, 0.054 * s, 0.022), Z, 0.009, gold)
    p = move(HEAD, UP, -0.177)
    d.tube(p, move(HEAD, UP, 0.071), 0.0371, steel, True)
    if not d.near:
        return
    d.tube(move(HEAD, UP, 0.041), move(HEAD, UP, 0.074), 0.0482, graph, True)
    d.tube(move(HEAD, UP, 0.071), move(HEAD, UP, 0.083), 0.0326, gold, True)
    for s in (-1, 1):
        d.bar((0.417, 0.072 * s, 1.077), (0.559, 0.159 * s, 1.244), 0.027, 0.023, anodized)
        d.bar((0.496, 0.104 * s, 0.94), (0.58, 0.12 * s, 1.152), 0.022, 0.031, titanium)
        if d.hero:
            d.hose(
                [
                    (0.532, 0.137 * s, 0.926),
                    (0.531, 0.151 * s, 0.962),
                    (0.498, 0.167 * s, 1.044),
                    (0.471, 0.157 * s, 1.093),
                    (0.494, 0.13 * s, 1.177),
                    (0.521, 0.103 * s, 1.229),
                ],
                0.0066,
                vinyl,
                6,
            )
            d.hose(
                [
                    (0.517, 0.129 * s, 0.926),
                    (0.521, 0.158 * s, 0.975),
                    (0.469, 0.171 * s, 1.049),
                    (0.453, 0.163 * s, 1.099),
                    (0.464, 0.121 * s, 1.197),
                    (0.527, 0.092 * s, 1.247),
                ],
                0.0046,
                cord if s > 0 else braid,
                6,
            )


def segment():
    d = Bike(0)
    d.plate(
        ORIGIN,
        Y,
        Z,
        [(-0.0117, 0), (-0.009, 0.0029), (0.009, 0.0029), (0.0117, 0), (0.009, -0.0029), (-0.009, -0.0029)],
        lit,
    )
    return d


def instruments(d):
    with d.at(DISPLAY, rot_y(31.0)):
        if d.lod >= 2:
            d.box((0.037, 0, 0), (0.071, 0.353, 0.197), graph)
            d.mark((-0.001, 0, 0), Y, Z, 0.311, 0.159, glass)
            return
        d.prism(
            (0.046, 0, 0),
            Y,
            Z,
            corner_rect(0.179, 0.101, 0.027),
            0.061,
            anodized,
            0.0067 if d.hero else 0.0,
            titanium,
            back=slate,
            cap=carbon,
        )
        d.prism((0.018, 0, 0), Y, Z, corner_rect(0.164, 0.084, 0.013), 0.014, seal, back=blackout)
        d.prism(
            (0.0067, 0.074, 0),
            Y,
            Z,
            corner_rect(0.073, 0.071, 0.011),
            0.0134,
            dial,
            0.002 if d.hero else 0.0,
            powder,
            back=dial,
        )
        d.box((0.078, 0, -0.004), (0.026, 0.201, 0.147), sapphire, 0.007 if d.hero else 0.0, lapis)
        d.mark((0.092, 0, 0.021), NY, Z, 0.156, 0.061, lapis, 0.012)
        d.race((0.093, 0, 0.021), NY, Z, 0.047, letter, slant=0.141)
        if not d.hero:
            return
        # The LCD backing lies at X=0. The virtual speed/boost segments
        # live in front of it. One needle rotates about the gauge spindle.
        gauge(d, (0.016, -0.076, 0.003), 0.0688, "KM", ice)
        for i in range(3):
            y = 0.036 + i * 0.039
            for z in (0.051, -0.003, 0.024):
                d.mark((-0.0006, y, z), Y, Z, 0.0234, 0.0058, dark, 0.002)
            for s in (-1, 1):
                for z in (0.0375, 0.0105):
                    d.mark((-0.0006, y + s * 0.0135, z), Y, Z, 0.0058, 0.0234, dark, 0.002)
        d.label((-0.001, 0.053, -0.019), Y, Z, "KM/H", 0.0121, stamp, width=0.628)
        d.mark((-0.0009, 0.106, -0.019), Y, Z, 0.044, 0.009, blue)
        d.logo((-0.0015, 0.106, -0.019), Y, Z, 0.008, letter)
        for i in range(10):
            d.mark((-0.0006, 0.022 + i * 0.012, -0.047), Y, Z, 0.0063, 0.0176, dark, 0.002)
        d.mark((-0.0009, 0.071, -0.0341), Y, Z, 0.112, 0.0018, ice)
        for j in range(4):
            d.mark((-0.0008, 0.022 + j * 0.035, -0.061), Y, Z, 0.009, 0.0018, stamp)
        d.label((0.012, -0.005, 0.091), Y, Z, "DART", 0.0117, letter, width=0.795, slant=0.161)
        d.race((0.012, 0.035, 0.091), Y, Z, 0.0117, letter, slant=0.161)
        d.logo((0.012, -0.044, 0.091), Y, Z, 0.0117, rescue)
        d.label((0.0111, -0.027, -0.0917), Y, Z, "RIPTIDE", 0.0083, steel, width=0.733)
        for i in range(8):
            d.mark((0.0113, 0.012 + 0.009 * i, -0.0917), Y, Z, 0.005, 0.0064, hot if i > 5 else ice)
        for s in (-1, 1):
            with d.at(ORIGIN, mirror(s)):
                d.box((0.012, 0.171, 0), (0.013, 0.014, 0.119), titanium, 0.0027, alloy)
                for z in (0.052, 0, -0.052):
                    d.pin((0.005, 0.171, z), NX, 0.0042)
                for z in (-0.089, 0.089):
                    d.pin((0.016, 0.134, z), NX, 0.0054)
                d.box((0.061, 0.177, 0), (0.019, 0.011, 0.094), blue)
                d.mark((0.061, 0.184, 0.0), X, Z, 0.013, 0.047, ice)
                d.mark((0.094, 0.069, -0.041), NY, Z, 0.039, 0.037, anodized)
                d.pin((0.092, 0.078, -0.041), X, 0.008)
        for j in range(7):
            d.box((0.093, 0.0, -0.073 + j * 0.0068), (0.008, 0.137, 0.0037), anodized)
        # A carbon visor shields the LCD from glare.
        d.prism(
            (0.001, 0, 0.101),
            X,
            Y,
            [(-0.032, -0.126), (-0.015, -0.167), (0.052, -0.168), (0.052, 0.168), (-0.015, 0.167), (-0.032, 0.126)],
            0.008,
            carbon,
            0.0018,
            graph,
            cap=sapphire,
        )
        d.mark((-0.03, 0, 0.106), Y, X, 0.234, 0.003, sky)


def handlebar(d):
    if d.lod >= 2:
        for s in (-1, 1):
            d.bar((0.392, 0, 1.109), (0.187, 0.351 * s, 1.189), 0.033, 0.037, titanium)
            d.bar((0.187, 0.311 * s, 1.189), (0.187, 0.478 * s, 1.189), 0.048, 0.052, blackout)
            d.box((0.261, 0.387 * s, 1.221), (0.084, 0.209, 0.081), sapphire)
        return
    d.tube((0.363, -0.141, 1.129), (0.363, 0.141, 1.129), 0.0219, anodized, True)
    d.boot((0.363, 0, 1.129), carbon, 0.043, 0.144)
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            d.bar((0.391, 0.079, 1.064), (0.363, 0.079, 1.146), 0.037, 0.053, graph)
            d.boot((0.363, 0.083, 1.129), titanium, 0.036, 0.027)
            d.hose(
                [
                    (0.363, 0.098, 1.129),
                    (0.35, 0.152, 1.133),
                    (0.302, 0.192, 1.149),
                    (0.212, 0.269, 1.182),
                    (0.187, 0.303, 1.189),
                    (0.187, 0.459, 1.189),
                ],
                0.0177,
                titanium,
                9 if d.hero else 5,
            )
            d.tube((0.187, 0.327, 1.189), (0.187, 0.477, 1.189), 0.0223, vinyl, True)
            d.boot((0.187, 0.328, 1.189), slate, 0.0288, 0.013)
            d.rod((0.187, 0.471, 1.189), (0.187, 0.487, 1.189), 0.0243, blue, d.n)
            d.box((0.187, 0.304, 1.191), (0.068, 0.063, 0.078), seal, 0.008 if d.hero else 0.0, iron)
            # Upswept two-layer brush guard. The palm and throttle remain
            # completely open on their rear and underside.
            shield = [(0.223, 1.205), (0.262, 1.171), (0.293, 1.178), (0.331, 1.246), (0.308, 1.263), (0.267, 1.244)]
            d.flank(shield, 0.392, 0.182, sapphire, blue, 0.005)
            d.bar((0.187, 0.474, 1.189), (0.25, 0.467, 1.211), 0.017, 0.017, graph)
            d.bar((0.269, 0.259, 1.194), (0.303, 0.338, 1.227), 0.018, 0.021, alloy)
            if not d.hero:
                continue
            d.box((0.285, 0.49, 1.221), (0.052, 0.022, 0.031), anodized, 0.007, iron)
            d.mark((0.29, 0.503, 1.221), X, Z, 0.032, 0.016, hot, 0.004)
            d.plate((0.0, 0.484, 0), X, Z, [(0.246, 1.201), (0.28, 1.184), (0.316, 1.243), (0.296, 1.242)], sky)
            d.plate((0.0, 0.485, 0), X, Z, [(0.266, 1.205), (0.282, 1.196), (0.302, 1.238), (0.289, 1.237)], letter)
            d.plate(
                (0.0, 0.297, 0), NX, Z, [(-0.241, 1.197), (-0.264, 1.186), (-0.318, 1.25), (-0.299, 1.248)], alabaster
            )
            # Recessed split impact ribs on each side.
            with d.at((0.314, 0.392, 1.214), rot_y(28.0)):
                d.mark((0.006, 0, 0), NY, Z, 0.144, 0.04, lapis, 0.009)
                d.logo((0.007, 0, 0), NY, Z, 0.024, letter)
            d.rod((0.187, 0.475, 1.189), (0.187, 0.49, 1.189), 0.0172, steel, 8)
            d.pin((0.187, 0.49, 1.189), Y, 0.009)
            for i in range(11):
                y = 0.338 + 0.0122 * i
                d.tube((0.187, y, 1.189), (0.187, y + 0.0062, 1.189), 0.0229 if i % 2 else 0.0236, rubber, False, 9)
            # Short clutch and front-brake levers with ball tips.
            d.bar((0.238, 0.278, 1.174), (0.239, 0.336, 1.169), 0.017, 0.016, graph, 0.003)
            d.bar((0.239, 0.336, 1.169), (0.23, 0.438, 1.166), 0.012, 0.01, bright, 0.002)
            d.rod((0.23, 0.43, 1.166), (0.23, 0.449, 1.166), 0.0096, titanium, 9, 0.003)
            d.rod((0.232, 0.272, 1.163), (0.232, 0.272, 1.197), 0.0118, brass, 7)
            d.box((0.243, 0.25, 1.213), (0.046, 0.063, 0.041), titanium, 0.004, iron)
            d.box((0.243, 0.25, 1.234), (0.051, 0.068, 0.011), slate, 0.002, graph)
            d.box((0.243, 0.253, 1.241), (0.012, 0.03, 0.004), amber)
            # Recessed rear cooling slots and spare hazard decal on the
            # brush guards are readable from the driver's side.
            with d.at((0.244, 0.392, 1.225), rot_y(48.45)):
                d.mark((-0.001, 0, 0), Y, Z, 0.148, 0.043, lapis, 0.008)
                d.mark((-0.0017, 0, 0), Y, Z, 0.133, 0.036, anodized, 0.006)
                for k in range(5):
                    y = -0.043 + 0.0215 * k
                    d.plate(
                        (-0.0021, y, 0),
                        Y,
                        Z,
                        [(-0.007, -0.009), (0.0, 0.009), (0.009, 0.009), (0.001, -0.009)],
                        black if k in (1, 2, 3) else rescue,
                    )
                for y in (-0.078, 0.078):
                    d.pin((-0.0006, y, 0.001), NX, 0.0043, steel)
                d.mark((-0.0024, 0.0, 0.014), Y, Z, 0.096, 0.0027, sky)
            d.mark((0.152, 0.304, 1.193), Y, Z, 0.048, 0.056, blackout, 0.009)
            for j in range(3):
                d.box(
                    (0.149, 0.305, 1.174 + 0.018 * j),
                    (0.011, 0.037, 0.012),
                    (hot if s > 0 else ice) if j == 2 else (sapphire if j == 1 else powder),
                    0.0025,
                    graph,
                )
            d.mark((0.189, 0.303, 1.231), Y, X, 0.04, 0.039, graph, 0.007)
            d.rod((0.187, 0.303, 1.231), (0.187, 0.303, 1.243), 0.0121, rescue if s > 0 else blue, 9, 0.002)
            d.mark((0.187, 0.303, 1.244), Y, X, 0.009, 0.004, letter)
            d.pin((0.354, 0.083, 1.163), Z, 0.0068)
            d.pin((0.373, 0.083, 1.161), Z, 0.0068)
            d.hose(
                [
                    (0.215, 0.284, 1.204),
                    (0.247, 0.308, 1.171),
                    (0.281, 0.273, 1.135),
                    (0.344, 0.186, 1.156),
                    (0.381, 0.132, 1.181),
                    (0.437, 0.105, 1.161),
                    (0.452, 0.124, 1.061),
                ],
                0.0072,
                braid,
                7,
            )
            d.hose(
                [
                    (0.263, 0.236, 1.208),
                    (0.319, 0.246, 1.24),
                    (0.398, 0.226, 1.256),
                    (0.457, 0.171, 1.229),
                    (0.475, 0.104, 1.174),
                    (0.47, 0.088, 1.111),
                ],
                0.0052,
                cord if s < 0 else powder,
                7,
            )
            d.hose(
                [
                    (0.211, 0.312, 1.22),
                    (0.276, 0.286, 1.23),
                    (0.39, 0.207, 1.242),
                    (0.452, 0.149, 1.196),
                    (0.457, 0.081, 1.11),
                ],
                0.004,
                blackout,
                6,
            )
    if d.hero:
        d.mark((0.32, 0, 1.135), Y, Z, 0.114, 0.037, graph, 0.011)
        d.label((0.319, 0, 1.135), Y, Z, "DART", 0.022, letter, width=0.797, slant=0.157)
        d.logo((0.317, -0.046, 1.135), Y, Z, 0.009, gold)
        d.rod((0.381, 0.0, 1.162), (0.381, 0.0, 1.172), 0.0143, steel, 8)
        d.mark((0.381, 0.0, 1.173), Y, X, 0.017, 0.007, blackout)


def headlamp(d):
    # The light and visor are mounted on the steering crown as a unit.
    with d.at(LAMP, rot_y(7.0)):
        shell = [
            (-0.164, 0.111),
            (-0.113, -0.066),
            (-0.062, -0.138),
            (0.062, -0.138),
            (0.113, -0.066),
            (0.164, 0.111),
            (0.136, 0.141),
            (-0.136, 0.141),
        ]
        if d.lod == 3:
            d.box((-0.06, 0, 0.002), (0.116, 0.303, 0.234), lapis)
            d.mark((0, 0, 0.007), NY, Z, 0.25, 0.083, beam)
            return
        d.prism((-0.075, 0, 0), Y, Z, shell, 0.139, sapphire, 0.011 if d.near else 0.0, lapis, back=carbon, cap=blue)
        lightwell = [
            (-0.147, 0.071),
            (-0.114, -0.013),
            (-0.053, -0.08),
            (0.053, -0.08),
            (0.114, -0.013),
            (0.147, 0.071),
            (0.118, 0.089),
            (-0.118, 0.089),
        ]
        d.prism((-0.001, 0, 0), Y, Z, lightwell, 0.019, slate, 0.003 if d.hero else 0.0, bright, cap=blackout)
        d.mark((0.0089, 0, 0.014), NY, Z, 0.204, 0.059, glass, 0.021)
        d.mark((0.0097, 0, 0.019), NY, Z, 0.193, 0.038, glint, 0.012)
        for s in (-1, 1):
            with d.at(ORIGIN, mirror(s)):
                # C-shaped daytime-running lights and four individual projectors.
                cshape = [
                    (0.019, -0.041),
                    (0.062, -0.037),
                    (0.113, 0.029),
                    (0.11, 0.054),
                    (0.034, 0.051),
                    (0.049, 0.064),
                    (0.129, 0.067),
                    (0.131, 0.032),
                    (0.068, -0.052),
                    (0.024, -0.056),
                ]
                d.plate((0.0097, 0, 0), NY, Z, [(-y, z) for y, z in cshape], ice, True)
                if d.lod >= 2:
                    continue
                for j in range(2):
                    y = 0.024 + j * 0.045
                    d.rod((0.011, y, 0.019), (0.017, y, 0.019), 0.0231, alloy, d.n)
                    d.rod((0.016, y, 0.019), (0.022, y, 0.019), 0.0188, glass, d.n)
                    d.rod((0.021, y, 0.019), (0.027, y, 0.019), 0.0141, beam, d.n)
                    if d.hero:
                        d.mark((0.0273, y, 0.019), NY, Z, 0.019, 0.0046, ice)
                        d.mark((0.0276, y, 0.021), NY, Z, 0.012, 0.003, led)
                d.plate(
                    (-0.0043, 0, 0),
                    NY,
                    Z,
                    [(-0.095, -0.046), (-0.057, -0.088), (-0.069, -0.111), (-0.103, -0.057)],
                    pearl,
                )
                d.bar((-0.101, 0.113, 0.039), (-0.091, 0.167, 0.037), 0.026, 0.028, carbon)
                d.box((-0.084, 0.183, 0.034), (0.068, 0.056, 0.031), graph, 0.006 if d.hero else 0.0, titanium)
                d.mark((-0.049, 0.184, 0.036), NY, Z, 0.046, 0.017, hot, 0.006)
                if not d.hero:
                    continue
                d.pin((-0.003, 0.115, 0.114), X, 0.009, titanium)
                d.pin((-0.003, 0.049, -0.116), X, 0.008, steel)
                for i in range(5):
                    d.mark((0.0097, 0.031 + i * 0.013, 0.077), NY, Z, 0.008, 0.004, blue)
                for i in range(3):
                    d.plate(
                        (-0.004, 0, 0),
                        NY,
                        Z,
                        [
                            (-0.146 + 0.002 * i, 0.105 + 0.009 * i),
                            (-0.131, 0.105 + 0.009 * i),
                            (-0.124, 0.111 + 0.009 * i),
                            (-0.139 + 0.002 * i, 0.111 + 0.009 * i),
                        ],
                        letter,
                    )
        if d.near:
            d.label((-0.004, 0, 0.114), NY, Z, "DART", 0.022, letter, width=0.762, slant=0.171)
            d.logo((-0.003, 0, -0.106), NY, Z, 0.031, pearl)
            d.box((-0.054, 0, 0.133), (0.146, 0.239, 0.028), sapphire, 0.006 if d.hero else 0.0, sky)
        if d.hero:
            d.bar((0.009, -0.092, 0.1), (0.009, 0.092, 0.1), 0.012, 0.003, iron)
            for i in range(5):
                d.mark((0.0096, -0.032 + 0.016 * i, -0.063), NY, Z, 0.009, 0.012, hot if i == 2 else steel)
            d.label((-0.003, 0.085, 0.118), NY, Z, "26", 0.019, sky)
            for sign in (-1, 1):
                with d.at(ORIGIN, mirror(sign)):
                    d.mark((-0.086, 0.215, 0.034), X, Z, 0.037, 0.019, hot)
                    d.box((-0.111, 0.126, 0.012), (0.079, 0.029, 0.109), graph, 0.008, carbon)
                    d.pin((-0.121, 0.14, 0.037), Y, 0.007)
                    d.pin((-0.122, 0.14, -0.013), Y, 0.007)


def bloom():
    d = Bike(0)
    with d.at(LAMP, rot_y(7.0)):
        warm = (1.0, 0.317, 0.026)
        plane(d, (0.034, 0, 0.019), (0, -0.216, 0), (0, 0, 0.094), (0.36, 0.79, 1.0), 0.22)
        plane(d, (0.033, 0, 0.019), (0, -0.377, 0), (0, 0, 0.016), (0.447, 0.896, 1.0), 0.234)
        for s in (-1, 1):
            for i in range(2):
                plane(
                    d, (0.034, (0.024 + 0.045 * i) * s, 0.019), (0, -0.049, 0), (0, 0, 0.052), (0.514, 0.819, 1.0), 0.6
                )
            plane(d, (-0.047, 0.182 * s, 0.034), (0, -0.051, 0), (0, 0, 0.039), warm, 0.269)
    return d


def fork(lod):
    d = Bike(lod)
    for f in (steering, instruments, handlebar, headlamp):
        f(d)
    return d


def shell(d, rows, m, top, side, bottom, k=0.012):
    """Folded, tapered sheet between X, half-width, sole and crown stations."""
    rings = []
    for x, w, lo, hi in rows:
        corners = corner_rect(w, (hi - lo) * 0.5, k)
        rings.append([(x, y, z + (hi + lo) * 0.5) for y, z in corners])
    colors = [bottom, bottom, side, m, top, m, side, bottom]
    d.loft(rings, m, lambda i, j: colors[j], caps=(side, side))


def chassis(d):
    # The central battery cassette and two frame rails leave the rear damper
    # exposed. The slack loop and cooling sockets sit clear of the steering.
    if d.lod == 3:
        d.bar((-0.238, 0, 0.43), (0.201, 0, 0.84), 0.296, 0.44, anodized)
        d.bar((-0.073, 0, 0.393), (0.294, 0, 0.46), 0.254, 0.223, graph)
        d.bar((-0.306, 0, 0.78), (0.331, 0, 0.955), 0.303, 0.249, sapphire)
        d.bar((-0.89, 0, 0.924), (-0.121, 0, 0.828), 0.259, 0.144, carbon)
        d.box((-0.784, 0, 1.083), (0.214, 0.375, 0.182), sack)
        d.bar((-0.965, 0, 0.946), (-0.444, 0, 0.862), 0.242, 0.077, lapis)
        d.bar((-0.563, 0, 0.861), (-0.098, 0, 0.449), 0.167, 0.039, titanium)
        d.box((-0.121, 0, 0.362), (0.077, 0.523, 0.036), iron)
        return
    battery = [
        (-0.132, 0.474),
        (-0.098, 0.361),
        (-0.012, 0.309),
        (0.19, 0.317),
        (0.277, 0.421),
        (0.291, 0.65),
        (0.255, 0.769),
        (0.191, 0.822),
        (-0.064, 0.792),
        (-0.126, 0.641),
    ]
    d.flank(battery, 0, 0.228, graph, anodized, 0.012)
    shell(
        d,
        [
            (-0.214, 0.111, 0.31, 0.423),
            (-0.102, 0.145, 0.258, 0.36),
            (0.193, 0.133, 0.263, 0.335),
            (0.304, 0.112, 0.363, 0.451),
            (0.314, 0.083, 0.472, 0.512),
        ],
        titanium,
        iron,
        anodized,
        carbon,
    )
    d.tube((-0.097, -0.17, 0.437), (-0.097, 0.17, 0.437), 0.0431, iron, True)
    d.tube((-0.211, -0.113, 0.816), (-0.211, 0.113, 0.816), 0.0344, alloy, True)
    d.tube(move(HEAD, UP, -0.122), move(HEAD, UP, -0.012), 0.0512, anodized, True)
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            d.bar(
                (-0.091, 0.134, 0.429), (0.421, 0.063, 0.973), 0.054, 0.077, lapis, 0.009 if d.hero else 0.0, edge=blue
            )
            d.bar(
                (-0.205, 0.114, 0.831),
                (0.414, 0.067, 1.039),
                0.061,
                0.066,
                sapphire,
                0.006 if d.hero else 0.0,
                edge=sky,
            )
            d.bar(
                (-0.548, 0.101, 0.883),
                (-0.086, 0.145, 0.418),
                0.037,
                0.044,
                titanium,
                0.004 if d.hero else 0.0,
                edge=graph,
            )
            d.bar(
                (-0.798, 0.108, 0.942),
                (-0.098, 0.131, 0.785),
                0.043,
                0.051,
                graph,
                0.003 if d.hero else 0.0,
                edge=titanium,
            )
            d.bar((-0.248, 0.111, 0.812), (-0.321, 0.112, 0.662), 0.034, 0.04, anodized)
            d.bar((-0.257, 0.1, 0.79), (-0.075, 0.114, 0.512), 0.032, 0.036, blue)
            d.box((-0.121, 0.216, 0.365), (0.071, 0.113, 0.034), titanium, 0.004 if d.hero else 0.0, alloy)
            d.box((-0.133, 0.148, 0.366), (0.089, 0.078, 0.051), graph, 0.004 if d.hero else 0.0, bright)
            if not d.near:
                continue
            d.tube((-0.034, 0.137, 0.247), (-0.012, 0.12, 0.318), 0.0377, powder, True, 8)
            d.tube((-0.038, 0.14, 0.237), (-0.03, 0.136, 0.263), 0.0344, graph, True, 8)
            d.flank(
                [(-0.226, 0.391), (-0.089, 0.38), (-0.038, 0.43), (-0.106, 0.544), (-0.211, 0.442)],
                0.141,
                0.036,
                powder,
                iron,
            )
            d.rod((-0.097, 0.171, 0.437), (-0.097, 0.189, 0.437), 0.0444, titanium, d.n)
            d.rod((-0.097, 0.186, 0.437), (-0.097, 0.194, 0.437), 0.0285, graph, d.n)
            # Radiator cheek, inspection cover and replaceable protection plate.
            case = [
                (-0.131, 0.587),
                (-0.048, 0.692),
                (0.149, 0.765),
                (0.278, 0.674),
                (0.279, 0.455),
                (0.19, 0.339),
                (0.042, 0.342),
                (-0.025, 0.388),
                (-0.014, 0.497),
            ]
            d.flank(case, 0.123, 0.031, carbon, iron, 0.006, True)
            d.rod((0.089, 0.122, 0.501), (0.089, 0.148, 0.501), 0.106, powder, 16 if d.hero else 8)
            d.rod((0.089, 0.148, 0.501), (0.089, 0.151, 0.501), 0.091, anodized, 16 if d.hero else 8)
            if d.hero:
                d.pin((-0.097, 0.194, 0.437), Y, 0.018, steel)
                for x in (-0.148, -0.094):
                    for y in (0.171, 0.199, 0.229, 0.261):
                        d.box((x, y, 0.384), (0.011, 0.013, 0.0077), nickel)
                d.mark((-0.121, 0.216, 0.3825), Y, X, 0.094, 0.035, vinyl)
                d.rod((-0.111, 0.157, 0.376), (-0.111, 0.176, 0.376), 0.0191, alloy, 8)
                d.pin((-0.112, 0.174, 0.379), Y, 0.009)
                d.arc((0.089, 0.1514, 0.501), 0.078, 0.084, titanium, n=28)
                d.arc((0.089, 0.152, 0.501), 0.078, 0.084, rescue, 0.511, 1.647, 8)
                d.arc((0.089, 0.152, 0.501), 0.078, 0.084, ice, 2.411, 0.671, 4)
                d.rod((0.089, 0.15, 0.501), (0.089, 0.154, 0.501), 0.0581, slate, 16)
                d.logo((0.089, 0.1546, 0.501), X, Z, 0.048, bright)
                for j in range(8):
                    p = add((0.089, 0.149, 0.501), scale(rot_y(j * 45.0 + 21.0)[0], 0.097))
                    d.pin(p, Y, 0.006, steel)
                d.plate((0.0, 0.141, 0), X, Z, [(0.191, 0.401), (0.259, 0.482), (0.259, 0.642), (0.191, 0.586)], shadow)
                for j in range(7):
                    z = 0.484 + j * 0.0188
                    d.plate(
                        (0.228, 0.142, z),
                        X,
                        Z,
                        [(-0.021, -0.021), (0.022, 0.016), (0.022, 0.024), (-0.021, -0.013)],
                        titanium,
                    )
                d.plate(
                    (0.0, 0.141, 0), X, Z, [(-0.096, 0.603), (-0.021, 0.651), (0.073, 0.659), (-0.029, 0.587)], slate
                )
                d.pin((-0.035, 0.141, 0.628), Y, 0.009, steel)
                for x, z in ((0.172, 0.363), (0.247, 0.458), (0.246, 0.658), (0.071, 0.721), (-0.091, 0.585)):
                    d.pin((x, 0.139, z), Y, 0.006)
                for j in range(4):
                    x = -0.057 + j * 0.066
                    d.mark((x, 0.142, 0.289), X, Z, 0.041, 0.013, slate)
                d.bar((0.246, 0.128, 0.471), (0.28, 0.11, 0.709), 0.019, 0.044, iron)
                d.hose(
                    [
                        (0.151, 0.111, 0.363),
                        (0.207, 0.135, 0.361),
                        (0.253, 0.137, 0.402),
                        (0.298, 0.102, 0.492),
                        (0.306, 0.101, 0.619),
                        (0.284, 0.122, 0.686),
                        (0.234, 0.119, 0.738),
                    ],
                    0.0128,
                    vinyl,
                    8,
                )
                d.hose(
                    [
                        (0.21, 0.125, 0.381),
                        (0.263, 0.126, 0.398),
                        (0.288, 0.106, 0.457),
                        (0.292, 0.109, 0.603),
                        (0.28, 0.121, 0.677),
                        (0.254, 0.111, 0.744),
                    ],
                    0.0064,
                    rescue,
                    7,
                )
                d.hose(
                    [
                        (-0.192, 0.101, 0.739),
                        (-0.173, 0.135, 0.709),
                        (-0.126, 0.101, 0.666),
                        (-0.105, 0.122, 0.561),
                        (-0.046, 0.129, 0.538),
                    ],
                    0.011,
                    braid,
                    7,
                )
                d.box((-0.211, 0.107, 0.812), (0.079, 0.067, 0.117), graph, 0.008, alloy)
                d.pin((-0.211, 0.142, 0.816), Y, 0.016, titanium)
    if d.near:
        # Finned cooling plenum and screens face the front wheel.
        d.box((0.292, 0, 0.558), (0.038, 0.19, 0.207), graph, 0.008 if d.hero else 0.0, steel)
        d.mark((0.312, 0, 0.553), NY, Z, 0.169, 0.181, shadow, 0.017)
        if d.hero:
            for i in range(8):
                z = 0.478 + i * 0.022
                d.box((0.315, 0.0, z), (0.011, 0.16, 0.009), alloy)
            for s in (-1, 1):
                d.box((0.319, 0.046 * s, 0.548), (0.011, 0.007, 0.176), anodized)
                d.pin((0.313, 0.084 * s, 0.648), X, 0.008, steel)
                d.pin((0.313, 0.084 * s, 0.472), X, 0.008, steel)
            d.plate(
                (0.0, -0.001, 0.255), Y, X, [(-0.142, -0.091), (0.141, -0.091), (0.127, 0.141), (-0.127, 0.141)], iron
            )
            d.box((-0.011, 0, 0.263), (0.227, 0.266, 0.013), iron, 0.003, graph)
            for j in range(5):
                d.mark((-0.063 + j * 0.041, 0, 0.254), X, Y, 0.021, 0.141, slate)


def shoulders(d):
    if d.lod == 3:
        return
    top = [
        (-0.173, 0.107, 0.777, 0.91),
        (-0.068, 0.116, 0.791, 0.965),
        (0.034, 0.12, 0.805, 1.021),
        (0.131, 0.125, 0.832, 1.071),
        (0.225, 0.116, 0.857, 1.08),
        (0.304, 0.087, 0.891, 1.061),
        (0.381, 0.043, 0.953, 1.023),
    ]
    shell(d, top, blue, sapphire, lapis, anodized, 0.021)
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            side = [
                (-0.194, 0.772),
                (-0.112, 0.839),
                (0.057, 1.008),
                (0.171, 1.066),
                (0.271, 1.055),
                (0.329, 1.019),
                (0.348, 0.946),
                (0.292, 0.805),
                (0.222, 0.776),
                (0.106, 0.821),
                (-0.079, 0.759),
            ]
            d.flank(side, 0.137, 0.041, sapphire, blue, 0.006, True)
            d.flank(
                [
                    (-0.074, 0.744),
                    (0.067, 0.81),
                    (0.269, 0.747),
                    (0.297, 0.686),
                    (0.226, 0.593),
                    (0.097, 0.651),
                    (-0.023, 0.696),
                ],
                0.135,
                0.045,
                anodized,
                iron,
                0.005,
            )
            if not d.near:
                continue
            d.plate(
                (0, 0.158, 0),
                X,
                Z,
                [
                    (-0.176, 0.778),
                    (-0.101, 0.831),
                    (0.081, 0.971),
                    (0.313, 0.997),
                    (0.319, 0.974),
                    (0.139, 0.87),
                    (-0.041, 0.773),
                ],
                lapis,
                True,
            )
            d.plate(
                (0, 0.1584, 0),
                X,
                Z,
                [(-0.159, 0.788), (0.081, 0.983), (0.191, 1.051), (0.286, 1.029), (0.177, 0.987), (-0.016, 0.826)],
                pearl,
                True,
            )
            d.plate(
                (0, 0.1588, 0),
                X,
                Z,
                [(-0.094, 0.785), (0.038, 0.861), (0.281, 1.022), (0.31, 1.01), (0.208, 0.938), (-0.004, 0.798)],
                sky,
                True,
            )
            d.plate(
                (0, 0.1592, 0),
                X,
                Z,
                [(0.058, 0.83), (0.159, 0.952), (0.314, 0.998), (0.324, 0.948), (0.277, 0.836), (0.224, 0.801)],
                sapphire,
            )
            d.plate(
                (0, 0.1596, 0),
                X,
                Z,
                [(0.124, 0.835), (0.178, 0.94), (0.303, 0.967), (0.261, 0.839), (0.218, 0.827)],
                slate,
            )
            d.letter((0.221, 0.16, 0.896), "26", 0.084, letter, 0.718, 0.182)
            d.plate((0, 0.1604, 0), X, Z, [(0.157, 0.844), (0.263, 0.849), (0.256, 0.831), (0.183, 0.825)], rescue)
            d.plate(
                (0, 0.16, 0),
                X,
                Z,
                [(-0.164, 0.778), (-0.027, 0.834), (0.039, 0.869), (-0.01, 0.818), (-0.09, 0.779)],
                rescue,
                True,
            )
            d.plate(
                (0, 0.158, 0),
                X,
                Z,
                [(-0.024, 0.735), (0.075, 0.789), (0.249, 0.72), (0.229, 0.655), (0.073, 0.676)],
                carbon,
            )
            d.plate((0, 0.1584, 0), X, Z, [(0.096, 0.694), (0.169, 0.732), (0.253, 0.714), (0.225, 0.636)], blackout)
            d.letter((0.048, 0.159, 0.732), "DART", 0.041, letter, 0.726, 0.151)
            if not d.hero:
                continue
            for j in range(4):
                t = 0.149 + j * 0.021
                z = 0.704 - j * 0.009
                d.plate((t, 0.16, z), X, Z, [(-0.008, -0.017), (0.016, 0.017), (0.025, 0.013), (-0.002, -0.021)], alloy)
            d.flank(
                [(-0.028, 0.835), (0.033, 0.876), (0.115, 0.921), (0.071, 0.844), (0.012, 0.814)],
                0.162,
                0.011,
                anodized,
                iron,
            )
            d.plate((0, 0.168, 0), X, Z, [(0.001, 0.842), (0.088, 0.893), (0.064, 0.851), (0.025, 0.832)], blackout)
            for i in range(3):
                x = 0.022 + i * 0.018
                z = 0.845 + i * 0.009
                d.plate((x, 0.169, z), X, Z, [(-0.012, -0.005), (0.017, 0.015), (0.021, 0.013), (-0.007, -0.009)], ice)
            d.pin((-0.102, 0.158, 0.792), Y, 0.0078)
            d.pin((0.305, 0.158, 0.989), Y, 0.0078)
            d.pin((0.278, 0.16, 0.837), Y, 0.0078)
            d.pin((-0.023, 0.158, 0.711), Y, 0.006)
            d.pin((0.231, 0.158, 0.632), Y, 0.006)
            # Distressed leading edge with peel and tiny brush scrapes.
            d.bar((0.307, 0.147, 0.827), (0.35, 0.152, 0.952), 0.011, 0.013, titanium)
            for j in range(8):
                x = 0.298 + d.rng.uniform(-0.019, 0.009)
                z = 0.877 + d.rng.uniform(-0.051, 0.052)
                d.plate(
                    (x, 0.1601, z),
                    X,
                    Z,
                    [(-0.012, 0.001), (0.008, -0.002), (0.013, -0.002), (0.001, 0.0012)],
                    steel if j % 3 else blue,
                )
            d.plate(
                (0, 0.1589, 0), X, Z, [(0.092, 1.0), (0.171, 1.05), (0.143, 1.026), (0.058, 0.973)], nickel.shade(1.141)
            )
            for i in range(4):
                d.mark((0.137 + i * 0.013, 0.1595, 1.021 + 0.006 * i), X, Z, 0.009, 0.005, lapis)
            d.bar((-0.153, 0.092, 0.872), (0.082, 0.116, 1.031), 0.041, 0.034, carbon, 0.004)
            d.bar((0.087, 0.115, 1.035), (0.287, 0.113, 1.061), 0.035, 0.029, pearl, 0.004)
            d.hose(
                [(0.325, 0.103, 0.986), (0.292, 0.134, 0.96), (0.241, 0.12, 0.865), (0.209, 0.112, 0.816)],
                0.011,
                graph,
                6,
            )
    if not d.hero:
        return
    # Low-profile charging port and reset latch on the spine.
    with d.at((0.185, 0.0, 1.074), rot_y(-4.0)):
        d.rod((0, 0, -0.013), (0, 0, 0.006), 0.079, titanium, 16)
        d.rod((0, 0, 0.005), (0, 0, 0.013), 0.067, carbon, 16)
        d.rod((0, 0, 0.012), (0, 0, 0.017), 0.051, iron, 16)
        d.mark((0, 0, 0.018), Y, X, 0.068, 0.017, powder, 0.004)
        d.mark((0, 0, 0.019), Y, X, 0.043, 0.009, blackout)
        d.logo((0.024, 0, 0.019), Y, X, 0.017, letter)
        for j in range(8):
            d.pin(move((0, 0, 0.005), rot_z(j * 45)[0], 0.0719), Z, 0.0046, bright)
    with d.at((0.057, 0.0, 1.036), rot_y(-27.0)):
        d.mark((0, 0, 0.0), Y, X, 0.124, 0.046, slate, 0.007)
        d.race((0, -0.017, 0.002), Y, X, 0.016, letter)
        d.label((0, 0.017, 0.002), Y, X, "EV", 0.016, letter, width=0.796)


def saddle(d):
    if d.lod == 3:
        return
    # Tail rises over the wheel and supports a single saddle. The lower edge
    # clears the full arc of the rear axle with the suspension bottomed.
    base = [
        (-0.963, 0.069, 0.881, 0.957),
        (-0.898, 0.123, 0.864, 0.989),
        (-0.747, 0.135, 0.858, 1.017),
        (-0.581, 0.136, 0.851, 0.968),
        (-0.471, 0.123, 0.818, 0.939),
        (-0.348, 0.102, 0.794, 0.904),
        (-0.235, 0.108, 0.778, 0.886),
        (-0.124, 0.106, 0.806, 0.904),
        (-0.029, 0.101, 0.849, 0.941),
        (0.054, 0.119, 0.92, 0.986),
    ]
    shell(d, base, lapis, slate, sapphire, carbon, 0.013)
    # Padded top with a longitudinal seam and shaped hip depression.
    form = [
        (-0.653, 0.074, 0.938, 0.988),
        (-0.612, 0.121, 0.927, 1.007),
        (-0.547, 0.123, 0.893, 0.963),
        (-0.481, 0.119, 0.86, 0.932),
        (-0.405, 0.112, 0.841, 0.919),
        (-0.327, 0.105, 0.837, 0.917),
        (-0.254, 0.101, 0.836, 0.918),
        (-0.185, 0.099, 0.847, 0.925),
        (-0.095, 0.097, 0.87, 0.954),
        (-0.019, 0.091, 0.908, 0.993),
        (0.063, 0.078, 0.953, 1.034),
        (0.119, 0.067, 1.001, 1.055),
    ]
    rings = []
    for x, w, lo, hi in form:
        p = [
            (-0.85, lo),
            (-1.0, lo + 0.017),
            (-1.0, hi - 0.021),
            (-0.819, hi - 0.007),
            (-0.58, hi - 0.002),
            (0.58, hi - 0.002),
            (0.819, hi - 0.007),
            (1.0, hi - 0.021),
            (1.0, lo + 0.017),
            (0.85, lo),
        ]
        if not d.hero:
            p = p[:2] + p[3:4] + p[6:7] + p[8:]
        rings.append([(x, y * w, h + 0.002) for y, h in p])
    if d.hero:
        d.loft(
            rings,
            vinyl,
            lambda i, j: (
                grit
                if j in (0, 8)
                else vinyl
                if j in (1, 7, 9)
                else azure
                if j in (2, 6)
                else woven
                if j == 4
                else carbon
            ),
            caps=True,
            smooth=True,
        )
    else:
        d.loft(rings, vinyl, caps=True)
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            panel = [
                (-0.871, 0.929),
                (-0.822, 0.984),
                (-0.707, 0.998),
                (-0.603, 0.976),
                (-0.389, 0.851),
                (-0.46, 0.794),
                (-0.626, 0.857),
                (-0.778, 0.877),
            ]
            d.flank(panel, 0.126, 0.041, pearl, alabaster, 0.004, True)
            if not d.near:
                continue
            d.plate(
                (0.0, 0.1474, 0),
                X,
                Z,
                [(-0.839, 0.95), (-0.761, 0.979), (-0.631, 0.965), (-0.444, 0.85), (-0.532, 0.846), (-0.686, 0.897)],
                blue,
            )
            d.plate((0.0, 0.1482, 0), X, Z, [(-0.717, 0.96), (-0.594, 0.927), (-0.488, 0.858), (-0.614, 0.877)], lapis)
            d.plate((0.0, 0.1486, 0), X, Z, [(-0.545, 0.828), (-0.497, 0.854), (-0.41, 0.844), (-0.461, 0.807)], rescue)
            d.logo((-0.761, 0.149, 0.938), X, Z, 0.045, letter)
            d.letter((-0.605, 0.149, 0.907), "26", 0.047, letter, 0.756)
            if not d.hero:
                continue
            # Rubber piping and lighter stitching follow the backrest contours.
            piping = [(x, w * 0.864, hi - 0.006) for x, w, lo, hi in form]
            d.hose(piping, 0.0024, blue, 5)
            for a, b in itertools.pairwise(piping):
                for i in range(3):
                    p = mix(a, b, 0.137 + i * 0.311)
                    q = mix(a, b, 0.218 + i * 0.311)
                    d.tube(add(p, (0, 0.0014, 0.0016)), add(q, (0, 0.0014, 0.0016)), 0.00093, letter, False, 4)
            for x, z in ((-0.809, 0.91), (-0.63, 0.885), (-0.491, 0.837)):
                d.pin((x, 0.148, z), Y, 0.006)
            d.plate((0.0, 0.1479, 0), X, Z, [(-0.80, 0.978), (-0.725, 0.984), (-0.662, 0.969), (-0.773, 0.962)], rescue)
            d.bar((-0.554, 0.13, 0.853), (-0.419, 0.121, 0.808), 0.019, 0.017, graph, 0.002)
    if d.hero:
        for i in range(5, 9):
            x, w, a, h = form[i]
            d.bar((x, -w * 0.501, h + 0.002), (x, w * 0.501, h + 0.002), 0.0057, 0.0048, vinyl)
        d.mark((-0.326, 0.0, 0.9174), Y, X, 0.067, 0.017, anodized, 0.004)


def luggage(d):
    """Saltproof rolled carry bag, diamond webbing and quick-release clips."""
    if d.lod == 3:
        return
    d.box((-0.785, 0, 0.996), (0.297, 0.357, 0.037), carbon, 0.007 if d.hero else 0.0, titanium)
    with d.at((-0.784, 0, 1.096), rot_y(6.0)):
        if not d.hero:
            d.rod((0, -0.183, 0), (0, 0.183, 0), 0.097, sack, d.n)
            for s in (-1, 1):
                d.rod((0, 0.091 * s, 0), (0, 0.117 * s, 0), 0.102, rescue, d.n, caps=False)
            return
        rings = []
        qty = 22
        for j in range(qty + 1):
            t = j / qty
            y = (t - 0.5) * 0.381
            lip = 1.0 - 0.374 * max(0.0, 1.0 - min(t, 1.0 - t) * 12.3) ** 2
            strap0 = 1.0 - 0.091 * max(0.0, 1.0 - abs(abs(y) - 0.107) * 32.1)
            ring = []
            for i in range(17):
                theta = tau * i / 17
                r = (
                    0.0997
                    * strap0
                    * lip
                    * (1.0 + 0.037 * cos(theta * 3.1 + y * 24.13) + 0.028 * sin(theta * 5.0 + y * 49.7))
                )
                x = r * 1.126 * cos(theta)
                z = max(-0.085, r * sin(theta))
                ring.append((x, y + 0.003 * sin(theta * 3.71 + 7.13 * t), z))
            rings.append(ring)
        d.loft(
            rings,
            sack,
            lambda i, j: (
                strap
                if i in (0, 1, 20, 21)
                else woven
                if j in (0, 7)
                else sack.shade(1.0 + 0.063 * sin(i * 0.713 + j * 0.541))
            ),
            caps=(vinyl, vinyl),
            smooth=True,
        )
        for s in (-1, 1):
            with d.at(ORIGIN, mirror(s)):
                # Rolled and tucked seam. Strap follows an elliptical path.
                with d.at((0.0, 0.187, 0.0)):
                    for j in range(3):
                        d.rod(
                            (0, 0.0036 * j, 0),
                            (0, 0.0036 * (j + 1), 0),
                            0.057 - 0.013 * j,
                            woven if j % 2 == 0 else rubber,
                            13,
                        )
                d.box((0.0, 0.186, 0.0), (0.098, 0.034, 0.021), blackout, 0.004, graph)
                d.box((0.0, 0.207, 0.0), (0.052, 0.018, 0.024), sapphire, 0.004, sky)
                d.mark((0.0, 0.2164, 0.0), X, Z, 0.028, 0.012, black)
                d.rod((0, 0.089, 0), (0, 0.119, 0), 0.1049, rescue, 18, caps=False)
                d.rod((0, 0.091, 0), (0, 0.095, 0), 0.1053, amber, 18, caps=False)
                d.rod((0, 0.114, 0), (0, 0.118, 0), 0.1053, amber, 18, caps=False)
                d.box((-0.104, 0.103, 0.015), (0.019, 0.051, 0.056), iron, 0.003, steel)
                d.mark((-0.114, 0.103, 0.019), Y, Z, 0.037, 0.036, blackout, 0.006)
                d.mark((-0.115, 0.103, 0.019), Y, Z, 0.031, 0.023, rescue)
                d.bar((-0.114, 0.103, 0.012), (-0.091, 0.102, -0.087), 0.027, 0.007, strap)
                d.box((0.103, 0.104, 0.019), (0.017, 0.041, 0.039), powder, 0.003, graph)
                d.tube((0, 0.084, 0.093), (0.011, 0.067, 0.121), 0.008, vinyl, False, 6)
                d.hose(
                    [
                        (0.061, 0.185, 0.021),
                        (0.081, 0.194, 0.033),
                        (0.059, 0.207, 0.066),
                        (0.031, 0.188, 0.087),
                        (-0.012, 0.179, 0.093),
                    ],
                    0.0057,
                    braid,
                    6,
                )
        d.bar((0.009, -0.071, 0.117), (0.009, 0.071, 0.117), 0.015, 0.018, vinyl, 0.003)
        d.box((-0.114, 0, 0.0), (0.012, 0.134, 0.076), graph, 0.004, iron)
        d.mark((-0.121, 0, 0.0), Y, Z, 0.116, 0.067, sapphire, 0.011)
        d.label((-0.1217, 0, 0.007), Y, Z, "TIDE", 0.029, letter, width=0.694, slant=0.181)
        for i in range(7):
            d.mark((-0.122, -0.04 + 0.013 * i, -0.017), Y, Z, 0.009, 0.006, letter if i < 5 else rescue)


def stern(d):
    if not d.hero:
        d.bar((-0.95, 0, 0.911), (-1.043, 0, 0.77), 0.084, 0.033, carbon)
        d.box((-1.044, 0, 0.796), (0.026, 0.177, 0.084), powder)
        d.mark((-1.058, 0, 0.798), Y, Z, 0.154, 0.064, alabaster)
    if d.lod >= 2:
        return
    # Twin cooling exits, brake lights, splash shield and plate.
    d.box((-0.946, 0, 0.911), (0.086, 0.192, 0.086), anodized, 0.011 if d.hero else 0.0, titanium)
    d.mark((-0.99, 0, 0.919), Y, Z, 0.177, 0.045, blackout, 0.009)
    d.mark((-0.991, 0, 0.924), Y, Z, 0.163, 0.022, tail, 0.006)
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            d.box((-0.861, 0.128, 0.899), (0.071, 0.077, 0.068), graph, 0.007 if d.hero else 0.0, iron)
            d.mark((-0.898, 0.128, 0.899), Y, Z, 0.067, 0.053, shadow, 0.009)
            d.mark((-0.899, 0.128, 0.9), Y, Z, 0.051, 0.027, ice, 0.006)
            d.box((-0.944, 0.108, 0.908), (0.036, 0.079, 0.031), anodized, 0.005 if d.hero else 0.0, slate)
            d.mark((-0.964, 0.124, 0.909), Y, Z, 0.042, 0.016, hot)
            if not d.hero:
                continue
            d.bar((-0.89, 0.166, 0.94), (-0.725, 0.162, 0.973), 0.017, 0.02, titanium, 0.003)
            d.bar((-0.89, 0.165, 0.94), (-0.843, 0.132, 0.985), 0.016, 0.016, graph, 0.002)
            d.mark((-0.965, 0.127, 0.908), Y, Z, 0.029, 0.008, led)
            for i in range(3):
                d.mark((-0.9, 0.109 + i * 0.019, 0.901), Y, Z, 0.007, 0.033, powder)
            d.pin((-0.941, 0.148, 0.909), Y, 0.005)
            d.hose(
                [
                    (-0.731, 0.151, 0.981),
                    (-0.676, 0.167, 1.002),
                    (-0.648, 0.168, 1.054),
                    (-0.684, 0.156, 1.076),
                    (-0.697, 0.147, 1.037),
                ],
                0.006,
                cord,
                6,
            )
    if d.hero:
        d.bar((-0.969, 0, 0.907), (-1.043, 0, 0.759), 0.089, 0.024, carbon, 0.004)
        with d.at((-1.044, 0, 0.795), rot_y(21.0)):
            d.box((0, 0, 0), (0.018, 0.183, 0.108), graph, 0.004, iron)
            d.mark((-0.01, 0, 0), Y, Z, 0.172, 0.095, alabaster, 0.011)
            d.label((-0.011, -0.038, 0.014), Y, Z, "E-", 0.043, black, width=0.719)
            d.race((-0.011, 0.031, 0.014), Y, Z, 0.043, black)
            d.mark((-0.011, 0, -0.027), Y, Z, 0.124, 0.012, rescue)
            for s in (-1, 1):
                d.pin((-0.012, 0.073 * s, -0.013), NX, 0.006)


def stand(lod):
    # The telescoping center stand drops from the underside of the skid plate
    # when parked. Its collars remain on the bike as the legs retract.
    d = Bike(lod)
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            bottom = (-0.107, 0.194, 0.019)
            top = (-0.017, 0.125, 0.301)
            d.tube(bottom, top, 0.019, iron, True, n=(10, 6, 5, 4)[lod])
            d.box((-0.111, 0.191, 0.012), (0.087, 0.073, 0.024), carbon, 0.004 if d.hero else 0.0, titanium)
            if d.near:
                d.tube(mix(top, bottom, 0.052), mix(top, bottom, 0.503), 0.0231, graph, True, 8)
                d.tube(mix(top, bottom, 0.413), mix(top, bottom, 0.452), 0.0237, amber, False, 7)
                if d.hero:
                    d.tube(mix(top, bottom, 0.493), mix(top, bottom, 0.546), 0.0237, titanium, False, 8)
                    d.tube(mix(top, bottom, 0.884), mix(top, bottom, 0.951), 0.027, blackout, True, 7)
                    d.pin((-0.111, 0.218, 0.019), Y, 0.009, steel)
    if d.lod < 3:
        d.bar((-0.077, -0.177, 0.114), (-0.077, 0.177, 0.114), 0.031, 0.02, titanium)
    return d


def body(lod):
    d = Bike(lod)
    for f in (chassis, shoulders, saddle, luggage, stern):
        before = len(d.f)
        f(d)
        if os.getenv("FLEET_COST"):
            print(f.__name__, len(d.f) - before)
    return d


def build(lod):
    return {
        "dart": body(lod),
        "dart_stand": stand(lod),
        "dart_fork": fork(lod),
        "dart_axle": lower(lod),
        "dart_arm": swingarm(lod),
        "dart_shock": shock(lod),
        "dart_front": wheel(lod, False),
        "dart_rear": wheel(lod, True),
    }


def export():
    preview = "preview" in sys.argv
    ao = int(sys.argv[1]) if len(sys.argv) > 1 else 56
    for lod in (0, 1, 2, 3):
        if "hero" in sys.argv and lod:
            continue
        for part, d in build(lod).items():
            if "body" in sys.argv and part != "dart":
                continue
            name = "fleet_" + part + (f"_lod{lod}" if lod else "")
            grade = dust if part in ("dart_front", "dart_rear") else None if part == "dart_shock" else wear
            d.save(name, ao=ao, ao_strength=0.72, grade=grade, preview=preview)
    if "body" not in sys.argv:
        segment().save("fleet_dart_segment", ao=0, preview=preview)
        bloom().save("fleet_vfx_dart", ao=0, preview=preview)


if __name__ == "__main__":
    export()
