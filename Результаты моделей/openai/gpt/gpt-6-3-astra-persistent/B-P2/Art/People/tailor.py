"""Purpose-built mesh, cloth and webbing tools for the Breakwater infantry.
Units are cm in the engine's frame. All mesh normals authored analytically or
from local derivatives. Triangle facing is derived from exported normals.
"""
import contextlib, struct
from dataclasses import dataclass, replace
from math import *
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.interpolate import PchipInterpolator
from fabric import OUT,uv_rect,TILES

def v(x): return np.asarray(x,dtype=float)
def unit(x):
    x=v(x)
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-10)
def rgb(value):
    if isinstance(value,str): return v(tuple(bytes.fromhex(value.strip('#'))))
    if np.ndim(value)==0: return v([value]*3)
    return v(value)
def rot(x=0,y=0,z=0): return Rotation.from_euler('xyz',[x,y,z],degrees=True).as_matrix()
def blend(a,b,t): return v(a)+(v(b)-v(a))*t
def curve(a,b,k=1): return np.sign(a)*np.abs(a)**b*k
def cl(a): return np.clip(a,0,1)
def soft(x): x=cl(x);return x*x*(3-2*x)
def first(v): return v.flat[0]
def frame(axis):
    axis=unit(axis)
    ref=[0,1,0] if abs(axis[1])<.9 else [1,0,0]
    x=unit(np.cross(ref,axis))
    return np.stack((x,np.cross(axis,x),axis),axis=-1)
def euler(yaw=0,pitch=0,roll=0):return rot(roll,-pitch,yaw)
def delta(p,axis=0):
    return unit(np.diff(p,axis=axis))
def deriv(p,axis=0,wrap=False):
    dp=delta(p,axis)
    dp=np.moveaxis(dp,axis,0)
    if wrap:
        d= np.concatenate((dp[-1:],dp),axis=0)+np.concatenate((dp,dp[:1]),axis=0)
    else:
        d=np.concatenate((dp[:1],dp),axis=0)+np.concatenate((dp,dp[-1:]),axis=0)
    return np.moveaxis(unit(d),0,axis)
def mix(a,b,x): return np.asarray(a)*(1-x)+np.asarray(b)*x

@dataclass(frozen=True)
class Surface:
    tex:str='white'
    color:tuple=(250,250,250)
    rough:float=.77
    metal:float=0
    glow:float=0
    grain:float=.53
    uv:tuple=(0.,0.,1.,1.)
    def tint(self,f): return replace(self,color=tuple(np.clip(rgb(self.color)*f,0,255)))
    def crop(self,x,y,w,h): return replace(self,uv=(x,y,w,h))
def mat(key,tint=1,rough=None,metal=None,grain=None,color=None,glow=0,crop=None):
    if isinstance(key,Surface): return key.tint(tint)
    if key not in TILES:
        if color is None:color=key
        key='metal'
    if color is None:color=255
    if rough is None:rough=dict(metal=.59,mold=.61,boot=.72,jersey=.82,pad=.68,optic=.105,radio=.52).get(key,.85)
    if metal is None:metal=.55 if key=='optic' else 0
    if grain is None:grain=.02 if key=='optic' else .58
    out=Surface(key,tuple(np.clip(rgb(color)*tint,0,255)),rough,metal,glow,grain)
    if crop:out=out.crop(*crop)
    return out

# Coated and molded hardware. The flexible palette comes from Man*.png.
iron=mat('4a4b49',rough=.38,metal=.72)
bolt=mat('aaa99f',rough=.33,metal=.78)
rubber=mat('2f302e',rough=.71)
ebony=mat('1e2020',rough=.58)
plastic=mat('3d403e',rough=.54)
harness=mat('band',.94)
thread=mat('gear')

