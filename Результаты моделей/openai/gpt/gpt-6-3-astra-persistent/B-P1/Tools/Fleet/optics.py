"""Soft canopy reflections, condensation at the jets and paired electric exhaust.

These small meshes use the game's existing additive material M_Arc. The two
channels in UV1 control brightness and longitudinal falloff. The soft profile
is evaluated by the same shader as a transient particle. No scene-color read,
texture sample or reflection pass is needed. Coordinates are in local meters.
"""

import itertools
import sys
from math import cos, radians, sin

from drydock import Dock, P, Y, Z, add, move, scale, unit

# Relative linear colors. Keep reflections faint enough for the center of the
# glass to disappear against sky and for the instruments to show up on rocks.
PEARL = (0.78, 0.96, 1.0)
SKY = (0.51, 0.82, 1.0)
COOL = (0.32, 0.89, 1.0)
AMBER = (1.0, 0.56, 0.21)
VIOLET = (0.26, 0.18, 1.0)
BLUE = (0.035, 0.27, 1.0)
MINT = (0.11, 0.81, 1.0)


def srgb(amount):
    t = min(1.0, max(0.0, amount / 1.72))
    return round(255 * (12.92 * t if t < 0.0031308 else 1.055 * t ** (1 / 2.4) - 0.055))


def color(hue, gain):
    return tuple(srgb(v * gain) for v in hue)


