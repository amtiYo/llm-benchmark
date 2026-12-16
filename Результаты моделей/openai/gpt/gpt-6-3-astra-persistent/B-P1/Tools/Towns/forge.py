"""Modeling tools for Riptide's coastal architecture. All local distances are metres.

Frames follow Unreal's planned sightlines. Use +X pointing into a building, +Y
screen right, +Z up. Camera at negative X. The export path preserves mathematical
cross-product winding and the Unreal importer handles its renderer conversion.
"""
from __future__ import annotations

from collections import namedtuple
from contextlib import contextmanager
from functools import lru_cache
from itertools import product
from math import ceil, cos, sin, sqrt, pi, tau, radians
from pathlib import Path
import math
import sys

ROOT = Path(__file__).resolve().parents[2]
TEMP = ROOT / 'Saved' / 'Tests' / 'Towns'
HERE = Path(__file__).resolve().parent
sys.path.append(str(ROOT/'Tools'))
import ripmesh

X, Y, Z = (1,0,0), (0,1,0), (0,0,1)
NX, NY, NZ = (-1,0,0), (0,-1,0), (0,0,-1)
ZERO = (0,0,0)
IDENTITY = (X, Y, Z)
BOTH = (-1, 1)

def add(a,b):
    return a[0]+b[0], a[1]+b[1], a[2]+b[2]
def sub(a,b):
    return a[0]-b[0], a[1]-b[1], a[2]-b[2]
def mul(a,x):
    return a[0]*x, a[1]*x, a[2]*x
def dot(a,b):
    return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def cross(a,b):
    return a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]
def length(a):
    return sqrt(dot(a,a))
def unit(a):
    norm = length(a)
    if norm < 1e-8:
        raise ValueError(f'Cannot normalize {a}')
    return mul(a, 1./norm)
def rot(b,a):
    return (b[0][0]*a[0]+b[1][0]*a[1]+b[2][0]*a[2],
            b[0][1]*a[0]+b[1][1]*a[1]+b[2][1]*a[2],
            b[0][2]*a[0]+b[1][2]*a[1]+b[2][2]*a[2])
def lerp(a,b,t):
    return add(a,mul(sub(b,a),t))
def perp(n):
    v = Z if abs(n[2]) < .91 else Y
    return unit(cross(v,n))
def byte(x):
    return max(0, min(255, int(round(x))))
def noise(*values):
    # Stable from run to run, independent of which LOD was built first.
    seed = 17321
    for v in values:
        seed = (seed ^ round(v * 32435)) * 0x9E3779B1 & 0xFFFFFFFF
    seed = (seed ^ (seed>>16)) * 0x45d9f3b & 0xFFFFFFFF
    seed = (seed ^ (seed>>16)) * 0x45d9f3b & 0xFFFFFFFF
    return (seed ^ (seed>>16))/4294967296

def spin(yaw=0.,pitch=0.,roll=0.):
    y,p,r = map(radians,(yaw,pitch,roll))
    i = cos(p)*cos(y), cos(p)*sin(y), sin(p)
    j = -sin(y),cos(y),0
    k = cross(i,j)
    return i, add(mul(j,cos(r)),mul(k,sin(r))), add(mul(j,-sin(r)),mul(k,cos(r)))

def rgb(code):
    if isinstance(code,str):
        return tuple(bytes.fromhex(code.lstrip('#')))
    return code

class Mat(namedtuple('_Surface','c rough metal light tex scale')):
    __slots__ = ()
    def __new__(cls,c,rough=.64,metal=.08,light=0.,tex=0,scale=1.):
        return super().__new__(cls,rgb(c),float(rough),float(metal),float(light),int(tex),float(scale))
    @lru_cache(maxsize=16384)
    def tint(self, value):
        return self._replace(c=tuple(byte(n*value) for n in self.c))
    def other(self, c):
        return self._replace(c=rgb(c))
    def vary(self,seed,amt=.14):
        return self.tint(round(1+amt*(2*noise(seed)-1),3))
    def glow(self, power):
        return self._replace(light=power)
    def edge(self):
        if self.light > 0:
            return self
        return self.tint(1.09)._replace(rough=max(.2,self.rough-.11))

def paint(c):
    return Mat(c,.52,.24)
