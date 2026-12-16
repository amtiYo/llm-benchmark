"""Kestrel 03 · offshore lift wing. Cargo compartment and freefall apron."""

import os
import sys
from math import atan2, cos, pi, sin, sqrt, tau

from ark_forward import gallery, gallery_lighting
from drydock import (
    NX,
    NY,
    NZ,
    ORIGIN,
    Dock,
    P,
    X,
    Y,
    Z,
    add,
    alloy,
    amber,
    black,
    bone,
    bright,
    canvas,
    caution,
    centroid,
    coord,
    corner_rect,
    go,
    graph,
    ink,
    iron,
    led,
    light,
    mint,
    move,
    ochre,
    orange,
    petrol,
    red,
    rot_x,
    rot_y,
    rubber,
    scale,
    seal,
    shadow,
    steel,
    stop,
    sub,
    teal,
    unit,
)

wall = P("68767a", 0.51, 0.45, tex=4)
rib = P("475960", 0.48, 0.57, tex=4)
strut = P("8e999b", 0.41, 0.63, tex=4)
panel = P("647170", 0.64, 0.17, tex=4)
deck = P("515d61", 0.58, 0.44, tex=4)
web = P("b4471e", 0.77, 0.04, tex=3, freq=3)
webedge = P("d96026", 0.71, 0.09, tex=3, freq=3)
grip = P("3e4543", 0.78, 0.09, tex=7)
nylon = P("4f5956", 0.81, 0.06, tex=3, freq=2)
dull = P("a77d42", 0.58, 0.27, tex=4)
rampmetal = P("667174", 0.52, 0.42, tex=4)
reflector = light("ff4918", 2.4)
hatch = P("345156", 0.45, 0.32, tex=4)
runner = P("272f32", 0.69, 0.2, tex=4)
cased = P("45565a", 0.45, 0.28)
foil = P("a5ada6", 0.38, 0.66, tex=4)
lilac = light("91d6ff", 3.3)


def side(s):
    return (X, scale(Y, s), Z)


def step(a, b, t):
    return a + (b - a) * t


def prop(d, p, w, h, material, cut=0.03):
    """A floating-face trim pad on a side wall facing inboard."""
    d.mark(p, NX, Z, w, h, material, cut)


def drain(d, x, y, rad):
    """Flush cup and restrained D ring, looking up."""
    d.lathe(
        (x, y, 0.006),
        Z,
        [(0, rad), (0.004, rad), (0.009, rad * 0.78), (0.009, rad * 0.63), (0.003, rad * 0.59)],
        alloy,
        10,
        [iron, steel, graph, shadow],
        (None, black),
    )
    d.rod((x - 0.034, y, 0.014), (x + 0.034, y, 0.014), 0.009, strut, 5, caps=False)
    d.hose(
        [
            (x - 0.024, y, 0.019),
            (x - 0.024, y + 0.014, 0.019),
            (x - 0.016, y + 0.03, 0.019),
            (x + 0.017, y + 0.03, 0.019),
            (x + 0.024, y + 0.014, 0.019),
            (x + 0.024, y, 0.019),
        ],
        0.006,
        steel,
        4,
        False,
    )


def deckpart(d, length, ramp, high):
    # Local +X is up the apron towards the cockpit. Origin on the walking surface.
    n = 5 if ramp else 8
    dx = length / n
    d.box((0, 0, -0.139), (length, 5.25, 0.214), shadow, 0.022, iron, omit=(-3,))
    for i in range(n):
        xx = -0.5 * length + (i + 0.5) * dx
        for sign in (-1, 1):
            with d.at((xx, 0, 0), side(sign)):
                for j, (ya, yb) in enumerate(((0.007, 0.905), (0.99, 1.48), (1.6, 2.13), (2.245, 2.59))):
                    base = deck if j < 2 else wall
                    mat = base.shade(d.rng.uniform(0.91, 1.065))
                    d.box((0, (ya + yb) / 2, -0.019), (dx - 0.012, yb - ya, 0.038), mat, 0.005, strut, omit=(-3,))
                    d.mark((0, (ya + yb) / 2, 0.002), X, NY, dx - 0.056, yb - ya - 0.047, mat.shade(0.94), 0.045)
                    if high:
                        for oy in (ya + 0.04, yb - 0.04):
                            for ox in (-0.43, 0.43):
                                d.mark((ox * dx, oy, 0.005), X, NY, 0.021, 0.021, iron, 0.006)
                for k, yy in enumerate((0.93, 1.54, 2.19)):
                    d.box((0, yy, -0.024), (dx - 0.012, 0.067, 0.033), runner, 0.004, iron, omit=(-3,))
                    for s in (-1, 1):
                        d.mark((0, yy + s * 0.036, 0.002), X, NY, dx - 0.016, 0.008, steel)
                    slots = 12 if high else 6
                    for j in range(slots):
                        x = (j - (slots - 1) * 0.5) * dx / slots
                        if high:
                            d.rod(
                                (x, yy - 0.029, -0.006),
                                (x, yy + 0.029, -0.006),
                                0.012,
                                iron if j % 3 else alloy,
                                5,
                                caps=False,
                            )
                        else:
                            d.mark((x, yy, 0.001), X, NY, 0.032, 0.05, iron)
                # Fragile anti-skid material on painted tread lanes
                for yy, ww in ((0.49, 0.192), (0.725, 0.138), (1.155, 0.18), (1.833, 0.16)):
                    d.mark((0, yy, 0.005), X, NY, dx - 0.063, ww, grip.shade(d.rng.uniform(0.82, 1.02)), 0.019)
                    for k in range(10 if high else 3):
                        x = (k - (9 if high else 2) * 0.5) * dx / (11 if high else 4)
                        d.mark((x, yy, 0.0062), X, NY, 0.012 if high else 0.039, ww - 0.015, runner)
                d.mark((0, 0.857, 0.005), X, NY, dx - 0.014, 0.045, ochre)
                if i % 2 == 0:
                    d.mark((0, 1.361, 0.005), X, NY, dx - 0.09, 0.026, bone)
                    if high:
                        for k in range(6):
                            d.mark((((k - 2.5) * 0.084), 1.39, 0.005), X, NY, 0.018, 0.028, bone)
                if high:
                    drain(d, 0, 2.025, 0.073)
                    if i % 2 == 0:
                        drain(d, 0, 0.176, 0.065)
                # Deck-edge containment and recessed seafoam runway markers.
                d.box((0, 2.405, 0.058), (dx - 0.011, 0.255, 0.144), graph, 0.015, iron, omit=(-3,))
                d.box((0, 2.377, 0.129), (dx - 0.054, 0.127, 0.018), seal, 0.004, alloy, omit=(-3,))
                if high:
                    d.box((0, 2.348, 0.141), (dx - 0.115, 0.039, 0.015), mint, 0.003, go, omit=(-3,))
                    d.mark((0, 2.432, 0.139), X, NY, dx - 0.135, 0.013, steel)
                    for j in (-1, 1):
                        d.buckle((dx * 0.397 * j, 2.449, 0.134), Z, 0.018, strut)
                    # Inboard amber rail and small flush latch
                    d.mark((0, 2.274, 0.064), NX, Z, dx - 0.09, 0.028, ochre)
                    d.mark((0.23, 2.274, 0.06), NX, Z, 0.04, 0.075, black)
                else:
                    d.mark((0, 2.353, 0.14), X, NY, dx - 0.125, 0.054, alloy)
    # Bow-tie runway index paint
    if ramp:
        for i in range(3):
            xx = length * (i * 0.188 - 0.234)
            for s in (-1, 1):
                u = unit((0.46, 0.89 * s, 0))
                v = (u[1], -u[0], 0)
                color0 = (bone, amber, amber)[i]
                d.mark((xx, 0.343 * s, 0.009), u, v, 0.682, 0.096, color0, 0.012)
                if high:
                    # Worn flakes remain static on painted panels
                    for k in range(16):
                        x = d.rng.uniform(-0.292, 0.292)
                        y = d.rng.uniform(-0.043, 0.043)
                        d.mark(
                            coord((xx, 0.343 * s, 0.011), u, x, v, y),
                            u,
                            v,
                            d.rng.uniform(0.009, 0.051),
                            d.rng.uniform(0.002, 0.012),
                            deck,
                            0.001,
                        )
        apron = -length * 0.5
        d.box((apron + 0.063, 0, 0.012), (0.136, 4.52, 0.046), alloy, 0.009, steel)
        for i in range(24):
            yy = -2.19 + 0.184 * i
            d.plate(
                (apron + 0.08, yy, 0.039),
                X,
                NY,
                [(-0.05, -0.089), (0.05, -0.059), (0.05, 0.024), (-0.05, -0.006)],
                ochre,
            )
        for s in (-1, 1):
            with d.at(ORIGIN, side(s)):
                d.box((apron + 0.31, 1.805, 0.009), (0.405, 0.397, 0.034), rib, 0.009, strut)
                # Recessed ramp-end traction slip plate
                for y in (1.676, 1.805, 1.933):
                    d.mark((apron + 0.31, y, 0.029), X, NY, 0.353, 0.054, iron, 0.012)
                for x in (-1.14, 1.1):
                    d.box((x, 2.535, 0.163), (0.48, 0.16, 0.245), iron, 0.028, alloy)
                    d.mark((x, 2.452, 0.205), NX, Z, 0.29, 0.051, amber, 0.014)
                d.box((apron + 0.04, 2.392, 0.18), (0.132, 0.292, 0.28), graph, 0.018, steel)
                d.box((apron - 0.026, 2.39, 0.198), (0.025, 0.183, 0.068), stop, 0.008, red)
        if high:
            d.label((apron + 0.322, 0, 0.01), NY, NX, "KEEP CLEAR", 0.103, ink, width=0.6)
    else:
        d.label((-2.08, 0, 0.012), NY, NX, "LINE 03", 0.158, bone, width=0.52)
        d.mark((1.68, 0, 0.008), NY, NX, 1.76, 0.054, amber)


