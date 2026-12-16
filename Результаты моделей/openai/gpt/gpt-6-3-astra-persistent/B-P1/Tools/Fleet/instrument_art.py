"""Visible hardware, lensed instruments and indicators for the three original rides."""

from math import cos, radians, sin, tau

import numpy as np
from console import gauge, toggles, vinyl
from drydock import (
    NX, NY, ORIGIN, P, X, Y, Z, Dock, alloy, amber, black, brass, bright, corner_rect, glass, graph, ink, iron,
    light, mix, move, rubber, scale, seal, shadow, steel,
)
from instrument_stage import EYES, SCALE, STATUS, at, centre, compass, display, frame, local_grip, pedal, pod, segments, status

# Ink and lamps are deliberately independent of the dirt texture.
aqua = light("8cecf8", 1.52)
mint = light("adf9ca", 1.39)
milk = light("ffedd2", 1.25)
glow = light("ffbe68", 1.75)
ochre = light("ff7c37", 1.52)
faint = light("538590", 0.531)
unglit = P("1a4049", 0.23, 0.163, 0.18, 5)
pitchblack = P("06151c", 0.21, 0.216, 0.039, 5)
brushed = P("819497", 0.362, 0.814, tex=4, freq=4)
nickel = P("c1cbd2", 0.285, 0.815, tex=0, freq=1.911)
composite = P("242f35", 0.397, 0.364, tex=0, freq=3.12)
copper = P("c6874f", 0.435, 0.659, tex=4, freq=2.63)
crimson = P("c83b24", 0.371, 0.313, tex=4, freq=2.52)
bead = P("364446", 0.673, 0.036, tex=3, freq=3.418)
stitch = P("a5aba0", 0.532, 0.118, tex=0, freq=4.62)
tape = P("dda93f", 0.451, 0.361, tex=4, freq=2.43)
teal = P("158996", 0.427, 0.346, tex=4, freq=2.726)
salt = P("e5dfcd", 0.372, 0.315, tex=0, freq=2.761)


def amber_cell():
    d = Dock()
    d.plate(ORIGIN, Y, Z, [(-0.0194, 0), (-0.015, 0.0046), (0.015, 0.0046),
                           (0.0194, 0), (0.015, -0.0046), (-0.015, -0.0046)], light("ffbc6e", 2.094))
    return d


def fastener(d, x, y, z, r=0.0058, hue=brushed):
    """Recessed captive screw with individual key angle."""
    d.rod((x, y, z), (x-0.002, y, z), r, shadow, 8, caps=(None, shadow))
    d.rod((x-0.0019, y, z), (x-0.00285, y, z), r*0.762, hue, 6, caps=(None, hue))
    a = 37.23*y - 17.4*z
    d.mark((x-0.0031, y, z), (0, cos(a), sin(a)), (0, -sin(a), cos(a)), 0.942*r, 0.27*r, seal)


def rim(d, x, inner, outer, a, b, hue, n=24):
    def point(r, theta):
        return x, r*sin(theta), r*cos(theta)
    for i in range(n):
        low, high = a+(b-a)*i/n, a+(b-a)*(i+1)/n
        d.face((point(inner, low), point(outer, low), point(outer, high), point(inner, high)), hue, NX)


def lamp_tracks(d, k):
    for _, _, y, z, up in segments(k):
        a, b = 0.0357*k, 0.0087*k
        d.mark((-0.00115, y, z), Y, Z, b if up else a, a if up else b, unglit, 0.00361*k)


def lcd(d, width, height, edge=brushed, paint=composite, cut=0.011, bolts=True):
    # Housing sits behind the visible glass. A second bevel traps highlights
    # without obscuring the display when viewed obliquely from a yoke.
    d.prism((0.028, 0, 0), Y, Z, corner_rect(width/2, height/2, cut), 0.054, paint, 0.0048, edge)
    d.mark((0.00072, 0, 0), Y, Z, width-0.012, height-0.012, shadow, cut*0.65)
    d.mark(ORIGIN, Y, Z, width-0.018, height-0.018, pitchblack, cut*0.51)
    for s in (-1, 1):
        d.mark((-0.0004, 0, (0.5*height-0.0105)*s), Y, Z, width-0.035, 0.0014, unglit)
        if bolts:
            for t in (-1, 1):
                fastener(d, -0.00033, s*(width*0.5-0.0086), t*(height*0.5-0.0086), 0.0035, alloy)
    # Thin reflection in the part of the curved window behind the hood.
    d.plate((-0.00048, 0, 0), Y, Z, [(-width*0.39, height*0.358), (width*0.134, height*0.355),
             (width*0.094, height*0.331), (-width*0.35, height*0.343)], glass)


