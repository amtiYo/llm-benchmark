"""Generate two original wind-bent strangler figs for the coast.

The branching graph is grown once, then thinned. The collar of each limb,
the first rooted aerial column and each crown center survive across LODs.
Lengths are meters. Local +X points downwind, +Z is up.

Use the central trunk half extents (.92, .98, 2.55) at (.08, .05, 2.45)
and the prop-root half extents (.33, .34, 2.24) at (3.61, -.45, 2.15).
Keep the arch open. Both root systems extend below the soil plane.
"""
from pathlib import Path
from math import sin, cos, pi, tau
from random import Random
from dataclasses import dataclass
import argparse
import os
import subprocess
import sys
import numpy as np

sys.dont_write_bytecode = True
TOOLS = Path(__file__).resolve().parents[1]
CACHE = TOOLS.parent / 'Saved' / 'Tests' / 'Suits' / 'Banyan'
sys.path.insert(0, str(TOOLS))
from ripmesh import write, FORGE, HEADER, VERT

def vec(x=0., y=0., z=0.):
    return np.array([x, y, z], dtype=float)


def unit(x):
    return x / np.maximum(1.e-10, np.linalg.norm(x, axis=-1, keepdims=True))


def angle(t):
    return vec(cos(t), sin(t))


def sat(t):
    return np.clip(t, 0., 1.)


def mix(a, b, t):
    return a + (b - a) * t


def rgb(code):
    return vec((code >> 16) & 255, (code >> 8) & 255, code & 255)


UP = vec(0, 0, 1)
WIND = vec(1, .10, 0)
TRUE_NORTH = vec(0, 1, 0)
PILLAR = vec(3.60, -.45, 0)
BARK = rgb(0xa1977d)
ROOT = rgb(0x958667)
MOSS = rgb(0x72804b)
CORD = rgb(0x8c6943)
FRESH = rgb(0xbdaa57)
FERN = rgb(0x84b347)

# The first limb grows over the prop root at the same place in both variants.
# Each other row is the collar height, terminal fork, and lateral sweep.
BOUGHS = [
    [(2.86,  9.10, -1.31,  6.42,  .55),
     (3.17,  4.12,  6.42,  7.71,  .91),
     (3.48,  1.56, -6.48,  7.48, -.82),
     (3.82, -5.97, -2.31,  7.26,  .62),
     (4.72, -3.72,  4.44,  8.29, -.74),
     (5.61,  6.38,  2.26,  9.51,  .70),
     (6.32,  4.89, -3.11,  9.23, -.46),
     (6.75, -2.71,  -.23,  9.79,  .18)],
    [(2.91,  7.69,   .91,  7.32,  .31),
     (3.19, -1.39,  6.06,  6.71,  .72),
     (3.59,  4.49, -5.33,  8.53, -.83),
     (3.98, -5.29,  -.58,  8.36, -.61),
     (5.46,  4.15,  4.73, 10.73,  .72),
     (5.82, -2.25, -4.46, 10.63, -.73),
     (6.85,  6.16,  -.64, 11.73,  .42),
     (8.51,   .06,  3.19, 12.32, -.51)]
]


def spline(points, t):
    """Catmull-Rom interpolation with tangent-preserving endpoint extension."""
    a = np.asarray(points, dtype=float)
    u = np.asarray(t) * (len(a)-1)
    j = np.clip(np.floor(u).astype(int), 0, len(a)-2)
    s = np.expand_dims(u-j, -1)
    b = np.concatenate(((2*a[0]-a[1])[None], a, (2*a[-1]-a[-2])[None]))
    p, q, r, w = b[j], b[j+1], b[j+2], b[j+3]
    return q + .5*s*((r-p) + s*((2*p-5*q+4*r-w) + s*(3*(q-r)+w-p)))


def transport(tangents, first):
    """Transport a transverse axis along the stem, preventing UV twists."""
    prev = tangents[0]
    axis = unit(first - (first @ prev)*prev)
    axes = [axis]
    for cur in tangents[1:]:
        axis = unit(axis - ((axis @ cur) / max(1.e-5, 1. + prev @ cur))*(cur+prev))
        axes.append(axis)
        prev = cur
    return np.asarray(axes)


def mottling(points):
    """Multiscale patches growing on the bark in tree space."""
    x, y, z = np.moveaxis(points, -1, 0)
    return (.41*np.sin(3.8*x + 1.7*y + 2.1*z)
            + .26*np.cos(6.1*y - 2.7*x + 4.7*z)
            + .19*np.sin(11.9*x + 6.2*y - 3.4*z)
            + .14*np.sin(17.8*y + 13.9*z + 8.3*x))


@dataclass
class Branch:
    label: str
    spine: np.ndarray
    radii: np.ndarray
    pigment: np.ndarray
    rings: tuple
    sides: tuple
    shape: float = 1.
    ridge: float = .09
    drift: float = 0.
    axis: object = None
    seed: float = 0.
    grouping: str = ''


