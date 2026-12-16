"""Kestrel OA-17 twin-boom island transport. Exterior mesh with screen-space LODs."""

import itertools
import sys
from math import atan2, cos, pi, sin, sqrt, tau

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
    alloy,
    amber,
    black,
    bright,
    caution,
    corner_rect,
    go,
    graph,
    ink,
    iron,
    led,
    light,
    mid,
    move,
    ochre,
    opaque,
    rot_y,
    scale,
    shadow,
    steel,
    stop,
    sub,
    unit,
)

chalk = P("d2d3cb", 0.43, 0.32)
paint = P("b7c1bc", 0.48, 0.29, tex=4)
marine = P("255359", 0.46, 0.39)
under = P("27444a", 0.54, 0.41, tex=4)
chine = P("48595c", 0.48, 0.59, tex=4)
orange0 = P("de5326", 0.4, 0.31)
signal = P("ef6424", 0.43, 0.23)
oxide = P("b33d24", 0.45, 0.31, tex=4)
darkglass = P("16303b", 0.15, 0.59, tex=5)
silver = P("9ba6a8", 0.36, 0.74)
ice = light("86cfff", 2.45)


def wing_section(x, y, z, c, t):
    # Asymmetric camber. The slightly flattened underside picks up sunlight on bank.
    return [
        (x + u * c, y, z + v * t)
        for u, v in (
            (0.49, -0.103),
            (0.505, 0.107),
            (0.459, 0.329),
            (0.252, 0.5),
            (-0.138, 0.368),
            (-0.48, 0.09),
            (-0.51, 0.018),
            (-0.505, -0.067),
            (-0.08, -0.177),
            (0.32, -0.224),
            (0.452, -0.179),
        )
    ]


def make_wing(d):
    # A shoulder wing sweeps back toward the crowd side tip. Joining segments
    # retain control-surface separations and asymmetric orange identification.
    lod = d.lod
    stations = [
        (1.05, 0, 4.173, 7.614, 1.58),
        (0.97, 2.81, 4.303, 7.472, 1.504),
        (0.36, 5.87, 4.374, 6.884, 1.271),
        (-0.186, 8.35, 4.278, 6.031, 1.036),
        (-1.631, 13.246, 3.985, 4.911, 0.851),
        (-2.884, 16.567, 3.774, 3.637, 0.614),
        (-3.515, 18.251, 3.665, 3.01, 0.497),
        (-3.937, 19.65, 3.719, 2.539, 0.421),
    ]
    if lod == 2:
        stations = [stations[i] for i in (0, 2, 4, 5, 7)]

    def wing_skin(i, j):
        if i >= len(stations) - 2:
            return orange0 if j > 1 else oxide
        if j == 0:
            return graph
        if j in (1, 10):
            return silver
        if j == 6:
            return iron
        if j in (5, 7):
            return paint.shade(0.87)
        if j >= 8:
            return paint if i > 0 else marine
        return chalk if i % 2 else chalk.shade(0.944)

    mainwing = [wing_section(*a) for a in stations]
    d.loft(mainwing, chalk, wing_skin, caps=(None, oxide))
    if lod < 2:
        wing_badges(d, mainwing)
    # Lift fairings, segmented trailing-edge flaps, slat spars, wing fences
    for i, (a, b) in enumerate(itertools.pairwise(stations)):
        if i == 0:
            continue

        def pos(a, x, z):
            xx, y, zz, c, t = a
            return xx + c * x, y, zz + z * t

        if lod < 2:
            d.bar(pos(a, -0.502, 0.014), pos(b, -0.502, 0.014), 0.049, 0.101, graph)
            d.bar(pos(a, 0.473, -0.144), pos(b, 0.473, -0.144), 0.108, 0.047, graph)
            # Structural ribs at the flap boundaries
            d.bar(pos(b, -0.489, -0.071), pos(b, 0.305, -0.217), 0.037, 0.053, alloy)
            d.bar(pos(b, -0.485, 0.095), pos(b, -0.131, 0.378), 0.041, 0.039, rib_paint)
            d.bar(pos(b, -0.131, 0.379), pos(b, 0.246, 0.508), 0.041, 0.036, rib_paint)
            for x0, x1, z0, z1 in ((-0.455, -0.152, -0.089, -0.159), (0.297, 0.399, -0.225, -0.207)):
                d.face(
                    [pos(a, x0, z0), pos(a, x1, z1), pos(b, x1, z1), pos(b, x0, z0)],
                    paint.shade(0.879) if i < len(stations) - 2 else oxide,
                    NZ,
                )
        if lod == 0:
            # Visible hinge fairings and short exposed hydraulic links at trailing edge
            for k in (0.21, 0.72):
                c = tuple(x + (y - x) * k for x, y in zip(a, b))
                x, y, z, ch, t = c
                col = orange0 if i == len(stations) - 2 else silver
                rings = [
                    [(x + dx * ch, y + wy, z + dz) for wy, dz in corner_rect(w, h, 0.028)]
                    for dx, w, h in (
                        (-0.556, 0.076, 0.067),
                        (-0.435, 0.128, 0.145),
                        (-0.319, 0.148, 0.157),
                        (-0.161, 0.082, 0.08),
                    )
                ]
                d.loft(rings, col, caps=True)
                d.rod((x - 0.488 * ch, y, z - 0.18), (x - 0.19 * ch, y, z - 0.18), 0.039, bright, 6)
            # Longitudinal service panel joints and tip marking lights
            if i >= 2:
                d.bar(pos(a, 0.305, 0.467), pos(b, 0.305, 0.467), 0.031, 0.033, strut0)
            if i < 5:
                d.bar(pos(a, -0.158, -0.163), pos(b, -0.158, -0.163), 0.031, 0.041, alloy)
                d.bar(pos(a, -0.181, 0.342), pos(b, -0.181, 0.342), 0.029, 0.032, rib_paint)
            d.bar(pos(b, 0.444, 0.344), pos(b, 0.198, 0.489), 0.04, 0.029, alloy)
    # Wingtip fin extends upward into the skyline
    tip = [
        (-4.035, 19.54, 3.712, 2.77, 0.31),
        (-4.338, 19.906, 4.084, 2.024, 0.157),
        (-4.848, 20.17, 5.223, 1.02, 0.09),
    ]

    def fin(x, y, z, c, t):
        return [
            (x + xx * c, y + yy * t, z)
            for xx, yy in ((-0.54, -0.22), (0.19, -0.5), (0.46, -0.31), (0.49, 0.21), (0.25, 0.5), (-0.53, 0.22))
        ]

    d.loft([fin(*a) for a in tip], orange0, rows=[oxide, signal], caps=True)
    d.rod((-4.993, 20.161, 5.19), (-4.493, 20.161, 5.19), 0.062, led, 6)
    d.rod((-3.393, 19.609, 3.71), (-2.777, 19.609, 3.71), 0.103, go if d.flip else stop, 7)
    if lod == 2:
        return
    # Wing roots carry flush service plates and retractable cross-tie fittings
    for y in (3.18, 7.364, 10.384, 15.284):
        i = next(i for i in range(len(stations) - 1) if stations[i][1] <= y < stations[i + 1][1])
        a, b = stations[i : i + 2]
        t = (y - a[1]) / (b[1] - a[1])
        x, _, z, c, h = [x + (y - x) * t for x, y in zip(a, b)]
        d.box((x + 0.203 * c, y, z - 0.211 * h), (c * 0.161, 0.537, 0.085), silver, 0.018, chine)
        d.mark((x + 0.203 * c, y, z - 0.26 * h), X, Y, c * 0.103, 0.394, graph, 0.076)


