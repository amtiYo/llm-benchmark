"""Flight deck, launch apron, access lights and stern stores."""

from math import cos, sin, tau

from drydock import X, Y, scale
from helios_access import stairs
from helios_gear import fixtures
from helios_detail import (
    Carrier, alloy, amber, beam, bronze, chalk, charcoal, cold, cream, deckgray, ice, metal,
    mint, navy, nickel, oil, orange, right_lamp, rubber, saffron, seal, seagreen, skid, slate,
    snow, tracks, turquoise,
)
from helios_layout import BEAM, DECK, FLIGHT, GUIDE, LAUNCH, SIDES, SPACING, STERN_GEAR


def pad(d):
    # The long axis of the white H points to the ship's bow. A broken
    # orange holding circle leaves clear compass marks at the four poles.
    with d.at(FLIGHT[:3]):
        d.dot((0., 0., 0.007), Y, X, 8.702, slate, d.choose(51, 35, 23, 16))
        d.flare((0., 0., 0.011), Y, X, 7.946, 8.17, cream, d.choose(68, 42, 26, 16))
        if d.near:
            d.flare((0., 0., 0.012), Y, X, 7.56, 7.644, ice, 48)
        if d.form:
            for i in range(4):
                d.flare((0., 0., 0.011), Y, X, 4.86, 5.385, amber, 12 if d.near else 5,
                        i*tau/4.+0.139, tau/4.-0.278)
        else:
            d.flare((0., 0., 0.013), Y, X, 4.81, 5.41, saffron, 12)
        for s in SIDES:
            d.mark((0., 1.845*s, 0.014), Y, X, 0.885, 6.393, snow)
            d.mark((0., 6.022*s, 0.014), Y, X, 1.56, 0.336, cream)
            d.mark((5.121*s, 0., 0.014), Y, X, 1.133, 0.486, cream)
        d.mark((0., 0., 0.014), Y, X, 2.806, 0.863, snow)
        if d.form:
            for s in SIDES:
                d.mark((0., 6.239*s, 0.017), Y, X, 0.121, 3.72, snow)
                d.mark((0., 6.52*s, 0.017), Y, X, 0.083, 2.106, amber)
            d.label((6.285, 0., 0.016), Y, X, "KITE", 0.879, chalk, width=0.793, slant=0.136)
            d.label((-6.395, 0., 0.016), Y, X, "01", 1.174, chalk, width=0.839, slant=0.136)
        if not d.near:
            return
        for i in range(20):
            a = tau*(i+0.5)/20
            x, y = 8.397*cos(a), 8.397*sin(a)
            if d.hi:
                d.rod((x, y, 0.003), (x, y, 0.074), 0.157, metal, 8)
                d.dot((x, y, 0.077), Y, X, 0.108, right_lamp, 8)
                for s in SIDES:
                    d.mark((x+0.132*s, y, 0.078), Y, X, 0.023, 0.024, nickel)
            else:
                d.mark((x, y, 0.028), Y, X, 0.239, 0.219, mint)
        for i in range(24):
            d.flare((0., 0., 0.015), Y, X, 7.199, 7.32, chalk, 1, i*tau/24., 0.071)
        for s in SIDES:
            for t in SIDES:
                d.mark((t*2.59, 5.675*s, 0.015), Y, X, 1.071, 0.121, chalk)
                d.mark((t*3.11, 5.425*s, 0.015), Y, X, 0.851, 0.083, chalk)
                if d.hi:
                    x, y = t*3.586, 3.693*s
                    d.dot((x, y, 0.017), Y, X, 0.151, seal, 10)
                    d.flare((x, y, 0.019), Y, X, 0.076, 0.108, nickel, 8)
                    d.mark((x, y, 0.021), Y, X, 0.041, 0.169, alloy)
        if d.hi:
            # Faded arcs of skid rubber, pale plate seams and scorch scuffs.
            for j in range(76):
                a = d.rng.uniform(0., tau)
                r = d.rng.uniform(1.38, 7.33)
                shade = tracks if j%3 != 0 else deckgray
                d.flare((0., 0., 0.0177+j*0.000024), Y, X, r, r+d.rng.uniform(0.018, 0.10),
                        shade, 2, a, d.rng.uniform(0.054, 0.35))
            for s in SIDES:
                for t in SIDES:
                    d.mark((t*3.78, s*1.958, 0.017), Y, X, 0.27, 0.292, cream)
            for x in (-5.85, -3.58, 0.66, 4.91):
                q = (8.57**2-x*x)**0.5
                d.mark((x, 0., 0.018), Y, X, q*2., 0.027, charcoal)


