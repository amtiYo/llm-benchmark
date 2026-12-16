"""Small molded switches, illuminated instruments and in-world decals.
All local surfaces face a pilot looking along +X. The needles move at runtime."""

import sys
from math import cos, radians, sin, tau

from drydock import (
    NX,
    ORIGIN,
    Dock,
    P,
    X,
    Y,
    Z,
    alloy,
    black,
    corner_rect,
    graph,
    iron,
    light,
    move,
    seal,
    shadow,
    steel,
)

vinyl = P("303b40", 0.71, 0.05, tex=3, freq=3.1)
powder = P("424f55", 0.53, 0.39, tex=4)
lcd = P("07191c", 0.21, 0.22, 0.13, 5)
screen = P("0d282d", 0.29, 0.19, 0.25, 5)
digits = light("7ceffc", 2.24)
phosphor = light("eff6d3", 1.64)
orangeled = light("ff9245", 2.46)
orangeoff = light("bd6e34", 0.5)
darkled = light("30666c", 0.53)


# Relative X, half spacing, Z, yaw from centerline and size of each needle.
# The two pointers share an axis through the bronze cap, 20.7 mm in front
# of the instrument back. The VTOL has two banks toed in at 21.6 degrees.
DIALS = {
    "rover_cabin": (0.4133, 0.179, 1.250, 0.0, 0.8000),
    "boat_cabin": (-0.2177, 0.248, 1.357, 0.0, 1.0250),
    "vtol_cabin": (2.892945, 0.337901, 1.581, 21.6, 1.1125),
}


def gauge(d, p, r=0.078, title="V", theme=digits):
    with d.at(p):
        d.lathe(
            ORIGIN,
            X,
            [(-0.013, r * 0.90), (-0.012, r), (0.008, r * 1.04), (0.028, r * 0.93)],
            powder,
            28,
            [steel, graph, alloy],
            (black, None),
        )
        d.rod((-0.015, 0, 0), (-0.013, 0, 0), r * 0.84, lcd, 28)
        for i in range(25):
            a = radians(-124 + i * 248 / 24)
            u = (0, cos(a), -sin(a))
            v = (0, sin(a), cos(a))
            limit = i < 4 if title == "C" else i > 20
            mat = orangeled if limit else theme if i % 2 == 0 else darkled
            length = 0.195 if i % 4 == 0 else 0.097
            d.mark(
                move((-0.018, 0, 0), v, r * (0.803 - length * 0.5)),
                u,
                v,
                r * (0.038 if i % 4 else 0.061),
                r * length,
                mat,
            )
            if limit:
                d.mark(move((-0.018, 0, 0), v, 0.584 * r), u, v, r * 0.095, r * 0.039, orangeoff)
        d.rod((-0.025, 0, 0), (-0.018, 0, 0), 0.139 * r, powder, 16, 0.0015, alloy)
        d.rod((-0.0256, 0, 0), (-0.025, 0, 0), 0.079 * r, steel, 16)
        d.mark((-0.026, 0, 0), Y, Z, 0.099 * r, 0.027 * r, graph)
        d.label((-0.019, 0, -0.438 * r), Y, Z, title, 0.19 * r, phosphor, width=0.641)


def needle():
    d = Dock()
    # A thin tapered LED blade, with an enamel rim and extra luminous tip.
    d.prism(
        ORIGIN,
        Y,
        Z,
        [(-0.0039, 0.006), (0.0039, 0.006), (0.0019, 0.052), (-0.0019, 0.052)],
        0.0018,
        P("b94c21", 0.35, 0.27, 0.67, 5),
        0.0004,
        back=light("ff7e31", 2.92),
    )
    d.mark((-0.00115, 0, 0.0441), Y, Z, 0.0027, 0.0146, light("ffd380", 2.28))
    return d


def display(d, p, w, h, title="PWR", accent=digits, n=9):
    with d.at(p):
        d.prism(ORIGIN, Y, Z, corner_rect(w * 0.5, h * 0.5, 0.014), 0.049, powder, 0.005, alloy)
        d.mark((-0.027, 0, 0), Y, Z, w * 0.915, h * 0.796, black, 0.012)
        d.mark((-0.029, 0, 0), Y, Z, w * 0.857, h * 0.731, lcd, 0.008)
        d.label((-0.033, -0.169 * w, 0.174 * h), Y, Z, title, min(w * 0.15, h * 0.183), accent, width=0.617)
        for i in range(n):
            pos = (i - (n - 1) * 0.5) * 0.732 * w / n
            d.mark((-0.033, pos, -h * 0.126), Y, Z, 0.526 * w / n, h * 0.189, accent if i < n * 0.746 else darkled)
        d.mark((-0.032, 0.309 * w, 0.177 * h), Y, Z, 0.117 * w, 0.067 * h, orangeled)
        for k in (-1, 1):
            d.buckle((-0.026, k * 0.451 * w, 0), NX, min(0.006, h * 0.047), steel)


