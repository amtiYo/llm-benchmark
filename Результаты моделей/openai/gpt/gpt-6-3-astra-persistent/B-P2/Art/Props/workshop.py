"""Static scenery builder. Framed wood, formed metal, raised placards and profiles."""
from pathlib import Path
import sys,os,math,random,tempfile,subprocess
from math import *
import numpy as np
from scipy.spatial.transform import Rotation
HERE=Path(__file__).resolve().parent
PEOPLE=HERE.parent/'People'
ROOT=HERE.parents[1]
OUT=ROOT/'Content'/'Models'
LOD=ROOT/'Art'/'World'/'LOD'
sys.path.insert(1,str(PEOPLE))
from tailor import Loom, Surface, mat, replace, rot, frame, v, unit, blend, cl, soft, curve, load, deriv, mix
import atlas
atlas.install()

X=v([1,0,0]);Y=v([0,1,0]);Z=v([0,0,1]);O=X*0
def paint(value,rough=.59,metal=.13,wear=.64,tex='metal',glow=0,crop=None):
    return mat(tex,rough=rough,metal=metal,grain=wear,color=value,glow=glow,crop=crop)
def cloth(value,rough=.84,wear=.66,tex='cloth'):return paint(value,rough,0,wear,tex)
def orig(key,rough=.72,metal=0,wear=.48,tint=1):return mat(key,tint,rough=rough,metal=metal,grain=wear)
def surface(value):
    if isinstance(value,Surface):return value
    if isinstance(value,str) and value in atlas.TILES:return orig(value)
    return paint(value)

Steel=paint('878987',.46,.63)
Galv=paint('b9b8ad',.43,.68)
Bolt=paint('d5d2c1',.39,.69)
Iron=paint('515452',.52,.62)
Pewter=paint('737774',.6,.47)
Gasket=paint('343635',.79,.02)
Obsidian=paint('212425',.78,.02)
Rubber=paint('353432',.76,0)
Ivory=paint('dad6c8',.59,.07)
Primer=paint('854f3b',.81,.18)
Ruddy=paint('9a4c35',.66,.25)
Oxide=paint('a14331',.64,.24)
Navy=paint('3b5365',.62,.21)
Olive=paint('7b7b59',.72,.14)
Khaki=paint('a08963',.73,.11)
Field=paint('555d48',.74,.19)
Saffron=paint('d7a745',.58,.15)
Green=paint('486864',.7,.15)
Cream=paint('e1dcca',.68,.06)
Red=paint('c14135',.56,.19)
Wood=orig('planks',rough=.81)
Concrete=orig('concrete',rough=.89)
Window=orig('windscreen',.19,.47,.1)
Burn=orig('burn',.85,.26,.81)
Rust=paint('ad7253',.76,.31)
Wet=paint('94b3b0',.18,.34,.1)
Glass=paint('abb8b4',.16,.19,.09)
Amb=paint('e0a542',.28,.21,.23)
Black=paint('17191a',.82,.05)
Slate=paint('4d5a5c',.66,.16)
Light=paint('e1dccd',.25,.25,.16,glow=.62)

def basis(n,up=Z):
    n=unit(n)
    u=unit(np.cross(n,up))
    if np.linalg.norm(u)<.1:u=X
    return u,unit(np.cross(n,u))
def woodcut(seed,ratio=.12,span=.9):
    # Source planks are horizontal after transposition.
    rng=random.Random(seed)
    j=rng.randrange(9)
    ratio=min(.088,max(.022,ratio))
    y=j/9+.014+rng.uniform(0,max(.005,.086-ratio))
    return Wood.crop(rng.uniform(.012,1-span-.01),min(y,.996-ratio),span,ratio).tint(rng.uniform(.79,1.08))
def fade(value,k):
    s=surface(value)
    return replace(s,color=tuple(np.clip(v(s.color)*k,0,255)))
def az(a):return v((cos(a),sin(a),0))

