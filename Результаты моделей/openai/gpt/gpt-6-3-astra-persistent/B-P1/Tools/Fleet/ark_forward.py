"""KESTREL 03, the cross-passage and the pressure hatch before the flight deck.

The approach to the ramp stays clear to both shoulders for two pilots. The
side returns hide the first stride in the transverse aisle from the jump eye.
"""

from math import sqrt

import numpy as np
from drydock import (
    NX,
    NY,
    ORIGIN,
    P,
    X,
    Y,
    Z,
    alloy,
    amber,
    black,
    bone,
    coord,
    corner_rect,
    cross,
    graph,
    ink,
    iron,
    light,
    mix,
    move,
    ochre,
    opaque,
    orange,
    petrol,
    scale,
    seal,
    shadow,
    steel,
)

inner = P("415157", 0.449, 0.518, tex=4, freq=1.28)
structure = P("526367", 0.417, 0.633, tex=4, freq=1.013)
bluepaint = P("29444b", 0.48, 0.357, tex=4, freq=0.889)
metal = P("889394", 0.392, 0.736, tex=4, freq=1.18)
rub_strip = P("2b3030", 0.731, 0.103, tex=7, freq=2.14)
dark = P("1d272d", 0.52, 0.451, tex=4, freq=1.429)
grated = P("47575a", 0.612, 0.484, tex=7, freq=1.596)
wet = P("45555b", 0.191, 0.558, tex=4, freq=1.086)
clear = P("5d7077", 0.129, 0.731, tex=5)
strap = P("da5427", 0.662, 0.123, tex=3, freq=2.111)
corroded = P("7e624b", 0.681, 0.402, tex=4, freq=2.714)
gold = P("e89f2c", 0.36, 0.391, tex=4, freq=1.489)
frost = light("bfd9f3", 2.5)
aqua = light("68f8e4", 2.6)
pilot = light("a3eaf0", 1.58)
sodium = light("ff691e", 3.1)
glass_white = light("d3f0e2", 1.2)
halo = light("ffc477", 1.423)

THROAT = 1.146
RETURN = 6.602
BACK = 8.242
CLEAR = 2.534
DOOR = 8.953


def reflect(s):
    return X, scale(Y, s), Z


def brush(d, p, u, v, w, h, n, size=0.039):
    """Thin runs where the enamel has been polished away."""
    for _ in range(n):
        pos = coord(p, u, w * d.rng.uniform(-0.476, 0.476), v, h * d.rng.uniform(-0.465, 0.465))
        t = d.rng.uniform(0.276, 1.128) * size
        r = min(t * d.rng.uniform(0.037, 0.24), 0.32 * h)
        c = d.rng.choice((metal, iron, corroded, seal, alloy, dark))
        d.plate(
            pos,
            u,
            v,
            [(-0.516 * t, 0.08 * r), (0.168 * t, 0.622 * r), (0.423 * t, -0.124 * r), (0.082 * t, -0.293 * r)],
            c,
        )


def square_rivet(d, p, u, v, r=0.018):
    # Flush dark washer, worn cap and index mark.
    normal = scale(cross(u, v), -1.0)
    d.mark(p, u, v, r * 2.41, r * 2.41, dark, r * 0.673)
    d.mark(move(p, normal, 0.002), u, v, r * 1.63, r * 1.63, metal, r * 0.477)
    d.mark(move(p, normal, 0.0034), u, v, r * 0.96, r * 0.181, graph)


def arch(d, x, w, h, corner, thick, depth, coat, edge=metal, bevel=0.0):
    """Mitred extruded jambs with no sill across the running path."""
    gap = thick * (sqrt(2.0) - 1.0)
    a = [(w, -0.003), (w, h - corner), (w - corner, h), (0.0, h)]
    b = [(w + thick, -0.003), (w + thick, h - corner + gap), (w - corner + gap, h + thick), (0.0, h + thick)]
    for s in (-1, 1):
        with d.at((x, 0.0, 0.0), reflect(s)):
            for i in range(3):
                d.prism(ORIGIN, Y, Z, [a[i], b[i], b[i + 1], a[i + 1]], depth, coat, bevel, edge)


