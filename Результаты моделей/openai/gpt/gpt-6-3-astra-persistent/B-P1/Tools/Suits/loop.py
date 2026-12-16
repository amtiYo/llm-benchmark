"""LOOP. A palm-borne light instrument with a pair of articulated crescent arms.

Coordinates are millimetres until Mesh.write converts them to metres.
The origin is the centre of the floating orrery, X is forward.  Detail 3
is reserved for the foreground rig.  At 2, 1, 0 the parts are assembled
into one model for the world.  No component imports another project's art.
"""
import argparse
from math import ceil, cos, radians, sin
import numpy as np
from model import Mesh, Surface, CACHE, OUT, NICKEL, ICE, INK, ION, STEEL, ANOD, rect, unit
from markings import face, text, slash, screw, code, stroke, wear
from panels import reserve_mark
import patina

STAGE = CACHE / 'check' / 'Loop'
STAGE.mkdir(exist_ok=True, parents=True)

# The deeper blue-purples remain neutral in shade. The two luminous
# materials sit under coloured bezels, with a much thinner white core.
ONYX = Surface('1a1b29', .37, .43, tex=5)
SLATE = Surface('334053', .41, .47, tex=4)
VIOLET = Surface('57326a', .32, .36)
HEMATITE = Surface('495267', .27, .7, tex=4)
PEARL = Surface('d8e6e9', .34, .27)
SPAR = Surface('837783', .27, .73)
CERISE = Surface('e52a77', .35, .29)
ROSE = Surface('ff5692', .27, .31)
AZURE = Surface('069ebe', .33, .28)
FOAM = Surface('40d2d7', .33, .21)
AQUA = Surface('15dbed', .26, .12, 1.33, 5)
RUBY = Surface('fa196a', .29, .15, 1.37, 5)
PINK = Surface('ff207c', .22, .1, 4.7, 5)
WICK = Surface('a3fffd', .22, .05, 5.2, 5)
TORCH = Surface('ffaecc', .21, .08, 4.2, 5)
CYAN = Surface('25faff', .19, .13, 4.8, 5)
BRASS = Surface('f2ab39', .31, .55)
PRINT = Surface('c1e6e9', .39, .03, tex=5)
WIRE = Surface('272337', .61, .14, tex=3)
GLASS = Surface('081323', .16, .43, .14, 5)
DARK = Surface('111523', .58, .08, tex=5)
HALO = Surface('ff0d63', .18, .16, 3.4, 5)
FOCUS = Surface('03dbff', .18, .16, 3.2, 5)
BIANCA = Surface('e8fdff', .17, .05, 8.6, 5)

# The mechanical pivots of the two crescent arms.
HINGE_Y, HINGE_Z = 98., -92.
DISPLAY = (-140., -98., -90.)
NORMAL = (-.872, -.178, .457)


def polar(x, r, a):
    p = radians(a)
    return np.array([x, r * cos(p), r * sin(p)])


def band(m, x, r, depth, width, a, b, mat, bevel=0., edge=None, steps=None):
    """Sweep a rectangular or chamfered section around a circular arc.

    Use true radial normals along curved surfaces. Every chamfer has its own
    normals and unrolled UVs, so bright edge glints travel around the curve.
    """
    lod = m.detail
    full = b - a >= 359.999
    if steps is None:
        steps = max(1, ceil((b - a) * (18, 30, 48, 72)[lod] / 360.))
    theta = np.linspace(radians(a), radians(b), steps + 1)
    co, si = np.cos(theta), np.sin(theta)
    y0, y1 = r - width * .5, r + width * .5
    x0, x1 = x - depth * .5, x + depth * .5
    k = min(width * .46, depth * .46, bevel)
    if k > 0.:
        profile = [(x0 + k, y1), (x1 - k, y1), (x1, y1 - k), (x1, y0 + k),
                   (x1 - k, y0), (x0 + k, y0), (x0, y0 + k), (x0, y1 - k)]
    else:
        profile = [(x0, y1), (x1, y1), (x1, y0), (x0, y0)]
    count = steps + 1
    j = np.arange(steps)
    tri = np.column_stack((j, j + 1, j + count, j + 1, j + count + 1, j + count))
    points = [np.column_stack((co * 0. + px, co * radius, si * radius)) for px, radius in profile]
    travel = (theta - theta[0]) * r
    u = 0.
    for i, p in enumerate(profile):
        q = profile[(i + 1) % len(profile)]
        dx, dr = q[0] - p[0], q[1] - p[1]
        normal = unit(np.column_stack((co * 0. - dr, co * dx, si * dx)))
        uv = np.column_stack((travel, travel * 0. + u))
        u += np.hypot(dx, dr)
        uv = np.vstack((uv, np.column_stack((travel, travel * 0. + u))))
        surface = edge if edge and k > 0. and i % 2 else mat
        m.add(np.vstack((points[i], points[(i + 1) % len(points)])),
              tri, surface, np.vstack((normal, normal)), uv)
    if not full:
        for index in (0, -1):
            p = np.array([arc[index] for arc in points])
            p = np.vstack((p, p.mean(axis=0)))
            j = np.arange(len(profile))
            ends = np.column_stack((j, np.roll(j, -1), j * 0 + len(j)))
            m.add(p, ends if index == 0 else ends[:, ::-1], mat)


