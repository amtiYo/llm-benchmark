"""SKYLINE. A four-seat electric cable car and twin-line transit terminal."""

import json
import os
import sys
from functools import partial
from math import cos, sin, tau

from drydock import (
    ART,
    NX,
    NY,
    NZ,
    ORIGIN,
    TMP,
    Dock,
    P,
    X,
    Y,
    Z,
    aligned,
    bright,
    corner_rect,
    graph,
    ink,
    iron,
    mid,
    rot_y,
    rot_z,
    rounded_rect,
    scale,
    seal,
    steel,
    sub,
)
from skyline_detail import (
    CableWorks,
    aqua,
    ash,
    badge,
    basalt,
    brushed,
    canvas,
    ceramic,
    coal,
    cold,
    coral,
    diagonal,
    frame,
    glazing,
    gray,
    grip,
    hot,
    inked,
    ivory,
    line,
    loden,
    noir,
    orange,
    patina,
    pearl,
    petrol,
    plate,
    putty,
    red,
    route,
    rubber,
    shell_sections,
    sweep,
    teal,
    trace,
    walk,
    warm,
    weather_chips,
    weave,
    yellow,
)
from skyline_stage import DETAIL, DISPLAY, digit

# Structural sill, traversed in section from the glass edge below the cabin
# around the skirt to the stainless retaining lip on the walking surface.
DECK = [
    (-0.082, 0.897, 0.797, 0.13, 0.416),
    (-0.214, 0.973, 0.869, 0.128, 0.428),
    (-0.277, 1.016, 0.931, 0.14, 0.451),
    (-0.277, 1.521, 1.124, 0.244, 0.629),
    (-0.229, 1.657, 1.221, 0.275, 0.673),
    (-0.151, 1.783, 1.308, 0.308, 0.691),
    (-0.118, 1.814, 1.326, 0.31, 0.697),
    (-0.064, 1.839, 1.359, 0.32, 0.704),
    (-0.018, 1.839, 1.359, 0.32, 0.704),
    (0.0, 1.812, 1.337, 0.307, 0.697),
    (0.0, 1.74, 1.281, 0.299, 0.681),
    (0.0, 1.019, 0.923, 0.168, 0.441),
    (0.015, 0.998, 0.901, 0.158, 0.437),
    (0.018, 0.946, 0.849, 0.143, 0.421),
    (0.003, 0.898, 0.798, 0.13, 0.416),
    (-0.011, 0.888, 0.788, 0.12, 0.416),
    (-0.082, 0.897, 0.797, 0.13, 0.416),
]
SKIRT = [
    coal,
    iron,
    basalt,
    ash,
    ceramic,
    plate,
    loden,
    petrol,
    steel,
    rubber,
    grip,
    brushed,
    plate,
    basalt,
    petrol,
    coal,
]

SIDE = [
    (-0.031, 1.811, 1.343, 0.321, 0.706),
    (0.066, 1.829, 1.353, 0.317, 0.704),
    (0.151, 1.834, 1.356, 0.316, 0.704),
    (0.196, 1.834, 1.356, 0.316, 0.704),
    (0.219, 1.834, 1.356, 0.316, 0.704),
    (0.685, 1.834, 1.356, 0.316, 0.704),
    (0.729, 1.831, 1.354, 0.313, 0.704),
    (0.767, 1.827, 1.35, 0.309, 0.704),
    (0.818, 1.817, 1.347, 0.299, 0.704),
    (0.846, 1.793, 1.324, 0.294, 0.704),
    (0.847, 1.736, 1.295, 0.282, 0.704),
    (0.822, 1.713, 1.289, 0.276, 0.704),
    (0.73, 1.693, 1.291, 0.269, 0.704),
    (0.167, 1.68, 1.296, 0.266, 0.704),
    (0.0, 1.672, 1.303, 0.251, 0.704),
]
LIVERY = [frame, orange, yellow, red, orange, hot, ivory, ceramic, ash, rubber, plate, frame, petrol, basalt]

ROOF = [
    (2.394, 1.446, 1.04, 0.261, 0.665),
    (2.331, 1.616, 1.197, 0.283, 0.682),
    (2.202, 1.678, 1.299, 0.282, 0.693),
    (2.303, 1.736, 1.321, 0.291, 0.697),
    (2.371, 1.792, 1.349, 0.303, 0.703),
    (2.417, 1.826, 1.36, 0.318, 0.709),
    (2.456, 1.817, 1.356, 0.311, 0.704),
    (2.518, 1.786, 1.333, 0.297, 0.699),
    (2.589, 1.69, 1.275, 0.28, 0.693),
    (2.63, 1.55, 1.15, 0.269, 0.619),
    (2.651, 1.295, 0.903, 0.23, 0.53),
]
TOP = [petrol, loden, brushed, ivory, orange, rubber, ceramic, ivory, ivory, ceramic]


def sampled(rows, mats, lod, cuts):
    keys = cuts[lod] if cuts[lod] else range(len(rows))
    return [rows[k] for k in keys], [mats[k] for k in keys[:-1]]


