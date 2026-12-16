"""Small modeling toolkit for Riptide dive gear. Authoring dimensions are mm."""
import contextlib
import os
from dataclasses import dataclass, replace
from math import cos, sin, pi, radians
from pathlib import Path
import struct
import subprocess
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
OUT = PROJECT / 'Content' / 'Forge'
CACHE = PROJECT / 'Saved' / 'Tests' / 'Suits'
if os.environ.get('RIPTIDE_SUIT_PREVIEW') == 'first':
    OUT = CACHE / 'check' / 'First' / 'art'
CACHE.mkdir(exist_ok=True, parents=True)
OUT.mkdir(exist_ok=True, parents=True)
MM = .001
AXES = np.eye(3)


def unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-10)


def rgb(color):
    if isinstance(color, str):
        return tuple(bytes.fromhex(color.lstrip('#')))
    return tuple(color)


@dataclass(frozen=True)
class Surface:
    color: object = 'ffffff'
    rough: float = .46
    metal: float = .24
    glow: float = 0.
    tex: int = 0
    scale: float = 1.
    def tint(self, k):
        return replace(self, color=tuple(min(255, v*k) for v in rgb(self.color)))
    def hue(self, c):
        return replace(self, color=c)
    @property
    def vertex(self):
        return [self.rough, self.metal, self.glow, float(self.tex), *rgb(self.color)]


# Dark finishes and sealant
BLACK = Surface('151b21', .61, .10, tex=5)
SEAL = Surface('252a2c', .69, .04, tex=3, scale=1.5)
SOFT = Surface('343b43', .54, .08, tex=3)
C19 = Surface('222c32', .38, .36)
CARBON = Surface('303a3e', .32, .38, tex=3, scale=1.5)
STEEL = Surface('727e85', .29, .75, tex=4)
NICKEL = Surface('abb2b2', .27, .70)
ANOD = Surface('48575d', .38, .46)
ICE = Surface('e2e4d7', .39, .23)
LAGOON = Surface('247179', .36, .34)
REEF = Surface('119da1', .42, .24)
COPPER = Surface('cb7f46', .32, .68)
FLARE = Surface('eb5126', .4, .18)
HONEY = Surface('ffb429', .42, .17)
INK = Surface('28313a', .51, .04, tex=5)
WHITE = Surface('e3eee9', .51, .04, tex=5)
SUN = Surface('fbb41d', .59, .08, tex=5)
ION = Surface('52f6ff', .21, .22, 3.4, 5)
LIGHT = Surface('fffddd', .21, .22, 2.8, 5)
LED = Surface('ff6617', .21, .22, 3.3, 5)
TRACE = Surface('73fff3', .26, .12, 1.4, 5)
LCD = Surface('07181e', .17, .50, .24, 5)
WIPE = Surface('0a1012', .32, .08, tex=5)


def rect(w, h, r=0, n=1, center=(0, 0)):
    """CCW chamfered rectangle."""
    if r <= 0:
        return np.array([[-w/2,-h/2],[w/2,-h/2],[w/2,h/2],[-w/2,h/2]]) + center
    r = min(r, w*.4999, h*.4999)
    q = np.arange(4)[:,None] * np.pi/2
    a = q + np.linspace(0, np.pi/2, n+1)
    c = np.round(np.stack((np.cos(q+pi/4), np.sin(q+pi/4)), -1)) * (w*.5-r,h*.5-r)
    return (c + r * np.stack((np.cos(a), np.sin(a)), -1)).reshape(-1,2) + center


def orbit(ry, rz, n=16, center=(0, 0), phase=0, power=1):
    a = np.arange(n) * 2*np.pi/n + phase
    y, z = np.cos(a), np.sin(a)
    out = np.stack((y,z), axis=1)
    if power != 1:
        out = np.sign(out) * np.abs(out)**power
    return out * (ry,rz) + center


def perp(v):
    return np.stack([-v[...,1],v[...,0]],-1)


def rotate(path, angle, center=(0,0)):
    a = radians(angle)
    return (np.asarray(path)-center) @ np.array([[cos(a),sin(a)],[-sin(a),cos(a)]]) + center


def inset(p, offset):
    """Shift a CCW profile inwards, preserving corner count."""
    p = np.asarray(p)
    e = unit(np.roll(p,-1,0) - p)
    f = np.roll(e,1,0)
    return p + offset * perp(e+f) / np.maximum(1+(e*f).sum(1,keepdims=True),.15)


