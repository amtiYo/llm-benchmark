"""MANTA 09. Beached with a crushed keel, ripped port chine and flooded afterdeck."""

import itertools
from math import sin

import manta as live
import numpy as np
from drydock import (
    NX,
    NY,
    ORIGIN,
    X,
    Y,
    Z,
    corner_rect,
    cross,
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
    cast,
    ceramic,
    copper,
    crazed,
    exposed,
    fiber,
    flame,
    forge,
    frost,
    galv,
    husk,
    jackal,
    leather,
    lightgray,
    manta,
    metal,
    mirrored,
    paper,
    pitch,
    rubber,
    shade,
    soot,
    steelblue,
    sun,
    teal,
    titanium,
)

BOTTOM = 0.191
TOP = 0.591
FLOOR = 1.189
LIP = 1.274
RISE = (LIP - FLOOR) / (TOP - BOTTOM)
TANGENT = unit((0.0, RISE, 1.0))
WALL_NORMAL = unit((0.0, 1.0, -RISE))


def list_port(x, y, z):
    twist = np.clip((-1.716 - x) / 1.86, 0.0, 1.0)
    bow = np.clip((x - 0.816) / 3.12, 0.0, 1.0)
    return (
        x * 0.977 + 0.143 * twist * y - 0.023 * bow * z,
        y * 0.989 - 0.108 * (z - 0.377) + 0.097 * twist + 0.091 * bow**2,
        0.411 + 0.791 * z + 0.157 * y + 0.061 * x - twist * (0.113 + 0.113 * z) + 0.039 * bow,
    )


def skin(w, h, k):
    lo = max(k + 0.178, 0.0)
    hi = max(lo + 0.118, h)
    dz = hi - lo
    return [
        (0.0, k),
        (0.528 * w, 0.5 * (lo + k)),
        (0.791 * w, lo - 0.038),
        (0.842 * w, lo + 0.073 * dz),
        (w * FLOOR / 1.31 - 0.011, lo + dz * (BOTTOM - 0.057) / 0.815),
        (w * FLOOR / 1.31, lo + dz * BOTTOM / 0.815),
        (w * LIP / 1.31, lo + dz * TOP / 0.815),
        (0.985 * w, lo + 0.791 * dz),
        (1.01 * w, lo + 0.863 * dz),
        (0.991 * w, lo + 0.961 * dz),
        (0.925 * w, h),
        (0.712 * w, h + 0.026),
        (0.0, h + 0.053),
    ]


def line(x, z, distance=0.0):
    return move((x, FLOOR + (z - BOTTOM) * RISE, z), WALL_NORMAL, distance)


def nameplate(d, s):
    u = scale(X, s)
    d.label(line(-0.431, 0.403, 0.012), u, TANGENT, "MANTA", 0.234, paper, width=0.623, slant=0.017)
    if not d.near:
        return
    d.label(line(-1.307, 0.406, 0.011), u, TANGENT, "09", 0.227, paper, width=0.611)
    d.logo(line(0.356, 0.389, 0.012), u, TANGENT, 0.189, jackal)
    d.scratches(line(-0.513, 0.323, 0.016), u, TANGENT, 1.944, 0.221, 54, 0.034)
    d.scratches(line(-0.206, 0.531, 0.017), u, TANGENT, 0.917, 0.066, 15, 0.046)
    for x in (-1.008, 0.071):
        for z in (0.223, 0.571):
            d.pin(line(x, z, 0.003), WALL_NORMAL, 0.013, cast)


def hull(d):
    rows = live.hull_sections
    if not d.near:
        rows = [rows[j] for j in (0, 2, 3, 5, 7, 9, 10, 12)]
    if d.far:
        rows = [rows[j] for j in (0, 2, 3, 4, 5, 7)]
    if d.near:
        inds = list(range(13))
    elif d.far:
        inds = [0, 2, 5, 7, 10, 12]
    else:
        inds = [0, 1, 3, 5, 6, 9, 10, 12]

    def side(x, w, h, k, s):
        bow = max(0.0, x - 3.1)

        def dent(i, y, z):
            pinch = 0.0
            if s < 0 and i in (3, 4, 5, 6, 7, 8, 9) and x < -0.216:
                pinch = 0.127 * max(0.0, 1.0 - abs(x + 1.67))
            return (x + 0.037 * bow * y, y - pinch, (z - 0.36 * pinch))

        return [dent(i, y, z) for i, (y, z) in enumerate(skin(w, h, k)) if i in inds]

    for s in (-1, 1):
        with d.at(ORIGIN, mirrored(s)):
            sections = [side(*q, s) for q in rows]
            for i, (a, b) in enumerate(itertools.pairwise(sections)):
                open_skin = s < 0 and a[0][0] >= -1.67 and b[0][0] <= 0.75
                for j, k in enumerate(inds[:-1]):
                    if open_skin and 3 <= k <= 8 and not d.far:
                        continue
                    color = [
                        steelblue,
                        basalt,
                        forge,
                        pitch,
                        sun,
                        manta,
                        ceramic,
                        basalt,
                        rubber,
                        lightgray,
                        cast,
                        soot,
                    ][k]
                    if k == 5 and a[0][0] < -2.197:
                        color = teal
                    if k == 11 and -0.693 < a[0][0] < 0.769:
                        color = basalt
                    if k < 10:
                        out = (0.273 if a[0][0] > 2.0 else 0.0, 0.87, -0.812 if k <= 2 else -0.054)
                    else:
                        out = Z
                    d.face((a[j], b[j], b[j + 1], a[j + 1]), color, out)
            d.face(sections[0], teal, NX, concave=True)
            d.face(sections[-1], metal, X, concave=True)
            if d.far:
                continue
            if s > 0:
                nameplate(d, s)
            # Rubber coaming with abraded rollers. The port end is torn loose.
            path = [(x, w + 0.007, h - 0.099) for x, w, h, k in rows]
            for j, (a, b) in enumerate(itertools.pairwise(path)):
                if s < 0 and -1.674 <= a[0] and b[0] < 0.755:
                    continue
                if d.near:
                    d.tube(a, b, 0.058, rubber, n=6)
                else:
                    d.bar(a, b, 0.079, 0.094, rubber)
                if d.hero:
                    d.tube(move(a, Z, 0.061), move(b, Z, 0.061), 0.018, titanium, n=5)
                    if j % 2 == 1 and j < 10:
                        d.cut(move(a, Y, 0.018), (0.081, 0.109, 0.163), metal, 0.024, titanium)
                        d.pin(move(a, Y, 0.073), Y, 0.018, cast)
            if not d.near:
                continue
            # Slotted hull fittings use the actual rake of the side panel.
            for x1, x2 in ((-2.817, -2.224), (-2.224, -1.665), (0.747, 1.355), (1.991, 2.557)):
                a, b = (live.rails(x) for x in (x1, x2))
                w = 0.5 * (a[1] + b[1])
                h = 0.5 * (a[2] + b[2])
                theta = (b[1] - a[1]) / (x2 - x1)
                u = unit((1.0, theta * 0.91, 0.0))
                v = unit((0.0, 0.191, 0.977))
                n = scale(cross(u, v), -1.0)
                center = (0.5 * (x1 + x2), w * 0.939, h * 0.459)
                d.mark(move(center, n, 0.024), u, v, 0.214, 0.095, titanium, 0.034)
                d.mark(move(center, n, 0.028), u, v, 0.164, 0.058, soot, 0.026)
                if d.hero:
                    d.mark(move(center, n, 0.032), u, v, 0.086, 0.009, steelblue)
                    d.scratches(move(center, n, 0.041), u, v, 0.412, 0.138, 7, 0.034)
            for x in (1.416, 1.584, 1.752):
                a = live.rails(x)
                u, v = unit((1.0, -0.183, 0.0)), unit((-0.253, 0.27, 0.937))
                c = (x, 0.946 * a[1] + 0.014, 0.48 * a[2])
                d.mark(c, u, v, 0.111, 0.422, paper)
            if not d.hero:
                continue
            path = [(x, w * 0.85, h * 0.111) for x, w, h, k in rows[:-2]]
            for a, b in itertools.pairwise(path):
                if s < 0 and -1.685 < a[0] < 0.726:
                    continue
                d.tube(a, b, 0.03, cast, n=6)


