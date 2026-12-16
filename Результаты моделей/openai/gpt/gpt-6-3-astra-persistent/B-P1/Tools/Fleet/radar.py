"""Rotating C-band storm-detection antenna, with a parabolic segmented shell."""

import itertools
from math import cos, sin, tau

from drydock import (
    NX,
    NY,
    ORIGIN,
    P,
    X,
    Y,
    Z,
    alloy,
    graph,
    iron,
    mix,
    move,
    rot_x,
    rot_y,
    rot_z,
    scale,
    steel,
    unit,
)
from wreck import Offshore, deep, ivory, lamps, nav, oxide, wire

panel = P("ebe7d7", 0.61, 0.183, tex=4, freq=0.781)
panel2 = P("c2c5bd", 0.63, 0.163, tex=4, freq=0.873)
orange = P("e3581e", 0.55, 0.137, tex=4, freq=0.938)
orange2 = P("f78831", 0.57, 0.111, tex=4, freq=0.613)
clay = P("993314", 0.63, 0.237, tex=4, freq=0.681)
rear = P("738083", 0.59, 0.383, tex=4, freq=0.853)
copper = P("ad6c3e", 0.42, 0.51, tex=4)

RADIUS = 8.83
FOCUS = 6.362
CENTER = (-0.878, 0, 7.44)
ELEVATION = 37.0


def point(r, t, offset=0.0):
    return (offset + r * r / (4 * FOCUS), r * cos(t), r * sin(t))