def floor_pan(d, high=True):
    hinge = -2.39
    lip = -5.6
    dz = 1.69
    length = sqrt((hinge - lip) ** 2 + dz**2)
    with d.at(((hinge + lip) * 0.5, 0, -dz * 0.5), rot_y(-atan2(dz, hinge - lip) * 180 / pi)):
        deckpart(d, length, True, high)
    with d.at(((hinge + 4.49) * 0.5, 0, 0)):
        deckpart(d, 4.49 - hinge, False, False)
    for s in (-1, 1):
        with d.at(ORIGIN, side(s)):
            for y in (0.16, 0.5, 0.885, 1.26, 1.65, 2.067, 2.356):
                d.rod((hinge, y - 0.141, -0.024), (hinge, y + 0.141, -0.024), 0.049, steel, 8)
                d.rod((hinge, y - 0.076, -0.024), (hinge, y + 0.076, -0.024), 0.056, iron, 8)
            # Folding apron stays and ram cylinders. Triangular anchor brackets.
            anchor = (-3.866, 2.24, 1.475)
            lug = (-5.142, 2.365, -1.172)
            axis = unit(sub(lug, anchor))
            for q in (anchor, lug):
                d.rod(move(q, Y, -0.123), move(q, Y, 0.115), 0.125, rib, 12, 0.019, alloy)
                d.rod(move(q, Y, -0.14), move(q, Y, -0.116), 0.071, bright, 10)
                d.rod(move(q, Y, -0.15), move(q, Y, -0.14), 0.036, iron, 6)
            d.prism(
                (-5.1, 2.373, -1.184),
                X,
                Z,
                [(-0.212, -0.241), (0.231, -0.053), (0.152, 0.026), (0.082, 0.083), (-0.083, 0.081)],
                0.107,
                steel,
                0.016,
            )
            d.rod(anchor, lug, 0.053, bright, 14)
            d.rod(move(anchor, axis, 0.063), move(anchor, axis, 1.12), 0.094, iron, 16, 0.014, steel)
            for j in (0, 0.128, 0.932, 1.029):
                d.rod(
                    move(anchor, axis, 0.066 + j),
                    move(anchor, axis, 0.136 + j),
                    0.102,
                    steel if j > 0.5 else rib,
                    12,
                    0.006,
                    bright,
                )
            for off in (0.29, 0.388, 0.485):
                d.rod(
                    move(anchor, axis, off), move(anchor, axis, off + 0.049), 0.0955, ochre if off < 0.4 else orange, 14
                )
            d.hose(
                [
                    (-3.88, 2.375, 1.69),
                    (-4.05, 2.38, 1.57),
                    (-4.2, 2.39, 1.392),
                    (-4.511, 2.45, 0.741),
                    (-4.567, 2.475, 0.475),
                    (-4.55, 2.465, 0.413),
                    (-4.48, 2.415, 0.397),
                ],
                0.027,
                seal,
                7,
            )
            d.hose(
                [
                    (-3.91, 2.47, 1.74),
                    (-4.13, 2.505, 1.49),
                    (-4.598, 2.495, 0.624),
                    (-4.6, 2.475, 0.46),
                    (-4.52, 2.383, 0.393),
                ],
                0.017,
                red,
                6,
            )
            # Hanging woven hand-grips next to the pneumatic housings
            d.rod((-3.83, 2.347, 0.143), (-3.83, 2.347, 1.74), 0.053, graph, 10)
            d.rod((-3.83, 2.347, 0.257), (-3.83, 2.347, 1.184), 0.055, amber, 10)
            for z in (0.202, 1.27):
                d.rod((-3.83, 2.347, z), (-3.83, 2.669, z), 0.065, iron, 8)
                d.box((-3.83, 2.57, z), (0.224, 0.105, 0.17), rib, 0.023, steel)