def opened_chine(d):
    if d.far:
        return
    # Tucked below the deck overhang is the back sheet of a flooded service trunk.
    d.cut((-0.417, -0.722, 0.377), (2.563, 0.194, 0.798), pitch, 0.069, forge)
    d.sheet(
        [(-1.722, -0.807, 0.773), (-0.643, -0.822, 0.817), (0.844, -0.807, 0.816)],
        [(-1.668, -1.237, 0.829), (-0.529, -1.23, 0.778), (0.751, -1.204, 0.794)],
        Z,
        ceramic,
        metal,
        soot,
        0.061,
    )
    d.bar((-1.71, -1.014, 0.098), (0.87, -1.061, 0.132), 0.114, 0.131, metal)
    d.bar((-1.662, -1.161, 0.743), (-0.76, -1.323, 0.649), 0.115, 0.132, cast)
    d.bar((-0.76, -1.323, 0.649), (0.264, -1.16, 0.486), 0.149, 0.119, cast)
    d.split(
        (-1.688, -1.035, 0.119),
        (-1.619, -1.204, 0.714),
        (-1.167, -1.424, 0.093),
        (-1.351, -1.371, 0.672),
        NY,
        manta,
        0.146,
        0.069,
        8,
        0.039,
        exposed,
    )
    d.split(
        (0.756, -1.181, 0.175),
        (0.756, -1.281, 0.691),
        (0.311, -1.315, 0.331),
        (0.522, -1.389, 0.734),
        NY,
        teal,
        0.126,
        0.074,
        8,
        0.033,
        exposed,
    )
    if not d.near:
        return
    d.split(
        (-1.416, -1.108, 0.114),
        (-0.135, -1.132, 0.144),
        (-1.214, -1.249, 0.243),
        (-0.303, -1.334, 0.303),
        NY,
        teal,
        0.141,
        0.064,
        12,
        0.061,
    )
    for j in range(5):
        x = -1.333 + 0.388 * j
        a, b, c = (x, -0.953, 0.097), (x + 0.071, -1.092, 0.381), (x - 0.041, -1.093, 0.781)
        d.bar(a, b, 0.091, 0.099, cast)
        d.bar(b, c, 0.102, 0.069, metal)
        if d.hero:
            d.tube((x + 0.073, -1.106, 0.371), (x + 0.083, -1.16, 0.387), 0.039, galv, n=6)
            d.cut((x + 0.019, -0.879, 0.412), (0.261, 0.121, 0.443), forge, 0.031, metal)
            for k in range(3):
                d.mark((x + 0.031, -0.944, 0.31 + 0.102 * k), NX, Z, 0.183, 0.043, pitch)
    d.rope(
        [
            (-1.679, -1.23, 0.734),
            (-1.369, -1.364, 0.751),
            (-1.143, -1.389, 0.618),
            (-0.923, -1.307, 0.437),
            (-0.512, -1.209, 0.482),
            (-0.327, -1.164, 0.413),
            (-0.033, -1.17, 0.219),
        ],
        0.049,
        rubber,
    )
    d.rope(
        [
            (-1.454, -1.161, 0.378),
            (-1.343, -1.259, 0.469),
            (-0.881, -1.181, 0.392),
            (-0.511, -1.174, 0.338),
            (0.013, -1.219, 0.347),
            (0.349, -1.244, 0.552),
        ],
        0.031,
        copper,
    )
    d.rope(
        [
            (0.713, -1.295, 0.718),
            (0.347, -1.423, 0.673),
            (0.16, -1.526, 0.514),
            (0.087, -1.56, 0.198),
            (0.224, -1.589, 0.047),
            (0.573, -1.512, -0.097),
        ],
        0.057,
        rubber,
    )
    if not d.hero:
        return
    for i in range(3):
        d.rope(
            [
                (-1.569, -1.181, 0.311 + i * 0.042),
                (-1.221, -1.302, 0.184 + i * 0.044),
                (-0.938, -1.351, 0.218 + i * 0.051),
                (-0.467, -1.286, 0.391 + i * 0.068),
                (-0.36, -1.374, 0.47 + i * 0.073),
            ],
            0.014,
            amber if i == 1 else metal,
            n=5,
        )
    d.tube((-0.371, -1.344, 0.491), (-0.356, -1.411, 0.547), 0.039, soot, metal, n=7)
    d.tube((0.09, -1.544, 0.249), (0.087, -1.56, 0.174), 0.071, galv, n=8)
    d.tube((0.479, -1.534, -0.069), (0.602, -1.508, -0.107), 0.074, metal, n=8)


