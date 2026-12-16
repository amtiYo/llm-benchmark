"""Reusable HELIOS fittings. Sizes follow the moving deck's collision records."""

from math import cos, sin, tau

from drydock import NX, NY, X, Y, Z, add, corner_rect, move, rot_z, scale
from helios_detail import (
    alloy, amber, bronze, chalk, charcoal, cold, coral, cream, dusk, gray, ice, metal, navy,
    nickel, orange, rescue, rope, rubber, saffron, sailcloth, seal, seagreen, slate, teal,
    turquoise, webbing, white,
)
from helios_layout import SIDES


def pallet(d, w, b):
    if not d.form:
        return
    if not d.hi:
        d.box((0., 0., 0.097), (w, b, 0.191), charcoal)
        return
    d.box((0., 0., 0.153), (w, b, 0.095), metal, 0.013, nickel)
    for k in (-1, 0, 1):
        d.box((0., b*k*0.387, 0.056), (w-0.09, 0.17, 0.112), charcoal)
    for s in SIDES:
        d.mark((0., s*b*0.5+s*0.003, 0.154), scale(X, s), Z, w*0.693, 0.041, amber)


def tow(d, w, b, h):
    """Double warping head, guide jaw and a spliced line seated in bronze."""
    if not d.near:
        d.box((0., 0., h*0.27), (w, b, h*0.54), dusk)
        for i in SIDES:
            d.rod((w*0.236*i, 0., 0.317), (w*0.236*i, 0., h), b*0.197, gray, 6)
        return
    d.box((0., 0., 0.142), (w, b, 0.284), navy, 0.056 if d.hi else 0., gray)
    d.mark((0., 0., 0.286), Y, X, b-0.254, w-0.28, metal, 0.143)
    for s in SIDES:
        p = w*0.224*s, 0., 0.
        hprof = [(0.245, 0.529), (0.398, 0.529), (0.464, 0.401), (h-0.212, 0.398),
                 (h-0.16, 0.533), (h-0.034, 0.533), (h, 0.478)]
        if d.hi:
            d.lathe(p, Z, hprof, gray, 14, [alloy, metal, gray, nickel, orange, saffron], (None, dusk))
            d.flare(move(p, Z, h+0.002), X, NY, 0.287, 0.348, nickel, 12)
            d.bolt(move(p, Z, h), Z, 0.134, bronze)
            for i in range(6):
                a = tau*i/6
                d.bolt(add(p, (0.413*cos(a), 0.413*sin(a), h)), Z, 0.038, metal)
        else:
            d.rod(move(p, Z, 0.23), move(p, Z, h), 0.456, gray, 8)
            d.rod(move(p, Z, h-0.222), move(p, Z, h+0.003), 0.547, orange, 8)
        d.box((s*w*0.403, -b*0.353, 0.561), (0.18, 0.297, 0.558), bronze)
    d.rod((-w*0.397, -b*0.353, 0.609), (w*0.397, -b*0.353, 0.609), 0.092, nickel, 9)
    if d.hi:
        points = []
        for j in range(45):
            t = 2.*tau*j/44.
            points.append((1.229*sin(t), 0.496*sin(2*t), 0.627+0.43*j/44.))
        d.hose(points, 0.081, rope, 6)
        d.hose([(0.12, 0.12, 1.05), (0.601, 0.533, 1.08), (1.273, 0.448, 0.653),
                (1.383, 0.261, 0.403), (1.388, -0.624, 0.373)], 0.076, rope, 6)
        for s in SIDES:
            d.mark((s*(w*0.5+0.003), 0., 0.135), scale(Y, -s), Z, b*0.731, 0.099, ice)