def ceiling(d):
    # Roof skin, concealed channels and folded diagonal shoulder sections.
    d.box((0.22, 0, 3.813), (8.68, 3.67, 0.192), graph, 0.025, iron)
    for s in (-1, 1):
        with d.at(ORIGIN, side(s)):
            d.bar((-4.03, 1.8, 3.737), (4.5, 1.8, 3.737), 0.26, 0.272, iron, 0.015, edge=alloy)
            hullside(d, s)
            d.box((0.257, 2.715, 0.197), (8.503, 0.298, 0.69), graph, 0.025, alloy)
            for j in range(9):
                x = -3.55 + j * 0.949
                d.box(
                    (x, 0.602, 3.711),
                    (0.927, 1.172, 0.108),
                    panel.shade(d.rng.uniform(0.9, 1.15)),
                    0.023,
                    rib,
                    omit=(3,),
                )
                with d.at((x, 2.232, 3.217), rot_x(-48)):
                    d.box(ORIGIN, (0.956, 1.433, 0.112), wall.shade(d.rng.uniform(0.89, 1.07)), 0.008, alloy, omit=(3,))
                    d.box((0, 0.036, -0.068), (0.765, 0.921, 0.064), panel, 0.023, rib, omit=(3,))
                    for off in (-0.293, 0.293):
                        d.box((off, -0.033, -0.109), (0.025, 1.14, 0.032), iron, 0.005)
                # Upper recessed airflow diffuser row
                d.box((x, 1.082, 3.558), (0.77, 0.327, 0.138), iron, 0.012, strut)
                d.mark((x, 1.086, 3.486), X, Y, 0.68, 0.244, shadow, 0.015)
                for k in range(8):
                    d.mark((x + (k - 3.5) * 0.078, 1.083, 3.482), X, Y, 0.034, 0.218, rib)
                if j % 2 == 1 or j == 0:
                    d.box((x, 0.658, 3.49), (0.73, 0.184, 0.146), graph, 0.014, alloy)
                    d.box((x, 0.659, 3.407), (0.642, 0.106, 0.026), led, 0.008, strut)
                    for off in (-0.16, 0.16):
                        d.mark((x + off, 0.658, 3.393), X, Y, 0.02, 0.17, iron)
            # Longitudinal pipe banks with contrast coupling bands
            for y, z, r, mat in (
                (0.2, 3.514, 0.067, rib),
                (0.402, 3.598, 0.049, steel),
                (1.402, 3.457, 0.093, graph),
                (1.575, 3.436, 0.048, strut),
                (2.222, 2.932, 0.057, seal),
                (2.302, 2.864, 0.036, orange),
            ):
                d.rod((-4.034, y, z), (4.48, y, z), r, mat, 9)
                for x in (-3.81, -2.61, -1.47, 0.21, 1.84, 3.64):
                    d.rod((x - 0.045, y, z), (x + 0.039, y, z), r + 0.019, steel if mat != steel else iron, 8)
            for x in (-3.92, -2.366, -0.842, 0.676, 2.196, 3.704):
                d.bar((x, 1.467, 3.421), (x, 2.535, 2.46), 0.139, 0.145, rib, 0.018, edge=strut)
                d.box((x, 0.783, 3.361), (0.153, 1.624, 0.135), rib, 0.017, strut)
                d.bar((x, 2.5, 0.146), (x, 2.5, 2.524), 0.174, 0.159, rib, 0.018, edge=alloy)
                d.box((x, 2.471, 2.413), (0.227, 0.187, 0.219), iron, 0.018, strut)
            # Fore roof panel and a short routed amber emergency wire loom.
            d.box((4.36, 1.08, 3.235), (0.228, 2.27, 0.521), rib, 0.024)
            for i in (-1, 1):
                d.hose(
                    [
                        (-3.912, 2.41 + i * 0.03, 2.417),
                        (-3.667, 2.32 + i * 0.03, 2.582),
                        (-3.474, 2.286 + i * 0.03, 2.715),
                        (-3.194, 2.168 + i * 0.03, 2.772),
                        (-2.893, 2.172 + i * 0.03, 2.858),
                        (-2.555, 2.281 + i * 0.03, 2.806),
                        (-2.412, 2.382 + i * 0.03, 2.722),
                    ],
                    0.023,
                    seal if i == 1 else webedge,
                    6,
                )
    d.box((0.294, 0, 3.341), (8.434, 0.223, 0.177), graph, 0.018, strut)
    for x in (-3.81, -2.64, -0.8, 1.11, 2.96, 4.1):
        d.box((x, 0, 3.228), (0.156, 0.26, 0.092), steel, 0.012, iron)
        d.mark((x, 0, 3.177), X, Y, 0.089, 0.224, orange)


