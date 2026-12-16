"""Counter-rotating composite impellers and vectored tail assemblies."""

from math import cos, sin, tau

from drydock import NX, NY, P, ORIGIN, X, Y, Z, move, rot_x, scale
from ray_finish import (
    Rescue, aqua, black, brass, carbon, caution, chromium, cold, coral, cream, flip, frost, graphite, ivory,
    nickel, red, scarlet, signal, slate, steelblue, tail, titanium, vermilion, white, oxblood,
)
from ray_stage import FAN, mirror


def section(r, width, angle, pitch, thick, level):
    # A circular span parameter keeps the swept blade tips concentric
    # throughout the rotation. The nose and trailing lip differ in profile.
    samples = (
        ((-0.50, -0.02), (-0.39, 0.53), (0.11, 0.66), (0.5, 0.08), (0.29, -0.245), (-0.30, -0.412))
        if level == 0 else
        ((-0.50, 0.0), (-0.23, 0.58), (0.5, 0.05), (-0.04, -0.31))
    )
    return [(u * width * pitch + v * thick,
             r * sin(angle + width * u / r), r * cos(angle + width * u / r))
            for u, v in samples]


def impeller(d, damaged=False):
    stages = d.option(
        ((0.108, 0.081, 0.000, 0.95, 0.040), (0.181, 0.117, 0.006, 0.701, 0.038),
         (0.341, 0.156, 0.033, 0.467, 0.031), (0.494, 0.174, 0.102, 0.35, 0.025),
         (0.532, 0.170, 0.133, 0.341, 0.024), (0.549, 0.163, 0.157, 0.335, 0.023),
         (0.573, 0.149, 0.195, 0.312, 0.022), (0.601, 0.109, 0.244, 0.28, 0.021)),
        ((0.101, 0.079, 0.0, 0.87, 0.048), (0.352, 0.156, 0.04, 0.43, 0.038),
         (0.526, 0.172, 0.121, 0.342, 0.029), (0.600, 0.115, 0.236, 0.28, 0.023)),
        ((0.114, 0.088, 0.0, 0.84, 0.061), (0.444, 0.168, 0.089, 0.44, 0.037),
         (0.594, 0.147, 0.217, 0.34, 0.029)),
    )
    colors = d.option([titanium, slate, steelblue, ivory, carbon, caution, frost],
                      [titanium, slate, cream], [slate, titanium])
    for j in range(7):
        with d.at(ORIGIN, rot_x(360.0 * j / 7.0)):
            if damaged and j in (0, 1):
                continue
            if d.far:
                for s in (-1, 1):
                    d.face([(s*0.017, -0.044, 0.069), (s*0.017, 0.051, 0.069),
                            (s*0.021, 0.157, 0.562), (s*0.021, -0.009, 0.586)], slate, scale(X, s))
                continue
            shapes = [section(*args, d.lod) for args in stages]
            if damaged and j == 6:
                shapes = [shape for shape, args in zip(shapes, stages) if args[0] < 0.494]
                shapes.append(section(0.494, 0.174, 0.102, 0.35, 0.025, d.lod))
            d.loft(shapes, slate, colors, caps=(None, titanium))
            if d.hero and len(shapes) > 5:
                # Light strips follow the actual outer aerodynamic skin.
                for a, b in ((4, 5), (5, 0)):
                    quad = [shapes[4][a], shapes[4][b], shapes[5][b], shapes[5][a]]
                    d.face([move(p, NX, 0.0014) for p in quad], cold, NX)
    # Right and left skins share the same sealed bronze hub but the airfoil
    # handedness follows the spin direction.
    n = d.option(18, 12, 8, 5)
    prof = d.option(
        [(-0.141, 0.091), (-0.119, 0.139), (-0.097, 0.152), (-0.083, 0.152),
         (-0.064, 0.143), (0.068, 0.143), (0.085, 0.121)],
        [(-0.135, 0.126), (-0.086, 0.154), (0.073, 0.139)],
        [(-0.117, 0.151), (0.085, 0.137)],
    )
    bands = d.option([graphite, titanium, aqua, graphite, steelblue, titanium], [titanium, steelblue], [slate])
    d.lathe(ORIGIN, X, prof, steelblue, n, bands, (slate, black))
    if d.hero:
        d.rod((-0.149, 0, 0), (-0.136, 0, 0), 0.075, carbon, 16, caps=(carbon, None))
        d.buckle((-0.149, 0, 0), NX, 0.046, nickel, 8)
        d.buckle((-0.1665, 0, 0), NX, 0.027, graphite, 6)
        for j in range(7):
            with d.at(ORIGIN, rot_x(j * 360 / 7.0)):
                d.face([(-0.119, -0.011, 0.142), (-0.119, 0.011, 0.142),
                        (-0.142, 0.008, 0.093), (-0.142, -0.008, 0.093)], chromium, (-1, 0, 1))
    return d


