"""HELIOS hangar envelope, through-drive apron, portal trusses and upper deck."""

from drydock import NX, NY, NZ, ORIGIN, X, Y, Z, scale
from helios_access import stairs
from helios_detail import (
    Carrier, alloy, amber, aqua, bronze, chalk, charcoal, cold, coral, cream, day, dusk, enamel,
    glass, gray, horizon, ice, lit, metal, mint, mirror, navy, nickel, orange, reverse,
    right_lamp, rope, saffron, seal, seagreen, shade, skid, slate, smoke, snow, teal, turquoise,
    walk, white,
)
from helios_gear import fixtures
from helios_layout import BAY, BAY_GEAR, BAY_WINDOWS, CROSS, DECK, LAMPS, SIDES, SKYDECK, UPPER

WALL_HEIGHT = UPPER-DECK-0.46


def portal(d, sign):
    """High-clearance overhead door. The cassette is above the clear opening."""
    index = "01" if sign < 0 else "02"
    entry = BAY[0] if sign < 0 else BAY[1]
    h = WALL_HEIGHT
    with d.at((entry, 0., DECK), reverse(sign)):
        d.box((0., 0., (4.41+h)*0.5), (0.58, 10.83, h-4.41), cream)
        for t in SIDES:
            with d.at(ORIGIN, mirror(t)):
                d.box((0., 7.30, h*0.5), (0.54, 3.77, h), ice, 0.091 if d.hi else 0., shade)
                d.mark((0.274, 7.30, 2.46), NY, Z, 3.44, 4.397, navy,
                       0.286 if d.form else 0.)
                d.mark((0.28, 7.30, 3.946), NY, Z, 3.05, 0.925, coral)
                if not d.form:
                    continue
                d.prism((0., 0., 0.), Y, Z, [(5.43, 3.667), (5.43, 4.439), (4.658, 4.439)],
                        0.541, charcoal)
                d.box((0., 5.436, 1.891), (0.734, 0.194, 3.771), gray,
                      0.031 if d.hi else 0., nickel)
                d.bar((0., 5.433, 3.683), (0., 4.661, 4.455), 0.724, 0.201, metal)
                d.box((0., 5.596, 0.786), (0.786, 0.477, 1.55), saffron)
                d.inscription((0.288, 7.302, 2.733), X, index, 1.101 if d.near else 1.22,
                              chalk, width=0.793, slant=0.103)
                if not d.near:
                    continue
                d.mark((0.371, 5.44, 2.557), NY, Z, 0.116, 1.853, mint)
                d.lightbox((0.325, 7.30, 4.668), NY, Z, 2.131, 0.226, lit, navy)
                d.inscription((0.289, 7.298, 3.943), X, "HANGAR", 0.439, snow, width=0.693, spacing=0.215)
                d.mark((-0.274, 7.315, 2.749), Y, Z, 3.217, 2.172, dusk, 0.256)
                d.inscription((-0.278, 7.315, 2.882), NX, "FLIGHT" if sign < 0 else "BOW",
                              0.358, white, width=0.755, spacing=0.204)
                d.mark((-0.278, 7.315, 2.244), Y, Z, 2.829, 0.153, turquoise)
                d.caution((0.397, 5.596, 0.778), Z, Y, 1.363, 0.339, 4)
                d.caution((-0.396, 5.596, 0.778), Z, NY, 1.363, 0.339, 4)
                if not d.hi:
                    continue
                d.box((0.329, 8.847, 2.679), (0.174, 0.163, 4.921), alloy, 0.023, metal)
                for k in range(8):
                    d.bolt((0.419, 8.847, 0.558+k*0.591), X, 0.041)
                d.box((0.383, 7.64, 1.079), (0.252, 1.608, 1.209), orange,
                      0.048, metal)
                d.mark((0.513, 7.64, 1.079), NY, Z, 1.362, 0.973, ice, 0.036)
                d.inscription((0.518, 7.64, 1.237), X, "SAR", 0.304, coral, width=0.743)
                d.grate((0.518, 7.64, 0.841), NY, Z, 1.151, 0.292, 4)
                d.box((0.401, 6.193, 1.319), (0.34, 0.399, 0.551), metal, 0.02, nickel)
                d.mark((0.574, 6.193, 1.32), NY, Z, 0.312, 0.467, seal)
                d.mark((0.579, 6.193, 1.433), NY, Z, 0.192, 0.123, aqua)
                for k in SIDES:
                    d.dot((0.578, 6.193+k*0.064, 1.218), NY, Z, 0.047,
                          right_lamp if k > 0 else coral, 8)
                d.hose([(0.335, 6.19, 1.54), (0.335, 6.19, 1.88),
                        (0.335, 5.723, 1.98), (0.335, 5.64, 2.09),
                        (0.335, 5.64, 3.37)], 0.033, charcoal, 6)
        if not d.form:
            return
        d.box((0., 0., 4.478), (0.784, 9.327, 0.21), gray)
        d.mark((0.301, 0., 4.917), NY, Z, 9.46, 0.486, navy)
        if d.near:
            d.inscription((0.308, 0., 4.919), X, "CLEARANCE 4 M", 0.31,
                          white, width=0.708, spacing=0.181)
            for s in SIDES:
                d.mark((0.313, s*3.59, 4.922), NY, Z, 1.52, 0.119, cold)
                d.mark((-0.298, s*2.83, 4.91), Y, Z, 2.821, 0.138, coral)
            d.inscription((-0.302, 0., 4.921), NX, "EXIT", 0.304, navy)
            d.caution((0.396, 0., 4.475), NY, Z, 9.15, 0.171, 27)
            if d.hi:
                for i in range(-4, 5):
                    d.box((0.353, i*1.04, 4.625), (0.124, 0.447, 0.11), alloy, 0.014, nickel)
                    d.bolt((0.407, i*1.04, 4.625), X, 0.039, bronze)
                for s in SIDES:
                    d.rod((0., s*4.056, 4.608), (0., s*4.521, 4.608), 0.246, orange, 9)


