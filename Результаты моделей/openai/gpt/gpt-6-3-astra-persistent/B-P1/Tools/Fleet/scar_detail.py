"""Form, damage, finish and alignment tools for the grounded vehicle hulks.

The source of the survival fleet is the same handmade geometry as the intact
rides. Individual castings can be transferred into a buckled frame. Torn
skin, exposed interiors and broken structural members are constructed here.
"""

from math import cos, sin, sqrt

import numpy as np
from drydock import (
    ORIGIN,
    P,
    X,
    Y,
    Z,
    add,
    coord,
    cross,
    dot,
    mix,
    move,
    scale,
    sub,
    unit,
)
from wreck import Offshore

# Each of the old liveries has both exposed paint and heat-stained variants.
coal = P("202020", 0.861, 0.119, tex=4, freq=2.021)
soot = P("313130", 0.873, 0.164, tex=4, freq=1.742)
pitch = P("20272a", 0.791, 0.219, tex=4, freq=2.11)
tire = P("383735", 0.793, 0.046, tex=7, freq=1.966)
grit = P("62564c", 0.92, 0.13, tex=7, freq=1.854)
rubber = P("2b2926", 0.844, 0.079, tex=7, freq=2.751)
husk = P("4e463d", 0.779, 0.248, tex=4, freq=1.37)
leather = P("55483e", 0.791, 0.058, tex=3, freq=2.735)
fiber = P("585d57", 0.729, 0.202, tex=3, freq=3.051)
brass0 = P("c7873e", 0.491, 0.679, tex=4, freq=1.932)
copper = P("b36431", 0.53, 0.61, tex=4, freq=2.731)
green = P("597568", 0.612, 0.371, tex=4, freq=1.74)
forge = P("4d575e", 0.519, 0.586, tex=4, freq=1.997)
metal = P("6b6960", 0.548, 0.673, tex=4, freq=2.013)
titanium = P("868783", 0.493, 0.71, tex=4, freq=1.26)
galv = P("b6b5aa", 0.371, 0.77, tex=4, freq=1.699)
cast = P("43494b", 0.636, 0.517, tex=4, freq=1.41)
bluish = P("4b5d65", 0.445, 0.641, tex=4, freq=1.53)
steelblue = P("253a43", 0.531, 0.463, tex=4, freq=1.854)
patina = P("5c4135", 0.739, 0.331, tex=4, freq=2.11)
rust = P("914324", 0.681, 0.31, tex=4, freq=1.39)
flame = P("b74619", 0.632, 0.234, tex=4, freq=2.276)
sun = P("d46129", 0.513, 0.286, tex=4, freq=1.352)
jackal = P("ee6028", 0.472, 0.217, tex=4, freq=1.671)
blue = P("3670c2", 0.444, 0.249, tex=4, freq=2.886)
indigo = P("2b4369", 0.516, 0.371, tex=4, freq=2.157)
manta = P("37b7ac", 0.379, 0.328, tex=4, freq=1.661)
teal = P("22585b", 0.461, 0.327, tex=4, freq=1.36)
kelp = P("83a494", 0.562, 0.363, tex=4, freq=2.36)
paper = P("ded5bd", 0.452, 0.216, tex=4, freq=1.761)
lightgray = P("b1b1a2", 0.471, 0.39, tex=4, freq=2.016)
straw = P("eea036", 0.581, 0.286, tex=4, freq=1.494)
gold = P("efbd41", 0.457, 0.267, tex=4, freq=1.65)
frost = P("aac1bb", 0.289, 0.633, tex=5)
crazed = P("425863", 0.297, 0.539, tex=5)
shade = P("26373e", 0.319, 0.486, tex=5)
ceramic = P("d5d3c8", 0.491, 0.267, tex=4)
basalt = P("292d2d", 0.559, 0.376, tex=4, freq=1.894)
exposed = P("d4c7a8", 0.924, 0.59, tex=4, freq=1.889)
amber = P("d77532", 0.937, 0.461, tex=4, freq=2.141)
flake = P("938678", 0.929, 0.276, tex=4, freq=2.527)


