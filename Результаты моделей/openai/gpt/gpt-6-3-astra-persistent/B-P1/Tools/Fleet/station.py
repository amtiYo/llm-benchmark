"""EYEWALL 07, a storm observatory on piles.

One local coordinate system drives every walkable part, loot spawn, gangway
and clearance test. The separate antenna rotates about its own local Z axis.
Run this module to rebuild all four LODs of the platform and the antenna.
"""

import itertools
import json
import os
import random
import sys
from math import ceil, cos, pi, radians, sin, tau

import numpy as np
from drydock import (
    ART,
    NX,
    NY,
    NZ,
    ORIGIN,
    TMP,
    P,
    X,
    Y,
    Z,
    add,
    alloy,
    amber,
    corner_rect,
    cross,
    go,
    graph,
    iron,
    light,
    mix,
    move,
    norm,
    rot_x,
    rot_z,
    scale,
    seal,
    steel,
    sub,
    unit,
)
from wreck import (
    Offshore,
    acid,
    aircon,
    bluegrey,
    bundled,
    chrome,
    coil,
    crate,
    deck,
    drum,
    grime,
    grip,
    ivory,
    lamps,
    nav,
    offblack,
    oxide,
    pipe_rail,
    pitted,
    plank,
    rust,
    safety,
    scum,
    stairway,
    striped,
    wire,
    yellow,
)

# Coordinates in local meters. X runs from the flight deck to the dish.
D = 7.65
U = 11.97
WET = -0.68
GANGWAY = 17.1
DISH = (23.5, 0, 21.6)
PAD = (-28.0, 0.0, U)

orange = P("e95a21", 0.51, 0.21, tex=4, freq=0.84)
flare = P("ed712c", 0.55, 0.29, tex=4, freq=0.77)
saffron = P("ff9231", 0.49, 0.12, tex=4, freq=0.89)
clay = P("983716", 0.71, 0.16, tex=4, freq=0.67)
chalk = P("dfdbc7", 0.58, 0.17, tex=4, freq=0.84)
putty = P("babaa8", 0.65, 0.21, tex=4, freq=1.09)
enamel = P("ebebdc", 0.44, 0.15)
cyan = P("388388", 0.57, 0.23, tex=4)
teal = P("246369", 0.51, 0.31, tex=4)
petrol = P("284248", 0.49, 0.46, tex=4)
petrol0 = P("203032", 0.59, 0.48, tex=4)
tank = P("878d82", 0.46, 0.57, tex=4)
marine_blue = P("284f63", 0.32, 0.37)
paver = P("626964", 0.74, 0.34, tex=4, freq=1.161)
pad = P("415451", 0.71, 0.19, tex=7, freq=0.89)
panel = P("35465a", 0.33, 0.51, tex=5)
blackout = P("191f21", 0.73, 0.18, tex=5)
display = light("113443", 0.31)
screen0 = light("0b202e", 0.13)
screen1 = light("143f55", 0.47)
trace = light("26778b", 0.73)
aqua = light("42efe7", 2.19)
digits = light("a7fbff", 2.41)
notice = light("fe9439", 2.57)
hot = light("fb581c", 3.17)
beacon = light("60fff0", 5.5)


def mirror(sign):
    return X, scale(Y, sign), Z


def around(degrees):
    t = radians(degrees)
    return (cos(t), sin(t), 0)


def weather(a, spinning=False):
    """Vertex-scale bleaching and tide, over the repeating in-game material."""
    x, y, z = a[:, :3].T
    pigment = a[:, 12:]
    painted = (a[:, 11] == 4) & (a[:, 10] == 0)
    if spinning:
        z = z + DISH[2]
    vertical = 1.0 - np.abs(a[:, 5])
    f = np.sin(1.11 * x + 2.67 * y + 0.49 * z) * 0.273 + np.sin(0.49 * x - 1.11 * z + 0.205 * y) * 0.151
    f += 0.21 * np.cos(5.93 * x - 0.47 * y + 1.91 * z) + 0.209 * np.sin(7.84 * y - 0.61 * x + 0.91 * z)
    f += 0.124 * np.sin(17.91 * x + 4.846 * y + 11.7 * z) + 0.121 * np.sin(12.81 * x + 19.2 * y - 3.941 * z)
    tide = np.exp(-np.maximum(0.0, z - 0.12) * 1.163)
    wear = np.clip((0.359 * f + 0.068) * (0.51 + 0.57 * vertical) + tide * 0.471, 0.0, 0.774) * painted
    stain = np.array([0.754, 0.339, 0.157], dtype="f") * np.maximum(76.0, pigment.max(1))[:, None]
    pigment[:] += (stain - pigment) * wear[:, None]
    base = np.minimum(abs(z - D), abs(z - U))
    salt = np.exp(-base * 3.13) * vertical
    pigment[:] *= (1.0 + painted * (0.172 * f - 0.372 * tide - 0.107 * salt))[:, None]


class Station(Offshore):
    def __init__(self, lod):
        super().__init__(lod, 1713)
        self.sign = 1

    def floor(self, c, size, z, mat=paver, rim=orange, h=0.408, cut=0.0):
        """Cut corners approximated by horizontal collision strips."""
        x, y = c
        w, b = size
        with self.at((x, y, z)):
            if cut > 0.0:
                self.prism(
                    (0, 0, -h * 0.5),
                    X,
                    Y,
                    corner_rect(w * 0.5, b * 0.5, cut),
                    h,
                    rim,
                    0.033 if not self.lod else 0.0,
                    oxide,
                    back=bluegrey,
                    cap=mat,
                )
                self.collision((0, 0, -h * 0.5), (w - 2 * cut, b, h))
                n = ceil(cut / 0.467)
                for s in (-1, 1):
                    for j in range(n):
                        shrink = cut * (j + 0.5) / n
                        self.collision((s * (w * 0.5 - cut + shrink), 0, -h * 0.5), (cut / n, b - 2 * shrink, h))
            else:
                self.solid((0, 0, -h * 0.5), (w, b, h), mat)
                if self.lod < 2:
                    for side in (-1, 1):
                        self.mark((0, side * (b * 0.5 + 0.002), -h * 0.54), scale(X, side), Z, w, h * 0.81, rim)

    def column(self, x, y, z0, z1, r, m, n=None, physical=True):
        if physical:
            self.collision((x, y, (z0 + z1) * 0.5), (1.89 * r, 1.89 * r, z1 - z0))
        n = n or (14, 9, 6, 5)[self.lod]
        self.rod((x, y, z0), (x, y, z1), r, m, n)

    def guide(self, a, b, width, color, offset=0.003):
        """Painted stripe running between deck coordinates."""
        q = unit(sub(b, a))
        self.mark(move(mix(a, b, 0.5), Z, offset), cross(Z, q), q, width, norm(sub(a, b)), color)

    def disc(self, p, r0, r1, hue, n=36, start=0.0, span=tau):
        for i in range(n):
            t = start + span * i / n
            u = start + span * (i + 1) / n
            self.face([add(p, (r * cos(a), r * sin(a), 0)) for a, r in ((t, r0), (u, r0), (u, r1), (t, r1))], hue, Z)

    def rail(self, a, b, material=safety, h=0.997):
        if self.lod > 1:
            if self.lod == 2:
                self.conn(move(a, Z, h * 0.923), move(b, Z, h * 0.923), 0.091, material)
                if norm(sub(a, b)) > 5.0:
                    self.conn(move(a, Z, h * 0.464), move(b, Z, h * 0.464), 0.049, iron)
            return
        pipe_rail(self, a, b, material, h)
        if not self.lod:
            self.bar(move(a, Z, 0.073), move(b, Z, 0.073), 0.083, 0.143, bluegrey)

    def bollard(self, x, y, z, h=1.24):
        if self.lod > 1:
            return
        self.box((x, y, z + h * 0.5), (0.213, 0.219, h), yellow)
        self.box((x, y, z + h - 0.034), (0.239, 0.237, 0.139), beacon)
        if not self.lod:
            self.box((x, y, z + 0.124), (0.271, 0.279, 0.248), iron)
            self.box((x, y, z + h - 0.216), (0.221, 0.231, 0.161), offblack)

    def lattice(self, a, b, z, depth, spacing, m=orange):
        """A low-slung open Warren beam under a deck or catwalk."""
        p, q = (*a, z), (*b, z)
        if self.lod >= 2:
            self.bar(move(p, NZ, depth * 0.33), move(q, NZ, depth * 0.33), 0.246, depth * 0.54, m)
            return
        low = 0.237 if depth > 1 else 0.141
        self.bar(move(p, NZ, 0.092), move(q, NZ, 0.092), 0.293, 0.198, m)
        self.bar(move(p, NZ, depth), move(q, NZ, depth), low, low, clay)
        n = ceil(norm(sub(p, q)) / spacing)
        for j in range(n):
            u, v = mix(p, q, j / n), mix(p, q, (j + 1) / n)
            r = move(mix(u, v, 0.5), NZ, depth)
            for t in (u, v):
                self.bar(t, r, 0.136, 0.128, m)
            if self.lod == 0:
                self.bar(u, move(u, NZ, depth), 0.104, 0.093, iron)
                self.box(r, (0.269, 0.278, 0.219), oxide)


def piles(d):
    # Main piles leave a level boat passage along the station's X axis.
    # Anchoring them below the local sea bed accommodates varying shelf depths.
    n = (12, 8, 6, 5)[d.lod]
    for x, y, z, r in [
        (-33.0, 5.73, U, 1.093),
        (-23.0, 5.73, U, 1.093),
        (-14.0, 11.37, D, 1.193),
        (0.0, 11.37, D, 1.241),
        (14.0, 11.37, D, 1.193),
        (20.0, 4.71, D, 0.941),
        (27.0, 4.71, D, 0.941),
    ]:
        for s in (-1, 1):
            with d.at((x, y * s, 0)):
                d.collision((0, 0, (z - 19.0) * 0.5), (r * 1.939, r * 1.939, z + 19.0))
                if d.lod >= 2:
                    if d.lod == 2:
                        d.lathe(
                            ORIGIN,
                            Z,
                            [(-19, r), (0.63, r), (2.123, r * 1.03), (z - 0.271, r * 1.097)],
                            orange,
                            n,
                            [clay, orange, flare],
                            False,
                        )
                    else:
                        d.column(0, 0, -19, z - 0.277, r * 1.136, orange, n, False)
                    continue
                profile = [
                    (-19, r * 0.907),
                    (-1.07, r * 0.907),
                    (-0.32, r * 1.016),
                    (0.28, r * 1.031),
                    (0.649, r * 0.974),
                    (1.634, r * 0.934),
                    (2.179, r * 0.929),
                    (z - 3.673, r * 0.916),
                    (z - 1.466, r * 0.949),
                    (z - 0.897, r * 1.131),
                    (z - 0.267, r * 1.167),
                ]
                d.lathe(
                    ORIGIN,
                    Z,
                    profile,
                    orange,
                    n,
                    [grime, scum, scum, oxide, clay, yellow, orange, flare, orange, oxide],
                    False,
                )
                d.rod((0, 0, 1.412), (0, 0, 1.626), r * 1.007, offblack, n, caps=False)
                if d.lod:
                    continue
                for h in (0.663, 2.184, z - 3.717, z - 1.466):
                    d.rod((0, 0, h - 0.081), (0, 0, h + 0.079), r * 1.008, iron, n, caps=False)
                    d.rod((0, 0, h + 0.074), (0, 0, h + 0.111), r * 1.014, rust, n, caps=False)
                for j in range(n):
                    with d.at(ORIGIN, rot_z(j * 360 / n + 180 / n)):
                        if j % 2 == 0:
                            d.bar((r * 0.876, 0, z - 2.156), (r * 1.434, 0, z - 0.427), 0.182, 0.267, clay)
                        d.rod((r * 0.98, 0, 2.183), (r * 1.031, 0, 2.183), 0.045, chrome, 5, caps=(None, chrome))
                        d.mark((r * 0.913, 0, 1.892), NY, Z, 0.167, 0.463, offblack)
                        if j % 4 == 0:
                            d.rod((r * 0.997, 0, 0.117), (r * 0.994, 0, z - 0.42), 0.076, iron, 6)
    if d.lod >= 2:
        for s in (-1, 1):
            with d.at(ORIGIN, mirror(s)):
                for x0, x1, y, z in ((-33, -23, 5.73, U), (-14, 0, 11.37, D), (0, 14, 11.37, D), (20, 27, 4.71, D)):
                    d.conn((x0, y, 1.606), (x1, y, z - 0.812), 0.27, orange)
                    d.conn((x1, y, 1.606), (x0, y, z - 0.812), 0.27, orange)
                    d.conn((x0, y, 2.411), (x1, y, 2.411), 0.214, clay)
    if d.lod < 2:
        for s in (-1, 1):
            with d.at(ORIGIN, mirror(s)):
                # Cross-bracing begins above the water and behind the primary
                # piles. A series of smaller braces supports the landing pad.
                for x0, x1, y, z in ((-33, -23, 5.73, U), (-14, 0, 11.37, D), (0, 14, 11.37, D), (20, 27, 4.71, D)):
                    a, b = (x0, y), (x1, y)
                    for left, right in ((a, b), (b, a)):
                        v = (*left, 1.618)
                        w = (*right, z - 0.856)
                        d.conn(v, w, 0.279 if z == U else 0.217, orange)
                        if not d.lod:
                            d.conn(mix(v, w, 0.071), mix(v, w, 0.124), 0.256 if z == D else 0.323, clay)
                            d.conn(mix(v, w, 0.86), mix(v, w, 0.919), 0.266 if z == D else 0.334, iron)
                    d.conn((*a, 2.386), (*b, 2.386), 0.169, clay)
                for x in (-14.0, 0.0, 14.0):
                    d.bar((x, 11.37, D - 3.241), (x, 14.24, D - 0.572), 0.427, 0.413, orange)
                for x in (-33, -23):
                    d.bar((x, 5.73, U - 4.128), (x, 8.938, U - 0.429), 0.353, 0.322, orange)
    for x, y, z in (
        (-33, 5.73, U),
        (-23, 5.73, U),
        (-14, 11.37, D),
        (0, 11.37, D),
        (14, 11.37, D),
        (20, 4.71, D),
        (27, 4.71, D),
    ):
        if d.lod < 2:
            d.bar((x, -y, z - 0.532), (x, y, z - 0.532), 0.551, 0.739, oxide)
            if not d.lod:
                d.bar((x, -y, z - 0.923), (x, y, z - 0.923), 0.702, 0.112, iron)
        if d.lod >= 2 and x in (-33, -14, 27):
            d.bar((x, -y, z - 1.339), (x, y, z - 1.339), 0.379, 0.48, clay)
            for s in (-1, 1):
                d.conn((x, y * s, z - 5.078), (x, 1.236 * s, z - 1.291), 0.302, orange)
        if d.lod < 3:
            for s in (-1, 1):
                d.conn((x, y * s, z - 4.206), (x, 1.236 * s, z - 0.742), 0.339, orange)


