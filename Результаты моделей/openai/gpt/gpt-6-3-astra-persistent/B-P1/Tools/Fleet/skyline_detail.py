"""Finish and panel-building helpers for the island SKYLINE service."""

from itertools import pairwise
from math import cos, pi, sin, tau

import numpy as np
from drydock import P, Z, add, coord, cross, light, steel, sub, unit
from wreck import Offshore

coal = P("101b20", 0.75, 0.12, tex=3)
rubber = P("252b2d", 0.73, 0.12)
grip = P("38403e", 0.82, 0.12, tex=7, freq=3.37)
basalt = P("354348", 0.58, 0.42, tex=4, freq=1.36)
frame = P("375259", 0.52, 0.47, tex=4)
loden = P("214750", 0.49, 0.31)
petrol = P("1d353e", 0.53, 0.39)
teal = P("268784", 0.47, 0.31)
aqua = P("6cb6aa", 0.42, 0.34)
orange = P("f76624", 0.42, 0.24)
hot = P("fe852d", 0.43, 0.31)
red = P("cc471e", 0.51, 0.19, tex=4, freq=1.19)
clay = P("974128", 0.66, 0.19, tex=4)
coral = P("da5223", 0.54, 0.25, tex=4)
mustard = P("efac33", 0.49, 0.22, tex=4)
yellow = P("fabc3e", 0.42, 0.18)
ivory = P("e9e5d6", 0.39, 0.24)
ceramic = P("c9d0c7", 0.47, 0.36)
ash = P("a5aca4", 0.55, 0.37, tex=4)
gray = P("6c7d7c", 0.52, 0.59, tex=4)
noir = P("2b3c44", 0.53, 0.19, tex=3)
weave = P("356367", 0.76, 0.04, tex=3, freq=3.042)
canvas = P("576865", 0.79, 0.019, tex=3, freq=2.427)
putty = P("9e9c85", 0.72, 0.04, tex=3, freq=3.152)
brushed = P("858d8b", 0.44, 0.78, tex=4)
plate = P("b6beba", 0.37, 0.72)
glazing = P("a8dadd", 0.097, 0.03, tex=5)
worn = P("aea591", 0.86, 0.02, tex=1)
earth = P("726f5f", 0.88, 0.01, tex=1)
route = P("10252e", 0.36, 0.18, 0.13, 5)
line = light("51b4b1", 0.751)
trace = light("29555d", 0.413)
inked = light("eef2d4", 1.14)
cold = light("70f1ea", 2.01)
warm = light("ffa232", 2.86)
stop = light("ff4d17", 4.0)
walk = light("6affad", 4.29)
pearl = light("ffe3b0", 4.39)
shine = light("fff0d5", 7.31)
scar = P("85462f", 0.75, 0.18, tex=4)
bronz = P("b88655", 0.47, 0.56)


def patina(a, terminal=False):
    x, y, z = a[:, :3].T.astype(float)
    up = a[:, 5]
    code = a[:, 11]
    rgb = a[:, 12:]
    painted = (code != 5) & (a[:, 10] == 0.0)
    coarse = (code == 4) | (code == 1)
    salt = 0.53 * np.cos(1.539 * x + 3.377 * y + 7.13 * z) + 0.47 * np.sin(8.15 * x - 3.13 * y + 1.411 * z)
    grain = 0.5 * np.cos(16.74 * x + 23.999 * y + 5.733 * z) + 0.5 * np.sin(11.25 * x - 25.93 * y - 32.87 * z)
    bleach = painted * (0.023 + 0.015 * salt + 0.029 * np.maximum(0.0, up))
    rgb[:] += (205.0 - rgb) * bleach[:, None]
    wear = coarse * np.clip((0.062 + 0.15 * grain + 0.212 * salt), 0.0, 0.3)
    if terminal:
        tide = np.exp(-np.maximum(0.0, z) * 2.65)
        wear += coarse * tide * 0.28
        rgb[:] *= (1.0 - 0.232 * tide * painted)[:, None]
    rgb[:] += (np.array([142.0, 76.0, 46.0]) - rgb) * wear[:, None]
    rgb[:] *= 1.0 + ((0.024 * grain + 0.028 * salt) * painted)[:, None]
    a[:, 8] = np.clip(a[:, 8] + (0.024 * grain + 0.084 * wear) * painted, 0.0, 1.0)


