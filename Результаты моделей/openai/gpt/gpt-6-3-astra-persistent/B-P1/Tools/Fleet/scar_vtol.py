"""KITE 11. The lift ducts have scissored into the ground, peeling the flight deck."""

import itertools
from math import cos, radians, sin, tau

import kite as live
import numpy as np
from drydock import (
    NX,
    NY,
    ORIGIN,
    X,
    Y,
    Z,
    coord,
    corner_rect,
    mix,
    move,
    rot_x,
    rot_y,
    rot_z,
    scale,
    unit,
)
from scar_detail import (
    Hulk,
    amber,
    basalt,
    bluish,
    cast,
    ceramic,
    coal,
    copper,
    crazed,
    exposed,
    fiber,
    forge,
    frost,
    galv,
    gold,
    husk,
    leather,
    metal,
    mirrored,
    paper,
    patina,
    pitch,
    rubber,
    rust,
    shade,
    soot,
    steelblue,
    straw,
    sun,
    titanium,
)


def spindle(d, s):
    if d.far:
        d.rod((0.0, 0.0, -0.241), (0.0, 0.0, 0.163), 0.248, cast, 6)
        return
    n = (21, 11, 7)[d.lod]
    if d.near:
        flange = [
            (-0.429, 0.204),
            (-0.311, 0.331),
            (-0.193, 0.349),
            (-0.128, 0.237),
            (-0.057, 0.207),
            (0.041, 0.278),
            (0.132, 0.189),
            (0.161, 0.119),
        ]
        d.lathe(ORIGIN, Z, flange, cast, n, [pitch, cast, metal, soot, basalt, gold if s == 1 else metal, straw], True)
    else:
        d.lathe(ORIGIN, Z, [(-0.411, 0.226), (-0.168, 0.352), (0.117, 0.216)], cast, n, [pitch, straw])
    if not d.hero:
        return
    d.rod((0.0, 0.0, 0.144), (0.0, 0.0, 0.199), 0.122, soot, 16, 0.014, galv)
    if s == 1:
        d.rod((0.0, 0.0, 0.184), (0.0, 0.0, 0.222), 0.073, cast, 6)
        d.mark((0.0, 0.0, 0.226), Y, X, 0.089, 0.043, gold)
    else:
        d.rod((0.0, 0.0, 0.197), (0.017, 0.041, 0.271), 0.052, titanium, 7, 0.009, galv)
        d.tube((0.0, 0.0, 0.214), (-0.154, 0.288, 0.169), 0.019, metal, n=5)
    for i in range(7):
        a = tau * i / 7.0
        d.pin((0.153 * cos(a), 0.153 * sin(a), 0.151), Z, 0.018, cast)


def fanblade(d, length, bend, breakage=0.0, piece=False):
    # The outer foot of the paddle curls backward when it hits the casing.
    knots = [
        (0.143, -0.05, -0.089, 0.061),
        (0.324, -0.049, -0.037, 0.091),
        (0.711, -0.159, 0.006, 0.105),
        (1.109, -0.159, -0.008, 0.109),
        (1.392, -0.085, -0.021, 0.069),
    ]
    verts = []
    for x, y, z, r in knots:
        t = min(1.0, x / length)
        if x > length:
            y, z, r = (np.interp(length, [k[0] for k in knots], [k[j] for k in knots]) for j in (1, 2, 3))
        x = min(x, length)
        z += bend * t * t
        y += 0.112 * t**3 * (1.0 if bend > 0.0 else -0.83)
        a = (x + 0.029 * t, y - r, z + 0.022 + 0.031 * t)
        b = (x - 0.024 * t, y + r, z - 0.035)
        verts.append((a, b))
        if x >= length - 0.004:
            break
    if len(verts) > 3 and d.lod == 1 and not piece:
        verts = verts[::2] + ([verts[-1]] if len(verts) % 2 == 0 else [])
    if d.lod >= 2:
        verts = verts if piece else [verts[0], verts[-1]]
    if d.far:
        (a, b), (c, e) = verts
        d.face((a, b, e, c), basalt, Z)
        return
    left, right = map(list, zip(*verts))
    d.sheet(
        left,
        right,
        Z,
        lambda i: patina if breakage and i == len(verts) - 2 else steelblue,
        edge=exposed if breakage else metal,
        back=soot,
        thickness=0.038,
        chips=d.hero,
    )
    if not d.hero:
        return
    a, b = verts[-1]
    if breakage:
        c, e = move(a, X, 0.096), coord(b, X, breakage, Z, 0.046)
        d.split(a, b, c, e, Z, fiber, 0.068, 0.025, 5, 0.026)
    elif length > 1.122:
        a0, b0 = verts[-2]
        p, q = move(mix(a, a0, 0.081), Z, 0.004), move(mix(b, b0, 0.081), Z, 0.004)
        t, u = move(mix(a, a0, 0.281), Z, 0.007), move(mix(b, b0, 0.281), Z, 0.007)
        d.face((p, q, u, t), straw, Z)
    d.tube((0.169, -0.044, -0.086), (0.361, -0.07, -0.04), 0.058, metal, n=6)


