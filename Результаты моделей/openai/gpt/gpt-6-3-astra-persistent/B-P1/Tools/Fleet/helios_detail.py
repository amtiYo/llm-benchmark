"""Paint, weathering, fastening and deck fabrication unique to HELIOS 62."""

from math import ceil, cos, sin, tau

import numpy as np
from drydock import (
    P, X, Y, Z, coord, corner_rect, cross, light, mix, move, norm, scale, sub, unit,
)
from helios_layout import LAMPS
from wreck import Offshore

# A deep Atlantic blue skirt, scarlet diagonal lifeboat panels and warm
# white alloy. A cyan anti-fouling seam follows both waterlines.
keelcoat = P("263542", 0.456, 0.31, tex=4, freq=0.61)
horizon = P("173647", 0.394, 0.38, tex=4, freq=0.53)
navy = P("1e374a", 0.399, 0.35, tex=0, freq=0.74)
dusk = P("2f5364", 0.445, 0.42, tex=4, freq=0.62)
seagreen = P("168c90", 0.410, 0.34, tex=4, freq=0.84)
teal = P("55b5ae", 0.442, 0.23, tex=0, freq=1.16)
turquoise = P("3d9394", 0.354, 0.28, tex=4, freq=0.71)
slate = P("4d5a5f", 0.592, 0.34, tex=7, freq=0.91)
deckgray = P("657375", 0.601, 0.32, tex=7, freq=1.80)
walk = P("76878a", 0.593, 0.31, tex=7, freq=1.54)
skid = P("3f5158", 0.681, 0.26, tex=7, freq=1.93)
tracks = P("313d42", 0.694, 0.08, tex=7, freq=2.1)
tar = P("22282c", 0.747, 0.04, tex=3)
rubber = P("323739", 0.671, 0.08, tex=3)
rope = P("b7a481", 0.713, 0.03, tex=3, freq=2.5)
sailcloth = P("d3c7a6", 0.658, 0.04, tex=3, freq=2.03)
webbing = P("3f4a48", 0.741, 0.03, tex=3, freq=1.66)
charcoal = P("243239", 0.523, 0.46, tex=4, freq=0.91)
gray = P("697477", 0.44, 0.6)
alloy = P("909d9c", 0.448, 0.71)
nickel = P("bac6c2", 0.33, 0.80)
polished = P("d8d1c5", 0.264, 0.86)
bronze = P("be8953", 0.449, 0.65)
cyan = P("72ccca", 0.342, 0.39)
cream = P("e9e3ce", 0.443, 0.231, tex=0, freq=0.83)
ice = P("d2d6cf", 0.40, 0.24, tex=4, freq=0.74)
snow = P("eeebdf", 0.41, 0.19, tex=0, freq=0.60)
chalk = P("e8e4d5", 0.591, 0.08, tex=5)
enamel = P("c0c5bf", 0.416, 0.324, tex=4, freq=0.91)
shade = P("909f9e", 0.42, 0.394, tex=4, freq=0.78)
amber = P("ffa42b", 0.423, 0.214, tex=4, freq=0.79)
saffron = P("f8c13d", 0.362, 0.21, tex=0, freq=0.92)
orange = P("ed622b", 0.414, 0.21, tex=4, freq=0.73)
coral = P("e13c2a", 0.387, 0.23, tex=4, freq=0.84)
rescue = P("ed4b32", 0.373, 0.251, tex=0, freq=0.91)
vermilion = P("bf3029", 0.402, 0.36, tex=4, freq=0.84)
redcloth = P("cb4530", 0.625, 0.039, tex=3, freq=1.85)
rust = P("924b2e", 0.71, 0.19, tex=4)
oxide = P("845e48", 0.69, 0.24, tex=4)
metal = P("687174", 0.472, 0.63, tex=4, freq=1.42)
oil = P("374651", 0.219, 0.53, tex=5)
seal = P("142025", 0.64, 0.18, tex=5)
black = P("11191d", 0.74, 0.12, tex=5)
glass = P("183644", 0.139, 0.51, tex=5)
smoke = P("1e4a5a", 0.161, 0.489, tex=5)
sea = P("366075", 0.154, 0.471, tex=5)
pv = P("192e42", 0.285, 0.55, tex=5)
cell = P("325267", 0.208, 0.69, tex=5)