@dataclass
class Spray:
    origin: np.ndarray
    along: np.ndarray
    across: np.ndarray
    arch: float
    cup: float
    pigment: np.ndarray
    texture: int
    motion: float
    shade: float
    detail: tuple
    size: tuple
    primary: bool = False


class Fig:
    def __init__(self, variant):
        self.key = variant
        self.branches = []
        self.leaves = []
        self.modules = []
        self.seed = 8473 + variant*1071
        self.trunk()
        self.buttresses()
        self.prop()
        self.crown()

    def rng(self, offset):
        return Random(self.seed + 139*offset)

    def branch(self, label, points, radii, pigment, rings, sides, **kw):
        assert len(points) == len(radii)
        item = Branch(label, np.asarray(points), np.asarray(radii), pigment, rings, sides,
                      seed=self.rng(10000+len(self.branches)).uniform(0, tau), **kw)
        self.branches.append(item)
        return item.spine

    def spray(self, origin, along, across, pigment, texture, detail,
              shade=.68, arch=.1, cup=.08, motion=.62, size=(1., 1., 1., 1.), primary=False):
        self.leaves.append(Spray(origin, along, across, arch, cup, pigment, texture,
                                 motion, shade, detail, size, primary))

    def trunk(self):
        spine = [
            ( .03,  .02, -1.05, 1.14),
            ( .02,  .00,  -.37, 1.16),
            ( .00,  .00,   .08, 1.05),
            (-.04,  .02,   .38,  .90),
            (-.02,  .07,   .77,  .81),
            ( .04,  .10,  1.16,  .75),
            ( .13,  .06,  1.57,  .70),
            ( .14, -.02,  1.96,  .70),
            ( .08, -.04,  2.42,  .72),
            ( .00, -.02,  2.97,  .73),
            (-.07,  .09,  3.46,  .74),
            (-.11,  .13,  3.94,  .67),
            (-.06,  .07,  4.44,  .59),
            ( .12, -.04,  4.99,  .52),
            ( .39, -.22,  5.61,  .49),
            ( .48, -.12,  6.31,  .41),
        ]
        if self.key:
            spine += [(.38, -.10, 7.32, .39), (.12, .07, 8.17, .35),
                      (.28, .13, 9.36, .29), (.16, -.42, 10.64, .24),
                      (.85, -.71, 11.49, .19), (1.34, -.62, 12.09, .12),
                      (1.52, -.36, 12.92, .048)]
        else:
            spine += [(.73, -.10, 7.16, .37), (1.17, .19, 7.85, .33),
                      (1.21, .53, 8.46, .26), (1.15, .55, 9.02, .17),
                      (1.51, .42, 9.57, .13), (1.79, .53, 10.24, .048)]
        self.core = np.array(spine)
        self.branch('trunk', self.core[:, :3], self.core[:, 3], BARK,
                    (len(spine)*2-2, 15, 8, 4), (30, 11, 6, 4), shape=.94,
                    ridge=.135, axis=vec(1, 0), grouping='core')

    def at(self, height):
        return np.array([np.interp(height, self.core[:, 2], col)
                         for col in self.core[:, :3].T])

    def buttresses(self):
        # Reinforcing ribs begin as vines wound into the host. Near the soil
        # they thin into walls with undulating ridges and branching heels.
        rng = self.rng(1)
        r = rng.uniform
        for i in range(8):
            a = tau*i/8 + r(-.19, .13) + self.key*.23
            lift = r(2.94, 4.8)
            span = r(2.30, 3.24)
            turn = r(-.47, .41)
            roll = r(-.28, .28)
            bulk = r(.78, 1.07)
            def root(u, z, delta=0.):
                return self.at(z) + angle(a+turn*z*.35+delta)*u

            axis = angle(a+pi*.5)
            path = [root(.26, lift, .13), root(.56, lift*.849, -.06),
                    root(.70, lift*.621, -.07), root(.69, 1.51, .011),
                    root(.84, .99), root(1.02, .64, .029),
                    root(1.38, .39, roll*.32), root(span*.66, .16, roll*.46),
                    root(span*.82, .042, roll*.51), root(span*.96, -.18, roll*.36),
                    root(span, -.81, roll*.24)]
            self.branch('flutes', path,
                        np.array([.18,.24,.21,.23,.269,.263,.236,.214,.15,.117,.052])*bulk,
                        mix(ROOT, BARK, r(.12, .88)), (15, 5, 2 if i%2==0 else 0, 0), (9, 4, 3, 0),
                        shape=1.57, ridge=.12, axis=axis, grouping='core')
            contact = path[5]
            v = angle(a)
            fork = axis * (-1 if i%2 else 1)
            heel = [contact-v*.14, contact+fork*.19-v*.09, contact+fork*.32+v*.11-UP*.26,
                    contact+fork*.46+v*.63-UP*.54, contact+fork*.65+v*.84-UP*.61,
                    contact+fork*.80+v*1.52-UP*.83, contact+fork*.81+v*1.73-UP*1.30]
            self.branch('heels', heel, [.136,.145,.11,.09,.118,.074,.042],
                        ROOT*.92, (8,0,0,0), (6,0,0,0), shape=1.22, ridge=.16, axis=axis,
                        grouping='core')

            # Each fused cord has a distinct bend and a small separation
            # from the trunk, forming slits of light through the lower host.
            j = r(-.17, .17)
            cord = [root(.52, 4.5, j+.36), root(.61, 3.94, j+.24),
                    root(.81, 3.23, j+.02), root(.84, 2.91, j-.12),
                    root(.73, 2.53, j-.24), root(.79, 1.82, j-.26),
                    root(.86, 1.49, j-.18), root(.99, .89, j-.04),
                    root(1.18, .64, j-.07), root(1.32, .41, j-.08),
                    root(1.40, -.34, j-.07)]
            self.branch('winding', cord, np.array([.094,.12,.17,.143,.086,.084,.093,
                        .107,.11,.128,.116])*r(.58,1.08), BARK*r(.87,1.04),
                        (15,0,0,0), (6,0,0,0), ridge=.11, axis=axis, grouping='core')
            if i%3 != 2:
                self.fern(root(1.02, .78, -.19), v, i, r(.49, .81))
            if i%2 == 0:
                self.fern(cord[3]+v*.08, angle(a+j-.16), i+20, r(.72, 1.03))
                self.creeper(cord[3], angle(a+j-.16), i+9, r(.96, 1.67))
            if i in (0,3,6):
                self.rosette(cord[4]+v*.037, v, i, .67 if i==6 else .49)

    def prop(self):
        # One column is large enough to block a player. Hanging cords
        # elsewhere in the tree terminate clear of the playable route.
        top = 4.48 + self.key*.19
        self.prop_joint = PILLAR + UP*top
        levels = [-.91,-.25,.04,.32,.71,1.27,1.92,2.52,3.10,3.57,3.97,top]
        shift = [(.0,.0),(.0,.0),(.0,.0),(.01,.0),(.05,-.03),(.0,-.04),(-.04,-.01),
                 (.0,.06),(.02,.03),(-.04,.02),(.01,-.02),(.0,.0)]
        p = np.array([PILLAR+vec(x,y,z) for z,(x,y) in zip(levels, shift)])
        self.branch('column', p, [.43,.43,.38,.32,.25,.23,.20,.21,.21,.22,.28,.32],
                    BARK, (18,7,4,2), (13,6,4,3), ridge=.163,
                    axis=vec(1,0), grouping='prop')
        rng = self.rng(2)
        r = rng.uniform
        for j in range(6):
            a = j*tau/6 + r(-.11,.20)
            step = r(-.18,.17)
            offset = [.78,.86,.63,.36,.25,.26,.23,.23,.25,.29,.45,.65]
            if j%2:
                offset = [.62,.68,.52,.33,.23,.21,.26,.28,.34,.36,.38,.43]
            layer = [v + angle(a+.37*sin(k*.76)+step*k)*offset[k] for k,v in enumerate(p)]
            sign = -1 if j%2 else 1
            layer[-3] = p[-3]+vec(sign*.22, layer[-3][1]-p[-3][1], -.05)
            layer[-2] = p[-2]+vec(sign*.36, r(-.17,.17), 0)
            layer[-1] = p[-1]+vec(sign*.62, r(-.11,.11), -.07)
            self.branch('grips', layer,
                        np.array([.07,.12,.137,.151,.093,.083,.087,.11,.078,.073,.12,.16])*r(.77,1.21),
                        BARK*r(.84,1.04), (20,4 if j%2 else 0,0,0), (6,4,0,0),
                        ridge=.11, axis=angle(a+.25), grouping='prop')
        self.fern(p[7] + vec(.22,.06), vec(1,0), 71, .59)
        self.fern(p[3] - vec(.18,.19), unit(vec(-1,-1)), 72, .79)
        self.rosette(p[9]+vec(.09,-.13), unit(vec(.33,-1)), 48, .83)
        self.creeper(p[9]+vec(.13,-.20), unit(vec(.33,-1)), 41, 1.33)

    def rosette(self, anchor, out, seed, span):
        """A few epiphytic rosettes nestled between the larger buttresses."""
        rng = self.rng(1782+seed)
        r = rng.uniform
        axis = np.cross(UP,out)
        for i in range(24):
            t = i/23.
            a = i*2.39996323
            d = unit(axis*sin(a)+out*(.36+cos(a))*.74)
            h = span*(t*.92-.44)
            length = span*r(.64,1.14)*(1.-t*.71)
            width = span*r(.116,.191)*(1.-.38*t)
            blade = d*length + UP*h + out*.12
            side = np.cross(UP,d)*width
            green = mix(rgb(0x53833f),rgb(0xb7be53),t)
            red = mix(rgb(0xd05d27),rgb(0xf19c35),sat((t-.72)*3.))
            tone = green if i < 17 else red
            self.spray(anchor,blade,side,tone*r(.88,1.06),1,(3,0,0,0),
                       shade=.48,arch=span*(.21-.17*t),cup=.027*span,motion=.21)

    def fern(self, base, out, seed, span):
        rng = self.rng(1270+seed)
        r = rng.uniform
        side = np.cross(UP, out)
        for i in range(10):
            a = (i*2.39996323) % tau
            facing = unit(out*abs(sin(a)) + side*cos(a) + out*.35)
            scale = span*r(.64,1.23)
            delta = r(-.44, .54)
            shaft = (facing*r(.52,.94) + UP*delta)*scale
            self.spray(base-out*.07, shaft, np.cross(UP, facing)*scale*r(.35,.52),
                       mix(FERN, FRESH, r(.05,.81)) * r(.82,1.14), 5, (3,0,0,0),
                       shade=.56, arch=scale*r(.19,.32), cup=.03*scale,
                       motion=.4)

    def creeper(self, start, out, seed, span):
        rng = self.rng(2370+seed)
        r = rng.uniform
        side = np.cross(UP, out)
        stem = [start-UP*t*span+out*.07+side*sin(t*5.7)*.11
                for t in np.linspace(0,1,7)]
        self.branch('trail', stem, [.015,.014,.013,.012,.01,.009,.006],
                    CORD, (7,0,0,0), (3,0,0,0), drift=.11)
        for i in range(8):
            t = (i+.14)/8
            d = unit(side*(-1 if i%2 else 1) + out*r(.33,.9))
            scale = r(.27,.44)*(1.-.36*t)
            self.spray(spline(stem, t), (d-UP*r(.17,1.14))*scale,
                       np.cross(UP,d)*scale*.78, FERN*r(.76,1.14), 2,
                       (4,0,0,0), arch=.038, cup=.034, motion=.26)

    def curtain(self, path, seed, maximum, thinned=False):
        rng = self.rng(3121+seed)
        r = rng.uniform
        count = rng.randint(4,7)
        length = min(maximum, spline(path,.5)[2]-2.03)
        for j in range(count):
            start = spline(path, sat(.48+r(-.37,.37)))
            h = min(start[2]-1.99, length*(1. if j==0 else r(.39,1.06)))
            if h < .39:
                continue
            lean = r(.04,.31)
            phase = r(0,tau)
            points = []
            for t in np.linspace(0, 1, 8):
                pt = start - UP*t*h + WIND*t*t*lean
                pt += angle(phase+t*6.4)*(.019 + .046*t)
                pt += vec(sin(13*t+phase), cos(11*t+phase))*.009
                points.append(pt)
            radius = r(.017,.042) if j else r(.036,.067)
            tone = mix(CORD, ROOT, r(.03,.84))*r(.81,1.09)
            keep = j==0 and not thinned
            self.branch('aerial', points, radius*np.array([1.54,1.05,.94,.87,.72,.49,.28,.055]),
                        tone, (10 if j<2 else 7,3 if keep else 0,0,0), (4 if j<2 else 3,3,0,0),
                        drift=.37)
            if j%3==0:
                ends = [points[k] + angle(phase)*.087*((k-3)/4) + UP*.13*((k-3)/4)
                        for k in range(3,8)]
                self.branch('tendrils', ends, [.017,.013,.01,.008,.0018],
                            tone*.84, (4,0,0,0), (3,0,0,0), drift=.37)

    def crown(self):
        rng = self.rng(11)
        r = rng.uniform
        for i,(base,x,y,z,bend) in enumerate(BOUGHS[self.key]):
            a = self.at(base)
            tip = vec(x,y,z)
            line = tip - a
            away = unit(line*vec(1,1,0))
            side = np.cross(UP,away)
            if i==0:
                p = self.prop_joint
                elbow = [a, a+vec(.72,-.06,.51), a+vec(1.34,-.16,1.16),
                         p-vec(1.49,-.16,.11), p-vec(.68,-.08,-.06), p,
                         p+vec(.91,.03,-.07), mix(p,tip,.42)+vec(.12,.25,-.68),
                         mix(p,tip,.65)+vec(.05,-.08,-.24),
                         mix(p,tip,.85)+vec(.03,.21,-.51), tip]
            else:
                elbow = [a]
                for k in range(1,10):
                    t = k*.1
                    h = mix(a[2],z,t)+bend*.42*sin(t*pi)+.48*sin(t*2*pi)+.36*sin(t*3*pi)
                    h += r(-.063,.063)
                    point = a + (t-.046*sin(t*2*pi))*line
                    point += side*(bend*sin(t*pi)+.17*sin(t*2.8*pi)+r(-.11,.11))
                    point[2] = h
                    elbow.append(point)
                elbow.append(tip)
            thick = (1.04 if i==0 else 1.-i*.049)
            radii = np.array([.35,.518,.44,.407,.379,.365,.282,.235,.206,.142,.054])*thick
            shaft = self.branch('bough', elbow, radii, BARK*r(.87,1.02),
                                (22,7,4,2),(9,6,4,3), ridge=.112,
                                axis=side, shape=1.04)
            self.fork(shaft, i, away, side)
            if i<=5:
                self.curtain(shaft[5:9], i*2, r(1.76,3.47))
                if i<4:
                    self.curtain(shaft[2:5], i*2+1, r(1.46,3.59))
                if i%2==0:
                    self.fern(shaft[3]+side*.19+UP*.23, side, i+120, r(.72,1.13))
        self.fork(self.core[-6:,:3], 8, angle(.87), angle(.87+pi/2))
        for i,(center, span, facing, group, order) in enumerate(self.modules):
            self.copse(center, span, facing, group, order, i)

    def fork(self, shaft, index, away, side):
        rng = self.rng(103+index)
        r = rng.uniform
        sign = -1 if index in (0,2,4,6,8) else 1
        size = (1.03 if self.key==0 else .97)
        self.modules.append((shaft[-1], size*r(1.51,1.91), away, index, 0))
        for k,t in enumerate((.42,.58,.69,.79)):
            start = spline(shaft,t)
            if index==8:
                facing = angle(k*pi*.50+.21)
                end = start+facing*r(1.52,2.06)+UP*r(.77,1.52)
            else:
                s = sign * (-1 if k==1 or k==3 else 1)
                facing = unit(side*s*r(1.20,2.23)+away*r(.12,1.36))
                rise = r(1.48,2.41) if k<2 else r(.75,1.95)
                end = start + facing*r(1.66,2.91) + UP*rise + WIND*r(.00,.37)
                if k==3:
                    end = mix(end,shaft[-1],.29)
            elbow = mix(start,end,.38) + away*r(-.34,.32)+UP*r(.14,.66)
            middle = mix(start,end,.63) + side*r(-.29,.29) - UP*.07
            fore = mix(middle,end,.52) + away*.21 + UP*r(-.19,.25)
            thick = r(.91,1.08)*(1.-k*.092)
            arm = self.branch('fork', [start,elbow,middle,fore,end],
                              np.array([.239,.151,.114,.071,.032])*thick,
                              BARK*r(.83,1.06), (7,3,2 if k<2 else 0,0),
                              (6,4,3,0), ridge=.115)
            span = size*r(1.39,1.77)
            self.modules.append((end, span, facing, index, k+1))
            if k==0 and index<5:
                self.curtain(arm[1:4], 20+index, r(1.79,3.26), thinned=True)

    def copse(self, center, span, facing, group, order, index):
        rng = self.rng(807+index)
        r = rng.uniform
        a = np.arctan2(facing[1],facing[0])
        level = sat((center[2]-4.66) / (5.92+2.35*self.key))
        hue = sat(.37 + r(-.19,.13)+level*.27)
        cool = rgb(0x548969 if self.key==0 else 0x528564)
        warm = rgb(0x9db743 if self.key==0 else 0xb9b950)
        base = mix(cool, warm, hue)*r(.92,1.09)*(.83+.19*level)
        # Every fifth sheet is a silhouette kept through the farthest LOD.
        # Its endpoints are the corresponding main branch tips.
        strong = order==0
        if strong and group < 8:
            origin = mix(self.at(center[2]-.87),center,.59)
            shaft = UP*3.57 + facing*1.72
            width = np.cross(UP,facing)*5.31
            self.spray(origin-shaft*.44,shaft,width,base*.94,3,(0,0,0,1))
            if group < 5:
                flat = facing*4.77 + UP*.58
                self.spray(origin-flat*.45+UP*.11,flat,width,base*.92,3,(0,0,0,1))
        for k in range(3):
            direction = angle(a+k*2.10+r(-.37,.14))
            tangent = np.cross(UP,direction)
            height = span*r(1.49,1.73)
            width = span*r(1.76,2.11)
            if k==0:
                shaft = UP*height + direction*span*r(.35,.96)
                wide = tangent*width+UP*r(-.28,.17)
            elif k==1:
                shaft = direction*span*1.93+UP*r(-.58,.59)
                wide = tangent*span*1.86
            else:
                shaft = UP*height-direction*span*r(.16,.76)
                wide = tangent*width+UP*r(-.22,.29)
            origin = center-shaft*.48 + direction*span*r(-.17,.28)
            self.spray(origin, shaft, wide, base*r(.98,1.14), 3,
                       (6,2 if k==1 else 1,1,1 if strong else 0),
                       motion=.43, shade=.86 if k==1 else .68,
                       cup=r(.29,.57), arch=r(.29,.51),
                       size=(1.,1.10,1.26,1.78), primary=strong)

        for j in range(3):
            out = angle(a+j*2.39996+r(-.23,.29))
            shift = np.cross(UP,out)
            lift = (r(-.53,-.19),r(.02,.24),r(.43,.64))[j]
            delta = (out*r(.51,.91)+UP*lift)*span
            p = center + delta
            twig = [center,mix(center,p,.33)+shift*.11+UP*.15,
                    mix(center,p,.72)-shift*.06+UP*.03,p]
            shade = BARK*r(.77,.96)
            for k in range(4):
                t = [.82,.61,.41,.13][k]
                start = spline(twig,t)
                direction = angle(a+j*2.39996+(k-1.6)*r(.31,.77))
                tangent = np.cross(UP,direction)
                width = span*r(.50,.83)
                pitch = lift + r(-.5,.57)
                length = span*r(.49,.85)
                axis = unit(direction+UP*pitch)*length
                wide = tangent*width + UP*width*r(-.35,.35)
                tint = mix(base, warm, r(0.,.29))*r(.96,1.14)
                if j==1 and k==3 and rng.random()<.13:
                    tint = mix(FRESH,base,.35)
                lod1 = 1 if k<3 else 0
                lod2 = 1 if j==2 and k==0 else 0
                self.spray(start, axis, wide, tint, 2, (4,lod1,lod2,0),
                           shade=.73, arch=length*r(.09,.24), cup=width*r(.14,.28),
                           motion=r(.73,.97), size=(1.,1.14,1.31,1.))
                if k==0:
                    terminal = unit(axis)
            # Bend the tips around a terminal bud. The upper and lower
            # surfaces meet even when the wind bends the outer shoots.
            tips = self.rng(5600+index*3+j).uniform
            bud = p + unit(terminal+.32*out)*span*.15
            self.branch('twigs', [*twig,bud], [.061,.047,.029,.017,.007],
                        shade, (4,0,0,0), (3,0,0,0), drift=.035)
            width = (shift + out*tips(-.52,.62) + UP*tips(-.36,.41))*span*.88
            along = (UP + out*tips(-.47,.38))*span*.72
            self.spray(bud-along*.46,along,width,base*tips(.97,1.09),3,
                       (4,1,0,0),shade=.76,arch=.12,cup=.19,motion=.60)
            for sign in (-1,1):
                length = span*tips(.33,.46)
                d = unit(out*.51+shift*sign)
                along = unit(d+UP*tips(-.79,.65))*length
                width = (np.cross(UP,d)+UP*tips(-.44,.47))*length*tips(.66,.91)
                self.spray(bud,along,width,base*tips(.97,1.16),2,(2,0,0,0),
                           shade=.87,arch=.068,cup=.06,motion=.75)


