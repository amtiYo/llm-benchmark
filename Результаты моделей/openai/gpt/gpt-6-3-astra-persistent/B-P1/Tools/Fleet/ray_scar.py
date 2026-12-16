"""RAY rescue hovercraft after loss of its cushion, duct and control surfaces."""

from functools import partial
from math import cos, radians, sin, tau

import numpy as np
from drydock import NX, NY, NZ, ORIGIN, X, Y, Z, add, coord, mix, mmul, move, rot_x, rot_y, rot_z, scale, unit
from ray_fans import impeller, rudder
from ray_finish import Rescue, biscuit, cream, flip, red, scarlet
from ray_hull import bank, cowling, headlight, livery, prow
from ray_skirt import fairing, plan
from ray_stage import FAN, RUDDER
from scar import bounds, point
from scar_detail import (
    Hulk, amber, basalt, brass0, cast, centroid, coal, collapse, copper, crazed, exposed, fiber,
    fire_damage, forge, frost, galv, leather, metal, paper, patina, pitch, rubber, soot, steelblue, straw,
    titanium,
)


def shell_crumple(x, y, z):
    """Compound yaw, longitudinal crease and a collapsed starboard pontoon."""
    crack = np.exp(-((x+1.249)/0.713)**2 - ((y-0.913)/0.743)**2)
    hit = np.exp(-((x-1.771)/0.808)**2 - ((y-1.139)/0.472)**2)
    seam = 0.057*np.sin(3.128*x + y) + 0.056*np.cos(5.2*y-2.85*z)
    height = 0.195 + 0.814*(z-0.5) + seam - 0.094*crack - 0.069*hit - 0.016*y
    crease = np.exp(-((x+0.256)/0.621)**2)
    a = x + 0.028*y - 0.106*hit + 0.066*crack + 0.039*np.sin(4.0*y+6.0*z)
    b = height + 0.048*np.cos(8.7*x)*crease
    return a, y - 0.011*b - 0.023*a + 0.006, b


def subdivide(source, threshold):
    """Split long edges before bending. This keeps fused panels, their
    painted figures and the rubbing rail on the same curved surface."""
    cache = {}
    vertices = [np.asarray(v, dtype=float) for v in source.v]
    faces = []
    def split(a, b, c):
        sides = [(a, b, c), (b, c, a), (c, a, b)]
        def magnitude(side):
            v = vertices[side[0]][:3] - vertices[side[1]][:3]
            return v @ v
        edge = max(sides, key=magnitude)
        if magnitude(edge) <= threshold**2:
            faces.append((a, b, c))
            return
        i, j, k = edge
        key = (min(i, j), max(i, j))
        if key not in cache:
            mark = (vertices[i] + vertices[j]) * 0.5
            mark[3:6] /= np.linalg.norm(mark[3:6])
            cache[key] = len(vertices)
            vertices.append(mark)
        split(i, cache[key], k)
        split(cache[key], j, k)
    for tri in source.f:
        split(*tri)
    source.v = vertices
    source.f = faces


