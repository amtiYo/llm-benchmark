"""Small mesh construction library. Geometry is in Unreal camera axes, cm."""
import math, struct, random
import numpy as np
from pathlib import Path
from typing import NamedTuple
from contextlib import contextmanager
from math import sin,cos,tau,pi,sqrt
from atlas import MAP, CONTENT

O=(0.,0.,0.); X=(1.,0.,0.); Y=(0.,1.,0.); Z=(0.,0.,1.)
NX=(-1.,0.,0.); NY=(0.,-1.,0.); NZ=(0.,0.,-1.)
I=(X,Y,Z)
def add(a,b):return (a[0]+b[0],a[1]+b[1],a[2]+b[2])
def sub(a,b):return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
def mul(a,b):return (a[0]*b,a[1]*b,a[2]*b)
def mad(a,b,c):return (a[0]+b[0]*c,a[1]+b[1]*c,a[2]+b[2]*c)
def lerp(a,b,t):return mad(a,sub(b,a),t)
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def dot(a,b):return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def length(a):return sqrt(dot(a,a))
def unit(a):
    s=length(a)
    return mul(a,1/s) if s>1e-8 else X
def matvec(m,v):
    a,b,c=m;x,y,z=v
    return (a[0]*x+b[0]*y+c[0]*z,a[1]*x+b[1]*y+c[1]*z,a[2]*x+b[2]*y+c[2]*z)
def matmul(m,n):return tuple(matvec(m,v) for v in n)
def basis(axis):return (X,Y,Z) if axis=='x' else (Y,X,Z) if axis=='y' else (Z,X,Y)
def rotation(euler):
    p,y,r=map(math.radians,euler); cp,cy,cr=cos(p),cos(y),cos(r);sp,sy,sr=sin(p),sin(y),sin(r)
    return ((cp*cy,cp*sy,sp),(sr*sp*cy-cr*sy,sr*sp*sy+cr*cy,-sr*cp),(-cr*sp*cy-sr*sy,-cr*sp*sy+sr*cy,cr*cp))
def orient(x,up=Z):
    a=unit(x)
    b=unit(cross(up,a)) if abs(dot(a,up))<.998 else unit(cross(Y,a))
    return a,b,cross(a,b)
def clamp(v,a=0,b=1):return min(b,max(a,v))
def mix(a,b,t):return a+(b-a)*t
def randpos(p):return sin(1.33*p[0]+2.18*p[1]-1.71*p[2]+3.7*sin(4.23*p[1]-3.46*p[2]+.83*p[0]))
def color(rgb):return (rgb,rgb,rgb) if isinstance(rgb,(float,int)) else tuple(rgb)

class M(NamedTuple):
    c:tuple | float
    rough:float=.62
    metal:float=.08
    tile:str='cast'
    detail:float=.63
    wear:float=.22
    glow:float=0.
    def tint(self,scale):return self._replace(c=mul(color(self.c),scale))
    def smooth(self,rough=.4):return self._replace(rough=rough)
    def worn(self,n=.3):return self._replace(wear=n)

WHITE=M(255,.66,.08,None,.19,0)
RUBBER=M((35,36,35),.78,.025,'nylon',.64,.12)
DULL=M((52,53,52),.61,.12,'poly',.66,.14)
BLACK=M((39,40,41),.53,.39,'cast',.72,.24)
DARK=M((27,27,28),.5,.4,'steel',.6,.19)
SLOT=M((16,16,16),.81,.1,'cast',.39,.0)
STEEL=M((78,81,81),.44,.68,'steel',.82,.33)
GUN=M((65,66,66),.48,.5,'cast',.83,.32)
IRON=M((100,99,94),.38,.69,'steel',.79,.27)
EDGE=M((151,150,144),.34,.73,'steel',.7,.26)
WOODLAND=M((92,92,69),.65,.21,'paint',.75,.14)
KHAKI=M((130,116,88),.61,.26,'paint',.7,.19)
TAN=M((158,138,103),.59,.23,'paint',.74,.17)
BROWN=M((100,88,69),.57,.29,'paint',.72,.19)
BRASS=M((182,136,68),.35,.72,'steel',.58,.22)
RED=M((178,51,30),.56,.21,'paint',.46,.14)
LIME=M((227,199,112),.64,.06,'paint',.42,.09)
GRAY=M((177,172,159),.67,.1,'paint',.42,.14)
CYAN=M((137,250,195),.24,.05,None,0,0,2.4)
GLASS=M((18,33,40),.1,.58,None,0,0)
CAMO=M((242,237,226),.91,.0,'camo',.92,.1)
SUEDE=M((143,121,90),.85,.012,'suede',.91,.095)
CORD=M((78,76,61),.81,.03,'cord',.87,.11)
GRIP=M((44,43,38),.8,.02,'grip',.95,.11)
NYLON=M((69,64,52),.82,.01,'nylon',.89,.12)
VTYPE=np.dtype([('p','<3f4'),('n','<3f4'),('uv','<2f4'),('c','u1',4),('props','<4f4')])
assert VTYPE.itemsize==52

