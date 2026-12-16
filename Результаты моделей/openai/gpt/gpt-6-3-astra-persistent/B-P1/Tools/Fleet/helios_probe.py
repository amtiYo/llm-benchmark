"""SELENE 03. An original three-seat oceanographic sub on the HELIOS lift."""

from itertools import pairwise
from math import cos, sin, tau

from drydock import NX, NY, ORIGIN, P, X, Y, Z, rot_x, rot_z
from helios_detail import (
    alloy, amber, aqua, black, bronze, chalk, charcoal, cold, coral, cream, day, dusk, glass,
    gray, lit, metal, mirror, navy, nickel, orange, polished, port_lamp, rescue, saffron, seal,
    shade, smoke, tar, turquoise, white, sea,
)
from helios_layout import HOIST, SIDES

deep = P("16303d", 0.114, 0.54, tex=5)
brine = P("215167", 0.128, 0.55, tex=5)
spark = P("4386a1", 0.165, 0.65, tex=5)
dome = P("234b61", 0.121, 0.509, tex=5)


def sphere(d):
    """Pressure bulb and segmented optical dome on a bolted annulus."""
    n = d.choose(26,16,10,7)
    if not d.form:
        d.lathe((0., 0., 0.182), X,
                [(-2.358, 0.873), (-1.124, 1.359), (1.147, 1.361), (2.661,0.531)],
                saffron, n, [amber, saffron, glass], (charcoal, deep))
        return
    with d.at((0., 0., 0.167)):
        d.lathe(ORIGIN, X, [(-2.41, 0.781), (-2.228, 1.081), (-1.637, 1.243),
                            (-0.796, 1.341), (0.694, 1.344), (1.211, 1.258),
                            (1.448, 1.123), (1.598, 1.129)],
                saffron, n, [rescue, amber, saffron, saffron, amber, cream, bronze], (navy, metal))
        d.lathe(ORIGIN, X,
                [(1.583, 1.062), (1.952, 1.019), (2.277, 0.839), (2.501, 0.581),
                 (2.628, 0.342), (2.667, 0.141)],
                glass, n, [deep, glass, brine, dome, deep], (None, deep))
        if not d.near:
            return
        d.lathe(ORIGIN, X, [(1.312, 1.149), (1.416, 1.219), (1.498, 1.217),
                            (1.581, 1.176), (1.612, 1.055), (1.599, 1.035)],
                nickel, n, [charcoal, nickel, bronze, metal, seal], False)
        for i in range(3):
            with d.at(ORIGIN, rot_x(120.*i+31.)):
                d.box((1.374, 0., 1.219), (0.33, 0.396, 0.169), metal,
                      0.032 if d.hi else 0., alloy)
                d.mark((1.378, 0., 1.308), Y, X, 0.268, 0.224, orange)
                if d.hi:
                    d.bolt((1.525, 0., 1.21), X, 0.064, nickel)
                    d.bolt((1.376, 0., 1.309), Z, 0.065, bronze)
        if d.hi:
            d.flare((1.618, 0., 0.), NY, Z, 1.056, 1.102, bronze, 26)
            for i in range(18):
                t = tau*i/18.
                d.bolt((1.595, 1.123*sin(t), 1.123*cos(t)), X, 0.034, polished)
            # Faceted polarizer over the bare pressure glass.
            profile = [(1.592,1.076),(1.953,1.034),(2.278,0.851),(2.502,0.589),(2.628,0.35)]
            for j, (a, b) in enumerate(pairwise(profile)):
                for i in range(7):
                    c = -0.721+i*0.149
                    ps = [(x,r*sin(t),r*cos(t)) for (x,r),t in
                          ((a,c),(a,c+0.146),(b,c+0.146),(b,c))]
                    d.face(ps, brine if j else sea, Z)
            for i in SIDES:
                path = [(x, i*0.933*r, 0.359*r) for x,r in profile[:-1]]
                d.hose(path, 0.031, metal, 6)
                d.lightbox((0.948, 0.814*i, 1.091), NY, Z, 0.382, 0.107,
                           cold, metal)
        # Aft core, umbilical sockets and emergency release.
        d.lathe((-2.407, 0., 0.), NX, [(0., 0.823), (0.183, 0.786), (0.211, 0.674)],
                charcoal, n, [metal, bronze], (None, navy))
        d.flare((-2.621, 0., 0.), Y, Z, 0.568, 0.612, alloy, n)
        d.inscription((-2.625, 0., 0.142), NX, "SELENE", 0.186, chalk, width=0.683,
                      spacing=0.153, slant=0.117)
        d.inscription((-2.627, 0., -0.182), NX, "03", 0.292, saffron, width=0.721, slant=0.12)
        for i in SIDES:
            d.rod((-2.69, 0.749*i, 0.047), (-2.282, 0.749*i, 0.047),
                  0.128, gray, 10 if d.hi else 6)
            d.dot((-2.694, 0.749*i, 0.047), Y, Z, 0.098, port_lamp, 10 if d.hi else 6)
            if d.hi:
                for j in range(5):
                    a = 0.261+j*0.661
                    d.bolt((-2.633, 0.663*i*sin(a), 0.663*cos(a)), NX, 0.038, bronze)
                d.hose([(-2.378, 0.726*i, 0.617), (-2.435, 0.818*i, 0.714),
                        (-2.167, 1.019*i, 0.845), (-1.52, 1.211*i, 0.829)],
                       0.064, tar, 7)