def ring_section(d, begin, end, segments, fragment=False):
    """The cutout ends and hollow collar remain visible at ground level."""
    profile = [
        (1.48, -0.325),
        (1.598, -0.162),
        (1.614, 0.064),
        (1.561, 0.176),
        (1.494, 0.209),
        (1.434, 0.169),
        (1.404, 0.031),
        (1.422, -0.233),
    ]
    coats = [forge, basalt, steelblue, gold, straw, metal, soot, pitch]
    if d.lod == 1:
        idx = [0, 1, 3, 5, 7]
        coats = [cast, steelblue, gold, soot, pitch]
    elif d.lod == 2:
        idx = [0, 2, 5]
        coats = [steelblue, gold, cast]
    elif d.far:
        idx = [0, 2, 5]
        coats = [cast, straw, pitch]
    else:
        idx = list(range(len(profile)))
    pts = [profile[i] for i in idx]
    slices = []
    for a in np.linspace(begin, end, segments + 1):
        rad = radians(a)
        slices.append([(r * cos(rad), r * sin(rad), h) for r, h in pts])
    for i, (l, r) in enumerate(itertools.pairwise(slices)):
        rad = radians(begin + (i + 0.5) * (end - begin) / segments)
        for j, (lr, lh) in enumerate(pts):
            k = (j + 1) % len(pts)
            rr, rh = pts[k]
            normal = (cos(rad) * (rh - lh), sin(rad) * (rh - lh), lr - rr)
            color = coats[j]
            if j == 3 and d.hero and i % 9 in (0, 1):
                color = cast
            if j == 1 and d.hero and i % 6 == 0:
                color = metal
            d.face((l[j], l[k], r[k], r[j]), color, normal)
        if d.hero and i % 5 != 1:
            with d.at(ORIGIN, rot_z(np.degrees(rad))):
                w = 1.49 * radians((end - begin) / segments)
                d.mark((1.496, 0.0, 0.209), X, NY, 0.071, w * 0.692, straw if i % 4 == 0 else pitch, 0.008)
    for j, a in enumerate((begin, end)):
        n = NY if j == 0 else Y
        sign = -1.0 if j == 0 else 1.0
        with d.at(ORIGIN, rot_z(a)):
            d.face([(u, 0.0, v) for u, v in pts], husk, n)
            if not d.near:
                continue
            d.mark((1.505, sign * 0.002, -0.027), scale(X, sign), Z, 0.139, 0.31, coal, 0.041)
            if not d.hero:
                continue
            for z in (-0.141, -0.021, 0.086):
                d.mark((1.504, sign * 0.005, z), scale(X, sign), Z, 0.124, 0.021, titanium)
            d.split(
                (1.569, 0.0, 0.138),
                (1.585, 0.0, -0.139),
                (1.644, sign * 0.097, 0.184),
                (1.731, sign * 0.133, -0.118),
                X,
                bluish,
                0.074,
                0.042,
                6,
                0.019,
            )
            d.rope(
                [
                    (1.503, 0.0, -0.098),
                    (1.515, sign * 0.14, -0.114),
                    (1.479, sign * 0.253, -0.219),
                    (1.416, sign * 0.243, -0.371),
                ],
                0.019,
                copper,
            )
            d.rope(
                [
                    (1.522, 0.0, 0.071),
                    (1.49, 0.14 * sign, 0.122),
                    (1.378, 0.22 * sign, 0.175),
                    (1.311, 0.233 * sign, 0.221),
                    (1.216, 0.211 * sign, 0.287),
                ],
                0.015,
                rubber,
            )
    if not d.hero:
        return
    for a in range(int(begin + 12.0), int(end - 10.0), 43 if not fragment else 23):
        with d.at(ORIGIN, rot_z(a)):
            d.box((1.529, 0.0, 0.164), (0.231, 0.104, 0.124), pitch)
            d.box((1.614, 0.0, 0.042), (0.077, 0.127, 0.267), cast)
            d.pin((1.545, 0.0, 0.222), Z, 0.032)
            d.mark((1.655, 0.0, 0.014), NY, Z, 0.082, 0.054, straw, 0.007)


def shroud_plate(d, s):
    # Carrier number and running light housings visible on the two outer rims.
    if d.far:
        return
    for a in (0.0, 180.0):
        if a == 0.0 and s == -1:
            continue
        with d.at(ORIGIN, rot_z(a)):
            d.cut((1.573, 0.0, -0.068), (0.291, 0.814, 0.411), basalt, 0.049, metal)
            if not d.near:
                continue
            d.cut((1.58, 0.0, 0.139), (0.237, 0.604, 0.169), straw, 0.037, gold)
            d.mark((1.587, 0.0, 0.227), Y, X, 0.407, 0.082, cast, 0.023)
            d.mark((1.722, 0.0, -0.04), NY, Z, 0.627, 0.171, soot, 0.036)
            d.mark((1.723, 0.0, -0.041), NY, Z, 0.507, 0.097, crazed, 0.015)
            if d.hero:
                for t in range(7):
                    y = 0.092 * (t - 3)
                    d.mark((1.727, y, -0.041), NY, Z, 0.017, 0.127, soot)
                for t in (-1, 1):
                    d.box((1.672, t * 0.341, -0.066), (0.129, 0.092, 0.271), forge)
                    d.pin((1.737, t * 0.341, 0.021), X, 0.025, metal)
                    d.pin((1.737, t * 0.341, -0.151), X, 0.025, metal)
    if d.lod > 1:
        return
    with d.at(ORIGIN, rot_z(129.0 if s < 0 else 39.0)):
        d.cut((1.616, 0.0, 0.0), (0.143, 0.516, 0.293), cast, 0.026, galv)
        d.mark((1.692, 0.0, 0.0), NY, Z, 0.438, 0.236, pitch, 0.02)
        d.stamp((1.698, 0.0, 0.0), X, "11", 0.145, paper, slant=0.122)