def bezel(m, x, y, z, depth, radius, mat, inner=0., n=16, b=1.):
    with m.at((x, y, z)):
        start, end = -.5 * depth, .5 * depth
        bevel = min(depth * .38, (radius - inner) * .32, b)
        if inner:
            band(m, 0., (radius + inner) * .5, depth, radius - inner, 0., 360.,
                 mat, bevel, mat.tint(1.09), n)
        else:
            m.lathe([(start, radius - bevel), (start + bevel, radius),
                     (end - bevel, radius), (end, radius - bevel)], mat, n)


def cap(m, p, a, color):
    """Inscribed ceramic field sensor at each free end."""
    with m.at(p, (a, 0, 0)):
        if m.detail == 2:
            m.rod((-22., 0., 0.), (20., 0., 0.), 10.7, SLATE, 10, bevel=1.6)
            m.rod((-23., 0., 0.), (21.5, 0., 0.), 6., color, 9)
            m.rod((-23.5, 0., 0.), (-22.4, 0., 0.), 3., GLASS, 8)
            return
        bezel(m, 0, 0, 0, 36., 10., SLATE, n=14)
        bezel(m, -19., 0, 0, 4., 8., SPAR, n=16)
        bezel(m, -20.5, 0, 0, 3.2, 6.7, ONYX, n=16)
        bezel(m, -22., 0, 0, 1.5, 5.4, color, 3.3, n=18)
        bezel(m, -22., 0, 0, 1.2, 2.4, GLASS, n=10)
        m.rod((-22.7, .8, -.7), (-23., .8, -.7), .86, WICK, 8)
        m.rod((-23., -.6, 1.), (-23.3, -.6, 1.), .38, TORCH, 6)
        bezel(m, 18.7, 0, 0, 2.7, 7.3, DARK, n=12)
        bezel(m, 20., 0, 0, 2.1, 5.1, color, n=12)
        for k in (-1, 1):
            m.box((2., 11. * k, 0.), (21., 3., 6.), PEARL, .84, ICE)
            m.box((1., 12.2 * k, .1), (9., 1., 2.5), color, .3)