def pontoon(d):
    # The emptied fabric folds back on itself. Two breaches reveal the mesh
    # floor pan and leave torn fingers curled inwards at the skirt seam.
    n = (112, 52, 32, 16)[d.lod]
    steps = plan(n)
    prof = (
        [(-0.109, 0.0), (0.092, 0.012), (0.136, 0.05), (0.042, 0.089),
         (0.085, 0.119), (0.008, 0.168), (-0.098, 0.242), (-0.223, 0.266)],
        [(-0.084, 0.0), (0.133, 0.047), (0.069, 0.151), (-0.178, 0.232)],
        [(-0.018, 0.0), (0.127, 0.061), (-0.123, 0.233)],
        [(0.081, 0.0), (-0.003, 0.197)],
    )[d.lod]
    lines = []
    cuts = []
    for i, (p, t, normal) in enumerate(steps):
        x, y, _ = p
        gap = (x > 1.029 and y > 1.328) or (x < -1.49 and y < -1.355)
        theta = i * tau / n
        dent = 0.042*sin(theta*7.0) + 0.021*cos(theta*12.3) - 0.116*gap
        z0 = 0.057*sin(3.128*x+y) + 0.051*cos(5.2*y-1.542) - 0.016*y
        pts = []
        for j, (r, h) in enumerate(prof):
            lip = h / 0.268
            crinkle = (0.039 if i%2 else -0.022) * sin(1.7*i+0.91*j)
            radius = r + dent*(1.0-lip) + crinkle*(0.6+0.4*lip)
            z = max(0.0, h + z0*lip + crinkle*0.326)
            if j == 0:
                z = 0.0
            toe = 0.033*cos(theta*19 + j*1.17)
            pts.append(coord(move(p, t, toe), normal, radius, Z, z))
        cuts.append(gap)
        lines.append(pts)
    for i, ps in enumerate(lines):
        p, t, normal = steps[i]
        other = lines[(i+1)%n]
        for j in range(len(prof)-1):
            if d.near and cuts[i] and 1 <= j < len(prof)-2 and i%3 != 0:
                continue
            coat = (rubber, pitch, basalt, soot, coal, rubber, cast)[j]
            if j == 1 and d.hero and i % 2:
                coat = leather
            out = add(normal, scale(Z, -0.615 if j <= 1 else 0.393))
            for ids in ((ps[j], other[j], other[j+1]), (ps[j], other[j+1], ps[j+1])):
                d.face(ids, coat, out)
        d.face((ps[0], other[0], (0.03, -0.01, 0.038)), coal, NZ)
        a = (ps[-1][0]*0.868, ps[-1][1]*0.841, 0.091)
        b = (other[-1][0]*0.868, other[-1][1]*0.841, 0.091)
        d.face((ps[-1], other[-1], b, a), soot, Z)
        if not d.hero:
            continue
        if cuts[i] and i%2:
            heel = [ps[-2], move(ps[-2], t, 0.061)]
            mid = [coord(q, normal, 0.097, Z, -0.044) for q in heel]
            tip = [coord(q, normal, d.rng.uniform(0.023, 0.108), Z, -0.049) for q in mid]
            d.sheet([heel[0], mid[0], tip[0]], [heel[1], mid[1], tip[1]],
                    unit(add(normal, Z)), rubber, fiber, coal, 0.011, chips=False)
        elif i%7 == 1:
            a = coord(ps[5], normal, 0.015, Z, 0.003)
            b = coord(ps[2], normal, 0.006, Z, 0.007)
            d.bar(a, b, 0.037, 0.012, rubber, up=normal)
            d.pin(a, normal, 0.013, metal)
    if d.near:
        d.cut((0, -0.03, 0.122), (4.146, 2.67, 0.171), basalt, 0.036, cast)
        d.cut((0, 0, 0.117), (4.846, 1.866, 0.153), soot, 0.02, forge)