def duct(d, s):
    ring = Hulk(d.lod, 334 + s)
    spindle(ring, s)
    gap = (107.0, 372.0) if s < 0 else (93.0, 418.0)
    ring_section(ring, *gap, (37, 22, 16, 12)[d.lod])
    shroud_plate(ring, s)
    if d.far:
        ring.box((-1.564, 0.0, -0.013), (0.284, 0.791, 0.418), cast)
        if s > 0:
            ring.box((1.564, 0.0, -0.013), (0.284, 0.791, 0.418), cast)
    # Distorted braces below the impeller. A snapped strut still props up
    # one exposed blade on the low side of the torn duct.
    if s < 0:
        tethers = [
            ((0.124, 0.016, -0.181), (0.966, 0.168, -0.057), (1.445, 0.267, -0.221)),
            ((-0.041, 0.179, -0.167), (-0.311, 0.81, -0.079), (-0.489, 1.39, -0.221)),
            ((0.589, 0.116, -0.081), (0.946, 0.692, 0.016), (0.839, 0.989, 0.084)),
        ]
    else:
        tethers = [
            ((-0.181, 0.116, -0.16), (-0.764, 0.611, -0.053), (-1.184, 0.91, -0.188)),
            ((-0.186, 0.014, -0.163), (-0.941, -0.052, -0.066), (-1.496, -0.091, -0.259)),
        ]
    for a, b, c in tethers:
        if d.far:
            ring.bar(a, c, 0.101, 0.091, cast)
            continue
        ring.bar(a, b, 0.119, 0.084, cast)
        ring.bar(b, c, 0.096, 0.073, forge)
        if d.hero:
            ring.tube(move(b, Z, -0.049), move(b, Z, 0.061), 0.073, cast, galv, n=8)
            ring.pin(move(b, Z, 0.062), Z, 0.036, metal)
            ring.rope(
                [a, move(mix(a, b, 0.647), Z, 0.036), move(b, Y, -0.076), move(mix(b, c, 0.445), Y, -0.049), c],
                0.019,
                n=5,
            )
    for j in range(3):
        with ring.at(ORIGIN, rot_z(90.0 + j * 120.0)):
            if j == 0 and s < 0:
                if d.near:
                    ring.bar((0.204, 0.0, -0.321), (0.769, 0.123, -0.372), 0.129, 0.097, cast)
                continue
            ring.bar((0.217, 0.0, -0.331), (1.511, 0.0, -0.219), 0.122, 0.113, cast)
            if d.hero:
                ring.bar((0.248, 0.021, -0.389), (1.443, 0.019, -0.281), 0.042, 0.031, straw)
                ring.rod((0.268, -0.067, -0.343), (1.476, -0.047, -0.217), 0.019, metal, 6)
    if s > 0:
        lengths = [1.392, 0.717, 1.392, 0.536, 1.392, 1.392, 1.343]
        bends = [-0.121, 0.137, 0.054, -0.179, 0.092, 0.137, -0.047]
    else:
        lengths = [0.361, 0.496, 0.0, 1.392, 1.392, 0.683, 1.392]
        bends = [-0.109, 0.086, 0.0, 0.083, -0.093, 0.138, -0.121]
    for j, (extent, bow) in enumerate(zip(lengths, bends)):
        if extent < 0.01:
            continue
        with ring.at(ORIGIN, rot_z(j * 360.0 / 7.0 + (14.0 if s > 0 else 27.0))):
            fanblade(ring, extent, bow, 0.154 if extent < 1.104 else 0.0)

    def crumple(x, y, z):
        if s > 0:
            drop = np.exp(-(((x - 1.128) / 0.516) ** 2) - ((y - 0.282) / 0.456) ** 2)
            roll = 0.236 - 0.043 * x - 0.121 * y + 0.081 * np.sin(x * 2.15 - y * 1.019)
            return x * 0.912 + 0.064 * y - 0.073 * drop, 0.927 * y + 0.162 * drop, roll + 0.693 * z - 0.143 * drop
        hit = np.exp(-(((x + 0.139) / 0.717) ** 2) - ((y - 1.316) / 0.927) ** 2)
        return (
            x * 0.894 + 0.125 * y + 0.069 * hit,
            0.913 * y - 0.21 * hit,
            0.233 + 0.064 * x - 0.045 * y + 0.61 * z + 0.116 * hit + 0.037 * np.sin(x * 3.1),
        )

    with d.at((-0.064 if s < 0 else 0.163, 2.822 if s < 0 else 2.834, 0.0), rot_z(-7.0 if s < 0 else 4.0)):
        d.include(ring, crumple)


def ring(lod):
    d = Hulk(lod, 192)
    with d.at((0.0, -3.05, 1.89), mirrored(-1)):
        ring_section(d, 20.0, 84.0, (14, 7, 5)[lod], True)
        if lod > 0:
            for a, s in ((20.0, -1.0), (84.0, 1.0)):
                with d.at(ORIGIN, rot_z(a)):
                    d.bar((1.503, 0.0, -0.088), (1.47, s * 0.197, -0.217), 0.037, 0.041, copper)
                    d.bar((1.47, s * 0.197, -0.217), (1.415, s * 0.243, -0.371), 0.039, 0.037, copper)
                    d.bar((1.522, 0.0, 0.071), (1.361, 0.213 * s, 0.188), 0.033, 0.032, rubber)
                    d.bar((1.361, 0.213 * s, 0.188), (1.216, 0.211 * s, 0.287), 0.031, 0.033, rubber)
                    d.bar((1.565, 0.0, 0.003), (1.678, 0.119 * s, 0.019), 0.117, 0.287, bluish)
        with d.at(ORIGIN, rot_z(52.0)):
            d.cut((1.579, 0.0, -0.077), (0.236, 0.547, 0.271), straw, 0.022, gold)
            d.mark((1.702, 0.0, -0.07), NY, Z, 0.456, 0.167, soot, 0.026)
            d.mark((1.707, 0.0, -0.07), NY, Z, 0.37, 0.092, crazed, 0.016)
            if lod == 0:
                for i in range(5):
                    d.mark((1.711, 0.083 * (i - 2), -0.07), NY, Z, 0.021, 0.113, cast)
                d.rope(
                    [
                        (1.612, 0.0, -0.106),
                        (1.533, 0.016, -0.271),
                        (1.38, 0.262, -0.416),
                        (1.217, 0.202, -0.481),
                        (1.04, -0.131, -0.318),
                    ],
                    0.021,
                    soot,
                )
            else:
                d.bar((1.561, 0.0, -0.162), (1.38, 0.262, -0.416), 0.036, 0.037, soot)
                d.bar((1.38, 0.262, -0.416), (1.217, 0.202, -0.481), 0.041, 0.036, soot)
                d.bar((1.217, 0.202, -0.481), (1.04, -0.131, -0.318), 0.037, 0.039, soot)
    d.distort(
        lambda x, y, z: (
            x + 0.083 * (y + 4.0) ** 2,
            y + 0.115 * (x - 0.85) ** 2,
            z + 0.24 * (y + 4.0) ** 2 - 0.18 * (x - 1.0),
        )
    )
    d.burn((1.353, -3.611, 1.991), (0.491, 0.321, 0.63))
    return d


def blade(lod):
    d = Hulk(lod, 222)
    with d.at((0.0, -3.05, 1.89), rot_z(-121.0)):
        fanblade(d, 1.384, -0.179, piece=True)
        d.tube((0.116, -0.061, -0.078), (0.363, -0.074, -0.039), 0.072, cast, metal, n=d.n)
        if d.near:
            d.tube((0.137, -0.131, -0.11), (0.163, 0.029, -0.06), 0.068, metal, n=d.n)
            d.tube((0.138, -0.149, -0.111), (0.136, -0.131, -0.102), 0.048, titanium, n=d.n)
            d.split(
                (0.146, -0.129, -0.097),
                (0.163, 0.0, -0.043),
                (0.073, -0.16, -0.117),
                (0.031, 0.001, -0.059),
                Z,
                steelblue,
                0.056,
                0.021,
                4,
                0.034,
            )
        else:
            d.bar((0.137, -0.138, -0.11), (0.163, 0.029, -0.06), 0.099, 0.098, metal)
        if d.hero:
            d.pin((0.193, -0.061, -0.008), Z, 0.032, galv)
            d.tube((0.156, -0.072, -0.021), (0.131, -0.109, 0.011), 0.033, metal, n=7)
            d.rope(
                [(0.361, -0.008, -0.019), (0.463, 0.009, -0.082), (0.497, -0.019, -0.109), (0.621, -0.122, -0.158)],
                0.011,
                copper,
                n=5,
            )
    d.burn((-0.167, -3.198, 1.83), (0.516, 0.367, 0.539))
    return d


