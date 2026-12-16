"""Individually folded bag segments on RAY's flexible plenum."""

from functools import lru_cache
from math import cos, sin, tau

import numpy as np
from drydock import NX, NZ, ORIGIN, P, X, Y, Z, coord, move, scale
from ray_finish import (
    Rescue, belt, black, boot, brass, carbon, cream, graphite, slate, steelblue, titanium, vermilion,
)

# Fairing outline at the cushion waist. Use equal distances along it so that
# the side pockets and packets at the tight bow have the same throat width.
OUTLINE = (
    (2.557, 0), (2.535, 0.404), (2.441, 0.841), (2.254, 1.174),
    (1.971, 1.379), (1.598, 1.49), (1.053, 1.542), (0.353, 1.554),
    (-0.315, 1.552), (-1.031, 1.546), (-1.634, 1.523), (-1.983, 1.464),
    (-2.238, 1.315), (-2.377, 1.055), (-2.421, 0.685), (-2.433, 0.0),
)

tar = P("1b2022", 0.711, 0.047, tex=3, freq=2.26)
hypalon = P("343839", 0.603, 0.076, tex=3, freq=1.79)
reed = P("272c2e", 0.689, 0.076, tex=3, freq=2.73)
patch = P("484d4b", 0.682, 0.039, tex=3, freq=2.14)
foot = P("3b3a36", 0.571, 0.103, tex=7, freq=1.92)
plenum = P("252f31", 0.593, 0.226, tex=4, freq=2.1)


@lru_cache(maxsize=24)
def plan(count):
    keys = np.array(list(OUTLINE) + [(x, -y) for x, y in OUTLINE[-2:0:-1]], dtype=float)
    a, b, c, d = (np.roll(keys, j, axis=0)[:, None, :] for j in (1, 0, -1, -2))
    t = np.linspace(0.0, 1.0, 64, endpoint=False)[None, :, None]
    pts = (b + 0.5 * ((c - a) * t + (2*a - 5*b + 4*c - d) * t*t + (-a + 3*b - 3*c + d) * t*t*t))
    path = np.vstack((pts.reshape((-1, 2)), keys[:1]))
    arc = np.concatenate(([0.0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))))
    positions = np.arange(count) / count * arc[-1]
    xy = np.column_stack([np.interp(positions, arc, path[:, j]) for j in (0, 1)])
    ds = np.roll(xy, -1, axis=0) - np.roll(xy, 1, axis=0)
    tangents = ds / np.linalg.norm(ds, axis=1, keepdims=True)
    return [((x, y, 0.0), (dx, dy, 0.0), (dy, -dx, 0.0)) for (x, y), (dx, dy) in zip(xy, tangents)]


def ring(count, r, z):
    return [coord(p, n, r, Z, z) for p, t, n in plan(count)]


def fairing(d):
    count = d.option(60, 32, 24, 16)
    profile = d.option(
        [(-0.177, 0.455), (-0.094, 0.491), (-0.042, 0.531), (-0.042, 0.571),
         (-0.048, 0.597), (-0.064, 0.617), (-0.09, 0.649), (-0.157, 0.674)],
        [(-0.154, 0.464), (-0.052, 0.516), (-0.054, 0.603), (-0.158, 0.674)],
        [(-0.058, 0.482), (-0.059, 0.616), (-0.157, 0.674)],
        [(-0.049, 0.487), (-0.129, 0.658)],
    )
    bands = d.option([boot, graphite, steelblue, carbon, titanium, vermilion, cream],
                     [graphite, steelblue, cream], [steelblue, cream], [slate])
    d.loft([ring(count, r, z) for r, z in profile], carbon, bands)
    # The footwell lies below the shoulder rails.
    if d.far:
        d.face(ring(count, *profile[-1]), graphite, Z)
    else:
        lip = ring(count, *profile[-1])
        edge = ring(count, -0.302, 0.674)
        bed = ring(count, -0.341, 0.522)
        d.loft([lip, edge, bed], slate, [graphite, slate], inside=True)
        d.face(bed, graphite, Z)
    if d.hero:
        for i, (p, t, n) in enumerate(plan(count)):
            if i % 2:
                continue
            d.rivet(coord(p, n, -0.041, Z, 0.553), n, 0.011, titanium)