def gate(m, side):
    """One of two folding ceramic harps, mirrored around the same palm."""
    level = m.detail
    bright, fill = (CYAN, AQUA) if side < 0 else (PINK, RUBY)
    contrast = PINK if side < 0 else CYAN
    paint = AZURE if side < 0 else CERISE
    enamel = FOAM if side < 0 else ROSE
    ceramic = PEARL if side < 0 else ICE
    end = 58. if side < 0 else 51.
    with m.at(scale=(1, side, 1)):
        if level == 0:
            band(m, 0., 135., 33., 38., -51., end, paint, steps=6)
            band(m, -17., 127., 5., 8., -43., end, bright, steps=6)
            return
        band(m, 1., 132., 34., 30., -51., end, SLATE, 6. if level == 3 else 0., HEMATITE)
        band(m, 0., 114., 24., 7., -44., end - 3., ONYX)
        band(m, -10., 111., 5., 4.8, -39., end - 2., bright)
        if level == 1:
            band(m, -17., 139., 6., 25., -42., 12., paint)
            band(m, -17., 136., 6., 32., 16., end, ceramic)
            band(m, 17., 138., 6., 26., -39., 12., paint)
            m.rod((-44., HINGE_Y, HINGE_Z), (23., HINGE_Y, HINGE_Z), 19., paint, 7)
            m.rod((22., HINGE_Y, HINGE_Z), (25., HINGE_Y, HINGE_Z), 10., bright, 7)
            return

        # A visible seam between the coloured and porcelain saddle pieces
        # leaves the dark flexible layer in the silhouette.
        for start, stop, shell, lip in [(-47., -21., ceramic, NICKEL), (-19., 8., paint, enamel),
                                       (10., 25., SLATE, HEMATITE), (27., end - 4.4, ceramic, NICKEL)]:
            band(m, 0., 138., 40., 29., start, stop, shell, 3.1, lip)
        band(m, -16.9, 119.5, 7., 8.3, -37., end - 6., ONYX)
        band(m, -21.2, 118.1, 2.6, 3.2, -36., end - 7., fill)
        band(m, 9.7, 111.8, 8., 4.9, -35., end - 7., bright)
        # Exposed, swept back triangular fin on each cheek.
        fin = [(147., -29.), (161., -13.), (158., 10.), (153., 35.),
               (145., 48.), (140., 44.), (143., 14.), (143., -12.)]
        m.panel(fin, 0., 28., paint, 1.8, face='yz', edge=enamel)
        m.panel([(152., -17.), (156., -12.), (154., 3.), (151., 16.), (149., 11.)],
                -14.4, 1.6, bright, .4 if level == 3 else 0., face='yz')
        # A second set of contacts faces outward and is most visible
        # from a distance when the wearer turns towards the viewer.
        bezel(m, 26., HINGE_Y, HINGE_Z, 7., 17., HEMATITE, n=14)
        m.rod((26., HINGE_Y, HINGE_Z), (30.4, HINGE_Y, HINGE_Z), 13., ONYX, 12)
        m.rod((28., HINGE_Y, HINGE_Z), (31.7, HINGE_Y, HINGE_Z), 8.5, bright, 10)
        band(m, 18., 119., 6., 7., -29., end - 7., SLATE)
        band(m, 21.3, 119., 2.6, 3.3, -27., end - 8., bright)
        with m.at(polar(20., 138., 17.5), (17.5, 0, 0)):
            m.box((.0, .0, .0), (3.4, 16., 16.), ONYX)
            for k in (-1., 1.):
                m.box((2., 4.3 * k, .0), (1.7, 3.1, 10.1), contrast)
        for k in range(5):
            a = -16.3 + k * 4.4
            band(m, 20.7, 142., 3., 12., a, a + 2.2, ONYX if k != 2 else bright, steps=1)
        if level == 2:
            bezel(m, 0., HINGE_Y, HINGE_Z, 51., 20., paint, n=10)
            bezel(m, -27., HINGE_Y, HINGE_Z, 5., 9., bright, n=10)
            cap(m, polar(-1., 132., end - 1.2), end - 1.2, bright)
            for j in range(5):
                a = -16.3 + j * 4.4
                band(m, -20.7, 142., 3., 12., a, a + 2.2, ONYX if j != 2 else bright, steps=1)
            band(m, 0., 152.9, 6.4, 2.9, -41., -28., bright)
            band(m, 0., 152.9, 5.4, 2.1, 30., end - 10., paint)
            band(m, -21.2, 138., 3., 12., 13., 21., contrast)
            return

        # Recesses, split light guides, induction plates and strain reliefs.
        for a, b in [(-37., -19.), (-17., -1.), (1., 14.), (16., 27.), (29., end - 6.)]:
            band(m, -22.64, 118., .86, 1.1, a, b, WICK if side < 0 else TORCH)
        for a, b in [(-41., -26.), (-16., 5.5), (12., 22.), (30., end - 9.)]:
            band(m, -20., 130., 2., 1.1, a, b, DARK)
        for j in range(13):
            a = -16.3 + j * 1.68
            band(m, -20.7, 143.5, 2.8, 11., a, a + .78, ONYX, .25, HEMATITE, 1)
            if j in (0, 1, 11, 12):
                band(m, -22.13, 143.4, .45, 7.6, a + .148, a + .588, bright, steps=1)
        for j in range(11):
            a = 28.5 + j * 1.78
            r = 147. if j % 3 == 0 else 148.2
            band(m, -20.15, r, .59, 2.1 + (148.2 - r) * 2., a, a + .49, INK, steps=1)
        for a in (-38., -26., -13., 3., 13., 21., 31., end - 9.):
            p = polar(-20., 134., a)
            with face(m, p):
                screw(m, 0., 0., 2.12, HEMATITE, rows=8)
        with m.at(polar(-21., 139., 17.5), (17.5, 0, 0)):
            m.box((0., 0., 0.), (3.4, 19.7, 16.8), DARK, 2., ANOD)
            m.box((-1.7, 0., 0.), (1.3, 16.6, 14.), ONYX, .5)
            for i in range(-1, 2):
                m.box((-2.64, 4.7 * i, 0.), (1.1, 2., 9.), contrast if i == 0 else bright, .31)
        # The end sensors catch a thin highlight along the inside of the fork.
        cap(m, polar(-1., 132., end - 1.2), end - 1.2, bright)
        for n in (-1., 1.):
            band(m, 8.82 * n, 152.9, 3.9, 2.3, -44., -25., SLATE, .53, SPAR)
            band(m, 8.82 * n, 153.3, 4.45, 1.7, 29., end - 9., SLATE, .45, NICKEL)
        band(m, 0., 153.4, 6.4, 2.9, -41., -28., bright, .68)
        band(m, 0., 153.1, 5.4, 2.1, 30., end - 10., paint, .58)
        # Concentric pivot with annular bearing, luminous index and load pin.
        for x, depth, radius, shade in [(1., 51., 22., HEMATITE), (-22., 11., 21.3, paint),
                                        (-27.4, 5., 18.2, SPAR), (-29., 5.7, 15.1, ONYX)]:
            bezel(m, x, HINGE_Y, HINGE_Z, depth, radius, shade, n=18)
        with m.at((0., HINGE_Y, HINGE_Z)):
            band(m, -32., 12.1, 2.1, 3.1, -45., 243., bright, .42, steps=21)
            bezel(m, -32., 0., 0., 4., 8.9, HEMATITE, n=14)
            m.rod((-33., 0., 0.), (-35., 0., 0.), 5.3, DARK, 6)
            m.rod((-33.7, 0., 0.), (-35.35, 0., 0.), 3.45, NICKEL, 6)
            for a in range(0, 360, 60):
                with face(m, polar(-28., 19.5, a)):
                    screw(m, 0., 0., 1.45, STEEL, rows=7, detail=False)


