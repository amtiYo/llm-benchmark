"""Two-level radar crown, radio masts, roof solar arrays and air intakes."""

from math import cos, sin, tau

from drydock import NX, NY, ORIGIN, X, Y, Z, corner_rect, rot_x, rot_y, scale
from helios_detail import (
    alloy, amber, aqua, bronze, cell, chalk, charcoal, cold, coral, cream, day, dusk, gray,
    horizon, ice, lit, metal, mirror, navy, nickel, orange, port_lamp, pv, rescue, right_lamp,
    saffron, seal, shade, snow, teal, white,
)
from helios_gear import fixtures
from helios_layout import AFT_RADAR, MAIN_RADAR, MAST_LIGHTS, ROOF, SIDES, TOP_GEAR, UPPER


def pedestal(d, spindle, width, foot):
    x, y, top = spindle
    height = top-foot
    r = 0.5*width
    with d.at((x,y,foot)):
        if not d.form:
            d.rod(ORIGIN, (0.,0.,height), r, metal, 6)
            return
        d.lathe(ORIGIN, Z, [(0.,r), (0.193,r), (0.394,r*0.733), (height-0.277,r*0.733),
                            (height-0.233,r*0.949), (height,r*0.949)],
                gray, d.choose(18,12,8,6), [navy, gray, ice, alloy, charcoal], (None, metal))
        if d.near:
            d.rod((0., 0., height-0.641), (0., 0., height-0.409), r*0.742,
                  coral, 18 if d.hi else 12, caps=False)
        if d.hi:
            d.rod((0., 0., height-0.159), (0., 0., height-0.104), r*0.955, aqua, 18, caps=False)
            for i in range(10):
                a = tau*i/10.
                d.bolt((r*0.878*sin(a), r*0.878*cos(a), 0.272), Z, 0.062, nickel)


def tower(d):
    """Leaning white pylons on either side of the wheelhouse centre line."""
    w, h = 1.468, 5.63
    profile = [(-1.073, 0.), (1.095, 0.), (1.084, 1.651), (1.018, h-0.089),
               (-0.422, h), (-0.879, 1.556)]
    if not d.form:
        profile = [(-1.057, 0.), (1.084, 0.), (1.019, h), (-0.491,h)]
    d.prism(ORIGIN, X, Z, profile, w, cream, 0.052 if d.hi else 0., alloy, concave=d.form)
    d.plate((0., 0.738, 0.), X, Z,
            [(-0.818, 0.397), (0.891, 0.397), (0.867, 4.93), (-0.322, 5.176)], navy)
    d.plate((0., 0.742, 0.), X, Z, [(-0.633, 2.339), (0.913, 3.91),
                                       (0.901, 4.769), (-0.56, 3.291)], rescue)
    if not d.form:
        return
    d.box((0.031, 0., 0.271), (2.351, 1.582, 0.536), dusk, 0.059 if d.hi else 0., gray)
    d.mark((1.098, 0., 1.01), NY, Z, 1.13, 0.818, teal)
    d.mark((0.211, -0.738, 2.737), NX, Z, 1.122, 4.114, dusk)
    d.box((0.289, 0., h-0.278), (1.622, 1.646, 0.666), orange,
          0.082 if d.hi else 0., nickel)
    if not d.near:
        return
    d.mark((0.233, -0.743, 3.639), NX, Z, 0.934, 0.439, amber)
    d.sun((0.23, 0.75, 4.474), X, Z, 0.897, saffron, snow)
    d.grate((0.043, 0.748, 1.211), X, Z, 1.356, 0.869, 7)
    d.inscription((0.14, 0.75, 2.061), Y, "62", 0.564, white, width=0.731, slant=0.144)
    d.bar((-0.894, -0.679, 0.532), (-0.391, -0.68, 5.467), 0.142, 0.173, gray)
    if d.hi:
        d.bar((-0.828, 0.65, 1.027), (-0.39, 0.65, 5.377), 0.139, 0.159, metal)
        for k in range(12):
            q = 0.609 + k*0.369
            x = -1.229+q*0.138
            d.rod((x, -0.385, q), (x, 0.385, q), 0.037, nickel, 7)
        for s in SIDES:
            d.rod((-1.179, s*0.371, 0.291), (-0.507, s*0.371, 5.137), 0.051, amber, 8)
            d.box((s*0.753, 0., 0.548), (0.391, 0.64, 0.203), charcoal)
            d.mark((s*0.762, 0.793, 0.269), X, Z, 0.489, 0.157, lit)
        d.rod((1.119, -0.43, 0.383), (1.072, -0.436, 5.111), 0.069, bronze, 7)
        d.rod((1.11, 0.457, 0.387), (1.052, 0.457, 5.108), 0.071, alloy, 7)
        for x in (-0.688, 0.793):
            d.bolt((x, 0.743, 1.854), Y, 0.054)


