"""Numerical twin of SkylinePoses.h for authoring checks and cabin framing."""

from math import degrees, radians

import numpy as np
from dart_stage import matrix, pitch, roll, rotation

D = 2.40
TRACK = 2.84
HEIGHT = 9.60
CONTACT = (0.0, TRACK, HEIGHT)
DRIVE = (-4.85, TRACK, 8.15)
PIN = (0.0, 0.0, -0.64)
HOOK = (0.0, 0.0, 6.56)
AXLE = (0.751, 0.0, 0.401)
EYE = (0.0, 0.0, 1.57)
DISPLAY = (1.62, 0.0, 2.166)
PORTAL = 0.69
OUTSIDE = 5.39
STEPS = -10.22
DECK_START = -4.22
DECK_END = 4.36

DETAIL = {
    "skyline_car": 3,
    "skyline_trolley": 3,
    "skyline_wheel": 3,
    "skyline_gate": 3,
    "skyline_glass": 0,
    "skyline_segment": 0,
    "skyline_cursor": 0,
    "skyline_terminal": 3,
    "skyline_drive": 3,
}


def name_at(part, lod):
    step = min(lod, DETAIL[part])
    return part + (f"_lod{step}" if step else "")


def yaw(angle):
    return rotation([0.0, 0.0, 1.0], radians(angle))


def side(p, s):
    return p[0], s * p[1], p[2]


def cabin(slope=0.0, opening=0.0, swing=0.0, sway=0.0):
    free = 1.0 - np.clip(opening, 0.0, 1.0)
    r = pitch(free * np.clip(swing, -9.0, 9.0)) @ roll(free * np.clip(sway, -6.0, 6.0))
    return matrix(pitch(slope) @ PIN - r @ HOOK, r)


def digit(i):
    y = -0.598 + i * 0.080
    return (
        (y, 0.058, False),
        (y + 0.029, 0.029, True),
        (y + 0.029, -0.029, True),
        (y, -0.058, False),
        (y - 0.029, -0.029, True),
        (y - 0.029, 0.029, True),
        (y, 0.0, False),
    )


def instruments(frame, speed, progress):
    lit = (0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F)
    reading = min(int(abs(speed) * 3.6 + 0.5), 999)
    for end in (-1, 1):
        panel = frame @ matrix(r=yaw(0.0 if end > 0 else 180.0)) @ matrix(DISPLAY, pitch(19.0))
        for i, k in enumerate((100, 10, 1)):
            bits = lit[(reading // k) % 10]
            for j, (y, z, vertical) in enumerate(digit(i)):
                x = -0.004 if (bits >> j) & 1 else 0.019
                yield "skyline_segment", panel @ matrix((x, y, z), roll(90.0 if vertical else 0.0))
        position = 0.106 + 0.505 * np.clip(progress, 0.0, 1.0)
        yield "skyline_cursor", panel @ matrix((-0.006, position, -0.031))


def car(slope=0.0, travel=0.0, speed=0.0, opening=0.0, swing=0.0, sway=0.0, progress=0.0, passenger=False, glass=False):
    frame = cabin(slope, opening, swing, sway)
    truck = matrix(r=pitch(slope))
    yield "skyline_car", frame
    yield "skyline_trolley", truck
    angle = degrees(-travel / 0.355)
    slide = 0.349 + 0.697 * np.clip(opening, 0.0, 1.0)
    for sign in (-1, 1):
        yield "skyline_wheel", truck @ matrix((sign * 0.751, 0.0, 0.401), pitch(angle))
        for end in (-1, 1):
            yield "skyline_gate", frame @ matrix((end * slide, sign * 1.231, 0.0), yaw(0.0 if sign > 0 else 180.0))
    if glass:
        yield "skyline_glass", frame
    if passenger:
        yield from instruments(frame, speed, progress)


def station(travel=0.0):
    angle = degrees(-travel / 1.404)
    yield "skyline_terminal", matrix()
    for sign in (-1, 1):
        yield "skyline_drive", matrix(side(DRIVE, sign), pitch(sign * angle))