def dial(d, p, r, label, theme, scale_text):
    gauge(d, p, r, label, theme)
    with d.at(p):
        rim(d, -0.0158, r*0.808, r*0.838, -2.356, 2.356, unglit, 28)
        rim(d, -0.0162, r*0.855, r*0.883, -2.847, -1.337, brushed, 9)
        rim(d, -0.0162, r*0.867, r*0.889, 0.698, 1.529, nickel, 8)
        rim(d, -0.01593, r*0.591, r*0.599, -2.214, 2.214, faint, 30)
        for i in range(5):
            a = radians(-124.+62.*i)
            t = str(round(scale_text*i/4))
            d.label((-0.0186, r*0.463*sin(a), r*0.463*cos(a)), Y, Z, t, 0.121*r, milk,
                    width=0.554, spacing=0.164)
        for j in range(8):
            a = radians(22.5 + 45.*j)
            d.mark((-0.01335, sin(a)*r*0.938, cos(a)*r*0.938), (0, cos(a), -sin(a)),
                   (0, sin(a), cos(a)), 0.061*r, 0.039*r, black)
        d.mark((-0.0263, 0., 0.), Y, Z, 0.018*r, 0.117*r, seal)
        d.label((-0.0188, 0, -0.695*r), Y, Z, "NOM" if label in ("L", "R") else "CELL" if label == "C" else "KM/H",
                r*0.105, theme, width=0.591)


def status_cards(d, kind):
    k = STATUS[kind]
    for s in (-1, 1):
        with at(d, status(kind, s)):
            lcd(d, 0.251*k+0.011, 0.197*k+0.013, (brushed, nickel, alloy)[kind], cut=0.012)
            with d.at((0., -0.006, -0.002)):
                lamp_tracks(d, k)
            # Percentage marker, upper title row, annunciator and capacitive bar.
            mat = (aqua, mint, aqua)[kind] if s < 0 else glow
            d.label((-0.00131, -0.023*k, 0.071*k), Y, Z, "HULL" if s < 0 else "BOOST", 0.028*k, mat,
                    width=0.593, spacing=0.194)
            d.label((-0.00132, 0.093*k, 0.), Y, Z, "/", 0.036*k, mat, width=0.417)
            for sign in (-1, 1):
                d.mark((-0.00131, (0.093 + sign*0.009)*k, -sign*0.013*k), Y, Z, 0.0062*k, 0.009*k, mat)
            d.mark((-0.0012, 0.074*k, 0.070*k), Y, Z, 0.028*k, 0.016*k, unglit, 0.0039*k)
            d.mark((-0.0013, 0., -0.071*k), Y, Z, 0.19*k, 0.012*k, unglit)
            for j in (-1, 0, 1):
                d.mark((-0.0014, j*0.096*k, -0.082*k), Y, Z, 0.003*k, 0.005*k, faint)


def speed_card(d, kind):
    marine = kind == 1
    with at(d, centre(kind)):
        d.prism((0.073, 0, -0.003), Y, Z, corner_rect(0.137, 0.052, 0.022), 0.13,
                salt if marine else vinyl, 0.006, brushed)
        lcd(d, 0.254, 0.104, nickel if marine else alloy)
        d.label((-0.0014, 0.064 if marine else 0.079, 0.001), Y, Z, "KM/H", 0.018, mint if marine else glow, width=0.577)
        d.mark((-0.00133, 0.061 if marine else 0.079, -0.018), Y, Z, 0.044, 0.003, faint)
        if marine:
            for j in range(3):
                d.plate((-0.0015, -0.098, -0.01+0.006*j), Y, Z,
                        [(-0.013, -0.002), (-0.006, 0.002), (0., -0.001), (0.008, 0.002),
                         (0.013, -0.001), (0.008, -0.001), (0., -0.004), (-0.006, -0.001)],
                        mint if j else aqua, True)
        else:
            d.logo((-0.0015, -0.098, -0.003), Y, Z, 0.022, glow)
        d.mark((-0.001, 0, 0.032), Y, Z, 0.202, 0.002, unglit)
        for i in range(-10, 11):
            d.mark((-0.00151, 0.0097*i, 0.032), Y, Z, 0.002, 0.011 if i%5 == 0 else 0.0054,
                   glow if not i else faint if i%5 else aqua)
        for s in (-1, 1):
            d.mark((-0.00114, 0.108*s, 0.031), Y, Z, 0.009, 0.007, ochre if s < 0 else mint)
            d.box((0.041, 0.136*s, 0.005), (0.063, 0.011, 0.049), teal if marine else tape,
                  0.003, nickel)
            fastener(d, 0.008, 0.135*s, 0.008, 0.0043)
    with at(d, display(kind)):
        lamp_tracks(d, SCALE[kind])


