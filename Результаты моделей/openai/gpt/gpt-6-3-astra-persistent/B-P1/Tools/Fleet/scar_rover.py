"""JACKAL 47. A collapsed wheel station, folded sheetwork and torn-open cabin."""

from math import cos, sin, tau

import jackal as live
import numpy as np
from drydock import NX, NY, ORIGIN, Dock, X, Y, Z, add, mix, move, rot_x, rot_z, scale
from scar_detail import (
    Hulk,
    amber,
    basalt,
    bluish,
    brass0,
    cast,
    coal,
    copper,
    crazed,
    exposed,
    flake,
    flame,
    forge,
    frost,
    galv,
    husk,
    jackal,
    leather,
    lightgray,
    metal,
    paper,
    patina,
    pitch,
    rubber,
    rust,
    soot,
    steelblue,
    sun,
    titanium,
)

REAR = -1.482
FRONT = 1.414


def wheels(d):
    positions = (
        (REAR, -0.951, 0.351, -6.0, 12.0),
        (-1.513, 0.91, 0.39, 3.0, -4.0),
        (FRONT, 1.036, 0.319, -17.0, -27.0),
    )
    for x, y, z, yaw, roll in positions:
        with d.at((x, y, z), rot_z(yaw + (180.0 if y < 0 else 0.0))), d.at(ORIGIN, rot_x(roll)):
            if d.far:
                d.lathe(
                    ORIGIN,
                    Y,
                    [(-0.144, 0.443), (0.131, 0.451), (0.173, 0.281)],
                    rubber,
                    8,
                    [rubber, soot],
                    (cast, forge),
                )
                continue

            def warp(a, b, c, front=x > 0):
                edge = np.exp(-(((a + 0.329) / 0.144) ** 2) - ((c - 0.221) / 0.19) ** 2)
                return (
                    0.969 * a + 0.042 * edge,
                    b * (1.0 - 0.196 * edge),
                    (0.75 if front else 0.846) * c - 0.056 * edge,
                )

            d.include(live.wheel((1, 2, 3)[d.lod]), warp)
            if d.hero:
                for theta in (0.202, 0.669, 1.119, 1.651, 2.14):
                    u, w = cos(theta), sin(theta)
                    d.pin((0.168 * u, 0.183, 0.143 * w), Y, 0.018, galv)
                d.tube((0.0, 0.159, 0.0), (0.0, 0.207, 0.0), 0.089, cast, metal)
                d.rod((0.0, 0.198, 0.0), (0.0, 0.229, 0.0), 0.046, copper, 7)
        # Axle rests on a kink in the side rail.
        d.tube((x + 0.087, 0.42 * np.sign(y), 0.246), (x, y, 0.337), 0.083, cast)
    if d.far:
        d.bar((1.351, -0.309, 0.212), (1.288, -0.957, 0.188), 0.189, 0.17, cast)
        d.box((1.288, -0.957, 0.188), (0.321, 0.178, 0.296), forge)
        return
    # The left front tire is absent. Its half-shaft remains with the upright.
    at = (1.288, -0.957, 0.188)
    d.tube((1.351, -0.309, 0.212), at, 0.091, cast, titanium)
    with d.at(at, rot_z(-17.0)), d.at(ORIGIN, rot_x(36.0)):
        d.tube((0.0, 0.047, 0.0), (0.0, -0.12, 0.0), 0.156, forge, galv)
        d.tube((0.0, -0.108, 0.0), (0.0, -0.139, 0.0), 0.184, metal)
        if d.near:
            d.tube((0.0, -0.13, 0.0), (0.0, -0.169, 0.0), 0.081, patina, titanium)
            d.tube((0.0, -0.165, 0.0), (0.0, -0.212, 0.0), 0.041, coal)
            for j in range(7):
                a = tau * j / 7.0
                p = (0.109 * cos(a), -0.14, 0.109 * sin(a))
                d.pin(p, NY, 0.021, galv)
                p2 = (0.167 * cos(a + 0.325), -0.141, 0.167 * sin(a + 0.325))
                d.stripe(p2, NY, 0.018, 0.021, soot, 0.006)
    if not d.near:
        return
    d.tube(at, (1.084, -0.869, 0.621), 0.041, metal, cast)
    d.rod((1.124, -0.892, 0.524), (1.084, -0.869, 0.621), 0.072, patina, 7)
    for i in range(6):
        a, b = at, (1.091, -0.867, 0.609)
        d.rod(mix(a, b, 0.334 + i * 0.072), mix(a, b, 0.373 + i * 0.072), 0.077, flame, 7)
    d.bar((0.847, -0.586, 0.174), at, 0.046, 0.069, forge)
    d.bar((1.917, -0.622, 0.226), at, 0.048, 0.057, forge)
    d.rope([(1.589, -0.658, 0.269), (1.427, -0.757, 0.394), (1.319, -0.796, 0.259), at], 0.024, coal)


