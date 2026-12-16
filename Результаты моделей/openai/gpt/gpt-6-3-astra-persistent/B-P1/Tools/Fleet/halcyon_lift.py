"""Flight and lifting machinery for HALCYON 82."""

from functools import partial
from math import cos, radians, sin, tau

from drydock import (
    NX,
    NY,
    NZ,
    ORIGIN,
    Dock,
    X,
    Y,
    Z,
    alloy,
    graph,
    ink,
    iron,
    move,
    rot_x,
    scale,
    seal,
    steel,
)
from halcyon_finish import (
    apricot,
    bulb,
    coral,
    edge,
    fairing,
    inside,
    pearl,
    pitchblack,
    red,
    redice,
    saffron,
    sea,
    shell,
    sill,
    slate,
    spine,
    spot,
    titanium,
    tough,
    weave,
    wick,
)

POD = [
    (-3.808, 0.562),
    (-3.551, 0.612),
    (-3.415, 0.601),
    (-3.062, 0.682),
    (-2.911, 0.731),
    (-2.523, 0.848),
    (-2.136, 0.964),
    (-1.743, 1.016),
    (-1.618, 1.024),
    (-1.111, 1.092),
    (-0.975, 1.106),
    (0.919, 1.106),
    (1.064, 1.069),
    (1.724, 1.026),
    (1.85, 0.981),
    (2.12, 0.941),
    (2.277, 0.918),
    (2.422, 0.863),
    (2.487, 0.767),
    (2.542, 0.602),
    (2.664, 0.549),
    (2.722, 0.52),
    (2.769, 0.434),
    (3.624, 0.368),
]
POD_MAT = [
    titanium,
    sea,
    iron,
    titanium,
    spine,
    red,
    coral,
    saffron,
    shell,
    edge,
    shell,
    fairing,
    coral,
    apricot,
    spine,
    edge,
    fairing,
    shell,
    sea,
    iron,
    titanium,
    sill,
    pitchblack,
]