def compile_occlusion():
    """The same cosine-weighted baker used on the competitors' equipment."""
    tool = CACHE / 'banyan_ao'
    source = TOOLS / 'Suits' / 'occlude.cpp'
    if not tool.exists() or tool.stat().st_mtime_ns < source.stat().st_mtime_ns:
        env = dict(os.environ, TMPDIR=str(CACHE), CLANG_MODULE_CACHE_PATH=str(CACHE/'clang'))
        subprocess.run(['clang++','-std=c++17','-O3',str(source),'-o',str(tool)],
                       env=env, check=True)
    return tool


def grid_indices(rows, cols):
    idx = np.arange(rows*cols).reshape(rows,cols)
    a = idx[:-1,:-1].ravel()
    return np.vstack((np.stack((a,a+1,a+1+cols),1), np.stack((a,a+1+cols,a+cols),1)))


def smooth_normals(xyz, radial, base):
    cross = np.roll(xyz,-1,1) - np.roll(xyz,1,1)
    along = np.gradient(xyz,axis=0)
    n = unit(np.cross(cross,along))
    # Blend away a pole inversion at a sharp crook in an old root.
    dot = np.sum(n*radial,axis=-1,keepdims=True)
    return unit(n + radial*(base+np.maximum(.17-dot,0.)))


