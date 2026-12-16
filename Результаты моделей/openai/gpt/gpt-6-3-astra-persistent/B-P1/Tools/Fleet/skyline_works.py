"""Skyline terminal canopy, exposed cable machinery, columns and casting details."""

from itertools import pairwise
from math import cos, pi, sin, tau

from drydock import (
    NX,
    NY,
    NZ,
    ORIGIN,
    P,
    X,
    Y,
    Z,
    bright,
    corner_rect,
    cross,
    mix,
    move,
    rot_y,
    scale,
    steel,
    unit,
)
from skyline_detail import (
    ash,
    badge,
    basalt,
    bronz,
    brushed,
    ceramic,
    clay,
    coal,
    coral,
    diagonal,
    frame,
    gray,
    hot,
    inked,
    ivory,
    loden,
    orange,
    pearl,
    petrol,
    red,
    rubber,
    teal,
    warm,
    weather_chips,
    yellow,
)
from skyline_drive import alloy, cast, ironoxide
from skyline_stage import DRIVE, TRACK, D, side

# Section across the gull-wing rain screen. Its central crest doubles as
# an elevated landing deck. A repeated rib runs between both end cowls.
ROOF = [
    (0.0, 12.64),
    (2.196, 12.64),
    (3.661, 12.446),
    (4.874, 12.171),
    (5.819, 11.897),
    (6.35, 11.66),
    (6.692, 11.364),
    (6.814, 11.093),
]
SLIP = -6.791
NOSE = 5.291
AXES = (-3.717, 3.669)
OUTPOST = 6.125
INNER = 1.118
ALU = P("c5c6b8", 0.442, 0.61, tex=4, freq=1.274)
CHALK = P("d8d8c8", 0.704, 0.28, tex=1, freq=1.256)
CIDER = P("d16a28", 0.512, 0.23, tex=4, freq=1.454)
SUN = P("f79139", 0.458, 0.261)
VINYL = P("134a52", 0.417, 0.47, tex=4, freq=1.639)


