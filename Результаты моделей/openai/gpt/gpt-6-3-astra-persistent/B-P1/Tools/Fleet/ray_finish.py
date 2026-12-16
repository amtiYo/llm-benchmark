"""Materials, enamel wear and manufactured details for RAY 08."""

from math import cos, sin

import numpy as np
from drydock import ORIGIN, P, X, Y, Z, Dock, coord, cross, light, move, scale, steel

# Marine lacquer, exposed primer, nickel and coated fabric. Bright metal
# edge bands stay warm where the mist has left salt in the creases.
red = P("c93227", 0.39, 0.31, tex=4, freq=1.69)
vermilion = P("e4482b", 0.335, 0.32, tex=0, freq=2.171)
scarlet = P("bd2723", 0.413, 0.27, tex=0, freq=1.82)
oxblood = P("8a251e", 0.483, 0.284, tex=4, freq=2.4)
coral = P("f26b47", 0.398, 0.428, tex=4, freq=2.41)
cream = P("f2e7cb", 0.391, 0.22, tex=4, freq=1.88)
biscuit = P("c2b9a2", 0.505, 0.201, tex=4, freq=1.33)
ivory = P("f7f1dc", 0.372, 0.258, tex=0, freq=2.26)
caution = P("ffc136", 0.398, 0.216, tex=4, freq=2.25)
tangerine = P("ff6720", 0.434, 0.29, tex=0, freq=2.81)
slate = P("3a4950", 0.471, 0.485, tex=4, freq=2.25)
titanium = P("798481", 0.372, 0.749, tex=0, freq=2.67)
nickel = P("cabfa5", 0.321, 0.774, tex=4, freq=2.42)
chromium = P("b7c1bc", 0.283, 0.887, tex=0, freq=2.78)
brass = P("c79752", 0.391, 0.732, tex=4, freq=2.53)
steelblue = P("24313a", 0.381, 0.467, tex=4, freq=2.92)
black = P("161d22", 0.573, 0.169, tex=5)
graphite = P("282e32", 0.524, 0.425, tex=4, freq=2.13)
carbon = P("273037", 0.456, 0.238, tex=3, freq=3.03)
belt = P("373937", 0.669, 0.066, tex=3, freq=2.34)
boot = P("252929", 0.738, 0.048, tex=3, freq=3.61)
vinyl = P("403d37", 0.669, 0.094, tex=3, freq=2.68)
fabric = P("556154", 0.831, 0.055, tex=3, freq=2.17)
marigold = P("ec902e", 0.68, 0.087, tex=3, freq=2.15)
marine = P("145864", 0.394, 0.37, tex=4, freq=2.38)
teal = P("246772", 0.388, 0.231, tex=0, freq=2.59)
lace = P("d7cba8", 0.733, 0.071, tex=3, freq=5.1)
glass = P("142b38", 0.154, 0.54, tex=5)
white = P("fff2d6", 0.519, 0.079, tex=5)
stencil = P("202d35", 0.558, 0.13, tex=5)
frost = P("96a79e", 0.583, 0.158, tex=5)
lamp = light("e7fbff", 8.734)
signal = light("ffa32c", 6.62)
tail = light("ff3515", 7.07)
cold = light("3edcec", 3.17)
aqua = light("39f4fe", 5.51)
mint = light("53ffb7", 3.92)
smoke = light("255c65", 0.584)
digit = light("83f7ff", 2.98)
warm = light("ffe6ad", 1.94)
warning = light("ff9324", 2.75)


def flip(sign):
    return X, scale(Y, sign), Z


def select(level, *values):
    return values[min(level, len(values) - 1)]


