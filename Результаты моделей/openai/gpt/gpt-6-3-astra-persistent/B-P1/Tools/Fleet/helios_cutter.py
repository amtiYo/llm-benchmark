"""Two suspended electric survey launches. HELIOS support cutter 62A and 62B."""

from drydock import ORIGIN, NX, NY, X, Y, Z, add, corner_rect, mix, scale
from helios_detail import (
    alloy, amber, bronze, chalk, cold, coral, cream, day, dusk, glass, gray, ice, lit, metal,
    mirror, navy, nickel, orange, rescue, rope, rubber, saffron, seal, seagreen, slate, smoke,
    white,
)
from helios_layout import CUTTER, DECK, SIDES


# At each belly station the keel and rail rise independently. The launch's
# spray chine carries a broad matte rubber band and an orange return.
SHAPE = (
    (-3.82, 0.857, 0.27, 0.99), (-3.45, 1.116, 0.166, 0.99),
    (-2.06, 1.237, 0.053, 1.004), (0.44, 1.274, 0.012, 1.037),
    (1.774, 1.267, 0.047, 1.091), (2.845, 1.016, 0.155, 1.203),
    (3.53, 0.533, 0.514, 1.329), (3.89, 0.088, 0.984, 1.412),
)


def hull(d, suffix):
    stations = SHAPE if d.near else (SHAPE[0], SHAPE[3], SHAPE[5], SHAPE[-1])
    if not d.form:
        stations = (SHAPE[0], SHAPE[3], SHAPE[-1])
    rings = []
    for x, w, low, high in stations:
        if d.near:
            yz = [(w*0.135, low), (w*0.816, low*0.78+high*0.22),
                  (w*0.932, high-0.218), (w*1.017, high-0.19), (w*1.017, high-0.069),
                  (w*0.857, high)]
        else:
            yz = [(w*0.543, low), (w, high)]
        yz.extend([(-y, z) for y, z in reversed(yz)])
        rings.append([(x, y, z) for y, z in yz])
    if d.near:
        def color(i, j):
            k = min(j, 10-j)
            return (navy, rescue, orange, rubber, amber, coral)[k] if k >= 0 else dusk
    else:
        color = None
    d.loft(rings, rescue, color, caps=True, concave=d.near)

    def wedge(section, material):
        d.prism(ORIGIN, X, Z, section, 1.952, material)

    # Stepped safety cell and a fixed smoked canopy. A bold white band
    # crosses the roof from port to starboard to identify each launch.
    if not d.form:
        d.box((-0.457, 0., 1.446), (5.82, 1.924, 0.969), orange)
        for s in SIDES:
            d.mark((-0.387,s*0.967,1.582), scale(X,s),Z,4.963,0.493,glass)
        return
    wedge([(-3.245, 0.867), (2.982, 1.047), (2.367, 1.486), (-2.658, 1.483)], rescue)
    wedge([(-2.836, 1.434), (2.494, 1.431), (1.826, 1.947), (-2.331, 1.967)], glass)
    d.prism((-0.258, 0., 2.008), X, Y, corner_rect(2.267, 1.055, 0.243 if d.near else 0.),
            0.193, orange, 0.023 if d.hi else 0., alloy)
    if not d.near:
        return
    for side in SIDES:
        with d.at(ORIGIN, mirror(side)):
            d.mark((-0.33, 0.981, 1.834), X, Z, 4.321, 0.147, smoke)
            for x in (-2.108, -0.83, 0.814, 1.806):
                d.bar((x+0.232, 0.986, 1.466), (x, 0.986, 1.946), 0.103, 0.095, orange)
            d.prism((0., 1.011, 0.), X, Z,
                    [(-1.43, 1.204), (0.461, 1.224), (0.408, 1.965), (-1.116, 1.965)],
                    0.109, orange)
            d.inscription((-0.485, 1.069, 1.587), Y, suffix, 0.407, chalk,
                          width=0.712, spacing=0.181, slant=0.111)
            d.mark((-0.296, 0.986, 1.302), X, Z, 4.82, 0.074, chalk)
            d.mark((0.106, 1.009, 1.194), X, Z, 3.981, 0.112, saffron)
            if d.hi:
                d.handle((-0.467, 1.064, 1.233), X, Z, 0.611, 0.103, 0.026)
                for x in (-1.86, 0.898, 1.607):
                    d.box((x, 0.769, 2.154), (0.108, 0.117, 0.18), gray)
                d.rod((-1.87, 0.769, 2.226), (1.618, 0.769, 2.226), 0.043, ice, 7)
                d.rod((-3.508, 0.918, 0.97), (-3.508, 0.918, 1.311), 0.032, nickel, 7)
                d.bar((-3.506, 0.918, 1.302), (-2.487, 0.918, 1.599), 0.061, 0.076, nickel)
                # Independent stretches of line between recessed eyes.
                for (a, w0, l0, h0), (b, w1, l1, h1) in zip(stations[:-2], stations[1:-1]):
                    if b-a < 0.471:
                        continue
                    p, q = (a, w0*1.013, h0-0.121), (b, w1*1.013, h1-0.122)
                    mid = add(mix(p, q, 0.5), (0., 0.041, -0.193))
                    d.hose([p, mid, q], 0.026, rope, 5)
    d.mark((-0.481, 0., 2.111), Y, X, 2.025, 1.414, cream)
    d.sun((-0.481, 0., 2.116), Y, X, 1.064, coral, navy)
    d.mark((-3.823, 0., 0.691), Y, Z, 1.487, 0.276, navy)
    d.inscription((-3.826, 0., 0.699), NX, "PILOT", 0.18, chalk, width=0.691)
    if d.hi:
        for i in SIDES:
            d.lathe((-3.79, 0.382*i, 0.474), NX,
                    [(0.01, 0.202), (0.084, 0.213), (0.124, 0.187)], alloy, 10,
                    [slate, nickel], (None, seal))
            d.bolt((-3.914, 0.382*i, 0.474), NX, 0.109, bronze)
            d.mark((-3.824, 0.716*i, 0.849), Y, Z, 0.169, 0.124, lit)
            d.rod((1.881, i*0.828, 1.93), (2.494, i*0.827, 1.474), 0.051, metal, 6)
        d.box((0.975, 0., 2.121), (0.887, 0.93, 0.174), ice, 0.039, cream)
        d.mark((0.975, 0., 2.211), Y, X, 0.583, 0.634, seagreen, 0.124)
        d.handle((0.978, 0., 2.214), Y, X, 0.395, 0.068, 0.021)
        d.box((1.922, 0., 2.091), (0.276, 0.927, 0.207), navy, 0.041, alloy)
        d.mark((2.063, 0., 2.089), NY, Z, 0.739, 0.134, day)


