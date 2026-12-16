"""KITE 11 · twin-ring island utility racer. Figure-eight silhouette overhead."""

import itertools
import sys
from math import cos, radians, sin

import console as avionics
from drydock import (
    NX,
    NY,
    NZ,
    ORIGIN,
    Dock,
    P,
    X,
    Y,
    Z,
    add,
    alloy,
    black,
    bright,
    corner_rect,
    go,
    graph,
    ink,
    iron,
    led,
    light,
    mix,
    move,
    rot_z,
    rubber,
    scale,
    seal,
    shadow,
    steel,
    stop,
    unit,
)

carbon = P("24323a", 0.51, 0.52, tex=4)
basalt = P("34444a", 0.42, 0.61)
frame = P("4f6064", 0.43, 0.57, tex=4)
iron0 = P("616a6a", 0.47, 0.72, tex=4)
capped = P("859193", 0.36, 0.71)
satin = P("b7bebb", 0.34, 0.73)
cool = P("cecec2", 0.4, 0.31)
ceramic = P("ebe7d8", 0.39, 0.26)
taxi = P("efaf29", 0.45, 0.19)
gold = P("fdc849", 0.47, 0.28)
ochre0 = P("cb761f", 0.43, 0.3)
chev = P("d75b26", 0.49, 0.31, tex=4)
unlit = P("152027", 0.56, 0.36)
olive = P("495852", 0.59, 0.23, tex=4)
smoke = P("152d3a", 0.14, 0.6, tex=5)
visor = P("173e50", 0.13, 0.53, tex=5)
thermal = P("4a5a5f", 0.58, 0.51, tex=4)
cooler = light("58dfff", 5.49)
plasma = light("98f5ff", 6.9)
sideglow = light("4ca5ff", 4.39)
vent = light("ff5731", 5.91)
running = light("ffd541", 3.65)
sweep = light("61edef", 3.6)
halogen = light("f3f5ff", 5.5)


def mirror(s):
    return (X, scale(Y, s), Z)


def wing(s):
    x, y, z, c, h = s
    return [
        (x + u * c, y, z + v * h)
        for u, v in (
            (-0.511, -0.032),
            (-0.444, -0.206),
            (0.272, -0.419),
            (0.438, -0.383),
            (0.504, -0.085),
            (0.474, 0.251),
            (0.219, 0.491),
            (-0.111, 0.349),
            (-0.483, 0.153),
        )
    ]


def bodyring(x, w, b, h, k=0.196):
    return [
        (x, w * u, b + (h - b) * v)
        for u, v in (
            (-0.556, 0),
            (0.556, 0),
            (0.813, 0.107),
            (0.976, 0.302),
            (1, 0.57),
            (0.859, 0.811),
            (0.592, 0.969),
            (0.322, 1),
            (-0.322, 1),
            (-0.592, 0.969),
            (-0.859, 0.811),
            (-1, 0.57),
            (-0.976, 0.302),
            (-0.813, 0.107),
        )
    ]


def mark_ring(d, p, r0, r1, first, extent, n, color, zface=1):
    for i in range(n):
        a, b = [radians(first + extent * (i + j) / n) for j in (0, 1)]
        d.face(
            [add(p, (r * cos(t), r * sin(t), 0)) for t, r in ((a, r0), (a, r1), (b, r1), (b, r0))],
            color,
            scale(Z, zface),
        )


def rotor(lod=0):
    d = Dock(lod)
    if lod == 3:
        d.rod((0, 0, -0.078), (0, 0, 0.148), 0.26, taxi, 6)
        for j in range(7):
            with d.at(ORIGIN, rot_z(j * 360 / 7)):
                for z, n in ((0.013, Z), (-0.013, NZ)):
                    d.face([(0.19, -0.108, z), (0.19, 0.109, z), (1.36, -0.017, z), (1.36, -0.207, z)], graph, n)
        return d
    n = (24, 14, 9)[lod]
    # Rotor thickness stays within the 11 cm clearance to the caged stator.
    profile = [(-0.113, 0.216), (-0.057, 0.267), (0.09, 0.271), (0.133, 0.227), (0.18, 0.142), (0.193, 0.082)]
    if lod == 2:
        profile = [(-0.092, 0.243), (0.087, 0.243), (0.163, 0.123)]
        d.lathe(ORIGIN, Z, profile, graph, n, [iron, taxi], (iron, cool))
    else:
        d.lathe(ORIGIN, Z, profile, graph, n, [iron, basalt, taxi, gold, capped], (frame, carbon))
    for j in range(7):
        with d.at(ORIGIN, rot_z(j * 360 / 7)):
            strips = [
                (0.19, 0.012, 0.124, 0.021),
                (0.446, 0.081, 0.217, 0.024),
                (0.845, 0.073, 0.189, 0.017),
                (1.142, -0.014, 0.179, 0.014),
                (1.27, -0.071, 0.153, 0.013),
                (1.368, -0.132, 0.119, 0.012),
            ]
            if lod == 2:
                strips = [strips[k] for k in (0, 2, 4, 5)]
            rings = [
                [
                    (x, y + w * u, h * v)
                    for u, v in ((-0.51, 0.74), (0.49, -1), (0.501, -0.122), (0.426, 0.474), (-0.479, 1.44))
                ]
                for x, y, w, h in strips
            ]
            if lod == 2:
                for i, (a, b) in enumerate(itertools.pairwise(rings)):
                    mat = taxi if i == 2 else graph
                    d.face([a[0], a[1], b[1], b[0]], mat, NZ)
                    d.face([a[-1], a[3], b[3], b[-1]], mat, Z)
                continue
            d.loft(
                rings,
                graph,
                lambda i, k: taxi if i == 4 else iron if i == 3 else carbon if k != 2 else capped,
                caps=(None, ochre0),
            )
            if lod == 0:
                d.rod((0.104, 0, 0), (0.364, 0.052, 0.003), 0.059, frame, 8, 0.009, capped)
                d.rod((0.269, 0.032, 0.012), (0.38, 0.063, 0.021), 0.042, satin, 8)
                d.buckle((0.19, 0, 0.154), Z, 0.021, capped, 6)
    if lod == 0:
        d.rod((0, 0, 0.179), (0, 0, 0.207), 0.114, carbon, 18, 0.006, capped)
        d.mark((0, 0, 0.212), Y, X, 0.121, 0.046, taxi)
    return d