def frame(d):
    """Clamshell door overhang and launch arch. Deliberate 16:9 silhouette."""
    d.box((-4.74, 0, 3.342), (1.644, 3.62, 0.302), graph, 0.039, strut)
    for s in (-1, 1):
        with d.at(ORIGIN, side(s)):
            # Flared overhead door wing, faceted inner lining
            d.prism(
                (-4.762, 0, 0),
                Y,
                Z,
                [(1.64, 3.212), (1.85, 3.501), (2.979, 2.696), (2.727, 2.407)],
                1.566,
                rib,
                0.012,
                alloy,
            )
            d.box((-4.721, 0.873, 3.169), (1.463, 1.685, 0.145), wall, 0.011, alloy)
            for j in range(4):
                x = -5.321 + j * 0.357
                d.box((x, 0.861, 3.079), (0.313, 1.467, 0.061), rib, 0.016, strut)
                d.mark((x, 0.866, 3.047), X, Y, 0.245, 1.3, graph, 0.053)
                for y in (0.381, 0.722, 1.054, 1.365):
                    d.mark((x, y, 3.045), X, Y, 0.189, 0.026, iron)
            for x in (-5.49, -4.876, -4.119):
                d.bar((x, 1.555, 3.043), (x, 2.74, 2.199), 0.122, 0.202, graph, 0.018, edge=alloy)
                d.box((x, 0.776, 3.058), (0.124, 1.638, 0.157), graph, 0.019, alloy)
                d.box((x, 2.582, 2.427), (0.165, 0.291, 0.259), rib, 0.023, strut)
            for y in (0.223, 1.483, 2.009, 2.443):
                z = 3.012 if y < 1.6 else 3.005 - (y - 1.6) * 0.72
                d.rod((-5.55, y, z), (-4.042, y, z), 0.038, steel, 8)
                d.rod((-4.243, y, z), (-4.032, y, z), 0.049, steel, 8)
                d.box((-4.086, y, z + 0.08), (0.153, 0.111, 0.274), rib, 0.017, alloy)
            # Perimeter light rails, alternating amber warning line
            d.box((-5.466, 0.95, 2.965), (0.137, 1.146, 0.119), iron, 0.014, strut)
            for i in range(5):
                d.box((-5.442, 0.553 + i * 0.202, 2.9), (0.089, 0.146, 0.039), caution, 0.007, orange)
            d.bar((-5.27, 1.786, 2.797), (-5.27, 2.362, 2.387), 0.164, 0.137, seal, 0.013)
            d.bar((-5.27, 1.797, 2.713), (-5.27, 2.288, 2.369), 0.09, 0.053, led, 0.008)
            # Angled side impact braces
            for k, (a, b) in enumerate(
                (((-5.523, 2.719, 2.254), (-3.901, 2.505, 1.554)), ((-4.991, 2.571, 2.327), (-4.013, 2.42, 1.784)))
            ):
                d.bar(a, b, 0.119, 0.133, rib if k == 0 else iron, 0.015, edge=steel)
                d.rod(move(a, NY, 0.068), move(b, NY, 0.068), 0.021, amber if k == 0 else graph, 6)
            d.rod((-5.41, 2.829, 2.311), (-5.41, 2.615, 2.311), 0.152, strut, 14, 0.019, steel)
            # Main jamb: thick stepped portal with asymmetric safety graphic
            d.box((-4.034, 2.541, 1.234), (0.277, 0.433, 2.65), rib, 0.044, alloy)
            d.box((-3.939, 2.416, 1.388), (0.167, 0.284, 2.291), iron, 0.023, steel)
            d.box((-4.128, 2.333, 1.436), (0.098, 0.154, 2.023), rubber, 0.015, graph)
            d.box((-3.829, 2.479, 0.655), (0.283, 0.462, 1.239), graph, 0.041, alloy)
            d.box((-3.887, 2.313, 2.136), (0.219, 0.238, 0.832), rib, 0.027, strut)
            d.box((-4.11, 2.231, 2.224), (0.103, 0.111, 0.781), graph, 0.018, iron)
            d.prism(
                (-3.934, 0, 0),
                Y,
                Z,
                [(1.577, 3.096), (1.899, 3.429), (2.692, 2.73), (2.263, 2.374)],
                0.376,
                rib,
                0.025,
                strut,
            )
            d.bar((-3.724, 1.568, 3.114), (-3.724, 2.321, 2.408), 0.131, 0.144, strut, 0.015, edge=bright)
            d.bar((-3.682, 1.655, 3.035), (-3.682, 2.254, 2.469), 0.134, 0.039, graph, 0.007)
            # Vertical grab fixture with red slit lens
            d.box((-3.81, 2.232, 2.1), (0.215, 0.204, 0.782), shadow, 0.036, alloy)
            d.box((-3.803, 2.121, 2.13), (0.136, 0.033, 0.585), red, 0.009, orange)
            for k in range(4):
                d.box((-3.78, 2.095, 1.917 + k * 0.144), (0.105, 0.029, 0.112), stop, 0.008, reflector)
            d.box((-3.718, 2.107, 2.135), (0.048, 0.051, 0.749), iron, 0.007, strut)
            d.box((-3.876, 2.107, 2.135), (0.049, 0.051, 0.749), iron, 0.007, strut)
            # Low amber hazard barcode, rung and black scuff pads
            d.box((-3.673, 2.422, 0.655), (0.055, 0.34, 1.086), wall, 0.019, steel)
            for k in range(6):
                d.plate(
                    (-3.641, 2.4, 0.251 + k * 0.146),
                    NY,
                    Z,
                    [(-0.102, -0.05), (0.111, 0.026), (0.111, 0.088), (-0.102, 0.015)],
                    ochre,
                )
            d.hose(
                [
                    (-3.638, 2.364, 0.277),
                    (-3.546, 2.286, 0.294),
                    (-3.501, 2.247, 0.367),
                    (-3.501, 2.247, 1.23),
                    (-3.567, 2.297, 1.333),
                    (-3.659, 2.37, 1.386),
                ],
                0.03,
                amber,
                8,
            )
            for z in (0.466, 0.51, 1.066, 1.11):
                d.rod((-3.501, 2.247, z), (-3.501, 2.247, z + 0.024), 0.034, seal, 8)
            # Outboard rails visible beyond ramp struts
            d.box((-4.276, 2.604, 1.542), (0.38, 0.343, 0.37), graph, 0.033, alloy)
            d.rod((-4.324, 2.759, 1.554), (-4.324, 2.361, 1.554), 0.155, steel, 12, 0.012, iron)
            d.buckle((-4.324, 2.36, 1.554), NY, 0.08, graph, 8)
            d.bar((-4.298, 2.588, 1.492), (-4.121, 2.586, 0.164), 0.182, 0.147, iron, 0.022, edge=strut)
    # Cantilevered information display. Blank optical margins keep text clear.
    d.box((-5.436, 0, 2.88), (0.197, 2.019, 0.399), graph, 0.039, strut)
    d.box((-5.329, 0, 2.87), (0.034, 1.917, 0.326), shadow, 0.013, alloy)
    d.mark((-5.306, 0, 2.867), NY, Z, 1.839, 0.275, black, 0.019)
    d.label((-5.302, 0, 2.871), NY, Z, "DROP READY", 0.161, light("77ffc6", 3.35), width=0.59, spacing=0.174)
    for s in (-1, 1):
        with d.at(ORIGIN, side(s)):
            for i in range(2):
                d.plate(
                    (-5.303, 0.754, 2.775 + i * 0.096),
                    NY,
                    Z,
                    [(-0.092, 0.075), (0, 0), (0.092, 0.075), (0.092, 0.121), (0, 0.049), (-0.092, 0.121)],
                    go,
                    True,
                )
            d.rod((-5.395, 0.863, 3.184), (-5.395, 0.863, 2.972), 0.057, steel, 8)
            d.buckle((-5.308, 0.923, 2.74), X, 0.017, steel)
            d.buckle((-5.308, 0.923, 3.002), X, 0.017, steel)
    d.box((-4.669, 0, 3.032), (1.39, 0.196, 0.083), iron, 0.015, steel)
    for z in (3.006, 3.027):
        d.rod((-5.32, 0, z), (-4.065, 0, z), 0.019, seal, 6)


def hullside(d, s):
    # Pressure wall with fully open ports. Beaded rings have rubber inner seals.
    d.box((0.223, 2.802, 0.815), (8.542, 0.21, 0.756), wall, 0.012, graph)
    d.box((0.223, 2.801, 2.501), (8.543, 0.218, 0.647), wall, 0.013, graph)
    d.box((4.111, 2.792, 1.699), (0.778, 0.222, 1.061), wall, 0.009, rib)
    for i in range(5):
        x = -3.13 + 1.516 * i
        w = 0.535 if i == 0 else 0.379
        zc = 1.712
        h = 0.334 if i == 0 else 0.283
        if i in (0, 2, 4):
            # A ribbed exterior rim surrounding the port
            outer = corner_rect(0.759, 0.53, 0.001)
            for pair in (
                (outer, corner_rect(w, h, 0.115), 2.709, 2.69, panel),
                (corner_rect(w, h, 0.115), corner_rect(w - 0.044, h - 0.044, 0.101), 2.689, 2.646, steel),
                (
                    corner_rect(w - 0.044, h - 0.044, 0.101),
                    corner_rect(w - 0.062, h - 0.062, 0.081),
                    2.646,
                    2.638,
                    shadow,
                ),
                (
                    corner_rect(w - 0.062, h - 0.062, 0.081),
                    corner_rect(w - 0.058, h - 0.058, 0.081),
                    2.639,
                    2.925,
                    iron,
                ),
                (
                    corner_rect(w - 0.058, h - 0.058, 0.081),
                    corner_rect(w - 0.041, h - 0.041, 0.094),
                    2.922,
                    2.963,
                    strut,
                ),
            ):
                a, b, y1, y2, mat = pair
                for j in range(len(a)):
                    ps = [(x + u, y, zc + v) for (u, v), y in ((a[j - 1], y1), (a[j], y1), (b[j], y2), (b[j - 1], y2))]
                    d.face(ps, mat, add(NY, sub((x, y1, zc), centroid(ps))))
            for k in (-1, 1):
                d.box((x + k * (w + 0.085), 2.661, zc), (0.069, 0.09, h * 2 + 0.145), rib, 0.012, alloy)
                for iz in (-1, 1):
                    d.buckle((x + k * (w + 0.085), 2.609, zc + iz * h * 0.95), NY, 0.021, steel)
                d.box((x, 2.619, zc + k * (h + 0.085)), (w * 1.72, 0.121, 0.064), graph, 0.011, strut)
            d.box((x, 2.56, zc + h + 0.077), (w * 1.54, 0.032, 0.024), lilac, 0.003, iron)
        else:
            d.box((x, 2.79, 1.69), (1.528, 0.215, 1.098), wall, 0.015, plate_edge)
            d.prism((x, 2.644, 1.716), X, Z, corner_rect(0.619, 0.449, 0.094), 0.088, panel, 0.016, alloy)
            for j in range(4):
                d.box(
                    (x + (j - 1.5) * 0.298, 2.602, 1.816),
                    (0.281, 0.071, 0.582),
                    canvas.shade(d.rng.uniform(0.86, 1.05)),
                    0.023,
                    nylon,
                )
                d.box((x + (j - 1.5) * 0.298, 2.563, 2.087), (0.214, 0.014, 0.028), iron)
            d.mark((x, 2.56, 1.475), NX, Z, 0.621, 0.038, amber)
        d.box((x, 2.65, 0.824), (1.361, 0.13, 0.711), hatch, 0.016, rib)
        for k in (-1, 1):
            d.box((x + 0.323 * k, 2.56, 0.84), (0.586, 0.051, 0.568), panel, 0.023, strut)
            d.mark((x + 0.323 * k, 2.532, 0.991), NX, Z, 0.39, 0.066, seal, 0.028)
            d.mark((x + 0.323 * k, 2.527, 0.988), NX, Z, 0.28, 0.018, steel)
    if s > 0:
        d.label((-1.62, 2.549, 1.49), NX, Z, "OXYGEN", 0.068, ink)
        d.label((1.395, 2.549, 1.49), NX, Z, "LIFE VEST", 0.068, ink)
    # Stiffened skin below the aft cargo sill. Closes the shallow triangular gap.
    d.prism(
        (0, 2.766, 0),
        X,
        Z,
        [(-4.116, -1.227), (-2.082, -0.261), (-2.058, 0.362), (-4.093, 0.372)],
        0.168,
        graph,
        0.021,
        steel,
    )
    d.prism(
        (0, 2.567, 0),
        X,
        Z,
        [(-4.148, -1.015), (-2.32, -0.213), (-2.328, 0.157), (-4.097, 0.157)],
        0.104,
        iron,
        0.015,
        strut,
    )
    for j in range(3):
        d.bar(
            (-4.076, 2.481, -0.811 + j * 0.154),
            (-2.363, 2.481, -0.123 + j * 0.115),
            0.075,
            0.062,
            rib,
            0.01,
            edge=strut,
        )


