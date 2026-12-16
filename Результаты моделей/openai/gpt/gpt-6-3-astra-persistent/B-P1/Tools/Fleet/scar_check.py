"""Geometry, fragments, step height, collision fit and LOD checks for destroyed rides."""

import json
import struct
import sys
from collections import deque
from itertools import pairwise
from math import cos, radians, sin

import numpy as np
from check import mesh, source
from scar import DEBRIS, KEY
from scar_detail import centroid
from silhouettes import assembly, mask


def full(name, level):
    return "scar_" + name + (f"_lod{level}" if level else "")


def check_binary(name, count):
    levels = []
    for i in range(count):
        asset = full(name, i)
        v, f = mesh(asset)
        data = source(asset + ".rip").read_bytes()
        n = struct.unpack_from("<I", data, 4)[0]
        verts = np.frombuffer(data, dtype=[("d", "<12f"), ("c", "u1", 4)], count=n, offset=12)
        assert np.all(verts["d"][:, 10] == 0.0), ("lit collapsed lens", asset)
        levels.append((v.astype(float), f))
    amounts = [len(f) for v, f in levels]
    assert all(x > y for x, y in pairwise(amounts)), (name, amounts)
    print(f"{name:6s} " + " ".join(f"{n:5d}" for n in amounts))
    return levels


def raster(v, f, xs, ys):
    """Project the upper envelope of the mesh into a regular height field."""
    grid = np.zeros((len(xs), len(ys)))
    p, q, r = np.moveaxis(v[f], 1, 0)
    a, b = q - p, r - p
    det = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
    valid = np.abs(det) > 1.0e-10
    p, q, r, a, b, det = (t[valid] for t in (p, q, r, a, b, det))
    lo = np.minimum(np.minimum(p, q), r)
    hi = np.maximum(np.maximum(p, q), r)
    x0 = np.searchsorted(xs, lo[:, 0])
    x1 = np.searchsorted(xs, hi[:, 0], "right")
    y0 = np.searchsorted(ys, lo[:, 1])
    y1 = np.searchsorted(ys, hi[:, 1], "right")
    for start in range(0, len(p), 500):
        sl = slice(start, start + 500)
        length = ((x1 - x0) * (y1 - y0))[sl]
        idx = np.repeat(np.arange(len(p))[sl], length)
        if len(idx) == 0:
            continue
        pos = np.arange(len(idx)) - np.repeat(np.cumsum(length) - length, length)
        x = x0[idx] + pos // (y1 - y0)[idx]
        y = y0[idx] + pos % (y1 - y0)[idx]
        dx, dy = xs[x] - p[idx, 0], ys[y] - p[idx, 1]
        h = (dx * b[idx, 1] - dy * b[idx, 0]) / det[idx]
        k = (dy * a[idx, 0] - dx * a[idx, 1]) / det[idx]
        inside = (h >= -0.00001) & (k >= -0.00001) & (h + k <= 1.00001)
        z = p[idx, 2] + h * a[idx, 2] + k * b[idx, 2]
        np.maximum.at(grid, (x[inside], y[inside]), z[inside])
    return grid


def raster_boxes(boxes, xs, ys):
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    bounds = np.zeros(X.shape)
    tags = np.full(X.shape, -1, dtype=int)
    for i, (x, y, z, sx, sy, sz, yaw) in enumerate(boxes):
        c, s = cos(radians(yaw)), sin(radians(yaw))
        inside = (np.abs(c * (X - x) + s * (Y - y)) < sx * 0.5) & (np.abs(c * (Y - y) - s * (X - x)) < sy * 0.5)
        top = z + sz * 0.5
        use = inside & (bounds < top)
        bounds[use] = top
        tags[use] = i
    return bounds, tags


def high_near(z, pitch, radius):
    out = np.zeros_like(z)
    n = int(radius / pitch)
    padded = np.pad(z, n)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            if (i * i + j * j) * pitch**2 > radius**2:
                continue
            u, v = n + i, n + j
            np.maximum(out, padded[u : u + z.shape[0], v : v + z.shape[1]], out=out)
    return out


def reach(z):
    """Flood from the terrain, following the height envelope of adjacent boxes."""
    seen = np.zeros(z.shape, bool)
    queue = deque([(0, 0)])
    seen[0, 0] = True
    while queue:
        x, y = queue.popleft()
        for u, v in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if u < 0 or v < 0 or u >= z.shape[0] or v >= z.shape[1]:
                continue
            if seen[u, v] or z[u, v] - z[x, y] > 0.39001:
                continue
            seen[u, v] = True
            queue.append((u, v))
    return seen


