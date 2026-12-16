"""Platform wayfinding, boarding devices and storm recovery supplies."""

from drydock import (
    NX,
    NY,
    X,
    Y,
    Z,
    bright,
    corner_rect,
    graph,
    iron,
    move,
    rot_z,
    scale,
    seal,
    steel,
    unit,
)
from skyline_detail import (
    ash,
    badge,
    basalt,
    brushed,
    canvas,
    ceramic,
    coal,
    cold,
    coral,
    frame,
    gray,
    inked,
    ivory,
    line,
    loden,
    mustard,
    orange,
    pearl,
    petrol,
    plate,
    red,
    route,
    rubber,
    scar,
    teal,
    walk,
    warm,
    weather_chips,
    yellow,
)
from skyline_drive import alloy, cast, ironoxide
from skyline_stage import D

HANG = -5.035
H = 5.141
SIGN = 3.685
PCARD = 1.493
ONE = 6.019
PACKAGE = 2.312


def suspended(d, y):
    # All three approaches use the same keyboard hint. The rear face points
    # to the downhill exit, visible from the platform after disembarking.
    center = y == 0.0
    w = 2.061 if center else 1.65
    h = 0.716 if center else 0.62
    p = (HANG, y, H)
    d.collision(p, (0.183, w, h))
    if d.lod == 3:
        d.box(p, (0.183, w, h), petrol)
        return
    d.prism(p, Y, Z, corner_rect(0.5 * w, 0.5 * h, 0.088), 0.165, frame, 0.024 if d.hero else 0.0, steel)
    d.mark(move(p, NX, 0.089), Y, Z, w - 0.066, h - 0.058, teal, 0.052)
    d.mark(move(p, NX, 0.094), Y, Z, w - 0.111, h - 0.103, petrol, 0.045)
    d.mark(move(p, X, 0.09), NY, Z, w - 0.081, h - 0.078, frame, 0.045)
    for s in (-1, 1):
        cy = y + s * w * 0.356
        d.bar((HANG, cy, H + 0.5 * h - 0.03), (HANG, cy, 5.859), 0.073, 0.093, cast, up=X)
        if d.hero:
            d.box((HANG, cy, H + 0.5 * h + 0.042), (0.157, 0.162, 0.109), gray, 0.017, bright)
            d.box((HANG, cy, 5.798), (0.227, 0.21, 0.103), basalt, 0.019, cast)
            d.screw((HANG - 0.089, cy, H + 0.5 * h + 0.035), NX, 0.03, alloy)
    if not d.near:
        d.mark((HANG - 0.103, y, H), Y, Z, w * 0.66, h * 0.223, inked, 0.027)
        return
    key = (HANG - 0.102, y - 0.304 * w, H)
    side = w * 0.195
    d.mark(key, Y, Z, side, side, yellow, 0.054)
    d.mark(move(key, NX, 0.006), Y, Z, side - 0.041, side - 0.041, warm, 0.043)
    d.stamp(move(key, NX, 0.014), NX, "E", side * 0.71, coal, width=0.791)
    d.stamp((HANG - 0.113, y + 0.124 * w, H), NX, "BOARD", w * 0.136, inked, slant=0.069, width=0.667)
    d.stamp((HANG + 0.106, y, H), X, "EXIT", h * 0.495, ivory, spacing=0.207, slant=0.106)
    if not d.hero:
        return
    for s in (-1, 1):
        d.mark((HANG + 0.105, y + s * w * 0.347, H), NY, Z, 0.196, 0.059, ivory)
        d.mark((HANG - 0.103, y + s * (w * 0.5 - 0.035), H), Y, Z, 0.023, h * 0.537, line)
        d.mark((HANG, y + s * 0.276 * w, H - h * 0.5 - 0.009), NY, X, 0.447, 0.092, pearl, 0.024)
        d.screw((HANG + 0.088, y + s * (w * 0.5 - 0.038), H), X, 0.025, steel)


