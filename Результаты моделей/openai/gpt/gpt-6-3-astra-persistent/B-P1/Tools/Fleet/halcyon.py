"""HALCYON 82. Purpose-built rescue tiltrotor and its multipart rig.

The fuselage uses a flat keel for the cargo portal with a rounded shoulder
and a continuous glazed observation nose. Four pods sit on independent
mounts above the twin wing planes. All measurements are in metres.
"""

import sys
from functools import partial
from itertools import pairwise
from math import cos, sin, sqrt, tau

from drydock import (
    NX,
    NY,
    NZ,
    ORIGIN,
    Dock,
    X,
    Y,
    Z,
    add,
    alloy,
    corner_rect,
    graph,
    iron,
    move,
    rot_x,
    rot_y,
    scale,
    seal,
    steel,
    sub,
    unit,
)
from halcyon_finish import (
    Skin,
    apricot,
    bulb,
    conform_markings,
    coral,
    edge,
    fairing,
    greenice,
    inside,
    lens,
    pearl,
    pitchblack,
    red,
    redice,
    saffron,
    sample,
    sea,
    shell,
    sill,
    sky,
    slate,
    smoke,
    spine,
    spot,
    titanium,
    tough,
    weather,
    weave,
    wick,
)
from halcyon_stage import AFT, DETAILS, FLASH, FRONT, LAMP, TIP

# X, half-beam, keel and crown. Straight body frames bracket the lift.
HULL = [
    (-17.62, 0.25, 1.966, 2.61),
    (-17.23, 0.846, 1.821, 2.967),
    (-16.42, 1.372, 1.472, 3.221),
    (-14.34, 1.942, 0.816, 3.427),
    (-12.10, 2.361, 0.027, 3.708),
    (-10.65, 2.671, -0.766, 3.761),
    (-9.60, 2.853, -1.453, 3.78),
    (-7.72, 3.222, -2.546, 3.763),
    (-6.56, 3.506, -2.974, 3.701),
    (-5.70, 3.721, -3.114, 3.681),
    (-4.26, 3.82, -3.18, 3.686),
    (-2.61, 3.82, -3.18, 3.746),
    (0.0, 3.82, -3.18, 3.816),
    (2.4, 3.82, -3.18, 3.857),
    (4.26, 3.82, -3.18, 3.851),
    (5.22, 3.771, -3.142, 3.805),
    (6.45, 3.681, -3.043, 3.76),
    (7.85, 3.562, -2.876, 3.773),
    (9.42, 3.396, -2.679, 3.929),
    (10.38, 3.262, -2.518, 4.016),
    (11.81, 3.061, -2.27, 4.079),
    (12.52, 2.94, -2.159, 4.034),
    (13.54, 2.689, -1.96, 3.914),
    (14.40, 2.496, -1.762, 3.687),
    (15.46, 2.163, -1.433, 3.145),
    (16.56, 1.652, -0.953, 2.372),
    (17.34, 1.114, -0.434, 1.93),
    (17.86, 0.577, -0.017, 1.461),
    (18.16, 0.182, 0.474, 0.98),
]
FORMER = [
    (0.0, 0.0),
    (2.19 / 3.82, 0.0),
    (0.736, 0.047),
    (0.905, 0.139),
    (0.989, 0.29),
    (1.0, 0.51),
    (0.986, 0.696),
    (0.91, 0.823),
    (0.682, 0.941),
    (0.356, 0.987),
    (0.0, 1.0),
]


def stations(rows, keys, indices, section, orient=1):
    use = [row for i, row in enumerate(rows) if keys is None or i in keys]
    return Skin([row[0] for row in use], indices, [[section(*row, t) for t in indices] for row in use], orient)


def half_hull(d):
    def section(x, w, keel, crown, t):
        u, v = FORMER[t]
        return x, u * w, keel + v * (crown - keel)

    keys = (None, None, (0, 2, 4, 7, 9, 10, 12, 14, 16, 18, 20, 23, 25, 26, 28), (0, 4, 7, 10, 14, 18, 20, 23, 25, 28))[
        d.lod
    ]
    indices = (range(11), range(11), (0, 1, 3, 4, 5, 6, 8, 10), (0, 1, 3, 5, 8, 10))[d.lod]
    return stations(HULL, keys, list(indices), section)


def colors(x, y, a, b):
    if x >= -4.26 and y <= 4.26 and b <= 1:
        return None
    if x >= 11.81 and y <= 16.56 and a >= 5 and b <= (10 if x >= 14.4 else 8):
        if a >= 8:
            return smoke
        if a >= 7:
            return lens
        return smoke if x < 14.4 else lens
    if x >= 16.56:
        return spine if b <= 4 else sea if b <= 6 else coral
    if x < -14.34:
        return red if b <= 4 else coral
    if b <= 1:
        return tough
    if b <= 3:
        if x < -10.65:
            return sea
        return fairing if x < 9.42 else red
    if b <= 4:
        return spine
    if b <= 5:
        return sea if x < -7.72 else coral
    if b <= 6:
        return coral if x >= -9.60 else edge
    if b <= 7:
        return saffron if x >= -9.60 else fairing
    if a >= 9 and x < 9.42:
        return fairing
    return shell


