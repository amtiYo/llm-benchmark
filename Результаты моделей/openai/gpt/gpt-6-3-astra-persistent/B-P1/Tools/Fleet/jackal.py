"""JACKAL 47 all-electric volcanic shore racer and its open cockpit view."""

import sys
from math import cos, pi, radians, sin

import console as avionics
import numpy as np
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
    bone,
    caution,
    centroid,
    corner_rect,
    cross,
    dot,
    graph,
    ink,
    iron,
    light,
    mix,
    move,
    ochre,
    orange,
    rot_y,
    rubber,
    scale,
    seal,
    shadow,
    steel,
    sub,
    tire,
    unit,
    white,
)

rust = P("b54222", 0.52, 0.34, tex=4)
saffron = P("e65a1e", 0.42, 0.26)
sparks = P("f27729", 0.45, 0.17)
clay = P("994025", 0.49, 0.34, tex=4)
matte = P("29353a", 0.6, 0.39, tex=4)
shadow0 = P("192229", 0.62, 0.24)
bead = P("474b48", 0.76, 0.11, tex=7)
tread = P("383b38", 0.81, 0.035, tex=4)
ridge = P("2a302f", 0.82, 0.05, tex=3)
burnished = P("747875", 0.39, 0.7, tex=4)
motor = P("1c3038", 0.36, 0.71, tex=4)
aluminum = P("899395", 0.41, 0.7)
platinum = P("a8b1aa", 0.33, 0.68)
ash = P("595e5c", 0.48, 0.33, tex=4)
stone = P("acaa9d", 0.54, 0.21, tex=4)
meniscus = P("233e47", 0.19, 0.56, tex=5)
smoke = P("19313d", 0.13, 0.53, tex=5)
lens = light("ddf6ff", 6.7)
arc = light("49e7ff", 5.7)
tail = light("ff3624", 6.2)
warn = light("ff8a21", 3.3)
phosphor = light("bcf3ff", 2.2)
plate = light("ffdfa0", 1.22)


def mirror(s):
    return (X, scale(Y, s), Z)


def wheel(lod=0):
    d = Dock(lod)
    if lod == 3:
        # A wheel at the far switch has a projected diameter under 20 px.
        d.lathe(
            ORIGIN,
            Y,
            [(-0.16, 0.488), (0.147, 0.49), (0.176, 0.272), (0.177, 0.213)],
            ridge,
            12,
            [tread, tire, rust],
            (shadow, graph),
        )
        return d
    n = (32, 18, 11)[lod]
    # Tire carcass. At ±0.95 centerline and .49 m radius the tread is fractionally
    # staggered, so three independent lugs always meet the terrain in silhouette.
    if lod == 0:
        ring = [
            (-0.143, 0.242),
            (-0.17, 0.323),
            (-0.166, 0.379),
            (-0.151, 0.434),
            (-0.121, 0.46),
            (0.12, 0.46),
            (0.149, 0.437),
            (0.167, 0.394),
            (0.174, 0.333),
            (0.164, 0.283),
            (0.156, 0.266),
        ]
        colors = [ridge, tire, ridge, tire, seal, tread, ridge, tire, ridge, tread]
    elif lod == 1:
        ring = [
            (-0.156, 0.249),
            (-0.157, 0.399),
            (-0.13, 0.47),
            (0.132, 0.47),
            (0.164, 0.399),
            (0.173, 0.323),
            (0.159, 0.269),
        ]
        colors = [tire, ridge, tread, tire, tire, ridge]
    else:
        ring = [(-0.151, 0.435), (-0.123, 0.49), (0.137, 0.49), (0.172, 0.412), (0.158, 0.255)]
        colors = [ridge, tire, ridge, tread]
    d.lathe(ORIGIN, Y, ring, ridge, n, colors, (shadow, None))
    d.lathe(
        ORIGIN,
        Y,
        [(-0.115, 0.257), (0.12, 0.27), (0.153, 0.274), (0.166, 0.262), (0.164, 0.237), (0.116, 0.219)],
        iron,
        n,
        [graph, rubber, aluminum, rust, iron],
        (seal, shadow),
    )
    if lod == 2:
        d.rod((0, 0.121, 0), (0, 0.169, 0), 0.133, alloy, 8)
        return d
    if lod == 0:
        d.lathe(ORIGIN, Y, [(0.168, 0.363), (0.176, 0.358), (0.178, 0.352), (0.17, 0.348)], ridge, n, caps=False)
        d.lathe(ORIGIN, Y, [(0.167, 0.316), (0.175, 0.312), (0.175, 0.309), (0.169, 0.304)], ridge, n, caps=False)
        d.lathe(ORIGIN, Y, [(0.167, 0.405), (0.172, 0.398), (0.172, 0.393), (0.167, 0.387)], bead, n, caps=False)
    segments = (24, 16)[lod]
    for i in range(segments):
        with d.at(ORIGIN, rot_y(i * 360 / segments)):
            if lod == 0:
                # Deep swept shoulder lugs with asymmetric chevron grooves
                sign = 1 if i % 2 else -1
                for s in (-1, 1):
                    with d.at(ORIGIN, mirror(s)):
                        x = 0.009 * s * sign
                        d.prism(
                            (x, 0.074, 0.468),
                            X,
                            Y,
                            [
                                (-0.061, 0.069),
                                (-0.051, 0.004),
                                (-0.018, -0.073),
                                (0.041, -0.073),
                                (0.025, 0.013),
                                (0.058, 0.068),
                            ],
                            0.042,
                            tread,
                        )
                        d.bar((x, 0.127, 0.464), (x, 0.166, 0.41), 0.085, 0.035, bead if i % 4 == 0 else tread, up=Y)
                        d.mark((x, 0.059, 0.491), X, NY, 0.052, 0.009, ridge)
                # Raised rubber sidewall lugs
                d.plate(
                    (0.012, 0.178, 0.376),
                    X,
                    Z,
                    [(-0.021, -0.024), (0.011, -0.024), (0.024, 0.022), (-0.011, 0.022)],
                    bead,
                )
                if i % 3 == 0:
                    d.buckle((0, 0.167, 0.251), Y, 0.012, platinum, 6)
            else:
                d.box((0, 0, 0.473), (0.132, 0.296, 0.032), tread if i % 2 else bead)
    # Floating forged lattice, separate center cap and countersunk nuts
    spokes = 7
    for i in range(spokes):
        with d.at(ORIGIN, rot_y(i * 360 / spokes)):
            poly = [(-0.028, 0.051), (0.031, 0.058), (0.067, 0.204), (0.052, 0.238), (0.011, 0.232), (-0.02, 0.148)]
            d.prism((0, 0.151, 0), X, Z, poly, 0.052, aluminum, 0.008 if lod == 0 else 0, platinum)
            if lod == 0:
                d.plate((0, 0.179, 0), X, Z, [(-0.006, 0.116), (0.017, 0.119), (0.046, 0.21), (0.03, 0.213)], iron)
                d.buckle((0, 0.195, 0.076), Y, 0.014, steel, 6)
            d.prism((0, 0.154, 0), X, Z, [(0.023, 0.139), (0.041, 0.168), (0.113, 0.189), (0.131, 0.169)], 0.034, iron)
    d.lathe(
        ORIGIN,
        Y,
        [(0.128, 0.104), (0.18, 0.102), (0.196, 0.09), (0.201, 0.056), (0.213, 0.046)],
        graph,
        14,
        [alloy, saffron, iron, silver0],
        (None, graph),
    )
    if lod == 0:
        d.logo((0, 0.216, 0), X, Z, 0.043, sparks)
        wheel_text(d)
    return d


silver0 = P("c0c6c2", 0.29, 0.87)


