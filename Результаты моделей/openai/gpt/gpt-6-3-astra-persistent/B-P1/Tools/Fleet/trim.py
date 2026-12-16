"""Short-range exterior rig. All artwork is built in vehicle or hinge space."""

from math import atan, degrees
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from drydock import (
    NX, ORIGIN, P, X, Y, Z, Dock, alloy, black, brass, graph, ink, iron,
    light, rot_y, scale, seal, shadow, steel,
)
from instrument_art import brushed, composite, nickel
from jackal import burnished, clay, matte, rust, saffron, sparks
from kite import basalt, carbon, ceramic, cooler, frame, gold, iron0, plasma, taxi
from ray import Bake
from ray_finish import Rescue, flip
from trim_stage import ARM, KITE, MANTA, RIG, asset

haze = P("a5aca5", 0.427, 0.584, tex=4)
teal = P("218883", 0.384, 0.31, tex=4)
kelp = P("19363e", 0.492, 0.411, tex=4)
salt = P("e7e1cd", 0.414, 0.224, tex=4)
coral = P("ec5227", 0.443, 0.249, tex=4)
tide = P("42a7a5", 0.302, 0.329)
lens = light("ff512e", 3.91)
running = light("62ebef", 2.98)


def link(level):
    """Swan-neck arms rise from JACKAL's fixed wing. The lower bearing is local zero."""
    d = Dock(level)
    for s in (-1, 1):
        with d.at(ORIGIN, flip(s)):
            center = 0.611
            if level == 2:
                d.box((0.102, center, -0.011), (0.328, 0.104, 0.067), iron)
                continue
            d.rod((0., center-0.085, 0.), (0., center+0.085, 0.), 0.054, iron, 6 if level else 10,
                  0. if level else 0.006, steel)
            d.rod((ARM, center-0.058, 0.), (ARM, center+0.058, 0.), 0.033, iron, 6 if level else 10)
            outline = [(-0.02, -0.02), (0.169, -0.058), (0.191, -0.056), (ARM+0.019, -0.016),
                       (ARM+0.012, 0.021), (0.171, -0.009), (0.032, 0.029), (-0.018, 0.019)]
            if level:
                d.prism((0., center, 0.), X, Z, outline, 0.076, frame, concave=True)
                continue
            for sign in (-1, 1):
                y = center+sign*0.041
                d.prism((0., y, 0.), X, Z, outline, 0.026, alloy, 0.004, steel, concave=True)
                with d.at((0.112, y+sign*0.0135, -0.0167), rot_y(13.57)):
                    d.mark(ORIGIN, scale(X, sign), Z, 0.129, 0.018, shadow, 0.006)
                    d.mark((-0.027, sign*0.0007, 0.), scale(X, sign), Z, 0.054, 0.008, saffron)
                d.rod((0., center+sign*0.058, 0.), (0., center+sign*0.072, 0.), 0.057, matte, 10)
                d.buckle((0., center+sign*0.085, 0.), scale(Y, sign), 0.029, brushed)
                d.buckle((ARM, center+sign*0.058, 0.), scale(Y, sign), 0.018, brass)
            d.rod((0.012, center, -0.037), (0.113, center, -0.023), 0.017, burnished, 8)
            d.rod((0.108, center, -0.023), (0.224, center, -0.009), 0.012, nickel, 8)
    return d