def floorpan(d):
    rows, mats = sampled(
        DECK,
        SKIRT,
        d.lod,
        [None, (0, 1, 2, 3, 5, 7, 9, 10, 11, 13, 14, 16), (0, 2, 3, 5, 7, 9, 11, 14, 16), (0, 3, 7, 9, 14, 16)],
    )
    sweep(d, shell_sections(rows, d.n, True), mats, True)
    if not d.near:
        return
    # The portal is open in the opaque mesh. A replaceable pane sits inside.
    for s in (-1, 1):
        d.mark((0.0, s * 0.876, 0.022), Y, X, 0.023, 1.49, cold, 0.008)
        d.mark((s * 0.967, 0.0, 0.022), Y, X, 1.21, 0.021, pearl, 0.007)
        d.mark((s * 1.142, 0.0, -0.288), NY, X, 1.751, 0.127, loden, 0.041)
        d.mark((0.0, s * 1.018, -0.287), NY, X, 0.129, 2.117, loden, 0.036)
        d.mark((0.0, s * 1.171, 0.004), Y, X, 0.197, 1.412, basalt, 0.051)
        d.mark((0.0, s * 1.316, 0.012), Y, X, 0.067, 1.378, yellow)
        d.box((0.0, s * 1.216, -0.084), (1.473, 0.251, 0.154), rubber, 0.019 if d.hero else 0)
        if not d.hero:
            continue
        for i in range(-5, 6):
            d.mark((i * 0.119, s * 1.176, 0.009), Y, X, 0.14, 0.037, bronze_grip, 0.016)
        for i in range(-4, 5):
            d.screw((s * 0.966, 0.147 * i, 0.018), Z, 0.0123, basalt)
            d.screw((0.163 * i, s * 0.879, 0.026), Z, 0.0095, plate)
        for i in (-1, 1):
            d.buckle((i * 0.743, s * 0.867, 0.021), Z, 0.014, titanium)
            d.rod((i * 1.254, s * 0.891, -0.313), (i * 1.254, s * 0.891, -0.243), 0.097, basalt, 8, 0.014, steel)
            d.mark((i * 1.254, s * 0.891, -0.318), NY, X, 0.114, 0.08, yellow, 0.018)
        d.rod((-1.164, s * 0.975, -0.298), (1.164, s * 0.975, -0.298), 0.043, titanium, 8)
        d.rod((s * 1.097, -0.692, -0.296), (s * 1.097, 0.692, -0.296), 0.041, titanium, 8)
        d.mark((s * 1.073, 0.0, 0.006), scale(Y, s), scale(X, s), 0.746, 0.085, rubber, 0.018)
        d.label((s * 1.073, 0.0, 0.012), scale(Y, s), scale(X, s), "VIEW PANEL", 0.041, ivory, width=0.617)
        diagonal(d, (0.0, s * 1.051, 0.004), Y, X, 0.058, 1.023, 1, brushed)


titanium = P("737b78", 0.431, 0.82, tex=4)
bronze_grip = P("77847f", 0.643, 0.52, tex=7, freq=3.0)


def end_shell(d):
    rows, mats = sampled(
        SIDE,
        LIVERY,
        d.lod,
        [None, (0, 1, 2, 4, 5, 7, 9, 10, 12, 14), (0, 1, 2, 4, 5, 7, 9, 12, 14), (0, 1, 5, 7, 9, 14)],
    )
    rings = shell_sections(rows, d.n, False)
    sweep(d, rings, mats)
    for i, axis in ((0, Y), (-1, NY)):
        d.face([ring[i] for ring in rings], frame, NX)
    if d.lod >= 3:
        return
    d.mark((1.84, 0.0, 0.449), NY, Z, 1.941, 0.334, red, 0.086)
    if d.near:
        d.mark((1.845, 0.0, 0.452), NY, Z, 1.837, 0.28, petrol, 0.069)
        d.label((1.854, -0.163, 0.445), NY, Z, "SKYLINE", 0.176, ivory, slant=0.12, width=0.715)
        badge(d, (1.855, 0.619, 0.461), NY, Z, 0.198, yellow)
    else:
        d.mark((1.853, 0.0, 0.451), NY, Z, 1.681, 0.196, ivory, 0.036)
    for s in (-1, 1):
        d.mark((1.088, s * 1.362, 0.416), scale(X, s), Z, 0.586, 0.26, coral, 0.047)
        d.mark((1.841, s * 0.875, 0.113), NY, Z, 0.278, 0.047, pearl, 0.017)
        if not d.near:
            continue
        d.label((1.074, s * 1.366, 0.424), scale(X, s), Z, "04", 0.204, ivory, width=0.707, slant=0.103)
        d.mark((1.358, s * 1.361, 0.421), scale(X, s), Z, 0.013, 0.412, red)
        d.mark((1.201, s * 1.362, 0.61), scale(X, s), Z, 0.251, 0.036, yellow, 0.016)
        d.box((1.457, s * 1.355, 0.184), (0.144, 0.034, 0.117), frame, 0.011 if d.hero else 0)
        d.screw((1.451, s * 1.375, 0.184), scale(Y, s), 0.043)
        if not d.hero:
            continue
        d.mark((1.838, s * 0.502, 0.657), NY, Z, 0.642, 0.012, hot)
        for i in range(6):
            d.screw((1.835, s * (0.168 + 0.159 * i), 0.239), X, 0.009, titanium)
        for x in (0.811, 1.443):
            for z in (0.145, 0.688):
                d.screw((x, s * 1.357, z), scale(Y, s), 0.013, plate)
        d.label((1.043, s * 1.369, 0.249), scale(X, s), Z, "CAPACITY", 0.032, ink, width=0.581)
        weather_chips(d, (1.103, s * 1.367, 0.754), scale(X, s), Z, 0.617, 0.041, 13, ash, 0.016)
    if d.hero:
        d.label((1.844, 0.0, 0.251), NY, Z, "PACIFIC RESEARCH TRANSIT", 0.027, red, width=0.671, spacing=0.274)
        weather_chips(d, (1.839, 0.0, 0.692), NY, Z, 1.846, 0.131, 21, red, 0.038)