def core(d):
    # Eight cross-sections bend out of true around the broken keel.
    stations = [
        (-3.41, 0.462, 0.218, 0.818, -0.231, 0.037),
        (-3.097, 0.704, 0.123, 0.952, -0.166, 0.027),
        (-2.514, 0.897, 0.057, 1.067, -0.082, 0.069),
        (-1.718, 1.004, 0.016, 1.122, 0.027, -0.004),
        (-0.809, 1.112, -0.071, 1.213, 0.071, -0.116),
        (0.223, 1.056, -0.014, 1.181, 0.037, -0.075),
        (0.88, 0.975, 0.006, 1.056, -0.089, 0.087),
        (1.185, 0.795, 0.041, 0.908, -0.108, 0.073),
    ]
    chin = [
        (0.804, 0.87, -0.037, 0.622, -0.081, 0.002),
        (1.208, 0.905, -0.044, 0.537, -0.076, 0.016),
        (2.126, 0.878, -0.012, 0.447, -0.071, -0.004),
        (2.739, 0.791, 0.0, 0.389, 0.036, 0.027),
        (3.256, 0.59, -0.068, 0.357, 0.136, -0.061),
        (3.616, 0.377, 0.126, 0.404, 0.18, -0.082),
        (3.761, 0.257, 0.197, 0.379, 0.223, 0.071),
    ]

    def cut(rows):
        if not d.near:
            rows = rows[::2] + ([rows[-1]] if len(rows) % 2 == 0 else [])
        if d.far:
            rows = rows[::2] + ([rows[-1]] if len(rows) % 2 == 0 else [])
        if d.far:
            idx = (0, 1, 4, 6, 9, 10)
        elif d.lod == 2:
            idx = (0, 1, 3, 4, 6, 9, 10, 12)
        else:
            idx = range(14)
        return [
            [(x + c * y, y + u, z + c * y) for j, (x, y, z) in enumerate(live.bodyring(x, w, b, h)) if j in idx]
            for x, w, b, h, u, c in rows
        ], idx

    rings, indices = cut(stations)
    d.loft(
        rings,
        steelblue,
        lambda i, j: ceramic if indices[j] in (4, 10) else (basalt if indices[j] in (8, 9, 5, 3) else cast),
        caps=(basalt, soot),
        smooth=d.near,
    )
    rings, indices = cut(chin)
    d.loft(
        rings,
        basalt,
        lambda i, j: gold if indices[j] in (4, 10) else cast if indices[j] in (3, 11) else steelblue,
        caps=(soot, cast),
        smooth=d.near,
    )
    if d.far:
        return
    # Wavy pressure bulkhead and twin vents at the rear.
    with d.at((-3.394, -0.227, 0.552), rot_x(-4.0)):
        d.prism(ORIGIN, Y, Z, corner_rect(0.581, 0.297, 0.114), 0.182, forge, 0.029 if d.hero else 0.0, galv)
        for t in (-1, 1):
            d.prism(
                (-0.082, t * 0.247, 0.021),
                Y,
                Z,
                corner_rect(0.213, 0.184, 0.078),
                0.182,
                pitch,
                0.018 if d.hero else 0.0,
                metal,
            )
            if not d.near:
                continue
            d.mark((-0.177, t * 0.247, 0.021), Y, Z, 0.327, 0.256, cast, 0.056)
            d.mark((-0.18, t * 0.247, 0.021), Y, Z, 0.29, 0.198, coal, 0.041)
            if not d.hero:
                continue
            for z in (-0.058, 0.002, 0.071):
                d.bar((-0.183, t * 0.247 - 0.142, 0.032 + z), (-0.21, t * 0.247 + 0.134, z), 0.023, 0.014, metal)
            for h in (-0.102, 0.123):
                d.pin((-0.174, t * 0.417, h), NX, 0.017, galv)
        if d.hero:
            d.rod((0.0, 0.0, 0.243), (0.0, 0.0, 0.367), 0.094, soot, 12, 0.013, cast)
            d.rod((0.0, 0.0, 0.334), (0.0, 0.0, 0.419), 0.071, crazed, 12, 0.022, frost)
    if not d.near:
        return
    d.bar((-3.154, -0.715, 0.689), (-2.158, -0.836, 0.367), 0.108, 0.131, metal)
    d.bar((-2.158, -0.836, 0.367), (-1.408, -0.998, 0.149), 0.093, 0.138, metal)
    for s in (-1, 1):
        with d.at(ORIGIN, mirrored(s)):
            # Flattened runners are visible through the ruptured fan disks.
            d.tube((-1.876, 0.951, 0.189), (0.512, 1.104, 0.117), 0.081, cast, n=6)
            d.tube((0.512, 1.104, 0.117), (1.292, 1.016, 0.031), 0.073, cast, n=6)
            d.tube((1.292, 1.016, 0.031), (1.733, 1.263, 0.188), 0.071, metal, n=6)
            if d.hero:
                d.tube((-1.706, 0.901, 0.071), (-1.326, 1.104, 0.226), 0.093, forge, galv, n=8)
                d.tube((-1.441, 1.044, 0.062), (-0.157, 1.161, 0.052), 0.03, titanium, n=6)