def foil(lod):
    # The detached racing panel comes from the breach on the port side.
    d = Hulk(lod, 711)
    with d.at(ORIGIN, mirrored(-1)):
        d.prism(
            line(-0.404, 0.384, -0.022),
            X,
            TANGENT,
            corner_rect(0.733, 0.24, 0.046),
            0.064,
            manta,
            0.016 if d.hero else 0.0,
            galv,
        )
        d.mark(line(-0.404, 0.211, 0.014), X, TANGENT, 1.337, 0.054, sun)
        d.mark(line(-0.432, 0.568, 0.016), X, TANGENT, 1.307, 0.039, paper)
        d.stamp(line(-0.432, 0.381, 0.021), WALL_NORMAL, "MANTA", 0.211, paper, up=TANGENT, width=0.663)
        if d.near:
            d.tube(line(-1.066, 0.603, -0.067), line(0.264, 0.602, -0.061), 0.061, rubber, n=7)
            d.split(
                line(0.279, 0.131),
                line(0.279, 0.593),
                line(0.447, 0.226),
                line(0.511, 0.54),
                WALL_NORMAL,
                teal,
                0.073,
                0.018,
                7,
                0.038,
            )
            d.bar(line(-1.014, 0.144, -0.058), line(-1.106, 0.599, -0.078), 0.063, 0.093, cast)
            d.bar(line(0.167, 0.144, -0.066), line(0.224, 0.512, -0.077), 0.084, 0.062, metal)
            d.scratches(line(-0.41, 0.349, 0.023), NX, TANGENT, 1.26, 0.336, 36)
            d.rope(
                [
                    line(-1.101, 0.532, -0.061),
                    line(-1.033, 0.344, -0.147),
                    line(-0.834, 0.417, -0.239),
                    line(-0.663, 0.289, -0.226),
                    line(-0.512, 0.111, -0.244),
                ],
                0.019,
                copper,
            )
        else:
            d.bar(line(-1.066, 0.603, -0.067), line(0.264, 0.602, -0.061), 0.103, 0.104, rubber)
            d.bar(line(-1.014, 0.144, -0.058), line(-1.106, 0.599, -0.078), 0.063, 0.093, cast)
            d.bar(line(0.167, 0.144, -0.066), line(0.224, 0.512, -0.077), 0.084, 0.062, metal)

    def warp(x, y, z):
        x1 = x + 0.113 * np.maximum(x - 0.167, 0.0)
        z1 = z - 0.123 * (x + 0.59) ** 2 - 0.063 * (x + 0.3)
        return x1, y + RISE * (z - z1) - 0.087 * x1, z1

    d.distort(warp)
    d.burn((0.269, -1.219, 0.341), (0.488, 0.391, 0.871))
    return d


def louver(d, s):
    """Starboard vent is ajar. The port grille is one of the flying parts."""
    with d.at((-2.398, 0.0, 0.999), rot_y(-13.748)), d.at((0.0, 0.481 * s, 0.0), rot_x(13.0 if s > 0 else 0.0)):
        d.prism(ORIGIN, X, Y, corner_rect(0.581, 0.382, 0.063), 0.114, steelblue, 0.024 if d.hero else 0.0, galv)
        if d.far:
            return
        d.mark((0.0, 0.0, 0.059), Y, X, 0.669, 1.027, basalt, 0.051)
        d.mark((0.0, -0.302 * s, 0.062), Y, X, 0.102, 0.976, jackal, 0.027)
        for i in range(7):
            x = -0.396 + 0.131 * i
            if not d.near:
                d.mark((x, 0.048 * s, 0.067), Y, X, 0.503, 0.072, metal)
            else:
                with d.at((x, 0.049 * s, 0.089), rot_y(-14.0 + 4.0 * sin(2.42 * i))):
                    d.box(ORIGIN, (0.088, 0.484, 0.063), forge, 0.011 if d.hero else 0.0, titanium)
                    d.mark((-0.029, 0.0, 0.036), Y, X, 0.428, 0.016, metal)
        if d.near:
            for x in (-0.48, 0.481):
                d.pin((x, 0.29 * s, 0.061), Z, 0.021)
            d.cut((0.0, s * 0.341, 0.087), (0.94, 0.047, 0.067), metal, 0.011, galv)
            for y in (0.238, -0.144):
                d.box((0.0, s * y, 0.064), (0.908, 0.046, 0.039), pitch)
        if d.hero:
            d.stamp((0.03, -0.302 * s, 0.067), Z, "09", 0.067, paper, up=Y)
            for x in (-0.292, -0.236, 0.298, 0.387):
                d.box((x, 0.354 * s, 0.039), (0.051, 0.114, 0.135), cast)
            d.scratches((0.04, -0.298 * s, 0.071), Y, X, 0.084, 0.783, 16, 0.049)