def arch(d, x, s):
    count = (10, 6, 5, 4)[d.lod]
    front = x > 0
    start, stop = (0.187, 2.486) if front else (0.116, 2.973)
    at = 0.311 if front else 0.351
    width = 1.174 if front else 1.116
    points = []
    for j in range(count + 1):
        a = start + (stop - start) * j / count
        warp = -0.09 * (1.0 + cos(2.4 * a)) if front else -0.031 * s * cos(4.434 * a)
        points.append((x + 0.573 * cos(a) + warp, 0.0, at + 0.541 * sin(a) + warp * 0.597))
    if d.far:
        d.bar((x - 0.51, 0.863 * s, 0.752), (x + 0.51, 0.863 * s, 0.738), 0.442, 0.135, jackal)
        return
    edges = []
    for side in (0.649, width):
        line = [(u, s * (side - 0.074 * sin(u * 2.9)), h) for u, _, h in points]
        edges.append(line)
    d.sheet(*edges, Z, rust, cast, soot, 0.067, False)
    if not d.near:
        return
    d.sheet(
        [move(p, Z, -0.014) for p in edges[1]],
        [move(p, Z, 0.074) for p in edges[1]],
        scale(Y, s),
        forge,
        titanium,
        soot,
        0.064,
        False,
    )
    if d.hero:
        for i, p in enumerate(edges[1][1:-1]):
            d.pin(move(move(p, Y, 0.006 * s), Z, 0.028), scale(Y, s), 0.016, exposed)
        d.rope([move(p, Z, 0.063) for p in edges[1]], 0.017, galv)
        a, b = edges[1][3], edges[1][6]
        d.bar(move(a, Y, -0.123 * s), move(b, Y, -0.123 * s), 0.223, 0.071, jackal, 0.014, edge=rust)
    if front:
        d.split(
            edges[0][-1], edges[1][-1], (0.687, 0.73, 0.613), (0.827, 1.19, 0.537), Z, flame, 0.083, 0.045, 8, 0.014
        )


def chassis(d):
    # The underside of the Jackal is still intact, but the power bay is open.
    d.cut((-0.018, 0.0, 0.186), (2.061, 1.87, 0.293), cast, 0.064, metal)
    if d.far:
        d.box((-0.772, 0.0, 0.471), (2.763, 1.747, 0.677), steelblue)
        d.box((1.342, 0.116, 0.391), (1.413, 1.351, 0.524), forge)
    else:
        for s in (-1, 1):
            d.bar(
                (-2.153, 0.642 * s, 0.294),
                (0.963, 0.697 * s, 0.154),
                0.191,
                0.247,
                cast,
                0.028 if d.hero else 0.0,
                edge=titanium,
            )
            d.bar((0.811, 0.703 * s, 0.162), (2.085, 0.597 * s, 0.199), 0.153, 0.176, forge)
            d.bar(
                (-0.977, 0.936 * s, 0.209),
                (0.989, 0.934 * s, 0.199),
                0.201,
                0.169,
                pitch,
                0.024 if d.hero else 0.0,
                edge=cast,
            )
            d.bar((-0.976, 1.033 * s, 0.244), (0.997, 1.038 * s, 0.225), 0.08, 0.089, metal)
            if d.near:
                d.bar(
                    (-0.847, 1.044 * s, 0.212),
                    (0.769, 1.049 * s, 0.214),
                    0.098,
                    0.124,
                    metal,
                    0.018 if d.hero else 0.0,
                    edge=titanium,
                )
                for x in (-0.731, -0.354, 0.025, 0.413, 0.691):
                    d.pin((x, 1.101 * s, 0.222), scale(Y, s), 0.019, galv)
            if d.hero:
                d.rope(
                    [
                        (-0.913, s * 0.877, 0.221),
                        (-0.739, s * 0.997, 0.129),
                        (-0.319, s * 1.024, 0.084),
                        (0.264, s * 1.071, 0.069),
                        (0.861, s * 0.956, 0.204),
                    ],
                    0.019,
                    pitch,
                )
        d.cut((-0.068, 0.0, 0.306), (1.882, 1.708, 0.107), soot)
        d.cut((-1.524, 0.0, 0.471), (1.312, 1.371, 0.668), basalt, 0.071, forge)
        d.cut((1.412, 0.019, 0.286), (1.297, 1.203, 0.258), basalt, 0.064, forge)
        d.cut((0.816, 0.0, 0.578), (0.267, 1.621, 0.619), soot, 0.037, cast)
    wheels(d)
    for s in (-1, 1):
        arch(d, REAR, s)
    arch(d, FRONT, 1)