def chassis(d):
    level = (1, 2, 2, 3)[d.lod]
    deck = Rescue(level)
    base = Rescue(level)
    fairing(base)
    d.include(base, shell_crumple)
    cowling(deck)
    prow(deck)
    for s in (-1, 1):
        with deck.at(ORIGIN, flip(s)):
            bank(deck)
            headlight(deck, s)
    if d.hero:
        subdivide(deck, 0.351)
    d.include(deck, shell_crumple)
    if d.hero:
        decals = Rescue()
        for s in (-1, 1):
            with decals.at(ORIGIN, flip(s)):
                livery(decals, s)
        with decals.at((2.118, 0.0, 0.975), rot_y(19.2)):
            # A metal field repair and its four fasteners remain after the
            # nose splits. The stern still carries the registration.
            decals.case((0, 0, 0.013), (0.201, 0.349, 0.026), cast, 0.01, metal)
            for x in (-0.069, 0.069):
                for y in (-0.136, 0.136):
                    decals.rivet((x, y, 0.029), Z, 0.011, galv)
        with decals.at((-0.41, -0.883, 1.112), rot_z(-16.0)):
            # The fractured ring buoy has its upper strap hanging loose.
            for s in (-1, 1):
                decals.box((0.163*s, 0.0, -0.078), (0.094, 0.411, 0.104), steelblue)
            for j in range(10):
                a, b = 0.391 + j * 0.454, 0.391 + (j+1)*0.454
                pa = (0.29*cos(a), 0.24*sin(a), 0.009*cos(3*a))
                pb = (0.29*cos(b), 0.24*sin(b), 0.009*cos(3*b))
                decals.bar(pa, pb, 0.108, 0.094, paper if j % 4 == 1 else amber, 0.009)
            decals.wire([(0.0,-0.281,-0.047),(0.019,-0.267,0.038),(-0.027,0.117,0.06),
                         (-0.075,0.274,0.047),(-0.133,0.346,-0.091)], 0.017, coal, 5)
        for s in (-1, 1):
            with decals.at(ORIGIN, flip(s)):
                with decals.at((1.236, 0.292, 1.251), rot_y(18.9)):
                    for j in range(6):
                        with decals.at((-0.191 + 0.076*j, 0, 0.056), rot_y(-19.0)):
                            decals.box(ORIGIN, (0.046, 0.183, 0.024), cast)
                decals.wire([(-1.152, 1.222, 0.976), (-1.019, 1.255, 1.11),
                             (-0.935, 1.298, 1.12), (-0.067, 1.497, 0.799),
                             (0.137, 1.464, 0.811), (0.257, 1.198, 0.988)], 0.022, metal)
        with decals.at((-0.438, 0.831, 1.071), rot_z(7.7)):
            decals.case((0.0, 0.0, -0.013), (0.598, 0.414, 0.103), steelblue, 0.017, metal)
            decals.case((0.079, 0, 0.044), (0.361, 0.366, 0.047), paper, 0.012, metal)
            decals.box((0.072, 0.0, 0.069), (0.181, 0.053, 0.017), red)
            decals.box((0.072, 0.0, 0.069), (0.056, 0.17, 0.019), red)
            for j in range(3):
                decals.box((-0.23 + j*0.037, 0, 0.051), (0.024, 0.314, 0.039), cast)
        subdivide(decals, 0.218)
        d.include(decals, shell_crumple)
    # The sheared apron and damaged bow remain attached to the centre beam.
    d.cut((-0.41, 0, 0.281), (2.31, 0.996, 0.218), pitch)
    d.cut((-2.217, -0.03, 0.33), (0.343, 1.582, 0.209), soot)
    if d.far:
        return
    with d.at((-2.391, -0.124, 0.366), mmul(rot_z(4.0), rot_x(-8.0))):
        d.cut(ORIGIN, (0.071, 1.31, 0.159), cast)
        d.mark((-0.038, 0, 0), Y, Z, 0.656, 0.127, paper, 0.009)
        if d.near:
            d.label((-0.041, 0, 0), Y, Z, "RAY 08", 0.09, pitch, width=0.722, slant=0.124)
            d.mark((-0.04, -0.522, -0.018), Y, Z, 0.209, 0.07, crazed)
            d.mark((-0.04, 0.503, 0.013), Y, Z, 0.166, 0.097, coal)
    if not d.near:
        return
    # Bellows and the front utility rack tore out on the starboard side.
    d.split((1.342, 1.178, 0.504), (1.862, 1.079, 0.492),
            (1.521, 1.498, 0.33), (1.987, 1.441, 0.27),
            (0.04, 0.64, 0.76), red, 0.111, 0.049, 8, 0.014)
    d.split((1.942, 0.816, 0.56), (2.171, 0.711, 0.486),
            (2.061, 1.068, 0.836), (2.299, 0.983, 0.673),
            (-0.1, -0.77, 0.62), biscuit, 0.056, 0.041, 4)
    d.cut((1.719, 1.076, 0.26), (0.681, 0.219, 0.179), coal, 0.019, metal)
    d.rope([(1.38, 1.241, 0.551), (1.53, 1.543, 0.407), (1.71, 1.603, 0.216),
            (1.83, 1.616, 0.116), (1.963, 1.54, 0.049), (2.102, 1.498, 0.079)], 0.023, pitch)
    d.rope([(1.391, 1.266, 0.528), (1.511, 1.53, 0.461), (1.618, 1.601, 0.278),
            (1.72, 1.659, 0.201), (1.823, 1.644, 0.119), (1.884, 1.709, 0.113)], 0.013, copper)
    for s in (-1, 1):
        with d.at(ORIGIN, flip(s)):
            d.rope([(2.273, 0.439, 0.353), (2.241, 0.861, 0.329), (2.011, 1.109, 0.295),
                    (1.832, 1.191, 0.306), (1.717, 1.223, 0.367),
                    (1.519, 1.317, 0.379), (1.264, 1.38, 0.42)], 0.032, pitch)
            d.rope([(-0.78, 1.182, 0.34), (-0.663, 1.503, 0.214), (-0.443, 1.568, 0.201),
                    (0.008, 1.511, 0.214), (0.082, 1.32, 0.335)], 0.023, metal)
            with d.at((1.589, 0.867, 0.695 - 0.026*s), rot_y(17.0)):
                d.cut(ORIGIN, (0.479, 0.229, 0.076), soot, 0.013, cast)
                for k in range(5):
                    d.box((-0.169 + k*0.083, 0, 0.043), (0.037, 0.175, 0.022),
                          cast if k != 2 else titanium)
    if not d.hero:
        return
    with d.at((-0.706, 0.914, 0.713), mmul(rot_z(17), rot_y(11))):
        d.split((0.019, -0.217, -0.169), (0.039, 0.164, -0.138),
                (-0.178, -0.159, 0.123), (-0.073, 0.262, 0.101),
                (-0.184, -0.27, 0.945), red, 0.074, 0.031, 6, 0.017)
        d.rope([(0.116, 0.042, -0.065), (-0.029, 0.103, 0.079),
                (-0.104, 0.174, 0.119), (-0.041, 0.249, 0.042),
                (0.164, 0.314, -0.184)], 0.014, fiber)
    d.split((0.966, -0.712, 0.866), (1.121, -0.774, 0.778),
            (1.243, -0.705, 0.889), (1.354, -0.836, 0.733),
            (0.433, -0.388, 0.799), patina, 0.063, 0.029, 5, 0.024)
    d.rope([(0.984, -0.794, 0.79), (1.021, -0.864, 0.892),
            (1.143, -0.927, 0.938), (1.312, -0.942, 0.842),
            (1.437, -0.904, 0.787), (1.387, -0.773, 0.749)], 0.016, rubber)
    d.rope([(1.016, -0.721, 0.857), (1.113, -0.775, 0.867),
            (1.223, -0.866, 0.971), (1.289, -0.907, 0.927),
            (1.364, -0.852, 0.868)], 0.0105, copper)
    for j in range(4):
        d.bar((1.11+j*0.071, 1.17, 0.339), (1.043+j*0.073, 1.552, 0.119),
              0.043, 0.025, cast)
    d.rope([(-1.176, -1.118, 0.631), (-1.133, -1.235, 0.782), (-0.976, -1.267, 0.827),
            (-0.591, -1.381, 0.782), (-0.296, -1.492, 0.564), (0.062, -1.423, 0.441),
            (0.284, -1.29, 0.586)], 0.023, titanium)
    d.rope([(0.461, 1.112, 0.734), (0.151, 1.342, 0.669), (-0.148, 1.34, 0.641),
            (-0.314, 1.509, 0.469), (-0.574, 1.52, 0.317), (-0.697, 1.369, 0.306)], 0.02, cast)


