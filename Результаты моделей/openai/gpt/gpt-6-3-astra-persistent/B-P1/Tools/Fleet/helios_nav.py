"""Traversal and seating checks for the HELIOS game manifest. No renderer needed."""

import json
from itertools import pairwise
from math import ceil, cos, radians, sin
from pathlib import Path
import sys

import numpy as np
from scipy import ndimage

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import helios_layout as ship


def read(preview=False):
    base = ship.STAGE if preview else ship.ART
    return json.loads((base/"fleet_helios.json").read_text())["fleet_helios"]


def line(a, b, step=0.107):
    count = ceil(np.linalg.norm(np.subtract(a[:2], b[:2]))/step)
    return np.linspace(a, b, count+1)


def project(row, xy):
    a = radians(row[6])
    rot = np.array([[cos(a), -sin(a)], [sin(a), cos(a)]])
    return (xy - row[:2]) @ rot


class Survey:
    def __init__(self, record):
        self.data = record
        b = self.boxes = np.asarray(record["boxes"], float)
        self.roles = record["labels"]
        assert len(b) == len(self.roles) and b.shape[1] == 7
        assert np.isfinite(b).all() and (b[:, 3:6] > 0.).all()
        self.c = b[:, :2]
        self.e = b[:, 3:5]*0.5
        a = np.radians(b[:, 6])
        self.u = np.column_stack((np.cos(a), np.sin(a)))
        self.v = self.u[:, ::-1] * [-1., 1.]
        self.bottom, self.top = b[:, 2]-0.5*b[:, 5], b[:, 2]+0.5*b[:, 5]
        self.samples = 0

    def distance(self, points):
        q = np.atleast_2d(points)[:, None, :2]-self.c[None, :, :]
        return np.hypot(
            np.maximum(0., np.abs(np.einsum("ijk,jk->ij", q, self.u)) - self.e[:, 0]),
            np.maximum(0., np.abs(np.einsum("ijk,jk->ij", q, self.v)) - self.e[:, 1]),
        )

    def hit(self, mask):
        return [(int(j), self.roles[j], self.boxes[j].round(3)) for j in np.flatnonzero(mask)[:3]]

    def stand(self, p, radius=0.43):
        d = self.distance(p)[0]
        clear = (self.top > p[2]+0.021) & (self.bottom < p[2]+1.85)
        assert not (clear & (d < radius)).any(), ("blocked", p, self.hit(clear & (d < radius)))
        support = (np.abs(self.top-p[2]) < 0.005) & (d < 0.005)
        assert support.any(), ("no direct floor", p)

    def passage(self, title, low, high):
        # SAT for world-aligned clearance against yawed boxes.
        p, q = np.asarray(low), np.asarray(high)
        mid, ex = (p+q)*0.5, (q-p)*0.5
        dx = np.abs(mid[None, :2]-self.c)
        extent = (self.e[:, 0, None]*np.abs(self.u) + self.e[:, 1, None]*np.abs(self.v))
        hit = (self.top > p[2]) & (self.bottom < q[2]) & np.all(dx < extent+ex[:2], axis=1)
        for i, axis in enumerate((self.u, self.v)):
            bound = self.e[:, i]+np.abs(axis)@ex[:2]
            hit &= np.abs(np.einsum("ij,ij->i", mid[None, :2]-self.c, axis)) < bound
        assert not hit.any(), (title, self.hit(hit))

    def solve(self, name, a, b, shift=0.):
        """Trace the support sequence while a standing capsule moves horizontally."""
        pts = line(a, b)
        tangent = np.subtract(b[:2], a[:2])
        pts[:, :2] += shift * np.array([-tangent[1], tangent[0]]) / np.linalg.norm(tangent)
        distance = self.distance(pts)
        z = a[2]
        wet = z < -0.8
        self.samples += len(pts)
        for p, d in zip(pts, distance):
            blocking = (self.top > z+0.391) & (self.bottom < z+1.79) & (d < 0.343)
            assert not blocking.any(), (name, p, z, shift, self.hit(blocking))
            floor = (self.top <= z+0.391) & (d <= 0.32)
            if wet and not floor.any():
                p[2] = z
                continue
            wet = False
            support = self.top[floor].max(initial=-999.)
            assert abs(support-z) < 0.391, (name, "step", p, z, support)
            p[2] = z = support
        assert abs(b[2]-z) < 0.003, (name, "wrong final height", a, b, z)
        return pts

    def paths(self):
        for j, path in enumerate(self.data["access"]):
            s = np.sign(path[0][1])
            x, y = path[0][:2]
            assert path[0][2] <= -0.53
            yield f"swim{j}", [[x-6., y, -0.931], path[0]]
            yield f"side{j}", [[x, y+s*3., -0.931], path[0]]
            yield f"ramp{j}", path
        for name, pts in self.data["routes"].items():
            if name not in ("ray", "channel"):
                yield name, pts
        h, u = ship.DECK, ship.UPPER
        # Both quarter stairs feed a clear outer aisle on the main deck.
        yield "port rail", ((-28.45, -13.47, h), (26.24, -13.47, h))
        yield "crosswalk", ((-18.66, -4., h), (-18.66, 4., h))
        yield "bridge front", ((16.71, -4.46, u), (16.71, 4.46, u))

    def walk(self):
        for i, stair in enumerate(ship.STAIRS):
            b = self.boxes[np.asarray(self.roles) == stair.role]
            assert len(b) == stair.count
            treads = np.array(list(stair.treads()))
            actual = b[:, :3].copy()
            actual[:, 2] += 0.5*b[:, 5]
            assert np.allclose(treads, actual)
            assert ship.RISE <= 0.39 and ship.RISE / ship.RUN <= 0.45
            assert np.min(b[:, 4]) >= 2.25
        for name, path in self.paths():
            for a, b in pairwise(path):
                for shift in (-0.52, 0., 0.52):
                    self.solve(name, a, b, shift)
                    if a[2] > -0.80:
                        self.solve(name, b, a, shift)
        for p in self.data["loot"]:
            self.stand(p, 0.50)

    def berths(self):
        h = ship.DECK
        for key, width, length, tall, out in (("kite", 5.06, 4.28, 27., 5.26),
                                                ("ray", 1.99, 2.95, 3.46, 2.45)):
            x, y, z, yaw = self.data["berths"][key]
            assert yaw == 180. and z == h
            self.stand((x, y, z))
            for s in ship.SIDES:
                self.stand((x, y+out*s, z))
            self.passage(key, (x-length, y-width, z+0.06), (x+length, y+width, z+tall))
            for a, b, q in self.data["loot"]:
                assert abs(a-x) > length+0.51 or abs(b-y) > width+0.51 or abs(z-q) > tall
        y = self.data["berths"]["ray"][1]
        self.passage("aft launch", (-48., y-2.21, h+0.09), (-27.81, y+2.21, h+3.46))
        self.passage("stern drop", (-65., y-2.21, -1.32), (-48.01, y+2.21, h+4.))
        self.passage("tunnel", (-60., -2.35, -1.25), (65., 2.35, 3.40))
        self.passage("through hangar", (-18.60, -3.30, h+0.09), (36.53, 3.30, h+3.66))

    def connected(self, floor):
        """Flood the deck around both parked vehicles to test pickup access."""
        xs = np.arange(-52., 53., 0.14)
        ys = np.arange(-19.1, 19.1, 0.14)
        stand = np.zeros((len(xs), len(ys)), bool)
        blocked = np.zeros_like(stand)
        obstacles = self.boxes.tolist()
        for key, size in (("kite", (8.12, 9.73, 3.10)), ("ray", (5.30, 3.31, 2.51))):
            x, y, z, yaw = self.data["berths"][key]
            obstacles.append([x, y, z+size[2]*0.5, *size, yaw])
        for row in np.array(obstacles):
            top, base = row[2]+row[5]*0.5, row[2]-row[5]*0.5
            support = abs(top-floor) < 0.003
            if not support and (top < floor+0.39 or base > floor+1.80):
                continue
            length = np.hypot(*row[3:5])*0.5 + 0.40
            x0, x1 = np.searchsorted(xs, row[0]+np.array([-length, length]))
            y0, y1 = np.searchsorted(ys, row[1]+np.array([-length, length]))
            grid = np.stack(np.meshgrid(xs[x0:x1], ys[y0:y1], indexing="ij"), axis=2)
            dist = np.abs(project(row, grid)) - 0.5*row[3:5]
            if support:
                stand[x0:x1, y0:y1] |= dist.max(axis=2) < 0.001
            else:
                blocked[x0:x1, y0:y1] |= np.linalg.norm(np.maximum(dist, 0.), axis=2) < 0.347
        labels = ndimage.label(stand & ~blocked)[0]
        main = np.bincount(labels.ravel())[1:].argmax()+1
        for x, y, z in self.data["loot"]:
            if abs(z-floor) < 0.001:
                cell = labels[np.argmin(abs(xs-x)), np.argmin(abs(ys-y))]
                assert cell == main, ("inaccessible drop", x, y, z, cell)
        return np.count_nonzero(labels == main)*0.14**2


def check(record):
    boat = Survey(record)
    boat.walk()
    boat.berths()
    d, u = (boat.connected(h) for h in (ship.DECK, ship.UPPER))
    print(f"{len(boat.boxes)} hull and deck boxes. {len(record['loot'])} supported, reachable pickups.")
    print(f"{boat.samples:,} path samples across 1.72 m lanes. Both boarding, upper and return paths pass.")
    print(f"Connected area with both berths occupied {d:.1f} m² main and {u:.1f} m² upper. Both launches clear.")


if __name__ == "__main__":
    check(read("--preview" in sys.argv))