def express(d):
    """Fixed route plaque above the open forward passage."""
    at = (SIGN, 0.0, 5.081)
    d.collision(at, (0.209, 2.067, 0.909))
    if d.lod >= 2:
        d.box(at, (0.179, 2.066, 0.802), teal)
        return
    d.prism(at, Y, Z, corner_rect(1.047, 0.451, 0.067), 0.201, brushed, 0.039 if d.hero else 0.0, alloy)
    p = move(at, NX, 0.11)
    d.mark(p, Y, Z, 1.973, 0.79, petrol, 0.049)
    d.mark(move(p, NX, 0.008), Y, Z, 1.887, 0.723, route, 0.043)
    d.mark(move(move(p, NX, 0.013), Z, -0.138), Y, Z, 1.421, 0.032, line)
    for s in (-1, 1):
        d.mark(move(move(move(p, NX, 0.017), Z, -0.138), Y, s * 0.701), Y, Z, 0.084, 0.144, cold, 0.019)
    d.stamp(move(move(move(p, NX, 0.019), Z, 0.149), Y, -0.34), NX, "EXPRESS", 0.162, inked, slant=0.098)
    d.stamp(move(move(move(p, NX, 0.019), Z, 0.15), Y, 0.571), NX, "36 M/S", 0.119, warm, slant=0.103)
    if d.hero:
        d.mark(move(move(p, NX, 0.013), Y, 0.222), Y, Z, 0.012, 0.473, teal)
        for i in range(-2, 3):
            d.mark(move(move(move(p, NX, 0.021), Z, -0.138), Y, i * 0.221), Y, Z, 0.039, 0.061, line)
        for s in (-1, 1):
            d.screw((SIGN - 0.105, s * 0.999, 5.046), NX, 0.019, brushed)
            d.mark((SIGN + 0.109, s * 0.683, 5.041), NY, Z, 0.328, 0.084, ivory)
        d.mark((SIGN + 0.111, 0.0, 5.079), NY, Z, 1.213, 0.668, coral, 0.104)
        badge(d, (SIGN + 0.117, 0.0, 5.066), NY, Z, 0.452, ivory)
        d.box((SIGN - 0.066, 0.0, 4.573), (0.411, 2.041, 0.124), cast, 0.033, alloy)
        d.mark((SIGN - 0.128, 0.0, 4.502), NY, X, 1.76, 0.141, pearl, 0.041)
    for s in (-1, 1):
        # Directional speaker and bracket bolted to the forward posts.
        y = s * 1.117
        d.box((SIGN, y, 5.948), (0.391, 0.356, 0.226), frame, 0.017 if d.hero else 0.0, cast)
        n = unit((-1.0, -s * 0.3, -0.48))
        d.lathe(
            (SIGN - 0.234, y, 5.943),
            n,
            [(-0.099, 0.089), (0.101, 0.107), (0.287, 0.225), (0.292, 0.186), (0.194, 0.098)],
            ash,
            12 if d.hero else 6,
            [frame, ash, brushed, petrol],
            (frame, coal),
        )
        if d.hero:
            d.rod((SIGN - 0.309, y, 5.922), move((SIGN - 0.234, y, 5.943), n, 0.236), 0.041, steel, 8)
            d.hose(
                [
                    (SIGN + 0.209, y, 6.11),
                    (SIGN + 0.261, y, 5.777),
                    (SIGN + 0.192, y, 5.286),
                    (SIGN + 0.089, y - 0.261 * s, 5.123),
                ],
                0.023,
                seal,
                6,
            )


