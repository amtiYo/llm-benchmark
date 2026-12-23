"""Original coastal gull anatomy in centimetres, +X towards the bill."""
from pathlib import Path
import plumage
import os,sys,subprocess
from math import *
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation
from tailor import Loom,v,unit,deriv,soft,curve,frame,blend,rot,mat,Surface,VERT
plumage.activate()
HERE=Path(__file__).resolve().parent
OUT=plumage.OUT
X,Y,Z=np.eye(3)
O=X*0.
seq=lambda n:np.linspace(0,1,n)
def coords(*args):return np.stack(np.broadcast_arrays(*args),axis=-1)
def surface(k,c=255,r=.76,g=.063):
    return mat(k,color=c,rough=r,grain=g,metal=0.)
down=surface('down')
face=surface('face')
mantle=surface('coverts')
tail=surface('tail')
black=surface('plain','272b2c',.41)
cream=surface('plain','f4f4ed')
horn=surface('plain','7b5d3b',.52)
yellow=surface('legs',r=.59,g=.13)
peach=surface('plain','dc9539',r=.62)
slate=surface('plain','b2bec6')
dark=surface('plain','31383d')
SHOULDER=v([5.7,4.7,3.8])
WRIST=v([7.4,33.,2.8])
HIP=v([-1.5,0,-4.32])
class Bird(Loom):
    def __init__(self,name,low=False):super().__init__('Gull'+name,low)
    def reflect(self):
        for rec in self.records:
            rec['pos'][:,1]*=-1
            rec['normal'][:,1]*=-1
    def move(self,p):
        for rec in self.records:rec['pos']+=p
    def dye(self,field):
        r=self.records[-1]
        r['rgba'][:,:3]=np.clip(r['rgba'][:,:3]*np.asarray(field).reshape(-1,3),0,255)
    def finish(self,low):
        if not low:return
        # The far assembly is created from these pieces in build.py.
        self.low=False
    def shell(self,rows,m,n=16,smooth=0,wrap=.5,fun=None,uvfn=None,caps=True):
        # Rows increase along X and give X, half-width, mid-height and
        # elliptical rise and fall. A sixth value shifts a section sideways.
        data=[]
        for row in rows:
            a=[0.,0.,0.,0.,row[3],0.]
            a[:len(row)]=row
            data.append(a)
        D=v(data)
        if smooth:D=PchipInterpolator(D[:,0],D,axis=0)(np.linspace(D[0,0],D[-1,0],smooth))
        x,ry,cz,up,dn,cy=[a[:,None] for a in D.T]
        angle=(np.linspace(0,tau,n+1)+wrap*pi)[None,:]
        u=np.cos(angle)
        d=np.sin(angle)
        y=cy+ry*u
        z=cz+np.where(d>=0,d*up,d*dn)
        p=coords(x,y,z)
        if fun is not None:p=fun(p,u,d)
        uv=coords((angle-angle[0,0])/tau,(x[-1]-x)/(x[-1]-x[0])) if uvfn is None else uvfn(x,u,d)
        N=unit(np.cross(deriv(p,1,True),deriv(p,0)))
        self.grid(p,m,N,uv=uv,wrap=True)
        if caps:
            self.disk(p[0],-X,m)
            self.disk(p[-1],X,m)
        return p,N
    def sheet(self,p,m,aim,uv=None,back=None,offset=.032,shine=1.,inside=.91,normal=None):
        p=v(p)
        n=unit(np.cross(deriv(p,1),deriv(p,0))) if normal is None else normal
        if n.reshape(-1,3).mean(axis=0)@v(aim)<0:n=-n
        self.grid(p,m,N=n,uv=uv,shade=shine)
        if back is not None:self.grid(p-n*offset,back,N=-n,uv=uv,shade=inside)
    def feather(self,a,b,c,width,m,aim=Z,back=None,rank=0.,compact=False,lean=0.,curve=.11):
        # Curved rachis with cambered vanes, skewed tips, and one overlapping edge.
        t=np.array([0,.42,.81,.97,1.]) if not compact else np.array([0,.67,.95,1.])
        t=t[:,None]
        a,b,c=v(a),v(b),v(c)
        mid=(1-t)**2*a+2*(1-t)*t*b+t**2*c
        across=unit(np.cross(deriv(mid,0),aim))
        f=np.linspace(-1,1,3)[None,:]
        w=np.array([.56,.95,1,.71,.18] if not compact else [.53,1,.77,.21])[:,None]
        spread=width*.5*w*(f+lean*f**2)
        p=mid[:,None,:]+across[:,None,:]*spread[...,None]
        p+=v(aim)*(curve*(1-f**2)+rank*w*(1.07+f))[...,None]
        uv=coords(.5+.5*f,t)
        self.sheet(p,m,aim,uv,back,shine=.86+.14*soft(t/.28)+0*f)