def lift_ring(d, s):
    level = d.lod
    n = (44, 24, 16)[level]
    k = 0.014 if level == 0 else 0
    with d.at((0, 3.05, 1.89)):
        # Open annulus with inlet lip, recessed guidance light and faceted exhaust.
        profile = [
            (-0.325, 1.49),
            (-0.247, 1.583),
            (-0.152, 1.602),
            (0.051, 1.609),
            (0.154, 1.572),
            (0.209, 1.493),
            (0.17, 1.433),
            (0.067, 1.404),
            (-0.131, 1.411),
            (-0.253, 1.422),
            (-0.325, 1.49),
        ]
        colors = [frame, iron0, basalt, carbon, taxi, gold, capped, shadow, iron, basalt]
        if level == 2:
            profile = [profile[i] for i in (0, 2, 4, 6, 8, 10)]
            colors = [frame, basalt, taxi, carbon, iron]
        d.lathe(ORIGIN, Z, profile, basalt, n, colors, False)
        # Motor spindle and three fixed support arms are underneath the swept disk.
        if level < 2:
            d.lathe(
                ORIGIN,
                Z,
                [
                    (-0.493, 0.158),
                    (-0.435, 0.239),
                    (-0.303, 0.288),
                    (-0.226, 0.306),
                    (-0.173, 0.252),
                    (-0.118, 0.228),
                    (-0.104, 0.126),
                ],
                iron,
                18 if not level else 9,
                [carbon, frame, sideglow, alloy, basalt, rib0],
                (carbon, None),
            )
        else:
            d.rod((0, 0, -0.441), (0, 0, -0.125), 0.227, frame, 7)
        for j in range(3):
            with d.at(ORIGIN, rot_z(j * 120 + 90)):
                if level == 2:
                    d.bar((0.163, 0, -0.296), (1.51, 0, -0.244), 0.135, 0.121, iron)
                else:
                    d.bar((0.193, 0, -0.298), (1.497, 0, -0.246), 0.114, 0.131, basalt, k, edge=alloy)
                    d.bar((0.229, 0.029, -0.363), (1.482, 0.029, -0.309), 0.048, 0.038, taxi)
                    if level == 0:
                        d.box((1.373, 0, -0.277), (0.258, 0.183, 0.137), iron, k, capped)
                        d.rod((0.325, -0.062, -0.331), (1.417, -0.062, -0.286), 0.021, metal, 7)
        if level < 2:
            for j in range(6):
                a = j * 60 + 7.5
                mark_ring(d, (0, 0, -0.327), 1.455, 1.531, a, 45, 6 if level == 0 else 3, cooler, -1)
                mark_ring(d, (0, 0, 0.213), 1.476, 1.547, a, 41, 6 if level == 0 else 3, carbon if j % 3 else ceramic)
        # Forward and rear ring housings and outer running lamps.
        for j in (-1, 1):
            with d.at(ORIGIN, rot_z(90 + j * 90)):
                d.prism((1.532, 0, -0.063), X, Y, corner_rect(0.131, 0.433, 0.076), 0.441, carbon, k * 1.1, iron0)
                d.box((1.553, 0, 0.147), (0.234, 0.596, 0.158), taxi, k, gold)
                d.mark((1.56, 0, 0.233), Y, X, 0.417, 0.093, graph, 0.021)
                d.mark((1.704, 0, -0.064), NY, Z, 0.653, 0.174, unlit, 0.046)
                d.mark((1.71, 0, -0.061), NY, Z, 0.552, 0.086, vent if j == 1 else halogen, 0.021)
                if level == 0:
                    for m in (-1, 1):
                        d.box((1.585, m * 0.379, -0.033), (0.223, 0.111, 0.259), iron0, 0.019, capped)
                        d.buckle((1.702, m * 0.379, 0.011), X, 0.027, steel)
                        d.buckle((1.702, m * 0.379, -0.087), X, 0.027, steel)
                    for i in range(5):
                        d.mark((1.717, 0.101 * (i - 2), -0.061), NY, Z, 0.024, 0.107, basalt)
        d.box((0, 1.593, -0.1), (0.547, 0.224, 0.299), taxi, k, gold)
        d.mark((0, 1.71, -0.089), X, Z, 0.416, 0.151, shadow, 0.038)
        d.mark((0, 1.717, -0.092), X, Z, 0.331, 0.077, go if s > 0 else stop, 0.017)
        if level == 2:
            return
        # The clamp lugs, nut sets and caution bars give scale even in motion.
        for j in range(12):
            with d.at(ORIGIN, rot_z(j * 30 + 15)):
                d.box((1.599, 0, -0.061), (0.073, 0.159, 0.229), iron0, k * 0.46, capped)
                if level == 0:
                    d.buckle((1.639, 0, 0.013), X, 0.021, steel)
                    d.buckle((1.639, 0, -0.129), X, 0.021, steel)
                    d.prism((1.516, 0, 0.178), X, Y, corner_rect(0.103, 0.061, 0.023), 0.11, carbon, 0.009, iron)
                    d.buckle((1.512, 0, 0.236), Z, 0.023, satin)
                    d.mark((1.639, 0, -0.067), NY, Z, 0.081, 0.039, taxi, 0.008)
        if level == 0:
            # Thin diffuser strip and broken warning arrows on outboard quarter panels
            d.lathe(ORIGIN, Z, [(-0.121, 1.602), (-0.082, 1.615), (-0.042, 1.615)], metal, n, [iron0, frame], False)
            for i in range(6):
                with d.at(ORIGIN, rot_z(27 + i * 24)):
                    d.mark((1.621, 0, 0.019), NY, Z, 0.259, 0.053, seal, 0.009)
                    for j in range(4):
                        d.mark((1.626, (j - 1.5) * 0.056, 0.018), NY, Z, 0.029, 0.028, gold)
            for i in (-1, 1):
                with d.at(ORIGIN, rot_z(90 + i * 30)):
                    d.box((1.602, 0, 0.012), (0.117, 0.512, 0.33), thermal, 0.02, capped)
                    d.mark((1.669, 0, 0.014), NY, Z, 0.421, 0.209, basalt, 0.021)
                    u = Y if s == -1 else NY
                    d.label((1.675, 0, 0.014), u, Z, "11", 0.141, ink, width=0.606)
            d.logo((0, 0, -0.499), X, Y, 0.139, ceramic)


rib0 = P("566267", 0.45, 0.65)
metal = P("7b8687", 0.38, 0.73)


def brace(d, s):
    level = d.lod
    k = 0.016 if level == 0 else 0
    # Short pylons, rotor junctions and deep side inlet stacks.
    specs = [
        (0.109, 0.741, 1.796, 2.973, 0.762),
        (0.046, 1.148, 1.882, 2.556, 0.608),
        (-0.009, 1.471, 1.904, 1.984, 0.509),
        (-0.039, 1.621, 1.914, 1.596, 0.381),
    ]
    d.loft(
        [wing(a) for a in specs],
        carbon,
        lambda i, j: taxi if j in (2, 6) else cool if j == 5 else carbon if j in (0, 1, 7, 8) else frame,
        caps=(graph, iron),
    )
    d.rod((0.011, 0.979, 1.864), (0.011, 1.517, 1.864), 0.419, frame, 18 if not level else 8)
    d.prism((-0.043, 1.397, 1.942), X, Z, corner_rect(0.682, 0.267, 0.131), 0.283, basalt, k, taxi)
    d.mark((-0.048, 1.399, 2.221), X, NY, 0.972, 0.144, taxi, 0.032)
    if level == 2:
        return
    d.bar((-1.032, 1.127, 1.989), (-0.792, 1.619, 1.979), 0.091, 0.084, bright, k * 0.54, edge=frame)
    d.bar((1.028, 1.12, 2.034), (0.716, 1.648, 1.972), 0.079, 0.077, metal, k * 0.49, edge=frame)
    for i in range(5):
        d.mark((-0.317 + i * 0.141, 1.405, 2.228), X, NY, 0.071, 0.122, graph, 0.014)
    if not level:
        for i in (-1, 1):
            d.box((0.515 * i, 1.357, 2.199), (0.172, 0.217, 0.106), frame, 0.012, capped)
            d.buckle((0.515 * i, 1.352, 2.256), Z, 0.029, steel)
            d.rod((0.433 * i, 1.015, 2.096), (0.471 * i, 1.36, 2.207), 0.037, metal, 9, 0.006, satin)
            d.rod((0.524 * i, 1.016, 1.76), (0.526 * i, 1.362, 1.687), 0.058, iron, 9, 0.006, steel)
        d.hose(
            [
                (-0.422, 1.163, 2.132),
                (-0.403, 1.236, 2.189),
                (-0.226, 1.257, 2.228),
                (0.163, 1.258, 2.217),
                (0.367, 1.231, 2.199),
                (0.439, 1.153, 2.101),
            ],
            0.021,
            chev,
            6,
        )


