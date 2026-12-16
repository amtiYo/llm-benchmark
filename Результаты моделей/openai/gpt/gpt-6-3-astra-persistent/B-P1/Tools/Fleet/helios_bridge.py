"""An open-air wheelhouse with canted glazing, travel doors and instrument bays."""

from math import sin

from drydock import NX, NY, ORIGIN, X, Y, Z, add, corner_rect, rot_y, rot_z, scale
from helios_console import pilothouse
from helios_detail import (
    Carrier, alloy, amber, aqua, black, bronze, chalk, charcoal, cold, coral, cream, dusk,
    glass, glow, gray, horizon, ice, lit, metal, mint, mirror, navy, nickel, oil, orange,
    port_lamp, rescue, right_lamp, rubber, saffron, seal, seagreen, shade, skid, slate, smoke,
    teal, tracks, webbing, white, screen,
)
from helios_layout import BRIDGE, DOOR, LAMPS, ROOF, SIDES, UPPER
from helios_signal import roofstations, uptakes

AFT, FRONT, BEAM = BRIDGE
HIGH = ROOF-UPPER-0.47
SILL = 1.04
HEAD = 3.15
PANE = HEAD-SILL
LOW = 0.5*SILL
TOP = 0.5*(HEAD+HIGH)
MID = 0.5*(SILL+HEAD)


def doorway(d, half_width, sill, message):
    """Outer face looks towards -X. Both doors park in the wall recesses."""
    if not d.form:
        return
    d.box((0., 0., sill+0.07), (0.418, 2*half_width+0.39, 0.162), gray)
    d.mark((-0.212, 0., sill+0.073), Y, Z, half_width*1.93, 0.071, mint)
    d.mark((0.213, 0., sill+0.072), NY, Z, half_width*1.93, 0.067, aqua)
    d.mark((0., 0., 0.013), Y, X, half_width*2., 0.467, charcoal)
    for s in SIDES:
        y = half_width*s
        d.box((0., y, 0.5*sill), (0.424, 0.142, sill), alloy)
        if not d.near:
            continue
        d.mark((-0.214, y, 1.571), Y, Z, 0.103, 1.919, lit)
        d.mark((0.217, y, 1.571), NY, Z, 0.097, 1.926, cold)
        d.box((0., y-0.066*s, 0.353), (0.361, 0.106, 0.692), rubber)
        if d.hi:
            d.mark((-0.224, y, 0.384), Y, Z, 0.106, 0.528, rescue)
            d.mark((0.224, y, 0.384), NY, Z, 0.103, 0.531, amber)
            d.box((0., y+0.264*s, 1.371), (0.528, 0.27, 0.623), gray, 0.019, nickel)
            for i in SIDES:
                v,u = scale(X,i),scale(Y,-i)
                p = i*0.267,y+0.264*s,1.372
                d.mark(p, u, Z, 0.208, 0.544, seal, 0.032)
                d.mark(add(p,(0.003*i,0.,0.154)), u, Z, 0.146, 0.11, aqua)
                d.dot(add(p,(0.006*i,0.,-0.093)), u, Z, 0.076, mint, 10)
            d.handle((0., y-0.056*s, 1.229), scale(X,-s), Z, 0.239, 0.067, 0.019, orange)
    d.mark((-0.181, 0., sill+0.669), Y, Z, 2.49, 0.711, navy)
    d.inscription((-0.186, 0., sill+0.691), NX, "BRIDGE", 0.317, white,
                  width=0.712, spacing=0.218)
    if d.near:
        d.mark((0.181, 0., sill+0.671), NY, Z, 2.199, 0.596, coral)
        d.inscription((0.185, 0., sill+0.671), X, message, 0.264, cream,
                      width=0.676, spacing=0.196)
        d.caution((0.081, 0., 0.018), Y, X, half_width*1.94, 0.111, 12, chalk, seagreen)
        if d.hi:
            d.box((-0.204, 0., sill+0.223), (0.161, 2*half_width+0.831, 0.191), metal,
                  0.023, alloy)
            for k in (-2,-1,0,1,2):
                d.bolt((-0.285, 0.713*k, sill+0.224), NX, 0.039, bronze)
            d.lightbox((0.21, 0., sill+1.106), NY, Z, 1.523, 0.137, cold, alloy)