def heat_field(x, y, z, center, radii):
    distance = ((x - center[0]) / radii[0]) ** 2 + ((y - center[1]) / radii[1]) ** 2 + ((z - center[2]) / radii[2]) ** 2
    return np.exp(-0.966 * distance)


def fire_damage(a, zones, part=False, drop=ORIGIN):
    """Continuous stains across detached panels and split material seams."""
    x, y, z = a[:, :3].T.astype(float)
    x, y, z = x + drop[0], y + drop[1], z + drop[2]
    up = a[:, 5]
    rgb = a[:, 12:]
    code = a[:, 11]
    prior = np.average(rgb, axis=1)
    # A warped burn front bounds the pale oxide halo under the soot.
    lens = (code == 5) | (a[:, 10] > 0.0)
    was_lit = a[:, 10] > 0.0
    fray = 0.588 * np.sin(3.127 * x + 1.6 * y - 7.872 * z) + 0.412 * np.sin(1.422 * x - 6.841 * y + 7.948 * z)
    flecks = 0.528 * np.cos(18.97 * x - 6.927 * y - 29.271 * z) + 0.472 * np.cos(12.611 * x + 24.113 * y + 14.799 * z)
    grit0 = 0.57 * np.sin(91.417 * x + 39.124 * z + 73.386 * y) + 0.43 * np.sin(-51.725 * x - 99.244 * y + 88.549 * z)
    heat = np.maximum.reduce([heat_field(x + 0.121 * fray, y - 0.107 * fray, z + 0.081 * fray, c, r) for c, r in zones])
    heat = np.clip(heat + 0.091 * fray + 0.111 * flecks + 0.057 * grit0, 0.0, 1.29)
    raw = (a[:, 8] > 0.917) & (code == 4)
    heat[raw] *= 0.324
    burn = np.clip((heat - 0.065) * 1.37, 0.0, 1.0)
    bleed = np.exp(-(((heat - 0.389) / 0.201) ** 2)) * (0.40 + 0.23 * fray + 0.22 * grit0)
    bare = np.clip((flecks * 0.56 + grit0 * 0.44 - 0.401) * 1.043, 0.0, 0.519)
    ash = np.clip(0.24 + 0.231 * fray + 0.221 * flecks + 0.197 * grit0, 0.0, 0.76)
    # Muted flashes of the original paint identify the remains at a distance.
    lost = np.clip(0.158 + 0.619 * burn + 0.098 * flecks, 0.0, 0.928)
    rgb[:] = rgb * (1.0 - lost[:, None]) + prior[:, None] * lost[:, None]
    oxide = [127.0, 68.0, 34.0]
    rgb[:] = rgb * (1.0 - bleed[:, None]) + bleed[:, None] * oxide
    rgb[:] *= (0.886 - 0.439 * burn + 0.097 * fray)[:, None]
    residue = (0.104 + 0.456 * burn) * (0.77 + 0.225 * grit0)
    charcoal = np.array([31.0, 28.0, 26.0]) + ash[:, None] * np.array([35.0, 30.0, 27.0])
    rgb[:] = rgb * (1.0 - residue[:, None]) + charcoal * residue[:, None]
    rgb[:] = rgb * (1.0 - bare[:, None]) + bare[:, None] * [159.0, 146.0, 121.0]
    rgb[was_lit] = np.array([41.0, 43.0, 42.0]) + ash[was_lit, None] * 17.0
    if not part:
        dust = 0.386 * np.exp(-np.maximum(0.0, z) * 4.41)
        rgb[:] = rgb * (1.0 - dust[:, None]) + dust[:, None] * [72.0, 57.0, 43.0]
    rgb[:] *= 1.0 + (0.069 * flecks + 0.091 * grit0 + 0.087 * up * ash)[:, None]
    a[:, 8] = np.clip(0.77 * a[:, 8] + 0.183 + 0.173 * burn - 0.142 * bare - 0.277 * raw, 0.22, 0.961)
    a[:, 9] = np.clip(a[:, 9] * (0.89 - 0.651 * burn) + 0.47 * bare, 0.0, 0.88)
    a[lens, 8] = 0.367 + 0.17 * burn[lens]
    a[lens, 9] = 0.438
    a[was_lit, 11] = 4.0
    a[:, 10] = 0.0