def opening(d):
    # The closing pistons have retracted inside the cargo-side rib.
    arch(d, 4.421, 1.187, 2.553, 0.254, 0.156, 0.357, iron, structure)
    arch(d, 4.191, 1.151, 2.504, 0.233, 0.081, 0.164, dark, metal, 0.012)
    arch(d, 4.105, 1.169, 2.519, 0.233, 0.031, 0.042, metal, steel, 0.006)
    arch(d, 4.073, 1.148, 2.488, 0.231, 0.021, 0.054, graph)
    d.box((4.409, 0.0, 2.681), (0.289, 2.278, 0.167), structure, 0.013, metal)
    d.box((4.19, 0.0, 2.625), (0.197, 1.894, 0.13), bluepaint, 0.018, alloy)
    d.mark((4.087, 0.0, 2.633), Y, Z, 1.681, 0.081, seal, 0.029)
    d.mark((4.083, 0.0, 2.638), Y, Z, 1.113, 0.029, gold, 0.006)
    d.box((4.501, 0.0, 0.006), (0.129, 2.295, 0.022), metal, 0.004, iron)
    d.mark((4.503, 0.0, 0.019), Y, X, 2.189, 0.071, grated, 0.012)
    for s in (-1, 1):
        with d.at(ORIGIN, reflect(s)):
            d.box((4.604, 1.226, 1.209), (0.206, 0.117, 2.433), bluepaint, 0.012, iron)
            d.box((4.276, 1.169, 0.144), (0.411, 0.101, 0.26), metal, 0.016, iron)
            d.mark((4.079, 0.762, 2.629), Y, Z, 0.209, 0.029, pilot)
            d.bar((4.035, 1.167, 2.307), (4.035, 1.001, 2.492), 0.043, 0.061, structure, up=X)
            d.bar((4.004, 1.174, 2.297), (4.004, 1.02, 2.478), 0.017, 0.014, sodium, up=X)
            d.rod((4.592, 1.192, 0.23), (4.592, 1.192, 2.273), 0.032, steel, 8)
            for i, z in enumerate((0.39, 1.244, 2.12)):
                d.box((4.136, 1.219, z), (0.136, 0.129, 0.15), structure, 0.014, steel)
                d.buckle((4.063, 1.221, z), NX, 0.03, metal)
                d.box((4.563, 1.21, z), (0.122, 0.124, 0.103), iron, 0.009, metal)
                if i < 2:
                    d.box((4.082, 1.167, z + 0.427), (0.046, 0.048, 0.501), seal)
                    d.mark((4.054, 1.167, z + 0.427), Y, Z, 0.024, 0.414, pilot, 0.008)
            for i in range(4):
                z = 0.567 + 0.448 * i
                d.mark((4.341, 1.183, z), NX, Z, 0.15, 0.071, amber if i != 2 else orange, 0.016)
                d.mark((4.342, 1.179, z), NX, Z, 0.056, 0.073, dark)
            d.mark((4.053, 1.197, 0.237), Y, Z, 0.061, 0.092, sodium, 0.011)


def spine(d):
    # Floor and ceiling overlap the original bulkhead by 18 mm.
    d.box((6.863, 0.0, -0.06), (4.783, 2.654, 0.111), dark)
    d.box((6.527, 0.0, 2.674), (4.354, 2.817, 0.164), inner)
    d.box((8.964, 0.0, 2.585), (0.623, 2.581, 0.143), structure)
    d.box((9.226, 0.0, 1.243), (0.098, 2.611, 2.574), inner)
    for s in (-1, 1):
        with d.at(ORIGIN, reflect(s)):
            # Full-height side return and the two recessed cross-aisle doors.
            d.box((5.514, 1.352, 1.297), (2.176, 0.181, 2.678), inner)
            d.box((6.553, 1.838, 1.194), (0.098, 1.11, 2.407), graph)
            d.box((8.292, 1.746, 1.219), (0.102, 0.943, 2.247), graph)
            d.box((8.292, 1.671, 0.054), (0.102, 0.896, 0.119), graph)
            d.box((8.734, 1.297, 1.267), (0.988, 0.144, 2.582), bluepaint)
            # Follow the decreasing radius of the outer hull at foot level.
            sole = [(6.498, 2.389), (7.331, 2.347), (8.355, 2.105)]
            outline = [(6.498, 1.174), *((x, y + 0.021) for x, y in sole), (8.355, 1.174)]
            d.prism((0.0, 0.0, -0.007), X, Y, outline, 0.013, dark)
            d.prism((0.0, 0.0, 2.386), X, Y, outline, 0.144, iron)
            d.box((7.423, 2.383, 1.379), (1.786, 0.126, 2.153), inner)
            d.loft(
                [[(x, y, -0.004), (x, y + 0.026, -0.004), (x, 2.398, 0.361), (x, 2.312, 0.361)] for x, y in sole],
                iron,
                caps=(structure, metal),
            )
            d.box((8.283, 2.242, 1.253), (0.103, 0.331, 2.103), iron)
            d.box((7.429, 1.268, 2.458), (1.847, 0.127, 0.319), structure)
            d.box((7.411, 1.603, 2.451), (1.772, 0.691, 0.143), inner)
    for x in (4.698, 5.576, 6.525, 8.314):
        arch(d, x, 1.148, 2.418, 0.192, 0.118, 0.123, structure, metal)
        arch(d, x - 0.051, 1.158, 2.431, 0.194, 0.027, 0.057, metal)
        d.box((x, 0.0, 2.548), (0.137, 2.312, 0.129), graph)
    # Live guide lamps line the crossing behind the darker collar.
    for s in (-1, 1):
        with d.at(ORIGIN, reflect(s)):
            for x in (4.698, 5.576, 6.525, 8.314):
                for z in (0.264, 2.081):
                    d.box((x, 1.172, z), (0.174, 0.089, 0.092), graph, 0.011, metal)
                    d.mark((x, 1.122, z), NX, Z, 0.102, 0.049, sodium if z < 0.5 else aqua, 0.012)
                for z in (0.47, 1.63):
                    d.mark((x - 0.067, 1.204, z), Y, Z, 0.068, 0.12, dark, 0.018)
                    d.mark((x - 0.071, 1.204, z), Y, Z, 0.051, 0.041, amber, 0.008)