lit = light("ffe9bd", 4.31)
cold = light("aff4fa", 4.11)
day = light("fff5df", 6.25)
beam = light("ffba43", 4.54)
port_lamp = light("ff3622", 4.31)
right_lamp = light("4af6a2", 4.17)
white = light("d6edeb", 1.64)
glow = light("ffb95b", 1.72)
aqua = light("64e0e9", 1.93)
mint = light("79efa5", 2.44)
screen = light("224453", 0.45)
radar = light("133b3e", 0.471)
track = light("438278", 0.694)


def mirror(s):
    return X, scale(Y, s), Z


def reverse(s):
    return scale(X, s), Y, Z


def handed(x, y):
    return scale(X, x), scale(Y, y), Z


def metalwork(a, model):
    """Salt deposits, rolled finish, heavy traffic and painted light spill."""
    x, y, z = a[:, :3].T.astype(float)
    up = a[:, 5]
    code = a[:, 11]
    rgb = a[:, 12:]
    painted = (code != 5.) & (a[:, 10] < 0.01)
    coarse = code == 4.
    grain = 0.5*np.cos(17.825*x + 21.911*y - 15.58*z) + 0.5*np.sin(29.346*x - 4.37*y + 11.91*z)
    salt = 0.56*np.sin(2.64*x - 3.25*y + 4.11*z) + 0.44*np.cos(0.721*x + 0.586*y + 1.84*z)
    scour = 0.72*np.sin(4.79*x - 3.05*y + 0.14*z) + 0.28*np.cos(11.13*x + 3.91*y - 0.58*z)
    fresh = painted * (0.021+0.033*np.maximum(up, 0.)+0.014*salt)
    rgb[:] += (198.-rgb)*fresh[:, None]
    wear = coarse * np.clip(0.031+0.094*grain+0.094*salt+0.053*scour, 0., 0.26)
    rgb[:] += (np.array((151., 85., 55.))-rgb)*wear[:, None]
    rgb[:] *= 1.+((0.027*grain+0.037*salt)*painted)[:, None]
    rough = 0.031*grain+0.061*wear
    if model in ("helios", "helios_aft"):
        waterline = np.exp(-np.maximum(0., z-0.09)*2.14)
        wet = np.clip(waterline*(0.911+0.072*grain+0.077*scour), 0., 1.)
        rough -= 0.153*wet
        rgb[:] *= (1.-0.217*wet*painted)[:, None]
        froth = painted*np.exp(-np.square((z-0.53+0.13*scour)*4.))
        rgb[:] += (np.array((163., 169., 145.))-rgb)*(0.091*froth)[:, None]
    if model in ("helios", "helios_bay", "helios_bridge"):
        # Mild bounce beneath the light cages. Keep the working surface
        # readable under a shadowed ceiling even without local light sources.
        tint = np.array((1., 0.831, 0.632)) if model != "helios_bridge" else np.array((0.672, 0.871, 1.))
        fog = np.zeros(len(a))
        for p in LAMPS:
            delta = np.asarray(p)-a[:, :3]
            d2 = np.sum(delta**2, axis=1)
            fog += np.maximum(0., np.einsum("ij,ij->i", a[:, 3:6], delta)/np.sqrt(d2+0.25))*np.maximum(0., 1.-d2/31.)**2
        rgb[:] += tint*(painted*np.clip(fog*31., 0., 33.))[:, None]
    a[:, 8] = np.clip(a[:, 8]+rough*painted, 0., 1.)