def axle(d, x, s):
    lod = d.lod
    k = 0.009 if lod == 0 else 0
    d.rod((x, 0, 0.483), (x, 0.88, 0.491), 0.111, graph, 9 if lod == 0 else 6)
    d.rod((x, 0.554, 0.484), (x, 0.828, 0.494), 0.081, alloy, 8 if lod == 0 else 6)
    if lod > 0:
        return
    d.rod((x, 0.715, 0.485), (x, 0.79, 0.492), 0.148, iron, 10, 0.015, alloy)
    for off in (-0.187, 0.187):
        d.bar((x + 0.61 * off, 0.352, 0.439), (x + 0.16 * off, 0.809, 0.451), 0.077, 0.075, iron, 0.009, edge=alloy)
        d.bar((x + 0.61 * off, 0.416, 0.733), (x + 0.18 * off, 0.786, 0.541), 0.052, 0.049, steel, 0.006, edge=iron)
    a = (x + 0.016, 0.522, 0.916)
    b = (x + 0.019, 0.648, 0.462)
    d.rod(a, b, 0.041, steel, 8)
    d.rod(a, mix(a, b, 0.451), 0.069, iron, 9, k, steel)
    for j in range(7):
        d.rod(mix(a, b, 0.31 + j * 0.087), mix(a, b, 0.345 + j * 0.087), 0.078, saffron, 8)
    for i in range(3):
        d.rod((x, 0.618 + 0.056 * i, 0.489), (x, 0.663 + 0.056 * i, 0.489), 0.118, seal, 8)


def lower(d):
    lod = d.lod
    k = 0.032 if lod == 0 else 0
    # Narrow floor under the arches, wider energy tub between the wheels.
    # The front wheel wells allow for the complete steering sweep.
    hull = [
        (-2.217, 0.655, 0.489, 1.131),
        (-1.981, 0.721, 0.328, 1.122),
        (-1.21, 0.69, 0.279, 1.164),
        (-0.9, 0.804, 0.263, 1.204),
        (0.934, 0.804, 0.256, 1.208),
        (1.112, 0.529, 0.267, 1.14),
        (1.267, 0.533, 0.269, 1.112),
        (1.52, 0.645, 0.29, 1.081),
        (1.749, 0.534, 0.319, 1.027),
        (1.953, 0.535, 0.331, 1.012),
        (2.068, 0.683, 0.346, 0.994),
        (2.24, 0.593, 0.531, 0.914),
    ]
    rings = [[(x, y, (lo + hi) * 0.5 + z) for y, z in corner_rect(w, (hi - lo) * 0.5, 0.103)] for x, w, lo, hi in hull]
    d.loft(rings, matte, lambda i, j: shadow if j in (0, 1, 7) else matte if j != 4 else graph, caps=(graph, iron))
    d.box((0, 0, 0.73), (1.839, 1.921, 0.811), graph, k, iron)
    if lod == 2:
        d.box((0, 0, 0.259), (2.14, 1.193, 0.148), iron)
        for x in (-1.52, 1.52):
            d.rod((x, -0.92, 0.49), (x, 0.92, 0.49), 0.124, iron, 6)
        return
    d.box((-0.071, 0, 0.287), (2.114, 1.311, 0.123), iron, k, steel)
    for i in (-1, 1):
        d.box((0, 0.448 * i, 0.229), (2.14, 0.127, 0.091), steel, k * 0.5, iron)
    if lod == 0:
        d.box((0.013, 0, 0.216), (1.935, 0.619, 0.044), graph, 0.013, steel)
        for j in range(7):
            d.mark((-0.71 + 0.241 * j, 0, 0.191), X, Y, 0.143, 0.503, iron, 0.031)
    for x in (-1.52, 1.52):
        for s in (-1, 1):
            with d.at(ORIGIN, mirror(s)):
                axle(d, x, s)


def fender(d, x, s):
    lod = d.lod
    # Extruded half-rings retain a visible mudguard gap over the spinning tire.
    arc_angles = (9, 29, 53, 75, 105, 127, 151, 171) if lod == 0 else (11, 43, 72, 108, 137, 169)
    rs = []
    for a0 in arc_angles:
        a = radians(a0)
        nx, nz = cos(a), sin(a)

        def pos(r, y, nx=nx, nz=nz):
            return (x + nx * r, y, 0.49 + nz * r)

        if lod == 0:
            rs.append(
                [
                    pos(r, y)
                    for r, y in (
                        (0.557, 0.691),
                        (0.557, 1.049),
                        (0.583, 1.107),
                        (0.631, 1.113),
                        (0.659, 1.088),
                        (0.671, 0.972),
                        (0.646, 0.708),
                    )
                ]
            )
        else:
            rs.append([pos(r, y) for r, y in ((0.558, 0.676), (0.558, 1.105), (0.653, 1.108), (0.665, 0.672))])

    def paint(i, j):
        if j == 0:
            return shadow0
        if lod:
            return graph if j == 1 else saffron
        if j == 1:
            return seal
        if j == 2:
            return graphite
        if j == 3:
            return alloy
        if j == 4:
            return saffron if i not in (0, 6) else graph
        return clay

    d.loft(rs, iron, paint, caps=(graph, graph))
    if lod == 2:
        d.box((x, 0.782, 1.128), (1.082, 0.514, 0.116), saffron)
        return
    # Flare ends and lateral shoulder. Metal unibody carries an orange wrap above.
    for sign in (-1, 1):
        a, b = [(x + sign * dx, 0.897, z) for dx, z in ((0.611, 0.623), (0.62, 0.42))]
        if abs(x + sign * 0.62) > 2:
            d.bar(a, b, 0.379, 0.104, graph, 0.01 if lod == 0 else 0, up=X)
    d.box((x, 0.782, 1.128), (1.082, 0.514, 0.116), saffron, k_fender if lod == 0 else 0, clay)
    if lod == 0:
        for a0 in (19, 42, 66, 94, 119, 145, 163):
            a = radians(a0)
            p = (x + 0.604 * cos(a), 1.116, 0.49 + 0.604 * sin(a))
            d.buckle(p, Y, 0.015, steel)
        # Repeated anti-glare strakes over the wheel crown
        for j in range(4):
            d.mark((x - 0.337 + j * 0.189, 0.884, 1.189), X, NY, 0.058, 0.235, graph, 0.012)
        for sign in (-1, 1):
            p = (x + sign * 0.425, 1.047, 0.968)
            with d.at(p, rot_y(sign * 44)):
                d.box(ORIGIN, (0.136, 0.101, 0.034), clay, 0.005, saffron)
                d.mark((0, 0.054, 0.001), X, Z, 0.109, 0.016, warn)
        # Trailing-edge rubber splash guard
        d.prism(
            (x - 0.591, 0.939, 0),
            Y,
            Z,
            [(-0.153, 0.653), (-0.142, 0.232), (-0.084, 0.166), (0.144, 0.169), (0.172, 0.627)],
            0.021,
            seal,
        )
        d.box((x - 0.617, 0.944, 0.527), (0.037, 0.323, 0.063), iron, 0.008, alloy)
        d.mark((x - 0.603, 0.939, 0.206), Y, Z, 0.244, 0.019, rust)


k_fender = 0.015
graphite = P("344045", 0.58, 0.42, tex=4)