def pod(lod):
    d = Dock(lod, 829)
    n = (20, 12, 9, 6)[lod]
    keys = (
        range(len(POD)),
        [0, 2, 4, 6, 8, 10, 11, 12, 14, 16, 18, 20, 22, 23],
        [0, 4, 6, 10, 11, 14, 18, 20, 23],
        [0, 5, 10, 13, 18, 23],
    )[lod]
    d.lathe(ORIGIN, X, [POD[i] for i in keys], sea, n, bands=[POD_MAT[i] for i in keys[:-1]], caps=(pitchblack, iron))
    if lod < 2:
        # The forward mast carries each rotor well clear of the leading edge
        # through the conversion from forward flight to high-lift flight.
        d.lathe(
            ORIGIN,
            X,
            [(2.919, 0.402), (2.976, 0.483), (3.271, 0.482), (3.317, 0.401)],
            titanium,
            n // 2,
            [sill, titanium, spine],
            caps=False,
        )
        if not lod:
            d.rod((3.028, 0.0, 0.0), (3.112, 0.0, 0.0), 0.501, apricot, 10, caps=False)
    # Cooling duct lip. The reverse profile sweeps down inside the open vent.
    if lod < 2:
        d.lathe(
            ORIGIN,
            X,
            [(-3.531, 0.392), (-3.808, 0.482), (-3.81, 0.562)],
            titanium,
            n,
            bands=[inside, steel],
            caps=False,
        )
        d.lathe(
            ORIGIN,
            X,
            [(-3.823, 0.211), (-3.91, 0.307), (-3.798, 0.446)],
            pitchblack,
            n,
            bands=[titanium, inside],
            caps=(seal, None),
        )
        d.rod((-3.938, 0, 0), (-3.911, 0, 0), 0.192, bulb, 8)
    if lod >= 2:
        d.rod((-3.807, 0.0, 0.0), (-3.89, 0.0, 0.0), 0.219, bulb, 6, caps=(None, bulb))
    if lod >= 3:
        return d
    for side in (-1, 1):
        axis = scale(Y, side)
        d.lathe(
            ORIGIN,
            axis,
            [(0.782, 0.792), (1.036, 0.763), (1.173, 0.626)],
            iron,
            (16, 10, 7)[lod],
            [spine, alloy],
            caps=(None, sea),
        )
        if lod == 2:
            d.mark((0.0, side * 1.178, 0.0), scale(X, side), Z, 0.481, 0.481, apricot, 0.108)
            # Collapse the nacelle chines to a short rib with a bright strip.
            d.box((-0.413, 0.0, side * 1.111), (2.817, 0.62, 0.319), sea)
            d.mark((-0.46, 0.0, 1.284 * side), scale(Y, side), X, 0.218, 1.43, wick)
            continue
        d.lathe(
            ORIGIN,
            axis,
            [(1.173, 0.512), (1.215, 0.442), (1.237, 0.283)],
            spine,
            (16, 10)[lod],
            [tough, spine],
            caps=(None, iron),
        )
        d.rod(move(ORIGIN, axis, 1.236), move(ORIGIN, axis, 1.247), 0.209, apricot, 8)
        d.rod(move(ORIGIN, axis, 1.239), move(ORIGIN, axis, 1.261), 0.101, sill, 8)
        if lod:
            continue
        for i in range(10):
            phi = tau * i / 10
            d.buckle((0.561 * cos(phi), side * 1.173, 0.561 * sin(phi)), axis, 0.047, titanium)
    if lod >= 2:
        return d
    # Swept chines blend the gearbox into outer panels.
    for sign in (-1, 1):
        with d.at(ORIGIN, (X, Y, scale(Z, sign))):
            rows = [
                (-3.034, 0.141, 0.616, 0.218),
                (-2.291, 0.307, 0.836, 0.322),
                (-1.515, 0.483, 0.961, 0.319),
                (0.677, 0.477, 1.017, 0.278),
                (1.44, 0.294, 1.038, 0.141),
                (2.365, 0.197, 0.828, 0.115),
            ]
            rings = [
                [(x, a * w, z + b * h) for a, b in ((-1, -1), (1, -1), (1, 0), (0.684, 0.91), (-0.667, 0.91), (-1, 0))]
                for x, w, z, h in rows
            ]
            d.loft(rings, sea, rows=lambda i, j: shell if j == 3 and i > 1 else spine if j <= 1 else sea, caps=True)
            d.box((-0.461, 0.0, 1.278), (1.486, 0.457, 0.089), spine, 0.029 if not lod else 0)
            d.mark((-0.46, 0.0, 1.334), Y, X, 0.172, 1.273, wick, 0.047)
            if not lod:
                for i in (-1, 0, 1):
                    d.mark((-0.46 + i * 0.411, 0.0, 1.339), Y, X, 0.221, 0.053, sea)
                d.mark((-0.46, 0.0, 1.349), Y, X, 0.041, 1.228, pearl)
    if lod:
        return d
    for x, r, mat in (
        (-3.421, 0.617, steel),
        (-2.136, 0.982, sea),
        (-1.114, 1.123, steel),
        (0.931, 1.114, sea),
        (1.831, 1.015, steel),
        (2.231, 0.944, slate),
    ):
        d.rod((x - 0.034, 0, 0), (x + 0.034, 0, 0), r, mat, n, caps=False)
    for i in range(12):
        with d.at(ORIGIN, rot_x(30.0 * i + 15.0)):
            if i % 6 not in (2, 3):
                d.bar((-3.246, 0.662, 0), (-2.213, 0.967, 0), 0.126, 0.089, sea, 0.013)
            d.box((1.881, 1.011, 0.0), (0.325, 0.068, 0.121), titanium)
            d.mark((1.916, 1.052, 0.0), X, Z, 0.242, 0.079, pitchblack)
            d.bar((-3.818, 0.154, 0), (-3.851, 0.451, 0.017), 0.051, 0.053, steel)
    for i in (-1, 1):
        for j in (-1, 1):
            with d.at(ORIGIN, (X, scale(Y, i), scale(Z, j))):
                res = [(-2.524, 0.671, 0.533), (-1.394, 0.747, 0.791), (-0.641, 0.776, 0.794), (0.849, 0.776, 0.794)]
                d.hose(res, 0.044, sea, 6)
                d.bar((-1.91, 0.81, 0.513), (-1.261, 0.942, 0.506), 0.18, 0.366, spine, 0.034)
    return d