class Mesh:
    def __init__(self,name='part',low=False):
        self.name=name;self.low=low;self.pos=O;self.axes=I;self.verts=[];self.cache={};self.tris=[]
    @contextmanager
    def group(self,at=O,rot=O,pivot=O,axes=None):
        p,m=self.pos,self.axes
        a=axes or rotation(rot)
        self.pos=add(p,matvec(m,add(at,sub(pivot,matvec(a,pivot)))))
        self.axes=matmul(m,a)
        try:yield self
        finally:self.pos=p;self.axes=m
    def vertex(self,p,n,uv,m,tint=1.):
        if self.axes is not I:
            p=add(self.pos,matvec(self.axes,p))
            n=matvec(self.axes,n)
        rgb=mul(color(m.c),tint)
        c=(max(0,min(255,round(rgb[0]))),max(0,min(255,round(rgb[1]))),max(0,min(255,round(rgb[2]))),255)
        vert=(p,n,uv,c,(m.rough,m.metal,m.glow,m.detail))
        idx=self.cache.get(vert)
        if idx is None:
            idx=len(self.verts);self.cache[vert]=idx;self.verts.append(vert)
        return idx
    def tri(self,i,j,k):
        if i!=j and j!=k and k!=i:self.tris.append((i,j,k))
    def quad(self,i,j,k,l):
        self.tri(i,j,k);self.tri(i,k,l)
    def face(self,ps,n,m,uvs=None,tints=None,inds=None):
        if uvs is None:uvs=uvface(ps,n[0] if isinstance(n[0],tuple) else n,m)
        ns=n if isinstance(n[0],tuple) else [n]*len(ps)
        ii=[self.vertex(p,nn,uv,m,tints[i] if tints else 1.) for i,(p,nn,uv) in enumerate(zip(ps,ns,uvs))]
        if inds:
            for a,b,c in inds:self.tri(ii[a],ii[b],ii[c])
        else:
            for j in range(1,len(ii)-1):self.tri(ii[0],ii[j],ii[j+1])
    def data(self):
        v=np.array(self.verts,dtype=VTYPE);i=np.array(self.tris,dtype=np.uint32).reshape(-1,3)
        if len(i):
            p=v['p'][i]
            ns=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
            mask=np.einsum('ij,ij->i',ns,ns)>1.e-13
            i=i[mask]
            valid,inv=np.unique(i,return_inverse=True)
            v=v[valid];i=inv.astype(np.uint32).reshape(-1,3)
        return v,i
    def step(self,tag):
        print(self.name,tag,len(self.tris),flush=True)

def write(name,data):
    v,i=data
    assert np.isfinite(v['p']).all() and np.isfinite(v['n']).all() and np.isfinite(v['uv']).all()
    assert np.max(np.abs(np.sum(v['n']**2,axis=1)-1))<.02
    stage=Path(__file__).resolve().parent/'work'/(name+'.bwm.stage')
    with open(stage,'wb') as f:
        f.write(struct.pack('<4sII',b'BWM1',len(v),i.size))
        f.write(v.tobytes());f.write(i.tobytes())
    stage.replace(CONTENT/(name+'.bwm'))
