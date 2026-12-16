"""Fasteners, field wear and emergency equipment unique to the rescue variant."""

from math import cos, sin, tau

from drydock import ORIGIN, X, Y, Z, coord, rot_y, rot_z
from ray_finish import (
    belt, biscuit, black, boot, brass, carbon, caution, coral, cream, flip, frost, graphite, ivory,
    marigold, nickel, oxblood, red, scarlet, slate, steelblue, titanium,
)


def abrasion(d, p, right, up, length=0.1, count=4):
    rnd = d.rng
    for _ in range(count):
        c = coord(p, right, rnd.uniform(-0.334, 0.334)*length, up, rnd.uniform(-0.014, 0.014))
        w = rnd.uniform(0.018, 0.257) * length
        h = rnd.uniform(0.0012, 0.0048)
        f = rnd.uniform(-2.2, 2.2)*h
        color = rnd.choice((titanium, biscuit, frost, slate, nickel))
        d.plate(c, right, up, [(-w, -f), (w, f+h), (w*0.49, f-h)], color)


def rubbing_rail(d):
    # Three saddles fasten the curved bow fender to the shoulder.
    for p, yaw, tilt in [((1.232, 1.372, 0.813), -13, 9.3), ((1.674, 1.271, 0.743), -14, 7.5),
                         ((2.157, 1.088, 0.683), -47, 7.0)]:
        with d.at(p, rot_z(yaw)):
            d.box((0, -0.02, 0.0), (0.117, 0.065, 0.123), steelblue, 0.013, slate)
            with d.at(ORIGIN, rot_y(tilt)):
                d.rod((-0.034, 0, 0), (0.04, 0, 0), 0.042, graphite, 9, 0.006, titanium)
                d.rod((-0.022, 0, 0), (0.027, 0, 0), 0.043, nickel, 8, caps=False)
            d.rivet((0, 0.014, 0.048), Y, 0.0077, steelblue)
    with d.at((1.394, 1.337, 0.907), rot_z(-12.5)):
        d.case((0, -0.01, 0), (0.371, 0.047, 0.128), scarlet, 0.017, coral)
        d.mark((0, 0.015, 0), X, Z, 0.334, 0.096, black, 0.017)
        for i in range(7):
            with d.at((-0.134 + 0.044*i, 0.025, 0), rot_y(14.0)):
                d.box(ORIGIN, (0.017, 0.027, 0.083), graphite)
                d.mark((0, 0.0147, 0), X, Z, 0.006, 0.066, titanium)
        for i in (-1, 1):
            d.rivet((0.155*i, 0.016, 0), Y, 0.007, nickel)
    for x in (-0.522, -0.242, -0.171, 0.786):
        abrasion(d, (x, 1.389, 0.746), X, Z, 0.115, 3)
    abrasion(d, (0.857, 1.391, 0.987), X, Z, 0.16, 5)
    abrasion(d, (1.019, 1.391, 0.839), X, Z, 0.127, 3)
    # A protected rubbing rail is built up in layers, with an outward lip.
    for i in (-1, 1):
        x = i * 0.513
        d.box((x, 1.466, 0.614), (0.228, 0.086, 0.037), graphite, 0.006, titanium)
        d.mark((x, 1.511, 0.615), X, Z, 0.202, 0.019, cream, 0.004)
        for k in range(5):
            d.mark((x-0.085 + 0.042*k, 1.513, 0.615), X, Z, 0.017, 0.019, black)


def base(d):
    # Reinforcement stays under the ducts take the load back to the deck.
    for x, y, z in ((-1.583, 1.254, 1.026), (-2.03, 1.159, 0.923)):
        a = (x, y, z-0.112)
        b = (x+0.009, y+0.151, z+0.155)
        d.bar(a, b, 0.084, 0.092, graphite, 0.011, edge=slate)
        d.case(a, (0.19, 0.152, 0.079), carbon, 0.018, titanium)
        d.case(b, (0.129, 0.093, 0.114), scarlet, 0.014, coral)
        d.rivet((b[0], b[1]+0.047, b[2]), Y, 0.023, titanium, True)
    with d.at((-1.547, 1.361, 0.762), rot_z(7.0)):
        d.case((0, -0.014, 0), (0.369, 0.06, 0.127), graphite, 0.014, titanium)
        d.mark((0.049, 0.017, 0), X, Z, 0.216, 0.067, black, 0.006)
        d.serial((0.049, 0.019, 0.006), X, Z, "OA-17", 0.039, cream)
        d.mark((0.049, 0.019, -0.024), X, Z, 0.169, 0.004, red)
        d.rod((-0.117, 0.013, 0.0), (-0.117, 0.028, 0.0), 0.046, titanium, 12, 0.005, nickel)
        d.rod((-0.117, 0.029, 0), (-0.117, 0.034, 0), 0.034, black, 10)
        d.mark((-0.117, 0.036, 0), X, Z, 0.049, 0.011, steelblue, 0.003)
    # Aft coolant returns and tether clamp.
    d.wire([(-1.413, 1.224, 0.962), (-1.472, 1.275, 1.067), (-1.661, 1.321, 1.095),
            (-1.829, 1.286, 1.064), (-1.949, 1.248, 1.026), (-2.069, 1.113, 0.866)],
           0.016, boot)
    d.wire([(-1.392, 1.173, 0.973), (-1.481, 1.235, 1.033), (-1.635, 1.288, 1.061),
            (-1.794, 1.273, 1.029), (-1.93, 1.211, 0.971), (-1.986, 1.14, 0.848)],
           0.0093, brass, 6)
    d.rod((-1.664, 1.321, 1.095), (-1.719, 1.309, 1.085), 0.021, red, 8)
    d.wire([(-2.271, 0.411, 0.726), (-2.329, 0.506, 0.845),
            (-2.295, 0.586, 0.895), (-2.205, 0.653, 0.927),
            (-2.191, 0.691, 0.919)], 0.012, boot)
    d.mark((-2.365, 0.67, 0.768), Y, Z, 0.219, 0.009, titanium)
    for k in range(4):
        d.mark((-2.367, 0.611+0.039*k, 0.729), Y, Z, 0.005, 0.049, scarlet)


