"""DART 26. The front end has folded halfway under the laid-over frame."""

from math import cos, sin

import dart
import numpy as np
from drydock import NX, NY, ORIGIN, X, Y, Z, add, mix, move, rot_x, rot_y, rot_z, unit
from scar_detail import (
    Hulk,
    amber,
    blue,
    brass0,
    cast,
    coal,
    copper,
    crazed,
    exposed,
    fiber,
    flake,
    flame,
    forge,
    galv,
    grit,
    husk,
    indigo,
    leather,
    lightgray,
    metal,
    mirrored,
    paper,
    pitch,
    rubber,
    rust,
    shade,
    soot,
    steelblue,
    sun,
    titanium,
)


def down(x, y, z):
    # The tail bends upward at the seat joint. The steering bush is kicked
    # to port while the near side of the battery case buckles under it.
    dent = np.exp(-(((x - 0.161) / 0.216) ** 2) - ((z - 0.516) / 0.211) ** 2)
    tail = np.clip((-x - 0.489) * 2.11, 0.0, 1.0)
    nose = np.clip((x - 0.248) * 3.94, 0.0, 1.0)
    px = x * 0.947 - 0.062 * nose - 0.019 * y
    py = 0.558 - 0.902 * z + 0.274 * y - 0.103 * tail - 0.047 * nose
    pz = 0.068 + 0.861 * y + 0.222 * z - 0.061 * dent - 0.072 * tail - 0.06 * nose
    return px, py, pz


def laid(p):
    return tuple(float(q) for q in down(*p))


def hub(d, rear):
    anchor = (-0.736, 0.171, 0.143) if rear else (0.779, 0.218, 0.173)
    with d.at(anchor, rot_z(-7.0 if rear else 27.0)), d.at(ORIGIN, rot_x(77.0 if rear else 68.0)):
        # The original knurled tires and molded wheel faces carry
        # a flat spot and different degrees of radial compression.
        def warp(x, y, z):
            dent = np.exp(-(((x - 0.286) / 0.182) ** 2) - ((z - 0.016) / 0.22) ** 2)
            k = 1.031 if d.lod >= 2 else 1.0
            return (k * 0.969 * x - 0.077 * dent, 0.91 * y - 0.053 * dent, k * 0.934 * z + 0.031 * x)

        d.include(dart.wheel((1, 2, 3, 3)[d.lod], rear), warp)
        if d.hero:
            # The inner rim is bent away from the bead at the leading edge.
            h = 0.076 if rear else 0.063
            for j in range(9):
                a = 0.871 + j * 0.522
                where = (0.217 * cos(a), h, 0.217 * sin(a))
                d.stripe(where, Y, 0.047, 0.013, cast, up=(cos(a), 0.0, sin(a)))
            d.rod((0.0, h, 0.0), (0.0, h + 0.062, 0.0), 0.057, forge, 10, 0.008, titanium)
            d.rod((0.0, h + 0.056, 0.0), (0.0, h + 0.073, 0.0), 0.034, titanium, 6)
            d.rod((0.0, h + 0.07, 0.0), (0.0, h + 0.089, 0.0), 0.017, coal, 7)
    return anchor


