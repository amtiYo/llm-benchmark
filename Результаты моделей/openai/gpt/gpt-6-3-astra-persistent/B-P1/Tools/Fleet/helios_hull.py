"""Two wave-piercing hulls with a navigable water channel and a common flight deck."""

from itertools import pairwise
from math import cos, sin, tau

from drydock import (
    NX, NZ, ORIGIN, X, Y, Z, add, coord, corner_rect, cross, move, scale, sub, unit,
)
from helios_detail import (
    Carrier, alloy, amber, black, bronze, chalk, charcoal, cold, coral, cream, deckgray, dusk,
    enamel, glass, gray, horizon, ice, keelcoat, metal, mirror, navy, nickel, oil, orange,
    oxide, rescue, rubber, saffron, seal, seagreen, slate, smoke, snow, teal, tracks, turquoise,
)
from helios_layout import DECK, EDGE, FORE, HULL, INNER, SIDES, TRANSOM, UNDERSIDE

# The forefoot leads the topsides in profile. The marked deck ends at a
# common breast beam before splitting into two long riding bows.
STATIONS = (
    (-48., 0.936), (-46.8, 0.976), (-44.5, 1.), (-39.2, 1.), (-35.4, 1.),
    (-29., 1.), (-22.65, 1.), (-16.45, 1.), (-10., 1.), (-5.23, 1.), (0., 1.),
    (5.8, 1.), (10.7, 1.), (16.15, 1.), (21.5, 1.), (26.45, 1.), (31.22, 1.),
    (34.6, 1.), (38.5, 0.978), (40.25, 0.928), (42.12, 0.853), (44.5, 0.711),
    (46.36, 0.573), (48.2, 0.427), (49.78, 0.293), (51.09, 0.174), (52.19, 0.07), (52.93, 0.012),
)

# Vertical section points give elevation, half breadth and material of the
# next strake above. The upper side stays planar for lettering and hatches.
SECTION = (
    (-3.23, 0.806, keelcoat), (-3.18, 1.194, keelcoat), (-2.96, 1.927, horizon),
    (-2.57, 2.45, horizon), (-1.88, 3.14, horizon), (-1.34, 3.485, navy),
    (-0.638, 3.684, navy), (-0.06, 3.786, navy), (0.193, 3.812, seagreen),
    (0.53, 3.860, turquoise), (0.742, 3.888, cream), (0.806, 3.897, horizon),
    (1.45, 4.039, navy), (1.986, 4.154, navy), (2.43, 4.22, navy),
    (3.085, 4.22, navy), (4.11, 4.22, navy), (4.62, 4.22, dusk), (UNDERSIDE, 4.22, dusk),
)


def interpolate(rows, value):
    for (x0, q0, *_), (x1, q1, *_) in pairwise(rows):
        if value <= x1:
            return q0 + (q1-q0)*max(0., (value-x0)/(x1-x0))
    return rows[-1][1]


def skin(x, z, s, pad=0.):
    """Starboard demi-hull. s=-1 is its inboard face."""
    taper = min(1., max(0., (x-34.)/18.93))
    transom = max(0., min(1., (-x-39.)/9.))
    breadth = interpolate(STATIONS, x)*interpolate(SECTION, z)
    px = x-0.465*taper**2*max(0., z-0.182)+0.454*transom**2*max(0., -z-0.364)
    pz = z * (1.-0.72*taper**2.75) if z < 0. else z
    return px, HULL+s*(breadth+pad), pz


def flank(d, side):
    sections = SECTION
    xs = [x for x, _ in STATIONS]
    if not d.hi:
        ids = d.choose((), (0, 3, 5, 7, 8, 10, 11, 14, 17, 18),
                       (0, 4, 7, 8, 10, 14, 18), (0, 5, 8, 10, 14, 18))
        sections = [SECTION[i] for i in ids]
        ids = d.choose((), (0, 2, 6, 10, 14, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27),
                       (0, 2, 10, 17, 18, 20, 22, 24, 26, 27), (0, 2, 17, 19, 22, 25, 27))
        xs = [xs[i] for i in ids]
    sign = scale(Y, side)
    grid = [[skin(x, z, side) for z, _, _ in sections] for x in xs]

    def normal(i, j):
        r = grid[i]
        tx = sub(grid[min(len(xs)-1, i+1)][j], grid[max(0, i-1)][j])
        tz = sub(r[min(len(r)-1, j+1)], r[max(0, j-1)])
        return unit(scale(cross(tz, tx), side))

    ns = [[normal(ix, iz) for iz in range(len(sections))] for ix in range(len(xs))]
    for i, (row, nxt) in enumerate(pairwise(grid)):
        for j, (z, w, hue) in enumerate(sections[:-1]):
            if not d.near and z >= 0.74 and z < 1.0:
                hue = horizon
            v = [row[j], nxt[j], nxt[j+1], row[j+1]]
            uv = [(p[0], p[2]) for p in v]
            d.face(v, hue, sign, uv, normals=(ns[i][j], ns[i+1][j], ns[i+1][j+1], ns[i][j+1]))
    return grid


