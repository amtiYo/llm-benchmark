"""Quarter swim ladders, pilot stairs and illuminated wayfinding for HELIOS."""

from drydock import NZ, X, Y, Z, add, mix, move, scale
from helios_detail import (
    alloy, amber, bronze, chalk, charcoal, cold, coral, cream, dusk, gray, ice, lit, metal,
    mint, navy, nickel, orange, saffron, seal, skid, slate, teal, white,
)
from helios_layout import BAY, DECK, GANGWAY, LANDINGS, LIP, RISE, RUN, SIDES, STAIRS


def step_run(d, run):
    sign = run.direction
    w = run.width
    wet = run.z < 0.
    start = run.x, run.y, run.z
    end = run.head, run.y, run.top
    if d.near:
        # A painted nose and a separate gritted tread top survive close
        # inspection from the waterline and from directly over the steps.
        for j, (x, y, z) in enumerate(run.treads()):
            d.box((x, y, z-RISE*0.5), (RUN, w, RISE), dusk if j%2 else slate,
                  omit=(-3, -2, 2, sign))
            d.mark((x-sign*0.21, y, z+0.004), Y, X, w-0.079, 0.147, saffron if j%4 else ice)
            if not d.hi:
                continue
            d.mark((x+sign*0.079, y, z+0.004), Y, X, w-0.19, 0.376, skid)
            for i in range(3):
                d.mark((x+sign*(i*0.117-0.042), y, z+0.007), Y, X, w-0.264, 0.034, metal)
            pos = x-sign*0.304, y, z-0.102
            right = scale(Y, sign)
            d.mark(pos, right, Z, w-0.154, 0.075, seal)
            for s in SIDES:
                d.mark(add(pos, (-sign*0.002, s*(w*0.5-0.331), 0.)), right, Z,
                       0.373, 0.04, cold if j%3 == 0 else alloy)
            if j in (3, 10, 17) and not wet:
                d.label(add(pos, (-sign*0.006, 0., -0.019)), right, Z, "UP", 0.119, ice, width=0.742)
            elif j in (5, 14, 23) and wet:
                d.label(add(pos, (-sign*0.006, 0., -0.019)), right, Z, "62", 0.119, chalk, width=0.702)
        d.bar(move(start, NZ, 0.021), move(end, NZ, 0.021), w-0.11, 0.056, charcoal)
    else:
        d.bar(start, end, w, 0.32, gray)
    if not d.form:
        return
    for s in SIDES:
        a, b = [move(p, Y, s*(w*0.5-0.021)) for p in (start, end)]
        d.bar(a, b, 0.122, 0.396, navy, 0.017 if d.hi else 0., edge=metal)
        d.rail(move(a, Z, 0.094), move(b, Z, 0.094), saffron if wet else amber, toe=False, gap=1.81)
        if d.near:
            d.bar(move(a, Z, 0.169), move(b, Z, 0.169), 0.135, 0.091, amber)
            d.bar(move(a, Z, -0.151), move(b, Z, -0.151), 0.141, 0.086, alloy)
        if d.hi:
            for end_name, tang in ((a, -1), (b, 1)):
                # Domed joiners cap the metal tube at the landings.
                p = move(end_name, Z, 1.139)
                q = add(p, (sign*tang*0.037, 0., tang*0.0148))
                d.rod(p, q, 0.051, bronze, 8, 0.013, nickel)
            for i in range(0, run.count, 3):
                p = mix(a, b, (i+0.5)/run.count)
                d.bolt(move(p, Y, s*0.063), scale(Y, s), 0.046, nickel)
            for i in (0.201, 0.578, 0.917):
                p = move(mix(a, b, i), Z, 0.519)
                d.box(p, (0.57, 0.154, 0.155), metal)
                d.mark(move(p, Y, -s*0.079), scale(X, -s), Z, 0.471, 0.081, lit)
    # Trusses extend to the outer hull on the lower flights and into the
    # hangar wall at the bridge gallery. The route runs between both rails.
    side = 1. if run.y > 0 else -1.
    for i in range(4 if d.near else 2):
        t = (i+0.63)/(4. if d.near else 2.)
        p = mix(start, end, t)
        p = move(p, Z, -0.209)
        outer = move(p, Y, side*(w*0.5+0.034))
        bearing = wet or (BAY[0] <= p[0] <= BAY[1])
        inner = p[0], side*(15.44 if wet else (9.18 if bearing else 9.89)), p[2]
        d.bar(inner, outer, 0.202, 0.189, gray)
        if d.near:
            if wet:
                bottom = move(inner, Z, -1.32)
            elif not bearing:
                # The first part of each flight is clear of the hangar
                # wall. A cantilever carries its load to a deck foot.
                a = p[0], inner[1], DECK+0.026
                d.bar(inner, a, 0.183, 0.205, dusk)
                d.box(a, (0.573, 0.436, 0.065), alloy)
                bottom = move(a, Z, 0.129)
            else:
                bottom = move(inner, Z, -min(1.34, inner[2]-DECK))
            d.bar(move(outer, Y, -0.266*side), bottom, 0.177, 0.158, metal)


