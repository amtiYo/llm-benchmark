"""Crushed panels, charred paint and broken fixtures shared by the vehicle wrecks."""
from forge import *
from fleet import disk,handle,CAST,tie
import numpy as np
from look import view

LACQUER=paint('736a59',.69,.22,0,.98,'dust')
SCALD=paint('9a6242',.72,.27,0,1,'salt')
SCAR=paint('61564a',.67,.31,0,1,'armor')
ASH=paint('74716a',.81,.11,0,1,'dust')
SLAG=paint('302e2c',.76,.18,0,.96,'sill')
HOT=paint('734634',.71,.32,0,.94,'dust')
SHORN=paint('bab3a4',.51,.64,0,1,'salt')
LOOM=paint('2b2e2e',.78,.09,0,1,'sill')
BURNT=paint('202020',.84,.04,0,1,'hypalon')
VOID=paint('111415',.88,.09,0,.91)
DARKPLATE=paint('56534d',.63,.37,0,.9,'armor')
GLINT=paint('90a5a9',.23,.56,0,.17,'glass')
REBAR=paint('80776a',.56,.54,0,.97)
RUBBER=paint('282a29',.79,.02,0,.95,'hypalon')
DTYPE=np.dtype([('p','3f4'),('n','3f4'),('uv','2f4'),('c','4u1'),('m','4f4')])

def vec(x,y,z):
    return np.column_stack((x,y,z))
def clip(x):
    return np.clip(x,0.,1.)
def ramp(x,a,b):
    v=clip((x-a)/(b-a))
    return v*v*(3.-2.*v)
def norm(p):
    return np.linalg.norm(p,axis=-1)
def dot(a,b):
    return np.einsum('...i,...i->...',a,b)
def blend(a,b,t):
    t=np.asarray(t)[...,None]
    return a*(1.-t)+b*t
def between(p,c,r):
    return np.exp(-dot((p-c)/r,(p-c)/r))
def axes(roll=0,pitch=0,yaw=0):
    return tuple(rot(rot(rot(v,X,roll),Y,pitch),Z,yaw)for v in AX)
def unitrows(p):
    return p/np.maximum(norm(p),1.e-11)[:,None]

def split_large(v,i,limit):
    # Split long triangle edges in all incident faces. Mirrored UV boundaries
    # retain identical new midpoint positions when the hull is deformed.
    if not limit:return v,i
    for _ in range(13):
        p=v['p'][i]
        l=norm(np.roll(p,-1,axis=1)-p)
        cut=l.max(axis=1)>limit
        if not cut.any():break
        j=i[cut];edge=l[cut].argmax(axis=1)
        j=np.take_along_axis(j,(edge[:,None]+np.arange(3)[None,:])%3,axis=1)
        pairs,inv=np.unique(np.sort(j[:,:2],axis=1),axis=0,return_inverse=True)
        a,b=v[pairs[:,0]],v[pairs[:,1]]
        m=np.empty(len(pairs),dtype=DTYPE)
        for key in ('p','n','uv','c','m'):
            m[key]=(a[key].astype('d')+b[key])*.5
        m['n']=unitrows(m['n'])
        mid=(len(v)+inv).astype('u4')
        left=j.copy();right=j.copy()
        left[:,1]=mid;right[:,0]=mid
        i=np.vstack((i[~cut],left,right))
        v=np.concatenate((v,m))
    return v,i

def move(v,fn):
    p=v['p'].astype('d')
    q=fn(p)
    # Carry normals through the inverse transpose of the local deformation.
    a,b,c=[(fn(p+np.array(d)*.013)-q)/.013 for d in AX]
    n=v['n'].astype('d')
    k=n[:,0:1]*np.cross(b,c)+n[:,1:2]*np.cross(c,a)+n[:,2:3]*np.cross(a,b)
    bad=norm(k)<1.e-6
    k[bad]=n[bad]
    v['p']=q
    v['n']=unitrows(k)