def broken_helm(d):
    with d.at((0.679, -0.103, 0.818), mmul(rot_z(12), mmul(rot_y(14), rot_x(-13)))):
        d.cut(ORIGIN, (0.291, 0.831, 0.228), steelblue, 0.027, metal)
        if not d.far:
            d.mark((-0.147, 0, 0.013), Y, Z, 0.692, 0.172, soot)
            for s in (-1, 1):
                d.tube((-0.161, 0.263*s, 0.003), (-0.14, 0.263*s, 0.003), 0.086,
                       crazed if s < 0 else coal, metal)
                if d.hero:
                    for k in range(8):
                        angle = tau*k / 8.0
                        d.pin((-0.162, 0.263*s+0.064*cos(angle), 0.064*sin(angle)), NX, 0.005, frost)
            d.mark((-0.148, 0, 0.01), Y, Z, 0.253, 0.141, crazed)
        if d.hero:
            d.split((-0.134, -0.319, 0.104), (-0.136, 0.214, 0.108),
                    (-0.224, -0.309, 0.123), (-0.249, 0.294, 0.104), Z, steelblue, 0.039, 0.014, 11)
            for j in range(5):
                p = (j-2.6)*0.041
                d.plate((-0.151, 0, 0.0), Y, Z, [(p, 0.059), (p+0.006, 0.078), (0.019, -0.012)], coal)
    with d.at((-0.355, -0.109, 0.613), mmul(rot_z(-19), rot_y(-54))):
        d.cut(ORIGIN, (0.152, 0.498, 0.586), pitch, 0.036, scarlet)
        d.cut((0.061, 0.037, -0.041), (0.153, 0.372, 0.492), leather, 0.022, coal)
        if d.hero:
            d.split((0.114, -0.13, -0.185), (0.114, 0.153, -0.157),
                    (0.18, -0.103, 0.019), (0.213, 0.132, 0.088), X, leather, 0.041, 0.021, 7)
    if not d.near:
        return
    d.cut((0.174, -0.442, 0.598), (0.455, 0.103, 0.242), cast)
    d.bar((0.319, -0.404, 0.646), (0.119, -0.31, 0.841), 0.046, 0.038, metal)
    d.cut((0.093, -0.302, 0.874), (0.093, 0.097, 0.12), pitch)
    d.split((-0.811, 0.234, 0.589), (-0.271, 0.418, 0.601),
            (-0.701, 0.571, 0.938), (-0.186, 0.613, 0.734), (-0.61, -0.33, 0.713), red, 0.088)
    d.rope([(-1.21, 0.157, 0.561), (-0.772, 0.264, 0.661), (-0.514, 0.389, 0.607),
            (-0.19, 0.129, 0.529), (0.227, 0.211, 0.461), (0.417, 0.039, 0.611),
            (0.501, 0.14, 0.871)], 0.031, rubber)
    d.rope([(0.459, 0.311, 0.791), (0.389, 0.324, 0.638), (0.019, 0.198, 0.551),
            (-0.145, 0.296, 0.693), (-0.277, 0.343, 0.764), (-0.451, 0.371, 0.841)], 0.013, copper)
    if d.hero:
        for i in range(5):
            x = -0.185 + 0.099*i
            d.cut((x, 0.021, 0.432), (0.053, 0.516, 0.076), cast, 0.009, metal)
            d.pin((x, -0.186, 0.471), Z, 0.013, brass0)
        d.rope([(0.458, -0.187, 0.726), (0.331, -0.256, 0.629),
                (0.139, -0.249, 0.529), (-0.071, 0.024, 0.547),
                (-0.163, 0.034, 0.706), (-0.125, -0.019, 0.763)], 0.016, straw, 6)
        d.split((0.517, -0.441, 0.629), (0.837, -0.493, 0.715),
                (0.273, -0.541, 0.901), (0.749, -0.723, 1.087),
                (0, 0.55, 0.836), paper, 0.089, 0.041, 8, 0.027)