def pump(d, w, b, h):
    """Emergency hose station with two offset spools and a service panel."""
    if not d.near:
        d.box((0., 0., h*0.5), (w, b, h), coral)
        if d.form:
            d.box((0., 0., h-0.109), (w*1.012, b*1.01, 0.238), cream)
        return
    pallet(d, w, b)
    d.box((0., 0., h*0.5+0.036), (w-0.15, b-0.64, h-0.211), coral,
          0.087 if d.hi else 0., orange)
    d.box((0., 0., h-0.071), (w-0.066, b-0.352, 0.147), cream, 0.029 if d.hi else 0., nickel)
    for s in SIDES:
        yy = s*(b*0.5-0.314)
        d.mark((0., yy, 0.98), scale(X,s), Z, w-0.36, 0.239, cream)
        for x in (-1.432, -0.019):
            p = x, yy, 0.851
            axis = scale(Y, s)
            facing = scale(X, s)
            d.rod(p, move(p, axis, 0.244), 0.548, rubber, 14 if d.hi else 8)
            d.dot(move(p, axis, 0.247), facing, Z, 0.497, seal, 12)
            if d.hi:
                for r in (0.263, 0.342, 0.418):
                    d.flare(move(p, axis, 0.251), facing, Z, r, r+0.052, rope, 14)
                d.rod(move(p, axis, 0.222), move(p, axis, 0.29), 0.206, alloy, 10)
                d.bolt(move(p, axis, 0.29), axis, 0.091, bronze)
        boxface = (1.351, yy+s*0.125, 0.856)
        d.box(boxface, (1.146, 0.37, 1.152), navy, 0.049 if d.hi else 0., metal)
        if d.hi:
            q = move(boxface, Y, s*0.189)
            d.grate(move(q, Z, -0.288), scale(X, s), Z, 0.894, 0.371, 6, seal, alloy)
            d.inscription(move(q, Z, 0.199), scale(Y,s), "FIRE", 0.205, white, width=0.702)
            d.lightbox(move(q, Z, 0.399), scale(X,s), Z, 0.819, 0.126, cold)
    if d.hi:
        for i in SIDES:
            d.handle((i*(w/2.-0.067), 0., 1.336), scale(Y,-i), Z, 0.773, 0.104, 0.039)
            d.mark((i*(w/2.-0.068), 0., 0.788), scale(Y,-i), Z, 0.705, 0.331, ice)


def raft(d, w, b, h):
    """Life raft canister with rubber end collars, webbing and cradle shoes."""
    r = min((h-0.145)*0.5, b*0.48)
    c = 0., 0., h-r
    n = d.choose(14, 8, 6, 5)
    if not d.form:
        d.rod(move(c, NX, w*0.5), move(c, X, w*0.5), r, ice, n)
        d.box((0., 0., 0.168), (0.636*w, 0.763*b, 0.336), gray, omit=(-3,3))
        return
    if d.near:
        d.lathe(c, X, [(-w*0.5, 0.718*r), (-w*0.422, r), (w*0.422, r), (w*0.5, 0.718*r)],
                cream, n, [ice, cream, ice], (navy, navy))
    else:
        d.rod(move(c, NX, w*0.5), move(c, X, w*0.5), r, cream, n)
    for s in SIDES:
        x = w*0.293*s
        d.box((x, 0., 0.147), (0.481, b*0.953, 0.293), gray)
        a = move(c, X, x)
        d.rod(move(a, NX, 0.127), move(a, X, 0.127), r*1.033, coral, n)
        if not d.hi:
            continue
        d.rod(move(a, NX, 0.053), move(a, X, 0.053), r*1.046, charcoal, n)
        # Circular decals are kept planar on the two end caps.
        p = move(c, X, (w*0.5+0.003)*s)
        d.flare(p, scale(Y, -s), Z, 0.423*r, 0.522*r, orange, 16)
        d.inscription(p, scale(X, s), "24", 0.235, chalk, width=0.734)
        y = s*(r+0.011)
        d.mark((0., y, c[2]), scale(X,s), Z, 1.277, 0.254, navy, 0.046)
        d.inscription((0., y+0.004*s, c[2]), scale(Y, s), "LIFERAFT", 0.138, chalk, width=0.68)
        for k in SIDES:
            d.bar((x, k*b*0.387, 0.133), (x, k*r*0.79, 0.661), 0.139, 0.121,
                  bronze, 0.016, edge=nickel)
            d.box((x, k*(r+0.003), h-r), (0.224, 0.086, 0.144), metal, 0.017, nickel)


