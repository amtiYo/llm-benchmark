"""Wind, travel and suspension gear for the island SKYLINE cable service."""

from math import cos, pi, sin, tau

from drydock import ORIGIN, P, X, Y, Z, brass, bright, iron, mix, rot_y, scale, steel
from skyline_detail import (
    CableWorks,
    ash,
    badge,
    basalt,
    bronz,
    brushed,
    ceramic,
    clay,
    coal,
    cold,
    coral,
    diagonal,
    frame,
    gray,
    hot,
    ivory,
    orange,
    pearl,
    petrol,
    plate,
    red,
    rubber,
    scar,
    warm,
    weather_chips,
    yellow,
)
from skyline_stage import AXLE, HOOK, PIN

cast = P("606b69", 0.517, 0.56, tex=4, freq=1.727)
alloy = P("adb4ae", 0.347, 0.78, tex=4, freq=1.812)
anvil = P("273339", 0.54, 0.47, tex=4, freq=1.513)
ironoxide = P("87452d", 0.667, 0.25, tex=4, freq=1.576)


def stirrup(d):
    """Fixed to the car. A clevis on the head accepts the swaying hanger."""
    d.rod(
        (0.0, -0.157, HOOK[2]),
        (0.0, 0.157, HOOK[2]),
        0.189,
        frame,
        (18, 10, 7, 5)[d.lod],
        0.026 if d.hero else 0.0,
        brushed,
    )
    if d.near:
        d.box((0.0, 0.0, 6.357), (0.262, 0.251, 0.296), ceramic, 0.035 if d.hero else 0.0, ivory)
    else:
        d.box((0.0, 0.0, 6.34), (0.31, 0.223, 0.348), ceramic)
    for s in (-1, 1):
        with d.at(ORIGIN, (scale(X, s), Y, Z)):
            # Flared seats transmit the hanger load to the roof spine.
            d.box((1.023, 0.0, 2.796), (0.384, 0.784, 0.151), cast, 0.026 if d.hero else 0.0, gray)
            if d.lod == 3:
                d.bar((1.038, 0.0, 2.806), (0.037, 0.0, 6.494), 0.168, 0.181, ceramic, up=X)
                continue
            d.box((1.032, 0.0, 2.912), (0.273, 0.574, 0.143), orange, 0.028 if d.hero else 0.0, hot)
            for t in (-1, 1):
                d.bar(
                    (1.034, t * 0.218, 2.911),
                    (0.761, t * 0.057, 3.939),
                    0.116,
                    0.131,
                    ash,
                    0.016 if d.hero else 0.0,
                    up=X,
                    edge=ceramic,
                )
            # Slim hollow casting with a laminated weather cap.
            arm = [(0.023, 6.351), (0.691, 3.826), (0.873, 3.813), (0.19, 6.239), (0.115, 6.414)]
            d.prism(ORIGIN, X, Z, arm, 0.162, ceramic, 0.014 if d.hero else 0.0, ivory)
            d.box((0.799, 0.0, 3.795), (0.224, 0.286, 0.192), orange, 0.018 if d.hero else 0.0)
            if not d.near:
                continue
            for t in (-1, 1):
                d.screw((1.015, t * 0.333, 2.871), Z, 0.036, steel)
                d.mark((1.018, t * 0.398, 2.802), scale(X, t), Z, 0.226, 0.058, yellow, 0.012)
                # Recessed web and a long tapered enamel stripe.
                d.plate(
                    (0.0, t * 0.085, 0.0),
                    scale(X, t),
                    Z,
                    [(x * t, z) for x, z in ((0.131, 6.12), (0.692, 3.955), (0.775, 3.955), (0.193, 6.13))],
                    frame,
                )
                d.plate(
                    (0.0, t * 0.089, 0.0),
                    scale(X, t),
                    Z,
                    [(x * t, z) for x, z in ((0.161, 6.098), (0.346, 5.403), (0.39, 5.39), (0.187, 6.111))],
                    yellow,
                )
                d.screw((0.807, t * 0.149, 3.799), scale(Y, t), 0.048, plate)
                d.screw((0.246, t * 0.086, 5.883), scale(Y, t), 0.021, plate)
            d.rod((0.801, -0.166, 3.795), (0.801, 0.166, 3.795), 0.057, cast, 8)
            # A chrome strut and gaiter brace each side of the torsion bar.
            a, b = (0.282, s * 0.211, 2.948), (0.771, s * 0.127, 3.804)
            d.rod(a, b, 0.032, plate, 7)
            d.rod(a, mix(a, b, 0.629), 0.056, petrol, 8, 0.009 if d.hero else 0.0, cast)
            d.box(a, (0.144, 0.108, 0.107), frame, 0.014 if d.hero else 0.0)
            if not d.hero:
                continue
            for k in (0.076, 0.414, 0.55):
                d.rod(mix(a, b, k), mix(a, b, k + 0.041), 0.061, alloy, 8)
            d.hose(
                [
                    (0.378, -s * 0.014, 2.903),
                    (0.711, -s * 0.139, 3.917),
                    (0.618, -s * 0.11, 4.259),
                    (0.074, -s * 0.137, 6.211),
                    (0.056, -s * 0.142, 6.459),
                ],
                0.017,
                iron,
                6,
            )
            d.box((0.799, -s * 0.213, 3.797), (0.155, 0.098, 0.142), frame, 0.018, cast)
            d.rod((0.799, -s * 0.199, 3.797), (0.799, -s * 0.273, 3.797), 0.054, bronz, 10)
            d.rod((0.799, -s * 0.264, 3.797), (0.799, -s * 0.284, 3.797), 0.039, bright, 6)
            for z in (4.144, 4.852, 5.559):
                x = 0.767 - (z - 3.831) * 0.274
                with d.at((x, 0.0, z), rot_y(-15.27)):
                    d.box(ORIGIN, (0.198, 0.221, 0.062), gray, 0.011, alloy)
    if d.lod == 3:
        d.box((0.0, 0.0, 4.123), (1.172, 0.169, 0.714), orange)
    else:
        d.bar((-0.804, 0.0, 3.824), (0.804, 0.0, 3.824), 0.164, 0.162, frame, 0.022 if d.hero else 0.0)
        d.bar((-0.613, 0.0, 4.479), (0.608, 0.0, 4.479), 0.116, 0.104, brushed, 0.011 if d.hero else 0.0)
        d.box((0.0, 0.0, 4.148), (0.98, 0.126, 0.59), orange, 0.045 if d.hero else 0.0, hot)
        for t in (-1, 1):
            d.mark((0.0, t * 0.067, 4.156), scale(X, t), Z, 0.919, 0.531, red, 0.076)
            if d.near:
                badge(d, (0.0, t * 0.074, 4.159), scale(X, t), Z, 0.391, ivory)
                d.mark((0.0, t * 0.089, 3.827), scale(X, t), Z, 0.812, 0.062, coal)
                d.mark((0.0, t * 0.091, 3.827), scale(X, t), Z, 0.655, 0.038, pearl, 0.011)
                d.screw((0.399, t * 0.071, 3.95), scale(Y, t), 0.022, brushed)
                d.screw((-0.399, t * 0.071, 4.349), scale(Y, t), 0.022, brushed)
                if d.hero:
                    weather_chips(d, (0.0, t * 0.078, 3.946), scale(X, t), Z, 0.691, 0.081, 8, scar, 0.031)
    if d.near:
        # Bonding strap running down the inside of the hanger.
        d.hose(
            [
                (0.11, 0.014, 6.463),
                (-0.272, 0.099, 5.335),
                (-0.29, 0.111, 5.163),
                (0.0, 0.039, 4.467),
                (0.011, 0.021, 4.201),
            ],
            0.021,
            coal,
            7,
        )