def reader(d, center, s):
    """A short pedestal leaves the full cabin portal free."""
    y = s * (1.171 if center else 4.536)
    with d.at((-PCARD, y, D), rot_z((1.0 if center else -1.0) * s * 26.0)):
        d.collision((0.0, 0.0, 0.71), (0.324, 0.338, 1.42))
        if d.lod >= 2:
            if d.lod == 2:
                d.box((0.0, 0.0, 0.696), (0.222, 0.222, 1.392), coral)
            return
        d.box((0.0, 0.0, 0.599), (0.201, 0.239, 1.2), coral, 0.037 if d.hero else 0.0, orange)
        d.box((0.0, 0.0, 0.068), (0.311, 0.329, 0.127), basalt, 0.019 if d.hero else 0.0)
        d.box((0.0, 0.0, 1.193), (0.317, 0.322, 0.484), frame, 0.037 if d.hero else 0.0, ash)
        d.mark((-0.162, 0.0, 1.241), Y, Z, 0.271, 0.293, coal, 0.041)
        d.mark((-0.167, 0.0, 1.253), Y, Z, 0.218, 0.221, warm, 0.038)
        d.stamp((-0.172, 0.0, 1.256), NX, "E", 0.137, coal, width=0.81)
        d.mark((-0.163, 0.0, 1.034), Y, Z, 0.211, 0.041, walk, 0.014)
        if not d.hero:
            return
        d.mark((-0.105, 0.0, 0.455), Y, Z, 0.124, 0.502, red, 0.043)
        d.mark((-0.109, 0.0, 0.47), Y, Z, 0.067, 0.386, gray, 0.011)
        d.mark((-0.104, 0.0, 0.824), Y, Z, 0.171, 0.089, orange, 0.021)
        d.stamp((-0.108, 0.0, 0.826), NX, "BOARD", 0.034, ivory, width=0.708)
        d.mark((0.164, 0.0, 1.166), NY, Z, 0.238, 0.276, petrol, 0.043)
        badge(d, (0.167, 0.0, 1.161), NY, Z, 0.101, teal)
        for side in (-1, 1):
            d.mark((0.0, side * 0.164, 1.172), scale(X, side), Z, 0.149, 0.158, rubber, 0.021)
            d.mark((0.0, side * 0.168, 1.172), scale(X, side), Z, 0.084, 0.099, line, 0.021)
            for z in (0.209, 0.875):
                d.buckle((0.0, side * 0.121, z), scale(Y, side), 0.019, alloy)
            for i in range(3):
                d.mark((side * 0.063, (i - 1) * 0.059, 1.438), Y, X, 0.021, 0.073, iron, 0.006)
        weather_chips(d, (-0.111, 0.0, 0.364), Y, Z, 0.172, 0.475, 12, ironoxide, 0.027)


def rolls(d):
    """Molded canvas rack on the dry side of the rescue lockers."""
    if not d.hero:
        return
    for i, mat in enumerate((orange, mustard, teal)):
        y = (i - 1) * 0.313
        d.rod((-0.186, y, 1.978), (0.174, y, 1.978), 0.142, mat, 12, 0.022, mat.shade(1.13))
        d.rod((-0.193, y, 1.978), (-0.183, y, 1.978), 0.084, mat.shade(0.72), 12)
        d.rod((-0.201, y, 1.978), (-0.191, y, 1.978), 0.043, coal, 10)
        for x in (-0.079, 0.088):
            d.rod((x - 0.027, y, 1.978), (x + 0.027, y, 1.978), 0.146, canvas, 12)
            d.box((x, y, 2.127), (0.083, 0.136, 0.047), graph, 0.009, steel)
    d.bar((-0.207, -0.467, 1.884), (-0.207, 0.467, 1.884), 0.066, 0.07, brushed)