def arc(d, start, end, size, number):
    """Split, buckled nacelle. Preserve its rolled rim on the surviving side."""
    profile = (
        [(-0.299, 0.714), (-0.237, 0.741), (0.201, 0.735), (0.288, 0.714), (0.319, 0.682),
         (0.264, 0.624), (0.105, 0.619), (-0.175, 0.626), (-0.296, 0.642), (-0.299, 0.714)],
        [(-0.297, 0.733), (0.221, 0.742), (0.319, 0.669), (0.221, 0.622),
         (-0.298, 0.628), (-0.297, 0.733)],
        [(-0.299, 0.743), (0.312, 0.739), (0.296, 0.623), (-0.307, 0.622), (-0.299, 0.743)],
        [(-0.296, 0.743), (0.319, 0.743), (0.313, 0.611), (-0.296, 0.611), (-0.296, 0.743)],
    )[d.lod]
    bands = ([scarlet, red, cream, titanium, metal, coal, pitch, steelblue, red],
             [red, cream, cast, pitch, scarlet],
             [red, cream, pitch, scarlet], [red, paper, pitch, scarlet])[d.lod]
    steps = []
    for i in range(number+1):
        angle = radians(start + (end-start)*i/number)
        line = []
        for j, (x, radius) in enumerate(profile):
            k = j % (len(profile)-1)
            edge = min(i, number-i)
            phase = sin(4.31*k + 1.91*i)
            bend = 0.044*sin(6.7*angle + 3.0*x) + 0.016*phase
            rip = 0.142*phase if edge == 0 and d.near else 0.0
            theta = angle + rip
            r = radius + bend + rip*0.557
            line.append((x + 0.059*sin(4*angle) + rip*0.88, r*cos(theta), size*r*sin(theta)))
        steps.append(line)
    for i, (left, right) in enumerate(zip(steps, steps[1:])):
        angle = radians(start + (end-start)*(i+0.5)/number)
        n = (0, cos(angle), sin(angle)/size)
        for j, coat in enumerate(bands):
            dx = profile[j+1][0] - profile[j][0]
            dr = profile[j+1][1] - profile[j][1]
            outward = unit(add(scale(n, dx), scale(NX, dr)))
            a, b, c, e = left[j], right[j], right[j+1], left[j+1]
            if j == 1 and d.hero and i in (0, number-1):
                d.patchwork(a, b, c, e, patina, outward)
            else:
                d.face((a, b, c), coat, outward)
                d.face((a, c, e), coat, outward)
    for pos, index, angle in ((-1, 0, start), (1, -1, end)):
        q = steps[index][:-1]
        normal = scale((0.0, -sin(radians(angle)), cos(radians(angle))), pos)
        center = tuple(np.asarray(q).mean(axis=0))
        for i, p in enumerate(q):
            d.face((p, q[(i+1)%len(q)], center), exposed if i%2 else titanium, normal)
        if d.hero:
            outward = unit(add(X, normal))
            a, b = q[0], q[2]
            flare = coord(a, normal, 0.133, X, -0.084)
            d.split(a, b, flare, move(b, normal, 0.177),
                    (0.13, cos(radians(angle)), sin(radians(angle))),
                    metal, 0.068, 0.026, 6, 0.017)
            loose = [q[-2], move(q[-2], normal, 0.116), coord(q[-2], normal, 0.171, NZ, 0.021),
                     coord(q[-2], normal, 0.202, NZ, 0.147), coord(q[-2], normal, 0.163, NZ, 0.189)]
            d.rope(loose, 0.011, copper)
    if d.hero:
        inner = [move(a[-2], X, 0.029) for a in steps]
        d.rope(inner, 0.014, metal)
        for i in range(2, number-1, 4):
            q = steps[i]
            p = mix(q[1], q[2], 0.5)
            n = unit((0.0, p[1], p[2]))
            d.bar(move(q[1], n, 0.002), move(q[2], n, 0.002),
                  0.031, 0.018, pitch, up=n)
            d.pin(move(p, n, 0.013), n, 0.015, galv)