def deck_plates(d):
    n = 8
    width = (9.136 - 4.577) / n
    for i in range(n):
        x = 4.577 + (i + 0.5) * width
        for s in (-1, 1):
            with d.at((x, 0.0, 0.0), reflect(s)):
                # The narrow shadow between plates exposes the darker base pan.
                d.box((0.0, 0.619, -0.009), (width - 0.009, 1.226, 0.022), structure if i % 2 else inner)
                for y, w in ((0.481, 0.193), (0.717, 0.136)):
                    d.mark((0.0, y, 0.003), X, NY, width - 0.058, w, grated, 0.016)
                    for j in range(4):
                        d.mark(((j - 1.5) * 0.11, y, 0.004), X, NY, 0.021, w - 0.022, dark)
                d.mark((0.0, 0.857, 0.004), X, NY, width - 0.014, 0.045, ochre)
                d.mark((0.0, 1.031, 0.003), X, NY, width - 0.044, 0.174, dark, 0.012)
                for k in range(7):
                    d.mark(((k - 3) * 0.068, 1.031, 0.005), X, NY, 0.029, 0.119, alloy)
                if i in (0, 3, 5, 7):
                    d.mark((0.0, 1.034, 0.007), X, NY, 0.203, 0.033, sodium)
                for x0 in (-0.216, 0.216):
                    d.mark((x0, 0.105, 0.004), X, NY, 0.038, 0.038, iron, 0.008)
                    d.mark((x0, 0.105, 0.006), X, NY, 0.012, 0.021, steel)
                brush(d, (0.0, 0.852, 0.006), X, NY, 0.5, 0.039, 4, 0.059)
                brush(d, (0.0, 0.241, 0.007), X, NY, 0.444, 0.169, 2, 0.043)
                # Thin wet film runs along the existing deck drainage ridges.
                if (i + s) % 3:
                    t = 0.067 + 0.089 * d.rng.random()
                    d.plate(
                        (0.0, 0.283, 0.004),
                        X,
                        NY,
                        [
                            (-0.262, 0.0),
                            (-0.239, 0.109),
                            (-0.067, 0.111),
                            (0.009, 0.058),
                            (0.171, 0.104),
                            (0.26, 0.093),
                            (0.247, -0.021),
                            (0.121, -0.04),
                            (-0.071, -t),
                            (-0.204, -0.051),
                        ],
                        wet,
                        True,
                    )
                    d.mark((0.177, 0.39, 0.006), X, NY, 0.139, 0.009, clear, 0.003)
    # Direction of travel towards the ramp, repeated at the merge.
    for x in (5.161, 6.035, 7.44):
        for s in (-1, 1):
            with d.at(ORIGIN, reflect(s)):
                a = (x - 0.099, 0.017, 0.009)
                b = (x + 0.049, 0.337, 0.009)
                d.bar(a, b, 0.053, 0.004, amber if x < 6.2 else bone)
    for s in (-1, 1):
        with d.at(ORIGIN, reflect(s)):
            d.mark((7.41, 1.64, 0.006), X, NY, 1.339, 0.728, grated, 0.063)
            for i in range(6):
                d.mark((7.421 + (i - 2.5) * 0.219, 1.66, 0.008), X, NY, 0.018, 0.647, graph)
            d.mark((7.382, 1.191, 0.007), X, NY, 1.371, 0.053, steel)
            d.mark((7.401, 1.192, 0.011), X, NY, 0.691, 0.028, gold)
            d.mark((7.37, 1.643, 0.014), X, NY, 0.41, 0.068, bone)
            d.mark((7.37, 1.643, 0.015), X, NY, 0.084, 0.331, bone)