def hull_trim(d, h):
    if d.lod == 2:
        # Keep the window rhythm and the belt line legible at long range.
        for x in (-7.45, -5.84, -2.47, -1.24, -0.01, 1.22, 2.45, 6.58, 7.93, 9.28):
            h.strip(d, x, x + 0.773, 5.146, 5.929, smoke, 0.047)
        h.strip(d, -8.7, 10.36, 5.96, 6.248, saffron, 0.04)
        h.strip(d, 11.67, 16.56, 4.799, 5.0, spine, 0.04)
    if d.lod >= 2:
        return
    # Long dark rail along the underside skimming both nacelle fairings.
    h.strip(d, -11.93, 11.7, 2.71, 3.0, sea)
    h.strip(d, 6.42, 15.92, 4.02, 4.15, apricot)
    h.strip(d, -11.9, 10.41, 6.0, 6.22, saffron)
    # Panoramic bridge. The sill joins the outer and inner mullions.
    h.rail(d, 11.81, 16.56, 5.0, 5.0, 0.078, spine, 6, 0.007)
    h.rail(d, 11.81, 14.4, 8.0, 8.0, 0.057, edge)
    for x in (11.81, 13.54, 14.4, 16.56):
        top = 8.0 if x < 14.4 else 10.0
        h.rail(d, x, x, 5.0, top, 0.064, spine, 6, 0.019)
    h.rail(d, 14.4, 16.56, 9.966, 9.966, 0.036, spine)
    h.strip(d, 14.49, 15.31, 7.19, 7.44, sky, 0.014)
    # Observation windows for the loadmaster and rescue crew.
    for i, x in enumerate((-7.45, -5.84, -2.47, -1.24, -0.01, 1.22, 2.45, 6.58, 7.93, 9.28)):
        w = 0.88 if i < 2 else 0.713
        h.strip(d, x, x + w, 5.172, 5.981, spine, 0.025)
        h.strip(d, x + 0.083, x + w - 0.083, 5.252, 5.863, smoke, 0.047)
        if not d.lod:
            h.strip(d, x + 0.117, x + w - 0.132, 5.71, 5.819, lens, 0.067)
            h.strip(d, x - 0.071, x + w + 0.073, 5.085, 5.146, red, 0.023)
    if d.lod:
        return
    for x in (
        -16.45,
        -15.99,
        -10.65,
        -9.6,
        -7.72,
        -6.56,
        -4.26,
        -2.61,
        0.0,
        2.4,
        4.26,
        7.85,
        10.38,
        11.76,
        16.57,
        17.34,
    ):
        upper = 10.0 if x < 11.8 or x > 16.57 else 4.93
        start = 1.02 if abs(x) <= 4.26 else 0.0
        h.strip(d, x - 0.014, x + 0.014, start, upper, sill, 0.015)
    for t in (4.92, 6.21, 8.52):
        h.strip(d, -12.1, 11.79, t, t + 0.021, sill, 0.015)
    h.strip(d, -16.39, -12.15, 2.14, 2.54, apricot, 0.018)
    # Metallic glazing boundaries and wipers.
    for x in (11.81, 13.54, 14.4, 16.56):
        top = 8.0 if x < 14.4 else 9.95
        h.rail(d, x, x, 5.0, top, 0.023, titanium, 5, 0.078)
    h.rail(d, 14.47, 16.48, 6.636, 6.636, 0.042, sea)
    h.rail(d, 15.785, 16.433, 7.097, 8.902, 0.022, iron, 5, 0.1)
    h.rail(d, 15.64, 15.889, 6.456, 8.739, 0.027, seal, 5, 0.087)
    # Rescue door with flush catches.
    h.strip(d, 3.77, 5.324, 4.133, 6.44, red, 0.028)
    h.seal(d, 3.77, 5.324, 4.133, 6.44, 0.032, spine)
    h.strip(d, 4.102, 5.0, 5.214, 6.109, spine, 0.049)
    h.strip(d, 4.204, 4.899, 5.346, 6.031, smoke, 0.077)
    h.strip(d, 4.88, 5.198, 4.887, 4.968, graph, 0.059)
    h.strip(d, 4.06, 5.017, 4.29, 4.37, fairing, 0.046)
    for t in (4.43, 5.12, 5.99):
        h.strip(d, 3.728, 3.957, t, t + 0.112, titanium, 0.058)
    # Static-pressure probes and station lamps.
    for x, t, k in ((11.99, 4.14, 0.097), (6.1, 5.33, 0.081), (-7.91, 4.7, 0.09), (-3.09, 5.62, 0.071)):
        p = h.on(x, t, 0.012)
        n = h.normal(x, t)
        d.rod(p, move(p, n, 0.068), 0.145, spine, 10, 0.013, alloy)
        d.rod(move(p, n, 0.067), move(p, n, 0.092), k, bulb, 8)
    for t in (3.62, 5.61):
        p = h.on(16.856, t, 0.021)
        out = add(p, (0.834, 0.048, 0.12))
        d.rod(p, out, 0.039, titanium, 7)
        d.rod(out, move(out, X, 0.308), 0.024, steel, 5)


def hull_letters(d, h):
    if d.lod >= 2:
        return
    for side in (-1, 1):
        for x, t, s, size, paint in (
            (0.058, 4.777, "HALCYON", 0.555, shell),
            (-4.47, 4.714, "82", 0.714, spine),
            (9.448, 4.526, "RESCUE", 0.442, shell),
        ):
            p, u, v, _ = h.frame(x, t, 0.029 if not d.lod else 0.052, side)
            d.label(p, u, v, s, size, paint, width=0.595, spacing=0.208, slant=0.116)
        if d.lod:
            continue
        for x, t, s in ((-4.47, 5.128, "AIR 82"), (-0.32, 5.012, "OCEANIC"), (9.339, 4.812, "RIPTIDE 82")):
            p, u, v, _ = h.frame(x, t, 0.095, side)
            d.label(p, u, v, s, 0.181, spine, width=0.617, slant=0.088)


# Side sponsons smooth the joints between the wing roots and the deep cargo hold.
SPONSON = [
    (-8.73, 2.806, -1.053, 0.237, 0.256),
    (-8.14, 3.094, -1.26, 0.513, 0.472),
    (-7.15, 3.483, -1.517, 0.786, 0.732),
    (-6.33, 3.804, -1.662, 0.969, 1.011),
    (-5.76, 3.936, -1.738, 1.034, 1.127),
    (-4.07, 4.012, -1.766, 1.133, 1.156),
    (-2.03, 4.012, -1.766, 1.133, 1.156),
    (2.03, 4.012, -1.766, 1.133, 1.156),
    (4.07, 4.012, -1.766, 1.133, 1.156),
    (5.76, 3.936, -1.718, 1.054, 1.094),
    (6.91, 3.833, -1.644, 0.947, 0.93),
    (7.856, 3.64, -1.562, 0.798, 0.767),
    (8.76, 3.408, -1.401, 0.531, 0.512),
    (9.63, 3.21, -1.236, 0.171, 0.207),
]
POD_FORM = [
    (0.0, -1.0),
    (0.537, -1.0),
    (0.888, -0.768),
    (1.0, -0.35),
    (1.0, 0.293),
    (0.812, 0.79),
    (0.414, 1.0),
    (-0.42, 1.0),
    (-0.82, 0.645),
    (-1.0, 0.074),
    (-0.873, -0.557),
    (-0.536, -1.0),
    (0.0, -1.0),
]