def ink(v,centers,exposure):
    p=v['p'].astype('d')
    x,y,z=p.T
    albedo=v['c'][:,:3].astype('d')
    rough,metal,glow,detail=v['m'].copy().T
    # World-locked darkening across overlapping metal panels, with vertical
    # streaking where the paint has bubbled and run down the cooled hull.
    heat=np.zeros(len(v))
    for c,r in centers:
        heat=np.maximum(heat,between(p,c,r))
    low=.41*np.sin(x*.027-y*.019+z*.029)+.38*np.sin(z*.068+y*.052-x*.017)
    low+=.35*np.cos(x*.033+y*.023-z*.016+.46*np.sin(z*.073+x*.049))
    streak=.42*np.cos(x*.171-y*.104+z*.013)+.31*np.sin(x*.091+y*.17+z*.009)
    high=.36*np.sin(.22*x-.14*y+.13*z)+.27*np.cos(.28*z-.19*x-.18*y)+.21*np.cos(.29*x+.28*y-.37*z)
    mottled=low+.51*streak+.58*high
    baked=clip(.53+.87*heat+exposure+.13*low)
    char=clip(.33+.81*heat+.35*mottled+.28*exposure)
    scale=clip(.57-.53*heat-.49*low+.3*streak+.28*high)
    ox=clip(.38+.55*np.sin(.046*x-.019*z+.51*streak)+.38*high-.26*streak)
    ox*=clip(.49+.41*metal-.22*heat)
    rust=blend(np.array([77,59,46]),np.array([142,63,29]),ox)
    rust=blend(rust,np.array([104,101,96]),scale*.46)
    soot=blend(np.array([23,24,26]),np.array([53,49,42]),clip(.42+.63*high))
    rgb=blend(rust,soot,char)
    luma=albedo.mean(axis=1)
    tone=clip((luma-28)/111.)
    chipped=clip((metal-.32)*1.46)*clip(.59-.47*heat+.47*high)
    rgb=blend(rgb,np.array([159,151,134]),chipped*.82)
    rgb*=np.clip(.57+.59*tone+.15*high+.033*streak,.43,1.32)[:,None]
    rgb=blend(albedo*.77,rgb,baked)
    # Ceramic labels and fleet numbers leave faded outlines in the soot.
    keep=clip((luma-161.)/64.)*clip(1.05-heat)*.36
    rgb=blend(rgb,albedo,keep)
    # Lamps go dead. Hot metal, shattered glass and cut edges keep a sheen.
    dark=(glow>.01)
    rgb[dark]=blend(rgb[dark],np.array([25,28,30]),.85)
    if np.ndim(exposure):
        lock=exposure<-1.5
        rgb[lock]=albedo[lock]*(.89+.22*high[lock,None])
    else:lock=np.full(len(v),False)
    v['c'][:,:3]=np.clip(rgb,9,204).astype('u1')
    v['m'][:,0]=np.where(lock,rough,clip(.63+.16*char+.073*streak+.084*high-.11*chipped))
    v['m'][:,1]=np.where(lock,metal,clip(.19+.52*metal+.13*scale-.1*char))
    v['m'][:,2]=0
    v['m'][:,3]=np.where(lock,detail,.99)
    # Replace solid-colour UVs with a patch of the worn dust page.
    u,vv=v['uv'].T
    plain=(u>1984./SIZE)&(vv<64./SIZE)
    g=plain&~lock
    if g.any():
        w=p[g]
        a,b,c=w.T
        l,t,r,d=REGIONS['dust']
        u0=clip(.5+.39*np.sin(a*.026+b*.022+c*.009))
        v0=clip(.5+.42*np.cos(c*.023-a*.014+b*.017))
        v['uv'][g]=np.column_stack((l+u0*(r-l),t+v0*(d-t)))/SIZE