def tailpack(d):
    if d.far:
        d.box((-1.624, 0.0, 0.827), (1.316, 1.854, 0.226), rust)
        return
    old = Dock(1 if d.hero else 2)
    live.stern(old)

    def warp(x, y, z):
        wrinkle = np.exp(-(((x + 2.221) / 0.341) ** 2) - ((y - 0.577) / 0.286) ** 2)
        return (x * 0.987 + 0.121 * wrinkle, y - 0.048 * (z - 0.716), 0.796 * z - 0.071 - 0.16 * wrinkle + 0.091 * y)

    d.include(old, warp)
    a = [(-2.127, -0.803, 0.866), (-1.814, -0.702, 0.932), (-1.396, -0.729, 0.906), (-1.011, -0.774, 0.985)]
    b = [(-2.059, 0.764, 0.839), (-1.891, 0.76, 1.021), (-1.374, 0.777, 1.073), (-0.963, 0.695, 0.966)]
    d.sheet(a, b, Z, lambda i: jackal if i == 1 else rust, titanium)
    for s in (-1, 1):
        d.bar((-2.061, s * 0.712, 0.867), (-0.993, s * 0.817, 0.952), 0.167, 0.13, flame)
        d.bar(
            (-1.826, s * 0.773, 0.883),
            (-0.608, s * 0.702, 1.339 - 0.112 * s),
            0.171,
            0.116,
            jackal,
            0.022 if d.hero else 0.0,
            edge=sun,
        )
    if not d.near:
        return
    # The cargo strakes on the rear deck anchor a ripped sheet.
    d.split(
        (-1.915, -0.047, 0.931),
        (-1.069, -0.186, 1.027),
        (-1.988, 0.386, 1.133),
        (-1.271, 0.314, 1.163),
        Z,
        cast,
        0.112,
        0.049,
        9,
        0.027,
        exposed,
    )
    d.rope([(-2.245, 0.77, 0.838), (-2.103, 0.992, 0.999), (-1.898, 0.991, 0.926), (-1.81, 0.848, 0.962)], 0.049, cast)
    if d.hero:
        for i in range(6):
            x = -1.952 + i * 0.111
            d.bar((x, -0.633, 0.95), (x + 0.043, -0.283, 0.984), 0.049, 0.06, cast, 0.014, edge=metal)
        d.hose(
            [(-2.263, -0.788, 0.61), (-2.397, -0.721, 0.379), (-2.341, -0.573, 0.206), (-2.237, -0.519, 0.181)],
            0.028,
            metal,
            7,
        )
        d.hose(
            [
                (-1.957, 0.849, 0.918),
                (-1.92, 0.963, 1.078),
                (-1.723, 1.017, 1.009),
                (-1.434, 0.879, 1.018),
                (-1.129, 0.771, 0.974),
            ],
            0.024,
            pitch,
            7,
        )
        d.cut((-1.937, 0.621, 1.022), (0.342, 0.13, 0.073), husk, 0.014, metal)


def sill_panel(d, s):
    """The door skin is also used in the airborne piece from the other side."""
    poly = [
        (-0.931, 0.614),
        (-0.836, 0.45),
        (0.724, 0.44),
        (0.963, 0.621),
        (0.899, 1.117),
        (0.704, 1.213),
        (-0.784, 1.242),
        (-0.906, 1.116),
    ]
    d.prism((0.0, s * 0.939, 0.0), X, Z, poly, 0.162, cast, 0.026 if d.hero else 0.0, metal)
    inset = [
        (-0.853, 0.61),
        (-0.779, 0.526),
        (0.679, 0.531),
        (0.882, 0.74),
        (0.826, 1.074),
        (0.699, 1.191),
        (-0.724, 1.215),
        (-0.851, 1.121),
    ]
    d.prism((0.0, s * 1.016, 0.0), X, Z, inset, 0.039, jackal, 0.011 if d.hero else 0.0, sun)
    u = scale(X, s)
    if d.far:
        return
    d.plate(
        (0.0, s * 1.041, 0.0),
        u,
        Z,
        [
            (x * s, z)
            for x, z in (
                (-0.789, 0.673),
                (-0.716, 0.601),
                (-0.386, 0.593),
                (-0.02, 1.158),
                (-0.68, 1.162),
                (-0.789, 1.071),
            )
        ],
        steelblue,
    )
    d.plate(
        (0.0, s * 1.044, 0.0),
        u,
        Z,
        [(x * s, z) for x, z in ((-0.347, 0.593), (-0.279, 0.59), (0.098, 1.154), (0.026, 1.162))],
        paper,
    )
    d.mark((0.071, s * 1.052, 0.61), u, Z, 1.264, 0.079, basalt, 0.018)
    d.stamp((-0.476, s * 1.053, 0.921), scale(Y, s), "47", 0.279, paper, width=0.592, slant=0.111)
    if not d.near:
        return
    for x in (-0.748, 0.751):
        for z in (0.724, 1.039):
            d.cut((x, s * 1.052, z), (0.076, 0.049, 0.119), metal, 0.008, cast)
            d.pin((x, s * 1.078, z), scale(Y, s), 0.017, galv)
    d.cut((0.363, s * 1.059, 1.09), (0.341, 0.058, 0.062), cast, 0.012, forge)
    d.logo((0.504, s * 1.045, 0.881), u, Z, 0.138, paper)
    if d.hero:
        d.stamp((0.433, s * 1.047, 0.741), scale(Y, s), "JACKAL", 0.058, basalt, width=0.603)
        d.scratches((-0.281, s * 1.058, 0.946), u, Z, 0.85, 0.39, 37, 0.053)
        d.scratches((0.041, s * 1.056, 0.636), u, Z, 1.063, 0.079, 22, 0.031)
        for k in range(8):
            d.mark((-0.316 + k * 0.094, s * 1.061, 0.61), u, Z, 0.061, 0.014, lightgray)
        d.split(
            (-0.814, s * 1.001, 1.212),
            (-0.637, s * 1.002, 1.205),
            (-0.844, s * 1.052, 1.315),
            (-0.681, s * 1.078, 1.293),
            scale(Y, s),
            rust,
            0.057,
            0.024,
            5,
            0.021,
        )


