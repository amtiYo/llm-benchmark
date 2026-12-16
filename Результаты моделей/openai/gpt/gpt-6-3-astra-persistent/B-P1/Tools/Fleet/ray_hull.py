"""Hull, folded rescue fittings, seat tub and shallow survey bow for RAY 08."""

from math import tau

import numpy as np
from drydock import NX, NY, ORIGIN, X, Y, Z, rot_y, rot_z
from ray_finish import (
    Rescue, aqua, belt, biscuit, black, boot, brass, carbon, caution, chromium, cold, coral, cream, fabric,
    flip, frost, glass, graphite, ivory, lace, lamp, marigold, mint, nickel, oxblood, red, scarlet, signal,
    slate, smoke, steelblue, tail, tangerine, titanium, vermilion, vinyl, white,
)
from ray_stage import DISPLAY
from ray_detail import fittings
from ray_fans import mount
from ray_skirt import fairing

# Stations run from the weather deck to the curved spray rails at the bow.
# Fields are X, inner width, outer width, top height.
STATIONS = [
    (-2.309, 0.185, 0.903, 0.792),
    (-2.146, 0.129, 1.157, 0.844),
    (-1.874, 0.151, 1.312, 0.897),
    (-1.415, 0.263, 1.368, 0.974),
    (-1.086, 0.443, 1.384, 1.021),
    (0.238, 0.466, 1.384, 1.021),
    (0.678, 0.465, 1.384, 1.206),
    (1.151, 0.407, 1.384, 1.189),
    (1.67, 0.358, 1.269, 1.045),
    (2.064, 0.263, 1.105, 0.954),
    (2.332, 0.172, 0.756, 0.842),
    (2.394, 0.139, 0.497, 0.816),
]


def bank(d):
    def section(x, a, b, h):
        if not d.near:
            return [(x, y, z) for y, z in ((a, 0.55), (b, 0.561), (b, h-0.089), (b-0.138, h), (a, h))]
        return [(x, y, z) for y, z in (
            (a+0.031, 0.531), (b-0.112, 0.539), (b-0.032, 0.658), (b, 0.696),
            (b, h-0.088), (b-0.084, h-0.023), (b-0.187, h), (a+0.067, h+0.012),
            (a, h-0.027), (a, 0.631),
        )]
    levels = d.option(range(12), (0, 1, 3, 4, 5, 6, 7, 8, 9, 10, 11),
                      (0, 2, 4, 5, 6, 7, 8, 10, 11), (0, 2, 5, 6, 9, 11))
    shells = [section(*STATIONS[i]) for i in levels]
    base = [steelblue, carbon, oxblood, red, coral, cream, vermilion, scarlet, carbon, steelblue]
    simple = [carbon, red, cream, vermilion, steelblue]

    def stripe(i, j):
        if d.near:
            if j == 6 and levels[i] == 4:
                return red
            if j == 3 and levels[i] in (3, 4):
                return cream
            if j == 6 and levels[i] >= 9:
                return cream
            return base[j]
        return simple[j]

    d.loft(shells, red, stripe, caps=(scarlet, cream))


def livery(d, sign):
    if not d.near:
        return
    d.plate((0, 1.386, 0), X, Z, [(-1.085, 0.699), (-0.886, 0.699),
                                    (-0.721, 0.932), (-1.085, 0.932)], vermilion)
    d.plate((0, 1.386, 0), X, Z, [(0.113, 0.699), (0.251, 0.699),
                                    (0.337, 0.957), (0.238, 0.933)], scarlet)
    d.mark((-0.278, 1.388, 0.72), X, Z, 0.793, 0.016, oxblood)
    d.mark((-0.24, 1.388, 0.915), X, Z, 0.901, 0.009, vermilion)
    d.plate((0, 1.386, 0), X, Z, [(0.327, 0.698), (0.464, 0.698),
                                    (0.718, 1.104), (0.522, 1.038)], cream)
    d.plate((0, 1.386, 0), X, Z, [(0.505, 0.698), (0.546, 0.698),
                                    (0.789, 1.109), (0.747, 1.109)], cream)
    d.mark((0.914, 1.386, 0.749), X, Z, 0.387, 0.018, red)
    if d.near:
        d.serial((-0.342, 1.389, 0.827), X, Z, "RESCUE", 0.126, steelblue, 0.14, width=0.663)
        d.serial((0.911, 1.389, 0.934), X, Z, "08", 0.203, ivory, 0.083)
        d.serial((0.906, 1.389, 0.761), X, Z, "RAY", 0.055, white, 0.176, width=0.975)
    if d.hero:
        d.roundel((-0.934, 1.389, 0.814), X, Z, 0.121, cream)
        for x in (-1.048, 0.091, 0.661, 1.117):
            for z in (0.716, 0.905):
                d.rivet((x, 1.387, z), Y, 0.0085, titanium)
        for i in range(5):
            d.mark((-0.667 + 0.033*i, 1.391, 0.719), X, Z, 0.013, 0.016, cream)