plate_edge = strut


def cabin_gear(d):
    # Two distinct stations flanking the exit portal. Painted datum, embossed dials,
    # phase-ring lock, woven pull cord and deck utility hatch.
    for s in (-1, 1):
        with d.at(ORIGIN, side(s)):
            d.box((-3.079, 2.532, 0.125), (1.342, 0.227, 0.674), graph, 0.033, alloy)
            d.box((-3.104, 2.442, 0.118), (1.078, 0.096, 0.419), rib, 0.019, strut)
            d.mark((-3.119, 2.39, 0.153), NX, Z, 0.779, 0.23, shadow, 0.037)
            for i in range(10):
                d.box((-3.47 + i * 0.079, 2.369, 0.153), (0.029, 0.059, 0.203), alloy, 0.007, iron)
            d.bar((-3.67, 2.406, 0.374), (-2.44, 2.406, 0.374), 0.103, 0.14, iron, 0.014, edge=strut)
            d.box((-3.087, 2.512, 1.229), (1.183, 0.214, 0.131), graph, 0.017, alloy)
            d.rod((-3.694, 2.391, 1.221), (-2.518, 2.391, 1.221), 0.043, steel, 10)
            for x in (-3.504, -2.636):
                d.rod((x, 2.528, 1.221), (x, 2.397, 1.221), 0.055, alloy, 9)
            # Wrap side of aperture with ribbed pressure hose and lock hardware
            for y, zz, r, mat in ((2.363, 2.305, 0.047, seal), (2.444, 2.398, 0.028, ochre)):
                d.hose(
                    [
                        (-3.917, y - 0.041, 2.37),
                        (-3.796, y + 0.026, 2.469),
                        (-3.602, y + 0.095, 2.441),
                        (-3.396, y + 0.111, zz + 0.036),
                        (-2.773, y + 0.146, zz),
                        (-2.599, y + 0.127, 2.403),
                        (-2.461, y + 0.086, 2.466),
                    ],
                    r,
                    mat,
                    8,
                )
            # Utility light over portholes
            d.box((-3.039, 2.445, 2.195), (1.064, 0.239, 0.151), iron, 0.021, strut)
            d.box((-3.039, 2.386, 2.118), (0.905, 0.078, 0.031), lilac, 0.007, alloy)
            d.box((-3.039, 2.32, 2.198), (0.937, 0.031, 0.056), seal, 0.006, strut)
            for k in range(12):
                d.mark((-3.484 + k * 0.079, 2.303, 2.198), NX, Z, 0.031, 0.042, iron)
            for x in (-3.491, -2.609):
                d.buckle((x, 2.3, 2.18), NY, 0.02, steel)
                d.box((x, 2.342, 2.255), (0.039, 0.197, 0.028), steel)
            d.box((-3.762, 2.307, 1.733), (0.161, 0.221, 0.109), graph, 0.009, strut)
            for k in range(2):
                d.buckle((-3.791 + k * 0.062, 2.187, 1.733), NY, 0.019, strut)
            # Aperture grab handle, painted backing and rubber anti-chafe slip rings
            d.rod((-3.725, 2.222, 1.772), (-3.725, 2.222, 2.392), 0.024, rib, 7)
            for zz in (1.818, 2.232):
                d.box((-3.692, 2.219, zz), (0.144, 0.079, 0.049), iron, 0.008, strut)
            # Slotted interlock stencil and latch assemblage
            d.box((-3.653, 2.437, 1.521), (0.184, 0.164, 0.349), rib, 0.024, alloy)
            d.mark((-3.559, 2.43, 1.531), NY, Z, 0.089, 0.215, black, 0.023)
            for j in range(3):
                d.mark((-3.556, 2.43, 1.485 + j * 0.051), NY, Z, 0.06, 0.021, caution)
            # Striped anti-slip sill with dirt shields
            d.prism(
                (0, 2.28, 0),
                X,
                Z,
                [(-3.794, -0.72), (-2.336, 0.016), (-2.328, 0.093), (-3.796, -0.606)],
                0.051,
                graph,
                0.009,
                strut,
            )
            d.bar((-3.794, 2.249, -0.647), (-2.339, 2.249, 0.063), 0.043, 0.061, ochre, 0.006, edge=alloy)
            d.box((-3.608, 2.382, 2.449), (0.099, 0.205, 0.226), graph, 0.014, alloy)
            # Distinct station equipment rather than an exactly mirrored cabin
            if s == 1:
                d.box((-3.171, 2.478, 0.846), (0.842, 0.285, 0.682), hatch, 0.041, steel)
                d.box((-3.191, 2.335, 0.83), (0.78, 0.087, 0.558), panel, 0.023, alloy)
                d.box((-3.212, 2.275, 0.853), (0.632, 0.067, 0.432), teal, 0.024, strut)
                d.mark((-3.215, 2.236, 0.876), NX, Z, 0.553, 0.355, petrol, 0.027)
                d.label((-3.215, 2.232, 0.877), NX, Z, "03", 0.272, ink, width=0.652)
                d.mark((-3.204, 2.235, 0.596), NX, Z, 0.434, 0.046, black)
                for j in range(7):
                    d.mark((-3.387 + j * 0.061, 2.231, 0.596), NX, Z, 0.031, 0.022, steel)
                for x in (-3.487, -2.949):
                    for z in (0.706, 1.028):
                        d.buckle((x, 2.234, z), NY, 0.019, steel)
                d.box((-2.64, 2.415, 0.881), (0.165, 0.291, 0.572), iron, 0.022, alloy)
                for j in range(3):
                    d.rod(
                        (-2.643, 2.293, 0.707 + j * 0.178),
                        (-2.643, 2.251, 0.707 + j * 0.178),
                        0.064,
                        seal,
                        10,
                        0.007,
                        strut,
                    )
                    d.rod(
                        (-2.643, 2.251, 0.707 + j * 0.178),
                        (-2.643, 2.224, 0.707 + j * 0.178),
                        0.042,
                        [red, amber, go][j],
                        10,
                        0.005,
                    )
            else:
                d.box((-3.133, 2.494, 0.848), (0.821, 0.319, 0.658), graph, 0.047, strut)
                d.box((-3.126, 2.315, 0.828), (0.707, 0.183, 0.517), orange.shade(0.87), 0.054, webedge)
                d.box((-3.141, 2.217, 0.871), (0.56, 0.061, 0.282), web, 0.018, webedge)
                d.mark((-3.13, 2.181, 0.87), NX, Z, 0.482, 0.207, red, 0.017)
                d.mark((-3.13, 2.176, 0.87), NX, Z, 0.059, 0.164, ink)
                d.mark((-3.13, 2.173, 0.87), NX, Z, 0.158, 0.057, ink)
                for x in (-3.414, -2.843):
                    d.box((x, 2.181, 0.835), (0.078, 0.031, 0.436), nylon, 0.007, rubber)
                    d.box((x, 2.164, 0.768), (0.092, 0.044, 0.089), steel, 0.008, alloy)
                    d.mark((x, 2.138, 0.781), NX, Z, 0.067, 0.044, black)
                    d.box((x, 2.256, 0.59), (0.078, 0.178, 0.035), nylon, 0.006)
                d.box((-3.227, 2.341, 0.519), (0.421, 0.154, 0.073), rib, 0.009, steel)
                d.rod((-2.646, 2.36, 0.511), (-2.646, 2.36, 1.113), 0.091, red, 12, 0.019, orange)
                for z in (0.644, 0.982):
                    d.rod((-2.646, 2.36, z), (-2.646, 2.36, z + 0.036), 0.103, iron, 12)
                d.hose(
                    [(-2.643, 2.348, 1.093), (-2.643, 2.348, 1.179), (-2.769, 2.405, 1.217), (-2.848, 2.441, 1.187)],
                    0.019,
                    seal,
                    6,
                )
            # Open rib structure where side skin meets roof.
            for x in (-3.642, -2.664):
                d.box((x, 2.491, 2.421), (0.064, 0.196, 0.32), iron, 0.008, strut)
                for z in (2.357, 2.487):
                    d.buckle((x, 2.388, z), NY, 0.02, steel)