def medical(d, w, b, h):
    """Latching hard case pair with a directional rescue chevron."""
    if not d.near:
        d.box((0., 0., h*0.5), (w, b, h), ice)
        for s in SIDES:
            d.mark((0., s*(b*0.5+0.005), h*0.5), scale(X, s), Z, w, h*0.312, coral)
        return
    pallet(d, w, b)
    for i, size in enumerate((0.542, 0.458)):
        a = 0.192 if not i else 0.192+(h-0.192)*0.542
        z = size*(h-0.192)
        c = 0., 0., a+z*0.5
        d.box(c, (w-0.111, b-0.093, z-0.019), cream if i else ice, 0.048 if d.hi else 0., gray)
        for s in SIDES:
            y = s*(b*0.5-0.042)
            d.mark((0., y, c[2]), scale(X,s), Z, w-0.334, z*0.341, coral)
            if not d.hi:
                continue
            d.inscription((0., y+s*0.003, c[2]), scale(Y, s), "MEDICAL" if i else "SAR 62", min(0.113, 0.239*z),
                          chalk, width=0.679)
            for k in SIDES:
                d.box((w*0.358*k, y, c[2]), (0.206, 0.094, z*0.78), charcoal, 0.017, nickel)
                d.mark((w*0.358*k, y+s*0.049, c[2]), scale(X, s), Z, 0.125, 0.141, alloy)
            d.mark(((w*0.5-0.049)*s, 0., c[2]), scale(Y, -s), Z, b-0.272, 0.091, turquoise)
            d.handle(((w*0.5-0.062)*s, 0., c[2]), scale(Y, -s), Z, b*0.342, 0.071, 0.022)
    d.mark((0., 0., h-0.004), Y, X, 0.17, w*0.5, rescue)
    d.mark((0., 0., h-0.003), Y, X, b*0.605, 0.17, rescue)
    d.mark((0., 0., h-0.001), Y, X, 0.194, 0.194, amber)


def cells(d, w, b, h):
    """Breathing air and ballast cells inside a recessed handling frame."""
    if not d.form:
        d.box((0., 0., h*0.5), (w, b, h), turquoise)
        return
    if not d.near:
        d.box((0., 0., h*0.45), (w, b, h*0.9), seagreen)
        d.box((0., 0., h*0.926), (w, b, h*0.148), amber)
        return
    pallet(d, w, b)
    for s in SIDES:
        y = s*(b*0.5-0.073)
        for t in SIDES:
            d.box((t*(w*0.5-0.069), y, h*0.50), (0.139, 0.145, h), orange)
        for z in (0.438, h*0.67, h-0.08) if d.hi else (h-0.08,):
            d.box((0., y, z), (w, 0.157, 0.148), amber)
        d.box((s*(w*0.5-0.069), 0., h-0.08), (0.14, b-0.282, 0.148), amber)
        if d.hi:
            d.inscription((0., y+s*0.081, h-0.08), scale(Y,s), "GAS", 0.103, charcoal, width=0.73)
            d.box((s*(w*0.5-0.069), 0., h*0.63), (0.139, b-0.283, 0.235), metal)
            d.caution(((w*0.5+0.006)*s, 0., h*0.63), scale(Y,-s), Z, b-0.491, 0.172, 8)
    nx = 2 if w > 2. else 1
    ny = 3
    r = min((w-0.283)/nx, (b-0.18)/ny)*0.45
    for i in range(nx):
        for j in range(ny):
            x = ((i+0.5)/nx-0.5)*(w-0.173)
            y = ((j+0.5)/ny-0.5)*(b-0.251)
            p = x, y, 0.
            if not d.hi:
                d.rod((x, y, 0.147), (x, y, h-0.17), r, teal if j%2 else turquoise, 6)
                continue
            d.lathe(p, Z, [(0.171, r*0.773), (0.273, r), (h-0.604, r), (h-0.446, r),
                           (h-0.321, r*0.72), (h-0.26, r*0.44)], turquoise, 9,
                    [gray, turquoise if i != j else dusk, cream, seagreen, teal], (None, nickel))
            d.rod((x, y, h-0.269), (x, y, h-0.074), r*0.277, bronze, 7)
            d.rod((x, y, h-0.104), (x, y, h-0.044), r*0.466, coral, 8)
            d.rod((x, y, h*0.445), (x, y, h*0.495), r+0.013, metal, 9)
    if d.hi:
        for i in SIDES:
            x = 0.41*w*i
            d.rod((x, -b*0.467, h-0.181), (x, b*0.467, h-0.181), 0.051, bronze, 8)