def heading_card():
    """A revolving compass drum behind the two curved brass retainers."""
    d = Dock()
    d.lathe(ORIGIN, Z, [(-0.018, 0.111), (-0.016, 0.114), (0.016, 0.114), (0.018, 0.111)],
            pitchblack, 48, [brushed, pitchblack, brushed], (graph, black))
    for j in range(72):
        with at(d, frame(turn=-5.*j)):
            color = glow if not j else milk if j%9 == 0 else aqua
            if j%3 == 0:
                label = ("N", "E", "S", "W")[j//18] if j%18 == 0 else str(j*5)
                d.label((-0.1149, 0., -0.0047), Y, Z, label, 0.016 if j%18 == 0 else 0.0105,
                        color, width=0.506, spacing=0.158)
            d.mark((-0.11495, 0., 0.0096), Y, Z, 0.0028 if j%3 == 0 else 0.0019,
                   0.009 if j%3 == 0 else 0.005, color if j%3 == 0 else faint)
    return d


def compass_case(d, kind):
    with at(d, compass(kind)):
        # Anti-glare cowl with a central lubber's line.
        d.rod((0., 0., -0.024), (0., 0., -0.0184), 0.119, graph, 32, 0.0022, brass)
        d.rod((0., 0., 0.0184), (0., 0., 0.025), 0.119, composite, 32, 0.0022, brushed)
        d.rod((0., 0., 0.024), (0., 0., 0.027), 0.103, bead, 32, caps=(None, bead))
        d.plate((-0.1197, 0., 0.), Y, Z, [(-0.005, 0.025), (0., 0.010), (0.005, 0.025)], glow)
        for s in (-1, 1):
            d.box((-0.043, 0.112*s, 0.), (0.046, 0.011, 0.052), graph, 0.005, brushed)
            d.rod((-0.045, 0.112*s, 0.024), (-0.045, 0.112*s, 0.028), 0.007, nickel, 8)
        d.label((-0.069, 0., 0.028), Y, X, "HDG", 0.015, stitch, width=0.663)


def deck(d, kind):
    x, _, z = EYES[kind]
    z -= 1.18
    color = (amber, teal, tape)[kind]
    d.box((x+0.248, 0., z-0.049), (1.138, 1.137, 0.098), shadow, 0.016, iron)
    d.box((x+0.259, 0., z-0.001), (0.774, 0.607, 0.012), bead, 0.003, iron)
    for j in range(15):
        d.mark((x+0.26, 0.038*(j-7), z+0.0057), Y, X, 0.013, 0.677, rubber)
    for side in (-1, 1):
        with at(d, pedal(kind, side)):
            d.box((0, 0, -0.024), (0.241, 0.117, 0.038), brushed, 0.006, nickel)
            d.box((0, 0, -0.005), (0.228, 0.098, 0.01), rubber, 0.003, iron)
            for j in range(9):
                d.mark((0.022*(4-j), 0., 0.0007), Y, X, 0.091, 0.01, color if j == 0 else seal)
            d.bar((0.073, 0, -0.035), (0.133, 0, -0.116), 0.052, 0.033, black, 0.005, edge=alloy)
        d.box((x+0.203, side*0.479, z+0.163), (1.024, 0.113, 0.421), composite, 0.021, iron)
        d.hose([(x+0.072, side*0.423, z+0.06), (x+0.679, side*0.423, z+0.06),
                (x+0.756, side*0.417, z+0.216), (x+0.76, side*0.423, z+0.414)], 0.014, color, 7)
    d.box((x+0.789, 0, z+0.186), (0.063, 0.966, 0.415), seal, 0.02, iron)


def trim():
    d = Dock()
    d.rod((0, 0, 0.014), (0., 0, 0.135), 0.016, nickel, 10)
    d.rod((0, 0, 0.031), (0., 0, 0.052), 0.021, graph, 10, 0.003, steel)
    d.rod((0, 0, 0.129), (0., 0, 0.162), 0.021, brass, 10, 0.003, copper)
    for s in (-1, 1):
        d.rod((0., 0., 0.169), (0., s*0.047, 0.169), 0.036, crimson, 14, 0.007, brushed)
        d.rod((0., s*0.046, 0.169), (0., s*0.052, 0.169), 0.024, iron, 12, 0.003, nickel)
    d.mark((-0.0363, 0, 0.169), Y, Z, 0.062, 0.014, milk, 0.005)
    return d


def globe():
    """A two-colour mechanical attitude indicator with a moving pitch scale."""
    d = Dock()
    sky = light("358eaa", 0.883)
    sea = light("98502a", 0.744)
    def normal(t, a):
        return -cos(t)*cos(a), cos(t)*sin(a), sin(t)
    def circle(t0, t1, a0, a1, radius, hue, count):
        for i in range(count):
            u, v = a0+(a1-a0)*i/count, a0+(a1-a0)*(i+1)/count
            n = (normal(t0, u), normal(t0, v), normal(t1, v), normal(t1, u))
            d.face([scale(p, radius) for p in n], hue, normal((t0+t1)*0.5, (u+v)*0.5), normals=n)
    for i in range(-9, 9):
        hue = sky if i >= 0 else sea
        circle(radians(i*10), radians((i+1)*10), -tau/2, tau/2, 0.073,
               hue.shade(1.0-0.027*abs(i+0.5)), 36)
    # Pitch ladder in the curved face. Segment boundaries coincide with globe
    # sectors so the linework retains its clearance through the entire turn.
    circle(-0.025, 0.025, -tau/4, tau/4, 0.0737, milk, 18)
    for i in range(-5, 6):
        if not i:
            continue
        a = radians(10*i)
        w = radians(20 if i%2 == 0 else 10)
        circle(a-0.015, a+0.015, -w, w, 0.0738, milk, 4)
        for s in (-1, 1):
            b = s*w
            circle(a-0.039, a+0.039, b-0.013, b+0.013, 0.0739, milk, 1)
    return d


def bank_bug():
    d = Dock()
    d.plate(ORIGIN, Y, Z, [(-0.006, 0.058), (0., 0.070), (0.006, 0.058)], glow)
    return d


def horizon(d):
    # Circular gimbal well, yellow fixed aircraft silhouette and five-degree arc.
    d.lathe(ORIGIN, X, [(-0.0216, 0.056), (-0.0229, 0.059), (-0.0229, 0.077),
            (-0.021, 0.082), (-0.012, 0.083), (-0.003, 0.084)], composite,
            42, [brushed, black, nickel, iron, seal], caps=False)
    rim(d, -0.02331, 0.072, 0.073, -1.623, 1.623, faint, 26)
    for i in range(-9, 10):
        a = radians(i*10.)
        up = (0, sin(a), cos(a))
        d.mark(move((-0.02355, 0, 0), up, 0.069), (0, cos(a), -sin(a)), up,
               0.0037 if i%3 == 0 else 0.0019, 0.010 if i%3 == 0 else 0.0058,
               milk if i%3 == 0 else aqua)
    for s in (-1, 1):
        wing = [(0.007, -0.009), (0.012, 0.003), (0.049, 0.003), (0.051, -0.002),
                (0.015, -0.002), (0.011, -0.009)]
        d.plate((-0.052, 0, 0), Y, Z, [(s*y, z) for y, z in wing], glow, True)
        d.rod((-0.051, s*0.049, 0.), (-0.024, s*0.059, 0.), 0.0027, iron, 6)
    d.mark((-0.052, 0, 0), Y, Z, 0.0063, 0.0063, glow, 0.0026)
    d.label((-0.0234, 0., -0.069), Y, Z, "ATT", 0.0091, milk)
    for s in (-1, 1):
        fastener(d, -0.023, s*0.051, -0.045, 0.0044, brass)


def flight_deck(d):
    deck(d, 2)
    compass_case(d, 2)
    d.box((3.097, 0., 1.315), (0.174, 0.958, 0.465), seal, 0.035, iron)
    with at(d, centre(2)):
        d.prism((0.083, 0., 0.), Y, Z, corner_rect(0.271, 0.117, 0.043), 0.155,
                vinyl, 0.015, brushed, back=composite)
        d.prism((0.036, 0., 0.), Y, Z, corner_rect(0.264, 0.109, 0.027), 0.069,
                graph, 0.007, iron, back=pitchblack)
        d.mark(ORIGIN, Y, Z, 0.506, 0.201, shadow, 0.031)
        horizon(d)
        for i in range(-6, 7):
            d.mark((-0.0013, 0.246, i*0.011), Y, Z, 0.014 if i%3 == 0 else 0.008,
                   0.002, faint if i else glow)
        for t, s in (("KM/H", -1), ("ALT M", 1)):
            y = s*0.158
            d.mark((-0.00054, y, 0.), Y, Z, 0.147, 0.165, pitchblack, 0.015)
            d.mark((-0.00111, y, -0.049), Y, Z, 0.121, 0.0016, unglit)
            d.label((-0.00143, y, 0.055), Y, Z, t, 0.019, aqua, width=0.642, spacing=0.195)
            d.label((-0.00141, y, -0.065), Y, Z, "SPEED" if s < 0 else "MSL",
                    0.012, faint, width=0.568)
            for u in (-1, 1):
                fastener(d, 0., s*0.217, u*0.091, 0.0059)
        d.label((-0.00128, -0.242, 0.), Y, Z, "11", 0.011, glow)
        for s in (-1, 1):
            d.box((0.049, s*0.176, 0.106), (0.094, 0.137, 0.017), vinyl, 0.004, alloy)
            d.mark((0.0012, s*0.176, 0.106), Y, Z, 0.117, 0.005, graph)
            for j in range(5):
                d.mark((0.0007, (0.124+0.026*j)*s, 0.106), Y, Z, 0.013, 0.0031, glow if j == 4 else faint)
        d.box((0.061, 0, -0.159), (0.193, 0.455, 0.117), graph, 0.015, alloy)
        toggles(d, (-0.037, 0, -0.133), 0.409, 8)
        d.mark((-0.037, 0, -0.192), Y, Z, 0.311, 0.028, shadow)
        d.label((-0.038, 0, -0.191), Y, Z, "KITE 11", 0.0194, ink, width=0.681, slant=0.132)
    for side in (-1, 1):
        with at(d, display(2, side > 0)):
            lamp_tracks(d, SCALE[2])
        with at(d, pod(side)):
            dial(d, (-0.087, -side*0.079, 0.026), 0.089, "L" if side < 0 else "R", aqua, 100)
            d.box((-0.087, 0.106*side, 0.135), (0.073, 0.126, 0.132), graph, 0.014, iron)
            d.box((-0.081, 0.092*side, 0.025), (0.048, 0.142, 0.083), black, 0.009, iron)
            for j in range(5):
                y = side*(0.043+0.024*j)
                d.mark((-0.106, y, 0.023), Y, Z, 0.014, 0.051, shadow, 0.003)
                d.mark((-0.107, y, 0.024), Y, Z, 0.003, 0.041, alloy)
            d.label((-0.108, 0.09*side, -0.009), Y, Z, "CH 01" if side < 0 else "CH 02", 0.009, ink)
    status_cards(d, 2)
    for side in (-1, 1):
        # Canted ring behind each gimbal and a boot that receives the shaft.
        with d.at((2.672, side*0.387, 1.267)):
            d.box((0.084, 0., -0.151), (0.417, 0.22, 0.289), composite, 0.024, iron)
            d.box((0.031, 0., -0.019), (0.264, 0.197, 0.042), graph, 0.008, alloy)
            d.lathe(ORIGIN, Z, [(0., 0.071), (0.017, 0.067), (0.021, 0.056), (0.027, 0.046),
                                (0.032, 0.043)], rubber, 16, [iron, brushed, rubber, seal], True)
            d.mark((-0.125, 0., -0.131), Y, Z, 0.134, 0.056, shadow, 0.012)
            d.label((-0.127, 0., -0.13), Y, Z, "LIFT" if side < 0 else "CTRL", 0.022, ink)
            for s in (-1, 1):
                for t in (-1, 1):
                    d.buckle((0.003+s*0.074, t*0.071, 0.002), Z, 0.011, brushed)
            d.rod((0.087, 0., 0.045), (0.232, 0., 0.194), 0.027, graph, 9)
            d.hose([(-0.11, 0., -0.195), (-0.184, side*0.021, -0.204),
                    (-0.174, side*0.194, -0.203), (-0.136, side*0.218, -0.091)], 0.014, seal, 7)


def stick(side):
    d = Dock()
    mat = tape if side < 0 else teal
    led = glow if side < 0 else aqua
    # Lower link clears the gimbal housing while the bend aligns to the wrist.
    d.lathe(ORIGIN, Z, [(0.016, 0.026), (0.072, 0.032), (0.082, 0.031),
                        (0.092, 0.024), (0.192, 0.021), (0.211, 0.024), (0.217, 0.022)],
            brushed, 12, [rubber, iron, alloy, brushed, composite, nickel], (None, iron))
    for j in range(4):
        d.rod((0., 0., 0.041+0.0092*j), (0., 0., 0.046+0.0092*j), 0.033, black, 10, caps=False)
    d.rod((0., 0., 0.205), (0.013, 0., 0.249), 0.025, graph, 10, 0.006, nickel)
    with at(d, local_grip(2, side)):
        d.lathe(ORIGIN, Z, [(-0.124, 0.026), (-0.111, 0.033), (-0.096, 0.03), (-0.064, 0.024),
                            (-0.012, 0.025), (0.038, 0.023), (0.079, 0.027), (0.091, 0.03)],
                rubber, 12, [graph, iron, black, bead, rubber, seal, graph])
        for i in range(6):
            z = -0.088+0.017*i
            d.rod((0., 0., z), (0., 0., z+0.003), 0.0265, seal, 9, caps=False)
        d.prism((0.004, 0., 0.100), Y, Z, corner_rect(0.054, 0.046, 0.016),
                0.065, composite, 0.009, alloy)
        d.prism((-0.028, 0., 0.101), Y, Z, corner_rect(0.042, 0.032, 0.012),
                0.014, black, 0.003, brushed)
        d.rod((-0.035, 0., 0.1), (-0.045, 0., 0.1), 0.024, graph, 12, 0.003, steel)
        d.rod((-0.044, 0., 0.1), (-0.049, 0., 0.1), 0.019, mat, 12, 0.002, brushed)
        for i in range(3):
            d.mark((-0.0497, (i-1)*0.006, 0.1), Y, Z, 0.0024, 0.018, led)
        for j in (-1, 1):
            d.box((0., j*0.051, 0.111), (0.064, 0.011, 0.073), mat, 0.004, nickel)
            d.mark((-0.0326, j*0.051, 0.111), Y, Z, 0.0035, 0.052, led)
            axis = scale(X, j)
            d.mark((0., j*0.05695, 0.111), axis, Z, 0.046, 0.051, graph, 0.009)
            d.mark((0., j*0.05736, 0.111), axis, Z, 0.038, 0.043, shadow, 0.007)
            d.logo((0., j*0.05797, 0.114), axis, Z, 0.019, led)
            for i in (-1, 0, 1):
                d.mark((i*0.008, j*0.05824, 0.099), axis, Z, 0.004, 0.005, led)
            for h in (-1, 1):
                d.buckle((h*0.021, j*0.0567, 0.111+h*0.024), scale(Y, j), 0.005, steel)
        d.rod((0., 0., 0.143), (0., 0., 0.155), 0.023, shadow, 12, 0.003, alloy)
        d.rod((0., 0., 0.154), (0., 0., 0.164), 0.018, crimson, 12, 0.003, brushed)
        d.mark((0., 0., 0.1647), Y, X, 0.018, 0.003, milk)
        for y in (-0.023, 0.023):
            d.rod((0.024, y, 0.054), (0.054, y, 0.011), 0.007, nickel, 7)
        d.rod((0.054, -0.024, 0.011), (0.054, 0.024, 0.011), 0.009, graph, 7)
        d.hose([(-0.037, 0, 0.074), (-0.052, 0, 0.041), (-0.057, 0, -0.046),
                (-0.042, 0, -0.096), (-0.02, 0, -0.096)], 0.008, rubber, 6)
    return d


def jackal_dash(d):
    deck(d, 0)
    status_cards(d, 0)
    speed_card(d, 0)
    # The halo over the steering shaft shades the main display.
    d.box((0.576, 0., 1.334), (0.182, 0.871, 0.037), bead, 0.011, iron)
    d.box((0.546, 0, 1.376), (0.169, 0.303, 0.066), graph, 0.016, brushed)
    for s in (-1, 1):
        d.box((0.532, 0.212*s, 1.337), (0.163, 0.163, 0.028), bead, 0.009, iron)
        d.mark((0.449, 0.212*s, 1.338), Y, Z, 0.138, 0.005, brass)
        dial(d, (0.434, s*0.179, 1.25), 0.064, "V" if s < 0 else "C", aqua, 147 if s < 0 else 100)
        # Recessed hex retainers and guarded lower row.
        for j in range(3):
            fastener(d, 0.404, s*(0.154 + 0.099*j), 1.329, 0.0047)
        with d.at((0.433, s*0.306, 1.163)):
            d.box((0.017, 0, 0), (0.063, 0.167, 0.067), iron, 0.009, brushed)
            d.mark((-0.0149, 0, 0), Y, Z, 0.149, 0.049, shadow, 0.008)
            toggles(d, (-0.016, 0, 0), 0.132, 3)
        d.rod((0.467, s*0.401, 1.184), (0.459, s*0.401, 1.309), 0.012, bright, 8)
        d.rod((0.466, s*0.401, 1.201), (0.46, s*0.401, 1.289), 0.014, rubber, 10)
        d.rod((0.449, s*0.398, 1.246), (0.452, s*0.398, 1.256), 0.003, tape, 6)
        for t in (0.18, 0.26, 0.34):
            d.mark((0.519, s*t, 1.355), Y, X, 0.031, 0.118, rubber, 0.009)
        # Tubular footwell brace and coloured lacing beside the belt reel.
        d.rod((-0.093, s*0.533, 0.524), (0.537, s*0.579, 0.947), 0.034, iron, 10)
        d.hose([(0.481, s*0.475, 1.179), (0.392, s*0.474, 1.061),
                (0.449, s*0.399, 0.915), (0.563, s*0.389, 0.799)], 0.013, tape, 7)


def marine_dash(d):
    deck(d, 1)
    compass_case(d, 1)
    status_cards(d, 1)
    speed_card(d, 1)
    for s in (-1, 1):
        dial(d, (-0.197, s*0.248, 1.357), 0.082, "V" if s < 0 else "C", mint, 185 if s < 0 else 100)
        # Weatherproof twin trim levers with quadrant gates, metal sleeves and a
        # row of calibrated chevrons. The grip at each side moves with thrust.
        with d.at((-0.311, s*0.590, 1.213)):
            d.box((0., 0., -0.031), (0.213, 0.107, 0.087), salt, 0.021, brushed)
            d.mark((0., 0., 0.013), Y, X, 0.074, 0.178, black, 0.019)
            d.mark((0., 0., 0.0138), Y, X, 0.039, 0.165, pitchblack, 0.011)
            for i in range(-4, 5):
                d.mark((0.019*i, -s*0.03, 0.0142), Y, X, 0.013 if not i else 0.008, 0.004,
                       glow if not i else nickel)
            d.rod((0., -s*0.031, 0.), (0., s*0.035, 0.), 0.025, graph, 9)
            d.rod((0., -s*0.061, 0.), (0., -s*0.03, 0.), 0.021, brass, 10, 0.003, nickel)
        d.box((-0.084, s*0.411, 1.352), (0.219, 0.268, 0.209), composite, 0.021, iron)
        for k in (-1, 1):
            fastener(d, -0.212, s*0.566, 1.385+k*0.039, 0.0061, brass)
            fastener(d, -0.196, s*0.153, 1.385+k*0.039, 0.0061, nickel)
        d.rod((-0.082, s*0.333, 1.498), (-0.081, s*0.603, 1.498), 0.009, brushed, 8)
        for i in range(3):
            d.rod((-0.082, s*(0.351+i*0.107), 1.498), (-0.082, s*(0.378+i*0.107), 1.498),
                  0.011, rubber, 8, caps=False)


def yoke_trim(d, marine=False):
    """Hub screws, worn enamel, instrument labels and sewn grip seams."""
    if marine:
        for i in range(3):
            with at(d, frame(bank=120.*i)):
                fastener(d, -0.029, 0, -0.038, 0.006, brass)
                d.mark((-0.016, 0., -0.127), Y, Z, 0.023, 0.031, graph, 0.006)
                for j in (-1, 0, 1):
                    d.mark((-0.0165, 0., -0.127+0.007*j), Y, Z, 0.013, 0.002, nickel)
        for j in range(64):
            a = tau*j/64
            d.mark((-0.0296, 0.183*sin(a), 0.183*cos(a)), (0., cos(a), -sin(a)), (0., sin(a), cos(a)),
                   0.008, 0.0016, stitch)
    else:
        for s in (-1, 1):
            fastener(d, -0.023, s*0.047, 0, 0.008, alloy)
            for i in range(7):
                d.mark((0.006, s*(0.015+0.015*i), -0.128), Y, Z, 0.009, 0.0021, stitch)
            d.mark((-0.0229, s*0.074, 0.039), Y, Z, 0.017, 0.0045, glow)
            d.mark((-0.024, s*0.125, -0.043), Y, Z, 0.034, 0.008, shadow)
            d.label((-0.0244, s*0.125, -0.043), Y, Z, "L" if s < 0 else "R", 0.0074, milk)
        d.label((-0.0232, 0., -0.033), Y, Z, "47", 0.011, milk)


def cockpit_profile(d, marine):
    """Lower the pilot-only fairing. Keep wheel wells and the submerged keel.

    The view mesh already has a taller headliner. A lower rake ahead of the
    windscreen keeps the central sight line over the foredeck on a descent.
    Normals follow the inverse transpose of the local deformation.
    """
    a = np.asarray(d.v, dtype=float)
    x, y, z = a[:, :3].T
    start, slope = (1.061, 0.229) if marine else (0.989, 0.198)
    limit = 0.7 if marine else 0.221
    rake = np.minimum(limit, np.maximum(0., x-start)*slope)
    # Leave the lower bumper, keel and mounting points in their original frame.
    base, width = (-0.12, 0.93) if marine else (0.971, 0.267)
    vertical = np.clip((z-base)/width, 0., 1.)
    dv = ((vertical > 0.) & (vertical < 1.))/width
    if marine:
        lateral, dl = 1., 0.
    else:
        blend = np.clip((abs(y)-0.484)/0.14, 0., 1.)
        lateral = 1.-0.86*blend
        dl = -0.86*np.sign(y)*((blend > 0.) & (blend < 1.))/0.14
    n = a[:, 3:6]
    n[:, 2] /= 1.-rake*lateral*dv
    n[:, 0] += ((x>start) & (rake<limit))*slope*lateral*vertical*n[:, 2]
    n[:, 1] += rake*dl*vertical*n[:, 2]
    n /= np.maximum(1.e-12, np.linalg.norm(n, axis=1, keepdims=True))
    a[:, 2] -= rake*lateral*vertical
    d.v = list(map(tuple, a.tolist()))


def cabin_finish(d, kind):
    """Individual cockpit fasteners, insulation and colour-coded hardware."""
    from ray_finish import Rescue
    for s in (-1, 1):
        if kind == 0:
            # Sleeves on the two emergency grabs beside the windscreen.
            a, b = (0.738, s*0.605, 1.397), (0.598, s*0.565, 1.601)
            d.rod(mix(a, b, 0.186), mix(a, b, 0.75), 0.0195, bead, 9, 0.004, brushed)
            for i in range(8):
                t = 0.233+0.062*i
                d.rod(mix(a, b, t), mix(a, b, t+0.019), 0.0202, rubber if i else tape, 9, caps=False)
            d.mark((0.548, s*0.343, 1.354), Y, X, 0.16, 0.101, graph, 0.008)
            for i in range(6):
                d.mark((0.548, s*(0.288+0.022*i), 1.355), Y, X, 0.011, 0.086, shadow, 0.004)
            for i in range(11):
                d.mark((0.603, s*(0.282+0.013*i), 1.3545), Y, X, 0.0071, 0.0019, stitch)
            d.box((0.423, s*0.245, 1.245), (0.04, 0.015, 0.143), black, 0.003, iron)
            for j in range(7):
                d.mark((0.4023, s*0.245, 1.194+0.017*j), Y, Z, 0.006, 0.007,
                       tape if j < 2 else alloy)
            d.rod((0.470, s*0.602, 1.207), (0.531, s*0.619, 1.291), 0.021, graph, 8)
            fastener(d, 0.452, s*0.599, 1.207, 0.011)
        elif kind == 1:
            # Glare visor, dry seals and the stitched grab rail.
            d.box((-0.134, s*0.521, 1.422), (0.137, 0.074, 0.072), salt, 0.011, alloy)
            for i in range(6):
                d.mark((-0.104, s*(0.189+i*0.061), 1.496), Y, X, 0.031, 0.011, seal, 0.002)
            for z in (1.305, 1.408):
                fastener(d, -0.198, s*0.352, z, 0.0058, nickel)
            for i in range(7):
                d.rod((-0.023, s*0.568, 1.833+0.013*i), (-0.023, s*0.568, 1.84+0.013*i),
                      0.022, seal if i%3 else nickel, 8)
            for i in range(3):
                d.mark((0.0208, s*(0.287+0.066*i), 2.067), Y, Z, 0.006, 0.026, alloy)
            fastener(d, 0.0274, s*0.473, 2.067, 0.009, brass)
            fastener(d, 0.0274, s*0.196, 2.067, 0.007, brass)
            d.mark((-0.209, s*0.415, 1.469), Y, Z, 0.141, 0.015, graph)
            d.label((-0.212, s*0.415, 1.469), Y, Z, "PORT" if s < 0 else "STBD", 0.011, ink)
        else:
            # Twist-release canopy grips. The two metal pass-throughs and
            # woven looms stay outboard of the active flight instruments.
            d.box((3.024, s*0.639, 1.946), (0.094, 0.043, 0.099), composite, 0.012, brushed)
            fastener(d, 2.9764, s*0.642, 1.946, 0.018, nickel)
            d.hose([(3.025, s*0.673, 1.954), (2.919, s*0.710, 2.030),
                    (2.764, s*0.744, 2.096), (2.609, s*0.753, 2.119)], 0.013, bead, 8)
            d.hose([(3.006, s*0.651, 1.967), (2.91, s*0.695, 2.034),
                    (2.754, s*0.731, 2.105)], 0.0061, tape, 7)
            for i in range(3):
                z, x, y = 1.993+0.041*i, 2.972-0.070*i, s*(0.691+0.018*i)
                d.rod((x, y, z), (x-0.019, y+s*0.005, z+0.011), 0.021, iron, 8, 0.004, nickel)
            with at(d, pod(s)):
                d.mark((-0.1185, -0.068*s, 0.172), Y, Z, 0.145, 0.024, graph, 0.004)
                d.label((-0.1194, -0.068*s, 0.172), Y, Z, "FAN 1" if s < 0 else "FAN 2", 0.016, ink,
                        width=0.561, spacing=0.222)
                d.mark((-0.1196, -0.121*s, 0.172), Y, Z, 0.016, 0.01, glow if s < 0 else aqua)
                d.buckle((-0.113, -0.142*s, 0.171), NX, 0.008, nickel)
    if kind == 0:
        d.mark((0.542, 0., 1.4099), Y, X, 0.239, 0.082, shadow, 0.013)
        d.label((0.532, 0., 1.411), Y, X, "JACKAL 47", 0.027, stitch, width=0.566, slant=0.121)
        d.mark((0.431, 0, 1.266), Y, Z, 0.133, 0.029, graph, 0.008)
        d.label((0.429, 0, 1.267), Y, Z, "TERRA", 0.015, stitch, width=0.62)
    if kind == 1:
        d.box((-0.198, 0., 1.394), (0.026, 0.227, 0.081), composite, 0.006, iron)
        d.label((-0.212, 0., 1.413), Y, Z, "MARINE 09", 0.0137, stitch, width=0.63)
        for i in range(18):
            d.mark((-0.212, (i-8.5)*0.0105, 1.379), Y, Z, 0.005, 0.032, pitchblack)
    # A few chips glint at glancing angles, with a much denser patina in the
    # vertical response of the underlying material.
    Rescue.chips(d, 174)