def wing(d):
    # Vertical thickness leaves clearance under the two cable trolleys.
    keys = (tuple(range(8)), tuple(range(8)), (0, 1, 3, 5, 7), (0, 1, 4, 7))[d.lod]
    rows = [ROOF[i] for i in keys]
    for s in (-1, 1):
        for j, ((y, z), (b, h)) in enumerate(pairwise(rows)):
            v = unit((0.0, s * (b - y), h - z))
            n = unit(cross(scale(X, s), v))
            p, q = (SLIP, s * y, z), (NOSE, s * y, z)
            r, t = (NOSE, s * b, h), (SLIP, s * b, h)
            coat = ivory if j < 2 else ALU
            if j >= len(rows) - 3:
                coat = orange if j == len(rows) - 3 else red
            d.patch(p, q, r, t, coat, n, 6 if d.hero else 1, 1)
            pp, qq, rr, tt = [move(point, Z, -0.293) for point in (p, q, r, t)]
            d.patch(pp, qq, rr, tt, ash if j < 2 else frame, NZ, 6 if d.hero else 1, 1)
            for x, face in ((SLIP, NX), (NOSE, X)):
                d.face([(x, s * y, z), (x, s * b, h), (x, s * b, h - 0.293), (x, s * y, z - 0.293)], coral, face)
                if d.near:
                    face_p = (x + face[0] * 0.032, s * y, z - 0.302)
                    face_q = (x + face[0] * 0.032, s * min(b, 6.661), h - 0.302)
                    d.bar(face_p, face_q, 0.245, 0.496, orange, 0.047 if d.hero else 0.0, up=Z, edge=hot)
                    d.bar(move(face_p, Z, -0.295), move(face_q, Z, -0.295), 0.231, 0.151, frame)
                    if d.hero:
                        a = move(mix(face_p, face_q, 0.07), face, 0.122)
                        finish = move(mix(face_p, face_q, 0.91), face, 0.122)
                        d.bar(a, finish, 0.037, 0.081, ivory, up=Z)
            if d.hero:
                if y > 0.0 or s > 0:
                    d.bar(move(p, n, 0.011), move(q, n, 0.011), 0.067, 0.073, brushed, up=n)
                if j >= len(rows) - 3:
                    continue
                for x in (-5.891, -4.05, -2.14, -0.27, 1.581, 3.423, 4.87):
                    a = (x, s * y, z + 0.014)
                    k = (x, s * b, h + 0.014)
                    d.bar(a, k, 0.041, 0.046, ash, up=n)
                if j in (1, 2):
                    for x in (-4.541, -2.704, -0.852, 0.994, 2.85):
                        c = (x, s * (y + b) * 0.5, (z + h) * 0.5 + 0.029)
                        d.mark(c, scale(v, s), X, 0.767, 1.594, petrol, 0.05)
                        d.mark(move(c, n, 0.008), scale(v, s), X, 0.718, 1.497, VINYL, 0.041)
                        for k in range(5):
                            d.mark(move(move(c, n, 0.013), X, (k - 2) * 0.267), scale(v, s), X, 0.703, 0.023, frame)
            center = (0.0, s * (y + b) * 0.5, 0.5 * (z + h) - 0.349)
            if d.near and j == 1:
                for x in (-2.262, 0.0, 2.327):
                    c = move(center, X, x)
                    d.box(c, (1.774, 0.336, 0.179), frame, 0.032 if d.hero else 0.0, steel)
                    d.mark(move(c, Z, -0.097), NY, X, 0.229, 1.538, pearl, 0.039)
                    if d.hero:
                        for k in (-1, 0, 1):
                            d.mark(move(move(c, Z, -0.104), X, k * 0.584), NY, X, 0.241, 0.046, brushed)
        xbar = (SLIP + NOSE) * 0.5
        length = NOSE - SLIP
        end = rows[-1]
        y, z = end
        d.box((xbar, s * y, z - 0.147), (length, 0.136, 0.381), red)
        if d.near:
            d.box((xbar, s * 6.729, 10.778), (length, 0.24, 0.207), frame, 0.042 if d.hero else 0.0, brushed)
            d.mark((xbar, s * 6.888, 10.931), scale(X, s), Z, 11.758, 0.188, orange)
            d.mark((xbar, s * 6.891, 10.929), scale(X, s), Z, 6.311, 0.038, ivory)
            for xp in (-6.159, 4.651):
                d.mark((xp, s * 6.892, 10.931), scale(X, s), Z, 0.873, 0.143, petrol, 0.029)
                d.mark((xp, s * 6.895, 10.931), scale(X, s), Z, 0.741, 0.073, pearl, 0.021)
        if d.hero:
            for j in range(9):
                x = -6.508 + j * 1.41
                d.box((x, s * 6.691, 10.853), (0.119, 0.349, 0.383), cast, 0.026, alloy)
                d.screw((x, s * 6.87, 10.871), scale(Y, s), 0.039, bright)
                weather_chips(d, (x, s * 6.896, 10.935), scale(X, s), Z, 0.65, 0.169, 9, clay, 0.054)
    # Horizontal alignment boxes keep the walkable landing surface stable.
    for sign in (-1, 1):
        bands = ((2.196, 4.21, 12.443), (4.21, 5.576, 12.143), (5.576, 6.361, 11.838), (6.361, 6.873, 11.534))
        for inner, outer, top in bands:
            d.collision(
                ((SLIP + NOSE) * 0.5, sign * (inner + outer) * 0.5, top - 0.318), (NOSE - SLIP, outer - inner, 0.636)
            )
    d.collision(((SLIP + NOSE) * 0.5, 0.0, 12.4935), (NOSE - SLIP, 4.392, 0.293))
    if d.lod < 3:
        # Large marks provide an orientation cue when gliding over the station.
        d.mark((-0.541, 0.0, 12.688), Y, X, 3.132, 3.121, red, 0.584)
        badge(d, (-0.518, 0.0, 12.696), Y, X, 1.481, ivory)
        for x in (-5.119, 3.874):
            d.mark((x, 0.0, 12.691), Y, X, 3.654, 0.111, orange)
        for x in (-3.119, 1.967):
            d.mark((x, 0.0, 12.691), Y, X, 3.873, 0.056, frame)
            if d.near:
                for s in (-1, 1):
                    d.mark((x + 0.056, s * 1.736, 12.695), Y, X, 0.39, 0.247, loden)
    if d.hero:
        d.stamp((-1.547, 0.0, 12.701), Z, "SKYLINE", 0.31, ivory, up=X, width=0.71, slant=0.121)
        d.stamp((0.513, 0.0, 12.701), Z, "PACIFIC RESEARCH TRANSIT", 0.098, inked, up=X, width=0.746)
        for s in (-1, 1):
            d.mark((-0.159, s * 1.981, 12.688), Y, X, 0.093, 10.876, frame)
            for x in (-5.718, -3.749, -1.78, 0.189, 2.158, 4.127):
                d.mark((x, s * 1.982, 12.696), Y, X, 0.076, 1.841, yellow)
                d.mark((x, s * 1.982, 12.702), Y, X, 0.063, 1.396, ivory)
    d.drop(-4.378, -0.723, 12.64)
    d.drop(3.128, 0.743, 12.64)