def demi(d):
    inner, outer = (flank(d, s) for s in SIDES)
    for i in range(len(inner)-1):
        d.face((inner[i][0], outer[i][0], outer[i+1][0], inner[i+1][0]), keelcoat, NZ)
    for end, n in ((0, NX), (-1, X)):
        # Follow the rise at the keel in individual strakes. This leaves
        # a true vertical transom against the waterjet collars above MSL.
        for j in range(len(inner[end])-1):
            d.face((inner[end][j], inner[end][j+1], outer[end][j+1], outer[end][j]),
                   orange if n == X else horizon, n)
    # A standing surface on top of each projecting bow.
    xs = [38.5, 40.94, 43.86, 46.66, 48.51, 49.93, 50.77]
    if not d.near:
        xs = [38.5, 43.86, 48.51, 50.77]
    widths = [(x, interpolate(((38.5, 4.22), (40.94, 3.67), (43.86, 2.98), (46.66, 1.95),
                               (48.51, 1.29), (49.93, 0.693), (50.77, 0.086)), x)) for x in xs]
    for (a, wa), (b, wb) in pairwise(widths):
        v = [(x, HULL+s*w, DECK) for x, w, s in ((a, wa, -1), (a, wa, 1), (b, wb, 1), (b, wb, -1))]
        d.face(v, deckgray, Z, uv=[p[:2] for p in v])
        for s in SIDES:
            d.face([(x, HULL+s*w, z) for x, w, z in
                    ((a, wa, DECK), (b, wb, DECK), (b, wb, 4.635), (a, wa, 4.635))], ice, scale(Y, s))
            if d.form:
                d.stripe((a, HULL+s*(wa-0.083), DECK), (b, HULL+s*(wb-0.083), DECK), 0.133, saffron)
        d.face([move(p, NZ, DECK-4.635) for p in v], charcoal, NZ)
    d.box((50.77, HULL, 5.117), (0.044, 0.174, 0.964), amber)
    d.box((47.62, HULL, DECK+0.495), (0.62, 2.72, 0.99), navy, 0.077 if d.hi else 0., ice)
    if d.form:
        d.mark((47.306, HULL, DECK+0.72), Y, Z, 2.42, 0.237, saffron)
        d.rail((38.5, HULL-4.018, DECK), (43.86, HULL-2.831, DECK), ice)
        d.rail((43.86, HULL-2.831, DECK), (47.60, HULL-1.383, DECK), ice)
        d.rail((38.5, HULL+4.018, DECK), (43.86, HULL+2.831, DECK), ice)
        d.rail((43.86, HULL+2.831, DECK), (47.60, HULL+1.383, DECK), ice)
    if d.hi:
        for i in SIDES:
            d.rod((47.48, HULL+i*0.733, 6.58), (47.48, HULL+i*0.733, 6.76), 0.142, alloy, 10)
            d.rod((47.48, HULL+i*0.733, 6.73), (47.48, HULL+i*0.733, 6.82), 0.184, nickel, 12)
        d.mark((47.305, HULL, 5.97), Y, Z, 1.92, 0.271, horizon)
        d.inscription((47.30, HULL, 5.97), NX, "STAND CLEAR", 0.144, chalk, width=0.61)


def running(d, a, b, hue, low=0.79, high=UNDERSIDE):
    """A diagonal stripe follows the flared lower plating."""
    levels = sorted({low, high} | {z for z, w, mat in SECTION if low < z < high})
    for z, h in pairwise(levels):
        ps = [skin(x-0.69*q, q, 1, 0.013) for x, q in ((a, z), (b, z), (b, h), (a, h))]
        d.face(ps, hue, Y, uv=[(p[0], p[2]) for p in ps])