class Mesh:
    def __init__(self, fig, lod):
        self.lod = lod
        self.key = fig.key
        self.name = f'leaf_banyan{fig.key}' + (f'_lod{lod}' if lod else '')
        self.vertices = []
        self.faces = []
        self.counts = {}
        self.total = 0
        self.groups = {}
        for branch in fig.branches:
            if branch.rings[lod]:
                self.stem(branch)
        if lod < 2:
            self.occlude()
        for spray in fig.leaves:
            detail = spray.detail[lod]
            if detail:
                self.canopy(spray,detail)

    def push(self, xyz, normal, uv, color, tile, wind, label, group=''):
        rows,cols = xyz.shape[:2]
        vertex = np.empty((rows,cols,16))
        vertex[:,:,:3] = xyz
        vertex[:,:,3:6] = normal
        vertex[:,:,6:8] = uv
        vertex[:,:,8:10] = (.8,0.)
        vertex[:,:,10] = wind
        vertex[:,:,11] = tile
        vertex[:,:,12:15] = np.clip(np.round(color),0,255)
        vertex[:,:,15] = 255
        v = vertex.reshape(-1,16)
        t = grid_indices(rows,cols)
        a,b,c = v[t, :3].transpose(1,0,2)
        projected = (np.cross(b-a,c-a)*v[t,3:6].sum(1)).sum(1)
        reverse = projected < 0.
        t[reverse] = t[reverse,::-1]
        assert np.min(np.abs(projected))>1.e-11, label
        self.vertices.append(v)
        self.faces.append(t+self.total)
        self.counts[label] = self.counts.get(label,0)+len(t)
        if group:
            self.groups.setdefault(group,[]).append(v[t,:3])
        self.total += len(v)

    def stem(self,b):
        n = b.sides[self.lod]
        m = b.rings[self.lod]
        t = np.linspace(0.,1.,m+1)
        path = spline(b.spine,t)
        radius = np.maximum(.001, spline(b.radii[:,None],t)[:,0])
        if self.lod>=2 and b.label=='trunk':
            radius += np.maximum(0., .14-.034*path[:,2])
        if self.lod>=1 and b.label=='column':
            radius *= 1.24
        tangents = unit(np.gradient(path,axis=0))
        first = b.axis
        if first is None or abs(first@tangents[0])>.91:
            first = TRUE_NORTH if abs(tangents[0][1])<.84 else UP
        x = transport(tangents,first)
        y = np.cross(tangents,x)
        v = np.r_[0.,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
        theta = np.arange(n)*tau/n
        phase = b.seed
        f = theta[None,:] + .1*np.sin(phase+t[:,None]*3.2)
        c,s = np.cos(f),np.sin(f)
        rib = (.65*np.sin(6*f+phase+2.17*t[:,None])
               +.77*np.cos(3*f-2.49*t[:,None]+phase)
               +.35*np.cos(11*f+phase+4.4*t[:,None]))
        radius_field = radius[:,None]*(1.+b.ridge*rib)
        delta = (x[:,None,:]*c[:,:,None]+b.shape*y[:,None,:]*s[:,:,None])
        xyz = path[:,None,:]+radius_field[:,:,None]*delta
        normal = smooth_normals(xyz,unit(delta),.08)
        noise = mottling(xyz)
        z = xyz[:,:,2]
        stain = sat((.56-z)*1.57)
        moist = sat(1.19-.5*z)
        sunward = sat(.38+.81*normal[:,:,2])
        moss = sat((noise*.96+.43*sunward+moist*.54-.28)*1.67)
        moss *= sat(moist+.09+(1.-sat(z/7.9))*.33)
        tone = (.95+.055*rib+.14*noise+.12*sunward-.29*stain)
        if self.lod>=2:
            tone *= .89
        if b.label in ('tendrils','aerial','trail'):
            moss *= .09
            tone *= (.89+.22*t[:,None])
        color = mix(b.pigment, MOSS*(.82+sunward[:,:,None]*.37),
                    moss[:,:,None])*tone[:,:,None]
        # Continuous bark grain along a parallel transported coordinate frame.
        circumference = tau*np.median(radius)
        uspan = max(1,round(circumference*.53)) if circumference>1.3 else max(.068,circumference*.57)
        uv = np.meshgrid(np.linspace(0.,uspan,n+1)+phase, .53*v+phase*.31)
        def seal(arr):
            return np.concatenate((arr,arr[:,:1]),axis=1)
        self.push(seal(xyz),seal(normal),np.stack(uv,-1),seal(color),-1,
                  b.drift*t[:,None]**1.25,b.label,b.grouping)

    def canopy(self,leaf,detail):
        # The lobes are shallow folded surfaces, giving parallax from below
        # and a soft, tilted boundary between the sun and the shaded undersides.
        nu,nv = {1:(1,1),2:(1,2),3:(1,3),4:(2,2),6:(3,3)}[detail]
        u,v = np.meshgrid(np.linspace(0.,1.,nu+1),np.linspace(0.,1.,nv+1))
        origin,across,along = leaf.origin,leaf.across,leaf.along
        factor = leaf.size[self.lod]
        if leaf.texture==3:
            origin = origin - along*.48*(factor-1.)
            if leaf.primary and self.lod==3:
                # The large last canopy replaces four side forks per limb.
                origin = origin - unit(along*vec(1,1,0))*.16 + UP*.23
        uv = np.stack((u,v),-1)
        h = leaf.arch*v*(1.-v)*4 - leaf.cup*(u*2.-1.)**2*(.53+.47*np.sin(v*pi))
        xyz = origin + ((u-.5)[:,:,None]*across + v[:,:,None]*along + h[:,:,None]*UP)*factor
        if detail==6:
            outward = unit(np.cross(across,along)*vec(1,1,0))
            bulge = (1.-(u*2.-1.)**2)*(.51+.49*np.sin(pi*v))
            xyz += outward*leaf.cup*.94*bulge[:,:,None]
        n = unit(np.cross(np.gradient(xyz,axis=1),np.gradient(xyz,axis=0)))
        flip = n[nv//2,nu//2,2] < 0.
        n = -n if flip else n
        top = .41 if leaf.texture==3 else .66
        bent = unit(n+UP*top+(u-.5)[:,:,None]*unit(across)*.34)
        shade = mix(leaf.shade,1.08,v)*(1.+(.5-abs(u-.5))*.09)
        if self.lod>=2:
            shade *= 1.06
        wind = leaf.motion*(v if leaf.texture!=3 else (.07+.74*v))
        self.push(xyz,bent,uv,leaf.pigment*shade[:,:,None],leaf.texture,wind,
                  'broad' if leaf.texture==2 else 'layer' if leaf.texture==3 else 'fern')

    def arrays(self):
        return np.vstack(self.vertices),np.vstack(self.faces)

    def occlude(self):
        vertices,faces = self.arrays()
        # The leaf atlas has cut-out silhouettes. Only the opaque wood
        # occludes the trunk so a crossing masked corner cannot stain it.
        path = write('banyan_wood', records(vertices), faces, CACHE)
        subprocess.run([compile_occlusion(),path,'44','.70','.48'],check=True)
        a = np.frombuffer(path.read_bytes(),dtype=[('v','<12f'),('c','4B')],
                          offset=HEADER.size,count=len(vertices))
        vertices[:,12:15] = a['c'][:,:3]
        self.vertices = [vertices]
        self.faces = [faces]

    def save(self, folder):
        vertices,faces = self.arrays()
        assert np.isfinite(vertices).all()
        assert np.abs(np.linalg.norm(vertices[:,3:6],axis=1)-1.).max()<2.e-5
        assert np.min(faces)>=0 and np.max(faces)<len(vertices)
        assert np.ptp(vertices[faces,11],axis=1).max()==0.
        assert len(np.unique(faces))==len(vertices)
        assert (vertices[:,10]>=0.).all() and (vertices[:,10]<=1.).all()
        assert set(vertices[:,11]) <= {-1.,1.,2.,3.,5.}
        leaf_uv = vertices[vertices[:,11]>=0.,6:8]
        assert (leaf_uv>=0.).all() and (leaf_uv<=1.).all()
        stage = write(self.name,records(vertices),faces,CACHE)
        raw = stage.read_bytes()
        tri = np.frombuffer(raw,'<u4',offset=HEADER.size+len(vertices)*VERT.size).reshape(-1,3)
        vv = np.frombuffer(raw,dtype=[('v','<12f'),('c','4B')],count=len(vertices),offset=HEADER.size)['v']
        p,q,r = vv[tri,:3].astype(float).transpose(1,0,2)
        assert (np.sum(np.cross(q-p,r-p)*vv[tri,3:6].sum(1),axis=1)>1.e-11).all()
        print(f'{self.name:20s} {len(vertices):5} vertices {len(faces):6} faces ',
              'min',np.round(vertices[:,:3].min(0),2),'max',np.round(vertices[:,:3].max(0),2))
        if self.lod==0:
            self.cross_sections()
        if folder!=CACHE:
            dest = folder / stage.name
            if not dest.exists() or raw!=dest.read_bytes():
                tmp = dest.with_suffix('.tmp')
                tmp.write_bytes(raw)
                tmp.replace(dest)
        return len(faces)

    def cross_sections(self):
        for name,sections in self.groups.items():
            tri = np.vstack(sections)
            p = tri.reshape(-1,3)
            q = np.roll(tri,1,1).reshape(-1,3)
            for z in (.1,.5,.9,1.2,1.66,2.,2.8,3.8):
                select = (p[:,2] <= z) & (q[:,2] > z)
                a,b = p[select],q[select]
                cuts = mix(a,b,((z-a[:,2])/(b[:,2]-a[:,2]))[:,None])[:,:2]
                low,high = cuts.min(0),cuts.max(0)
                print(f'  {name} at {z:4.2f} center {(low+high).round(2)*.5} half {(high-low).round(2)*.5}')


def records(array):
    for row in array:
        yield (*row[:12],*row[12:].astype(int))


def build():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preview',action='store_true',help='write only the render cache')
    parser.add_argument('--variant',type=int,choices=(0,1))
    parser.add_argument('--stats',action='store_true')
    args = parser.parse_args()
    CACHE.mkdir(parents=True,exist_ok=True)
    for variant in [0,1] if args.variant is None else [args.variant]:
        fig = Fig(variant)
        for lod in range(4):
            mesh = Mesh(fig,lod)
            mesh.save(CACHE if args.preview else FORGE)
            if args.stats:
                print(mesh.counts)


if __name__=='__main__':
    build()
