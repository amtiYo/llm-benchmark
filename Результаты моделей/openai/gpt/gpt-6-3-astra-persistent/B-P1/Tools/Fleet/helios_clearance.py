"""Cross-check rendered triangle clearances against the HELIOS game manifest.

The checks operate directly on RIP1. No Blender, editor or game is required.
"""

from collections import defaultdict
from itertools import pairwise
from math import floor
from pathlib import Path
import sys
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from check import clip_z, intersects_disk, mesh
import helios_layout as ship
import helios_stage as stage
from helios_nav import Survey, read


def fixed_triangles(level):
    chunks = []
    for key in stage.STATIC:
        v, f = mesh(stage.asset(key, level))
        chunks.append(v[f].astype(float))
    return np.concatenate(chunks)


def paths(record):
    """Reuse the actual foot heights from the manifest step solver."""
    nav = Survey(record)
    unique = {}
    for name, run in nav.paths():
        for start, end in pairwise(run):
            routes = [(start, end)]
            if start[2] > -0.8:
                routes.append((end, start))
            for a, b in routes:
                for side in (-0.52, 0., 0.52):
                    for p in nav.solve(name, a, b, side):
                        key = tuple(p.round(6))
                        if key not in unique:
                            unique[key] = (name, p, 0.343)
    for i, p in enumerate(nav.data["loot"]):
        unique[tuple(p)] = ("loot"+str(i), np.array(p), 0.50)
    for kind, step in (("kite",5.26),("ray",2.45)):
        x, y, z, _ = nav.data["berths"][kind]
        for s in ship.SIDES:
            p = (x,y+s*step,z)
            unique[p] = (kind+" exit",np.asarray(p),0.38)
    return list(unique.values())


def clip_plane(poly, i, limit, sign):
    if not poly:
        return []
    out = []
    prev = poly[-1]
    a = (prev[i]-limit)*sign
    for p in poly:
        b = (p[i]-limit)*sign
        if (b >= 0.) != (a >= 0.):
            out.append(prev + (p-prev)*a/(a-b))
        if b >= 0.:
            out.append(p)
        prev, a = p, b
    return out