def topsides(d):
    # The sides are painted independently. Text stays upright on the
    # mirrored hull through Offshore.inscription's world-space layout.
    if d.form:
        running(d, 9.02, 10.21, cream)
        running(d, 10.82, 16.56, coral)
        running(d, 16.95, 18.06, amber)
        running(d, -24.91, -24.26, teal)
        d.sun((10.908, EDGE+0.023, 3.49), X, Z, 1.648, snow, cream)
        d.inscription((-3.17, EDGE+0.013, 3.381), Y, "HELIOS", 1.441, cream, width=0.762,
                      spacing=0.238, slant=0.105)
        d.inscription((-20.17, EDGE+0.011, 3.45), Y, "62", 1.503, chalk, width=0.744, slant=0.092)
        if d.near:
            d.inscription((-12.77, EDGE+0.011, 3.58), Y, "OCEAN RESCUE", 0.423, enamel, width=0.678)
            d.plate((0., EDGE+0.013, 0.), X, Z,
                    [(4.68, 3.98), (5.32, 3.98), (5.87, 2.77), (5.23, 2.77)], teal)
            d.mark((-12.77, EDGE+0.013, 3.019), X, Z, 4.869, 0.119, seagreen)
            d.inscription((24.42, EDGE+0.014, 3.42), Y, "H 62", 1.46, snow, width=0.693)
    else:
        for x, w, hue in ((7.17, 1.15, cream), (8.86, 5.57, coral), (14.84, 1.16, amber)):
            ps = [skin(x+a-0.69*(z-2.53), z, 1, 0.024) for a,z in
                  ((0.,0.761), (w,0.761), (w,UNDERSIDE), (0.,UNDERSIDE))]
            d.face(ps, hue, Y)
        d.sun((10.908, EDGE+0.038, 3.49), X, Z, 1.648, snow, cream)
    if not d.form:
        return
    for start, n in ((-42.56, 6), (-30.02, 3), (18.23, 2), (28.03, 3)):
        for j in range(n):
            x = start+1.489*j
            if d.near:
                d.mark((x, EDGE+0.007, 3.514), X, Z, 1.065, 0.62, black, 0.096)
            d.mark((x, EDGE+0.012, 3.514), X, Z, 0.916, 0.487, smoke if j%2 else glass,
                   0.089 if d.hi else 0.)
            if d.hi:
                d.mark((x, EDGE+0.016, 3.679), X, Z, 0.773, 0.047,
                       cold if (j+round(start))%5 == 0 else oil)
                d.mark((x, EDGE+0.010, 3.170), X, Z, 0.879, 0.048, alloy)
                for side in SIDES:
                    d.mark((x+0.356*side, EDGE+0.006, 2.971), X, Z, 0.032, 0.338, oxide)
    if not d.near:
        return
    # Flush drains, access plates and the mineral stains left below them.
    for i, x in enumerate((-43.16, -36.62, -23.73, -17.48, -9.313, 2.22, 19.89, 31.32, 33.25)):
        if d.hi:
            d.mark((x, EDGE+0.006, 4.347), X, Z, 0.737, 0.289, gray, 0.078)
            d.mark((x, EDGE+0.012, 4.345), X, Z, 0.647, 0.218, seal, 0.076)
            for _ in range(3):
                y = x+d.rng.uniform(-0.25, 0.25)
                z = d.rng.uniform(3.955, 4.18)
                d.plate((0., EDGE+0.009, 0.), X, Z,
                        [(y-0.037, 4.19), (y+0.025, 4.19), (y, z)], oxide if i%2 else metal)
    for x in (-43.86, -32.34, -26.04, -17.73, 2.47, 20.96, 32.905):
        d.box((x, EDGE+0.034, 3.08), (0.638, 0.192, 2.96), charcoal, 0.066 if d.hi else 0., metal)
        if d.hi:
            for i in (-1, 0, 1):
                d.box((x+i*0.151, EDGE+0.125, 3.17), (0.098, 0.048, 2.53), rubber)
            for i in (-1, 1):
                d.rod((x, EDGE+0.137, 3.12+i*1.321), (x, EDGE+0.152, 3.12+i*1.321), 0.063, nickel, 8)
    for j in range(11):
        z = 0.52+j*0.31
        if d.hi:
            p = skin(33.66, z, 1, 0.028)
            d.mark(p, X, Z, 0.238 if j%2 == 0 else 0.092, 0.049, chalk)
            if j%2 == 0:
                d.inscription(move(p, X, 0.31), Y, str(4+j), 0.187, chalk)