def jumpsuit_seat(d, x, fold=False):
    # Retractable crew station. Exposed steel frame and fabric pads.
    d.box((x, 2.369, 1.001), (0.54, 0.155, 1.121), graph, 0.027, iron)
    d.box((x, 2.255, 0.854), (0.492, 0.164, 0.79), nylon, 0.054, canvas)
    d.box((x, 2.237, 1.394), (0.444, 0.17, 0.262), canvas, 0.049, nylon)
    d.box((x, 2.157, 1.4), (0.351, 0.047, 0.177), nylon, 0.014)
    for k in (-1, 1):
        d.rod((x + k * 0.263, 2.265, 0.393), (x + k * 0.263, 2.265, 1.503), 0.031, rib, 7)
        d.rod((x + k * 0.263, 2.274, 1.462), (x + k * 0.263, 2.606, 1.535), 0.031, strut, 7)
        d.rod((x + k * 0.263, 2.266, 0.436), (x + k * 0.263, 2.571, 0.316), 0.036, steel, 7)
        # Restrained shoulder straps, sag and twist created by independent segments
        a = (x + 0.135 * k, 2.123, 1.266)
        b = (x + 0.179 * k, 2.064, 1.018)
        c = (x + 0.068 * k, 2.087, 0.717)
        e = (x + 0.051 * k, 2.063, 0.622)
        for p, q in ((a, b), (b, c), (c, e)):
            d.bar(p, q, 0.064, 0.019, web, 0.003, up=Y, edge=webedge)
        d.box((x + 0.119 * k, 2.067, 0.842), (0.113, 0.041, 0.093), alloy, 0.009, strut)
        d.mark((x + 0.119 * k, 2.044, 0.843), NX, Z, 0.077, 0.037, black)
        for z in (0.511, 1.332):
            d.buckle((x + 0.247 * k, 2.19, z), NY, 0.026, steel, 6)
    d.box((x, 2.117, 0.636), (0.156, 0.18, 0.121), iron, 0.013, strut)
    d.mark((x, 2.025, 0.637), NX, Z, 0.1, 0.047, red)
    if fold:
        d.box((x, 2.019, 0.756), (0.538, 0.123, 0.493), nylon, 0.036, canvas)
        d.box((x, 1.962, 0.752), (0.452, 0.048, 0.369), graph, 0.018, alloy)
        d.mark((x, 1.931, 0.749), NX, Z, 0.333, 0.269, runner, 0.023)
        d.mark((x, 1.927, 0.834), NX, Z, 0.245, 0.031, ochre)
        for k in range(3):
            d.mark((x, 1.927, 0.662 + k * 0.045), NX, Z, 0.185, 0.018, rib)
    else:
        d.box((x, 2.051, 0.419), (0.517, 0.561, 0.087), rib, 0.019, strut)
        d.box((x, 2.028, 0.493), (0.499, 0.516, 0.123), canvas, 0.039, nylon)
        for k in (-1, 1):
            d.rod((x + k * 0.213, 1.86, 0.383), (x + k * 0.213, 2.362, 0.12), 0.028, alloy, 7)
            d.rod((x + k * 0.213, 2.151, 0.214), (x + k * 0.213, 2.384, 0.088), 0.037, graph, 7)


def forewall(d):
    # Stacked filter banks beside the open entry to the forward crew passage.
    d.box((4.56, 0, 3.178), (0.253, 5.301, 1.012), wall, 0.015, rib)
    d.box((4.224, 0, 2.922), (0.189, 2.041, 0.374), graph, 0.025, alloy)
    d.mark((4.122, 0, 2.921), Y, Z, 1.891, 0.262, shadow, 0.038)
    d.label((4.118, 0, 2.918), Y, Z, "KESTREL 03", 0.155, lilac, width=0.58, spacing=0.17)
    for s in (-1, 1):
        with d.at(ORIGIN, side(s)):
            d.box((4.56, 1.965, 1.284), (0.253, 1.372, 2.786), wall, 0.015, rib)
            for y in (1.271, 2.252):
                d.box((4.306, y, 1.557), (0.281, 0.126, 3.004), graph, 0.021, alloy)
                d.rod((4.153, y, 0.264), (4.153, y, 2.782), 0.035, strut, 8)
            d.box((4.28, 1.78, 0.872), (0.338, 0.82, 1.421), rib, 0.042, alloy)
            for j in range(3):
                z = 0.439 + j * 0.421
                d.box((4.084, 1.776, z), (0.101, 0.733, 0.365), panel, 0.028, strut)
                d.mark((4.027, 1.764, z), Y, Z, 0.528, 0.21, graph, 0.038)
                for i in range(4):
                    d.mark((4.024, 1.765, z - 0.069 + i * 0.048), Y, Z, 0.446, 0.016, alloy)
                d.mark((4.021, 1.492, z + 0.089), Y, Z, 0.052, 0.044, go if j == 2 else caution)
            d.box((4.267, 1.774, 2.057), (0.316, 0.801, 0.794), iron, 0.027, steel)
            d.mark((4.101, 1.774, 2.11), Y, Z, 0.682, 0.539, shadow, 0.025)
            for j in range(2):
                d.rod((4.096, 1.616 + j * 0.323, 2.196), (4.064, 1.616 + j * 0.323, 2.196), 0.111, strut, 14)
                d.rod((4.063, 1.616 + j * 0.323, 2.196), (4.051, 1.616 + j * 0.323, 2.196), 0.089, black, 14)
                d.bar(
                    (4.044, 1.596 + j * 0.323, 2.162), (4.044, 1.666 + j * 0.323, 2.243), 0.014, 0.016, go, 0.002, up=X
                )
            for j in range(8):
                d.mark((4.096, 1.526 + j * 0.07, 1.932), Y, Z, 0.049, 0.044, (go, caution, go, shadow)[j % 4])
            d.box((4.148, 1.772, 2.687), (0.189, 0.72, 0.127), iron, 0.022, alloy)
            d.mark((4.047, 1.772, 2.682), Y, Z, 0.588, 0.074, led, 0.017)


