"""HALCYON 82 offline staging. Matches Source/Riptide/HalcyonPoses.h in metres."""

from math import atan2, degrees, radians, sin, sqrt

import numpy as np
from dart_stage import matrix, pitch, roll, rotation

# Number of reductions following the highest detail level.
DETAILS = {
    "halcyon": 3,
    "halcyon_pod": 3,
    "halcyon_left": 3,
    "halcyon_right": 3,
    "halcyon_flap": 2,
    "halcyon_door": 3,
    "halcyon_hoist": 2,
    "halcyon_cables": 0,
    "halcyon_lamp": 2,
    "halcyon_beacon": 0,
}
RELEASE = (0.0, 0.0, -4.96)
LAMP = (13.05, 0.0, -2.61)
ROTOR = (3.841, 0.0, 0.0)
FRONT = (7.94, 11.92, 2.14)
AFT = (-8.92, 16.49, 3.36)
TIP = (-10.59, 14.89, 3.23)
FLAP = (-11.68, 8.48, 2.94)
HINGE = (0.0, 2.19, -3.18)
FLASH = (3.75, 4.012, -2.95)


def name_at(name, level):
    detail = min(level, DETAILS.get(name, 0))
    return name + (f"_lod{detail}" if detail else "")


def smooth(a, b, t):
    f = min(1.0, max(0.0, (t - a) / (b - a)))
    return f * f * (3.0 - 2.0 * f)


def window(t, a, b, c, d):
    return smooth(a, b, t) * (1.0 - smooth(c, d, t))


def yaw(angle):
    return rotation([0, 0, 1], radians(angle))


def mirror(p, side):
    return p[0], p[1] * side, p[2]


def projector(target):
    x, y, z = np.subtract(target, LAMP)
    phi = min(-18.0, degrees(atan2(z, sqrt(x * x + y * y))))
    return matrix(LAMP, yaw(degrees(atan2(y, x))) @ pitch(phi))


def pulse(time):
    t = (time + 1.68) % 1.68
    return 0.08 + 0.92 * (window(t, 0.01, 0.10, 0.19, 0.29) + 0.82 * window(t, 0.32, 0.39, 0.46, 0.56))


def cargo(t):
    angle = -147.0 * window(t, -3.2, -1.85, 1.73, 3.19)
    for side in (-1, 1):
        turn = yaw(0.0 if side > 0 else 180.0) @ roll(angle)
        yield "halcyon_door", matrix(mirror(HINGE, side), turn)
    if angle == 0.0:
        return
    travel = window(t, -1.59, -0.12, 0.17, 1.62)
    height = -1.69 + (RELEASE[2] + 1.69) * travel
    yield "halcyon_hoist", matrix((0, 0, height + 0.64))
    start = height + 0.82
    yield "halcyon_cables", matrix((0, 0, start), s=(1.0, 1.0, 0.89 - start))
    if t < 0.0:
        yield "town_chest", matrix((0, 0, height - 0.32), s=(1.44,) * 3)


def flight(t, time, bank):
    lift = window(t, -8.0, -1.0, 0.3, 5.9)
    tilt = max(-1.0, min(bank / 38.0, 1.0))
    for side in (-1, 1):
        for aft, at in enumerate((FRONT, AFT)):
            phi = 20.5 + 44.0 * lift + 2.0 * aft - 3.5 * side * tilt
            pod = matrix(mirror(at, side), pitch(phi))
            yield "halcyon_pod", pod
            hand = side * (1 - 2 * aft)
            spin = time * (843.0 if aft else 864.0) + 47.0 * aft + 3.0 * sin(time * 2.7 + side * 1.3)
            yield "halcyon_right" if hand > 0 else "halcyon_left", pod @ matrix(ROTOR, roll(hand * spin))
        down = 2.0 + 21.0 * lift - 16.0 * side * tilt
        yield "halcyon_flap", matrix(mirror(FLAP, side), pitch(down))


def parts(t=-0.21, time=0.167, bank=0.0, target=(0.0, 0.0, -170.0)):
    yield "halcyon", matrix()
    yield from flight(t, time, bank)
    yield from cargo(t)
    yield "halcyon_lamp", projector(target)
    for side in (-1, 1):
        blink = pulse(time + (0.84 if side < 0 else 0.0))
        m = matrix(mirror(FLASH, side), s=(blink,) * 3)
        yield "halcyon_beacon", m
