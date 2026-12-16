"""RAY 08 model-space assembly and onboard display, matching RayPoses.h."""

from math import floor

from halcyon_stage import matrix, mirror, pitch, roll, yaw

EYE = (-0.117, 0.0, 1.696)
HIPS = (-0.183, 0.0, 1.012)
PEDAL = (0.496, 0.209, 0.583)
LEVER = (0.385, 0.312, 1.04)
HANDLE = (-0.058, 0.0, 0.297)
FAN = (-1.809, 0.804, 1.595)
LIFT = (-2.093, 0.0, 1.595)
RUDDER = (-2.351, 0.804, 1.595)
BOOST = (-2.136, 0.804, 1.595)
DISPLAY = (0.589, 0.0, 1.323)
SCALE = 0.076
DRIVE = {
    "ray": 3,
    "ray_skirt": 3,
    "ray_fan_l": 3,
    "ray_fan_r": 3,
    "ray_rudder": 3,
    "ray_lift": 3,
    "ray_lever": 3,
    "ray_gain": 2,
    "ray_cabin": 0,
    "ray_cell": 0,
}
WRECK = {"ray_scar": 3, "ray_impeller": 2, "ray_fin": 2}
DETAILS = {**DRIVE, **WRECK}


def name_at(name, level):
    detail = min(level, DETAILS.get(name, 0))
    return name + (f"_lod{detail}" if detail else "")


def apply(m, v):
    return v @ m[:3, :3].T + m[:3, 3]


def clamp(v, low=-1.0, high=1.0):
    return min(high, max(low, v))


def mount(lift):
    return matrix((0.0, 0.0, clamp(lift) * SCALE))


def lever(s, steer, thrust):
    tip = 12.5 * s * clamp(steer) - 7.5 * clamp(thrust)
    return matrix(mirror(LEVER, s), roll(s * 8.0) @ pitch(tip))


def grip(s, steer, thrust):
    return lever(s, steer, thrust) @ matrix(HANDLE, pitch(17.0))


def pedal(s):
    return matrix(mirror(PEDAL, s), yaw(s * 4.0) @ pitch(11.0))


def instruments(steer, thrust, lift, speed, charge, boost):
    screen = matrix(DISPLAY, pitch(-25.0))
    fill = clamp(0.42 + 0.29 * abs(speed) / 55.0 + 0.066 * clamp(thrust) + 0.31 * lift, 0.0)
    for s, value in ((-1, fill), (1, charge)):
        spin = -124.0 + 248.0 * clamp(value, 0.0)
        yield "needle", screen @ matrix((-0.0107, s * 0.259, 0.0), roll(spin), (1.147,) * 3)

    def cell(y, z, vertical, on, w=1.0, h=1.0):
        pos = (-0.0031 if on else 0.009, y, z)
        return "ray_cell", screen @ matrix(pos, roll(90.0 if vertical else 0.0), (1.0, w, h))

    speed = min(999, floor(abs(speed) * 3.6 + 0.5))
    digits = (63, 6, 91, 79, 102, 109, 125, 7, 127, 111)
    for j in range(3):
        bits = digits[(speed // (100, 10, 1)[j]) % 10]
        y = -0.084 + 0.063 * j
        for bit, (a, b) in enumerate(((0, 2), (1, 1), (1, -1), (0, -2), (-1, -1), (-1, 1), (0, 0))):
            yield cell(y + a * 0.022, 0.006 + b * 0.022, a != 0, (bits >> bit) & 1)
    yield cell(0.119 * clamp(steer), 0.077, True, True, 0.321, 0.77)
    for s in (-1, 1):
        flow = 0.5 + 0.5 * clamp(0.68 * thrust - s * 0.32 * steer)
        yield cell(s * (0.090 - 0.044 * flow), -0.078, False, True, 0.275 + 2.26 * flow, 1.012)
    yield cell(0.108, 0.003, False, boost, 0.801, 1.206)


def parts(steer=0.0, thrust=0.0, spin=0.0, lift=0.0, speed=0.0, charge=1.0, cockpit=False, boost=False):
    steer, thrust, lift = map(clamp, (steer, thrust, lift))
    yield "ray", matrix()
    dh = SCALE * lift
    yield "ray_skirt", matrix((0.0, 0.0, -dh), s=(1.0, 1.0, 1.0 + dh / 0.55))
    yield "ray_lift", matrix(LIFT, pitch(26.0 * lift + 4.0 * thrust))
    for s in (-1, 1):
        rotor = roll(s * spin + (16.0 if s < 0 else 0.0))
        yield "ray_fan_l" if s < 0 else "ray_fan_r", matrix(mirror(FAN, s), rotor)
        yield "ray_rudder", matrix(mirror(RUDDER, s), yaw(-31.0 * steer))
        yield "ray_lever", lever(s, steer, thrust)
        if boost:
            yield "ray_gain", matrix(mirror(BOOST, s), roll(s * spin * 0.25))
    if cockpit:
        yield "ray_cabin", matrix()
        yield from instruments(steer, thrust, lift, speed, charge, boost)