def walls(d, side):
    lo, hi, y = BAY
    h = WALL_HEIGHT
    a, b = CROSS-2.22, CROSS+2.22
    (u, v), (l, r) = BAY_WINDOWS
    with d.at((0., side*y, DECK), mirror(side)):
        for start, end in ((lo, u), (v, a), (b, l), (r, hi)):
            x = (start+end)*0.5
            width = end-start
            d.box((x, 0., h*0.5), (width, 0.43, h), ice)
            if d.form:
                d.mark((x, 0.218, 1.536), X, Z, width, 3.066, navy)
                d.mark((x, 0.222, 2.969), X, Z, width, 0.342, teal)
                d.box((x, -0.216, 2.598), (0.183, 0.229, 5.145), gray)
            if d.hi:
                d.box((x, 0.246, 2.314), (0.426, 0.165, 4.512), metal, 0.041, alloy)
                for j in range(6):
                    d.bolt((x, 0.331, 0.525+0.706*j), Y, 0.041)
        for start, end in BAY_WINDOWS:
            x, width = (start+end)*0.5, end-start
            d.box((x, 0., 0.56), (width, 0.43, 1.12), navy)
            d.box((x, 0., (2.94+h)*0.5), (width, 0.43, h-2.94), cream)
            d.box((x, 0., 2.032), (0.204, 0.379, 1.826), alloy)
            if not d.form:
                continue
            d.box((x, 0., 1.097), (width, 0.569, 0.121), alloy)
            d.mark((x, 0.219, 3.162), X, Z, width, 0.441, teal)
            d.mark((x, 0.221, 4.634), X, Z, width, 0.473, horizon)
            d.inscription((x, 0.225, 4.644), Y, "HELIOS", 0.362, cream, width=0.811, slant=0.142)
            if not d.near:
                continue
            d.mark((x, -0.219, 3.31), NX, Z, width, 0.561, coral)
            d.mark((x, -0.218, 4.421), NX, Z, width, 0.281, gray)
            d.mark((x, -0.219, 0.673), NX, Z, width, 0.393, turquoise)
            for s in SIDES:
                center = x+s*width*0.261
                d.inscription((center, -0.223, 3.324), NY, "STARBOARD" if side > 0 else "PORT", 0.261,
                              cream, width=0.78)
                d.grate((center, 0.222, 3.905), X, Z, 0.382*width, 0.619, 5, navy, metal)
                # Recessed smoked quarter lights and an open middle pane.
                edge = x+s*(width*0.5-0.392)
                d.box((edge, 0., 2.026), (0.784, 0.081, 1.82), glass)
                d.box((edge-s*0.387, 0., 2.026), (0.105, 0.321, 1.875), gray)
                if d.hi:
                    d.mark((edge, 0.045, 2.514), X, Z, 0.664, 0.274, smoke)
                    d.mark((edge, -0.047, 2.536), NX, Z, 0.641, 0.219, smoke)
                    d.mark((edge, -0.049, 1.529), NX, Z, 0.543, 0.273, seal)
                    d.sun((edge, -0.053, 1.529), NX, Z, 0.211, amber, teal)
                    d.mark((center, -0.253, 1.122), NX, Z, width*0.32, 0.038, cold)
                    d.box((center, 0., 2.926), (width*0.463, 0.469, 0.127), metal)
            if d.hi:
                for z in (4.211, 4.51):
                    d.rod((start, -0.272, z), (end, -0.272, z), 0.072, bronze, 8)
                for j in range(4):
                    px = start+0.44+j*(width-0.88)/3.
                    d.box((px, -0.316, 4.365), (0.17, 0.158, 0.603), alloy)
        d.box((CROSS, 0., (3.46+h)*0.5), (4.44, 0.43, h-3.46), ice)
        d.mark((CROSS, 0.22, 4.415), X, Z, 4.231, 1.178, coral)
        if d.form:
            d.inscription((CROSS, 0.225, 4.492), Y, "TRANSFER", 0.468, chalk,
                          width=0.73, spacing=0.213)
            d.box((CROSS, 0., 3.54), (4.664, 0.551, 0.21), gray)
            for i in SIDES:
                px = CROSS+i*2.214
                d.box((px, 0., 1.741), (0.169, 0.551, 3.48), metal)
                if d.near:
                    d.mark((px, 0.278, 1.849), X, Z, 0.119, 2.98, aqua)
                    d.mark((px, -0.278, 1.849), NX, Z, 0.119, 2.98, white)
        if d.near:
            d.inscription((CROSS, -0.227, 4.284), NY, "EXIT", 0.415, navy)
            d.caution((CROSS, 0.282, 3.54), X, Z, 4.25, 0.175, 13)
            for x in (a-0.338, b+0.338):
                d.box((x, 0., 0.571), (0.379, 0.631, 1.148), amber,
                      0.057 if d.hi else 0., metal)
                d.mark((x, 0.319, 0.768), X, Z, 0.263, 0.418, seal)