def float_skin(d):
    def section(x, y, z, w, h, t):
        u, v = POD_FORM[t]
        return (x, y + u * w, z + v * h)

    keys = (None, None, (0, 2, 4, 5, 8, 10, 12, 13), (0, 4, 9, 13))[d.lod]
    idx = (range(13), range(13), (0, 1, 3, 4, 6, 8, 10, 11, 12), (0, 3, 5, 8, 10, 12))[d.lod]
    return stations(SPONSON, keys, list(idx), section)


def sponson(d):
    h = float_skin(d)

    def paint(x, y, a, b):
        if x >= 7.856:
            return coral if b < 6 else spine
        if x < -6.33:
            return weave
        if b <= 1 or a >= 11:
            return tough
        if b <= 2:
            return shell
        if b <= 3:
            return coral
        if b <= 4:
            return spine
        if b <= 6:
            return fairing
        return edge

    h.cover(d, paint)
    for i, n in ((0, NX), (-1, X)):
        d.face(h.sections[i][:-1], sill, n)
    # Recessed amber beacon. The lens rises below the dark underpan when lit.
    d.lathe(
        FLASH,
        Z,
        [(-0.102, 0.223), (-0.071, 0.294), (0.079, 0.332), (0.162, 0.272)],
        seal,
        (12, 8, 6, 5)[d.lod],
        bands=[sea, iron, titanium],
        caps=(apricot, None),
    )
    if d.lod == 2:
        h.strip(d, -5.642, -4.83, 0.0, 5.76, apricot, 0.032)
        h.strip(d, 4.657, 5.562, 0.0, 5.76, saffron, 0.032)
        h.strip(d, -3.873, 3.682, 2.762, 3.127, red, 0.042)
        h.strip(d, -2.01, 2.01, 3.304, 3.706, spine, 0.051)
        h.strip(d, -0.41, 0.41, 3.116, 3.392, wick, 0.072)
    if d.lod >= 2:
        return
    for x in (-5.707, -4.125, 4.825, 5.347):
        h.strip(d, x, x + 0.286, 0.01, 6.616, apricot if x < 0 else saffron, 0.016)
    for x in (-2.05, 2.05):
        h.strip(d, x - 0.035, x + 0.035, 0.0, 6.15, seal)
    for x in (-4.65, 0.0, 5.71):
        h.strip(d, x - 0.385, x + 0.387, 3.191, 3.317, wick, 0.034)
    # Flush main gear covers with inboard catches.
    for x in (-3.186, 1.276):
        d.mark((x, 4.012, -2.938), NY, X, 0.985, 2.74, spine, 0.132)
        for k in (-1, 1):
            d.mark((x, 4.012 + k * 0.219, -2.953), NY, X, 0.397, 2.596, fairing, 0.067)
        if not d.lod:
            for a in (-1.069, -0.332, 0.332, 1.069):
                for k in (-1, 1):
                    d.mark((x + a, 4.012 + k * 0.416, -2.973), NY, X, 0.071, 0.188, titanium, 0.022)
            d.mark((x, 4.012, -2.976), NY, X, 0.14, 0.481, graph, 0.044)
            d.mark((x, 4.012, -2.985), NY, X, 0.063, 0.272, saffron)
    if d.lod:
        return
    h.strip(d, -3.97, 4.01, 2.151, 2.224, saffron, 0.023)
    # Vent slats, removable panels and the rear heat exchanger.
    for a, b in ((-5.599, -4.325), (-1.541, 1.456), (2.341, 3.352)):
        h.strip(d, a, b, 3.324, 3.918, pitchblack, 0.018)
        count = round((b - a) / 0.228)
        for i in range(count):
            x = a + (b - a) * ((i + 0.5) / count)
            h.strip(d, x - 0.057, x + 0.057, 3.366, 3.891, slate, 0.045)
            h.strip(d, x + 0.057, x + 0.086, 3.366, 3.891, steel, 0.047)
    for x in (-7.148, -6.312, -5.767, -4.03, -2.018, 2.018, 4.047, 5.814, 6.923, 7.831):
        h.strip(d, x - 0.022, x + 0.022, 0.011, 6.101, graph, 0.036)
        for t in (1.611, 2.116, 2.726, 3.241, 3.914, 4.561):
            p = h.on(x + 0.124, t, 0.038)
            d.buckle(p, h.normal(x + 0.124, t), 0.041, titanium, 5)
    h.strip(d, -7.969, -6.604, 2.847, 4.32, seal, 0.029)
    for i in range(5):
        h.strip(d, -7.925 + i * 0.254, -7.847 + i * 0.254, 2.948, 4.208, titanium, 0.065)
    # Narrow seam between hull and removable side modules.
    d.bar((-4.622, 2.943, -2.669), (4.622, 2.943, -2.669), 0.127, 0.211, spine, 0.022)
    for x in (-3.492, -1.128, 1.128, 3.492):
        d.bar((x, 2.79, -2.656), (x, 3.499, -2.708), 0.148, 0.12, titanium, 0.021)