def cabin(d):
    # The left door is still on its hinges. The torn 47 panel is on the other side.
    if d.far:
        d.bar((-0.842, -0.897, 0.604), (0.807, -0.911, 0.556), 0.139, 0.636, rust)
    else:
        slab = Hulk(d.lod, 888)
        sill_panel(slab, -1)

        def hang(x, y, z):
            return (0.964 * x + 0.019 * z, 0.968 * y + 0.049 * x - 0.04 * z, 0.796 * z - 0.114 - 0.093 * x)

        d.include(slab, hang)
    roof0 = [(-0.769, -0.684, 1.508), (-0.431, -0.739, 1.501), (0.092, -0.682, 1.405), (0.421, -0.621, 1.327)]
    roof1 = [(-0.751, 0.691, 1.138), (-0.354, 0.549, 1.272), (0.084, 0.346, 1.214), (0.386, 0.583, 1.095)]
    if d.far:
        d.sheet([roof0[0], roof0[-1]], [roof1[0], roof1[-1]], Z, cast, iron0, soot, 0.097, False)
    else:
        d.sheet(roof0, roof1, Z, lambda i: (forge, steelblue, basalt)[i], metal, soot, 0.084)
        d.split(
            (-0.574, 0.351, 1.237),
            (-0.266, 0.329, 1.257),
            (-0.548, 0.674, 1.361),
            (-0.321, 0.638, 1.367),
            Z,
            forge,
            0.121,
            0.061,
            6,
            0.019,
            exposed,
        )
        d.bar(roof0[0], roof0[-1], 0.097, 0.084, cast)
        d.bar(roof1[0], roof1[-1], 0.098, 0.081, metal)
    d.bar(roof0[-1], roof1[-1], 0.118, 0.113, cast, 0.017 if d.hero else 0.0, edge=titanium)
    d.bar(roof0[0], roof1[0], 0.181, 0.119, cast)
    for s, q in ((-1, roof0), (1, roof1)):
        d.bar((0.884, 0.824 * s, 0.802), q[-1], 0.113, 0.104, cast, 0.018 if d.hero else 0.0, up=Y, edge=metal)
        d.bar((-0.957, 0.812 * s, 0.811), q[0], 0.167, 0.196, rust, 0.018 if d.hero else 0.0, up=Y, edge=jackal)
    if d.far:
        return
    # No glazing survives across the front. A few dark laminations at the
    # edges still catch the sky over the opening.
    d.split(
        (0.884, -0.801, 0.812),
        roof0[-1],
        (0.833, -0.61, 0.841),
        (0.419, -0.419, 1.263),
        (1.0, 0.0, 1.0),
        crazed,
        0.112,
        0.012,
        9,
        0.011,
        frost,
    )
    d.bar((-0.994, -0.859, 0.821), (-0.998, 0.849, 0.916), 0.133, 0.182, cast)
    d.cut((-0.872, 0.0, 0.654), (0.201, 1.522, 0.617), basalt, 0.036)
    if d.lod >= 2:
        d.box((-0.381, 0.0, 0.72), (0.272, 1.424, 0.56), soot)
        return
    d.cut((0.716, 0.0, 0.834), (0.291, 1.543, 0.186), cast, 0.037, forge)
    for s in (-1, 1):
        with d.at((-0.207, 0.441 * s, 0.0), rot_z(s * 3.0)):
            d.cut((0.0, 0.0, 0.499), (0.579, 0.589, 0.186), rubber, 0.041, leather)
            d.bar(
                (-0.289, 0.0, 0.449),
                (-0.38, 0.0, 1.056 - 0.137 * s),
                0.551,
                0.13,
                leather,
                0.034 if d.hero else 0.0,
                up=X,
                edge=husk,
            )
            d.cut((-0.382, 0.0, 1.062 - 0.122 * s), (0.156, 0.26, 0.159), pitch, 0.044, cast)
            if d.hero:
                for t in (-1, 1):
                    d.bar((-0.264, 0.287 * t, 0.384), (0.247, 0.287 * t, 0.404), 0.044, 0.057, forge)
                d.split(
                    (0.0, -0.167, 0.593),
                    (0.267, -0.151, 0.592),
                    (0.033, 0.039, 0.693),
                    (0.251, 0.132, 0.643),
                    Z,
                    leather,
                    0.043,
                    0.039,
                    6,
                    0.018,
                    flake,
                )
                d.rope(
                    [
                        (-0.368, 0.236, 0.997),
                        (-0.313, 0.192, 0.761),
                        (-0.229, 0.158, 0.646),
                        (0.016, 0.257, 0.563),
                        (0.175, 0.332, 0.466),
                    ],
                    0.033,
                    soot,
                )
        d.bar((0.857, 0.866 * s, 0.811), (0.893, 0.891 * s, 0.269), 0.096, 0.17, rust)
    # Sheared door jambs, bent roof rail and defunct running light.
    d.bar((-0.871, 0.879, 0.291), (-0.933, 0.832, 0.931), 0.114, 0.133, rust)
    d.bar((-0.885, 0.831, 0.823), (-0.018, 0.89, 0.486), 0.066, 0.058, metal)
    d.rope(
        [
            (-0.818, 0.94, 0.798),
            (-0.779, 1.116, 0.647),
            (-0.644, 1.152, 0.331),
            (-0.291, 1.089, 0.117),
            (0.116, 1.107, 0.306),
            (0.471, 0.968, 0.431),
            (0.889, 0.872, 0.689),
        ],
        0.023,
        coal,
    )
    d.cut((0.475, 0.0, 0.637), (0.257, 0.307, 0.281), soot, 0.052, cast)
    d.rope(
        [
            (0.679, -0.014, 0.889),
            (0.475, 0.018, 0.945),
            (0.349, 0.081, 0.886),
            (0.352, 0.203, 0.779),
            (0.551, 0.327, 0.829),
        ],
        0.037,
        forge,
    )
    if d.hero:
        d.rope(
            [(-0.754, 0.93, 0.751), (-0.776, 1.034, 0.587), (-0.631, 1.123, 0.429), (-0.453, 1.112, 0.384)],
            0.012,
            amber,
        )
        d.rope(
            [(0.748, 0.761, 0.833), (0.571, 0.937, 0.757), (0.376, 0.116 + 0.851, 0.424), (0.21, 0.91, 0.292)],
            0.019,
            copper,
        )
        d.box((0.709, -0.35, 0.942), (0.118, 0.521, 0.096), pitch, 0.017, metal)
        for i in range(5):
            d.mark((0.643, -0.569 + i * 0.102, 0.943), Y, Z, 0.073, 0.021, crazed, 0.008)
        for i in range(7):
            a = mix(roof0[-1], roof1[-1], 0.074 + i * 0.118)
            d.cut(add(a, (0.053, 0.0, 0.038)), (0.081, 0.109, 0.114), forge, 0.011, metal)
            if i not in (2, 4):
                d.stripe(add(a, (0.098, 0.0, 0.04)), X, 0.069, 0.076, crazed if i < 3 else frost, 0.007)
        d.rod((-0.298, -0.814, 0.829), (0.183, -0.788, 0.806), 0.023, steelblue, 7)
        d.rod((-0.398, 0.702, 0.769), (0.006, 0.674, 0.882), 0.034, cast, 7)