def roof(d):
    rows, mats = sampled(ROOF, TOP, d.lod, [None, (0, 2, 3, 5, 6, 8, 10), (0, 2, 3, 5, 8, 10), (0, 2, 5, 10)])
    rings = shell_sections(rows, d.n, True)
    sweep(d, rings, mats, True)
    d.face(rings[0], ash, NZ)
    d.face(rings[-1], ceramic, Z)
    # Molded ventilation pack doubles as the load-bearing roof spine.
    k = 0.054 if d.hero else 0.0
    d.box((0, 0, 2.678), (2.754, 1.459, 0.161), frame, k, ash)
    d.box((0, 0, 2.791), (1.879, 0.811, 0.201), ivory, k, ceramic)
    if not d.near:
        return
    for s in (-1, 1):
        d.box((0.0, s * 0.801, 2.68), (2.657, 0.081, 0.131), brushed, 0.019 if d.hero else 0)
        d.mark((s * 0.997, 0.0, 2.762), Y, X, 1.184, 0.412, petrol, 0.067)
        d.mark((s * 0.656, 0.0, 2.895), Y, X, 0.611, 0.309, frame, 0.048)
        d.mark((s * 1.739, 0.0, 2.293), scale(Y, -s), Z, 1.71, 0.074, rubber)
        for k in (-1, 1):
            d.mark((s * 1.748, k * 0.701, 2.294), scale(Y, -s), Z, 0.221, 0.044, pearl, 0.011)
        if not d.hero:
            continue
        for i in range(7):
            d.mark((s * (0.969 + 0.044 * i), 0.0, 2.775), Y, X, 1.047, 0.018, gray)
        for i in range(5):
            d.mark((s * 0.651, (i - 2) * 0.103, 2.908), Y, X, 0.023, 0.24, titanium)
        for x in (-1.006, -0.416, 0.416, 1.006):
            d.box((x, s * 0.801, 2.744), (0.095, 0.167, 0.074), frame, 0.017)
            d.screw((x, s * 0.801, 2.779), Z, 0.021)
    if d.hero:
        d.rod((1.419, 0.066, 2.597), (1.419, 0.066, 2.737), 0.071, seal, 10)
        d.rod((1.419, 0.066, 2.731), (1.419, 0.066, 2.822), 0.048, warm, 10, 0.014)
        d.rod((-1.379, 0.0, 2.601), (-1.379, 0.0, 2.773), 0.074, spine_dark, 10)
        d.rod((-1.379, 0.0, 2.744), (-1.432, 0.0, 3.389), 0.014, titanium, 7)


spine_dark = petrol