def propulsion(d):
    # The jet tunnel is outboard of the clear launch path. End-stop bars,
    # rings and a castellated steering collar frame the deep recessed cone.
    p = (TRANSOM, 12.64, 0.79)
    if d.near:
        d.lathe(p, NX, [(-0.109, 1.21), (0.167, 1.25), (0.39, 1.091), (0.54, 1.048),
                        (0.54, 0.917), (0.039, 0.837)], charcoal, 18 if d.hi else 10,
                [dusk, gray, metal, nickel, charcoal], (None, black))
        if d.hi:
            d.lathe(p, NX, [(0.01, 0.29), (0.37, 0.206), (0.424, 0.164)], metal, 12, [metal, nickel])
            for i in range(10):
                a = tau*i/10
                t = (0., cos(a), sin(a))
                u = cross(X, t)
                q = coord(p, NX, 0.28, t, 0.534)
                d.plate(q, t, u, [(-0.305, -0.084), (0.319, 0.013), (0.358, 0.178),
                                    (-0.264, 0.043)], gray if i%2 else dusk)
                d.bolt(coord(p, NX, 0.541, t, 0.987), NX, 0.044, bronze)
            d.box((TRANSOM-0.607, 12.64, 1.879), (0.19, 2.246, 0.222), alloy, 0.041, nickel)
            for s in SIDES:
                d.box((TRANSOM-0.569, 12.64+s*0.702, 0.883), (0.389, 0.074, 1.813), gray, 0.023, metal)
                d.bar((TRANSOM-0.089, 12.64+s*0.714, 2.437),
                      (TRANSOM-0.664, 12.64+s*0.948, 1.832), 0.113, 0.098, bronze)
        d.grate((TRANSOM-0.014, 9.11, 2.56), Y, Z, 2.417, 1.513, 8, seal, gray, 0.11)
        d.inscription((TRANSOM-0.012, HULL, 3.924), NX, "H 62", 0.711, ice, width=0.742)
        d.mark((TRANSOM-0.016, HULL+2.641, 3.96), Y, Z, 1.42, 0.426, rescue)
    elif d.form:
        d.rod(p, move(p, NX, 0.57), 1.157, metal, 9)
        d.dot(move(p, NX, 0.578), Y, Z, 0.926, black, 9)


def bow_fittings(d):
    """Recessed oval fairleaders and paint following the bow flare."""
    if not d.form:
        return
    with d.at((38.541, 15.561, 5.247)):
        d.box(ORIGIN, (0.34, 0.173, 0.698), metal, 0.011 if d.hi else 0., ice)
        if d.hi:
            for z in (-0.193, 0.193):
                d.bolt((0., 0.087, z), Y, 0.046)
    a, z = 43.20, 3.64
    # A local tangent plane on one straight station of the curved stem.
    tx = unit(sub(skin(a+0.192, z, 1), skin(a-0.192, z, 1)))
    ty = unit(cross(Z, tx))
    with d.at(skin(a, z, 1, 0.054), (tx, ty, Z)):
        opening = corner_rect(1.206, 0.612, 0.306)
        d.prism(ORIGIN, X, Z, opening, 0.164, metal, 0.046 if d.hi else 0., nickel)
        d.mark((0., 0.086, 0.), X, Z, 2.118, 0.976, seal, 0.241)
        if d.near:
            d.rod((-0.861, 0.129, -0.216), (0.861, 0.129, -0.216), 0.121,
                  alloy, 10 if d.hi else 6)
            for i in SIDES:
                d.rod((0.804*i, 0.113, -0.378), (0.804*i, 0.113, 0.378), 0.153, gray, 10 if d.hi else 6)
                if d.hi:
                    d.rod((0.804*i, 0.113, 0.292), (0.804*i, 0.113, 0.404), 0.167, amber, 9)
                    d.bolt((1.129*i, 0.084, 0.), Y, 0.041)
            d.rod((-0.332, 0.159, 0.237), (0.332, 0.159, 0.237), 0.071, bronze, 7)
    for z, h, color in ((1.821, 0.056, teal), (4.132, 0.146, saffron)):
        xs = (39.14, 40.25, 42.12, 44.5, 46.36, 48.20, 49.78, 51.09, 52.19, 52.915)
        for i, (a, b) in enumerate(pairwise(xs)):
            if z > 3. and i in (1, 2, 3):
                continue
            d.face([skin(x, t, 1, 0.018) for x, t in ((a, z), (b, z), (b, z+h), (a, z+h))],
                   color, Y)
    if d.hi:
        for x in (-35.46, -21.76, -10.62, -5.71, 0.135, 5.19, 10.65, 16.03, 20.86, 31.32):
            # Short welds and drainage streaks over the lower belting.
            for (a, *_), (b, *_) in pairwise(SECTION[10:15]):
                d.face([skin(x+dx, z, 1, 0.008) for dx, z in
                        ((0., a), (0.037, a), (0.037, b), (0., b))], dusk, Y)