iron0 = metal


def power_bay(d):
    # The orange bonnet has folded upward in two different directions.
    d.cut((1.385, 0.006, 0.492), (0.931, 1.161, 0.37), pitch, 0.071, forge)
    d.cut((1.473, 0.169, 0.679), (0.648, 0.601, 0.164), soot, 0.026, cast)
    a = [(0.84, 0.152, 0.873), (1.198, 0.161, 0.883), (1.682, 0.239, 0.837), (2.041, 0.271, 0.711)]
    b = [(0.77, 0.879, 0.846), (1.161, 0.956, 0.84), (1.607, 0.879, 0.787), (1.969, 0.733, 0.654)]
    d.sheet(a, b, Z, lambda i: (jackal, flame, rust)[i], titanium, forge, 0.061)
    d.split(
        (0.945, 0.316, 0.864),
        (1.661, 0.479, 0.829),
        (1.146, 0.149, 0.992),
        (1.783, 0.239, 1.052),
        (0.0, -1.0, 1.0),
        jackal,
        0.102,
        0.069,
        11,
        0.029,
        exposed,
    )
    if d.far:
        return
    d.split(
        (0.862, -0.715, 0.809),
        (0.897, -0.097, 0.848),
        (1.161, -0.618, 0.935),
        (1.321, -0.084, 0.819),
        Z,
        rust,
        0.074,
        0.061,
        7,
        0.034,
        flake,
    )
    d.split(
        (0.792, -0.843, 0.771),
        (0.91, -0.901, 0.376),
        (1.153, -0.769, 0.691),
        (1.342, -0.707, 0.514),
        NY,
        flame,
        0.131,
        0.053,
        8,
        0.029,
    )
    d.bar((1.021, -0.602, 0.539), (1.829, -0.496, 0.477), 0.138, 0.108, cast)
    if not d.near:
        return
    # Deep cooling ribs, a dislodged separator and a smoked-over inspection cap.
    for i in range(8):
        x = 1.124 + i * 0.097
        z = 0.71 + 0.038 * cos(i * 0.911)
        d.bar(
            (x, -0.498, z - 0.063),
            (x - 0.043, -0.021, z + 0.066),
            0.064,
            0.113,
            bluish if i % 2 else forge,
            0.009 if d.hero else 0.0,
            edge=titanium,
        )
        if d.hero:
            d.bar((x, -0.427, z + 0.017), (x - 0.041, -0.066, z + 0.109), 0.016, 0.028, flake)
            d.pin((x, -0.449, z + 0.014), Z, 0.012, galv)
    d.rod((1.647, -0.042, 0.726), (1.685, -0.014, 0.836), 0.107, cast, d.n)
    d.tube((1.671, -0.019, 0.829), (1.681, -0.018, 0.859), 0.079, brass0)
    d.rope(
        [
            (1.211, -0.157, 0.768),
            (1.241, -0.251, 0.871),
            (1.285, -0.391, 0.893),
            (1.448, -0.557, 0.752),
            (1.731, -0.462, 0.491),
        ],
        0.044,
        metal,
    )
    d.rope([(1.037, 0.0, 0.874), (1.421, 0.089, 0.924), (1.872, 0.037, 0.748), (1.884, -0.166, 0.596)], 0.051, rubber)
    d.rope(
        [(1.767, 0.107, 0.812), (1.689, -0.247, 0.956), (1.589, -0.369, 0.923), (1.415, -0.297, 0.702)], 0.028, amber
    )
    d.rope(
        [
            (1.436, 0.164, 0.839),
            (1.452, -0.118, 0.921),
            (1.561, -0.304, 0.839),
            (1.712, -0.426, 0.718),
            (1.774, -0.651, 0.63),
            (1.669, -0.758, 0.227),
        ],
        0.025,
        rubber,
    )
    if not d.hero:
        return
    for i in range(4):
        k = 0.024 * i
        d.rope(
            [
                (1.11 + k, -0.457, 0.739),
                (1.21, -0.714, 0.711 + k),
                (1.317 + k, -0.759, 0.649),
                (1.472, -0.763, 0.403 + k),
                (1.491 + k, -0.832, 0.33),
            ],
            0.011,
            (copper, soot, amber, coal)[i],
        )
    d.split(
        (1.827, -0.614, 0.518),
        (1.858, -0.148, 0.541),
        (1.888, -0.694, 0.89),
        (1.98, -0.161, 0.763),
        X,
        cast,
        0.111,
        0.063,
        9,
        0.021,
        exposed,
    )
    d.rope(
        [
            (0.87, -0.827, 0.667),
            (0.911, -1.046, 0.501),
            (1.038, -1.091, 0.342),
            (1.087, -0.937, 0.194),
            (1.212, -0.887, 0.106),
        ],
        0.023,
        cast,
    )
    # Severed lamp wiring and bent header on the retained hood section.
    a, b = (0.946, 0.61, 0.898), (1.541, 0.653, 0.868)
    d.bar(a, b, 0.137, 0.064, soot, 0.014, edge=metal)
    for i in range(5):
        d.cut(move(mix(a, b, 0.149 + i * 0.159), Z, 0.038), (0.051, 0.134, 0.033), metal, 0.008, galv)
    d.rope([(1.586, 0.707, 0.838), (1.591, 0.823, 0.916), (1.848, 0.929, 0.831), (1.931, 0.784, 0.708)], 0.017, coal)
    d.buckle((0.954, 0.511, 0.887), Z, 0.036, galv)
    # A heat-shield clip and broken ceramic insulators lie against the open cooler.
    for j in range(5):
        x = 1.221 + j * 0.097
        z = 0.71 + 0.038 * cos((j + 1) * 0.911)
        d.tube((x, -0.456, z), (x, -0.498, z + 0.054), 0.033, cast, n=7)
        d.tube((x, -0.483, z + 0.033), (x, -0.501, z + 0.067), 0.027, flake, n=6)
        d.tube((x, -0.501, z + 0.067), (x - 0.014, -0.525, z + 0.071), 0.014, copper, n=5)
        d.rope(
            [
                (x - 0.014, -0.521, z + 0.071),
                (x - 0.017, -0.579, z + 0.067),
                (x - 0.051, -0.611, z + 0.014),
                (x - 0.119, -0.632, 0.596),
                (x - 0.139, -0.573, 0.477),
            ],
            0.009,
            amber if j == 3 else soot,
            n=5,
        )
    for a, b in (
        ((1.237, -0.229, 0.848), (1.255, -0.27, 0.877)),
        ((1.56, 0.075, 0.88), (1.621, 0.06, 0.851)),
        ((1.674, -0.181, 0.915), (1.681, -0.121, 0.897)),
    ):
        d.tube(a, b, 0.059, galv, n=8)
    d.rope(
        [
            (0.908, -0.154, 0.812),
            (1.209, -0.137, 0.828),
            (1.31, -0.117, 0.931),
            (1.397, -0.154, 0.951),
            (1.526, -0.201, 0.882),
            (1.751, -0.261, 0.832),
        ],
        0.013,
        amber,
    )
    d.rope(
        [
            (0.912, -0.183, 0.835),
            (1.196, -0.181, 0.877),
            (1.263, -0.114, 0.944),
            (1.389, -0.137, 0.969),
            (1.542, -0.214, 0.906),
            (1.709, -0.224, 0.834),
        ],
        0.011,
        rubber,
    )