def sqsection(x, ry, lo, hi, n=24, pow=0.665):
    q = lambda a: (1 if a >= 0 else -1) * abs(a) ** pow
    return [(x, ry * q(cos(tau * j / n)), (lo + hi) * 0.5 + (hi - lo) * 0.5 * q(sin(tau * j / n))) for j in range(n)]


nose = P("52616a", 0.41, 0.63)
rib_paint = P("979f9c", 0.52, 0.38, tex=4)
strut0 = P("72827e", 0.44, 0.44)


def fuselage(d):
    lod = d.lod
    stations = [
        (-4.26, 3.25, -0.788, 4.211),
        (-4.01, 3.277, -0.777, 4.274),
        (-3.69, 3.288, -0.761, 4.277),
        (-2.19, 3.309, -0.754, 4.328),
        (-0.593, 3.314, -0.716, 4.381),
        (1.96, 3.36, -0.712, 4.447),
        (3.99, 3.314, -0.663, 4.229),
        (5.493, 3.18, -0.591, 3.983),
        (6.834, 3.023, -0.504, 3.652),
        (8.396, 2.709, -0.371, 3.091),
        (9.728, 2.323, -0.151, 2.571),
        (10.519, 1.99, 0.059, 2.333),
        (11.64, 1.396, 0.386, 2.026),
        (12.218, 0.957, 0.642, 1.737),
        (12.515, 0.388, 0.929, 1.453),
        (12.543, 0.121, 1.109, 1.394),
    ]
    n = (24, 20, 12)[lod]
    if lod == 2:
        stations = [stations[i] for i in (0, 2, 3, 4, 6, 8, 10, 12, 14)]
    if lod == 1:
        stations = [stations[i] for i in (0, 1, 2, 3, 4, 6, 7, 8, 9, 10, 12, 13, 14)]
    rings = [sqsection(*a, n=n) for a in stations]

    def paintbody(i, j):
        x = stations[i][0]
        u = sin(tau * (j + 0.5) / n)
        if x < -2.35 and u < -0.757:
            return None
        if x >= 10.42:
            return nose if u > 0.08 else graph
        if x < -3.72:
            return oxide if x >= -4.1 else chine
        if x >= 8.22 and u > 0.0 and x < 9.735:
            return chalk.shade(0.939)
        if u < -0.42:
            return under if i % 2 == 0 else marine
        if u < -0.2:
            return orange0
        if u < 0:
            return marine
        if u > 0.92:
            return paint
        return chalk.shade(1 - (i % 3) * 0.022)

    d.loft(rings, chalk, paintbody, caps=(None, nose), smooth=True)
    # Open portal and hollow interior. Keep the rear shell thick against the sky.
    aperture = [
        (-2.239, -1.035),
        (2.239, -1.035),
        (2.615, 0.302),
        (2.615, 2.434),
        (1.713, 3.298),
        (-1.713, 3.298),
        (-2.615, 2.434),
        (-2.615, 0.302),
    ]
    boundary = [
        (-2.362, -1.125),
        (2.362, -1.125),
        (2.83, 0.123),
        (2.83, 2.59),
        (1.913, 3.577),
        (-1.913, 3.577),
        (-2.83, 2.59),
        (-2.83, 0.123),
    ]
    square = [
        (-2.529, -1.269),
        (2.529, -1.269),
        (3.266, 0.2),
        (3.266, 2.549),
        (1.992, 4.217),
        (-1.992, 4.217),
        (-3.266, 2.549),
        (-3.266, 0.2),
    ]

    def section(x, profile):
        return [(x, y, z) for y, z in profile]

    for j in range(8):
        if j == 1:
            continue
        d.face([(-4.27, *p) for p in (square[j - 1], square[j], boundary[j], boundary[j - 1])], chine, NX)
        d.face([(-4.294, *p) for p in (boundary[j - 1], boundary[j], aperture[j], aperture[j - 1])], alloy, NX)
    floor_aperture = [(y, max(-0.025, z)) for y, z in aperture]
    d.loft(
        [section(-4.294, aperture), section(-2.395, floor_aperture), section(4.2, floor_aperture)],
        iron,
        rows=[graph, shadow],
        caps=(None, rib_paint),
        inside=True,
    )
    portal(d)
    # Sills of the overhanging cargo clamshell and freefall apron.
    d.box((-4.946, 0, 3.439), (1.712, 3.563, 0.593), marine, 0.082, iron)
    length = sqrt(3.21**2 + 1.69**2)
    with d.at((-3.995, 0, -0.845), rot_y(-atan2(1.69, 3.21) * 180 / pi)):
        d.box((0, 0, -0.125), (length, 5.182, 0.271), chine, 0.033, silver)
        for k in (-1, 1):
            d.box((0, k * 2.319, 0.022), (length, 0.22, 0.134), iron, 0.021, strut0)
            d.mark((0, k * 2.303, 0.094), X, NY, length - 0.12, 0.089, ice)
            d.mark((0, k * 0.967, 0.014), X, NY, length - 0.114, 0.066, ochre)
            d.box((0, k * 1.859, -0.271), (length, 0.117, 0.086), orange0)
        d.box((-length * 0.5, 0, -0.115), (0.091, 5.079, 0.224), oxide)
        if lod < 2:
            for j in range(6):
                d.box(((j - 2.5) * 0.564, 0, -0.267), (0.132, 4.541, 0.108), iron, 0.013, strut0)
            for j in range(3):
                x = (j - 1) * 0.753
                for s in (-1, 1):
                    u = unit((0.46, 0.89 * s, 0))
                    v = (u[1], -u[0], 0)
                    d.mark((x, 0.343 * s, 0.026), u, v, 0.682, 0.096, amber, 0.012)
    for s in (-1, 1):
        with d.at(ORIGIN, (X, scale(Y, s), Z)):
            d.prism(
                (-4.893, 0, 0),
                Y,
                Z,
                [(1.42, 3.297), (1.653, 3.896), (2.981, 2.695), (2.682, 2.361)],
                1.529,
                marine,
                0.06 if lod == 0 else 0,
                alloy,
            )
            d.rod((-5.142, 2.365, -1.172), (-3.901, 2.348, 1.568), 0.099, steel, 8)
            d.rod((-4.523, 2.358, 0.132), (-3.901, 2.348, 1.568), 0.15, graph, 8)
            d.box((-4.277, 2.512, 2.14), (0.302, 0.318, 0.786), iron, 0.022 if lod == 0 else 0, silver)
            d.mark((-4.438, 2.522, 2.163), NY, Z, 0.145, 0.493, stop)
            d.box((-5.684, 1.443, 3.235), (0.111, 0.293, 0.156), led)
    d.box((-5.559, 0, 2.97), (0.236, 2.128, 0.392), graph, 0.039 if lod == 0 else 0, iron)
    d.mark((-5.684, 0, 2.971), NY, Z, 1.716, 0.097, go)
    # Tapered underside capture plate closes the apron hinge on all LODs.
    d.prism((0, 0, 0), X, Z, [(-3.728, -0.981), (-2.219, -0.782), (-2.096, -0.003), (-2.471, -0.003)], 4.652, chine)
    if lod == 2:
        for s in (-1, 1):
            d.box((-0.108, 3.124 * s, 0.291), (7.318, 1.437, 1.766), marine, 0.165, under)
        return
    # Main circumferential panel seams. Conformal bands on the actual curved hull.
    for i, ring in enumerate(rings):
        x, r, lo, hi = stations[i]
        if i >= len(rings) - 1 or x < -2.39:
            continue
        ww = 0.019 if x < 8 else 0.012
        a = sqsection(x - ww, r + 0.014, lo - 0.014, hi + 0.014, n)
        b = sqsection(x + ww, r + 0.014, lo - 0.014, hi + 0.014, n)
        d.loft([a, b], (graph if x > 9 else strut0), smooth=True)
    # Stenciled service doors, leading keel plate and belly markings
    d.box((1.277, 0, -0.692), (8.323, 2.908, 0.177), under, 0.044, chine)
    d.box((0.561, 0, -0.784), (5.991, 2.582, 0.083), marine, 0.02, strut0)
    d.label((0.778, 0, -0.841), X, Y, "OA-17", 1.006, ink, width=0.561, spacing=0.143, slant=0.055)
    d.logo((-1.666, 0, -0.844), X, Y, 0.679, orange0)
    if not lod:
        for i in range(16):
            d.mark((-2.045 + i * 0.345, 1.157, -0.839), X, Y, 0.199, 0.051, alloy)
    for s in (-1, 1):
        with d.at(ORIGIN, (X, scale(Y, s), Z)):
            d.box((0.263, 1.528, -0.695), (6.959, 0.13, 0.159), presteel, 0.014, alloy)
            d.box((4.469, 1.499, -0.482), (1.532, 0.611, 0.123), graph, 0.028, silver)
            for i in range(6):
                d.mark((3.963 + i * 0.192, 1.477, -0.551), X, Y, 0.116, 0.433, iron)
            for x, yy in ((-3.097, 3.312), (-0.199, 3.343), (2.981, 3.368)):
                d.prism((x, yy, 1.864), X, Z, corner_rect(0.558, 0.378, 0.127), 0.106, iron, 0.019, strut0)
                d.mark((x, yy + 0.065, 1.857), X, Z, 0.896, 0.558, darkglass, 0.103)
                d.mark((x, yy + 0.069, 2.072), X, Z, 0.727, 0.047, opaque)
                d.mark((x, yy + 0.072, 1.567), X, Z, 0.459, 0.028, signal)
            # Bilge seams and landing gear sponsons
            spon = [
                (-4.067, 3.067, 0.268, 1.658, 0.726),
                (-3.722, 3.18, 0.327, 1.997, 0.841),
                (-1.032, 3.331, 0.278, 2.069, 0.921),
                (2.711, 3.279, 0.353, 2.044, 0.881),
                (4.551, 3.108, 0.417, 1.826, 0.804),
                (6.108, 2.854, 0.461, 1.159, 0.583),
                (6.984, 2.682, 0.552, 0.59, 0.22),
            ]
            sring = [[(x, y + yy, z + zz) for yy, zz in corner_rect(w, h * 0.5, 0.221)] for x, y, z, h, w in spon]
            d.loft(
                sring,
                marine,
                lambda i, j: chine if j in (0, 1, 7) else marine if j < 3 else paint if j < 5 else under,
                caps=(graph, iron),
            )
            d.box((-0.039, 3.466, -0.681), (6.419, 1.082, 0.141), chine, 0.052, silver)
            d.mark((-0.064, 3.47, -0.761), X, Y, 5.734, 0.738, graph, 0.17)
            d.mark((-0.112, 3.466, -0.766), X, Y, 5.428, 0.635, under, 0.121)
            if lod == 0:
                for j in range(6):
                    d.mark((-2.024 + j * 0.838, 3.463, -0.779), X, Y, 0.074, 0.651, iron)
                for yy in (3.12, 3.81):
                    d.rod((-2.819, yy, -0.774), (2.763, yy, -0.774), 0.024, silver, 6)
                d.box((4.246, 3.027, 1.692), (1.26, 0.288, 1.678), chalk, 0.056, rib_paint)
                d.mark((4.216, 3.18, 1.686), X, Z, 1.066, 1.519, paint, 0.162)
                d.mark((4.216, 3.189, 2.01), X, Z, 0.741, 0.557, darkglass, 0.132)
                d.mark((4.216, 3.19, 1.417), X, Z, 0.424, 0.041, oxide)