def aged(c):
    return Mat(c,.7,.25,tex=4,scale=.48)
def plaster(c):
    return Mat(c,.85,.0,tex=1,scale=.65)
def timber(c):
    return Mat(c,.72,.01,tex=2,scale=.68)
def rock(c):
    return Mat(c,.86,.02,tex=6,scale=.6)
def lamp(c,power=5):
    return Mat(c,.29,.12,power,5)
def fabric(c):
    return Mat(c,.9,.0,tex=3,scale=1.4)

INK = paint('1b272d')
ONYX = Mat('121a20',.88,.0,tex=5)
STEEL = Mat('a1aeb0',.32,.76,tex=0)
ZINC = Mat('d4d8d1',.37,.64,tex=4)
DARK = aged('38484d')
BLUE = aged('305168')
IRON = aged('667574')
TAN = aged('ceb188')
WHITE = paint('ebe6d2')
IVORY = aged('d5d3c4')
TIDE = aged('237778')
YELLOW = aged('efad3b')
ORANGE = aged('db602c')
RED = aged('bc4635')
RUST = aged('995333')
BROWN = aged('68402a')
TEAK = timber('935e3b')
OAK = timber('ab8151')
ASH = timber('615448')
CONCRETE = plaster('a5a699')
CEMENT = plaster('c0bdb0')
PLASTER = plaster('ddd5c1')
BASALT = rock('45494a')
BLACKTOP = Mat('464e54',.92,.025,tex=7)
GLASS = Mat('2b5260',.15,.62,tex=5)
GLOW = lamp('fceed3',4)
AQUA = lamp('6ae2ee',5)
AMBER = lamp('ff9040',5)
NEON = lamp('ff5b29',8)
STRAP = fabric('3a3933')
RUBBER = Mat('282b2a',.9,.05,tex=3)

class Piece:
    def __init__(self,name,role):
        self.name = name
        self.role = role
        self.vertex = []
        self.tri = []
        self.cache = {}
        self.boxes = []

    def point(self,p,n,uv,m):
        # Deduplicate coincident face vertices without smoothing hard normals.
        u,vv=uv
        if m.tex==4:
            u,vv=vv,-u
        v = (p[0],p[1],p[2],n[0],n[1],n[2],
             u*m.scale,vv*m.scale,m.rough,m.metal,m.light,float(m.tex),*m.c,255)
        index = self.cache.get(v)
        if index is None:
            index = len(self.vertex)
            self.vertex.append(v)
            self.cache[v] = index
        return index

    def summary(self):
        return dict(mesh=self.name,role=self.role,boxes=self.boxes)