def bundles(d, w, b, h):
    """Uneven lashed tarpaulin over a low timber pallet."""
    if not d.near:
        d.box((0., 0., h*0.5), (w, b, h), webbing)
        return
    pallet(d, w, b)
    length = max(6, int(w*5))
    rows = []
    for i in range(length+1):
        a = i/length
        x = w*(a-0.5)*0.965
        k = d.rng.uniform(-0.027, 0.019) - (0.064 if i in (0, length) else 0.)
        contour = [(y*b, 0.172+(h-0.172)*z) for y, z in
                   ((-0.441, 0.), (0.433, 0.), (0.483, 0.164), (0.468, 0.692+k), (0.338, 0.954+k),
                    (0.083, 0.981+k), (-0.354, 0.954+k), (-0.448, 0.821+k), (-0.484, 0.193))]
        rows.append([(x, y, z) for y, z in contour])
    if not d.hi:
        rows = [rows[0], rows[-1]]
    d.loft(rows, webbing, caps=True, smooth=True)
    for i in (0.241, 0.719):
        x = w*(i-0.5)
        for s in SIDES:
            d.bar((x, s*b*0.448, 0.105), (x, s*b*0.413, h*0.837),
                  0.133, 0.079, sailcloth)
            if d.hi:
                d.box((x, s*b*0.487, h*0.451), (0.199, 0.066, 0.149), bronze, 0.021, metal)
        d.bar((x, -b*0.333, h-0.017), (x, b*0.333, h-0.017), 0.127, 0.062, sailcloth)
        for s in SIDES:
            d.bar((x, s*b*0.336, h-0.021), (x, s*b*0.432, h*0.812), 0.132, 0.071, sailcloth)
    if d.hi:
        d.box((0., 0., h-0.045), (0.424, 0.607, 0.126), webbing, 0.012, metal)
        d.mark((0., 0., h+0.022), Y, X, 0.589, 0.412, cream)
        d.label((0., 0., h+0.027), Y, X, "62", 0.247, navy, width=0.75)


def drum(d, w, b, h):
    """Survey umbilical drum and two triangulated cheek plates."""
    r, z = (h-0.194)*0.50, (h+0.194)*0.50
    n = d.choose(18, 12, 8, 6)
    d.box((0., 0., 0.15), (w, b, 0.30), dusk, 0.058 if d.hi else 0., gray)
    d.rod((0., -b*0.399, z), (0., b*0.399, z), r*0.748, seal if not d.hi else rubber, n)
    for s in SIDES:
        y = b*0.39*s
        d.rod((0., y-0.087, z), (0., y+0.087, z), r, amber, n, 0.022 if d.hi else 0., orange)
        if not d.form:
            continue
        p = 0., y+s*0.089, z
        facing = scale(X, s)
        if d.near:
            d.flare(p, facing, Z, r*0.63, r*0.812, metal, n)
            d.dot(move(p, Y, 0.003*s), facing, Z, r*0.486, dusk, n)
            d.rod((0., y, z), (0., s*b*0.499, z), 0.31, nickel, 12 if d.hi else 7)
            d.bolt((0.,s*b*0.499,z), scale(Y, s), 0.196, bronze)
        y = s*b*0.454
        d.prism((0., y, 0.), X, Z,
                [(-1.095, 0.241), (1.095, 0.241), (0.293, z+0.11), (-0.293, z+0.11)],
                0.159, navy, 0.024 if d.hi else 0., gray)
        if d.hi:
            d.mark((0., y+s*0.083, 0.502), facing, Z, 0.849, 0.172, ice)
            d.inscription((0., y+s*0.086, 0.502), scale(Y, s), "DEEP", 0.111, navy, width=0.772)
            for k in range(10):
                a = tau*k/10
                d.bolt(add(p,(0.71*r*cos(a),0.,0.71*r*sin(a))),scale(Y,s),0.045,nickel)
    if d.hi:
        # Dark cable wraps and orange tracer turns.
        for j in range(16):
            y = b*(j-7.5)*0.045
            d.rod((0., y-0.037, z), (0., y+0.037, z), r*0.767, orange if j in (2, 14) else charcoal, 13,
                  caps=False)
        for s in SIDES:
            y = b*0.371*s
            d.box((w*0.406, y, 0.479), (0.171, 0.193, 0.653), metal, 0.023, nickel)
        d.rod((w*0.406, -b*0.371, 0.683), (w*0.406, b*0.371, 0.683), 0.121, alloy, 12)