def ceiling(d):
    # The central cable tray follows the narrowing shell ahead of the crossing.
    d.box((6.588, 0.0, 2.553), (4.217, 0.313, 0.144), dark, 0.022, iron)
    for x in (4.698, 5.576, 6.525, 8.314):
        d.box((x, 0.0, 2.418), (0.156, 0.266, 0.073), iron, 0.011, metal)
        d.mark((x, 0.0, 2.377), X, Y, 0.097, 0.238, orange, 0.018)
    for s in (-1, 1):
        with d.at(ORIGIN, reflect(s)):
            for y, z, r, coat in (
                (0.233, 2.514, 0.039, metal),
                (0.718, 2.512, 0.041, iron),
                (0.822, 2.483, 0.027, orange),
                (1.077, 2.397, 0.047, dark),
            ):
                d.rod((4.521, y, z), (8.731, y, z), r, coat, 7)
                for x in (4.901, 5.944, 7.446):
                    d.rod((x - 0.033, y, z), (x + 0.037, y, z), r + 0.011, graph if coat == metal else metal, 7)
            # Diffused lamps converge at the pressure seal.
            for j, (x, w) in enumerate(((5.142, 0.622), (6.042, 0.658), (6.982, 0.473), (7.816, 0.541), (8.641, 0.33))):
                d.box((x, 0.467, 2.502), (w, 0.297, 0.127), iron)
                d.mark((x, 0.467, 2.436), X, Y, w - 0.047, 0.257, seal, 0.049)
                d.mark((x, 0.467, 2.431), X, Y, w - 0.099, 0.128, glass_white if j not in (2, 4) else frost, 0.023)
                for t in (-1, 1):
                    d.mark((x + w * t * 0.226, 0.467, 2.428), X, Y, 0.021, 0.162, dark)
                d.mark((x, 0.934, 2.558), X, Y, w - 0.071, 0.107, dark, 0.023)
                for k in range(5):
                    d.mark((x + (k - 2) * 0.103, 0.934, 2.553), X, Y, 0.041, 0.086, structure)
            d.box((7.419, 1.176, 2.382), (1.504, 0.138, 0.173), dark)
            d.mark((7.413, 1.103, 2.354), NX, Z, 1.249, 0.063, metal, 0.016)
            d.mark((7.409, 1.097, 2.354), NX, Z, 1.106, 0.037, halo, 0.011)


def equipment(d, s):
    # Two banks of inset panels with a lower belt of drain grilles.
    for j, x in enumerate((5.137, 6.046)):
        d.box((x, 1.284, 1.224), (0.819, 0.161, 2.33), inner)
        d.mark((x, 1.197, 1.262), NX, Z, 0.709, 1.937, bluepaint, 0.083)
        d.mark((x, 1.193, 1.301), NX, Z, 0.682, 1.814, structure, 0.077)
        # Recessed inspection covers, lower air slots and emergency handle.
        d.mark((x, 1.19, 0.674), NX, Z, 0.638, 0.493, dark, 0.038)
        for k in range(7):
            d.mark((x, 1.187, 0.509 + 0.053 * k), NX, Z, 0.551, 0.022, metal)
        d.mark((x, 1.191, 1.177), NX, Z, 0.616, 0.337, graph, 0.034)
        d.mark((x, 1.188, 1.177), NX, Z, 0.522, 0.261, iron, 0.027)
        d.mark((x, 1.186, 1.165), NX, Z, 0.436, 0.139, shadow, 0.026)
        d.mark((x, 1.182, 1.176), NX, Z, 0.327, 0.069, gold, 0.013)
        for p in (-1, 1):
            d.mark((x + 0.227 * p, 1.18, 1.177), NX, Z, 0.022, 0.096, metal)
            for z in (0.427, 2.149):
                square_rivet(d, (x + 0.277 * p, 1.182, z), NX, Z, 0.021)
        d.box((x, 1.221, 0.257), (0.754, 0.139, 0.148), graph)
        d.mark((x, 1.146, 0.256), NX, Z, 0.611, 0.069, seal, 0.019)
        d.mark((x, 1.142, 0.259), NX, Z, 0.527, 0.032, halo if j == 0 else sodium, 0.009)
        d.box((x, 1.185, 1.944), (0.612, 0.094, 0.341), dark)
        d.mark((x, 1.132, 1.941), NX, Z, 0.584, 0.263, opaque, 0.038)
        d.mark((x - 0.107, 1.128, 1.968), NX, Z, 0.286, 0.018, glass_white)
        for k in range(5):
            d.mark((x - 0.21 + k * 0.049, 1.127, 1.909), NX, Z, 0.032, 0.041, aqua if k < s + 3 else steel)
        d.mark((x + 0.176, 1.127, 1.944), NX, Z, 0.114, 0.121, iron, 0.029)
        d.mark((x + 0.178, 1.125, 1.945), NX, Z, 0.046, 0.048, amber, 0.013)
        for z in (1.387, 1.719):
            d.mark((x, 1.187, z), NX, Z, 0.586, 0.018, alloy)
        d.box((x, 1.225, 2.243), (0.774, 0.074, 0.083), steel)
        if j == 0:
            # First-aid module on starboard, folded red recovery straps on port.
            d.mark((x, 1.175, 1.536), NX, Z, 0.649, 0.271, petrol if s > 0 else dark, 0.028)
            if s > 0:
                d.mark((x, 1.172, 1.537), NX, Z, 0.197, 0.061, bone)
                d.mark((x, 1.169, 1.537), NX, Z, 0.063, 0.193, bone)
            else:
                for k in range(4):
                    shift = (k - 1.5) * 0.136
                    d.bar((x + shift, 1.162, 1.426), (x + shift + 0.013, 1.176, 1.651), 0.064, 0.023, strap, up=Y)
                    d.mark((x + shift, 1.143, 1.53), NX, Z, 0.088, 0.047, steel)
        else:
            d.mark((x, 1.176, 1.532), NX, Z, 0.603, 0.214, metal, 0.019)
            d.mark((x, 1.172, 1.532), NX, Z, 0.551, 0.177, graph, 0.013)
            # A different station code is printed on each side.
            with d.at((x, 1.167, 1.535), reflect(s)):
                d.label(ORIGIN, scale(NX, s), Z, "A1" if s < 0 else "A2", 0.113, ink, width=0.619)
        brush(d, (x, 1.183, 0.971), NX, Z, 0.647, 0.113, 9, 0.068)
    for z, coat, r in ((0.104, iron, 0.044), (2.249, seal, 0.041), (2.327, strap, 0.021)):
        d.rod((4.632, 1.204, z), (6.522, 1.204, z), r, coat, 7)
        for x in (4.872, 5.384, 5.846, 6.295):
            d.rod((x - 0.024, 1.204, z), (x + 0.027, 1.204, z), r + 0.011, metal, 6)