def hardcase(d, p, size, mat, high=True):
    w, b, h = size
    x, y, z = p
    d.box((x, y, z + h * 0.5), (w, b, h), mat, 0.042, graph)
    d.box((x, y, z + h * 0.809), (w + 0.019, b + 0.016, h * 0.184), mat.shade(1.12), 0.019, iron)
    d.box((x, y, z + h * 0.71), (w + 0.022, b + 0.019, 0.025), rubber, 0.006, seal)
    if high:
        for i in (-1, 1):
            for j in (-1, 1):
                d.box(
                    (x + i * (w * 0.5 - 0.064), y + j * (b * 0.5 - 0.066), z + h * 0.501),
                    (0.169, 0.171, h + 0.033),
                    graph,
                    0.021,
                    rib,
                )
            d.box((x + w * 0.324 * i, y - b * 0.5 - 0.016, z + h * 0.746), (0.079, 0.081, 0.144), strut, 0.013, iron)
        d.mark((x, y - b * 0.5 - 0.008, z + h * 0.416), NX, Z, w * 0.41, h * 0.32, iron, 0.019)
        d.logo((x, y - b * 0.5 - 0.012, z + h * 0.412), NX, Z, h * 0.206, bone)
    for j in range(3):
        d.box((x + w * 0.245 * (j - 1), y, z + h * 0.987), (0.092, b * 0.838, 0.057), mat.shade(0.875), 0.012, iron)


def cargo(d):
    # Strapped cases, hazard can, retractable crew seating and flexible line stowage
    for s in (-1, 1):
        with d.at(ORIGIN, side(s)):
            for i in range(4):
                jumpsuit_seat(d, -1.932 + i * 0.717, (i + s) % 3 == 0)
            d.rod((-2.289, 2.077, 2.508), (0.717, 2.077, 2.508), 0.037, strut, 8)
            for i in range(4):
                x = -1.945 + i * 0.727
                d.rod((x, 2.454, 2.55), (x, 2.077, 2.506), 0.029, rib, 7)
                dr = 0.022 * d.rng.uniform(-1, 1)
                d.hose(
                    [
                        (x, 2.088, 2.531),
                        (x + 0.018, 2.014, 2.506),
                        (x + 0.026, 2.0 + dr, 2.299),
                        (x + 0.076, 2.031 + dr, 2.184),
                        (x + 0.122, 2.091 + dr, 2.19),
                        (x + 0.138, 2.126, 2.304),
                        (x + 0.139, 2.142, 2.478),
                        (x + 0.117, 2.106, 2.544),
                    ],
                    0.017,
                    web,
                    6,
                )
                d.rod((x + 0.042, 2.007 + dr, 2.206), (x + 0.119, 2.087 + dr, 2.198), 0.028, graph, 6)
            for j in (1, 2):
                d.rod((0.838, 2.56, 1.032 + j * 0.438), (3.616, 2.56, 1.032 + j * 0.438), 0.039, steel, 7)
            d.box((2.161, 1.922, 0.142), (2.429, 1.313, 0.205), graph, 0.025, alloy)
            for i in range(2):
                x = 1.606 + i * 1.132
                h = 0.594 + (i + 0.5 * s) * 0.065
                hardcase(d, (x, 1.928, 0.268), (0.971, 1.038, h), teal if i == 0 else panel)
                hardcase(d, (x, 1.939, 0.29 + h), (0.938, 1.011, 0.473), olive if i == 0 else ochre.shade(0.783), False)
                for k in (-1, 1):
                    xx = x + 0.235 * k
                    top = 0.815 + h
                    d.bar((xx, 1.311, 0.171), (xx, 1.362, top), 0.071, 0.024, web, 0.004, up=Y, edge=webedge)
                    d.bar((xx, 1.357, top), (xx, 2.446, top), 0.071, 0.024, web, 0.004, up=Z)
                    d.box((xx, 1.338, 0.693), (0.117, 0.079, 0.196), steel, 0.015, iron)
                    d.mark((xx, 1.296, 0.698), NX, Z, 0.074, 0.115, black)
                    d.mark((xx, 1.29, 0.692), NX, Z, 0.064, 0.067, amber)
            # Loose oxygen loop hose restrained against the ceiling
            xs = [0.96, 1.044, 1.496, 1.986, 2.459, 2.954, 3.47]
            for j in (-1, 1):
                pts = [(x, 2.186 + j * 0.026, 2.4 - 0.273 * sin(pi * (x - 0.85) / 2.75)) for x in xs]
                d.hose(pts, 0.027, seal if j == -1 else orange, 6)
            d.box((3.661, 1.877, 0.491), (0.39, 0.604, 0.753), petrol, 0.029, iron)
            for y in (1.681, 2.076):
                d.rod((3.653, y, 0.864), (3.653, y, 1.632), 0.137, red.shade(0.91), 10, 0.049, orange)
                d.rod((3.653, y, 1.623), (3.653, y, 1.711), 0.041, steel, 8)
                for z in (1.038, 1.436):
                    d.rod((3.653, y, z), (3.653, y, z + 0.037), 0.15, iron, 10)


olive = P("737460", 0.57, 0.22, tex=4)


def abrasions(d, p, u, v, w, h, count, base, priority=0.49):
    """The short random flakes collect near outer painted edges."""
    for k in range(count):
        x = d.rng.uniform(-w, w)
        y = d.rng.uniform(-h, h)
        if d.rng.random() < priority:
            y = (1 if y >= 0 else -1) * h * d.rng.uniform(0.91, 1)
        if d.rng.random() < priority * 0.5:
            x = (1 if x >= 0 else -1) * w * d.rng.uniform(0.964, 1)
        p0 = coord(p, u, x, v, y)
        length = d.rng.uniform(0.004, 0.016) if k % 5 else d.rng.uniform(0.015, 0.043)
        ht = d.rng.uniform(0.0018, 0.004)
        poly = [(-length, -ht), (length * 0.5, -ht * 0.65), (length, 0.001), (-length * 0.48, ht * 0.41)]
        d.plate(p0, u, v, poly, base.shade(d.rng.uniform(0.72, 1.08)))