def mirrored(sign):
    return X, scale(Y, sign), Z


def mat_basis(x, y, z):
    return tuple(tuple(v) for v in zip(x, y, z))


def centroid(v, f):
    tri = v[f, :3]
    area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    return np.average(tri.mean(1), axis=0, weights=area)


def twist(vertices, fn):
    """Warp positions and use the inverse transpose for all split normals."""
    v = vertices.copy()
    p = vertices[:, :3]
    # The Jacobian sampling is local in model space. Differential tangent
    # directions preserve highlights along crushed curved panels.
    h = 0.000031
    axes = []
    for i in np.eye(3):
        a, b = p + i * h, p - i * h
        q = np.column_stack(fn(*a.T))
        r = np.column_stack(fn(*b.T))
        axes.append((q - r) * (0.5 / h))
    jac = np.stack(axes, axis=2)
    if np.min(np.linalg.det(jac)) <= 1.0e-5:
        raise ValueError("damage field folded through itself")
    ns = np.einsum("ijk,ij->ik", np.linalg.inv(jac), vertices[:, 3:6])
    v[:, :3] = np.column_stack(fn(*p.T))
    v[:, 3:6] = ns / np.linalg.norm(ns, axis=1)[:, None]
    return v


def collapse(z, height=0.055):
    """Softly flatten parts of the contact patch, keeping a positive derivative."""
    delta = (z - height) / height
    return np.where(z > height, z, height / (1.0 - np.minimum(delta, 0.0)))


def normalized(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1.0e-12)


def polar(point, axis, r, angle):
    return add(point, scale((cos(angle), sin(angle), 0.0), r))