def cockpit(d):
    lod = d.lod
    # Lower cockpit fairing, a broad dark monitor canopy with visible physical spars.
    stations = [
        (4.651, 2.374, 3.181, 4.24),
        (5.366, 2.615, 2.981, 4.559),
        (6.694, 2.645, 2.713, 4.542),
        (8.624, 2.262, 2.286, 4.086),
        (9.927, 1.832, 2.132, 3.341),
        (10.386, 1.521, 2.059, 2.694),
        (10.649, 1.192, 2.022, 2.347),
    ]

    def canopy(x, w, lo, hi):
        return [
            (x, w * u, lo + v * (hi - lo))
            for u, v in (
                (-0.72, 0),
                (0.72, 0),
                (0.998, 0.217),
                (0.968, 0.493),
                (0.743, 0.883),
                (0.365, 0.992),
                (-0.365, 0.992),
                (-0.743, 0.883),
                (-0.968, 0.493),
                (-0.998, 0.217),
            )
        ]

    rings = [canopy(*a) for a in stations]

    def cockpit_paint(i, j):
        if i <= 1:
            return chalk if j not in (0, 1, 9) else marine
        if i == 2:
            return darkglass if j in (3, 7) else chalk if j in (4, 5, 6) else paint
        if j in (2, 3, 7, 8) and i < 5:
            return opaque if j in (2, 8) else darkglass
        if j in (4, 5, 6) and i < 5:
            return darkglass
        return marine if i >= 5 or j in (1, 9) else paint

    d.loft(rings, chalk, cockpit_paint, caps=True)
    if lod == 2:
        return
    for i, R in enumerate(rings):
        if i not in (2, 3, 5):
            continue
        for j in range(2, 8):
            d.rod(R[j], R[j + 1], 0.073 if i != 3 else 0.089, iron if i != 3 else marine, 7)
    for i in range(2, 5):
        a, b = rings[i : i + 2]
        for j in (2, 4, 7, 9):
            d.rod(a[j], b[j], 0.072, paint if j in (2, 9) else alloy, 7)
    for i in (3, 4):
        a, b = rings[i : i + 2]
        d.rod(mid(a[5], a[6]), mid(b[5], b[6]), 0.058, iron, 7)
    # Instrument fairing, paired repeater antennae and warning lamps
    d.prism(
        (5.959, 0, 4.375),
        X,
        Z,
        [(-0.527, 0), (-0.659, 0.268), (-0.222, 0.347), (0.467, 0.222), (0.617, 0.139), (0.531, 0)],
        0.811,
        marine,
        0.032,
        alloy,
    )
    d.rod((5.76, 0, 4.608), (5.76, 0, 4.839), 0.102, stop, 8)
    for s in (-1, 1):
        with d.at(ORIGIN, (X, scale(Y, s), Z)):
            d.rod((8.417, 1.732, 1.169), (11.659, 0.991, 1.218), 0.128, marine, 10)
            d.rod((11.353, 0.971, 1.195), (11.963, 0.883, 1.236), 0.111, led, 9)
            d.box((10.122, 1.633, 0.931), (0.936, 0.652, 0.336), iron, 0.068, silver)
            d.mark((10.601, 1.628, 0.926), NY, Z, 0.493, 0.214, led, 0.058)
            if lod == 0:
                d.rod((8.779, 2.105, 2.172), (9.501, 2.255, 2.168), 0.064, strut0, 7)
                d.rod((9.507, 2.247, 2.164), (9.928, 2.237, 2.16), 0.026, silver, 6)
    d.rod((10.733, 0, 0.373), (10.669, 0, -0.201), 0.253, graph, 12, 0.043, iron)
    d.rod((10.675, 0, -0.174), (10.668, 0, -0.272), 0.14, ice, 12)
    d.label((7.79, 0, -0.483), X, Y, "03", 0.646, ink, width=0.586)