def ring(d, inner, outer, w, finish, n, edge=None):
    """Annulus with solid wheel lips. Positive Y runs along the axle."""
    d.lathe(
        ORIGIN,
        Y,
        [(-w, inner), (-w, outer), (w, outer), (w, inner), (-w, inner)],
        finish,
        n,
        [finish, edge or finish, finish, edge or finish],
        False,
    )


def wedge(d, r, depth, start, end, y, s, mat, n=4):
    def xy(angle, radius):
        return (radius * cos(angle) * s, radius * sin(angle))

    for j in range(n):
        a, b = start + (end - start) * j / n, start + (end - start) * (j + 1) / n
        pts = [xy(a, r), xy(a, r + depth), xy(b, r + depth), xy(b, r)]
        d.plate((0.0, s * y, 0.0), scale(X, s), Z, pts, mat)


def wheel(lod):
    """Double-lipped trolley wheel. The rope runs in the central groove."""
    d = CableWorks(lod, 874)
    n = (22, 14, 9, 7)[lod]
    if lod == 3:
        d.rod((0.0, -0.116, 0.0), (0.0, 0.116, 0.0), 0.355, cast, n)
        return d
    if lod == 2:
        d.lathe(
            ORIGIN,
            Y,
            [(-0.111, 0.399), (-0.052, 0.399), (-0.041, 0.355), (0.041, 0.355), (0.052, 0.399), (0.111, 0.399)],
            gray,
            n,
            [brushed, rubber, cast, rubber, brushed],
        )
        return d
    profile = [
        (-0.103, 0.277),
        (-0.122, 0.372),
        (-0.119, 0.399),
        (-0.069, 0.416),
        (-0.043, 0.377),
        (-0.019, 0.355),
        (0.019, 0.355),
        (0.043, 0.377),
        (0.069, 0.416),
        (0.119, 0.399),
        (0.122, 0.372),
        (0.103, 0.277),
    ]
    materials = [cast, alloy, iron, cast, brushed, cast, brushed, cast, iron, alloy, cast]
    if not d.hero:
        sel = (0, 2, 3, 5, 6, 8, 9, 11)
        profile = [profile[i] for i in sel]
        materials = [materials[i] for i in sel[:-1]]
    d.lathe(ORIGIN, Y, profile, petrol, n, materials)
    d.rod((0.0, -0.152, 0.0), (0.0, 0.152, 0.0), 0.143, frame, 14 if d.hero else 8, 0.014 if d.hero else 0.0, brushed)
    for s in (-1, 1):
        wedge(d, 0.312, 0.046, 0.09, 1.76, 0.126, s, yellow, 5 if d.hero else 3)
        if not d.hero:
            continue
        wedge(d, 0.314, 0.048, pi + 0.114, pi + 0.517, 0.127, s, ivory, 3)
        for j in range(6):
            with d.at(ORIGIN, rot_y(j * 60.0)):
                d.mark((0.214, s * 0.108, 0.0), scale(X, s), Z, 0.151, 0.064, cast, 0.021)
                d.buckle((0.198, s * 0.11, 0.0), scale(Y, s), 0.019, plate)
    return d