class Model:
    def __init__(self,name,size,lod):
        self.name = 'town_' + name
        self.size = size
        self.lod = lod
        self.near = lod == 0
        self.mid = lod < 2
        self.pieces = []
        self.current = None
        self.loot = []
        self.origin = ZERO
        self.axes = IDENTITY

    def part(self,name='',role='prop'):
        mesh = self.name + ('_'+name if name else '')
        if any(p.name == mesh for p in self.pieces):
            raise ValueError(f'Repeated mesh {mesh}')
        self.current = Piece(mesh,role)
        self.pieces.append(self.current)
        return self.current

    def summary(self):
        return dict(size=self.size,parts=[m.summary() for m in self.pieces],loot=self.loot)

    def at(self,p):
        return add(self.origin,rot(self.axes,p))
    def vec(self,v):
        return rot(self.axes,v)

    @contextmanager
    def frame(self, at=ZERO, yaw=0, pitch=0, roll=0, axes=None):
        pos, basis = self.origin,self.axes
        local = spin(yaw,pitch,roll) if axes is None else axes
        self.origin = self.at(at)
        self.axes = tuple(self.vec(axis) for axis in local)
        try:
            yield
        finally:
            self.origin,self.axes = pos,basis

    def spot(self,p):
        self.loot.append([round(x,4) for x in self.at(p)])

    def solid(self,p,size):
        x,y,z=self.axes[0]
        # A seventh value is a local yaw. Leave horizontal axis-aligned
        # components and inclined members in the six-number format.
        if self.name in ('town_hotel','town_pool','town_pavilion','town_tower','town_terminal',
                         'town_sedan','town_tug','town_cart','town_stack','town_vent',
                         'town_conduit','town_dynamo','town_wellhead') and (
            min(abs(x),abs(y))>.00001 and abs(self.axes[2][2])>.9999999):
            yaw=math.degrees(math.atan2(y,x))
            self.current.boxes.append([round(v,4) for v in (*self.at(p),*size,yaw)])
            return
        # Local AABB becomes the outer world box of this component.
        w = tuple(sum(abs(a[i])*s for a,s in zip(self.axes,size)) for i in range(3))
        self.current.boxes.append([round(x,4) for x in (*self.at(p),*w)])

    def poly(self,points,m,target=None,uv=None,normals=None,tints=None):
        """One convex face. Target normal is a winding hint in local space."""
        a,b,c = points[:3]
        normal = cross(sub(b,a),sub(c,a))
        if length(normal) < 1.e-10:
            raise ValueError(f'Degenerate face {points} in {self.current.name}')
        normal = unit(normal)
        flip = target is not None and dot(target,normal) < 0
        if flip:
            normal = mul(normal,-1)
        if uv is None:
            # Follow the longest edge for directional textures (e.g. deck boards).
            tangent = unit(sub(b,a) if length(sub(b,a)) >= length(sub(c,b)) else sub(c,b))
            other = cross(normal,tangent)
            uv = [(dot(v,tangent),dot(v,other)) for v in points]
        if m.tex==4 and normals is None:
            vnorm=self.vec(normal)
            if abs(vnorm[2])<.22:
                # The industrial coating's streaks fall vertically on planar siding.
                uv=[(-p[2],p[0]*vnorm[1]-p[1]*vnorm[0]+.73*dot(p,vnorm))
                    for p in (self.at(q) for q in points)]
        if normals is None:
            normals = [normal]*len(points)
        part = self.current
        idx = [part.point(self.at(p),self.vec(n),t,m if tints is None else m.tint(tints[i]))
               for i,(p,n,t) in enumerate(zip(points,normals,uv))]
        if flip:
            idx.reverse()
        for i in range(1,len(idx)-1):
            part.tri.append((idx[0],idx[i],idx[i+1]))

    def face(self,center,u,v,material,target=None,grid=0.):
        # Full-width tangent vectors u/v, not half-extents.
        if length(v)>length(u):
            u,v = v,mul(u,-1)
        ulen,vlen=length(u),length(v)
        n = unit(cross(u,v))
        if target is not None and dot(n,target)<0:
            u = mul(u,-1.)
            n = mul(n,-1.)
        nu = max(1,ceil(ulen/grid)) if grid>0 and self.near else 1
        nv = max(1,ceil(vlen/grid)) if grid>0 and self.near else 1
        p = self.current
        # A world-anchored shift prevents adjacent boards sharing identical grain.
        offset = dot(center,n)
        u0 = dot(center,unit(u)) - ulen*.5 + 2.3*offset
        v0 = dot(center,unit(v)) - vlen*.5 + 1.77*offset
        n = self.vec(n)
        origin = self.at(sub(center,mul(add(u,v),.5)))
        dx,dy = self.vec(mul(u,1./nu)),self.vec(mul(v,1./nv))
        prev = []
        for j in range(nv+1):
            start = add(origin,mul(dy,j))
            curr = []
            for i in range(nu+1):
                q = add(start,mul(dx,i))
                uv = u0+i*ulen/nu,v0+j*vlen/nv
                if material.tex==4 and abs(n[2])<.22:
                    uv=(-q[2],q[0]*n[1]-q[1]*n[0]+.73*dot(q,n))
                curr.append(p.point(q,n,uv,material))
                if i and j:
                    p.tri.append((prev[i-1],prev[i],curr[i]))
                    p.tri.append((prev[i-1],curr[i],curr[i-1]))
            prev = curr

    def box(self,p,size,m,bev=0,grid=0.,solid=False,skip=()):
        """Box with optional geometric chamfers and simple collision."""
        if min(size) < 1e-6:
            raise ValueError(f'Empty box at {p} with size {size} in {self.current.name}')
        if solid:
            self.solid(p,size)
        bevel = min(bev,.435*min(size)) if self.near else 0
        core = [s-2*bevel for s in size]
        for i,axis in enumerate(IDENTITY):
            j,k=(i+1)%3,(i+2)%3
            for sign in BOTH:
                target = mul(axis,sign)
                if target not in skip:
                    self.face(add(p,mul(axis,sign*.5*size[i])),mul(IDENTITY[j],core[j]),
                              mul(IDENTITY[k],core[k]),m,target,grid)
        if bevel <= 0:
            return
        edge = m.edge()
        for sign in product(BOTH,repeat=3):
            c = add(p,tuple(.5*a*b for a,b in zip(core,sign)))
            ends=[add(c,mul(axis,dir_*bevel)) for axis,dir_ in zip(IDENTITY,sign)]
            self.poly(ends,edge,sign)
        for i,axis in enumerate(IDENTITY):
            j,k=(i+1)%3,(i+2)%3
            for sj,sk in product(BOTH,repeat=2):
                uj,vk = mul(IDENTITY[j],sj),mul(IDENTITY[k],sk)
                c = add(p,add(mul(uj,.5*(core[j]+bevel)),mul(vk,.5*(core[k]+bevel))))
                self.face(c,mul(axis,core[i]),mul(sub(uj,vk),bevel),edge,add(uj,vk))

    def beam(self,a,b,width,height,m,bev=0,grid=0,up=Z):
        i=unit(sub(b,a))
        j=unit(cross(up,i)) if abs(dot(up,i))<.99999 else perp(i)
        k=cross(i,j)
        with self.frame(lerp(a,b,.5),axes=(i,j,k)):
            self.box(ZERO,(length(sub(b,a)),width,height),m,bev,grid)

    def revolved(self,a,b,profile,m,count=12,caps=True,start=0,end=tau,smooth=True):
        """Profile of (fraction along axis, radius) rows, multiple materials accepted."""
        d = sub(b,a)
        axis = unit(d)
        i = perp(axis)
        j = cross(axis,i)
        dirs = []
        for t in range(count+1):
            ang = start + (end-start)*t/count
            dirs.append(add(mul(i,cos(ang)),mul(j,sin(ang))))
        rings = [[add(lerp(a,b,f),mul(u,r)) for u in dirs] for f,r in profile]
        for row,((t0,r0),(t1,r1)) in enumerate(zip(profile,profile[1:])):
            q0,q1 = rings[row],rings[row+1]
            n = [unit(add(mul(u,(t1-t0)*length(d)),mul(axis,r0-r1))) for u in dirs]
            sx = max(r0,r1)*(end-start)/count
            sy = length(d)
            mat = m[row] if isinstance(m,list) else m
            for k in range(count):
                uv = ((t0*sy,k*sx),(t0*sy,(k+1)*sx),(t1*sy,(k+1)*sx),(t1*sy,k*sx))
                normals = (n[k],n[k+1],n[k+1],n[k]) if smooth else None
                self.poly((q0[k],q0[k+1],q1[k+1],q1[k]),mat,uv=uv,normals=normals)
        if caps:
            self.poly(rings[0][:-1],m[0] if isinstance(m,list) else m,mul(axis,-1))
            self.poly(rings[-1][:-1],m[-1] if isinstance(m,list) else m,axis)

    def cyl(self,a,b,r,m,n=12,r2=None,caps=True,smooth=True):
        self.revolved(a,b,[(0,r),(1,r if r2 is None else r2)],m,n,caps,smooth=smooth)

    def cable(self,points,r,m,n=6):
        """Continuous spline tube with shared smooth rings, no caps."""
        prev=None
        travel=0
        closed=length(sub(points[0],points[-1]))<1.e-8
        for index,p in enumerate(points):
            if closed and index in (0,len(points)-1):
                tangent=unit(sub(points[1],points[-2]))
            else:
                tangent=unit(sub(points[min(len(points)-1,index+1)],points[max(index-1,0)]))
            if prev is None:
                i = perp(tangent)
            else:
                i = unit(sub(i,mul(tangent,dot(i,tangent))))
            j = cross(tangent,i)
            ring=[]
            for t in range(n+1):
                ang = tau*t/n
                norm=add(mul(i,cos(ang)),mul(j,sin(ang)))
                ring.append((add(p,mul(norm,r)),norm))
            # The first and last rings share geometry. Preserve a UV seam at
            # the full path length, even when parallel transport has twisted.
            if closed:
                if index==0:
                    first=ring
                elif index==len(points)-1:
                    ring=first
            if prev is not None:
                end = travel + length(sub(p,points[index-1]))
                unit_v = tau*r/n
                for t in range(n):
                    pts,norms = zip(prev[t],prev[t+1],ring[t+1],ring[t])
                    self.poly(pts,m,norms[0],((travel,t*unit_v),(travel,(t+1)*unit_v),
                              (end,(t+1)*unit_v),(end,t*unit_v)),norms)
                travel = end
            prev = ring

    def loop(self,p,axis,r,t,m,n=24,sides=6,start=0,end=tau):
        i = perp(axis)
        j = cross(axis,i)
        pts=[]
        for a in range(n+1):
            w = start + (end-start)*a/n
            pts.append(add(p,add(mul(i,r*cos(w)),mul(j,r*sin(w)))))
        self.cable(pts,t,m,sides)

    def sag(self,a,b,r,m,drop=.3,n=10,sides=5):
        self.cable([sub(lerp(a,b,t/n),mul(Z,4*drop*t*(n-t)/(n*n))) for t in range(n+1)],r,m,sides)

    def sign(self,x,y,z,w,h,m):
        """Painted rectangle facing -X (outside a facade)."""
        self.face((x,y,z),(0,w,0),(0,0,h),m,NX)

    def ink(self,x,yz,m):
        self.poly([(x,y,z) for y,z in yz],m,NX)

    def chevrons(self,x,y,z,width,height,a,b,count=7,angle=.5):
        # Stripes painted as adjacent polygons. Clip at either edge.
        cell = width/count
        for k in range(-ceil(abs(angle*height/cell)),count+ceil(abs(angle*height/cell))):
            lo=y-width/2+k*cell
            hi=lo+cell
            poly=[(lo,z-height/2),(hi,z-height/2),(hi+height*angle,z+height/2),(lo+height*angle,z+height/2)]
            for s in BOTH:
                cut=y+s*width/2
                dst=[]
                for p,q in zip(poly,poly[1:]+poly[:1]):
                    d0=(p[0]-cut)*s
                    d1=(q[0]-cut)*s
                    if d0 <= 0:
                        dst.append(p)
                    if d0*d1<0:
                        dst.append((cut,p[1]+(q[1]-p[1])*d0/(d0-d1)))
                poly=dst
            clean=[]
            for v in poly:
                if not clean or math.dist(v,clean[-1])>1.e-7:
                    clean.append(v)
            if len(clean)>2 and math.dist(clean[0],clean[-1])<1.e-7:
                clean.pop()
            if len(clean)>2:
                self.ink(x,clean,a if k%2 else b)

    def brand(self,x,y,z,height,m):
        w = .32*height
        for i in (-1,0,1):
            c = y + .46*height*i
            self.ink(x,[(c-w,z-height/2),(c,z-height/2),(c+w,z+height/2),(c,z+height/2)],m)

    def scuff(self,x,y,z,width,height,m,seed=10,n=16):
        # Directional chips grouped at edges and seams.
        for i in range(n):
            dy = noise(seed,i,3)-.5
            dz = noise(seed,i,4)-.5
            a = min(width*.065,(width*.024+.002)*(.18+.82*noise(seed,i,1)**2))
            b = min(height*.075,(height*.054+.0017)*(.25+.75*noise(seed,i,2)))
            u,v = y+dy*width*.85,z+dz*height*.85
            tilt = (noise(seed,i,7)-.5)*b
            self.ink(x,[(u-a,v+b*.3-tilt),(u-.36*a,v-b),(u+a,v-b*.21+tilt),(u+.28*a,v+.85*b)],m.vary(seed+i,.14))
            if a>.009 and i%3==0:
                self.ink(x,[(u+.82*a,v+.76*b),(u+1.26*a,v+.48*b),(u+a,v+1.44*b)],m.tint(.88))

    def bolts(self,x,y,z,w,h,r=.012,m=STEEL):
        if self.near:
            for a,b in product(BOTH,repeat=2):
                self.cyl((x,y+a*w/2,z+b*h/2),(x-r*.55,y+a*w/2,z+b*h/2),r,m,6,smooth=False)