class Wreck:
    def __init__(self,tag,full,seed,shape=None,centers=(),debris=False):
        self.tag='Wreck'+tag+('' if full else 'Low')
        self.full=full
        self.debris=debris
        self.m=begin(self.tag,seed)
        self.shape=shape
        self.centers=centers
        self.fragments=[]
    @contextmanager
    def part(self,warp=None,cut=None,heat=0,bend=True,split=0):
        m=self.m;m.unique={}
        nv=len(m.v);ni=len(m.i)
        yield
        if len(m.i)==ni:return
        v=np.frombuffer(b''.join(m.v[nv:]),dtype=DTYPE).copy()
        i=np.asarray(m.i[ni:],dtype='u4').reshape(-1,3)-nv
        if split:v,i=split_large(v,i,split if self.full else split*2.35)
        if cut is not None:
            use=~cut(v['p'][i].mean(axis=1),v['n'][i].mean(axis=1))
            i=i[use]
        del m.v[nv:];del m.i[ni:]
        if not len(i):return
        if warp is not None:move(v,warp)
        if bend and self.shape is not None:move(v,self.shape)
        self.fragments.append((v,i,np.full(len(v),heat,dtype='f')))
    @contextmanager
    def omit(self,query):
        # Reject complete original panels before bending or subdivision.
        original=self.m.face
        def partial(points,m,*args,**kw):
            if not query(self.m.mat.point(sum(map(V,points),O)/len(points)),m):
                original(points,m,*args,**kw)
        self.m.face=partial
        try:yield
        finally:self.m.face=original
    def save(self):
        m=self.m
        assert not m.v and not m.i
        verts=[];inds=[];thermal=[];count=0
        for v,i,e in self.fragments:
            verts.append(v);inds.append(i+count);thermal.append(e);count+=len(v)
        v=np.concatenate(verts);i=np.concatenate(inds)
        ink(v,self.centers,np.concatenate(thermal))
        p=v['p'][i].astype('d')
        fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        flip=dot(fn,v['n'][i].mean(axis=1))>0.
        i[flip]=i[flip,::-1]
        i=i[norm(fn)>1e-6]
        used,inv=np.unique(i,return_inverse=True)
        v=v[used]
        m.v=[x.tobytes() for x in v];m.i=inv.astype('u4').reshape(-1).tolist()
        print('bounds',v['p'].min(axis=0).round(1),v['p'].max(axis=0).round(1))
        save(31 if self.full else 16,18 if self.debris else 39,.48)

def shards(origin,right,up,normal,r,count=10,depth=14,mat=SCAR,full=True,inside=False):
    # Torn edge with peeled curls around the dished centre of a damaged panel.
    p=V(origin);n=V(normal).unit();u=V(right).unit();v=V(up).unit()
    ru,rv=(r,r) if isinstance(r,(int,float)) else r
    angles=[tau*(j+rnd(-.19,.19))/count for j in range(count)]
    ring=[(u*ru*cos(t)+v*rv*sin(t))*rnd(.82,1.18)for t in angles]
    lo=[p+b+n*rnd(.31,1.31)for b in ring]
    inner=[p+b*rnd(.62,.86)+n*rnd(2,5)for b in ring]
    deep=[p+b*.46+n*(.28 if not inside else -depth*.52)for b in ring]
    for j in range(count):
        k=(j+1)%count
        face([p-n*(depth*.36 if inside else -.23),deep[j],deep[k]],VOID,n)
        quad(deep[j],deep[k],inner[k],inner[j],BURNT,n)
        quad(lo[j],lo[k],inner[k],inner[j],SLAG,n)
        if j%5==1:continue
        a,b=inner[j],inner[k]
        lift=rnd(.3,1.35)*depth
        mid=mix(a,b,rnd(.19,.81))
        tip=mid+n*lift+(mid-p)*rnd(-.24,.64)
        tear=(p+ring[j]*rnd(.67,.94))+n*lift*.74
        spots=[a,b,tip,tear]
        fn=(b-a).cross(tip-a).unit()
        if full:
            prism(spots,fn*rnd(.48,1.23),mat*rnd(.67,1.18))
            if j%3!=2:bar(tip,tear,.9,1.17,SHORN)
        else:
            face(spots,mat,fn);face(spots,SLAG,-fn)

