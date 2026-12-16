"""First-person instrument layout and poses in vehicle metres."""

from dataclasses import dataclass
from math import floor

import numpy as np
from halcyon_stage import matrix, pitch, roll, yaw

NAMES = ("rover", "boat", "vtol")
EYES = ((-0.165, 0., 1.603), (-0.864, 0., 1.751), (2.234, 0., 2.021))
SPEED = (40.88, 51.392, 68.62)
KITE_POD = (2.964, 0.451, 1.555)
DIAL = ((0.4133, 0.179, 1.250, 0.0, 0.8), (-0.2177, 0.248, 1.357, 0.0, 1.025),
        (2.892945, 0.337901, 1.581, 21.6, 1.1125))
SCALE = (0.648, 0.662, 0.750)
STATUS = (0.48, 0.57, 0.581)
HOT_CELL = "panel_amber"
ICE_CELL = "ray_cell"
GLOVE = ("suit_drive", "suit_drive", "suit_stick")
RIG = ("rover_cabin", "boat_cabin", "vtol_cabin", "rover_yoke", "boat_yoke", "panel_amber",
       "panel_trim", "panel_stick_l", "panel_stick_r", "panel_horizon", "panel_bank", "panel_heading")


@dataclass(frozen=True)
class State:
    kind: int = 0
    steer: float = 0.
    thrust: float = 0.
    speed: float = 0.
    charge: float = 1.
    hull: float = 1.
    pitch: float = 0.
    roll: float = 0.
    climb: float = 0.
    altitude: float = 0.
    boost: bool = False
    heading: float = 0.0


def unit(x):
    return min(1., max(0., x))


def swing(x):
    return min(1., max(-1., x))


def frame(x=0., y=0., z=0., tilt=0., bank=0., turn=0., scale=(1., 1., 1.)):
    return matrix((x, y, z), yaw(turn) @ pitch(tilt) @ roll(bank), scale)


def at(d, pose):
    return d.at(tuple(pose[:3, 3]), tuple(map(tuple, pose[:3, :3].T)))


def control(state, s):
    turn = swing(state.steer)
    if state.kind == 2:
        tilt = 4.5*swing(state.pitch/22.) if s > 0 else -5.*swing(state.thrust)
        return frame(2.672, s*0.387, 1.267, tilt, (6. if s > 0 else 1.5)*turn)
    if state.kind == 1:
        return frame(-0.326, 0., 1.266, bank=60.*turn)
    return frame(0.334, 0., 1.169, bank=35.*turn)


def local_grip(kind, s):
    return (frame(-0.011, s*0.183, 0.052, 7., -10.*s),
            frame(-0.008, s*0.173, 0.059, 2., -19.*s),
            frame(-0.035, 0., 0.346, 26., 10.*s, -6.*s))[kind]


def grip(state, s):
    return control(state, s) @ local_grip(state.kind, s)


def pedal(kind, s):
    return matrix(EYES[kind]) @ frame(0.525, 0.174*s, -1.112, 18., 0., 5.*s)


def glove(state, s):
    return grip(state, s) @ frame(-0.080, (0.082 if state.kind == 2 else 0.061)*s)


def pod(s):
    return frame(KITE_POD[0], s*KITE_POD[1], KITE_POD[2], turn=21.6*s)


def centre(kind):
    return (frame(0.425, 0., 1.354, -17.),
            frame(-0.247, 0., 1.533, -17.),
            frame(2.899, 0., 1.536, -34.))[kind]


def status(kind, s):
    if kind == 2:
        return pod(s) @ frame(-0.158, 0.106*s, 0.165, -19.)
    if kind == 1:
        return frame(-0.239, 0.441*s, 1.387, -15., 0., 21.*s)
    return frame(0.382, 0.366*s, 1.293, -14., 0., 24.*s)


def compass(kind):
    if kind == 2:
        return centre(kind) @ frame(0.081, 0., 0.119)
    return frame(-0.123, 0.287, 1.518, -15., 0., 20.)


