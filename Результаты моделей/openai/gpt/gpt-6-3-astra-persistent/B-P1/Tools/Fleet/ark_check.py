"""Pressure corridor visibility, floor support and egress tests for KESTREL 03."""

from itertools import pairwise, product
from math import ceil, radians, tan

import numpy as np
from ark_forward import DOOR
from check import clip_z, intersects_disk, mesh, ray_distance


def shell(vertices):
    """The extension fits in the existing superelliptical nose envelope."""
    stations = np.asarray(
        [
            (3.99, 3.314, -0.663, 4.229),
            (5.493, 3.18, -0.591, 3.983),
            (6.834, 3.023, -0.504, 3.652),
            (8.396, 2.709, -0.371, 3.091),
            (9.728, 2.323, -0.151, 2.571),
        ]
    )
    v = vertices[vertices[:, 0] > 4.687]
    x, y, z = v.T
    assert x.max() > 9.2
    w, lo, hi = (np.interp(x, stations[:, 0], stations[:, i]) for i in [1, 2, 3])
    power = (abs(y) / w) ** (2.0 / 0.665) + abs((z - (hi + lo) / 2.0) / ((hi - lo) / 2.0)) ** (2.0 / 0.665)
    assert power.max() < 1.0, ("outside airframe", v[power.argmax()], power.max())
    print(f"{len(v):,} forward vertices inside the original shell.")


def cut(tri, lo, hi):
    return tri[((tri.min(1) <= hi) & (tri.max(1) >= lo)).all(1)]


def door_lane(tri):
    lo = np.array([3.95, -1.10, 0.038])
    hi = np.array([6.583, 1.10, 2.084])
    for candidate in cut(tri, lo, hi):
        poly = list(candidate)
        for k in range(3):
            poly = clip_z(clip_z(poly, lo[2 - k], 1), hi[2 - k], -1)
            poly = [np.roll(p, 1) for p in poly]
        assert len(poly) == 0, ("obstructed passage", candidate)
    print("Portal clear over a 2.2 m span through X=6.583.")


def approach(tri, s):
    line = np.array(
        [
            (7.65, 1.91 * s, 0.0),
            (7.34, 0.51 * s, 0.0),
            (6.22, 0.39 * s, 0.0),
            (3.24, 0.39 * s, 0.0),
            (0.68, 0.39 * s, 0.0),
            (-1.788, 0.39 * s, 0.0),
        ]
    )
    radius = 0.322
    count = 0
    for start, end in pairwise(line):
        near = cut(tri, np.minimum(start, end) - [0.398, 0.398, 0.124], np.maximum(start, end) + [0.398, 0.398, 2.071])
        lo = near.min(1)
        hi = near.max(1)
        for p in np.linspace(start, end, max(2, 1 + ceil(np.linalg.norm(end - start) / 0.062))):
            mask = ((lo <= (p + [radius, radius, 2.024])) & (hi >= (p + [-radius, -radius, 0.045]))).all(1)
            for row in near[mask]:
                poly = clip_z(clip_z(list(row - p), 0.045, 1), 2.024, -1)
                assert not poly or not intersects_disk(poly, radius), ("footpath", p, row)
            stand = ((lo[:, :2] <= p[:2]) & (hi[:, :2] >= p[:2])).all(1)
            gap = ray_distance(near[stand], p + [0.0, 0.0, 1.625], np.array([0.0, 0.0, -1.0]))
            assert abs(gap - 1.625) < 0.045, ("deck support", p, gap)
            count += 1
    print(f"Lane {s:+d} checked at {count} points with a {radius:.3f} m runner radius.")


def masks(tri):
    """Check all corners of both startup volumes from swaying launch eye positions."""
    walls = cut(tri, [4.0, -1.631, 0.037], [6.654, 1.631, 2.159])
    shots = 0
    for side in (-1, 1):
        for x, y, z in product((-1.193, -1.05, -0.832), (-0.106, 0.106), (1.541, 1.718)):
            eye = np.array((x, y, z))
            for u, v, w in product((7.323, 7.982), (1.478, 1.917, 2.178), (0.044, 1.29, 1.982)):
                target = np.array((u, v * side, w))
                distance = ray_distance(walls, eye, target - eye)
                assert distance < 1.0, ("runner visible too early", eye, target)
                shots += 1
            target = np.array((7.34, 0.51 * side, 1.704))
            assert ray_distance(walls, eye, target - eye) > 1.0, ("hidden after turn", eye)
    print(f"Both turn-ins are occluded along {shots} startup sightlines.")


def aperture(tri):
    """Require a complete view of the forward readout, and no leaks around it."""
    eye = np.array((-1.05, 0.0, 1.63))
    near = cut(tri, [-1.056, -1.622, 0.0], [9.6, 1.622, 2.663])
    for y, z in product(np.linspace(-0.528, 0.528, 8), [1.078, 1.368, 1.707, 2.081]):
        aim = np.array((DOOR - 0.04, y, z))
        t = ray_distance(near, eye, aim - eye)
        assert abs(1.0 - t) < 0.016, ("blocked pressure hatch", aim, t)
    for y, z in product(np.linspace(-1.964, 1.964, 13), np.linspace(0.048, 2.586, 9)):
        aim = np.array((9.6, y, z))
        t = ray_distance(near, eye, aim - eye)
        assert t < 1.0, ("unsealed forward wall", aim)
    ramp = cut(tri, [-6.0, -1.415, -1.867], [-1.05, 1.415, 1.64])
    for deg in (0, -8, -21, -33):
        direction = np.array([-1.0, 0.0, tan(radians(deg))])
        assert not np.isfinite(ray_distance(ramp, eye, direction)), ("obstructed jump sightline", deg)
    print("Far door and ramp both visible from the launch eye.")


def verify():
    v, f = mesh("cabin")
    print(f"{len(f):,} triangles in the combined cargo cabin.")
    assert len(f) < 100000
    shell(v.astype(float))
    tri = v[f].astype(float)
    door_lane(tri)
    approach(tri, -1)
    approach(tri, 1)
    masks(tri)
    aperture(tri)


if __name__ == "__main__":
    verify()