def center(d, cabin=False):
    level = d.lod
    k = 0.021 if level == 0 else 0
    # Main battery fuselage and the aft fairing. Separate lower chin beneath canopy.
    stations = [
        (-3.432, 0.421, 1.204, 1.883),
        (-3.154, 0.632, 1.026, 2.111),
        (-2.914, 0.707, 0.905, 2.184),
        (-2.228, 0.937, 0.698, 2.331),
        (-1.688, 1.006, 0.477, 2.38),
        (-0.813, 1.081, 0.383, 2.461),
        (0.377, 1.018, 0.323, 2.479),
        (0.832, 0.976, 0.322, 2.425),
        (1.211, 0.886, 0.396, 2.316),
    ]
    if level == 2:
        stations = [stations[i] for i in (0, 2, 4, 6, 8)]

    def bodymat(i, j):
        if j == 0:
            return unlit
        if j in (1, 13, 2, 12):
            return frame if i % 2 else basalt
        if j in (3, 11):
            return carbon if i != 1 else taxi
        if j in (4, 10):
            return cool
        if j in (5, 9):
            return frame
        return basalt

    d.loft([bodyring(*a) for a in stations], carbon, bodymat, caps=(graph, basalt), smooth=True)
    under = [
        (0.774, 0.901, 0.307, 1.126),
        (1.259, 0.913, 0.274, 1.062),
        (2.136, 0.859, 0.36, 0.991),
        (2.857, 0.771, 0.501, 0.956),
        (3.321, 0.597, 0.579, 1.01),
        (3.674, 0.415, 0.68, 1.043),
        (3.855, 0.222, 0.761, 0.984),
    ]
    belly = [bodyring(*a) for a in under]
    if cabin:
        # Deep pedal box behind the nose fairing, within the outer chine.
        for ring in belly[1:5]:
            for i in range(6, 10):
                x, y, z = ring[i]
                ring[i] = (x, y, min(z, 0.816))
    d.loft(
        belly,
        carbon,
        lambda i, j: taxi if j in (4, 10) else frame if j in (3, 11) else carbon,
        caps=(graph, iron),
        smooth=True,
    )
    # Dorsal heat-exchanger fairing and three engine louvers bands
    top = [
        (-2.943, 0.427, 1.978, 2.352),
        (-2.133, 0.618, 2.237, 2.557),
        (-0.626, 0.715, 2.292, 2.636),
        (0.323, 0.647, 2.312, 2.629),
        (0.911, 0.533, 2.265, 2.526),
    ]
    rings = [[(x, y, z + (b + h) * 0.5) for y, z in corner_rect(w, (h - b) * 0.5, 0.077)] for x, w, b, h in top]
    d.loft(rings, frame, lambda i, j: taxi if j in (2, 6) else graphite if j == 4 else frame, caps=(basalt, carbon))
    d.box((-0.83, 0, 2.579), (2.329, 1.094, 0.171), midnight, k, capped)
    d.mark((-0.71, 0, 2.671), Y, X, 0.902, 1.342, seal, 0.076)
    d.label((-0.354, 0, 2.681), Y, X, "11", 0.541, ink, width=0.647, spacing=0.112, slant=0.122)
    d.logo((-1.063, 0, 2.683), Y, X, 0.297, taxi)
    d.box((-1.71, 0, 2.655), (0.409, 0.923, 0.132), basalt, k, metal)
    for i in range(4):
        d.mark((-1.854 + 0.096 * i, 0, 2.729), Y, X, 0.734, 0.047, shadow, 0.009)
    # Aft twin exhaust collar and belly surface
    d.prism((-3.409, 0, 1.584), Y, Z, corner_rect(0.603, 0.346, 0.137), 0.278, frame, k, metal)
    d.mark((-3.555, 0, 1.584), Y, Z, 1.057, 0.533, unlit, 0.113)
    for j in (-1, 1):
        d.prism((-3.498, j * 0.247, 1.597), Y, Z, corner_rect(0.209, 0.182, 0.067), 0.178, carbon, k, iron0)
        d.mark((-3.598, j * 0.247, 1.597), Y, Z, 0.337, 0.269, sideglow, 0.069)
        d.mark((-3.611, j * 0.247, 1.597), Y, Z, 0.287, 0.178, cooler, 0.048)
        d.mark((-3.623, j * 0.247, 1.597), Y, Z, 0.227, 0.098, plasma, 0.026)
        if level == 0:
            for dz in (-0.11, 0, 0.11):
                d.mark((-3.629, j * 0.247, 1.597 + dz), Y, Z, 0.357, 0.014, frame)
            for z in (1.468, 1.712):
                d.buckle((-3.563, 0.473 * j, z), NX, 0.03, steel)
    d.rod((-3.276, 0, 2.147), (-3.267, 0, 2.273), 0.103, iron, 10)
    d.rod((-3.275, 0, 2.233), (-3.276, 0, 2.343), 0.08, stop, 10)
    if level == 2:
        d.box((0.398, 0, 0.316), (2.747, 1.019, 0.194), basalt)
        d.bar((-1.88, 0.013, 2.703), (-2.082, 0.013, 3.072), 0.049, 0.049, frame)
        d.rod((3.227, 0, 0.293), (3.227, 0, 0.622), 0.186, carbon, 6)
        return
    d.box((0.398, 0, 0.316), (2.747, 1.019, 0.194), basalt, k, metal)
    d.mark((0.492, 0, 0.21), X, Y, 1.973, 0.891, carbon, 0.138)
    d.label((0.464, 0, 0.207), X, Y, "KITE", 0.339, ink, width=0.612, slant=0.143)
    d.box((0.907, 0, 2.497), (0.432, 0.913, 0.193), taxi, k, gold)
    d.mark((1.126, 0, 2.514), NY, Z, 0.743, 0.091, iron, 0.019)
    for j in range(6):
        d.mark((1.132, (j - 2.5) * 0.113, 2.513), NY, Z, 0.071, 0.048, halogen)
    if level == 0:
        d.box((-2.387, 0, 2.529), (0.614, 0.726, 0.118), frame, k, metal)
        d.mark((-2.39, 0, 2.595), Y, X, 0.648, 0.473, graph, 0.037)
        for j in range(6):
            d.mark((-2.551 + j * 0.061, 0, 2.603), Y, X, 0.594, 0.021, iron0)
        d.rod((-1.88, 0.013, 2.703), (-2.036, 0.013, 2.987), 0.031, frame, 8, 0.008, capped)
        d.rod((-2.031, 0.013, 2.982), (-2.081, 0.013, 3.079), 0.023, chev, 8)
        d.box((0.488, 0, 0.252), (0.668, 0.932, 0.067), midnight, 0.011, capped)
        for j in range(3):
            d.mark((-0.74 + j * 0.182, 0, 0.203), X, Y, 0.061, 0.692, metal, 0.018)
        d.box((-3.342, 0, 1.134), (0.314, 0.726, 0.087), graph, 0.011, capped)
        d.mark((-3.513, 0, 1.133), Y, Z, 0.594, 0.037, vent, 0.008)
        # Guidance array and anti-collision emitter in the chin
        d.lathe(
            (3.227, 0, 0.633),
            Z,
            [(-0.351, 0.119), (-0.321, 0.171), (-0.204, 0.226), (-0.06, 0.213), (0.019, 0.199)],
            carbon,
            16,
            [frame, carbon, iron, frame],
            (steel, None),
        )
        d.rod((3.326, 0, 0.436), (3.454, 0, 0.436), 0.117, iron, 12, 0.017, metal)
        d.rod((3.419, 0, 0.439), (3.463, 0, 0.438), 0.082, smoke, 12, 0.008, metal)
        d.rod((3.464, 0, 0.44), (3.473, 0, 0.44), 0.045, sweep, 12)
        d.box((3.784, 0, 0.851), (0.177, 0.384, 0.156), basalt, 0.02, capped)
        d.mark((3.881, 0, 0.859), NY, Z, 0.278, 0.049, halogen, 0.011)


