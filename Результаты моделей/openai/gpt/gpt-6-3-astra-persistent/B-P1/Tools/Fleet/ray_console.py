"""Waterproof split helm, live engine displays and paired differential controls."""

from math import cos, radians, sin

from drydock import NX, NY, ORIGIN, P, X, Y, Z, corner_rect, light, move, rot_x, rot_y, scale
from ray_finish import (
    Rescue, belt, black, boot, brass, carbon, caution, chromium, cold, coral, cream, digit, flip, frost,
    glass, graphite, mint, nickel, red, scarlet, slate, steelblue, titanium, warm, warning, white,
)
from ray_stage import DISPLAY, HANDLE

panel = P("1e292f", 0.476, 0.247, tex=4, freq=3.12)
ceramic = P("536069", 0.43, 0.371, tex=4, freq=2.91)
ebony = P("1a1f22", 0.56, 0.207, tex=0, freq=3.13)
rubber = P("303637", 0.65, 0.088, tex=3, freq=5.1)
shroud = P("28383f", 0.375, 0.412, tex=4, freq=2.81)
lcd = P("092027", 0.183, 0.285, 0.226, tex=5)
tint = P("134552", 0.26, 0.174, 0.191, tex=5)
dull = light("28545d", 0.38)
faint = light("28606b", 0.58)
yellow = light("ffb735", 2.141)
lit = light("9ceefe", 1.93)
dim = light("4a91a1", 0.815)
redlamp = light("fe4f1d", 1.83)
silver = P("b7c8ca", 0.298, 0.689, tex=0, freq=2.49)


def lever(level):
    d = Rescue(level)
    if d.far:
        d.bar(ORIGIN, (-0.075, 0, 0.399), 0.053, 0.059, steelblue)
        return d
    if d.hero:
        d.lathe(ORIGIN, Z, [(0.007, 0.043), (0.034, 0.054), (0.065, 0.054),
                           (0.077, 0.038), (0.087, 0.044), (0.092, 0.044),
                           (0.104, 0.034), (0.112, 0.039), (0.117, 0.039),
                           (0.128, 0.026)], graphite, 10,
                [slate, titanium, carbon, boot, belt, boot, boot, belt, boot], (None, black))
    d.rod((0, 0, 0.031), (-0.024, 0, 0.211), 0.0197, titanium, d.n, caps=False)
    with d.at(HANDLE, rot_y(-17.0)):
        prof = d.option([(-0.141, 0.021), (-0.127, 0.027), (-0.101, 0.029), (-0.087, 0.037),
                         (-0.074, 0.037), (-0.059, 0.026), (-0.022, 0.021), (0.031, 0.023),
                         (0.056, 0.027), (0.074, 0.036), (0.093, 0.037)],
                        [(-0.133, 0.022), (-0.082, 0.033), (0.078, 0.026), (0.099, 0.041)],
                        [(-0.136, 0.021), (0.108, 0.039)])
        colors = d.option([steelblue, carbon, caution, graphite, black, rubber, rubber, rubber, slate, carbon],
                          [slate, graphite, red], [carbon])
        d.lathe(ORIGIN, Z, prof, carbon, d.option(12, 8, 5), colors, (None, graphite))
        d.case((0.002, 0, 0.104), (0.088, 0.089, 0.072), graphite, 0.017, slate)
        d.mark((-0.043, 0, 0.106), Y, Z, 0.056, 0.031, red, 0.005)
        if not d.hero:
            return d
        d.box((0.0, 0, -0.084), (0.082, 0.076, 0.027), steelblue, 0.011, titanium)
        for j in range(4):
            d.rod((0.021, -0.014, -0.047+0.026*j), (0.021, 0.014, -0.047+0.026*j),
                  0.0061, boot, 7, caps=False)
        d.mark((-0.045, 0, 0.106), Y, Z, 0.047, 0.023, black, 0.004)
        d.logo((-0.046, 0, 0.106), Y, Z, 0.016, warm)
        d.rod((0, 0, 0.137), (0, 0, 0.148), 0.027, titanium, 12, 0.002, silver)
        d.rod((0, 0, 0.146), (0, 0, 0.157), 0.021, red, 12, 0.004, coral)
        for s in (-1, 1):
            d.box((0.0, s*0.036, 0.132), (0.076, 0.012, 0.06), graphite, 0.005, slate)
            d.rivet((0.003, s*0.046, 0.098), scale(Y, s), 0.008, nickel)
            d.mark((-0.042, 0.031*s, 0.107), Y, Z, 0.003, 0.013, cold)
        d.mark((0, 0, 0.1577), Y, X, 0.024, 0.005, white)
        d.rod((0.041, 0, 0.086), (0.047, 0, 0.043), 0.0113, red, 7, 0.003, coral)
        d.rod((0.042, 0, 0.078), (0.048, 0, 0.069), 0.012, caution, 7)
        d.wire([(-0.042, 0, -0.083), (-0.053, 0, -0.089), (-0.046, 0, -0.116),
                (-0.006, 0, -0.162), (0.014, 0.0, -0.231)], 0.0083, boot)
    return d