def map_panel(d):
    # Laminated service map. An asymmetric coastline, bathymetry contour and
    # paired station dots are printed by hand, independent of the match layout.
    d.mark((-0.276, 0.0, 1.249), Y, Z, 0.991, 0.996, petrol, 0.065)
    d.mark((-0.279, 0.0, 1.243), Y, Z, 0.956, 0.916, teal, 0.042)
    if not d.hero:
        d.mark((-0.283, 0.0, 1.188), Y, Z, 0.646, 0.028, ivory)
        return
    d.mark((-0.286, 0.0, 1.583), Y, Z, 0.837, 0.149, loden, 0.019)
    d.stamp((-0.289, 0.0, 1.588), NX, "SKYLINE", 0.098, inked, width=0.722, slant=0.119)
    d.mark((-0.285, 0.0, 0.929), Y, Z, 0.862, 0.114, petrol, 0.027)
    d.stamp((-0.291, 0.0, 0.928), NX, "SPACE  JUMP", 0.048, inked, width=0.641, spacing=0.211)
    for j in range(6):
        d.mark((-0.282, 0.0, 1.045 + j * 0.072), Y, Z, 0.799, 0.005, line)
    for j in range(9):
        d.mark((-0.282, (j - 4) * 0.091, 1.226), Y, Z, 0.005, 0.433, line)
    path = [
        (-0.421, -0.199),
        (-0.393, 0.017),
        (-0.271, 0.056),
        (-0.221, 0.015),
        (-0.143, 0.107),
        (-0.053, 0.052),
        (0.086, 0.163),
        (0.154, 0.127),
        (0.242, 0.148),
        (0.312, 0.083),
        (0.427, 0.124),
        (0.427, -0.193),
    ]
    for h, mat, k in ((1.0, ceramic, 0.0), (0.938, ash, 0.016), (0.821, brushed, 0.037), (0.717, frame, 0.058)):
        d.plate((-0.289 - k * 0.18, 0.0, 1.237 - k), Y, Z, [(a, b * h) for a, b in path], mat, True)
    p = (-0.303, -0.327, 1.173)
    q = (-0.303, 0.339, 1.342)
    d.bar(p, q, 0.009, 0.027, yellow)
    for r in (p, q):
        d.rod(move(r, X, 0.004), move(r, NX, 0.013), 0.041, petrol, 10)
        d.rod(move(r, NX, 0.011), move(r, NX, 0.016), 0.021, warm, 10)
    d.mark((-0.279, 0.0, 0.596), Y, Z, 0.944, 0.161, frame, 0.013)
    d.stamp((-0.284, 0.0, 0.596), NX, "ISLAND EXPRESS", 0.068, ivory, width=0.658, spacing=0.26)


def emergency(d):
    d.mark((-0.276, 0.0, 1.407), Y, Z, 0.906, 0.598, coral, 0.062)
    d.mark((-0.281, 0.0, 1.404), Y, Z, 0.277, 0.411, ivory, 0.027)
    d.mark((-0.284, 0.0, 1.403), Y, Z, 0.47, 0.196, ivory, 0.027)
    if not d.hero:
        return
    d.mark((-0.278, 0.0, 0.893), Y, Z, 0.877, 0.231, petrol, 0.019)
    d.stamp((-0.285, 0.0, 0.895), NX, "RESCUE", 0.133, ivory, slant=0.101, width=0.735)
    for y in (-0.344, 0.344):
        d.rod((-0.272, y, 0.448), (-0.273, y, 0.649), 0.041, coal, 7)
        d.rod((-0.301, y, 0.512), (-0.301, y, 0.579), 0.016, steel, 6)
    d.mark((-0.283, 0.0, 0.576), Y, Z, 0.292, 0.081, warm, 0.016)
    d.stamp((-0.288, 0.0, 0.578), NX, "LIFT", 0.05, coal, width=0.72)


def cabinet(d, s):
    with d.at((-2.287, s * 6.124, D), rot_z(s * 90.0)):
        d.collision((0.0, 0.0, 0.944), (0.539, 1.204, 1.888))
        d.box((0.0, 0.0, 0.953), (0.508, 1.182, 1.873), ceramic, 0.037 if d.hero else 0.0, ivory)
        if d.lod == 3:
            return
        d.box((0.0, 0.0, 0.129), (0.543, 1.199, 0.258), basalt)
        d.mark((-0.261, 0.0, 1.032), Y, Z, 1.061, 1.526, orange if s < 0 else frame, 0.043)
        if not d.near:
            return
        d.box((0.0, 0.0, 1.856), (0.552, 1.211, 0.117), frame, 0.024 if d.hero else 0.0, brushed)
        if s > 0:
            map_panel(d)
        else:
            emergency(d)
            rolls(d)
        if not d.hero:
            return
        for sign in (-1, 1):
            d.mark((0.0, 0.599 * sign, 1.532), scale(X, sign), Z, 0.339, 0.349, gray, 0.036)
            for i in range(6):
                d.mark((0.0, 0.604 * sign, 1.413 + i * 0.046), scale(X, sign), Z, 0.269, 0.014, coal)
            d.mark((0.0, 0.602 * sign, 0.56), scale(X, sign), Z, 0.373, 0.29, orange, 0.044)
            badge(d, (0.0, 0.607 * sign, 0.568), scale(X, sign), Z, 0.154, ivory)
            for z in (0.347, 1.731):
                d.screw((-0.259, sign * 0.537, z), NX, 0.019, alloy)
            d.buckle((-0.232, sign * 0.597, 0.826), scale(Y, sign), 0.029, brushed)
        d.mark((0.258, 0.0, 1.229), NY, Z, 0.917, 1.043, ash, 0.044)
        d.mark((0.264, 0.0, 1.317), NY, Z, 0.657, 0.671, red, 0.041)
        badge(d, (0.269, 0.0, 1.312), NY, Z, 0.251, ivory)
        d.stamp((0.273, 0.0, 1.089), X, "TRANSIT", 0.071, ivory, width=0.679)
        weather_chips(d, (-0.266, 0.0, 0.338), Y, Z, 0.941, 0.116, 14, scar, 0.044)