def rail(d):
    if d.far:
        return
    # Folding boarding rung and a sweeping handhold behind it.
    d.wire([(-0.74, 1.373, 0.772), (-0.74, 1.441, 0.741), (-0.695, 1.533, 0.616),
            (-0.627, 1.544, 0.606), (-0.053, 1.544, 0.606), (0.007, 1.514, 0.639),
            (0.045, 1.375, 0.735)], 0.022, chromium)
    d.wire([(-1.152, 1.222, 0.976), (-1.019, 1.255, 1.15), (-0.935, 1.258, 1.193),
            (0.044, 1.258, 1.193), (0.137, 1.241, 1.156), (0.257, 1.198, 0.988)],
           0.023, titanium)
    d.wire([(0.476, 1.106, 1.105), (0.669, 1.17, 1.273), (0.754, 1.178, 1.293),
            (1.169, 1.164, 1.264), (1.521, 1.079, 1.151), (1.746, 1.01, 1.008)], 0.022, steelblue)
    if not d.hero:
        return
    d.box((-0.353, 1.524, 0.619), (0.49, 0.112, 0.043), graphite, 0.011, slate)
    for j in range(7):
        d.box((-0.54 + 0.063*j, 1.524, 0.642), (0.026, 0.077, 0.007), titanium)
    for x in (-0.74, 0.046):
        d.box((x, 1.398, 0.749), (0.077, 0.06, 0.131), carbon, 0.011, steelblue)
        d.rivet((x, 1.429, 0.774), Y)
    d.rod((-0.737, 1.258, 1.193), (-0.11, 1.258, 1.193), 0.029, boot, 9, 0.003, graphite)
    for x in (-0.776, -0.074):
        d.rod((x, 1.258, 1.193), (x+0.048, 1.258, 1.193), 0.031, tangerine, 9)
    for center, size in [
        ((0.247, 1.203, 1.034), (0.144, 0.097, 0.051)),
        ((-1.128, 1.215, 0.996), (0.119, 0.091, 0.077)),
        ((0.532, 1.124, 1.146), (0.168, 0.122, 0.066)),
        ((1.706, 1.02, 1.047), (0.116, 0.096, 0.083)),
    ]:
        d.case(center, size, graphite, 0.009, slate)
    # Mooring track and screwed-down fairlead.
    with d.at((1.448, 1.013, 1.107), rot_y(15.6)):
        d.case(ORIGIN, (0.341, 0.141, 0.041), slate, 0.012)
        for side in (-1, 1):
            d.rivet((0.127 * side, 0, 0.022), Z, 0.013)
            d.box((0.054 * side, 0, 0.044), (0.033, 0.041, 0.074), titanium)
        d.rod((-0.141, 0, 0.074), (0.141, 0, 0.074), 0.021, chromium, 8)