def torso(low=False):
    L=Bird('Body',low)
    rows=[
        (-20.,1.3,1.27,.64,.74),(-16.,3.2,1.08,1.84,1.73),
        (-12.,4.67,.61,3.37,3.57),(-6.,6.38,.29,5.1,5.37),
        (-1.,7.14,.20,6.12,6.76),(4.5,7.37,.64,6.21,7.41),
        (8.3,6.23,1.76,5.9,6.72),(11.2,4.96,2.81,5.24,5.33),
        (13.62,3.38,3.86,3.72,3.29),(14.79,1.81,4.31,2.3,2.1),(15.06,.17,4.65,.21,.23)]
    p,N=L.shell(rows if not low else rows[::2],down,n=L.lod(17,7),smooth=L.lod(16,0),caps=False)
    grayness=soft((N[:,:,2]-.14)*2.11)*soft((9-p[:,:,0])/7.)
    belly=.94+.055*soft(N[:,:,2]+.83)
    L.dye((1.-grayness[...,None]*v([.26,.209,.163]))*belly[...,None])
    if not low:
        for i,k in ((0,-X),(-1,X)):L.disk(p[i],k,down)
        for s in (-1,1):
            # Soft feathered breeches hide the top of each long shank.
            with L.at(HIP+Y*2.71*s,angles=(0,-18,0)):
                L.oval((-.71,0,-.8),(2.84,1.85,2.38),down,n=8,k=4)
        for i in range(12):
            q=i/11*2-1
            tip=v([-30.83+q*q*2.3,q*8.81,1.92-.57*q*q])
            stem=v([-12.9,q*2.11,.79])
            mid=v([-22.1,q*5.31,1.8+.16*abs(q)])
            L.feather(stem,mid,tip,2.37,tail,back=tail,rank=.091*np.sign(q),compact=True,curve=.12)
    else:
        p=v([[[-13,-3,1],[-13,3,1]],[[-28,-9,1.53],[-28,9,1.53]],[[-31,-7,1.7],[-31,7,1.7]]])
        L.sheet(p,down,Z,back=down)
    return L

def cheek(L,x,z,s):
    p=L.records[0]['pos'][L.faces[0]]
    a=p[:,0];b=p[:,1]-a;c=p[:,2]-a
    det=b[:,0]*c[:,2]-c[:,0]*b[:,2]
    inv=np.where(np.abs(det)>.0001,det,.0001)
    dx=x[...,None]-a[:,0];dz=z[...,None]-a[:,2]
    u=(dx*c[:,2]-dz*c[:,0])/inv
    w=(dz*b[:,0]-dx*b[:,2])/inv
    valid=(u>=0)&(w>=0)&(u+w<=1)&(np.abs(det)>.0001)
    return np.max(np.where(valid,s*(a[:,1]+u*b[:,1]+w*c[:,1]),0),axis=-1)

def eye(L,s):
    normal=unit([.27,s,.087])
    right=unit(np.cross(normal,Z));downward=np.cross(normal,right)
    r=np.array([.025,.50,.72,.91,1.])[:,None]
    t=np.linspace(0,tau,13)[None,:]
    u=r*np.cos(t);v0=r*np.sin(t)
    x=1.51+u*.653*s
    z=.56-v0*.622
    y=cheek(L,x,z,s)
    p=coords(x,s*(y+.017+.136*(1-r*r)),z)
    n=unit(normal+right*u[...,None]*.44+downward*v0[...,None]*.51)
    L.grid(p,surface('eye',r=.245,g=.015),N=n,uv=coords(.5+.5*u,.5+.5*v0),wrap=True)
    L.disk(p[0],normal,black)
    # Feathered ridge over the eye softens the transition into the skull.
    edge=p[-1,6:13]-normal*.027+Z*.044
    L.tube(edge,[.04,.086,.091,.113,.11,.08,.037],face,4,caps=False)