def apron(d):
    d.floor((0, 0), (35.0, 29.0), D, paver, orange, 0.498, 1.567)
    d.floor((24.0, 0), (13.0, 14.61), D, paver, orange, 0.498)
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            d.lattice((-16.14, 14.045), (16.14, 14.045), D - 0.48, 1.521, 3.717)
            d.lattice((17.36, 6.859), (30.29, 6.859), D - 0.48, 1.164, 3.13)
            if d.lod == 3:
                d.conn((-15.91, 14.321, D + 0.877), (15.91, 14.321, D + 0.877), 0.111, yellow)
                d.conn((-9.445, 5.87, U + 0.918), (7.067, 5.87, U + 0.918), 0.098, yellow)
            if d.lod == 2:
                d.box((-5.11, 14.512, D - 0.696), (12.787, 0.168, 1.331), orange)
                for x in (-14.0, 0.0, 14.0):
                    d.bar((x, 11.37, D - 3.241), (x, 14.24, D - 0.572), 0.489, 0.481, orange)
                d.conn((-17.17, 8.839, D - 1.332), (17.217, 8.839, D - 1.332), 0.267, yellow)
            for p, q in (
                ((-15.91, 14.321), (10.16, 14.321)),
                ((13.868, 14.321), (15.91, 14.321)),
                ((15.91, 14.321), (17.313, 12.911)),
                ((-15.91, 14.321), (-17.317, 12.911)),
                ((17.313, 12.911), (17.313, 7.114)),
                ((17.49, 7.114), (30.33, 7.114)),
            ):
                d.rail((*p, D), (*q, D))
            if d.lod < 2:
                for x in (-15.896, -1.088, 15.872):
                    d.bollard(x, 14.307, D, 1.252)
                d.bollard(30.329, 7.11, D, 1.223)
                # Weathered safety rail with a white company panel under it.
                d.box((-5.11, 14.512, D - 0.696), (12.787, 0.168, 1.331), orange, 0.037 if not d.lod else 0.0, oxide)
                d.inscription(
                    (-5.11, 14.603, D - 0.68), Y, "EYEWALL 07", 0.943, chalk, width=0.69, spacing=0.205, slant=0.117
                )
                d.inscription((-0.047, 14.61, D - 0.676), Y, "///", 0.784, offblack)
                for x in (-11.248, 1.002):
                    d.box((x, 14.607, D - 0.673), (0.311, 0.125, 1.253), ivory)
    d.rail((-17.317, -12.911, D), (-17.317, 12.911, D))
    d.rail((30.33, -7.114, D), (30.33, 7.114, D))
    for x, y in ((-16.946, 12.761), (16.971, 12.778), (29.965, 6.71)):
        d.lattice((x, -y), (x, y), D - 0.498, 1.169, 2.736)
    if d.lod >= 2:
        return
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            for y in (4.257, 8.839):
                r = 0.168 if y < 5.0 else 0.237
                d.conn((-17.17, y, D - 1.332), (17.217, y, D - 1.332), r, teal if y < 5.0 else yellow)
            if not d.lod:
                for x in (-14.0, -10.5, -7.0, -3.5, 0.0, 3.5, 7.0, 10.5, 14.0):
                    d.bar((x, 0, D - 0.676), (x, 13.93, D - 0.676), 0.131, 0.266, iron)
                    for y in (4.257, 8.839):
                        d.rod((x - 0.057, y, D - 1.332), (x + 0.057, y, D - 1.332), 0.282, iron, 8)
                        d.bar((x, y, D - 0.836), (x, y, D - 1.266), 0.126, 0.132, alloy)
                for i in range(23):
                    x = -15.374 + 1.382 * i
                    d.mark((x, 14.504, D - 0.271), X, Z, 0.971, 0.133, chalk)
                    d.mark((x, 14.505, D - 0.279), X, Z, 0.172, 0.158, oxide)
                    d.box((x, 14.431, D - 0.136), (0.103, 0.211, 0.266), iron)
            # Perimeter deck markings use breaks at the stair openings.
            d.guide((-15.776, 13.762, D), (9.896, 13.762, D), 0.094, yellow)
            d.guide((-16.779, 0.02, D), (-16.779, 12.997, D), 0.099, yellow)
            d.guide((16.722, 7.446, D), (16.722, 12.722, D), 0.098, yellow)
            d.guide((17.61, 6.754, D), (30.019, 6.754, D), 0.091, yellow)
    if not d.lod:
        for i in range(15):
            x = -16.83 + 2.411 * i
            d.guide((x, -12.776, D), (x, 12.776, D), 0.021, grime, 0.0016)
        for j in range(11):
            y = (j - 5) * 2.476
            d.guide((-15.803, y, D), (15.811, y, D), 0.024, grime, 0.0017)
        for i in range(13):
            for j in (-1, 1):
                x = -15.569 + i * 2.568
                d.mark((x, 13.099 * j, D + 0.0011), Y, X, 0.397, 1.947, grip)
                for k in range(4):
                    d.mark((x - 0.742 + k * 0.496, 13.099 * j, D + 0.0021), Y, X, 0.327, 0.072, petrol0)


def boarding(d):
    # Sides remain approachable from the open sea and along the longitudinal axis.
    for sign in (-1, 1):
        with d.at(ORIGIN, mirror(sign)):
            path = [(-12.16, GANGWAY, WET), (10.56, GANGWAY, D), (11.54, 12.973, D)]
            d.manifest["access"].append([list(d.point(p)) for p in path])
            d.solid((-12.42, GANGWAY, WET - 0.144), (4.44, 2.66, 0.288), iron)
            stairway(d, -10.20, GANGWAY, WET, D, 34, 2.56, 0.6, outer=(-1, 1))
            d.solid((12.027, 16.494, D - 0.191), (3.654, 3.988, 0.382), bluegrey)
            if d.lod > 1:
                d.box((-6.933, 18.613, 2.481), (3.241, 0.148, 1.241), teal)
                d.mark((-6.933, 18.692, 2.481), X, Z, 2.78, 0.74, digits)
                d.conn((-10.177, 18.381, WET + 1.0), (10.21, 18.381, D + 1.0), 0.092, yellow)
                for x in (-8.588, 0.0, 9.193):
                    z = WET + (x + 10.20) * (0.245 / 0.60)
                    d.conn((x, 15.817, z - 0.16), (x, 13.805, D - 0.633), 0.147, iron)
                continue
            d.rail((10.254, 18.384, D), (13.733, 18.384, D))
            d.rail((13.733, 18.384, D), (13.733, 14.482, D))
            d.bollard(10.211, 18.413, D, 1.27)
            d.bollard(13.779, 18.413, D, 1.27)
            for x in (10.645, 13.497):
                d.bar((x, 18.32, D - 0.342), (x, 14.04, D - 3.027), 0.275, 0.306, orange)
                d.bar((x, 14.41, D - 0.637), (x, 18.39, D - 0.637), 0.261, 0.357, clay)
            # Suspended stair supports do not pass through the swimmer's route.
            for x in (-8.775, -4.144, 0.423, 5.22, 9.531):
                z = WET + (x + 10.20) * (0.245 / 0.60)
                d.bar((x, 15.807, z - 0.132), (x, 18.417, z - 0.132), 0.187, 0.244, orange)
                d.conn((x, 15.817, z - 0.16), (x, 13.805, D - 0.633), 0.108, iron)
                d.conn((x, 18.398, z - 0.079), (x, 13.805, z - 0.377), 0.074, iron)
            for x in (-8.24, -5.623):
                d.column(x, 18.614, -0.333, 3.343, 0.078, yellow, n=7, physical=False)
                d.rod((x, 18.614, 3.047), (x, 18.614, 3.393), 0.111, beacon, 6)
            d.box((-6.933, 18.613, 2.481), (3.241, 0.148, 1.241), petrol, 0.027 if not d.lod else 0.0, steel)
            d.inscription((-6.929, 18.694, 2.676), Y, "BOARD", 0.483, digits, width=0.673)
            d.inscription((-6.929, 18.527, 2.632), NY, "DECK", 0.44, digits)
            if d.lod:
                continue
            for j in range(4):
                x = -8.08 + 0.761 * j
                for s in (-1, 1):
                    t = 0.161 * s
                    d.bar((x - 0.167, 18.701, 2.093 - t), (x + 0.16, 18.701, 2.093), 0.03, 0.099, beacon)
            d.inscription((12.034, 16.492, D + 0.006), Z, "07", 1.097, ivory, up=NY)
            d.mark((12.037, 16.492, D + 0.001), Y, X, 3.29, 3.167, grip)
            for i in range(7):
                d.mark((10.546 + 0.489 * i, 18.493, D - 0.163), X, Z, 0.209, 0.191, orange)
            # Floating entry bumper and tide scale alongside the platform.
            for x in (-14.241, -10.734):
                d.column(x, 15.727, -3.864, 0.946, 0.228, orange, n=8, physical=True)
                d.rod((x, 15.727, 0.901), (x, 15.727, 1.116), 0.223, lamps, 8)
                for i in range(5):
                    d.rod((x, 15.727, 0.132 + i * 0.14), (x, 15.727, 0.175 + i * 0.14), 0.237, seal, 8, caps=False)
            d.rod((-14.165, 15.722, 0.146), (-10.731, 15.722, 0.146), 0.183, seal, 8)