def side_shell(d, s):
    level = d.lod
    k = 0.017 if level == 0 else 0
    # Character line over the door, then two concave recess panels with hinges.
    p = [
        (-0.966, 0.573),
        (-0.849, 0.417),
        (0.847, 0.417),
        (0.978, 0.566),
        (0.928, 1.084),
        (0.728, 1.238),
        (-0.786, 1.257),
        (-0.946, 1.132),
    ]
    d.prism((0, 0.923, 0), X, Z, p, 0.141, matte, k, iron)
    hood = [
        (-0.861, 0.627),
        (-0.747, 0.512),
        (0.68, 0.512),
        (0.902, 0.778),
        (0.866, 1.102),
        (0.72, 1.224),
        (-0.714, 1.247),
        (-0.851, 1.121),
    ]
    d.prism((0, 0.974, 0), X, Z, hood, 0.084, saffron, k, sparks)
    d.plate(
        (0, 1.022, 0),
        X,
        Z,
        [(-0.85, 0.64), (-0.74, 0.531), (0.248, 0.531), (0.617, 1.213), (-0.714, 1.237), (-0.844, 1.105)],
        rust,
    )
    d.plate(
        (0, 1.025, 0),
        X,
        Z,
        [(-0.782, 0.667), (-0.672, 0.587), (-0.381, 0.587), (-0.035, 1.169), (-0.664, 1.169), (-0.782, 1.076)],
        graphite,
    )
    d.plate((0, 1.028, 0), X, Z, [(-0.324, 0.586), (-0.253, 0.586), (0.089, 1.167), (0.028, 1.167)], bone)
    d.mark((-0.018, 1.029, 0.643), X, Z, 1.351, 0.079, matte, 0.017)
    d.box((0.008, 0.929, 0.413), (1.876, 0.31, 0.149), graph, k, iron)
    if level == 2:
        d.box((0.012, 1.078, 0.422), (0.808, 0.175, 0.1), iron)
        d.box((0.634, 1.039, 1.383), (0.111, 0.293, 0.088), graph)
        return
    # Body bridge behind the upper flare where it meets the canopy trim.
    d.prism(
        (0, 0.823, 0),
        X,
        Z,
        [(-1.683, 1.14), (-1.338, 1.107), (-0.674, 1.161), (-0.724, 1.262), (-1.306, 1.278)],
        0.337,
        saffron,
        k,
        rust,
    )
    d.prism(
        (0, 0.817, 0), X, Z, [(0.651, 1.021), (1.582, 1.138), (1.489, 1.198), (0.689, 1.268)], 0.313, saffron, k, sparks
    )
    d.rod((-0.859, 1.074, 0.411), (0.87, 1.074, 0.411), 0.053, steel, 9)
    d.box((-0.01, 1.079, 0.423), (0.792, 0.174, 0.103), iron, k * 0.5, alloy)
    d.box((0.014, 0.971, 0.503), (1.622, 0.133, 0.066), rust, k * 0.5, saffron)
    # Front and rear hinges, reinforced slide over lower sill
    for x in (-0.713, 0.731):
        for z in (0.746, 1.054):
            d.box((x, 1.038, z), (0.089, 0.035, 0.109), graph, k * 0.38, alloy)
            if level == 0:
                d.rod((x, 1.069, z - 0.068), (x, 1.069, z + 0.068), 0.019, iron, 8, 0.004, steel)
                for q in (-1, 1):
                    d.buckle((x, 1.057, z + 0.038 * q), Y, 0.009, platinum)
    d.box((0.392, 1.032, 1.112), (0.298, 0.038, 0.063), clay, k * 0.6, iron)
    d.box((0.39, 1.059, 1.109), (0.221, 0.022, 0.032), graph, k * 0.4, steel)
    d.mark((0.414, 1.072, 1.109), X, Z, 0.121, 0.011, aluminum)
    u = NX if s == -1 else X
    d.label((-0.476, 1.038, 0.933), u, Z, "47", 0.281, ink, width=0.562, slant=0.098)
    d.logo((0.511, 1.032, 0.884), u, Z, 0.143, ink)
    if level > 0:
        return
    d.label((0.448, 1.037, 0.751), u, Z, "JACKAL", 0.054, black, width=0.595, spacing=0.134)
    # Orange wear bands and kick rail fasteners
    for j in range(9):
        x = -0.332 + j * 0.083
        d.mark((x, 1.081, 0.478), X, NY, 0.04, 0.113, seal)
        if j % 2 == 0:
            d.buckle((x, 1.168, 0.423), Y, 0.012, steel)
    for x in (-0.767, -0.594, 0.598, 0.767):
        d.rod((x, 0.893, 0.38), (x, 1.09, 0.407), 0.043, iron, 7, 0.006, alloy)
        d.buckle((x, 1.129, 0.411), Y, 0.018, steel, 6)
    for j in range(13):
        d.mark((-0.563 + j * 0.091, 1.031, 0.649), X, Z, 0.045, 0.016, bone if j % 4 else amber)
    # Short raised service bars cut across the painted panel.
    for x in (0.129, 0.195, 0.261):
        d.bar((x, 1.031, 0.848), (x + 0.106, 1.031, 1.023), 0.029, 0.012, clay, 0.003, up=Y, edge=saffron)
    # Mirror body, supporting strut, reflective inner panel
    d.rod((0.639, 0.871, 1.236), (0.635, 1.079, 1.37), 0.026, iron, 8)
    d.box((0.635, 1.089, 1.389), (0.11, 0.193, 0.103), graph, 0.023, alloy)
    d.mark((0.576, 1.089, 1.394), Y, Z, 0.143, 0.069, meniscus, 0.019)
    d.mark((0.694, 1.089, 1.39), NY, Z, 0.116, 0.018, warn)
    for j in range(43):
        x = d.rng.uniform(-0.793, 0.76)
        z = d.rng.uniform(0.631, 0.716)
        w = d.rng.uniform(0.009, 0.058)
        d.plate(
            (x, 1.032, z),
            X,
            Z,
            [(-w, 0.001), (w, -0.003), (w * 0.3, 0.003), (-w * 0.8, 0.005)],
            (iron if j % 3 else alloy).shade(d.rng.uniform(0.61, 0.96)),
        )