def mainframe(d):
    if d.far:
        d.bar((-0.996, 0.0, 0.958), (-0.441, 0.0, 0.878), 0.298, 0.169, indigo)
        d.bar((-0.466, 0.0, 0.878), (-0.107, 0.0, 0.854), 0.224, 0.134, leather)
        d.bar((-0.213, 0.0, 0.456), (0.218, 0.0, 0.614), 0.317, 0.447, cast)
        d.bar((-0.739, 0.0, 0.349), (-0.097, 0.0, 0.427), 0.251, 0.11, cast)
        d.bar((-0.749, 0.0, 0.824), (-0.144, 0.0, 0.434), 0.196, 0.053, metal)
        d.bar((-0.152, 0.0, 0.832), (0.366, 0.0, 0.939), 0.338, 0.223, blue)
        d.bar((0.274, 0.0, 0.621), (0.399, 0.0, 0.988), 0.326, 0.173, blue)
        return
    for func, levels in (
        (dart.chassis, (0, 1, 2)),
        (dart.shoulders, (0, 1, 2)),
        (dart.saddle, (1, 1, 2)),
        (dart.stern, (1, 2, 2)),
    ):
        source = dart.Bike(levels[d.lod])
        func(source)
        d.include(source)
    d.include(dart.swingarm((1, 2, 3)[d.lod]))
    # Empty rack with a peeled strap. The portable roll falls separately.
    d.cut((-0.779, 0.0, 0.981), (0.34, 0.354, 0.049), forge, 0.011, metal)
    for s in (-1, 1):
        d.bar((-0.931, 0.159 * s, 0.97), (-0.66, 0.159 * s, 1.015), 0.033, 0.043, cast)
        d.pin((-0.689, 0.145 * s, 1.027), Z, 0.012, titanium)
    if d.near:
        d.cut((-0.8, 0.0, 1.009), (0.211, 0.221, 0.019), pitch, 0.004)
        left = [
            (-0.931, 0.111, 0.996),
            (-0.844, 0.131, 1.051),
            (-0.797, 0.195, 1.061),
            (-0.751, 0.228, 0.942),
            (-0.687, 0.235, 0.917),
        ]
        d.sheet(left, [move(q, X, 0.044) for q in left], Y, leather, rust, husk, 0.007, False)
        d.rope(
            [(-0.263, 0.043, 0.773), (-0.312, 0.061, 0.663), (-0.339, 0.014, 0.61), (-0.369, 0.086, 0.519)], 0.024, sun
        )
        d.tube((-0.211, 0.0, 0.804), (-0.342, 0.0, 0.494), 0.028, metal)
        d.split(
            (-0.161, 0.155, 0.793),
            (0.054, 0.16, 0.936),
            (-0.127, 0.211, 0.712),
            (0.089, 0.197, 0.846),
            Y,
            indigo,
            0.035,
            0.01,
            8,
            0.009,
            galv,
        )
        if d.hero:
            d.scratches((0.173, 0.163, 0.978), X, Z, 0.223, 0.083, 21, 0.019)
            d.scratches((0.228, 0.164, 0.829), X, Z, 0.098, 0.034, 9, 0.013)
            d.mark((-0.332, 0.108, 0.858), X, Z, 0.132, 0.029, leather, 0.007)
            d.scratches((-0.535, 0.138, 0.903), X, Z, 0.115, 0.084, 12, 0.026)
            d.split(
                (-0.486, 0.111, 0.929),
                (-0.291, 0.106, 0.874),
                (-0.446, 0.075, 0.993),
                (-0.337, 0.068, 0.973),
                Z,
                leather,
                0.03,
                0.01,
                6,
                0.007,
                flake,
            )
            axis = unit((-0.131, 0.0, -0.31))
            for i in range(6):
                a = mix((-0.211, 0.0, 0.804), (-0.342, 0.0, 0.494), 0.144 + 0.114 * i)
                d.rod(a, move(a, axis, 0.013), 0.049, flame, 9)