def orrery(m, inner):
    """Two independent gimbals. Radii leave room to turn in any plane."""
    d = m.detail
    r = 65. if inner else 91.5
    main = PINK if inner else CYAN
    pin = TORCH if inner else WICK
    other = CYAN if inner else PINK
    shell = CERISE if inner else AZURE
    if d == 0:
        if not inner:
            band(m, 0., r, 9., 7., 0., 360., main, steps=12)
        return
    if d == 1:
        band(m, 0., r, 8.7, 6.7, 0., 360., main, steps=16)
        return
    # Open arcs rather than complete circles. Their tips take a fraction
    # of the orbital light, like travelling comets during a change of state.
    cut = 128. if inner else 148.
    for a in ((-48., 132.) if inner else (-119., 61.)):
        band(m, 0., r, 9., 7., a, a + cut, HEMATITE, 1.31 if d > 2 else 0., SPAR)
        band(m, -4.4, r + .21, 2.8, 2.56, a + 1.1, a + cut - 3., main)
        band(m, 0., r - 3.78, 4.93, 1.95, a + 4., a + cut - 1., main)
        band(m, 0., r, 12.6, 11., a - 3., a + 21., shell, 1.4 if d > 2 else 0., PEARL)
        if d == 2:
            p = polar(.0, r, a + 3.2)
            m.rod((-8.6, p[1], p[2]), (8.6, p[1], p[2]), 7.6, SLATE, 9)
            m.rod((-11.4, p[1], p[2]), (10.3, p[1], p[2]), 4.8, main, 8)
        if d == 3:
            band(m, 0., r + 4., 1.81, 1.7, a + 22., a + cut - 2., SPAR)
            band(m, 0., r, 11., 9., a + cut - 8., a + cut + .8, SLATE, 1.64, NICKEL)
            band(m, -5.8, r + .16, 1.7, 2.8, a + cut - 7., a + cut - .1, other, .36)
            band(m, 2.81, r - 3., 1.27, 2., a + 34., a + cut - 11., pin)
            for i in range(5):
                ang = a + 37. + i * 6.4
                band(m, -4.8, r + 2.12, 1.63, 2.13, ang, ang + 1.95, DARK, steps=1)
            for i in range(3):
                ang = a + 11. + i * 3.
                band(m, -6.73, r, 1.33, 5.38, ang, ang + 1.6, pin, steps=1)
            # Tiny hand-polished optical beads. Each counterweight has a
            # coloured rim and a narrow reflective pin that flashes on spin.
            p = polar(.0, r, a + 3.2)
            bezel(m, *p, 16., 8., ONYX, n=12)
            bezel(m, -7.3, p[1], p[2], 4.1, 6.96, NICKEL, n=12)
            bezel(m, 8.1, p[1], p[2], 3.6, 6.14, shell, n=9)
            bezel(m, -9.2, p[1], p[2], 2.1, 5.72, DARK, n=10)
            m.ball((-10., p[1], p[2]), (3.3, 4.35, 4.35), main, 12, 6)
            m.ball((-12.4, p[1] + .63, p[2] + .2), (1.67, 1.5, 1.5), pin, 8, 4)
            m.ball((10.1, p[1], p[2]), (2., 3., 3.), main, 8, 4)