# A planform with a broad root, tapered high-speed outboard panel and a
# swept, slightly drooped tip. Distance, axial load, sweep, chord, twist.
BLADE = [
    (0.516, -0.027, -0.004, 0.303, 39.0),
    (0.891, -0.031, 0.0, 0.445, 36.0),
    (1.104, -0.041, -0.003, 0.586, 34.0),
    (1.443, -0.026, 0.018, 0.836, 32.0),
    (1.891, -0.015, 0.042, 0.944, 31.0),
    (2.661, 0.021, 0.062, 0.957, 29.0),
    (4.38, 0.096, 0.142, 0.831, 21.0),
    (5.386, 0.153, 0.213, 0.723, 17.0),
    (5.827, 0.174, 0.307, 0.686, 15.0),
    (6.126, 0.201, 0.452, 0.631, 14.0),
    (6.328, 0.207, 0.551, 0.551, 13.0),
    (6.572, 0.143, 0.674, 0.443, 11.0),
    (6.684, 0.064, 0.781, 0.288, 8.0),
]
BLADE_MAT = [sill, titanium, spine, coral, weave, weave, weave, sea, shell, spine, saffron, coral]


def prop(lod, left=False):
    d = Dock(lod, 682)
    n = (18, 12, 8, 6)[lod]
    if lod < 2:
        profile = [(-0.337, 0.299), (-0.283, 0.466), (-0.164, 0.513), (0.229, 0.507), (0.472, 0.373), (0.651, 0.101)]
        mats = [iron, sea, spine, coral, shell]
    else:
        profile = [(-0.329, 0.393), (0.068, 0.519), (0.627, 0.147)]
        mats = [spine, coral]
    d.lathe(ORIGIN, X, profile, spine, n, mats, caps=(sill, steel))
    keys = (range(len(BLADE)), (0, 2, 4, 6, 8, 10, 12), (0, 3, 5, 7, 10, 12), (0, 4, 8, 12))[lod]
    sections = (
        [
            (-0.5, -0.001),
            (-0.431, -0.048),
            (-0.127, -0.067),
            (0.463, -0.021),
            (0.498, 0.012),
            (0.073, 0.071),
            (-0.268, 0.079),
            (-0.462, 0.044),
        ],
        [(-0.5, 0.0), (-0.166, -0.066), (0.48, -0.02), (0.48, 0.021), (-0.218, 0.084)],
        [(-0.5, 0.0), (-0.08, -0.064), (0.48, -0.012), (-0.181, 0.082)],
        [(-0.5, 0.0), (0.478, -0.012), (-0.163, 0.098)],
    )[lod]
    rings = []
    for i in keys:
        radial, x, z, c, twist = BLADE[i]
        a = radians(twist)
        ring = []
        for u, w in sections:
            ring.append((x + c * (-u * sin(a) + w * cos(a)), radial, z + c * (u * cos(a) + w * sin(a))))
        rings.append(ring)
    for j in range(3):
        with d.at(ORIGIN, (X, Y, NZ if left else Z)), d.at(ORIGIN, rot_x(j * 120.0)):

            def paint(i, k):
                row = keys[i]
                if not lod and k == 0 and 4 <= row <= 7:
                    return titanium
                return BLADE_MAT[row]

            d.loft(rings, weave, rows=paint, caps=(iron, shell), smooth=lod < 3)
            if lod >= 3:
                continue
            if lod < 2:
                d.lathe(
                    ORIGIN,
                    Y,
                    [(0.394, 0.209), (0.612, 0.177), (0.69, 0.235), (0.812, 0.257), (0.919, 0.223)],
                    graph,
                    10 if not lod else 7,
                    [iron, steel, spine, sea],
                    caps=(None, iron),
                )
            else:
                d.rod((0, 0.389, 0), (0, 0.826, 0), 0.23, edge, 5, caps=(None, spine))
            if lod:
                continue
            d.rod((0, 0.606, 0), (0, 0.658, 0), 0.239, apricot, 10)
            d.rod((0, 0.793, 0), (0, 0.857, 0), 0.271, titanium, 10)
            d.bar((-0.165, 0.819, 0.114), (-0.239, 0.478, 0.382), 0.067, 0.064, steel)
            d.buckle((0.164, 0.757, 0), X, 0.064, steel, 6)
            d.buckle((-0.164, 0.757, 0), NX, 0.064, steel, 6)
    return d