def canopy(d, cockpit):
    level = d.lod
    k = 0.014 if level == 0 else 0
    # Armored bubble. Open apertures in the driver's version; dark laminated
    # glass on the persistent exterior version. Hard points coincide across LODs.
    a = [(-1.322, -0.814, 1.195), (1.089, -0.81, 1.174), (1.089, 0.81, 1.174), (-1.322, 0.814, 1.195)]
    b = [(-0.772, -0.666, 1.764), (0.475, -0.653, 1.756), (0.475, 0.653, 1.756), (-0.772, 0.666, 1.764)]
    c = [(-0.733, -0.594, 1.813), (0.414, -0.584, 1.811), (0.414, 0.584, 1.811), (-0.733, 0.594, 1.813)]
    if not cockpit:
        if level == 2:
            d.loft([a, b], smoke)
        else:
            for i in range(4):
                laminated(d, a[i - 1], a[i], b[i], b[i - 1])
    d.loft([b, c], matte, caps=(graph, iron))
    d.prism((-0.141, 0, 1.805), X, Y, corner_rect(0.688, 0.719, 0.161), 0.093, aluminum, k, platinum)
    d.prism((-0.169, 0, 1.85), X, Y, corner_rect(0.605, 0.607, 0.123), 0.067, bone, k, white)
    for i in range(4):
        # Pillars visually pronounced enough to retain silhouette at range.
        p, q = a[i], b[i]
        d.bar(p, q, 0.087, 0.105, graph, k, edge=alloy)
        j = (i + 1) % 4
        d.bar(a[i], a[j], 0.12, 0.122, matte, k, edge=iron)
        d.bar(b[i], b[j], 0.117, 0.102, graph, k, edge=burnished)
    d.mark((-0.142, 0, 1.891), NY, NX, 1.043, 0.927, graph, 0.102)
    d.label((-0.155, 0, 1.898), Y, X, "47", 0.568, ink, width=0.602, spacing=0.171, slant=0.102)
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            if level == 2:
                d.bar((-0.797, 0.727, 1.763), (-1.643, 0.875, 1.194), 0.157, 0.159, saffron)
                d.bar((0.637, 0.872, 1.236), (0.635, 1.05, 1.37), 0.061, 0.061, iron)
                continue
            d.bar((-0.25, 0.812, 1.196), (-0.412, 0.666, 1.774), 0.077, 0.074, graph, k * 0.7, edge=iron)
            d.bar((-0.873, 0.814, 1.195), (-0.623, 0.663, 1.779), 0.064, 0.067, iron, k * 0.7, edge=alloy)
            d.rod((-0.754, 0.619, 1.88), (0.411, 0.619, 1.88), 0.032, iron, 8)
            d.box((-0.521, 0.619, 1.855), (0.087, 0.091, 0.102), graph, k, alloy)
            d.box((0.188, 0.619, 1.855), (0.087, 0.091, 0.102), graph, k, alloy)
            # External survival cage and aerodynamic rear sail
            d.bar((-0.797, 0.703, 1.763), (-1.643, 0.875, 1.194), 0.112, 0.117, matte, k, edge=alloy)
            d.prism(
                (0, 0.804, 0),
                X,
                Z,
                [(-1.714, 1.186), (-1.418, 1.207), (-0.794, 1.642), (-0.77, 1.763), (-0.991, 1.714), (-1.633, 1.364)],
                0.097,
                saffron,
                k,
                sparks,
            )
            if level == 0:
                d.rod((-0.684, 0.719, 1.746), (-1.693, 0.938, 1.223), 0.048, steel, 9, 0.006, iron)
                d.rod((-0.736, 0.733, 1.724), (-1.104, 0.815, 1.533), 0.058, graph, 9, 0.006, steel)
                for i in range(4):
                    k0 = i * 0.132
                    d.bar(
                        (-1.458 + k0, 0.863, 1.327 + k0 * 0.558),
                        (-1.374 + k0, 0.863, 1.351 + k0 * 0.558),
                        0.027,
                        0.023,
                        iron,
                        0.003,
                        up=Y,
                    )
    d.box((0.417, 0, 1.876), (0.168, 1.283, 0.126), graph, k, iron)
    if level >= 1:
        d.mark((0.508, 0, 1.875), NY, Z, 1.114, 0.061, lens)
    if level == 0:
        d.mark((0.504, 0, 1.879), NY, Z, 1.214, 0.083, shadow, 0.017)
        for i in range(12):
            y = (i - 5.5) * 0.099
            d.box((0.514, y, 1.878), (0.021, 0.082, 0.062), iron, 0.005, aluminum)
            d.mark((0.527, y, 1.878), NY, Z, 0.069, 0.047, lens if i not in (0, 11) else caution, 0.009)
        for y in (-0.614, 0.614):
            d.buckle((0.508, y, 1.876), X, 0.025, silver0)
        # Wiper vane follows the windshield angle
        for s in (-1, 1):
            d.rod((1.086, 0.546 * s, 1.244), (1.036, 0.225 * s, 1.273), 0.009, seal, 6)
            d.bar((1.04, 0.082 * s, 1.267), (0.998, 0.633 * s, 1.306), 0.013, 0.018, graph, 0.003)


def hood(d):
    level = d.lod
    k = 0.021 if level == 0 else 0
    # Low sloping nose with a cut-out at the top of each tire arch.
    stations = [
        (0.828, 0.781, 1.213, 1.087),
        (1.124, 0.793, 1.247, 1.089),
        (1.571, 0.804, 1.174, 1.047),
        (2.067, 0.744, 1.119, 0.911),
        (2.218, 0.698, 1.006, 0.852),
    ]

    def cross_section(x, w, hi, lo):
        return [
            (x, y, z)
            for y, z in (
                (-w * 0.86, lo),
                (w * 0.86, lo),
                (w, lo + 0.067),
                (w * 0.944, hi - 0.048),
                (w * 0.732, hi),
                (-w * 0.732, hi),
                (-w * 0.944, hi - 0.048),
                (-w, lo + 0.067),
            )
        ]

    d.loft(
        [cross_section(*a) for a in stations],
        saffron,
        lambda i, j: graphite if j == 0 else clay if j in (1, 7) else saffron,
        caps=True,
    )
    d.box((2.161, 0, 0.778), (0.201, 1.67, 0.43), graph, k, iron)
    d.box((2.286, 0, 0.553), (0.193, 1.749, 0.213), iron, k, alloy)
    d.box((2.314, 0, 0.806), (0.116, 1.039, 0.323), graph, k, iron)
    d.mark((2.379, 0, 0.811), NY, Z, 0.964, 0.257, seal, 0.056)
    if level == 2:
        d.box((2.272, 0, 0.341), (0.25, 1.093, 0.165), iron)
        d.box((1.541, 0, 1.183), (0.912, 0.854, 0.083), graph)
        d.box((1.621, 0, 1.23), (0.374, 0.652, 0.08), clay)
    if level < 2:
        for j in range(11):
            d.mark((2.384, (j - 5) * 0.08, 0.81), NY, Z, 0.031, 0.214, alloy, 0.006)
        d.mark((2.39, 0, 0.814), NY, Z, 0.369, 0.202, graph, 0.031)
        d.logo((2.395, 0, 0.814), NY, Z, 0.152, saffron)
        d.prism((1.541, 0, 1.178), X, Y, corner_rect(0.465, 0.439, 0.091), 0.081, graph, k, iron)
        d.box((1.621, 0, 1.229), (0.373, 0.641, 0.084), clay, k * 0.6, saffron)
        d.mark((1.809, 0, 1.233), NY, Z, 0.537, 0.052, shadow, 0.013)
        d.mark((1.821, 0, 1.231), NY, Z, 0.431, 0.027, arc, 0.006)
        d.box((2.272, 0, 0.341), (0.25, 1.093, 0.165), iron, k, aluminum)
        d.mark((2.406, 0, 0.35), NY, Z, 0.869, 0.094, graph, 0.019)
        for j in range(5):
            d.mark((2.414, (j - 2) * 0.145, 0.351), NY, Z, 0.067, 0.067, alloy, 0.014)
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            # Signature C-shaped running lights and paired luminous pulse banks
            d.box((2.231, 0.746, 0.916), (0.251, 0.493, 0.218), clay, k, sparks)
            d.mark((2.364, 0.751, 0.924), NY, Z, 0.423, 0.157, shadow, 0.032)
            if level == 2:
                d.mark((2.371, 0.754, 0.933), NY, Z, 0.336, 0.085, lens, 0.015)
                d.box((1.641, 0.68, 1.196), (0.843, 0.279, 0.217), matte)
                d.mark((2.069, 0.68, 1.196), NY, Z, 0.199, 0.114, arc)
                continue
            d.mark((2.371, 0.755, 0.981), NY, Z, 0.308, 0.023, lens)
            d.mark((2.371, 0.919, 0.936), NY, Z, 0.024, 0.111, lens)
            d.mark((2.371, 0.836, 0.883), NY, Z, 0.18, 0.022, lens)
            d.rod((2.354, 0.665, 0.915), (2.402, 0.665, 0.915), 0.065, iron, 10, 0.009 if level == 0 else 0, steel)
            d.rod((2.399, 0.665, 0.915), (2.412, 0.665, 0.915), 0.046, lens, 10)
            d.box((2.19, 0.752, 0.663), (0.263, 0.333, 0.122), graph, k * 0.5, iron)
            d.mark((2.327, 0.749, 0.675), NY, Z, 0.211, 0.047, warn, 0.009)
            # Arcade energy emitter, a faceted ring with a horizontal opening
            d.prism((1.641, 0.68, 1.196), Y, Z, corner_rect(0.14, 0.103, 0.057), 0.773, matte, k, alloy)
            d.prism((2.031, 0.68, 1.196), Y, Z, corner_rect(0.148, 0.112, 0.049), 0.126, saffron, k * 0.5, orange)
            d.mark((2.101, 0.68, 1.196), NY, Z, 0.229, 0.157, shadow, 0.046)
            d.mark((2.107, 0.68, 1.196), NY, Z, 0.157, 0.081, arc, 0.024)
            if level == 0:
                for i in range(4):
                    x = 1.364 + i * 0.126
                    d.box((x, 0.68, 1.299), (0.048, 0.179, 0.033), iron, 0.007, steel)
                    d.mark((x, 0.824, 1.194), X, Z, 0.058, 0.081, graph, 0.014)
                d.bar((1.294, 0.554, 1.278), (1.919, 0.554, 1.278), 0.037, 0.03, alloy, 0.005)
                d.rod((2.291, 0.813, 0.488), (2.418, 0.813, 0.487), 0.068, graph, 9, 0.009, alloy)
                pts = [
                    (2.424, 0.864, 0.487),
                    (2.471, 0.879, 0.449),
                    (2.472, 0.846, 0.387),
                    (2.472, 0.779, 0.383),
                    (2.421, 0.769, 0.473),
                ]
                d.hose(pts, 0.021, orange, 6)
                d.rod((2.144, 0.99, 0.555), (2.291, 0.995, 0.779), 0.046, iron, 8, 0.008, alloy)
                d.rod((2.291, 0.995, 0.779), (2.256, 0.998, 1.061), 0.045, alloy, 8, 0.008, iron)
                d.mark((2.252, 1.003, 0.924), X, Z, 0.119, 0.053, warn, 0.012)
                for x in (1.121, 1.951):
                    d.box((x, 0.328, 1.246), (0.192, 0.091, 0.029), iron, 0.005, alloy)
                    d.buckle((x, 0.329, 1.26), Z, 0.024, steel, 6)
    if level == 0:
        for i in range(7):
            d.mark((1.327, 0.057 * (i - 3), 1.25), Y, X, 0.032, 0.056, alloy if i != 3 else amber)
        d.rod((2.402, -0.697, 0.546), (2.402, 0.697, 0.546), 0.047, steel, 10)
        for s in (-1, 1):
            d.rod((2.405, 0.384 * s, 0.503), (2.405, 0.384 * s, 0.997), 0.041, iron, 8, 0.006, alloy)