def floor(d):
    # The uninterrupted drive line meets the transfer path at a contrasting
    # square. Moving vehicles retain more than 6.6 m of clear berth.
    if not d.form:
        return
    d.mark((3.61, 0., DECK+0.007), Y, X, 7.52, 32.93, slate)
    d.mark((CROSS, 0., DECK+0.009), Y, X, 24.61, 3.47, seagreen)
    for s in SIDES:
        f = 13.41 if s > 0 else -6.68
        d.mark((f, -3.417, DECK+0.013), Y, X, 0.155, 11.82, saffron)
        d.mark((f, 3.417, DECK+0.013), Y, X, 0.155, 11.82, saffron)
        d.mark((CROSS+1.663*s, 0., DECK+0.014), Y, X, 24.388, 0.117, ice)
        if d.near:
            d.mark((CROSS+1.914*s, 0., DECK+0.013), Y, X, 20.786, 0.184, charcoal)
            for t in SIDES:
                d.mark((f, t*3.89, DECK+0.013), Y, X, 0.095, 11.69, amber)
            for j in range(6):
                d.mark((f+(j-2.5)*2.12, 0., DECK+0.014), Y, X, 0.115, 1.19, ice)
            d.caution((BAY[0]+0.273, 7.262*s, DECK+0.015), Y, X, 3.665, 0.408, 9)
            d.caution((BAY[1]-0.291, 7.262*s, DECK+0.015), Y, X, 3.665, 0.408, 9)
            d.label((CROSS, 11.381*s, DECK+0.015), scale(X, s), scale(Y, -s),
                    "BAY", 0.611, chalk, width=0.848, spacing=0.274)
    if d.near:
        d.dot((CROSS, 0., DECK+0.016), Y, X, 1.282, navy, 26)
        d.sun((CROSS, 0., DECK+0.018), Y, X, 1.79, saffron, cream)
        for i in SIDES:
            for j in range(5):
                d.mark((CROSS, (j+1)*1.78*i, DECK+0.016), Y, X, 0.145, 1.124, enamel)