def crash_bar(d):
    # Distinct swept Jackal bumper with the grille twisted off its upper mounts.
    with d.at((2.053, 0.052, 0.421), rot_z(-7.0)):
        d.cut((0.0, 0.0, -0.038), (0.225, 1.821, 0.331), cast, 0.039, metal)
        d.cut((0.076, 0.048, 0.155), (0.18, 0.792, 0.417), basalt, 0.051, forge)
        if d.far:
            return
        d.mark((0.171, 0.051, 0.157), NY, Z, 0.574, 0.29, pitch, 0.051)
        d.logo((0.176, 0.059, 0.168), NY, Z, 0.18, sun)
        d.cut((0.109, 0.641, 0.157), (0.191, 0.417, 0.311), jackal, 0.037, flame)
        d.mark((0.209, 0.64, 0.154), NY, Z, 0.344, 0.19, pitch, 0.027)
        d.cut((0.167, 0.631, 0.153), (0.098, 0.187, 0.134), crazed, 0.021, frost)
        d.cut((0.053, -0.624, 0.061), (0.14, 0.362, 0.187), patina, 0.019, metal)
        d.bar((0.16, -0.813, -0.133), (0.146, 0.817, -0.044), 0.156, 0.128, forge)
        if not d.near:
            return
        a, b = (0.211, -0.425, -0.201), (0.241, 0.437, -0.12)
        d.bar(a, b, 0.179, 0.162, metal, 0.034 if d.hero else 0.0, edge=titanium)
        d.tube((0.172, 0.904, -0.031), (0.144, 0.946, 0.413), 0.037, cast, metal)
        d.rope(
            [
                (0.119, 0.873, -0.044),
                (0.184, 0.856, 0.354),
                (0.13, 0.788, 0.42),
                (0.009, 0.646, 0.487),
                (-0.231, 0.662, 0.419),
            ],
            0.043,
            pitch,
        )
        d.split(
            (0.086, -0.834, 0.0),
            (0.116, -0.52, 0.045),
            (0.228, -0.879, 0.199),
            (0.197, -0.52, 0.192),
            X,
            rust,
            0.06,
            0.021,
            6,
            0.019,
        )
        if not d.hero:
            return
        for sign in (-1, 1):
            y = 0.583 if sign > 0 else -0.671
            z = -0.198 if sign > 0 else -0.27
            d.rope(
                [
                    (0.038, y - 0.054, z + 0.139),
                    (0.126, y - 0.058, z + 0.048),
                    (0.126, y - 0.028, z),
                    (0.142, y + 0.073, z + 0.007),
                    (0.115, y + 0.116, z + 0.13),
                ],
                0.024,
                sun,
            )
        for i in range(6):
            p = mix(a, b, 0.127 + i * 0.149)
            d.rod(move(p, X, 0.086), move(p, X, 0.101), 0.037, coal, 7)
        for s in (-1, 1):
            d.rod(
                (0.221, 0.637 + s * 0.136, 0.156), (0.243, 0.637 + s * 0.136, 0.156), 0.04, metal if s > 0 else soot, 7
            )
        d.hose(
            [
                (0.139, -0.532, 0.104),
                (0.197, -0.573, 0.04),
                (0.249, -0.719, -0.081),
                (0.267, -0.737, -0.314),
                (0.171, -0.769, -0.389),
            ],
            0.014,
            amber,
            6,
        )
        d.hose(
            [
                (0.142, -0.576, 0.121),
                (0.154, -0.704, 0.159),
                (0.187, -0.929, 0.113),
                (0.177, -1.12, -0.087),
                (0.01, -1.171, -0.186),
            ],
            0.021,
            soot,
            6,
        )
        d.scratches((0.173, 0.03, 0.309), NY, Z, 0.574, 0.061, 11, 0.021)
        d.buckle((0.172, -0.307, 0.223), X, 0.027, exposed)
        d.buckle((0.173, 0.387, 0.219), X, 0.031, galv)