def life_vest(d, p):
    with d.at(p):
        d.box((0., 0., 0.), (0.11, 0.601, 0.688), orange, 0.037, rescue)
        d.box((0.058, 0., 0.221), (0.019, 0.178, 0.337), charcoal, 0.008, gray)
        for s in SIDES:
            d.prism((0.081, s*0.171, 0.), Y, Z,
                    [(-0.109, -0.293), (0.114, -0.287), (0.124, 0.206),
                     (0.066, 0.353), (-0.041, 0.353), (-0.11, 0.241)],
                    0.079, rescue, 0.019, orange)
            d.mark((0.124, s*0.171, 0.158), NY, Z, 0.152, 0.062, chalk)
            d.mark((0.125, s*0.171, 0.044), NY, Z, 0.167, 0.116, saffron)
        for z in (-0.071,-0.241):
            d.box((0.121, 0., z), (0.041, 0.601, 0.057), webbing)
            d.box((0.141, 0., z), (0.034, 0.126, 0.074), metal)
            d.mark((0.161, 0., z), NY, Z, 0.085, 0.038, black)


def rear(d):
    with d.at((AFT, 0., UPPER)):
        d.box((0., 0., (HIGH+2.72)*0.5), (0.356, 3.2, HIGH-2.72), ice)
        doorway(d, 1.60, 2.72, "FLIGHT")
        for s in SIDES:
            with d.at(ORIGIN, mirror(s)):
                d.box((0., 4.38, 0.5*HIGH), (0.356, 5.56, HIGH), ice)
                d.mark((-0.181, 4.38, 1.622), Y, Z, 5.522, 3.234, horizon)
                d.mark((-0.183, 4.38, 0.449), Y, Z, 5.496, 0.398, coral)
                if not d.form:
                    continue
                d.mark((0.181, 4.381, 1.201), NY, Z, 5.418, 2.373, dusk)
                d.mark((0.182, 4.381, 0.327), NY, Z, 5.28, 0.116, orange)
                d.mark((-0.186, 4.38, 2.081), Y, Z, 4.782, 1.872, glass,
                       0.317 if d.near else 0.)
                d.mark((-0.188, 4.38, 2.515), Y, Z, 4.29, 0.693, smoke)
                d.mark((-0.192, 4.38, 2.054), Y, Z, 2.215, 1.537, navy)
                d.sun((-0.196, 4.38, 2.1), Y, Z, 1.127, saffron, white)
                if not d.near:
                    continue
                d.mark((-0.184, 4.38, 3.549), Y, Z, 4.407, 0.477, teal)
                d.inscription((-0.188, 4.38, 3.544), NX, "PORT" if s < 0 else "STARBOARD", 0.318, chalk,
                              width=0.734, spacing=0.201, slant=0.111)
                d.box((-0.221, 6.969, 1.819), (0.242, 0.231, 3.544), alloy)
                d.box((0.224, 6.886, 1.763), (0.257, 0.379, 3.427), gray)
                d.box((0.198, 4.498, 1.723), (0.079, 4.13, 1.028), navy,
                      0.033 if d.hi else 0., metal)
                d.mark((0.243, 4.493, 2.091), NY, Z, 3.976, 0.178, saffron)
                d.inscription((0.249, 4.49, 2.092), X, "SURVIVAL", 0.124, charcoal, width=0.724)
                d.box((0.237, 4.502, 0.792), (0.309, 3.913, 0.634), metal,
                      0.048 if d.hi else 0., alloy)
                d.grate((0.397, 4.528, 0.792), NY, Z, 3.743, 0.476, 6)
                if d.hi:
                    for i in SIDES:
                        y = 4.392+1.769*i
                        d.bar((-0.186, y, 1.219), (-0.186, y+0.189, 2.949),
                              0.087, 0.111, metal)
                        d.mark((-0.201, y-0.219, 1.443), Y, Z, 0.193, 0.089, aqua)
                        d.handle((-0.165, y, 0.813), Y, Z, 0.789, 0.138, 0.031, nickel)
                    for k in range(5):
                        life_vest(d, (0.261, 2.941+k*0.772, 1.639))
                    for k in range(6):
                        d.bolt((-0.346, 6.969, 0.356+0.568*k), NX, 0.037)
                    for y in (2.219, 6.53):
                        d.rod((0.208, y, 0.163), (0.208, y, 2.82), 0.061, gray, 8)
                        d.rod((0.208, y, 2.712), (0.208, y, 3.702), 0.049, bronze, 8)
                    d.lightbox((0.214, 4.371, 2.773), NY, Z, 2.167, 0.164, cold, metal)