class Carrier(Offshore):
    def __init__(self, level, seed=621):
        super().__init__(level, seed)
        self.hi = level == 0
        self.near = level <= 1
        self.form = level <= 2

    def choose(self, hi, mid, low, far):
        return (hi, mid, low, far)[self.lod]

    def stripe(self, p, q, width, mat, normal=Z, off=0.003):
        """One short ribbon on a plane, with p and q on its centre line."""
        u = unit(sub(q, p))
        v = cross(normal, u)
        self.mark(move(mix(p, q, 0.5), normal, off), v, u, width, norm(sub(q, p)), mat)

    def flare(self, p, u, v, r0, r1, mat, n=18, start=0., span=tau):
        """Annular mark with optional gaps. u right and v up in viewer space."""
        for j in range(n):
            a, b = start+span*j/n, start+span*(j+1)/n
            shape = [(r*cos(t), r*sin(t)) for r, t in ((r0, a), (r1, a), (r1, b), (r0, b))]
            self.plate(p, u, v, shape, mat)

    def dot(self, p, u, v, r, mat, n=10):
        self.plate(p, u, v, [(r*cos(tau*j/n), r*sin(tau*j/n)) for j in range(n)], mat)

    def sun(self, p, u, v, size, upper=saffron, lower=ice):
        """HELIOS ensign, a rising sun and the two wakes of a catamaran."""
        r = 0.5*size
        n = self.choose(15, 10, 7, 4)
        angles = [0.105+(tau*0.5-0.21)*i/n for i in range(n+1)]
        self.plate(p, u, v, [(r*cos(t), r*sin(t)) for t in angles], upper)
        self.plate(p, u, v, [(r*t, r*z) for t, z in
                   ((-1., -0.02), (1., -0.02), (0.954, -0.253), (-0.937, -0.344))], lower)
        self.plate(p, u, v, [(r*t, r*z) for t, z in
                   ((-0.847, -0.486), (0.902, -0.42), (0.679, -0.701), (-0.537, -0.835))], lower)
        self.plate(p, u, v, [(r*t, r*z) for t, z in
                   ((-0.404, -0.913), (0.501, -0.829), (0.178, -0.981), (-0.091, -0.991))], upper)
        if self.near:
            for i in range(7):
                t = 0.228+(tau*0.5-0.456)*i/6
                self.flare(p, u, v, r*1.09, r*(1.344 if i%2 else 1.225), upper, 1, t-0.056, 0.112)

    def bolt(self, p, n, r=0.027, hue=nickel):
        if self.hi:
            self.buckle(p, n, r, hue, 6)

    def grate(self, p, u, v, w, h, count, base=charcoal, fin=metal, cut=0.033):
        normal = cross(v, u)
        self.mark(p, u, v, w, h, base, cut if self.hi else 0.)
        if self.hi:
            for j in range(count):
                q = coord(p, v, h*((j+0.5)/count-0.5), normal, 0.0034)
                self.mark(q, u, v, w*0.922, h*0.417/count, fin, 0.006)

    def caution(self, p, u, v, w, h, n, light=saffron, dark=seal):
        """Painted chevrons on a flat side panel."""
        self.mark(p, u, v, w, h, dark)
        if self.form:
            normal = cross(v, u)
            t = w/n
            for i in range(n):
                base = t*i - w*0.5
                self.plate(move(p, normal, 0.0025), u, v,
                           [(base+t*x, h*y) for x, y in ((0., -0.5), (0.488, -0.5), (0.998, 0.5), (0.51, 0.5))], light)

    def rail(self, a, b, hand=amber, h=1.045, toe=True, gap=2.43):
        """Rail post positions follow the slope of an exposed stair or catwalk."""
        if not self.form:
            return
        length = norm(sub(a, b))
        n = max(1, ceil(length/(gap if self.hi else gap*1.7)))
        if not self.near:
            if length > 2.:
                self.bar(move(a, Z, h), move(b, Z, h), 0.123, 0.131, hand)
                count = max(1, ceil(length/6.1))
                for i in range(count+1):
                    point = mix(a,b,i/count)
                    key = tuple(round(v,3) for v in self.point(point))
                    if key not in self.rail_posts:
                        self.rail_posts.add(key)
                        self.rod(point,move(point,Z,h),0.076,gray,3,caps=False)
            return
        self.rod(move(a, Z, h), move(b, Z, h), 0.044 if self.hi else 0.064, hand,
                 7 if self.hi else 4, caps=False)
        if self.hi:
            self.rod(move(a, Z, h*0.54), move(b, Z, h*0.54), 0.023, nickel, 5, caps=False)
            if toe:
                self.bar(move(a, Z, 0.073), move(b, Z, 0.073), 0.064, 0.143, dusk)
        for i in range(n+1):
            p = mix(a, b, i/n)
            key = tuple(round(v, 3) for v in self.point(p))
            if key in self.rail_posts:
                continue
            self.rail_posts.add(key)
            self.rod(p, move(p, Z, h), 0.039 if self.hi else 0.058, gray, 5 if self.hi else 4, caps=False)
            if self.hi and (i == 0 or i == n):
                self.box(move(p, Z, 0.108), (0.128, 0.126, 0.212), alloy)

    def handle(self, p, u, v, span, height=0.086, r=0.02, mat=nickel):
        if not self.hi:
            return
        n = cross(v, u)
        pts = [coord(p, u, a*span, n, b*height) for a, b in (
            (-0.5, 0.), (-0.5, 0.707), (-0.417, 1.), (0.417, 1.), (0.5, 0.707), (0.5, 0.))]
        self.hose(pts, r, mat, 5, caps=False)

    def lightbox(self, p, u, v, w, h, mat, rim=gray):
        n = cross(v, u)
        self.prism(p, u, v, corner_rect(w*0.5, h*0.5, 0.037 if self.hi else 0.), 0.102, rim)
        self.mark(move(p, n, 0.053), u, v, w*0.89, h*0.71, mat, 0.016 if self.hi else 0.)
        if self.hi:
            for t in (-0.262, 0., 0.262):
                self.mark(coord(p, u, w*t, n, 0.055), u, v, 0.012, h*0.792, charcoal)

    def chips(self, count):
        """Exposed primer and salt traces confined to the painted triangles."""
        if not self.hi or not count:
            return
        a, f = np.asarray(self.v), np.asarray(self.f)
        tri = a[f, :3]
        ns = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0])
        area = np.linalg.norm(ns, axis=1)
        ns /= np.maximum(1e-8, area[:, None])
        exposed = ((a[f[:, 0], 11] == 4.) | (a[f[:, 0], 11] == 0.))
        exposed &= (area > 0.035) & (ns[:, 2] > -0.381) & (a[f[:, 0], 10] < 0.01)
        weights = area**0.54 * exposed
        if not np.any(weights):
            return
        rnd = np.random.default_rng(len(f)+8213)
        for idx in rnd.choice(len(f), size=count, p=weights/weights.sum()):
            pp = np.roll(tri[idx], rnd.integers(3), axis=0)
            p, q = (mix(pp[k], pp[2], rnd.uniform(0.036, 0.186)) for k in (0, 1))
            length = max(0.001, norm(sub(q, p)))
            frac = min(0.21, rnd.uniform(0.018, 0.26)/length)
            t = rnd.uniform(0.025, 0.94-frac)
            w = min(0.061, rnd.uniform(0.004, 0.022)*length/area[idx])
            n = ns[idx]
            self.face([move(mix(mix(p, q, a0), pp[2], b0), n, 0.0035) for a0, b0 in
                       ((t, 0.), (t+frac, w*0.07), (t+frac*0.47, w))],
                      (metal, nickel, oxide, enamel)[rnd.integers(4)], n)