def pillars(d):
    """Four slim stanchions per end, leaving the central sightline open."""
    for s in (-1, 1):
        a, b = (1.74, s * 1.126, 0.767), (1.59, s * 1.087, 2.237)
        d.bar(a, b, 0.222, 0.134, ivory, 0.037 if d.hero else 0.0, up=(1.0, s * 0.7, 0.0), edge=ceramic)
        d.bar(
            (0.734, s * 1.322, 0.041),
            (0.734, s * 1.303, 2.275),
            0.105,
            0.056,
            ivory,
            0.014 if d.hero else 0.0,
            up=scale(Y, s),
            edge=ceramic,
        )
        d.bar(
            (0.76, s * 1.311, 0.826),
            (0.76, s * 1.29, 2.15),
            0.138,
            0.118,
            orange,
            0.016 if d.hero else 0.0,
            up=scale(Y, s),
            edge=hot,
        )
        if not d.near:
            continue
        # Weather seals and vertical handles face the open aisle.
        d.bar(
            (1.767, s * 1.032, 0.829), (1.622, s * 0.999, 2.168), 0.047, 0.041, rubber, 0.006 if d.hero else 0.0, up=X
        )
        d.bar(
            (1.593, s * 1.244, 0.794), (1.507, s * 1.174, 2.243), 0.043, 0.044, petrol, 0.006 if d.hero else 0.0, up=Y
        )
        p = [
            (0.746, s * 1.242, 0.992),
            (0.725, s * 1.175, 1.007),
            (0.719, s * 1.141, 1.044),
            (0.72, s * 1.14, 1.733),
            (0.725, s * 1.179, 1.76),
            (0.753, s * 1.241, 1.772),
        ]
        d.hose(p, 0.024, brushed, 7 if d.hero else 5)
        d.rod((0.719, s * 1.14, 1.128), (0.72, s * 1.14, 1.677), 0.029, yellow, 8 if d.hero else 5)
        d.mark((0.734, s * 1.373, 1.446), scale(X, s), Z, 0.047, 0.79, petrol, 0.011)
        d.mark((0.734, s * 1.381, 1.433), scale(X, s), Z, 0.025, 0.594, walk, 0.01)
        if not d.hero:
            continue
        for j in (1.041, 1.723):
            d.rod((0.737, s * 1.231, j), (0.736, s * 1.269, j), 0.041, titanium, 8)
            d.screw((0.666, s * 1.298, j), NX, 0.017, bright)
        d.rod((0.719, s * 1.14, 1.136), (0.719, s * 1.14, 1.164), 0.032, graph, 8)
        d.rod((0.72, s * 1.14, 1.647), (0.72, s * 1.14, 1.677), 0.032, graph, 8)
        for z in (0.204, 0.43, 0.634, 1.92, 2.051):
            d.screw((0.688, s * 1.319, z), NX, 0.013, brushed)
        for z in (0.332, 0.442, 0.552, 0.662):
            d.mark((0.729, s * 1.353, z), scale(X, s), Z, 0.067, 0.041, spine_dark)
        d.box((1.649, s * 1.073, 1.97), (0.12, 0.122, 0.171), frame, 0.017)
        d.screw((1.587, s * 1.077, 1.965), NX, 0.029, steel)
        # Inside each extruded corner post the witness plate and its row
        # of inspection fasteners follow the taper of the windscreen.
        with d.at(mid(a, b), aligned(sub(b, a), (1.0, s * 0.7, 0.0))):
            d.mark((-0.086, 0.0, -0.068), NY, X, 0.122, 0.726, ceramic, 0.022)
            d.mark((-0.095, 0.0, -0.07), NY, X, 0.108, 0.698, ivory, 0.015)
            d.mark((-0.224, 0.0, -0.073), NY, X, 0.082, 0.141, loden, 0.011)
            d.mark((-0.217, 0.0, -0.075), NY, X, 0.046, 0.078, orange, 0.013)
            d.mark((0.221, 0.0, -0.074), NY, X, 0.071, 0.016, brushed, 0.004)
            for u in (-0.381, 0.172):
                d.screw((u, 0.0, -0.074), NZ, 0.014, plate)
            weather_chips(d, (-0.491, 0.0, -0.069), NY, X, 0.127, 0.067, 6, ash, 0.013)
    if d.lod >= 2:
        return
    d.bar((1.781, -1.057, 0.848), (1.781, 1.057, 0.848), 0.062, 0.081, rubber, 0.009 if d.hero else 0.0)
    d.bar((1.663, -0.991, 2.099), (1.663, 0.991, 2.099), 0.047, 0.059, frame, 0.007 if d.hero else 0.0)
    if d.hero:
        d.rod((1.719, -0.987, 0.947), (1.719, 0.987, 0.947), 0.029, brushed, 8)
        d.rod((1.719, -0.851, 0.947), (1.719, 0.851, 0.947), 0.032, seal, 9)
        for side in (-1, 1):
            d.rod((1.726, side * 0.964, 0.841), (1.72, side * 0.964, 0.943), 0.033, steel, 7)