def flap(lod):
    d = Dock(lod)
    sections = [
        [
            (-1.334, -0.033),
            (-0.61, -0.126),
            (-0.095, -0.118),
            (0.056, -0.037),
            (0.054, 0.061),
            (-0.143, 0.161),
            (-0.57, 0.156),
            (-1.334, 0.04),
        ],
        [(-1.334, -0.033), (-0.5, -0.133), (0.03, -0.078), (0.03, 0.078), (-0.23, 0.158), (-1.334, 0.04)],
        [(-1.334, -0.033), (-0.112, -0.118), (0.038, 0.0), (-0.19, 0.163), (-1.334, 0.04)],
    ][lod]
    ys = [-3.08, -2.631, -2.443, 2.443, 2.631, 3.08] if lod < 2 else [-3.08, 3.08]
    rings = [[(x, y, z) for x, z in sections] for y in ys]

    def paint(i, k):
        if not lod and i in (0, 4):
            return red
        if lod < 2 and i in (1, 3):
            return saffron
        if k < 2:
            return sea
        return fairing

    d.loft(rings, shell, paint, caps=(edge, edge))
    if lod:
        return d
    for s in (-1, 1):
        for a in (0.086, 1.675, 2.465):
            y = s * a
            d.bar((-1.329, y, -0.021), (-0.302, y, -0.133), 0.035, 0.035, spine)
            d.bar((-1.329, y, 0.022), (-0.49, y, 0.169), 0.029, 0.026, titanium)
    for y in (-2.712, 0.0, 2.712):
        d.box((-0.367, y, -0.133), (0.632, 0.243, 0.122), edge, 0.027)
        d.mark((-0.484, y, -0.2), NY, X, 0.127, 0.281, spine)
    return d