def slab(d):
    x = 0.5*(TRANSOM+FORE)
    length = FORE-TRANSOM
    h = DECK-UNDERSIDE
    d.box((x, 0., DECK-h*0.5), (length, EDGE*2., h), dusk, omit=(3,))
    # A consistent UV grid keeps the inverted skid pattern aligned across
    # welds. Tiny colour shifts separate neighbouring deck plates.
    nx, ny = d.choose(20, 10, 4, 1), d.choose(8, 4, 1, 1)
    for i in range(nx):
        a, b = TRANSOM+length*i/nx, TRANSOM+length*(i+1)/nx
        for j in range(ny):
            u, v = -EDGE+2*EDGE*j/ny, -EDGE+2*EDGE*(j+1)/ny
            hue = deckgray.shade(0.995+0.033*cos(i*61.43+j*7.041))
            if -10. < (a+b)*0.5 < 17.6 and abs((u+v)*0.5) < 9.38:
                hue = slate
            uv = [(a, u), (b, u), (b, v), (a, v)]
            d.face([(x, y, DECK) for x, y in uv], hue, Z, uv=uv)
        if i and d.hi:
            d.mark((a, 0., DECK+0.0017), Y, X, 2*EDGE, 0.026, tracks)
    if d.hi:
        for j in range(1, ny):
            d.mark((x, -EDGE+2*EDGE*j/ny, DECK+0.0021), Y, X, 0.024, length, tracks)
    if d.near:
        for s in SIDES:
            d.mark((x, s*(EDGE+0.006), 5.303), scale(X, s), Z, length, 0.443, ice)
            for i in range(26):
                x0 = -46.42+3.263*i
                d.mark((x0, s*(EDGE+0.012), 5.338), scale(X, s), Z, 0.991, 0.174, navy)
                if d.hi:
                    d.mark((x0, s*(EDGE+0.016), 5.379), scale(X, s), Z, 0.896, 0.048,
                           alloy if i%4 else cold)
        if d.hi:
            for i in range(19):
                a = -43.68+i*4.325
                for s in SIDES:
                    for b in (3.87, 7.77, 11.63):
                        if a < -21. or (-10.40 < a < 17.60 and b < 9.4):
                            continue
                        pp = (a, b*s, DECK+0.0039)
                        d.dot(pp, Y, X, 0.136, tracks, 8)
                        d.flare(move(pp, Z, 0.0018), Y, X, 0.076, 0.109, alloy, 7)
                        d.mark(move(pp, Z, 0.0037), Y, X, 0.039, 0.17, nickel)
    for sign, x0 in ((-1, TRANSOM), (1, FORE)):
        p = x0+sign*0.003, 0., 5.229
        face = scale(Y, -sign)
        d.mark(p, face, Z, EDGE*1.995 if sign < 0 else INNER*2., 0.555, navy)
        if d.near:
            d.label(move(p, X, sign*0.012), face, Z, "HELIOS", 0.451, cream,
                    spacing=0.277, width=0.805, slant=0.14)
            for s in SIDES:
                d.mark(add(p, (sign*0.01, 3.472*s, 0.)), face, Z, 2.71, 0.161, amber)
                d.mark(add(p, (sign*0.01, 5.79*s, 0.)), face, Z, 1.36, 0.323, rescue)
        if sign < 0.:
            d.mark((TRANSOM-0.009, 7.82, 5.219), Y, Z, 4.93, 0.394, orange)
            if d.hi:
                d.inscription((TRANSOM-0.014, 7.82, 5.219), NX, "LAUNCH", 0.29, chalk)