def wires(a,b,normal,count,drop=23,sag=10,weight=1.04):
    a=V(a);b=V(b);n=V(normal)
    for i in range(count):
        p=mix(a,b,(i+rnd(.19,.81))/count)
        q=p+n*rnd(6.,15.)+V(rnd(-4.,4.),rnd(-3.,3.),rnd(-8.,4.))
        r=q+n*rnd(2.,11.)-Z*rnd(5.,14.)
        end=r+V(rnd(-sag,sag),rnd(-sag,sag),-drop*rnd(.48,1.17))
        color=(LOOM,SLAG,HOT,LOOM,SCALD)[i%5]
        pipe([p,q,r,mix(r,end,.72)+n*rnd(-5,5),end],weight*rnd(.65,1.19),color,6)
        cylinder(end,end-Z*rnd(1.,5.),.43*weight,SHORN,5)

def shardglass(a,b,n,up,count=9,width=.7):
    n=V(n).unit();v=V(up);a=V(a);b=V(b)
    offsets=[0]+[(j+rnd(-.28,.28))/count for j in range(1,count)]+[1.]
    height=[rnd(.48,1.19) if j==0 or j==count else rnd(.28,.92) if j%5==1
            else rnd(.03,.31) for j in range(count+1)]
    for k in range(count):
        if k%5 in (3,4) and k<count-1:continue
        p=mix(a,b,offsets[k]);q=mix(a,b,offsets[k+1])
        r=q+v*height[k+1];s=p+v*height[k]
        prism((p,q,r,s),n*width,GLINT*.77)
        if k%4==1:
            u=mix(r,s,rnd(.21,.81))+v*rnd(.21,.57)+n*rnd(-.4,.4)
            prism((r,s,u),n*width,GLINT)
            bar(u,r,.29,.27,SHORN)

def looseplates(c,r,count=9):
    c=V(c)
    for k in range(count):
        t=tau*(k+rnd(-.24,.24))/count
        w=rnd(.27,.79)*r
        p=c+V(cos(t),sin(t),0)*rnd(.17,.91)*r
        tilt=.41 if c.z<10 else .64
        R=axes(rnd(-22.,22.)*tilt,rnd(-31.,31.)*tilt,rnd(0.,360.))
        shape=[(-w*.54,-w*.22,0),(.38*w,-w*.28,0),(.56*w,.1*w,0),
               (.27*w,.32*w,0),(-.28*w,.21*w,0)]
        if c.z<10:
            low=min(x*R[0].z+y*R[1].z for x,y,z in shape)
            p=p-Z*(p.z+low+.17)
        with frame(p,axes=R):
            gauge=rnd(.76,2.4)
            prism(shape,Z*gauge,[SCAR,HOT,SLAG,LACQUER][k%4])
            if not k%3:bolt((-.23*w,0,gauge),Z,1.47,CAST,6)

def specimen(tag,cam,back,target,fov=39,sea=False,details=()):
    # Temporary neutral deck allows contact and silhouette inspection.
    ground=begin('Surface')
    material=paint('4e6871',.39,.24)if sea else paint('837d6f',.88,.07)
    panel((0,0,-.8),X*180000,Y*180000,material,Z)
    src=WORK/'wreck_ground.bwm';ground.save(src)
    scene=['Wreck'+tag,(src,O)]
    opts=dict(size=(1140,661),samples=2,fov=fov,exposure=1.22,dir=(.71,-.61,.91),sky=(.56,.69,.89),sun=(2.91,2.59,2.24))
    view('wreck'+tag.lower(),scene,cam,target,**opts)
    opts['dir']=(-.51,.62,.94)
    view('wreck'+tag.lower()+'back',scene,back,target,**opts)
    opts['dir']=(.63,-.82,.74)
    for name,p,q,lens in details:
        opts['fov']=lens
        view('wreck'+name,scene,p,q,**opts)
    view('wreck'+tag.lower()+'low',['Wreck'+tag+'Low',(src,O)],cam,target,fov=fov,size=(810,477),exposure=1.17)
    src.unlink()