def flight_deck(d):
    """Octagonal deck with net apron, aiming ring, wind rose and edge lamps."""
    d.floor(PAD[:2], (18.34, 18.34), U, pad, orange, 0.561, 2.822)
    with d.at(PAD):
        # The ring and orange edge are deliberately kept at a distance for
        # instant recognition by an approaching pilot.
        if d.lod == 3:
            d.disc((0, 0, 0.002), 6.74, 7.64, chalk, 12)
        else:
            d.disc((0, 0, 0.002), 6.968, 7.429, chalk, (72, 28, 18)[d.lod])
        d.inscription((0, 0, 0.0024), Z, "H", 6.251, ivory, up=NX, width=0.769)
        if d.lod < 2:
            d.inscription((0, 5.738, 0.0024), Z, "E7", 0.813, safety, up=NY)
            d.inscription((0, -5.738, 0.0024), Z, "///", 0.938, safety, up=Y)
            for s in (-1, 1):
                d.mark((4.568 * s, 0, 0.0024), Y, X, 0.438, 2.242, yellow)
                d.mark((5.332 * s, 0, 0.0027), Y, X, 3.682, 0.354, ivory)
            for j in range(24):
                with d.at(ORIGIN, rot_z(j * 15)):
                    d.mark((7.806, 0, 0.0029), Y, X, 0.158, 0.493 if j % 3 else 0.712, safety)
                    if j % 2 == 0:
                        d.box((8.62, 0, 0.071), (0.311, 0.532, 0.129), iron)
                        d.mark((8.62, 0, 0.139), Y, X, 0.414, 0.181, go)
                    if not d.lod:
                        for k in (-1, 1):
                            d.mark((7.72, k * 0.166, 0.0029), Y, X, 0.065, 0.201, ivory)
                        d.mark((6.611, 0, 0.0036), Y, X, 0.133, 0.384, putty)
        if not d.lod:
            for j in range(36):
                with d.at(ORIGIN, rot_z(10 * j + 5)):
                    d.rod((6.23, 0, 0.001), (6.23, 0, 0.017), 0.082, iron, 8)
                    d.rod((6.23, 0, 0.013), (6.23, 0, 0.022), 0.059, blackout, 8)
                    d.mark((6.23, 0, 0.026), Y, X, 0.131, 0.035, chrome)
            for i in range(-4, 5):
                x = i * 1.729
                h = 8.617 - 0.81 * max(0.0, abs(x) - 5.911)
                d.guide((x, -h, 0), (x, h, 0), 0.017, graph, 0.001)
                for s in (-1, 1):
                    d.mark((x, s * (h - 0.128), 0.0027), Y, X, 0.09, 0.574, saffron)
        if d.lod == 3:
            for s in (-1, 1):
                d.bar((-8.889, s * 8.807, -0.705), (8.889, s * 8.807, -0.705), 0.812, 0.937, orange)
        if d.lod < 3:
            path = corner_rect(9.151, 9.151, 2.817)
            for (x, y), (xx, yy) in itertools.pairwise(path + path[:1]):
                d.lattice((x, y), (xx, yy), -0.494, 0.923, 2.812, flare)
                if d.lod > 1:
                    continue
                a, b = (x, y, 0.0), (xx, yy, 0.0)
                v = unit(sub(b, a))
                n = unit(cross(v, Z))
                center = mix(a, b, 0.5)
                for k in (-1, 1):
                    p = move(center, v, k * norm(sub(a, b)) * 0.25)
                    d.bar(move(p, Z, -0.18), move(move(p, n, 0.193), Z, -0.74), 0.265, 0.135, iron)
                    d.mark(move(move(p, n, 0.221), NZ, 0.583), scale(v, -1), Z, 0.494, 0.115, lamps)
                d.bar(move(a, NZ, 0.11), move(b, NZ, 0.11), 0.144, 0.131, yellow)
                if not d.lod and x != xx:
                    # Perforated catch nets suspended just below the rim.
                    for k in (0.32, 0.56, 0.817):
                        d.conn(move(move(a, n, k), NZ, 0.31), move(move(b, n, k), NZ, 0.31), 0.026, iron)
                    for k in range(1, 16):
                        p = move(mix(a, b, k / 16), NZ, 0.31)
                        d.conn(p, move(p, n, 0.822), 0.021, iron)
                if not d.lod:
                    p = move(center, NZ, 0.303)
                    width = norm(sub(a, b))
                    d.inscription(move(p, n, 0.056), n, "EYEWALL" if width > 5 else "07", 0.298, chalk, width=0.745)
    # Main service bridge from the laboratory to the pad.
    d.floor((-14.165, 0), (9.33, 4.417), U, bluegrey, orange, 0.393)
    if d.lod <= 2:
        for s in (-1, 1):
            d.lattice((-18.789, 1.899 * s), (-9.554, 1.899 * s), U - 0.379, 1.128, 2.459)
            d.rail((-18.729, 2.139 * s, U), (-9.537, 2.139 * s, U))
            d.guide((-18.677, s * 1.702, U), (-9.674, s * 1.702, U), 0.127, yellow)
            if d.lod == 0:
                d.conn((-18.879, s * 1.969, U - 0.677), (-9.387, s * 1.969, U - 0.677), 0.072, orange)
                for x in (-18.469, -14.873, -10.193):
                    d.bollard(x, 2.137 * s, U, 1.221)
                    d.box((x, s * 1.901, U - 0.502), (0.316, 0.32, 0.222), iron)
                    d.mark((x, s * 1.901, U - 0.618), X, Y, 0.252, 0.214, lamps)
    if not d.lod:
        for j in range(23):
            d.mark((-18.59 + 0.405 * j, 0, U + 0.002), Y, X, 3.109, 0.368, grip)
        d.inscription((-14.339, 0, U + 0.003), Z, "PAD", 0.639, ivory, up=NX)
        for x in (-17.182, -11.395):
            d.mark((x, 0, U + 0.003), Y, X, 1.871, 0.113, ivory)
    for x in (-32.094, -22.67):
        for s in (-1, 1):
            if d.lod < 2:
                d.bar((x, 5.477 * s, U - 1.947), (x, 8.739 * s, U - 0.53), 0.24, 0.249, steel)


def upper(d):
    d.floor((-1.2, 0), (16.6, 11.98), U, putty, orange, 0.338)
    d.floor((11.79, 0), (9.38, 3.61), U, deck, orange, 0.34)
    # The opposing stair flights start from different ends of the deck.
    # Their short side landings meet the roof flush with no climb obstacle.
    for sign, origin, dir0 in ((1, 9.6, -1), (-1, -13.4, 1)):
        high = origin + dir0 * 10.8
        side = sign * 7.61
        with d.at((origin, side, 0), (scale(X, dir0), scale(Y, sign), Z)):
            stairway(d, 0.0, 0.0, D, U, 18, 2.612, 0.6, outer=(1, -1))
            for j in range(1, 4):
                x = 2.7 * j
                h = 0.4 * x - 0.197
                d.solid((x, 1.206, D + h * 0.5), (0.213, 0.228, h), iron)
                if not d.lod:
                    d.box((x, 1.206, D + 0.211), (0.264, 0.262, 0.413), oxide)
                    d.conn((x, -1.272, D + h), (x, 1.284, D + h), 0.095, iron)
        mid = high + dir0 * 1.742
        d.floor((mid, 7.531 * sign), (3.484, 3.082), U, deck, yellow, 0.339)
        with d.at((high, 5.99 * sign, U), (scale(X, dir0), scale(Y, sign), Z)):
            d.rail((0.045, 2.975, 0), (3.401, 2.975, 0))
            d.rail((3.401, 2.975, 0), (3.401, 0.037, 0))
            for x in (0.191, 3.223):
                d.bar((x, 2.961, -0.371), (x, -0.32, -1.487), 0.223, 0.317, orange)
                if d.lod < 2:
                    d.bar((x, -0.519, -0.49), (x, 3.079, -0.49), 0.143, 0.209, iron)
            if d.lod == 0:
                striped(d, (1.774, 1.608, 0.002), Y, X, 2.543, 0.299, count=10)
        d.rail((-9.445, sign * 5.87, U), (min(high, high + 3.484 * dir0), sign * 5.87, U))
        d.rail((max(high, high + 3.484 * dir0), sign * 5.87, U), (7.067, sign * 5.87, U))
        if d.lod > 1:
            d.conn((origin, side + 1.31 * sign, D + 0.957), (high, side + 1.31 * sign, U + 0.957), 0.107, yellow)
            if d.lod == 2:
                d.conn((origin, side - 1.31 * sign, D + 0.957), (high, side - 1.31 * sign, U + 0.957), 0.088, yellow)
            d.conn((-18.729, 2.131 * sign, U + 0.491), (-9.453, 2.131 * sign, U + 0.491), 0.164, yellow)
        for x, y in ((-9.443, 5.82), (7.037, 5.828), (mid, 8.991)):
            d.bollard(x, sign * y, U, 1.204)
        d.rail((-9.443, sign * 2.186, U), (-9.443, sign * 5.87, U))
        d.rail((7.067, sign * 1.839, U), (7.067, sign * 5.87, U))
        d.rail((7.068, sign * 1.756, U), (16.501, sign * 1.756, U))
        if d.lod < 2:
            d.lattice((7.057, sign * 1.511), (16.616, sign * 1.511), U - 0.319, 0.799, 2.468)
            d.guide((7.211, sign * 1.381, U), (16.412, sign * 1.381, U), 0.083, yellow)
        if not d.lod:
            for x in (-8.389, -3.182, 1.241, 6.021):
                d.guide((x, sign * 0.044, U), (x, sign * 5.321, U), 0.032, grime, 0.0016)
            d.guide((-9.281, sign * 1.355, U), (6.917, sign * 1.355, U), 0.075, safety)
            d.conn((7.186, sign * 1.795, U - 0.612), (16.41, sign * 1.795, U - 0.612), 0.081, orange)
            d.guide((origin, side - sign * 1.41, D), (origin - dir0 * 1.416, side - sign * 1.41, D), 0.097, yellow)
    if d.lod < 2:
        d.inscription((11.448, 0, U + 0.004), Z, "RADAR", 0.643, ivory, up=X, width=0.61)
    if not d.lod:
        d.inscription((4.633, 0, U + 0.003), Z, "07", 1.226, teal, up=NX, width=0.625)
        d.disc((4.633, 0, U + 0.002), 1.061, 1.136, cyan, 24)
        for j in range(16):
            d.mark((7.411 + j * 0.579, 0, U + 0.001), Y, X, 2.251, 0.542, grip)


def pylon(d):
    # Hazard-orange tower and a gantry at its feet. The x=23.5 column
    # carries the motion assembly on a wide fixed bearing at +21.6 m.
    d.floor((23.49, 0), (14.02, 9.694), U, deck, orange, 0.476)
    for s in (-1, 1):
        for x in (18.2, 28.844):
            y = 3.878 * s
            d.solid((x, y, (D + U) * 0.5), (0.497, 0.497, U - D), orange, 0.051, clay)
            if d.lod < 2:
                d.bar((x, y, D + 1.948), (x + (-1 if x > 20 else 1) * 2.138, y, U - 0.475), 0.271, 0.299, orange)
                d.box((x, y, D + 0.541), (0.574, 0.573, 1.077), yellow)
        d.rail((16.571, 1.889 * s, U), (16.571, 3.806 * s, U))
        d.rail((16.571, 3.806 * s, U), (17.448, 4.742 * s, U))
        d.rail((17.448, 4.742 * s, U), (27.231 if s > 0 else 29.516, 4.742 * s, U))
        d.rail((30.409, 0.065 * s, U), (30.409, 3.846 * s, U))
        if s < 0:
            d.rail((30.409, 3.846 * s, U), (29.516, 4.742 * s, U))
        d.bollard(16.711, 3.697 * s, U, 1.321)
        if not d.lod:
            d.guide((17.729, s * 4.211, U), (27.429, s * 4.211, U), 0.097, yellow)
            for j in range(6):
                d.mark((18.478 + 1.604 * j, 4.851 * s, U - 0.253), scale(X, s), Z, 1.516, 0.134, chalk)
    # Extra upper-deck route on the starboard maintenance platform.
    stairway(d, 16.75, 5.997, D, U, 18, 2.32, 0.6, outer=(1, -1))
    d.floor((29.025, 6.027), (2.95, 2.36), U, deck, yellow, 0.381)
    d.rail((27.59, 7.152, U), (30.391, 7.152, U))
    d.rail((30.391, 7.152, U), (30.391, 3.944, U))
    with d.at((23.5, 0, U)):
        d.column(0, 0, -0.013, 1.61, 2.779, orange)
        d.column(0, 0, 1.61, 8.514, 1.553, petrol)
        d.column(0, 0, 8.514, 9.631, 2.428, orange)
        if d.lod < 3:
            d.rod((0, 0, 0.03), (0, 0, 0.327), 2.951, clay, 16)
            d.rod((0, 0, 1.298), (0, 0, 1.751), 2.87, chalk, 16)
        for j in range(4):
            with d.at(ORIGIN, rot_z(j * 90)):
                a = (2.058, -2.058, 1.15)
                b = (1.552, -1.552, 8.888)
                d.bar(a, b, 0.537, 0.432, orange)
                d.collision((1.973, -1.973, 5.214), (0.579, 0.576, 7.08))
                if d.lod >= 2:
                    continue
                for k in range(3):
                    a0, b0 = k / 3, (k + 1) / 3
                    u, v = mix(a, b, a0), mix(a, b, b0)
                    d.bar((u[0], u[1], u[2]), (v[0], -v[1], v[2]), 0.189, 0.199, flare)
                    d.bar((u[0], -u[1], u[2]), (v[0], v[1], v[2]), 0.169, 0.184, clay)
                    d.bar((u[0], u[1], u[2]), (u[0], -u[1], u[2]), 0.287, 0.193, iron)
                if d.lod:
                    continue
                d.rod((1.544, -0.726, 1.624), (1.544, -0.726, 8.791), 0.168, yellow, 7)
                d.rod((1.534, 0.153, 1.612), (1.534, 0.153, 8.711), 0.146, steel, 7)
                d.box((3.019, 0, 0.893), (0.112, 2.372, 0.872), petrol, 0.05, iron)
                d.inscription((3.079, 0, 0.923), X, "RADAR", 0.42, digits, width=0.637)
                for k in range(6):
                    d.mark((2.84, -1.091 + k * 0.434, 0.243), NY, Z, 0.221, 0.106, graph)
                d.box((2.021, 0, 4.981), (0.185, 2.884, 1.611), orange)
                d.inscription((2.124, 0, 5.042), X, "07", 1.236, chalk, width=0.669)
        if d.lod > 1:
            return
        d.rod((0, 0, 8.228), (0, 0, 8.579), 3.149, flare, 20)
        d.rod((0, 0, 9.092), (0, 0, 9.263), 2.517, graph, 16)
        d.rod((0, 0, 9.311), (0, 0, 9.452), 2.513, yellow, 16)
        for j in range(16):
            with d.at(ORIGIN, rot_z(j * 22.5)):
                d.rod((3.024, 0, 8.441), (3.024, 0, 9.344), 0.046, yellow, 5)
                d.conn((3.024, 0, 9.337), scale(around(22.5), 3.024)[:2] + (9.337,), 0.042, yellow)
                if j % 4 == 0:
                    d.rod((3.024, 0, 9.291), (3.024, 0, 9.527), 0.121, nav, 7)
                if not d.lod:
                    d.box((2.436, 0, 8.847), (0.152, 0.377, 0.311), steel, 0.021, iron)
                    d.mark((2.519, 0, 8.877), NY, Z, 0.299, 0.082, acid)
                    d.rod((2.699, 0.267, 0.343), (2.842, 0.287, 0.367), 0.089, chrome, 6)