def yoke_damage(d, front):
    # In the settled attitude the front rails meet a kinked load loop and the
    # two split slider sockets on the wheel. The steering head is gone.
    root = laid((0.413, 0.0, 1.023))
    d.tube(move(root, Z, -0.109), move(root, Z, 0.109), 0.059, cast, metal)
    if d.hero:
        d.rod(move(root, Z, 0.082), move(root, Z, 0.122), 0.047, titanium, 10)
        d.rod(move(root, Z, 0.12), move(root, Z, 0.128), 0.036, coal, 10)
    for side in (-1, 1):
        base = add(root, (0.021, -0.016, side * 0.084))
        knuckle = (0.557 + 0.014 * side, -0.17 - 0.065 * side, 0.138 + 0.076 * side)
        end = add(front, (0.041 * side, -0.017 * side, 0.076 * side))
        d.tube(base, knuckle, 0.031, indigo, titanium)
        d.tube(knuckle, end, 0.026, galv, metal)
        d.tube(end, mix(end, knuckle, 0.584), 0.046, indigo, blue)
        if d.far:
            continue
        d.tube(base, mix(base, knuckle, 0.613), 0.043, cast, forge)
        d.tube(mix(knuckle, end, 0.182), mix(knuckle, end, 0.326), 0.039, brass0)
        if not d.near:
            continue
        d.tube(mix(knuckle, end, 0.432), mix(knuckle, end, 0.651), 0.051, blue)
        d.rod(add(knuckle, (0.0, 0.0, -0.031)), move(knuckle, Z, 0.031), 0.041, forge, 7)
        if d.hero:
            for t in (0.397, 0.461, 0.545, 0.577):
                d.rod(mix(base, knuckle, t), mix(base, knuckle, t + 0.022), 0.046, metal, 8)
    d.tube(move(front, Z, -0.08), move(front, Z, 0.108), 0.04, metal)
    if not d.near:
        d.bar((0.544, -0.125, 0.277), (0.857, -0.178, 0.101), 0.081, 0.093, blue)
        d.bar((0.851, -0.178, 0.104), (1.087, -0.049, 0.114), 0.081, 0.086, indigo)
        return
    # Torn remains of the wheel guard curled away from a broken fixing.
    top = [
        (0.551, -0.106, 0.227),
        (0.659, -0.124, 0.197),
        (0.751, -0.186, 0.104),
        (0.852, -0.16, 0.057),
        (0.949, -0.106, 0.036),
    ]
    lip = [
        (0.527, -0.123, 0.308),
        (0.661, -0.179, 0.257),
        (0.759, -0.231, 0.199),
        (0.831, -0.217, 0.159),
        (0.981, -0.168, 0.112),
    ]
    d.sheet(top, lip, NY, blue, lightgray, indigo, 0.017)
    d.split(top[-1], lip[-1], (1.043, -0.063, 0.078), (1.132, -0.04, 0.159), NY, indigo, 0.039, 0.017, 5, 0.013)
    d.rope(
        [root, (0.403, -0.263, 0.334), (0.559, -0.181, 0.244), (0.646, -0.039, 0.212), (0.769, 0.153, 0.261), front],
        0.014,
        rubber,
    )
    if d.hero:
        for i, col in enumerate((copper, coal, sun)):
            d.rope(
                [
                    move(root, Y, i * 0.009),
                    (0.32, -0.438, 0.325 - i * 0.018),
                    (0.402, -0.365, 0.402),
                    (0.483, -0.334, 0.338 - i * 0.011),
                    (0.495 + i * 0.029, -0.365 - i * 0.023, 0.227 + i * 0.019),
                ],
                0.006,
                col,
                5,
            )
        for i in range(3):
            a = mix(lip[i], lip[i + 1], 0.21)
            b = mix(lip[i], lip[i + 1], 0.89)
            d.bar(a, b, 0.012, 0.014, paper)
        d.rope(
            [(0.508, -0.197, 0.209), (0.626, -0.165, 0.296), (0.639, -0.077, 0.248), (0.732, 0.036, 0.209)], 0.009, coal
        )