def upper(d):
    lo, hi, y = SKYDECK
    x = (lo + hi) * 0.5
    with d.at((0., 0., UPPER)):
        d.box((x, 0., -0.23), (hi-lo, y*2, 0.46), walk, 0.044 if d.hi else 0., alloy)
        if not d.form:
            return
        d.mark((x, 0., -0.462), X, Y, hi-lo-0.18, 19.44, gray)
        d.mark((-2.94, 0., 0.003), Y, X, 3.04, 14.37, slate)
        for s in SIDES:
            with d.at(ORIGIN, mirror(s)):
                # Both the upper apron and open exit at the head of the
                # staircase remain flush with the sky deck.
                stair = -2.10 if s < 0 else 7.30
                d.mark((x, 9.904, -0.225), X, Z, hi-lo-0.128, 0.264, navy)
                d.mark((stair, 5.678, 0.005), X, NY, 2.45, 8.272, slate)
                d.mark((x, 8.474, 0.004), Y, X, 1.94, 27.73, skid)
                d.mark((stair, 9.652, 0.009), Y, X, 0.276, 2.431, orange)
                for a, b in ((lo+0.12, stair-1.536), (stair+1.536, hi-0.12)):
                    d.rail((a, 9.754, 0.), (b, 9.754, 0.), ice)
                    d.mark(((a+b)*0.5, 9.499, 0.01), Y, X, 0.096, b-a, saffron)
                if d.near:
                    for m in SIDES:
                        d.mark((stair+m*1.168, 5.691, 0.013), Y, X, 8.274, 0.114, chalk)
                    d.mark((-2.946, 1.398, 0.009), Y, X, 0.111, 14.21, bronze)
                    d.label((stair, 9.116, 0.015), X, NY, "UPPER", 0.361, chalk, width=0.781)
                    for i in range(10):
                        p = lo+1.539+i*2.788
                        d.mark((p, 9.908, -0.223), X, Z, 0.481, 0.117,
                               lit if i%2 else coral)
                    for a in range(6):
                        d.mark((lo+0.881+a*4.49, 8.469, 0.006), Y, X, 1.806, 0.043, gray)
                if d.hi:
                    for a in range(11):
                        d.mark((lo+1.607+a*2.478, 6.877, 0.003), Y, X, 1.046, 0.052, charcoal)
        for s, p in ((-1, lo), (1, hi)):
            x1 = p-s*0.12
            d.rail((x1, -9.754, 0.), (x1, 9.754, 0.), ice, gap=2.69)
            d.mark((p+s*0.003, 0., -0.233), scale(Y, -s), Z, 19.463, 0.292, navy)
            d.mark((x1-s*0.224, 0., 0.01), Y, X, 18.864, 0.146, saffron)
            if d.near:
                for i in (-3, -2, -1, 1, 2, 3):
                    d.mark((p+s*0.006, i*2.75, -0.227), scale(Y, -s), Z, 0.875, 0.136, lit)