def logo_board(d, entrance):
    s = -1 if entrance else 1
    x = SLIP if entrance else NOSE
    face = scale(X, s)
    right = scale(Y, -s)
    # Shallow aerodynamic fairing with a wraparound amber light bar.
    p = (x + s * 0.029, 0.0, 11.641)
    shape = corner_rect(3.17, 0.648, 0.204)
    d.prism(p, Y, Z, shape, 0.214, coral, 0.047 if d.hero else 0.0, hot)
    d.collision(p, (0.241, 6.305, 1.272))
    if d.lod == 3:
        return
    q = move(p, face, 0.118)
    d.mark(q, right, Z, 5.995, 1.073, petrol, 0.146)
    if d.near:
        d.mark(move(q, face, 0.008), right, Z, 5.737, 0.983, frame, 0.121)
        d.mark(move(q, face, 0.014), right, Z, 5.639, 0.942, petrol, 0.108)
        d.stamp(move(move(q, face, 0.034), right, 0.766), face, "SKYLINE", 0.648, inked, width=0.689, slant=0.12)
        badge(d, move(move(q, face, 0.044), right, -1.966), right, Z, 0.779, yellow)
        d.mark(move(move(q, face, 0.034), right, -1.128), right, Z, 0.021, 0.822, teal)
        for sign in (-1, 1):
            d.screw(move(q, right, sign * 2.942), face, 0.035, alloy)
            if d.hero:
                d.mark(move(move(q, right, sign * 2.865), face, 0.013), right, Z, 0.04, 0.5, pearl)
    else:
        d.mark(move(q, face, 0.02), right, Z, 4.527, 0.466, ivory, 0.041)
    if d.hero:
        for i in (-1, 1):
            for j in (-1, 1):
                d.bar(
                    (x - s * 0.181, i * 2.844 + j * 0.143, 11.597),
                    (x - s * 1.471, i * 2.844 + j * 0.143, 12.172),
                    0.083,
                    0.077,
                    steel,
                )
    if d.near and entrance:
        d.box((x - 0.009, 0.0, 10.812), (0.219, 4.693, 0.383), frame, 0.04 if d.hero else 0.0, cast)
        d.mark((x - 0.123, 0.0, 10.809), Y, Z, 4.273, 0.281, petrol, 0.043)
        if d.hero:
            d.stamp((x - 0.133, 0.0, 10.819), NX, "PACIFIC RESEARCH TRANSIT", 0.177, ivory, spacing=0.274)
        else:
            d.mark((x - 0.137, 0.0, 10.811), Y, Z, 3.874, 0.061, teal)