def cowling(d):
    stations = [(0.657, 0.426, 1.399), (0.841, 0.484, 1.381),
                (1.117, 0.502, 1.318), (1.446, 0.454, 1.192),
                (1.967, 0.389, 1.006), (2.305, 0.342, 0.897),
                (2.454, 0.248, 0.747)]

    def cap(x, w, h):
        toe = 0.779 if x < 1.0 else 0.561
        if d.near:
            section = [(w*0.94, toe), (w, h-0.119), (w*0.799, h-0.041),
                       (w*0.43, h-0.011), (w*0.33, h), (0, h+0.004)]
        else:
            section = [(w, toe), (w, h-0.061), (w*0.49, h-0.003), (0, h)]
        return [(x, y, z) for y, z in section + [(-y, z) for y, z in reversed(section[:-1])]]

    rows = [cap(*p) for p in (stations if not d.far else stations[::2])]
    edge = [steelblue, red, vermilion, cream, ivory] if d.near else [carbon, red, cream]
    palette = edge + edge[::-1] + [carbon]
    d.loft(rows, red, lambda i, j: palette[j], caps=(carbon, vermilion))
    if not d.near:
        if not d.far:
            for s in (-1, 1):
                with d.at((1.212, s*0.302, 1.247), rot_y(19.2)):
                    d.box(ORIGIN, (0.569, 0.211, 0.052), graphite)
                with d.at((1.14, s*0.677, 1.219), rot_y(13.9)):
                    d.box(ORIGIN, (0.773, 0.307, 0.081), cream)
                    d.mark((0.0, 0, 0.043), Y, X, 0.266, 0.602, scarlet)
        return
    runner = [(0.846, 1.381), (1.117, 1.318), (1.446, 1.192), (1.967, 1.006)]
    ribs = [[(x, y, h+z) for y, z in ((-0.09, -0.009), (0.09, -0.009), (0.09, 0.007),
                                        (0.08, 0.012), (-0.08, 0.012), (-0.09, 0.007))]
            for x, h in runner]
    d.loft(ribs, steelblue, lambda i, j: [None, slate, chromium, steelblue, chromium, slate][j], caps=True)
    if d.hero:
        with d.at((1.779, 0.0, 1.088), rot_y(19.65)):
            d.mark(ORIGIN, Y, X, 0.148, 0.219, red, 0.017)
            d.roundel((0, 0, 0.002), NY, NX, 0.067, ivory)
        for x, h in runner[1:-1]:
            d.rivet((x, 0, h+0.013), Z, 0.015, titanium)
    for s in (-1, 1):
        with d.at(ORIGIN, flip(s)):
            # Exposed, swept slats and drains sit either side of the centre strip.
            with d.at((1.236, 0.292, 1.251), rot_y(18.9)):
                d.case((0, 0, 0.0), (0.57, 0.263, 0.068), scarlet, 0.023, coral)
                d.mark((0, 0, 0.036), Y, X, 0.214, 0.532, black, 0.033)
                if d.hero:
                    for j in range(8):
                        with d.at((-0.214 + 0.062 * j, 0, 0.041), rot_y(-19.0)):
                            d.box(ORIGIN, (0.041, 0.187, 0.019), graphite)
                            d.mark((0.0, 0.0, 0.011), Y, X, 0.179, 0.009, titanium)
            with d.at((1.151, 0.691, 1.192), rot_y(14.4)):
                d.case((0, 0, -0.012), (0.753, 0.307, 0.092), cream, 0.03, ivory)
                if d.hero:
                    d.mark((0.087, 0, 0.035), Y, X, 0.263, 0.483, red, 0.038)
                    d.mark((0.013, 0, 0.037), Y, X, 0.236, 0.041, ivory, 0.007)
                    d.mark((0.082, 0, 0.037), Y, X, 0.236, 0.015, ivory)
                    d.mark((-0.077, 0, 0.037), Y, X, 0.236, 0.093, ivory)
                    for x in (-0.327, 0.341):
                        for y in (-0.123, 0.123):
                            d.rivet((x, y, 0.033), Z, 0.012)
    with d.at((2.118, 0.0, 0.975), rot_y(19.2)):
        d.case((0, 0, -0.027), (0.366, 0.561, 0.081), ivory, 0.027, biscuit)
        d.mark((0, 0, 0.014), Y, X, 0.488, 0.276, vermilion, 0.025)
        if d.hero:
            d.serial((0, 0, 0.016), NY, NX, "RAY", 0.147, white, 0.15, width=0.766)