def seats(d, end):
    if d.lod == 3:
        d.box((1.337, 0.0, 0.217), (0.589, 2.172, 0.46), loden)
        d.box((1.629, 0.0, 0.70), (0.15, 1.93, 0.461), weave)
        return
    # A sprung two-place bench, with a flotation locker below each seat.
    d.box((1.376, 0.0, 0.231), (0.557, 2.061, 0.356), frame, 0.034 if d.hero else 0.0, gray)
    d.box((1.367, 0.0, 0.393), (0.637, 2.092, 0.079), gray, 0.016 if d.hero else 0.0, plate)
    for s in (-1, 1):
        cy = s * 0.509
        seat = 1 + (0 if s < 0 else 1) + (2 if end < 0 else 0)
        if not d.near:
            d.box((1.353, cy, 0.458), (0.637, 0.958, 0.179), weave)
            d.box((1.629, cy, 0.722), (0.146, 0.935, 0.413), weave)
            continue
        base = rounded_rect(0.322, 0.467, 0.092, 2) if d.hero else corner_rect(0.322, 0.467, 0.067)
        d.prism((1.346, cy, 0.452), X, Y, base, 0.124, noir, 0.029 if d.hero else 0.0, loden, cap=weave)
        with d.at((1.61, cy, 0.734), rot_y(9.25)):
            d.prism(
                ORIGIN, Y, Z, corner_rect(0.449, 0.225, 0.083), 0.119, noir, 0.021 if d.hero else 0.0, loden, back=weave
            )
            d.mark((-0.064, 0.0, 0.0), Y, Z, 0.724, 0.326, weave.shade(1.16), 0.051)
            if d.hero:
                # Shallow pressed fabric cushions and protected welt seams.
                d.prism(
                    (-0.066, 0.0, -0.017),
                    Y,
                    Z,
                    corner_rect(0.283, 0.091, 0.042),
                    0.021,
                    weave,
                    0.007,
                    loden,
                    back=weave.shade(1.19),
                )
                d.mark((-0.077, 0.0, -0.086), Y, Z, 0.415, 0.004, teal)
                for sign in (-1, 1):
                    d.mark((-0.078, 0.19 * sign, -0.018), Y, Z, 0.049, 0.004, teal)
                    d.mark((-0.078, 0.19 * sign, -0.009), Y, Z, 0.049, 0.004, loden)
                d.mark((-0.069, 0.235 * s, 0.093), Y, Z, 0.119, 0.022, teal, 0.004)
                d.mark((-0.072, 0.279 * s, 0.093), Y, Z, 0.017, 0.024, yellow, 0.004)
                d.mark((-0.068, 0.0, -0.139), Y, Z, 0.694, 0.023, aqua, 0.009)
                d.mark((-0.07, -s * 0.262, 0.102), Y, Z, 0.142, 0.054, petrol, 0.013)
                d.label((-0.074, -s * 0.262, 0.102), Y, Z, f"0{seat}", 0.031, ceramic, width=0.61)
                badge(d, (-0.079, 0.0, -0.014), Y, Z, 0.093, aqua)
                for k in (-1, 1):
                    d.rod((-0.063, k * 0.355, -0.114), (-0.063, k * 0.355, 0.128), 0.006, ash, 5)
                    d.rod((-0.062, k * 0.318, -0.121), (-0.062, k * 0.318, 0.144), 0.006, petrol, 5)
                    for j in range(9):
                        d.mark((-0.071, k * 0.331, -0.105 + j * 0.029), Y, Z, 0.005, 0.012, putty)
        d.mark((1.093, cy, 0.217), Y, Z, 0.883, 0.241, petrol, 0.031)
        d.mark((1.084, cy, 0.221), Y, Z, 0.768, 0.185, coral, 0.047)
        d.mark((1.078, cy, 0.284), Y, Z, 0.668, 0.028, yellow, 0.009)
        if not d.hero:
            continue
        d.prism(
            (1.349, cy, 0.514),
            X,
            Y,
            corner_rect(0.249, 0.317, 0.057),
            0.021,
            weave,
            0.006,
            canvas,
            cap=weave.shade(1.08),
        )
        for k in (-1, 1):
            d.mark((1.337, cy + k * 0.326, 0.516), X, NY, 0.477, 0.012, petrol, 0.004)
            d.mark((1.339, cy + k * 0.348, 0.517), X, NY, 0.445, 0.007, putty)
            for i in range(9):
                d.mark((1.146 + i * 0.043, cy + k * 0.359, 0.518), X, NY, 0.021, 0.004, ash)
            d.box((1.063, cy + k * 0.251, 0.203), (0.044, 0.045, 0.243), noir, 0.009)
            d.box((1.038, cy + k * 0.251, 0.236), (0.014, 0.064, 0.043), brushed, 0.004)
            d.mark((1.028, cy + k * 0.251, 0.236), Y, Z, 0.039, 0.023, petrol)
            d.box((1.28, cy + k * 0.382, 0.089), (0.166, 0.075, 0.179), gray, 0.014)
        d.label((1.068, cy, 0.21), Y, Z, "FLOAT", 0.046, ivory, width=0.634, slant=0.084)
        d.label((1.067, cy, 0.16), Y, Z, "PULL STRAP", 0.021, ivory, width=0.63)
        d.rod((1.065, cy - 0.424, 0.337), (1.065, cy + 0.419, 0.337), 0.013, steel, 6)
        d.hose(
            [
                (1.448, s * 1.03, 0.473),
                (1.437, s * 1.06, 0.612),
                (1.402, s * 1.063, 0.659),
                (1.359, s * 1.063, 0.676),
                (1.109, s * 1.063, 0.676),
                (1.069, s * 1.063, 0.658),
                (1.043, s * 1.057, 0.613),
                (1.046, s * 1.047, 0.438),
            ],
            0.023,
            brushed,
            7,
        )
        d.rod((1.129, s * 1.063, 0.676), (1.337, s * 1.063, 0.676), 0.029, rubber, 8)
        d.screw((1.019, s * 1.057, 0.497), NX, 0.017, bright)
        d.box((1.513, s * 0.073, 0.526), (0.104, 0.052, 0.086), coal, 0.013, basalt)
        d.mark((1.512, s * 0.073, 0.574), Y, X, 0.036, 0.053, red, 0.009)
    if not d.hero:
        return
    d.box((1.076, 0.0, 0.36), (0.146, 0.116, 0.111), yellow, 0.024, hot)
    d.mark((0.999, 0.0, 0.359), Y, Z, 0.069, 0.061, petrol, 0.017)
    d.label((0.988, 0.0, 0.357), Y, Z, "4", 0.039, inked, width=0.737)
    d.mark((1.09, 0.0, 0.106), Y, Z, 0.075, 0.159, titanium, 0.017)
    d.rod((1.014, -0.89, 0.144), (1.014, 0.89, 0.144), 0.017, steel, 7)
    for y in (-0.918, -0.419, 0.419, 0.918):
        d.rod((1.015, y, 0.144), (1.143, y, 0.127), 0.022, brushed, 6)