def impeller(d):
    """Canted fan vanes swept inside an aft cage. Local +X is downstream."""
    n = d.choose(18, 12, 8, 6)
    d.lathe(ORIGIN, X, [(-0.219, 0.437), (-0.079, 0.522), (0.232, 0.513),
                        (0.292, 0.466), (0.298, 0.396), (-0.206, 0.371), (-0.219, 0.438)],
            gray, n, [navy, orange, bronze, nickel, tar, metal], False)
    d.rod((-0.41, 0., 0.), (0.271, 0., 0.), 0.138, alloy, n)
    if not d.near:
        return
    d.flare((0.301, 0., 0.), NY, Z, 0.417, 0.441, aqua, n)
    for i in range(5):
        with d.at(ORIGIN, rot_x(72.*i)):
            d.prism(ORIGIN, Y, Z, [(-0.068, 0.07), (0.058, 0.087), (0.166, 0.316),
                                   (0.111, 0.357), (-0.015, 0.337)],
                    0.084, metal)
    if d.hi:
        d.bolt((0.271, 0., 0.), X, 0.104, bronze)
        for i in range(6):
            with d.at(ORIGIN, rot_x(i*60.)):
                d.rod((0.204,0.,0.117), (0.233,0.,0.438), 0.021, charcoal, 5)
                d.bolt((0.297,0.,0.461), X, 0.029)


