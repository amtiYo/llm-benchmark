"""Forecastle and twin longitudinal research davits for the SELENE survey sub."""

from math import cos, sin, tau

from drydock import NX, NY, ORIGIN, X, Y, Z, aligned, mix, move, norm, scale, sub
from helios_detail import (
    Carrier, alloy, amber, beam, bronze, chalk, charcoal, cold, coral, cream, day, dusk, gray,
    horizon, ice, lit, metal, mirror, navy, nickel, orange, rescue, rope, saffron, seal, skid,
    slate, tar, teal, white,
)
from helios_gear import fixtures
from helios_layout import BOW_GEAR, CRANE, DECK, HULL, SIDES
from helios_probe import launch

START = (33.02, 6.66, 7.67)
TIP = (42.00, 5.26, 14.35)


def foot(d):
    # The outer jacket wraps around the mechanical pivots and engine
    # access. The inner shoulder is left free for deck access.
    with d.at((*CRANE, DECK)):
        outline = [(-2.218, 0.), (2.218, 0.), (2.166, 0.831), (1.393, 2.069),
                   (0.454, 2.069), (-1.993, 0.971)]
        d.prism(ORIGIN, X, Z, outline, 1.81, navy, 0.057 if d.hi else 0., gray)
        d.mark((0., 0.91, 0.365), X, Z, 3.962, 0.412, rescue)
        d.mark((0., -0.91, 0.373), NX, Z, 3.962, 0.413, teal)
        if not d.form:
            return
        d.box((0., 0., 0.118), (4.442, 1.875, 0.232), gray)
        d.box((-1.297, 0., 1.083), (1.617, 1.401, 1.021), amber,
              0.065 if d.hi else 0., bronze)
        for s in SIDES:
            with d.at(ORIGIN, mirror(s)):
                d.prism((0., 0.692, 0.), X, Z,
                        [(-0.664, 1.007), (1.878, 0.583), (1.513, 2.13),
                         (1.133, 2.511), (0.68, 2.451)], 0.291, saffron,
                        0.041 if d.hi else 0., bronze)
                d.rod((0.959, 0.694, 2.074), (0.959, 0.96, 2.074), 0.458, metal,
                      14 if d.hi else 7)
                if d.near:
                    d.rod((0.959, 0.961, 2.074), (0.959, 1.043, 2.074), 0.311, charcoal, 13)
                    d.bolt((0.959, 1.043, 2.074), Y, 0.205, bronze)
                    d.mark((0.831, 0.913, 0.958), X, Z, 1.419, 0.697, dusk, 0.083)
                    d.inscription((0.831, 0.918, 0.991), Y, "03", 0.414, white,
                                  width=0.795, slant=0.147)
                    d.grate((-1.091, 0.917, 0.781), X, Z, 1.46, 0.312, 4)
                    d.mark((-1.182, 0.714, 1.332), X, Z, 1.167, 0.281, seal)
                    d.mark((-1.182, 0.717, 1.331), X, Z, 0.911, 0.147, cold)
                    if d.hi:
                        for k in range(7):
                            t = k*tau/7
                            d.bolt((0.959+0.364*sin(t), 0.961, 2.074+0.366*cos(t)), Y, 0.042)
                        d.handle((-1.162, 0.915, 0.987), X, Z, 0.806, 0.102, 0.032)
                        for q in range(5):
                            d.bolt((-1.746+q*0.871, 0.941, 0.119), Y, 0.041, bronze)
        if d.near:
            d.caution((-2.108, 0., 1.239), Y, Z, 1.142, 0.323, 4)
            d.inscription((-2.112, 0., 1.474), NX, "GANTRY", 0.151, navy, width=0.726)
            if d.hi:
                d.hose([(-1.38, 0.417, 1.581), (-1.421, 0.403, 1.906),
                        (-0.666, 0.399, 2.069), (0.064, 0.422, 1.673),
                        (0.657, 0.411, 1.638)], 0.056, tar, 7)
                d.hose([(-1.572, 0.328, 1.58), (-1.571, 0.329, 1.991),
                        (-0.671, 0.341, 2.156), (0.119, 0.375, 1.738),
                        (0.632, 0.383, 1.735)], 0.04, orange, 6)