def stern(d):
    level = d.lod
    k = 0.019 if level == 0 else 0
    d.box((-1.756, 0, 1.062), (0.991, 1.49, 0.297), clay, k, saffron)
    d.box((-2.161, 0, 0.765), (0.279, 1.817, 0.463), graph, k, iron)
    d.box((-2.249, 0, 0.517), (0.187, 1.823, 0.197), alloy, k, steel)
    d.box((-2.29, 0, 0.938), (0.111, 1.508, 0.317), matte, k, iron)
    d.mark((-2.355, 0, 0.929), Y, Z, 1.284, 0.209, seal, 0.047)
    d.logo((-2.362, 0, 0.933), Y, Z, 0.148, saffron)
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            d.box((-2.228, 0.768, 1.019), (0.209, 0.481, 0.179), clay, k, sparks)
            d.mark((-2.338, 0.765, 1.026), Y, Z, 0.416, 0.131, graph, 0.022)
            d.mark((-2.347, 0.765, 1.041), Y, Z, 0.37, 0.056, tail, 0.011)
            d.box((-2.259, 0.56, 0.67), (0.133, 0.426, 0.16), iron, k, steel)
            d.mark((-2.332, 0.562, 0.676), Y, Z, 0.364, 0.089, shadow, 0.021)
            d.mark((-2.341, 0.562, 0.678), Y, Z, 0.27, 0.038, arc, 0.009)
            if level == 2:
                continue
            for i in range(4):
                d.mark((-2.359, 0.223 + i * 0.083, 0.924), Y, Z, 0.039, 0.127, burnished, 0.006)
            d.mark((-2.349, 0.826, 0.992), Y, Z, 0.221, 0.019, tail)
            d.mark((-2.248, 1.014, 1.021), X, Z, 0.146, 0.069, tail, 0.014)
            d.box((-2.166, 0.769, 0.462), (0.273, 0.334, 0.208), graph, k, iron)
            d.mark((-2.313, 0.773, 0.45), Y, Z, 0.237, 0.104, steel, 0.014)
            d.box((-1.844, 0.63, 1.205), (0.578, 0.294, 0.166), iron, k, aluminum)
            d.mark((-1.851, 0.628, 1.291), X, NY, 0.491, 0.213, seal, 0.021)
            for i in range(5):
                d.mark((-2.042 + i * 0.091, 0.631, 1.295), X, NY, 0.039, 0.163, iron)
            if level == 0:
                # Retaining cable assembly under the rear module
                pts = [
                    (-2.368, 0.733, 0.471),
                    (-2.413, 0.718, 0.416),
                    (-2.439, 0.742, 0.352),
                    (-2.439, 0.817, 0.347),
                    (-2.417, 0.837, 0.413),
                    (-2.368, 0.82, 0.473),
                ]
                d.hose(pts, 0.021, orange, 7)
                d.rod((-2.221, 0.742, 0.459), (-2.364, 0.746, 0.459), 0.067, iron, 9, 0.009, steel)
                d.rod((-2.387, 0.717, 0.476), (-2.387, 0.847, 0.476), 0.028, alloy, 7)
                for y in (0.398, 0.719):
                    d.buckle((-2.336, y, 0.672), NX, 0.017, steel)
                d.rod((-2.121, 0.938, 0.711), (-2.311, 0.948, 0.851), 0.043, iron, 8, 0.005, alloy)
                d.rod((-2.311, 0.948, 0.851), (-2.321, 0.948, 1.123), 0.043, iron, 8, 0.005, alloy)
                d.rod((-2.321, 0.948, 1.123), (-1.879, 0.926, 1.288), 0.04, iron, 8, 0.005, alloy)
                d.box((-1.902, 0.828, 1.221), (0.135, 0.332, 0.113), alloy, 0.016, steel)
                d.mark((-1.891, 0.825, 1.283), X, NY, 0.061, 0.233, graph)
                for j in range(3):
                    d.mark((-2.342, 0.631 + j * 0.119, 1.027), Y, Z, 0.018, 0.123, graph)
    if level == 2:
        d.box((-2.213, 0, 0.341), (0.214, 1.253, 0.167), iron)
        d.box((-2.031, 0, 1.325), (0.272, 1.975, 0.09), matte)
        d.mark((-2.171, 0, 1.325), Y, Z, 1.493, 0.03, tail)
        d.box((-1.641, 0, 1.238), (0.858, 1.291, 0.145), graph)
        return
    # Low spoiler frames the race number, cooling stack and utility cassette.
    d.prism((-2.031, 0, 1.325), X, Y, corner_rect(0.136, 0.988, 0.059), 0.09, matte, k, aluminum)
    d.mark((-2.048, 0, 1.377), NY, NX, 1.832, 0.139, clay, 0.019)
    d.mark((-2.171, 0, 1.325), Y, Z, 1.493, 0.03, tail, 0.008)
    d.box((-1.61, 0, 1.238), (0.839, 0.881, 0.128), graph, k, iron)
    for j in range(7):
        d.box((-1.914 + j * 0.092, 0, 1.305), (0.041, 0.727, 0.047), burnished, 0.006 if level == 0 else 0, aluminum)
    d.box((-2.247, 0, 0.673), (0.167, 0.502, 0.123), steel, k * 0.5, iron)
    d.mark((-2.34, 0, 0.676), Y, Z, 0.438, 0.092, black, 0.012)
    d.label((-2.349, 0, 0.679), Y, Z, "JK-47", 0.063, plate, width=0.571)
    for j in (-1, 1):
        d.box((-2.061, 0.609 * j, 1.273), (0.131, 0.081, 0.178), iron, k * 0.6, alloy)
    d.box((-2.213, 0, 0.341), (0.214, 1.253, 0.167), iron, k, alloy)
    if level == 0:
        d.mark((-2.326, 0, 0.341), Y, Z, 0.996, 0.092, graph, 0.013)
        for j in range(6):
            d.mark((-2.335, (j - 2.5) * 0.155, 0.338), Y, Z, 0.034, 0.072, aluminum, 0.005)
        # Four-way LED charge indicator on the rear deck panel.
        d.box((-1.516, 0, 1.342), (0.262, 0.582, 0.058), iron, 0.012, steel)
        d.mark((-1.511, 0, 1.374), NY, NX, 0.497, 0.176, shadow, 0.027)
        d.label((-1.511, 0, 1.381), Y, X, "JACKAL", 0.073, bone, width=0.632, slant=0.063)
        for j in range(18):
            y = d.rng.uniform(-0.643, 0.643)
            d.mark((-2.053, y, 1.382), NY, NX, d.rng.uniform(0.018, 0.056), d.rng.uniform(0.004, 0.012), burnished)
        d.rod((-1.443, -0.828, 1.258), (-1.448, -0.83, 1.581), 0.025, graph, 8, 0.006, steel)
        d.rod((-1.448, -0.83, 1.571), (-1.492, -0.832, 2.088), 0.009, iron, 6)
        d.rod((-1.488, -0.831, 2.018), (-1.493, -0.832, 2.112), 0.012, orange, 6)