def surface(d):
    # Both sides of the radio reflector are visible around the island.
    n = (48, 28, 16, 10)[d.lod]
    rings = (
        (0.62, 1.581, 2.714, 3.911, 5.183, 6.461, 7.581, 8.527, RADIUS),
        (0.61, 2.791, 5.143, 8.261, RADIUS),
        (0.59, 3.712, 8.092, RADIUS),
        (0.46, 5.391, 8.08, RADIUS),
    )[d.lod]
    for j in range(n):
        t = tau * j / n
        u = tau * (j + 1) / n
        band = (j / n + 0.019) % 0.5
        for k, r in enumerate(rings[:-1]):
            h = rings[k + 1]
            face = panel if j % 5 != 1 else panel2
            color = face.shade(0.932 + 0.071 * sin(t * 7.172 + k * 2.7))
            if 0.011 < band < 0.054 and k > len(rings) * 0.34:
                color = orange
            if h == RADIUS:
                color = orange2 if j % 5 == 1 else clay if j % 7 == 3 else orange
            p = [point(r, t), point(r, u), point(h, u), point(h, t)]
            q = [move(a, NX, 0.138) for a in p]
            radial = unit((1.0, -r * cos(t) / (2 * FOCUS), -r * sin(t) / (2 * FOCUS)))
            d.face(p, color, radial)
            d.face(q, rear if j % 3 or k % 2 else panel2, scale(radial, -1.0))
            if h == RADIUS:
                d.face([p[2], p[3], q[3], q[2]], orange, (0, cos(t), sin(t)))
            if d.lod:
                continue
            # Thin panel breaks, salt-stained fasteners and dark expansion joints.
            mat = oxide if j % 12 == 2 else rear
            d.face(
                [point(r, t, 0.009), point(r, t + 0.0041, 0.009), point(h, t + 0.0041, 0.009), point(h, t, 0.009)],
                mat,
                radial,
            )
            if r > 2.171:
                d.face(
                    [point(r, t, 0.014), point(r, u, 0.014), point(r + 0.0197, u, 0.014), point(r + 0.0197, t, 0.014)],
                    panel2.shade(0.72),
                    radial,
                )
            if k in (3, 6):
                a = point(r + 0.091, t + 0.0099, 0.016)
                d.rod(a, move(a, radial, 0.017), 0.051, steel, 5, caps=(None, alloy))
        if d.lod < 2:
            d.bar(
                point(RADIUS, t, -0.169), point(RADIUS, u, -0.169), 0.159 + d.lod * 0.083, 0.151 + d.lod * 0.087, orange
            )
        if d.lod in (1, 2) and j in (0, n // 6, n // 3, n // 2, n * 2 // 3, n * 5 // 6):
            d.rod(point(RADIUS, t, -0.094), point(RADIUS + 0.455, t, -0.094), 0.163, nav, 5)
        if not d.lod:
            d.conn(point(RADIUS - 0.052, t, 0.016), point(RADIUS - 0.052, u, 0.016), 0.046, orange2)
            if j % 8 == 0:
                a = point(RADIUS, t, -0.119)
                b = point(RADIUS + 0.239, t, -0.124)
                d.rod(a, b, 0.111, graph, 7)
                d.rod(b, point(RADIUS + 0.431, t, -0.122), 0.128, nav, 7)
    d.rod((-0.878, 0, 0), (0.173, 0, 0), 0.91, deep, 14 if d.lod == 0 else 8)
    d.rod((0.174, 0, 0), (0.213, 0, 0), 0.538, iron, 14 if not d.lod else 6)


def cage(d):
    if d.lod >= 3:
        for i in range(6):
            t = tau * i / 6
            d.bar(point(0.681, t, -2.323), point(5.234, t, -1.647), 0.489, 0.514, orange)
            d.bar(point(5.234, t, -1.647), point(8.67, t, -0.287), 0.454, 0.51, orange)
        return
    # Structural spokes transfer the load to the gimbal. Orange rings
    # emphasize rotation of the dish from a distant hillside.
    n = (16, 12, 8)[d.lod]
    m = (32, 16, 8)[d.lod]
    for j in range(m):
        t = tau * j / m
        u = tau * (j + 1) / m
        for r, q in ((2.67, -1.62), (6.37, -1.04)):
            if d.lod == 2 and r < 4:
                continue
            d.bar(point(r, t, q), point(r, u, q), 0.234, 0.163, orange if r > 4 else clay)
            if not d.lod:
                d.conn(point(r, t, -0.236), point(r, u, -0.236), 0.079, iron)
                d.conn(point(r, t, q), point(r, t, -0.141), 0.069, alloy)
    for j in range(n):
        t = tau * j / n
        r = [(0.514, -2.322), (2.67, -1.62), (6.37, -1.04), (8.793, -0.204)]
        for idx, (a, b) in enumerate(itertools.pairwise(r)):
            p, q = point(a[0], t, a[1]), point(b[0], t, b[1])
            d.bar(p, q, 0.203 + d.lod * 0.082, 0.171 + d.lod * 0.089, orange)
            if d.lod:
                continue
            d.bar(point(a[0], t, -0.181), point(b[0], t, -0.181), 0.121, 0.124, clay)
            d.conn(point(a[0], t, -0.163), q, 0.068, ivory)
            d.conn(point(a[0], t, a[1]), point(b[0], t, -0.163), 0.057, oxide)
            if idx < 2:
                d.conn(p, point(b[0], t + tau / n, b[1]), 0.033, iron)
        if not d.lod:
            d.rod(point(6.371, t, -1.12), point(6.371, t, -0.841), 0.238, clay, 6)
            d.rod(point(6.371, t, -1.174), point(6.371, t, -1.113), 0.144, steel, 6)


def receiver(d):
    # The receiver sits at the parabola's geometric focus.
    for j in range(4):
        with d.at(ORIGIN, rot_x(j * 90.0 + 45.0)):
            u = point(8.244, 0.0, 0.012)
            v = (FOCUS + 0.283, 0.44, 0)
            d.bar(u, v, 0.184 + d.lod * 0.084, 0.198 + d.lod * 0.081, panel)
            if d.lod < 2:
                d.bar(
                    point(7.641, 0, 0.001),
                    (FOCUS - 0.246, 0.372, 0),
                    0.094 + d.lod * 0.047,
                    0.139 + d.lod * 0.058,
                    orange,
                )
                d.rod(point(8.002, 0, 0.063), point(8.002, 0, 0.274 + d.lod * 0.131), 0.297 + d.lod * 0.112, panel2, 8)
                if not d.lod:
                    d.bar(point(8.173, 0, 0.116), (FOCUS + 0.31, 0.414, 0.279), 0.052, 0.061, iron)
                    d.conn(mix(u, v, 0.341), point(5.074, 0.133), 0.034, steel)
    if d.lod >= 2:
        d.rod((FOCUS - 0.491, 0, 0), (FOCUS + 0.84, 0, 0), 0.589, orange, 6)
        return
    n = 16 if not d.lod else 9
    d.lathe(
        (FOCUS, 0, 0),
        X,
        [
            (-0.621, 0.382),
            (-0.579, 0.611),
            (-0.321, 0.64),
            (-0.176, 0.478),
            (0.171, 0.469),
            (0.267, 0.654),
            (0.833, 0.651),
            (0.913, 0.526),
        ],
        orange,
        n,
        [panel, orange, oxide, alloy, panel2, orange, panel],
        (iron, panel),
    )
    d.rod((FOCUS + 0.889, 0, 0), (FOCUS + 0.966, 0, 0), 0.327, graph, n)
    d.rod((FOCUS + 0.967, 0, 0), (FOCUS + 1.013, 0, 0), 0.154, lamps, n)
    if not d.lod:
        for i in range(9):
            x = FOCUS - 0.143 + i * 0.033
            d.rod((x, 0, 0), (x + 0.017, 0, 0), 0.512, copper, n, caps=False)
        for j in range(8):
            with d.at(ORIGIN, rot_x(j * 45)):
                d.bar((FOCUS - 0.486, 0.626, 0), (FOCUS + 0.919, 0.653, 0), 0.073, 0.108, panel)


def base(d):
    n = (24, 12, 7, 5)[d.lod]
    d.rod(ORIGIN, (0, 0, 1.209), 2.016, orange, n)
    if d.lod < 2:
        d.rod((0, 0, 0.117), (0, 0, 0.194), 2.122, iron, n, caps=False)
        d.rod((0, 0, 0.758), (0, 0, 0.971), 2.105, panel, n, caps=False)
        d.rod((0, 0, 1.173), (0, 0, 1.428), 2.153, graph, n)
    for q in (-1, 1):
        with d.at(ORIGIN, (X, scale(Y, q), Z)):
            d.bar((-0.098, 1.391, 0.967), (-2.328, 2.46, 6.711), 0.758, 0.891, orange)
            d.bar((-0.522, 0.96, 1.239), (-3.044, 2.398, 5.61), 0.476, 0.63, clay)
            if d.lod >= 2:
                d.bar((1.059, 1.39, 1.027), (-1.831, 2.613, 6.177), 0.477, 0.47, panel)
                d.rod((-2.277, 0.044, 6.266), (-2.277, 3.051, 6.266), 0.783, orange, 6)
            if d.lod < 2:
                d.bar((0.859, 1.39, 1.027), (-1.831, 2.613, 6.177), 0.322, 0.332, panel)
                d.rod((-2.277, 0.044, 6.266), (-2.277, 2.864, 6.266), 0.526, iron, n)
                d.rod((-2.277, 2.302, 6.266), (-2.277, 2.922, 6.266), 0.948, orange, n)
                d.rod((-2.277, 2.918, 6.266), (-2.277, 3.041, 6.266), 0.683, panel, n)
                d.inscription((-2.277, 3.047, 6.266), Y, "07", 0.709, deep, width=0.643)
                d.box((-2.742, 1.54, 4.263), (1.463, 0.943, 1.207), clay, 0.041 if not d.lod else 0.0, oxide)
                if not d.lod:
                    for j in range(8):
                        d.mark((-3.483, 1.53, 3.819 + j * 0.119), Y, Z, 0.831, 0.061, graph)
                    d.conn((-1.711, 0.994, 1.412), (-2.392, 2.673, 5.969), 0.107, steel)
                    d.rod((-2.277, 3.032, 6.266), (-2.277, 3.133, 6.266), 0.124, nav, 8)
                    d.line((-2.853, 2.71, 6.317), (-2.989, 1.591, 4.217), 1.324, 0.092, wire, 0.238, 10)
    if not d.lod:
        for j in range(16):
            with d.at(ORIGIN, rot_z(j * 22.5)):
                d.mark((2.028, 0, 0.497), NY, Z, 0.227, 0.221, graph)


def build(lod):
    d = Offshore(lod, 7137)
    base(d)
    with d.at(CENTER, rot_y(-ELEVATION)):
        surface(d)
        cage(d)
        receiver(d)
    return d