def column(d, x, s, outer):
    y = s * (OUTPOST if outer else INNER)
    w = 0.452 if outer else 0.259
    depth = 0.479 if outer else 0.296
    top = 11.58 if outer else 12.383
    body = (x, y, 0.5 * (top + D))
    dims = (depth, w, top - D)
    d.collision(body, dims)
    # H-section post with aged enamel and a galvanized boot.
    if d.hero:
        d.box(body, (depth * 0.591, w * 0.61, dims[2]), cast)
        for t in (-1, 1):
            d.box((x + depth * 0.368 * t, y, body[2]), (depth * 0.271, w, dims[2]), ceramic, 0.016, ALU)
            d.mark((x + depth * 0.518 * t, y, 7.383), scale(Y, -t), Z, w * 0.758, 6.844, ivory)
        for t in (-1, 1):
            d.mark((x, y + w * 0.321 * t, 7.771), scale(X, t), Z, depth * 0.356, 5.944, gray)
    else:
        d.box(body, dims, ceramic)
    if d.lod == 3:
        return
    d.box((x, y, 3.066), (depth + 0.111, w + 0.081, 1.338), red, 0.048 if d.hero else 0.0, coral)
    d.box((x, y, 3.721), (depth + 0.079, w + 0.063, 0.111), yellow)
    if not d.near:
        return
    d.box((x, y, 2.567), (depth + 0.156, w + 0.133, 0.258), basalt, 0.049 if d.hero else 0.0, cast)
    for sign in (-1, 1):
        face = scale(X, sign)
        q = (x + sign * (depth + 0.118) * 0.5, y, 3.161)
        d.mark(q, scale(Y, -sign), Z, w - 0.034, 0.703, orange, 0.027)
        d.mark(move(q, face, 0.009), scale(Y, -sign), Z, w - 0.087, 0.067, ivory)
        if d.hero:
            for val in (-1, 1):
                d.screw((q[0], y + val * w * 0.361, 2.839), face, 0.028, cast)
                d.screw((q[0], y + val * w * 0.361, 3.562), face, 0.028, cast)
            weather_chips(d, move(q, face, 0.012), scale(Y, -sign), Z, w - 0.093, 0.751, 13, ironoxide, 0.049)
    # Slip cast collars and service access conduit.
    if d.hero:
        for z in (4.883, 7.644, 10.107):
            d.box((x, y, z), (depth + 0.076, w + 0.073, 0.173), cast, 0.018, ALU)
            for t in (-1, 1):
                d.screw((x + t * (depth * 0.5 + 0.039), y, z), scale(X, t), 0.044, bright)
        d.rod((x, y + s * w * 0.511, 3.716), (x, y + s * w * 0.511, 10.849), 0.032, coal, 7)
        if outer:
            d.rod((x - 0.088, y + s * 0.311, 2.433), (x - 0.088, y + s * 0.311, 10.916), 0.049, steel, 8)
            for z in (3.578, 5.611, 8.064, 10.304):
                d.box((x - 0.088, y + s * 0.291, z), (0.189, 0.163, 0.119), gray, 0.017, steel)
    if outer and d.near:
        # A tall stripe marks the line from outside.
        for t in (-1, 1):
            y1 = y + t * (w * 0.5 + 0.03)
            d.box((x, y1, 6.805), (0.554, 0.091, 3.631), coral, 0.027 if d.hero else 0.0, SUN)
            d.mark((x, y1 + t * 0.049, 6.805), scale(X, t), Z, 0.439, 3.396, orange, 0.044)
            if d.hero:
                d.stamp(
                    (x, y1 + t * 0.058, 6.816),
                    scale(Y, t),
                    "SKYLINE",
                    0.342,
                    ivory,
                    up=scale(X, t),
                    width=0.77,
                    slant=0.104,
                    spacing=0.361,
                )
                d.mark((x, y1 + t * 0.062, 5.251), scale(X, t), Z, 0.363, 0.102, pearl)
                d.mark((x, y1 + t * 0.062, 8.362), scale(X, t), Z, 0.363, 0.102, pearl)