def trolley(lod):
    """A two-wheel articulated truck. The car hangs from the low central pin."""
    d = CableWorks(lod, 907)
    n = (14, 9, 7, 4)[lod]
    d.rod((0.0, -0.342, PIN[2]), (0.0, 0.342, PIN[2]), 0.111, cast, n)
    for sign in (-1, 1):
        x = sign * AXLE[0]
        d.rod((x, -0.334, AXLE[2]), (x, 0.334, AXLE[2]), 0.083, steel, n)
    for s in (-1, 1):
        with d.at(ORIGIN, (X, scale(Y, s), Z)):
            # Load spreader across the axle pins.
            d.box((0.0, 0.244, 0.406), (1.758, 0.108, 0.183), frame, 0.019 if d.hero else 0.0, gray)
            for t in (-1, 1):
                x = t * AXLE[0]
                d.bar(
                    (x, 0.249, 0.402),
                    (0.0, 0.249, -0.637),
                    0.118,
                    0.164,
                    orange,
                    0.018 if d.hero else 0.0,
                    up=(1.0, 0.0, 0.0),
                    edge=hot,
                )
            if lod == 3:
                continue
            d.rod((0.0, 0.184, PIN[2]), (0.0, 0.337, PIN[2]), 0.184, coral, n, 0.019 if d.hero else 0.0, hot)
            d.rod((0.0, 0.299, PIN[2]), (0.0, 0.372, PIN[2]), 0.121, frame, n, 0.014 if d.hero else 0.0, cast)
            d.box((0.0, 0.215, -0.129), (0.875, 0.122, 0.11), frame, 0.017 if d.hero else 0.0, brushed)
            # Terminal retaining clamp with a view slot for the cable.
            d.box((0.0, 0.232, 0.119), (0.526, 0.147, 0.213), ceramic, 0.031 if d.hero else 0.0, ash)
            if not d.near:
                continue
            d.box((0.0, 0.238, -0.016), (0.451, 0.167, 0.081), brushed, 0.011 if d.hero else 0.0)
            d.rod((0.0, 0.332, PIN[2]), (0.0, 0.384, PIN[2]), 0.094, bronz, 8)
            d.rod((0.0, 0.381, PIN[2]), (0.0, 0.406, PIN[2]), 0.061, plate, 6)
            d.mark((0.0, 0.319, 0.122), X, Z, 0.393, 0.123, petrol, 0.027)
            diagonal(d, (0.0, 0.323, 0.124), X, Z, 0.348, 0.09, 5)
            d.box((0.0, 0.222, 0.286), (0.21, 0.141, 0.161), frame, 0.021 if d.hero else 0.0)
            d.box((0.0, 0.251, 0.413), (0.567, 0.116, 0.176), basalt, 0.019 if d.hero else 0.0, cast)
            d.mark((0.0, 0.318, 0.414), X, Z, 0.463, 0.123, petrol, 0.016)
            d.mark((0.0, 0.321, 0.397), X, Z, 0.337, 0.039, cold, 0.013)
            for t in (-1, 1):
                x = AXLE[0] * t
                d.rod((x, 0.199, AXLE[2]), (x, 0.342, AXLE[2]), 0.144, cast, n, 0.014 if d.hero else 0.0, alloy)
                d.rod((x, 0.33, AXLE[2]), (x, 0.366, AXLE[2]), 0.115, coal, n)
                d.rod((x, 0.363, AXLE[2]), (x, 0.392, AXLE[2]), 0.073, brushed, 8)
                d.rod((x, 0.377, AXLE[2]), (x, 0.412, AXLE[2]), 0.048, alloy, 6)
                if not d.hero:
                    continue
                d.bar((x, 0.323, 0.386), (0.0, 0.323, -0.612), 0.014, 0.042, red, up=X)
                d.buckle((0.164 * t, 0.353, -0.411), Y, 0.034, alloy)
                d.buckle((0.413 * t, 0.326, -0.077), Y, 0.024, brass)
                d.buckle((0.579 * t, 0.336, 0.192), Y, 0.029, alloy)
                d.buckle((0.178 * t, 0.322, 0.46), Y, 0.017, bright)
            if d.hero:
                d.hose(
                    [
                        (-0.698, 0.354, 0.449),
                        (-0.607, 0.344, 0.621),
                        (-0.29, 0.303, 0.611),
                        (-0.129, 0.332, 0.514),
                        (0.089, 0.337, 0.513),
                        (0.219, 0.36, 0.594),
                        (0.639, 0.334, 0.606),
                        (0.761, 0.332, 0.531),
                    ],
                    0.019,
                    coal,
                    7,
                )
                d.hose(
                    [(0.192, 0.312, 0.226), (0.333, 0.352, 0.315), (0.479, 0.367, 0.308), (0.619, 0.352, 0.371)],
                    0.014,
                    red,
                    6,
                )
                d.hose(
                    [
                        (-0.188, 0.288, 0.199),
                        (-0.302, 0.344, 0.237),
                        (-0.501, 0.341, 0.174),
                        (-0.497, 0.343, 0.066),
                        (-0.337, 0.319, -0.061),
                    ],
                    0.013,
                    coal,
                    6,
                )
                weather_chips(d, (0.016, 0.366, -0.666), X, Z, 0.141, 0.064, 6, ironoxide, 0.011)
    if lod == 3:
        d.box((0.0, 0.0, 0.634), (0.566, 0.551, 0.339), red)
    else:
        d.box((0.0, 0.0, 0.691), (0.564, 0.561, 0.228), red, 0.053 if d.hero else 0.0, coral)
        d.box((0.0, 0.0, 0.547), (0.381, 0.556, 0.142), cast, 0.021 if d.hero else 0.0, alloy)
    if d.near:
        for s in (-1, 1):
            d.mark((0.0, s * 0.284, 0.684), scale(X, s), Z, 0.434, 0.151, orange, 0.047)
            if d.hero:
                d.stamp((0.0, s * 0.292, 0.684), scale(Y, s), "SL 04", 0.076, ivory, slant=0.132)
                d.buckle((0.221, s * 0.286, 0.691), scale(Y, s), 0.024, plate)
                d.buckle((-0.221, s * 0.286, 0.691), scale(Y, s), 0.024, plate)
            d.rod((0.0, s * 0.189, 0.121), (0.0, s * 0.086, 0.121), 0.047, cast, 8)
        d.rod((0.0, 0.0, 0.759), (0.0, 0.0, 0.86), 0.089, coal, 10)
        d.rod((0.0, 0.0, 0.842), (0.0, 0.0, 0.953), 0.067, warm, 10, 0.014 if d.hero else 0.0)
        if d.hero:
            for j in range(-3, 4):
                d.mark((j * 0.049, 0.0, 0.809), Y, X, 0.346, 0.023, petrol, 0.009)
            # Narrow idlers just above the line.
            d.rod((0.0, -0.113, 0.121), (0.0, 0.113, 0.121), 0.069, rubber, 10)
            d.rod((0.0, -0.151, -0.131), (0.0, 0.151, -0.131), 0.077, cast, 10)
    return d