def exposed_cells(d):
    """Buckled cover, collapsed fins and cabling in the torn bodywork."""
    if d.far:
        d.box((0.146, 0.187, 0.307), (0.231, 0.205, 0.083), soot)
        return
    # Right-hand battery bed. In the fallen pose this is the upper surface.
    d.cut((0.146, 0.187, 0.298), (0.234, 0.185, 0.077), soot, 0.008, metal)
    for i in range(6 if d.near else 3):
        x = 0.043 + i * (0.039 if d.near else 0.071)
        d.bar((x, 0.128, 0.325), (x + 0.018, 0.25, 0.357 - 0.007 * i), 0.024, 0.033, amber if i % 2 else flake)
    if not d.near:
        return
    d.split(
        (0.04, 0.216, 0.331),
        (0.207, 0.211, 0.315),
        (0.021, 0.321, 0.318),
        (0.192, 0.316, 0.392),
        Z,
        indigo,
        0.041,
        0.016,
        8,
        0.014,
        exposed,
    )
    d.split(
        (0.092, 0.096, 0.344),
        (0.224, 0.088, 0.329),
        (0.124, 0.043, 0.412),
        (0.234, 0.021, 0.371),
        Y,
        soot,
        0.039,
        0.023,
        7,
        0.011,
        flake,
    )
    d.rope(
        [
            (0.113, 0.083, 0.237),
            (0.061, 0.191, 0.252),
            (0.009, 0.293, 0.276),
            (0.046, 0.37, 0.229),
            (0.288, 0.413, 0.139),
            (0.403, 0.309, 0.056),
            (0.581, 0.213, 0.197),
        ],
        0.017,
        coal,
    )
    if d.hero:
        for i, c in enumerate((amber, forge, flake, coal)):
            d.rope(
                [
                    (0.216, 0.195, 0.311),
                    (0.286, 0.18 + i * 0.016, 0.32),
                    (0.303, 0.151, 0.319 + i * 0.008),
                    (0.231, 0.04, 0.34 + i * 0.014),
                    (0.21, -0.087, 0.294),
                ],
                0.008,
                c,
                6,
            )
            d.buckle((0.048 + 0.036 * i, 0.187, 0.349), Z, 0.012, forge)
        for i, c in enumerate((amber, coal)):
            d.rope(
                [
                    (0.063, 0.236, 0.34),
                    (0.195, 0.277 + i * 0.031, 0.274),
                    (0.294, 0.322 + i * 0.017, 0.218),
                    (0.41, 0.247, 0.131),
                    (0.467, 0.15, 0.032 + i * 0.04),
                ],
                0.009,
                c,
            )
        d.rope(
            [
                (-0.432, 0.027, 0.206),
                (-0.49, -0.007, 0.142),
                (-0.543, -0.098, 0.097),
                (-0.601, -0.24, 0.043),
                (-0.694, -0.322, 0.193),
            ],
            0.017,
            rubber,
        )
        for x in (-0.475, -0.571):
            d.rod((x, -0.029, 0.149), (x - 0.071, -0.001, 0.183), 0.022, metal, 7)


def body(lod):
    d = Hulk(lod, 346)
    frame = Hulk(lod, 119)
    mainframe(frame)
    d.include(frame, down)
    hub(d, True)
    front = hub(d, False)
    yoke_damage(d, front)
    exposed_cells(d)
    d.burn((0.177, 0.138, 0.286), (0.394, 0.254, 0.407))
    d.burn((-0.503, -0.27, 0.232), (0.489, 0.237, 0.263))
    d.burn((0.618, -0.091, 0.192), (0.357, 0.25, 0.171))
    d.cover(-0.702, 0.169, 0.614, 0.589, 0.204, -6.0)
    d.cover(-0.563, -0.302, 0.816, 0.268, 0.268, -9.0)
    d.cover(-0.016, -0.048, 0.679, 0.716, 0.352, -8.0)
    d.cover(0.729, 0.211, 0.613, 0.593, 0.241, 17.0)
    d.cover(0.476, -0.212, 0.553, 0.211, 0.283, 56.0)
    return d


