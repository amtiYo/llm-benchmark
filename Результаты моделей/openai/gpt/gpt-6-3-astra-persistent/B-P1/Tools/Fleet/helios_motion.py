"""Moving marine antenna, approach run, rotating luminous plot and mast beacon."""

from math import tau

from drydock import ORIGIN, X, Y, Z, corner_rect, light, scale
from helios_detail import (
    Carrier, alloy, aqua, beam, chalk, cream, day, gray, ice, metal, mint, navy, nickel,
    port_lamp, rescue, teal, track, white,
)
from helios_layout import BEAM, SIDES


def scanner(level):
    """Elevated scan bar, common to the mast and the reduced aft arch."""
    d = Carrier(level, 628)
    n = d.choose(18, 12, 8, 6)
    d.rod((0., 0., -0.084), (0., 0., 0.438), 0.439, gray, n)
    if d.form:
        d.rod((0., 0., 0.083), (0., 0., 0.263), 0.491, rescue, n, caps=False)
        d.prism((0., 0., 0.433), X, Y, corner_rect(0.581, 0.761, 0.147), 0.301,
                navy, 0.046 if d.hi else 0., alloy)
    if not d.form:
        d.box((0., 0., 0.798), (0.532, 5.57, 0.642), cream)
        return d
    profile = [(-2.798, 0.797), (-2.651, 0.513), (2.647, 0.513), (2.795, 0.796),
               (2.682, 1.063), (-2.67, 1.063)]
    d.prism(ORIGIN, Y, Z, profile, 0.534, ice, 0.038 if d.hi else 0., nickel)
    for s in SIDES:
        d.mark((s*0.269, 0., 0.804), scale(Y,-s), Z, 4.18, 0.291, navy if s > 0 else teal)
        d.box((0., s*2.412, 0.788), (0.551, 0.324, 0.564), rescue)
        if not d.near:
            continue
        d.inscription((s*0.274, 0., 0.802), scale(X,s), "HELIOS", 0.211, chalk, width=0.764,
                      spacing=0.218, slant=0.121)
        for t in SIDES:
            d.mark((s*0.273, t*1.516, 0.803), scale(Y, -s), Z, 0.83, 0.089, aqua)
            if d.hi:
                d.bolt((s*0.274, t*2.405, 0.811), scale(X, s), 0.074)
        if d.hi:
            d.box((0., s*1.963, 1.062), (0.254, 0.391, 0.078), gray, 0.013, nickel)
            d.box((0., s*0.779, 0.507), (0.494, 0.163, 0.18), metal)
            d.mark((0., s*2.401, 1.074), Y, X, 0.229, 0.411, cream)
    return d


def beacon(level=0):
    d = Carrier(level, 626)
    d.lathe(ORIGIN, Z, [(-0.027, 0.114), (0.032, 0.155), (0.118, 0.155), (0.207, 0.061)],
            port_lamp, 8, [port_lamp, light("ff4926", 12.21), port_lamp], (None, beam))
    return d


def threshold(level=0):
    d = Carrier(level, 622)
    for s in SIDES:
        with d.at((0., s*BEAM, 0.)):
            d.box((0., 0., 0.009), (0.132, 0.463, 0.042), beam, omit=(-3,))
            d.mark((0., 0., 0.034), Y, X, 0.396, 0.095, day)
    return d


def sweep(level=0):
    d = Carrier(level, 621)
    # A phosphor sweep with a fading tail, rendered as arcs rather than
    # transparent polygons. The small gaps preserve the underlying graticule.
    tints = (track, track, light("43c08d", 0.811), mint)
    for i, tint in enumerate(tints):
        # Positive UE yaw travels from +X towards +Y. The tail follows
        # behind the radial line, on its negative-Y side.
        a = (4.-i)*0.083-0.067
        for r, tail in ((0.155, 0.281), (0.324, 0.491), (0.533, 0.696)):
            d.flare((0., 0., 0.), Y, X, r, tail, tint, 1, tau*0.25+a, 0.067)
    d.mark((0.351, 0., 0.002), Y, X, 0.018, 0.69, mint)
    d.dot((0.021, 0., 0.003), Y, X, 0.037, white, 8)
    d.dot((0.697, 0., 0.003), Y, X, 0.024, white, 8)
    return d


MOVING = {
    "helios_radar": scanner,
    "helios_flash": beacon,
    "helios_guide": threshold,
    "helios_echo": sweep,
}