# Span from the centerline, trailing edge, leading edge, neutral Z and section depth.
FOREWING = [
    (1.84, 1.732, 12.18, 2.039, 1.114),
    (3.04, 2.329, 11.967, 2.126, 0.942),
    (3.88, 3.456, 11.61, 2.318, 0.777),
    (4.79, 4.379, 11.101, 2.393, 0.682),
    (6.28, 5.183, 10.419, 2.443, 0.536),
    (8.18, 5.687, 9.951, 2.391, 0.441),
    (8.85, 5.804, 9.887, 2.319, 0.404),
    (9.42, 5.916, 9.853, 2.243, 0.391),
    (10.13, 6.03, 9.734, 2.155, 0.363),
    (10.91, 6.15, 9.662, 2.14, 0.352),
]
HINDWING = [
    (1.82, -12.02, -1.426, 2.394, 1.013),
    (2.93, -11.88, -1.942, 2.632, 0.911),
    (3.81, -11.731, -2.681, 2.781, 0.833),
    (5.33, -11.526, -3.817, 2.94, 0.701),
    (7.47, -11.526, -4.637, 2.94, 0.593),
    (9.62, -11.526, -5.353, 2.94, 0.526),
    (11.627, -11.526, -6.173, 2.94, 0.471),
    (12.47, -11.437, -6.495, 2.983, 0.443),
    (13.19, -11.369, -6.713, 3.076, 0.414),
    (14.16, -11.147, -6.887, 3.21, 0.409),
    (14.93, -10.841, -7.051, 3.315, 0.396),
    (15.44, -10.623, -7.151, 3.36, 0.391),
]
TAIL = [
    (0.0, -15.04, -8.59, 0.0, 0.436),
    (1.6, -15.733, -10.29, 0.0, 0.39),
    (2.53, -16.118, -11.593, 0.0, 0.337),
    (4.5, -16.931, -13.913, 0.0, 0.249),
    (5.117, -17.194, -14.655, 0.0, 0.219),
    (5.821, -17.398, -15.561, 0.0, 0.176),
    (6.39, -17.521, -16.14, 0.0, 0.138),
    (6.531, -17.375, -16.406, 0.0, 0.114),
]
FOIL = [
    (0.0, -0.08),
    (0.092, -0.304),
    (0.336, -0.596),
    (0.604, -0.71),
    (0.802, -0.63),
    (0.947, -0.331),
    (1.0, 0.04),
    (0.96, 0.593),
    (0.787, 0.959),
    (0.54, 1.047),
    (0.226, 0.739),
    (0.076, 0.384),
    (0.0, 0.114),
]


def foil_skin(d, rows, keys):
    def section(y, t, l, z, h, k):
        u, v = FOIL[k]
        return t + (l - t) * u, y, z + h * v

    idx = (range(13), range(13), (0, 2, 4, 6, 8, 10, 12), (0, 3, 6, 9, 12))[d.lod]
    return stations(rows, keys, list(idx), section, -1)


def foil_cover(d, h, colors):
    h.cover(d, colors)
    for a, b in pairwise(h.sections):
        d.face([a[0], a[-1], b[-1], b[0]], inside, NX)
    d.face(h.sections[0], edge, NY)
    d.face(h.sections[-1], sea, Y)


def foil_point(h, x, y, up=False, lift=0.065):
    knots = [t for t in h.t if t >= 6] if up else [t for t in h.t if t <= 6]
    if up:
        knots = knots[::-1]
    xx = [h.point(y, t)[0] for t in knots]
    i, f = sample(xx, x)
    t = knots[i] + (knots[i + 1] - knots[i]) * f
    return h.on(y, t, lift)


def foil_paint(d, h, shapes, mat, up=False, lift=0.065):
    if not d.lod:
        conform_markings(d, h, shapes, mat, up)
        return
    for poly in shapes:
        points = [foil_point(h, x, y, up, lift) for x, y in poly]
        d.face(points, mat, Z if up else NZ, uv=poly, concave=len(points) > 4)


def foil_number(d, h, x, y, side, size, mat, up=False, tail=False):
    from drydock import glyphs

    shapes = []
    for i, letter in enumerate("82"):
        for contour in glyphs[letter]:
            shape = []
            for a, b in contour:
                u = ((i - 0.5) * 0.775 + 0.599 * (a / 6 - 0.5) + 0.158 * (b / 10 - 0.5)) * size
                v = (b / 10 - 0.5) * size
                shape.append((x + side * u, y + v) if tail else (x + v, y + side * (1 if up else -1) * u))
            shapes.append(shape)
    foil_paint(d, h, shapes, mat, up, lift=0.052 if tail else 0.09)