def approach(d):
    y = FLIGHT[1]
    if not d.form:
        return
    for s in SIDES:
        d.mark((-43.66, y+1.605*s, DECK+0.016), Y, X, 0.203, 7.58, ice)
        d.mark((-43.54, y+3.68*s, DECK+0.007), Y, X, 0.128, 7.66, amber)
        if d.near:
            d.mark((-43.81, y+3.00*s, DECK+0.011), Y, X, 0.114, 7.031, ice)
    if d.near:
        d.mark((-43.88, y, DECK+0.015), Y, X, 0.123, 6.959, cream)
        for i in range(5):
            x = GUIDE[0]+i*SPACING
            for s in SIDES:
                ys = y+s*BEAM
                d.box((x, ys, DECK+0.019), (0.277, 0.583, 0.041), charcoal, 0.012 if d.hi else 0., alloy)
                d.mark((x, ys, DECK+0.041), Y, X, 0.464, 0.123, oil)
                if d.hi:
                    d.mark((x, ys, DECK+0.042), Y, X, 0.389, 0.067, bronze)
                    d.mark((x+0.176, ys, DECK+0.012), Y, X, 0.533, 0.056, saffron)
        for i in range(4):
            x = -46.02+1.603*i
            d.plate((x, y, DECK+0.017), Y, X, [
                (-1.218, -0.317), (0., 0.347), (1.218, -0.317), (1.218, -0.547),
                (0., 0.117), (-1.218, -0.547)], chalk, True)


def sled(d):
    y = LAUNCH[1]
    # The stern is completely open between +Y 4.15 and 11.5.
    d.mark((-35.925, y, DECK+0.006), Y, X, 6.523, 23.79, skid)
    if not d.form:
        d.mark((-29.31, y, DECK+0.011), Y, X, 4.615, 6.473, seagreen)
        return
    d.mark((-30.945, y, DECK+0.012), Y, X, 5.361, 8.123, turquoise, 0.528)
    for s in SIDES:
        d.mark((-35.884, y+s*2.963, DECK+0.01), Y, X, 0.192, 23.38, cream)
        d.mark((-41.24, y+s*1.232, DECK+0.01), Y, X, 0.379, 12.856, charcoal)
        for j in range(4):
            x = -33.89+j*1.951
            d.mark((x, y+s*2.32, DECK+0.014), Y, X, 0.142, 1.38, cream)
        d.mark((-31., y+s*3.101, DECK+0.019), Y, X, 1.22, 0.253, orange)
    d.mark((-27.33, y, DECK+0.014), Y, X, 4.474, 0.137, cream)
    d.mark((-34.53, y, DECK+0.014), Y, X, 4.474, 0.132, cream)
    d.mark((-47.81, y, DECK+0.014), Y, X, 6.621, 0.191, orange)
    d.label((-30.525, y, DECK+0.018), Y, X, "02", 1.95, chalk, width=0.767)
    for i in range(4):
        x = -38.19-i*2.446
        d.plate((x, y, DECK+0.017), Y, X, [
            (-1.747, 0.413), (0., -0.512), (1.747, 0.413), (1.747, 0.774),
            (0., -0.151), (-1.747, 0.774)], saffron, True)
    if not d.near:
        return
    d.label((-25.605, y, DECK+0.015), Y, X, "LAUNCH", 0.824, chalk, width=0.67, spacing=0.22, slant=0.117)
    d.label((-36.27, y, DECK+0.015), (0., -1., 0.), (-1., 0., 0.), "LAUNCH", 0.812, chalk,
            width=0.711, spacing=0.234, slant=0.118)
    for s in SIDES:
        for i in range(13):
            x = -46.93+i*1.73
            d.mark((x, y+s*2.618, DECK+0.014), Y, X, 0.199, 0.611, orange)
            if d.hi:
                d.mark((x, y+s*2.421, DECK+0.014), Y, X, 0.142, 0.751, rubber)
        if d.hi:
            for j in range(3):
                track = y+s*(1.16+j*0.062)
                d.mark((-41.51, track, DECK+0.012), Y, X, 0.036, 11.912, tracks)
            for j in range(6):
                x = -47.37+3.92*j
                d.box((x, y+s*3.258, DECK+0.041), (0.381, 0.182, 0.089), navy, 0.021, metal)
                d.mark((x, y+s*3.258, DECK+0.087), Y, X, 0.115, 0.213, beam)
    for x in (-38.91, -43.94):
        d.caution((x, y+3.665, DECK+0.013), X, (0., -1., 0.), 4.061, 0.409, 8)


def edge(d):
    # The aft edge is open at the air and surface launch corridors.
    for y0, y1 in ((-15.31, -10.38), (-0.68, 4.092), (11.52, 15.31)):
        d.rail((-47.86, y0, DECK), (-47.86, y1, DECK), orange)
        if d.near:
            d.caution((-47.39, (y0+y1)*0.5, DECK+0.009), Y, X, y1-y0-0.032, 0.223, 8)
    if d.near:
        for s in SIDES:
            d.mark((-28.54, 14.881*s, DECK+0.011), Y, X, 0.886, 3.71, navy)
            d.label((-28.54, 14.881*s, DECK+0.014), scale(X, s), scale(Y, -s), "SEA",
                    0.418, cold, width=0.821, spacing=0.235)
        d.mark((-23.749, 2.795, DECK+0.014), Y, X, 1.115, 1.119, navy)
        d.sun((-23.749, 2.795, DECK+0.017), Y, X, 0.84, saffron, ice)
        d.mark((-44.11, -9.959, DECK+0.011), Y, X, 0.483, 6.638, orange)
        d.mark((-45.982, 3.697, DECK+0.011), Y, X, 0.403, 2.764, amber)


def build(level):
    d = Carrier(level, 6202)
    stairs(d)
    edge(d)
    pad(d)
    approach(d)
    sled(d)
    fixtures(d, STERN_GEAR, DECK)
    d.chips(219)
    return d