def headlight(d, side):
    with d.at((2.112, 0.819, 0.857), rot_z(27.5)):
        shape = [(-0.247, -0.121), (-0.176, -0.146), (0.169, -0.126),
                 (0.254, -0.077), (0.239, 0.053), (0.163, 0.1), (-0.184, 0.103), (-0.238, 0.051)]
        if d.far:
            d.box((0.02, 0, 0), (0.297, 0.444, 0.181), red)
            d.mark((0.1698, 0.0, 0), NY, Z, 0.291, 0.065, lamp)
            return
        d.prism((-0.021, 0, 0), Y, Z, shape, 0.355, red, d.bevel(0.029), coral)
        d.mark((0.1586, -0.001, -0.009), NY, Z, 0.393, 0.153, graphite, 0.048)
        d.mark((0.16, -0.087, -0.008), NY, Z, 0.158, 0.054, lamp, 0.017)
        if not d.near:
            return
        # The forward optical projector is above and inboard of the DRL.
        d.lathe((0.0, 0.084, -0.018), X,
                [(0.144, 0.081), (0.182, 0.081), (0.191, 0.068)],
                carbon, d.n, [graphite, titanium], (None, glass))
        d.rod((0.19, 0.084, -0.018), (0.197, 0.084, -0.018), 0.05, cold, d.n, caps=(None, black))
        if d.hero:
            d.radial((0.199, 0.084, -0.018), NY, Z, 0.044, 0.049, 0, tau, aqua, 16)
            d.buckle((0.198, 0.084, -0.018), X, 0.031, glass, 16)
            d.buckle((0.21, 0.084, -0.018), X, 0.015, mint, 10)
            d.mark((0.163, -0.087, 0.036), NY, Z, 0.161, 0.009, titanium)
            d.mark((0.163, -0.087, -0.062), NY, Z, 0.133, 0.014, signal)
            for j in range(3):
                d.mark((0.162, -0.123 + j*0.041, -0.008), NY, Z, 0.005, 0.056, steelblue)
            d.rivet((0.158, -0.166, 0.069), X, 0.011)
            d.case((-0.034, 0.19, 0.014), (0.202, 0.086, 0.103), graphite)
            d.mark((-0.034, 0.236, 0.015), X, Z, 0.156, 0.041, mint if side > 0 else tail, 0.012)


def prow(d):
    if d.far:
        d.box((2.304, 0, 0.687), (0.316, 0.954, 0.22), steelblue)
        return
    d.case((2.309, 0, 0.722), (0.349, 0.886, 0.197), graphite, 0.034, titanium)
    d.mark((2.486, 0, 0.723), NY, Z, 0.746, 0.118, black, 0.029)
    if d.near:
        d.box((2.471, 0, 0.709), (0.046, 0.213, 0.143), steelblue)
        d.wire([(2.49, -0.066, 0.774), (2.531, -0.071, 0.745), (2.558, -0.052, 0.703),
                (2.566, 0, 0.689), (2.558, 0.052, 0.703), (2.531, 0.071, 0.745),
                (2.49, 0.066, 0.774)], 0.023, caution)
    if d.hero:
        for i in (-1, 1):
            for k in range(6):
                d.mark((2.487, (0.139 + k*0.037)*i, 0.727), NY, Z, 0.019, 0.068, slate)
            d.mark((2.487, 0.25*i, 0.792), NY, Z, 0.173, 0.018, cream)
            d.rivet((2.495, 0.073*i, 0.754), X, 0.017, nickel)
            with d.at(ORIGIN, flip(i)):
                d.wire([(2.45, 0.371, 0.651), (2.407, 0.648, 0.637), (2.301, 0.914, 0.652),
                        (2.124, 1.127, 0.687), (1.911, 1.223, 0.719), (1.642, 1.279, 0.746),
                        (1.205, 1.371, 0.816)], 0.032, belt, 8)