class Rescue(Dock):
    def __init__(self, level=0, seed=847):
        super().__init__(level, seed)
        self.hero = level == 0
        self.near = level < 2
        self.far = level >= 3
        self.n = select(level, 12, 8, 6, 4)

    def option(self, *values):
        return select(self.lod, *values)

    def bevel(self, amount=0.012):
        return amount if self.hero else 0.0

    def case(self, center, size, surface, cut=0.018, worn=titanium, omit=()):
        self.box(center, size, surface, self.bevel(cut), worn, omit)

    def panel(self, poly, y, depth, surface, cut=0.012, worn=titanium, concave=False):
        self.prism((0, y, 0), X, Z, poly, depth, surface, self.bevel(cut), worn, concave=concave)

    def wire(self, path, r, surface, n=7, caps=True):
        if self.hero:
            self.hose(path, r, surface, n, caps)
        elif self.lod == 1 and r >= 0.019:
            self.hose(path[::2] + (path[-1:] if len(path) % 2 == 0 else []), r, surface, 4, caps)

    def rivet(self, p, n, r=0.013, metal=steel, nut=False):
        if not self.hero:
            return
        if nut:
            self.rod(p, move(p, n, 0.44 * r), r * 1.33, graphite, 9, caps=(None, graphite))
            p = move(p, n, 0.44 * r)
        self.buckle(p, n, r, metal)
        if nut:
            self.buckle(move(p, n, r * 0.37), n, r * 0.54, steelblue)

    def serial(self, p, u, v, text, h, color=white, italic=0.0, **kwargs):
        # Compensate for reflected frames, keeping the lettering readable.
        with self.at(p, (scale(u, -1 if self.flip else 1), v, cross(u, v))):
            self.label(ORIGIN, X, Y, text, h, color, slant=italic, **kwargs)

    def roundel(self, p, u, v, h, hue=white):
        # A clipped pair of arching tips forms the rescue pennant.
        for sign in (-1, 1):
            wing = [(0.01, 0.091), (0.25, 0.305), (0.956, 0.43), (0.463, 0.196),
                    (0.158, -0.084), (0.036, -0.392)]
            self.plate(p, u, v, [(x * h * sign, y * h) for x, y in wing], hue, True)
            self.plate(p, u, v, [(x * h * sign, y * h) for x, y in (
                (0.197, -0.181), (0.445, 0.072), (0.839, 0.175), (0.521, -0.014)
            )], hue)
        self.plate(p, u, v, [(0, 0.19*h), (-0.093*h, 0.30*h), (0, 0.407*h), (0.093*h, 0.30*h)], hue)

    def radial(self, p, u, v, r0, r1, start, end, hue, count):
        def point(r, theta):
            return coord(p, u, cos(theta) * r, v, sin(theta) * r)
        for i in range(count):
            a = start + (end - start) * i / count
            b = start + (end - start) * (i + 1) / count
            self.face([point(r0, a), point(r1, a), point(r1, b), point(r0, b)], hue, scale(cross(u, v), -1))

    def chips(self, count):
        """Short scuffs in the tangent plane of painted and plated surfaces."""
        a = np.asarray(self.v)
        f = np.asarray(self.f)
        tri = a[f, :3]
        ns = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        area = np.linalg.norm(ns, axis=1)
        ns /= np.maximum(1e-10, area[:, None])
        exposed = ((a[f[:, 0], 11] == 4) | (a[f[:, 0], 11] == 0)) & (area > 0.004)
        exposed &= (ns[:, 2] > -0.42) & (a[f[:, 0], 10] < 0.01)
        weights = area**0.63 * exposed
        if not np.any(weights):
            return
        rnd = np.random.default_rng(7630 + len(f))
        for idx in rnd.choice(len(f), size=count, p=weights / weights.sum()):
            pp = tri[idx].copy()
            pp = np.roll(pp, rnd.integers(3), axis=0)
            s = (rnd.random() + 0.13) * 0.66
            h = rnd.uniform(0.026, 0.15)
            p, q = (pp[k] * (1.0 - h) + pp[2] * h for k in (0, 1))
            length = np.linalg.norm(p - q)
            frac = min(0.18, rnd.uniform(0.004, 0.051) / max(length, 0.001))
            dist = max(0.003, area[idx] / max(length, 0.001))
            thick = min(0.054, rnd.uniform(0.0007, 0.0052) / dist)
            n = ns[idx]
            def vertex(u, t):
                return (p * (1.0 - u) + q * u) * (1.0 - t) + pp[2] * t + n * 0.00154
            marks = [vertex(s, 0.0), vertex(s + frac, thick * 0.111), vertex(s + frac * 0.37, thick)]
            hue = rnd.choice([0, 1, 2, 3])
            self.face(marks, (titanium, biscuit, slate, nickel)[hue], n)


def weather(a, part):
    """Vertex response beneath the repeating material textures."""
    x, y, z = a[:, :3].astype(float).T
    u, v, w = a[:, 3:6].astype(float).T
    rgb = a[:, 12:]
    lit = (a[:, 10] > 0.0) | (a[:, 11] == 5.0)
    field = 0.54 * np.sin(3.43 * x - 8.32 * y + 3.57 * z) + 0.46 * np.sin(7.21 * x + 1.35 * y - 5.56 * z)
    splash = 0.55 * np.sin(27.5 * x + 17.4 * y + 10.1 * z) + 0.45 * np.cos(-16.52 * x + 39.1 * y + 12.64 * z)
    fleck = 0.58 * np.sin(106.5 * x - 52.52 * y - 38.9 * z) + 0.42 * np.sin(79.4 * x + 104.1 * y - 18.2 * z)
    fade = np.clip(0.038 + 0.027 * w + 0.036 * field + 0.022 * fleck, 0.0, 0.176)
    if part in ("ray_cabin", "ray_lever"):
        fade *= 0.231
    if part == "ray_skirt":
        depth = z + 0.047 * splash + 0.023 * fleck
        wet = np.clip(1.34 - depth / 0.221, 0.0, 1.0)
        salt = np.exp(-((depth - 0.223) / 0.048) ** 2) * (0.097 + 0.069 * field)
        rgb[:] *= (1.0 - 0.183 * wet)[:, None]
        rgb[:] += salt[:, None] * [119, 111, 92]
        a[:, 8] -= 0.283 * wet
        fade *= 0.384
    elif part == "ray":
        brine = np.exp(-((z - 0.636 + 0.085 * splash) / 0.236) ** 2) * (0.091 + 0.056 * fleck)
        fade += brine
    fade[lit] = 0.0
    rain = np.maximum(0.0, splash * 0.62 + fleck * 0.38 - 0.29) * (1.0 - abs(w))
    stain = np.clip(0.158 * rain + 0.039 * (1.0 - w) * (0.5 + 0.5 * field), 0.0, 0.23)
    stain[lit] = 0.0
    rgb[:] = rgb * (1.0 - fade[:, None]) + fade[:, None] * [207, 194, 161]
    rgb[:] = rgb * (1.0 - stain[:, None]) + stain[:, None] * [103, 78, 55]
    rgb[:] *= (1.0 + (0.031 * field + 0.038 * splash + 0.039 * fleck) * ~lit)[:, None]
    a[:, 8] += 0.104 * fade + (0.052 * splash + 0.036 * fleck) * ~lit
    a[:, 9] = np.clip(a[:, 9] - 0.203 * fade, 0.0, 1.0)