graphite = P("2f3c42", 0.58, 0.39, tex=4)
midnight = P("1c2a2f", 0.49, 0.52)


def rudder(d, s):
    level = d.lod
    # V-tail, compact enough for island landings. Striped endplates frame the chase camera.
    outer = [
        (-2.656, 0.644, 1.704, 1.432, 0.311),
        (-2.966, 1.114, 1.82, 1.559, 0.239),
        (-3.245, 1.613, 2.042, 1.13, 0.169),
        (-3.337, 1.773, 2.181, 0.884, 0.121),
    ]
    d.loft([wing(a) for a in outer], basalt, [basalt, cool, taxi], caps=(graph, iron))
    specs = [
        (-2.962, 1.179, 1.824, 1.633, 0.239),
        (-3.112, 1.358, 2.283, 1.463, 0.178),
        (-3.367, 1.644, 2.869, 1.033, 0.135),
        (-3.439, 1.724, 3.061, 0.942, 0.092),
    ]
    wings = [
        [
            (x + dx * c, y + dy * t, z)
            for dx, dy in (
                (-0.49, -0.231),
                (0.312, -0.5),
                (0.498, -0.195),
                (0.498, 0.197),
                (0.271, 0.501),
                (-0.509, 0.171),
            )
        ]
        for x, y, z, c, t in specs
    ]
    d.loft(wings, carbon, [carbon, basalt, taxi], caps=(iron, taxi))
    d.rod((-3.839, 1.734, 3.037), (-3.518, 1.734, 3.037), 0.037, go if s > 0 else stop, 7)
    d.rod((-3.775, 1.687, 2.13), (-3.401, 1.687, 2.13), 0.073, vent, 8)
    if level == 2:
        return
    d.rod((-3.799, 1.293, 2.062), (-3.906, 1.726, 3.029), 0.043, metal, 8)
    d.rod((-3.722, 1.337, 2.076), (-3.787, 1.731, 3.028), 0.025, chev, 7)
    d.rod((-2.114, 0.869, 1.86), (-3.057, 1.621, 2.138), 0.064, iron0, 9, 0.009, satin)
    u = NX if s == -1 else X
    v = unit((-0.149, 0.388, 1))
    d.label((-3.257, 1.598, 2.566), u, v, "11", 0.387, ink, width=0.64, spacing=0.149)
    if level == 0:
        d.rod((-3.681, 1.714, 2.859), (-2.855, 1.693, 2.859), 0.023, metal, 7)
        d.logo((-3.188, 1.388, 2.129), u, v, 0.156, taxi)
        d.box((-3.013, 1.833, 2.189), (0.339, 0.184, 0.128), basalt, 0.018, capped)
        d.mark((-3.014, 1.936, 2.188), X, Z, 0.241, 0.046, warm)
        d.rod((-3.022, 1.735, 2.219), (-3.014, 1.934, 2.214), 0.071, frame, 8)


warm = light("ff9237", 4.52)


def skid(d):
    level = d.lod
    k = 0.011 if level == 0 else 0
    # Compact cushion skids, not blocking the ownship view in low approaches.
    pts = [
        (-1.672, 0.91, 0.189),
        (-1.51, 0.918, 0.076),
        (-0.893, 0.918, 0.067),
        (1.849, 0.918, 0.067),
        (2.141, 0.895, 0.132),
        (2.333, 0.877, 0.282),
    ]
    d.hose(pts, 0.065, iron0, 9 if level == 0 else 6)
    for x in (-1.061, 1.579):
        d.box((x, 0.917, 0.086), (0.521, 0.184, 0.165), carbon, k, iron)
        d.bar((x, 0.907, 0.113), (x - 0.092, 0.622, 0.613), 0.116, 0.114, frame, k, edge=metal)
        if level == 2:
            d.bar((x - 0.169, 0.894, 0.111), (x - 0.278, 0.617, 0.605), 0.059, 0.063, metal)
            continue
        d.box((x, 0.921, 0.047), (0.573, 0.201, 0.078), seal, 0.008 if level == 0 else 0, graph)
        d.mark((x, 1.013, 0.11), X, Z, 0.364, 0.047, taxi, 0.007)
        d.rod((x - 0.169, 0.894, 0.111), (x - 0.278, 0.617, 0.605), 0.032, bright, 8)
        d.rod((x - 0.231, 0.742, 0.383), (x - 0.292, 0.596, 0.624), 0.051, iron0, 8, 0.006, capped)
        if level == 0:
            d.box((x - 0.171, 0.714, 0.578), (0.372, 0.242, 0.112), basalt, 0.027, iron)
            for i in (-1, 1):
                d.buckle((x + i * 0.172, 1.028, 0.116), Y, 0.024, steel)
            for i in range(4):
                z = 0.383 + i * 0.041
                d.rod(
                    (x - 0.231 - i * 0.011, 0.741 - i * 0.025, z),
                    (x - 0.235 - i * 0.011, 0.736 - i * 0.025, z + 0.018),
                    0.059,
                    taxi,
                    8,
                )
    if level == 0:
        d.box((0.327, 0.963, 0.128), (1.697, 0.16, 0.061), basalt, 0.011, capped)
        for i in range(9):
            d.mark((-0.309 + 0.165 * i, 0.973, 0.164), X, NY, 0.071, 0.113, shadow)


