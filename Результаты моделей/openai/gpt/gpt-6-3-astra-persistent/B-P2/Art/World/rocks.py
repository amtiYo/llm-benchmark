"""Limestone exposed on the headlands. Subdivide a cube, erode the joints
of a fractured convex hull, then blend the facets within each bedding plane."""
from mesh import *

def rock(index,n):
    r=random.Random(310+index)
    R=r.uniform
    rng=np.random.default_rng(2323+index)
    def randvec(): return unit(rng.standard_normal(3))
    planes=[]
    for s in (-1,1):
        for v in (X,Y,Z): planes.append(unit(v*s+randvec()*.22)*R(.95,1.08))
    planes.extend(randvec()*R(.72,1.02) for _ in range(32))
    planes=np.array(planes)
    joint=V(R(-.18,.25),R(-.26,.21),1)
    cleavage=V(R(.75,1.),R(-.55,.55),R(-.38,.38))
    yslip=R(-.18,.22)
    offset=R(.13,.21)
    ridge=R(-.05,.05)
    warp=R(-1,1)
    freq=R(5,12)
    def shape(ray):
        p=ray/max(planes@ray)
        x,y,z=p
        fissure=min(1.,abs(sin((p@joint)*freq+.13*sin(y*5.)))*8.)-1.
        vein=min(1.,abs(sin((p@cleavage)*6.+.2*cos(y*6.)))*5.)-1.
        bevel=.035*sin(11*x+2*z)*cos(y*7.+5.*z)+.037*cos(x*3.+4*y)*sin(2.6*x+8*z+3.*y)
        bevel+=.018*sin(19*x-7*y+13*z)*cos(14*y+4*z)
        p=p*(1.+bevel+fissure*.055+vein*.08)
        p[0]+=yslip*y+z*ridge
        p[2]+=x*offset+.045*y+.045*warp*sin(4*y)
        shade=.94+min(0,.14*z+.03)+bevel*.85+fissure*.17+vein*.17+.047*sin(x*2.+4*z+8.1*y)
        return p*V(150,105,129)+Z*24,tint((228,239,250),shade)
    points=[];faces=[];mapping={}
    for axis in (X,Y,Z,-X,-Y,-Z):
        u,v=basis(axis)
        def get(i,j):
            ray=axis*n+u*(2*i-n)+v*(2*j-n)
            key=tuple(ray)
            if key not in mapping:
                mapping[key]=len(points)
                points.append(shape(ray))
            return mapping[key]
        for j in range(n):
            for i in range(n):
                a,b,c,d=get(i,j),get(i+1,j),get(i+1,j+1),get(i,j+1)
                if np.linalg.norm(points[a][0]-points[c][0])<np.linalg.norm(points[b][0]-points[d][0]):
                    faces.extend([(a,b,c),(a,c,d)])
                else: faces.extend([(a,b,d),(b,c,d)])
    normals=[]
    avg=np.zeros((len(points),3))
    for f in faces:
        a,b,c=[points[k][0] for k in f]
        norm=unit(np.cross(b-a,c-a))
        normals.append(norm)
        for k in f:avg[k]+=norm
    m=Mesh()
    for normal,f in zip(normals,faces):
        n=[]
        for k in f:
            a=unit(avg[k])
            w=.23+.61*max(0.,a@normal)**6
            n.append(unit(normal*(1.-w)+a*w))
        p=[points[k][0] for k in f]
        c=[points[k][1] for k in f]
        u,v=basis(normal)
        uv=[(q@u/333.,-q@v/333.) for q in p]
        m.face(p,c,uv=uv,n=n)
    return m
for i in range(6):
    for level,n in enumerate([11,4,2]):
        rock(i,n).save('Rock%d'%i,level)