def fan(level, side):
    d = Rescue(level)
    with d.at(ORIGIN, flip(side)):
        impeller(d)
    return d


def wrapped(d, sign):
    # Registration and wind-direction chevron conform to the cylinder,
    # including the surface normals. The lacquer extends across both seams.
    ink = Rescue()
    for r, w, h, k, mat in ((0.748, 0.151, 0.182, 0.031, cream),
                            (0.750, 0.139, 0.17, 0.024, red),
                            (0.752, 0.134, 0.162, 0.018, ivory)):
        zs = [-h, k-h, -0.1, -0.05, 0.0, 0.05, 0.10, h-k, h]
        for a, b in zip(zs, zs[1:]):
            def line(z):
                length = w - max(0.0, abs(z) + k - h)
                return [(0.031 + s * length, r, z) for s in (-1, 1)]
            ink.face(line(a) + line(b)[::-1], mat, Y)
    with ink.at((0.031, 0.759, 0.021), (scale(X, sign), Y, Z)):
        ink.label(ORIGIN, X, Z, "08", 0.167, steelblue, width=0.594, slant=0.094)
        ink.label((0, 0.002, -0.123), X, Z, "RAY", 0.043, red, width=0.821, slant=0.122)
        ink.mark((0, 0.002, 0.12), X, Z, 0.208, 0.009, red)
    ids = []
    for x, r, h, nx, ny, nz, u, v, rough, metal, emit, code, b, g, a in ink.v:
        angle = h / r
        q = cos(angle)
        s = sin(angle)
        point = (x, r*q, r*s)
        normal = (nx, ny*q - nz*s, ny*s + nz*q)
        ids.append(d.vert(point, normal, P((b, g, a), rough, metal, emit, code), (u, v)))
    for i, j, k in ink.f:
        d.tri(ids[i], ids[j], ids[k])


def casing(d):
    profile = d.option(
        [(-0.325, 0.702), (-0.319, 0.724), (-0.277, 0.742), (-0.244, 0.743),
         (-0.222, 0.743), (-0.177, 0.745), (0.211, 0.745), (0.266, 0.739),
         (0.315, 0.720), (0.344, 0.677), (0.339, 0.653), (0.310, 0.630),
         (0.233, 0.615), (0.152, 0.615), (-0.112, 0.615), (-0.267, 0.627),
         (-0.314, 0.646), (-0.325, 0.667), (-0.325, 0.702)],
        [(-0.325, 0.699), (-0.266, 0.743), (0.231, 0.745), (0.341, 0.685), (0.304, 0.626),
         (0.093, 0.615), (-0.252, 0.622), (-0.325, 0.653), (-0.325, 0.699)],
        [(-0.317, 0.709), (-0.196, 0.748), (0.311, 0.731), (0.337, 0.634),
         (-0.277, 0.615), (-0.325, 0.643), (-0.317, 0.709)],
        [(-0.312, 0.745), (0.327, 0.745), (0.327, 0.628), (-0.312, 0.628),
         (-0.316, 0.655), (-0.312, 0.745)],
    )
    colors = d.option(
        [titanium, scarlet, red, cream, coral, red, vermilion, cream, ivory, nickel,
         carbon, steelblue, slate, graphite, steelblue, cold, chromium, scarlet],
        [scarlet, red, cream, slate, carbon, steelblue, cold, vermilion],
        [vermilion, red, cream, graphite, cold, scarlet], [red, cream, graphite, cold, scarlet],
    )
    d.lathe(ORIGIN, X, profile, red, d.option(40, 24, 16, 10), colors, caps=False)