def wing(level):
    """JACKAL's moving airfoil, complete with tapered end plates and sail numbers."""
    d = Dock(level)
    # A shallow camber catches light at the leading edge and dirt along the lip.
    section = [(-0.252, 0.016), (-0.192, 0.001), (-0.047, -0.026), (0.053, -0.024),
               (0.081, -0.008), (0.079, 0.008), (0.059, 0.021), (-0.081, 0.028),
               (-0.174, 0.031), (-0.245, 0.042), (-0.253, 0.035)]
    if level:
        section = [section[i] for i in ((0, 2, 4, 6, 8, 9) if level == 1 else (0, 3, 6, 9))]
    d.prism(ORIGIN, X, Z, section, 1.99, matte, 0.0 if level else 0.008, brushed, concave=True)
    # Camera-facing lamp and its shallow guard are visible even when the wing is retracted.
    d.mark((-0.254, 0, 0.026), Y, Z, 0.544, 0.013, lens)
    for s in (-1, 1):
        with d.at(ORIGIN, flip(s)):
            outline = [(-0.267, -0.027), (-0.21, -0.054), (0.017, -0.046),
                       (0.087, -0.021), (0.088, 0.032), (0.028, 0.071),
                       (-0.198, 0.119), (-0.262, 0.098)]
            if level == 2:
                outline = [outline[i] for i in (0, 2, 4, 6)]
            d.prism((0., 0.997, 0.), X, Z, outline, 0.034, clay if level else rust,
                    0. if level else 0.006, sparks)
            # Shoulder stripe follows the slope of the coated surface.
            slope = (0.05, 0.010/0.233, 0.021/0.304)[level]
            with d.at((-0.011, 0., 0.0222 + 0.070*slope), rot_y(degrees(atan(slope)))):
                d.mark((0., 0.843, 0.), Y, X, 0.231, 0.129, saffron)
            if level == 2:
                continue
            d.mark((-0.2544, 0.746, 0.034), Y, Z, 0.291, 0.012, saffron)
            if level == 1:
                d.mark((-0.074, 1.0155, 0.021), X, Z, 0.284, 0.071, matte)
                continue
            d.plate((0., 1.0148, 0.), X, Z, [(-0.241, 0.083), (-0.213, -0.031),
                    (0.031, -0.021), (0.069, 0.019), (0.027, 0.054), (-0.193, 0.099)], graph)
            d.buckle((-0.216, 1.016, 0.038), Y, 0.013, nickel)
            d.buckle((0.044, 1.016, 0.011), Y, 0.013, nickel)
            d.logo((-0.095, 0.978, 0.037), NX, Z, 0.064, composite)
            d.rod((-0.251, 0.725, 0.043), (-0.251, 0.979, 0.043), 0.008, brushed, 7)
            for i in range(4):
                d.mark((-0.2544, 0.406+i*0.052, 0.028), Y, Z, 0.029, 0.012, lens)
            for i in (-1, 1):
                y = 0.611+0.092*i
                d.rod((0., y-0.031, 0.), (0., y+0.031, 0.), 0.043, iron, 10, 0.005, alloy)
                d.buckle((0., y+i*0.031, 0.), scale(Y, i), 0.021, nickel)
            d.rod((-0.232, 0.411, 0.04), (-0.232, 0.725, 0.04), 0.005, clay, 6)
            # Service plates and pressure slots on the underside face the
            # chase camera as the airfoil leans into the slipstream.
            with d.at((-0.1195, 0., -0.014), rot_y(10.55)):
                for j, y in enumerate((0.199, 0.487, 0.789)):
                    span = (0.271, 0.219, 0.315)[j]
                    d.mark((0., y, 0.), X, Y, 0.123, span, graph, 0.018)
                    for i in (-1, 1):
                        d.mark((i*0.024, y, -0.0012), X, Y, 0.023, span-0.058, black, 0.008)
                        d.mark((i*0.024, y, -0.0026), X, Y, 0.006, span-0.081, brushed)
                        d.buckle((0., y+i*(span*0.5-0.014), -0.0011), (0., 0., -1.), 0.009, iron)
                d.mark((0., 0.594, -0.0013), X, Y, 0.105, 0.017, clay)
                d.mark((0., 0.963, 0.), X, Y, 0.129, 0.022, saffron)
    if level == 0:
        d.mark((-0.119, 0, 0.033), Y, X, 0.819, 0.117, matte, 0.032)
        d.label((-0.116, 0, 0.0345), Y, X, "JACKAL 47", 0.081, ink, width=0.75, spacing=0.212, slant=0.127)
        for i in (-1, 1):
            d.label((-0.096, 1.0155*i, 0.028), scale(X, i), Z, "47", 0.079, ink, width=0.688, slant=0.174)
            d.mark((-0.117, 0.475*i, 0.032), Y, X, 0.043, 0.114, saffron)
            d.mark((-0.117, 0.442*i, 0.032), Y, X, 0.009, 0.114, matte)
        Rescue.chips(d, 44)
    return d