def bay_wall(d, half_width, wayfinding):
    """Weatherproof storm shutters folded up over an open ribbon of windows."""
    span = half_width - 0.179
    H = U - D - 0.338
    door = 1.521
    jamb = 0.487
    sill = 1.102
    soffit = 2.783
    if d.lod == 3:
        d.box((0, 0, H * 0.5), (span * 2, 0.238, H), chalk)
        d.mark((0, 0.121, 1.97), X, Z, span * 1.93, 1.53, petrol0)
        return
    d.solid((0, 0, (H + soffit) * 0.5), (span * 2, 0.264, H - soffit), chalk)
    for s in (-1, 1):
        with d.at(ORIGIN, (scale(X, s), Y, Z)):
            d.solid((door + 0.5 * jamb, 0, soffit * 0.5), (jamb, 0.371, soffit), orange, 0.034, clay)
            left = door + jamb
            w = span - left
            midx = left + w * 0.5
            d.solid((midx, 0, sill * 0.5), (w, 0.284, sill), putty)
            d.box((midx, 0, sill - 0.067), (w, 0.43, 0.134), teal)
            if d.lod >= 2:
                d.mark((midx, 0.144, 0.289), X, Z, w, 0.482, orange)
                continue
            # One broad opening on end walls, two on the flanks, with
            # original structural frames usable as cover.
            count = 3 if half_width > 6 else 2
            tie = w / count
            for i in range(1, count):
                x = left + tie * i
                d.solid((x, 0, (soffit + sill) * 0.5), (0.168, 0.278, soffit - sill), petrol)
                if d.lod == 0:
                    d.box((x, 0.137, 1.889), (0.079, 0.067, 1.577), iron)
            d.box((midx, 0.184, soffit + 0.147), (w, 0.192, 0.267), orange)
            d.box((midx, -0.146, 0.218), (w, 0.116, 0.374), teal)
            d.mark((midx, 0.144, 0.328), X, Z, w, 0.507, orange)
            if d.lod:
                continue
            for i in range(count):
                x = left + tie * (i + 0.5)
                d.mark((x, 0.286, soffit + 0.139), X, Z, tie - 0.146, 0.134, clay)
                for k in (-1, 1):
                    q = x + (tie * 0.5 - 0.186) * k
                    d.box((q, 0.292, soffit + 0.115), (0.112, 0.047, 0.259), steel)
                    d.mark((q, 0.146, 0.794), X, Z, 0.041, 0.333, rust)
                d.mark((x, 0.145, 0.143), X, Z, tie - 0.027, 0.171, oxide)
                d.mark((x, -0.146, 0.713), NX, Z, tie - 0.057, 0.547, enamel)
                d.mark((x, -0.148, 0.734), NX, Z, tie - 0.092, 0.027, tank)
                d.mark((x, -0.151, 0.724), NX, Z, 0.027, 0.497, tank)
                d.box((x, -0.142, 0.849), (0.156, 0.123, 0.114), iron)
            d.box((midx, 0.161, 3.717), (w, 0.163, 0.099), teal)
            d.inscription((midx, 0.138, 3.327), Y, "07" if s < 0 else "///", 0.442, petrol)
            for x in (left + 0.21, span - 0.21):
                d.mark((x, 0.138, 3.324), X, Z, 0.14, 0.481, bluegrey)
                d.mark((x, 0.139, 3.413), X, Z, 0.157, 0.082, pitted)
            # Illuminated vertical jambs, rubber door seals, yellow latch
            # and nested rust protection skirts.
            for k in (-1, 1):
                u = scale(X, k)
                d.mark((door + 0.215, 0.187 * k, 1.316), u, Z, 0.289, 2.426, clay)
                d.mark((door + 0.215, 0.19 * k, 1.887), u, Z, 0.264, 0.956, petrol)
                d.mark((door + 0.215, 0.192 * k, 2.089), u, Z, 0.156, 0.473, aqua)
                d.mark((door + 0.215, 0.193 * k, 1.669), u, Z, 0.144, 0.157, acid)
                d.box((door + 0.24, 0.207 * k, 0.812), (0.141, 0.063, 0.272), safety)
                d.box((door + 0.254, 0.188 * k, 0.137), (0.441, 0.113, 0.269), iron)
            d.box((door + 0.033, 0, 1.343), (0.121, 0.377, 2.686), seal)
            d.box((door + 0.417, 0, 2.663), (0.293, 0.401, 0.208), yellow)
    if d.lod > 1:
        return
    d.box((0, 0, soffit + 0.063), (door * 2 + 0.417, 0.438, 0.208), teal)
    for s, label in ((1, "OPS"), (-1, wayfinding)):
        u = scale(X, s)
        normal = scale(Y, s)
        d.box((0, 0.184 * s, 3.348), (3.511, 0.147, 0.687), petrol, 0.027 if not d.lod else 0.0, tank)
        d.inscription((0, 0.261 * s, 3.368), normal, label, 0.401, digits, width=0.622, spacing=0.268)
        if d.lod:
            continue
        for q in (-1, 1):
            d.mark((1.454 * q, 0.262 * s, 3.333), u, Z, 0.051, 0.486, trace)
            d.mark((1.587 * q, 0.263 * s, 3.333), u, Z, 0.109, 0.465, aqua)
        d.box((0, 0.214 * s, 2.79), (2.415, 0.128, 0.116), offblack)
        d.mark((0, 0.283 * s, 2.798), u, Z, 2.309, 0.069, beacon)
    if not d.lod:
        d.mark((0, 0, 2.739), X, Y, 2.781, 0.348, lamps)
        d.mark((0, 0, 0.0027), Y, X, 0.397, door * 2, petrol)
        striped(d, (0, 0, 0.0041), X, NY, door * 2 - 0.034, 0.239, yellow, blackout, 12)


def operations(d):
    # Four doorways all face each other across an unobstructed central cross.
    with d.at((-1.2, 0, D)):
        for s in (-1, 1):
            with d.at((0, 5.65 * s, 0), mirror(s)):
                bay_wall(d, 8.0, "BUOY" if s > 0 else "WAVES")
            with d.at((8.0 * s, 0, 0), (Y, scale(X, s), Z)):
                bay_wall(d, 5.65, "RADAR" if s > 0 else "WEST")
            for t in (-1, 1):
                x, y = 8.0 * t, 5.65 * s
                d.solid((x, y, 1.991), (0.491, 0.506, 3.982), orange, 0.066, clay)
                if d.lod < 2:
                    d.box((x, y, 0.269), (0.513, 0.534, 0.538), oxide)
                    d.box((x, y, 3.699), (0.538, 0.561, 0.518), flare)
                    if not d.lod:
                        d.rod(
                            (x - 0.243 * t, y - 0.263 * s, 0.112), (x - 0.243 * t, y - 0.263 * s, 3.981), 0.124, teal, 7
                        )
                        for j in range(3):
                            d.box((x, y, 1.025 + j * 0.254), (0.508, 0.518, 0.111), chalk)
        if d.lod >= 2:
            return
        # The equipment spine and deck lines converge on the pressure plot.
        for s in (-1, 1):
            for x in (-5.852, -2.181, 2.181, 5.852):
                d.box((x, 2.713 * s, 3.845), (0.174, 5.558, 0.287), iron)
                if d.lod:
                    continue
                d.box((x, 2.821 * s, 3.649), (0.232, 3.862, 0.117), petrol)
                d.mark((x, 2.821 * s, 3.587), X, Y, 0.139, 3.742, lamps)
                for q in (-1, 1):
                    d.box((x, 2.821 * s + 1.377 * q, 3.641), (0.283, 0.144, 0.153), iron)
            d.box((0, s * 1.228, 3.711), (15.884, 0.479, 0.343), petrol)
            d.mark((0, s * 1.228, 3.531), X, Y, 15.218, 0.098, aqua)
            if d.lod:
                continue
            for x in (-6.745, -3.99, -1.81, 0.0, 1.81, 3.99, 6.745):
                d.box((x, s * 1.228, 3.728), (0.173, 0.521, 0.447), bluegrey)
                d.mark((x, s * 1.228, 3.501), X, Y, 0.083, 0.466, yellow)
                d.mark((x, s * 1.228, 3.497), X, Y, 0.097, 0.098, petrol)
            for j in range(2):
                y = s * (4.972 + j * 0.303)
                d.conn((-7.91, y, 3.516), (7.91, y, 3.516), 0.102, tank if j else yellow)
            d.guide((-7.843, s * 1.193, 0), (7.843, s * 1.193, 0), 0.142, teal, 0.004)
            d.guide((s * 1.414, -5.431, 0), (s * 1.414, 5.431, 0), 0.148, teal, 0.0043)
            for i in range(-9, 10):
                x = 0.739 * i
                d.mark((x, s * 0.941, 0.004), Y, X, 0.081, 0.224, chalk)
                if abs(i) <= 7:
                    d.mark((s * 1.193, x, 0.0043), Y, X, 0.224, 0.081, chalk)
            for j in range(5):
                x = -6.36 + 3.18 * j
                d.box((x, 4.971 * s, 3.712), (0.167, 0.812, 0.419), steel)
            for x in (-7.471, 7.471):
                d.rod((x, s * 2.868, 3.527), (x, s * 2.868, 3.96), 0.148, petrol, 9)
                d.rod((x, s * 2.868, 3.486), (x, s * 2.868, 3.547), 0.089, lamps, 9)
        d.mark((0, 0, 0.0021), Y, X, 10.907, 15.673, petrol)
        d.mark((0, 0, 0.0031), Y, X, 2.277, 15.729, grip)
        d.mark((0, 0, 0.0032), Y, X, 10.978, 2.686, grip)
        d.disc((0, 0, 0.0063), 0.851, 0.942, chalk, 32)
        d.inscription((0, 0, 0.0063), Z, "07", 0.817, chalk, up=Y, width=0.725, slant=0.134)
        if d.lod == 0:
            for i in range(8):
                x = -6.741 + i * 1.926
                d.mark((x, 0, 0.0025), Y, X, 10.901, 0.017, tank)
            for y in (-4.571, -2.071, 2.071, 4.571):
                d.mark((0, y, 0.0027), Y, X, 0.021, 15.623, tank)
            for x in (-5.862, 5.331):
                d.guide((x, -5.141, 0), (x, 5.141, 0), 0.058, graph, 0.0035)


def pressure_plot(d, kind):
    """Emissive weather maps in a two-meter-wide instrument bezel."""
    d.mark((0, 0.0, 0), X, Z, 2.416, 1.274, display, 0.063)
    d.mark((0, 0.0013, -0.011), X, Z, 2.33, 1.199, screen0, 0.047)
    d.mark((-0.513, 0.002, 0), X, Z, 1.14, 1.14, screen1, 0.067)
    for j in range(-3, 4):
        t = 0.142 * j
        d.mark((-0.513 + t, 0.0027, 0), X, Z, 0.006, 1.099, trace)
        d.mark((-0.513, 0.0027, t), X, Z, 1.099, 0.006, trace)
    # Radial echo rings with a weather-cell spiral and a short sweep mark.
    with d.at((-0.513, 0.0034, 0), (X, Z, Y)):
        for j in range(1, 4):
            r = j * 0.164
            d.disc((0, 0, 0.0001), r - 0.005, r + 0.005, aqua if j == 3 else trace, 32)
        for j in range(24):
            with d.at(ORIGIN, rot_z(j * 15)):
                d.mark((0.526, 0, 0.0007), Y, X, 0.018, 0.072 if j % 3 == 0 else 0.03, digits if j % 3 == 0 else aqua)
        for j in range(3):
            for i in range(19):
                a = tau * (j / 3 + 0.277 * kind) + i * 0.109
                r = 0.044 + 0.009 * i + 0.000525 * i * i
                span = (0.24, 0.175, 0.28)[j]
                thick = 0.047 * (1.0 - i / 34)
                signal = notice if (i + j * 4) % 19 < 8 else digits if i < 7 else aqua
                d.disc((0, 0, 0.00261 + 0.00021 * i), r - thick * 0.7, r + thick, signal, 1, a, span)
        # Coarser, scattered returns around the storm front.
        samples = random.Random(213 + kind)
        for i in range(123):
            arm = i % 3
            f = samples.uniform(0.049, 1.0)
            a = tau * (arm / 3 + 0.277 * kind) + 2.317 * f + samples.gauss(0.0, 0.287)
            r = 0.054 + 0.149 * f + 0.221 * f * f + samples.uniform(-0.036, 0.041)
            w = samples.uniform(0.006, 0.026)
            h = samples.uniform(0.008, 0.039)
            d.mark((r * cos(a), r * sin(a), 0.00772 + 0.000016 * i), Y, X, w, h, aqua if f > 0.46 else notice)
        with d.at(ORIGIN, rot_z(52 + kind * 147)):
            d.mark((0.241, 0, 0.0104), Y, X, 0.008, 0.481, digits)
            d.mark((0.206, 0.037, 0.0072), Y, X, 0.052, 0.378, trace)
        for dx, dy in ((-0.369, 0.362), (0.299, 0.382), (-0.147, -0.32), (0.259, -0.253)):
            d.mark((dx, dy, 0.00665), Y, X, 0.031, 0.034, hot)
    # Wind and pressure readouts.
    d.inscription((0.614, 0.003, 0.471), Y, "EYE" if kind else "SQUALL", 0.121, aqua, width=0.606)
    d.mark((0.613, 0.0033, 0.349), X, Z, 0.894, 0.013, aqua)
    d.inscription((0.596, 0.003, 0.197), Y, "0947" if kind else "0988", 0.163, digits)
    d.mark((0.61, 0.003, -0.117), X, Z, 0.921, 0.309, display, 0.021)
    for j in range(31):
        f = j / 30.0
        h = 0.034 + (0.531 + 0.185 * sin(f * 12 + 0.6) + 0.197 * sin(f * 22) + 0.081 * sin(f * 73 + kind)) * 0.251
        d.mark((0.18 + f * 0.863, 0.0041, -0.253 + h * 0.5), X, Z, 0.018, h, notice if h > 0.211 else aqua)
    d.inscription((0.449, 0.003, -0.413), Y, "WIND", 0.082, trace, width=0.687)
    d.inscription((0.871, 0.003, -0.412), Y, "72" if kind else "48", 0.113, notice)