def galleries(d):
    # Open sea-level passage, with a row of ribs spanning the middle hulls.
    if d.form:
        for x in (-47.35, -40.05, -30.95, -21.88, -12.81, -3.72, 5.35, 14.42, 23.49, 32.56, 37.94):
            if not d.near and -42. < x < 36.:
                continue
            d.box((x, 0., 4.59), (0.672, 15.43, 0.516), navy)
            if d.near:
                d.box((x, 0., 4.356), (0.789, 15.36, 0.179), metal)
                for s in SIDES:
                    d.bar((x, 7.42*s, 2.35), (x, 5.541*s, 4.512),
                          0.40, 0.42, dusk, 0.044 if d.hi else 0., edge=metal)
                    if d.hi:
                        d.lightbox((x, 3.737*s, 4.24), X, Y, 0.484, 1.488, cold)
                    else:
                        d.mark((x, 3.737*s, 4.241), X, Y, 0.484, 1.488, cold)
    if not d.near:
        return
    for s in SIDES:
        y = INNER*s
        direction = scale(X, -s)
        def inner_decal(x0, x1, z, h, color, pad):
            ps = []
            for xp, v in ((x0,z), (x1,z), (x1,z+h), (x0,z+h)):
                a,b,c = skin(xp, v, -1, pad)
                ps.append((a,s*b,c))
            d.face(ps, color, scale(Y,-s))
        for a,b in pairwise((-45.41,-44.5,-39.,-11.,18.,34.6,36.99)):
            inner_decal(a,b,3.175,0.358,turquoise,0.011)
        for i in range(6):
            x = -42.+i*14.
            p = (x, skin(x,2.883,-1,0.023)[1]*s, 2.883)
            inner_decal(x-2.885, x+2.885, 2.8015, 0.163, ice, 0.014)
            d.plate(move(p, Z, 0.83), direction, Z, [(a*s, z) for a, z in
                    ((-0.84, -0.283), (0.021, 0.), (-0.84, 0.283), (-0.551, 0.283),
                     (0.311, 0.), (-0.551, -0.283))], amber, True)
        if d.hi:
            for k in range(2):
                px = s*(6.091-0.642*k)
                d.rod((-46.59, px, 4.344), (37.42, px, 4.344), 0.152 if k else 0.192, seagreen if k else gray, 8)
                for i in range(9):
                    x = -44. + 9.06*i
                    d.rod((x, px, 4.344), (x+0.161, px, 4.344), 0.189 if k else 0.237, nickel, 8)
            for x in (-27., 11.):
                d.inscription((x, y-0.019*s, 3.963), scale(Y, -s), "PASSAGE / 4 M", 0.339, cream)


def sidewalks(d):
    for s in SIDES:
        y = s*13.47
        if d.form:
            d.mark((-0.514, y, DECK+0.005), Y, X, 1.767, 54.83, slate)
        if d.near:
            for j in (-1, 1):
                d.mark((-0.514, y+j*0.841, DECK+0.008), Y, X, 0.079, 54.78, saffron)
            for i in range(13):
                x = -26.03+4.32*i
                d.mark((x, y, DECK+0.009), Y, X, 0.063, 1.29, enamel)
            for i in range(4):
                x = -24.71+i*14.77
                d.plate((x, y, DECK+0.011), Y, X,
                        [(-0.46, 0.), (0., 0.59), (0.46, 0.), (0.46, -0.23), (0., 0.31), (-0.46, -0.23)],
                        chalk, True)
        # Gaps correspond to boarding heads and boat davits.
        davit = -5.31 if s > 0 else 12.5
        for a, b in ((-47.86, -30.57), (-26.21, davit-4.04), (davit+4.04, 38.48)):
            d.rail((a, s*15.46, DECK), (b, s*15.46, DECK), ice)
        if d.hi:
            for x in (-43.96, -37.27, -32.08, -22.11, -16.63, -10.97, 0.78, 5.53, 17.87, 26.77, 31.32):
                y1 = 14.981*s
                p = (x, y1, DECK+0.082)
                d.box(p, (0.831, 0.328, 0.159), charcoal, 0.024, alloy)
                d.rod((x-0.286, y1, DECK+0.199), (x+0.286, y1, DECK+0.199), 0.068, nickel, 7)
                for j in (-1, 1):
                    d.box((x+j*0.166, y1, DECK+0.161), (0.085, 0.131, 0.131), alloy)


def build(level):
    from helios_finish import topside, underpass
    d = Carrier(level, 6201)
    slab(d)
    galleries(d)
    sidewalks(d)
    for s in SIDES:
        with d.at(ORIGIN, mirror(s)):
            demi(d)
            topsides(d)
            bow_fittings(d)
            propulsion(d)
    underpass(d)
    topside(d)
    d.chips(822)
    return d