def weather(d):
    # Consumable markings: broken edge paint, safety warnings, stamped rim hardware.
    for s in (-1, 1):
        with d.at(ORIGIN, side(s)):
            # Strip rails, holding clips and cap bolts on upright actuator
            a = (-3.866, 2.24, 1.475)
            b = (-5.142, 2.365, -1.172)
            axis = unit(sub(b, a))
            for z, rad, mat in (
                (0.143, 0.109, steel),
                (0.551, 0.099, alloy),
                (0.583, 0.1, graph),
                (0.862, 0.102, steel),
                (1.151, 0.083, rib),
                (1.194, 0.076, seal),
                (1.235, 0.068, strut),
            ):
                d.rod(move(a, axis, z), move(a, axis, z + 0.031), rad, mat, 12, 0.003)
            d.rod(move(b, axis, -0.107), move(b, axis, -0.303), 0.082, rib, 12, 0.011, steel)
            d.rod(move(b, axis, -0.284), move(b, axis, -0.312), 0.091, steel, 12, 0.003)
            d.rod(move(b, axis, -0.155), move(b, axis, -0.229), 0.085, orange, 12, 0.004)
            for x in (-5.548, -4.566, -4.037):
                for i in range(7):
                    y = 0.365 + i * 0.214
                    zz = 3.011 if x == -4.566 else 2.98
                    if x == -4.566:
                        zz = 3.108
                    d.buckle((x, y, zz), NZ, 0.017, steel if i % 2 else iron, 6)
            d.box((-3.829, 2.173, 1.705), (0.241, 0.128, 0.039), graph, 0.009, strut)
            d.box((-3.784, 2.169, 1.64), (0.18, 0.117, 0.086), steel, 0.009, iron)
            for x in (-3.848, -3.744):
                d.buckle((x, 2.109, 1.64), NY, 0.021, iron, 6)
            # Hidden spring locks, concentric pivot and frame stops.
            d.rod((-3.866, 2.113, 1.475), (-3.866, 2.089, 1.475), 0.09, alloy, 16, 0.003)
            d.rod((-3.866, 2.089, 1.475), (-3.866, 2.067, 1.475), 0.065, graph, 12, 0.004, strut)
            d.rod((-3.866, 2.067, 1.475), (-3.866, 2.051, 1.475), 0.042, steel, 6, 0.004, bright)
            for k in range(6):
                a0 = tau * k / 6
                d.buckle((-3.866 + 0.103 * cos(a0), 2.112, 1.475 + 0.103 * sin(a0)), NY, 0.011, strut, 6)
            # Circumferential lock rings on safety hand rail
            for z in (0.394, 0.785, 1.164):
                d.rod((-3.501, 2.247, z), (-3.501, 2.247, z + 0.023), 0.036, alloy, 8, 0.002)
            # Slotted press-up caps on lower kick plate.
            for x in (-3.59, -3.4, -3.08, -2.64):
                for z in (-0.033, 0.317):
                    d.buckle((x, 2.383, z), NY, 0.017, strut, 6)
            d.mark((-3.168, 2.389, 0.311), NX, Z, 0.411, 0.036, rib)
            for j in range(7):
                d.mark((-3.322 + j * 0.051, 2.385, 0.31), NX, Z, 0.028, 0.017, strut)
            # Eyelet sensor below the hazard strip.
            d.box((-3.587, 2.372, -0.189), (0.336, 0.163, 0.161), alloy, 0.013, iron)
            d.mark((-3.588, 2.287, -0.193), NX, Z, 0.244, 0.092, shadow, 0.03)
            for k in range(4):
                d.mark((-3.672 + k * 0.056, 2.282, -0.191), NX, Z, 0.036, 0.052, caution, 0.004)
            # Outboard housing, hard chrome stop plate and inset orange wear bar.
            x = -4.246
            d.box((x, 2.587, 0.634), (0.146, 0.246, 1.325), rib, 0.017, strut)
            for j in range(7):
                z = 0.112 + j * 0.177
                d.box((x, 2.461, z), (0.124, 0.064, 0.109), graph, 0.009, iron)
                d.mark((x, 2.425, z), NX, Z, 0.076, 0.065, ochre if j % 2 else alloy, 0.008)
            # Raised embossed notices flanking the corner light.
            d.box((-3.57, 2.435, 1.722), (0.103, 0.14, 0.12), graph, 0.012, strut)
            d.buckle((-3.514, 2.425, 1.715), X, 0.039, steel)
            for x in (-3.676, -3.366, -3.046, -2.746):
                for z in (1.305, 2.074):
                    d.buckle((x, 2.556, z), NY, 0.016, steel, 6)
            # Safety band around the lateral window sill.
            for j in range(8):
                x = -3.445 + j * 0.084
                d.rod((x, 2.39, 1.221), (x + 0.043, 2.39, 1.221), 0.0455, amber if j % 3 else graph, 8)
            # Port frame abrasion and equipment marks
            abrasions(d, (-3.111, 2.383, 0.315), NX, Z, 0.463, 0.012, 21, steel)
            if s == 1:
                abrasions(d, (-3.214, 2.228, 0.88), NX, Z, 0.247, 0.155, 28, alloy)
                abrasions(d, (-3.291, 2.227, 0.888), NX, Z, 0.078, 0.115, 19, panel)
                d.mark((-3.08, 2.321, 1.119), NX, Z, 0.336, 0.032, black)
                for j in range(5):
                    d.mark((-3.235 + j * 0.071, 2.317, 1.119), NX, Z, 0.047, 0.015, ochre.shade(0.87))
            else:
                abrasions(d, (-3.133, 2.173, 0.863), NX, Z, 0.206, 0.085, 18, webedge)
                # Cross-weave stitch ticks along strapping
                for x in (-3.414, -2.843):
                    for z in (0.873, 0.917, 0.962, 1.007):
                        d.mark((x, 2.163, z), NX, Z, 0.051, 0.003, canvas)
                    d.buckle((x, 2.143, 0.741), NY, 0.009, alloy, 6)
            abrasions(d, (-3.797, 2.106, 2.14), NX, Z, 0.081, 0.303, 11, strut)
            for x in (-3.479, -3.203, -2.801):
                d.buckle((x, 2.303, 2.135), NY, 0.012, strut, 6)
        # Non-reflected industrial labels
        r = NX if s == 1 else X
        d.label((-3.091, 2.382 * s, 0.31), r, Z, "SERVICE", 0.035, ink, width=0.55)
        d.label((-3.093, 2.353 * s, 0.386), r, Z, "OA-17", 0.033, bone, width=0.52)
        d.label((-3.137, 2.16 * s, 0.701), r, Z, "AID", 0.048, ink, width=0.6) if s == -1 else None
        # Small caution wedges sit against the rib adjacent to the red light.
        u = (0, -0.726 * s, 0.687)
        if s == -1:
            u = scale(u, -1)
        d.label((-3.608, 1.964 * s, 2.767), u, scale((0, 0.687, 0.726 * s), s), "LIFT", 0.049, ink, width=0.56)
    d.mark((-5.294, 0, 2.721), NY, Z, 0.531, 0.017, steel)
    for i in range(4):
        for s in (-1, 1):
            d.mark((-5.293, s * (0.317 + i * 0.055), 2.721), NY, Z, 0.029, 0.017, alloy)


def cabin(lod=0):
    d = Dock(lod)
    for builder in (floor_pan, ceiling, frame, cabin_gear, forewall, cargo, weather, gallery):
        builder(d)
        if os.getenv("FLEET_COST"):
            print(f"{builder.__name__}: {len(d.f)}")
    return d


if __name__ == "__main__":
    cabin().save(
        "fleet_cabin",
        int(sys.argv[1]) if len(sys.argv) > 1 else 64,
        ao_strength=0.66,
        preview="preview" in sys.argv,
        grade=gallery_lighting,
    )