def baggage(d, s):
    """Two weatherproof roof-rack trunks, tops available for loot."""
    with d.at((PACKAGE, s * ONE, D), rot_z(s * 90.0)):
        tint = orange if s > 0 else teal
        d.collision((0.0, 0.0, 0.367), (0.512, 1.379, 0.734))
        d.box((0.0, 0.0, 0.361), (0.49, 1.367, 0.664), frame, 0.047 if d.hero else 0.0, steel)
        if d.lod < 3:
            d.box((0.0, 0.0, 0.659), (0.509, 1.375, 0.15), tint, 0.021 if d.hero else 0.0, gray)
        d.drop(0.0, 0.0, 0.734)
        if not d.near:
            return
        d.mark((-0.251, 0.0, 0.345), Y, Z, 1.247, 0.392, petrol, 0.021)
        d.mark((-0.255, 0.0, 0.352), Y, Z, 0.48, 0.176, tint, 0.029)
        d.mark((0.253, 0.0, 0.374), NY, Z, 0.946, 0.311, basalt, 0.041)
        d.stamp((-0.263, 0.0, 0.35), NX, "CARGO", 0.093, ivory, width=0.65, slant=0.103)
        for sign in (-1, 1):
            y = sign * 0.524
            d.box((0.0, y, 0.371), (0.523, 0.074, 0.701), cast, 0.017 if d.hero else 0.0, alloy)
            d.box((-0.254, y, 0.551), (0.051, 0.121, 0.169), iron, 0.014 if d.hero else 0.0, steel)
            if d.hero:
                d.mark((-0.283, y, 0.56), Y, Z, 0.063, 0.071, yellow, 0.016)
                d.mark((-0.258, sign * 0.414, 0.37), Y, Z, 0.043, 0.382, brushed)
                d.mark((0.0, sign * 0.688, 0.394), scale(X, sign), Z, 0.359, 0.213, iron, 0.033)
                d.bar((-0.107, 0.718 * sign, 0.427), (0.107, 0.718 * sign, 0.427), 0.044, 0.051, brushed)
                d.rod((-0.176, sign * 0.596, 0.017), (-0.176, sign * 0.596, 0.094), 0.071, seal, 8)
                d.rod((0.176, sign * 0.596, 0.017), (0.176, sign * 0.596, 0.094), 0.071, seal, 8)
        if d.hero:
            weather_chips(d, (-0.259, 0.0, 0.233), Y, Z, 0.945, 0.093, 11, cast, 0.018)
            d.mark((0.0, 0.0, 0.736), Y, X, 0.749, 0.339, tint.shade(0.826), 0.057)
            d.logo((0.0, 0.0, 0.741), Y, X, 0.19, ivory)
            for s1 in (-1, 1):
                d.buckle((-0.261, s1 * 0.321, 0.344), NX, 0.018, plate)


def equipment(d):
    for y in (0.0, -5.193, 5.193):
        suspended(d, y)
    express(d)
    d.drop(2.506, -0.227, D)
    d.drop(-2.486, 0.248, D)
    for sign in (-1, 1):
        reader(d, True, sign)
        reader(d, False, sign)
        cabinet(d, sign)
        baggage(d, sign)