def overhead(d):
    """Clear central lane with a gantry and flexible pendant over the cradle."""
    if not d.form:
        return
    lo, hi, _ = BAY
    h = UPPER-0.46
    for x in (-7.27, -2.21, 4.93, 10.035, 14.887) if d.near else (-2.21, 10.035):
        d.box((x, 0., h-0.186), (0.285, 18.35, 0.341), dusk)
        if d.near:
            d.box((x, 0., h-0.323), (0.412, 18.37, 0.124), gray)
            for s in SIDES:
                d.bar((x, s*9.17, h-1.608), (x, s*7.855, h-0.30), 0.239, 0.273, alloy)
                if d.hi:
                    for i in (0., 1.991, 5.726):
                        y = s*(1.189+i)
                        d.bolt((x, y, h-0.385), NZ, 0.068)
    if not d.near:
        return
    for x, y, z in LAMPS[:6]:
        d.box((x, y, z+0.336), (2.116, 0.841, 0.228), navy,
              0.076 if d.hi else 0., metal)
        for s in SIDES:
            d.bar((x+s*0.846, y, z+0.412), (x+s*0.846, y, h), 0.153, 0.169, alloy)
            d.mark((x, y+s*0.193, z+0.219), X, Y, 1.867, 0.264, day, 0.043)
            if d.hi:
                d.mark((x, y+s*0.426, z+0.332), scale(X, s), Z, 1.934, 0.108, cold)
        if d.hi:
            for j in range(4):
                d.box((x+(j-1.5)*0.501, y, z+0.208), (0.041, 0.765, 0.041), nickel)
    for s in SIDES:
        y = 5.638*s
        d.box((3.833, y, h-0.42), (26.768, 0.604, 0.68), shade)
        d.mark((3.833, y, h-0.765), X, Y, 26.54, 0.542, teal)
        d.rod((lo+0.348, y-s*0.694, h-0.488), (hi-0.341, y-s*0.694, h-0.488),
              0.144, bronze, 8, caps=False)
        if not d.hi:
            continue
        d.rod((lo+0.15, y-s*0.376, h-0.501), (hi-0.11, y-s*0.376, h-0.501),
              0.083, metal, 6, caps=False)
        d.rod((lo+0.14, s*0.614, h-0.371), (hi-0.09, s*0.614, h-0.371),
              0.152, charcoal, 8, caps=False)
        for i in range(8):
            x = lo+1.808+3.377*i
            d.box((x, y-0.338*s, h-0.515), (0.144, 1.305, 0.531), metal)
            d.grate((x+1.29, y, h-0.77), X, Y, 1.763, 0.431, 5)
            d.rod((x, 0.614*s, h-0.373), (x+0.139, 0.614*s, h-0.373),
                  0.174, orange, 8, caps=False)
            if s > 0:
                d.mark((x, 0., h-0.004), X, Y, 0.091, 17.113, seal)
    # Yellow sliding beam and chain-reel carriage sit exactly over the
    # centreline of the AUV service bay.
    for y in (-7.88, -5.41):
        d.box((11.527, y, h-0.864), (8.922, 0.245, 0.431), amber)
        if d.hi:
            d.box((11.518, y, h-1.051), (8.999, 0.471, 0.088), charcoal)
            for x in (8.095, 10.04, 12.62, 14.847):
                d.bar((x, y, h-0.74), (x, y, h), 0.119, 0.181, dusk)
    d.box((11.76, -6.64, h-1.179), (1.971, 3.518, 0.567), saffron,
          0.088 if d.hi else 0., metal)
    d.mark((11.76, -4.877, h-1.179), X, Z, 1.677, 0.422, charcoal)
    d.inscription((11.76, -4.873, h-1.16), Y, "LIFT", 0.219, ice, width=0.772)
    if d.hi:
        for i in SIDES:
            d.box((11.76+0.67*i, -6.64, h-1.452), (0.317, 0.803, 0.452), metal)
            d.rod((11.76+0.63*i, -6.64, h-1.602), (11.76+1.16*i, -6.64, DECK+2.581),
                  0.039, rope, 6)
        for x in (10.13, 13.02):
            d.caution((x, -5.283, h-0.854), X, Z, 1.066, 0.214, 4)


def build(level):
    from helios_cutter import cutters
    from helios_finish import drains
    from helios_lab import FIELD

    d = Carrier(level, 623)
    stairs(d, True)
    upper(d)
    floor(d)
    overhead(d)
    for s in SIDES:
        portal(d, s)
        walls(d, s)
    fixtures(d, BAY_GEAR, DECK, FIELD)
    cutters(d)
    drains(d)
    d.chips(451)
    return d