def member(d):
    span = sub(TIP, START)
    length = norm(span)
    with d.at(START, aligned(span, Z)):
        x = length*0.5
        if not d.form:
            d.box((x, 0., 0.), (length, 1.03, 1.12), amber)
            return
        for k in SIDES:
            d.box((x, 0., 0.487*k), (length+0.173, 1.073, 0.296), saffron,
                  0.03 if d.hi else 0., bronze)
        cells = 7 if d.near else 5
        for j in range(cells):
            a = j*length/cells
            b = (j+1)*length/cells
            q = 1 if j%2 else -1
            d.bar((a, 0., q*0.466), (b, 0., -q*0.466), 0.827, 0.216,
                  orange, 0.031 if d.hi else 0., edge=amber)
        d.box((0.612, 0., 0.), (1.313, 1.117, 1.078), amber)
        d.box((length-0.636, 0., 0.), (1.392, 1.086, 1.108), orange)
        d.box((x+0.21, 0., 0.), (4.019, 1.08, 0.882), navy)
        for s in SIDES:
            with d.at(ORIGIN, mirror(s)):
                d.mark((x+0.21, 0.547, 0.), X, Z, 3.794, 0.648, dusk)
                if not d.near:
                    continue
                d.inscription((x+0.209, 0.552, 0.019), Y, "SELENE", 0.407, white,
                              up=Z, width=0.791, spacing=0.221, slant=0.133)
                for q in (2.19, 9.066):
                    d.caution((q, 0.541, 0.48), X, Z, 1.919, 0.17, 6)
                    d.mark((q, 0.541, -0.488), X, Z, 1.789, 0.149, chalk)
                for j in (0.211, length-0.271):
                    d.rod((j, 0.489, 0.), (j, 0.589, 0.), 0.397,
                          gray, 13 if d.hi else 7)
                    d.bolt((j, 0.59, 0.), Y, 0.223, bronze)
                if d.hi:
                    for j in range(8):
                        d.bolt((length*j/7., 0.541, 0.489 if j%2 else -0.486),
                               Y, 0.062, nickel)
                    d.rod((0.484, 0.417, 0.722), (length-0.296, 0.417, 0.721), 0.047,
                          alloy, 7)
                    d.mark((x+0.184, 0.554, -0.267), X, Z, 3.369, 0.048, amber)
        if d.near:
            d.rod((0.423, -0.201, -0.726), (length-0.438, -0.201, -0.717), 0.097, gray, 9)
            d.rod((0.422, 0.212, -0.721), (length-0.407, 0.209, -0.726), 0.077, bronze, 7)
            for i in range(4):
                t = 0.829+i*(length-1.778)/3.
                d.box((t, 0., -0.674), (0.223, 0.802, 0.327), metal)
            if d.hi:
                for i in range(17):
                    q = 0.451+(length-0.763)*i/16.
                    d.box((q, 0., 0.658), (0.118, 0.925, 0.079), gray)
    if d.form:
        # The backstay and ram are above head height before leaving
        # their foundations.
        a = (30.97, 6.644, 6.992)
        b = mix(START, TIP, 0.511)
        d.rod(a, b, 0.137, nickel, d.choose(10,8,6,5))
        d.rod(a, mix(a, b, 0.54), 0.237, rescue, d.choose(10,8,6,5))
        if d.near:
            d.rod(mix(a, b, 0.52), mix(a, b, 0.572), 0.261, metal, 9)
            d.rod(mix(a, b, 0.104), mix(a, b, 0.144), 0.256, gray, 9)
            d.line((31.173,6.399,7.144), (41.831,5.201,14.628), 0.818, 0.048, tar, 0.219)
            if d.hi:
                d.line((30.842,6.744,7.16), (41.864,5.521,14.591), 0.743, 0.036, bronze, 0.21)