def broadside(d, side):
    a,b = DOOR-1.42,DOOR+1.42
    end = FRONT-1.31
    length = end-b
    x = 0.5*(b+end)
    with d.at((0., side*BEAM, UPPER), mirror(side)):
        with d.at((DOOR, 0., 0.), rot_z(-90.)):
            doorway(d, 1.42, 2.70, "PORT" if side < 0 else "STARBOARD")
        d.box(((AFT+a)*0.5, 0., HIGH*0.5), (a-AFT, 0.352, HIGH), ice)
        d.box((DOOR, 0., (HIGH+2.7)*0.5), (2.84, 0.352, HIGH-2.7), ice)
        d.box((x, 0., LOW), (length, 0.352, SILL), cream)
        d.box((x, 0., TOP), (length, 0.352, HIGH-HEAD), cream)
        d.box((11.43, 0., MID), (0.201, 0.352, PANE), navy)
        d.mark((x, 0.181, 0.739), X, Z, length, 0.531, navy)
        d.mark((x, 0.181, TOP), X, Z, length, 0.679, navy)
        if not d.form:
            return
        d.mark(((AFT+a)*0.5, 0.181, 1.927), X, Z, a-AFT-0.084, 3.75, rescue)
        d.inscription(((AFT+a)*0.5, 0.183, 2.636), Y, "62", 0.736,
                      white, width=0.686, slant=0.076)
        d.mark((x, 0.184, 0.426), X, Z, length, 0.129, teal)
        d.mark((x, -0.181, LOW), NX, Z, length, SILL, dusk)
        d.mark((x, -0.181, TOP), NX, Z, length, 0.645, gray)
        d.box((x, 0., SILL-0.006), (length, 0.447, 0.109), alloy)
        d.box((x, 0., HEAD-0.036), (length, 0.439, 0.109), gray)
        d.box((b+0.094, 0., MID), (0.177, 0.361, PANE), navy)
        if not d.near:
            return
        d.box((x, 0., HEAD-0.211), (length, 0.086, 0.351), glass)
        d.mark((x, 0.047, HEAD-0.263), X, Z, length, 0.086, smoke)
        d.mark((x, -0.047, HEAD-0.233), NX, Z, length, 0.106, smoke)
        d.mark((11.431, 0.179, MID), X, Z, 0.079, 1.976, metal)
        d.mark((11.431, -0.179, MID), NX, Z, 0.084, 1.981, metal)
        d.mark((x, -0.184, 0.815), NX, Z, length-0.269, 0.087, teal)
        d.inscription((x, 0.186, TOP+0.041), Y, "OCEAN RESCUE", 0.253,
                      white, width=0.848, spacing=0.217)
        d.mark(((AFT+a)*0.5, -0.182, 1.794), NX, Z, 1.169, 3.48, navy)
        d.grate(((AFT+a)*0.5, -0.186, 2.687), NX, Z, 0.762, 0.541, 7, seal, metal)
        if d.hi:
            d.grate(((AFT+a)*0.5, 0.187, 1.303), X, Z, 0.839, 0.768, 6, navy, gray)
            for i in SIDES:
                q = x+1.381*i
                d.handle((q, -0.181, 0.749), NX, Z, 1.27, 0.088, 0.031, nickel)
                d.mark((q, -0.183, 0.398), NX, Z, 1.826, 0.435, gray, 0.071)
                d.grate((q, -0.187, 0.398), NX, Z, 1.656, 0.326, 4)
                d.mark((q, 0.183, 0.72), X, Z, 0.719, 0.141,
                       port_lamp if side < 0 else right_lamp)
                for k in range(3):
                    d.bolt((11.43, i*0.178, 1.449+k*0.626), scale(Y,i), 0.034)
            d.box((5.207, -0.234, 1.488), (0.782, 0.196, 0.932), gray, 0.029, metal)
            d.mark((5.207, -0.336, 1.486), NX, Z, 0.701, 0.838, seal, 0.019)
            d.mark((5.207, -0.339, 1.703), NX, Z, 0.611, 0.321, screen)
            d.inscription((5.207, -0.341, 1.722), NY, "LINK", 0.121, aqua, width=0.717)
            for k in range(4):
                d.dot((5.004+k*0.138, -0.344, 1.311), NX, Z, 0.044, mint if k else coral, 9)


