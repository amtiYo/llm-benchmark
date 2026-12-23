"""Small mesh construction library for vegetation and architectural parts.
Uses the same on-disk interchange format as the view models."""
import math,struct,random
import numpy as np
from pathlib import Path
from math import sin,cos,tau,pi,sqrt
root=Path(__file__).resolve().parents[2]
models=root/'Content/Models'
art=root/'Art/World'
lod=art/'LOD'
V=lambda x,y,z:np.array((x,y,z),float)
X=V(1,0,0);Y=V(0,1,0);Z=V(0,0,1);O=V(0,0,0)
def vec(a): return np.asarray(a,dtype='float64')
def unit(a):
    s=np.linalg.norm(a)
    return a/s if s>1e-10 else Z
def tint(color,k):
    return tuple(min(255,max(0,int(u*k))) for u in color)
def horizontal(a):return V(cos(a),sin(a),0)
def basis(axis):
    n=unit(axis)
    t=unit(np.cross(Z if abs(n[2])<.88 else Y,n))
    return t,np.cross(n,t)
def same(q,n):
    if np.ndim(q)<2: return [q]*n
    return q
def rotz(a):
    return np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1.]])
def rotx(a):
    return np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
def roty(a):
    return np.array([[cos(a),0,sin(a)],[0,1.,0],[-sin(a),0,cos(a)]])
record=struct.Struct('<8f4B4f')
class Mesh:
    def __init__(self):
        self.v=[]
        self.ids=[]
    def vertex(self,p,n,uv,c=(255,255,255),f=(.8,0,0,.7)):
        k=len(self.v)
        self.v.append((p,n,uv,c,f))
        return k
    def face(self,points,c=(255,255,255),f=(.8,0,0,.7),uv=None,n=None,tiling=256):
        points=vec(points)
        count=len(points)
        if n is None:n=unit(np.cross(points[1]-points[0],points[2]-points[0]))
        if uv is None:
            u=unit(points[1]-points[0]); v=np.cross(n,u)
            uv=[(p@u/tiling,-p@v/tiling) for p in points]
        colors=same(c,count); norms=same(n,count); finish=same(f,count)
        first=len(self.v)
        for i,p in enumerate(points):self.vertex(p,norms[i],uv[i],colors[i],finish[i])
        for i in range(1,count-1): self.ids.extend([first,first+i,first+i+1])
    def box(self,p,size,c=(255,255,255),f=(.8,0,0,.7),r=None,tiling=256,shade=.92):
        p=vec(p)
        xyz=np.eye(3) if r is None else r.T
        for a,b,d in [(0,1,2),(1,0,2),(2,0,1)]:
            for s in [-1,1]:
                n=xyz[a]*s
                t=xyz[b]*(1 if b==0 else -1)
                v=xyz[d]
                q=p+n*size[a]*.5
                color=tint(c,1 if n[2]>.5 else (shade if n[2]>-.5 else shade**2))
                points=[q+t*k*size[b]/2+v*h*size[d]/2 for k,h in [(-1,-1),(1,-1),(1,1),(-1,1)]]
                uv=[(z@t/tiling,-z@v/tiling) for z in points]
                self.face(points,color,f,uv,n)
    def rod(self,a,b,r,c=(255,255,255),f=(.7,.1,0,.6),sides=9,rt=None,cap=True,tile=240):
        self.tube([a,b],[r,r if rt is None else rt],c,f,sides,cap,tile)
    def tube(self,pts,radii,c,f=(.7,.1,0,.6),sides=9,cap=True,tile=230,rough=0):
        points=vec(pts)
        colors=same(c,len(points))
        finish=same(f,len(points))
        length=0
        ring=[]
        prior=0
        tang=None
        for i,(p,r) in enumerate(zip(points,radii)):
            if i==0: axis=unit(points[1]-p)
            elif i==len(points)-1: axis=unit(p-points[i-1])
            else: axis=unit(unit(p-points[i-1])+unit(points[i+1]-p))
            if i: length+=np.linalg.norm(p-points[i-1])
            if tang is None: tang,bt=basis(axis)
            else:
                bt=unit(np.cross(axis,tang))
                tang=unit(np.cross(bt,axis))
            org=len(self.v)
            ring=[]
            for j in range(sides+1):
                a=tau*j/sides
                n=tang*cos(a)+bt*sin(a)
                q=p+r*(1.+rough*sin(5*a+2)+rough*.52*cos(a*3+length*.02))*n
                ring.append(q)
                self.vertex(q,n,(radii[0]*a/tile,-length/tile),colors[i],finish[i])
                if i and j:
                    v=org+j
                    self.ids.extend([v-1,v,prior+j,v-1,prior+j,prior+j-1])
            prior=org
            if cap and i in (0,len(points)-1):
                self.face(ring[:-1],colors[i],finish[i],n=axis*(1 if i else -1),tiling=tile)
    def append(self,m,center=O,r=None,scale=1):
        base=len(self.v)
        for p,n,uv,c,f in m.v:
            self.vertex((vec(p)*scale if r is None else r@(vec(p)*scale))+center,n if r is None else r@n,uv,c,f)
        self.ids.extend([i+base for i in m.ids])
    def save(self,name,level=0):
        path=(models/(name+'.bwm')) if not level else (lod/(name+'_'+str(level)+'.bwm'))
        data=bytearray(struct.pack('<4sII',b'BWM1',len(self.v),len(self.ids)))
        for p,n,uv,c,f in self.v:
            cc=(*c,255)[:4]
            data+=record.pack(*p,*n,*uv,*cc,*f)
        data+=np.asarray(self.ids,dtype='<u4').tobytes()
        pending=path.with_suffix('.tmp')
        pending.write_bytes(data);pending.replace(path)
        print(path.name,len(self.v),len(self.ids)//3,flush=True)
