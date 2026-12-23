"""Centimetre-scale hard-surface mesh tools for the Breakwater motor pool.
All surfaces are authored here in forward +X, starboard +Y, up +Z.
"""
from __future__ import annotations
from contextlib import contextmanager
from dataclasses import dataclass, replace
from math import *
from pathlib import Path
import struct, itertools, random, os, subprocess
from sheet import REGIONS, SIZE
HERE=Path(__file__).parent.resolve()
DEST=HERE.parent.parent/'Content'/'Models'
WORK=HERE/'.cache'
WORK.mkdir(exist_ok=True)
os.environ['TMPDIR']=str(WORK)
class V(tuple):
    __slots__=()
    def __new__(cls,x=0.,y=0.,z=0.):
        if isinstance(x,tuple) or isinstance(x,list): return tuple.__new__(cls,x)
        return tuple.__new__(cls,(x,y,z))
    def __add__(a,b): return V(a[0]+b[0],a[1]+b[1],a[2]+b[2])
    def __sub__(a,b): return V(a[0]-b[0],a[1]-b[1],a[2]-b[2])
    def __neg__(a): return V(-a[0],-a[1],-a[2])
    def __mul__(a,t): return V(a[0]*t,a[1]*t,a[2]*t)
    __rmul__=__mul__
    def __truediv__(a,t): return a*(1./t)
    def dot(a,b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
    def cross(a,b): return V(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
    def length(a): return sqrt(a.dot(a))
    def unit(a): return a/max(1e-10,a.length())
    def orth(a): return (Z if abs(a[2])<0.92 else X).cross(a).unit()
    @property
    def x(a): return a[0]
    @property
    def y(a): return a[1]
    @property
    def z(a): return a[2]
O=V()
X,Y,Z=V(1,0,0),V(0,1,0),V(0,0,1)
AX=(X,Y,Z)
S=(-1,1)
corners=((-1,-1),(1,-1),(1,1),(-1,1))
def mix(a,b,t): return a+(b-a)*t
def sat(x): return max(0.,min(x,1.))
def cosd(x): return cos(radians(x))
def sind(x): return sin(radians(x))
def rot(v,axis,degrees):
    q=V(axis).unit()
    return v*cosd(degrees)+q.cross(v)*sind(degrees)+q*(q.dot(v)*(1-cosd(degrees)))
def local_frame(forward,up=Z):
    f=V(forward).unit()
    r=V(up).cross(f).unit()
    if r.length()<.1: r=f.orth()
    return f,r,f.cross(r)
def run(seq):
    return [(v,seq[(i+1)%len(seq)]) for i,v in enumerate(seq)]
def rnd(a=0,b=1):return random.uniform(a,b)

@dataclass(frozen=True)
class Mat:
    rgb: tuple
    rough: float=.64
    metal: float=.06
    glow: float=0
    detail: float=.75
    tex: str='white'
    mapping: object=None
    def __mul__(self, value):
        return replace(self,rgb=tuple(c*value for c in self.rgb))
    __rmul__=__mul__
    def uv(self,tex): return replace(self,tex=tex)
    def m(self,**kwargs): return replace(self,**kwargs)
def paint(c,r=.6,m=.08,g=0.,d=.75,t='white'):
    if isinstance(c,str):c=tuple(bytes.fromhex(c.removeprefix('#')))
    if isinstance(c,int):c=(c,)*3
    return Mat(c,r,m,g,d,t)
WHITE=paint(255,.57,0,0,.25)
BLACK=paint('161a1b',.76,0)
RUBBER=paint('242627',.72,0)
STEEL=paint('8f938e',.38,.73)
DARK=paint('363d3e',.47,.45)
BRIGHT=paint('c8c9c4',.29,.88)
CABLE=paint('292d31',.5)
BRASS=paint('ab874b',.45,.65)
CHALK=paint('d9d4bb',.59,0)
RED=paint('a53823',.52,.1)
AMBER=paint('efaf3b',.54,.08)
GLASS=paint('122a35',.14,.55,.03,.05)
GLOW=paint('fff1d2',.37,0,9,.05)
GREEN=paint('66ffaa',.4,0,5,.05)
class Matrix:
    def __init__(self,pos=O,a=X,b=Y,c=Z):self.o,self.x,self.y,self.z=map(V,(pos,a,b,c))
    def vec(self,v):return self.x*v[0]+self.y*v[1]+self.z*v[2]
    def point(self,p):return self.o+self.vec(p)
    def append(self,m):return Matrix(self.point(m.o),self.vec(m.x),self.vec(m.y),self.vec(m.z))

class Model:
    def __init__(self,name):
        self.name=name
        self.v=[];self.i=[];self.unique={}
        self.mat=Matrix()
    def index(self,p,n,mat,uv,tone):
        p=self.mat.point(p)
        n=self.mat.vec(n).unit()
        if mat.mapping is not None:uv=mat.mapping(p,n)
        l,t,r,b=REGIONS[mat.tex]
        u=(l+(r-l)*uv[0])/SIZE
        v=(t+(b-t)*uv[1])/SIZE
        clr=tuple(min(255,max(0,int(c*tone+.5))) for c in mat.rgb)
        key=struct.pack('<3f3f2f4B4f',*p,*n,u,v,*clr,255,mat.rough,mat.metal,mat.glow,mat.detail)
        num=self.unique.get(key)
        if num is None:
            num=len(self.v);self.v.append(key);self.unique[key]=num
        return num
    def face(self,ps,mat,n=None,uv=None,tone=None):
        ps=[V(p) for p in ps]
        if n is None:
            n=(ps[1]-ps[0]).cross(ps[-1]-ps[0]).unit()
            if n.length()<.1:return
        if not isinstance(n[0],tuple): n=[n]*len(ps)
        if uv is None:uv=[(.5,.5)]*len(ps)
        if tone is None:tone=[1.]*len(ps)
        if not isinstance(tone,(list,tuple)):tone=[tone]*len(ps)
        idx=[self.index(p,nn,mat,uvv,tt) for p,nn,uvv,tt in zip(ps,n,uv,tone)]
        for i in range(1,len(idx)-1):
            area=(ps[i]-ps[0]).cross(ps[i+1]-ps[0])
            if area.dot(area)<1e-10:continue
            # Importer handles both orders. Author clockwise when seen from outside.
            self.i.extend([idx[0],idx[i+1],idx[i]] if area.dot(n[0])*self.mat.x.cross(self.mat.y).dot(self.mat.z)>0 else [idx[0],idx[i],idx[i+1]])
    def save(self,path):
        with open(path,'wb') as f:
            f.write(struct.pack('<4sII',b'BWM1',len(self.v),len(self.i)))
            f.writelines(self.v)
            f.write(struct.pack('<%dI'%len(self.i),*self.i))
        print(f'{self.name:22} {len(self.i)//3:7d} triangles {len(self.v):7d} vertices',flush=True)
M=None
def begin(name,seed=12):
    global M
    M=Model('Mot'+name)
    random.seed(seed)
    return M

def tracer():
    exe=WORK/'inspect'
    src=HERE/'inspect.cpp'
    if not exe.exists() or src.stat().st_mtime>exe.stat().st_mtime:
        subprocess.run(['clang++','-std=c++17','-O3','-mcpu=native',str(src),'-o',str(exe)],check=True)
    return str(exe)
def save(samples=28,range_cm=38.,strength=.47):
    tmp=WORK/(M.name+'.raw.bwm')
    M.save(tmp)
    final=DEST/(M.name+'.bwm')
    stage=WORK/(M.name+'.ao.bwm')
    if samples>0 and 'NOAO' not in os.environ:
        subprocess.run([tracer(),'ao',str(tmp),str(stage),str(samples),str(range_cm),str(strength)],check=True)
    else:stage.write_bytes(tmp.read_bytes())
    stage.replace(final)
    return final
@contextmanager
def frame(c=O,axis=None,angle=0,axes=None):
    prev=M.mat
    if axes is None:
        axes=AX if axis is None else tuple(rot(v,axis,angle) for v in AX)
    M.mat=prev.append(Matrix(c,*axes))
    try:yield
    finally:M.mat=prev
def face(*a,**kw):M.face(*a,**kw)
UV=((0,1),(1,1),(1,0),(0,0))
def quad(a,b,c,d,mat,n=None,uv=UV,tone=None):
    face((a,b,c,d),mat,n,uv,tone)
def panel(c,right,up,mat,n=None,uv=UV,tone=None):
    c=V(c);u=V(right)*.5;v=V(up)*.5
    quad(c-u-v,c+u-v,c+u+v,c-u+v,mat,n or u.cross(v).unit(),uv,tone)
def label(c,right,up,tex,mat=WHITE,n=None,offset=.13):
    # Right and up are handed as seen by a UE camera.
    n=V(n).unit() if n is not None else V(up).cross(V(right)).unit()
    if M.mat.x.cross(M.mat.y).dot(M.mat.z)<0:right=-V(right)
    panel(V(c)+n*offset,right,up,mat.uv(tex),n)
def box(c,d,mat,b=0.,*,edge=1.09,omit=(),tone=1):
    c=V(c);h=V(d)*.5
    b=max(0.,min(b,min(h)*.97))
    q=h-V(b,b,b)
    for i in range(3):
        j=(i+1)%3;k=(i+2)%3
        for sign in S:
            if sign*(i+1) in omit:continue
            n=AX[i]*sign
            panel(c+n*h[i],AX[j]*(q[j]*2),AX[k]*(q[k]*2),mat,n,tone=tone)
    if not b:return
    ed=mat*edge
    for i in range(3):
        j=(i+1)%3;k=(i+2)%3
        x=AX[i]*q[i]
        for s,t in corners:
            n=AX[j]*s;r=AX[k]*t
            p=c+n*q[j]+r*q[k]
            a=p+n*b;d=p+r*b
            quad(a-x,a+x,d+x,d-x,ed,(n+r).unit())
    for i,j,k in itertools.product(S,repeat=3):
        p=c+V(q.x*i,q.y*j,q.z*k)
        face([p+X*b*i,p+Y*b*j,p+Z*b*k],ed,V(i,j,k).unit())
def bar(a,b,width,height,mat,bev=0,up=Z):
    a=V(a);b=V(b)
    with frame((a+b)*.5,axes=local_frame(b-a,up)):
        box(O,((b-a).length(),width,height),mat,bev)
def prism(path,delta,mat,ends=True,smoothed=False):
    a=[V(p) for p in path];d=V(delta);b=[p+d for p in a]
    center=sum(a,O)/len(a)
    for i in range(len(a)):
        j=(i+1)%len(a)
        n=(a[j]-a[i]).cross(d).unit()
        if n.dot(a[i]-center)<0:n=-n
        quad(a[i],a[j],b[j],b[i],mat,n)
    if ends:
        face(a,mat,-d.unit());face(b,mat,d.unit())
def rings(axis,n,phase=0,ref=None):
    u=V(ref).unit() if ref is not None else axis.orth()
    v=axis.cross(u)
    return [u*cosd(phase+360*i/n)+v*sind(phase+360*i/n) for i in range(n)]
def cylinder(a,b,r,mat,n=10,r2=None,cap=True,flat=False,phase=0,bv=0):
    a,b=V(a),V(b);axis=(b-a).unit()
    length=(b-a).length()
    if length<1.e-6:return
    if r2 is None:r2=r
    if bv:
        bevel=min(bv,r*.97,r2*.97,length*.48)
        lathe(a,axis,[(0,r-bevel),(bevel,r),(length-bevel,r2),(length,r2-bevel)],mat,n,cap,flat,phase)
        return
    vec=rings(axis,n,phase)
    vs=[a+u*r for u in vec];ws=[b+u*r2 for u in vec]
    ns=[(u+axis*((r-r2)/length)).unit() for u in vec]
    for i in range(n):
        j=(i+1)%n
        nn=(ns[i]+ns[j]).unit() if flat else (ns[i],ns[j],ns[j],ns[i])
        quad(vs[i],vs[j],ws[j],ws[i],mat,nn,((i/n,1),((i+1)/n,1),((i+1)/n,0),(i/n,0)))
    if cap:
        face(vs,mat,-axis);face(ws,mat,axis)
def lathe(pos,axis,profile,mat,n=16,cap=True,flat=False,phase=0,ref=None):
    axis=V(axis).unit();pos=V(pos)
    vec=rings(axis,n,phase,ref)
    vs=[]
    for z,r,*_ in profile:vs.append([pos+axis*z+u*r for u in vec])
    for h in range(len(profile)-1):
        a,b=vs[h:h+2]
        dz=profile[h+1][0]-profile[h][0];dr=profile[h][1]-profile[h+1][1]
        ns=[(u*dz+axis*dr).unit() for u in vec]
        m=profile[h][2] if len(profile[h])>2 else mat
        if m is None:continue
        for i in range(n):
            j=(i+1)%n
            nn=(ns[i]+ns[j]).unit() if flat else (ns[i],ns[j],ns[j],ns[i])
            quad(a[i],a[j],b[j],b[i],m,nn,((i/n,1),((i+1)/n,1),((i+1)/n,0),(i/n,0)))
    if cap:
        face(vs[0],mat,-axis);face(vs[-1],mat,axis)
def ring(pos,axis,r,inside,depth,mat,n=16):
    z=depth*.5
    lathe(pos,axis,[(-z,inside),(-z,r),(z,r),(z,inside),(-z,inside)],mat,n,False)
def pipe(path,r,mat,n=7,caps=False,loop=False):
    ps=[V(p) for p in path]
    axes=[(ps[i+1]-ps[i]).unit() for i in range(len(ps)-1)]
    end=(ps[0]-ps[-1]).unit()
    axes=([end] if loop else axes[:1])+axes+([end] if loop else axes[-1:])
    vs=[];ns=[];h=None
    for i,p in enumerate(ps):
        axis=(axes[i]+axes[i+1]).unit()
        if h is None:h=axis.orth()
        else:h=(h-axis*h.dot(axis)).unit() if abs(h.dot(axis))<.995 else axis.orth()
        vec=rings(axis,n,0,h)
        vs.append([p+u*r for u in vec])
        ns.append(vec)
    for j in range(len(ps)-(0 if loop else 1)):
        k=(j+1)%len(ps)
        for i in range(n):
            m=(i+1)%n
            quad(vs[j][i],vs[j][m],vs[k][m],vs[k][i],mat,(ns[j][i],ns[j][m],ns[k][m],ns[k][i]))
    if caps and not loop:face(vs[0],mat,-axes[0]);face(vs[-1],mat,axes[-1])
def torus(c,axis,r,wire,mat,n=18,m=6,ref=None):
    c=V(c)
    pipe([c+u*r for u in rings(V(axis).unit(),n,ref=ref)],wire,mat,m,loop=True)
def ellipse(c,ru,rv,mat,n=12,normal=None):
    c,u,v=V(c),V(ru),V(rv)
    face([c+u*cos(2*pi*i/n)+v*sin(2*pi*i/n) for i in range(n)],mat,normal or u.cross(v).unit())
def sphere(c,s,mat,n=16,m=9):
    c,s=V(c),V(s)
    vv=[];nn=[]
    for i in range(m+1):
        p=i*pi/m-pi/2
        vec=[V(cos(p)*cos(t*tau/n),cos(p)*sin(t*tau/n),sin(p)) for t in range(n)]
        vv.append([c+V(*[a*b for a,b in zip(u,s)]) for u in vec])
        nn.append([V(*[a/b for a,b in zip(u,s)]).unit() for u in vec])
    for i in range(m):
        for j in range(n):
            k=(j+1)%n
            quad(vv[i][j],vv[i][k],vv[i+1][k],vv[i+1][j],mat,(nn[i][j],nn[i][k],nn[i+1][k],nn[i+1][j]))
def skin(sections,mat,smooth=True,closed=True,caps=True,normals=None,tones=None):
    # Cross sections should have consistent perimeter indexing. Orient outward radially.
    rows=[[V(v) for v in row] for row in sections]
    nr=len(rows);np=len(rows[0]);center=[sum(row,O)/np for row in rows]
    if normals is None:
        normals=[]
        for i,row in enumerate(rows):
            ns=[]
            for j,p in enumerate(row):
                dlong=rows[min(i+1,nr-1)][j]-rows[max(i-1,0)][j]
                dperp=row[(j+1)%np if closed else min(j+1,np-1)]-row[j-1 if closed else max(j-1,0)]
                n=dperp.cross(dlong).unit()
                if n.dot(p-center[i])<0:n=-n
                ns.append(n)
            normals.append(ns)
    for i in range(nr-1):
        for j in range(np if closed else np-1):
            k=(j+1)%np
            ps=[rows[i][j],rows[i][k],rows[i+1][k],rows[i+1][j]]
            ns=[normals[i][j],normals[i][k],normals[i+1][k],normals[i+1][j]]
            if not smooth:
                n=(ps[2]-ps[0]).cross(ps[-1]-ps[1]).unit()
                if n.dot(sum(ps,O)*.25-(center[i]+center[i+1])*.5)<0:n=-n
                ns=n
            m=mat(i,j) if callable(mat) else mat
            if m:
                tone=None if tones is None else (tones[i][j],tones[i][k],tones[i+1][k],tones[i+1][j])
                face(ps,m,ns,UV,tone)
    if caps:
        face(rows[0],mat(0,0) if callable(mat) else mat,(center[0]-center[1]).unit())
        face(rows[-1],mat(nr-2,0) if callable(mat) else mat,(center[-1]-center[-2]).unit())
def rounded(w,h,r,N=3):
    return [(sx*(w*.5-r)+r*cosd(i*90+j*90/N),sy*(h*.5-r)+r*sind(i*90+j*90/N)) for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))) for j in range(N+1)]
def bolt(c,n,rad=1,mat=BRIGHT,sides=6):
    n=V(n).unit();c=V(c)
    cylinder(c-n*.05,c+n*rad*.55,rad,mat,sides,cap=True,flat=True)
def stamp(c,n,rad,mat,nseg=8):
    n=V(n).unit();c=V(c)
    face([c+u*rad for u in rings(n,nseg)],mat,n)