def windscreen(d):
    """The two corner lites are fixed solar glass. Six centre mullions and
    the two wipers leave a direct view of the bows over the console."""
    with d.at((FRONT, 0., UPPER)):
        d.box((0., 0., LOW), (0.36, 11.70, SILL), ice)
        d.box((0.25, 0., TOP), (0.56, 11.70, HIGH-HEAD), navy)
        d.mark((0.184, 0., 0.746), NY, Z, 11.673, 0.551, navy)
        d.mark((0.184, 0., 0.31), NY, Z, 11.676, 0.231, teal)
        d.mark((0.536, 0., TOP), NY, Z, 11.372, 0.429, coral)
        for s in SIDES:
            with d.at(ORIGIN, mirror(s)):
                # Canted vertical frames lean into the forward roof visor.
                d.bar((0., 2.15, SILL-0.041), (0.262, 2.15, HEAD+0.066),
                      0.205, 0.291, navy)
                d.bar((0., 5.79, SILL-0.042), (0.193, 5.79, HEAD+0.025),
                      0.241, 0.286, navy)
                with d.at((-0.655, BEAM-0.655, 0.), rot_z(-45.)):
                    d.box((0., 0., LOW), (1.944, 0.402, SILL), ice)
                    d.box((0., 0., TOP), (1.944, 0.402, HIGH-HEAD), navy)
                    d.box((0., 0., MID), (1.926, 0.177, PANE), glass)
                    d.mark((0., 0.205, 0.742), X, Z, 1.944, 0.545, navy)
                    if d.form:
                        d.mark((0., 0.093, 2.491), X, Z, 1.883, 0.534, smoke)
                        d.mark((0., -0.093, 2.456), NX, Z, 1.872, 0.491, smoke)
                        d.mark((0., 0.205, 0.313), X, Z, 1.932, 0.228, teal)
                        d.mark((0., 0.205, TOP), X, Z, 1.93, 0.425, coral)
                        d.mark((0., -0.205, LOW), NX, Z, 1.918, 0.992, dusk)
                        d.box((-0.911, 0., MID), (0.137, 0.327, 2.114), navy)
                        if d.near:
                            d.box((0., 0., SILL), (1.992, 0.464, 0.127), metal)
                            d.box((0., 0., HEAD), (2.008, 0.498, 0.142), alloy)
                            d.lightbox((0., 0.237, 0.754), X, Z, 1.208, 0.194,
                                       port_lamp if s < 0 else right_lamp, gray)
                            d.mark((0., -0.097, 1.384), NX, Z, 1.193, 0.237, navy)
                            d.inscription((0., -0.102, 1.393), NY, "HELIOS", 0.134, ice,
                                          width=0.734, spacing=0.208)
                            if d.hi:
                                for k in (0.136, 0.491):
                                    d.bar((0.24-k, 0.094, 1.133), (0.713-k, 0.094, 2.985),
                                          0.027, 0.043, oil)
                if d.near:
                    d.bar((0.131, 2.15, 1.079), (0.401, 2.15, 3.088), 0.069, 0.063, alloy)
                    d.bar((-0.124, 2.15, 1.133), (0.106, 2.15, 3.056), 0.061, 0.071, metal)
                    d.bar((0.325, 4.782, 3.006), (0.174, 4.348, 1.733), 0.037, 0.061, seal)
                    d.bar((0.307, 4.351, 2.789), (0.102, 4.351, 1.317), 0.051, 0.043, rubber)
                    d.box((0.353, 4.776, 3.135), (0.379, 0.428, 0.294), metal,
                          0.037 if d.hi else 0., alloy)
                if d.hi:
                    d.bolt((0.541, 4.776, 3.154), X, 0.084, bronze)
                    for k in range(3):
                        d.bolt((0.246+0.061*k, 2.15, 1.539+0.52*k), X, 0.029, nickel)
                    d.handle((-0.185, 3.861, 0.743), Y, Z, 1.163, 0.083, 0.029, nickel)
        if not d.form:
            return
        d.mark((-0.184, 0., LOW), Y, Z, 11.541, 1.019, dusk)
        d.box((0., 0., 1.023), (0.486, 11.739, 0.13), metal)
        d.box((0.272, 0., HEAD-0.021), (0.704, 11.754, 0.147), gray)
        d.inscription((0.541, 0., TOP+0.019), X, "HELIOS 62", 0.315, white,
                      width=0.832, spacing=0.263, slant=0.089)
        if not d.near:
            return
        d.box((0.253, 0., HEAD-0.207), (0.114, 11.582, 0.312), glass)
        d.mark((0.317, 0., HEAD-0.281), NY, Z, 11.51, 0.095, smoke)
        d.mark((0.193, 0., HEAD-0.195), Y, Z, 11.48, 0.087, smoke)
        for s in SIDES:
            d.grate((0.186, 3.933*s, 0.717), NY, Z, 2.49, 0.268, 4, seal, shade)
            d.mark((0.187, 1.204*s, 0.744), NY, Z, 1.286, 0.108, cold)
            d.mark((0.544, 3.512*s, TOP), NY, Z, 2.715, 0.079, ice)
        if d.hi:
            d.sun((0.191, 0., 0.745), NY, Z, 0.41, saffron, white)
            d.lightbox((-0.101, 0., HEAD-0.065), Y, Z, 2.459, 0.133, aqua, gray)