class Clearances:
    def __init__(self, level):
        tri = self.tri = fixed_triangles(level)
        self.lo, self.hi = tri.min(axis=1), tri.max(axis=1)
        self.level = level
        self.tiles = {}
        # Expand by the largest witness radius. A query visits only one
        # small tile, even near a stair joining two landings.
        cells = defaultdict(list)
        bounds = np.floor(np.column_stack((self.lo[:,:2]-0.51,self.hi[:,:2]+0.51))).astype(int)
        for i, (x0,y0,x1,y1) in enumerate(bounds.tolist()):
            for x in range(x0, x1+1):
                for y in range(y0, y1+1):
                    cells[x,y].append(i)
        for xy, indices in cells.items():
            idx = np.array(indices, dtype=int)
            self.tiles[xy] = (idx, self.lo[idx], self.hi[idx])

    def near(self, p, radius, bottom, top):
        cell = self.tiles.get((floor(p[0]),floor(p[1])))
        if not cell:
            return []
        idx, lo, hi = cell
        keep = (lo[:,2] <= top) & (hi[:,2] >= bottom)
        keep &= (lo[:,0] <= p[0]+radius) & (hi[:,0] >= p[0]-radius)
        keep &= (lo[:,1] <= p[1]+radius) & (hi[:,1] >= p[1]-radius)
        return idx[keep]

    def broad(self, low, high):
        return np.flatnonzero(np.all(self.lo <= high, axis=1) & np.all(self.hi >= low, axis=1))

    def disc(self, p, radius, bottom, top):
        if radius < 0.51:
            candidates = self.near(p,radius,bottom,top)
        else:
            candidates = self.broad((p[0]-radius,p[1]-radius,bottom), (p[0]+radius,p[1]+radius,top))
        for i in candidates:
            tri = self.tri[i] - (p[0],p[1],0.)
            poly = clip_z(clip_z(list(tri), bottom, 1), top, -1)
            if poly and intersects_disk(poly, radius):
                return self.tri[i].round(5)
        return None

    def passage(self, title, low, high):
        for i in self.broad(low, high):
            poly = list(self.tri[i])
            for k in range(3):
                poly = clip_plane(clip_plane(poly,k,low[k],1),k,high[k],-1)
                if not poly:
                    break
            assert not poly, (self.level, title, self.tri[i].round(4))

    def walk(self, visits):
        issues = {}
        for label, p, radius in visits:
            z = p[2]
            hit = self.disc(p, radius, z+0.391, z+1.79)
            if hit is not None and label not in issues:
                issues[label] = (p.round(4), hit)
        assert not issues, (self.level, "visual intrusion", issues)

    def supports(self, record):
        # Occupancy points at the centre of each step, the stair margins,
        # all drops and both terminal landings need actual floor surfaces.
        points = list(record["loot"]) + [q for route in record["access"] for q in route]
        for run in ship.STAIRS:
            for x, y, z in run.treads():
                for offset in (-0.611, 0., 0.611):
                    points.append((x, y+offset, z))
        for kind in ("kite","ray"):
            points.append(record["berths"][kind][:3])
        # Far models use one stringer with a slope matching the stairs.
        tolerance = 0.013 if self.level < 2 else 0.093
        for p in points:
            floor_hit = self.disc(p, 0.024, p[2]-tolerance, p[2]+tolerance)
            assert floor_hit is not None, (self.level, "no visible footing", p)
        return len(points)

    def vehicles(self):
        for berth, half_length, half_width, head in (
                (ship.FLIGHT,4.28,5.06,27.),(ship.LAUNCH,2.95,1.99,3.46)):
            x, y, z, a = berth
            self.passage("berth", (x-half_length, y-half_width, z+0.09),
                         (x+half_length, y+half_width, z+head))
        h,y = ship.DECK,ship.LAUNCH[1]
        self.passage("ray", (-48., y-2.21, h+0.09), (-27.81, y+2.21, h+3.46))
        self.passage("drop", (-65., y-2.21, -1.32), (-48.08, y+2.21, h+4.))
        self.passage("tunnel", (-60., -2.35, -1.25), (65., 2.35, 3.40))
        self.passage("hangar", (-18.60,-3.30,h+0.09),(36.53,3.30,h+3.66))

    def motion(self):
        radar = mesh(stage.asset("helios_radar", self.level))[0]
        for anchor, size in ((ship.MAIN_RADAR,1.),(ship.AFT_RADAR,0.747)):
            r = np.linalg.norm(radar[:,:2], axis=1).max()*size
            h = radar[:,2].max()*size
            assert self.disc(anchor, r+0.035, anchor[2]+0.002, anchor[2]+h+0.016) is None
            assert self.disc(anchor, 0.25, anchor[2]-0.009, anchor[2]+0.002) is not None
        if self.level < 2:
            light = mesh("helios_guide")[0]
            assert light[:,2].max()+ship.GUIDE[2]-0.094 < ship.DECK
            assert light[:,2].max()+ship.GUIDE[2] < ship.DECK+0.09
            for i in range(5):
                for s in ship.SIDES:
                    x, y, z = ship.GUIDE
                    p = (x+i*ship.SPACING,y+s*ship.BEAM,z)
                    assert self.disc(p,0.041,z-0.007,z+0.001) is not None
                    assert self.disc(p,0.251,z+0.003,z+0.041) is None
            echo = mesh("helios_echo")[0]
            radius = np.linalg.norm(echo[:,:2],axis=1).max()
            z = ship.SONAR[2]
            assert self.disc(ship.SONAR,radius,z-0.0007,z+0.006) is None
            assert self.disc(ship.SONAR,0.15,z-0.008,z-0.0009) is not None
        for anchor in ship.MAST_LIGHTS:
            assert self.disc(anchor,0.191,anchor[2]+0.001,anchor[2]+0.229) is None


def verify(record):
    visits = paths(record)
    for level in range(4):
        boat = Clearances(level)
        boat.vehicles()
        boat.motion()
        count = boat.supports(record)
        boat.walk(visits)
        print(f"HELIOS LOD{level} passed {len(visits):,} unique contact probes and {count} "
              "floor tests. All light sockets, radar sweeps and vehicle passages clear.",flush=True)


if __name__ == "__main__":
    verify(read("--preview" in sys.argv))