def cockpit_skin(d, cabin):
    level = d.lod
    k = 0.014 if level == 0 else 0
    # Panoramic visor in three layers. The open cockpit uses only the reinforcing
    # edge members. A lower sill lets the pilot see ground approaches directly.
    sections = [
        (1.073, 0.932, 1.007, 2.421),
        (1.469, 0.966, 0.947, 2.511),
        (2.142, 0.961, 0.908, 2.49),
        (2.806, 0.842, 0.839, 2.264),
        (3.213, 0.703, 0.866, 2.009),
        (3.534, 0.514, 0.91, 1.637),
        (3.744, 0.338, 0.934, 1.236),
        (3.783, 0.203, 0.914, 1.008),
    ]

    def hood(a):
        x, w, b, h = a
        return [
            (x, w * u, b + (h - b) * v)
            for u, v in (
                (-0.862, 0),
                (0.862, 0),
                (1, 0.186),
                (0.966, 0.599),
                (0.817, 0.833),
                (0.551, 0.966),
                (0.248, 1),
                (-0.248, 1),
                (-0.551, 0.966),
                (-0.817, 0.833),
                (-0.966, 0.599),
                (-1, 0.186),
            )
        ]

    rings = [hood(a) for a in sections]
    if not cabin:
        start = len(d.v)
        d.loft(
            rings,
            visor,
            lambda i, j: carbon if j == 0 else smoke if j in (1, 11) else visor,
            caps=(None, basalt),
            smooth=True,
        )
        for i in range(start, len(d.v)):
            p = d.v[i]
            if p[11] == 5:
                x, _y, z = p[:3]
                q = 0.71 + 0.23 * sin(2.07 * z - 1.87) + 0.27 * (z - 0.811) / 1.69
                d.v[i] = p[:-3] + visor.tint("55777f", 0.16 * max(0.0, 2 - x) + 0.03).shade(q).c
    d.prism((1.339, 0, 2.462), X, Y, corner_rect(0.365, 0.668, 0.149), 0.143, basalt, k, capped)
    d.mark((1.363, 0, 2.543), Y, X, 1.107, 0.436, carbon, 0.061)
    d.logo((1.383, 0, 2.548), Y, X, 0.288, taxi)
    # Swept left and right centerline arches with an open field over the nose.
    for i in (0, 1):
        if i == 0 and level == 2:
            continue
        for j in range(1, 11):
            a, b = rings[i][j], rings[i][j + 1]
            d.rod(a, b, 0.052 if i == 0 else 0.039, iron if i == 0 else carbon, 7 if level < 2 else 4)
    for j in (1, 0):
        for i in range(len(rings) - 1):
            d.rod(rings[i][j], rings[i + 1][j], 0.068, basalt, 8 if level < 2 else 4)
    if level == 2:
        return
    for j in () if cabin else (4, 9):
        for i in range(1, 6):
            a, b = rings[i][j], rings[i + 1][j]
            d.rod(a, b, 0.029 if cabin else 0.037, frame, 8)
            if level == 0:
                d.rod(move(a, Z, 0.028), move(b, Z, 0.028), 0.011, capped, 6)
        d.rod(rings[6][j], rings[7][j], 0.027, frame, 8)
    for i in range(1, 7):
        d.bar(rings[i][1], rings[i + 1][1], 0.094, 0.083, carbon, k, edge=iron0)
        d.bar(rings[i][0], rings[i + 1][0], 0.094, 0.083, carbon, k, edge=iron0)
    if cabin:
        for s in (-1, 1):
            with d.at(ORIGIN, mirror(s)):
                path = [
                    (1.462, 0.789, 2.231),
                    (2.041, 0.834, 2.207),
                    (2.536, 0.801, 2.145),
                    (2.798, 0.788, 2.097),
                    (2.96, 0.707, 1.984),
                    (3.112, 0.698, 1.78),
                    (3.217, 0.651, 1.597),
                    (3.289, 0.593, 1.352),
                    (3.347, 0.557, 0.979),
                ]
                d.hose(path, 0.041, frame, 10)
                d.hose([move(p, NY, 0.032) for p in path], 0.016, capped, 7)
                d.hose([move(p, Y, 0.035) for p in path], 0.018, graph, 7)
    if not cabin:
        # A low transverse canopy bow and double seal
        for j in range(1, 11):
            d.rod(rings[4][j], rings[4][j + 1], 0.027, carbon, 7)
        for j in (3, 10):
            for i in range(1, 4):
                d.rod(rings[i][j], rings[i + 1][j], 0.024, metal, 7)
    if level == 0 and not cabin:
        for j in (3, 10):
            pts = [rings[i][j] for i in (0, 1, 2)]
            d.hose(pts, 0.027, metal, 8)
            d.rod(pts[0], pts[1], 0.045, iron, 8, 0.008, capped)


def shoulders(d, s):
    level = d.lod
    k = 0.018 if level == 0 else 0
    # Pylon trim, radiator inlet and paired forward energy prisms.
    d.prism(
        (0, 0.948, 0),
        X,
        Z,
        [
            (-2.251, 1.209),
            (-1.934, 0.862),
            (-0.878, 0.631),
            (0.791, 0.604),
            (1.069, 0.849),
            (1.216, 1.298),
            (0.768, 1.667),
            (-1.589, 1.722),
        ],
        0.258,
        frame,
        k,
        capped,
    )
    d.prism(
        (0, 1.084, 0),
        X,
        Z,
        [(-1.832, 1.204), (-1.531, 0.878), (0.583, 0.861), (0.986, 1.154), (0.741, 1.513), (-1.554, 1.561)],
        0.083,
        basalt,
        k,
        iron,
    )
    d.plate(
        (0, 1.134, 0), X, Z, [(-1.717, 1.223), (-1.478, 0.962), (-0.163, 0.949), (-0.457, 1.482), (-1.436, 1.492)], taxi
    )
    u = NX if s == -1 else X
    if level < 2:
        d.label((-1.107, 1.141, 1.219), u, Z, "KITE", 0.219, black, width=0.635, slant=0.155)
        d.label((-0.456, 1.142, 1.13), u, Z, "11", 0.145, black, width=0.561, slant=0.146)
    d.prism(
        (0, 1.027, 0),
        X,
        Z,
        [(0.6, 0.849), (1.47, 0.712), (2.415, 0.807), (2.454, 1.013), (1.148, 1.281), (0.494, 1.265)],
        0.438,
        carbon,
        k,
        iron,
    )
    d.prism((1.839, 1.317, 1.093), Y, Z, corner_rect(0.193, 0.18, 0.092), 1.841, basalt, k, iron0)
    d.prism((1.866, 1.316, 1.226), Y, Z, corner_rect(0.187, 0.111, 0.059), 1.42, cool, k, ceramic)
    d.prism((2.703, 1.317, 1.093), Y, Z, corner_rect(0.212, 0.201, 0.104), 0.334, taxi, k, gold)
    d.mark((2.88, 1.317, 1.093), NY, Z, 0.319, 0.29, shadow, 0.064)
    d.mark((2.89, 1.317, 1.093), NY, Z, 0.251, 0.201, cooler, 0.05)
    d.mark((2.9, 1.317, 1.093), NY, Z, 0.2, 0.11, sideglow, 0.028)
    if level == 2:
        return
    d.mark((2.905, 1.317, 1.093), NY, Z, 0.123, 0.064, plasma, 0.021)
    d.box((1.21, 1.301, 1.089), (0.446, 0.457, 0.383), frame, k, metal)
    d.box((1.273, 1.306, 1.304), (0.487, 0.317, 0.123), basalt, k, metal)
    d.mark((1.264, 1.301, 1.373), Y, X, 0.21, 0.313, taxi, 0.037)
    d.mark((1.801, 1.514, 1.091), X, Z, 0.733, 0.119, seal, 0.041)
    d.mark((1.795, 1.519, 1.095), X, Z, 0.611, 0.039, sweep, 0.009)
    d.prism((-0.043, 1.136, 1.283), X, Z, corner_rect(0.399, 0.173, 0.082), 0.116, iron0, k, metal)
    d.mark((-0.021, 1.207, 1.289), X, Z, 0.672, 0.262, unlit, 0.047)
    for i in range(6):
        d.mark((-0.263 + i * 0.098, 1.213, 1.293), X, Z, 0.057, 0.198, frame, 0.008)
    if level == 0:
        for i in range(5):
            d.box((1.636 + i * 0.149, 1.304, 1.339), (0.076, 0.29, 0.034), iron, 0.006, capped)
            d.mark((1.63 + i * 0.149, 1.523, 1.096), X, Z, 0.026, 0.097, carbon)
        d.box((2.379, 1.318, 1.348), (0.164, 0.314, 0.087), frame, 0.01, metal)
        d.buckle((2.372, 1.288, 1.397), Z, 0.024, steel)
        d.rod((1.581, 1.142, 1.298), (2.528, 1.142, 1.301), 0.029, capped, 8, 0.005, metal)
        d.rod((1.581, 1.469, 1.298), (2.528, 1.469, 1.301), 0.029, capped, 8, 0.005, metal)
        for i in (-1, 1):
            d.box((2.689, 1.319 + 0.191 * i, 1.087), (0.217, 0.074, 0.154), basalt, 0.009, metal)
            d.mark((2.689, 1.327 + 0.226 * i, 1.087), X, Z, 0.101, 0.038, halogen, 0.009)
        for i in range(6):
            x = -1.636 + i * 0.209
            d.buckle((x, 1.129, 0.904), Y, 0.019, steel)
        d.hose(
            [(-1.723, 1.107, 1.579), (-1.592, 1.194, 1.646), (-0.657, 1.187, 1.689), (-0.364, 1.151, 1.607)],
            0.023,
            chrome,
            7,
        )
        d.rod((-1.591, 1.19, 1.645), (-0.873, 1.182, 1.678), 0.031, graph, 7)
        # Heat exchanger channels along engine shoulder.
        d.prism(
            (0, 0.771, 0),
            X,
            Z,
            [(-3.041, 1.173), (-2.289, 0.846), (-1.91, 0.891), (-1.721, 1.444), (-2.508, 1.933), (-2.827, 1.986)],
            0.272,
            frame,
            0.014,
            metal,
        )
        d.plate(
            (0, 0.916, 0),
            X,
            Z,
            [(-2.871, 1.211), (-2.307, 0.986), (-2.01, 1.112), (-2.168, 1.469), (-2.761, 1.834)],
            unlit,
        )
        for i in range(6):
            x = -2.794 + i * 0.109
            d.bar(
                (x, 0.927, 1.229 - i * 0.03),
                (x + 0.096, 0.927, 1.707 - i * 0.041),
                0.047,
                0.031,
                iron0,
                0.004,
                up=Y,
                edge=metal,
            )
        d.rod((-2.829, 0.972, 1.642), (-2.469, 0.975, 1.413), 0.025, chev, 7)
        d.mark((-2.451, 0.946, 1.121), X, Z, 0.228, 0.039, vent, 0.009)
        # Recessed lock stripes and minute scuffs
        for i in range(42):
            x = d.rng.uniform(-1.441, -0.504)
            z = d.rng.uniform(0.997, 1.406)
            d.mark(
                (x, 1.144, z),
                X,
                Z,
                d.rng.uniform(0.008, 0.04),
                d.rng.uniform(0.002, 0.006),
                ochre0.shade(d.rng.uniform(0.68, 1.123)),
            )


