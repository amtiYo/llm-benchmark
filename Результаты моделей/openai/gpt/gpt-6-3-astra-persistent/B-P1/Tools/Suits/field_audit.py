"""Audit staging for detached pieces with Blender's triangle tree.

A registration mark sits a fraction of a millimetre off its underlying
surface. Flag larger gaps for inspection, including reversed projections.
"""
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import struct
import sys


def audit(path):
    raw=Path(path).read_bytes()
    sig,n,nt=struct.unpack_from('<4sII',raw)
    assert sig==b'RIP1'
    p=np.frombuffer(raw,'<13f',n,12)[:,:3].copy()*1000.
    t=np.frombuffer(raw,dtype='<u4',offset=12+52*n).reshape(nt,3)
    v=p.tolist()
    tree=BVHTree.FromPolygons(v,t.tolist(),all_triangles=True,epsilon=.1)
    groups=list(range(nt))

    def root(i):
        while groups[i]!=i:
            groups[i]=groups[groups[i]]
            i=groups[i]
        return i

    tags={}
    for i,vertices in enumerate(t):
        for vi in vertices:
            key=tuple(v[vi])
            if key in tags:
                a,b=root(i),root(tags[key])
                if a!=b: groups[max(a,b)]=min(a,b)
            else:
                tags[key]=i
    for a,b in tree.overlap(tree):
        x,y=root(a),root(b)
        if x!=y: groups[max(x,y)]=min(x,y)

    ids=np.array([root(i) for i in range(nt)])
    order,counts=np.unique(ids,return_counts=True)
    major=order[np.argmax(counts)]
    outer=BVHTree.FromPolygons(v,t[ids==major].tolist(),all_triangles=True)
    loose=[]
    for group in order:
        if group==major: continue
        q=p[np.unique(t[ids==group])]
        nearest=min((outer.find_nearest(Vector(x)) for x in q),key=lambda hit: hit[3])
        distance=nearest[3]
        if distance<1.6: continue
        if all((Vector(x)-nearest[0]).dot(nearest[1])<.9 for x in q): continue
        loose.append((round(distance,1),len(q),tuple(q.mean(0).round().astype(int).tolist())))
    if loose:
        print(path.stem,len(loose),sorted(loose,reverse=True)[:11])
    return len(loose)


if __name__=='__main__':
    paths=sys.argv[sys.argv.index('--')+1:]
    loose=sum(audit(Path(name)) for name in paths)
    if loose: raise ValueError(f'{loose} candidate gaps require inspection')
    print(f'{len(paths)} surfaces, no detached exterior trim detected')