def bogie(d):
    """Syntactic foam buoyancy pack, lamp and landing runner."""
    y = 1.528
    n = d.choose(16, 10, 7, 5)
    d.lathe((0., y, 0.118), X,
            [(-2.211, 0.306), (-1.768, 0.514), (1.156, 0.514),
             (1.534, 0.419), (1.869, 0.161)],
            saffron, n, [gray, saffron, amber, orange], (navy, gray))
    if not d.form:
        return
    with d.at((-2.451, y, 0.126), rot_z(180.)):
        impeller(d)
    d.prism((0., y, 0.), X, Z,
            [(-1.589, -0.157), (1.094, -0.152), (1.382, 0.059), (1.041, 0.494),
             (-1.479, 0.497), (-1.784, 0.248)], 1.055, saffron,
            0.037 if d.hi else 0., amber)
    d.mark((-0.122, 2.061, 0.152), X, Z, 2.208, 0.416, navy, 0.062)
    if d.near:
        d.inscription((-0.123, 2.065, 0.164), Y, "SELENE 03", 0.246, cream,
                      width=0.698, spacing=0.177, slant=0.103)
    d.bar((-1.621, 0.846, 0.175), (-1.58, 1.762, 0.202), 0.255, 0.241, metal)
    d.bar((0.987, 0.731, 0.428), (1.07, 1.71, 0.214), 0.276, 0.241, alloy)
    d.lathe((1.408, y, 0.198), X, [(0.,0.284), (0.372,0.284), (0.579,0.226)],
            metal, n, [gray, charcoal], (None, gray))
    d.dot((1.991, y, 0.198), NY, Z, 0.182, day, 12 if d.near else 7)
    if d.near:
        d.flare((1.994, y, 0.198), NY, Z, 0.057, 0.074, gray, 11)
        for i in SIDES:
            d.box((i*1.242-0.204, y, 0.572), (0.181, 0.679, 0.231), alloy,
                  0.041 if d.hi else 0., gray)
            d.bar((i*1.201-0.16, y, 0.546), (i*0.97-0.136, 0.566, 1.207),
                  0.133, 0.173, gray)
            if d.hi:
                d.bolt((i*1.243-0.204, y, 0.689), Z, 0.068, bronze)
                d.bolt((i*1.22-0.216, 2.058, 0.151), Y, 0.047)
        d.box((-0.172, y, 0.586), (1.862, 0.551, 0.112), gray)
        d.grate((-0.172, y, 0.646), Y, X, 0.483, 1.819, 5)
    # Shock-absorbing landing ski, shock feet and its orange rope guard.
    d.prism((0., 1.062, 0.), X, Z,
            [(-2.382, -1.533), (-2.21, -1.718), (1.918, -1.718),
             (2.331, -1.451), (2.269, -1.348), (-2.284, -1.379)],
            0.398, charcoal, 0.052 if d.hi else 0., alloy)
    d.mark((-0.061, 1.266, -1.549), X, Z, 3.91, 0.114, turquoise)
    for k in SIDES:
        d.bar((k*1.616-0.221, 1.06, -1.561), (k*1.123-0.215, 0.949, -0.424),
              0.168, 0.173, metal)
        if d.near:
            d.rod((k*1.576-0.219, 1.059, -1.51), (k*1.37-0.217, 1.023, -1.014),
                  0.137, orange, 9)
            d.rod((k*1.642-0.222, 1.112, -1.316), (k*1.03-0.23, 1.659, -0.291),
                  0.071, gray, 7)
    if d.near:
        d.hose([(-2.118,1.067,-1.546), (-1.903,1.336,-0.859),
                (-1.184,1.502,-0.64), (0.817,1.487,-0.63),
                (1.294,1.421,-0.727), (1.963,1.095,-1.476)], 0.057, amber, 6)
        d.rod((-1.818, 1.416, -0.542), (0.849, 1.392, -0.548),
              0.123, nickel, n)
    if d.hi:
        for i in range(6):
            d.rod((-1.438+0.397*i, 1.423, -0.539), (-1.355+0.397*i, 1.42, -0.539),
                  0.141, bronze, 8)
        d.hose([(-2.121,1.392,-0.173), (-2.235,1.297,-0.393),
                (-1.954,1.433,-0.554), (-1.716,1.411,-0.557)], 0.038, seal, 6)


def equipment(d):
    if not d.form:
        return
    # Rimmed sample basket and two independently sprung ocean samplers.
    d.box((1.438, 0., -1.338), (1.889, 1.859, 0.246), navy,
          0.066 if d.hi else 0., metal)
    d.mark((1.427, 0., -1.466), X, Y, 1.559, 1.515, turquoise)
    d.mark((2.389, 0., -1.349), NY, Z, 1.661, 0.091, amber)
    d.box((-0.836, 0., -1.163), (2.447, 1.263, 0.387), dusk,
          0.067 if d.hi else 0., gray)
    if d.near:
        d.grate((-0.823, 0., -1.36), X, Y, 1.871, 0.922, 6, seal, metal)
        for j in range(5):
            y = (j-2.)*0.267
            d.lathe((2.064, y, -1.221), Z,
                    [(0.,0.109), (0.214,0.109), (0.278,0.081), (0.312,0.081)],
                    glass, 9 if d.hi else 6, [smoke, alloy, amber], (None, cream))
        d.rod((2.263, -0.794, -0.992), (2.263, 0.794, -0.992), 0.046, alloy, 7)
        for s in SIDES:
            with d.at(ORIGIN, mirror(s)):
                d.rod((2.262, 0.779, -1.29), (2.262, 0.779, -0.982), 0.049, gray, 7)
                d.rod((-1.848, 0.641, -1.267), (0.219, 0.641, -1.267), 0.046, cold, 6)
                d.rod((0.845, 0.943, -0.385), (1.444, 1.528, -0.883), 0.146, metal, 9)
                d.rod((1.432, 1.521, -0.884), (2.139, 1.132, -0.663), 0.116, amber, 9)
                d.lathe((2.014, 1.204, -0.673), X,
                        [(0.,0.163), (0.357,0.176), (0.446,0.121)],
                        rescue, 10, [gray, orange], (None, glass))
                d.dot((2.464, 1.204, -0.673), NY, Z, 0.074, smoke, 9)
                if d.hi:
                    d.flare((2.468, 1.204, -0.673), NY, Z, 0.044, 0.053, aqua, 10)
                    d.rod((1.432, 1.353, -0.881), (1.432, 1.651, -0.881), 0.168, gray, 10)
                    d.bolt((1.432, 1.651, -0.881), Y, 0.154, bronze)
                    d.hose([(0.78,1.107,-0.241), (0.863,1.437,-0.561),
                            (1.354,1.557,-0.791), (2.021,1.217,-0.599)], 0.041, tar, 6)
        for s in SIDES:
            d.bar((0.976, s*0.667,-1.364), (1.411,s*0.571,-0.557), 0.113, 0.212, nickel)
        d.inscription((-2.068, 0., -1.184), NX, "SURVEY", 0.134, white,
                          width=0.722, spacing=0.213)
    if d.hi:
        d.sun((1.425, 0., -1.47), X, Y, 0.941, saffron, white)
        d.lathe((-1.891,0.,0.933), Z, [(0.,0.402),(0.216,0.464),(0.399,0.433),(0.508,0.211)],
                metal, 11, [charcoal, cream, glass], (None, shade))
        d.rod((-1.89,0.,1.419),(-1.89,0.,1.622),0.077,lit,8)