def hinge(level):
    """Fixed MANTA transom forgings. Bearings at each outboard corner."""
    d = Dock(level)
    for s in (-1, 1):
        with d.at((MANTA[0], s*MANTA[1], MANTA[2]), flip(s)):
            if level == 2:
                d.box((0.073, -0.035, 0.035), (0.201, 0.383, 0.113), kelp)
                continue
            d.box((0.122, -0.029, 0.048), (0.091, 0.407, 0.139), teal, 0. if level else 0.018, haze)
            pivots = [(0.136, -0.016), (0.141, 0.125), (0.084, 0.111), (-0.008, 0.042),
                      (-0.029, 0.018), (-0.029, -0.017), (0.007, -0.029)]
            d.rod((0., -0.175, 0.), (0., 0.179, 0.), 0.021, iron, 6 if level else 10)
            for i in (-1, 1):
                y = i*0.148
                d.prism((0., y, 0.), X, Z, pivots, 0.036, kelp, 0. if level else 0.006, salt)
                if level:
                    continue
                d.rod((0., y-0.017, 0.), (0., y+0.017, 0.), 0.036, alloy, 10)
                d.buckle((0., i*0.177, 0.), scale(Y, i), 0.022, brass)
                d.mark((0.086, i*0.167, 0.046), scale(X, i), Z, 0.061, 0.043, coral, 0.013)
                d.buckle((0.081, i*0.168, 0.046), scale(Y, i), 0.013, nickel)
            if not level:
                d.box((0.132, 0.021, 0.11), (0.109, 0.211, 0.05), seal, 0.008, brushed)
                d.rod((0.068, 0.125, 0.073), (0.068, -0.125, 0.073), 0.016, nickel, 8)
                for i in (-1, 1):
                    d.buckle((0.114, i*0.073, 0.135), Z, 0.015, haze)
                d.mark((0.149, 0.015, 0.136), Y, X, 0.068, 0.022, coral)
    return d