def fork(lod):
    """Detached upper fork crown with a shattered instrument cowl."""
    d = Hulk(lod, 1286)
    with d.at((0.493, 0.0, 1.078), rot_y(-12.0)):
        for s in (-1, 1):
            a = (0.0, s * 0.118, -0.205 + (s < 0) * 0.083)
            b = (-0.013, s * 0.118, 0.107)
            d.tube(a, b, 0.036, forge, titanium)
            d.tube(a, mix(a, b, 0.297), 0.029, brass0)
            d.cut((0.0, s * 0.108, 0.051), (0.159, 0.083, 0.091), indigo, 0.011, metal)
            if d.near:
                d.pin((0.0, s * 0.123, 0.111), Z, 0.026, titanium)
                d.tube(move(a, Z, -0.026), a, 0.026, metal)
        d.cut((0.0, 0.0, 0.024), (0.124, 0.341, 0.074), cast, 0.013, galv)
        outline = [(-0.142, 0.111), (-0.066, -0.099), (0.069, -0.101), (0.151, 0.073), (0.103, 0.187), (-0.109, 0.162)]
        d.prism((0.091, 0.0, 0.0), Y, Z, outline, 0.149, blue, 0.018 if d.hero else 0.0, indigo)
        d.mark((0.169, 0.0, 0.056), NY, Z, 0.197, 0.133, shade, 0.039)
        if d.near:
            d.split(
                (0.163, 0.086, 0.096),
                (0.164, -0.094, 0.109),
                (0.218, 0.059, 0.188),
                (0.19, -0.107, 0.145),
                X,
                indigo,
                0.029,
                0.013,
                5,
                0.009,
            )
            for i in (-1, 0, 1):
                d.rod((0.172, i * 0.053, 0.038), (0.18, i * 0.053, 0.04), 0.019, crazed, 7)
            d.rod((-0.18, -0.204, 0.134), (0.005, 0.046, 0.078), 0.019, metal, 7)
            d.rope(
                [(-0.041, -0.084, -0.014), (-0.102, -0.163, -0.017), (-0.19, -0.127, 0.053), (-0.225, -0.033, 0.129)],
                0.011,
                coal,
            )
            d.rope([(-0.043, -0.099, -0.044), (-0.089, -0.203, -0.073), (-0.218, -0.148, -0.032)], 0.008, sun)
        else:
            d.bar((-0.18, -0.204, 0.134), (0.005, 0.046, 0.078), 0.038, 0.039, metal)
        if not d.hero:
            d.bar((-0.041, -0.084, -0.014), (-0.182, -0.152, 0.021), 0.019, 0.021, rubber)
            d.bar((-0.182, -0.152, 0.021), (-0.225, -0.033, 0.129), 0.021, 0.021, rubber)
        if d.hero:
            d.logo((0.169, 0.0, -0.048), NY, Z, 0.033, paper)
            d.scratches((0.174, 0.0, 0.038), NY, Z, 0.161, 0.078, 14, 0.019)
    d.burn((0.431, -0.151, 1.04), (0.183, 0.27, 0.15))
    return d


def pack(lod):
    """Scorched removable rear kit roll with a torn tie-down."""
    d = Hulk(lod, 227)
    with d.at((-0.784, 0.0, 1.091), rot_y(-7.5)):
        d.lathe(
            ORIGIN,
            Y,
            [(-0.201, 0.087), (-0.166, 0.109), (-0.062, 0.116), (0.132, 0.109), (0.199, 0.083)],
            leather,
            (14, 9, 7)[lod],
            [grit, fiber, leather, husk],
        )
        for s in (-1, 1):
            with d.at(ORIGIN, mirrored(s)):
                d.rod((0.0, 0.086, 0.0), (0.0, 0.122, 0.0), 0.122, sun, d.n)
                d.rod((0.0, 0.201, 0.0), (0.0, 0.211, 0.0), 0.073, cast, d.n)
                d.stripe((0.0, 0.216, 0.0), Y, 0.073, 0.047, blue, 0.011)
                if d.near:
                    d.cut((0.0, 0.103, 0.119), (0.076, 0.058, 0.031), forge, 0.007, steelblue)
                    d.tube((0.0, 0.211, -0.014), (0.0, 0.227, -0.014), 0.018, titanium)
        d.bar((-0.014, -0.094, 0.13), (0.044, 0.109, 0.151), 0.031, 0.029, coal)
        if d.near:
            d.sheet(
                [(-0.064, -0.098, 0.083), (-0.12, -0.114, 0.061), (-0.169, -0.149, 0.02), (-0.128, -0.191, -0.104)],
                [(-0.041, -0.063, 0.097), (-0.109, -0.081, 0.067), (-0.182, -0.104, 0.016), (-0.154, -0.148, -0.108)],
                NX,
                leather,
                grit,
                rust,
                0.008,
                False,
            )
        else:
            d.bar((-0.078, -0.084, 0.093), (-0.168, -0.114, 0.016), 0.046, 0.027, grit)
            d.bar((-0.16, -0.122, 0.016), (-0.142, -0.175, -0.107), 0.041, 0.023, grit)
        if d.hero:
            for j in range(6):
                d.mark((0.01, (j - 2.5) * 0.021, 0.116), Y, X, 0.009, 0.038, grit)
            d.mark((0.116, 0.0, 0.013), NY, Z, 0.137, 0.076, coal, 0.022)
            d.stamp((0.12, 0.0, 0.012), X, "26", 0.047, paper, width=0.619)
    d.burn((-0.739, -0.18, 1.053), (0.17, 0.178, 0.133))
    return d
