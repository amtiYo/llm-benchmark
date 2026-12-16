"""Model-space DART pose for offline renders, clearance and contact tests.

These transformations duplicate DartPoses.h in metres for authoring checks.
"""

from math import asin, atan2, cos, radians, sin, sqrt

import dart
import numpy as np
from dart import DISPLAY, FRONT, HEAD, HIGH, LOW, REAR, SWING, UP

EYE = dart.EYE

CORE = ("dart", "dart_fork", "dart_axle", "dart_arm", "dart_shock", "dart_front", "dart_rear", "dart_stand")


def rotation(axis, angle):
    v = np.asarray(axis, dtype=float)
    x, y, z = v / np.linalg.norm(v)
    c = cos(angle)
    s = sin(angle)
    return (
        c * np.eye(3) + (1.0 - c) * np.outer((x, y, z), (x, y, z)) + s * np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    )


def matrix(p=(0.0, 0.0, 0.0), r=None, s=None):
    out = np.eye(4)
    if r is not None:
        out[:3, :3] = r
    if s is not None:
        out[:3, :3] *= s
    out[:3, 3] = p
    return out


def pivot(p, r):
    return matrix(p - r @ p, r)


def apply(m, v):
    return v @ m[:3, :3].T + m[:3, 3]


def orientation(a, b):
    v = np.asarray(a, dtype=float)
    q = np.asarray(b, dtype=float)
    normal = np.cross(v, q)
    if np.linalg.norm(normal) < 1.0e-10:
        return np.eye(3)
    return rotation(normal, atan2(np.linalg.norm(normal), v @ q))


def pitch(deg):
    return rotation([0, -1, 0], radians(deg))


def roll(deg):
    return rotation([-1, 0, 0], radians(deg))


def steering(steer):
    return pivot(HEAD, rotation(UP, radians(np.clip(steer, -1.0, 1.0) * 28.0)))


def fork(steer, front):
    return matrix(np.asarray(UP) * np.clip(front, -0.06, 0.105)) @ steering(steer)


def swing(rear):
    axis = np.subtract(REAR, SWING)
    length = np.linalg.norm(axis)
    shift = asin((axis[2] + np.clip(rear, -0.06, 0.105)) / length) - asin(axis[2] / length)
    return pivot(SWING, rotation((0, 1, 0), shift))


def damper(rear):
    low = apply(swing(rear), LOW)
    link = HIGH - low
    return matrix(low, orientation((0, 0, 1), link), [1.0, 1.0, np.linalg.norm(link) / 0.34])


def mount(steer, front, rear, lean):
    top = fork(steer, front)
    a = apply(top, FRONT)
    b = apply(swing(rear), REAR)
    normal = roll(lean)[2]
    h2 = 0.071 + 0.276 * sqrt(max(0.0, 1.0 - normal[1] ** 2))
    adjust = np.eye(3)
    correction = 0.0
    for _ in range(3):
        h1 = 0.056 + 0.308 * sqrt(max(0.0, 1.0 - (normal @ adjust @ top[:3, 1]) ** 2))
        delta = adjust @ (a - b)
        correction += (h1 - h2 - normal @ delta) / (delta[0] * normal[2])
        adjust = rotation((0, -1, 0), correction)
    height = (h2 - normal @ adjust @ b) / normal[2]
    return matrix(r=roll(lean)) @ matrix((0, 0, height), adjust)


def lcd(kmh, charge):
    yield "needle", matrix((-0.0047, -0.076, 0.003), roll(-124.0 + 248.0 * np.clip(kmh / 180.0, 0.0, 1.0)), 0.86)
    values = [0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F]
    for i, c in enumerate(f"{int(min(999, round(abs(kmh)))):03d}"):
        bits = values[int(c)]
        y = 0.036 + i * 0.039
        parts = [
            (y, 0.051, 0),
            (y + 0.0135, 0.0375, 90),
            (y + 0.0135, 0.0105, 90),
            (y, -0.003, 0),
            (y - 0.0135, 0.0105, 90),
            (y - 0.0135, 0.0375, 90),
            (y, 0.024, 0),
        ]
        for j, (u, v, angle) in enumerate(parts):
            yield "dart_segment", matrix((-0.0021 if bits & (1 << j) else 0.005, u, v), roll(angle))
    for j in range(10):
        yield (
            "dart_segment",
            matrix((-0.0021 if charge * 10.0 > j else 0.005, 0.022 + 0.012 * j, -0.047), roll(90.0), (1.0, 0.73, 1.0)),
        )


def parts(
    steer=0.0,
    front=0.0,
    rear=0.0,
    spin=0.0,
    lean=0.0,
    kmh=0.0,
    charge=0.84,
    cockpit=False,
    boost=False,
    vfx=True,
    parked=False,
):
    chassis = mount(steer, front, rear, lean)
    head = steering(steer)
    slider = fork(steer, front)
    arm = swing(rear)
    yield "dart", chassis
    yield "dart_fork", chassis @ head
    yield "dart_axle", chassis @ slider
    yield "dart_arm", chassis @ arm
    yield "dart_shock", chassis @ damper(rear)
    yield "dart_front", chassis @ slider @ matrix(FRONT, pitch(spin))
    yield "dart_rear", chassis @ arm @ matrix(REAR, pitch(spin))
    if parked:
        yield "dart_stand", chassis
    if cockpit:
        dash = chassis @ head @ matrix(DISPLAY, pitch(-31.0))
        for name, pose in lcd(kmh, charge):
            yield name, dash @ pose
    elif vfx:
        yield "vfx_dart", chassis @ head
        if boost:
            for s in (-1, 1):
                yield "vfx_plume", chassis @ matrix((-0.894, s * 0.128, 0.899), s=(0.217, 0.277, 0.238))