def disc(m, miniature=False, petal=False):
    """Luminous returning disc. Local Z is the spin axis.

    A broad threefold pattern remains readable when the mesh is edge-on
    and when the spinning projectile subtends only a few pixels.
    """
    d = m.detail
    main = AQUA if miniature else FOCUS
    rim = RUBY if miniature else HALO
    white = WICK if miniature else BIANCA
    size = 46. / 220. if miniature else 1.
    with m.at(rot=(0, -90., 0.), scale=(size, size, size)):
        if d == 0:
            band(m, 0., 181., 27., 76., .0, 360., main, steps=12)
            band(m, 0., 114., 24., 36., .0, 360., rim, steps=10)
            return
        if d == 1:
            band(m, 0., 199., 29., 39., 0., 360., main, steps=20)
            band(m, 0., 138., 26., 48., 0., 360., rim, steps=16)
            for i in range(3):
                a = i * 120.
                band(m, 0., 158., 36., 118., a, a + 19., white, steps=2)
            return

        # A single foreground petal spans 120 degrees. The coarser
        # pickups, distant competitors and the flying disc use all three.
        for i in range(1 if petal else 3):
            a = i * 120.
            band(m, 0., 209., 13., 19., a, a + 98., main, 2.1 if d == 3 else 0., white, steps=13)
            band(m, 0., 208., 13., 22., a + 102., a + 118., rim, steps=3)
            band(m, 0., 173., 27., 38., a - 5., a + 68., ONYX, 4.2 if d == 3 else 0., SPAR, steps=10)
            band(m, 0., 182., 21., 21., a + 68., a + 91., rim, steps=5)
            band(m, 0., 126., 19., 41., a + 9., a + 112., rim, 2.5 if d == 3 else 0., ROSE, steps=14)
            band(m, 0., 101., 27., 16., a + 18., a + 120., main, steps=13)
            # Heavy pearlescent crown between the paired tracks.
            with m.at(rot=(a, 0., 0.)):
                vane = [(100., -9.), (149., -22.), (195., -17.), (215., -5.),
                        (213., 8.), (173., 20.), (134., 19.), (101., 9.)]
                m.panel(vane, 0., 39., PEARL, 4. if d == 3 else 1., face='yz', edge=NICKEL)
                if d == 3 or not miniature:
                    m.rod((-21., 166., -.5), (21., 166., -.5), 17., SLATE, 10)
                    m.rod((-22.5, 166., -.5), (22.5, 166., -.5), 12., DARK, 10)
                    m.rod((-23.5, 166., -.5), (23.5, 166., -.5), 7.91, rim, 8)
            for side in (-1, 1):
                band(m, 13.95 * side, 175., 3.4, 17.4, a + 11., a + 63., white, steps=6)
                if not miniature:
                    band(m, 9.5 * side, 114., 2.71, 8.2, a + 13., a + 108., CERISE, steps=11)
                    band(m, 10.3 * side, 132., 2.64, 5.7, a + 15., a + 56., PINK, steps=6)
                    for j in range(3):
                        k = a + 15. + 6. * j
                        band(m, 15.35 * side, 181., 3.7, 17., k, k + 1.74, INK, steps=1)
                if d == 3:
                    band(m, 15.43 * side, 173., 2.77, 11.44, a + 13., a + 56., main, steps=7)
                    band(m, 10.77 * side, 133., 3.41, 10., a + 26., a + 104., TORCH, steps=10)
                    band(m, 5.8 * side, 217., 4.01, 4.6, a + 2., a + 94., white, steps=12)
                    for j in range(4):
                        k = a + 15. + 6. * j
                        band(m, 16.8 * side, 183., 2.7, 13., k, k + 1.74, INK, steps=1)


def grade(m, level):
    """Upgraded armature inlay. The moving arms retain their own colours."""
    alloy = BRASS if level == 2 else Surface('89b9e8', .28, .5)
    light = Surface('ffd558', .25, .31, 2.3, 5) if level == 2 else CYAN
    with face(m, DISPLAY, NORMAL):
        for side in (-1., 1.):
            with m.at(scale=(1, side, 1)):
                m.box((.49, 50.8, 0.), (3.75, 4.6, 30.), alloy, 1.1, PEARL)
                m.box((2.61, 50.7, 0.), (1.17, 1.83, 20.6), light, .45)
        for i in range(level):
            m.plate(1.38, rect(4.5, 1.76, .35, center=(36. + i * 5.8, 17.72)), light)


def brand(m, y, z, h, first=AQUA, second=RUBY, x=.3):
    """Double-lobed orbit mark with a single crossing at the equator."""
    for side, ink in [(-1., first), (1., second)]:
        path = np.array([(0., 0.), (.37, .393), (.561, .431), (.727, .319), (.799, .143),
                         (.799, -.145), (.715, -.342), (.496, -.456), (.334, -.386), (0., 0.)])
        path *= (h * side, h * side)
        stroke(m, path + (y, z), .138 * h, ink, x=x + .015 * side)