def stern(d):
    stations = [(-2.316, 0.373, 0.807), (-2.084, 0.414, 0.946), (-1.463, 0.414, 0.99),
                (-1.181, 0.459, 1.289), (-0.792, 0.49, 1.34), (-0.649, 0.42, 0.937)]
    if not d.near:
        stations = [stations[i] for i in (0, 2, 3, 4, 5)]
    def cross(x, w, h):
        return [(x, y, z) for y, z in ((-w, 0.564), (w, 0.564), (w, h-0.135),
                                         (w-0.119, h), (-w+0.119, h), (-w, h-0.135))]
    d.loft([cross(*q) for q in stations], carbon,
           lambda i, j: (slate, scarlet, vermilion, graphite, vermilion, scarlet)[j],
           caps=(steelblue, graphite))
    if not d.far:
        d.case((-2.287, 0.0, 0.694), (0.149, 1.643, 0.191), graphite, 0.028, slate)
        d.mark((-2.364, 0.0, 0.704), Y, Z, 0.643, 0.124, cream, 0.019)
        for s in (-1, 1):
            d.mark((-2.365, s*0.669, 0.732), Y, Z, 0.23, 0.053, tail, 0.008)
            d.mark((-2.365, s*0.669, 0.679), Y, Z, 0.174, 0.019, signal)
        if d.hero:
            d.label((-2.367, 0.0, 0.703), Y, Z, "RAY 08", 0.092, steelblue, width=0.722, slant=0.124)
            for s in (-1, 1):
                d.rivet((-2.367, s*0.279, 0.705), NX, 0.014)
                d.box((-2.341, s*0.433, 0.68), (0.092, 0.104, 0.128), slate, 0.017, titanium)
                d.rivet((-2.388, s*0.433, 0.681), NX, 0.025, brass, True)
                d.wire([(-2.364, 0.39*s, 0.71), (-2.415, 0.39*s, 0.69),
                        (-2.447, 0.405*s, 0.664), (-2.456, 0.439*s, 0.655),
                        (-2.437, 0.472*s, 0.664), (-2.401, 0.482*s, 0.684),
                        (-2.364, 0.478*s, 0.71)], 0.0148, tangerine)
    # Splitter between the ducts, above the stern plate.
    if d.far:
        d.box((-1.171, 0, 1.493), (0.369, 0.218, 1.054), scarlet)
        d.box((-2.287, 0.0, 0.694), (0.149, 1.643, 0.191), graphite)
        for s in (-1, 1):
            d.mark((-2.365, s*0.669, 0.731), Y, Z, 0.228, 0.049, tail)
        return
    d.case((-1.77, 0.0, 0.969), (0.968, 0.466, 0.206), carbon, 0.029, slate)
    d.box((-2.254, 0, 0.967), (0.014, 0.407, 0.18), titanium)
    d.mark((-2.264, 0, 0.967), Y, Z, 0.367, 0.142, black)
    if d.hero:
        for k in range(4):
            d.mark((-2.266, 0, 0.913 + k * 0.035), Y, Z, 0.349, 0.014, steelblue if k else cold)
    # Dorsal communications fairing supports a rotating amber rescue light.
    d.panel([(-1.532, 1.011), (-1.319, 1.828), (-1.143, 1.939),
             (-0.994, 1.891), (-0.816, 1.291), (-0.926, 0.966)],
            0.0, 0.198, scarlet, 0.018, vermilion)
    if d.near:
        d.case((-1.192, 0, 1.899), (0.223, 0.262, 0.102), graphite, 0.023, titanium)
        d.lathe((-1.192, 0, 1.941), Z,
                [(0.0, 0.109), (0.036, 0.12), (0.071, 0.113), (0.127, 0.101), (0.132, 0.083)],
                signal, d.n, [black, red, signal, nickel], (None, graphite))
    else:
        d.box((-1.192, 0, 1.97), (0.188, 0.194, 0.132), red)
        d.mark((-1.288, 0, 1.995), Y, Z, 0.176, 0.039, signal)
    if d.hero:
        d.mark((-1.001, 0.0, 1.737), NY, Z, 0.121, 0.032, ivory)
        d.wire([(-1.224, -0.101, 1.439), (-1.36, -0.117, 1.52), (-1.379, -0.139, 1.713),
                (-1.426, -0.144, 1.928), (-1.448, -0.146, 2.106), (-1.492, -0.174, 2.461)], 0.0088, boot, 6)
        d.rod((-1.442, -0.145, 2.08), (-1.449, -0.148, 2.119), 0.0123, caution, 6)
        for s in (-1, 1):
            with d.at(ORIGIN, flip(s)):
                d.mark((-1.123, 0.102, 1.623), X, Z, 0.193, 0.293, cream, 0.031)
                d.roundel((-1.123, 0.105, 1.634), X, Z, 0.093, scarlet)
                d.wire([(-1.187, 0.083, 1.858), (-1.283, 0.174, 1.647), (-1.319, 0.349, 1.483),
                        (-1.465, 0.549, 1.112), (-1.553, 0.622, 0.981)], 0.021, steelblue)
                with d.at((-1.022, 0.254, 1.312), rot_y(-6.0)):
                    d.box(ORIGIN, (0.31, 0.193, 0.039), slate, 0.013, titanium)
                    d.mark((0.0, 0, 0.021), Y, X, 0.165, 0.264, black)
                    for i in range(5):
                        d.box((-0.104+0.051*i, 0.0, 0.029), (0.024, 0.151, 0.014), graphite)