def canopy(d):
    x = 10.12
    d.prism((x, 0., ROOF-0.235), X, Y, corner_rect(6.13, 7.71, 0.627),
            0.47, cream, 0.051 if d.hi else 0., alloy)
    d.mark((x, 0., ROOF+0.006), Y, X, 14.916, 11.826, shade, 0.793)
    d.mark((x, 0., ROOF-0.473), X, Y, 11.792, 14.901, slate, 0.715)
    if not d.form:
        return
    d.mark((16.254, 0., ROOF-0.218), NY, Z, 14.013, 0.204, navy)
    d.mark((3.987, 0., ROOF-0.218), Y, Z, 14.014, 0.207, navy)
    for s in SIDES:
        d.mark((x, s*7.714, ROOF-0.228), scale(X,s), Z, 10.892, 0.183, teal)
        d.mark((x, s*2.997, ROOF-0.476), X, Y, 10.087, 5.267, dusk, 0.621)
        if d.near:
            for i in range(5):
                d.mark((x-4.077+2.031*i, s*7.717, ROOF-0.23), scale(X,s), Z, 0.593, 0.091, lit)
            d.box((10.365, s*1.292, ROOF-0.658), (9.915, 0.262, 0.383), charcoal)
            d.mark((10.483, s*1.292, ROOF-0.852), X, Y, 8.847, 0.125, aqua)
            d.box((10.112, s*5.215, ROOF-0.622), (10.641, 0.357, 0.313), metal)
            d.box((5.641, s*2.706, ROOF+0.204), (2.098, 1.362, 0.397), navy,
                  0.052 if d.hi else 0., gray)
            d.grate((5.671, s*2.706, ROOF+0.409), Y, X, 1.142, 1.656, 7, charcoal, alloy)
            d.bar((8.036, s*3.072, ROOF+0.068), (10.494, s*1.971, ROOF+0.068), 0.148, 0.132, gray)
            d.rod((8.047, s*3.085, ROOF+0.066), (6.408, s*3.085, ROOF+0.068), 0.072, gray, 7)
        if d.hi:
            d.rod((4.561, s*5.832, ROOF-0.59), (15.237, s*5.832, ROOF-0.597), 0.109, metal, 9)
            d.rod((4.561, s*5.624, ROOF-0.621), (15.237, s*5.624, ROOF-0.619), 0.063, bronze, 7)
            for i in range(5):
                q = 6.036+2.047*i
                d.box((q, s*5.681, ROOF-0.59), (0.157, 0.651, 0.279), slate)
                d.mark((q, s*2.981, ROOF-0.479), X, Y, 0.034, 4.624, metal)
                d.mark((q, s*3.988, ROOF+0.009), Y, X, 6.473, 0.042, slate)
    if not d.near:
        return
    for px, py, pz in LAMPS[6:]:
        d.prism((px, py, pz+0.526), X, Y, corner_rect(0.711, 0.677, 0.239),
                0.728, charcoal, 0.032 if d.hi else 0., metal)
        d.rod((px, py, pz+0.109), (px, py, pz+0.286), 0.551,
              alloy, 14 if d.hi else 8)
        d.dot((px, py, pz+0.106), X, Y, 0.484, cold, 14 if d.hi else 8)
        if d.hi:
            d.flare((px,py,pz+0.103), X, Y, 0.281, 0.307, gray)
            for s in SIDES:
                d.mark((px, py+s*0.681, pz+0.304), scale(X,s), Z, 0.807, 0.114, amber)
                d.rod((px+s*0.148, py-0.469, pz+0.098), (px+s*0.148, py+0.469, pz+0.098),
                      0.018, metal, 5)
    # Forward instrument bridge. The large open centre screen is kept
    # free from opaque glazing at player eye height.
    d.box((14.58, 0., 14.983), (0.911, 10.638, 0.649), gray, 0.048 if d.hi else 0., alloy)
    for j in (-2,-1,0,1,2):
        y = 2.043*j
        with d.at((14.121, y, 14.873), rot_y(-17.)):
            d.box(ORIGIN, (0.308, 1.846, 0.571), charcoal, 0.037 if d.hi else 0., navy)
            d.mark((-0.157, 0., 0.), Y, Z, 1.727, 0.469, screen, 0.041)
            if j == 0:
                d.inscription((-0.159, 0., 0.036), NX, "HELIOS", 0.191, white,
                              width=0.768, spacing=0.318)
                d.mark((-0.162, 0., -0.162), Y, Z, 1.53, 0.032, aqua)
            elif d.hi:
                d.mark((-0.161, 0., -0.113), Y, Z, 1.632, 0.023, teal)
                for k in range(12):
                    t = k/11.
                    high = 0.156+0.058*sin(10.*t*j)-0.07*sin(5.114*t+2.*j)
                    d.mark((-0.164, -0.721+t*1.403, high*0.5-0.084), Y, Z,
                           0.082, high, glow if k%4 == 2 else aqua)
    if d.hi:
        for i in (-3,-2,-1,1,2,3):
            y = i*1.932
            d.mark((16.258, y, ROOF-0.219), NY, Z, 0.632, 0.113, lit)
            d.mark((3.983, y, ROOF-0.218), Y, Z, 0.634, 0.114, lit)
        for y in (-1.267,0.015,1.291):
            d.mark((11.002, y, ROOF+0.015), Y, X, 0.732, 8.179, skid)
        d.box((7.581, 0., ROOF+0.184), (1.972, 1.652, 0.338), ice, 0.042, gray)
        d.mark((7.58, 0., ROOF+0.358), Y, X, 1.386, 1.742, slate, 0.225)
        d.sun((7.577, 0., ROOF+0.361), Y, X, 1.038, saffron, white)
        for s in SIDES:
            d.handle((7.577, s*0.671, ROOF+0.353), Y, X, 0.182, 0.083, 0.019)