def body(lod):
    d = Hulk(lod, 671)
    chassis(d)
    tailpack(d)
    cabin(d)
    power_bay(d)
    crash_bar(d)
    d.burn((1.491, -0.321, 0.821), (0.911, 0.922, 0.794))
    d.burn((-0.394, 0.39, 0.932), (1.002, 0.93, 0.761))
    d.burn((-1.881, -0.603, 0.49), (0.761, 0.661, 0.734))
    if d.far:
        for s in (-1, 1):
            d.box((-0.013, 1.026 * s, 0.174), (2.391, 0.164, 0.191), cast)
        d.box((2.261, 0.0, 0.331), (0.173, 1.617, 0.219), forge)
    d.cover(-0.092, -0.063, 1.796, 1.845, 1.132)
    d.cover(-0.17, -0.281, 1.277, 1.027, 1.392, -3.0)
    d.cover(-1.591, -0.013, 1.378, 2.104, 0.945)
    d.cover(1.38, 0.118, 1.151, 1.028, 0.867)
    d.cover(1.411, 0.977, 0.936, 0.497, 0.766, -13.0)
    d.cover(2.116, 0.019, 0.401, 1.873, 0.669, -7.0)
    d.cover(1.47, -0.551, 1.007, 0.324, 0.654, -6.0)
    d.cover(1.31, -0.896, 0.911, 0.477, 0.317, -8.0)
    return d


