"""Small geometry and shading utilities for the plants of the tidal strip.

World units are metres. Positive X is leeward. Crown anchors, blade locations
and root forks are sampled once per specimen, before choosing a detail level.
"""
from pathlib import Path
from math import sin, cos, pi, tau
from random import Random
import os
import subprocess
import sys
import numpy as np

sys.dont_write_bytecode = True
from banyan import (vec, unit, angle, sat, mix, rgb, UP, TRUE_NORTH, spline,
                    transport, mottling, grid_indices, smooth_normals, records)
from ripmesh import write, FORGE, HEADER, VERT

TOOLS = Path(__file__).resolve().parents[1]
CACHE = TOOLS.parent / 'Saved' / 'Tests' / 'Coastal'
DTYPE = np.dtype([('v', '<12f'), ('c', '4B')])
WIND = vec(1., .07, .0)
BARK = -1
BLADE = 8


def side(d):
    return vec(-d[1], d[0], 0.)


def palette(*values):
    return tuple(rgb(v) for v in values)


def cone(a, b, x):
    t = sat((x-a)/(b-a))
    return t*t*(3.-2.*t)


def read(path):
    data = path.read_bytes()
    sig, nv, nt = HEADER.unpack_from(data)
    if sig != b'RIP1' or len(data) != HEADER.size + nv*VERT.size + 12*nt:
        raise ValueError(f'Bad Riptide binary geometry in {path.name}')
    v = np.frombuffer(data, dtype=DTYPE, offset=HEADER.size, count=nv)
    t = np.frombuffer(data, '<u4', offset=HEADER.size+nv*VERT.size).reshape(-1,3)
    return v['v'], v['c'], t


def occlude(vertices, faces, samples, reach, strength):
    """Apply local occlusion to solid wood. Masked leaves get their own
    orientation and canopy-depth shading when the crown is assembled.
    """
    src = TOOLS / 'Suits' / 'occlude.cpp'
    target = CACHE / 'coast_ao'
    if not target.is_file() or src.stat().st_mtime_ns > target.stat().st_mtime_ns:
        env = dict(os.environ, TMPDIR=str(CACHE), CLANG_MODULE_CACHE_PATH=str(CACHE/'Modules'))
        subprocess.run(['clang++', '-O3', '-std=c++17', src, '-o', target], env=env, check=True)
    file = write('coastal_ao', records(vertices), faces, CACHE)
    subprocess.run([target, file, str(samples), str(reach), str(strength)], check=True)
    _, colors, _ = read(file)
    vertices[:,12:15] = colors[:,:3]
    file.unlink()


def seal(a):
    """Close the final column without welding the UV seam."""
    return np.concatenate((a, a[:,:1]), axis=1)


def circle(n, phase=0.):
    return np.arange(n) * (tau/n) + phase


def frame(line, ref=None):
    """Find a transverse basis continuous through steeply curving roots."""
    tangent = unit(np.gradient(line, axis=0))
    if ref is None or abs(ref @ tangent[0]) > .935:
        ref = TRUE_NORTH if abs(tangent[0,1]) < .84 else UP
    ex = transport(tangent, ref)
    ey = np.cross(tangent, ex)
    return tangent, ex, ey


def choose(value, lod):
    return value[lod] if isinstance(value, tuple) else value


