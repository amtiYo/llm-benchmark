"""Audit fixed HELIOS attachments with Blender's BVH, on the exported triangles."""

from collections import defaultdict
from pathlib import Path
import sys
import numpy as np
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import helios_stage as stage
from check import mesh


def scan(level, tolerance):
    points, faces, offset = [], [], 0
    for name in stage.STATIC:
        v,f = mesh(stage.asset(name, level))
        points.append(v)
        faces.append(f+offset)
        offset += len(v)
    xyz, inverse = np.unique(np.concatenate(points),axis=0,return_inverse=True)
    triangles = inverse.reshape(-1)[np.concatenate(faces)]
    pts = xyz.tolist()
    tree = BVHTree.FromPolygons(pts,triangles.tolist(),all_triangles=True)
    parent = list(range(len(xyz)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def join(a,b):
        x,y = root(a),root(b)
        if x != y:
            parent[y] = x

    heads = triangles[:,0].tolist()
    for a,b,c in triangles.tolist():
        join(a,b)
        join(a,c)
    for i,j in tree.overlap(tree):
        if i < j:
            join(heads[i],heads[j])
    # Intersections cover joined structural members. Additional paint,
    # bolts and moulding can lie on closely spaced parallel planes.
    for i,p in enumerate(pts):
        for point, normal, face, distance in tree.find_nearest_range(p,tolerance):
            join(i,heads[face])

    groups = defaultdict(list)
    for j,key in enumerate(heads):
        groups[root(key)].append(j)
    geom = xyz[triangles]
    areas = np.linalg.norm(np.cross(geom[:,1]-geom[:,0],geom[:,2]-geom[:,0]),axis=1)*0.5
    near = sorted(((float(areas[ids].sum()),k) for k,ids in groups.items()),reverse=True)
    print(f"HELIOS LOD{level} main surface {near[0][0]:.1f} m², "
          f"{len(near)-1} unjoined groups, {sum(x for x,k in near[1:]):.3f} m².")
    for a,k in near[1:49]:
        g = geom[groups[k]]
        p,q = g.min(axis=(0,1)),g.max(axis=(0,1))
        if a > 0.012 or np.max(q-p)>0.21:
            print(f"  {a:.3f} m² on {len(g):4d} tris at {((p+q)*0.5).round(3)}, size {(q-p).round(3)}")
    assert len(near) == 1, (level, "detached groups", len(near)-1)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--")+1:]
    levels = [int(s) for s in args if s.isdigit()]
    for level in levels or range(4):
        scan(level,0.029 if level < 2 else 0.077)