def desk(d, kind):
    """Bank of weather computers. Monitor faces are in local +Y."""
    d.solid((0, 0, 0.512), (3.219, 1.179, 1.024), teal, 0.071, iron)
    d.solid((0, -0.268, 1.742), (2.698, 0.261, 1.438), offblack, 0.062, steel)
    if d.lod:
        d.mark((0, -0.134, 1.737), X, Z, 2.531, 1.32, trace)
        return
    d.box((0, 0.033, 1.021), (3.375, 1.266, 0.138), putty, 0.037, chrome)
    d.box((0, -0.097, 0.114), (3.303, 1.054, 0.227), petrol)
    d.box((0, -0.139, 1.754), (2.532, 0.078, 1.371), seal, 0.031, iron)
    with d.at((0, -0.0978, 1.754)):
        pressure_plot(d, kind)
    for s in (-1, 1):
        d.box((s * 1.426, -0.203, 1.364), (0.222, 0.407, 0.591), teal)
        for j in range(6):
            d.mark((s * 1.422, 0.005, 1.174 + j * 0.084), X, Z, 0.171, 0.051, graph if j % 4 else amber)
        d.box((s * 0.791, 0.594, 0.501), (1.481, 0.097, 0.788), cyan, 0.023, teal)
        d.box((s * 0.783, 0.666, 0.782), (0.434, 0.081, 0.047), steel)
        for i in range(9):
            d.mark((s * 0.796, 0.645, 0.203 + 0.047 * i), X, Z, 1.156, 0.027, blackout)
        d.bar((s * 1.641, 0.717, 0.986), (s * 1.641, 0.617, 0.342), 0.081, 0.099, orange)
        d.box((s * 0.879, -0.421, 1.772), (0.612, 0.209, 1.196), iron, 0.029, graph)
        d.mark((s * 0.872, -0.531, 1.911), NX, Z, 0.458, 0.738, seal)
        for j in range(7):
            d.mark((s * 0.879, -0.535, 1.618 + j * 0.092), NX, Z, 0.394, 0.036, bluegrey)
        d.box((s * 0.88, -0.471, 1.337), (0.533, 0.143, 0.223), graph)
        d.mark((s * 0.872, -0.546, 1.35), NX, Z, 0.321, 0.094, orange)
        d.mark((s * 1.614, -0.002, 0.718), scale(NY, s), Z, 0.688, 0.237, petrol)
        d.inscription((s * 1.618, -0.002, 0.718), scale(X, s), "///", 0.16, chalk)
        for x in (1.176, 1.401):
            d.rod((x * s, 0.247, 1.088), (x * s, 0.247, 1.152), 0.069, iron, 8)
            d.rod((x * s, 0.247, 1.149), (x * s, 0.247, 1.179), 0.039, nav if x > 1.3 else steel, 7)
    d.box((-0.04, 0.24, 1.112), (1.944, 0.528, 0.092), graph, 0.018, steel)
    for i in range(16):
        for j in range(4):
            x = -0.912 + i * 0.116
            d.mark((x, 0.091 + j * 0.103, 1.1593), Y, X, 0.087, 0.094, steel if j != 3 or i > 12 else petrol)
            if j < 3:
                d.mark((x, 0.091 + j * 0.103, 1.1599), Y, X, 0.012, 0.049, digits if i == 0 else trace)
    d.inscription((0, -0.41, 1.753), NY, "EYEWALL", 0.142, chalk, width=0.759, slant=0.11)
    d.line((0.604, -0.527, 1.512), (-0.936, -0.581, 1.314), 0.499, 0.031, wire, -0.167, 7)


def server(d, num):
    d.solid((0, 0, 1.142), (1.339, 0.941, 2.284), petrol, 0.044, iron)
    if d.lod:
        return
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            d.mark((0, 0.473, 1.147), X, Z, 1.111, 2.069, blackout)
            for j in range(7):
                z = 0.572 + j * 0.211
                d.box((0, 0.48, z), (1.072, 0.061, 0.163), iron)
                for k in range(5):
                    d.mark((-0.442 + k * 0.138, 0.513, z), X, Z, 0.097, 0.103, graph)
                    d.mark((-0.438 + k * 0.138, 0.516, z + 0.028), X, Z, 0.052, 0.021, aqua if k % 4 else notice)
                d.mark((0.291, 0.513, z), X, Z, 0.343, 0.082, blackout)
            d.mark((0, 0.493, 2.044), X, Z, 1.023, 0.211, teal)
            d.inscription((0, 0.498, 2.042), Y, "LOG " + str(num), 0.117, digits)
            d.mark((0, 0.476, 0.281), X, Z, 0.754, 0.193, graph)
            d.box((0.564, 0.497, 1.741), (0.045, 0.047, 0.223), chrome)
            d.box((s * 0.606, 0, 1.147), (0.134, 0.982, 2.238), orange)


def consoles(d):
    if d.lod >= 2:
        return
    for s in (-1, 1):
        with d.at((3.334 * s - 1.2, 3.219 * s, D), rot_z(s * 90)):
            desk(d, int(s > 0))
        with d.at((-4.967 * s - 1.2, 3.484 * s, D), rot_z(19 + 90 * s)):
            server(d, 7 + s)
        with d.at((-3.731 * s - 1.2, 3.391 * s, D), rot_z(19 + 90 * s)):
            server(d, 7)
        if not d.lod:
            d.hose(
                [
                    (-5.347 * s - 1.2, 3.737 * s, D + 0.113),
                    (-5.477 * s - 1.2, 2.671 * s, D + 0.073),
                    (-4.706 * s - 1.2, 2.206 * s, D + 0.062),
                    (-3.89 * s - 1.2, 2.136 * s, D + 0.065),
                    (-3.453 * s - 1.2, 2.276 * s, D + 0.039),
                    (-3.534 * s - 1.2, 3.461 * s, D + 0.177),
                ],
                0.038,
                blackout,
                5,
            )


def windsock(d):
    # A weighted hem, a crease under tension and a gust catching the tail.
    if d.lod == 3:
        return
    steps, n = ((16, 14), (7, 8), (5, 5))[d.lod]
    tube = []
    for i in range(steps + 1):
        p = i / steps
        ring = []
        for j in range(n):
            angle = tau * j / n
            r = 0.461 - 0.198 * p + 0.042 * p * sin(p * 13.97 + angle * 5)
            x = -p * 3.94
            y = 0.287 * sin(4.17 * p) * p + r * cos(angle)
            z = -0.811 * p * p + 0.094 * p * sin(p * 11.52) + r * sin(angle)
            ring.append((x, y, z))
        tube.append(ring)
    colors = [orange if int(5 * i / steps) % 2 == 0 else enamel for i in range(steps)]
    d.loft(tube, orange, colors, smooth=True)
    if d.lod:
        return
    d.loft(tube, clay, [c.shade(0.74) for c in colors], inside=True)
    for i in (0, -1):
        for j in range(n):
            d.conn(tube[i][j], tube[i][(j + 1) % n], 0.023, putty)
            if i == 0 and j % 2 == 0:
                d.conn((0.527, 0, 0), tube[i][j], 0.016, graph)


def mast(d):
    with d.at((-6.879, 3.789, U)):
        # Open weather mast with a broad foot, tapered legs, vertical aerials,
        # wind sensors above the roof line and a wind cone for the landing pad.
        d.solid((0, 0, 0.512), (2.537, 2.553, 1.024), orange, 0.051, clay)
        d.collision((0, 0, 6.803), (1.691, 1.687, 11.632))
        if d.lod < 2:
            d.box((0, 0, 0.149), (2.647, 2.647, 0.291), oxide)
            d.box((0, 0, 0.994), (2.678, 2.648, 0.173), putty)
            for i in range(4):
                with d.at(ORIGIN, rot_z(i * 90)):
                    d.mark((1.274, 0.036, 0.578), NY, Z, 2.331, 0.406, petrol)
                    d.inscription((1.279, 0.036, 0.572), X, "M-07", 0.271, chalk)
                    if d.lod:
                        continue
                    d.rod((1.114, 1.114, 1.013), (1.114, 1.114, 1.389), 0.171, iron, 8)
                    d.rod((1.114, 1.114, 1.387), (1.114, 1.114, 1.523), 0.106, steel, 6)
                    for s in (-1, 1):
                        d.mark((1.28, s * 0.946, 0.544), NY, Z, 0.116, 0.269, notice)
        tip = 12.493
        if d.lod == 3:
            d.rod((0, 0, 0.883), (0, 0, tip), 0.509, orange, 5)
        else:
            corners = [
                (1.026, 1.026, 0.918),
                (0.853, 0.853, 3.684),
                (0.712, 0.712, 6.418),
                (0.583, 0.583, 8.729),
                (0.404, 0.404, 10.994),
                (0.318, 0.318, tip),
            ]
            for j in range(4):
                with d.at(ORIGIN, rot_z(90 * j)):
                    if d.lod == 2:
                        d.bar(corners[0], corners[-1], 0.209, 0.208, orange)
                        for i in (1, 3):
                            x, y, z = corners[i]
                            d.bar((x, y, z), (x, -y, z), 0.193, 0.248, chalk)
                        continue
                    for i, (a, b) in enumerate(itertools.pairwise(corners)):
                        c, e = orange if i % 2 == 0 else chalk, clay if i % 2 == 0 else putty
                        d.bar(a, b, 0.216, 0.228, c)
                        d.bar(a, (a[0], -a[1], a[2]), 0.173, 0.187, c)
                        d.bar(a, (b[0], -b[1], b[2]), 0.113, 0.112, e)
                        d.bar((a[0], -a[1], a[2]), b, 0.105, 0.113, c)
                        if d.lod:
                            continue
                        d.box(a, (0.273, 0.274, 0.388), e)
                        d.box((a[0], a[1], a[2] + 0.091), (0.288, 0.283, 0.057), steel)
                        d.rod((a[0] + 0.124, a[1], a[2]), (a[0] + 0.181, a[1], a[2]), 0.064, chrome, 6)
                        if i == 2:
                            d.rod((a[0], a[1], a[2] + 0.202), (a[0], a[1], a[2] + 0.317), 0.128, nav, 7)
            if not d.lod:
                # The center carries a service ladder and shielded signal conduits.
                for s in (-1, 1):
                    d.conn((0.053, s * 0.264, 1.021), (0.053, s * 0.264, 11.119), 0.053, steel)
                    d.conn((-0.157, s * 0.218, 1.021), (-0.132, s * 0.221, 11.167), 0.096, tank)
                for i in range(30):
                    d.conn((0.103, -0.261, 1.132 + i * 0.335), (0.103, 0.261, 1.132 + i * 0.335), 0.037, steel)
        d.box((0, 0, tip), (0.94, 0.953, 0.541), orange)
        d.rod((0, 0, tip + 0.238), (0, 0, 16.306), 0.174, chalk, (9, 7, 5, 4)[d.lod])
        d.rod((0, 0, 16.25), (0, 0, 16.916), 0.219, nav, 7)
        d.bar((-2.64, 0, 10.734), (2.951, 0, 10.734), 0.263, 0.283, orange)
        d.bar((0, -2.36, 8.621), (0, 2.31, 8.621), 0.264, 0.232, chalk)
        if d.lod == 3:
            return
        for sign in (-1, 1):
            with d.at(ORIGIN, (scale(X, sign), scale(Y, sign), Z)):
                d.bar((2.118, 0, 10.739), (0.34, 0, 8.812), 0.125, 0.148, clay)
                d.bar((0, 2.236, 8.621), (0, 0.412, 6.421), 0.137, 0.128, putty)
                d.rod((0, 2.171, 7.982), (0, 2.171, 11.385), 0.102, steel, 7)
                d.box((0, 2.171, 9.738), (0.431, 0.32, 1.761), chalk)
                d.rod((0, 2.171, 11.364), (0, 2.171, 11.81), 0.111, nav, 6)
                if d.lod >= 2:
                    continue
                d.rod((0.0, 2.171, 9.011), (0.0, 2.171, 10.393), 0.239, putty, 7)
                d.rod((0, 2.171, 7.862), (0, 2.171, 8.383), 0.174, orange, 7)
                if d.lod:
                    continue
                d.rod((0.0, 2.171, 11.779), (0.0, 2.171, 13.67), 0.038, steel, 6)
                d.box((0.0, 2.171, 8.614), (0.313, 0.445, 0.381), orange)
                for j in (0, 1, 2):
                    d.mark((0, 2.336, 9.172 + j * 0.629), X, Z, 0.271, 0.056, bluegrey)
                d.line((0.0, 2.136, 7.879), (0.0, 0.317, 6.97), 0.432, 0.031, wire)
        d.rod((-2.568, 0, 10.747), (-2.568, 0, 12.103), 0.096, steel, 7)
        d.rod((-2.568, 0, 11.983), (-2.568, 0, 12.318), 0.211, clay, 7)
        with d.at((-3.107, 0, 12.208), rot_z(-16.0)):
            windsock(d)
        # Three-cup anemometer and slotted white radiation screen.
        d.rod((2.641, 0, 10.417), (2.641, 0, 12.452), 0.098, steel, 7)
        d.rod((2.641, 0, 12.311), (2.641, 0, 12.56), 0.168, yellow, 7)
        for j in range(3):
            with d.at((2.641, 0, 12.415), rot_z(j * 120)):
                d.conn(ORIGIN, (0.673, 0, 0), 0.041, steel)
                if d.lod:
                    d.rod((0.673, -0.105, 0), (0.673, 0.133, 0), 0.193, offblack, 6)
                else:
                    d.lathe(
                        (0.673, 0, 0),
                        Y,
                        [
                            (-0.201, 0.025),
                            (-0.136, 0.129),
                            (-0.048, 0.183),
                            (0.073, 0.199),
                            (0.073, 0.172),
                            (0.033, 0.168),
                            (-0.12, 0.071),
                        ],
                        iron,
                        9,
                        [steel, steel, steel, putty, offblack, seal],
                        False,
                    )
        if d.lod >= 2:
            return
        d.rod((2.641, 0, 10.991), (2.641, 0, 11.654), 0.221, putty, 9)
        for i in range(6):
            h = 10.964 + i * 0.134
            d.rod((2.641, 0, h), (2.641, 0, h + 0.053), 0.329, chalk, 9)
        d.rod((0, 0, 13.691), (0, 0, 14.814), 0.209, orange, 9)
        d.box((0, 0, tip + 0.291), (1.472, 1.49, 0.129), yellow)
        for s in (-1, 1):
            d.conn((0.694 * s, 0.689, tip + 0.299), (0.694 * s, 0.689, 14.287), 0.047, tank)
            d.conn((0.694 * s, -0.689, tip + 0.299), (0.694 * s, -0.689, 14.287), 0.047, tank)
            d.box((0.694 * s, 0.689, 14.038), (0.119, 0.123, 0.557), chalk)
            d.rod((0.694 * s, -0.689, 14.26), (0.694 * s, -0.689, 16.137), 0.029, steel, 6)
        d.line((6.251, 0.0, 1.413), (0.527, 0, 10.044), 1.335, 0.032, wire, 0.247, 8)