def cell(level):
    d = Rescue(level)
    d.plate(ORIGIN, Y, Z, [(-0.0194, 0), (-0.015, 0.0046), (0.015, 0.0046),
                           (0.0194, 0), (0.015, -0.0046), (-0.015, -0.0046)], digit)
    return d


def screw(d, p, k=1.0, angle=0.0):
    with d.at(p, rot_x(angle)):
        d.rod((0, 0, 0), (0.0016*k, 0, 0), 0.0072*k, slate, 8, caps=(slate, None))
        d.rod((-0.0012*k, 0, 0), ORIGIN, 0.0049*k, nickel, 7, caps=(nickel, None))
        d.mark((-0.0014*k, 0, 0), Y, Z, 0.0071*k, 0.0016*k, graphite)
        d.mark((-0.0014*k, 0, 0), Y, Z, 0.0016*k, 0.0052*k, carbon)


def gauge(d, s):
    with d.at((0.0, s*0.259, 0.0)):
        prof = [(-0.014, 0.084), (-0.014, 0.091), (-0.011, 0.096), (-0.006, 0.097),
                (-0.002, 0.099), (0.014, 0.103), (0.022, 0.099), (0.019, 0.081),
                (-0.007, 0.081), (-0.014, 0.084)]
        d.lathe(ORIGIN, X, prof, slate, 40,
                [titanium, chromium, panel, brass, graphite, shroud, slate, ebony, silver],
                caps=False)
        d.rod((-0.005, 0, 0), (0.001, 0, 0), 0.083, lcd, 40, caps=(lcd, None))
        d.radial((-0.0057, 0, 0), Y, Z, 0.067, 0.078, -0.555, 3.696, tint, 38)
        d.radial((-0.006, 0, 0), Y, Z, 0.055, 0.056, -0.59, 3.732, dull, 40)
        d.radial((-0.0062, 0, 0), Y, Z, 0.042, 0.047, -2.055, -1.087, tint, 14)
        # Both meters have a 248 degree sweep. Separate moving needles
        # run above the scale and behind the central bronze spindle.
        for j in range(41):
            a = radians(-124.0 + 248.0 * j / 40.0)
            up = (0, sin(a), cos(a))
            u = (0, cos(a), -sin(a))
            size = 0.0151 if j % 5 == 0 else 0.0067
            center = move((-0.0072, 0, 0), up, 0.0762-size*0.5)
            alert = j <= 5 if s > 0 else j >= 35
            tint0 = yellow if alert else lit if j%5 == 0 else dim
            d.mark(center, u, up, 0.0036 if j%5 == 0 else 0.0017, size, tint0)
            if j in (0, 10, 20, 30, 40):
                d.label(move((-0.0076, 0, 0), up, 0.0479), Y, Z, str(25 * j//10),
                        0.0092, warm, width=0.553, spacing=0.197)
        for j in range(8):
            a = radians(22.5 + 45.0 * j)
            d.mark(( -0.0148, 0.088 * sin(a), 0.088 * cos(a)),
                   (0, cos(a), -sin(a)), (0, sin(a), cos(a)), 0.006, 0.0026, ebony)
        d.label((-0.0063, 0, -0.036), Y, Z, "LIFT" if s < 0 else "CELL", 0.0122,
                lit if s < 0 else yellow, width=0.614)
        d.label((-0.0061, 0, -0.059), Y, Z, "FAN" if s < 0 else "PWR", 0.0083, dim)
        d.rod((-0.016, 0, 0), (-0.005, 0, 0), 0.0126, panel, 18, 0.0019, titanium)
        d.rod((-0.017, 0, 0), (-0.016, 0, 0), 0.0084, brass, 12)
        d.mark((-0.0177, 0, 0), Y, Z, 0.011, 0.002, graphite)
        d.mark((-0.0178, 0, 0), Y, Z, 0.002, 0.008, slate)
        for x in (-1, 1):
            screw(d, (0.001, x*0.086, 0.083), 1.03, 43*x+s)


def screen(d):
    d.prism((0.009, 0, 0), Y, Z, corner_rect(0.152, 0.108, 0.018), 0.017, slate, 0.004, titanium, back=panel)
    d.mark(ORIGIN, Y, Z, 0.283, 0.189, lcd, 0.012)
    d.mark((-0.0004, -0.019, 0.006), Y, Z, 0.193, 0.111, glass, 0.005)
    for i in range(3):
        y = -0.084 + i*0.063
        for z in (-0.038, 0.006, 0.05):
            d.mark((-0.0012, y, z), Y, Z, 0.0369, 0.0087, dull, 0.0037)
        for h in (-1, 1):
            for z in (-0.016, 0.028):
                d.mark((-0.0012, y+h*0.022, z), Y, Z, 0.0087, 0.0369, dull, 0.0037)
    d.label((-0.0012, 0.106, 0.034), Y, Z, "KM/H", 0.0154, lit, width=0.618)
    d.label((-0.0012, 0.108, -0.014), Y, Z, "BOOST", 0.0105, yellow, width=0.631)
    d.mark((-0.0012, 0.108, 0.003), Y, Z, 0.037, 0.011, dull, 0.002)
    d.mark((-0.0014, 0.108, -0.035), Y, Z, 0.044, 0.014, tint, 0.002)
    d.logo((-0.0017, 0.108, -0.035), Y, Z, 0.012, warning)
    d.mark((-0.00072, 0, 0.077), Y, Z, 0.252, 0.0031, tint)
    for i in range(-8, 9):
        d.mark((-0.0012, 0.014875*i, 0.077), Y, Z,
               0.0027 if i%4 == 0 else 0.0019, 0.014 if i%4 == 0 else 0.007,
               yellow if i == 0 else dim)
    for s in (-1, 1):
        d.mark((-0.00072, s*0.051, -0.078), Y, Z, 0.093, 0.013, dull)
        d.label((-0.0012, s*0.115, -0.078), Y, Z, "L" if s < 0 else "R", 0.013, warm)
        d.mark((-0.0012, s*0.101, -0.078), Y, Z, 0.002, 0.011, yellow)
    for j in range(8):
        d.mark((-0.0008, 0.032*(j-3.5), -0.061), Y, Z, 0.031, 0.0012, faint)


def switch_row(d):
    with d.at((0.003, 0, -0.136)):
        d.prism((0.028, 0, 0), Y, Z, corner_rect(0.374, 0.037, 0.016),
                0.059, carbon, 0.004, graphite)
        d.mark((-0.003, 0, 0), Y, Z, 0.724, 0.054, ebony, 0.012)
        for s in (-1, 1):
            d.box((-0.007, 0.345*s, 0.0), (0.013, 0.007, 0.051), titanium)
            screw(d, (-0.0037, 0.327*s, 0), 1.113, 11.5)
            d.box((-0.006, 0.112*s, 0), (0.013, 0.007, 0.052), slate)
        for j, name in enumerate(("BILGE", "DECK", "AUX", "BEAM", "COM", "MAIN")):
            s = -1 if j < 3 else 1
            y = s * (0.147 + j%3 * 0.061)
            d.label((-0.0042, y, 0.016), Y, Z, name, 0.0087, frost, width=0.589)
            d.box((-0.006, y, -0.008), (0.008, 0.042, 0.028), slate, 0.002, graphite)
            with d.at((-0.012, y, -0.008), rot_y(14.0 if j%2 else -14.0)):
                d.box((0, 0, 0), (0.011, 0.035, 0.024), shroud if j != 5 else red, 0.002, ceramic)
                d.mark((-0.006, 0, 0.005), Y, Z, 0.016, 0.004,
                       mint if j in (1, 3) else warning if j == 5 else dull)
                d.mark((-0.006, 0, -0.005), Y, Z, 0.023, 0.002, black)
        d.mark((-0.0042, 0, 0), Y, Z, 0.19, 0.044, scarlet, 0.004)
        d.label((-0.0058, 0.025, 0), Y, Z, "RAY 08", 0.024, white, width=0.691, slant=0.139)
        d.roundel((-0.0058, -0.064, 0), Y, Z, 0.020, cream)


def binnacle(d):
    with d.at(DISPLAY, rot_y(25)):
        edge = [(-0.421, -0.079), (-0.37, -0.107), (0.37, -0.107), (0.421, -0.079),
                (0.422, 0.043), (0.376, 0.11), (0.17, 0.121),
                (-0.172, 0.121), (-0.379, 0.11), (-0.422, 0.043)]
        d.prism((0.021, 0, 0), Y, Z, edge, 0.034, steelblue, 0.0047, slate, back=panel)
        screen(d)
        switch_row(d)
        for s in (-1, 1):
            gauge(d, s)
            # Guarded auxiliary switches on the ends of the instrument pod.
            with d.at((0.009, 0.382*s, -0.009)):
                d.box(ORIGIN, (0.026, 0.041, 0.139), graphite, 0.005, shroud)
                for i in range(4):
                    center = (-0.009, 0, 0.036 - 0.024*i)
                    d.box(center, (0.014, 0.029, 0.017), steelblue, 0.003, ceramic)
                    d.mark((center[0]-0.008, 0, center[2]), Y, Z,
                           0.013, 0.004, yellow if i == 0 else lit if i < 3 else dull)
                screw(d, (-0.005, 0, -0.056), 0.79, 16.0)
                screw(d, (-0.005, 0, 0.056), 0.79, 71.0)
            with d.at(ORIGIN, flip(s)):
                # Aluminum side guards and the wet seal around each cutout.
                d.rod((-0.012, 0.433, -0.104), (-0.012, 0.433, 0.071), 0.0181, graphite, 10)
                d.rod((-0.012, 0.433, -0.078), (-0.012, 0.433, 0.04), 0.0195, rubber, 10)
                for z in (-0.077, 0.041):
                    d.rod((-0.012, 0.433, z-0.007), (-0.012, 0.433, z+0.007), 0.021, red, 9)
                # Navigation repeater and seals on each red outer ear.
                with d.at((-0.035, 0.438, -0.028)):
                    d.box(ORIGIN, (0.008, 0.039, 0.154), scarlet, 0.003, red)
                    d.mark((-0.005, 0, 0), Y, Z, 0.027, 0.107, black, 0.007)
                    d.mark((-0.006, 0, 0.018), Y, Z, 0.016, 0.044, mint if s > 0 else redlamp, 0.004)
                    d.serial((-0.006, 0, -0.027), Y, Z, "R" if s > 0 else "L", 0.017, warm)
                    for j in (-1, 1):
                        screw(d, (-0.005, 0, 0.065*j), 0.904, 23*j)
                    d.box((0.028, 0, 0.117), (0.038, 0.032, 0.009), graphite, 0.002, titanium)
                    d.rivet((0.028, 0, 0.1215), Z, 0.008, nickel)


def sides(d):
    # The low wall angles are visible when the driver looks around. Keep
    # the harness and service labels attached to the inside of the cockpit.
    for s in (-1, 1):
        with d.at(ORIGIN, flip(s)):
            # Replaceable pivot cartridge and inboard trim screw.
            with d.at((0.385, 0.312, 1.04), rot_x(-8.0)):
                for t in (-1, 1):
                    d.rod((0, t*0.058, 0), (0, t*0.065, 0), 0.063, graphite, 18)
                    d.rod((0, t*0.066, 0), (0, t*0.071, 0), 0.063, nickel, 18)
            d.box((0.274, 0.332, 1.055), (0.071, 0.13, 0.011), graphite, 0.004, titanium)
            d.mark((0.274, 0.332, 1.0615), Y, X, 0.108, 0.052, black, 0.006)
            d.serial((0.277, 0.332, 1.0625), Y, X, "HOVER", 0.019, white, 0.05)
            for j in range(5):
                d.mark((0.258, 0.292 + j*0.02, 1.063), Y, X, 0.013, 0.006, yellow)
            for y in (0.287, 0.377):
                screw(d, (0.207, y, 0.969), 1.36, 7*s)
            with d.at((0.698, 0.316, 0.922)):
                d.case((0.057, 0, 0.0), (0.127, 0.169, 0.32), graphite, 0.014, slate)
                d.mark((-0.0075, 0, 0), Y, Z, 0.143, 0.237, black, 0.011)
                d.mark((-0.009, 0, 0.083), Y, Z, 0.117, 0.016, warning, 0.003)
                for j in range(7):
                    d.box((-0.014, 0, 0.047-0.023*j), (0.021, 0.121, 0.008), shroud)
                for z in (-0.137, 0.137):
                    screw(d, (-0.008, 0.0, z), 1.28, 19.0)
            d.wire([(0.301, 0.381, 0.907), (0.351, 0.413, 0.904), (0.449, 0.422, 0.87),
                    (0.569, 0.391, 0.884), (0.621, 0.399, 0.976), (0.671, 0.393, 1.16)], 0.013, red)
            d.wire([(0.385, 0.397, 1.049), (0.431, 0.422, 1.061), (0.494, 0.427, 1.048),
                    (0.532, 0.401, 1.128), (0.573, 0.389, 1.191)], 0.0091, boot)
            d.mark((0.03, 0.287, 0.803), NX, Z, 0.313, 0.104, cream, 0.006)
            d.mark((0.03, 0.286, 0.837), NX, Z, 0.295, 0.024, red)
            d.serial((0.039, 0.285, 0.794), NX, Z, "LIFT ONLY", 0.027, steelblue)
            for x in (-0.114, 0.175):
                d.rivet((x, 0.285, 0.781), NY, 0.007, titanium)
            with d.at((0.068, 0.576, 1.045)):
                d.case(ORIGIN, (0.213, 0.168, 0.068), graphite, 0.011, titanium)
                d.mark((0, 0, 0.035), Y, X, 0.141, 0.176, black, 0.008)
                for j in range(4):
                    d.box((-0.048+0.033*j, 0, 0.045), (0.021, 0.112, 0.018), slate)
                    d.mark((-0.048+0.033*j, 0, 0.055), Y, X, 0.072, 0.008, graphite)
                for j in (-1, 1):
                    d.rivet((0.081*j, 0.0, 0.035), Z, 0.007, brass)
    d.mark((0.791, 0.0, 0.864), Y, Z, 0.327, 0.189, carbon, 0.019)
    d.label((0.789, 0, 0.879), Y, Z, "RIPTIDE", 0.032, frost, width=0.661)
    d.logo((0.785, 0, 0.824), Y, Z, 0.031, red)
    for s in (-1, 1):
        d.rod((0.786, s*0.25, 0.659), (0.786, s*0.25, 1.158), 0.022, slate, 10)
        d.rod((0.765, s*0.25, 0.754), (0.765, s*0.25, 1.024), 0.007, warm, 8)


def cabin(level):
    d = Rescue(level)
    binnacle(d)
    sides(d)
    return d