def hatch(lod):
    d = Hulk(lod, 763)
    louver(d, -1)
    d.cut((-2.444, -0.511, 0.873), (0.619, 0.502, 0.123), cast, 0.026, forge)
    if d.near:
        d.mark((-2.451, -0.511, 0.802), X, Y, 0.551, 0.42, basalt, 0.031)
        d.rope(
            [
                (-2.282, -0.532, 0.846),
                (-2.411, -0.539, 0.728),
                (-2.482, -0.618, 0.689),
                (-2.547, -0.817, 0.668),
                (-2.616, -0.884, 0.573),
            ],
            0.028,
            rubber,
        )
        d.split(
            (-2.713, -0.848, 0.883),
            (-2.889, -0.85, 0.834),
            (-2.811, -0.974, 0.687),
            (-3.087, -0.921, 0.739),
            NY,
            manta,
            0.081,
            0.047,
            6,
            0.026,
        )
        if d.hero:
            for i in range(5):
                d.mark((-2.404 + 0.093 * (i - 2), -0.532, 0.797), X, Y, 0.058, 0.31, metal)
    else:
        d.bar((-2.794, -0.841, 0.886), (-2.952, -0.922, 0.729), 0.291, 0.064, teal)
        d.bar((-2.343, -0.511, 0.846), (-2.616, -0.884, 0.573), 0.049, 0.051, rubber)
        for i in range(5):
            with d.at((-2.398, 0.0, 0.999), rot_y(-13.748)):
                d.box((-0.39 + i * 0.18, -0.529, 0.103), (0.041, 0.47, 0.057), forge)
    d.distort(
        lambda x, y, z: (x + 0.119 * (y + 0.402), y - 0.049 * (z - 0.8), z + 0.069 * (x + 2.831) - 0.071 * (y + 0.477))
    )
    d.burn((-2.393, -0.779, 0.966), (0.744, 0.406, 0.79))
    return d


def waterjet(d, s):
    # The port jet has lost its cover and sits far lower than its counterpart.
    low = 0.0 if s > 0 else -0.191
    with d.at((0.0, 0.0, low)):
        rings = []
        for x, w, lo, hi in (
            (-3.667, 0.281, 0.164, 0.499),
            (-3.421, 0.362, 0.09, 0.636),
            (-3.144, 0.319, 0.156, 0.728),
            (-2.864, 0.321, 0.287, 0.841),
        ):
            rings.append([(x, 0.632 + y, (lo + hi) * 0.5 + z) for y, z in corner_rect(w, (hi - lo) * 0.5, 0.073)])
        if not d.near:
            rings = [rings[0], rings[2], rings[3]]
        d.loft(
            rings, steelblue, lambda i, j: flame if j == 4 and s > 0 else cast if i == 0 else pitch, caps=(cast, soot)
        )
        if s > 0:
            d.prism(
                (-3.271, 0.64, 0.749),
                X,
                Y,
                corner_rect(0.309, 0.311, 0.096),
                0.163,
                jackal,
                0.023 if d.hero else 0.0,
                metal,
            )
            if not d.far:
                d.mark((-3.259, 0.639, 0.837), Y, X, 0.51, 0.443, pitch, 0.068)
                d.logo((-3.285, 0.639, 0.844), Y, X, 0.207, paper)
        if d.far:
            return
        d.cut((-3.591, 0.623, 0.366), (0.238, 0.513, 0.343), forge, 0.067, metal)
        d.mark((-3.716, 0.623, 0.37), Y, Z, 0.431, 0.234, soot, 0.054)
        d.mark((-3.722, 0.623, 0.372), Y, Z, 0.343, 0.142, crazed, 0.039)
        if not d.near:
            return
        d.tube((-3.691, 0.65, 0.116), (-3.437, 0.65, 0.116), 0.151, basalt, n=10)
        d.tube((-3.732, 0.65, 0.116), (-3.677, 0.65, 0.116), 0.127, titanium, n=9)
        d.tube((-3.74, 0.65, 0.116), (-3.728, 0.65, 0.116), 0.098, soot, n=9)
        if s < 0:
            d.tube((-3.496, 0.66, 0.562), (-3.017, 0.703, 0.748), 0.134, copper, n=9)
            d.split(
                (-3.087, 0.914, 0.601),
                (-3.38, 0.938, 0.487),
                (-3.154, 1.069, 0.72),
                (-3.521, 1.08, 0.568),
                Y,
                flame,
                0.061,
                0.041,
                6,
                0.03,
            )
        if not d.hero:
            return
        for dy in (-0.165, 0.165):
            d.pin((-3.713, 0.63 + dy, 0.429), NX, 0.017, metal)
            d.tube((-3.566, 0.632 + dy, 0.54), (-3.249, 0.664 + dy, 0.769), 0.026, titanium, n=7)
        if s < 0:
            d.rope(
                [
                    (-3.597, 0.699, 0.457),
                    (-3.517, 0.811, 0.611),
                    (-3.349, 0.863, 0.804),
                    (-3.239, 0.864, 0.921),
                    (-3.106, 0.812, 0.938),
                ],
                0.036,
                soot,
            )


def lifesaver(d):
    # A scuffed foam ring survives aft beside the broken grab rail.
    origin = (-2.718, 1.202, 1.007)
    with d.at(origin, rot_x(11.0)):
        n = 22 if d.hero else 12
        if d.near:
            d.lathe(
                ORIGIN,
                Y,
                [
                    (-0.056, 0.147),
                    (-0.052, 0.206),
                    (-0.017, 0.231),
                    (0.041, 0.218),
                    (0.066, 0.184),
                    (0.058, 0.136),
                    (0.019, 0.108),
                    (-0.023, 0.113),
                    (-0.056, 0.147),
                ],
                jackal,
                n,
                caps=False,
            )
            for t in (11.0, 101.0, 191.0, 281.0):
                with d.at(ORIGIN, rot_y(t)):
                    d.mark((0.0, 0.069, 0.17), X, Z, 0.069, 0.093, paper, 0.011)
                    d.bar((-0.032, 0.019, 0.227), (0.036, 0.019, 0.227), 0.063, 0.017, ceramic)
            if d.hero:
                d.rope(
                    [
                        (0.0, 0.0, 0.219),
                        (0.098, -0.087, 0.248),
                        (0.143, -0.153, 0.214),
                        (0.181, -0.156, 0.116),
                        (0.2, -0.102, 0.042),
                    ],
                    0.014,
                    soot,
                )
                d.rope(
                    [
                        (-0.09, -0.011, 0.197),
                        (-0.184, -0.038, 0.232),
                        (-0.241, -0.102, 0.201),
                        (-0.284, -0.204, 0.049),
                        (-0.321, -0.265, 0.03),
                    ],
                    0.012,
                    fiber,
                )
        else:
            d.rod((0.0, -0.07, 0.0), (0.0, 0.054, 0.0), 0.21, flame, 7)