def wing(d, aft, side):
    if aft:
        keys = (None, None, (0, 2, 3, 5, 6, 8, 10, 11), (0, 3, 6, 9, 11))[d.lod]
        h = foil_skin(d, HINDWING, keys)
        point = AFT
        first, second, third = 11.627, 13.19, 14.93
    else:
        keys = (None, None, (0, 2, 4, 6, 8, 9), (0, 3, 6, 9))[d.lod]
        h = foil_skin(d, FOREWING, keys)
        point = FRONT
        first, second, third = 6.28, 8.85, 10.13

    def colors(y, r, a, b):
        if y >= third:
            return spine
        if y >= second:
            return apricot if a >= 6 else saffron
        if y >= first:
            return coral if a < 7 else red
        if 5 <= a <= 6:
            return edge
        if b <= 1:
            return spine
        if b <= 4:
            return fairing if not aft else sea
        return shell

    foil_cover(d, h, colors)
    if aft:
        # Fixed inboard wedge and outboard tip blend either side of the flaps.
        for sections in (
            [
                (1.86, -14.122, -11.747, 2.443, 0.517),
                (3.69, -13.774, -11.546, 2.722, 0.361),
                (5.316, -12.997, -11.463, 2.94, 0.232),
            ],
            [
                (11.642, -12.997, -11.456, 2.94, 0.227),
                (13.244, -11.931, -11.156, 3.123, 0.133),
                (14.68, -11.071, -10.734, 3.304, 0.086),
            ],
        ):
            idx = [0, 1, 2] if d.lod < 3 else [0, 2]
            s = foil_skin(d, sections, idx)
            foil_cover(d, s, lambda y, r, a, b: spine if b <= 6 else fairing)
    # Large drum hinges are fixed to the spars. The nacelles rotate on the drums.
    size = (20, 12, 8, 6)[d.lod]
    d.lathe(
        point,
        NY,
        [(0.62, 0.75), (0.807, 0.763), (0.92, 0.892), (1.23, 0.9), (1.314, 0.821)],
        graph,
        size,
        bands=[edge, iron, spine, sea],
        caps=(None, None),
    )
    d.rod(move(point, NY, 0.968), move(point, NY, 1.069), 0.934, titanium, size, caps=False)
    if d.lod == 2:
        if aft:
            foil_number(d, h, -8.374, 8.1, side, 2.554, shell)
        else:
            bars = []
            for i in (-1, 0, 1):
                y = 7.604 + i * 0.994
                bars.append([(6.895, y - 0.941), (9.099, y + 0.201), (9.099, y + 0.861), (6.895, y - 0.274)])
            foil_paint(d, h, bars, shell, lift=0.152)
        h.strip(d, second + 0.035, second + 0.33, 0.075, 11.86, shell, 0.052)
        y = 12.52 if aft else 8.56
        h.strip(d, y - 0.391, y + 0.391, 5.12, 6.687, greenice if side > 0 else redice, 0.057)
    if d.lod >= 2:
        return
    if aft:
        foil_number(d, h, -8.374, 8.1, side, 2.554, shell)
        foil_number(d, h, -8.289, 8.29, side, 2.91, spine, True)
        # Interleaved flap bearings. A thin seal spans the actuator recess.
        d.rod((-11.609, 5.34, 2.94), (-11.609, 11.62, 2.94), 0.108, graph, 6)
        for y in (5.768, 8.48, 11.192):
            d.rod((-11.662, y - 0.212, 2.94), (-11.662, y + 0.212, 2.94), 0.169, titanium, 8)
            d.bar((-11.76, y, 2.801), (-10.736, y, 2.653), 0.361, 0.237, sea, 0.059 if not d.lod else 0)
    else:
        # Three large oblique rescue bands under the forward spars.
        shapes = []
        for i in (-1, 0, 1):
            y = 7.604 + i * 0.994
            segments = 6 if d.lod else 1
            for step in range(segments):
                a = step / segments
                b = (step + 1) / segments
                edge0 = (6.815 + 2.328 * a, y - 0.922 + 1.129 * a)
                edge1 = (6.815 + 2.328 * b, y - 0.922 + 1.129 * b)
                shapes.append([edge0, edge1, (edge1[0], edge1[1] + 0.63), (edge0[0], edge0[1] + 0.63)])
        foil_paint(d, h, shapes, shell)
        foil_paint(d, h, shapes, shell, up=True)
    for t0, t1, mat in ((4.676, 4.873, sea), (5.687, 6.04, spine), (7.188, 7.35, titanium), (10.788, 10.952, sea)):
        h.strip(d, h.x[1], h.x[-1], t0, t1, mat, 0.018)
    h.strip(d, second + 0.107, second + 0.286, 0.07, 11.94, shell, 0.021)
    h.strip(d, second + 0.43, second + 0.532, 0.07, 11.94, spine, 0.025)
    # White and colored identification strips at the leading edges.
    y = 12.52 if aft else 8.56
    h.strip(d, y - 0.46, y + 0.46, 5.214, 6.513, spine, 0.043)
    h.strip(d, y - 0.312, y + 0.312, 5.627, 6.34, greenice if side > 0 else redice, 0.057)
    if d.lod:
        return
    for y in h.x[2:-1]:
        h.strip(d, y - 0.016, y + 0.016, 0.052, 11.89, slate, 0.027)
    for t in (1.23, 2.43, 8.51, 9.79):
        h.strip(d, h.x[2], h.x[-1], t, t + 0.033, slate, 0.017)
    # Hydraulic blister fairings above the spars.
    for y in (5.937, 9.737, 13.66) if aft else (5.437, 8.327):
        a = h.on(y, 10.573, 0.04)
        b = h.on(y, 11.91, 0.039)
        d.lathe(
            a,
            unit(sub(b, a)),
            [(-0.817, 0.041), (-0.467, 0.144), (0.59, 0.174), (1.317, 0.147), (1.76, 0.033)],
            fairing,
            8,
            bands=[edge, shell, shell, coral],
        )
        for dy in (-0.194, 0.194):
            h.strip(d, y + dy - 0.019, y + dy + 0.019, 8.476, 11.883, edge, 0.045)
    # Low-profile access panels on the wing undersides.
    for y in (5.232, 10.975, 13.661) if aft else (4.414, 9.53):
        h.strip(d, y - 0.337, y + 0.337, 2.136, 3.481, slate, 0.032)
        h.strip(d, y - 0.294, y + 0.294, 2.172, 3.414, edge, 0.047)
        for j in range(3):
            h.strip(d, y - 0.207, y + 0.207, 2.362 + 0.32 * j, 2.49 + 0.32 * j, sea, 0.057)
    # Exposed bearing shims and compression rings.
    for a, b, mat in ((1.142, 1.185, steel), (0.706, 0.745, iron), (0.889, 0.921, steel)):
        d.rod(move(point, NY, a), move(point, NY, b), 0.892 if a > 0.8 else 0.781, mat, 20, caps=False)
    if aft:
        d.bar((-10.275, 14.737, 3.268), TIP, 0.223, 0.201, spine, 0.034)
        d.rod(TIP, move(TIP, NX, 0.272), 0.098, steel, 8)
        d.rod(move(TIP, NX, 0.263), move(TIP, NX, 0.29), 0.076, pearl, 8)


def tail(d, side):
    with d.at((0.0, 2.148, 2.428), rot_x(61.82)):
        keys = (None, None, (0, 2, 3, 5, 6, 7), (0, 3, 5, 7))[d.lod]
        h = foil_skin(d, TAIL, keys)

        def paint(y, yy, a, b):
            if y >= 5.821:
                return spine
            if y >= 5.117:
                return saffron
            if y >= 4.5:
                return shell
            if b <= 1 or a >= 11:
                return sea
            if 5 <= a < 7:
                return fairing
            return coral

        foil_cover(d, h, paint)
        if d.lod == 2:
            foil_number(d, h, -14.337, 2.976, side, 1.54, shell, tail=True)
        if d.lod >= 2:
            return
        foil_number(d, h, -14.337, 2.976, side, 1.54, shell, tail=True)
        for a, b in ((1.102, 1.19), (10.981, 11.107)):
            h.strip(d, 0.256, 5.751, a, b, spine, 0.02)
        h.strip(d, 5.646, 5.739, 0.027, 11.972, red, 0.022)
        h.strip(d, 6.382, 6.461, 1.176, 5.314, bulb, 0.027)
        if d.lod:
            return
        for y in (1.263, 2.147, 3.891, 4.574):
            h.strip(d, y, y + 0.043, 0.097, 1.173, titanium, 0.034)
            h.strip(d, y, y + 0.043, 10.981, 11.981, titanium, 0.034)
        for y in (1.177, 4.54):
            h.strip(d, y, y + 0.023, 1.176, 10.946, slate, 0.015)
        for y in (1.333, 3.492, 4.301, 5.101):
            start = h.on(y, 0.0, 0.036)
            d.rod(start, move(start, NX, 0.548), 0.021, iron, 5)