def dome(d):
    """Stitched nose cones over deck-mounted environmental instrumentation."""
    n = d.choose(20, 12, 8, 6)
    if d.near:
        profile = [
            (0.,1.218), (0.174,1.203), (0.279,0.784), (0.644,0.732),
            (0.78,1.014), (0.98,1.171), (1.082,1.231), (1.281,1.265),
            (1.483,1.273), (1.842,1.231), (2.151,1.064),
            (2.483,0.788), (2.696,0.486), (2.79,0.188),
        ]
        colors = [gray, navy, metal, charcoal, coral, orange, teal,
                  shade, cream, ice, ice, snow, cream]
    else:
        profile = [(0., 0.871), (0.666, 0.886), (1.179, 1.314),
                   (1.964,1.231), (2.737,0.411)]
        colors = [navy, teal, ice, cream]
    d.lathe(ORIGIN, Z, profile, cream, n, colors, (None, cream))
    if d.hi:
        d.rod((0.,0.,1.386), (0.,0.,1.443), 1.289, bronze, 20, caps=False)
        for i in range(8):
            a = tau*(i+0.5)/8.
            path = [(r*0.994*sin(a), r*0.994*cos(a), z) for z,r in profile[8:]]
            d.hose(path, 0.017, shade, 5, caps=False)
            d.bolt((0.998*sin(a), 0.998*cos(a), 0.235), Z, 0.052)
        d.rod((0.,0.,2.762), (0.,0.,2.817), 0.181, metal, 10)


def photovoltaic(d):
    """Split solar panels on a raised aluminium frame, west edge lifted."""
    if not d.near:
        d.box((0., 0., 0.21), (1.58, 1.419, 0.42), gray, omit=(-3,3))
    if d.near:
        for i in SIDES:
            for j in SIDES:
                d.box((i*1.829, j*0.863, 0.173+i*0.071), (0.264, 0.242, 0.342+i*0.173),
                      shade, 0.012 if d.hi else 0., metal)
            d.box((i*1.827, 0., 0.283+i*0.164), (0.178, 2.204, 0.13), metal)
    with d.at((0., 0., 0.377), rot_y(-4.792)):
        d.box(ORIGIN, (4.54, 2.46, 0.136), gray if d.form else pv)
        if not d.form:
            return
        d.mark((0., 0., 0.072), Y, X, 2.346, 4.427, pv)
        if d.near:
            for i in range(4):
                x = (i-1.5)*1.108
                d.mark((x, 0., 0.076), Y, X, 2.244, 1.043, cell)
                d.mark((x, 0., 0.082), Y, X, 2.229, 0.019, alloy)
                if d.hi:
                    for j in range(6):
                        d.mark((x, (j-2.5)*0.358, 0.079), Y, X, 0.047, 1.049, pv)
                    for s in SIDES:
                        d.mark((x+0.268*s, 0., 0.081), Y, X, 2.231, 0.026, pv)