def transverse(d, s):
    # Each pilot is hidden from the jump bay by the closed return at X = 6.60.
    d.box((7.419, 2.31, 1.288), (1.209, 0.067, 1.759), structure)
    d.mark((7.42, 2.272, 1.498), NX, Z, 1.104, 1.167, bluepaint, 0.093)
    d.mark((7.42, 2.269, 1.562), NX, Z, 0.997, 0.419, dark, 0.081)
    with d.at((7.423, 2.266, 1.585), reflect(s)):
        d.logo(ORIGIN, scale(NX, s), Z, 0.274, orange)
    d.mark((7.419, 2.262, 1.225), NX, Z, 0.931, 0.094, metal, 0.028)
    for k in range(6):
        d.mark((7.111 + k * 0.122, 2.259, 1.224), NX, Z, 0.063, 0.044, amber if k % 2 else seal)
    for x in (6.812, 8.033):
        d.rod((x, 2.172, 0.622), (x, 2.169, 1.984), 0.036, metal, 7)
        for z in (0.652, 1.949):
            d.bar((x, 2.173, z), (x, 2.361, z), 0.083, 0.076, iron)
        d.mark((x, 2.126, 1.306), NX, Z, 0.039, 0.461, amber)
    d.box((7.397, 1.863, 2.302), (1.064, 0.247, 0.111), graph)
    d.mark((7.394, 1.871, 2.242), X, Y, 0.937, 0.117, sodium, 0.027)
    for j in range(5):
        d.mark((7.388 + (j - 2) * 0.173, 1.868, 2.239), X, Y, 0.024, 0.153, metal)
    # Illuminated pads on the far face appear at the outer edge of the opening.
    d.box((8.254, 1.669, 1.368), (0.091, 0.682, 1.441), iron)
    d.mark((8.2, 1.677, 1.528), Y, Z, 0.569, 0.921, dark, 0.051)
    d.mark((8.196, 1.679, 1.833), Y, Z, 0.471, 0.173, bluepaint, 0.021)
    for i in range(3):
        d.mark((8.19, 1.681, 1.192 + i * 0.147), Y, Z, 0.419, 0.106, graph, 0.023)
        d.mark((8.186, 1.727, 1.192 + i * 0.147), Y, Z, 0.194, 0.041, metal, 0.014)
        d.mark((8.184, 1.533, 1.192 + i * 0.147), Y, Z, 0.047, 0.049, aqua if i else sodium, 0.011)
    for t in (1.358, 1.935):
        d.box((8.191, t, 1.221), (0.069, 0.084, 1.862), bluepaint)
        d.mark((8.147, t, 1.539), Y, Z, 0.034, 0.476, frost)
    # A red restraint loop, and creased panel to the blind side of the door.
    d.mark((6.609, 1.821, 1.381), NY, Z, 0.899, 1.483, structure, 0.073)
    d.mark((6.614, 1.797, 1.684), NY, Z, 0.736, 0.589, bluepaint, 0.064)
    d.hose(
        [
            (6.616, 1.589, 1.826),
            (6.681, 1.623, 1.707),
            (6.726, 1.733, 1.517),
            (6.751, 1.889, 1.506),
            (6.698, 2.036, 1.723),
            (6.62, 2.063, 1.855),
        ],
        0.029,
        strap,
        6,
    )
    d.mark((6.628, 1.821, 0.878), NY, Z, 0.763, 0.23, grated, 0.038)
    d.box((8.714, 1.209, 1.164), (0.607, 0.123, 1.951), structure)
    d.mark((8.698, 1.141, 1.297), NX, Z, 0.472, 1.136, dark, 0.044)
    for j in range(7):
        d.mark((8.671, 1.135, 0.866 + 0.131 * j), NX, Z, 0.276, 0.084, inner, 0.011)