presteel = P("7b8d90", 0.42, 0.65)


def tail_half(d):
    lod = d.lod
    # Split elevated booms keep the rear portal clear. Their underside stays above
    # the lip sightline from the camera, so the change of exterior mesh is seamless.
    specs = [
        (-13.764, 5.274, 6.713, 0.318, 0.301),
        (-12.684, 5.219, 6.64, 0.59, 0.53),
        (-10.548, 5.064, 6.109, 0.623, 0.625),
        (-8.992, 4.889, 5.649, 0.731, 0.644),
        (-6.481, 4.681, 4.961, 0.821, 0.781),
        (-4.099, 4.389, 4.139, 1.005, 0.94),
        (-1.382, 4.141, 3.673, 1.083, 1.183),
        (2.81, 4.003, 3.476, 0.793, 1.05),
        (4.122, 3.953, 3.213, 0.449, 0.614),
        (4.585, 3.966, 3.176, 0.192, 0.251),
    ]
    if lod == 2:
        specs = [specs[i] for i in (0, 2, 5, 6, 7, 9)]
    n = 8 if lod == 2 else 12
    rings = [[(x, y + yy, z + zz) for xx, yy, zz in sqsection(0, w, -h, h, n, 0.74)] for x, y, z, w, h in specs]

    def tailpaint(i, j):
        if i <= 1:
            return oxide if i == 0 else paint
        if i == len(specs) - 2:
            return graph
        if j >= n // 2:
            return marine
        return chalk.shade(0.971 if i % 2 else 0.928)

    d.loft(rings, chalk, tailpaint, caps=(graph, iron), smooth=True)
    # Twin canted tail fins with broad service panels, red cap and registration.
    fs = [
        (-11.893, 5.175, 6.109, 4.496, 0.65),
        (-12.371, 5.338, 6.967, 4.234, 0.513),
        (-13.259, 5.773, 8.742, 3.185, 0.324),
        (-13.584, 5.948, 9.453, 2.997, 0.249),
        (-13.829, 6.146, 10.315, 2.531, 0.142),
    ]
    fins = [
        [
            (x + dx * c, y + dy * t, z)
            for dx, dy in (
                (-0.512, -0.091),
                (0.112, -0.509),
                (0.405, -0.387),
                (0.509, -0.071),
                (0.482, 0.177),
                (0.27, 0.456),
                (-0.072, 0.454),
                (-0.516, 0.093),
            )
        ]
        for x, y, z, c, t in fs
    ]
    d.loft(fins, marine, [marine, marine, paint, orange0], caps=(iron, orange0))
    plane = [
        (-12.637, 0, 6.907, 3.893, 0.694),
        (-12.57, 5.314, 6.973, 3.733, 0.543),
        (-12.891, 6.549, 7.006, 2.972, 0.394),
        (-13.31, 7.39, 7.157, 2.086, 0.283),
    ]
    d.loft([wing_section(*a) for a in plane], paint, [paint, marine, orange0], caps=(None, graph))
    d.rod((-13.678, 7.387, 7.14), (-12.83, 7.387, 7.14), 0.113, stop, 7)
    if lod == 2:
        return
    for i, (a, b) in enumerate(itertools.pairwise(fs)):
        d.rod(fins[i][0], fins[i + 1][0], 0.053, graph, 7)
        d.rod(fins[i][3], fins[i + 1][3], 0.051, strut0, 7)
    for i in range(len(fs)):
        if i == 0 or i == len(fs) - 1:
            continue
        p = fins[i]
        d.rod(p[7], p[6], 0.034, silver, 6)
        d.rod(p[6], p[5], 0.034, silver, 6)
    d.rod((-14.797, 6.114, 10.289), (-14.305, 6.114, 10.287), 0.075, led, 6)
    for i in (1, 4, 7):
        a = specs[i]
        x, y, z, w, h = a
        band = [
            [(x + off, y + yy, z + zz) for xx, yy, zz in sqsection(0, w + 0.022, -h - 0.022, h + 0.022, n, 0.74)]
            for off in (-0.033, 0.033)
        ]
        d.loft(band, alloy, smooth=True)
    # The dorsal code faces outward on both fins.
    u = NX if d.flip else X
    v = unit((-0.17, 0.177, 1))
    d.label((-12.937, 5.784, 7.876), u, v, "03", 0.957, ink, width=0.538, spacing=0.15, slant=0.036)
    if lod == 0:
        d.logo((-13.48, 6.073, 9.083), u, v, 0.462, oxide)
        d.rod((-10.833, 5.004, 6.673), (-11.822, 4.83, 7.378), 0.084, marine, 8)
        d.rod((-10.083, 5.549, 5.884), (-9.043, 5.64, 5.604), 0.058, steel, 8)
        d.rod((-11.58, 5.396, 5.994), (-11.096, 5.437, 5.877), 0.066, led, 7)