def hold(d):
    # Plenum with actual depth. The external keel has a matching open cutout.
    x = 4.26
    y = 2.19
    z = -3.18
    high = 1.32
    d.face([(-x, -y, high), (-x, y, high), (x, y, high), (x, -y, high)], inside, NZ)
    for s in (-1, 1):
        d.face([(s * x, -y, z), (s * x, y, z), (s * x, y, high), (s * x, -y, high)], spine, scale(X, -s))
        d.face([(-x, s * y, z), (x, s * y, z), (x, s * y, high), (-x, s * y, high)], inside, scale(Y, -s))
        d.box((0, s * 2.114, -2.971), (8.489, 0.148, 0.269), titanium)
        d.box((s * 4.162, 0, -2.974), (0.19, 4.249, 0.243), sill)
        if d.lod >= 3:
            continue
        d.box((s * 2.795, 0, -0.341), (2.09, 3.664, 2.966), sea, 0.114 if d.lod < 2 else 0)
        d.box((s * 2.795, 0, -1.839), (1.793, 3.424, 0.108), spine)
        d.box((0, s * 1.954, -2.73), (7.865, 0.273, 0.227), spine)
        d.mark((0, s * 1.967, -2.854), NY, X, 0.134, 7.218, wick, 0.032)
        if d.lod >= 2:
            continue
        # Reserve cargo cells, guides and canister closures.
        for j in (-1, 0, 1):
            p = (s * 2.795, j * 1.067, -1.925)
            d.prism(p, NY, X, corner_rect(0.48, 0.868, 0.127), 0.128, tough, 0.029, edge)
            d.mark(move(p, NZ, 0.073), NY, X, 0.757, 1.42, spine, 0.104)
            d.mark(move(p, NZ, 0.09), NY, X, 0.657, 1.334, red, 0.064)
            d.mark(move(p, NZ, 0.102), NY, X, 0.123, 1.361, sea)
            for k in (-1, 1):
                d.mark(add(p, (k * 0.432, 0, -0.114)), NY, X, 0.817, 0.086, titanium)
        for k in (-1, 1):
            d.box((s * 0.548, k * 0.313, 1.101), (0.496, 0.517, 0.583), spine, 0.042 if not d.lod else 0)
            d.rod((s * 0.548 - 0.234, k * 0.313, 0.919), (s * 0.548 + 0.234, k * 0.313, 0.919), 0.234, sill, 10)
            d.box((s * 1.421, k * 0.647, 0.898), (0.233, 0.901, 0.649), graph)
            d.mark((s * 1.421, k * 0.647, 0.566), NY, X, 0.758, 0.173, bulb, 0.038)
        for j in range(7):
            p = (-3.658 + j * 1.19, s * 2.059, -0.886)
            d.box(p, (0.135, 0.24, 3.379), slate)
            d.mark(add(p, (0, -s * 0.128, -0.891)), scale(X, -s), Z, 0.105, 0.535, apricot)
            if not d.lod:
                d.box(add(p, (0, -s * 0.055, -1.953)), (0.295, 0.231, 0.239), iron, 0.047)
                d.box(add(p, (0, -s * 0.068, -2.068)), (0.158, 0.135, 0.078), saffron)
        if d.lod:
            continue
        for k in (-1, 1):
            p = (s * 0.548, k * 0.313, 0.919)
            for l in (-1, 1):
                d.rod(add(p, (l * 0.189, 0.0, 0.0)), add(p, (l * 0.242, 0.0, 0.0)), 0.306, coral, 12)
            for j in range(5):
                d.rod(add(p, (-0.165 + 0.07 * j, 0.0, 0.0)), add(p, (-0.123 + 0.07 * j, 0.0, 0.0)), 0.244, titanium, 10)
            d.bar((s * 1.121, k * 0.31, 1.197), (s * 1.121, k * 1.87, 1.197), 0.185, 0.259, titanium, 0.016)
        for j in range(10):
            a = s * 4.178
            b = -1.829 + 0.405 * j
            d.box((a, b, -2.346), (0.257, 0.2, 0.516), tough, 0.032)
        # Exposed drum motor conduits, clipped clear of the cradle.
        d.hose(
            [
                (-1.28, s * 1.724, 0.971),
                (-1.18, s * 1.671, 0.563),
                (-0.851, s * 1.56, 0.471),
                (0.905, s * 1.57, 0.471),
                (1.188, s * 1.681, 0.527),
                (1.294, s * 1.743, 0.931),
            ],
            0.076,
            apricot,
            6,
        )
        d.label((s * 2.794, 0, -2.071), NY, X, "82", 0.42, shell, slant=0.122)
        for p in (-1.12, -0.384, 0.384, 1.12):
            d.mark((p, s * 1.95, -2.873), NY, X, 0.144, 0.069, titanium)