def pressure(d):
    # The original pressure door has moved into the narrower nose of KESTREL.
    with d.at((DOOR, 0.0, 0.0)):
        d.prism((0.213, 0.0, 1.255), Y, Z, corner_rect(1.196, 1.257, 0.238), 0.163, iron, 0.031, metal)
        d.prism((0.127, 0.0, 1.229), Y, Z, corner_rect(1.062, 1.214, 0.223), 0.117, shadow, 0.026, steel)
        d.prism((0.058, 0.0, 1.227), Y, Z, corner_rect(0.945, 1.166, 0.218), 0.102, structure, 0.023, alloy)
        d.prism((0.0, 0.0, 1.214), Y, Z, corner_rect(0.848, 1.103, 0.201), 0.055, bluepaint, 0.018, metal)
        d.mark((-0.032, 0.0, 1.569), Y, Z, 1.477, 0.804, petrol, 0.084)
        d.mark((-0.035, 0.0, 1.556), Y, Z, 1.408, 0.737, dark, 0.072)
        d.logo((-0.041, 0.0, 1.702), Y, Z, 0.314, orange)
        d.label((-0.043, 0.0, 1.376), Y, Z, "RIPTIDE", 0.154, ink, width=0.679, slant=0.12)
        d.mark((-0.033, 0.0, 0.593), Y, Z, 1.349, 0.587, graph, 0.076)
        for i in range(5):
            d.mark((-0.039, 0.0, 0.411 + i * 0.092), Y, Z, 1.186, 0.062, iron, 0.015)
            d.mark((-0.042, 0.0, 0.415 + i * 0.092), Y, Z, 1.071, 0.029, seal)
        d.box((-0.056, 0.0, 1.049), (0.102, 1.391, 0.162), iron, 0.017, alloy)
        d.rod((-0.137, -0.575, 1.059), (-0.137, 0.575, 1.059), 0.036, amber, 10)
        d.mark((-0.037, 0.0, 2.079), Y, Z, 1.148, 0.134, black, 0.023)
        d.label((-0.043, 0.0, 2.081), Y, Z, "PRESSURIZED", 0.088, glass_white, width=0.62)
        d.mark((-0.034, 0.0, 2.214), Y, Z, 0.682, 0.043, shadow, 0.019)
        d.mark((-0.041, 0.0, 2.216), Y, Z, 0.59, 0.021, aqua)
        brush(d, (-0.044, 0.0, 0.226), Y, Z, 1.343, 0.116, 31, 0.073)
        brush(d, (-0.046, 0.0, 1.309), Y, Z, 1.2, 0.132, 13, 0.051)
        for s in (-1, 1):
            with d.at(ORIGIN, reflect(s)):
                for z in (0.387, 0.794, 1.243, 1.857, 2.079):
                    y = 0.636 if z < 1.0 else 0.654
                    square_rivet(d, (-0.043, y, z), Y, Z, 0.013)
                for y in (0.212, 0.411):
                    d.rod((-0.137, y - 0.014, 1.059), (-0.137, y + 0.021, 1.059), 0.038, gold, 9)
                d.mark((-0.046, 0.664, 1.585), Y, Z, 0.008, 0.359, alloy)
                d.mark((-0.045, 0.532, 1.225), Y, Z, 0.147, 0.009, steel)
                d.mark((-0.034, 0.509, 0.901), Y, Z, 0.276, 0.021, metal)
                d.mark((-0.033, 0.556, 0.936), Y, Z, 0.152, 0.013, dark)
                d.mark((-0.043, 0.414, 2.217), Y, Z, 0.011, 0.036, metal)
                for i in range(3):
                    d.mark((-0.137, 0.611, 1.043 + 0.012 * i), Y, Z, 0.041, 0.004, dark)
                # Locks are above and below the recessed manual handle.
                for z in (0.441, 1.187, 1.922):
                    d.box((0.012, 0.924, z), (0.11, 0.281, 0.111), iron, 0.018, metal)
                    d.buckle((-0.049, 0.923, z), NX, 0.03, steel)
                d.rod((-0.042, 0.758, 0.279), (-0.042, 0.758, 2.054), 0.026, steel, 8)
                for k in range(6):
                    d.buckle((-0.028, 0.814, 0.349 + k * 0.324), NX, 0.014, steel)
                d.box((-0.118, 0.601, 1.054), (0.116, 0.104, 0.104), iron, 0.021, metal)
                for k in range(2):
                    d.mark((-0.041, 0.508 + 0.033 * k, 1.931), Y, Z, 0.027, 0.039, aqua if k else amber, 0.008)
                # Recessed lock-status rail. Its coloured faces light the seal.
                d.box((0.069, 1.123, 1.233), (0.115, 0.097, 1.658), graph, 0.018, structure)
                for i in range(4):
                    d.mark((0.005, 1.117, 0.64 + 0.397 * i), Y, Z, 0.056, 0.298, pilot if i else sodium, 0.019)
                d.mark((-0.037, 0.466, 2.199), Y, Z, 0.077, 0.039, gold, 0.012)
                d.mark((-0.038, 0.497, 0.252), Y, Z, 0.197, 0.028, gold, 0.009)
        d.box((-0.237, 0.0, 2.461), (0.149, 1.431, 0.093), graph, 0.016, metal)
        d.mark((-0.238, 0.0, 2.411), X, Y, 0.108, 1.118, frost, 0.022)