def lifering(d):
    # The left rack carries a quick-release ring buoy with a floating line.
    with d.at((-0.41, 0.883, 1.112)):
        n = d.option(32, 16, 12, 8)
        rim = d.option(
            [(-0.049, 0.304), (-0.041, 0.338), (-0.017, 0.354), (0.024, 0.351),
             (0.051, 0.315), (0.058, 0.269), (0.041, 0.225), (0, 0.211),
             (-0.044, 0.221), (-0.049, 0.304)],
            [(-0.049, 0.344), (0.042, 0.351), (0.055, 0.231), (-0.049, 0.22), (-0.049, 0.344)])
        mesh = Rescue(d.lod)
        mesh.lathe(ORIGIN, Z, rim, tangerine, n, caps=False)
        # Recolor whole sections by dividing their quads at quarter intervals.
        for i, face in enumerate(mesh.f):
            points = [mesh.v[k] for k in face]
            reflected = ((i//2) % (n//4)) < max(1, n//16)
            d.face([q[:3] for q in points], ivory if reflected else tangerine,
                   points[0][3:6], [q[6:8] for q in points], [q[3:6] for q in points])
        if not d.hero:
            return
        for j in range(4):
            with d.at(ORIGIN, rot_z(11.25+90*j)):
                d.wire([(0.0, 0.333, -0.003), (0.079, 0.367, 0.026), (0.184, 0.355, 0.037),
                        (0.271, 0.277, 0.046), (0.334, 0.187, 0.038), (0.359, 0.092, 0.027),
                        (0.333, 0.0, 0.004)], 0.0093, lace, 5)
        for side in (-1, 1):
            with d.at((0.229*side, 0.0, 0.0)):
                d.box((0.0, 0.0, -0.056), (0.066, 0.528, 0.068), steelblue)
        with d.at(ORIGIN, rot_z(51.0)):
            d.box((0, 0.0, 0.052), (0.054, 0.687, 0.018), belt)
            d.box((0, 0, 0.061), (0.099, 0.107, 0.021), titanium, 0.006, chromium)
            d.mark((0, 0, 0.074), Y, X, 0.079, 0.069, scarlet)
            d.mark((0, 0, 0.075), Y, X, 0.054, 0.009, cream)
            for s in (-1, 1):
                d.box((0.0, 0.335*s, -0.003), (0.054, 0.024, 0.124), belt)


def rescue_pack(d):
    with d.at((-0.602, 0.887, 1.146), rot_z(-2.0)):
        d.case((0, 0, -0.043), (0.703, 0.466, 0.147), steelblue, 0.031, titanium)
        d.case(ORIGIN, (0.624, 0.402, 0.205), cream, 0.037, biscuit)
        d.case((0.0, 0.0, 0.093), (0.634, 0.423, 0.068), scarlet, 0.018, coral)
        d.mark((0, 0, 0.129), Y, X, 0.056, 0.176, ivory)
        d.mark((0, 0, 0.1292), Y, X, 0.172, 0.061, ivory)
        if d.hero:
            for s in (-1, 1):
                with d.at((s*0.215, 0.0, 0.0)):
                    d.box((0, 0, 0.13), (0.046, 0.441, 0.017), belt)
                    for k in (-1, 1):
                        d.box((0.0, 0.218*k, 0.009), (0.047, 0.014, 0.237), belt)
                        d.box((0.0, 0.218*k, 0.051), (0.083, 0.032, 0.047), titanium, 0.006, nickel)
            d.label((0.0, 0.202, 0.003), X, Z, "AID", 0.067, steelblue, slant=0.11)
            d.label((0.136, 0.0, 0.131), Y, X, "OA-17", 0.026, white)
    with d.at((-0.046, 0.883, 1.106)):
        d.case(ORIGIN, (0.336, 0.426, 0.157), fabric, 0.046, belt)
        if d.hero:
            for s in (-1, 1):
                d.box((0.0, 0.125*s, 0.05), (0.336, 0.042, 0.074), graphite, 0.01, slate)
                d.mark((0.0, 0.125*s, 0.089), Y, X, 0.027, 0.142, caution)
            d.mark((0.0, 0.0, 0.081), Y, X, 0.11, 0.104, black)
            d.logo((0, 0, 0.083), Y, X, 0.056, cream)


def canopy(d):
    # A shallow instrument binnacle with an open sightline across the bow.
    # The driver insert occupies the unlit black recess.
    with d.at(DISPLAY, rot_y(25)):
        if d.far:
            d.box((0.086, 0, 0), (0.181, 0.827, 0.243), graphite)
            return
        contour = [(-0.462, -0.087), (-0.386, -0.174), (0.386, -0.174), (0.462, -0.087),
                   (0.456, 0.069), (0.386, 0.136), (0.17, 0.137), (0.14, 0.118),
                   (-0.14, 0.118), (-0.17, 0.137), (-0.386, 0.136), (-0.456, 0.069)]
        d.prism((0.104, 0, 0), Y, Z, contour, 0.158, steelblue, d.bevel(0.012), slate,
                back=carbon, cap=red, concave=True)
        d.mark((0.023, 0, 0), Y, Z, 0.847, 0.224, black, 0.046)
        if d.near:
            d.mark((0.022, 0.0, 0), Y, Z, 0.316, 0.153, glass, 0.021)
            d.mark((0.021, 0, 0.023), Y, Z, 0.116, 0.027, smoke)
            for i in (-1, 1):
                d.rod((0.021, 0.259*i, 0), (0.025, 0.259*i, 0), 0.083, slate, d.n,
                      caps=(glass, None))
                d.radial((0.019, 0.259*i, 0), Y, Z, 0.065, 0.074, -0.54, 3.64, smoke, d.n)
                d.case((0.044, 0.438*i, -0.03), (0.154, 0.082, 0.234), red, 0.023, scarlet)
        if d.hero:
            for i in (-1, 1):
                d.case((0.048, 0.278*i, 0.131), (0.168, 0.208, 0.033), graphite, 0.013, titanium)
                d.mark((-0.038, 0.278*i, 0.131), Y, Z, 0.138, 0.007, cream)
                d.mark((0.038, 0.277*i, 0.148), Y, X, 0.153, 0.063, black)
                for k in range(6):
                    d.mark((0.033, 0.277*i + 0.023*(k-2.5), 0.149), Y, X, 0.012, 0.051, carbon)
            d.case((0.049, 0, 0.113), (0.168, 0.333, 0.024), carbon, 0.006, graphite)
            d.mark((0.048, 0, 0.127), Y, X, 0.267, 0.091, boot, 0.017)
            d.label((0.048, 0, 0.128), Y, X, "RAY 08", 0.031, frost, width=0.776)
    if d.far:
        return
    for s in (-1, 1):
        with d.at(ORIGIN, flip(s)):
            d.panel([(0.421, 0.827), (0.592, 1.294), (0.681, 1.368),
                     (0.866, 1.361), (1.162, 1.244), (1.238, 1.009),
                     (0.721, 0.598), (0.578, 0.612)], 0.46, 0.127, red, 0.019, vermilion)
            if d.near:
                d.panel([(0.514, 1.131), (0.646, 1.341), (0.923, 1.326),
                         (1.162, 1.216), (1.108, 1.163), (0.878, 1.186)],
                        0.535, 0.069, ivory, 0.009, biscuit, True)
                d.wire([(0.548, 0.573, 1.242), (0.633, 0.617, 1.344), (0.716, 0.681, 1.389),
                        (0.836, 0.719, 1.381), (1.113, 0.739, 1.271), (1.179, 0.723, 1.223)],
                       0.025, graphite, 9)
            if d.hero:
                d.rod((0.544, 0.529, 1.242), (0.546, 0.601, 1.242), 0.048, slate, 12, 0.007, titanium)
                d.rivet((0.547, 0.603, 1.242), Y, 0.021)
                for j in range(4):
                    d.mark((0.749 + j*0.058, 0.571, 1.254), X, Z, 0.031, 0.079, steelblue, 0.003)
    d.case((0.891, 0, 0.866), (0.192, 0.924, 0.688), steelblue, 0.034, graphite)


def seat(d):
    d.case((-0.198, 0.0, 0.707), (0.447, 0.517, 0.343), steelblue, 0.042, slate)
    d.case((-0.146, 0, 0.847), (0.569, 0.527, 0.157), graphite, 0.055, carbon)
    with d.at((-0.579, 0, 1.238), rot_y(-7.0)):
        if d.far:
            d.box(ORIGIN, (0.139, 0.511, 0.694), carbon)
            return
        cage = [(-0.215, -0.441), (0.215, -0.441), (0.281, -0.221), (0.287, 0.173),
                (0.181, 0.336), (-0.181, 0.336), (-0.287, 0.173), (-0.281, -0.221)]
        d.prism(ORIGIN, Y, Z, cage, 0.116, scarlet, d.bevel(0.022), red, cap=boot)
        d.case((0.062, 0, 0), (0.074, 0.401, 0.544), vinyl, 0.026, carbon)
        d.case((0.041, 0, 0.326), (0.149, 0.311, 0.198), carbon, 0.034, graphite)
        if d.hero:
            d.mark((0.117, 0, 0.326), NY, Z, 0.256, 0.116, black, 0.023)
            d.roundel((0.119, 0, 0.326), NY, Z, 0.092, cream)
            for j in range(5):
                d.mark((0.102, 0, -0.144 + 0.081*j), NY, Z, 0.267, 0.006, belt)
            for s in (-1, 1):
                with d.at(ORIGIN, flip(s)):
                    d.wire([(-0.06, 0.158, 0.236), (0.018, 0.211, 0.232), (0.116, 0.192, 0.169),
                            (0.133, 0.216, 0.081), (0.15, 0.233, -0.137),
                            (0.141, 0.218, -0.252)], 0.017, caution)
                    d.case((0.111, 0.212, -0.044), (0.092, 0.081, 0.44), carbon, 0.028, graphite)
                    d.box((0.153, 0.215, -0.077), (0.013, 0.044, 0.191), marigold)
                    d.box((0.161, 0.215, -0.116), (0.026, 0.057, 0.071), graphite, 0.006, titanium)
    if not d.near:
        return
    for s in (-1, 1):
        with d.at(ORIGIN, flip(s)):
            d.case((-0.117, 0.251, 0.879), (0.459, 0.075, 0.196), carbon, 0.024, graphite)
            d.case((0.021, 0.389, 0.768), (1.097, 0.196, 0.394), steelblue, 0.049, carbon)
            d.case((0.362, 0.332, 0.973), (0.307, 0.178, 0.161), carbon, 0.019, graphite)
            d.rod((0.385, 0.234, 1.051), (0.385, 0.419, 1.025), 0.061, titanium,
                  d.option(14, 6), caps=(steelblue, slate))
            if d.hero:
                with d.at((0.496, 0.209, 0.583), tuple(
                    tuple(v) for v in (np.asarray(rot_y(-11.0)) @ np.asarray(rot_z(4.0))))):
                    d.box((0, 0, -0.027), (0.221, 0.147, 0.037), titanium, 0.011, slate)
                    for i in range(5):
                        d.box((-0.081+0.041*i, 0, -0.0075), (0.022, 0.128, 0.016), belt)
                d.rod((0.494, 0.209, 0.529), (0.491, 0.209, 0.566), 0.048, graphite, 10)
                d.rivet((0.385, 0.233, 1.051), NY, 0.028, nickel, True)
                d.case((-0.026, 0.38, 0.967), (0.389, 0.148, 0.039), belt, 0.016, vinyl)
                d.mark((-0.026, 0.38, 0.989), Y, X, 0.101, 0.278, black, 0.021)
                for j in range(10):
                    d.mark((-0.134+0.025*j, 0.38, 0.991), Y, X, 0.087, 0.009, vinyl)
                d.wire([(-0.477, 0.347, 0.964), (-0.393, 0.366, 1.039), (-0.233, 0.369, 1.032),
                        (-0.186, 0.36, 0.961)], 0.019, titanium)
    if d.hero:
        d.case((-0.122, 0, 0.913), (0.455, 0.406, 0.041), carbon, 0.016, belt)
        for i in range(5):
            d.mark((-0.276+0.081*i, 0, 0.936), Y, X, 0.291, 0.007, graphite)
        d.mark((0.467, 0, 0.5231), Y, X, 0.597, 0.513, boot)
        d.box((0.433, 0, 0.576), (0.684, 0.091, 0.103), graphite, 0.017, slate)
        d.rod((0.387, 0, 0.626), (0.69, 0, 0.626), 0.023, carbon)
        for i in range(2):
            d.rod((0.457+0.138*i, 0, 0.626), (0.478+0.138*i, 0, 0.626), 0.026, nickel)


def build(level):
    d = Rescue(level)
    fairing(d)
    cowling(d)
    prow(d)
    stern(d)
    seat(d)
    canopy(d)
    for s in (-1, 1):
        with d.at(ORIGIN, flip(s)):
            bank(d)
            livery(d, s)
            rail(d)
            headlight(d, s)
            if not d.far:
                (rescue_pack if s > 0 else lifering)(d)
            elif s < 0:
                d.lathe((-0.42, 0.881, 1.124), Z, [(-0.094, 0.339), (0.035, 0.339),
                        (0.036, 0.199)], tangerine, 8, caps=False)
            else:
                d.box((-0.625, 0.895, 1.128), (0.676, 0.395, 0.267), red)
        mount(d, s)
    if d.near:
        fittings(d)
    if d.hero:
        d.chips(634)
    return d