def panel_rack(d, dim):
    """Tilted photovoltaics with separate cell, glass, cap rail and hinge colors."""
    width = dim
    d.collision((0, 0, 0.906), (width, 2.447, 1.812))
    for sign in (-1, 1):
        x = sign * (width * 0.5 - 0.317)
        d.box((x, 0, 0.149), (0.232, 2.236, 0.298), iron)
        d.box((x, 0.837, 0.843), (0.163, 0.191, 1.439), tank)
        if d.lod < 2:
            d.bar((x, -0.967, 0.148), (x, 0.873, 1.176), 0.104, 0.126, putty)
            d.box((x, -0.877, 0.301), (0.176, 0.156, 0.432), putty)
            d.box((x, 0.837, 0.232), (0.267, 0.276, 0.341), orange)
    with d.at((0, 0, 1.086), rot_x(31.3)):
        d.box(ORIGIN, (width, 2.782, 0.133), putty)
        d.mark((0, 0, 0.068), Y, X, 2.623, width - 0.147, panel)
        if d.lod >= 2:
            return
        for s in (-1, 1):
            d.box((0, s * 1.347, 0), (width + 0.107, 0.071, 0.216), chrome)
            d.box((s * (width * 0.5 - 0.034), 0, 0), (0.089, 2.789, 0.219), ivory)
            d.box((0, s * 0.723, -0.119), (width - 0.105, 0.083, 0.166), iron)
        count = ceil(width / 0.361)
        step = (width - 0.189) / count
        for i in range(count):
            x = step * (i - 0.5 * count + 0.5)
            d.mark((x - step * 0.5, 0, 0.072), Y, X, 2.612, 0.011, ivory)
            if d.lod:
                continue
            for j in range(6):
                color = (panel, marine_blue, marine_blue.shade(0.86), panel.shade(1.033))[(i * 13 + j * 3) % 4]
                y = (j - 2.5) * 0.436
                d.mark((x, y, 0.071), Y, X, 0.419, step - 0.021, color, 0.046)
                d.mark((x, y, 0.0728), Y, X, 0.421, 0.008, tank)
        for j in range(7):
            d.mark(
                (0, (j - 3) * 0.436, 0.073), Y, X, 0.017 if j % 3 else 0.042, width - 0.155, tank if j % 3 else chrome
            )
        d.box((0.26, 0, -0.222), (1.153, 0.732, 0.309), petrol)
        d.mark((0.27, 0, -0.381), X, Y, 0.878, 0.487, iron)
        d.mark((0.269, 0, -0.383), X, Y, 0.711, 0.074, orange)


def instruments(d):
    # Two banks of power cells lean toward the same azimuth. Low cover does
    # not block movement from either landing to the main upper walkway.
    if d.lod == 3:
        d.rod((4.736, 3.629, U), (4.736, 3.629, U + 2.982), 1.121, chalk, 5)
        for x, y, w in ((-6.247, -3.667, 4.489), (3.941, -3.542, 4.607)):
            d.box((x, y, U + 0.941), (w, 2.421, 1.68), panel)
        return
    for x, y, w in ((-6.247, -3.667, 4.489), (3.941, -3.542, 4.607)):
        with d.at((x, y, U)):
            panel_rack(d, w)
    # Miniature radome, service connection cabinet and cooling manifold.
    with d.at((4.736, 3.629, U)):
        d.column(0.0, 0.0, 0.0, 1.488, 1.074, orange)
        n = (20, 12, 8)[d.lod]
        steps = (13, 7, 5)[d.lod]
        d.collision((0, 0, 2.124), (2.191, 2.191, 2.077))
        d.lathe(
            ORIGIN,
            Z,
            [(1.253, 1.048), (1.571, 1.211), (1.914, 1.233)]
            + [
                (1.914 + 1.236 * sin(pi * 0.493 * i / steps), 1.233 * cos(pi * 0.493 * i / steps))
                for i in range(1, steps + 1)
            ],
            chalk,
            n,
            [putty, ivory] + [chalk if i != 0 else putty for i in range(steps)],
        )
        if d.lod == 2:
            return
        d.rod((0, 0, 0.074), (0, 0, 0.262), 1.132, clay, n)
        d.rod((0, 0, 1.121), (0, 0, 1.293), 1.123, steel, n)
        d.rod((0, 0, 1.759), (0, 0, 1.863), 1.244, orange, n)
        for i in range(4):
            with d.at(ORIGIN, rot_z(i * 90)):
                d.box((1.053, 0, 0.689), (0.138, 0.724, 0.421), teal)
                d.inscription((1.127, 0, 0.688), X, "WX", 0.229, chalk)
                if d.lod:
                    continue
                d.conn((0.78, 0.78, 0.074), (0.791, 0.791, 1.21), 0.074, tank)
                d.box((0.773, 0.773, 0.146), (0.224, 0.244, 0.191), iron)
                for k in (-1, 1):
                    d.mark((1.127, k * 0.262, 0.696), NY, Z, 0.074, 0.144, acid)
        if not d.lod:
            for j in range(12):
                with d.at(ORIGIN, rot_z(30 * j)):
                    trace0 = [
                        (1.246 * cos(t), 0, 1.914 + 1.248 * sin(t))
                        for t in (0.0, 0.175, 0.349, 0.524, 0.698, 0.873, 1.046, 1.222, 1.396)
                    ]
                    d.hose(trace0, 0.012, putty, 4, False)
            d.rod((0, 0, 3.134), (0, 0, 3.202), 0.174, steel, 11)
            d.rod((0, 0, 3.196), (0, 0, 3.371), 0.107, nav, 8)
    with d.at((0.272, 3.821, U), rot_z(-3.0)):
        aircon(d)
    if d.lod == 0:
        d.hose(
            [
                (-5.641, 3.786, U + 0.544),
                (-5.219, 3.786, U + 0.061),
                (-4.091, 4.016, U + 0.041),
                (-2.711, 3.786, U + 0.043),
                (-1.773, 3.884, U + 0.051),
                (-1.122, 3.873, U + 0.188),
                (-0.942, 3.844, U + 0.397),
            ],
            0.043,
            wire,
            6,
        )
        d.hose(
            [
                (3.813, 3.891, U + 0.324),
                (3.691, 3.891, U + 0.094),
                (3.391, 3.89, U + 0.064),
                (2.294, 4.321, U + 0.063),
                (1.744, 4.133, U + 0.073),
                (1.413, 4.01, U + 0.343),
            ],
            0.055,
            wire,
            5,
        )


def ocean_probe(d):
    """The profiler covers a cluster of sample bottles and the optical head."""
    d.collision((0, 0, 1.739), (2.546, 2.553, 3.478))
    n = (20, 12, 8, 6)[d.lod]
    if d.lod == 3:
        d.rod((0, 0, 0), (0, 0, 3.622), 1.284, yellow, n)
        return
    d.lathe(
        ORIGIN,
        Z,
        [
            (0.063, 0.797),
            (0.274, 1.181),
            (0.631, 1.216),
            (0.802, 1.012),
            (2.639, 1.017),
            (2.761, 1.218),
            (3.321, 1.227),
            (3.487, 1.076),
            (3.622, 0.634),
        ],
        yellow,
        n,
        [iron, safety, orange, petrol, iron, yellow, safety, orange],
    )
    if d.lod < 2:
        for i in range(12):
            with d.at(ORIGIN, rot_z(30 * i)):
                if d.lod == 0 or i % 2 == 0:
                    d.rod((1.021, 0, 0.739), (1.021, 0, 2.708), 0.154, ivory if i % 4 else steel, 7)
                if i % 2 == 0:
                    d.rod((1.263, 0, 0.183), (1.263, 0, 3.386), 0.053, steel, 6)
                if d.lod:
                    continue
                for z in (0.919, 2.41):
                    d.rod((1.02, 0, z), (1.02, 0, z + 0.161), 0.169, orange if i % 3 else teal, 7)
                d.rod((1.191, 0, 3.047), (1.246, 0, 3.047), 0.122, clay, 6)
                d.rod((1.235, 0, 3.047), (1.283, 0, 3.047), 0.078, nav if i % 3 else lamps, 7)
                if i % 3 == 0:
                    d.box((1.238, 0, 1.696), (0.153, 0.717, 0.559), orange, 0.034, clay)
                    d.mark((1.317, 0, 1.72), NY, Z, 0.639, 0.396, petrol)
                    d.inscription((1.321, 0, 1.717), X, "07", 0.248, digits)
                d.conn((1.007, 0, 3.438), (0.036, 0, 4.542), 0.043, steel)
        for z in (0.114, 0.663, 2.713, 3.421):
            for i in range(n):
                u = scale(around(i * 360 / n), 1.279)
                v = scale(around((i + 1) * 360 / n), 1.279)
                d.conn((*u[:2], z), (*v[:2], z), 0.058, steel)
    d.rod((0, 0, 3.557), (0, 0, 4.286), 0.248, tank, n)
    d.rod((0, 0, 4.263), (0, 0, 4.695), 0.179, orange, n)
    if not d.lod:
        d.rod((0, 0, 0.012), (0, 0, 0.126), 0.516, petrol, 14)
        d.rod((0, 0, 0), (0, 0, 0.018), 0.287, beacon, 12)
        for i in range(6):
            with d.at(ORIGIN, rot_z(60 * i)):
                d.rod((0.884, 0, 0.048), (0.884, 0, 0.343), 0.152, iron, 8)
                d.rod((0.884, 0, 0.018), (0.884, 0, 0.066), 0.111, acid, 8)