def rigging(d):
    # The lower arc of both flexible lines stays clear of a sprinting helmet.
    for s, path in (
        (
            -1,
            [
                (4.731, 1.017, 2.411),
                (4.927, 0.939, 2.336),
                (5.17, 0.943, 2.29),
                (5.412, 0.961, 2.353),
                (5.653, 0.986, 2.389),
                (6.1, 1.027, 2.267),
                (6.453, 0.997, 2.377),
            ],
        ),
        (
            1,
            [
                (4.782, 0.974, 2.417),
                (5.017, 0.956, 2.356),
                (5.219, 0.961, 2.32),
                (5.531, 0.993, 2.407),
                (5.823, 0.963, 2.38),
                (6.218, 0.959, 2.337),
                (6.511, 0.993, 2.407),
            ],
        ),
    ):
        with d.at(ORIGIN, reflect(s)):
            d.hose(path, 0.028, dark, 7)
            d.hose([move(q, Y, 0.047) for q in path], 0.021, strap if s < 0 else metal, 6)
            for i in (0, 3, 5):
                a, b = path[i : i + 2]
                d.rod(mix(a, b, 0.116), mix(a, b, 0.24), 0.036, alloy, 7)
                d.rod(move(mix(a, b, 0.116), Y, 0.047), move(mix(a, b, 0.24), Y, 0.047), 0.027, structure, 6)
            # Service inspection caps on the exposed leading edge of each rib.
            for x in (4.698, 5.576, 6.525):
                for z in (0.621, 1.294, 1.963):
                    d.buckle((x - 0.083, 1.199, z), NX, 0.017, steel)
                d.box((x - 0.086, 1.204, 0.932), (0.039, 0.081, 0.217), structure)
                for k in range(3):
                    d.mark((x - 0.11, 1.203, 0.869 + k * 0.062), Y, Z, 0.043, 0.039, corroded if k == 1 else gold)
                # Narrow gloss on the polished outer edge is visible from the ramp.
                d.mark((x - 0.095, 1.183, 1.678), Y, Z, 0.011, 0.351, metal)
            d.bar((8.096, 1.507, 0.298), (8.092, 1.499, 0.983), 0.089, 0.061, rub_strip)
            d.rod((8.024, 1.513, 0.289), (8.02, 1.505, 0.991), 0.034, orange, 7)
            for z in (0.383, 0.883):
                d.bar((8.018, 1.512, z), (8.211, 1.511, z), 0.087, 0.093, metal)
            # The hinge side of the door is an easy place to read the station number.
            with d.at((8.189, 1.68, 1.837), reflect(s)):
                d.label(ORIGIN, Y, Z, "B1" if s < 0 else "B2", 0.113, glass_white)
    # A short wave of water beaded against the forward seal.
    for i in range(34):
        x = d.rng.uniform(6.76, 8.891)
        side = d.rng.choice((-1, 1))
        y = d.rng.uniform(0.076, 0.841) * side
        width = d.rng.uniform(0.011, 0.107)
        d.mark((x, y, 0.0091), X, NY, width, 0.008, clear, 0.003)