def collar(d):
    """Annular inspection markings, rim LEDs and external reinforcements."""
    if d.near:
        for i in range(8):
            a = tau * i / 8 + 0.081
            b = tau * (i+1) / 8 - 0.081
            d.radial((-0.328, 0, 0), Y, Z, 0.669, 0.690, a, b,
                     cream if i % 4 in (0, 3) else red if i % 2 else titanium, d.option(5, 3))
    if not d.hero:
        return
    for i in range(8):
        with d.at(ORIGIN, rot_x(i * 45.0 + 22.5)):
            d.box((0.037, 0.743, 0), (0.367, 0.011, 0.042), oxblood, 0.002, vermilion)
            d.box((0.037, 0.750, 0), (0.117, 0.006, 0.022), nickel)
            d.rivet((0.162, 0.749, 0), Y, 0.0097, chromium)
            d.rivet((-0.092, 0.749, 0), Y, 0.0097, chromium)
            d.mark((-0.3301, 0.681, 0), Y, Z, 0.021, 0.027, ivory)
        with d.at(ORIGIN, rot_x(i * 45.0)):
            d.rivet((-0.325, 0.686, 0), NX, 0.017, titanium)
    # The leeward ring carries a run of individually visible cyan lamps.
    for j in range(18):
        theta = j * tau / 18 + 0.041
        d.radial((-0.284, 0, 0), Y, Z, 0.620, 0.631, theta, theta + 0.267, aqua, 3)
    for i in (27, 154, 207, 334):
        with d.at(ORIGIN, rot_x(i)):
            d.box((-0.279, 0.719, 0.0), (0.119, 0.057, 0.126), slate, 0.011, titanium)
            d.mark((-0.340, 0.721, 0.0), Y, Z, 0.033, 0.091, black, 0.007)
            d.mark((-0.342, 0.721, 0.0), Y, Z, 0.022, 0.064, tail, 0.003)


def stator(d):
    if d.far:
        return
    # A stationary bearing pod hangs within the forward wire guard.
    d.lathe(ORIGIN, X, d.option(
        [(0.081, 0.099), (0.127, 0.128), (0.198, 0.128), (0.257, 0.110),
         (0.289, 0.074), (0.294, 0.064)],
        [(0.077, 0.129), (0.256, 0.116), (0.286, 0.076)],
        [(0.094, 0.125), (0.265, 0.115)]), titanium, d.option(20, 10, 7),
        d.option([graphite, slate, nickel, scarlet, cream], [slate, cream], [slate]),
        (None, red))
    for j in range(d.option(6, 6, 3)):
        with d.at(ORIGIN, rot_x(j * (60.0 if d.near else 120.0))):
            a, b = (0.184, 0.109, 0.001), (0.271, 0.614, 0.13)
            d.bar(a, b, 0.062, 0.038, steelblue, up=Z)
            if d.hero:
                d.mark((0.302, 0.536, 0.112), NY, Z, 0.098, 0.019, ivory)
                d.box((0.268, 0.589, 0.125), (0.071, 0.059, 0.069), slate)
    if d.hero:
        d.roundel((0.297, 0, 0), NY, Z, 0.061, white)
        for r in (0.223, 0.393, 0.549):
            d.lathe(ORIGIN, X, [(0.219, r), (0.241, r+0.009), (0.246, r), (0.229, r-0.007)],
                    graphite, 24, [titanium, slate, graphite], caps=False)
        for j in range(6):
            with d.at(ORIGIN, rot_x(j * 60.0 + 24.0)):
                d.rod((0.229, 0.084, 0), (0.235, 0.626, 0), 0.0059, graphite, 5, caps=False)


def pivots(d):
    if d.far:
        for s in (-1, 1):
            d.box((-0.417, 0, 0.629*s), (0.327, 0.077, 0.119), graphite)
        return
    for s in (-1, 1):
        with d.at(ORIGIN, (X, Y, scale(Z, s))):
            # External fork holds each steering vane outside the pitch vanes.
            d.panel([(-0.601, 0.657), (-0.529, 0.634), (-0.264, 0.649),
                     (-0.221, 0.727), (-0.254, 0.748), (-0.421, 0.742), (-0.601, 0.706)],
                    0.0, 0.092, graphite, 0.009, titanium)
            if d.near:
                d.rod((-0.542, 0.0, 0.592), (-0.542, 0.0, 0.719),
                      0.041, slate, d.n, caps=(None, nickel))
            if d.hero:
                d.buckle((-0.542, 0, 0.72), Z, 0.024, brass)
                d.box((-0.346, 0.0, 0.735), (0.139, 0.065, 0.031), red, 0.008, scarlet)
    if d.hero:
        d.rod((-0.284, 0.597, 0), (-0.284, 0.726, 0), 0.032, graphite, 8)
        d.rod((-0.284, -0.597, 0), (-0.284, -0.726, 0), 0.032, graphite, 8)