def arches(d):
    """Clear gauge on the moving side is 10.77 m above grade."""

    def peak(k):
        return 12.24 - 0.235 * max(0.0, abs(k) - 2.0)

    for x in AXES:
        for s in (-1, 1):
            column(d, x, s, True)
            column(d, x, s, False)
            a, b = (x, s * 6.11, 8.918), (x, s * 3.874, 11.214)
            p, q = (x, s * 1.123, 9.731), (x, s * 2.399, 11.246)
            d.bar(a, b, 0.368, 0.343, frame, 0.041 if d.hero else 0.0, edge=gray)
            if d.lod < 3:
                d.bar(p, q, 0.218, 0.221, orange, 0.027 if d.hero else 0.0, edge=hot)
            for xx in (-1, 1):
                if not d.near:
                    continue
                d.bar(
                    (x, s * 6.113, 8.474),
                    (x + xx * 1.446, s * 6.113, 11.031),
                    0.252,
                    0.244,
                    cast,
                    0.031 if d.hero else 0.0,
                    edge=ALU,
                )
                d.bar((x, s * 1.118, 9.187), (x + xx * 1.447, s * 1.118, 11.317), 0.137, 0.16, gray)
                if d.hero:
                    d.bar(
                        (x + xx * 0.199, s * 6.051, 9.132),
                        (x + xx * 0.199, s * 4.121, 11.113),
                        0.076,
                        0.11,
                        yellow,
                        0.018,
                    )
                    d.buckle((x + xx * 0.222, s * 4.463, 10.571), scale(X, xx), 0.079, brushed)
        d.box((x, 0.0, 11.073), (0.349, 12.497, 0.529), frame, 0.046 if d.hero else 0.0, cast)
        d.collision((x, 0.0, 11.073), (0.355, 12.497, 0.529))
        if d.near:
            for t in (-1, 1):
                d.box((x, 0.0, 11.073 + t * 0.277), (0.481, 12.518, 0.091), steel)
                for s in (-1, 1):
                    if t > 0:
                        d.box((x, s * 4.337, 11.007), (0.571, 0.719, 0.524), coral, 0.039 if d.hero else 0.0, hot)
                    d.mark((x + t * 0.289, s * 4.337, 11.018), scale(Y, -t), Z, 0.553, 0.24, ivory, 0.034)
            if d.hero:
                for j in range(-5, 6):
                    d.box((x, j * 1.057, 11.087), (0.474, 0.051, 0.451), cast)
                    d.bar((x, j * 1.057, 11.333), (x, (j + 0.5) * 1.057, peak(j + 0.5)), 0.111, 0.111, gray)
                    if j > -5:
                        d.bar((x, j * 1.057, 11.333), (x, (j - 0.5) * 1.057, peak(j - 0.5)), 0.118, 0.096, gray)
    for s in (-1, 1):
        center = 0.5 * (SLIP + NOSE)
        for y, z in ((6.115, 11.271), (1.116, 11.817)):
            d.box((center, s * y, z), (NOSE - SLIP, 0.225, 0.423), cast)
            if not d.near:
                continue
            d.box((center, s * y, z - 0.227), (NOSE - SLIP, 0.364, 0.088), brushed)
            d.box((center, s * y, z + 0.227), (NOSE - SLIP, 0.339, 0.088), brushed)
        if d.near:
            for i in range(-3, 4):
                x = i * 1.416 - 0.741
                d.bar((x, s * OUTPOST, 10.739), (x + 0.674, s * OUTPOST, 11.304), 0.079, 0.099, gray)
                d.bar((x, s * OUTPOST, 10.739), (x - 0.674, s * OUTPOST, 11.304), 0.079, 0.099, gray)
            d.box((center, s * OUTPOST, 10.718), (NOSE - SLIP, 0.231, 0.131), frame)
            # Graceful bends in the dedicated feeder under the third rail.
            d.line((-3.511, s * 1.223, 10.036), (3.669, s * 1.223, 10.139), 0.631, 0.044, coal, n=8)
            d.line((-3.595, s * 6.199, 9.917), (3.693, s * 6.169, 9.711), 0.77, 0.061, rubber, n=8)
        else:
            d.box((center, s * OUTPOST, 10.874), (NOSE - SLIP, 0.225, 0.338), frame)
            path = [(-3.651, s * 6.166, 9.815), (-0.003, s * 6.166, 9.031), (3.644, s * 6.166, 9.711)]
            for a, b in pairwise(path):
                d.bar(a, b, 0.137, 0.134, rubber)
            if d.lod == 2:
                d.bar((-3.648, s * 1.173, 10.11), (-0.037, s * 1.173, 9.496), 0.121, 0.105, coal)
                d.bar((-0.037, s * 1.173, 9.496), (3.66, s * 1.173, 10.092), 0.121, 0.105, coal)