def winch(d):
    with d.at((-5.928, 13.483, D)):
        # Outboard sampling gantry. The machinery is entirely outboard of
        # the deck circulation lane, even where it crosses the boarding stairs.
        end = 11.445
        height = 8.361
        for sign in (-1, 1):
            with d.at(ORIGIN, (scale(X, sign), Y, Z)):
                a, b = (2.562, 0.0, 1.023), (1.27, end, height)
                k = (2.089, 2.283, 6.852)
                d.solid((2.562, 0, 0.693), (1.441, 1.476, 1.386), orange, 0.068, clay)
                d.bar(a, k, 0.431, 0.531, flare)
                d.bar(k, b, 0.379, 0.446, flare)
                d.bar(a, b, 0.446, 0.483, orange)
                if d.lod >= 2:
                    continue
                d.rod((1.874, 0.0, 1.176), (3.244, 0.0, 1.176), 0.563, iron, 10)
                d.rod((3.243, 0.0, 1.176), (3.424, 0.0, 1.176), 0.444, steel, 10)
                d.box((2.562, 0, 0.213), (1.531, 1.514, 0.421), iron)
                d.bar((2.611, 0.119, 1.094), (2.529, 1.675, 1.346), 0.443, 0.427, clay)
                d.bar((2.529, 1.675, 1.346), mix(a, b, 0.271), 0.234, 0.252, iron)
                d.bar((2.129, 1.358, 4.611), mix(a, b, 0.357), 0.217, 0.271, orange)
                # Hoist line under tension and diagonal ties.
                d.conn((2.558, -0.371, 1.254), k, 0.078, wire)
                d.conn(k, b, 0.079, wire)
                d.rod((1.833, 2.283, 6.872), (2.336, 2.283, 6.872), 0.399, clay, 9)
                d.rod((0.891, end, height), (1.686, end, height), 0.437, clay, 9)
                d.rod((1.722, 2.283, 6.872), (2.466, 2.283, 6.872), 0.209, chrome, 9)
                d.rod((0.814, end, height), (1.882, end, height), 0.193, chrome, 9)
                d.rod((1.252, end, height + 0.322), (1.252, end, height + 0.782), 0.123, nav, 7)
                for j in range(4):
                    p = mix(a, b, 0.288 + j * 0.161)
                    q = mix(k, b, 0.159 + j * 0.201)
                    d.bar(p, q, 0.149, 0.158, chalk)
                    if d.lod:
                        continue
                    d.bar(q, mix(a, b, 0.453 + j * 0.161), 0.131, 0.148, clay)
                    d.bar(mix(a, b, 0.277 + j * 0.161), mix(a, b, 0.321 + j * 0.161), 0.472, 0.515, putty)
                if d.lod:
                    continue
                d.box((2.554, -0.737, 0.833), (1.174, 0.116, 0.786), petrol, 0.027, iron)
                d.inscription((2.562, -0.798, 0.871), NY, "LIFT", 0.288, ivory)
                striped(d, (2.564, -0.799, 0.591), NX, Z, 1.121, 0.111, count=6)
                d.box((2.552, 0.752, 0.737), (1.207, 0.127, 0.612), yellow)
                d.inscription((2.562, 0.821, 0.749), Y, "07", 0.371, offblack)
                d.rod((2.121, 2.282, 7.216), (2.121, 2.282, 7.539), 0.081, tank, 6)
                d.rod((2.121, 2.282, 7.521), (2.121, 2.282, 7.724), 0.127, nav, 7)
                for j in range(8):
                    with d.at((3.429, 0, 1.176), rot_x(j * 45)):
                        d.rod((-0.013, 0.313, 0), (0.059, 0.313, 0), 0.052, tank, 6)
                d.line((1.273, end, height - 0.213), (2.172, 2.278, 6.723), 1.342, 0.038, wire, -0.402, 12)
        d.bar((-1.641, end, height), (1.641, end, height), 0.551, 0.612, orange)
        d.bar((-2.114, 2.275, 6.917), (2.114, 2.275, 6.917), 0.534, 0.585, orange)
        d.conn((0.0, end, 4.551 - D + 0.874), (0.0, end, height + 0.177), 0.113 if d.lod < 2 else 0.174, wire)
        if d.lod < 2:
            d.solid((0, 0, 0.747), (3.141, 1.243, 1.494), teal, 0.052, iron)
            d.rod((-1.693, 0.0, 1.521), (1.694, 0.0, 1.521), 0.671, offblack, 14 if not d.lod else 8)
            for x in (-1.409, 1.409):
                d.rod((x - 0.133, 0, 1.521), (x + 0.133, 0, 1.521), 0.811, orange, 11)
            d.rod((-0.383, end, height), (0.383, end, height), 0.649, yellow, 9)
            d.rod((-0.208, end, height), (0.208, end, height), 0.677, wire, 8)
            d.conn((0, -0.619, 1.652), (0, 1.647, 7.56), 0.078, wire)
            d.conn((0, 1.647, 7.56), (0, end, 9.023), 0.083, wire)
            d.rod((-0.336, 2.268, 6.958), (0.336, 2.268, 6.958), 0.771, iron, 10)
            d.inscription((0, -0.627, 0.645), NY, "WINCH", 0.385, putty, width=0.737)
            if not d.lod:
                for i in range(18):
                    x = -1.24 + 0.14 * i
                    d.rod((x, 0, 1.521), (x + 0.092, 0, 1.521), 0.716, wire if i % 3 else steel, 12, caps=False)
                for i in range(4):
                    d.mark((-0.972 + 0.634 * i, -0.628, 0.221), NX, Z, 0.361, 0.089, notice if i == 0 else safety)
                for x in (-1.03, 1.03):
                    d.conn((x, end - 0.191, height - 0.266), (x, 0.023, 1.553), 0.064, iron)
                    d.mark((x, end + 0.277, height - 0.07), X, Z, 0.857, 0.131, lamps)
                d.line(
                    (-0.114, end - 0.276, height),
                    (-0.107, end - 0.124, 4.121 - D + 0.874),
                    1.093,
                    0.041,
                    wire,
                    -0.461,
                    9,
                )
                d.guide((-3.511, -0.904, 0), (3.504, -0.904, 0), 0.122, safety)
        with d.at((0, end, 0.874 - D)):
            ocean_probe(d)


def accumulator(d, color, code):
    """Pressurized fresh-water tank on a raised pipe rack."""
    d.collision((0, 0, 1.249), (4.606, 2.044, 2.498))
    if d.lod == 3:
        d.box((0, 0, 1.182), (4.445, 2.018, 2.364), color)
        return
    n = (16, 10, 6)[d.lod]
    d.box((0, 0, 0.146), (4.628, 2.127, 0.292), clay)
    if d.lod == 2:
        d.rod((-2.294, 0, 1.453), (2.294, 0, 1.453), 1.031, color, 6)
        return
    d.lathe(
        (0, 0, 1.467),
        X,
        [
            (-2.362, 0.221),
            (-2.274, 0.543),
            (-2.045, 0.893),
            (-1.718, 1.018),
            (1.718, 1.018),
            (2.045, 0.893),
            (2.274, 0.543),
            (2.362, 0.221),
        ],
        color,
        n,
        [tank, color, putty, color, putty, color, tank],
    )
    for s in (-1, 1):
        with d.at(ORIGIN, (scale(X, s), Y, Z)):
            d.box((1.389, 0, 0.477), (0.407, 1.936, 0.712), iron)
            d.rod((1.262, 0, 1.467), (1.489, 0, 1.467), 1.055, iron, n, caps=False)
            d.rod((1.356, 0, 1.467), (1.454, 0, 1.467), 1.072, yellow, n, caps=False)
            d.rod((2.261, 0, 1.467), (2.449, 0, 1.467), 0.357, steel, n)
            if d.lod:
                continue
            d.rod((2.437, 0, 1.467), (2.497, 0, 1.467), 0.251, oxide, n)
            d.rod((2.492, 0, 1.467), (2.527, 0, 1.467), 0.157, graph, n)
            d.box((0, 0.991 * s, 0.294), (4.768, 0.163, 0.245), iron)
            d.box((0, 1.001 * s, 1.423), (1.919, 0.108, 0.657), teal, 0.027, iron)
            d.mark((0, 1.059 * s, 1.442), scale(X, s), Z, 1.823, 0.543, petrol)
            d.inscription((0, 1.062 * s, 1.453), scale(Y, s), code, 0.341, chalk, width=0.641)
            for x in (-1.411, 1.411):
                d.box((x, 0.937 * s, 0.579), (0.32, 0.147, 0.566), tank)
                for z in (0.419, 0.719):
                    d.rod((x, 1.006 * s, z), (x, 1.068 * s, z), 0.053, steel, 6)
            for j in range(8):
                with d.at((2.451, 0, 1.467), rot_x(j * 45)):
                    d.rod((-0.013, 0.307, 0), (0.053, 0.307, 0), 0.029, chrome, 6)
                d.mark((-1.974 + 0.564 * j, 0.991 * s, 0.416), Y, X, 0.116, 0.346, safety)
    if d.lod:
        return
    d.rod((0.493, 0, 2.388), (0.493, 0, 2.696), 0.311, clay, n)
    d.rod((0.493, 0, 2.671), (0.493, 0, 2.803), 0.413, iron, n)
    d.rod((0.493, 0, 2.789), (0.493, 0, 2.853), 0.317, orange, n)
    d.rod((-0.734, 0, 2.253), (-0.734, 0, 2.592), 0.176, iron, 9)
    d.rod((-0.734, 0, 2.573), (-0.734, 0, 2.817), 0.089, chrome, 7)
    d.rod((-0.734, 0, 2.796), (-0.734, 0, 2.881), 0.154, amber, 7)
    for i in range(3):
        q = (-0.734, 0, 2.863)
        d.conn(q, move(q, around(i * 120), 0.321), 0.033, orange)
    d.lathe(
        (-0.734, 0, 2.863),
        Z,
        [(-0.043, 0.327), (0.037, 0.331), (0.036, 0.278), (-0.044, 0.283), (-0.043, 0.327)],
        orange,
        12,
        caps=False,
    )
    d.hose(
        [
            (-2.38, 0, 1.483),
            (-2.581, 0, 1.483),
            (-2.697, 0, 1.356),
            (-2.701, 0, 0.269),
            (-2.507, 0, 0.116),
            (-2.237, 0, 0.097),
        ],
        0.089,
        tank,
        7,
    )
    d.hose(
        [(2.401, 0, 1.464), (2.679, 0, 1.493), (2.784, 0, 1.328), (2.654, 0.268, 0.541), (2.321, 0.384, 0.301)],
        0.078,
        wire,
        6,
    )
    d.rod((1.63, -0.71, 2.22), (-1.639, -0.71, 2.22), 0.051, chrome, 6)


def plant(d, body, num):
    """Port and starboard wave-data units behind guard hoops."""
    d.solid((0, 0, 1.268), (4.086, 1.852, 2.536), body, 0.072, iron)
    if d.lod == 3:
        return
    d.box((0, 0, 0.139), (4.218, 1.961, 0.278), iron)
    d.box((0, 0, 2.526), (4.209, 1.934, 0.147), ivory)
    for t in (1, -1):
        with d.at(ORIGIN, mirror(t)):
            d.mark((-0.53, 0.929, 1.358), X, Z, 2.749, 1.874, petrol)
            if d.lod < 2:
                d.box((1.415, 0.943, 1.428), (1.081, 0.072, 1.911), chalk)
                d.mark((1.421, 0.984, 2.106), X, Z, 0.914, 0.361, teal)
                d.inscription((1.417, 0.988, 2.113), Y, "W" + str(num), 0.248, digits, width=0.677)
                d.mark((-0.533, 0.931, 1.342), X, Z, 2.657, 1.798, blackout)
            if d.lod:
                continue
            for j in range(10):
                h = 0.521 + j * 0.174
                d.box((-0.546, 0.984, h), (2.619, 0.137, 0.077), tank, omit=(1, -1, -2))
                d.mark((-0.548, 1.054, h), X, Z, 2.594, 0.028, steel)
            for x in (-1.339, 0.255):
                d.box((x, 1.046, 1.363), (0.092, 0.077, 1.937), orange)
                for h in (0.543, 2.131):
                    d.rod((x, 1.082, h), (x, 1.126, h), 0.027, chrome, 6)
            d.mark((1.391, 0.982, 1.219), X, Z, 0.724, 0.677, petrol)
            for i in range(4):
                d.mark((1.391, 0.987, 1.018 + i * 0.144), X, Z, 0.604, 0.097, graph)
                d.mark((1.122, 0.99, 1.014 + i * 0.144), X, Z, 0.087, 0.069, acid if i > 0 else amber)
                for j in range(4):
                    d.mark((1.267 + 0.112 * j, 0.991, 1.016 + i * 0.144), X, Z, 0.041, 0.046, steel)
            d.box((1.387, 1.042, 0.679), (0.341, 0.146, 0.094), iron)
            striped(d, (0, 0.974, 2.516), X, Z, 3.719, 0.105, count=14)
            d.inscription((2.047 * t, 0, 1.43), scale(X, t), "07", 0.674, petrol, width=0.694)
            d.mark((2.048 * t, 0, 1.816), scale(NY, t), Z, 1.272, 0.104, yellow)
            for i in range(5):
                d.mark((2.056 * t, 0, 0.512 + 0.105 * i), scale(NY, t), Z, 1.193, 0.067, teal)
            for x in (-2.036, 2.019):
                d.box((x, 0.926, 1.361), (0.153, 0.166, 2.608), orange)
                d.box((x, 0.933, 0.237), (0.199, 0.206, 0.374), iron)
                d.mark((x, 1.013, 1.926), X, Z, 0.097, 0.238, acid)
    if d.lod:
        return
    for i in range(3):
        with d.at((1.286 * (i - 1), 0, 2.591)):
            d.rod((0, 0, -0.061), (0, 0, 0.107), 0.564, tank, 12)
            d.rod((0, 0, 0.089), (0, 0, 0.153), 0.523, blackout, 12)
            d.rod((0, 0, 0.142), (0, 0, 0.258), 0.107, steel, 9)
            for k in range(7):
                with d.at(ORIGIN, rot_z(k * 360 / 7)):
                    d.plate(
                        (0, 0, 0.164),
                        Y,
                        X,
                        [(-0.078, 0.062), (-0.112, 0.399), (-0.041, 0.481), (0.117, 0.451), (0.078, 0.132)],
                        bluegrey,
                    )
            for k in range(-3, 4):
                w = 0.991 * (1 - (k / 4.0) ** 2) ** 0.5
                d.conn((-w * 0.5, k * 0.12, 0.207), (w * 0.5, k * 0.12, 0.207), 0.013, iron)