def screen(m):
    """The engraved backplate and a fixed layer behind the charge readout."""
    d = m.detail
    with face(m, DISPLAY, NORMAL):
        m.box((-9.1, 0., 0.), (17.7, 111., 54.), SLATE, 4.1 if d > 1 else 0., HEMATITE)
        m.box((-1.87, 0., 0.), (4.38, 101., 48.), PEARL, 1.72 if d > 1 else 0., NICKEL)
        m.box((.13, 0., 0.), (1.66, 94.5, 40.), GLASS, .63 if d > 1 else 0., DARK)
        if d < 2:
            m.box((1.1, 0., -5.), (.9, 61., 5.), CYAN)
            return
        # The transfer link terminates just outside the active display.
        m.box((-9.4, -57., 0.), (14.8, 14.4, 22.), SLATE, 3.5, HEMATITE)
        m.rod((-4.2, -59., 0.), (.6, -59., 0.), 8.13, DARK, 12)
        m.rod((-.8, -59., 0.), (1.75, -59., 0.), 6.1, SPAR, 12)
        m.rod((1.64, -59., 0.), (2.9, -59., 0.), 4.23, CYAN, 10)
        if d == 2:
            for i in range(9):
                m.plate(1.34, rect(7.5, 6., center=(9.36 * (i - 4), -10.)), CYAN if i < 6 else PINK)
            text(m, 'LOOP', 0., 5., 12., PRINT, x=1.21)
            return
        # Sun hood, bright edge wear and a gasket between ceramic and LCD.
        m.box((1., 0., 22.3), (6.2, 92., 3.7), SLATE, 1.1, SPAR)
        m.box((1.95, 4., -21.2), (3.17, 75., 2.24), HEMATITE, .73)
        for side in (-1., 1.):
            for z in (-19., 19.):
                screw(m, 49.25 * side, z, 1.47, ANOD, x=.57, rows=8)
        m.plate(1.16, rect(.8, 24., center=(-11.8, 3.8)), SLATE)
        m.plate(1.22, rect(.6, 9.84, center=(-11.8, 8.)), CYAN)
        m.plate(1.15, rect(14., 2., center=(30., 17.72)), ONYX)
        brand(m, -.32, 8.95, 9.76, CYAN, PINK, 1.64)
        text(m, 'LOOP', 24.9, 8.95, 10.11, ION, x=1.63, w=.671, bold=.157, tracking=.24, slant=.12)
        reserve_mark(m,1.55,-.45,-3.87,AQUA,1.32)
        m.plate(1.59, rect(7.5, 1.53, center=(38., -5.53)), RUBY)
        m.plate(1.69, rect(5.4, 1.42, center=(36.93, -2.64)), CYAN)
        for i in range(9):
            y = (i - 4.) * 9.44
            m.plate(1.1, np.array([[-4.2, -3.66], [2.83, -3.66], [4.1, 3.67], [-2.91, 3.67]])
                    + (y, -13.1), SLATE)
        for i in range(5):
            m.plate(1.14, rect(.66, 2.2, center=(-41.9, 12. - 4.55 * i)), AQUA)
        wear(m, [(-42., -23.), (-19., -23.), (-12., -23.)], 709, bright=ICE, dark=SLATE, x=.49, n=5)


def digit(m, count):
    """One draw for the current number and its nine discrete light segments."""
    with face(m, DISPLAY, NORMAL):
        ink = CYAN if count > 2 else PINK
        lit = ('abcdef', 'bc', 'abdeg', 'abcdg', 'bcfg',
               'acdfg', 'acdefg', 'abc', 'abcdefg', 'abcdfg')[count]
        for name, y, z, vertical in [
            ('a', 0., 9.6, False), ('b', 6., 4.86, True), ('c', 6., -4.86, True),
            ('d', 0., -9.6, False), ('e', -6., -4.86, True), ('f', -6., 4.86, True),
            ('g', 0., 0., False)
        ]:
            u = 4.62 if vertical else 5.94
            path = np.array([[-u, 0.], [1.32 - u, -1.33], [u - 1.32, -1.33],
                             [u, 0.], [u - 1.32, 1.33], [1.32 - u, 1.33]])
            if vertical:
                path = path[:, ::-1] * (1., -1.)
            path += (y, z)
            path[:, 0] += .108 * path[:, 1]
            m.plate(1.65, path + (-27., 5.03), ink if name in lit else ONYX)
        for i in range(count):
            y = (i - 4.) * 9.44
            m.plate(1.68, np.array([[-4., -3.56], [2.75, -3.56], [4., 3.56], [-2.75, 3.56]])
                    + (y, -13.1), CYAN if i < 6 and count > 2 else PINK)