def nacelle(d, x, y, z, s=1.0):
    """High-bypass lift fan nacelle. A countershaded fan disk avoids alpha."""
    lod = d.lod
    n = (24, 14, 9)[lod]
    # Ground team registration stripe wraps the intake fairing.
    with d.at((x, y, z)):
        profile = [
            (-3.238, 0.827),
            (-2.647, 0.994),
            (-2.326, 1.027),
            (-1.827, 1.221),
            (-0.651, 1.338),
            (0.987, 1.327),
            (1.398, 1.309),
            (1.587, 1.283),
            (1.999, 1.213),
            (2.093, 1.082),
            (2.099, 0.991),
            (1.982, 0.943),
            (1.526, 0.934),
            (1.194, 0.883),
        ]
        colors = [iron, alloy, marine, marine, chalk, orange0, oxide, paint, silver, bright, silver, graph, shadow]
        if lod == 2:
            profile = [profile[i] for i in (0, 3, 5, 7, 9, 11, 13)]
            colors = [iron, marine, orange0, paint, silver, shadow]
        d.lathe(ORIGIN, X, [(u * s, r * s) for u, r in profile], marine, n, colors, (graph, black))
        # Tapered rear plug with recessed hot jet annulus.
        d.lathe(
            ORIGIN,
            X,
            [(-3.438 * s, 0.423 * s), (-3.301 * s, 0.605 * s), (-3.203 * s, 0.733 * s)],
            iron,
            n,
            [alloy, ice],
            (graph, None),
        )
        d.rod((-3.61 * s, 0, 0), (-3.417 * s, 0, 0), 0.267 * s, shadow, n)
        if lod == 2:
            return
        d.lathe(
            ORIGIN,
            X,
            [(1.223 * s, 0.412 * s), (1.491 * s, 0.374 * s), (1.75 * s, 0.152 * s), (1.793 * s, 0.062 * s)],
            iron,
            n,
            [iron, silver, graph],
            (None, silver),
        )
        for i in range(n):
            a = tau * i / n
            p = []
            for dx, r, offset in (
                (1.342, 0.339, 0.004),
                (1.322, 0.935, 0.393),
                (1.514, 0.931, 0.581),
                (1.41, 0.376, 0.198),
            ):
                p.append((dx * s, r * s * cos(a + offset), r * s * sin(a + offset)))
            d.face(p, alloy if i % 2 else iron, X)
            if lod == 0:
                d.rod(p[2], p[3], 0.014 * s, silver, 5, caps=False)
                # Rear articulated cowling fingers and centerline panel fasteners
                nrm = (0, cos(a), sin(a))
                d.bar(
                    move((-3.171 * s, 0, 0), nrm, 0.836 * s),
                    move((-2.581 * s, 0, 0), nrm, 1.041 * s),
                    0.153 * s,
                    0.046 * s,
                    alloy if i % 3 else iron,
                    up=nrm,
                )
                k = (-0.552 * s, 1.338 * s * cos(a), 1.338 * s * sin(a))
                d.buckle(k, nrm, 0.043 * s, steel, 6)
        for x0, r in ((-0.553, 1.338), (0.95, 1.332)):
            d.lathe(
                ORIGIN,
                X,
                [((x0 - 0.032) * s, (r + 0.015) * s), ((x0 + 0.032) * s, (r + 0.015) * s)],
                iron,
                n,
                caps=False,
            )
        # Recessed safety notices under the fairing
        if lod == 0:
            d.box((0.114 * s, 0, -1.332 * s), (0.68 * s, 0.443 * s, 0.066 * s), marine, 0.014, alloy)
            d.mark((0.111 * s, 0, -1.373 * s), X, Y, 0.569 * s, 0.267 * s, graph, 0.047)
            for j in range(4):
                d.mark(((j * 0.131 - 0.081) * s, 0, -1.378 * s), X, Y, 0.074 * s, 0.195 * s, alloy)