def navscreen(d, p, w, h, title="NAV", accent=digits):
    with d.at(p):
        d.prism(ORIGIN, Y, Z, corner_rect(w * 0.5, h * 0.5, 0.028), 0.07, iron, 0.007, alloy)
        d.mark((-0.037, 0, 0), Y, Z, w * 0.904, h * 0.871, seal, 0.013)
        d.mark((-0.039, 0, 0), Y, Z, w * 0.859, h * 0.791, screen, 0.014)
        for j in range(5):
            d.mark((-0.041, 0, (j - 2) * h * 0.124), Y, Z, w * 0.799, 0.0018, darkled)
        for j in range(9):
            d.mark((-0.041, (j - 4) * w * 0.089, 0), Y, Z, 0.0015, h * 0.669, darkled)
        d.mark((-0.043, 0, 0), Y, Z, 0.002, h * 0.68, accent)
        d.mark((-0.044, 0, 0), Y, Z, w * 0.787, 0.0017, accent)
        for j in range(24):
            a = tau * j / 24
            v = (0, sin(a), cos(a))
            u = (0, cos(a), -sin(a))
            d.mark(move((-0.047, 0, 0), v, 0.263 * h), u, v, 0.014 * h, 0.031 * h, phosphor)
        d.plate(
            (-0.049, 0, 0),
            Y,
            Z,
            [(x * h, y * h) for x, y in ((-0.061, -0.044), (0, 0.105), (0.061, -0.044), (0, -0.013))],
            orangeled,
            True,
        )
        d.label((-0.048, -0.273 * w, 0.297 * h), Y, Z, title, h * 0.083, phosphor, width=0.621)
        for j in range(4):
            d.mark(
                (-0.049, (0.206 + 0.045 * j) * w, -0.282 * h), Y, Z, 0.026 * w, 0.048 * h, accent if j < 3 else darkled
            )
        for j in range(3):
            d.mark((-0.048, w * 0.363, h * (0.113 + 0.067 * j)), Y, Z, 0.059 * w, 0.019 * h, accent)
        for i in (-1, 1):
            for j in (-1, 1):
                d.buckle((-0.038, 0.458 * w * i, 0.419 * h * j), NX, 0.009, steel)


def toggles(d, p, length, n=5):
    with d.at(p):
        d.box(ORIGIN, (0.037, length, 0.071), iron, 0.006, alloy)
        d.mark((-0.021, 0, 0), Y, Z, length - 0.028, 0.059, seal, 0.005)
        for j in range(n):
            y = (j - (n - 1) * 0.5) * (length - 0.031) / n
            d.box((-0.025, y, 0), (0.016, (length - 0.043) * 0.849 / n, 0.044), graph, 0.003, powder)
            d.mark(
                (-0.035, y, 0.011),
                Y,
                Z,
                (length - 0.057) * 0.613 / n,
                0.012,
                [orangeled, darkled, digits, phosphor][j % 4],
            )
            d.mark((-0.035, y, -0.009), Y, Z, (length - 0.057) * 0.514 / n, 0.005, alloy)


def vents(d, p, length, n=6):
    with d.at(p):
        d.box(ORIGIN, (0.054, length, 0.116), graph, 0.012, alloy)
        d.mark((-0.028, 0, 0), Y, Z, length - 0.027, 0.088, shadow, 0.017)
        for j in range(n):
            y = (j - (n - 1) * 0.5) * (length - 0.051) / n
            d.box((-0.03, y, 0), (0.019, 0.009, 0.071), iron, 0.001, steel)
        d.box((-0.042, 0, 0.002), (0.012, 0.036, 0.019), alloy, 0.003, platinum)


def beacon(d, p, r=0.018, mat=orangeled):
    d.rod(p, move(p, NX, 0.026), r, iron, 10, 0.003, steel)
    d.rod(move(p, NX, 0.023), move(p, NX, 0.029), r * 0.67, mat, 10, 0.001)


platinum = P("a8b1aa", 0.33, 0.68)


if __name__ == "__main__":
    needle().save("fleet_needle", ao=0, preview="preview" in sys.argv)