def head(d):
    """The bridle is fixed to a pair of wound tension blocks, beneath
    the weather-protected drive and its fore-and-aft service access."""
    x = 42.39
    d.box((x, 0., 14.595), (1.531, 12.11, 1.17), saffron, 0.072 if d.hi else 0., metal)
    d.mark((x+0.771, 0., 14.598), NY, Z, 11.321, 0.784, navy)
    d.mark((x-0.771, 0., 14.593), Y, Z, 11.417, 0.807, navy)
    if d.form:
        for i in SIDES:
            y = scale(Y, -i)
            d.inscription((x+i*0.776, 0., 14.626), scale(X,i),
                          "OCEAN SURVEY", 0.484, white, width=0.812, spacing=0.186, slant=0.106)
            if d.near:
                for s in SIDES:
                    d.caution((x+i*0.777, 4.128*s, 14.681), y, Z, 1.93, 0.368, 5)
                    d.mark((x+i*0.78, s*4.144, 14.318), y, Z, 1.89, 0.108, lit)
        d.box((x, 0., 14.038), (1.313, 4.291, 0.653), metal,
              0.049 if d.hi else 0., alloy)
        d.mark((x, 0., 15.186), Y, X, 10.822, 1.329, skid)
        d.box((x-0.003, 0., 15.191), (1.252, 5.067, 0.289), orange)
        if d.near:
            d.grate((x, 0., 15.342), Y, X, 4.787, 1.066, 7)
    for s in SIDES:
        with d.at((x, 0., 0.), mirror(s)):
            y = 1.186
            d.rod((0., y, 12.524), (0., y, 14.18), 0.083 if d.near else 0.137,
                  charcoal, 8 if d.hi else 5, caps=False)
            d.box((0.04, y, 12.562), (0.629, 0.636, 0.551), amber,
                  0.061 if d.hi else 0., metal)
            if not d.form:
                continue
            d.rod((0.032, y-0.441, 13.696), (0.032, y+0.438, 13.696), 0.39,
                  gray, d.choose(14,9,6,4))
            d.rod((0., 5.924, 14.59), (0., 6.204, 14.59), 0.474, gray, d.choose(16, 10, 7, 5))
            d.mark((0., 6.209, 14.594), X, Z, 0.459, 0.419, orange)
            if not d.near:
                continue
            d.box((0., 4.244, 13.927), (1.024, 1.077, 0.361), dusk)
            d.lightbox((0., 4.246, 13.711), X, Y, 0.807, 0.832, day)
            for t in SIDES:
                d.rod((0.032+0.283*t, y, 12.517), (0.032+0.328*t, y, 13.783),
                      0.037, tar, 6)
                d.rod((0.032, y+0.37*t, 13.69), (0.032, y+0.47*t, 13.69), 0.471,
                      rescue, d.choose(14,9,6,4))
                d.dot((0.041+t*0.318, y, 12.571), scale(Y,-t), Z, 0.188, metal, 10)
                if d.hi:
                    d.bolt((0.041+t*0.321, y, 12.574), scale(X,t), 0.103, bronze)
                    for i in range(6):
                        d.bolt((t*0.768, 0.89*i+0.61, 14.168), scale(X,t), 0.046)
            if d.hi:
                d.bolt((0., 6.212, 14.589), Y, 0.177, nickel)
                d.bar((-0.457, 2.772, 14.034), (-0.398, 4.907, 13.678),
                      0.147, 0.197, gray)
                d.rod((0.486, 2.41, 15.291), (0.486, 5.67, 15.291), 0.061, metal, 8)
                for j in range(5):
                    a = 0.78+j*0.157
                    d.rod((0.032, a, 13.695), (0.032, a+0.076, 13.695), 0.415, rope, 12)
                for j in range(3):
                    d.box((0.414, 3.001+1.191*j, 15.194), (0.307, 0.212, 0.273), gray)


