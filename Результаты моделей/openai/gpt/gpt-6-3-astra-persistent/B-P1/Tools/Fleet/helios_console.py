"""Wheelhouse hardware, engraved controls and two luminous survey tables."""

from itertools import pairwise
from math import cos, sin, tau

from drydock import (
    NX, ORIGIN, P, X, Y, Z, coord, corner_rect, light, move, rot_x, rot_y, rot_z, scale,
)
from helios_detail import (
    alloy, amber, aqua, beam, black, bronze, chalk, charcoal, coral, cream, dusk, glow, gray,
    ice, lit, metal, mint, navy, nickel, orange, polished, radar, rubber, saffron, seal, shade,
    tar, teal, track, white, screen,
)
from helios_layout import CONSOLE, MAPPING, RADIO, SIDES, SONAR, UPPER

chair = P("36454a", 0.652, 0.053, tex=3)
cushion = P("4e5e5e", 0.713, 0.074, tex=3)
hud = light("8edfd6", 1.24)
tide = light("38666e", 0.642)
reef = light("39888a", 0.812)
beach = light("c1b27b", 0.941)
isle = light("557c62", 0.821)


def scan_table(d):
    """Fixed graticule below the rotating phosphor return, inside the bezel."""
    if not d.near:
        d.rod((0., 0., 0.), (0., 0., 1.073), 0.823, navy, 9)
        return
    d.lathe(ORIGIN, Z, [(0., 0.73), (0.139, 0.733), (0.204, 0.413), (0.736, 0.41),
                        (0.828, 0.493), (0.926, 0.812), (1.021, 0.839), (1.066, 0.818)],
            metal, 24 if d.hi else 12, [navy, metal, teal, alloy, gray, charcoal, nickel],
            (None, charcoal))
    d.flare((0., 0., 1.069), Y, X, 0.759, 0.807, metal, 26 if d.hi else 12)
    d.dot((0., 0., 1.067), Y, X, 0.741, radar, 38 if d.hi else 13)
    for r in (0.137, 0.296, 0.512, 0.709):
        d.flare((0., 0., 1.068), Y, X, r-0.007, r, track if r < 0.699 else hud,
                40 if d.hi else 16)
    if not d.hi:
        return
    for i in range(60):
        a = i*tau/60.
        u,v = (cos(a),sin(a),0.), (-sin(a),cos(a),0.)
        long = i%5 == 0
        d.mark(move((0., 0., 1.069), u, 0.676), v, u, 0.007 if long else 0.004,
               0.048 if long else 0.021, mint if long else hud)
        if i%15 == 0:
            d.mark(move((0., 0., 1.0685), u, 0.317), v, u, 0.006, 0.546, track)
            d.label(move((0., 0., 1.07), u, 0.611), v, u, "NESW"[i//15], 0.054, aqua, width=0.723)
        if long:
            p = move((0., 0., 1.071), u, 0.784)
            d.bolt(p, Z, 0.019)
    for i in range(21):
        a = tau*i*0.381971
        r = 0.237+0.322*(0.5+0.5*sin(5.18*a))
        p = r*sin(a), r*cos(a), 1.07
        d.dot(p, Y, X, 0.012 if i%6 else 0.022, mint if i%6 else beam, 6)
        if i%6 == 0:
            d.flare(move(p, Z, 0.001), Y, X, 0.044, 0.052, glow, 12)
    for s in SIDES:
        d.box((0., 0.366*s, 0.486), (0.573, 0.109, 0.193), navy, 0.021, metal)
        d.inscription((0., 0.425*s, 0.486), scale(Y,s), "SONAR", 0.101, chalk, width=0.654)
        d.rod((s*0.421, 0., 0.127), (s*0.421, 0., 0.922), 0.054, alloy, 7)
        for t in SIDES:
            d.bolt((s*0.417, t*0.422, 0.176), Z, 0.057, metal)
    d.lathe(ORIGIN, Z, [(0.711, 0.414), (0.748, 0.431)], aqua, 20, caps=False)


def relief(d):
    """Machined relief chart with original survey contours and a boat course."""
    w, b = 1.94, 2.49
    if not d.near:
        d.box((0., 0., 0.57), (w, b, 1.14), teal)
        return
    d.prism((0., 0., 0.439), Y, X, corner_rect(1.047, 0.729, 0.178),
            0.862, navy, 0.034 if d.hi else 0., alloy)
    d.prism((0., 0., 0.923), Y, X, corner_rect(b*0.5, w*0.5, 0.144),
            0.28, metal, 0.031 if d.hi else 0., nickel)
    d.mark((0., 0., 1.065), Y, X, 2.36, 1.81, charcoal, 0.078)
    d.mark((0., 0., 1.067), Y, X, 2.137, 1.631, screen, 0.057)
    if not d.hi:
        return
    for i in range(-5, 6):
        d.mark((0., 0.198*i, 1.068), Y, X, 0.004, 1.58, track)
    for i in range(-3, 4):
        d.mark((0.199*i, 0., 1.068), Y, X, 2.062, 0.004, track)
    for i, (x, y, a, b) in enumerate(((0.014,-0.149,0.462,0.519),
                                      (0.219,0.645,0.173,0.238), (-0.419,0.551,0.148,0.229),
                                      (-0.427,-0.772,0.16,0.202), (0.294,-0.844,0.202,0.132))):
        n = 38 if not i else 18
        rings = []
        for j, (factor, z) in enumerate(((1.226, 1.071), (1.063, 1.073), (0.965, 1.076),
                                        (0.881, 1.083), (0.731, 1.103), (0.503, 1.121), (0.178, 1.142))):
            points = []
            for k in range(n):
                t = k*tau/n
                r = factor*(1.+0.12*cos(3*t+i)+0.041*sin(13*t-i*3)+0.073*sin(5*t+j*0.841))
                px, py = x+a*r*(sin(t)+0.222*cos(t)), y+b*r*cos(t)
                points.append((px, py, z))
            rings.append(points)
        for j, (outer, inner) in enumerate(pairwise(rings)):
            color = (tide, reef, beach, isle, track, reef)[j]
            for k in range(n):
                off = (k+1)%n
                d.face((outer[k], inner[k], inner[off], outer[off]), color, Z)
        d.face(rings[-1], hud, Z, concave=True)
    course = [(-0.541, -0.307), (-0.346, 0.245), (-0.102, 0.512), (0.431, 0.458), (0.587, 0.912)]
    for p, q in pairwise(course):
        d.stripe((*p,1.076), (*q,1.076), 0.013, glow)
    for i, p in enumerate(course):
        d.dot((*p,1.082), Y, X, 0.031, beam, 8)
        d.flare((*p,1.084), Y, X, 0.049, 0.058, glow, 12)
    d.mark((0.699, -0.562, 1.081), Y, X, 0.906, 0.151, navy)
    d.label((0.699, -0.562, 1.084), Y, X, "REEF SURVEY", 0.072, aqua, width=0.688, spacing=0.19)
    for s in SIDES:
        d.inscription((s*0.735, 0., 0.419), scale(X,s), "CHART 62", 0.179, ice,
                      width=0.67, spacing=0.197)
        for i in range(8):
            d.mark((0.731-i*0.202, s*1.117, 1.071), Y, X, 0.067, 0.113,
                   hud if i%4 and (i != 1 or s < 0) else bronze, 0.011)
        d.handle((-0.418, s*1.231, 0.917), scale(X,s), Z, 0.782, 0.087, 0.027)
        d.mark((s*0.975, 0., 0.934), scale(Y,-s), Z, 1.92, 0.046, aqua)
        for i in SIDES:
            d.bolt((s*0.822, i*1.118, 1.068), Z, 0.026)
    d.grate((-0.737, 0., 0.219), Y, Z, 1.517, 0.147, 4)


def seat(d):
    """Bolted gas-lift helm seat with adjustable rests and a rescue harness."""
    if not d.near:
        d.box((0., 0., 0.323), (0.772, 0.772, 0.646), charcoal)
        d.box((-0.317, 0., 1.011), (0.177, 0.731, 1.012), orange)
        return
    d.lathe(ORIGIN, Z, [(0., 0.38), (0.076, 0.364), (0.111, 0.113),
                        (0.317, 0.114), (0.357, 0.299), (0.449, 0.301)],
            metal, 12 if d.hi else 7, [charcoal, metal, nickel, gray, rubber], (None, metal))
    d.box((0.023, 0., 0.499), (0.756, 0.722, 0.194), chair, 0.058 if d.hi else 0., cushion)
    with d.at((-0.287, 0., 0.939), rot_y(-5.91)):
        d.prism(ORIGIN, Y, Z,
                [(-0.379, -0.433), (0.379, -0.433), (0.367, 0.233), (0.246, 0.412),
                 (-0.246, 0.412), (-0.367, 0.233)], 0.175, cushion, 0.033 if d.hi else 0., chair)
        d.mark((-0.091, 0., 0.), Y, Z, 0.62, 0.693, orange, 0.129)
        d.box((0.063, 0., 0.483), (0.217, 0.406, 0.224), chair,
              0.049 if d.hi else 0., cushion)
        if not d.hi:
            return
        d.mark((-0.094, 0., -0.031), Y, Z, 0.544, 0.574, seal, 0.099)
        d.sun((-0.097, 0., 0.037), Y, Z, 0.267, saffron, chalk)
        d.inscription((-0.098, 0., -0.187), NX, "HELIOS", 0.073, cream, width=0.712)
        d.handle((-0.072, 0., 0.28), Y, Z, 0.312, 0.051, 0.019)
        for s in SIDES:
            d.box((0.013, 0.263*s, 0.012), (0.189, 0.072, 0.674), amber, 0.017, orange)
            d.box((0.108, 0.263*s, -0.127), (0.019, 0.076, 0.098), alloy, 0.006, metal)
            d.bolt((-0.091, 0.279*s, -0.226), NX, 0.019)
    for s in SIDES:
        d.rod((0.061, s*0.333, 0.419), (0.109, s*0.362, 0.816), 0.034, alloy, 6)
        d.box((0.063, s*0.351, 0.811), (0.535, 0.121, 0.123), charcoal, 0.032, metal)
        d.box((0.09, s*0.356, 0.851), (0.462, 0.111, 0.079), cushion, 0.027, chair)
        for t in SIDES:
            d.bolt((s*0.214, t*0.213, 0.092), Z, 0.031)


def screen_unit(d, origin, style):
    """Inclined navigation screen. Local Y is right, local Z up."""
    with d.at(origin, rot_y(23.)):
        d.box(ORIGIN, (0.117, 0.768, 0.42), charcoal, 0.031, metal)
        d.mark((-0.061, 0., 0.), Y, Z, 0.712, 0.366, black, 0.017)
        d.mark((-0.064, 0., 0.), Y, Z, 0.652, 0.299, screen, 0.013)
        d.mark((-0.067, 0., 0.121), Y, Z, 0.636, 0.051, tide)
        d.inscription((-0.069, -0.164, 0.122), NX, ("HELM", "VECTOR", "CURRENT", "DEPTH")[style],
                      0.031, aqua, width=0.688, spacing=0.208)
        for i in range(3):
            d.mark((-0.069, 0.168+i*0.053, 0.121), Y, Z, 0.034, 0.016,
                   glow if i == 2 else mint)
        for i in SIDES:
            d.mark((-0.073, 0.351*i, 0.), Y, Z, 0.019, 0.193, gray)
            d.mark((-0.075, 0.351*i, i*0.064), Y, Z, 0.012, 0.036, glow)
        if style in (0, 3):
            p = -0.068, 0., -0.131
            d.flare(p, Y, Z, 0.178, 0.197, reef, 22, 0.076, 2.98)
            d.flare(move(p, NX, 0.001), Y, Z, 0.181, 0.197, hud, 11, 0.075, 1.99)
            for i in range(9):
                a = 0.167+i*0.351
                r = 0.159
                u = 0., cos(a), sin(a)
                v = 0., -sin(a), cos(a)
                d.mark(coord(p, u, r, NX, 0.002), v, u, 0.006, 0.018, white)
            d.inscription((-0.074, 0., -0.059), NX, "AUTO" if style == 0 else "LINK",
                          0.05, glow if style == 0 else aqua, width=0.719, spacing=0.186)
            d.dot((-0.079, 0., -0.111), Y, Z, 0.011, glow, 7)
            for s in SIDES:
                d.mark((-0.067, 0.267*s, -0.035), Y, Z, 0.043, 0.188, navy)
                d.mark((-0.071, 0.267*s, -0.063), Y, Z, 0.025, 0.131, mint)
        elif style == 1:
            for i in range(5):
                d.mark((-0.067, 0., 0.063-i*0.043), Y, Z, 0.611, 0.002, track)
            for s in SIDES:
                d.stripe((-0.069, s*0.174, -0.129), (-0.069, s*0.036, 0.044), 0.009, mint, NX)
                for k in range(4):
                    d.mark((-0.071, s*0.266, k*0.036-0.09), Y, Z, 0.061, 0.011, glow if k == 1 else hud)
            d.plate((-0.076, 0., 0.), Y, Z, [(-0.027, -0.071), (0.027, -0.071), (0., -0.019)], beam)
            d.mark((-0.079, 0., 0.047), Y, Z, 0.221, 0.009, aqua)
        else:
            for i in range(15):
                z = 0.157+0.048*sin(i*0.61)-0.011*i/15.
                d.mark((-0.069, -0.288+i*0.041, 0.5*z-0.133), Y, Z,
                       0.028, z, mint if i%4 == 2 else hud)


def wheel(d):
    """Rubberised three-spoke helm with a brushed central boss."""
    with d.at((-0.634, 0., 1.163), rot_y(27.5)):
        d.rod((0.003, 0., 0.), (0.389, 0., 0.), 0.071, nickel, 12)
        d.lathe(ORIGIN, X, [(-0.029, 0.227), (-0.027, 0.253), (-0.011, 0.269),
                            (0.019, 0.269), (0.029, 0.247), (0.021, 0.209),
                            (-0.021, 0.207), (-0.029, 0.228)], charcoal, 24,
                [rubber, charcoal, rubber, metal, charcoal, rubber, nickel], False)
        for i in range(3):
            with d.at(ORIGIN, rot_x(120.*i+180.)):
                d.prism(ORIGIN, Y, Z,
                        [(-0.026, 0.059), (0.026, 0.059), (0.056, 0.224), (-0.056, 0.224)],
                        0.035, metal, 0.006, nickel)
                d.mark((-0.021, 0., 0.165), Y, Z, 0.026, 0.037, seal, 0.009)
        d.lathe(ORIGIN, X, [(-0.057, 0.063), (-0.041, 0.091), (-0.031, 0.093),
                            (0.047, 0.091)], charcoal, 12, [metal, orange, rubber], (navy, metal))
        d.sun((-0.059, 0., 0.), Y, Z, 0.079, saffron, white)
        d.box((0., 0., 0.239), (0.068, 0.044, 0.064), amber, 0.009, bronze)
        d.rod((-0.071, -0.173, 0.154), (-0.014, -0.173, 0.154), 0.019, bronze, 7)
        d.rod((-0.109, -0.173, 0.154), (-0.059, -0.173, 0.154), 0.039, tar, 9, 0.011, metal)


def console(d, w, b, h, side):
    """A sloped knee board carries the helm or the two short wing stations."""
    w2, b2 = w*0.5, b*0.5
    if not d.form:
        return
    if not d.near:
        d.box((0., 0., h*0.5), (w, b, h), navy)
        return
    d.prism(ORIGIN, X, Z, [(-w2+0.221, 0.), (w2-0.049, 0.), (w2-0.049, h-0.276),
                            (-w2+0.034, h-0.446)], b-0.068, dusk, 0.017 if d.hi else 0., alloy)
    d.prism(ORIGIN, X, Z, [(-w2, h-0.457), (w2, h-0.32), (w2, h-0.013),
                            (0.176, h-0.025), (-w2, h-0.257)], b, charcoal,
            0.016 if d.hi else 0., gray)
    d.mark((-w2-0.003, 0., h-0.356), Y, Z, b-0.083, 0.073, teal)
    d.box((w2-0.094, 0., h-0.025), (0.203, b*1.004, 0.081), shade,
          0.016 if d.hi else 0., nickel)
    if not d.hi:
        return
    # Lower vent skirts, pedal guards and protected cable inlets.
    for s in SIDES:
        d.grate((0.106, (b2-0.031)*s, 0.388), scale(X,s), Z, 0.511, 0.321, 6, seal, metal)
        d.mark((0., (b2+0.003)*s, h-0.24), scale(X,s), Z, 0.81, 0.116, orange)
        d.box((0.129, s*(b2-0.164), 0.149), (0.658, 0.179, 0.286), gray, 0.019, metal)
    displays = ((-0.539, 2 if side < 0 else 0), (0.481, 3 if side < 0 else 1)) if side else (
        (-1.397, 1), (-0.508, 0), (0.557, 3), (1.393, 2))
    for y, mode in displays:
        d.box((0.209, y, h+0.026), (0.205, 0.667, 0.202), gray, 0.018, alloy)
        screen_unit(d, (0.064, y, h+0.097), mode)
    for s in SIDES:
        origin = -0.348, s*(0.707 if side else 1.471), h-0.177
        with d.at(origin, rot_y(74.)):
            d.box(ORIGIN, (0.067, 0.588, 0.361), black, 0.013, metal)
            for i in range(5):
                y = 0.107*i-0.214
                d.mark((-0.037, y, 0.074), Y, Z, 0.087, 0.113, dusk)
                d.mark((-0.041, y, 0.094), Y, Z, 0.055, 0.037, mint if i%3 else lit)
                d.rod((-0.039, y, -0.073), (-0.073, y, -0.073), 0.036,
                      orange if i == 4 else gray, 8)
                d.mark((-0.076, y, -0.053), Y, Z, 0.008, 0.021, chalk)
    if side:
        d.box((-0.411, 0., h-0.189), (0.298, 0.413, 0.144), metal, 0.036, alloy)
        d.rod((-0.419, 0., h-0.137), (-0.51, 0., h+0.019), 0.032, nickel, 9)
        d.rod((-0.469, 0., h-0.066), (-0.541, 0., h+0.052), 0.055, rubber, 9, 0.017, gray)
        d.bolt((-0.497, 0., h+0.069), Z, 0.031, orange)
    else:
        wheel(d)
        # Throttle levers and fore/aft travel marks.
        for j in SIDES:
            y = 0.886+j*0.089
            d.mark((-0.374, y, 1.024), Y, X, 0.139, 0.39, metal, 0.033)
            d.box((-0.364, y, 1.016), (0.353, 0.072, 0.076), black, 0.017, gray)
            d.bar((-0.346, y, 1.022), (-0.271, y, 1.196), 0.039, 0.037, polished)
            d.rod((-0.271, y-0.073, 1.196), (-0.271, y+0.073, 1.196),
                  0.046, rubber, 9, 0.008, orange)
            d.mark((-0.271, y, 1.243), Y, X, 0.104, 0.038, chalk)
            d.rod((-0.257, 0.477*j, 0.184), (-0.472, 0.477*j, 0.184),
                  0.026, nickel, 7)
        d.rod((-0.467, -0.502, 0.184), (-0.467, 0.504, 0.184), 0.037, gray, 10)
        d.box((-0.269, -0.738, 1.042), (0.228, 0.417, 0.181), coral, 0.031, metal)
        d.mark((-0.271, -0.739, 1.136), Y, X, 0.363, 0.142, ice, 0.023)
        d.label((-0.271, -0.739, 1.139), Y, X, "HOLD", 0.076, coral, width=0.667)


def pilothouse(d):
    if not d.form:
        return
    with d.at((*SONAR[:2], UPPER)):
        scan_table(d)
    with d.at((*MAPPING, UPPER)):
        relief(d)
    for x, y in RADIO:
        with d.at((x, y, UPPER), rot_z(-5.3 if y > 0 else 5.3)):
            seat(d)
    for x, y, w, b, h, yaw in CONSOLE:
        with d.at((x, y, UPPER), rot_z(yaw)):
            console(d, w, b, h, 0 if y == 0 else 1 if y > 0 else -1)