def cross2(a,b):
    return a[...,0]*b[...,1] - a[...,1]*b[...,0]


def ccw(p):
    p = np.asarray(p, float)
    if cross2(p,np.roll(p,-1,0)).sum() < 0:
        return p[::-1]
    return p


def tris(poly):
    """Ear clipping, simple polygons only."""
    p = np.asarray(poly)
    indices = list(range(len(p)))
    out = []
    while len(indices) > 3:
        for i,k in enumerate(indices):
            j,l = indices[i-1],indices[(i+1)%len(indices)]
            a,b,c = p[j],p[k],p[l]
            if cross2(b-a,c-a) < 1e-8:
                continue
            t = p[[s for s in indices if s not in (j,k,l)]]
            if np.any((cross2(b-a,t-a) >= -1e-8) & (cross2(c-b,t-b) >= -1e-8) & (cross2(a-c,t-c)>=-1e-8)):
                continue
            out.append((j,k,l))
            indices.pop(i)
            break
        else:
            # Very small collinear details.
            return np.array(out + [(indices[0],x,y) for x,y in zip(indices[1:-1],indices[2:])])
    return np.array(out+[tuple(indices)])


def basis(dir, up=None):
    """Rotation X->dir and Z->closest vector to up."""
    x = unit(np.asarray(dir,float))
    if up is None:
        up = (0,0,1) if abs(x[2]) < .97 else (1,0,0)
    y = unit(np.cross(up,x))
    return np.stack([x,y,np.cross(x,y)],1)


def face_axes(face):
    """Local X outward through face, Y horizontally across it, Z up.
    'xz' faces negative y, 'yz' positive x, 'xy' positive z.
    """
    u,v = ('xyz'.index(c) for c in face)
    n = np.cross(AXES[u],AXES[v])
    return np.stack((n,AXES[u],AXES[v]),1)