def tab(level):
    """Differential marine trim with a turned-up shoe and welded side plates."""
    d = Dock(level)
    profile = [(-0.516, -0.007), (-0.478, -0.024), (-0.103, -0.031), (-0.043, -0.023),
               (-0.045, 0.017), (-0.115, 0.024), (-0.444, 0.014), (-0.51, 0.019)]
    if level:
        profile = [profile[i] for i in ((0, 2, 3, 5, 7) if level == 1 else (0, 2, 4, 7))]
    d.prism(ORIGIN, X, Z, profile, 0.214, teal, 0. if level else 0.006, salt, concave=True)
    if level == 2:
        d.box((-0.018, 0., 0.), (0.119, 0.227, 0.045), iron)
    else:
        d.rod((0., -0.125, 0.), (0., 0.125, 0.), 0.033, haze, 7 if level else 12, 0. if level else 0.007, nickel)
        for i in (-1, 1):
            d.box((-0.058, i*0.065, 0.), (0.139, 0.037, 0.046), iron, 0. if level else 0.008, steel)
    for s in (-1, 1):
        outline = [(-0.526, 0.017), (-0.499, -0.015), (-0.337, -0.029), (-0.134, -0.029),
                   (-0.092, -0.009), (-0.091, 0.031), (-0.159, 0.074), (-0.356, 0.185),
                   (-0.449, 0.208), (-0.493, 0.186)]
        if level:
            outline = [outline[i] for i in ((0, 1, 3, 5, 8, 9) if level == 1 else (0, 3, 5, 8))]
        d.prism((0., s*0.107, 0.), X, Z, outline, 0.031, salt, 0. if level else 0.005, haze)
        facing = scale(X, s)
        if level == 2:
            continue
        d.plate((0., s*0.1234, 0.), facing, Z, [(s*x, z) for x, z in
                ((-0.513, 0.016), (-0.276, 0.004), (-0.232, 0.101), (-0.43, 0.191), (-0.48, 0.174))], kelp)
        d.plate((0., s*0.1234, 0.), facing, Z, [(s*x, z) for x, z in
                ((-0.249, 0.002), (-0.204, -0.001), (-0.166, 0.067), (-0.212, 0.092))], coral)
        if level:
            continue
        d.label((-0.379, s*0.1245, 0.091), facing, Z, "09", 0.091, salt, width=0.72, spacing=0.18, slant=0.155)
        d.logo((-0.385, s*0.0904, 0.094), scale(X, -s), Z, 0.08, tide)
        for a in (-0.479, -0.294, -0.127):
            d.buckle((a, s*0.1245, 0.012), scale(Y, s), 0.012, brushed)
        d.rod((-0.451, s*0.107, 0.195), (-0.354, s*0.107, 0.171), 0.016, coral, 8)
        d.rod((-0.104, s*0.064, 0.019), (-0.326, s*0.064, 0.022), 0.013, nickel, 7)
        d.rod((-0.418, s*0.077, 0.021), (-0.32, s*0.105, 0.127), 0.009, haze, 6)
    if level:
        d.mark((-0.517, 0., 0.005), Y, Z, 0.173, 0.019, running)
    if level == 0:
        d.box((-0.513, 0., 0.005), (0.009, 0.182, 0.023), shadow)
        d.mark((-0.5184, 0., 0.005), Y, Z, 0.174, 0.015, running)
        with d.at((-0.235, 0., 0.022), rot_y(-1.741)):
            d.mark(ORIGIN, Y, X, 0.084, 0.192, kelp, 0.018)
            for i in range(-2, 3):
                d.mark((i*0.035, 0., 0.0011), Y, X, 0.054, 0.011, tide if i < 2 else coral)
        Rescue.chips(d, 18)
    return d


def duct(level):
    """Eight bearing carriages seated in KITE's two annular lift ducts."""
    d = Dock(level)
    for side in (-1, 1):
        for axle in (-1, 1):
            for i in (-1, 1):
                with d.at((axle*KITE[0], side*KITE[1], KITE[2]), flip(i)):
                    crown = 1.278
                    if level == 2:
                        d.box((0., 1.251, 0.142), (0.123, 0.156, 0.392), iron0)
                        continue
                    outline = [(-0.049, -0.035), (0.049, -0.035), (0.097, 0.251),
                               (0.079, 0.338), (-0.079, 0.338), (-0.097, 0.251)]
                    if level:
                        outline = [outline[t] for t in (0, 1, 3, 4)]
                    d.prism((0., crown, 0.), X, Z, outline, 0.104, basalt,
                            0. if level else 0.011, iron)
                    d.rod((0., 1.168, 0.), (0., 1.356, 0.), 0.052, frame, 5 if level else 9)
                    if level:
                        continue
                    d.rod((0., 1.195, 0.), (0., 1.227, 0.), 0.073, gold, 8)
                    d.rod((0., 1.323, 0.), (0., 1.348, 0.), 0.069, taxi, 9)
                    d.buckle((0., 1.356, 0.), Y, 0.034, brushed)
                    d.plate((0., 1.331, 0.), X, Z,
                            [(-0.028, 0.091), (0.028, 0.091), (0.062, 0.211), (-0.062, 0.211)], taxi)
                    d.mark((0., 1.331, 0.247), X, Z, 0.133, 0.025, ceramic)
                    d.mark((0., 1.332, 0.145), X, Z, 0.041, 0.025, carbon)
                    d.mark((0., 1.224, 0.137), NX, Z, 0.067, 0.086, iron0)
                    d.mark((0., 1.223, 0.137), NX, Z, 0.046, 0.047, cooler)
                    d.mark((0., 1.284, -0.054), X, Y, 0.041, 0.071, running)
    return d