def laminated(d, a, b, c, e):
    # Slight bow, darker peripheral gasket and a cool polarized tint toward the top.
    normal = unit(cross(sub(b, a), sub(e, a)))
    center = centroid([a, b, c, e])
    if dot(normal, sub(center, (-0.2, 0, 1.46))) < 0:
        normal = scale(normal, -1)
    nx, ny = (7, 5) if d.lod == 0 else (3, 3)

    def pt(i, j):
        u = i / nx
        v = j / ny
        s = sin(pi * u) * sin(pi * v)
        p = move(mix(mix(a, b, u), mix(e, c, u), v), normal, 0.035 * s)
        slope_u = scale(unit(sub(b, a)), 0.098 * (u - 0.5))
        slope_v = scale(unit(sub(e, a)), 0.158 * (v - 0.5))
        n = unit(add(normal, add(slope_u, slope_v)))
        mat = meniscus.tint("507584", 0.32 * s + 0.13 * v).shade(0.59 + 0.36 * v + 0.26 * s)
        return p, n, mat

    for i in range(nx):
        for j in range(ny):
            ps, ns, ms = zip(*(pt(u, v) for u, v in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))))
            start = len(d.v)
            d.face(ps, smoke, normal, normals=ns)
            for k, mat in enumerate(ms):
                d.v[start + k] = d.v[start + k][:-3] + mat.c


def wheel_text(d):
    # Embossed type rotates with the sidewall.
    for sign, word in ((1, "VOLCANO"), (-1, "R47")):
        for i, ch in enumerate(word):
            with d.at(ORIGIN, rot_y((i - (len(word) - 1) * 0.5) * 7.4 + (0 if sign == 1 else 180))):
                d.label((0, 0.177, 0.333), X, Z, ch, 0.032, bead, width=0.61)
    for i in range(14):
        with d.at(ORIGIN, rot_y(i * 360 / 14 + 5)):
            d.mark((0, 0.175, 0.427), X, Z, 0.041, 0.018, bead, 0.004)


def patrol_trim(d):
    # Raised corner armor and perforated heat-shield inserts. Hard points in X.
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            # Bent tubular brush guards continue around the lamps to the utility deck.
            d.hose(
                [
                    (2.26, 0.998, 1.045),
                    (2.245, 0.998, 1.093),
                    (2.19, 0.998, 1.138),
                    (2.093, 0.998, 1.15),
                    (1.975, 0.998, 1.149),
                ],
                0.043,
                iron,
                9,
            )
            d.box((2.037, 0.992, 1.154), (0.147, 0.106, 0.106), graph, 0.018, alloy)
            d.buckle((2.041, 1.046, 1.157), Y, 0.02, steel)
            d.hose(
                [(2.143, 0.99, 0.555), (2.12, 0.976, 0.531), (2.107, 0.921, 0.526), (2.093, 0.821, 0.595)],
                0.046,
                iron,
                8,
            )
            # Corner alignment pins. Each surface is reachable and double-backed.
            d.box((2.131, 0.739, 1.078), (0.18, 0.22, 0.11), saffron, 0.017, sparks)
            d.mark((2.233, 0.73, 1.078), NY, Z, 0.129, 0.054, graph, 0.013)
            d.buckle((2.246, 0.733, 1.078), X, 0.027, steel)
            for x in (-1.52, 1.52):
                for i in range(6):
                    d.buckle((x - 0.394 + i * 0.158, 1.045, 1.135), Y, 0.014, burnished)
                d.mark((x, 1.047, 1.139), X, Z, 0.711, 0.024, clay)
            # Two-fastener front and rear crash beam plates
            for y in (0.212, 0.608):
                d.box((-2.359, y, 0.518), (0.034, 0.151, 0.137), graph, 0.006, strut1)
                d.buckle((-2.379, y, 0.522), NX, 0.03, steel)
                d.box((2.385, y, 0.551), (0.031, 0.158, 0.113), iron, 0.009, steel)
                d.buckle((2.405, y, 0.548), X, 0.029, steel)
            # Hood cutouts with asymmetric stamped ribs
            for x in (1.176, 1.827):
                d.box((x, 0.477, 1.22), (0.157, 0.088, 0.064), iron, 0.009, alloy)
                d.buckle((x, 0.477, 1.256), Z, 0.021, steel)
            # Clamshell latches above the rear light bar
            d.box((-1.982, 0.804, 1.233), (0.193, 0.177, 0.17), iron, 0.017, alloy)
            d.mark((-1.978, 0.801, 1.323), X, NY, 0.119, 0.122, graph, 0.015)
            d.buckle((-1.97, 0.802, 1.327), Z, 0.03, steel)
            # Visible rear cooling mesh and impact marks
            d.mark((-2.269, 0.429, 1.154), Y, Z, 0.647, 0.055, shadow, 0.009)
            for i in range(8):
                y = 0.183 + i * 0.066
                d.mark((-2.274, y, 1.151), Y, Z, 0.037, 0.036, burnished)
            # Small seam wear deposits against the plate
            for j in range(28):
                y = d.rng.uniform(0.016, 0.86)
                z = d.rng.uniform(0.45, 0.568)
                w = d.rng.uniform(0.007, 0.03)
                d.plate(
                    (-2.347, y, z),
                    Y,
                    Z,
                    [(-w, 0.001), (w, -0.003), (w * 0.3, 0.003), (-w * 0.8, 0.005)],
                    (iron if j % 3 else alloy).shade(d.rng.uniform(0.61, 0.96)),
                )
            # The rear window is segmented and dark, like slatted polycarbonate.
            d.rod((-0.776, 0.484, 1.805), (-1.296, 0.508, 1.312), 0.022, graph, 7)
            d.box((-1.274, 0.503, 1.307), (0.097, 0.066, 0.094), aluminum, 0.01, graph)
    for j in range(3):
        h = 0.331 + 0.154 * j
        x = -1.333 + 0.55 * h - 0.036
        z = 1.204 + 0.566 * h + 0.016
        d.bar((x, -0.621, z), (x, 0.621, z), 0.098, 0.023, matte, 0.004, up=Z, edge=alloy)
    d.mark((-2.353, 0, 0.52), Y, Z, 0.24, 0.051, rust, 0.008)
    d.label((-2.358, 0, 0.519), Y, Z, "TOW", 0.042, ink, width=0.56)
    d.rod((-2.361, -0.803, 0.594), (-2.361, 0.803, 0.594), 0.025, graph, 8)
    d.mark((-0.513, 0, 1.894), Y, X, 0.777, 0.07, saffron, 0.016)
    d.label((-0.513, 0, 1.899), Y, X, "RIPTIDE", 0.051, ink, width=0.593)