def afterdeck(d):
    for s in (-1, 1):
        with d.at(ORIGIN, mirrored(s)):
            waterjet(d, s)
    # A pair of broken swim-platform struts makes a first step when beached.
    d.cut((-3.523, 0.084, 0.267), (0.433, 0.728, 0.117), cast, 0.024, metal)
    if not d.far:
        for i in range(5):
            d.mark((-3.533, 0.139 * (i - 2) + 0.073, 0.328), Y, X, 0.071, 0.319, rubber)
        d.tube((-3.751, -0.317, 0.276), (-3.719, 0.461, 0.274), 0.036, metal, n=7)
    if d.far:
        d.bar((-2.91, 0.0, 0.84), (-1.372, 0.0, 1.161), 1.473, 0.151, teal)
        return
    louver(d, 1)
    lifesaver(d)
    d.cut((-2.057, -0.47, 0.904), (1.044, 0.836, 0.19), soot, 0.048)
    d.bar((-2.997, -0.172, 0.846), (-1.541, -0.063, 1.097), 0.138, 0.118, metal)
    d.split(
        (-1.486, -0.924, 1.088),
        (-1.459, 0.114, 1.173),
        (-1.919, -1.066, 1.257),
        (-2.02, 0.087, 1.316),
        Z,
        manta,
        0.147,
        0.059,
        10,
        0.041,
        galv,
    )
    d.bar((-2.931, 1.099, 0.817), (-1.794, 1.17, 0.944), 0.098, 0.114, ceramic)
    if not d.near:
        return
    d.split(
        (-3.066, -0.987, 0.758),
        (-3.021, -0.231, 0.737),
        (-2.778, -1.191, 0.917),
        (-2.741, -0.418, 1.019),
        Z,
        teal,
        0.088,
        0.071,
        7,
        0.037,
    )
    for i in range(4):
        y = -0.82 + 0.181 * i
        d.tube((-2.856, y, 0.836), (-1.804, y, 1.072), 0.079, forge if i % 2 else copper, n=9)
        d.tube((-2.388, y, 0.942), (-2.189, y, 0.999), 0.091, pitch, n=8)
    d.rope(
        [
            (-2.977, -0.893, 0.883),
            (-2.712, -0.836, 1.011),
            (-2.451, -0.641, 1.079),
            (-2.279, -0.543, 1.162),
            (-2.119, -0.424, 1.203),
            (-1.713, -0.177, 1.158),
        ],
        0.058,
        rubber,
    )
    d.rope(
        [
            (-2.943, -0.864, 0.911),
            (-2.671, -0.814, 1.051),
            (-2.477, -0.748, 1.112),
            (-2.221, -0.543, 1.21),
            (-2.023, -0.396, 1.199),
            (-1.736, -0.351, 1.163),
        ],
        0.022,
        amber,
    )
    d.rope(
        [
            (-3.224, 0.968, 0.711),
            (-2.974, 1.086, 1.04),
            (-2.757, 1.081, 1.216),
            (-2.504, 1.051, 1.222),
            (-2.094, 1.066, 1.017),
            (-1.875, 1.121, 0.87),
        ],
        0.042,
        metal,
    )
    d.tube((-2.621, 1.091, 1.207), (-2.341, 1.129, 0.873), 0.029, galv, n=6)
    d.tube((-2.962, -0.984, 0.757), (-2.761, -1.092, 1.049), 0.038, metal, n=7)
    d.tube((-2.761, -1.092, 1.049), (-2.551, -1.229, 1.123), 0.038, metal, n=7)
    if not d.hero:
        return
    for j in range(7):
        a = (-2.713 + 0.073 * j, -0.816, 0.892 + 0.019 * j)
        d.tube(a, move(a, X, 0.021), 0.103, cast if j % 2 else metal, n=10)
    d.rope(
        [
            (-2.308, -0.111, 1.031),
            (-2.399, -0.24, 1.117),
            (-2.491, -0.278, 1.123),
            (-2.588, -0.291, 1.04),
            (-2.661, -0.384, 0.973),
        ],
        0.017,
        copper,
    )
    for t in (-1, 1):
        d.cut((-2.929, 1.026 * t, 0.786), (0.378, 0.167, 0.112), flame, 0.031, metal)
        d.mark((-2.932, 1.116 * t, 0.789), scale(X, t), Z, 0.331, 0.074, pitch, 0.027)
        d.mark((-2.913, 1.117 * t, 0.786), scale(X, t), Z, 0.283, 0.046, crazed, 0.019)