def cover(kind, record, levels):
    v, f = levels[0]
    lo, hi = np.asarray(record["bounds"])
    assert np.allclose(lo, v.min(0), atol=0.00001) and np.allclose(hi, v.max(0), atol=0.00001)
    assert np.allclose(hi - lo, record["size"], atol=0.00002)
    assert np.all((record["heat"] > lo) & (record["heat"] < hi))
    boxes = np.asarray(record["boxes"])
    assert boxes.shape[1] == 7 and 1 <= len(boxes) <= 8 and np.isfinite(boxes).all()
    assert np.all(boxes[:, 3:6] > 0.0) and np.allclose(boxes[:, 2], boxes[:, 5] * 0.5, atol=0.00001)
    assert len(f) < 19000
    assert all(abs(q[:, 2].min()) < 0.00001 for q, _ in levels)
    assert len(levels[-1][1]) < 850
    assert record["waterline"] == (0.789 if kind == "boat" else 0.0)
    pitch = 0.019 if kind == "dart" else 0.039
    xs, ys = (np.arange(a - 0.479, b + 0.483, pitch) for a, b in zip(lo[:2], hi[:2]))
    art = raster(v, f, xs, ys)
    z, tags = raster_boxes(boxes, xs, ys)
    reachable = reach(z)
    radius = 0.173 if kind == "dart" else 0.239
    over = z - high_near(art, pitch, radius)
    under = art - high_near(z, pitch, radius)
    phantom = np.mean(over[z > 0] > 0.183)
    clipping = np.mean(under[art > 0.104] > 0.183)
    region = reachable[z > 0].mean()
    print(f"  {len(boxes)} OBBs, phantom {phantom:.2%}, clipping {clipping:.2%}, step access {region:.2%}")
    assert max(phantom, clipping) < 0.06 and region == 1.0, (kind, phantom, clipping, region)
    if "--detail" in sys.argv:
        for i, row in enumerate(boxes):
            use = tags == i
            errors = z[use] - art[use]
            if not len(errors):
                print("  obscured box", i)
                continue
            desc = np.round(np.percentile(errors, [10.0, 50.0, 90.0]), 3)
            print(f"  {i} z={row[5]:.3f} errors {desc}, reach {reachable[use].mean():.1%}")
        for label, metric in (("over", over), ("under", under)):
            i, j = np.unravel_index(metric.argmax(), z.shape)
            print(f"  {label} {metric[i, j]:.3f}m at {xs[i]:.2f}, {ys[j]:.2f}")
    return phantom, clipping, region


def debris(kind, record):
    base, _ = assembly(kind, 0)
    for obj, name in zip(record["debris"], DEBRIS[kind], strict=True):
        assert obj["mesh"] == KEY + name
        levels = check_binary(name, 3)
        v, f = levels[0]
        assert np.linalg.norm(centroid(v, f)) < 0.00002
        assert np.all((base.min(0) - 0.02 <= obj["origin"]) & (obj["origin"] <= base.max(0) + 0.02)), obj
        assert np.all(np.isfinite(obj["origin"]))
        delta = max(float(np.linalg.norm(q, axis=1).max()) for q, _ in levels) - obj["radius"]
        assert abs(v[:, 2].min() + obj["rest"]) < 0.00001
        assert -0.000025 <= delta <= 0.00001, (name, delta)
        assert len(f) < 2050 and len(levels[-1][1]) < 410
        if "--fragments" in sys.argv:
            survey(name, levels)


def survey(kind, levels):
    views = [(y, h) for h in (1, 24, 53) for y in range(0, 181, 30)] + [(0, 86)]
    results = []
    for i, (old, new) in enumerate(pairwise(levels)):
        center = (old[0].min(axis=0) + old[0].max(axis=0)) * 0.5
        width = np.linalg.norm(old[0] - center, axis=1).max() * 2.0
        px = (171, 59, 20)[i] if len(levels) == 4 else (47, 15)[i]
        ss = (4, 8, 16)[i]
        stats = []
        for view in views:
            old_mask, new_mask = (mask(v, f, view, px + 12, px / width, center, ss) for v, f in (old, new))
            stats.append((new_mask.sum() / old_mask.sum() - 1.0, abs(old_mask - new_mask).sum() / old_mask.sum()))
        area, delta = np.asarray(stats).T
        worst = np.argmax(abs(area))
        print(f"  LOD{i + 1} {area[worst]:+.2%} at {views[worst]}, mean delta {delta.mean():.2%}")
        results.append((abs(area[worst]), delta.mean()))
        if len(levels) == 4:
            assert abs(area[worst]) < 0.095 and delta.mean() < 0.105, (kind, i, results)
        else:
            assert abs(area[worst]) < 0.14 and delta.mean() < 0.16, (kind, i, results)
    return results


def validate():
    release = json.loads(source("scar.json").read_text())
    assert set(release) == {KEY + k for k in DEBRIS}
    for kind in DEBRIS:
        record = release[KEY + kind]
        levels = check_binary(kind, 4)
        cover(kind, record, levels)
        if "--fast" not in sys.argv:
            survey(kind, levels)
        debris(kind, record)


if __name__ == "__main__":
    validate()
