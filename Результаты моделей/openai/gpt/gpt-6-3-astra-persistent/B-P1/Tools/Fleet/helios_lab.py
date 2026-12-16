"""On-deck treatment unit, ocean survey glider and electronics bench aboard HELIOS."""

from math import cos, sin, tau

from drydock import NX, NY, ORIGIN, X, Y, Z, add, move, rot_x, scale
from helios_detail import (
    alloy, amber, aqua, black, bronze, charcoal, coral, cream, day, dusk, glass, gray, ice, lit,
    metal, mint, navy, nickel, oil, orange, polished, rescue, saffron, screen, seagreen, shade,
    slate, smoke, tar, teal, white,
)
from helios_gear import pallet
from helios_layout import SIDES


def capsule(d, w, b, h):
    """Cylindrical pressure habitat with reinforced portholes and oxygen cart."""
    z = 1.194
    if not d.form:
        d.box((0., 0., h*0.49), (w, b*0.814, h*0.98), cream)
        return
    pallet(d, w, b)
    for i in SIDES:
        d.box((i*1.63, 0., 0.398), (0.353, 2.113, 0.459), orange,
              0.069 if d.hi else 0., alloy)
    if not d.near:
        d.rod((-2.54, 0., z), (2.54, 0., z), 0.952, cream, 7)
        return
    d.lathe((0., 0., z), X, [(-2.575, 0.486), (-2.504, 0.694), (-2.311, 0.879), (-1.953, 0.947),
                            (1.824, 0.947), (2.186, 0.881), (2.392, 0.718), (2.431, 0.546)],
            cream, 18 if d.hi else 10, [metal, ice, cream, ice, cream, rescue, bronze], (gray, glass))
    for i in SIDES:
        p = i*1.636, 0., z
        d.rod(move(p, NX, 0.092), move(p, X, 0.092), 0.982, rescue, 18 if d.hi else 10, caps=False)
        d.box((i*1.88, 0.892, 1.185), (0.612, 0.643, 1.173), teal,
              0.067 if d.hi else 0., shade)
        d.mark((i*1.88, 1.217, 1.183), X, Z, 0.463, 0.909, dusk)
    d.box((0., 0.934, 0.648), (2.934, 0.341, 0.517), navy, 0.034 if d.hi else 0., gray)
    d.inscription((0., 1.108, 0.662), Y, "PRESSURE", 0.279, white, width=0.754)
    for i in (-1, 0, 1):
        p = 0.869*i, 1.019, 1.331
        d.rod(move(p, NY, 0.281), p, 0.371, gray, 14 if d.hi else 8)
        d.dot(move(p, Y, 0.004), X, Z, 0.309, glass, 16 if d.hi else 8)
        if d.hi:
            d.flare(move(p, Y, 0.007), X, Z, 0.276, 0.305, bronze, 14)
            d.dot(move(p, Y, 0.011), X, Z, 0.221, smoke, 13)
            d.flare(move(p, Y, 0.013), X, Z, 0.211, 0.233,
                    aqua, 6, 0.529, 1.989)
            for k in range(6):
                a = tau*k/6.
                d.bolt(add(p, (0.339*cos(a), 0., 0.339*sin(a))), Y, 0.024)
    if not d.hi:
        return
    for i in SIDES:
        p = i*1.88, 1.221, 1.433
        d.dot(p, X, Z, 0.159, cream, 12)
        d.mark(move(p, Y, 0.003), X, Z, 0.214, 0.076, coral)
        d.mark(move(p, Y, 0.004), X, Z, 0.076, 0.214, coral)
        d.grate((i*1.88, 1.223, 1.031), X, Z, 0.365, 0.262, 4)
        d.hose([(i*1.87, 0.966, 0.841), (i*2.117, 0.999, 0.459),
                (i*2.142, 0.971, 0.331), (i*1.834, 0.916, 0.248),
                (i*1.255, 0.923, 0.251), (i*1.154, 0.953, 0.454)], 0.049, tar, 6)
        d.handle((i*1.544, 0., 2.104), Y, X, 0.635, 0.071, 0.029, bronze)
    d.flare((2.434, 0., z), NY, Z, 0.473, 0.546, polished, 18)
    d.flare((2.438, 0., z), NY, Z, 0.377, 0.439, seagreen, 16)
    d.dot((2.442, 0., z), NY, Z, 0.369, smoke, 18)
    d.rod((-2.571, 0., z), (-2.64, 0., z), 0.273, bronze, 14)
    d.flare((-2.653, 0., z), Y, Z, 0.303, 0.363, coral, 16)
    for i in range(4):
        t = i*tau/4
        d.rod((-2.648, 0., z), (-2.648, 0.326*sin(t), z+0.326*cos(t)), 0.026, coral, 6)