def segment():
    d = Dock()
    d.plate(
        ORIGIN,
        Y,
        Z,
        [(-0.026, 0.0), (-0.021, 0.006), (0.021, 0.006), (0.026, 0.0), (0.021, -0.006), (-0.021, -0.006)],
        cold,
    )
    return d


def cursor():
    d = Dock()
    d.plate(ORIGIN, Y, Z, [(0.023 * cos(tau * i / 10), 0.023 * sin(tau * i / 10)) for i in range(10)], warm)
    d.plate((-0.001, 0.0, 0.0), Y, Z, [(0.012 * cos(tau * i / 8), 0.012 * sin(tau * i / 8)) for i in range(8)], pearl)
    return d


def display(d):
    if d.lod >= 2:
        d.box((1.627, 0.0, 2.175), (0.156, 1.915, 0.228), petrol)
        return
    with d.at(DISPLAY, rot_y(-19.0)):
        d.prism(
            (0.049, 0.0, 0.0), Y, Z, corner_rect(0.769, 0.139, 0.032), 0.079, petrol, 0.013 if d.hero else 0.0, gray
        )
        d.prism(
            (0.014, 0.0, 0.0), Y, Z, corner_rect(0.72, 0.111, 0.023), 0.022, rubber, 0.004 if d.hero else 0.0, frame
        )
        d.mark(ORIGIN, Y, Z, 1.392, 0.183, route, 0.026)
        d.mark((-0.001, 0.0, 0.0), Y, Z, 0.193, 0.181, loden, 0.019)
        badge(d, (-0.003, 0.0, 0.0), Y, Z, 0.079, ivory)
        # Recessed segment silhouettes remain visible in grazing reflections.
        for i in range(3):
            for y, z, vertical in digit(i):
                d.mark((-0.001, y, z), Y, Z, 0.012 if vertical else 0.049, 0.049 if vertical else 0.012, trace, 0.004)
        d.mark((-0.001, 0.358, -0.031), Y, Z, 0.531, 0.011, line)
        for y in (0.106, 0.611):
            d.mark((-0.002, y, -0.031), Y, Z, 0.027, 0.039, cold, 0.008)
        for j in range(1, 6):
            d.mark((-0.002, 0.106 + j * 0.08417, -0.031), Y, Z, 0.009, 0.023, line)
        if d.hero:
            d.label((-0.002, -0.274, -0.029), Y, Z, "KM/H", 0.041, inked, width=0.618)
            d.label((-0.002, -0.277, 0.037), Y, Z, "SPEED", 0.027, line, width=0.664)
            d.label((-0.003, 0.364, 0.042), Y, Z, "SKYLINE", 0.043, inked, width=0.707, spacing=0.234, slant=0.101)
            for s in (-1, 1):
                d.buckle((0.007, s * 0.738, 0.0), NX, 0.013, brushed)
                d.mark((-0.002, s * 0.119, 0.0), Y, Z, 0.009, 0.171, loden)
            d.mark((-0.001, -0.368, 0.0), Y, Z, 0.004, 0.146, line)
            d.mark((-0.001, -0.679, 0.0), Y, Z, 0.006, 0.132, teal)
            d.mark((-0.001, 0.666, 0.0), Y, Z, 0.006, 0.122, teal)
    if d.hero:
        # Fixed side annunciators carry a simple evacuation instruction.
        for s in (-1, 1):
            d.box((1.646, s * 0.915, 2.181), (0.086, 0.347, 0.184), petrol, 0.014, frame)
            with d.at((1.575, s * 0.922, 2.125), rot_y(-18.0)):
                d.box((0.012, 0.0, 0.0), (0.083, 0.253, 0.139), frame, 0.018, brushed)
                d.mark((-0.033, 0.0, 0.0), Y, Z, 0.206, 0.106, coal, 0.023)
                if s < 0:
                    d.label((-0.036, 0.0, 0.014), Y, Z, "SPACE", 0.032, inked, width=0.712)
                    d.label((-0.037, 0.0, -0.024), Y, Z, "JUMP", 0.024, warm, width=0.621)
                else:
                    d.mark((-0.035, -0.054, 0.0), Y, Z, 0.039, 0.063, teal, 0.009)
                    d.mark((-0.037, -0.054, 0.0), Y, Z, 0.067, 0.039, teal, 0.009)
                    d.label((-0.038, 0.036, 0.0), Y, Z, "04", 0.044, inked, width=0.665)


def handhold(d, x, s):
    y = s * 1.006
    # Woven harness with a molded triangular grip.
    center = (x, y, 1.908)
    d.box((x, y, 2.072), (0.089, 0.082, 0.107), petrol, 0.009 if d.hero else 0)
    d.bar((x, y, 2.064), center, 0.044, 0.014, canvas, 0.004 if d.hero else 0.0, up=Y)
    d.rod((x, y - 0.031, 1.909), (x, y + 0.031, 1.909), 0.038, frame, 9 if d.hero else 5)
    pts = [
        (x - 0.015, y, 1.90),
        (x - 0.113, y, 1.783),
        (x - 0.106, y, 1.758),
        (x - 0.087, y, 1.749),
        (x + 0.087, y, 1.749),
        (x + 0.106, y, 1.758),
        (x + 0.113, y, 1.783),
        (x + 0.015, y, 1.90),
    ]
    d.hose(pts, 0.015, yellow, 7 if d.hero else 4)
    if d.hero:
        d.rod((x - 0.077, y, 1.749), (x + 0.077, y, 1.749), 0.019, grip, 8)
        d.rod((x, y - 0.037, 1.909), (x, y + 0.037, 1.909), 0.018, steel, 7)
        d.rod((x, y - 0.048, 2.083), (x, y + 0.048, 2.083), 0.016, ceramic, 6)
        for z in (1.957, 1.981):
            d.mark((x, y - s * 0.009, z), scale(X, -s), Z, 0.032, 0.011, putty)