def wing_badges(d, wing):
    # Project each insignia onto the actual triangular skin so the paint follows
    # both the taper and camber. Clipping is especially conspicuous in silhouette.
    tris = []
    for a, b in itertools.pairwise(wing):
        if not (a[0][1] <= 11.4 and b[0][1] >= 8.3):
            continue
        for j in range(len(a)):
            k = (j + 1) % len(a)
            tris.extend([(a[j], a[k], b[k]), (a[j], b[k], b[j])])

    def at(x, y, top):
        values = []
        for a, b, c in tris:
            dx, dy, _ = sub(b, a)
            ex, ey, _ = sub(c, a)
            det = dx * ey - dy * ex
            if abs(det) < 0.00001:
                continue
            u = ((x - a[0]) * ey - (y - a[1]) * ex) / det
            v = (-(x - a[0]) * dy + (y - a[1]) * dx) / det
            if u >= -0.00001 and v >= -0.00001 and u + v <= 1.00001:
                values.append(a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2]))
        return x, y, (max(values) + 0.013 if top else min(values) - 0.013)

    n, m = (4, 6) if d.lod == 0 else (1, 3)
    for top in (True, False):
        for j in (-1, 0, 1):

            def pos(i, k, j=j, top=top):
                y = (k / m - 0.5) * 1.66
                return at(-0.958 + j * 0.758 + (i / n - 0.5) * 0.443 + 0.403 * y, 10.111 + y, top)

            for i in range(n):
                for k in range(m):
                    d.face([pos(i, k), pos(i + 1, k), pos(i + 1, k + 1), pos(i, k + 1)], orange0, Z if top else NZ)
    if d.lod == 0:
        # Weathered, offset patch striations adjacent to each bright stripe.
        for j in range(3):
            y = 10.91 + j * 0.105
            d.face(
                [at(x, y + dy, False) for x, dy in ((-1.6, 0), (0.127, 0), (0.082, 0.045), (-1.61, 0.045))], silver, NZ
            )


