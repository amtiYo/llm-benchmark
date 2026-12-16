"""Projected size and silhouette continuity across fleet LODs.

The test compares orthographic masks before and after each detail transition.
Images are supersampled at each transition's approximate projected diameter in
a 900p 16:10 frame. Offshore models are clipped at their waterline. No GPU is required.
"""

from functools import lru_cache
from math import cos, radians, sin

import numpy as np
from check import DETAILS, mesh
from PIL import Image, ImageDraw


@lru_cache(maxsize=32)
def assembly(name, level):
    suffix = f"_lod{level}" if level else ""
    v, f = mesh(name + suffix)
    points = [v]
    faces = [f]
    if name == "dart":
        from dart_stage import apply, parts

        for part, m in parts(vfx=False):
            if part == name:
                continue
            pv, pf = mesh(part + suffix)
            faces.append(pf + sum(map(len, points)))
            points.append(apply(m, pv))
    if name in ("rover", "vtol"):
        part = "wheel" if name == "rover" else "rotor"
        pv, pf = mesh(part + (suffix if level <= DETAILS[part] else f"_lod{DETAILS[part]}"))
        for x in (-1.52, 1.52) if part == "wheel" else (0.0,):
            for side in (-1, 1):
                faces.append(pf + sum(map(len, points)))
                if part == "wheel":
                    points.append(pv * [side, side, 1] + [x, 0.95 * side, 0.49])
                else:
                    points.append(pv + [0, 3.05 * side, 1.89])
    v = np.concatenate(points)
    f = np.concatenate(faces)
    if name in ("boat", "station", "wreck_bow", "wreck_stern"):
        f = f[v[f, 2].max(1) > 0.0]
        v[:, 2] = np.maximum(0.0, v[:, 2])
    return v, f


def mask(v, f, view, side, scale, center, ss):
    yaw, pitch = map(radians, view)
    horizontal = np.array([sin(yaw), -cos(yaw), 0])
    vertical = np.array([cos(yaw) * sin(pitch), sin(yaw) * sin(pitch), -cos(pitch)])
    xy = ((v - center) @ np.column_stack([horizontal, vertical]) * scale + side / 2) * ss
    pic = Image.new("L", (ss * side, ss * side))
    draw = ImageDraw.Draw(pic)
    for tri in xy[f].astype(int).reshape(-1, 6).tolist():
        draw.polygon(tri, fill=255)
    return np.asarray(pic.resize((side, side), Image.Resampling.BOX), float) / 255.0


def survey(name, level):
    a = assembly(name, level - 1)
    b = assembly(name, level)
    center = (a[0].min(axis=0) + a[0].max(axis=0)) * 0.5
    diameter = 2.0 * np.linalg.norm(a[0] - center, axis=1).max()
    size = round((0.19, 0.066, 0.022)[level - 1] * 900)
    side = size + 12
    ss = (4, 8, 16)[level - 1]
    scores = []
    views = [(y, p) for p in (1, 24, 53) for y in range(0, 181, 30)] + [(0, 86)]
    for view in views:
        old, new = (mask(v, f, view, side, size / diameter, center, ss) for v, f in (a, b))
        scores.append((new.sum() / old.sum() - 1, abs(old - new).sum() / old.sum()))
    area, delta = np.array(scores).T
    i = abs(area).argmax()
    print(
        f"{name:6s} LOD{level} at {size:3d} px, mean area {area.mean():+6.2%}, largest {area[i]:+6.2%} at {views[i]}, mean silhouette difference {delta.mean():.2%}",
        flush=True,
    )
    return np.max(abs(area)), delta.mean()


if __name__ == "__main__":
    for key in ("rover", "boat", "vtol", "plane", "station", "dish", "dart"):
        for level in range(1, DETAILS[key] + 1):
            max_area, mean_change = survey(key, level)
            assert max_area < 0.069 and mean_change < 0.086, (key, level, max_area, mean_change)