def dorsal(d):
    if d.far:
        d.bar((-2.814, -0.073, 0.972), (0.43, 0.076, 1.149), 0.994, 0.329, cast)
        return
    base = [
        (-2.956, -0.466, 0.936),
        (-2.18, -0.617, 1.081),
        (-1.19, -0.683, 1.16),
        (-0.13, -0.637, 1.146),
        (0.54, -0.701, 1.087),
        (1.032, -0.508, 0.927),
    ]
    rail = [
        (-2.853, -0.397, 1.094),
        (-2.12, -0.57, 1.215),
        (-1.121, -0.589, 1.292),
        (-0.116, -0.587, 1.357),
        (0.589, -0.722, 1.236),
        (0.993, -0.516, 1.138),
    ]
    d.sheet(base, rail, NY, gold, metal, soot, 0.043)
    right0 = [
        (-2.921, 0.334, 0.818),
        (-2.193, 0.64, 0.936),
        (-1.047, 0.75, 1.022),
        (0.013, 0.671, 0.913),
        (0.531, 0.722, 0.874),
        (0.911, 0.54, 0.772),
    ]
    right1 = [
        (-2.842, 0.286, 1.015),
        (-2.118, 0.607, 1.149),
        (-1.032, 0.677, 1.197),
        (0.003, 0.731, 1.236),
        (0.561, 0.811, 1.123),
        (0.911, 0.519, 1.032),
    ]
    d.sheet(right0, right1, Y, straw, cast, soot, 0.049)
    d.sheet(rail[:3], right1[:3], Z, cast, titanium, basalt, 0.051)
    # Bent radiator fixed to the front of the dorsal jacket. Numbering survives.
    with d.at((-0.752, -0.073, 1.294), rot_x(-5.4)), d.at(ORIGIN, rot_y(-4.8)):
        d.cut(ORIGIN, (1.631, 1.029, 0.13), steelblue, 0.056, forge)
        d.mark((0.127, 0.0, 0.067), Y, X, 0.891, 1.207, basalt, 0.083)
        d.label((0.369, 0.0, 0.073), Y, X, "11", 0.474, paper, width=0.632, slant=0.141)
        d.logo((-0.221, 0.0, 0.073), Y, X, 0.229, gold)
        if d.near:
            for s in (-1, 1):
                d.box((-0.01, 0.499 * s, 0.07), (1.463, 0.058, 0.07), forge)
                for x in (-0.719, 0.721):
                    d.pin((x, 0.491 * s, 0.106), Z, 0.021)
            d.scratches((0.217, 0.006, 0.076), Y, X, 0.751, 1.074, 26, 0.046)
    if not d.near:
        return
    with d.at((-2.134, 0.024, 1.181), rot_y(-6.0)):
        d.cut(ORIGIN, (0.913, 0.787, 0.214), pitch, 0.041, metal)
        d.mark((0.0, 0.0, 0.111), Y, X, 0.691, 0.751, soot, 0.047)
        for j in range(7):
            x = -0.311 + 0.104 * j
            d.bar((x, -0.317, 0.127), (x + 0.019, 0.285, 0.128 + 0.025 * sin(j)), 0.051, 0.053, cast)
    # Torn top shroud and the sintered power cells beneath it.
    d.split(
        (-0.006, 0.67, 1.159),
        (0.807, 0.669, 1.093),
        (0.221, 0.456, 1.469),
        (0.812, 0.391, 1.278),
        Z,
        ceramic,
        0.126,
        0.061,
        7,
        0.034,
        exposed,
    )
    d.split(
        (0.213, -0.648, 1.306),
        (0.976, -0.519, 1.127),
        (0.254, -0.364, 1.464),
        (0.931, -0.304, 1.311),
        Z,
        forge,
        0.079,
        0.053,
        6,
        0.037,
    )
    for y in (-0.231, -0.069, 0.093, 0.255):
        d.tube((-0.272, y, 1.142), (0.83, y - 0.087, 1.172), 0.074, cast if y < 0 else copper, n=8)
        d.tube((0.219, y - 0.043, 1.154), (0.41, y - 0.062, 1.16), 0.081, rubber, n=7)
    d.rope(
        [
            (-0.207, -0.028, 1.199),
            (0.316, 0.053, 1.298),
            (0.611, 0.179, 1.43),
            (0.844, 0.171, 1.372),
            (1.039, 0.044, 1.177),
            (1.054, 0.031, 0.943),
        ],
        0.044,
        soot,
    )
    d.rope(
        [
            (-0.143, 0.127, 1.218),
            (0.342, 0.202, 1.27),
            (0.646, 0.263, 1.331),
            (0.822, 0.212, 1.321),
            (1.096, 0.154, 1.167),
            (1.192, 0.312, 0.92),
        ],
        0.027,
        copper,
    )
    if not d.hero:
        return
    with d.at((-2.77, -0.032, 1.084), rot_y(-8.0)):
        d.cut(ORIGIN, (0.317, 0.551, 0.172), forge, 0.041, metal)
        d.mark((0.0, 0.0, 0.089), Y, X, 0.464, 0.243, pitch, 0.019)
        for i in range(6):
            d.mark((-0.097 + 0.039 * i, 0.0, 0.092), Y, X, 0.407, 0.013, metal)
    d.tube((-1.974, 0.348, 1.148), (-2.406, 0.729, 1.329), 0.047, cast, metal, n=6)
    d.tube((-2.406, 0.729, 1.329), (-2.853, 0.984, 1.078), 0.036, cast, n=6)


def tail(d, s):
    if s > 0:
        lower = [
            (-2.668, 0.463, 0.78, 1.419, 0.28),
            (-2.983, 1.041, 0.769, 1.518, 0.197),
            (-3.161, 1.461, 0.56, 1.081, 0.162),
            (-3.212, 1.609, 0.38, 0.819, 0.104),
        ]
        flap = [
            (-2.916, 1.103, 0.81, 1.623),
            (-3.128, 1.323, 1.079, 1.416),
            (-3.287, 1.535, 1.441, 1.031),
            (-3.383, 1.619, 1.623, 0.958),
        ]
    else:
        lower = [
            (-2.678, 0.534, 0.699, 1.488, 0.208),
            (-2.921, 1.201, 0.43, 1.414, 0.247),
            (-2.704, 1.659, 0.12, 1.161, 0.13),
        ]
        flap = [(-2.946, 1.141, 0.387, 1.519), (-3.084, 1.338, 0.718, 1.397), (-3.229, 1.433, 0.818, 1.21)]
    if not d.near:
        lower = lower[:: len(lower) - 1]
    d.loft([live.wing(a) for a in lower], steelblue, [cast, steelblue, straw], caps=(cast, metal))
    a = [(x - 0.493 * w, y, z) for x, y, z, w in flap]
    b = [(x + 0.498 * w, y, z) for x, y, z, w in flap]
    if d.far:
        d.face((a[0], a[-1], b[-1], b[0]), cast, Y)
        d.face((a[0], a[-1], b[-1], b[0]), cast, NY)
        return
    d.sheet(a, b, unit((0.0, 0.873, -0.489)), lambda j: gold if s > 0 and j == 2 else steelblue, metal, basalt, 0.106)
    if s > 0:
        d.tube(a[0], a[2], 0.053, metal, n=6)
        d.tube(b[0], b[1], 0.047, cast, n=6)
        # Plane of the inboard tail stripe between the lower two buckled ribs.
        u = X
        v = unit((0.0, flap[2][1] - flap[1][1], flap[2][2] - flap[1][2]))
        if d.near:
            d.label((-3.231, 1.442, 1.254), u, v, "11", 0.269, paper, width=0.617, slant=0.117)
            d.mark((-3.133, 1.284, 0.994), u, v, 0.841, 0.051, rust)
            d.tube((-3.817, 1.626, 1.623), (-3.519, 1.626, 1.623), 0.041, crazed, n=8)
            d.rope(
                [(-2.069, 0.711, 0.919), (-2.337, 0.918, 1.068), (-2.646, 1.207, 0.867), (-2.962, 1.159, 0.771)],
                0.042,
                cast,
            )
    elif d.near:
        d.split(
            a[-1], b[-1], (-3.791, 1.417, 0.947), (-2.641, 1.251, 1.116), Y, basalt, 0.141, 0.096, 9, 0.047, exposed
        )
        d.tube(a[0], (-3.832, 1.521, 1.036), 0.041, titanium, n=6)
        d.tube((-3.832, 1.521, 1.036), (-3.704, 1.612, 1.257), 0.024, metal, n=6)
        d.rope(
            [
                (-2.511, 1.328, 0.574),
                (-2.668, 1.382, 0.929),
                (-2.686, 1.569, 0.782),
                (-2.519, 1.655, 0.452),
                (-2.623, 1.651, 0.27),
            ],
            0.026,
            pitch,
        )
    if d.hero:
        d.pin(move(a[1], Y, 0.03), Y, 0.037, metal)
        d.tube((-2.273, 0.813, 0.731), (-2.716, 1.48, 0.41 if s > 0 else 0.19), 0.061, cast, galv, n=7)