def bridle(d):
    # Four short diagonal spans seat beneath the survey crane's hook block.
    for s in SIDES:
        y = 0.692*s
        a = (-1.097, y, 1.487)
        b = (0.997, y, 1.487)
        d.bar(a, b, 0.148, 0.184, metal)
        if not d.form:
            d.bar((-0.403,y,1.502), (0.333,y,1.014), 0.231, 0.211, gray)
        for x in (-1.093, 0.993):
            if d.form:
                d.box((x,y,1.563), (0.388,0.249,0.311), orange,
                      0.046 if d.hi else 0., nickel)
                d.bar((x,y,1.497), (x,0.438*s,1.221), 0.128, 0.176, alloy)
                if d.near:
                    d.rod((x,y-0.177,1.611), (x,y+0.177,1.611), 0.071, bronze, 8)
            d.rod((x,y,1.61), (-0.112,1.186*s,4.039), 0.035 if d.hi else 0.057,
                  charcoal, 7 if d.hi else 4, caps=False)
        if d.near:
            d.rod((-0.109,1.185*s,3.951),(-0.109,1.185*s,4.376),0.091,bronze,8)
    if d.form:
        for x in (-1.093, 0.993):
            d.bar((x, -0.696, 1.499), (x, 0.694, 1.499), 0.124, 0.122, gray)
    if d.near:
        d.box((-0.112, 0., 4.231), (0.397, 2.757, 0.342), amber,
              0.056 if d.hi else 0., alloy)
        d.caution((-0.316, 0., 4.249), Y, Z, 2.539, 0.183, 9)
        d.mark((0.094, 0., 4.247), NY, Z, 2.523, 0.185, seal)
        d.inscription((0.097, 0., 4.251), X, "LIFT", 0.149, chalk, width=0.856)
    else:
        d.box((-0.112, 0., 4.125), (0.364, 2.74, 0.333), amber)
    if d.hi:
        d.hose([(-0.115,0.617,5.882), (-0.416,0.741,5.396), (-0.694,0.821,4.864),
                (-0.741,0.768,4.249), (-1.132,0.641,3.862),
                (-1.897,0.476,3.203), (-2.32,0.361,2.707), (-2.364,0.307,2.119),
                (-2.106,0.152,1.587), (-1.876,0.046,1.264)], 0.063, black, 7)
        d.hose([(-0.246, 0.544, 5.869), (-0.516, 0.628, 5.368), (-0.828, 0.672, 4.84),
                (-0.858,0.632,4.301), (-1.183,0.582,3.827), (-1.943,0.352,3.206),
                (-2.367,0.238,2.723), (-2.427,0.182,2.131), (-2.143,0.046,1.574),
                (-1.963,0.021,1.277)], 0.042, coral, 6)


def launch(d):
    with d.at(HOIST):
        sphere(d)
        for s in SIDES:
            with d.at(ORIGIN, mirror(s)):
                bogie(d)
        equipment(d)
        bridle(d)