def bullwheel_mount(d):
    """Fixed support for the driven drum and the return rope tensioner.

    Coordinates are relative to the pulley axis. Its positive Y side faces
    outboard. All moving parts are authored in skyline_drive.drive.
    """
    n = (16, 9, 6, 4)[d.lod]
    # The outgoing rope ends exactly at the start of the dynamic span.
    if d.lod == 3:
        d.rod((0.0, 0.0, 1.45), (4.85, 0.0, 1.45), 0.046, basalt, 4, caps=False)
    else:
        count = (20, 12, 7)[d.lod]
        path = (
            [(4.85, 0.0, 1.45)]
            + [(-1.45 * sin(pi * i / count), 0.0, 1.45 * cos(pi * i / count)) for i in range(count + 1)]
            + [(1.836, 0.0, -1.45)]
        )
        d.hose(path, 0.046, basalt, 7 if d.hero else 4, False)
    d.rod((0.0, -0.721, 0.0), (0.0, 0.847, 0.0), 0.142, cast, n)
    for s in (-1, 1):
        for end in (-1, 1):
            d.bar(
                (end * 0.828, s * 0.432, -1.918),
                (0.0, s * 0.389, 0.0),
                0.213,
                0.251,
                frame,
                0.022 if d.hero else 0.0,
                up=X,
                edge=gray,
            )
        d.rod((0.0, s * 0.304, 0.0), (0.0, s * 0.546, 0.0), 0.287, brushed, n, 0.032 if d.hero else 0.0, ALU)
        if d.lod >= 2:
            continue
        d.box((0.0, 0.432 * s, -1.835), (1.942, 0.327, 0.246), cast, 0.031 if d.hero else 0.0, bright)
        d.rod((0.0, s * 0.531, 0.0), (0.0, s * 0.623, 0.0), 0.209, coal, n)
        # Curved rim protector fitted along the channel on the return side.
        profile = [(-1.521, 0.302), (-1.398, 0.776), (-1.108, 1.125), (-0.773, 1.351)]
        for a, b in pairwise(profile):
            d.bar((a[0], 0.303 * s, a[1]), (b[0], 0.303 * s, b[1]), 0.162, 0.083, yellow, up=Y)
        for x, z in (profile[0], profile[-1]):
            d.bar((x, 0.301 * s, z), (x * 0.486, 0.371 * s, z * 0.022), 0.106, 0.108, cast)
        if not d.hero:
            continue
        for sign in (-1, 1):
            d.buckle((0.827 * sign, 0.609 * s, -1.814), scale(Y, s), 0.073, cast)
        d.rod((0.0, s * 0.623, 0.0), (0.0, s * 0.704, 0.0), 0.17, bronz, 12)
        d.rod((0.0, s * 0.701, 0.0), (0.0, s * 0.739, 0.0), 0.113, cast, 8)
        d.rod((0.0, s * 0.737, 0.0), (0.0, s * 0.759, 0.0), 0.084, alloy, 6)
        for j in range(6):
            a = tau * j / 6
            d.buckle((0.242 * cos(a), s * 0.55, 0.242 * sin(a)), scale(Y, s), 0.024, steel)
    # Outboard induction motor with ribbed casing and a weatherproof connector.
    d.rod((0.0, 0.644, 0.0), (0.0, 1.401, 0.0), 0.351, frame, n, 0.041 if d.hero else 0.0, brushed)
    if d.lod < 3:
        d.box((0.0, 1.121, -1.109), (0.511, 0.466, 1.714), gray, 0.031 if d.hero else 0.0, cast)
        d.rod((0.0, 1.386, 0.0), (0.0, 1.536, 0.0), 0.389, orange, n, 0.029 if d.hero else 0.0, hot)
        d.rod((0.0, 1.527, 0.0), (0.0, 1.566, 0.0), 0.271, cast, n)
    if d.near:
        d.box((0.0, 0.88, 0.329), (0.322, 0.417, 0.193), red, 0.036 if d.hero else 0.0, hot)
        d.rod((0.0, 0.582, 0.0), (0.0, 0.764, 0.0), 0.409, brushed, n, 0.036 if d.hero else 0.0, ALU)
        d.rod((0.0, 1.559, 0.0), (0.0, 1.587, 0.0), 0.198, coal, n)
        d.hose(
            [
                (0.0, 1.009, 0.407),
                (0.112, 1.002, 0.556),
                (0.341, 1.039, 0.723),
                (0.527, 1.311, 0.874),
                (1.052, 1.651, 1.881),
                (1.124, 1.863, 2.77),
            ],
            0.042,
            coal,
            7,
        )
        if d.hero:
            for j in range(12):
                with d.at(ORIGIN, rot_y(30.0 * j)):
                    d.box((0.353, 1.064, 0.0), (0.067, 0.553, 0.036), brushed)
            for i in range(-2, 3):
                d.mark((i * 0.065, 1.589, 0.0), X, Z, 0.023, 0.264, gray)
            d.box((-0.197, 1.029, 0.033), (0.397, 0.309, 0.251), cast, 0.031)
            d.hose(
                [
                    (0.0, 0.972, 0.423),
                    (-0.232, 1.161, 0.561),
                    (-0.613, 1.082, 0.334),
                    (-0.699, 0.931, -0.141),
                    (-0.12, 1.027, -0.692),
                    (-0.112, 1.029, -1.772),
                ],
                0.032,
                orange,
                7,
            )
    # Return sheave's take-up rail and tensioning winch.
    d.box((1.693, 0.0, -1.461), (0.619, 0.719, 0.476), red, 0.068 if d.hero else 0.0, hot)
    if d.lod < 3:
        d.box((1.173, 0.0, -1.84), (1.809, 1.224, 0.184), gray, 0.021 if d.hero else 0.0, steel)
        d.box((1.559, 0.0, -1.699), (0.912, 0.886, 0.202), cast)
    if d.near:
        for s in (-1, 1):
            d.rod((1.643, s * 0.309, -1.461), (1.643, s * 0.461, -1.461), 0.174, brushed, 10)
            d.bar((0.733, s * 0.455, -1.732), (1.629, s * 0.455, -1.446), 0.123, 0.164, yellow)
            if d.hero:
                d.rod((1.643, s * 0.46, -1.461), (1.643, s * 0.561, -1.461), 0.083, cast, 8)
                d.hose(
                    [
                        (0.16, 0.42 * s, -0.617),
                        (0.428, 0.562 * s, -0.768),
                        (0.834, 0.593 * s, -1.419),
                        (1.121, s * 0.519, -1.497),
                        (1.314, s * 0.256, -1.431),
                    ],
                    0.022,
                    coal,
                    6,
                )
        d.mark((2.009, 0.0, -1.461), NY, Z, 0.547, 0.273, frame, 0.037)
        diagonal(d, (2.021, 0.0, -1.461), NY, Z, 0.484, 0.237, 4)