def bridge(d, s):
    # The pylon is split at the torque collar, still tethered by the loom.
    pts = [(-1.814, 0.479), (-1.49, 0.21), (0.612, 0.171), (1.113, 0.42), (0.839, 0.876), (-1.396, 0.943)]
    if d.far:
        d.bar((-1.934, 1.016, 0.512), (1.209, 1.073, 0.436), 0.292, 0.531, cast)
    else:
        d.prism((0.0, 0.993, 0.0), X, Z, pts, 0.321, cast, 0.043 if d.hero else 0.0, metal)
        d.plate(
            (0.0, 1.158, 0.0),
            X,
            Z,
            [(-1.715, 0.503), (-1.427, 0.277), (-0.356, 0.291), (-0.492, 0.829), (-1.407, 0.862)],
            gold,
        )
        if d.near:
            d.stamp((-1.083, 1.163, 0.574), Y, "KITE", 0.239, basalt, width=0.636, slant=0.141)
            d.logo((-1.069, 1.168, 0.371), X, Z, 0.086, basalt)
            d.cut((-0.014, 1.191, 0.611), (0.741, 0.181, 0.367), pitch, 0.051, metal)
            d.mark((-0.014, 1.286, 0.616), X, Z, 0.649, 0.283, soot, 0.026)
            for i in range(6):
                d.mark((-0.259 + i * 0.101, 1.289, 0.613), X, Z, 0.051, 0.207, metal, 0.008)
            d.scratches((-1.172, 1.168, 0.467), X, Z, 0.871, 0.251, 11)
    if s > 0:
        foot = [
            (0.096, 0.717, 0.922, 1.771, 0.712),
            (-0.055, 1.14, 0.781, 1.441, 0.527),
            (0.019, 1.478, 0.688, 1.188, 0.387),
            (0.127, 1.657, 0.467, 0.966, 0.313),
        ]
    else:
        foot = [
            (-0.089, 0.708, 0.936, 1.651, 0.613),
            (-0.141, 1.179, 0.712, 1.471, 0.464),
            (-0.232, 1.419, 0.624, 1.242, 0.381),
            (-0.137, 1.687, 0.432, 0.819, 0.268),
        ]
    if not d.near:
        foot = [foot[0], foot[-1]]
    d.loft([live.wing(a) for a in foot], cast, [ceramic, ceramic, steelblue], caps=(cast, forge))
    if not d.near:
        return
    b = (0.126, 1.461, 0.636) if s > 0 else (-0.147, 1.391, 0.55)
    d.tube(move(b, X, -0.373), move(b, X, 0.348), 0.196, steelblue, n=10)
    d.tube(move(b, X, -0.411), move(b, X, -0.284), 0.206, forge, galv, n=8)
    d.tube(move(b, X, 0.234), move(b, X, 0.391), 0.206, forge, galv, n=8)
    d.tube(move(b, X, -0.076), move(b, X, 0.056), 0.21, straw, n=9)
    d.bar((-0.331, 0.893, 0.993), move(b, X, -0.289), 0.116, 0.107, forge)
    d.bar((0.383, 0.888, 0.966), move(b, X, 0.33), 0.114, 0.114, forge)
    if d.hero:
        d.split(
            (-0.683, 0.823, 0.971),
            (0.457, 0.783, 0.973),
            (-0.829, 1.278, 1.003),
            (0.401, 1.202, 0.889),
            Z,
            ceramic,
            0.126,
            0.069,
            8,
            0.041,
            galv,
        )
        d.rope(
            [
                (-0.238, 0.676, 0.957),
                (-0.339, 0.852, 1.097),
                (-0.284, 1.013, 1.098),
                (-0.216, 1.246, 0.932),
                (-0.119, 1.414, 0.789),
                (0.023, 1.51, 0.624),
            ],
            0.046,
            rubber,
        )
        d.rope(
            [
                (-0.042, 0.641, 0.929),
                (-0.062, 0.888, 1.143),
                (0.0, 1.089, 1.081),
                (-0.01, 1.266, 0.947),
                (0.069, 1.467, 0.843),
                (0.163, 1.567, 0.616),
            ],
            0.032,
            sun,
        )
        d.rope(
            [
                (-0.339, 1.14, 0.493),
                (-0.481, 1.308, 0.697),
                (-0.716, 1.392, 0.724),
                (-0.928, 1.493, 0.658),
                (-1.109, 1.664, 0.452),
                (-1.038, 1.729, 0.351),
            ],
            0.019,
            bluish,
        )
        for t in (-1, 1):
            d.pin(move(move(b, X, 0.293 * t), Z, 0.194), Z, 0.038, galv)
            d.pin((0.0, 1.29, 0.727 + 0.079 * t), Y, 0.023, steelblue)