def cradle(m):
    """Pressure cuff, spun rails and asymmetric telemetry housing."""
    d = m.detail
    high = d == 3
    ring_origin = (-168., 11., -149.)
    with m.at(ring_origin, (0., -5., -4.), scale=(1., 1.13, .94)):
        band(m, 0., 47., 34., 11., 0., 360., SLATE, 2.4 if high else 0., SPAR,
             steps=(8, 13, 22, 38)[d])
        if d >= 2:
            band(m, -16.3, 47.4, 7., 8.4, -182., 154., HEMATITE, 1.44 if high else 0., NICKEL,
                 steps=(24 if high else 16))
            band(m, 17.6, 49., 5.7, 9., 7., 184., ONYX, .85 if high else 0., steps=16)
            band(m, 0., 51., 29., 11., 25., 122., PEARL, 2.1 if high else 0., NICKEL, steps=14)
            band(m, -15.1, 54., 3.68, 3.7, 23., 119., CYAN, .9 if high else 0., steps=14)
            if high:
                band(m, -4., 56.9, 4.1, 2.2, 26., 117., VIOLET, .58, steps=16)
                for angle in (30., 64., 98.):
                    band(m, -6.1, 56.9, 6.34, 3.3, angle, angle + 12., CERISE, .65, steps=4)
                for angle in range(-130, -40, 9):
                    band(m, 0., 52.3, 17.2, 1.78, angle, angle + 4.4, ONYX, steps=1)
    for s in (-1., 1.):
        color = CERISE if s > 0 else AZURE
        light = PINK if s > 0 else CYAN
        with m.at(scale=(1, s, 1)):
            y = 11. * s
            # The floating assembly is captured by two swept side cheeks.
            rail = [(-176., 45. + y, -151.), (-147., 68. + y, -153.),
                    (-110., 91. + y, -143.), (-59., 104., -118.),
                    (-34., HINGE_Y, HINGE_Z)]
            if d == 0:
                m.rod((-168., 51. + y, -149.), (-4., HINGE_Y, HINGE_Z), 16., color, 5)
                continue
            m.pipe(rail, [12., 17., 15., 19., 17.], SLATE, n=(0, 6, 8, 12)[d], up=(0, 0, 1),
                   samples=(0, 0, 0, 14)[d], power=.54)
            if d == 1:
                continue
            m.rod((-45., HINGE_Y, HINGE_Z), (-21., HINGE_Y, HINGE_Z), 18.,
                  HEMATITE, 18 if high else 9, bevel=1.5 if high else 0.)
            m.rod((-49., HINGE_Y, HINGE_Z), (-42., HINGE_Y, HINGE_Z), 14.2,
                  color, 16 if high else 8, bevel=.9 if high else 0.)
            m.rod((-51., HINGE_Y, HINGE_Z), (-48., HINGE_Y, HINGE_Z), 9.1, DARK, 14 if high else 8)
            m.rod((-51.41, HINGE_Y, HINGE_Z), (-50., HINGE_Y, HINGE_Z), 6.1, light, 12 if high else 8)
            m.pipe([(-174., 57. + y, -149.), (-133., 87. + y, -140.),
                    (-93., 107., -123.), (-58., 116., -96.), (-32., HINGE_Y, HINGE_Z)],
                   [3., 4.1, 5.7, 4.1, 3.9], color, 8 if high else 5,
                   up=(0, 0, 1), samples=15 if high else 0)
            if high:
                for index in (0., 1.):
                    q = [(-159., 56. + y, -142. + index * 6.4), (-143., 87. + y, -147. + index * 7.2),
                         (-116., 110. + y * .53, -141. + index * 6.7), (-62., 128., -119. + index * 7.2),
                         (-36., 117., -101. + index * 5.), (-27., HINGE_Y + 12., HINGE_Z)]
                    m.pipe(q, [3.7, 3.23, 3.11, 3.29, 3.15, 3.7], WIRE if index else light,
                           7, up=(0, 0, 1), samples=20)
                # Rear mounting cleats and pinned flexures. Open slots show
                # the individual conductors, their ends disappearing inside.
                for anchor, angle in [((-124., 89. + y, -142.), 13.),
                                      ((-69., 107., -122.), 22.)]:
                    with m.at(anchor, (5., -angle, 11.)):
                        m.box((0., 0., 0.), (11.4, 38., 36.), HEMATITE, 3.4, NICKEL)
                        m.box((0., 14.3, 1.), (14., 17., 23.), ONYX, 2., SPAR)
                        m.box((0., 19.4, 3.), (13., 7., 12.), color, 1.5, PEARL)
                with face(m, (-47., HINGE_Y, HINGE_Z)):
                    for a in range(30, 390, 90):
                        p = polar(.0, 11., a)
                        screw(m, p[1], p[2], 1.7, HEMATITE, x=2., rows=8, detail=False)
                    brand(m, 0., 0., 5.67, DARK, DARK, x=4.7)
            if s > 0.:
                with m.at((-113., 98., -105.), (4., -18., 23.)):
                    m.box((0., 0., 0.), (98., 33.3, 40.), color, 5., ROSE)
                    m.box((-3., 0., 17.), (84., 36., 13.), SLATE, 2.4, HEMATITE)
                    m.box((3., 1., 24.), (59., 17., 2.3), ONYX, .94)
                    if high:
                        with face(m, (0., 0., 25.24), (0, 0, 1), (0, -1, 0)):
                            text(m, 'ORBIT', 3., 0., 6.6, PRINT, x=.27, w=.714, slant=.1)
                            slash(m, -21.7, 0., 7.2, CYAN, x=.26)
                        for j in range(8):
                            m.box((-32.7 + 7.9 * j, -16.2, 6.), (4.6, 3.2, 12.), ONYX, .87)
                    with face(m, (-49.5, 0., 0.)):
                        m.box((.0, 0., 1.), (3.3, 25., 32.), DARK, 1.3, SPAR)
                        if high:
                            bezel(m, 2.7, 0., 1., 5., 11., SLATE, n=14)
                            bezel(m, 5., 0., 1., 2.6, 8., light, 5., n=16, b=.51)
                            bezel(m, 5., 0., 1., 2.6, 4.5, DARK, n=10)
                            brand(m, 0., 1., 4., CYAN, CYAN, x=6.7)
                        else:
                            m.rod((1., 0., 1.), (4., 0., 1.), 7., light, 8)
    if d == 0:
        return
    m.rod((-130., -78., -143.), (-121., -90., -103.), 16., HEMATITE, 11 if high else 6)
    if d >= 2:
        m.rod((-129., -79., -138.), (-124., -87., -119.), 17.4, DARK, 11 if high else 6)
        m.rod((-126., -82., -129.), (-125., -84., -124.), 17.9, AZURE, 11 if high else 6)
    with face(m, DISPLAY, NORMAL):
        m.box((-20., -3., -9.), (26., 75., 42.), DARK, 3.6 if d > 1 else 0., SLATE)
        if high:
            m.box((-10., -11., -24.), (11., 63., 8.), VIOLET, 1.66, CERISE)
            with face(m, (-9., 48., 0.), (0, 1., 0.)):
                code(m, 0., 1.7, 9., 15., 311, PRINT, .44)
    screen(m)