def ducts(d):
    # The port duct has folded aft. Its split upper arc still shelters a
    # few driven blades. The opposite bearing has left the assembly.
    with d.at((-1.818, -0.781, 0.904), mmul(rot_z(-9.0), rot_y(-24.0))):
        arc(d, 147, 465, 0.781, (31, 17, 13, 9)[d.lod])
        d.tube((-0.191, 0, 0), (0.261, 0, 0), 0.127, cast, titanium)
        if not d.far:
            for j in (0, 73, 176, 235, 301):
                a = radians(j)
                b = (0.234, 0.669*cos(a), 0.531*sin(a))
                d.bar((0.133, 0, 0.01), b, 0.044, 0.057, pitch)
            rotor = Rescue((1, 2, 3, 3)[d.lod])
            impeller(rotor, damaged=True)
            d.include(rotor, lambda x, y, z: (x + 0.136*y*y - 0.047*z, y+0.081*z, 0.716*z))
        if d.near:
            with d.at((-0.463, 0.049, -0.108), mmul(rot_y(19), rot_z(-33))):
                fin = rudder(1 if d.hero else 2, broken=True)
                d.include(fin, lambda x, y, z: (x + 0.172*z*z, y+0.164*z, 0.904*z))
            d.bar((-0.392, 0.196, 0.393), (-0.274, 0.133, 0.573), 0.084, 0.107, pitch, d.hero*0.017)
            d.bar((-0.288, -0.467, -0.12), (-0.457, 0.211, -0.036), 0.023, 0.065, metal)
        if d.hero:
            for j in range(3):
                pts = [(0.188, 0.102+j*0.037, 0.076),
                       (0.254, 0.296, 0.171+j*0.019),
                       (0.299, 0.436+j*0.024, 0.204),
                       (0.339, 0.507, 0.111-j*0.041),
                       (0.312, 0.591, 0.091-j*0.047)]
                d.rope(pts, 0.007, copper if j==1 else metal, 5)
    with d.at((-1.704, 0.788, 0.789), mmul(rot_z(-15), rot_y(13.0))):
        arc(d, 143, 375, 0.647, (24, 13, 9, 6)[d.lod])
        if not d.far:
            d.tube((-0.119, 0.017, 0.021), (0.217, -0.077, 0.069), 0.106, pitch, metal)
            for theta in (181, 238, 302, 354):
                a = radians(theta)
                tip = (0.187 + 0.071*sin(a), 0.721*cos(a), 0.497*sin(a))
                d.bar((0.116, 0.017, 0.021), tip, 0.052, 0.041, cast)
        if d.near:
            d.cut((0.059, 0.106, -0.121), (0.293, 0.481, 0.137), cast)
            d.split((-0.123, 0.079, 0.008), (0.127, 0.086, 0.033),
                    (-0.149, 0.23, 0.337), (-0.009, 0.231, 0.396), (0, -0.792, 0.51),
                    steelblue, 0.043, 0.056, 6, 0.019)
            d.split((-0.136, -0.076, 0.055), (0.169, -0.072, 0.085),
                    (-0.291, -0.247, 0.249), (0.136, -0.259, 0.202), (0, 0.713, 0.683),
                    titanium, 0.057, 0.036, 4, 0.016)
            d.rope([(0.049, 0.107, 0.017), (-0.047, 0.098, 0.146),
                    (-0.207, 0.129, 0.231), (-0.341, 0.106, 0.117),
                    (-0.323, 0.097, -0.069), (-0.426, 0.241, -0.131)], 0.016, rubber)
            d.rope([(0.067, 0.137, 0.063), (-0.003, 0.174, 0.103), (-0.226, 0.234, 0.154),
                    (-0.307, 0.338, 0.077), (-0.408, 0.221, -0.021)], 0.012, copper)
        if d.hero:
            for j in range(5):
                d.tube((-0.121+j*0.049, 0.174, -0.064), (-0.101+j*0.049, 0.174, -0.064),
                       0.084, copper if j%2 else soot, n=10)
            d.rope([(-0.216, 0.447, -0.226), (-0.283, 0.594, -0.081),
                    (-0.413, 0.519, 0.049), (-0.353, 0.406, 0.144),
                    (-0.312, 0.517, 0.124), (-0.282, 0.557, -0.034)], 0.022, patina)
    with d.at((-1.189, 0.008, 0.662), mmul(rot_y(-9), rot_z(24))):
        d.cut(ORIGIN, (0.411, 0.661, 0.464), pitch, 0.026, cast)
        if d.near:
            d.split((-0.186, -0.149, 0.159), (0.163, -0.141, 0.153),
                    (-0.236, -0.169, 0.427), (-0.027, -0.139, 0.509),
                    NY, scarlet, 0.083, 0.037, 6)
            d.tube((-0.08, -0.107, 0.201), (-0.106, -0.036, 0.439), 0.051, cast, metal)
            d.rope([(-0.076, 0.108, 0.231), (-0.162, 0.092, 0.469), (-0.221, 0.181, 0.454),
                    (-0.314, 0.147, 0.331), (-0.356, 0.113, 0.203)], 0.017, copper)
            if d.hero:
                d.bar((-0.113, 0.109, 0.208), (0.077, 0.291, 0.417), 0.054, 0.047, metal)
                d.tube((0.077, 0.291, 0.417), (0.123, 0.352, 0.491), 0.093, patina, titanium)
    if not d.near:
        return
    for s in (-1, 1):
        with d.at(ORIGIN, flip(s)):
            d.cut((-1.324, 0.641, 0.529), (0.393, 0.676, 0.214), soot, 0.027, metal)
            d.rope([(-1.672, 1.27, 0.328), (-1.677, 1.361, 0.464),
                    (-1.752, 1.42, 0.579), (-1.901, 1.437, 0.64),
                    (-2.088, 1.369, 0.481)], 0.025, rubber)
            d.split((-1.043, 0.711, 0.574), (-1.449, 0.962, 0.58),
                    (-1.134, 1.041, 0.766), (-1.47, 1.125, 0.729),
                    (0.1, -0.53, 0.825), red if s == 1 else paper, 0.132, 0.047, 6)