def bill(L):
    # The upper bill hooks over the lower at its tip. A recessed dark sliver
    # separates the two shells all the way back to the gape.
    upper=[(3.21,1.58,-1.03,1.42,.09),(4.6,1.41,-1.05,1.47,.08),
           (5.7,1.12,-1.14,1.22,.079),(7.7,.91,-1.22,1.11,.077),
           (9.34,.83,-1.23,1.14,.079),(10.23,.74,-1.36,1.07,.1),
           (11.01,.53,-1.63,.88,.26),(11.43,.27,-1.91,.54,.27),(11.55,.09,-2.14,.24,.14)]
    lower=[(3.24,1.51,-1.27,.09,1.07),(5.4,1.13,-1.34,.07,.87),
           (7.9,.95,-1.43,.07,.81),(9.12,.87,-1.44,.07,1.15),
           (10.13,.77,-1.56,.07,.77),(10.87,.52,-1.78,.07,.47),(11.19,.18,-2.05,.12,.19)]
    for upperhalf,data,key in [(1,upper,'bill'),(0,lower,'chin')]:
        u=lambda x:(x-3.23)/8.27
        def uv(x,c,d):
            h=np.where(d>0,d,d*.12) if upperhalf else np.where(d<0,d,d*.12)
            return coords(u(x),1-h if upperhalf else -h)
        p,N=L.shell(data,surface(key,r=.48,g=.088),n=10,wrap=-.5,uvfn=uv,caps=False)
        L.disk(p[-1],X,surface('plain','e9c46f',r=.48))
    L.shell([(x,w*.95,z-.105,.085,.085) for x,w,z,*_ in upper[:-1]],
            surface('plain','614325'),n=5,caps=False)

def head(low=False):
    L=Bird('Head',low)
    # Skull, forehead and mantle sweep back into a lower neck.
    rings=[(-7.96,1.91,2.34,-3.22),(-6.48,3.9,3.63,-3.01),(-4.56,4.73,4.26,-1.82),
           (-2.42,5.18,4.32,-.91),(-.49,5.38,4.08,-.43),(.63,5.24,3.84,-.23),
           (1.43,4.89,3.62,-.28),(2.39,4.12,3.24,-.47),(3.23,3.05,2.64,-.83),
           (3.77,1.74,1.65,-1.04),(3.99,.64,.61,-1.15)]
    if not low:
        L.loft(rings,face,n=17,smooth=0,angle=-pi)
        for s in (-1,1):eye(L,s)
        bill(L)
    else:
        L.loft([rings[k] for k in [0,2,4,7,10]],down,n=6)
        L.shell([(3.1,1.7,-1.26,1.41),(9.6,.89,-1.4,1.03),(11.5,.21,-2.1,.38)],peach,n=4,caps=False)
        for s in (-1,1):
            L.patch([1.42,s*3.59,.48],[1.11,1.09],black,[.31,s,.14])
    return L

def feet(low=False):
    L=Bird('Feet',low)
    for s in (-1,1):
        p=v([[-.31,2.78*s,.7],[-1.28,3.32*s,-3.44],[-1.96,3.7*s,-5.24],
             [-1.77,3.81*s,-6.27],[.58,4.09*s,-12.36],[.74,4.12*s,-13.22]])
        if low:
            L.tube(p[[0,2,5]],.73,peach,3,caps=False)
            pad=p[-1]+v([[0,0,-.22],[4.3,-2.2,-.68],[4.3,2.2,-.68]])
            L.mesh(pad,np.tile(Z,(3,1)),[[0,0],[1,0],[1,1]],[[0,1,2]],peach)
            continue
        L.tube(p,[.91,.65,.79,.69,.45,.72],yellow,7,caps=False)
        with L.at(p[-1],angles=(0,0,8.5*s)):
            digits=[]
            for j in [-1,0,1]:
                d=v([1-abs(j)*.25,j*.51,0])
                t=v([[0,0,.03],[1.24,0,-.26],[3.4,0,-.43],[5.01,0,-.57],[5.54,0,-.56]])
                t[:,:2]=t[:,0,None]*d[None,:2]
                L.tube(t,[.48,.46,.32,.21,.17],yellow,4,caps=False)
                L.tube([t[-1]-.13*d,t[-1]+.39*d-Z*.057,t[-1]+.78*d-Z*.197],[.171,.116,.032],horn,4,caps=False)
                digits.append(t)
            for i in (0,1):
                a=digits[i];b=digits[i+1]
                mid=.5*(a+b)
                mid[-1,:2]*=.74
                mid[-2,:2]*=.72
                mid[:,2]-=v([.15,.22,.21,.14,.12])
                p0=np.stack([a,mid,b])
                L.sheet(p0,yellow,Z,back=peach)
            L.tube([[.1,0,.25],[-.65,.21,-.37],[-1.12,.47,-.61]],[.27,.21,.13],yellow,4,caps=False)
            L.rod([-1.12,.47,-.61],[-1.58,.48,-.77],.126,horn,4,caps=False)
    return L