chrome = P("9ca8a4", 0.29, 0.87)


def details(d):
    # Captive intake plates, insulating sleeves and asymmetrical maintenance marks.
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            # Chase-visible tail signatures. The arrow points upward on both fins.
            p = (-3.223, 1.415, 2.624)
            v = unit((-0.197, 0.427, 1))
            u = NX
            d.logo(p, u, v, 0.339, cool)
            d.mark((-3.167, 1.299, 2.341), u, v, 0.813, 0.073, graph)
            d.mark((-3.166, 1.294, 2.341), u, v, 0.639, 0.044, chev)
            d.bar((-3.647, 1.092, 1.942), (-3.773, 1.636, 2.951), 0.052, 0.064, frame, 0.008, edge=metal)
            d.rod((-3.546, 1.119, 2.109), (-3.654, 1.422, 2.642), 0.051, capped, 8, 0.007, metal)
            d.buckle((-3.568, 1.12, 2.139), NX, 0.029, satin)
            # Tiny bleed ports and differential fins below the exhaust
            d.prism((-3.174, 0.638, 1.469), Y, Z, corner_rect(0.183, 0.326, 0.059), 0.294, basalt, 0.019, metal)
            d.mark((-3.324, 0.645, 1.468), Y, Z, 0.287, 0.479, unlit, 0.037)
            for i in range(5):
                d.mark((-3.333, 0.644, 1.309 + i * 0.077), Y, Z, 0.22, 0.036, iron0)
            d.box((-3.257, 0.602, 1.883), (0.309, 0.158, 0.074), taxi, 0.011, gold)
            d.mark((-3.421, 0.598, 1.881), Y, Z, 0.123, 0.039, vent, 0.006)
            # External oval inspection lamp and flush cap along the dorsal fairing
            d.hose(
                [
                    (-2.976, 0.481, 2.234),
                    (-2.867, 0.546, 2.31),
                    (-2.59, 0.589, 2.414),
                    (-2.212, 0.642, 2.449),
                    (-1.877, 0.671, 2.474),
                    (-1.403, 0.672, 2.481),
                ],
                0.026,
                metal,
                8,
            )
            d.rod((-2.579, 0.608, 2.421), (-2.247, 0.638, 2.452), 0.041, iron, 9)
            d.rod((-2.497, 0.614, 2.426), (-2.419, 0.624, 2.441), 0.044, taxi, 9)
            d.box((-1.764, 0.555, 2.618), (0.398, 0.179, 0.119), graph, 0.018, metal)
            d.mark((-1.777, 0.552, 2.686), Y, X, 0.089, 0.242, seal, 0.019)
            for j in range(4):
                d.mark((-1.864 + 0.057 * j, 0.55, 2.689), Y, X, 0.064, 0.026, gold)
            for x in (-1.463, -0.941, -0.388, 0.136):
                d.buckle((x, 0.504, 2.668), Z, 0.018, metal)
            d.box((0.49, 0.454, 2.616), (0.337, 0.162, 0.102), metal, 0.012, iron)
            d.mark((0.491, 0.455, 2.675), Y, X, 0.111, 0.256, carbon, 0.023)
            d.mark((0.493, 0.453, 2.678), Y, X, 0.051, 0.172, running, 0.009)
            # Side exit latch and lift-plate warnings
            d.mark((1.242, 1.508, 1.16), X, Z, 0.271, 0.073, unlit, 0.014)
            for j in range(3):
                d.mark((1.17 + 0.072 * j, 1.515, 1.16), X, Z, 0.038, 0.043, taxi, 0.004)
            d.rod((1.174, 1.472, 0.92), (1.72, 1.469, 0.929), 0.024, capped, 8)
            d.hose(
                [(0.671, 1.104, 0.796), (0.814, 1.179, 0.766), (1.351, 1.235, 0.719), (1.577, 1.218, 0.782)],
                0.029,
                iron,
                8,
            )
            for i in (-1, 1):
                d.box((1.073 + 0.119 * i, 1.221, 0.758), (0.047, 0.063, 0.071), capped, 0.008, metal)
            d.box((0.603, 1.118, 1.479), (0.287, 0.183, 0.092), graph, 0.012, alloy)
            d.mark((0.604, 1.217, 1.476), X, Z, 0.214, 0.043, sweep, 0.007)
            # Fine wear along the outer painted ring channel at the pilots' steps
            with d.at((0, 3.05, 1.89)):
                for j in range(124):
                    angle = d.rng.uniform(0.0, 360.0)
                    r = d.rng.uniform(1.485, 1.538)
                    mark_ring(
                        d,
                        (0, 0, 0.219),
                        r,
                        r + d.rng.uniform(0.004, 0.012),
                        angle,
                        d.rng.uniform(0.089, 0.96),
                        1,
                        (metal if j % 3 else frame).shade(d.rng.uniform(0.74, 1.08)),
                    )
            # Paired orange keel markings and white downward-facing work lights
            d.box((1.207, 0.59, 0.319), (0.483, 0.181, 0.083), iron, 0.009, steel)
            d.mark((1.211, 0.591, 0.268), X, Y, 0.362, 0.109, shadow, 0.027)
            d.mark((1.221, 0.592, 0.264), X, Y, 0.266, 0.051, led, 0.011)
    d.mark((-3.552, 0, 1.306), Y, Z, 0.931, 0.035, graph)
    d.box((-2.855, 0, 2.26), (0.121, 0.712, 0.104), iron, 0.013, metal)
    d.mark((-2.855, 0, 2.319), Y, X, 0.591, 0.061, taxi, 0.008)
    for i in range(5):
        d.mark((-2.855, (i - 2) * 0.098, 2.327), Y, X, 0.039, 0.061, carbon)
    d.mark((-1.715, 0, 2.731), Y, X, 0.596, 0.059, frame, 0.008)
    d.label((-1.715, 0, 2.735), Y, X, "KITE", 0.051, ink, width=0.679, spacing=0.233, slant=0.148)