def read(name):
    with open(CONTENT/(name+'.bwm'),'rb') as f:
        magic,n,m=struct.unpack('<4sII',f.read(12));assert magic==b'BWM1'
        return np.frombuffer(f.read(n*52),dtype=VTYPE).copy(),np.frombuffer(f.read(m*4),dtype=np.uint32).copy().reshape(-1,3)
def merge(datas):
    verts=[];inds=[];n=0
    for v,i in datas:
        verts.append(v);inds.append(i+n);n+=len(v)
    return np.concatenate(verts),np.concatenate(inds)
def transform(data,at=O,rot=O,pivot=O,scale=1.):
    v,i=data;v=v.copy();a=np.array(rotation(rot))
    v['p']=(v['p']-pivot)@a*scale+np.array(pivot)+np.array(at)
    v['n']=v['n']@a
    return v,i

def uv(m,u,v):
    if not m.tile:return (.011,.011)
    x,y,f,c=MAP[m.tile];return x+clamp(u,-c*.5,c*.5)*f,y+clamp(v,-c*.5,c*.5)*f
def uvface(ps,n,m):
    if not m.tile:return [(.011,.011)]*len(ps)
    if abs(n[0])>max(abs(n[2]),abs(n[1])):a,b=1,2
    elif abs(n[1])>abs(n[2]):a,b=0,2
    else:a,b=0,1
    x=[p[a] for p in ps];y=[p[b] for p in ps]
    return uvcoords(x,y,m)
def uvcoords(u,v,m):
    if not m.tile:return [(.011,.011)]*len(u)
    x,y,f,c=MAP[m.tile]
    def comp(a,o):
        lo,hi=min(a),max(a);mid=(lo+hi)*.5
        span=max(.00001,hi-lo)
        sc=min(1.,.96*c/span)
        off=clamp(mid-c*round(mid/c),-(c-span*sc)*.486,(c-span*sc)*.486)
        return [o+(off+(v-mid)*sc)*f for v in a]
    return list(zip(comp(u,x),comp(v,y)))

def patch(g,p,right,up,w,h,rect,m=WHITE,normal=None):
    n=normal or unit(cross(right,up))
    r=mul(right,w*.5);u=mul(up,h*.5)
    pts=[sub(sub(p,r),u),sub(add(p,r),u),add(add(p,r),u),add(sub(p,r),u)]
    x0,y0,x1,y1=rect
    g.face(pts,n,m,[(x0,y1),(x1,y1),(x1,y0),(x0,y0)])

def ccw(path):
    if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(path,path[1:]+path[:1]))<0:return path[::-1]
    return path

def roundpath(path,r,steps):
    out=[]
    for j,p in enumerate(path):
        rr=r[j] if isinstance(r,(list,tuple)) else r
        if rr<.0001:out.append(p);continue
        a,b=path[j-1],path[(j+1)%len(path)]
        da=math.dist(a,p);db=math.dist(b,p)
        R=min(rr,da*.485,db*.485)
        aa=(mix(p[0],a[0],R/da),mix(p[1],a[1],R/da))
        bb=(mix(p[0],b[0],R/db),mix(p[1],b[1],R/db))
        for k in range(steps+1):
            t=k/steps;s=1-t
            out.append((aa[0]*s*s+p[0]*2*s*t+bb[0]*t*t,aa[1]*s*s+p[1]*2*s*t+bb[1]*t*t))
    return out
def rect(w,h,x=0.,y=0.,r=0.,steps=3):
    a,b=w*.5,h*.5
    p=[(x-a,y-b),(x+a,y-b),(x+a,y+b),(x-a,y+b)]
    return roundpath(p,r,steps) if r else p
def circle(r,n,at=(0,0),offset=0):
    return [(at[0]+r*cos(j*tau/n+offset),at[1]+r*sin(j*tau/n+offset)) for j in range(n)]