def outboard(d, s):
    if s > 0:
        # Fractured pod, empty interior, collar and a detached ceramic face.
        with d.at((1.63, 1.153, 0.219), rot_z(9.0)):
            d.bar((-0.753, -0.416, 0.116), (0.493, -0.264, 0.0), 0.323, 0.344, cast)
            d.bar((-0.661, 0.0, 0.133), (0.337, 0.0, 0.061), 0.321, 0.298, cast)
            if d.far:
                return
            d.tube((-0.422, 0.0, 0.121), (0.382, 0.053, 0.011), 0.127, pitch, n=8)
            d.tube((0.092, 0.014, 0.078), (0.429, 0.062, 0.047), 0.111, copper, n=9)
            if not d.near:
                return
            d.split(
                (-0.461, 0.152, 0.229),
                (-0.476, -0.169, 0.227),
                (0.128, 0.234, 0.341),
                (0.247, -0.113, 0.267),
                Z,
                ceramic,
                0.087,
                0.033,
                6,
                0.053,
            )
            d.split(
                (-0.213, 0.132, -0.068),
                (-0.27, 0.138, 0.169),
                (0.702, 0.283, -0.072),
                (0.499, 0.331, 0.197),
                Y,
                steelblue,
                0.096,
                0.064,
                5,
                0.033,
                galv,
            )
            d.rope(
                [
                    (-0.341, 0.0, 0.212),
                    (-0.115, 0.066, 0.329),
                    (0.286, 0.114, 0.221),
                    (0.6, 0.112, 0.084),
                    (0.718, 0.229, -0.076),
                    (0.787, 0.147, -0.129),
                ],
                0.026,
                pitch,
            )
            if not d.hero:
                return
            for i in range(5):
                d.tube(
                    (0.312 + 0.039 * i, 0.043, 0.039),
                    (0.33 + 0.039 * i, 0.045, 0.036),
                    0.124,
                    amber if i != 1 else pitch,
                    n=11,
                )
            d.cut((-0.568, 0.0, 0.229), (0.163, 0.386, 0.267), metal, 0.042, forge)
            d.mark((-0.571, 0.0, 0.368), Y, X, 0.312, 0.086, gold, 0.013)
    else:
        with d.at((1.623, 1.096, 0.263), rot_z(4.0)):
            d.bar((-0.692, -0.318, 0.153), (0.633, -0.184, 0.011), 0.374, 0.332, cast)
            d.bar((-0.822, 0.0, 0.186), (0.897, 0.0, 0.0), 0.372, 0.294, steelblue)
            d.cut((0.919, 0.0, 0.003), (0.362, 0.413, 0.382), straw, 0.073, gold)
            if d.far:
                return
            d.mark((1.103, 0.0, 0.011), NY, Z, 0.316, 0.253, pitch, 0.061)
            d.mark((1.107, 0.0, 0.008), NY, Z, 0.23, 0.184, crazed, 0.036)
            with d.at((0.084, 0.0, 0.214), rot_y(7.0)):
                d.cut(ORIGIN, (1.357, 0.339, 0.183), ceramic, 0.063, metal)
                if d.near:
                    d.mark((0.027, 0.0, 0.097), Y, X, 0.259, 1.112, pitch, 0.023)
                    for i in range(8):
                        d.mark((-0.427 + 0.129 * i, 0.0, 0.101), Y, X, 0.234, 0.061, forge)
                    d.cut((-0.638, 0.0, 0.0), (0.391, 0.41, 0.285), forge, 0.038, titanium)
                    d.mark((-0.613, 0.0, 0.148), Y, X, 0.233, 0.158, gold, 0.037)
                    d.scratches((-0.616, 0.0, 0.151), Y, X, 0.23, 0.111, 5)
            if d.hero:
                d.split(
                    (0.781, 0.212, -0.073),
                    (1.028, 0.208, -0.081),
                    (0.819, 0.319, 0.136),
                    (1.008, 0.298, 0.186),
                    Y,
                    straw,
                    0.059,
                    0.044,
                    6,
                    0.022,
                )
                d.rope(
                    [
                        (-0.651, 0.174, 0.314),
                        (-0.582, 0.327, 0.321),
                        (-0.42, 0.321, 0.209),
                        (-0.156, 0.264, 0.04),
                        (0.221, 0.231, 0.01),
                        (0.782, 0.201, 0.0),
                    ],
                    0.029,
                    soot,
                )
                d.tube((-0.594, 0.206, 0.283), (-0.577, 0.249, 0.281), 0.043, metal, n=7)


def canopy(d):
    # Both sides of the windscreen have caved inward around the seat.
    port = [
        (1.038, -0.817, 0.467),
        (1.112, -0.879, 0.956),
        (1.226, -0.636, 1.23),
        (1.344, -0.231, 1.326),
        (1.438, 0.246, 1.164),
        (1.307, 0.662, 0.929),
        (1.235, 0.791, 0.418),
    ]
    for i, (a, b) in enumerate(itertools.pairwise(port)):
        d.bar(a, b, 0.131, 0.118, cast, 0.019 if d.hero else 0.0, edge=metal)
        if d.hero:
            d.bar(move(a, X, 0.066), move(b, X, 0.066), 0.024, 0.027, exposed)
            d.pin(move(b, X, 0.059), X, 0.022, cast)
    paths = [
        [
            (1.112, -0.867, 0.844),
            (1.616, -0.948, 0.793),
            (2.354, -0.862, 0.64),
            (2.874, -0.601, 0.497),
            (3.349, -0.309, 0.53),
            (3.666, 0.071, 0.413),
        ],
        [
            (1.334, 0.703, 0.794),
            (1.647, 0.757, 0.727),
            (2.141, 0.713, 0.459),
            (2.797, 0.626, 0.646),
            (3.252, 0.532, 0.449),
            (3.645, 0.311, 0.409),
        ],
    ]
    spine = [
        (1.354, -0.273, 1.298),
        (1.883, -0.341, 1.133),
        (2.223, -0.302, 0.932),
        (2.711, -0.053, 0.698),
        (3.266, 0.116, 0.581),
        (3.657, 0.219, 0.427),
    ]
    for j, path in enumerate(paths):
        s = 2 * j - 1
        basal = [(x, y * 0.963, z) for (x, y, _), z in zip(path, (0.431, 0.391, 0.331, 0.304, 0.278, 0.309))]
        if d.far:
            d.face((path[0], path[3], path[5], basal[5], basal[0]), shade, scale(Y, s))
            d.bar(path[0], spine[3], 0.127, 0.137, cast)
            continue
        d.sheet(basal, path, scale(Y, s), shade, forge, basalt, 0.049)
        for a, b in itertools.pairwise(path):
            d.bar(a, b, 0.073, 0.072, metal, 0.01 if d.hero else 0.0, edge=titanium)
        if not d.near:
            continue
        d.split(
            path[0],
            path[1],
            mix(path[0], spine[0], 0.49),
            mix(path[1], spine[1], 0.424),
            (0.0, s, 0.714),
            crazed,
            0.112,
            0.031,
            7,
            0.021,
            frost,
        )
        d.split(
            path[2],
            path[3],
            mix(path[2], spine[2], 0.273),
            mix(path[3], spine[3], 0.647),
            (0.0, s, 0.368),
            shade,
            0.139,
            0.064,
            8,
            0.029,
            frost,
        )
        d.sheet(path[3:], spine[3:], Z, crazed, frost, shade, 0.03)
        if d.hero:
            for t in range(7):
                f = 0.076 + 0.133 * t
                a, b = mix(path[0], path[1], f), mix(path[0], path[1], f + 0.042)
                tip = move(move(a, Z, 0.054 + 0.145 * (0.5 + 0.5 * cos(t * 3.23))), Y, -s * (0.237 + 0.071 * sin(t)))
                d.face((a, b, tip), frost, scale(Y, s))
                d.face((a, b, tip), crazed, scale(Y, -s))
            d.tube(move(path[1], X, -0.083), move(path[1], X, 0.017), 0.051, forge, n=8)
    if d.far:
        return
    for a, b in itertools.pairwise(spine):
        d.bar(a, b, 0.084, 0.093, cast)
    d.bar(paths[0][2], spine[2], 0.066, 0.093, metal)
    if d.near:
        d.bar(paths[1][2], (2.316, 0.477, 0.837), 0.068, 0.076, metal)
        d.split(
            spine[0], spine[1], (1.425, 0.036, 1.276), (1.902, -0.086, 1.107), Z, crazed, 0.124, 0.042, 7, 0.027, frost
        )
        d.tube((2.283, 0.462, 0.814), (2.348, 0.279, 0.802), 0.029, galv, n=6)
        d.rope(
            [
                (1.007, 0.337, 1.17),
                (1.461, 0.306, 1.061),
                (1.588, 0.341, 0.877),
                (1.843, 0.472, 0.74),
                (2.016, 0.498, 0.594),
            ],
            0.024,
            rubber,
        )
        d.rope(
            [
                (1.401, -0.44, 1.173),
                (1.592, -0.468, 1.017),
                (1.824, -0.476, 0.814),
                (1.988, -0.379, 0.595),
                (2.164, -0.266, 0.554),
            ],
            0.014,
            copper,
        )