def interior(d):
    from instrument_art import flight_deck
    from instrument_stage import at, pod

    flight_deck(d)
    d.box((3.397, 0, 1.018), (0.538, 1.074, 0.159), carbon, 0.019, metal)
    d.mark((3.394, 0, 1.105), Y, X, 0.913, 0.339, unlit, 0.031)
    for j in range(10):
        d.mark((3.4, (j - 4.5) * 0.085, 1.107), Y, X, 0.043, 0.271, iron0, 0.009)
    for s in (-1, 1):
        # Canted bridge screens adjacent to the lower sight line.
        with at(d, pod(s)):
            d.prism((0.089, 0, 0), Y, Z, corner_rect(0.229, 0.174, 0.071), 0.281, carbon, 0.022, iron0)
            d.prism((-0.043, 0, 0.006), Y, Z, corner_rect(0.198, 0.146, 0.039), 0.069, iron, 0.011, capped)
            d.mark((-0.081, 0, 0.003), Y, Z, 0.373, 0.259, unlit, 0.024)
            avionics.toggles(d, (-0.095, 0.094 * s, -0.062), 0.164, 4)
            d.mark((-0.091, -s * 0.083, -0.085), Y, Z, 0.167, 0.041, frame, 0.009)
            d.label((-0.098, -s * 0.083, -0.083), Y, Z, "FAN", 0.022, ink, width=0.643)
            d.box((0.027, 0, 0.17), (0.274, 0.341, 0.053), graph, 0.013, metal)
            d.mark((0.022, 0, 0.201), Y, X, 0.304, 0.194, unlit, 0.013)
            d.label((-0.043, 0, 0.205), Y, X, "KITE 11" if s < 0 else "VECTOR", 0.033, ink, width=0.602, spacing=0.219)
            for j in range(5):
                d.mark((0.057, (j - 2) * 0.051, 0.205), Y, X, 0.026, 0.079, metal)
            d.mark((-0.114, 0, 0.172), Y, Z, 0.288, 0.024, taxi, 0.003)
            d.box((0.013, 0, 0.208), (0.063, 0.336, 0.026), graph, 0.008, metal)
            for i in range(8):
                y = (i - 3.5) * 0.0375
                d.mark(
                    (0.008, y, 0.225),
                    Y,
                    X,
                    0.023,
                    0.039,
                    warm if i == 0 else plasma if i <= 4 else avionics.darkled,
                    0.004,
                )
            for y in (-0.133, 0.133):
                d.buckle((-0.07, y, 0.206), Z, 0.011, satin)
                d.buckle((0.103, y, 0.205), Z, 0.01, metal)
            d.rod((0.135, -0.139, 0.203), (0.135, 0.139, 0.203), 0.013, iron, 8)
            for i in range(4):
                d.mark((-0.118, 0.021 + (i - 1.5) * 0.027, 0.174), Y, Z, 0.011, 0.026, graph)

            for j in (-1, 1):
                d.buckle((-0.079, j * 0.155, 0.11), NX, 0.012, steel)
                d.buckle((-0.079, j * 0.155, -0.106), NX, 0.012, steel)
        with d.at(ORIGIN, mirror(s)):
            # Reinforced windscreen bow, short safety stripe and hanging lines.
            d.bar((3.052, 0.692, 1.871), (3.23, 0.639, 1.574), 0.058, 0.061, graph, 0.009, edge=metal)
            d.rod((3.069, 0.652, 1.844), (3.199, 0.611, 1.614), 0.042, taxi, 12, 0.006, metal)
            for u0 in (0.0, 1.0):
                a0 = mix((3.069, 0.652, 1.844), (3.199, 0.611, 1.614), u0)
                tangent = unit((0.13, -0.041, -0.23))
                d.rod(move(a0, tangent, -0.019), move(a0, tangent, 0.019), 0.049, iron, 10, 0.005, capped)
            d.box((3.026, 0.701, 1.937), (0.091, 0.102, 0.123), iron, 0.009, capped)
            d.buckle((3.028, 0.642, 1.942), NY, 0.019, metal, 6)
            d.rod((2.539, 0.763, 2.117), (2.776, 0.757, 2.081), 0.021, metal, 8)
            d.rod((2.556, 0.762, 2.115), (2.723, 0.759, 2.089), 0.024, chev, 8)

            for j in (0.159, 0.351, 0.719):
                p = mix((3.069, 0.652, 1.844), (3.199, 0.611, 1.614), j)
                d.rod(
                    move(p, unit((0.13, -0.041, -0.23)), -0.011),
                    move(p, unit((0.13, -0.041, -0.23)), 0.011),
                    0.044,
                    seal,
                    8,
                )
            d.hose(
                [
                    (3.242, 0.637, 1.582),
                    (3.147, 0.494, 1.392),
                    (2.873, 0.527, 1.253),
                    (2.798, 0.626, 1.26),
                    (2.741, 0.706, 1.31),
                ],
                0.029,
                seal,
                8,
            )
            d.hose(
                [(3.241, 0.648, 1.554), (3.189, 0.529, 1.326), (2.944, 0.537, 1.21), (2.731, 0.638, 1.212)],
                0.019,
                chev,
                8,
            )
            d.box((2.478, 0.698, 1.133), (1.117, 0.236, 0.214), frame, 0.025, capped)
            d.box((2.488, 0.711, 1.268), (0.818, 0.193, 0.112), graph, 0.011, metal)
            d.mark((2.477, 0.71, 1.331), X, NY, 0.727, 0.116, seal, 0.018)
            for i in range(7):
                x = 2.178 + i * 0.089
                d.box((x, 0.725, 1.341), (0.052, 0.073, 0.042), iron, 0.006, capped)
                d.mark((x, 0.725, 1.368), X, NY, 0.027, 0.039, [warm, vent, sweep, graph][i % 4])
            d.box((2.821, 0.688, 1.361), (0.153, 0.172, 0.137), graph, 0.023, capped)
            avionics.beacon(d, (2.729, 0.706, 1.39), 0.035, vent if s == -1 else sweep)
            d.box((2.298, 0.469, 1.111), (0.397, 0.193, 0.142), avionics.vinyl, 0.039, graph)
            d.rod((2.112, 0.783, 1.346), (2.04, 0.804, 2.185), 0.029, metal, 9)
            d.rod((1.34, 0.759, 1.137), (1.561, 0.763, 2.224), 0.055, frame, 9)
            d.bar((1.852, 0.774, 1.132), (1.458, 0.788, 1.961), 0.122, 0.094, graph, 0.015, edge=iron0)
            d.box((1.594, 0.465, 1.426), (0.354, 0.216, 0.531), avionics.vinyl, 0.033, frame)
            d.rod((1.466, 0.441, 1.722), (1.724, 0.454, 1.746), 0.044, taxi, 9, 0.006, metal)
            d.rod((1.704, 0.453, 1.746), (1.727, 0.453, 1.746), 0.046, graph, 10, 0.005, metal)
            d.buckle((1.731, 0.453, 1.746), X, 0.022, satin)
            d.rod((1.672, 0.453, 1.701), (1.671, 0.453, 1.734), 0.029, metal, 8)
            d.rod((1.438, 0.619, 2.19), (2.042, 0.729, 2.232), 0.031, metal, 8)
            d.bar((1.534, 0.667, 2.191), (1.743, 0.445, 2.367), 0.062, 0.081, iron0, 0.011, edge=capped)
    # Back bulkhead and twin practical cabin lights.
    d.box((1.316, 0, 1.656), (0.183, 1.491, 1.365), carbon, 0.035, frame)
    d.prism((1.446, 0, 1.733), Y, Z, corner_rect(0.468, 0.563, 0.126), 0.137, iron, 0.021, capped)
    d.mark((1.518, 0, 1.752), NY, Z, 0.771, 0.861, graph, 0.089)
    d.logo((1.525, 0, 1.914), NY, Z, 0.193, taxi)
    d.label((1.529, 0, 1.656), NY, Z, "KITE 11", 0.093, ink, width=0.628, slant=0.164)
    for i in range(4):
        d.mark((1.526, 0, 1.379 + i * 0.049), NY, Z, 0.581, 0.027, iron)
    for s in (-1, 1):
        d.box((1.519, s * 0.633, 1.771), (0.181, 0.133, 0.691), frame, 0.016, metal)
        d.mark((1.616, s * 0.633, 1.768), NY, Z, 0.061, 0.551, unlit, 0.013)
        for j in range(4):
            d.mark((1.619, s * 0.633, 1.571 + 0.127 * j), NY, Z, 0.037, 0.089, plasma, 0.007)
    d.box((1.693, 0, 2.416), (0.358, 1.139, 0.137), graph, 0.024, iron)
    d.mark((1.884, 0, 2.401), NY, Z, 0.897, 0.061, seal, 0.01)
    d.label((1.89, 0, 2.401), NY, Z, "LIFT UNIT", 0.037, phosphor, width=0.647)