def deckmat(d):
    if not d.form:
        return
    d.mark((9.884, 0., UPPER+0.004), Y, X, 14.187, 10.978, slate, 1.494)
    d.mark((9.391, 0., UPPER+0.007), Y, X, 2.673, 10.43, skid)
    if d.near:
        d.mark((DOOR, 0., UPPER+0.008), Y, X, 14.28, 1.916, seagreen)
        for s in SIDES:
            d.mark((9.681, s*1.263, UPPER+0.012), Y, X, 0.077, 9.983, teal)
            d.mark((DOOR+s*0.893, 0., UPPER+0.009), Y, X, 14.122, 0.071, ice)
            d.mark((11.56, s*3.692, UPPER+0.011), Y, X, 2.193, 1.988, tracks, 0.277)
            d.mark((9.725, s*3.682, UPPER+0.009), Y, X, 2.703, 2.297, gray, 0.237)
            d.mark((6.931, s*4.181, UPPER+0.013), Y, X, 1.91, 0.051, teal)
        if d.hi:
            d.dot((DOOR, 0., UPPER+0.015), Y, X, 0.778, navy, 26)
            d.sun((DOOR, 0., UPPER+0.018), Y, X, 0.987, saffron, white)
            for q in range(5):
                x = 5.03+q*1.855
                for s in SIDES:
                    d.mark((x, s*5.643, UPPER+0.009), Y, X, 2.359, 0.033, charcoal)
                    d.mark((x, s*6.388, UPPER+0.014), Y, X, 0.088, 0.617, nickel)
                    d.mark((x, s*1.261, UPPER+0.014), Y, X, 0.076, 0.223, glow)


def build(level):
    d = Carrier(level, 624)
    rear(d)
    for s in SIDES:
        broadside(d, s)
    windscreen(d)
    canopy(d)
    deckmat(d)
    pilothouse(d)
    roofstations(d)
    uptakes(d)
    d.chips(312)
    return d