strut1 = P("747979", 0.41, 0.7)


def patina(a):
    # Salt and dust settle on undersides and the bottom half of the rocker panel.
    p = a[:, :3]
    shade = np.cos(7.5 * p[:, 0] + 4 * p[:, 1] + 14 * p[:, 2]) * 0.067 + np.sin(38 * p[:, 0] + 32 * p[:, 1]) * 0.034
    low = np.clip((0.831 - p[:, 2] + shade) * 1.6, 0, 1)
    low = low**1.3 * (a[:, 10] < 0.2) * (a[:, 11] != 5)
    tint = np.array([86, 76, 61])
    a[:, 12:] += (tint - a[:, 12:]) * (low * 0.25)[:, None]
    a[:, 8] = np.minimum(0.92, a[:, 8] + low * 0.157)


def yoke():
    d = Dock()
    # Center boss, stitched steering frame, shortcuts and jacketed grips.
    d.rod((0.025, 0, 0), (0.126, 0, 0), 0.054, iron, 16, 0.009, steel)
    d.prism((0.013, 0, 0), Y, Z, corner_rect(0.095, 0.062, 0.025), 0.067, graph, 0.01, alloy)
    d.mark((-0.022, 0, 0), Y, Z, 0.148, 0.083, seal, 0.024)
    d.logo((-0.025, 0, 0), Y, Z, 0.049, saffron)
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            d.prism(
                (0, 0, 0),
                Y,
                Z,
                [(0.063, -0.046), (0.151, -0.053), (0.178, -0.014), (0.159, 0.033), (0.061, 0.039)],
                0.031,
                aluminum,
                0.005,
                steel,
            )
            d.mark((-0.019, 0.125, -0.006), Y, Z, 0.057, 0.058, seal, 0.012)
            for j in range(2):
                avionics.beacon(d, (-0.017, 0.124, 0.006 - 0.024 * j), 0.008, phosphor if j == 0 else warn)
            pts = [
                (0.003, 0.166, -0.089),
                (0.001, 0.183, -0.052),
                (-0.006, 0.189, 0.003),
                (-0.011, 0.185, 0.054),
                (-0.013, 0.169, 0.094),
                (-0.012, 0.156, 0.095),
            ]
            d.hose(pts, [0.018, 0.024, 0.021, 0.022, 0.023, 0.019], avionics.vinyl, 12)
            d.rod((-0.013, 0.169, 0.096), (-0.013, 0.152, 0.099), 0.02, saffron, 12, 0.003, clay)
            d.hose(
                [(0.026, 0, -0.127), (0.024, 0.117, -0.129), (0.015, 0.149, -0.111), (0.002, 0.171, -0.08)],
                0.017,
                graph,
                10,
            )
            d.box((0.011, 0.146, 0.039), (0.016, 0.045, 0.11), iron, 0.007, alloy)
            d.mark((0.002, 0.148, 0.082), Y, Z, 0.025, 0.006, ink)
            for j in range(5):
                d.mark((-0.031, 0.18, 0.027 + j * 0.007), Y, Z, 0.014, 0.002, iron)
    from instrument_art import yoke_trim
    yoke_trim(d)
    return d


def interior(d):
    # Crown and lower sill, dashboard tub, outboard air returns and service console.
    d.box((-0.836, 0, 0.983), (0.661, 1.451, 0.431), matte, 0.022, iron)
    d.box((0.762, 0, 1.022), (0.478, 1.562, 0.376), avionics.vinyl, 0.033, graph)
    d.box((0.74, 0, 1.194), (0.473, 1.489, 0.117), graph, 0.02, iron)
    d.box((0.579, 0, 1.201), (0.157, 1.365, 0.143), avionics.vinyl, 0.021, iron)
    d.rod((0.43, 0, 1.187), (0.679, 0, 1.159), 0.067, rubber, 16, 0.008, iron)
    d.rod((0.4, 0, 1.171), (0.482, 0, 1.177), 0.057, graph, 16, 0.007, alloy)
    d.box((0.553, 0, 1.236), (0.181, 0.81, 0.211), graph, 0.023, alloy)
    d.prism((0.464, 0, 1.227), Y, Z, corner_rect(0.383, 0.093, 0.027), 0.052, matte, 0.008, iron)
    d.mark((0.436, 0, 1.228), Y, Z, 0.721, 0.161, black, 0.011)
    d.mark((0.601, 0, 1.37), Y, X, 0.533, 0.061, iron, 0.008)
    d.label((0.601, 0, 1.374), Y, X, "JACKAL 47", 0.042, ink, width=0.682, slant=0.111)
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            d.box((0.572, 0.508, 1.19), (0.17, 0.204, 0.137), graph, 0.012, iron)
            avionics.vents(d, (0.473, 0.523, 1.193), 0.183, 6)
            avionics.beacon(d, (0.473, 0.648, 1.221), 0.021, warn)
            avionics.beacon(d, (0.473, 0.648, 1.164), 0.021, avionics.digits)
            d.box((0.713, 0.669, 1.271), (0.362, 0.13, 0.058), avionics.vinyl, 0.009, graph)
            for j in range(5):
                d.mark((0.599 + j * 0.054, 0.67, 1.304), X, NY, 0.021, 0.079, shadow)
            # Padded A-pillars clamp a yellow emergency grip.
            d.bar((1.037, 0.769, 1.173), (0.448, 0.616, 1.717), 0.087, 0.074, avionics.vinyl, 0.011, edge=graph)
            d.rod((1.028, 0.721, 1.259), (0.512, 0.605, 1.713), 0.018, iron, 8)
            d.hose(
                [
                    (0.938, 0.72, 1.276),
                    (0.849, 0.642, 1.284),
                    (0.738, 0.605, 1.394),
                    (0.598, 0.565, 1.535),
                    (0.552, 0.542, 1.608),
                    (0.583, 0.627, 1.637),
                ],
                0.015,
                ochre,
                9,
            )
            for k in (0.097, 0.845):
                p = mix((0.842, 0.638, 1.291), (0.589, 0.561, 1.548), k)
                d.rod(
                    move(p, unit((-0.783, -0.256, 0.786)), -0.021),
                    move(p, unit((-0.783, -0.256, 0.786)), 0.022),
                    0.023,
                    seal,
                    8,
                )
            # Door panel, armrest and belt reel
            d.box((-0.025, 0.801, 0.998), (1.878, 0.116, 0.371), matte, 0.023, iron)
            d.box((-0.015, 0.744, 1.139), (1.727, 0.101, 0.148), avionics.vinyl, 0.018, graph)
            d.mark((-0.047, 0.691, 1.16), NX, Z, 1.457, 0.028, rust)
            d.box((0.221, 0.699, 1.062), (0.314, 0.146, 0.078), iron, 0.011, alloy)
            d.rod((0.109, 0.623, 1.053), (0.321, 0.623, 1.053), 0.031, saffron, 10, 0.004, graph)
            d.box((-0.311, 0.693, 1.023), (0.359, 0.141, 0.184), graph, 0.027, iron)
            for i in range(5):
                d.mark((-0.423 + 0.059 * i, 0.617, 1.052), NX, Z, 0.029, 0.067, black, 0.007)
            d.rod((-0.752, 0.594, 1.155), (-0.443, 0.578, 1.682), 0.038, iron, 10)
            d.bar((-0.786, 0.65, 1.376), (-0.244, 0.319, 1.263), 0.069, 0.023, rust, 0.004, edge=orange)
            d.box((-0.113, 0.549, 1.747), (0.973, 0.109, 0.067), graph, 0.012, iron)
            d.box((0.094, 0.499, 1.741), (0.239, 0.047, 0.049), iron, 0.006, alloy)
            d.mark((0.101, 0.502, 1.712), X, Y, 0.176, 0.027, phosphor)
            d.box((-0.388, 0.267, 1.012), (0.654, 0.104, 0.213), avionics.vinyl, 0.028, graph)
    # Headliner outlines the playable field, tint-breaking practical marks at top.
    d.box((0.386, 0, 1.742), (0.207, 1.156, 0.098), avionics.vinyl, 0.018, graph)
    d.box((0.355, 0, 1.706), (0.167, 0.343, 0.066), graph, 0.009, alloy)
    d.mark((0.268, 0, 1.708), Y, Z, 0.267, 0.037, black, 0.007)
    d.label((0.265, 0, 1.706), Y, Z, "JACKAL 47", 0.021, phosphor, width=0.561)
    for s in (-1, 1):
        d.box((0.317, s * 0.356, 1.708), (0.108, 0.264, 0.05), iron, 0.009, alloy)
        d.mark((0.26, s * 0.356, 1.707), Y, Z, 0.183, 0.023, graph)
        d.mark((0.256, s * 0.356, 1.708), Y, Z, 0.146, 0.008, avionics.orangeled if s == -1 else phosphor)
    # Rear cabin divider and spare tool drawer
    d.box((-0.821, 0, 1.081), (0.19, 1.531, 0.224), iron, 0.025, alloy)
    d.box((-0.786, 0, 1.151), (0.204, 0.963, 0.159), avionics.vinyl, 0.021, graph)
    d.mark((-0.679, 0, 1.148), NY, Z, 0.781, 0.095, black, 0.011)
    d.label((-0.675, 0, 1.146), NY, Z, "JK47 / TERRA", 0.046, ink, width=0.56)
    d.rod((-0.782, -0.597, 1.652), (-0.782, 0.597, 1.652), 0.037, graph, 10)
    d.box((-0.781, 0, 1.688), (0.119, 0.428, 0.121), graph, 0.018, alloy)
    d.mark((-0.719, 0, 1.681), NY, Z, 0.334, 0.054, shadow, 0.008)
    for j in range(5):
        d.mark((-0.713, 0.052 * (j - 2), 1.68), NY, Z, 0.037, 0.026, warn if j == 2 else phosphor)