def body(level):
    d = Hulk(level, 1104)
    d.burn((-1.524, 0.677, 0.847), (1.23, 0.979, 1.131))
    d.burn((-1.747, -0.467, 0.739), (0.862, 0.946, 0.753))
    d.burn((-0.088, 0.082, 0.794), (0.921, 0.722, 0.728))
    d.burn((1.571, 1.219, 0.427), (0.768, 0.618, 0.679))
    d.burn((-0.253, -1.007, 0.119), (0.849, 0.187, 0.322))
    d.burn((1.171, -0.364, 0.757), (0.621, 0.473, 0.562))
    d.burn((2.376, 0.334, 0.459), (0.298, 0.462, 0.217))
    pontoon(d)
    chassis(d)
    broken_helm(d)
    ducts(d)
    d.waterline = 0.396
    d.cover(0.054, -0.013, 4.496, 3.126, 0.264)
    d.cover(0.056, -0.021, 5.031, 2.073, 0.333)
    d.cover(0.11, -0.041, 4.271, 2.622, 0.636)
    d.cover(1.001, -0.121, 1.395, 1.692, 0.871)
    d.cover(-1.087, 0.041, 1.062, 0.853, 0.94, -3.0)
    d.cover(-1.882, -0.701, 0.853, 1.289, 1.292, -9.0)
    d.cover(-2.016, -0.773, 0.662, 0.793, 1.455, -9.0)
    d.cover(-1.692, 0.829, 0.783, 1.353, 0.946, -15.0)
    return d