def outside(d, w, b, h):
    """Watermaker bank tucked against the outboard wall."""
    d.box((0., 0., h*0.5), (w, b, h), ice, 0.068 if d.hi else 0., gray)
    if not d.form:
        return
    for j in (-1, 0, 1):
        x = w*0.323*j
        p = x, b*0.5+0.005, h*0.516
        d.grate(p, X, Z, w*0.26, h*0.664, 8)
        d.mark((x, 0., h+0.006), Y, X, b*0.741, w*0.267, metal, 0.03 if d.hi else 0.)
        if d.hi:
            d.dot((x, 0., h+0.01), Y, X, b*0.304, seal, 16)
            d.flare((x, 0., h+0.012), Y, X, b*0.232, b*0.257, nickel, 14)
            d.dot((x, 0., h+0.012), Y, X, b*0.102, gray, 10)
            for i in range(-4, 5):
                d.mark((x+0.124*i, 0., h+0.014), Y, X, b*0.649, 0.032, alloy)
            d.lightbox((x, b*0.5+0.057, h*0.908), X, Z, 0.702, 0.106, cold)
    if d.near:
        d.mark((0., b*0.5+0.009, 0.179), X, Z, w*0.965, 0.171, seagreen)


def locker(d, w, b, h):
    d.box((0., 0., h*0.481), (w, b, h*0.962), coral, 0.038 if d.hi else 0., orange)
    d.box((0., 0., h*0.939), (w+0.011, b+0.019, h*0.123), cream, 0.021 if d.hi else 0., gray)
    if d.near:
        d.mark((0., 0., h+0.006), Y, X, b*0.733, w*0.814, navy, 0.046)
        d.label((0., 0., h+0.008), Y, X, "SAR", 0.314, ice, width=0.614)
    if d.hi:
        for s in SIDES:
            d.inscription((0., s*(b*0.5+0.006), 0.664), scale(Y,s), "SURVIVAL", 0.209, chalk, width=0.68)
            d.handle((s*(w*0.5-0.009), 0., 0.912), scale(Y,-s), Z, 0.58, 0.093, 0.035)


def vent(d, w, b, h):
    d.box((0., 0., 0.19), (w, b, 0.38), metal)
    d.prism((0., 0., h*0.594), X, Y, corner_rect(w*0.445, b*0.447, 0.263 if d.form else 0.),
            h*0.818, cream, 0.035 if d.hi else 0., alloy)
    if d.near:
        for s in SIDES:
            d.grate((0., s*(b*0.447+0.004), h*0.601), scale(X, s), Z, w*0.552, h*0.472, 7)
            d.grate((s*(w*0.445+0.004), 0., h*0.601), scale(Y, -s), Z, b*0.549, h*0.472, 7)
    if d.hi:
        d.mark((0., 0., h+0.013), Y, X, b*0.628, w*0.712, slate, 0.18)
        for i in (-1, 0, 1):
            d.rod((w*0.226*i, -b*0.22, h+0.019), (w*0.226*i, b*0.22, h+0.019), 0.037, alloy, 7)


FABRICATORS = {
    "tow": tow, "pump": pump, "raft": raft, "medical": medical, "cells": cells, "bundles": bundles,
    "drum": drum, "outside": outside, "locker": locker, "vent": vent,
}


def fixtures(d, entries, z, special=None):
    """Mount a named unit at the exact footprint used by the game."""
    for name, x, y, length, width, height, yaw in entries:
        fn = (special or {}).get(name, FABRICATORS.get(name))
        assert fn, name
        with d.at((x, y, z), rot_z(yaw)):
            fn(d, length, width, height)