VERT=np.dtype([('pos','<3f4'),('normal','<3f4'),('uv','<2f4'),('rgba','4u1'),('prop','<4f4')])
class Loom:
    def __init__(self,name,low=False):
        self.name=name
        self.low=low
        self.detailed=not low
        self.offset=np.zeros(3);self.frame=np.eye(3)
        self.nv=0;self.nt=0
        self.records=[]
        self.faces=[]
    def lod(self,hi,lo):return lo if self.low else hi
    @contextlib.contextmanager
    def at(self,p=(0,0,0),R=None,angles=None):
        a,b=self.offset,self.frame
        self.offset=a+b@v(p)
        if angles is not None:R=rot(*angles)
        if R is not None:self.frame=b@R
        yield
        self.offset,self.frame=a,b
    def mesh(self,points,normals,uv,tri,material,shade=1):
        m=material if isinstance(material,Surface) else mat(material)
        p=v(points).reshape(-1,3)
        n=unit(v(normals).reshape(-1,3))
        u=v(uv).reshape(-1,2)
        t=np.asarray(tri,np.int32).reshape(-1,3)
        bad=np.linalg.norm(n,axis=1)<.01
        if bad.any():
            n[bad]=[0,0,1]
        r=np.empty(len(p),dtype=VERT)
        r['pos']=p@self.frame.T+self.offset
        r['normal']=n@self.frame.T
        origin,size=uv_rect(m.tex)
        r['uv']=origin+size*(cl(u)*v(m.uv[2:])+v(m.uv[:2]))
        r['rgba'][:,:3]=np.clip(v(m.color)*v(shade).reshape(-1,1),0,255).astype(np.uint8)
        r['rgba'][:,3]=255
        r['prop']=(m.rough,m.metal,m.glow,m.grain)
        self.records.append(r)
        self.faces.append((t+self.nv).astype('<u4'))
        self.nv+=len(p);self.nt+=len(t)
    def grid(self,P,m,N=None,uv=None,wrap=False,flip=False,shade=1):
        P=v(P);R,C=P.shape[:2]
        if N is None:
            N=unit(np.cross(deriv(P,1,wrap),deriv(P,0)))
        if flip:N=-N
        if uv is None:
            uv=np.stack(np.meshgrid(np.linspace(0,1,C),np.linspace(0,1,R)),axis=-1)
        ids=np.arange(R*C).reshape(R,C)
        i=ids[:-1,:-1].ravel()
        t=np.stack([i,i+1,i+1+C,i,i+C+1,i+C],axis=-1).reshape(-1,3)
        self.mesh(P,N,uv,t,m,shade)
    def disk(self,pts,n,m,shade=1):
        p=v(pts)
        if np.linalg.norm(p[-1]-p[0])<1e-5:p=p[:-1]
        center=np.mean(p,axis=0)
        q=np.concatenate([center[None],p],axis=0)
        if np.ndim(n)==1:n=np.broadcast_to(n,q.shape)
        span=q-center
        axis=np.argsort(np.ptp(q,axis=0))[-2:]
        uv=.5+span[:,axis]/np.maximum(.001,np.ptp(q,axis=0)[axis])
        uv[:,1]=1-uv[:,1]
        idx=np.arange(len(p))+1
        self.mesh(q,n,uv,np.stack([np.zeros_like(idx),idx,np.roll(idx,-1)],axis=-1),m,shade)
    def loft(self,levels,m,n=18,shape=1,deform=None,angle=0,caps=(True,True),smooth=0,shade=None):
        # Bottom to top sections z, radial X/Y, center X/Y, optional exponent,
        # squash/stretch per ring. 1 = ellipse, .5 = padded rectangle.
        rows=[]
        for r in levels:
            c=[0,1,1,0,0,shape]
            c[:len(r)]=r
            rows.append(c)
        rows=v(rows)
        if smooth>0:
            z=rows[:,0]
            f=PchipInterpolator(z,rows,axis=0)
            rows=f(np.linspace(z[0],z[-1],smooth))
        z,rx,ry,cx,cy,expo=[e[:,None] for e in rows.T]
        az=np.linspace(-pi,pi,n+1)[None,:]+angle
        x=cx+curve(np.cos(az),expo)*rx
        y=cy+curve(np.sin(az),expo)*ry
        zz=np.broadcast_to(z,x.shape).copy()
        aa=np.broadcast_to(az,x.shape).copy()
        if deform:
            x,y,zz=deform(x,y,zz,aa)
        P=np.stack([x,y,zz],axis=-1)
        uv=np.stack([1-(aa-pi*-1-angle)/(2*pi),1-(np.broadcast_to(z,x.shape)-z[0])/(z[-1]-z[0])],axis=-1)
        surface=m if isinstance(m,Surface) else mat(m)
        if surface.tex=='camo':
            # Maintain a common print scale and vary the cut between paired
            # limbs. Align each lower-detail mesh to the same bolt of fabric.
            seed=sum((i+13)*ord(ch) for i,ch in enumerate(self.name))
            sx=(seed*.75487766+self.offset[0]*.10337)%1
            sy=(seed*.5698403+self.offset[1]*.1629)%1
            w=min(1.,pi*(rx.max()+ry.max())/58.)
            h=min(1.,float(z[-1,0]-z[0,0])/58.)
            uv[...,0]=(1-w)*sx+w*uv[...,0]
            uv[...,1]=(1-h)*sy+h*uv[...,1]
        if shade is None:shade=1
        elif callable(shade):shade=shade(x,y,zz,aa)
        self.grid(P,m,uv=uv,wrap=True,shade=shade)
        if caps[0]:self.disk(P[0],[0,0,-1],m)
        if caps[1]:self.disk(P[-1],[0,0,1],m)
        return P
    def oval(self,p,r,m,n=None,k=None,shape=1,R=None):
        n=n or self.lod(12,7);k=k or self.lod(8,5)
        with self.at(p,R):
            a=np.linspace(-pi/2+.03,pi/2-.03,k+1)[:,None]
            b=np.linspace(-pi,pi,n+1)[None,:]
            co=np.cos(a)
            x=curve(np.cos(b)*co,shape)
            y=curve(np.sin(b)*co,shape)
            z=np.broadcast_to(curve(np.sin(a),shape),x.shape)
            P=np.stack([x,y,z],axis=-1)*v(r)
            N=unit(np.stack([curve(x,2/shape-1),curve(y,2/shape-1),curve(z,2/shape-1)],axis=-1)/v(r))
            self.grid(P,m,N=N,wrap=True)
            self.disk(P[0],[0,0,-1],m)
            self.disk(P[-1],[0,0,1],m)
    def tube(self,points,r,m,n=None,caps=True,closed=False,samples=None,flatten=1):
        P=v(points)
        if closed and np.linalg.norm(P[0]-P[-1])>.001:P=np.concatenate([P,P[:1]])
        if samples:
            t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
            tt=np.linspace(0,t[-1],samples)
            P=PchipInterpolator(t,P,axis=0)(tt)
            if np.ndim(r)>0 and len(r)==len(t):r=np.interp(tt,t,r)
        n=n or self.lod(6,4)
        dp=deriv(P,axis=0,wrap=closed)
        e1=frame(dp[0])[:,0]
        u=[]
        for d in dp:
            e1=e1-d*np.dot(e1,d)
            if np.linalg.norm(e1)<.001:e1=frame(d)[:,0]
            e1=unit(e1)
            u.append(e1)
        u=v(u)
        vv=np.cross(dp,u)
        theta=np.linspace(0,2*pi,n+1)[None,:,None]
        norm=u[:,None]*np.cos(theta)+vv[:,None]*np.sin(theta)*flatten
        Q=P[:,None]+norm*v(r).reshape(-1,1,1)
        self.grid(Q,m,N=unit(norm),wrap=True)
        if caps and not closed:
            self.disk(Q[0],-dp[0],m)
            self.disk(Q[-1],dp[-1],m)
        return Q
    def rod(self,a,b,r,m,n=None,caps=True):
        self.tube([a,b],r,m,n,caps=caps)
    def block(self,p,size,m,bevel=.22,R=None,angles=None,roundness=1):
        half=v(size)*.5
        b=min(bevel,float(np.min(half)*.93))
        b=b if not self.low else 0
        c=half-b
        # Flat sides share no normals with other sharp edges. Rounded edges
        # are tangent to each adjoining face.
        with self.at(p,R,angles):
            for axis in range(3):
                i,j=(axis+1)%3,(axis+2)%3
                for sign in (-1,1):
                    if b:
                        X=np.array([-half[i],-c[i],c[i],half[i]])
                        Y=np.array([-half[j],-c[j],c[j],half[j]])
                    else:X=np.array([-half[i],half[i]]);Y=np.array([-half[j],half[j]])
                    x,y=np.meshgrid(X,Y)
                    P=np.empty((*x.shape,3))
                    P[...,axis]=sign*half[axis];P[...,i]=x;P[...,j]=y
                    if b:
                        q=np.clip(P,-c,c)
                        N=unit(P-q)
                        P=q+N*b
                    else:
                        N=np.zeros_like(P)
                        N[...,axis]=sign
                    if axis==1:uv=np.stack([.5+sign*P[...,0]/size[0],.5-P[...,2]/size[2]],axis=-1)
                    elif axis==0:uv=np.stack([.5-sign*P[...,1]/size[1],.5-P[...,2]/size[2]],axis=-1)
                    else:uv=np.stack([.5-P[...,1]/size[1],.5-P[...,0]/size[0]],axis=-1)
                    self.grid(P,m,N=N,uv=uv)
    def patch(self,p,size,m,normal=(1,0,0),up=(0,0,1),bend=0,n=2):
        """Lettering oriented for the corresponding Unreal camera view."""
        p,N=v(p),unit(normal)
        h=unit(np.cross(N,up))
        down=np.cross(N,h)
        u,vv=np.meshgrid(np.linspace(-.5,.5,n),[-.5,.5])
        P=p+u[...,None]*h*size[0]+vv[...,None]*down*size[1]-N*(4*bend*u[...,None]**2)
        self.grid(P,m)
    def band(self,points,width,m,cross=(0,0,1),thick=.24,hem=0,closed=False,flip=False):
        """Ribbon following a path with fixed transverse orientation."""
        p=v(points)
        if closed and np.linalg.norm(p[0]-p[-1])>.001:p=np.concatenate([p,p[:1]])
        along=deriv(p,0,closed)
        outside=unit(np.cross(along,v(cross)))
        if flip:outside=-outside
        transverse=unit(np.cross(outside,along))
        w=v(width).reshape(-1,1)*.5
        a=p+transverse*w
        b=p-transverse*w
        dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
        x,y=np.meshgrid(dist/dist[-1],[0,1])
        self.grid(np.stack([a,b]),m,N=np.stack([outside,outside]),uv=np.stack([x,y],axis=-1))
        if thick and not self.low:
            a2=a-outside*thick;b2=b-outside*thick
            self.grid(np.stack([a2,b2]),m,N=-np.stack([outside,outside]))
            self.grid(np.stack([a2,a]),m,N=np.stack([transverse,transverse]))
            self.grid(np.stack([b2,b]),m,N=-np.stack([transverse,transverse]))
            if not closed:
                for i in [0,-1]:
                    self.grid([[a[i],b[i]],[a2[i],b2[i]]],m,N=np.tile(along[i]*(-1 if i==0 else 1),(2,2,1)))
        if hem and not self.low:
            self.tube(a,hem,m,n=4,caps=not closed,closed=closed)
            self.tube(b,hem,m,n=4,caps=not closed,closed=closed)
    def belt(self,z,rx,ry,width,m,cx=0,cy=0,shape=.9,angle=(0,2*pi),n=None,thick=.4):
        n=n or self.lod(18,9)
        t=np.linspace(angle[0],angle[1],n+1)
        P=np.stack((cx+rx*curve(np.cos(t),shape),cy+ry*curve(np.sin(t),shape),np.full(n+1,z)),axis=-1)
        self.band(P,width,m,thick=thick,closed=angle==(0,2*pi))
    def plate(self,outline,back,front,m,bevel=.16,bend=0,center=(0,0),patch=None):
        """Chamfered shield or raised patch. Outline = local +Y, +Z."""
        yz=v(outline)+v(center)
        yc=np.mean(yz,axis=0)
        half=np.maximum(.01,np.ptp(yz,axis=0)*.5)
        if self.low:bevel=0
        b=min(bevel,(front-back)*.95,min(half)*.5)
        def poly(x,r=0):
            q=(yz-yc)*(1-r/half)+yc
            return np.c_[x-bend*((q[:,0]-yc[0])/half[0])**2,q]
        rear=poly(back)
        rim=poly(front-b)
        cap=poly(front,b)
        def seal(a,b):
            p=np.stack([a,b])
            p=np.concatenate([p,p[:,0:1]],axis=1)
            self.grid(p,m,wrap=True)
        if np.cross(np.r_[0,yz[1]-yz[0]],np.r_[0,yz[2]-yz[1]])[0]<0:
            rear=rear[::-1];rim=rim[::-1];cap=cap[::-1]
        seal(rear,rim)
        if b>0:seal(rim,cap)
        self.disk(rear,[-1,0,0],m)
        q=np.r_[np.mean(cap,axis=0,keepdims=True),cap]
        q[0,0]=front
        N=unit(np.c_[np.ones(len(q)),2*bend*(q[:,1]-yc[0])/half[0]**2,np.zeros(len(q))])
        uv=.5-(q[:,1:]-yc)/(2*half)
        t=np.arange(1,len(q))
        self.mesh(q,N,uv,np.stack([np.zeros_like(t),t,np.roll(t,-1)],axis=-1),patch or m)
    def write(self,path=None,ao=None):
        name=self.name+('Low' if self.low else '')
        path=path or OUT/(name+'.bwm')
        r=np.concatenate(self.records)
        f=np.concatenate(self.faces)
        assert np.isfinite(r['pos']).all() and np.isfinite(r['normal']).all()
        assert np.min(np.linalg.norm(r['normal'],axis=1))>.99
        if ao is not None:r['rgba'][:,:3]=np.clip(r['rgba'][:,:3]*np.asarray(ao).reshape(-1,1),0,255)
        p=r['pos'][f]
        n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        ok=np.linalg.norm(n,axis=1)>1.e-6
        flip=np.sum(n*np.sum(r['normal'][f],axis=1),axis=1)<0
        f[flip]=f[flip][:,[0,2,1]]
        f=f[ok]
        with open(path,'wb') as fp:
            fp.write(struct.pack('<4sII',b'BWM1',len(r),len(f)*3))
            r.tofile(fp);f.tofile(fp)
        print('%-20s %6d verts %6d tris'%(name,len(r),len(f)),flush=True)
        return len(f)