def davit(d, x, s):
    with d.at((x, 0., DECK), mirror(s)):
        p = 14.99
        for i in SIDES:
            with d.at((i*2.83, p, 0.)):
                d.box((0., 0., 2.203), (0.547, 0.657, 4.411), cream,
                      0.056 if d.hi else 0., alloy)
                d.bar((0., -0.08, 4.321), (0., 1.681, 4.594),
                      0.513, 0.424, ice, 0.041 if d.hi else 0., edge=alloy)
                d.rod((0., 1.594, 4.376), (0., 1.594, 1.799),
                      0.037 if d.hi else 0.077, gray, 6 if d.hi else 4, caps=False)
                if not d.form:
                    continue
                d.box((0., 0., 0.211), (0.612, 0.786, 0.424), navy)
                d.bar((0., 0.119, 3.29), (0., 1.46, 4.478), 0.214, 0.201, metal)
                d.bar((0., 0.177, 0.381), (0., 0.878, 1.07), 0.253, 0.259, alloy)
                d.bar((0., 0.642, 1.013), (0., 2.257, 1.014), 0.251, 0.262, rubber)
                if not d.near:
                    continue
                d.mark((0., -0.332, 2.235), NX, Z, 0.342, 2.912, navy, 0.021)
                d.mark((0., -0.336, 3.521), NX, Z, 0.304, 0.276, cold)
                d.caution((0., -0.339, 1.319), Z, NX, 0.865, 0.313, 4)
                d.rod((-0.338, 1.591, 4.481), (0.338, 1.591, 4.481),
                      0.214, orange, 10 if d.hi else 6)
                d.box((0., 1.592, 3.614), (0.235, 0.201, 0.393), amber)
                for t in SIDES:
                    d.bar((0., 1.595, 3.577), (0., 1.595+t*0.926, 1.915), 0.053, 0.051, bronze)
                    if d.hi:
                        d.bolt((t*0.338, 1.591, 4.481), scale(X,t), 0.136, gray)
                        d.rod((0., 1.59, 2.449), (0., 1.59+t*0.931, 1.917),
                              0.038, gray, 6)
                if d.hi:
                    d.box((0., 0., 0.875), (0.587, 0.717, 0.548), coral, 0.076, metal)
                    for t in SIDES:
                        d.bolt((0.28*t, 0., 4.098), scale(X, t), 0.166, gray)
                        d.bolt((0.281*t, 0., 3.37), scale(X, t), 0.084, bronze)
                    d.bolt((0., -0.365, 0.852), NY, 0.167, amber)
        if d.near:
            d.box((0., p, 4.215), (5.302, 0.202, 0.235), metal)
            d.mark((0., p-0.106, 4.218), NX, Z, 4.972, 0.122, amber)
            d.box((0., p, 3.927), (2.229, 0.208, 0.392), navy)
            d.inscription((0., p-0.107, 3.935), NY, "CUTTER", 0.239, white, width=0.683)


def cutters(d):
    for x, s in CUTTER:
        davit(d, x, s)
        with d.at((x, 16.58*s, DECK+0.82), mirror(s)):
            hull(d, "62A" if s < 0 else "62B")