def loose_impeller(level):
    d = Hulk(level, 287)
    d.burn(FAN, (0.338, 0.699, 0.588))
    rotor = impeller(Rescue(level), damaged=True)
    with d.at(FAN):
        d.include(rotor, lambda x, y, z: (x+0.388*y*y - 0.19*z*z + 0.062*y, y-0.127*z, z+0.072*y))
        d.tube((0.043, 0.0, 0.0), (0.221, 0.013, 0.021), 0.068, cast, titanium)
        for i in range(2):
            with d.at(ORIGIN, rot_x(360.0*i/7.0)):
                d.bar((-0.013, -0.012, 0.103), (0.027, -0.026, 0.217), 0.091, 0.049, cast, up=X)
                if d.near:
                    d.split((-0.027, -0.046, 0.181), (0.071, 0.019, 0.196),
                            (-0.021, -0.059, 0.26), (0.083, 0.023, 0.211),
                            X, metal, 0.041, 0.014, 4, 0.022)
        if not d.hero:
            d.tube((0.119, 0.0, 0.0), (0.183, 0.0, 0.0), 0.082, copper, n=7)
            d.bar((-0.141, -0.042, 0.036), (-0.169, 0.039, -0.043), 0.068, 0.061, metal)
        if d.near:
            d.split((0.061, 0.056, -0.094), (0.113, 0.109, 0.057),
                    (0.176, 0.212, -0.087), (0.214, 0.206, 0.029),
                    (0.83, -0.47, 0.043), metal, 0.031, 0.017, 5, 0.014)
            d.rope([(0.186, 0.036, -0.006), (0.227, 0.026, -0.084),
                    (0.253, -0.019, -0.063), (0.217, -0.067, 0.069), (0.221, -0.049, 0.147)], 0.014, copper)
        if not d.hero:
            d.bar((0.22, 0.016, -0.072), (0.236, -0.054, 0.128), 0.025, 0.024, copper)
        if d.hero:
            for j in range(4):
                d.tube((0.098+j*0.026, 0, 0.0), (0.111+j*0.026, 0, 0), 0.081,
                       copper if j%2 else metal, n=9)
    return d


def loose_fin(level):
    d = Hulk(level, 9313)
    d.burn((-2.407, 0.781, 1.268), (0.497, 0.197, 0.497))
    with d.at(RUDDER):
        d.include(rudder(level, broken=True),
                  lambda x, y, z: (x+0.073*z, y+0.194*z-0.119*x, z-0.037*y))
        d.bar((0.003, 0.109, 0.617), (0.163, 0.102, 0.643), 0.069, 0.053, cast)
        if not d.far:
            d.tube((0.032, 0.106, 0.548), (0.041, 0.136, 0.673), 0.035, titanium)
        if d.near:
            d.split((-0.203, -0.003, -0.207), (-0.094, -0.013, -0.205),
                    (-0.196, 0.096, -0.343), (-0.127, 0.132, -0.329),
                    (0.0, -0.832, -0.491), metal, 0.031, 0.019, 5, 0.009)
            d.rope([(-0.017, -0.043, -0.266), (-0.043, 0.076, -0.361),
                    (-0.073, 0.039, -0.376), (-0.094, -0.082, -0.338)], 0.009, rubber)
        else:
            d.bar((-0.194, -0.023, -0.217), (-0.136, 0.117, -0.334), 0.082, 0.022, metal)
            d.bar((-0.019, -0.042, -0.253), (-0.057, 0.058, -0.368), 0.019, 0.018, rubber)
    return d


def export(stage, samples):
    record = {}
    for i in range(4):
        d = body(i)
        if min(p[2] for p in d.v) < 0:
            d.distort(lambda x, y, z: (x, y, collapse(z, 0.028)))
        dz = min(p[2] for p in d.v)
        d.offset((0.0, 0.0, -dz))
        if i == 0:
            d.surface_wear(494, 819)
        v, f = stage("ray_scar", i, d, samples, partial(fire_damage, zones=d.zones), strength=0.649)
        if i == 0:
            lo, hi = bounds(v)
            record = {"size":point(np.subtract(hi, lo)), "bounds":[lo,hi], "boxes":d.manifest["boxes"],
                      "waterline":d.waterline, "heat":point(d.zones[0][0]), "debris":[]}
    for asset, maker in (("ray_impeller", loose_impeller), ("ray_fin", loose_fin)):
        radius = 0.0
        for i in range(3):
            part = maker(i)
            if i == 0:
                center = point(centroid(np.asarray(part.v), np.asarray(part.f)))
            part.offset(-np.asarray(center))
            v, f = stage(asset, i, part, samples, partial(fire_damage, zones=part.zones, part=True, drop=center),
                         strength=0.645)
            radius = max(radius, float(np.linalg.norm(v[:, :3], axis=1).max()))
            if i == 0:
                rest = round(-float(v[:, 2].min()), 5)
        record["debris"].append({"mesh":"fleet_"+asset, "origin":center, "radius":round(radius+0.00001, 5), "rest":rest})
    return record