def distant_rover():
    """Keep tall shoulders and high roof legible from a distant hillside."""
    d = Dock(3)
    stations = [
        (-2.335, 0.922, 0.37, 1.127),
        (-2.063, 0.712, 0.288, 1.212),
        (-1.037, 0.703, 0.284, 1.211),
        (-0.921, 1.025, 0.271, 1.237),
        (0.914, 1.025, 0.278, 1.231),
        (1.095, 0.523, 0.296, 1.221),
        (1.963, 0.527, 0.338, 1.15),
        (2.085, 0.836, 0.356, 1.093),
        (2.38, 0.896, 0.418, 0.997),
    ]
    d.loft(
        [[(x, -w, a), (x, w, a), (x, w, b), (x, -w, b)] for x, w, a, b in stations],
        graph,
        lambda i, j: clay if j == 2 or i == 3 and j != 0 else matte,
        caps=(matte, graph),
    )
    # Each raised fender has an open inner face over the tire and retains
    # the steering clearance of the short-range model.
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            for x in (-1.52, 1.52):
                arch = []
                for deg in (13, 56, 90, 124, 167):
                    a = radians(deg)
                    arch.append(
                        [
                            (x + r * cos(a), y, 0.49 + r * sin(a))
                            for r, y in ((0.568, 1.108), (0.685, 1.108), (0.682, 0.489))
                        ]
                    )
                d.loft(arch, clay, lambda i, j: graph if j == 0 else saffron if j == 1 else None, closed=False)
            d.mark((2.389, 0.691, 0.913), NY, Z, 0.334, 0.106, lens)
            d.mark((-2.347, 0.722, 1.034), Y, Z, 0.352, 0.091, tail)
            d.bar((-0.788, 0.705, 1.764), (-1.621, 0.868, 1.192), 0.136, 0.141, saffron)
            d.bar((0.637, 0.789, 1.229), (0.637, 1.141, 1.389), 0.087, 0.09, graph)
            d.box((1.646, 0.682, 1.195), (0.838, 0.294, 0.209), matte)
            d.plate((0, 1.041, 0), X, Z, [(-0.769, 0.623), (-0.774, 1.206), (-0.11, 1.192), (-0.346, 0.623)], graph)
            d.box((0, 1.027, 0.417), (1.864, 0.123, 0.139), graph)
    lower = [(-1.322, -0.808, 1.177), (1.089, -0.808, 1.177), (1.089, 0.808, 1.177), (-1.322, 0.808, 1.177)]
    upper = [(-0.776, -0.666, 1.807), (0.478, -0.666, 1.807), (0.478, 0.666, 1.807), (-0.776, 0.666, 1.807)]
    d.loft([lower, upper], smoke, caps=(None, iron))
    d.box((-0.162, 0, 1.84), (1.353, 1.396, 0.137), iron)
    d.mark((0.519, 0, 1.864), NY, Z, 1.128, 0.074, lens)
    d.mark((-0.158, 0, 1.914), Y, X, 1.061, 0.922, graph)
    d.box((2.266, 0, 0.353), (0.226, 1.129, 0.176), iron)
    d.box((-2.194, 0, 0.347), (0.203, 1.253, 0.183), iron)
    d.box((-1.898, 0, 1.245), (0.627, 1.929, 0.185), graph)
    for x in (-1.52, 1.52):
        d.box((x, 0, 0.49), (0.181, 1.83, 0.209), matte)
    return d


def rover(lod=0, cockpit=False):
    if lod == 3:
        return distant_rover()
    d = Dock(lod)
    if not cockpit:
        lower(d)
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            for x in (-1.52, 1.52):
                fender(d, x, s)
            side_shell(d, s)
    canopy(d, cockpit)
    hood(d)
    stern(d)
    if lod == 0:
        patrol_trim(d)
    if cockpit:
        interior(d)
        # Extra clearance for head tracking. Apertures remain open at yoke limits.
        d.v = [(x, y, z + 0.144 * max(0.0, min(1.0, (z - 1.387) / 0.322)), *tail) for x, y, z, *tail in d.v]
        from instrument_art import cabin_finish, cockpit_profile, jackal_dash
        cockpit_profile(d, False)
        jackal_dash(d)
        cabin_finish(d, 0)


    return d


if __name__ == "__main__":
    ao = int(sys.argv[1]) if len(sys.argv) > 1 else 56
    # instruments.sh builds the pilot view and yoke with the other cabins.
    for lod in (0, 1, 2, 3):
        for kind, builder in (("rover", rover), ("wheel", wheel)):
            m = builder(lod)
            m.save(
                "fleet_" + kind + (f"_lod{lod}" if lod else ""),
                ao,
                ao_strength=0.692,
                grade=patina if kind == "rover" else None,
                preview="preview" in sys.argv,
            )