class Kit(Loom):
    def __init__(self,name,level,prefix='Kit'):
        super().__init__(prefix+name,level>0)
        self.level=level;self.hi=level==0;self.mid=level<=1;self.far=level==2
        self.r=random.Random(sum((i+14)*ord(c) for i,c in enumerate(name)))
        self.radius=21
        self.strength=.38
    def pick(self,a,b,c):return [a,b,c][self.level]
    def face(self,points,m,N=None,uv=None,shade=1):
        p=v(points);n=len(p)
        if N is None:N=unit(np.cross(p[1]-p[0],p[2]-p[0]))
        if np.ndim(N)==1:N=np.tile(N,(n,1))
        if uv is None:
            e,f=basis(np.mean(N,axis=0))
            xy=np.c_[p@e,p@f]
            uv=(xy-xy.min(axis=0))/np.maximum(np.ptp(xy,axis=0),.0001)
        idx=np.arange(1,n-1)
        tri=np.stack([np.zeros_like(idx),idx,idx+1],axis=1)
        self.mesh(p,N,uv,tri,surface(m),shade)
    def rect(self,p,width,height,m,n=X,up=Z,two=False,shade=1):
        u,d=basis(n,up)
        a,b=u*width*.5,d*height*.5
        points=[p-a-b,p+a-b,p+a+b,p-a+b]
        self.face(points,m,n,[(0,0),(1,0),(1,1),(0,1)],shade)
        if two:self.face(points,m,-v(n),[(1,0),(0,0),(0,1),(1,1)],shade)
    def disc(self,p,r,m,n=X,sides=None,ry=None,up=Z):
        sides=sides or self.pick(17,9,6)
        u,d=basis(n,up)
        a=np.linspace(0,2*pi,sides,endpoint=False)
        points=v(p)+np.cos(a[:,None])*u*r+np.sin(a[:,None])*d*(ry or r)
        self.face(points,m,n,np.c_[.5+.5*np.cos(a),.5+.5*np.sin(a)])
    def box(self,p,size,m,b=0,R=None,angles=None,skip=None,top=None,jitter=.0):
        """One-segment chamfer with independent lambertian edge normals."""
        mat0=surface(m)
        half=v(size)*.5
        if jitter:mat0=fade(mat0,self.r.uniform(1-jitter,1+jitter))
        b=max(0,min(float(min(half)*.89),b)) if not self.far else 0
        h=half-b
        axes=np.eye(3)
        with self.at(p,R,angles=angles):
            for i,n in enumerate(axes):
                for sign in (-1,1):
                    face=sign*(i+1)
                    if skip and face in skip:continue
                    normal=n*sign
                    style=top if top and face==3 else mat0
                    a,d=basis(normal)
                    if mat0.tex in ('planks','beam','cable'):
                        # Keep the grain parallel to the longest dimension.
                        if np.abs(a@h)<np.abs(d@h):a,d=d,-a
                    u=a*np.abs(a@h)
                    w=d*np.abs(d@h)
                    c=normal*half[i]
                    uv=[(0,0),(1,0),(1,1),(0,1)]
                    if self.name.startswith('Dock') and mat0.tex in ('concrete','metal','clad'):
                        # Short fascia strips sample the same scale of grime
                        # as a large slab, without stretching tiny details.
                        span=np.abs([a@h,d@h])
                        wh=np.maximum(.042,span/max(.01,max(span)))
                        uv=(v(uv)-.5)*wh+.5
                    self.face([c-u-w,c+u-w,c+u+w,c-u+w],style,normal,uv,1 if face!=-3 else .91)
            if not b:return
            for i in range(3):
                j=(i+1)%3;k=(i+2)%3
                for a in (-1,1):
                    for d in (-1,1):
                        u=axes[i]*a;w=axes[j]*d
                        pt=u*h[i]+w*h[j]
                        q=axes[k]*h[k]
                        self.face([pt-q+u*b,pt+q+u*b,pt+q+w*b,pt-q+w*b],mat0,unit(u+w),
                                  [(.1,.45),(.9,.45),(.9,.55),(.1,.55)],1.08)
            for x in (-1,1):
                for y in (-1,1):
                    for z in (-1,1):
                        s=v((x,y,z));pt=h*s
                        self.face([pt+X*b*x,pt+Y*b*y,pt+Z*b*z],mat0,unit(s),[(.43,.45),(.55,.45),(.5,.53)],1.09)
    def beam(self,a,b,w,h,m,bevel=0,normal=Z):
        along=unit(v(b)-v(a))
        if np.abs(along@normal)>.992:normal=Y
        side=unit(np.cross(normal,along))
        up=np.cross(along,side)
        r=np.stack([along,side,up],axis=-1)
        self.box((v(a)+v(b))*.5,(np.linalg.norm(v(b)-v(a)),w,h),m,bevel,R=r)
    def bar(self,p,dims,m,angle,bevel=0):self.box(p,dims,m,bevel,angles=angle)
    def pipe(self,path,r,m,sides=None,closed=False,samples=None,caps=True):
        self.tube(path,r,surface(m),n=sides or self.pick(7,5,4),caps=caps,closed=closed,samples=samples)
    def pin(self,p,r,h,m,n=X,sides=None):
        sides=sides or self.pick(7,5,4)
        self.rod(p,v(p)+v(n)*h,r,surface(m),sides)
    def strip(self,pts,wide,m,cross=Z,flip=False,back=False):
        self.band(pts,wide,surface(m),cross=cross,thick=.24 if back else 0,flip=flip)
        if back and self.low:
            out=unit(np.cross(deriv(v(pts),0),cross))
            self.band(v(pts)+out*(.29 if flip else -.29),wide,surface(m),cross=cross,thick=0,flip=not flip)
    def lathe(self,p,profile,m,n=18,axis=Z,cols=None,flat=False,caps=True):
        """Rotational sweep with independently colored rings and sharp folds."""
        e1,e2=frame(axis)[:,:2].T
        a=np.linspace(0,2*pi,n+1)
        z,r=v(profile).T
        P=v(p)+v(axis)*z[:,None,None]+r[:,None,None]*(np.cos(a[:,None])*e1+np.sin(a[:,None])*e2)
        uv=np.stack(np.meshgrid(a/(2*pi),1-(z-z.min())/max(.001,np.ptp(z))),axis=-1)
        if flat or cols:
            for j in range(len(P)-1):
                self.grid(P[j:j+2],surface(cols[j] if cols else m),uv=uv[j:j+2],wrap=True)
        else:self.grid(P,surface(m),uv=uv,wrap=True)
        if caps:
            self.disk(P[0],-v(axis),surface(m));self.disk(P[-1],v(axis),surface(m))
    def latheRing(self,p,radius,rad,m,n=None,axis=Z):
        e1,e2=frame(axis)[:,:2].T
        a=np.linspace(0,2*pi,n or self.pick(20,12,8),endpoint=False)
        pts=v(p)+radius*(np.cos(a[:,None])*e1+np.sin(a[:,None])*e2)
        self.pipe(pts,rad,m,sides=self.pick(5,4,3),closed=True)
    def tire(self,p,r,wide,normal=Y,hub=Steel,burned=False,profile=True):
        n=self.pick(20,12,7)
        ex=wide*.5
        face=orig('wheel',.62,.33,.23)
        if burned:face=fade(face,.51)
        shape=[(-ex,.81*r),(-ex*.94,.92*r),(-ex*.66,r),(ex*.66,r),(ex*.94,.92*r),(ex,.81*r)]
        if not self.hi:shape=[(-ex,.89*r),(0,r),(ex,.89*r)]
        if self.far:shape=[(-ex,r),(ex,r)]
        tire=Burn if burned else Rubber
        self.lathe(p,shape,tire,n,axis=normal,caps=False)
        for s in (-1,1):
            d=v(normal)*s
            self.disc(v(p)+d*ex,shape[-1][1],face,d,n)
        if profile and self.hi:
            self.latheRing(v(p)+normal*ex,r*.56,r*.028,hub,n,axis=normal)
            self.pin(v(p)+normal*ex,r*.117,r*.047,hub,normal,9)
    def extent(self):
        points=np.concatenate(self.records)['pos']
        p0=points.min(axis=0);p1=points.max(axis=0)
        return p0,p1,p1-p0