def supplies(d):
    # A mix of waist and head-height cover, leaving a continuous flank route
    # at x=±15.72 and y=±11.78. Cases and housings respect the stair entries.
    for x, y, a, color, code in (
        (-12.997, 6.11, 84.0, chalk, "AQUA"),
        (11.615, -5.514, -73.0, chalk, "AQUA"),
        (23.619, -3.298, 0.0, cyan, "DEEP"),
    ):
        with d.at((x, y, D), rot_z(a)):
            accumulator(d, color, code)
    for x, y, a, color, num in ((-6.984, -10.141, 0.0, chalk, 1), (4.839, 10.183, 0.0, orange, 2)):
        with d.at((x, y, D), rot_z(a)):
            plant(d, color, num)
    if d.lod == 3:
        return
    crate(d, (12.891, 9.694, D), 12.0, plank)
    crate(d, (-11.841, -10.297, D), -4.0, teal)
    crate(d, (3.232, -9.957, D), -13.0, plank)
    crate(d, (-12.426, -3.661, D), 8.3, orange)
    crate(d, (-12.783, -3.716, D + 1.348), -3.0, putty)
    crate(d, (11.252, 3.401, D), -5.0, putty)
    crate(d, (22.621, 2.682, D), 13.0, orange)
    bundled(d, (8.469, -10.147, D), 8.2)
    bundled(d, (-11.141, 10.147, D), 19.0)
    bundled(d, (13.918, -3.614, D), 72.0)
    bundled(d, (-14.352, -4.171, D), -74.0)
    if d.lod == 2:
        return
    drum(d, (-9.137, 9.306, D))
    drum(d, (14.183, 4.079, D))
    drum(d, (25.742, 2.842, D))
    drum(d, (-4.121, -10.202, D))
    drum(d, (13.407, 12.987, D))
    if not d.lod:
        coil(d, (8.331, 10.421, D + 0.031), 0.627, 4, wire, 0.041, 0.772)
        coil(d, (25.383, -5.341, D + 0.028), 0.721, 4, plank, 0.036, 0.871)
        coil(d, (-13.784, 2.243, D + 0.024), 0.596, 3, plank, 0.039, 0.791)
        d.hose(
            [
                (8.187, 10.752, D + 0.061),
                (8.366, 9.783, D + 0.097),
                (7.653, 9.116, D + 0.087),
                (7.099, 9.317, D + 0.151),
                (6.652, 9.557, D + 0.493),
            ],
            0.046,
            wire,
            7,
        )
        d.hose(
            [
                (-3.679, -10.27, D + 0.619),
                (-3.521, -9.936, D + 0.278),
                (-3.869, -9.532, D + 0.071),
                (-4.571, -9.228, D + 0.061),
                (-5.362, -9.067, D + 0.227),
                (-5.701, -9.267, D + 0.467),
            ],
            0.055,
            wire,
            7,
        )
        d.hose(
            [
                (14.272, 3.829, D + 0.476),
                (14.692, 3.349, D + 0.163),
                (14.237, 2.892, D + 0.087),
                (13.5, 2.476, D + 0.062),
                (12.687, 2.441, D + 0.052),
                (11.74, 2.976, D + 0.193),
            ],
            0.031,
            wire,
            7,
        )


def runoff(d, p, u, max_height, hue):
    """Thin runs of oxidized paint, collected below exposed row fasteners."""
    rng = d.rng
    for j in range(3):
        h = max_height * rng.uniform(0.17, 1.0)
        w = rng.uniform(0.008, 0.028)
        dx = rng.uniform(-0.082, 0.082)
        dz = rng.uniform(-0.012, 0.013)
        q = add(p, add(scale(u, dx), scale(Z, dz)))
        d.plate(
            q,
            u,
            Z,
            [(-w, 0.0), (-0.692 * w, -h * 0.631), (-0.132 * w, -h), (0.612 * w, -h * 0.737), (w, -0.019 * h)],
            hue,
        )


def deck_wear(d):
    if d.lod:
        return
    rng = d.rng
    for sign in (-1, 1):
        with d.at(ORIGIN, mirror(sign)):
            # Exposed fastening strip and irregular streaks below metal plates.
            for j in range(8):
                x = -10.539 + j * 1.531
                d.rod((x, 14.587, D - 0.114), (x, 14.631, D - 0.114), 0.051, iron, 6)
                runoff(d, (x, 14.604, D - 0.137), X, 0.282, clay)
            for x in (-9.201, 6.801):
                for y in (0.231, -0.227):
                    runoff(d, (x + y, 5.907, D + 3.379), X, 1.249, clay)
            for x in (-16.244, -8.011, 0.089, 8.267, 16.293):
                for y in (11.98, 3.376):
                    for j in range(4):
                        w = rng.uniform(0.008, 0.027)
                        a = x + rng.uniform(-0.214, 0.437)
                        b = y + rng.uniform(-0.398, 0.438)
                        d.guide(
                            (a, b, D),
                            (a + 0.527, b + rng.uniform(-0.219, 0.03), D),
                            w,
                            tank if j % 3 else bluegrey,
                            0.00191 + j * 0.00016,
                        )
            for x in (-13.741, 4.117, 7.44, 12.493):
                for j in range(2):
                    with d.at((x + j * 0.314, 13.746, D + 0.005), rot_z(rng.uniform(-45.0, 45.0))):
                        d.plate(
                            ORIGIN, Y, X, [(-0.037, 0.137), (-0.017, -0.167), (0.028, -0.149), (0.032, 0.119)], deck
                        )
            for i in range(6):
                x = -13.319 + 5.372 * i
                d.mark((x, 12.241, D + 0.002), Y, X, 0.214, 0.367, petrol0, 0.063)
                d.mark((x, 12.241, D + 0.003), Y, X, 0.159, 0.246, iron, 0.042)
                d.mark((x, 12.241, D + 0.004), Y, X, 0.124, 0.091, blackout)
            for x in (-14.616, 14.389):
                d.guide((x, 1.129, D), (x, 2.184, D), 0.083, putty)
                d.guide((x - 1.071, 1.129, D), (x + 1.068, 1.129, D), 0.083, yellow)
                d.guide((x - 1.071, 1.292, D), (x + 1.068, 1.292, D), 0.044, yellow)
            # Diverging tread paths toward operations and the two upper stairs.
            if sign > 0:
                x, y, f = 10.832, 7.611, NX
            else:
                x, y, f = -14.633, 7.611, X
            d.inscription((x, y, D + 0.004), Z, "UP", 0.677, chalk, up=f, width=0.693)
            for j in range(2):
                at = move((x, y, D + 0.004), f, 0.531 + j * 0.289)
                d.plate(
                    at,
                    cross(Z, f),
                    f,
                    [(-0.763, -0.129), (0, 0.035), (0.763, -0.129), (0.763, 0.013), (0, 0.196), (-0.763, 0.013)],
                    safety,
                    True,
                )
            # Extend the lab thresholds out onto the galvanized deck.
            for x in (-9.417, 7.018):
                s = 1 if x > 0 else -1
                d.guide((x, 1.153, D), (x + 2.301 * s, 1.153, D), 0.112, teal, 0.004)
                for j in range(6):
                    d.mark((x + (0.216 + j * 0.361) * s, 1.025, D + 0.005), Y, X, 0.061, 0.137, ivory)
            for x in (-6.128, 3.891):
                d.mark((x, 5.441, U + 0.004), Y, X, 0.206, 1.718, bluegrey)
                d.mark((x, 5.441, U + 0.005), Y, X, 0.117, 1.564, graph)
                for j in range(7):
                    d.mark((x - 0.698 + j * 0.231, 5.441, U + 0.006), Y, X, 0.162, 0.061, tank)
            for j in range(16):
                x = -8.54 + j * 0.976
                y = 1.348 + rng.uniform(-0.036, 0.037)
                d.guide(
                    (x, y, U), (x + rng.uniform(0.04, 0.331), y - 0.048, U), rng.uniform(0.009, 0.049), putty, 0.0042
                )
            for j in range(7):
                x = 9.271 + j * 0.884
                d.mark((x, 1.379, U + 0.004), Y, X, 0.119, 0.146, deck)
    # Circular inspection hatches break up the two under-gantry service lanes.
    for x, y, z in (
        (-12.623, 1.126, D),
        (17.912, -2.116, D),
        (26.173, -0.084, D),
        (13.818, -8.334, D),
        (23.443, 3.764, U),
    ):
        with d.at((x, y, z)):
            d.rod((0, 0, 0.001), (0, 0, 0.019), 0.538, iron, 16)
            d.rod((0, 0, 0.019), (0, 0, 0.032), 0.463, grip, 16, caps=(None, grip))
            d.disc((0, 0, 0.034), 0.321, 0.362, putty, 16)
            for j in range(8):
                q = scale(around(j * 45), 0.497)
                d.rod((q[0], q[1], 0.017), (q[0], q[1], 0.036), 0.029, tank, 6, caps=(None, tank))
            d.mark((0, 0, 0.037), Y, X, 0.134, 0.429, blackout)
            d.mark((0, 0, 0.038), Y, X, 0.062, 0.374, chrome)


def treasure(d):
    # First two points are the lower deck entries used by navigation.
    for x, y in (
        (11.672, 11.902),
        (11.648, -12.631),
        (-13.762, 9.961),
        (-13.613, -9.897),
        (9.712, 9.934),
        (-2.272, -9.947),
        (-14.241, -1.611),
        (4.247, -8.207),
        (-7.811, 2.733),
        (-3.156, -3.263),
        (0.686, 3.349),
        (5.425, -2.628),
        (12.452, 1.719),
        (21.583, -1.058),
        (27.747, 2.37),
        (18.661, -5.684),
    ):
        d.drop(x, y, D)
    for x, y in (
        (-8.297, -1.652),
        (1.887, 1.867),
        (-3.116, 7.067),
        (-1.079, -7.728),
        (18.35, -3.088),
        (28.663, 2.27),
        (-33.733, -3.657),
        (-22.017, 3.544),
    ):
        d.drop(x, y, U)


def build(lod):
    d = Station(lod)
    for f in (
        piles,
        apron,
        boarding,
        flight_deck,
        upper,
        pylon,
        operations,
        consoles,
        mast,
        instruments,
        winch,
        supplies,
        deck_wear,
        treasure,
    ):
        count = len(d.f)
        f(d)
        if os.getenv("FLEET_COST"):
            print(f.__name__, len(d.f) - count, len(d.f))
    return d


def export():
    import radar

    preview = "preview" in sys.argv
    ao = int(sys.argv[1]) if len(sys.argv) > 1 else 56
    for lod in (0, 1, 2, 3):
        if "hero" in sys.argv and lod:
            continue
        suffix = f"_lod{lod}" if lod else ""
        d = build(lod)
        a, _f = d.save("fleet_station" + suffix, ao=ao, ao_strength=0.74, grade=weather, preview=preview)
        if lod == 0:
            dimensions = a[:, :3].max(axis=0) - a[:, :3].min(axis=0)
            d.manifest["size"] = [round(float(k), 3) for k in dimensions]
            output = {"fleet_station": d.manifest}
            print(" ", len(d.manifest["boxes"]), "OBBs,", len(d.manifest["loot"]), "loot positions")
        radar.build(lod).save(
            "fleet_dish" + suffix, ao=ao, ao_strength=0.74, grade=lambda a: weather(a, True), preview=preview
        )
    path = (TMP if preview else ART) / "fleet_station.json"
    tmp = path.with_suffix(".partial")
    tmp.write_text(json.dumps(output, separators=(",", ":"), allow_nan=False) + "\n")
    os.replace(tmp, path)


if __name__ == "__main__":
    export()