def overhead(d):
    if not d.near:
        return
    d.box((0.0, 0.0, 2.361), (2.602, 1.598, 0.087), ivory, 0.024 if d.hero else 0.0, ceramic)
    d.box((0.0, 0.0, 2.29), (1.174, 0.711, 0.069), titanium, 0.022 if d.hero else 0.0)
    d.mark((0.0, 0.0, 2.248), NY, X, 0.581, 1.036, petrol, 0.063)
    for s in (-1, 1):
        d.rod((-1.281, s * 1.006, 2.078), (1.281, s * 1.006, 2.078), 0.023, steel, 9 if d.hero else 5)
        for end in (-1, 1):
            d.rod((end * 1.252, s * 1.006, 2.075), (end * 1.252, s * 1.006, 2.387), 0.032, frame, 7 if d.hero else 5)
            handhold(d, 0.967 * end, s)
        d.box((0.0, s * 0.699, 2.306), (2.151, 0.12, 0.099), frame, 0.019 if d.hero else 0.0)
        d.mark((0.0, s * 0.699, 2.249), NY, X, 0.064, 1.973, pearl, 0.024)
        d.box((0.0, s * 1.232, 2.179), (1.471, 0.166, 0.137), rubber, 0.019 if d.hero else 0.0)
        d.mark((0.0, s * 1.138, 2.173), scale(X, -s), Z, 0.883, 0.076, petrol, 0.024)
        if not d.hero:
            continue
        d.label((0.0, s * 1.132, 2.173), scale(X, -s), Z, "MIND THE GAP", 0.048, inked, width=0.668, spacing=0.179)
        for end in (-1, 1):
            d.mark((end * 0.562, s * 1.14, 2.173), scale(X, -s), Z, 0.109, 0.032, warm, 0.014)
        for i in (-1, 0, 1):
            d.mark((0.611 * i, s * 0.699, 2.246), NY, X, 0.066, 0.029, titanium)
            if i:
                d.box((0.636 * i, s * 1.002, 2.234), (0.051, 0.063, 0.331), frame, 0.011)
        d.mark((s * 0.611, 0.0, 2.314), NY, X, 1.034, 0.012, ash)
        for j in range(7):
            d.mark((j * 0.136 - 0.405, s * 0.127, 2.241), NY, X, 0.21, 0.067, slate_dark, 0.005)
    if d.hero:
        d.mark((0.0, 0.0, 2.229), NY, X, 0.051, 0.994, gray, 0.011)
        d.label((0.927, 0.0, 2.303), Y, NX, "SKYLINE", 0.079, frame, width=0.655, slant=0.121)
        d.mark((-0.894, 0.0, 2.303), NY, X, 0.467, 0.32, ceramic, 0.037)
        d.label((-0.894, 0.0, 2.298), NY, X, "RIPTIDE", 0.05, petrol, width=0.638)
        for x in (-0.421, 0.421):
            for y in (-0.319, 0.319):
                d.screw((x, y, 2.253), NZ, 0.023, steel)
        for j in range(7):
            x = j * 0.136 - 0.405
            for s in (-1, 1):
                d.mark((x - 0.023, s * 0.129, 2.239), NY, X, 0.177, 0.011, brushed, 0.004)
        for s in (-1, 1):
            d.rod((-0.929, s * 0.469, 2.319), (-0.929, s * 0.469, 2.287), 0.089, basalt, 14)
            d.rod((-0.929, s * 0.469, 2.297), (-0.929, s * 0.469, 2.281), 0.047, pearl, 12)


slate_dark = basalt