def drive(lod):
    """Powered, cast ten-spoke bullwheel with an inspection stripe on the rim."""
    d = CableWorks(lod, 716)
    n = (32, 20, 13, 9)[lod]
    if lod == 3:
        d.rod((0.0, -0.153, 0.0), (0.0, 0.153, 0.0), 1.473, red, n)
        return d
    if lod == 2:
        ring(d, 1.178, 1.471, 0.154, orange, n, cast)
    else:
        profile = [
            (-0.163, 1.188),
            (-0.188, 1.403),
            (-0.166, 1.473),
            (-0.079, 1.478),
            (-0.056, 1.435),
            (-0.028, 1.404),
            (0.028, 1.404),
            (0.056, 1.435),
            (0.079, 1.478),
            (0.166, 1.473),
            (0.188, 1.403),
            (0.163, 1.188),
            (0.114, 1.171),
            (-0.114, 1.171),
            (-0.163, 1.188),
        ]
        mats = [orange, hot, brushed, cast, iron, brushed, iron, cast, brushed, hot, orange, ash, red, ash]
        if lod == 1:
            keep = (0, 2, 3, 5, 6, 8, 9, 11, 13, 14)
            profile = [profile[i] for i in keep]
            mats = [mats[i] for i in keep[:-1]]
        d.lathe(ORIGIN, Y, profile, orange, n, mats, False)
        ring(d, 0.672, 0.754, 0.123, cast, n, brushed)
    d.rod((0.0, -0.196, 0.0), (0.0, 0.196, 0.0), 0.378, red, n, 0.036 if d.hero else 0.0, hot)
    count = 10 if lod < 2 else 6
    for j in range(count):
        with d.at(ORIGIN, rot_y(-j * 360.0 / count)):
            if d.hero:
                # Deep stamped web flared toward the central boss.
                poly = [(0.309, -0.153), (0.511, -0.136), (1.201, -0.047), (1.224, 0.139), (0.376, 0.104)]
                d.prism(ORIGIN, X, Z, poly, 0.162, red, 0.021, hot)
                for s in (-1, 1):
                    d.bar(
                        (0.327, s * 0.097, -0.061),
                        (1.195, s * 0.097, 0.061),
                        0.039,
                        0.061,
                        coral,
                        0.008,
                        up=Y,
                        edge=orange,
                    )
                    d.buckle((1.291, s * 0.188, 0.0), scale(Y, s), 0.038, brushed)
                    d.buckle((0.327, s * 0.199, 0.0), scale(Y, s), 0.031, plate)
            else:
                d.bar((0.295, 0.0, 0.0), (1.217, 0.0, 0.054), 0.164, 0.186 if lod == 1 else 0.26, red, up=Z)
    if d.near:
        for s in (-1, 1):
            d.rod((0.0, 0.172 * s, 0.0), (0.0, 0.219 * s, 0.0), 0.257, brushed, n, 0.014 if d.hero else 0.0, plate)
            d.rod((0.0, 0.208 * s, 0.0), (0.0, 0.241 * s, 0.0), 0.195, coal, 16)
            for j in range(4):
                a = j * pi * 0.5 + 0.053
                wedge(d, 1.245, 0.083, a, a + 0.385, 0.194, s, ivory, 5 if d.hero else 3)
                wedge(d, 1.245, 0.083, a + 0.438, a + 0.481, 0.194, s, yellow, 1)
                wedge(d, 1.245, 0.083, a + 0.527, a + 0.581, 0.194, s, yellow, 1)
            if d.hero:
                wedge(d, 1.357, 0.037, 0.035, tau - 0.034, 0.19, s, clay, 32)
                for j in range(10):
                    a = tau * (j + 0.5) / 10.0
                    wedge(d, 1.212, 0.019, a - 0.075, a + 0.075, 0.186, s, scar, 3)
    return d