def chin(d, h):
    d.lathe(
        LAMP,
        Z,
        [(0.114, 0.638), (0.195, 0.847), (0.327, 0.899), (0.394, 1.026), (0.787, 1.23)],
        spine,
        (24, 16, 10, 6)[d.lod],
        [iron, edge, red, sea],
        caps=(seal, None),
    )
    d.lathe(
        (-12.625, 0, 0.383),
        Z,
        [(-0.635, 0.192), (-0.526, 0.39), (-0.328, 0.531), (0.256, 0.696)],
        sea,
        (18, 12, 8, 6)[d.lod],
        [smoke, lens, sea],
        caps=(titanium, None),
    )
    if d.lod >= 2:
        return
    # Deep underbelly nacelle, with cut corners and apertures for the emitters.
    plate = [
        (-0.219, -1.447),
        (0.219, -1.447),
        (0.686, -0.561),
        (0.621, 0.511),
        (0.401, 1.16),
        (-0.401, 1.16),
        (-0.621, 0.511),
        (-0.686, -0.561),
    ]
    with d.at((10.194, 0, -2.571), rot_y(-9.213)):
        d.prism((0, 0, 0), NY, X, plate, 0.281, spine, 0.061, sea)
        d.mark((0.083, 0, -0.157), NY, X, 0.857, 1.731, smoke, 0.151)
        d.mark((-0.162, 0, -0.164), NY, X, 0.626, 0.587, slate, 0.142)
        for k in (-1, 1):
            d.rod((0.393, k * 0.174, -0.135), (0.393, k * 0.174, -0.208), 0.121, spot, 10)
    if d.lod:
        for s in (-1, 1):
            with d.at(ORIGIN, (X, scale(Y, s), Z)):
                for a, b in ((-9.76, -7.411), (-6.919, -4.753), (4.71, 7.246)):
                    h.strip(d, a, b, 0.37, 1.228, spine, 0.057)
                    for i in range(5):
                        x = a + 0.106 + (b - a - 0.222) * i / 5
                        h.strip(d, x, x + 0.174, 0.48, 1.125, titanium, 0.103)
                h.strip(d, 6.869, 9.523, 0.052, 0.29, red, 0.046)
                h.strip(d, -6.84, -4.947, 0.058, 0.33, saffron, 0.052)
                h.strip(d, 6.664, 9.425, 1.513, 1.735, apricot, 0.042)
                for x in (-3.82, -1.21, 1.21, 3.82):
                    d.box((x, 2.28, -3.106), (0.231, 0.422, 0.318), sill)
        return
    for i in range(16):
        phi = tau * i / 16
        p = add(LAMP, (0.958 * cos(phi), 0.958 * sin(phi), 0.368))
        d.buckle(p, NZ, 0.044, titanium)
    for s in (-1, 1):
        d.rod(add(LAMP, (0, s * 0.789, 0.164)), add(LAMP, (0, s * 0.806, -0.016)), 0.154, titanium, 10)
        d.rod(add(LAMP, (0, s * 0.806, 0.031)), add(LAMP, (0, s * 0.806, -0.041)), 0.09, pearl, 8)
    # Environmental intake grilles set into the aft service panels.
    for s in (-1, 1):
        with d.at(ORIGIN, (X, scale(Y, s), Z)):
            for a, b in ((-9.76, -7.411), (-6.919, -4.753), (4.71, 7.246)):
                h.strip(d, a, b, 0.37, 1.228, spine, 0.043)
                h.strip(d, a + 0.11, b - 0.11, 0.432, 1.165, pitchblack, 0.064)
                count = 7
                for i in range(count):
                    x = a + 0.187 + (b - a - 0.376) * i / count
                    h.strip(d, x, x + 0.128, 0.474, 1.138, titanium, 0.099)
            h.strip(d, 6.664, 9.425, 1.513, 1.735, apricot, 0.042)
            h.strip(d, 6.49, 9.536, 1.852, 1.918, sea, 0.037)
            h.strip(d, 6.97, 9.234, 0.053, 0.27, red, 0.044)
            for j in range(5):
                a = -6.882 + j * 0.428
                h.strip(d, a, a + 0.203, 0.074, 0.322, saffron, 0.053)
            for j in range(5):
                a = -3.941 + j * 1.933
                d.rod((a, 2.215, -3.192), (a + 0.219, 2.215, -3.192), 0.157, graph, 10)
                d.rod((a + 0.061, 2.215, -3.192), (a + 0.159, 2.215, -3.192), 0.176, steel, 10, caps=False)
                d.box((a + 0.112, 2.47, -3.041), (0.263, 0.383, 0.271), sill, 0.042)
                d.mark((a + 0.112, 2.47, -3.189), NY, X, 0.197, 0.147, saffron)


def dorsal(d, h):
    # Flattened dorsal service spine, flanked by flush induction scoops.
    rows = [
        (-12.174, 0.462, 3.539, 0.239),
        (-9.11, 0.983, 3.651, 0.363),
        (-5.544, 1.12, 3.624, 0.519),
        (2.51, 1.233, 3.811, 0.573),
        (7.116, 1.021, 3.755, 0.538),
        (8.55, 0.734, 3.944, 0.282),
        (9.71, 0.318, 3.969, 0.126),
    ]
    use = rows if d.lod < 2 else rows[::2]
    rings = [
        [
            (x, a * w, z + b * dep)
            for a, b in ((-1, -1), (1, -1), (0.981, 0.029), (0.686, 0.89), (-0.686, 0.89), (-0.981, 0.029))
        ]
        for x, w, z, dep in use
    ]
    d.loft(rings, fairing, rows=lambda i, j: shell if j == 3 else edge if j in (2, 4) else sea, caps=True)
    if d.lod >= 2:
        return
    d.lathe(
        (2.112, 0, 4.278),
        Z,
        [(-0.11, 0.879), (0.062, 0.844), (0.241, 0.676), (0.297, 0.399)],
        sea,
        14,
        bands=[spine, fairing, shell],
        caps=(None, fairing),
    )
    d.rod((-2.079, 0, 4.038), (-2.079, 0, 4.521), 0.203, seal, 12)
    d.rod((-2.079, 0, 4.486), (-2.079, 0, 4.665), 0.18, bulb, 12)
    for side in (-1, 1):
        with d.at(ORIGIN, (X, scale(Y, side), Z)):
            # Scoop and screen open toward the nose. Aft panels trail across the deck.
            sections = [
                (-10.921, 1.302, 3.101, 0.531, 0.322),
                (-8.667, 1.642, 3.264, 0.817, 0.487),
                (-5.916, 1.675, 3.384, 0.886, 0.648),
                (-2.526, 1.724, 3.531, 0.939, 0.729),
                (4.791, 1.808, 3.667, 0.827, 0.761),
                (7.096, 1.626, 3.724, 0.773, 0.599),
            ]
            bands = [
                [
                    (x, y + w * a, z + h * b)
                    for a, b in (
                        (-0.849, -1),
                        (1, -1),
                        (0.921, -0.093),
                        (0.548, 0.731),
                        (0.216, 0.92),
                        (-0.562, 0.92),
                        (-0.92, 0.563),
                    )
                ]
                for x, y, z, w, h in sections
            ]
            d.loft(
                bands,
                sea,
                rows=lambda i, j: spine if j <= 1 else shell if j == 4 else fairing,
                caps=(inside, pitchblack),
            )
            for x in (-5.899, -2.501):
                d.box((x, 1.786, 4.067), (0.119, 0.937, 0.144), spine)
            d.mark((7.112, 1.594, 3.97), NY, Z, 1.067, 0.388, inside, 0.086)
            if d.lod:
                continue
            for i in range(6):
                d.mark((7.136, 1.216 + 0.151 * i, 3.981), NY, Z, 0.053, 0.324, titanium)
            for i in range(9):
                x = -4.71 + i * 0.557
                p = (x, 1.496, 4.182 + (x + 4.71) * 0.022)
                d.box(p, (0.324, 0.686, 0.108), spine, 0.023)
                d.mark(add(p, (0.078, 0, 0.063)), Y, X, 0.532, 0.076, titanium)
            h.strip(d, -7.23, 7.453, 8.011, 8.074, coral, 0.047)
    if d.lod:
        return
    for x, z, w in ((-8.437, 4.019, 0.648), (-4.627, 4.111, 0.921), (5.457, 4.291, 0.931), (6.592, 4.281, 0.69)):
        d.mark((x, 0, z), Y, X, w, 0.587, sea, 0.13)
        d.mark((x, 0, z + 0.011), Y, X, w - 0.08, 0.49, titanium, 0.087)
    d.prism(
        (-6.998, 0, 4.298),
        X,
        Z,
        [(-0.886, -0.367), (0.596, -0.284), (0.016, 0.637), (-0.22, 0.678)],
        0.142,
        fairing,
        0.042,
        shell,
    )
    d.rod((-7.177, 0, 4.863), (-7.529, 0, 5.822), 0.033, iron, 6)
    d.rod((-3.44, 0, 4.027), (-3.773, 0, 5.261), 0.029, iron, 6)