def roofstations(d):
    for s in SIDES:
        with d.at((10.47, 2.77*s, ROOF), mirror(s)):
            tower(d)
        with d.at((6.4, 5.17*s, ROOF), mirror(s)):
            dome(d)
        with d.at((12.62, 5.46*s, ROOF), mirror(s)):
            photovoltaic(d)
    d.box((10.91, 0., 21.755), (2.44, 7.81, 0.69), navy, 0.059 if d.hi else 0., alloy)
    d.mark((12.134, 0., 21.761), NY, Z, 7.626, 0.391, cream)
    d.mark((9.687, 0., 21.753), Y, Z, 7.626, 0.391, teal)
    if d.form:
        for s in SIDES:
            d.mark((10.91, s*3.911, 21.749), scale(X,s), Z, 2.31, 0.366, coral)
            d.bar((10.331, s*2.554, 20.293), (10.521, s*1.211, 21.423),
                  0.273, 0.318, gray)
            if d.near:
                for i in (-1, 0, 1):
                    d.mark((10.926+i*0.557, s*3.916, 21.754), scale(X,s), Z,
                           0.371, 0.141, port_lamp if s < 0 else right_lamp)
                d.lightbox((12.152, s*3.213, 21.753), NY, Z, 0.916, 0.246, lit, charcoal)
                if d.hi:
                    d.box((11.318, s*3.184, 22.269), (0.527, 0.614, 0.349), metal,
                          0.063, alloy)
                    d.mark((11.586, s*3.183, 22.269), NY, Z, 0.483, 0.248, day)
                    d.rod((10.864, s*1.917, 22.104), (10.91, s*1.917, 22.499),
                          0.169, gray, 8)
        if d.near:
            d.inscription((12.138, 0., 21.758), X, "HELIOS 62", 0.248, navy,
                          width=0.814, spacing=0.316)
            d.inscription((9.682, 0., 21.761), NX, "SAR", 0.259, white, width=0.747)
    pedestal(d, MAIN_RADAR, 1.29, 22.10)
    for i, p in enumerate(MAST_LIGHTS):
        top = p[2]
        base = 22.10 if i < 2 else UPPER+4.06
        h = top-base
        with d.at((p[0],p[1],base)):
            d.rod(ORIGIN, (0., 0., h-0.02), 0.071 if d.near else 0.117,
                  gray, 9 if d.hi else 5, caps=False)
            if d.form:
                d.rod((0., 0., h-0.25), (0., 0., h), 0.142, rescue, d.choose(10,8,6,5))
                d.box((0., 0., 0.296), (0.373, 0.336, 0.59), metal)
            if d.near and i < 2:
                d.bar((-0.316, 0., 0.086), (0., 0., 1.667), 0.066, 0.099, ice)
                d.bar((1.18, 0., 0.129), (0., 0., 1.667), 0.072, 0.084, gray)
                d.rod((0., 0., 1.397), (0., 0., 1.701), 0.113, orange, 8)
                for k in (0.57, 0.82):
                    d.rod((-0.448, 0., h*k), (0.443, 0., h*k), 0.044, gray, 7, caps=False)
                    if d.hi:
                        for s in SIDES:
                            d.rod((0.419*s, 0., h*k-0.237), (0.419*s, 0., h*k+0.232),
                                  0.023, nickel, 6)


