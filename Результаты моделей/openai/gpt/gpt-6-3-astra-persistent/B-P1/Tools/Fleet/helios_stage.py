"""Motion and instancing shared by offline model tests and the inspection studio."""

from math import cos, fmod

from helios_layout import AFT_RADAR, GUIDE, MAIN_RADAR, MAST_LIGHTS, SONAR, SPACING
from instrument_stage import apply, frame, unit

STATIC = ("helios", "helios_aft", "helios_bay", "helios_bow", "helios_bridge")
DETAIL = {name: 3 for name in STATIC}
DETAIL.update(helios_radar=3, helios_flash=0, helios_guide=0, helios_echo=0)


def asset(name, level):
    detail = min(level, DETAIL[name])
    return name + (f"_lod{detail}" if detail else "")


def smooth(t):
    x = unit(t)
    return x*x*(3.-2.*x)


def visibility(range_sq, full, far):
    return smooth((far**2-range_sq)/(far**2-full**2))


def pulse(phase):
    return smooth((cos(phase)-0.56)/0.44)


def parts(time, range_sq=0.):
    for name in STATIC:
        yield name, frame()
    if range_sq >= 920.**2:
        return
    main = fmod(time*78.+24., 360.)
    aft = fmod(time*-117.-19., 360.)
    size = max(0.003, visibility(range_sq, 750., 920.))
    yield "helios_radar", frame(*MAIN_RADAR, turn=main, scale=(size,)*3)
    yield "helios_radar", frame(*AFT_RADAR, turn=aft, scale=(0.747*size,)*3)
    if range_sq >= 750.**2:
        return
    light = visibility(range_sq, 625., 750.)
    for i, site in enumerate(MAST_LIGHTS):
        phase = time*4.314 + (3.14159265 if i == 2 else 0.)
        gain = max(0.003, light*(0.113+0.887*pulse(phase)))
        yield "helios_flash", frame(*site, scale=(gain,)*3)
    if range_sq >= 330.**2:
        return
    approach = visibility(range_sq, 260., 330.)
    for i in range(5):
        flux = approach*pulse(time*7.15-i*1.063)
        yield "helios_guide", frame(GUIDE[0]+i*SPACING, GUIDE[1], GUIDE[2]-0.094*(1.-flux))
    if range_sq >= 100.**2:
        return
    gain = visibility(range_sq, 80., 100.)
    yield "helios_echo", frame(*SONAR[:2], SONAR[2]-0.133*(1.-gain), turn=main)