def door(lod):
    d = Dock(lod, 8264)
    center = (0.0, -1.087, 0.0)
    if lod == 3:
        d.box(center, (8.472, 2.124, 0.225), coral)
        return d
    d.box(center, (8.456, 2.124, 0.225), coral, 0.047 if lod < 2 else 0, edge)
    d.mark((0.0, -1.083, -0.128), NY, X, 1.828, 7.53, spine, 0.162)
    d.mark((0.0, -1.079, -0.139), NY, X, 1.53, 6.966, red, 0.119)
    d.mark((0.0, -1.087, 0.122), Y, X, 1.866, 8.084, sea, 0.118)
    d.mark((0.0, -2.0, 0.135), Y, X, 0.089, 7.798, wick)
    d.mark((0.0, -1.985, -0.134), NY, X, 0.127, 8.057, saffron)
    # Double-ended guidance arrows read from either side of the pass.
    for sign in (-1, 1):
        for x in (2.162, 2.812):
            p = (x * sign, -1.082, -0.151)
            d.plate(
                p,
                scale(NY, sign),
                scale(X, sign),
                [(-0.743, 0.48), (-0.743, 0.162), (0.0, -0.43), (0.743, 0.162), (0.743, 0.48), (0.0, -0.121)],
                shell,
                True,
            )
        if lod >= 2:
            continue
        d.mark((sign * 3.873, -1.075, -0.12), NY, X, 1.463, 0.17, tough, 0.038)
        d.mark((sign * 3.925, -1.074, 0.136), Y, X, 1.636, 0.094, saffron)
    d.mark((0.0, -1.078, -0.149), NY, X, 1.284, 2.867, spine, 0.152)
    d.logo((0.0, -1.081, -0.157), NY, X, 0.779, shell)
    if lod >= 2:
        return d
    d.mark((0.0, -1.034, 0.137), Y, X, 1.323, 7.484, inside, 0.113)
    for i in range(-3, 4):
        x = i * 1.052
        d.mark((x, -1.064, 0.154), Y, X, 1.22, 0.911, slate, 0.123)
        d.mark((x, -1.027, 0.165), Y, X, 0.943, 0.782, sea, 0.149)
    if lod:
        return d
    for i in range(8):
        x = -3.685 + i * 1.054
        d.box((x, -1.069, 0.158), (0.082, 1.636, 0.087), titanium)
        d.box((x, -1.939, 0.161), (0.164, 0.278, 0.091), sill)
        d.box((x, -0.22, 0.158), (0.081, 0.255, 0.087), alloy)
        d.mark((x, -1.966, -0.143), NY, X, 0.127, 0.072, spine)
        d.buckle((x, -0.268, -0.149), NZ, 0.036, steel, 5)
    for x in (-3.89, -1.841, 0.0, 1.841, 3.89):
        d.rod((x - 0.178, 0.0, 0.0), (x + 0.174, 0.0, 0.0), 0.125, sea, 10)
        d.rod((x - 0.068, 0.0, 0.0), (x + 0.066, 0.0, 0.0), 0.137, titanium, 10)
        d.box((x, -0.189, 0.0), (0.262, 0.363, 0.283), edge, 0.022)
    for q in (-1, 1):
        d.mark((q * 1.681, -1.084, -0.154), NY, X, 1.657, 0.075, titanium)
        d.mark((q * 3.841, -1.104, -0.158), NY, X, 0.243, 0.243, spine, 0.047)
        d.mark((q * 3.838, -1.107, -0.168), NY, X, 0.116, 0.111, bulb, 0.026)
        d.label((q * 2.08, -1.024, 0.191), Y, X, "STAND OFF", 0.151, ink, width=0.562, slant=0.111)
    return d


def hoist(lod):
    d = Dock(lod, 82)
    d.box((0.0, 0.0, 0.019), (1.708, 1.063, 0.214), sea, 0.058 if not lod else 0, edge)
    d.box((0.0, 0.0, 0.16), (0.853, 0.549, 0.169), saffron, 0.052 if not lod else 0)
    for k in (-1, 1):
        d.box((0.0, k * 0.498, -0.066), (1.604, 0.099, 0.272), apricot, 0.032 if not lod else 0)
        if lod >= 2:
            continue
        d.mark((0.0, k * 0.553, -0.069), scale(X, k), Z, 1.273, 0.114, spine, 0.028)
        d.mark((0.0, k * 0.568, -0.069), scale(X, k), Z, 0.858, 0.057, wick)
        d.box((k * 0.548, 0.0, 0.147), (0.193, 0.861, 0.099), titanium)
        d.box((k * 0.783, 0.0, 0.028), (0.194, 0.837, 0.214), spine)
        d.mark((k * 0.887, 0.0, 0.027), scale(Y, -k), Z, 0.606, 0.095, bulb)
        d.mark((k * 0.557, 0.0, -0.094), NY, X, 0.813, 0.076, spine)
        for s in (-1, 1):
            p = (k * 0.548, s * 0.313, 0.186)
            d.rod(p, move(p, Z, 0.108), 0.088, pitchblack, 8)
            d.rod(move(p, Z, 0.091), move(p, Z, 0.122), 0.094, red, 8)
            if not lod:
                d.box((k * 0.526, s * 0.531, -0.04), (0.168, 0.146, 0.351), slate, 0.031)
                d.mark((k * 0.526, s * 0.615, -0.077), scale(X, s), Z, 0.094, 0.133, coral)
                d.buckle((k * 0.523, s * 0.619, 0.03), scale(Y, s), 0.046, steel, 6)
    return d