def save(mesh,tmp,ao=True):
    name=mesh.name
    path=OUT/(name+'.bwm') if mesh.hi else LOD/(name+'_'+str(mesh.level)+'.bwm')
    raw=tmp/(name+'.raw')
    tri=mesh.write(raw)
    if ao:
        dest=tmp/path.name
        subprocess.run([str(PEOPLE/'bake'),str(raw),str(dest),str(mesh.radius),str(mesh.strength*mesh.pick(1,.83,.62)),str(mesh.pick(68,43,32))],
                       check=True,stdout=subprocess.DEVNULL)
        raw=dest
    os.replace(raw,path)
    return tri

def run(objects,cli=None,prefix='Kit'):
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('names',nargs='*')
    parser.add_argument('--no-ao',action='store_true')
    args=parser.parse_args(cli)
    names=args.names or list(objects.keys())
    if not (PEOPLE/'bake').exists():subprocess.run([str(PEOPLE/'compile.sh')],check=True)
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        tmp=Path(tmp)
        for name in names:
            fn=objects[name]
            for level in (2,1,0):
                L=Kit(name,level,prefix)
                fn(L)
                tri=save(L,tmp,not args.no_ao)
                if level==0:
                    p0,p1,size=L.extent()
                    print('%-16s bounds:'%name,p0.round(2),p1.round(2),'dims',size.round(1),flush=True)