def machine_deck(d):
    """Common beam under the return gear, clear of the stairway approaches."""
    d.solid((-4.781, 0.0, 6.072), (1.958, 12.663, 0.451), frame, 0.058, gray)
    if d.lod < 3:
        d.box((-4.733, 0.0, 6.315), (2.249, 12.711, 0.167), coral, 0.047 if d.hero else 0.0, orange)
        d.box((-4.733, 0.0, 5.859), (2.142, 12.691, 0.138), cast, 0.021 if d.hero else 0.0, brushed)
    for s in (-1, 1):
        with d.at(side(DRIVE, s), (X, scale(Y, s), Z)):
            bullwheel_mount(d)
        # Collision approximates the immobile envelope of the exposed machinery.
        d.collision(side(DRIVE, s), (2.881, 1.04, 2.906))
        d.collision((-4.85, s * (TRACK + 1.049), 8.118), (0.718, 1.074, 0.777))
        d.collision((-3.334, s * TRACK, 6.444), (0.946, 1.092, 0.895))
        for y in (INNER, OUTPOST):
            d.bar(
                (-3.714, s * y, 4.489),
                (-5.323, s * y, 6.051),
                0.257,
                0.332,
                cast,
                0.019 if d.hero else 0.0,
                edge=brushed,
            )
            if d.near:
                d.bar((-3.711, s * y, 7.991), (-5.378, s * y, 6.148), 0.23, 0.201, gray)
                d.rod((-5.392, s * y, 6.331), (-5.392, s * y, 11.204), 0.064, brushed, 8 if d.hero else 5)
                for z in (6.679, 9.483, 10.493):
                    d.rod((-5.392, s * y, z - 0.183), (-5.392, s * y, z + 0.183), 0.089, cast, 8)
                if d.hero:
                    for z in (6.541, 9.341, 10.341):
                        d.rod((-5.392, s * y, z - 0.044), (-5.392, s * y, z + 0.041), 0.108, orange, 9)
        if not d.near:
            continue
        p = (-5.771, s * 2.844, 6.063)
        d.mark(p, Y, Z, 3.346, 0.307, petrol, 0.027)
        d.mark(move(p, NX, 0.011), Y, Z, 2.983, 0.184, yellow, 0.034)
        diagonal(d, move(p, NX, 0.019), Y, Z, 2.838, 0.184, 16, coal)
        if d.hero:
            p = (-4.779, s * TRACK, 5.778)
            d.mark(p, NY, X, 2.473, 0.277, rubber, 0.051)
            d.mark(move(p, NZ, 0.008), NY, X, 2.389, 0.166, pearl, 0.069)
            for j in range(5):
                d.mark(move(move(p, NZ, 0.013), Y, (j - 2) * 0.503), NY, X, 0.061, 0.192, cast)
            d.rod((-5.897, s * 4.881, 6.098), (-5.584, s * 4.881, 6.098), 0.147, basalt, 12)
            d.rod((-5.919, s * 4.881, 6.098), (-5.881, s * 4.881, 6.098), 0.103, warm, 12)
            d.line((-5.711, s * 1.874, 6.023), (-5.751, s * 4.523, 6.081), 0.58, 0.039, coal, n=8)
            d.line((-5.721, s * 2.427, 6.011), (-5.759, s * 3.989, 6.051), 0.584, 0.033, cast, n=8)
            for i in range(8):
                y = s * (0.242 + i * 0.824)
                d.buckle((-5.779, y, 6.211), NX, 0.033, bright)
                d.buckle((-5.779, y, 5.91), NX, 0.029, brushed)
    if d.hero:
        d.box((-3.585, 0.0, 6.15), (0.298, 1.989, 0.533), brushed, 0.046)
        d.mark((-3.427, 0.0, 6.181), NY, Z, 1.846, 0.396, petrol, 0.071)
        d.stamp((-3.417, 0.0, 6.195), X, "SL 360", 0.21, ivory, width=0.732, spacing=0.274, slant=0.103)


def works(d):
    wing(d)
    logo_board(d, True)
    logo_board(d, False)
    arches(d)
    machine_deck(d)