def landing(d, entry):
    x, y, h, w, b, t = entry
    wet = h < 0.
    side = -1 if y < 0 else 1
    d.box((x, y, h-t*0.5), (w, b, t), dusk, 0.054 if d.hi else 0., edge=alloy)
    if d.form:
        d.mark((x, y, h+0.003), Y, X, b-0.115, w-0.095, skid)
    if d.near:
        d.mark((x, y, h+0.005), Y, X, b-0.431, w-0.412, slate)
        for i in SIDES:
            d.mark((x, y+i*(b*0.5-0.114), h+0.006), Y, X, 0.111, w-0.334, saffron)
        if d.hi:
            for i in range(13):
                d.mark((x+(i-6)*w/15., y, h+0.007), Y, X, b-0.497, 0.028, gray)
    if wet:
        return
    xlo, xhi = x-0.5*w+0.071, x+0.5*w-0.071
    outer = y + side*(b*0.5-0.067)
    d.rail((xlo, outer, h), (xhi, outer, h), ice)
    end = xlo if y > 0 and h > DECK else xhi
    d.rail((end, outer, h), (end, y-side*(b*0.5-0.098), h), amber)
    if d.near:
        for i in SIDES:
            bottom = (x+i*w*0.37, y-side*(b*0.5+0.032), h-1.74)
            a, b1 = move(bottom, Z, 1.30), (bottom[0], outer, h-0.435)
            d.bar(a, b1, 0.211, 0.224, alloy)
            d.bar(bottom, move(b1, Y, -0.18*side), 0.223, 0.157, metal)
        # Recessed side code. Room for a pilot and a second file on the
        # inside turn at the top of each stair.
        face = scale(X, side)
        p = x, outer+0.04*side, h+0.686
        d.box(p, (1.95, 0.117, 0.508), navy, 0.032 if d.hi else 0., ice)
        d.mark(move(p, Y, side*0.061), face, Z, 1.842, 0.37, coral)
        if not d.hi:
            d.rod((x,outer,h), (x,outer,h+1.045), 0.062, metal, 4, caps=False)
        if d.hi:
            d.label(move(p, Y, side*0.063), face, Z, "BRIDGE" if h > DECK else "FLIGHT",
                    0.22, white, width=0.728, spacing=0.213)


def embark(d, s):
    y = GANGWAY*s
    if not d.form:
        for k in SIDES:
            d.box((-51.41, y+1.361*k, 0.647), (0.274,0.271,2.65), orange, omit=(-3,3))
        d.box((-51.41, y, 2.161), (0.323,3.271,0.704), navy)
        d.mark((-51.578,y,2.161), Y, Z, 2.944,0.391,teal)
    # Submerged lip stays open from astern and broadside. Two upright deck
    # beacons frame it above the waterline.
    if d.form:
        for k in SIDES:
            yy = y+1.361*k
            d.box((-51.41, yy, 0.647), (0.248, 0.245, 2.65), orange, 0.038 if d.hi else 0., ice)
            if d.near:
                for z in (0.293, 1.918):
                    d.box((-51.41, yy, z), (0.273, 0.271, 0.191), alloy)
                d.mark((-51.538, yy, 1.079), Y, Z, 0.125, 0.932, cold)
                d.box((-46.59, yy, 0.078), (0.237, 0.287, 1.41), amber)
                d.box((-46.59, yy, 0.778), (0.276, 0.312, 0.232), mint)
                if d.hi:
                    d.box((-51.41, yy, 2.566), (0.346, 0.331, 0.198), mint)
                    d.rod((-51.43, yy, 2.65), (-51.43, yy, 2.726), 0.217, gray, 8)
        d.box((-51.41, y, 2.161), (0.321, 3.28, 0.704), navy, 0.069 if d.hi else 0., ice)
        d.mark((-51.576, y, 2.161), Y, Z, 3.05, 0.533, teal)
        if d.near:
            d.mark((-51.58, y, 2.161), Y, Z, 2.947, 0.464, dusk)
            d.label((-51.59, y, 2.161), Y, Z, "BOARD", 0.351, white,
                    width=0.66, spacing=0.214, slant=0.107)
            for k in SIDES:
                d.mark((-51.588, y+k*1.308, 2.161), Y, Z, 0.139, 0.352, mint)
                d.mark((-51.243, y+k*1.286, 2.161), (0., -1., 0.), Z, 0.136, 0.339, amber)
            d.label((-51.24, y, 2.161), (0., -1., 0.), Z, "SEA", 0.32, cream, width=0.787)
        d.bar((-51.87, y-1.31*s, LIP-0.329), (-44.93, y-1.31*s, LIP-0.329), 0.25, 0.20, dusk)
        d.bar((-51.41, y-1.389*s, LIP-0.279), (-46.77, s*14.19, LIP-0.833), 0.349, 0.381, metal)
        # No side rails at the swimmer's point of entry.
        d.rail((-51.417, y-1.32*s, LIP), (-46.008, y-1.32*s, LIP), amber, h=1.341)
        d.rail((-47.87, y+1.327*s, LIP), (-46.008, y+1.327*s, LIP), amber, h=1.341)
    if d.hi:
        for i in range(5):
            d.mark((-50.21+i*0.913, y, LIP+0.0075), Y, X, 2.36, 0.155, cream)
        d.grate((-51.245, y, 2.472), (0., -1., 0.), Z, 0.914, 0.048, 2, charcoal, alloy)
        # The two steps closest to the waterline have marine grab bars.
        for i in SIDES:
            yy = y+1.226*i
            d.rod((-46.687, yy, -0.181), (-45.165, yy, 0.431), 0.051, nickel, 7)
            d.rod((-46.685, yy, -0.343), (-46.685, yy, -0.143), 0.087, charcoal, 8)


def stairs(d, upper=False):
    for item in LANDINGS:
        if bool(item[2] > DECK) == upper:
            landing(d, item)
    for run in STAIRS:
        if bool(run.z == DECK) == upper:
            step_run(d, run)
    if not upper:
        for s in SIDES:
            embark(d, s)