def plane(d, p, a, b, hue, gain):
    pts = [move(move(p, a, i), b, j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    d.face(pts, P(color(hue, gain), 1.0, 1.0, tex=5), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])


def strand(d, rows):
    """Variable-profile ribbon with a soft lateral falloff and faded tips."""
    for (a, u, ca), (b, v, cb) in itertools.pairwise(rows):
        d.face(
            [move(a, u, -1), move(a, u, 1), move(b, v, 1), move(b, v, -1)],
            P(ca, 1.0, 0.0, tex=5),
            uv=[(0, 0), (1, 0), (1, 1), (0, 1)],
        )
        for k in (-1, -2):
            d.v[k] = d.v[k][:-3] + cb


# Pilot eye and windshield geometry at eye height. The arc on the KITE is
# rounded laterally for the panoramic visor. The two cabin windshields have
# raked flat center panes with a bevel toward each side.
GLASS = {
    "rover": ((-0.165, 0, 1.603), 0.888, 0.829, 0.735, 0.201),
    "boat": ((-0.864, 0, 1.751), 1.301, 0.849, 0.708, 0.153),
    "vtol": ((2.234, 0, 2.021), 0.970, 0.976, 0.758, 0.303),
}


def pane(vehicle):
    d = Dock(seed=712 + len(vehicle))
    eye, distance, rake, radius, slope = GLASS[vehicle]
    jet, sea = vehicle == "vtol", vehicle == "boat"

    def glass(y, z):
        front = distance / max(0.21, 1 + rake * z)
        side = radius / max(0.21, abs(y) + slope * z)
        if jet:
            r = (front**-3 + side**-3) ** (-1 / 3)
        elif sea:
            r = min(front, side, (front**-6 + side**-6) ** (-1 / 6) * 1.016)
        else:
            r = min(front, side)
        return add(eye, (r, r * y, r * z))

    def stroke(y, z, w, h, ang, hue, lum):
        a, b = cos(radians(ang)), sin(radians(ang))
        pts = [
            glass(y + w * i * a - h * j * b, z + w * i * b + h * j * a) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ]
        d.face(pts, P(color(hue, lum), 1.0, 1.0, tex=5), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])

    def scratch(path, hue):
        for (y, z, r, lum), (u, v, q, bri) in itertools.pairwise(path):
            a, b = unit((v - z, y - u, 0))[:2]
            if a < 0:
                a, b = -a, -b
            pts = [
                glass(y - r * a, z - r * b),
                glass(y + r * a, z + r * b),
                glass(u + q * a, v + q * b),
                glass(u - q * a, v - q * b),
            ]
            d.face(pts, P(color(hue, lum), 1.0, 0.0, tex=5), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
            for j in (-1, -2):
                d.v[j] = d.v[j][:-3] + color(hue, bri)

    for sign in (-1, 1):
        # Rim gradients and faint blue double image along the side seal.
        if jet:
            profile = [(0.582, -0.431), (0.697, -0.304), (0.843, -0.165), (1.133, -0.014), (1.401, 0.212)]
            led = (0.649, -0.219, 26)
            width = 0.097
        elif sea:
            profile = [(0.451, -0.169), (0.489, -0.121), (0.537, -0.027), (0.591, 0.067), (0.636, 0.202)]
            led = (0.359, -0.142, 6)
            width = 0.050
        else:
            profile = [(0.565, -0.271), (0.601, -0.183), (0.674, -0.059), (0.734, 0.070), (0.809, 0.241)]
            led = (0.466, -0.192, 7)
            width = 0.074
        for offset, span, gain in ((-0.041, width * 2.35, 0.016), (-0.032, 0.0058, 0.046), (-0.015, 0.0021, 0.034)):
            scratch(
                [((y + offset) * sign, z, span, lum * gain) for (y, z), lum in zip(profile, (0, 0.6, 1, 0.46, 0))], SKY
            )

        # Reflected status lamps in the laminated screen. The secondary ghost
        # is deliberately softer than the leading image. No text is mirrored.
        y, z, angle = led
        w = 0.019 if jet else 0.014
        for j in range(6):
            offset = (j - 2.5) * 2.14 * w
            a = y + offset * cos(radians(angle))
            b = z + offset * sin(radians(angle)) - 0.216 * offset * offset
            hue = AMBER if j == 0 else PEARL if j < 3 else COOL
            scale0 = (1.0 - 0.047 * (j - 2.5) ** 2) * (1.0 if jet else 0.79)
            stroke(a * sign, b, w * 1.12, w * 0.42, angle * sign, hue, 0.059 * scale0)
            stroke(a * sign, b + 0.008, w * 1.9, w * 0.81, angle * sign, hue, 0.014 * scale0)
        stroke(y * sign, z, 0.143 if sea else 0.196, 0.032, angle * sign, COOL, 0.013)
        stroke(y * sign, z - 0.025, 0.151 if sea else 0.181, 0.009, angle * sign, PEARL, 0.026)
        if jet:
            stroke(1.047 * sign, 0.211, 0.32, 0.107, -37 * sign, SKY, 0.021)
            stroke(0.993 * sign, 0.285, 0.383, 0.009, -27 * sign, PEARL, 0.038)
            stroke(0.967 * sign, 0.294, 0.146, 0.008, -27 * sign, SKY, 0.019)
            stroke(0.822 * sign, 0.319, 0.353, 0.054, -17 * sign, SKY, 0.011)
        elif sea:
            stroke(0.491 * sign, 0.068, 0.18, 0.014, 5 * sign, AMBER if sign < 0 else COOL, 0.031)
            stroke(0.486 * sign, 0.056, 0.17, 0.011, 5 * sign, PEARL, 0.012)
        else:
            stroke(0.678 * sign, 0.148, 0.221, 0.015, 8 * sign, PEARL, 0.025)
            stroke(0.681 * sign, 0.157, 0.180, 0.008, 8 * sign, SKY, 0.016)
        # Discrete salt spots and slim abrasion trails around the margins.
        # Keep the entire forward gaze box empty to preserve target visibility.
        for j in range(23):
            y = d.rng.uniform(0.51 if jet else 0.26, 1.27)
            z = d.rng.uniform(-0.292, 0.32)
            if y < 0.56 and -0.111 < z < 0.113:
                continue
            r = d.rng.uniform(0.00086, 0.0042)
            stroke(y * sign, z, r, r * 1.22, sign * 10, PEARL, d.rng.uniform(0.044, 0.124))
        for j in range(7):
            y = d.rng.uniform(0.56, 1.16)
            z = d.rng.uniform(-0.219, 0.245)
            stroke(
                y * sign,
                z,
                d.rng.uniform(0.014, 0.064),
                d.rng.uniform(0.00062, 0.00142),
                sign * d.rng.uniform(-29.0, 55.0),
                PEARL,
                d.rng.uniform(0.023, 0.063),
            )
        # Edge glints along the side windows, visible when looking both ways.
        for k in range(2):
            dz = 0.082 * k
            plane(
                d,
                add(eye, (0.186, sign * (radius - 0.016), 0.016 + dz)),
                (0.221, 0, 0.026),
                (0.001, 0.002 * sign, 0.006),
                PEARL,
                0.037 if not k else 0.022,
            )
        plane(
            d,
            add(eye, (-0.119, sign * (radius - 0.021), -0.079)),
            (0.346, 0, 0.043),
            (0, 0.021 * sign, 0.118),
            SKY,
            0.019,
        )
        for k in range(5):
            plane(
                d,
                add(eye, (0.384 + k * 0.041, sign * (radius + 0.012), -0.162 + 0.003 * k)),
                (0.026, 0, 0.002),
                (0, -0.00121 * sign, 0.008),
                AMBER if k == 0 else SKY,
                0.04,
            )
    return d


def plume():
    """Variable-length electric exhaust. Origin at the aperture, axis aft."""
    d = Dock()
    # Bowl, glossy lip and cool plume at the muzzle of each engine.
    plane(d, (-0.009, 0, 0), scale(Y, 0.516), scale(Z, 0.309), BLUE, 0.51)
    plane(d, (-0.023, 0, 0), scale(Y, 0.612), scale(Z, 0.101), COOL, 0.24)
    plane(d, (-0.027, 0, 0), scale(Y, 0.437), scale(Z, 0.245), COOL, 0.86)
    for yaw in (0.0, 58.0, 119.0):
        a = radians(yaw)
        axis = (0, cos(a), sin(a) * 0.729)
        # Ghostly ionized outer sheath and the white-hot inner stream.
        for profile in (
            (
                (0, 0.255, MINT, 0.66),
                (0.114, 0.242, BLUE, 0.327),
                (0.509, 0.281, BLUE, 0.181),
                (0.977, 0.352, VIOLET, 0.066),
                (1.534, 0.459, BLUE, 0.023),
                (2.501, 0.589, BLUE, 0),
            ),
            (
                (0, 0.203, PEARL, 1.274),
                (0.129, 0.163, MINT, 0.706),
                (0.376, 0.064, SKY, 0.541),
                (0.662, 0.149, MINT, 0.284),
                (0.928, 0.044, SKY, 0.197),
                (1.248, 0.101, COOL, 0.073),
                (1.64, 0.045, BLUE, 0.029),
                (1.907, 0.126, BLUE, 0),
            ),
        ):
            strand(d, [((-x, 0, 0), scale(axis, width), color(hue, strength)) for x, width, hue, strength in profile])
    for x, w, gain in ((0.193, 0.226, 0.312), (0.414, 0.137, 0.157), (0.988, 0.093, 0.076)):
        plane(d, (-x, 0, 0), scale(Y, w), scale(Z, w * 0.618), SKY, gain)
    return d


def wash():
    """Rolling foam that joins the persistent water trails at the transom."""
    d = Dock(seed=481)
    for s in (-1, 1):
        # Stern race folds into a widening white-water V.
        for j in range(4):
            path = []
            for k in range(11):
                u = k / 10
                x = -u * (4.41 + 0.322 * j) + d.rng.uniform(-0.059, 0.059)
                y = 0.639 + (0.121 * j - 0.17) + (0.621 + 0.267 * j) * u + d.rng.uniform(-0.047, 0.047) * u
                z = 0.063 + 0.172 * sin(3.13 * u) + d.rng.uniform(-0.053, 0.055) * u
                r = 0.142 + 0.252 * u
                strength = d.rng.uniform(0.19, 0.54) * (1.0 - u) ** 1.39
                path.append(((x, y * s, z), (r * 0.1, r, s * r * 0.27), color(COOL if j == 0 else PEARL, strength)))
            strand(d, path)
        # Bow wave curls out from each chine. Short overlaps break up the edge
        # while the particle system supplies individual droplets and spray.
        for j in range(3):
            path = []
            for k in range(16):
                u = k / 15
                x = 5.91 - u * 8.01 + d.rng.uniform(-0.033, 0.033)
                y = 1.023 + 1.763 * u + 0.173 * sin(4.4 * u) + 0.131 * j + d.rng.uniform(-0.051, 0.051)
                z = 0.128 + 0.278 * sin(3.14159 * u) + 0.049 * j + d.rng.uniform(-0.072, 0.088)
                r = 0.166 + 0.124 * u
                strength = max(0.0, sin(3.141592 * u)) ** 0.81 * d.rng.uniform(0.067, 0.27)
                path.append(((x, y * s, z), (r * 0.27, r, s * r * 0.47), color(PEARL, strength)))
            strand(d, path)
        for j in range(16):
            u = d.rng.uniform(0.11, 0.87)
            p = (5.88 - u * 8.06, s * (1.022 + 2.25 * u), 0.196 + 0.246 * sin(3.17 * u) + d.rng.uniform(-0.039, 0.104))
            plane(
                d,
                p,
                (0.241 + 0.384 * u, -s * 0.081, -0.051),
                (0.016, 0.14, s * 0.093),
                PEARL,
                d.rng.uniform(0.079, 0.213),
            )
        # A feathered fringe prevents the hull water from looking like a tube.
        for j in range(90):
            u = d.rng.uniform(0.13, 0.96)
            w = d.rng.uniform(0.027, 0.149)
            h = d.rng.uniform(0.024, 0.139)
            if j < 54:
                p = (
                    5.88 - u * 8.01,
                    s * (1.15 + 1.86 * u + d.rng.uniform(-0.31, 0.42)),
                    0.19 + 0.327 * sin(3.21 * u) + d.rng.uniform(-0.18, 0.19),
                )
            else:
                p = (
                    0.48 - u * 3.86,
                    s * (0.63 + 0.94 * u + d.rng.uniform(-0.37, 0.33)),
                    0.187 + 0.164 * sin(3.74 * u) + d.rng.uniform(-0.114, 0.149),
                )
            plane(
                d,
                p,
                (w * 1.38, -s * w * 0.302, w * 0.327),
                (h * 0.283, s * h, h * 0.581),
                PEARL,
                d.rng.uniform(0.08, 0.369),
            )
    return d


if __name__ == "__main__":
    preview = "preview" in sys.argv
    for vehicle in GLASS:
        pane(vehicle).save("fleet_vfx_" + vehicle, ao=0, preview=preview)
    plume().save("fleet_vfx_plume", ao=0, preview=preview)
    wash().save("fleet_vfx_wash", ao=0, preview=preview)