class Mesh:
    def __init__(self, detail=2):
        self.detail = detail
        self.loc = np.zeros(3)
        self.rot = np.eye(3)
        self.nrot = self.rot
        self.flipped = False
        self.v = []
        self.t = []
        self.count = 0

    @contextlib.contextmanager
    def at(self, loc=(0,0,0), rot=(0,0,0), scale=(1,1,1)):
        prior = (self.loc,self.rot,self.nrot,self.flipped)
        r = np.asarray(rot)
        if r.shape == (3,):
            r = Rotation.from_euler('xyz',r,degrees=True).as_matrix()
        self.loc = self.loc + self.rot @ loc
        self.rot = self.rot @ (r * scale)
        self.nrot = np.linalg.inv(self.rot).T
        self.flipped = np.linalg.det(self.rot)<0
        try:
            yield
        finally:
            self.loc,self.rot,self.nrot,self.flipped = prior

    def add(self, p, faces, mat, normals=None, uv=None, shade=None):
        p = np.asarray(p,float).reshape((-1,3))
        t = np.asarray(faces,np.int32).reshape((-1,3))
        if normals is None:
            v = p[t]
            n = unit(np.cross(v[:,1]-v[:,0], v[:,2]-v[:,0]))
            normals = np.repeat(n,3,axis=0)
            if uv is None:
                tv = np.take_along_axis(v,np.array([[1,2],[2,0],[0,1]])[np.argmax(abs(n),axis=1)][:,None,:],axis=2)
                uv = tv.reshape((-1,2))
            else:
                uv = np.asarray(uv)[t.ravel()]
            if shade is not None:
                shade = np.asarray(shade)[t.ravel()]
            p = v.reshape((-1,3))
            t = np.arange(len(p),dtype=np.int32).reshape((-1,3))
        if self.flipped:
            t = t[:,::-1]
        a = np.empty((len(p),15))
        a[:,:3] = (p @ self.rot.T + self.loc) * MM
        a[:,3:6] = unit(np.asarray(normals).reshape((-1,3)) @ self.nrot.T)
        if uv is None:
            uv = p[:,1:]
        a[:,6:8] = np.asarray(uv).reshape((-1,2)) * (MM * mat.scale)
        a[:,8:] = mat.vertex
        if shade is not None:
            a[:,12:] *= np.asarray(shade).reshape((-1,1))
        self.v.append(a)
        self.t.append(t+self.count)
        self.count += len(p)

    def append(self, mesh):
        p,t = mesh.arrays()
        p[:,:3] = p[:,:3] @ self.rot.T + self.loc*MM
        p[:,3:6] = unit(p[:,3:6] @ self.nrot.T)
        self.v.append(p)
        self.t.append((t[:,::-1] if self.flipped else t)+self.count)
        self.count += len(p)

    def arrays(self):
        return np.concatenate(self.v),np.concatenate(self.t)

    @classmethod
    def from_export(cls, path):
        """Reuse baked color and normals for assembled pickup models."""
        from verify import read
        data, colors, indices = read(path)
        obj = cls()
        obj.v.append(np.column_stack((data, colors[:, :3])).astype(float))
        obj.t.append(indices)
        obj.count = len(data)
        return obj

    def plate(self, x, path, mat, sign=1):
        p = ccw(path)
        v = np.column_stack((np.full(len(p),x),p))
        t = tris(p)
        n = np.tile([sign,0,0],(len(p),1))
        self.add(v,t if sign>0 else t[:,::-1],mat,n,p)

    def sheet(self, path, mat, sign=1):
        self.plate(0,path,mat,sign)

    def sweep(self, sections, mat, smooth=True, ends=True, shade=None, radial=True):
        """Raw NxMx3 rings. X sweep orientation such that YZ cross is positive."""
        p = np.asarray(sections)
        h,w = p.shape[:2]
        rings = np.concatenate((p,p[:,:1]),axis=1)
        s = np.linalg.norm(np.diff(rings,axis=1),axis=2)
        u = np.cumsum(np.concatenate((np.zeros((h,1)),s),axis=1),axis=1)
        u[:] = u[np.argmax(u[:,-1])]
        v = np.linalg.norm(np.diff(rings,axis=0),axis=2).mean(axis=1)
        v = np.cumsum(np.r_[0,v])[:,None] * np.ones_like(u)
        uv = np.stack((v,u),axis=2)
        if shade is not None:
            shade = np.broadcast_to(np.array(shade).reshape(h,-1),(h,w+1)).ravel()
        i = np.arange(w)[None,:] + np.arange(h-1)[:,None]*(w+1)
        t = np.stack((i,i+1,i+w+1,i+1,i+w+2,i+w+1),axis=-1).reshape((-1,3))
        n = None
        if smooth:
            q = unit(np.roll(p,-1,1)-p)
            m = unit(np.diff(p,axis=0))
            along = np.concatenate((m[:1],m),axis=0)+np.concatenate((m,m[-1:]),axis=0)
            around = q+np.roll(q,1,1)
            n = unit(np.cross(around,along))
            n = np.concatenate((n,n[:,:1]),axis=1)
        self.add(rings.reshape((-1,3)),t,mat,n,uv.reshape((-1,2)),shade)
        if ends:
            for k,sign in [(0,-1),(-1,1)]:
                ring = p[k]
                if radial:
                    center = ring.mean(0)
                    normal = unit(np.cross(ring-center,np.roll(ring,-1,0)-center).sum(0))
                    ta = np.arange(w)
                    tc = np.column_stack((ta, np.roll(ta,-1),np.full(w,w)))
                    rv = np.vstack((ring,center))
                    self.add(rv,tc if sign>0 else tc[:,::-1],mat,
                             np.tile(normal*sign,(w+1,1)),
                             (rv-center) @ basis(normal)[:,1:])
                else:
                    self.plate(ring[0,0],ring[:,1:],mat,sign)

    def loft(self, rings, mat, smooth=True, ends=True, shade=None, radial=True):
        sections = [np.column_stack((np.full(len(p),x),p)) for x,p in rings]
        self.sweep(sections,mat,smooth,ends,shade,radial)

    def slab(self, path, depth, mat, b=0, edge=None, reverse=False):
        """Extrude a polygon in local YZ coordinates along +X."""
        path = ccw(path)
        d = depth*.5
        b = min(b,d*.95)
        if b>0:
            flat = inset(path,b)
            edge = edge or mat.tint(1.11)
            self.loft([(-d,flat),(-d+b,path)],edge,False,False)
            self.loft([(-d+b,path),(d-b,path)],mat,False,False)
            self.loft([(d-b,path),(d,flat)],edge,False,False)
        else:
            flat = path
            self.loft([(-d,path),(d,path)],mat,False,False)
        self.plate(-d,flat,mat,-1)
        self.plate(d,flat,mat)

    def panel(self, path, axis_at, depth, mat, b=0, face='xz', edge=None):
        r = face_axes(face)
        with self.at(np.abs(r[:,0])*axis_at,r):
            self.slab(path,depth,mat,b,edge)

    def label(self, path, axis_at, mat, face='xz', sign=1):
        r = face_axes(face)
        with self.at(np.abs(r[:,0])*axis_at,r):
            self.sheet(path,mat,sign)

    def box(self, c, size, mat, b=0, edge=None):
        """Box with optional straight 45-degree chamfers."""
        x,y,z = size
        b = min(*[a*.467 for a in size],b)
        with self.at(c):
            if b <= 0:
                p = np.array([[-1,-1,-1],[-1,1,-1],[-1,1,1],[-1,-1,1],[1,-1,-1],[1,1,-1],[1,1,1],[1,-1,1]])*np.array(size)/2
                t = [[0,2,1],[0,3,2],[4,5,6],[4,6,7],[0,1,5],[0,5,4],[1,2,6],[1,6,5],[2,3,7],[2,7,6],[3,0,4],[3,4,7]]
                self.add(p,t,mat)
            else:
                path = rect(y,z,b)
                flat = np.roll(rect(y-2*b,z-2*b),2,axis=0)
                d = x/2
                p = np.r_[np.column_stack((-np.ones(8)*(d-b),path)),np.column_stack((-np.ones(4)*d,flat))]
                edge = edge or mat.tint(1.12)
                for s in (1,-1):
                    with self.at(scale=(s,1,1)):
                        self.plate(-d,flat,mat,-1)
                        for i in range(4):
                            j = i*2
                            t = [[j+1,j,8+i],[(j+2)%8,j+1,8+i],[(j+2)%8,8+i,8+(i+1)%4]]
                            self.add(p,t,edge)
                for i in range(8):
                    q = np.array([[-d+b,*path[i]],[-d+b,*path[(i+1)%8]],[d-b,*path[(i+1)%8]],[d-b,*path[i]]])
                    self.add(q,[(0,1,2),(0,2,3)],mat if i%2 else edge)

    def body(self, rings, mat, n=14, ends=True, smooth=True, power=1, shade=None):
        profiles = []
        for x,ry,rz,*rest in rings:
            ctr = rest[:2] if rest else (0,0)
            exponent = rest[2] if len(rest)>2 else power
            profiles.append((x,orbit(ry,rz,n,ctr,power=exponent)))
        self.loft(profiles,mat,smooth,ends,shade)

    def lathe(self, profile, mat, n=16, smooth=True, ends=True, phase=0):
        self.loft([(x,orbit(r,r,n,phase=phase)) for x,r in profile],mat,smooth,ends)

    def rod(self, a, b, radius, mat, n=12, r2=None, bevel=0, smooth=True):
        v = np.array(b)-a
        length = np.linalg.norm(v)
        r2 = radius if r2 is None else r2
        with self.at(a,basis(v)):
            if bevel:
                k = min(radius*.44,r2*.44,length*.44,bevel)
                pr = [(0,radius-k),(k,radius),(length-k,r2),(length,r2-k)]
            else:
                pr = [(0,radius),(length,r2)]
            self.lathe(pr,mat,n,smooth)

    def tube(self, profile, mat, n=32, phase=0, smooth=True):
        """Hollow revolved contour. Outer profile first toward +X, then inner backward."""
        rings = [(x,orbit(r,r,n,phase=phase)) for x,r in profile]
        for (x,p),(y,q) in zip(rings,rings[1:]+rings[:1]):
            self.loft([(x,p),(y,q)],mat,smooth,False)

    def arc(self, c, r, rad, mat, a0=0, a1=360, n=24, w=6):
        a = np.linspace(radians(a0),radians(a1),n+1)
        self.pipe(np.column_stack((np.zeros(len(a)),r*np.cos(a),r*np.sin(a)))+c,
                  rad,mat,w,up=(1,0,0),ends=a1-a0<360)

    def pipe(self, path, radii, mat, n=8, up=None, ends=True, samples=0, power=1, flat=1):
        path = np.asarray(path)
        r = np.broadcast_to(radii,len(path))
        flat = np.broadcast_to(flat,len(path))
        if samples:
            t = np.arange(len(path))
            t2 = np.linspace(0,t[-1],samples)
            path = CubicSpline(t,path,bc_type='natural')(t2)
            r = PchipInterpolator(t,r)(t2)
            flat = PchipInterpolator(t,flat)(t2)
        dirs = unit(np.diff(path,axis=0))
        dirs = unit(np.r_[dirs[:1],dirs]+np.r_[dirs,dirs[-1:]])
        rings = []
        for p,f,rr,ff in zip(path,dirs,r,flat):
            m = basis(f,up)
            up = m[:,2]
            rings.append(orbit(rr,rr*ff,n,power=power) @ m[:,1:].T + p)
        self.sweep(rings,mat,True,ends)

    def ball(self, c, r, mat, n=14, h=8, power=1):
        x,y,z = np.broadcast_to(r,3)
        a = np.linspace(-pi/2+.065,pi/2-.065,h)
        with self.at(c):
            self.body([(x*np.sign(sin(t))*abs(sin(t))**power,y*cos(t)**power,z*cos(t)**power) for t in a],
                      mat,n,power=power)

    def write(self, name, ao=0, reach=.075, weight=.57, target=OUT, close=False, prefix='suit_'):
        path = target / (prefix+name+'.rip')
        p,t = self.arrays()
        if close:
            # Retain tight weave and fine tool marks in the player's view.
            tex = p[:,11]
            scale = np.select((tex == 3, tex == 0, tex == 4), (2.43, 2.51, 2.12), 1.)
            p[:,6:8] *= scale[:,None]
            # Vary brushing and sheen gradually across each shell. Luminous
            # lettering and the glass of the instrument screens stay uniform.
            x,y,z = p[:,:3].T
            brush = .57*np.sin(119*x + 73*y) + .43*np.sin(91*y + 147*z + .8)
            texture = np.isin(tex,(0.,3.,4.)) & (p[:,10] < .35)
            p[texture,8] = np.clip(p[texture,8]+.044*brush[texture],.21,.86)
            p[texture,6:8] += p[texture,:2]*.16
            rgb = p[:,12:]
            rgb[texture] *= 1. + .046*brush[texture,None]
            intensity = rgb.mean(1,keepdims=True)
            shade = np.clip(intensity / 122., 0, 1)
            matte = (p[:,10] < .35)[:,None]
            rgb[:] = np.where(matte, (intensity + 1.06 * (rgb - intensity)) * (.68 + .32 * shade), rgb)
        if not np.all(np.isfinite(p)):
            raise ValueError(f'nonfinite vertex in {name}')
        p[:,12:] = np.clip(np.round(p[:,12:]),0,255)
        p = np.round(p,7).astype(np.float32)
        v = p[t,:3].astype(float)
        normal = np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
        ok = np.linalg.norm(normal,axis=1) > 1e-12
        t = t[ok]
        if np.any(np.einsum('ij,ij->i',normal[ok],p[t,3:6].mean(1)) <= 0):
            raise ValueError(f'{name} has a reversed triangle')
        p,t2 = np.unique(p[t.ravel()],return_inverse=True,axis=0)
        t = t2.reshape((-1,3)).astype('<u4')
        nn = np.linalg.norm(p[:,3:6],axis=1)
        if np.max(abs(nn-1))>1.e-4:
            raise ValueError(f'{name} has invalid normals')
        block = np.empty(len(p),dtype=[('data','<12f'),('color','4B')])
        block['data'][:] = p[:,:12]
        block['color'][:,:3] = p[:,12:]
        block['color'][:,3] = 255
        tmp = CACHE / (prefix+name+'.rip.tmp')
        with tmp.open('wb') as f:
            f.write(struct.pack('<4sII',b'RIP1',len(p),len(t)))
            f.write(block.tobytes())
            f.write(t.tobytes())
        if ao:
            bake(tmp,ao,reach,weight)
        if path.exists() and path.read_bytes() == tmp.read_bytes():
            tmp.unlink()
        else:
            tmp.replace(path)
        print(f'{name:24s} {len(p):6d} vertices, {len(t):6d} faces',flush=True)
        return path


def bake(path, samples=36, reach=.075, weight=.57):
    exe = CACHE/'occlude'
    src = HERE/'occlude.cpp'
    if not exe.exists() or src.stat().st_mtime>exe.stat().st_mtime:
        subprocess.run(['clang++','-std=c++17','-O3','-ffast-math','-o',exe,src],check=True,
                       env={**os.environ, 'TMPDIR':str(CACHE)})
    subprocess.run([exe,path,str(samples),str(reach),str(weight)],check=True)