def flight_deck(d):
    if d.far:
        return
    d.bar((1.4, -0.038, 0.396), (1.391, -0.041, 1.093), 0.691, 0.238, soot, up=Y)
    d.cut((1.781, -0.024, 0.526), (0.711, 0.719, 0.241), leather, 0.064)
    d.cut((1.556, -0.081, 1.015), (0.278, 0.387, 0.357), leather, 0.073)
    d.cut((2.565, -0.094, 0.499), (0.456, 1.106, 0.371), basalt, 0.087)
    if not d.near:
        return
    d.cut((1.532, -0.014, 0.82), (0.211, 0.484, 0.413), fiber, 0.044, leather)
    with d.at((2.373, -0.038, 0.591), rot_y(-16.0)):
        d.cut(ORIGIN, (0.182, 0.777, 0.237), cast, 0.026, metal)
        d.mark((-0.094, 0.0, 0.002), Y, Z, 0.671, 0.192, soot, 0.034)
        d.mark((-0.097, 0.0, 0.009), Y, Z, 0.581, 0.154, crazed, 0.012)
        if d.hero:
            for s in (-1, 1):
                d.pin((-0.086, 0.337 * s, 0.0), NX, 0.033, copper)
            d.rope(
                [
                    (-0.101, -0.247, 0.018),
                    (-0.142, -0.039, 0.091),
                    (-0.118, 0.062, 0.091),
                    (-0.136, 0.193, 0.112),
                    (-0.205, 0.238, 0.16),
                ],
                0.016,
                metal,
            )
    for s in (-1, 1):
        a, b, c = (1.563, 0.171 * s, 0.976), (1.749, 0.177 * s, 0.653), (1.865, 0.021 * s, 0.614)
        d.bar(a, b, 0.097, 0.043, rubber, up=X)
        d.bar(b, c, 0.085, 0.043, rubber, up=X)
        if d.hero:
            d.cut((1.727, 0.171 * s, 0.729), (0.081, 0.128, 0.081), metal, 0.019, galv)
            d.tube((1.643, s * 0.313, 0.589), (1.874, s * 0.311, 0.586), 0.049, cast, n=8)
    if d.hero:
        d.cut((1.883, 0.016, 0.649), (0.157, 0.157, 0.068), metal, 0.021, galv)
        d.tube((2.103, 0.124, 0.521), (2.111, 0.079, 0.76), 0.022, titanium, n=7)
        d.tube((2.111, 0.079, 0.749), (2.16, 0.114, 0.821), 0.045, rubber, n=9)
        d.rope(
            [
                (2.404, 0.283, 0.667),
                (2.347, 0.323, 0.654),
                (2.287, 0.348, 0.536),
                (2.113, 0.391, 0.486),
                (2.022, 0.437, 0.469),
            ],
            0.027,
            copper,
        )


def body(lod):
    d = Hulk(lod, 242)
    core(d)
    dorsal(d)
    for s in (-1, 1):
        with d.at(ORIGIN, mirrored(s)):
            duct(d, s)
            tail(d, s)
            bridge(d, s)
            outboard(d, s)
    canopy(d)
    flight_deck(d)
    d.burn((0.471, 0.064, 1.179), (1.728, 1.213, 0.885))
    d.burn((0.588, -3.467, 0.381), (1.739, 1.551, 0.536))
    d.burn((-2.64, -0.317, 0.733), (1.126, 1.282, 0.856))
    d.burn((1.978, 1.267, 0.313), (0.864, 0.923, 0.8))
    # A shallow climb from the flattened fans onto the main hull.
    d.cover(-0.188, -2.496, 2.597, 2.206, 0.279, 18.0)
    d.cover(0.115, 2.738, 2.694, 2.619, 0.295, 4.0)
    d.cover(0.169, 0.011, 2.183, 2.99, 0.668, 2.0)
    d.cover(-0.555, 0.024, 3.682, 2.009, 1.268, -2.0)
    d.cover(-2.839, -0.158, 1.541, 2.568, 0.994)
    d.cover(-3.13, 1.24, 1.184, 0.694, 1.368, -11.0)
    d.cover(1.777, -0.093, 1.337, 1.942, 0.943, -3.0)
    d.cover(2.978, 0.011, 1.425, 1.29, 0.564, 8.0)
    return d