def intake(d, w, b, h):
    # Tapered uptake. Its inside shoulder supports the second aerial deck.
    p = [(0., -0.164, w*0.461, b*0.499, 0.427),
         (1.123, -0.137, w*0.452, b*0.481, 0.496),
         (3.263, 0.367, w*0.381, b*0.433, 0.476),
         (h-0.633, 0.396, w*0.388, b*0.444, 0.482),
         (h-0.127, 0.494, w*0.375, b*0.438, 0.466),
         (h, 0.491, w*0.334, b*0.402, 0.391)]
    if not d.form:
        p = [p[0], p[2], p[-1]]
    rings = [[(x+q, r, z) for q,r in corner_rect(hw, hb, bevel if d.form else 0.)]
             for z,x,hw,hb,bevel in p]
    d.loft(rings, cream, [navy, cream, gray, rescue, orange] if d.form else [cream, rescue],
           caps=(None, charcoal))
    if not d.form:
        return
    d.mark((0.522, 0., h+0.006), Y, X, 1.882, 2.82, seal, 0.324)
    for s in SIDES:
        with d.at(ORIGIN, mirror(s)):
            with d.at((0.116, 1.275, 2.205), rot_x(3.55)):
                if d.near:
                    d.box((0., -0.035, 0.), (2.773, 0.076, 1.828), dusk)
                d.mark((0., 0.006, 0.), X, Z, 2.741, 1.786, navy, 0.113)
                d.mark((-1.193, 0.009, 0.), X, Z, 0.207, 1.53, coral)
                if d.near:
                    d.grate((0.091, 0.013, 0.178), X, Z, 2.148, 1.112, 7, seal, shade)
                    d.inscription((0.094, 0.017, -0.616), Y, "AIR", 0.193, chalk, width=0.796)
            if d.near:
                d.box((0.175, 1.384, 0.439), (2.905, 0.119, 0.317), metal)
                d.mark((0.171, 1.448, 0.434), X, Z, 2.489, 0.123, lit)
                if d.hi:
                    for j in SIDES:
                        d.bolt((j*1.164+0.163, 1.444, 0.391), Y, 0.063)
                    d.rod((1.937, 0.705, 0.249), (2.252, 0.715, 3.61), 0.065, alloy, 8)
    if d.near:
        with d.at((-2.221, 0., 0.531), rot_y(3.43)):
            d.mark((-0.006, 0., 0.), Y, Z, 1.618, 0.641, teal, 0.166)
            d.inscription((-0.011, 0., 0.014), NX, "INTAKE", 0.196, white, width=0.671)
        with d.at((-1.809, 0., 2.14), rot_y(19.05)):
            d.box((0.041, 0., 0.), (0.101, 1.147, 1.728), dusk)
            d.mark((-0.013, 0., 0.), Y, Z, 1.133, 1.719, horizon, 0.115)
            d.sun((-0.017, 0., 0.063), Y, Z, 0.857, saffron, white)
        for i in range(5 if d.hi else 2):
            x = 0.516+(i-2)*0.442
            d.bar((x, -0.764, h+0.042), (x, 0.768, h+0.042), 0.142, 0.16, metal)
        if d.hi:
            for j in range(5):
                d.mark((-2.206, (j-2.)*0.257, 0.971), Y, Z, 0.13, 0.109, orange)
            d.lightbox((2.043, 0., 3.141), NY, Z, 0.671, 0.236, cold, metal)


def uptakes(d):
    fixtures(d, TOP_GEAR, UPPER, {"intake": intake})
    d.box((-5.85, 0., 15.075), (0.82, 11.84, 0.71), navy, 0.074 if d.hi else 0., metal)
    d.mark((-6.269, 0., 15.076), Y, Z, 9.67, 0.388, coral)
    if d.form:
        d.inscription((-6.274, 0., 15.089), NX, "HELIOS", 0.312, white,
                      width=0.946, spacing=0.319)
        d.mark((-5.435, 0., 15.074), NY, Z, 9.562, 0.24, teal)
        for s in SIDES:
            d.bar((-5.85, 4.977*s, 13.374), (-5.85, 3.151*s, 14.994),
                  0.297, 0.362, alloy)
            if d.near:
                d.mark((-6.278, s*3.646, 15.089), Y, Z, 1.636, 0.139, lit)
                d.box((-5.849, s*2.868, 15.448), (0.909, 1.112, 0.239), ice)
                d.mark((-6.307, s*2.868, 15.444), Y, Z, 0.926, 0.119, cold)
                if d.hi:
                    for y in (1.83, 3.989):
                        d.bolt((-5.437, s*y, 15.078), X, 0.139)
                    d.bar((-6.152, s*4.831, 14.003), (-6.151, s*2.856, 15.071),
                          0.103, 0.107, bronze)
        if d.near:
            d.inscription((-5.432, 0., 15.078), X, "FLIGHT DECK", 0.211, white, width=0.738)
    pedestal(d, AFT_RADAR, 0.97, 15.43)