def load(path):
    with open(path,'rb') as fp:
        tag,n,k=struct.unpack('<4sII',fp.read(12))
        assert tag==b'BWM1'
        r=np.fromfile(fp,VERT,n)
        faces=np.fromfile(fp,'<u4',k).reshape(-1,3)
    return r,faces

def cloth(levels,seed=1,scale=.55,pitch=4.5,zone=None):
    """Fold field combining localized oblique creases, bunching and darts."""
    rng=np.random.default_rng(seed)
    zmin,zmax=levels[0][0],levels[-1][0]
    intensity=lambda z:1 if zone is None else zone(z)
    count=round((zmax-zmin)/pitch)
    center=zmin+(np.arange(count)+.5+rng.uniform(-.25,.25,count))*pitch
    lean=rng.uniform(-.32,.32,count)
    twist=rng.uniform(0,2*pi,count)
    amp=rng.uniform(.63,1.22,count)
    def warp(x,y,z,a):
        folds=np.zeros_like(z)
        offsets=np.zeros_like(z)
        for j,c in enumerate(center):
            angle=a-twist[j]
            line=(z-c+lean[j]*y+1.1*np.cos(2*angle)+.38*np.sin(4*angle))/pitch
            vis=.18+.82*(.5+.5*np.cos(angle))**.45
            folds+=amp[j]*vis*(1.15*np.exp(-(line/.27)**2)-.82*np.exp(-((line-.34)/.21)**2))
            offsets+=amp[j]*vis*np.exp(-((line-.24)/.28)**2)*.24
        zscale=scale*intensity(z)
        folds+=.35*np.sin(7*a+.18*z)+.27*np.cos(4*a-.14*z)+.13*np.cos(11*a+.35*z)
        r=folds*zscale
        return x+r*np.cos(a),y+r*np.sin(a),z-zscale*offsets
    return warp