def portal(d):
    # A reduced nested cabin within the exterior shell, seen only in freefall.
    if d.lod == 2:
        return
    d.box((4.111, 0, 1.365), (0.189, 2.526, 2.628), iron, 0.088, silver)
    d.mark((4.004, 0, 1.392), Y, Z, 1.891, 2.263, marine, 0.255)
    d.mark((3.994, 0, 1.706), Y, Z, 1.448, 0.748, under, 0.083)
    d.logo((3.977, 0, 1.847), Y, Z, 0.275, orange0)
    d.mark((3.987, 0, 2.891), Y, Z, 1.889, 0.173, ice, 0.033)
    d.rod((3.974, -0.563, 1.112), (3.974, 0.564, 1.112), 0.047, ochre, 8)
    for s in (-1, 1):
        with d.at(ORIGIN, (X, scale(Y, s), Z)):
            d.box((0.92, 0.764, 3.251), (6.19, 0.137, 0.214), iron)
            for x in (-3.82, -2.14, -0.457, 1.221, 2.899):
                d.box((x, 2.454, 1.266), (0.122, 0.179, 2.563), graph)
                d.bar((x, 2.483, 2.414), (x, 1.571, 3.148), 0.139, 0.122, silver)
                d.box((x, 0.824, 3.182), (0.148, 1.63, 0.213), chine)
                d.box((x + 0.323, 0.757, 3.121), (0.491, 0.107, 0.079), led)
                d.box((x, 2.381, 2.339), (0.233, 0.117, 0.289), stop if x < -3 else ice)
            d.box((1.77, 1.921, 0.817), (2.823, 1.111, 1.577), marine, 0.037)
            d.box((1.77, 1.921, 1.218), (2.838, 1.124, 0.068), silver)
            d.box((-0.972, 2.129, 0.716), (2.448, 0.704, 1.335), iron, 0.058)
            if d.lod == 0:
                for x in (0.724, 1.111, 2.268, 2.649):
                    d.box((x, 1.372, 0.88), (0.103, 0.111, 1.523), orange0)
                    d.box((x, 1.398, 0.663), (0.159, 0.211, 0.169), steel)
                for x in (-1.71, -0.971, -0.323):
                    d.box((x, 1.828, 0.931), (0.603, 0.259, 0.896), graph, 0.033)
                    d.box((x, 1.68, 0.913), (0.103, 0.144, 0.768), oxide)
                d.rod((-3.862, 2.167, 0.333), (-3.862, 2.167, 1.312), 0.051, ochre, 8)
                for x in (-5.397, -5.069, -4.731, -4.411):
                    d.bar((x, 1.689, 3.146), (x, 2.692, 2.362), 0.128, 0.128, silver)
                    d.box((x, 0.841, 3.127), (0.135, 1.727, 0.141), alloy)
                d.rod((-4.511, 2.37, 0.158), (-4.412, 2.369, 0.377), 0.16, ochre, 8)
                d.box((-4.33, 2.706, 1.204), (0.133, 0.29, 1.263), iron, 0.022, silver)
                for k in range(5):
                    d.mark((-4.412, 2.724, 0.838 + k * 0.154), NY, Z, 0.204, 0.076, ochre)
                d.mark((-4.411, 2.697, 1.601), NY, Z, 0.213, 0.162, led, 0.023)
                d.box((-5.628, 1.272, 3.281), (0.129, 0.423, 0.127), iron)
                for j in range(4):
                    d.mark((-5.711, 1.091 + 0.104 * j, 3.302), NY, Z, 0.059, 0.084, caution)
        d.rod((-4.142, 2.142 * s, -1.016), (-2.261, 2.142 * s, -0.013), 0.045, silver, 8)
        d.rod((-2.261, 2.212 * s, -0.017), (4.187, 2.212 * s, -0.017), 0.051, ice, 6)
    if d.lod == 0:
        d.label((3.965, 0, 1.493), Y, Z, "RIPTIDE", 0.138, ink, width=0.623)
        d.mark((3.991, 0, 0.722), Y, Z, 1.187, 0.539, graph, 0.059)
        for k in range(4):
            d.mark((3.943, 0, 0.541 + k * 0.093), Y, Z, 1.041, 0.051, alloy)