def mount(d, s):
    with d.at(mirror(FAN, s), flip(s)):
        casing(d)
        collar(d)
        stator(d)
        pivots(d)
        if d.near:
            wrapped(d, s)
        if d.near:
            d.box((0.042, 0.0, 0.739), (0.281, 0.216, 0.076), graphite, d.bevel(0.021), slate)
            d.box((0.063, 0.0, 0.784), (0.189, 0.143, 0.046), red, d.bevel(0.011), coral)
            d.mark((0.1586, 0.0, 0.782), NY, Z, 0.103, 0.026, signal)
            d.mark((-0.0325, 0.0, 0.782), Y, Z, 0.115, 0.021, tail)
        if d.hero:
            d.mark((0.046, 0, 0.808), Y, X, 0.087, 0.078, ivory, 0.012)


def gain(level):
    d = Rescue(level)
    groups = d.option(12, 8, 4)
    for j in range(groups):
        a = tau * (j + 0.03) / groups
        b = tau * (j + 0.82) / groups
        d.radial(ORIGIN, Y, Z, 0.648, 0.664, a, b, aqua, d.option(4, 3, 3))
        if d.hero:
            d.radial(ORIGIN, Y, Z, 0.672, 0.681, a, a + 0.186, cold, 2)
    return d


def rudder(level, broken=False):
    d = Rescue(level)
    poly = [(-0.218, -0.472), (-0.056, -0.603), (0.034, -0.604), (0.038, 0.604),
            (-0.047, 0.604), (-0.191, 0.517), (-0.25, 0.267), (-0.245, -0.306)]
    if not d.near and not broken:
        poly = [(-0.207, -0.484), (0.041, -0.604), (0.039, 0.604), (-0.233, 0.486)]
    if broken:
        poly = [(-0.247, -0.231), (-0.214, -0.196), (-0.172, -0.287),
                (-0.111, -0.209), (-0.096, -0.313), (-0.051, -0.26), (0.038, -0.318)] + poly[3:7]
    d.panel(poly, 0, 0.051, scarlet, 0.007, coral, broken)
    if d.far:
        return d
    low = -0.32 if broken else -0.633
    d.rod((0, 0, low), (0, 0, 0.632), 0.033, slate, d.option(10, 6, 4), caps=False)
    for s in (-1, 1):
        with d.at(ORIGIN, flip(s)):
            d.plate((0, 0.0267, 0), X, Z, [(-0.235, 0.274), (-0.044, 0.126),
                                            (-0.044, 0.36), (-0.188, 0.492)], cream)
            if d.near:
                d.mark((-0.146, 0.0279, -0.07), X, Z, 0.139, 0.321, red, 0.009)
                d.serial((-0.141, 0.0291, -0.067), X, Z, "8", 0.175, cream, 0.08)
                d.roundel((-0.138, 0.0281, 0.321), X, Z, 0.079, red)
            if d.hero:
                d.box((-0.141, 0.029, 0.128), (0.163, 0.013, 0.017), titanium)
                for z in [0.484] + ([] if broken else [-0.446]):
                    d.box((-0.047, 0.024, z), (0.12, 0.019, 0.067), graphite)
                    d.rivet((-0.048, 0.033, z), Y, 0.014)
    if d.near:
        d.rod((-0.245, 0, -0.19), (-0.25, 0, 0.231), 0.019, graphite, 6, caps=False)
        d.rod((-0.263, 0, -0.049), (-0.264, 0, 0.191), 0.0095, tail, 6, caps=False)
    return d


def lift(level):
    d = Rescue(level)
    for s in (-1, 1):
        with d.at((0.0, FAN[1] * s, 0.0)):
            profile = d.option([(-0.154, -0.007), (-0.116, -0.017), (0.022, -0.029), (0.061, -0.011),
                                (0.068, 0.006), (0.027, 0.026), (-0.119, 0.013)],
                               [(-0.154, -0.007), (0.04, -0.027), (0.058, 0.022), (-0.146, 0.012)])
            d.panel(profile, 0, 1.172, steelblue, 0.0)
            if not d.far:
                d.rod((0, -0.652, 0), (0, 0.652, 0), 0.031, slate, d.n, caps=False)
                for a in (-1, 1):
                    with d.at(ORIGIN, flip(a)):
                        d.box((-0.146, 0.369, 0), (0.019, 0.367, 0.024), cream)
                        if d.hero:
                            d.box((-0.134, 0.145, 0), (0.036, 0.041, 0.033), caution)
                            d.rod((0, 0.494, 0), (0, 0.557, 0), 0.041, titanium, 10)
                            d.rod((0, 0.56, 0), (0, 0.607, 0), 0.042, red, 10)
                            for j in range(3):
                                y = 0.223 + j * 0.1
                                d.mark((-0.157, y, 0), Y, Z, 0.076, 0.01, slate)
    return d