def vane(level):
    """One through-spindle thrust deflector, repeated twice under each lift fan."""
    d = Dock(level)
    foil = [(-0.011, -0.185), (0.011, -0.185), (0.034, -0.046), (0.035, 0.018),
            (0.023, 0.072), (0., 0.09), (-0.023, 0.072), (-0.035, 0.018), (-0.034, -0.046)]
    if level:
        foil = [foil[i] for i in ((0, 1, 3, 5, 7) if level == 1 else (0, 1, 4, 6))]
    d.prism(ORIGIN, X, Z, foil, 2.376, iron0, 0. if level else 0.008, alloy)
    d.mark((0., 0., -0.1861), X, Y, 0.019, 1.792, cooler)
    for side in (-1, 1):
        with d.at(ORIGIN, flip(side)):
            d.mark((0., 1.042, -0.1861), X, Y, 0.019, 0.232, taxi)
            for i in (-1, 1):
                # Camber from the thickest chord to the trailing edge.
                slope = (0.023/0.139, 0.024/0.203, 0.012/0.257)[level]
                with d.at(((0.0123+0.0695*slope)*i, 0., -0.1155), rot_y(degrees(atan(slope))*i)):
                    d.mark((0., 1.03, 0.), scale(Y, -i), Z, 0.244, 0.134, taxi)
                    if level == 2:
                        continue
                    d.mark((0., 0.855, 0.), scale(Y, -i), Z, 0.061, 0.134, ceramic)
                    d.mark((0., 0.381, -0.039), scale(Y, -i), Z, 0.68, 0.038, carbon)
                    if level:
                        continue
                    d.mark((0., 0.381, 0.013), scale(Y, -i), Z, 0.672, 0.045, frame)
                    d.mark((0.001*i, 0.383, 0.013), scale(Y, -i), Z, 0.613, 0.017, running)
                    d.logo((0.0011*i, 1.041, 0.), scale(Y, -i), Z, 0.085, basalt)
                    for n in range(3):
                        d.mark((0., 0.749+n*0.021, 0.), scale(Y, -i), Z, 0.01, 0.134, gold)
                d.mark((0.0361*i, 0.987, -0.006), scale(Y, -i), Z, 0.333, 0.037, carbon)
                d.mark((0.0374*i, 0.987, -0.006), scale(Y, -i), Z, 0.252, 0.016, plasma)
            if level == 0:
                d.rod((0., 1.141, 0.), (0., 1.185, 0.), 0.069, iron, 9, 0.007, brushed)
                d.rod((0., 0.781, 0.), (0., 0.799, 0.), 0.045, steel, 8)
    if level == 0:
        Rescue.chips(d, 18)
    return d


def export(name, d, samples):
    bake = Bake(d, samples, strength=0.678)
    def grade(a):
        bake(a)
        x, y, z = a[:, :3].T
        painted = ((a[:, 11] == 4.) | (a[:, 11] == 0.)) & (a[:, 10] < 0.01)
        grain = 0.023*np.sin(29.*x + 31.7*y - 17.3*z) + 0.021*np.cos(87.*x - 91.*y + 116.18*z)
        a[:, 12:] *= 1.0 + (painted * grain)[:, None]
    d.save("fleet_"+name, ao=0, grade=grade, preview=True)


def run(argv):
    models = dict(zip(RIG, (link, wing, hinge, tab, duct, vane)))
    samples = int(argv[0]) if argv else 72
    for name in argv[1:] or RIG:
        for level in range(3):
            export(asset(name, level), models[name](level), samples)


if __name__ == "__main__":
    run(sys.argv[sys.argv.index("--")+1:])