def around(angle):
    return cos(angle), sin(angle), 0.0


def contour(a, b, r, n, opening):
    """Positive-X rounded end. Travel CCW from the port door to starboard."""
    out = [(opening, -b)]
    for sign in (-1, 1):
        for j in range(n + 1):
            t = (sign - 1) * pi / 4 + j * pi / (2 * n)
            out.append((a - r + r * cos(t), sign * (b - r) + r * sin(t)))
    out.append((opening, b))
    return out


def shell_sections(rows, n, closed):
    rings = []
    for z, a, b, r, start in rows:
        path = contour(a, b, r, n, start)
        if closed:
            path = path + [(-x, -y) for x, y in path]
        rings.append([(x, y, z) for x, y in path])
    return rings


def sweep(d, rings, mats, closed=False, smooth=True):
    """Sweep a CCW profile in section order, including returns and internal lips."""
    count = len(rings[0])
    for i, (a, b) in enumerate(pairwise(rings)):
        mat = mats[i]
        if mat is None:
            continue
        normals = []
        end = count if closed else count - 1
        for j in range(end):
            k = (j + 1) % count
            t = add(sub(a[k], a[j]), sub(b[k], b[j]))
            s = add(sub(b[k], a[k]), sub(b[j], a[j]))
            normals.append(unit(cross(t, s)))
        for j in range(end):
            k = (j + 1) % count
            ns = None
            if smooth:
                start = normals[j] if j == 0 and not closed else unit(add(normals[j - 1], normals[j]))
                finish = normals[j] if j + 1 == end and not closed else unit(add(normals[k], normals[j]))
                ns = [start, finish, finish, start]
            d.face([a[j], a[k], b[k], b[j]], mat, normals=ns)


def badge(d, p, u, v, h, mat):
    """SKYLINE mountain line and rising sun."""
    pts = [
        (-0.995, -0.475),
        (-0.34, 0.448),
        (-0.064, 0.002),
        (0.379, 0.293),
        (0.976, -0.475),
        (0.728, -0.475),
        (0.38, 0.022),
        (0.009, -0.475),
        (-0.223, -0.475),
        (-0.101, -0.298),
        (-0.331, 0.127),
        (-0.741, -0.475),
    ]
    d.plate(p, u, v, [(x * h, y * h) for x, y in pts], mat, True)
    circle = [((0.794 + 0.162 * cos(tau * i / 10)) * h, (0.304 + 0.162 * sin(tau * i / 10)) * h) for i in range(10)]
    d.plate(p, u, v, circle, mat)


def weather_chips(d, p, u, v, w, h, count, mat=scar, r=0.023):
    for _ in range(count):
        x = d.rng.uniform(-w * 0.5, w * 0.5)
        y = d.rng.uniform(-h * 0.5, h * 0.5)
        size = r * d.rng.uniform(0.251, 1.11)
        shape = [(size * a, size * b) for a, b in ((-0.682, 0.117), (0.366, 0.281), (0.557, 0.032), (-0.024, -0.223))]
        d.plate(coord(p, u, x, v, y), u, v, shape, mat.shade(d.rng.uniform(0.792, 1.072)))


def diagonal(d, p, u, v, w, h, count, mat=yellow):
    step = w / count
    for i in range(count):
        x = step * (i - 0.5 * count)
        d.plate(
            p,
            u,
            v,
            [(x, -h * 0.5), (x + 0.54 * step, -h * 0.5), (x + 0.991 * step, h * 0.5), (x + 0.45 * step, h * 0.5)],
            mat,
        )


def stop_mark(d, p, u, v, width=1.0, height=0.08, mat=yellow):
    d.mark(p, u, v, width, height, mat)


class CableWorks(Offshore):
    def __init__(self, lod, seed=464):
        super().__init__(lod, seed)
        self.n = (4, 3, 2, 1)[lod]
        self.hero = lod == 0
        self.near = lod < 2

    def screw(self, p, n, r=0.014, material=steel):
        if self.hero:
            self.buckle(p, n, r, material)

    def stripe(self, p, n, w, h, mat, cut=0.0, up=Z):
        self.mark(p, unit(cross(n, up)), up, w, h, mat, cut)

    def stamp(self, p, n, word, h, mat=ivory, up=Z, **kw):
        self.inscription(p, n, word, h, mat, up, **kw)