def bow(d):
    # The hatch is forced up by the crushed forepeak.
    rows = [
        (0.623, 0.84, 0.868, 1.083),
        (1.159, 0.844, 0.849, 1.134),
        (2.132, 0.694, 0.891, 1.054),
        (2.835, 0.455, 0.98, 1.106),
        (3.349, 0.231, 1.074, 1.161),
    ]
    if not d.near:
        rows = rows[::2]
    rings = [[(x, y, (lo + hi) * 0.5 + z) for y, z in corner_rect(w, (hi - lo) * 0.5, 0.034)] for x, w, lo, hi in rows]
    d.loft(rings, manta, lambda i, j: ceramic if j in (3, 5) else teal if j % 2 else manta, caps=(cast, metal))
    if d.far:
        return
    with d.at((1.738, 0.038, 1.173), rot_y(9.63)):
        d.prism(ORIGIN, X, Y, corner_rect(0.537, 0.481, 0.141), 0.074, ceramic, 0.021 if d.hero else 0.0, galv)
        d.mark((0.0, 0.0, 0.042), Y, X, 0.837, 0.907, steelblue, 0.092)
        d.mark((0.0, 0.0, 0.046), Y, X, 0.779, 0.822, pitch, 0.078)
        d.label((-0.015, 0.0, 0.056), Y, X, "09", 0.397, paper, width=0.622, slant=0.132)
        d.mark((0.286, 0.0, 0.053), Y, X, 0.469, 0.074, jackal, 0.011)
        if d.near:
            for x in (-0.458, 0.449):
                for y in (-0.332, 0.332):
                    d.pin((x, y, 0.039), Z, 0.021, cast)
            d.cut((-0.512, 0.0, 0.038), (0.083, 0.579, 0.081), forge, 0.027, metal)
            d.scratches((0.024, 0.039, 0.061), Y, X, 0.723, 0.673, 25, 0.059)
    d.cut((3.507, 0.0, 1.103), (0.371, 0.329, 0.122), flame, 0.049, galv)
    if not d.near:
        return
    # Teak anti-slip panel and inset navigation lens at the bow.
    d.plate(
        (0.0, 0.0, 1.139),
        X,
        NY,
        [(2.266, -0.31), (2.822, -0.237), (3.232, -0.091), (3.194, 0.118), (2.831, 0.206), (2.331, 0.328)],
        basalt,
    )
    for t in range(5):
        d.mark((2.394 + t * 0.132, 0.0, 1.146), Y, X, 0.429 - 0.039 * t, 0.044, forge)
    d.mark((3.703, 0.0, 1.126), NY, Z, 0.246, 0.073, shade, 0.011)
    d.tube((3.649, 0.0, 1.076), (3.72, 0.0, 1.199), 0.063, metal, n=8)
    d.tube((3.717, -0.144, 1.195), (3.723, 0.216, 1.233), 0.041, titanium, n=7)
    d.split(
        (1.204, -0.811, 1.053),
        (2.082, -0.723, 1.018),
        (1.234, -0.773, 1.273),
        (1.863, -0.652, 1.361),
        NY,
        manta,
        0.113,
        0.057,
        7,
        0.035,
        galv,
    )
    d.rope(
        [
            (1.139, -0.715, 0.999),
            (1.316, -0.754, 1.136),
            (1.536, -0.729, 1.18),
            (1.786, -0.656, 1.12),
            (2.114, -0.632, 0.993),
        ],
        0.036,
        pitch,
    )
    d.split(
        (2.649, 0.388, 1.056),
        (3.169, 0.184, 1.111),
        (2.762, 0.584, 1.174),
        (3.213, 0.311, 1.206),
        Z,
        manta,
        0.084,
        0.046,
        8,
        0.029,
    )
    d.rope(
        [
            (3.561, 0.03, 1.129),
            (3.422, 0.237, 1.179),
            (3.061, 0.61, 1.329),
            (2.653, 0.766, 1.263),
            (2.214, 0.951, 1.233),
            (1.661, 1.059, 1.12),
            (1.248, 1.162, 0.891),
        ],
        0.027,
        titanium,
    )
    d.rope(
        [
            (3.572, -0.061, 1.127),
            (3.396, -0.31, 1.189),
            (2.991, -0.676, 1.102),
            (2.463, -0.927, 0.989),
            (2.083, -1.126, 1.042),
            (1.718, -1.124, 0.917),
        ],
        0.032,
        metal,
    )
    for a, b in (
        ((3.073, 0.571, 1.001), (3.061, 0.61, 1.329)),
        ((2.233, 0.924, 0.899), (2.214, 0.951, 1.233)),
        ((1.588, 1.058, 0.823), (1.661, 1.059, 1.12)),
        ((2.873, -0.679, 0.993), (2.991, -0.676, 1.102)),
    ):
        d.tube(a, b, 0.023, metal, n=6)
        if d.hero:
            d.tube(move(a, Z, -0.021), move(a, Z, 0.037), 0.049, forge, n=8)
            d.pin(move(a, Z, 0.026), Z, 0.024)
    for s in (-1, 1):
        with d.at((1.417, 0.941 * s, 0.972), rot_z(-15.0 if s < 0 else -6.0)):
            if s > 0:
                d.cut(ORIGIN, (1.137, 0.263, 0.237), steelblue, 0.046, metal)
                d.cut((0.016, 0.0, 0.077), (0.902, 0.324, 0.194), manta, 0.051, ceramic)
                d.cut((0.502, 0.0, 0.097), (0.239, 0.343, 0.239), sun, 0.051, jackal)
                d.mark((0.628, 0.0, 0.102), NY, Z, 0.241, 0.166, pitch, 0.044)
                d.mark((0.633, 0.0, 0.101), NY, Z, 0.187, 0.109, crazed, 0.033)
                if d.hero:
                    d.mark((-0.064, 0.0, 0.179), Y, X, 0.234, 0.517, pitch, 0.024)
                    for i in range(5):
                        d.mark((-0.267 + i * 0.103, 0.0, 0.182), Y, X, 0.197, 0.047, metal)
                    for i in range(4):
                        d.mark((-0.296 + i * 0.102, 0.166, 0.074), X, Z, 0.048, 0.118, teal)
                    d.tube((-0.409, 0.123, 0.179), (0.166, 0.123, 0.201), 0.024, titanium, n=6)
            else:
                d.tube((-0.319, -0.039, 0.044), (0.396, -0.039, 0.011), 0.086, cast, n=8)
                d.tube((0.27, -0.039, 0.011), (0.489, -0.039, 0.004), 0.091, copper, n=9)
                d.split(
                    (-0.316, -0.169, 0.063),
                    (-0.292, 0.101, 0.117),
                    (0.046, -0.279, 0.152),
                    (0.126, 0.04, 0.206),
                    Z,
                    teal,
                    0.089,
                    0.056,
                    6,
                    0.041,
                )
                if d.hero:
                    for i in range(5):
                        d.tube(
                            (0.305 + 0.043 * i, -0.039, 0.012),
                            (0.322 + 0.043 * i, -0.039, 0.011),
                            0.097,
                            amber if i % 2 else metal,
                            n=10,
                        )