def cables(lod):
    d = Dock(lod)
    for s in (-1, 1):
        for k in (-1, 1):
            d.rod((s * 0.548, k * 0.313, 0.0), (s * 0.548, k * 0.313, 1.0), 0.043, titanium, 5, caps=False)
            d.rod((s * 0.607, k * 0.313, 0.0), (s * 0.607, k * 0.313, 1.0), 0.019, spine, 4, caps=False)
    return d


def lamp(lod):
    d = Dock(lod)
    n = (20, 12, 8)[lod]
    if lod < 2:
        profile = [
            (-0.631, 0.114),
            (-0.566, 0.361),
            (-0.374, 0.545),
            (-0.141, 0.607),
            (0.136, 0.609),
            (0.357, 0.543),
            (0.429, 0.466),
            (0.583, 0.447),
            (0.639, 0.408),
            (0.735, 0.394),
            (0.77, 0.347),
        ]
        mats = [spine, titanium, edge, spine, sea, edge, apricot, sill, spine, titanium]
    else:
        profile = [(-0.586, 0.297), (-0.257, 0.57), (0.229, 0.588), (0.501, 0.473), (0.77, 0.398)]
        mats = [sill, spine, tough, edge]
    d.lathe(ORIGIN, X, profile, graph, n, bands=mats, caps=(seal, spot))
    if lod >= 2:
        return d
    for sign in (-1, 1):
        ax = scale(Y, sign)
        d.lathe(
            ORIGIN,
            ax,
            [(0.508, 0.293), (0.622, 0.261), (0.647, 0.205)],
            graph,
            10,
            bands=[sea, titanium],
            caps=(None, spine),
        )
        d.buckle((0, sign * 0.644, 0), ax, 0.108, apricot, 8)
    d.rod((0.766, 0, 0), (0.783, 0, 0), 0.224, bulb, 12)
    d.rod((0.778, 0, 0), (0.798, 0, 0), 0.165, spot, 12)
    if not lod:
        for i in range(12):
            q = tau * i / 12
            a = (0.768, 0.291 * cos(q), 0.291 * sin(q))
            d.rod(a, move(a, X, 0.017), 0.053, pearl, 6)
            d.bar((0.469, 0.469 * cos(q), 0.469 * sin(q)), (0.691, 0.422 * cos(q), 0.422 * sin(q)), 0.021, 0.028, sea)
    return d


def beacon(lod):
    d = Dock(lod)
    d.lathe(
        ORIGIN,
        NZ,
        [(0.026, 0.218), (0.16, 0.244), (0.264, 0.164), (0.292, 0.076)],
        wick,
        10,
        bands=[redice, wick, bulb],
        caps=(None, bulb),
    )
    return d


MOVING = {
    "halcyon_pod": pod,
    "halcyon_left": partial(prop, left=True),
    "halcyon_right": prop,
    "halcyon_flap": flap,
    "halcyon_door": door,
    "halcyon_hoist": hoist,
    "halcyon_cables": cables,
    "halcyon_lamp": lamp,
    "halcyon_beacon": beacon,
}