def testbench(d, w, b, h):
    """Pair of deck terminals, bottom pull drawers and a tray of sealed samples."""
    if not d.form:
        d.box((0., 0., h*0.5), (w, b, h), teal)
        return
    d.box((0., 0., 0.514), (w*0.956, b*0.896, 1.028), navy,
          0.038 if d.hi else 0., metal)
    d.box((0., 0., 1.037), (w, b, 0.141), cream, 0.031 if d.hi else 0., alloy)
    d.box((0., 0.684, 1.349), (w*0.895, 0.483, 0.743), seagreen)
    if not d.near:
        return
    for i in (-2, -1, 0, 1, 2):
        x = i*1.113
        d.mark((x, -b*0.448-0.007, 0.531), NX, Z, 1.062, 0.817, coral if i == 1 else teal)
        if d.hi:
            for j in (0.251, 0.527, 0.791):
                d.mark((x, -b*0.448-0.01, j), NX, Z, 1.048, 0.028, navy)
                d.mark((x, -b*0.448-0.013, j-0.037), NX, Z, 0.348, 0.068, gray)
                d.mark((x, -b*0.448-0.017, j-0.021), NX, Z, 0.338, 0.023, nickel)
    for s in SIDES:
        x = s*1.087
        with d.at((x, 0.403, 1.414), rot_x(-13.)):
            d.box(ORIGIN, (1.222, 0.211, 0.625), charcoal, 0.03 if d.hi else 0., gray)
            d.mark((0., -0.109, 0.), NX, Z, 1.101, 0.508, screen)
            d.inscription((0., -0.112, 0.146), NY, "THERMAL" if s < 0 else "CURRENT",
                          0.098, aqua, width=0.762)
            if d.hi:
                for j in range(12):
                    t = j/12.
                    y = 0.076+0.179*(0.5+0.5*sin(7.*t+1.754*s))
                    d.mark((0.484-t*1.038, -0.118, y*0.5-0.216), NX, Z, 0.061,
                           y, aqua if j%5 else mint)
                for k in SIDES:
                    d.bolt((k*0.571, -0.109, -0.229), NY, 0.016)
        if d.hi:
            d.box((x, -0.342, 1.123), (1.124, 0.508, 0.076), black, 0.021, metal)
            for i in range(4):
                d.mark((x, -0.483+0.096*i, 1.164), Y, X, 0.056, 0.836, gray)
            d.mark((x+s*0.492, -0.342, 1.165), Y, X, 0.29, 0.073, lit)
    if d.hi:
        d.box((2.267, -0.224, 1.216), (1.12, 1.034, 0.221), metal, 0.027, nickel)
        d.mark((2.267, -0.224, 1.33), Y, X, 0.934, 1.026, slate)
        for k in range(9):
            x = 1.96+(k%3)*0.314
            y = -0.547+(k//3)*0.307
            d.lathe((x, y, 1.319), Z,
                    [(0., 0.096), (0.203, 0.096), (0.236, 0.074), (0.273, 0.076)],
                    glass, 8, [smoke if k < 4 else glass, bronze, amber], (None, saffron))
        d.box((-2.297, -0.148, 1.408), (0.931, 1.028, 0.617), orange, 0.053, gray)
        d.grate((-2.293, -0.669, 1.46), NX, Z, 0.706, 0.292, 4)
        d.mark((-2.294, -0.673, 1.244), NX, Z, 0.563, 0.093, mint)
        d.handle((-2.291, -0.111, 1.714), Y, X, 0.462, 0.087, 0.021)
        d.rod((-0.108, 0.422, 1.594), (-0.108, 0.418, 1.18), 0.028, bronze, 7)


def auv(d, w, b, h):
    """Autonomous instrument glider with twin buoyancy cells and a scan pod."""
    if not d.form:
        d.box((0., 0., h*0.461), (w, b*0.899, h*0.921), saffron)
        return
    pallet(d, w, b)
    d.prism(ORIGIN, X, Z, [(-2.26, 1.097), (1.909, 1.019), (2.562, 1.414),
                            (1.52, 1.853), (-1.926, 1.841)], 1.061, navy)
    for s in SIDES:
        y = 0.756*s
        d.bar((-2.19, y, 0.184), (-1.258, y, 1.563), 0.212, 0.256, gray)
        d.bar((2.081, y, 0.184), (1.216, y, 1.481), 0.223, 0.236, gray)
        if not d.near:
            d.rod((-2.24, y, 1.776), (2.45, y, 1.776), 0.528, saffron, 6)
            continue
        d.lathe((0., y, 1.802), X,
                [(-2.169, 0.184), (-1.743, 0.397), (-1.288, 0.461),
                 (1.826, 0.461), (2.186, 0.353), (2.341, 0.196), (2.389, 0.097)],
                saffron, 15 if d.hi else 8,
                [metal, amber, saffron, amber, orange, cream], (gray, bronze))
        d.lathe((-2.331, y, 1.802), X,
                [(-0.175, 0.382), (-0.174, 0.454), (0.068, 0.462),
                 (0.174, 0.402), (0.174, 0.314), (-0.176, 0.382)],
                dusk, 13 if d.hi else 7, [cream, charcoal, gray, nickel, tar], False)
        d.rod((-2.601, y, 1.802), (-2.088, y, 1.802), 0.143, alloy, 9)
        for i in range(4):
            t = i*tau/4.
            d.bar((-2.329, y, 1.802), (-2.371, y+0.339*sin(t), 1.802+0.339*cos(t)),
                  0.075, 0.052, metal)
        for i in SIDES:
            d.rod((1.21*i-0.044, y, 1.802), (1.21*i+0.044, y, 1.802),
                  0.469, oil, 15 if d.hi else 8, caps=False)
        if d.hi:
            d.box((0., y+s*0.416, 1.779), (1.903, 0.105, 0.418), saffron, 0.046, amber)
            d.inscription((0., y+s*0.471, 1.802), scale(Y,s), "DELTA 09", 0.231, navy,
                          width=0.744, slant=0.117)
            d.mark((0., y+s*0.474, 1.662), scale(X,s), Z, 1.619, 0.046, cream)
            for i in SIDES:
                d.rod((i*1.21, y, 1.827), (i*1.16, 0., 2.532), 0.072, metal, 7)
                d.box((i*1.21, y, 1.068), (0.252, 0.246, 0.54), bronze, 0.031, alloy)
                d.rod((i*1.21, y, 0.788), (i*2.373, y, 0.231), 0.051, amber, 6)
            d.box((1.85, y, 2.184), (0.214, 0.247, 0.138), charcoal, 0.019, metal)
            d.mark((1.959, y, 2.179), NY, Z, 0.211, 0.092, day)
    d.bar((-1.231, 0., 2.498), (1.231, 0., 2.498), 0.173, 0.177, orange)
    d.rod((-1.13, 0., 1.83), (-1.16, 0., 2.611), 0.18, orange, 10 if d.hi else 6)
    d.rod((1.16, 0., 1.558), (1.16, 0., 2.646), 0.18, amber, 10 if d.hi else 6)
    if not d.near:
        return
    d.lathe((1.877, 0., 1.079), X, [(-0.273, 0.361), (0.295, 0.361),
            (0.448, 0.417), (0.563, 0.394), (0.729, 0.256), (0.784, 0.151)],
            gray, 13 if d.hi else 8, [gray, orange, amber, smoke, glass], (gray, oil))
    d.flare((2.664, 0., 1.079), NY, Z, 0.111, 0.134, aqua, 12)
    d.box((-0.27, 0., 1.919), (0.881, 0.923, 0.348), teal,
          0.084 if d.hi else 0., gray)
    if d.hi:
        d.grate((-0.312, 0., 2.098), Y, X, 0.59, 0.443, 5)
        for k in SIDES:
            d.rod((-0.428, k*0.291, 1.127), (-0.425, k*0.292, 0.854), 0.164, bronze, 9)
            d.box((2.46, 0.651*k, 0.321), (0.303, 1.015, 0.244), coral, 0.044, metal)
            d.box((-2.343, 0.722*k, 0.358), (0.411, 0.629, 0.388), dusk, 0.044, alloy)


FIELD = {"capsule": capsule, "testbench": testbench, "auv": auv}