def pilot_seat(d, s):
    with d.at((-0.638, 0.382 * s, 0.999), rot_z(-11.0 if s > 0 else 7.0)):
        d.cut(ORIGIN, (0.743, 0.613, 0.204), soot, 0.064, husk)
        if d.far:
            return
        d.cut((0.012, 0.013, 0.114), (0.616, 0.453, 0.093), leather, 0.043, husk)
        with d.at((-0.279, 0.0, 0.216), rot_y(-18.0 if s > 0 else 19.0)):
            d.cut(ORIGIN, (0.18, 0.591, 0.466), basalt, 0.063, metal)
            d.cut((0.101, 0.0, 0.027), (0.097, 0.443, 0.332), leather, 0.041, husk)
            d.cut((0.011, 0.0, 0.264), (0.19, 0.331, 0.172), fiber, 0.043, leather)
            if d.hero:
                for t in (-1, 1):
                    d.bar((0.142, 0.122 * t, 0.189), (0.144, 0.144 * t, -0.141), 0.071, 0.024, soot, up=X)
                    d.cut((0.149, 0.128 * t, 0.011), (0.034, 0.12, 0.064), metal, 0.014, galv)
                for k in (-0.097, 0.0, 0.097):
                    d.mark((0.154, 0.0, k), NY, Z, 0.191, 0.012, husk)
        if not d.near:
            return
        for t in (-1, 1):
            d.bar((-0.136, 0.252 * t, 0.148), (0.286, 0.258 * t, 0.152), 0.109, 0.091, rubber)
            d.bar((-0.219, 0.158 * t, 0.199), (0.014, 0.019 * t, 0.167), 0.074, 0.039, soot)
        d.cut((0.017, 0.041, 0.178), (0.114, 0.129, 0.054), metal, 0.016, galv)
        if d.hero:
            d.tube((0.138, 0.244, 0.154), (0.183, 0.239, 0.272), 0.021, metal, n=7)
            d.tube((0.183, 0.239, 0.272), (0.16, 0.233, 0.366), 0.043, rubber, n=9)


def shattered_helm(d):
    if d.far:
        return
    for s in (-1, 1):
        pilot_seat(d, s)
    d.cut((0.511, 0.0, 1.022), (0.616, 1.347, 0.227), cast, 0.064, metal)
    with d.at((0.272, -0.082, 1.127), rot_y(-18.0)):
        d.cut(ORIGIN, (0.188, 1.173, 0.229), forge, 0.043, metal)
        if not d.near:
            return
        for s in (-1, 1):
            d.mark((-0.099, 0.247 * s, 0.028), Y, Z, 0.431, 0.129, basalt, 0.026)
            d.mark((-0.103, 0.247 * s, 0.028), Y, Z, 0.372, 0.099, crazed, 0.013)
            d.pin((-0.101, 0.501 * s, 0.023), NX, 0.029, titanium)
    d.tube((0.253, -0.199, 1.097), (0.009, -0.224, 1.151), 0.038, metal, n=8)
    d.bar((0.011, -0.399, 1.127), (0.012, -0.069, 1.185), 0.076, 0.071, basalt)
    if not d.hero:
        return
    for a, b in (((0.011, -0.399, 1.127), (-0.067, -0.38, 1.243)), ((0.012, -0.069, 1.185), (-0.04, -0.051, 1.304))):
        d.tube(a, b, 0.041, rubber, n=7)
    d.rope(
        [
            (0.183, 0.034, 1.031),
            (0.167, 0.11, 1.134),
            (0.108, 0.207, 1.158),
            (0.11, 0.336, 1.12),
            (0.01, 0.562, 1.022),
            (-0.14, 0.656, 0.921),
        ],
        0.019,
        copper,
    )
    d.rope(
        [
            (0.17, 0.043, 1.012),
            (0.147, 0.066, 1.089),
            (0.101, 0.141, 1.129),
            (0.051, 0.201, 1.107),
            (0.083, 0.358, 1.002),
            (0.034, 0.667, 0.932),
        ],
        0.017,
        soot,
    )