phosphor = light("aff1f9", 2.4)


def distant_vtol():
    """Keep distinct open fans, skids and twin fins on a long approach."""
    d = Dock(3)
    sections = [
        (-3.581, 0.609, 1.027, 2.171),
        (-1.775, 1.014, 0.425, 2.457),
        (0.04, 1.126, 0.223, 2.656),
        (1.241, 1.013, 0.259, 2.453),
        (2.315, 0.987, 0.394, 2.461),
        (3.246, 0.706, 0.534, 2.021),
        (3.844, 0.295, 0.727, 1.104),
    ]
    fuselage = []
    for x, w, b, h in sections:
        lo = b + min(0.213, 0.24 * (h - b))
        hi = b + min(0.586, 0.561 * (h - b))
        fuselage.append(
            [
                (x, y * w, z)
                for y, z in (
                    (-0.669, b),
                    (0.669, b),
                    (1.0, lo),
                    (1.0, hi),
                    (0.633, h),
                    (-0.633, h),
                    (-1.0, hi),
                    (-1.0, lo),
                )
            ]
        )
    d.loft(
        fuselage,
        frame,
        lambda i, j: (
            visor if i >= 3 and 3 <= j <= 5 else cool if j in (1, 7) and i < 3 else carbon if j in (0, 1, 7) else basalt
        ),
        caps=(carbon, frame),
    )
    d.box((-0.867, 0, 2.568), (2.181, 1.157, 0.244), basalt)
    d.mark((-0.902, 0, 2.699), Y, X, 0.942, 0.192, taxi)
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            # Inner apothem clears the full 1.383 m rotor swept volume even
            # at the low radial resolution of this distance-only ring.
            p = (0, 3.05, 1.89)
            d.lathe(
                p,
                Z,
                [(-0.332, 1.547), (0.134, 1.659), (0.191, 1.431), (-0.332, 1.547)],
                frame,
                12,
                [basalt, taxi, carbon],
                False,
            )
            with d.at(p):
                for yaw in (90, 210, 330):
                    with d.at(ORIGIN, rot_z(yaw)):
                        d.bar((0.08, 0, -0.214), (1.498, 0, -0.228), 0.098, 0.091, iron)
            d.box((-0.017, 1.225, 1.844), (1.645, 0.689, 0.582), frame)
            d.mark((-0.054, 1.258, 2.145), X, NY, 0.957, 0.263, taxi)
            d.box((0.006, 4.604, 1.803), (0.731, 0.308, 0.392), basalt)
            d.mark((0, 4.764, 1.819), X, Z, 0.487, 0.168, go if s > 0 else stop)
            for j in (-1, 1):
                d.mark((j * 1.666, 3.05, 1.824), NY if j > 0 else Y, Z, 0.562, 0.131, halogen if j > 0 else vent)
            d.box((1.684, 1.105, 1.063), (2.331, 0.804, 0.441), frame)
            d.mark((-0.785, 1.104, 1.129), X, Z, 1.835, 0.321, taxi)
            d.mark((2.861, 1.208, 1.102), NY, Z, 0.356, 0.188, cooler)
            d.mark((1.683, 1.521, 1.057), X, Z, 1.743, 0.173, taxi)
            d.box((0.26, 0.907, 0.089), (3.726, 0.152, 0.162), carbon)
            for x in (-1.077, 1.592):
                d.bar((x, 0.915, 0.082), (x - 0.104, 0.654, 0.682), 0.145, 0.139, metal)
            d.bar((-2.796, 0.56, 1.734), (-3.241, 1.746, 2.134), 1.004, 0.158, basalt)
            plates = []
            for x, y, z, w in (
                (-2.927, 1.177, 1.826, 0.759),
                (-3.349, 1.637, 2.871, 0.561),
                (-3.431, 1.718, 3.063, 0.469),
            ):
                plates.append([(x + a * w, y + b, z) for a, b in ((-1, -0.078), (1, -0.078), (1, 0.078), (-1, 0.078))])
            d.loft(plates, carbon, [carbon, taxi], caps=(graph, taxi))
            d.mark((-3.591, 0.247, 1.597), Y, Z, 0.348, 0.236, plasma)
    return d


def vtol(lod=0, cabin=False):
    if lod == 3:
        return distant_vtol()
    d = Dock(lod)
    center(d, cabin)
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            brace(d, s)
            rudder(d, s)
            skid(d)
            shoulders(d, s)
            lift_ring(d, s)
    cockpit_skin(d, cabin)
    if lod == 0:
        details(d)
    if cabin:
        from instrument_art import cabin_finish
        interior(d)
        cabin_finish(d, 2)
    return d


if __name__ == "__main__":
    ao = int(sys.argv[1]) if len(sys.argv) > 1 else 56
    # instruments.sh builds the pilot view and controls with the other cabins.
    for lod in (0, 1, 2, 3):
        for name, builder in (("vtol", vtol), ("rotor", rotor)):
            mesh = builder(lod)
            mesh.save(
                "fleet_" + name + (f"_lod{lod}" if lod else ""), ao, ao_strength=0.683, preview="preview" in sys.argv
            )