def touch(m):
    """The existing touch pose re-authored for the left hand."""
    from gloves import palm
    palm(m, tap=True)


def world(m):
    cradle(m)
    gate(m, -1)
    gate(m, 1)
    with m.at(rot=(-29., 18., 11.)):
        orrery(m, False)
    with m.at(rot=(58., -26., -13.)):
        orrery(m, True)
    with m.at(rot=(-14., -36., 0.)):
        disc(m, miniature=True)


def build(publish=False, samples=0, names=()):
    target = OUT if publish else STAGE
    def create(name, draw, detail=3, amount=1., **options):
        if names and not any(name.startswith(p) for p in names):
            return
        m = Mesh(detail)
        draw(m, **options)
        if detail==3 and name in ('','gate_l','gate_r'):
            patina.finish(m,591+len(name)+(name=='gate_r'),88 if not name else 64)
        m.write('loop' + ('_' + name if name else ''), target=target, ao=int(samples * amount),
                reach=.048 if detail == 3 else .095, weight=.63 if detail == 3 else .51, close=detail == 3)
    create('', cradle)
    for suffix, side in [('l', -1), ('r', 1)]:
        create('gate_' + suffix, gate, side=side)
    create('orbit', orrery, inner=False)
    create('orbit_in', orrery, inner=True)
    create('seed', disc, miniature=True, petal=True)
    create('touch_l', touch)
    for i in range(10):
        create('digit' + str(i), digit, amount=0., count=i)
    create('ion', grade, amount=0., level=1)
    create('solar', grade, amount=0., level=2)
    for detail, suffix in [(2, ''), (1, '_lod1'), (0, '_lod2')]:
        create('world' + suffix, world, detail=detail, amount=(.34, .54, .83)[detail])
        create('disc_world' + suffix, disc, detail=detail, amount=.0)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--publish', action='store_true', help='write the approved exports to Content/Forge')
    parser.add_argument('--samples', type=int, default=64)
    parser.add_argument('names', nargs='*', help='optional mesh stems, minus suit_loop_')
    args = parser.parse_args()
    if args.samples < 0:
        parser.error('sample count must be nonnegative')
    build(args.publish, args.samples, args.names)