def triangulate(path):
    def area(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    def inside(a,b,c,x):
        return area(a,b,x)>=-1.e-8 and area(b,c,x)>=-1.e-8 and area(c,a,x)>=-1.e-8
    n=len(path)
    if n<5 or all(area(path[j-2],path[j-1],path[j])>=-1.e-7 for j in range(n)):return None
    ids=list(range(n));out=[]
    while len(ids)>3:
        for i,k in enumerate(ids):
            a,c=ids[i-1],ids[(i+1)%len(ids)]
            if area(path[a],path[k],path[c])<=1.e-8:continue
            if any(inside(path[a],path[k],path[c],path[j]) for j in ids if j not in (a,k,c)):continue
            out.append((a,k,c));ids.pop(i);break
        else:
            break
    if len(ids)==3:out.append(tuple(ids))
    elif len(ids)>3:out.extend((ids[0],ids[j-1],ids[j]) for j in range(2,len(ids)))
    return out

def profile(g,axis,path,lo,hi,m,b=0.,r=0.,steps=3,smooth=False,caps=True,wear=1.,sides=None):
    if g.low:b=0.;r=0.
    if r:path=roundpath(path,r,steps);smooth=True
    path=ccw(path)
    a,u,v=basis(axis)
    n=len(path);b=min(b,.48*(hi-lo))
    rim=[add(mul(u,x),mul(v,y)) for x,y in path]
    ns=[];rad=[];inset=[]
    for j,p in enumerate(path):
        q=path[(j+1)%n]
        ns.append(unit(add(mul(u,q[1]-p[1]),mul(v,p[0]-q[0]))))
    for j,q in enumerate(ns):
        normal=unit(add(q,ns[j-1]))
        rad.append(normal)
        inset.append(mad(rim[j],normal,-b/max(.48,dot(normal,q))))
    ring0=[mad(p,a,lo) for p in inset];ring1=[mad(p,a,lo+b) for p in rim]
    ring2=[mad(p,a,hi-b) for p in rim];ring3=[mad(p,a,hi) for p in inset]
    if caps:
        tris=triangulate(path)
        coords=uvcoords([p[0] for p in path],[p[1] for p in path],m)
        if caps not in ('hi','top'):g.face(ring0,mul(a,-1),m,coords,inds=tris)
        if caps not in ('lo','bottom'):g.face(ring3,a,m,coords,inds=tris)
    smat=sides or m
    for j,q in enumerate(ns):
        k=(j+1)%n
        n0=rad[j] if smooth and dot(ns[j-1],q)>.38 else q
        n1=rad[k] if smooth and dot(ns[k],q)>.38 else q
        g.face([ring1[j],ring1[k],ring2[k],ring2[j]],[n0,n1,n1,n0],smat)
        if b>.0001:
            for inner,outer,d in ((ring0,ring1,-1),(ring3,ring2,1)):
                pts=[inner[j],inner[k],outer[k],outer[j]]
                nx=unit(mad(n0,a,d));ny=unit(mad(n1,a,d))
                tints=[1.+smat.wear*wear*(.69+.66*randpos(p)) for p in pts]
                g.face(pts,[nx,ny,ny,nx],smat,tints=tints)

def box(g,c,size,m,b=0.,r=0.,axis='z',steps=3,**kw):
    d,u,v=basis(axis)
    p=dot(d,c);h=dot(d,size)*.5
    w,l=dot(u,size),dot(v,size)
    if b and not r and not g.low:r=min(b,min(w,l)*.42);steps=1
    profile(g,axis,rect(w,l,dot(u,c),dot(v,c)),p-h,p+h,m,b=b,r=r,steps=steps,**kw)

def lathe(g,axis,c,path,m,n=24,closed=False,smooth=True,offset=0.,bands=None):
    # Radial section, clockwise points from back along outside to front.
    if g.low:n=6 if n<=12 else 10 if n<=22 else 12 if n<=34 else 16
    a,u,v=basis(axis)
    radial=[add(mul(u,cos(tau*j/n+offset)),mul(v,sin(tau*j/n+offset))) for j in range(n)]
    rings=[[mad(mad(c,a,x),r,rr) for r in radial] for x,rr in path]
    if closed:path=path+[path[0]];rings=rings+[rings[0]]
    nsegs=len(path)-1
    for j in range(nsegs):
        left,right=rings[j],rings[j+1]
        x0,r0=path[j];x1,r1=path[j+1]
        if max(r0,r1)<.00001:continue
        dx=x1-x0;dr=r1-r0
        mm=bands[j] if bands and j in bands else m
        if not mm: continue
        if abs(dx)<.00001 and min(r0,r1)<.00001:
            cap=left if r0>r1 else right
            nn=a if dr<0 else mul(a,-1)
            g.face(cap,nn,mm);continue
        size=math.hypot(dx,dr)
        t=1 if abs(dx)<.00001 or abs(dr)<.00001 else 1+mm.wear*.52
        coords=uvcoords([x0,x1]*(n+1),[v*tau*max(r0,r1)/n for v in range(n+1) for _ in range(2)],mm)
        ns=[add(mul(a,-dr/size),mul(v,dx/size)) for v in radial]
        for k in range(n):
            l=(k+1)%n
            na,nb=ns[k],ns[l]
            if not smooth:na=nb=unit(add(na,nb))
            pts=(left[k],left[l],right[l],right[k])
            kk=2*k
            uvs=[coords[j] for j in (kk,kk+2,kk+3,kk+1)]
            g.face(pts,[na,nb,nb,na],mm,uvs,tints=[t,t,t,t])

def cyl(g,axis,c,r,h,m,b=0.,n=20,smooth=True,offset=0.,cap=True):
    hh=h*.5
    b=0 if g.low else min(b,hh*.81,r*.49)
    path=[(-hh,r-b),(-hh+b,r),(hh-b,r),(hh,r-b)] if b else [(-hh,r),(hh,r)]
    if cap and cap!='hi':path=[(-hh,0)]+path
    if cap and cap!='lo':path+=[(hh,0)]
    lathe(g,axis,c,path,m,n=n,smooth=smooth,offset=offset)

def tube(g,axis,c,ro,ri,h,m,b=0.,n=24,inside=None,front=None,rear=None):
    hh=h*.5
    b=0 if g.low else min(b,hh*.81,(ro-ri)*.45)
    if b:
        path=[(-hh,ri+b),(-hh,ro-b),(-hh+b,ro),(hh-b,ro),(hh,ro-b),(hh,ri+b),(hh-b,ri),(-hh+b,ri)]
        bands={0:rear or m,4:front or m,6:inside or m}
    else:
        path=[(-hh,ri),(-hh,ro),(hh,ro),(hh,ri)]
        bands={0:rear or m,2:front or m,3:inside or m}
    lathe(g,axis,c,path,m,n=n,closed=True,bands=bands)

def beam(g,a,b,r,m,bevel=0.,n=10):
    with g.group(at=lerp(a,b,.5),axes=orient(sub(b,a))):
        cyl(g,'x',O,r,math.dist(a,b),m,b=bevel,n=n)

def ribbon(g,rings,m,closed=True,shade=None,tex=None,flip=False,caps=False,smooth=True):
    # rings ordered along tube. Ring points counterclockwise about the tangent.
    nr=len(rings);n=len(rings[0]);ns=[]
    for j,ring in enumerate(rings):
        row=[]
        for i,p in enumerate(ring):
            along=sub(rings[min(nr-1,j+1)][i],rings[max(0,j-1)][i])
            side=sub(ring[(i+1)%n] if closed else ring[min(n-1,i+1)],ring[i-1] if (i or closed) else ring[i])
            row.append(mul(unit(cross(side,along)),-1 if flip else 1))
        ns.append(row)
    for j in range(nr-1):
        for i in range(n if closed else n-1):
            k=(i+1)%n
            q=[(j,i),(j,k),(j+1,k),(j+1,i)]
            pts=[rings[a][b] for a,b in q]
            normals=[ns[a][b] for a,b in q]
            if not smooth:normals=unit(tuple(sum(u) for u in zip(*normals)))
            col=[shade[a][b] for a,b in q] if shade else None
            uvv=[tex[j][i],tex[j][i+1],tex[j+1][i+1],tex[j+1][i]] if tex else None
            g.face(pts,normals,m,uvs=uvv,tints=col)
    if caps:
        for j,k in ((0,1),(-1,-2)):
            g.face(rings[j],unit(sub(rings[j][0],rings[k][0])),m)

def spline(path,steps=2):
    if steps<2:return path
    out=[]
    for j in range(len(path)-1):
        a,b,c,d=path[max(j-1,0)],path[j],path[j+1],path[min(j+2,len(path)-1)]
        for t in range(steps):
            f=t/steps
            out.append(tuple(.5*(2*x+(-w+y)*f+(2*w-5*x+4*y-z)*f*f+(-w+3*x-3*y+z)*f*f*f) for w,x,y,z in zip(a,b,c,d)))
    return out+[tuple(path[-1])]

def hose(g,points,r,m,n=8,steps=1,up=Z,caps=True):
    if g.low:n=5;steps=1
    path=[(*p,r,r) if len(p)==3 else (*p,p[3]) if len(p)==4 else p for p in points]
    path=spline(path,steps)
    rings=[];tex=[];L=0
    for j,p in enumerate(path):
        tang=unit(sub(path[min(j+1,len(path)-1)],path[max(0,j-1)]))
        a,b,up=orient(tang,up)
        if j:L+=length(sub(p,path[j-1]))
        rings.append([mad(mad(p,b,p[3]*cos(i*tau/n)),up,p[4]*sin(i*tau/n)) for i in range(n)])
        tex.append([uv(m,L*.5,max(p[3:])*tau*(i/n-.5)) for i in range(n+1)])
    ribbon(g,rings,m,tex=tex,caps=caps)

def distress(data,seed=59,density=.208):
    """Sparse sub-millimeter worn-through edge flecks, restricted to opaque machined panels."""
    v,i=data
    rng=random.Random(seed)
    ids=np.concatenate([i[:,[0,1]],i[:,[1,2]],i[:,[2,0]]],axis=0)
    k=ids.min(axis=1).astype(np.int64)*len(v)+ids.max(axis=1)
    _,inv,counts=np.unique(k,return_inverse=True,return_counts=True)
    mask=counts[inv]==1
    candidates=np.concatenate([i,i[:,[1,2,0]],i[:,[2,0,1]]],axis=0)[mask]
    a=v['p'][candidates[:,0]];b=v['p'][candidates[:,1]];c=v['p'][candidates[:,2]]
    ab=b-a;ac=c-a;dl=np.linalg.norm(ab,axis=1)
    h=np.linalg.norm(np.cross(ab,ac),axis=1)/np.maximum(.00001,dl)
    metals=v['props'][candidates[:,0],1]
    values=v['c'][candidates[:,0],:3].mean(axis=1)
    good=(v['props'][candidates[:,0],3]>.251)&(dl>.305)&(h>.041)&(metals>.105)&(values>26)&(values<175)
    bits=Mesh('wear')
    for idx in np.flatnonzero(good).tolist():
        face=candidates[idx];A,B,C=(tuple(float(x) for x in v['p'][z]) for z in face)
        N=tuple(float(x) for x in v['n'][face[0]])
        span=float(dl[idx]);height=float(h[idx])
        weight=(1.03-.26*N[0]-.23*N[1]+.15*N[2])
        count=min(4,int(rng.random()+weight*density*span))
        if not count:continue
        L=unit(sub(B,A));along=dot(sub(C,A),L)
        for _ in range(count):
            center=rng.uniform(.041,.959)
            length_cm=min(span*min(center,1.-center)*.893,rng.uniform(.019,.264)**1.17)
            if length_cm<.015: continue
            t0=center-length_cm/span;t1=center+length_cm/span
            along_t=mix(t0,t1,rng.uniform(.281,.734))
            inset=rng.uniform(.008,.065)
            width=min(height*.426,rng.uniform(.013,.083))
            base=min(height*.134,inset)
            def p(t,d):
                # Stay within the selected triangle, including narrow non-right bevel triangles.
                f=d/height
                q=clamp((t*span-along*f)/(1.-f)/span,.015,.985)
                return mad(lerp(lerp(A,B,q),C,f),N,.011)
            ps=[p(t0,base),p(along_t,base+width*.167),p(t1,base),p(mix(t0,t1,.453),base+width)]
            light=rng.random()
            if light<.24:
                m=M((49,45,38),.718,.174,'cast',.39,0.)
            elif light<.63:
                m=IRON.tint(rng.uniform(.68,1.18))
            else:
                m=EDGE.tint(rng.uniform(.885,1.256))
            bits.face(ps,N,m,tints=[.704,1.12,.816,1.])
    if not bits.tris:return data
    return merge([data,bits.data()])