def cushion(d, burst=False):
    packets = d.option(56, 56, 36, 16)
    per = d.option(4, 2, 1, 1)
    count = packets * per
    rail = d.option(
        [(-0.116, 0.0), (-0.061, 0.031), (0.009, 0.112), (0.043, 0.231),
         (0.047, 0.316), (0.038, 0.383), (0.009, 0.442), (-0.044, 0.489), (-0.142, 0.55)],
        [(-0.109, 0.0), (0.017, 0.133), (0.043, 0.307), (0.008, 0.447), (-0.141, 0.55)],
        [(-0.101, 0.0), (0.041, 0.217), (0.026, 0.407), (-0.117, 0.55)],
        [(-0.047, 0.0), (0.039, 0.276), (-0.087, 0.55)],
    )
    points = []
    for i, (p, t, n) in enumerate(plan(count)):
        packet = i // per
        k = (i % per) / per
        phase = packet * 2.419
        opening = 1.0 - (1.0 - (2.0 * k - 1.0)**2)**0.4 if per > 1 else 0.11
        gate = 0.5 + 0.5 * cos(phase + 2.34)
        base = 0.014 * opening + 0.0025 * cos(phase) if d.near else 0.0
        row = []
        for j, (r, h) in enumerate(rail):
            reach = 1.0 - h / 0.55
            fold = opening * (0.023 + 0.048 * reach) * (0.82 + 0.18 * gate)
            grade = max(0.0, 1.0 - abs(h - 0.232) * 3.2)
            wiggle = (0.005 * sin(phase + 5.19 * k + h * 13.1) + 0.007 * (gate - 0.5)) * grade
            yoke = 0.022 * cos(phase) * reach * (1.0 - opening)
            z = max(0.0, h + reach * (base + wiggle * 1.3))
            pos = coord(move(p, t, yoke), n, r - fold + wiggle, Z, z)
            row.append(pos)
        points.append(row)
    q = np.asarray(points, dtype=float)
    q[:, :, 2] -= q[:, 0, 2].min()
    # Tangents are continuous around the charcoal bladders, breaking sharply
    # at each recessed strap. The heel-level seam curls slightly under load.
    along = np.roll(q, -1, axis=0) - np.roll(q, 1, axis=0)
    height = np.gradient(q, axis=1)
    normals = np.cross(along, height)
    normals /= np.maximum(1e-10, np.linalg.norm(normals, axis=2, keepdims=True))
    for i, (p, t, n) in enumerate(plan(count)):
        packet = i // per
        k = i % per
        next_i = (i + 1) % count
        cloth = hypalon.shade(0.94 + 0.085 * sin(2.139 * packet))
        for j in range(len(rail) - 1):
            heel = j <= (1 if d.hero else 0)
            coat = foot if heel else cloth
            if (k == 0 or k == per - 1) and d.hero:
                coat = tar if heel else reed
            if j == len(rail) - 2:
                coat = boot if d.near else cloth
            if d.hero and j == 4:
                coat = patch if k in (1, 2) else belt
            keys = [(i, j), (next_i, j), (next_i, j + 1), (i, j + 1)]
            ps = [q[t0] for t0 in keys]
            ns = [normals[t0] for t0 in keys]
            lo, hi = rail[j][1], rail[j+1][1]
            u, v = i * 14.14 / count, (i + 1) * 14.14 / count
            uv = [(u, lo), (v, lo), (v, hi), (u, hi)]
            d.face(ps, coat, n, uv, ns)
        a, b = q[i, 0], q[next_i, 0]
        u = coord(p, n, -0.297, Z, 0.178)
        w, _, m = plan(count)[next_i]
        v = coord(w, m, -0.297, Z, 0.178)
        d.face((a, b, v, u), black if k in (0, per-1) else reed, NZ)
        d.face((u, v, (0.0, 0.0, 0.178)), plenum, NZ)
        if not d.hero or k != 2 or burst:
            continue
        if packet % 3 == 1:
            edge = q[i, 3:8] + np.asarray(n) * 0.0048
            for j, (a, b) in enumerate(zip(edge, edge[1:])):
                vertices = [move(a, t, -0.027), move(a, t, 0.027), move(b, t, 0.027), move(b, t, -0.027)]
                d.face(vertices, graphite if j != 2 else titanium, n)
            d.rivet(edge[2], n, 0.0105, brass)
            a, b = edge[:2] + np.asarray(n) * 0.0015
            d.face([move(a, t, -0.014), move(a, t, 0.014), move(b, t, 0.014), move(b, t, -0.014)],
                   belt, n)
        elif packet % 5 == 0:
            with d.at(q[i, 4], (t, scale(n, -1), Z)):
                d.mark((0, -0.004, 0), NX, Z, 0.078, 0.024, cream, 0.002)
    return d


def under(d):
    if not d.near:
        return
    for side in (-1, 1):
        with d.at((0.021 + side * 0.963, 0.0, 0.177)):
            d.lathe(ORIGIN, Z, [(-0.028, 0.552), (-0.023, 0.595), (0.003, 0.613)],
                    slate, d.option(20, 12), [titanium, carbon], (black, None))
            if d.hero:
                for j in range(10):
                    u = (cos(j * tau / 10), sin(j * tau / 10), 0.0)
                    d.bar(move((0, 0, -0.043), u, 0.108),
                          move((0, 0, -0.027), u, 0.554), 0.055, 0.025, graphite)
                d.rod((0, 0, -0.054), (0, 0, -0.021), 0.127, titanium, 12, 0.011, slate)
                d.buckle((0, 0, -0.054), NZ, 0.072, carbon)
                d.radial((0, 0, -0.035), X, Y, 0.476, 0.507, 0.0, tau, steelblue, 20)
        d.box((0.0, side * 0.817, 0.145), (3.306, 0.146, 0.069), graphite, d.bevel(0.024), slate)
        if d.hero:
            d.mark((0.0, side * 0.817, 0.109), X, Y, 1.87, 0.051, titanium)
    d.mark((0, 0, 0.176), X, Y, 0.362, 1.424, boot)


def build(level):
    d = Rescue(level)
    cushion(d)
    under(d)
    return d
