"""Parametric skin, countershading and wet material helpers.

The sculpting functions work in metres. Only the shared offline mesh builder
uses millimetres. All detail is encoded on the original generated geometry.
"""
import os
from pathlib import Path
import sys
import numpy as np
from scipy.interpolate import PchipInterpolator
from math import pi, sin, cos

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
CACHE = PROJECT / 'Saved' / 'Tests' / 'Marine'
CACHE.mkdir(exist_ok=True, parents=True)
os.environ['TMPDIR'] = str(CACHE)
sys.dont_write_bytecode = True
sys.path.insert(0,str(HERE.parent/'Suits'))
import model
from model import Mesh, Surface, unit, orbit, basis, face_axes
model.CACHE = CACHE
FORGE = model.OUT
WET = Surface('29353d', .28, .015, tex=5)
EYE = Surface('0a1013', .109, .091, tex=5)
GLINT = Surface('bbcfd6', .13, .007, .38, 5)
STONE = Surface('625950', .68, .01, tex=6)
UP = face_axes('xy')


def ease(a,b,x):
    t = np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)


def mix(a,b,q):
    return np.asarray(a)*(1.-q)+np.asarray(b)*q


def tint(a,b,q):
    return mix(a,b,np.asarray(q)[...,None])


def gauss(x):
    return np.exp(-x*x)


def combine(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),axis=-1)


def sample(stations,t):
    v=np.asarray(stations,float)
    return np.moveaxis(PchipInterpolator(v[:,0],v[:,1:])(t),-1,0)


def grain(x,y,z,seed=13):
    """Continuous signed mottling. Average across octaves for smoother skin."""
    p=np.asarray(x)+.73*seed
    q=np.asarray(y)-.45*seed
    r=np.asarray(z)+.23*seed
    s=np.sin(.96*p+1.93*q-.75*r)+np.cos(q-1.6*p-r*1.35)
    h=np.sin(1.69*r+.61*p-.78*q+1.23*np.sin(1.25*r-q))
    return (s+1.15*h+np.cos(.75*p-q*.81+1.04*r+1.6*h))* .334


def coat(m,idx,color,rough=None):
    """Paint the two duplicated sides of a UV seam identically."""
    v=m.v[idx]
    c=np.asarray(color)
    v[:,12:]=np.concatenate((c,c[:,:1]),axis=1).reshape((-1,3))
    if rough is not None:
        r=np.broadcast_to(rough,c.shape[:2])
        v[:,8]=np.concatenate((r,r[:,:1]),axis=1).ravel()


def skin(m,p,color,rough=.29,mat=WET,caps=True):
    """An oriented sweep with a continuous per-vertex finish at the seam."""
    idx=len(m.v)
    m.sweep(p*1000.,mat,True,caps)
    color=np.broadcast_to(color,p.shape)
    coat(m,idx,color,rough)
    if caps:
        for i,k in ((idx+1,0),(idx+2,-1)):
            m.v[i][:,12:]=np.vstack((color[k],color[k].mean(axis=0)))
            if np.ndim(rough)>0:
                row=np.broadcast_to(rough,p.shape[:2])[k]
                m.v[i][:,8]=np.r_[row,row.mean()]


def ball(m,point,radii,mat,n=10,h=6,shape=1.):
    m.ball(np.asarray(point)*1000.,np.asarray(radii)*1000.,mat,n,h,shape)


def line(m,path,radii,mat,n=6,samples=0,up=None,flat=1.):
    m.pipe(np.asarray(path)*1000.,np.asarray(radii)*1000.,mat,n,up=up,samples=samples,flat=flat)


def spot(m,point,normal,radii,mat,n=9,h=5,power=.91):
    with m.at(np.asarray(point)*1000.,basis(normal)):
        m.ball((0,0,0),np.asarray(radii)*1000.,mat,n,h,power)


def normal(func,x,t):
    dx=func(x+.00035,t)-func(x-.00035,t)
    dt=func(x,t+.00035)-func(x,t-.00035)
    return unit(np.cross(dt,dx))


def save(m,name,lod=0,ao=36,reach=.08,weight=.41,stage=False):
    """Publish a checked mesh atomically. Diagnostic builds stay in Saved."""
    suffix=f'_lod{lod}' if lod else ''
    return m.write(name+suffix,ao=ao,reach=reach,weight=weight,
                   prefix='marine_',target=CACHE if stage else FORGE)