def tire(lod):
    """The loose left-front tire, twisted rim still in place."""
    d = Hulk(lod, 147)
    origin = (1.52, -0.95, 0.49)
    with d.at(origin, rot_z(180.0)):

        def bias(x, y, z):
            dent = np.exp(-(((x + 0.231) / 0.144) ** 2) - ((z - 0.322) / 0.143) ** 2)
            return x + 0.051 * dent, y - 0.046 * dent, z - 0.062 * dent

        d.include(live.wheel(lod + 1), bias)
        d.rod((0.0, -0.231, 0.0), (0.0, -0.113, 0.0), 0.122, metal, d.n)
        if d.near:
            d.rod((0.0, -0.261, 0.0), (0.0, -0.196, 0.0), 0.078, cast, 8)
            d.rod((0.0, -0.292, 0.0), (0.0, -0.217, 0.0), 0.043, bronzebolt, 6)
            d.split(
                (-0.363, 0.144, 0.139),
                (-0.251, 0.148, 0.272),
                (-0.401, 0.239, 0.147),
                (-0.267, 0.257, 0.293),
                Y,
                rubber,
                0.038,
                0.033,
                6,
                0.013,
                flake,
            )
        if d.hero:
            for k in range(6):
                a = tau * k / 6.0
                d.pin((0.097 * cos(a), -0.231, 0.097 * sin(a)), NY, 0.017, galv)
    d.burn((1.242, -1.01, 0.721), (0.481, 0.478, 0.527))
    return d


bronzebolt = copper


def door(lod):
    """Right-hand door with flared buckling around the torn upper mount."""
    d = Hulk(lod, 319)
    sill_panel(d, 1)
    d.cut((-0.116, 0.816, 0.863), (0.928, 0.101, 0.224), soot, 0.038, cast)
    d.cut((0.223, 0.754, 0.971), (0.313, 0.063, 0.071), metal, 0.018)
    if d.near:
        d.mark((-0.211, 0.757, 0.893), NX, Z, 0.363, 0.089, rubber, 0.024)
        d.split(
            (-0.756, 0.862, 0.647),
            (-0.461, 0.862, 0.644),
            (-0.726, 0.69, 0.349),
            (-0.471, 0.657, 0.503),
            NY,
            cast,
            0.069,
            0.023,
            7,
            0.021,
            exposed,
        )
        d.rope(
            [
                (-0.434, 0.798, 0.852),
                (-0.546, 0.679, 0.811),
                (-0.623, 0.663, 0.772),
                (-0.767, 0.621, 0.633),
                (-0.844, 0.759, 0.428),
            ],
            0.019,
            pitch,
        )
    else:
        d.bar((-0.681, 0.866, 0.64), (-0.652, 0.661, 0.417), 0.227, 0.047, cast)

    def warp(x, y, z):
        fold = np.clip((x - 0.367) * 1.391, 0.0, 1.0)
        x, z = x - 0.074 * fold, z - 0.123 * fold
        return x, y + 0.124 * x + 0.086 * (z - 0.711), z

    d.distort(warp)
    d.burn((0.61, 0.91, 0.94), (0.568, 0.831, 1.077))
    return d