def damp_seams(d):
    """Wet hardware, drainage streaks and isolated beads along enamel seams."""
    for s in (-1, 1):
        with d.at(ORIGIN, reflect(s)):
            for x in (5.137, 6.046):
                for t in (-1, 1):
                    a = x + 0.323 * t
                    d.mark((a, 1.185, 1.252), NX, Z, 0.021, 1.73, wet, 0.009)
                    for j in range(7):
                        z = 0.461 + 0.266 * j
                        square_rivet(d, (a, 1.182, z), NX, Z, 0.012)
                        length = d.rng.uniform(0.041, 0.177)
                        r = d.rng.uniform(0.002, 0.006)
                        d.plate(
                            (a, 1.181, z - 0.013),
                            NX,
                            Z,
                            [
                                (-r, 0.0),
                                (-r * 0.624, -length * 0.741),
                                (-0.002, -length),
                                (r * 0.314, -length * 0.796),
                                (r, 0.0),
                            ],
                            clear,
                            True,
                        )
                    d.bar((a, 1.18, 0.363), (a, 1.179, 0.122), 0.042, 0.044, iron)
                d.mark((x, 1.178, 0.943), NX, Z, 0.46, 0.017, metal)
                d.mark((x, 1.168, 0.936), NX, Z, 0.328, 0.011, clear)
                for j in range(9):
                    offset = d.rng.uniform(-0.234, 0.252)
                    d.mark((x + offset, 1.163, 0.923), NX, Z, 0.007, d.rng.uniform(0.018, 0.056), wet)
            # The boot path is dull. Moisture glints on the recessed outside rails.
            for x in (4.726, 5.114, 5.806, 6.483, 7.011, 7.977, 8.527):
                u = d.rng.uniform(-0.07, 0.07)
                wav = d.rng.uniform(0.114, 0.271)
                d.plate(
                    (x + u, 0.891, 0.0082),
                    X,
                    NY,
                    [
                        (-wav, 0.0),
                        (-0.632 * wav, 0.011),
                        (0.358 * wav, 0.004),
                        (wav, 0.0),
                        (0.567 * wav, -0.018),
                        (-0.328 * wav, -0.013),
                    ],
                    clear,
                    True,
                )
                for i in range(4):
                    dx = d.rng.uniform(-wav, wav)
                    r = d.rng.uniform(0.005, 0.017)
                    at = (x + dx, 0.913 + d.rng.uniform(-0.011, 0.036), 0.0097)
                    d.mark(at, X, NY, r * 1.7, r, metal, 0.371 * r)
                d.mark((x - 0.017, 0.983, 0.0098), X, NY, d.rng.uniform(0.061, 0.108), 0.007, wet)


def gallery(d):
    opening(d)
    spine(d)
    deck_plates(d)
    ceiling(d)
    for s in (-1, 1):
        with d.at(ORIGIN, reflect(s)):
            equipment(d, s)
            transverse(d, s)
    pressure(d)
    rigging(d)
    damp_seams(d)


def gallery_lighting(a):
    """Cool lamp bounce in the aisle and a warmer spill from the side returns."""
    selected = (a[:, 0] > 4.553) & (a[:, 10] == 0.0)
    xyz = a[selected, :3]
    x, y, z = xyz.T
    normal = a[selected, 3:6]
    color = a[selected, 12:].astype(float)
    rise = (normal[:, 2] + 1.0) * 0.5
    rail = np.abs(y)
    jamb = np.exp(-(((rail - 1.144) / 0.286) ** 2))
    inner = np.exp(-(((rail - 0.441) / 0.71) ** 2))
    grain = 0.041 * np.sin(11.62 * x - 6.1 * y + 21.18 * z) + 0.039 * np.sin(39.6 * x + 31.7 * y - 27.81 * z)
    cool = 0.0
    for px in (4.997, 6.042, 6.983, 7.817, 8.705):
        cool += np.exp(-(((x - px) / 0.473) ** 2))
    ceiling = cool * (0.413 + 0.587 * inner) * (0.189 + 0.51 * np.exp(-(((z - 2.283) / 0.697) ** 2)) + 0.241 * rise)
    at_floor = np.exp(-(((x - 5.644) / 1.028) ** 2) - ((z - 0.165) / 0.353) ** 2) * jamb
    side = np.exp(-(((x - 7.426) / 0.791) ** 2) - ((z - 1.577) / 1.383) ** 2) * np.minimum(0.989, rail * 0.91)
    door = np.exp(-(((x - 8.956) / 0.412) ** 2) - ((z - 1.846) / 1.193) ** 2)
    glow = ceiling[:, None] * [0.138, 0.231, 0.322] + door[:, None] * [0.27, 0.418, 0.482]
    glow += (side * 0.633 + at_floor)[:, None] * [0.711, 0.277, 0.064]
    ambient = (0.696 + grain + 0.047 * rise)[:, None]
    color *= ambient + glow
    color += glow * [12.0, 13.0, 17.0]
    a[selected, 12:] = color
    # Bake a small amount of spill into enclosed surfaces. The five light
    # sources in the jump bay fall off before they reach the flight deck.
    bounce = 0.041 + 0.052 * rise + 0.123 * ceiling + 0.159 * door + 0.137 * at_floor + 0.098 * side
    a[selected, 10] = bounce * (0.72 + 0.28 * np.minimum(0.98, color.mean(1) / 107.0))