def tail_lights(d, h):
    # The stern fairing has an auxiliary air outlet. Its shutters and
    # position lamps remain visible on a departure bank.
    p = (-17.351, 0.0, 2.307)
    if d.lod >= 3:
        return
    n = (16, 12, 8)[d.lod]
    d.lathe(
        p,
        NX,
        [(-0.283, 0.579), (0.127, 0.532), (0.301, 0.418), (0.367, 0.426)],
        sea,
        n,
        [red, spine, titanium],
        caps=(None, pitchblack),
    )
    if d.lod == 2:
        return
    for s in (-1, 1):
        with d.at(ORIGIN, (X, scale(Y, s), Z)):
            h.strip(d, -16.914, -14.411, 4.264, 5.857, spine, 0.042)
            h.strip(d, -16.726, -14.618, 4.546, 5.518, inside, 0.061)
            h.strip(d, -16.823, -16.274, 4.761, 5.298, bulb, 0.077)
            h.strip(d, -15.689, -14.187, 2.652, 2.908, saffron, 0.043)
            if not d.lod:
                for a in range(5):
                    x = -15.961 + a * 0.276
                    h.strip(d, x, x + 0.063, 4.417, 5.677, titanium, 0.086)
                d.hose([h.on(x, 6.185, 0.043) for x in (-16.985, -16.42, -14.34, -13.471)], 0.037, edge, 5)
                for x in (-14.836, -14.253):
                    p0 = h.on(x, 4.671, 0.096)
                    d.buckle(p0, h.normal(x, 4.671), 0.047, titanium)
                h.strip(d, -11.633, -10.761, 1.571, 2.332, sea, 0.037)
                h.strip(d, -11.515, -10.917, 1.702, 2.192, slate, 0.064)
    for i in range(-2, 3):
        z = i * 0.137
        width = 2.0 * sqrt(0.351**2 - z * z)
        d.box(add(p, (-0.373, 0.0, z)), (0.053, width, 0.059), sill)
        d.mark(add(p, (-0.404, 0.0, z + 0.013)), Y, Z, width * 0.96, 0.016, steel)
    if d.lod:
        return
    for i in range(10):
        theta = tau * i / 10
        d.buckle(add(p, (-0.369, 0.383 * cos(theta), 0.383 * sin(theta))), NX, 0.023, steel)
    d.lathe(
        (-12.625, 0.0, -0.214),
        NZ,
        [(0.0, 0.231), (0.083, 0.227), (0.152, 0.163), (0.198, 0.088)],
        lens,
        12,
        [titanium, smoke, sky],
        caps=(None, sky),
    )
    for side in (-1, 1):
        with d.at((0, side * 0.634, 0.0), rot_x(side * 9.0)):
            d.prism(
                (-13.541, 0.0, 0.938),
                X,
                Z,
                [(-0.849, -0.694), (-0.639, -0.873), (0.472, -0.611), (0.918, 0.151), (-0.31, 0.152)],
                0.114,
                edge,
                0.03,
                shell,
            )
    # Contrasting inspection markings on the dorsal hatch.
    d.mark((-3.268, 0.0, 4.217), Y, X, 1.091, 1.463, sea, 0.124)
    d.mark((-3.274, 0.0, 4.242), Y, X, 0.96, 1.324, tough, 0.101)
    d.logo((-3.326, 0.0, 4.257), Y, X, 0.436, spine)


def body(lod):
    d = Dock(lod, 8242)
    h = half_hull(d)
    for side in (-1, 1):
        with d.at(ORIGIN, (X, scale(Y, side), Z)):
            h.cover(d, colors)
            d.face(h.sections[0], sea, NX)
            d.face(h.sections[-1], sea, X)
            hull_trim(d, h)
            sponson(d)
            wing(d, False, side)
            wing(d, True, side)
            tail(d, side)
    hull_letters(d, h)
    hold(d)
    chin(d, h)
    dorsal(d, h)
    tail_lights(d, h)
    return d


def export():
    from halcyon_lift import MOVING

    args = sys.argv[1:]
    preview = "preview" in args
    families = {"halcyon": body, **MOVING}
    ao = int(args[0]) if args and args[0].isdigit() else 56
    for name, builder in families.items():
        if "body" in args and name != "halcyon":
            continue
        if "flight" in args and name not in ("halcyon_pod", "halcyon_left", "halcyon_right", "halcyon_flap"):
            continue
        if "hold" in args and name not in ("halcyon_door", "halcyon_hoist", "halcyon_cables"):
            continue
        for lod in range(DETAILS[name] + 1):
            mesh = builder(lod)
            unlit = name == "halcyon_beacon"
            label = "fleet_" + name + (f"_lod{lod}" if lod else "")
            mesh.save(
                label,
                ao=0 if unlit else ao,
                preview=preview,
                ao_strength=0.715,
                grade=None if unlit else partial(weather, part=name),
            )


if __name__ == "__main__":
    export()