def gate(lod):
    d = CableWorks(lod, 393)
    shape = corner_rect(0.336, 0.327, 0.055)
    if lod == 3:
        d.box((0.0, 0.0, 0.448), (0.668, 0.056, 0.758), orange)
        return d
    d.prism((0.0, 0.0, 0.425), X, Z, shape, 0.053, orange, 0.009 if d.hero else 0.0, hot, back=orange, cap=frame)
    d.box((0.0, 0.0, 0.758), (0.67, 0.059, 0.126), ceramic, 0.011 if d.hero else 0.0, plate)
    d.rod((-0.33, 0.0, 0.825), (0.33, 0.0, 0.825), 0.033, rubber, 9 if d.hero else 6)
    d.mark((0.0, 0.032, 0.648), X, Z, 0.606, 0.037, yellow)
    if not d.near:
        return d
    d.mark((0.0, -0.032, 0.469), NX, Z, 0.546, 0.376, petrol, 0.056)
    d.mark((0.0, 0.033, 0.345), X, Z, 0.441, 0.061, red, 0.027)
    d.mark((0.0, 0.034, 0.364), X, Z, 0.359, 0.039, ivory, 0.017)
    d.mark((0.0, 0.029, 0.192), X, Z, 0.59, 0.071, frame, 0.024)
    d.mark((0.0, 0.034, 0.192), X, Z, 0.329, 0.027, pearl, 0.009)
    d.mark((0.0, -0.033, 0.667), NX, Z, 0.576, 0.051, yellow, 0.019)
    if not d.hero:
        return d
    d.label((0.0, -0.036, 0.374), NX, Z, "CLEAR", 0.036, ceramic, width=0.617, spacing=0.226)
    badge(d, (0.0, -0.038, 0.499), NX, Z, 0.098, teal)
    for x in (-0.258, 0.258):
        for z in (0.185, 0.57):
            d.screw((x, 0.035, z), Y, 0.011, brushed)
            d.screw((x, -0.035, z), NY, 0.011, brushed)
        d.box((x, 0.0, 0.096), (0.073, 0.064, 0.158), titanium, 0.009)
        d.rod((x, -0.037, 0.063), (x, 0.037, 0.063), 0.038, seal, 8)
    d.mark((0.0, -0.033, 0.221), NX, Z, 0.451, 0.023, brushed)
    diagonal(d, (0.0, -0.034, 0.667), NX, Z, 0.547, 0.051, 9, coal)
    return d


def panes():
    """Single skin for the optional translucent material, facing the rider."""
    d = Dock()
    shape = rounded_rect(0.897, 0.798, 0.123, 6)
    d.face([(x, y, -0.038) for x, y in shape], glazing, Z)
    for end in (0.0, 180.0):
        with d.at(ORIGIN, rot_z(end)):
            d.face(
                [(1.773, -1.052, 0.851), (1.773, 1.052, 0.851), (1.662, 0.998, 2.117), (1.662, -0.998, 2.117)],
                glazing,
                NX,
            )
            for s in (-1, 1):
                d.face(
                    [
                        (1.781, s * 1.045, 0.851),
                        (1.596, s * 1.246, 0.851),
                        (1.497, s * 1.184, 2.173),
                        (1.658, s * 1.003, 2.117),
                    ],
                    glazing,
                    (-1.0, -s, 0.0),
                )
                d.face(
                    [
                        (0.788, s * 1.285, 0.852),
                        (1.606, s * 1.245, 0.852),
                        (1.496, s * 1.184, 2.175),
                        (0.788, s * 1.264, 2.187),
                    ],
                    glazing,
                    scale(Y, -s),
                )
    return d


def car(lod):
    from skyline_drive import stirrup

    d = CableWorks(lod, 246)
    floorpan(d)
    roof(d)
    overhead(d)
    for end in (-1, 1):
        with d.at(ORIGIN, rot_z(180.0 if end < 0 else 0.0)):
            end_shell(d)
            pillars(d)
            seats(d, end)
            display(d)
    stirrup(d)
    return d


def write_manifest(d, vertices, path):
    key = "fleet_skyline_terminal"
    lower = vertices[:, :3].min(axis=0)
    upper = vertices[:, :3].max(axis=0)

    def vector(v):
        return [round(float(c), 4) for c in v]

    d.manifest["size"] = vector(upper - lower)
    d.manifest["bounds"] = [vector(lower), vector(upper)]
    payload = {key: d.manifest}
    target = path / (key.removesuffix("_terminal") + ".json")
    tmp = target.with_suffix(".partial")
    tmp.write_text(json.dumps(payload, separators=(",", ":")) + "\n")
    os.replace(tmp, target)
    print(f"{len(d.manifest['boxes'])} colliders, {len(d.manifest['loot'])} loot sockets")


def export(args):
    from skyline_drive import drive, trolley, wheel

    preview = "preview" in args
    families = {
        "skyline_car": car,
        "skyline_trolley": trolley,
        "skyline_wheel": wheel,
        "skyline_gate": gate,
        "skyline_glass": lambda lod: panes(),
        "skyline_segment": lambda lod: segment(),
        "skyline_cursor": lambda lod: cursor(),
        "skyline_drive": drive,
    }
    if "car" not in args:
        from skyline_terminal import terminal

        families["skyline_terminal"] = terminal
    ao = int(args[0]) if args and args[0].isdigit() else 56
    for part, builder in families.items():
        if "terminal" in args and part not in ("skyline_terminal", "skyline_drive"):
            continue
        for lod in range(DETAIL[part] + 1):
            mesh = builder(lod)
            unlit = DETAIL[part] == 0
            is_station = part == "skyline_terminal"
            label = "fleet_" + part + (f"_lod{lod}" if lod else "")
            vertices, _ = mesh.save(
                label,
                ao=0 if unlit else ao,
                preview=preview,
                ao_strength=0.669 if is_station else 0.681,
                grade=None if unlit else partial(patina, terminal=is_station),
            )
            if is_station and lod == 0:
                write_manifest(mesh, vertices, TMP if preview else ART)


if __name__ == "__main__":
    export(sys.argv[1:])