def locker(d, sign):
    # Access to the doubled pressure hoses. The shore side carries a coil
    # of throw line and the other hatch has a locking cap and service plate.
    with d.at((0.442, 0.857, 1.112), rot_y(-22.8)):
        d.case((0, 0, -0.004), (0.376, 0.473, 0.028), carbon, 0.011, graphite)
        d.mark((0, 0, 0.011), Y, X, 0.449, 0.341, scarlet, 0.016)
        if sign < 0:
            d.mark((0, 0, 0.014), Y, X, 0.337, 0.308, graphite, 0.017)
            d.mark((0, 0, 0.016), Y, X, 0.306, 0.276, boot, 0.013)
            if not d.hero:
                return
            path = []
            for j in range(91):
                angle = j*tau/15.0
                r = 0.049 + j * 0.00102
                path.append((r*cos(angle), 0.012 + r*sin(angle), 0.027 + 0.002*cos(3*angle)))
            path.extend([(0.131, 0.08, 0.033), (0.063, 0.154, 0.031), (-0.054, 0.177, 0.033),
                         (-0.131, 0.157, 0.031), (-0.156, 0.108, 0.027)])
            d.wire(path, 0.0078, marigold, 5)
            d.box((0.0, 0, 0.04), (0.038, 0.376, 0.012), belt)
            d.box((0, 0, 0.047), (0.059, 0.061, 0.014), titanium, 0.0041, nickel)
            d.mark((0, 0, 0.0548), Y, X, 0.04, 0.037, carbon)
            d.mark((0, 0, 0.0558), Y, X, 0.021, 0.006, caution)
        else:
            d.mark((0.008, 0.108, 0.013), Y, X, 0.157, 0.241, cream, 0.016)
            if not d.hero:
                return
            d.mark((0.054, 0.108, 0.015), Y, X, 0.119, 0.123, red, 0.008)
            d.roundel((0.052, 0.108, 0.016), Y, X, 0.053, ivory)
            d.label((-0.038, 0.108, 0.016), Y, X, "OIL", 0.028, graphite)
            for i in range(7):
                d.mark((-0.082, 0.057 + 0.017*i, 0.016), Y, X, 0.009, 0.016, graphite)
            d.lathe((0.0, -0.092, 0.009), Z,
                    [(0.0, 0.091), (0.009, 0.097), (0.013, 0.088), (0.023, 0.076)],
                    titanium, 16, [carbon, nickel, steelblue], (None, graphite))
            d.box((0, -0.092, 0.038), (0.04, 0.103, 0.016), titanium, 0.004, nickel)
            d.mark((0, -0.092, 0.047), Y, X, 0.067, 0.011, steelblue)
            for i in range(4):
                a = tau * 0.25 * i
                d.rivet((0.083*cos(a), -0.092+0.083*sin(a), 0.031), Z, 0.006, nickel)
        for s in (-1, 1):
            for k in (-1, 1):
                d.rivet((0.154*s, 0.207*k, 0.012), Z, 0.008, titanium)


def cowl(d):
    # Cut lines in the deck, aft of the running lights.
    for s in (-1, 1):
        with d.at(ORIGIN, flip(s)):
            rail = [(0.681, 0.537, 1.218), (1.149, 0.487, 1.203),
                    (1.672, 0.446, 1.060), (2.064, 0.353, 0.969)]
            for a, b in zip(rail, rail[1:]):
                d.bar(a, b, 0.016, 0.016, carbon)
            with d.at((1.903, 0.573, 1.0), rot_y(13.45)):
                d.case((0.0, 0.0, -0.009), (0.277, 0.277, 0.034), scarlet, 0.016, coral)
                d.mark((0.0, 0.0, 0.011), Y, X, 0.242, 0.239, red, 0.021)
                for j in range(6):
                    d.mark((0.076 - 0.031*j, 0.0, 0.013), Y, X, 0.183, 0.014,
                           oxblood, 0.004)
                for i in (-1, 1):
                    d.rivet((i*0.11, 0.0, 0.01), Z, 0.008, nickel)
            with d.at((1.151, 0.691, 1.192), rot_y(14.4)):
                abrasion(d, (-0.068, 0.0, 0.040), Y, X, 0.162, 5)
                abrasion(d, (0.226, 0.0, 0.039), Y, X, 0.102, 4)
    for x in (2.293, 2.339):
        # The central bumper sits ahead of the bow fairlead.
        for s in (-1, 1):
            with d.at((x, 0.416*s, 0.841 if x < 2.32 else 0.829), rot_y(23.0)):
                d.rivet(ORIGIN, Z, 0.011, titanium)


def fittings(d):
    for sign in (-1, 1):
        with d.at(ORIGIN, flip(sign)):
            locker(d, sign)
            if d.hero:
                rubbing_rail(d)
                base(d)
    if d.hero:
        cowl(d)