def survey_floor(d):
    """Sun emblem at the foredeck survey station, flush with the cargo path."""
    if not d.form:
        return
    cx = 28.031
    d.mark((28.996, 0., DECK+0.009), Y, X, 7.441, 17.643, slate)
    d.dot((cx, 0., DECK+0.012), X, NY, 3.273, horizon, d.choose(40,28,16,8))
    d.flare((cx, 0., DECK+0.014), Y, X, 3.053, 3.197, teal, d.choose(40,28,16,8))
    d.sun((cx-0.179, 0., DECK+0.017), Y, X, 4.289, saffron, cream)
    d.label((33.576, 0., DECK+0.015), Y, X, "HELIOS", 1.101, chalk,
            width=0.898, spacing=0.143, slant=0.169)
    for s in SIDES:
        y = 3.419*s
        d.mark((28.991, y, DECK+0.012), Y, X, 0.146, 17.563, saffron)
        d.mark((28.992, y+s*0.461, DECK+0.012), Y, X, 0.097, 17.491, amber)
        d.mark((37.691, 5.185*s, DECK+0.016), Y, X, 3.912, 0.184, chalk)
        d.rail((38.353, s*3.926, DECK), (38.353, s*7.395, DECK), orange)
        if not d.near:
            continue
        d.mark((33.419, s*4.931, DECK+0.017), Y, X, 0.229, 6.512, coral)
        for i in range(5):
            d.mark((21.049+i*3.578, s*3.68, DECK+0.019), Y, X, 0.079, 1.151, gray)
        d.caution((32.039, 5.483*s, DECK+0.014), X, NY, 4.882, 0.302, 11)
        d.caution((32.061, 7.868*s, DECK+0.014), X, NY, 4.913, 0.309, 11)
        d.mark((24.712, 9.223*s, DECK+0.013), Y, X, 0.167, 3.588, ice)
        d.mark((32.084, 8.016*s, DECK+0.018), Y, X, 0.074, 4.992, chalk)
        d.mark((43.492, s*HULL, DECK+0.013), Y, X, 3.017, 5.817, skid, 0.42)
        d.label((44.997, s*HULL, DECK+0.015), Y, X, "62", 1.378, chalk,
                width=0.696, spacing=0.172, slant=0.101)
        # Recessed forecastle service plates, forward lights and wave lips.
        if d.hi:
            d.mark((41.958, s*HULL, DECK+0.016), Y, X, 2.013, 1.839, metal, 0.261)
            d.mark((41.958, s*HULL, DECK+0.018), Y, X, 1.897, 1.682, dusk, 0.237)
            d.mark((41.958, s*HULL, DECK+0.021), Y, X, 1.713, 1.553, slate, 0.226)
            for i in SIDES:
                d.mark((41.946, s*HULL+i*0.777, DECK+0.024), Y, X, 0.094, 0.360, bronze)
                d.mark((41.941, s*HULL+i*0.773, DECK+0.026), Y, X, 0.041, 0.288, alloy)
                d.box((47.652, s*HULL+i*0.809, DECK+0.947), (0.214, 0.627, 0.231), metal,
                      0.053, gray)
                d.mark((47.763, s*HULL+i*0.809, DECK+0.941), NY, Z, 0.473, 0.134, day)
            d.inscription((47.935, HULL*s, DECK+0.51), X, "62", 0.431, orange,
                          width=0.731, slant=0.143)
            for j in range(7):
                x = 26.99+j*1.697
                d.mark((x, 9.056*s, DECK+0.009), Y, X, 0.038, 1.44, gray)
                d.mark((x, 9.174*s, DECK+0.011), Y, X, 0.074, 1.233, ice)
    if d.near:
        d.label((32.356, 0., DECK+0.014), Y, X, "SURVEY 62", 0.495, teal,
                width=0.758, spacing=0.337, slant=0.093)
        d.label((36.801, 0., DECK+0.015), Y, X, "EDGE", 0.574, white,
                width=0.796, spacing=0.211)
        d.caution((37.898, 0., DECK+0.015), Y, X, 7.578, 0.439, 13)
        for j in range(3):
            d.mark((21.447+j*1.422, 0., DECK+0.014), Y, X, 0.114, 0.967, ice)
    if d.hi:
        for i in range(16):
            t = i*tau/16.
            u, v = (cos(t),sin(t),0.), (-sin(t),cos(t),0.)
            d.mark(move((cx, 0., DECK+0.018), u, 2.942), v, u, 0.086,
                   0.254 if i%4 == 0 else 0.129, chalk)
        for j in (-3,-2,-1,1,2,3):
            d.box((38.196, 1.133*j, DECK+0.031), (0.273, 0.588, 0.076), charcoal,
                  0.019, alloy)
            d.mark((38.199, 1.133*j, DECK+0.071), Y, X, 0.439, 0.137, beam)


def build(level):
    d = Carrier(level, 625)
    fixtures(d, BOW_GEAR, DECK)
    survey_floor(d)
    for s in SIDES:
        with d.at(ORIGIN, mirror(s)):
            foot(d)
            member(d)
    head(d)
    launch(d)
    d.chips(342)
    return d