class Hulk(Offshore):
    def __init__(self, lod, seed=216):
        super().__init__(lod, seed)
        self.hero = lod == 0
        self.near = lod < 2
        self.far = lod == 3
        self.n = (12, 8, 6, 4)[lod]
        self.zones = []
        self.waterline = 0.0

    def pin(self, c, n, r=0.018, metal0=galv):
        if self.hero:
            self.buckle(c, n, r, metal0)

    def stamp(self, p, n, word, h, mat=paper, up=Z, **kw):
        self.inscription(p, n, word, h, mat, up, **kw)

    def cut(self, base, size, hue, bevel=0.014, edgemat=metal):
        self.box(base, size, hue, bevel if self.hero else 0.0, edgemat)

    def rope(self, path, r=0.021, mat=coal, n=6):
        if self.hero:
            self.hose(path, r, mat, n)
        elif self.lod == 1 and r > 0.025:
            self.hose(path[::2] + ([path[-1]] if len(path) % 2 == 0 else []), r, mat, 4)

    def include(self, source, warp=None):
        """Transfer one of our original hand-built vehicle castings."""
        if not source.v:
            return
        v = np.asarray(source.v, dtype=np.float64)
        if warp is not None:
            v = twist(v, warp)
        v[:, :3] = v[:, :3] @ np.asarray(self.w) + self.o
        v[:, 3:6] = v[:, 3:6] @ np.asarray(self.w)
        offset = len(self.v)
        self.v.extend(map(tuple, v))
        f = np.asarray(source.f, dtype=np.int32) + offset
        self.f.extend(map(tuple, f[:, ::-1] if self.flip else f))

    def distort(self, warp):
        self.v = list(map(tuple, twist(np.asarray(self.v, dtype=np.float64), warp)))

    def offset(self, p):
        v = np.asarray(self.v, dtype=np.float64)
        v[:, :3] += p
        self.v = list(map(tuple, v))

    def cover(self, x, y, w, l, top, yaw=0.0, bottom=0.0):
        self.collision((x, y, (top + bottom) * 0.5), (w, l, top - bottom), yaw)

    def stripe(self, p, n, w, h, coat, k=0.0, up=Z):
        self.mark(p, unit(cross(n, up)), up, w, h, coat, k)

    def burn(self, center, radii):
        self.zones.append((center, radii))

    def surface_wear(self, count, seed):
        """Scatter small runs of corrosion and bare edges over the damaged skin.

        A mark and any satellite chips share a plane and follow a streak away from
        their closest heat source. Keeping them inside their supporting triangle
        prevents paint chips hanging in the air beside a sharply folded panel.
        """
        rng = np.random.default_rng(seed)
        vertices = np.asarray(self.v)
        faces = np.asarray(self.f)
        tri = vertices[faces, :3]
        norm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        areas = np.linalg.norm(norm, axis=1)
        norm /= np.maximum(areas[:, None], 1.0e-9)
        smooth = vertices[faces, 3:6].mean(1)
        dot0 = (norm * smooth).sum(1)
        norm[dot0 < 0.0] *= -1.0
        middle = tri.mean(1)
        distance = np.array([np.linalg.norm((middle - c) / r, axis=1) for c, r in self.zones])
        burn = np.exp(-(distance.min(0) ** 2))
        weight = areas**0.876 * (0.93 + 0.47 * norm[:, 2]) * (0.414 + burn)
        weight[(areas < 0.0021) | (norm[:, 2] < -0.51) | (middle[:, 2] < 0.036)] = 0.0
        if weight.sum() <= 0.0:
            return
        ids = rng.choice(len(faces), size=count, p=weight / weight.sum())
        centers = np.asarray([c for c, r in self.zones])
        shape = np.array([[-0.511, 0.056], [-0.209, 0.352], [0.174, 0.193], [0.591, 0.012], [0.057, -0.377]])
        for i in ids:
            p = tri[i]
            coef = rng.dirichlet([1.51, 1.51, 1.51])
            point = coef @ p
            clearance = areas[i] * np.min(coef / np.linalg.norm(p[[1, 2, 0]] - p[[2, 0, 1]], axis=1))
            r = min(clearance * 0.95, rng.uniform(0.012, 0.083) * (0.78 + 0.36 * burn[i]))
            if r < 0.006:
                continue
            n = norm[i]
            aim = point - centers[distance[:, i].argmin()] + rng.normal(size=3) * 0.417
            u = unit(aim - n * np.dot(aim, n))
            v = unit(cross(u, n))
            mark = rng.choice(
                (soot, patina, coal, flake, exposed, metal, amber), p=[0.12, 0.15, 0.25, 0.19, 0.09, 0.13, 0.07]
            )
            w = r * rng.uniform(0.164, 0.65)
            scale0 = rng.uniform(0.647, 1.123, size=shape.shape)
            poly = shape * scale0 * [r, w]
            self.plate(point + n * 0.002, u, v, poly, mark)
            if rng.random() < 0.529:
                loc = point + n * 0.00219 + np.asarray(v) * w * 0.67 + np.asarray(u) * r * 0.212
                self.plate(
                    loc,
                    u,
                    v,
                    [(-0.191 * r, 0.0), (0.173 * r, 0.063 * w), (-0.071 * r, -0.319 * w)],
                    flake if rng.random() > 0.488 else pitch,
                )

    def scratches(self, p, u, v, w, h, count, r=0.038, floor0=True):
        if not self.hero:
            return
        for j in range(count):
            at = coord(p, u, w * self.rng.uniform(-0.5, 0.5), v, h * self.rng.uniform(-0.5, 0.5))
            k = r * self.rng.uniform(0.39, 1.28)
            q = [(-1.0, 0.04), (-0.17, 0.179), (0.69, 0.149), (0.43, 0.023), (0.89, -0.067), (-0.502, -0.114)]
            self.plate(
                at, u, v, [(x * k, y * k) for x, y in q], self.rng.choice((patina, soot, metal, cast, titanium)), True
            )

    def jagged(self, a, b, side, teeth=6, width=0.08, tip=0.017):
        """A nonuniform tear from a to b including work-hardened tabs."""
        if self.far:
            return [a, b]
        count = teeth if self.hero else max(2, teeth // 2)
        out = [a]
        edge = unit(sub(b, a))
        n = unit(cross(edge, side))
        for i in range(1, count + 1):
            t = (i + self.rng.uniform(-0.32, 0.32)) / (count + 1)
            p = mix(a, b, t)
            reach = self.rng.uniform(0.13, 1.19) * width * (1 if i % 2 else -0.65)
            out.append(coord(p, side, reach, n, self.rng.uniform(-tip, tip)))
        out.append(b)
        return out

    def tube(self, a, b, r, coat=cast, trim=None, n=None):
        if self.far:
            self.bar(a, b, r * 1.72, r * 1.72, coat)
            return
        self.rod(a, b, r, coat, n or self.n, 0.18 * r if self.hero and trim else 0.0, trim)

    def patchwork(self, a, b, c, d, mat, normal):
        """Two planar fragments per panel with baked chips aligned to each facet."""
        for l, m, r in ((a, b, c), (a, c, d)):
            cp = cross(sub(m, l), sub(r, l))
            nic = unit(cp)
            if dot(normal, nic) < 0:
                nic = scale(nic, -1.0)
            self.face([l, m, r], mat, nic)
            if not self.hero:
                continue
            u = unit(sub(m, l))
            area = sqrt(dot(cp, cp)) * 0.5
            if area < 0.006:
                continue
            for i in range(min(9, int(area * 36.0))):
                out = coord(l, sub(m, l), self.rng.uniform(0.113, 0.579), sub(r, l), self.rng.uniform(0.151, 0.342))
                p = move(out, nic, 0.0019)
                width = min(0.064, sqrt(area) * 0.181) * self.rng.uniform(0.327, 1.116)
                shade0 = self.rng.choice((cast, metal, patina, soot, exposed, flake))
                self.plate(
                    p,
                    u,
                    unit(cross(u, nic)),
                    [
                        (a * width, b * width)
                        for a, b in ((-0.612, -0.036), (-0.156, 0.22), (0.741, 0.181), (0.951, -0.012), (0.011, -0.127))
                    ],
                    shade0,
                )

    def sheet(self, left, right, out, mat, edge=metal, back=soot, thickness=0.029, chips=True, closed=False):
        """Folded skin strip with exposed sheet edges and a dark inner layer."""
        assert len(left) == len(right)
        if closed:
            left, right = left + [left[0]], right + [right[0]]
        norm0 = [unit(out(p) if callable(out) else out) for p in left]
        lle = [move(p, n, -thickness) for p, n in zip(left, norm0)]
        rre = [move(p, n, -thickness) for p, n in zip(right, norm0)]
        for j in range(len(left) - 1):
            k = j + 1
            q = (left[j], left[k], right[k], right[j])
            n = unit(add(norm0[j], norm0[k]))
            body = mat(j) if callable(mat) else mat
            if chips:
                self.patchwork(*q, body, n)
            else:
                self.face(q, body, n)
            self.face((lle[j], lle[k], rre[k], rre[j]), back, scale(n, -1.0))
            v = unit(sub(right[j], left[j]))
            self.face((left[j], left[k], lle[k], lle[j]), edge, scale(v, -1.0))
            self.face((right[j], right[k], rre[k], rre[j]), edge, v)
        if not closed:
            for j, adj in ((0, 1), (-1, -2)):
                self.face((left[j], right[j], rre[j], lle[j]), edge, sub(left[j], left[adj]))

    def split(self, base, finish, heel, tip, normal, mat, tear=0.074, jitter=0.033, teeth=8, thick=0.032, edge=galv):
        """Ragged outside break along heel to tip. Opposite seam stays attached."""
        line = self.jagged(heel, tip, unit(sub(heel, base)), teeth, tear, jitter)
        span = unit(sub(tip, heel))
        length = dot(span, sub(tip, heel))
        below = [mix(base, finish, dot(sub(p, heel), span) / length) for p in line]
        self.sheet(below, line, normal, mat, edge, soot, thick)


def build_curve(rows, x):
    return np.interp(x, [k for k, v in rows], [v for k, v in rows])