class Mesh:
    def __init__(self, stem, lod):
        self.stem = stem
        self.lod = lod
        self.name = stem + (f'_lod{lod}' if lod else '')
        self.hard = stem.startswith('wild_')
        self.pieces = []
        self.triangles = []
        self.annotations = []
        self.counts = {}
        self.total = 0

    def add(self, xyz, normals, uv, color, tile, wind, faces, group, rough=.81):
        # The foliage shader reads UV2.x as sway and UV2.y as a texture key.
        # Hard-surface bark uses texture 8 with zero emissive strength.
        xyz = np.asarray(xyz, float)
        v = np.empty(xyz.shape[:-1]+(16,))
        v[...,:3] = xyz
        v[...,3:6] = unit(np.asarray(normals, float))
        v[...,6:8] = uv
        v[...,8] = rough
        v[...,9] = 0.
        v[...,10] = .0 if self.hard else wind
        v[...,11] = (8 if tile == BARK else tile) if self.hard else tile
        v[...,12:15] = np.clip(np.round(color), 1., 255.)
        v[...,15] = 255
        v = v.reshape(-1,16)
        f = np.asarray(faces, dtype=np.int32).reshape(-1,3).copy()
        a, b, c = v[f,:3].transpose(1,0,2)
        projected = (np.cross(b-a,c-a)*v[f,3:6].sum(1)).sum(1)
        reverse = projected < 0.
        f[reverse] = f[reverse,::-1]
        if np.min(np.abs(projected)) < 1.e-13:
            raise ValueError(f'Collapsed {group} in {self.name}')
        self.pieces.append(v)
        self.annotations.append(group)
        self.triangles.append(f+self.total)
        self.total += len(v)
        self.counts[group] = self.counts.get(group,0)+len(f)

    def grid(self, xyz, normals, uv, color, tile, wind, group, rough=.81):
        self.add(xyz,normals,uv,color,tile,wind,grid_indices(*xyz.shape[:2]),group,rough)

    def disk(self, center, rim, normal, color, tile, group, wind=0., rough=.82):
        n = len(rim)
        idx = np.arange(n)
        a = circle(n)
        uv = np.vstack((np.stack((np.cos(a),np.sin(a)),1)*.49+.5, (.5,.5)))
        self.add(np.vstack((rim,center)),normal,uv,color,tile,wind,
                 np.stack((idx,(idx+1)%n,idx*0+n),1),group,rough)

    def tube(self, spine, radii, pigment, steps, sides, group, *, corrugation=.082,
             ellipse=1., seed=0., tile=BARK, wind=0., age='dry', cap=False,
             start_cap=False, flex=0., scars=0., ref=None, rough=.82):
        """A swept, gently fluted and weather-stained stem with aligned grain."""
        k = choose(steps,self.lod)
        if k <= 0:
            return
        n = choose(sides,self.lod)
        t = np.linspace(0.,1.,k+1)
        spine = np.asarray(spine)
        line = spline(spine,t) if len(spine)>2 else mix(spine[0],spine[1],t[:,None])
        radius = np.maximum(.0009, spline(np.asarray(radii)[:,None],t)[:,0])
        tangent, x, y = frame(line,ref)
        distance = np.r_[0.,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]
        a = circle(n)[None,:] + .072*np.sin(seed+t[:,None]*3.2)
        flank = (.57*np.sin(5*a+seed+1.6*t[:,None]) + .68*np.cos(3*a+2.*seed-2.7*t[:,None])
                 + .21*np.sin(9*a+3.1*seed-1.6*t[:,None]))
        rib = np.zeros_like(flank)
        if scars:
            # The shallow oblique collars are scars left by old blade sheaths.
            ring = (np.arange(k+1)[:,None] + np.sin(a+seed)*.52) * pi
            rib = np.cos(ring)
            line = line[:,None,:]+tangent[:,None,:]*(np.sin(a+seed)*.012)[:,:,None]
        else:
            line = line[:,None,:]
        width = radius[:,None]*(1.+corrugation*flank + scars*rib)
        delta = np.cos(a)[:,:,None]*x[:,None,:]+ellipse*np.sin(a)[:,:,None]*y[:,None,:]
        xyz = line+delta*width[:,:,None]
        normal = smooth_normals(xyz,unit(delta),.17)
        grain = mottling(xyz*2.7+seed*.54)
        sun = sat(.52+.70*normal[:,:,2])
        z = xyz[:,:,2]
        pigment = np.asarray(pigment,float)
        if pigment.ndim == 2:
            pigment = spline(pigment,t)[:,None,:]
        tone = .921 + .061*flank + .094*grain + .117*sun + .065*rib
        if age == 'tide':
            # Mud and sea algae collect on the lower exposed roots. Keep a
            # narrow, broken band of lighter salt just above the wet wood.
            level = z+.046*grain+.052*np.sin(xyz[:,:,0]*3.+xyz[:,:,1]*2.)
            damp = cone(.56,.04,level)
            wash = cone(.36,.265,level)*cone(.13,.25,level)
            pigment = mix(pigment,rgb(0x714832),(.37*damp)[:,:,None])
            moss = sat((grain+.54*sun-.17)*1.6)*cone(1.48,.10,level)
            pigment = mix(pigment,rgb(0x718049),(.59*moss)[:,:,None])
            tone += -.23*damp+.14*wash
        elif age == 'strand':
            pigment = mix(pigment,rgb(0x837254),
                           (sat(.54*grain+.52*sun)*cone(.68,.1,z))[:,:,None])
            tone += .123*grain+.11*flank+.102*rib
            tone *= .69+.31*cone(-.07,.28,z)
        elif age == 'bleached':
            pale = sat(sun*.55+.33*grain+.16*flank)
            pigment = mix(pigment,rgb(0xddcfb4),(.36*pale)[:,:,None])
            tone += .059*flank-.24*cone(.18,-.045,z)
        elif age == 'plain':
            tone = .945+.095*sun+.04*grain
        if self.lod > 1:
            tone *= .92
        color = pigment*tone[:,:,None]
        circumference = tau*np.median(radius)
        span = max(.058,min(1.,circumference*1.04))
        uv = np.meshgrid(np.linspace(0.,span,n+1)+seed*.28, distance*.85+seed*.63)
        self.grid(seal(xyz),seal(normal),np.stack(uv,-1),seal(color),tile,
                  wind+flex*t[:,None]**1.5,group,rough)
        if cap:
            self.disk(xyz[-1].mean(0),xyz[-1],tangent[-1],color[-1].mean(0)*1.05,
                      tile,group,wind+flex,rough)
        if start_cap:
            self.disk(xyz[0].mean(0),xyz[0],-tangent[0],color[0].mean(0),tile,group,wind,rough)

    def card(self, base, span, vector, color, tile, group, *, shape=(1,1),
             arch=0., cup=0., sway=.45, root=.0, deep=.71, tip=1.11, bias=.58):
        """Warp the island's masked leaf tiles over a cupped spray."""
        u, v = np.meshgrid(np.linspace(0.,1.,shape[0]+1), np.linspace(0.,1.,shape[1]+1))
        bend = arch*v*(1.-v)*4.-cup*(u*2.-1.)**2*(.68+.32*np.sin(pi*v))
        p = base+(u-.5)[:,:,None]*span+v[:,:,None]*vector+bend[:,:,None]*UP
        n = unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))
        if np.mean(n[:,:,2])<0.:
            n *= -1.
        n = unit(n+bias*UP+unit(span)*(u-.5)[:,:,None]*.44)
        shade = mix(deep,tip,v)*(.97+.05*np.sin(u*pi))
        wind = mix(root,sway,v)
        self.grid(p,n,np.stack((u,v),-1),color*shade[:,:,None],tile,wind,group)

    def blade(self, mid, across, widths, normal, tint, wind, group, *, fold=0.,
              ridge=1.13, tilt=.0):
        """Pointed ribbon or keeled blade. The final row is a single tip."""
        m = len(mid)-1
        cols = 3 if fold else 2
        u, v = np.meshgrid(np.linspace(-1.,1.,cols), np.arange(m)/m)
        span = across[:-1,None,:]*(widths[:-1,None]*u)[:,:,None]
        p = mid[:-1,None,:]+span-normal[:-1,None,:]*(fold*widths[:-1,None]*abs(u))[:,:,None]
        n = unit(normal[:-1,None,:]+across[:-1,None,:]*u[:,:,None]*fold+UP*tilt)
        uv = np.stack((u*.5+.5,v),-1)
        tone = .97+.034*u+(ridge-.97)*(1.-abs(u))
        tint = np.asarray(tint)
        colors = tint[:-1,None,:]*tone[:,:,None]
        f = grid_indices(m,cols)
        q = np.arange(cols-1)+(m-1)*cols
        end = np.stack((q,q+1,q*0+m*cols),1)
        self.add(np.vstack((p.reshape(-1,3),mid[-1])),np.vstack((n.reshape(-1,3),normal[-1]+UP*tilt)),
                 np.vstack((uv.reshape(-1,2),(.5,1.))),np.vstack((colors.reshape(-1,3),tint[-1])),
                 BLADE,np.r_[np.repeat(wind[:-1],cols),wind[-1]],np.vstack((f,end)),group)

    def arrays(self, samples):
        v = np.vstack(self.pieces)
        t = np.vstack(self.triangles)
        # AO uses the intact wood shell. In particular, masked leaf cards
        # must not cast rectangular patches across the bark.
        if samples>0 and self.lod<2:
            solid = np.ones(len(v),bool) if self.hard else (v[:,11]==BARK)
            if np.any(solid):
                wood = v[solid]
                lookup = np.cumsum(solid)-1
                faces = lookup[t[solid[t[:,0]]]]
                occlude(wood,faces,samples if self.lod==0 else max(8,samples//2),
                        .26 if self.hard else .42,.51 if self.hard else .41)
                v[solid] = wood
        return v,t

    def source_points(self, *groups):
        parts = [part[:,:3] for group,part in zip(self.annotations,self.pieces) if group in groups]
        return np.vstack(parts) if parts else np.empty((0,3))