def trim(s, state):
    return frame(-0.311, s*0.590, 1.213, 7.5 - 12.*swing(state.thrust) + 2.5*s*state.steer)


def display(kind, altitude=False):
    return centre(kind) @ (frame(y=-0.005, z=-0.008), frame(y=-0.023, z=-0.008),
                           frame(y=0.158 if altitude else -0.158, z=-0.002))[kind]


def cell(lit, y, z, width, height, vertical=False):
    return frame(-0.0029 if lit else 0.010, y, z, bank=90. if vertical else 0., scale=(1., width, height))


def segments(k):
    for i in range(3):
        y = (i-1)*0.063*k
        for bit, (a, b) in enumerate(((0, 2), (1, 1), (1, -1), (0, -2), (-1, -1), (-1, 1), (0, 0))):
            yield i, bit, y+0.022*k*a, 0.022*k*b, a != 0


def number(target, value, k, warm=False):
    digits = (63, 6, 91, 79, 102, 109, 125, 7, 127, 111)
    v = min(999, max(0, floor(value+0.5)))
    for i, bit, y, z, up in segments(k):
        bits = digits[(v//(100, 10, 1)[i]) % 10]
        # Leading positions clear when the value drops below 100 or 10.
        on = v >= (100, 10, 0)[i] and (bits >> bit) & 1
        yield HOT_CELL if warm else ICE_CELL, target @ cell(on, y, z, k, k, up)


def parts(st):
    k = st.kind
    name = NAMES[k]
    yield name+"_cabin", matrix()
    yield "vfx_"+name, matrix()
    if k < 2:
        yield name+"_yoke", control(st, 1)
    else:
        yield "panel_stick_l", control(st, -1)
        yield "panel_stick_r", control(st, 1)
    if k > 0:
        yield "panel_heading", compass(k) @ frame(turn=st.heading)
    x, y, z, a, r = DIAL[k]
    speed = unit(abs(st.speed)/SPEED[k])
    for s in (-1, 1):
        pct = unit(st.hull if s < 0 else st.charge)
        read = 0.39+0.41*speed + 0.009*st.climb - s*st.steer*0.116 if k == 2 else speed if s < 0 else st.charge
        yield "needle", frame(x, y*s, z, bank=-124.+248.*unit(read), turn=a*s, scale=(r, r, r))
        if k == 1:
            yield "panel_trim", trim(s, st)
        screen = status(k, s)
        scale = STATUS[k]
        yield from number(screen @ frame(y=-0.006, z=-0.002), pct*100., scale, s > 0)
        yield HOT_CELL if s > 0 else ICE_CELL, screen @ cell(
            pct > 0.001, -0.093*scale*(1.-pct), -0.071*scale, max(0.01, 4.8*scale*pct), 1.23*scale)
        warning = st.boost if s > 0 else st.hull <= 0.25
        yield HOT_CELL, screen @ cell(warning, 0.074*scale, 0.070*scale, 0.702*scale, 1.25*scale)
    yield from number(display(k), abs(st.speed)*3.6, SCALE[k])
    mid = centre(k)
    if k == 2:
        yield from number(display(k, True), st.altitude, SCALE[k])
        yield "panel_horizon", mid @ frame(0.025, bank=-st.roll) @ frame(tilt=st.pitch)
        yield "panel_bank", mid @ frame(-0.025, bank=-st.roll)
        yield ICE_CELL, mid @ cell(True, 0.246, 0.066*swing(st.climb/18.), 0.323, 0.884)
    else:
        yield ICE_CELL, mid @ cell(True, 0.097*swing(st.steer), 0.032, 0.325, 0.727, True)


def hands(st):
    name = GLOVE[st.kind]
    for s in (-1, 1):
        yield (name+"_l" if s < 0 else name+"_r"), glove(st, s)


def apply(m, v):
    return np.asarray(v) @ m[:3, :3].T + m[:3, 3]