def cabin(d):
    # Flattened roof rail. A strip of polarized screen still catches the sky.
    port = [
        (-1.466, -0.803, 1.003),
        (-1.153, -0.793, 1.447),
        (-0.739, -0.701, 1.601),
        (-0.279, -0.667, 1.681),
        (0.314, -0.709, 1.473),
        (0.929, -0.823, 1.106),
    ]
    star = [
        (-1.416, 0.769, 1.123),
        (-1.239, 0.614, 1.533),
        (-0.997, 0.476, 1.581),
        (-0.287, 0.608, 1.428),
        (0.254, 0.725, 1.294),
        (0.981, 0.816, 1.089),
    ]
    for s, path in ((-1, port), (1, star)):
        d.bar((-1.534, 0.856 * s, 0.938), (0.924, 0.887 * s, 0.939), 0.193, 0.167, ceramic)
        if d.far:
            d.bar(path[0], path[2], 0.151, 0.141, cast)
            d.bar(path[2], path[4], 0.138, 0.149, cast)
            d.bar(path[4], path[5], 0.119, 0.14, forge)
            continue
        d.bar((-0.644, 0.934 * s, 0.912), (0.633, 0.951 * s, 0.937), 0.113, 0.194, teal)
        for a, b in itertools.pairwise(path):
            d.bar(a, b, 0.094, 0.108, cast, 0.019 if d.hero else 0.0, edge=titanium)
        d.bar((-1.361, 0.841 * s, 0.997), path[2], 0.138, 0.142, manta, 0.024 if d.hero else 0.0, edge=metal)
        d.bar((0.001, 0.826 * s, 0.918), path[3], 0.088, 0.073, metal)
        if not d.near:
            continue
        d.split(
            (-1.426, 0.873 * s, 1.02),
            (-1.003, 0.828 * s, 1.034),
            move(path[1], X, -0.188),
            move(path[2], X, 0.024),
            scale(Y, s),
            manta,
            0.136,
            0.044,
            9,
            0.034,
        )
        d.split(
            (-0.981, 0.829 * s, 1.037),
            (-0.087, 0.864 * s, 1.034),
            (-0.927, 0.773 * s, 1.341),
            (-0.23, 0.709 * s, 1.178),
            scale(Y, s),
            shade,
            0.095,
            0.026,
            10,
            0.021,
            frost,
        )
        d.split(
            (0.068, 0.869 * s, 1.036),
            (0.791, 0.837 * s, 1.063),
            (0.164, 0.803 * s, 1.213),
            (0.714, 0.78 * s, 1.139),
            scale(Y, s),
            crazed,
            0.081,
            0.027,
            9,
            0.021,
            frost,
        )
        d.tube((-1.46, 1.047 * s, 0.816), (-1.151, 0.733 * s, 1.406), 0.038, metal, n=7)
        d.rope(
            [
                (-1.151, 0.734 * s, 1.396),
                (-1.077, 0.872 * s, 1.27),
                (-1.17, 0.943 * s, 1.079),
                (-1.081, 1.026 * s, 0.974),
                (-0.774, 1.046 * s, 0.89),
            ],
            0.021,
            pitch,
        )
        if d.hero:
            for i in range(7):
                x = -0.511 + i * 0.133
                d.pin((x, 0.994 * s, 0.958), scale(Y, s), 0.018, cast)
            d.cut((0.309, 0.982 * s, 1.041), (0.282, 0.159, 0.124), ceramic, 0.037, metal)
            d.mark((0.164, 0.986 * s, 1.047), Y, Z, 0.107, 0.079, shade, 0.012)
    d.bar(port[1], star[1], 0.138, 0.127, manta)
    d.bar(port[3], star[3], 0.149, 0.101, metal)
    ridge = [(-0.287, -0.166, 1.589), (0.441, -0.143, 1.331), (0.92, -0.038, 1.147)]
    d.sheet(port[3:], ridge, Z, shade, metal, soot, 0.037)
    if d.far:
        d.sheet(port[1:4], star[1:4], Z, teal, thickness=0.111, chips=False)
        return
    d.bar(ridge[0], ridge[2], 0.083, 0.081, metal)
    d.split(ridge[2], star[5], (0.514, 0.018, 1.322), (0.399, 0.58, 1.248), Z, crazed, 0.121, 0.046, 9, 0.024, frost)
    d.split(port[1], star[1], (-1.315, -0.593, 1.186), (-1.207, 0.539, 1.231), NX, shade, 0.107, 0.041, 10, 0.03, frost)
    d.sheet(port[1:4], star[1:4], Z, teal, metal, soot, 0.067)
    with d.at((-0.774, -0.093, 1.61), rot_x(-7.0)), d.at(ORIGIN, rot_y(-3.0)):
        d.cut(ORIGIN, (0.983, 1.124, 0.077), teal, 0.029, ceramic)
        d.mark((0.0, 0.0, 0.043), Y, X, 0.937, 0.887, steelblue, 0.088)
        d.label((0.097, 0.0, 0.051), Y, X, "09", 0.414, paper, width=0.622, slant=0.127)
        d.logo((-0.233, 0.0, 0.053), Y, X, 0.111, sun)
        d.scratches((0.073, 0.0, 0.059), Y, X, 0.813, 0.561, 33, 0.057)
        if d.near:
            for t in (-1, 1):
                d.tube((-0.481, 0.504 * t, 0.069), (0.311, 0.504 * t, 0.063), 0.039, metal, n=8)
                d.tube((-0.421, 0.504 * t, 0.056), (-0.537, 0.611 * t, 0.051), 0.044, cast, n=6)
                d.cut((-0.415, 0.581 * t, 0.014), (0.213, 0.126, 0.118), jackal, 0.019, flame)
            d.cut((-0.469, 0.0, 0.073), (0.076, 0.801, 0.076), metal, 0.023, galv)
            d.cut((0.469, 0.0, 0.044), (0.097, 0.869, 0.127), basalt, 0.029, forge)
            for j in range(8):
                d.mark((0.521, -0.346 + 0.098 * j, 0.049), NY, Z, 0.067, 0.071, crazed, 0.013)
        if d.hero:
            d.tube((-0.38, -0.371, 0.044), (-0.702, -0.679, 0.172), 0.031, cast, n=7)
            d.tube((-0.702, -0.679, 0.172), (-1.12, -0.872, 0.037), 0.014, soot, n=6)
            d.tube((-0.352, 0.35, 0.048), (-0.441, 0.367, 0.158), 0.047, cast, metal, n=7)
            d.split(
                (0.129, 0.508, 0.033),
                (0.442, 0.426, 0.037),
                (0.024, 0.639, 0.121),
                (0.344, 0.656, 0.079),
                Z,
                manta,
                0.056,
                0.031,
                7,
                0.02,
            )
    if d.hero:
        d.tube((0.34, -0.726, 1.445), (0.393, -0.132, 1.343), 0.027, forge, n=6)
        d.tube((0.931, -0.626, 1.089), (0.578, -0.301, 1.276), 0.023, metal, n=6)


def body(lod):
    d = Hulk(lod, 715)
    hull(d)
    opened_chine(d)
    afterdeck(d)
    bow(d)
    cabin(d)
    shattered_helm(d)
    d.distort(list_port)
    d.burn((-1.989, -0.381, 0.983), (1.264, 1.17, 0.911))
    d.burn((0.063, -1.094, 0.69), (1.536, 0.736, 0.918))
    d.burn((0.64, 0.397, 1.376), (1.152, 0.991, 0.869))
    d.burn((3.276, -0.203, 1.26), (0.541, 0.832, 0.706))
    # Steps ascend clockwise from the remains of the transom platform.
    d.cover(-3.317, -0.302, 0.722, 1.232, 0.369, -6.0)
    d.cover(-2.884, 0.147, 0.792, 1.86, 0.746, -3.0)
    d.cover(-2.011, -0.042, 1.059, 2.331, 1.091)
    d.cover(-0.202, -0.583, 2.738, 1.201, 1.297)
    d.cover(-0.244, 0.568, 2.693, 1.193, 1.401)
    d.cover(-0.697, 0.002, 1.307, 1.314, 1.644, -4.0)
    d.cover(1.769, 0.013, 1.518, 1.986, 1.465)
    d.cover(2.962, 0.011, 1.064, 1.238, 1.526, 3.0)
    d.waterline = 0.789
    return d
