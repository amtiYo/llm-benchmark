"""Light debris lifted by passing waterspouts. Full metre scale at size 1."""
from pathlib import Path
import math
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import ripmesh

def flag(name,color,other,extent,slices,leaf=False):
    vs,ts=[],[]
    def face(a,b,c,shade):
        normal=np.cross(np.subtract(b,a),np.subtract(c,a))
        normal=normal/np.linalg.norm(normal)
        for side in (-1,1):
            start=len(vs)
            tint=np.minimum(255,np.array(color if side==1 else other)*shade).astype(int)
            for x,y,z in [(a,b,c),(a,c,b)][side<0]:
                vs.append((x,y,z,*(normal*side),x+.5,y+.5,.61,.0,0.,0.,*tint,255))
            ts.append((start,start+1,start+2))
    def row(i):
        u=i/slices
        v=math.sin(math.pi*u)
        curl=math.sin(math.pi*2.35*u-.84)
        half=extent*(.09+.9*(v**.67) if leaf else 1.-u*.27)
        middle=np.array([u-.5,.07*curl,.06*curl+(.02 if leaf else .0)*v])
        return [middle+np.array([.032*math.cos(9.*u+d)*abs(d),half*d,
            abs(d)*(.064*v if leaf else -.037)+.071*curl*d]) for d in (-1,0,1)]
    a=row(0)
    for i in range(slices):
        b=row(i+1)
        for j in range(2):
            shade=(1 if j else .82)*(.83+.17*math.sin(1.38*i+.4))
            face(a[j],b[j],b[j+1],shade)
            face(a[j],b[j+1],a[j+1],shade)
        a=b
    ripmesh.write(name,vs,ts)

flag('vfx_leaf',(92,121,44),(125,141,71),.139,6,True)
flag('vfx_strip',(232,115,41),(222,184,96),.126,6)
flag('vfx_sheet',(240,241,222),(178,178,171),.361,4)