def plane(lod=0):
    d = Dock(lod)
    fuselage(d)
    cockpit(d)
    for s in (-1, 1):
        with d.at(ORIGIN, (X, scale(Y, s), Z)):
            make_wing(d)
            tail_half(d)
            for x, y, z, f in ((1.821, 7.115, 2.312, 1.0), (0.116, 12.471, 2.312, 0.846)):
                nacelle(d, x, y, z, f)
                d.prism(
                    (0, y, 0),
                    X,
                    Z,
                    [
                        (x - 2.59 * f, z + 1.021 * f),
                        (x + 0.531 * f, z + 1.127 * f),
                        (x - 0.226, 4.227 if f > 0.89 else 4.136),
                        (x - 2.934, 4.216 if f > 0.89 else 4.121),
                    ],
                    0.775 * f,
                    marine,
                    0.054 if lod == 0 else 0,
                    alloy,
                )
                if lod < 2:
                    d.rod((x - 2.566 * f, y, z + 1.111 * f), (x + 0.811 * f, y, z + 1.199 * f), 0.22, paint, 8)
    return d


if __name__ == "__main__":
    for lod in (0, 1, 2):
        mesh = plane(lod)
        mesh.save(
            "fleet_plane" + (f"_lod{lod}" if lod else ""),
            int(sys.argv[1]) if len(sys.argv) > 1 else 48,
            ao_strength=0.69,
            preview="preview" in sys.argv,
        )
