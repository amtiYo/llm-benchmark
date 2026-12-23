"""Small-scale damage geometry in centimeters. Every element has a companion
silhouette mesh, using the same profile or the same random seed for both LODs.
"""
from pathlib import Path
import sys
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART.parent/'Props'))
from workshop import *
import surfaces
surfaces.activate()

Grit=orig('grit',.92,0,.8)
Cast=orig('slab',.82,0,.61)
Core=orig('aggregate',.93,0,.81)
Stone=orig('stone',.86,0,.76)
Wash=orig('render',.86,0,.56)
Timber=orig('timber',.83,0,.72)
Heart=orig('fiber',.82,0,.67)
Cotta=orig('tile',.77,0,.56)
Brick=orig('brick',.89,0,.74)
Sheet=orig('sheet',.62,.24,.63)
Steel=orig('metal',.56,.37,.59)
Rib=orig('twist',.66,.47,.86)
Stripe=orig('strip',.59,.23,.69)
Char=orig('char',.85,.06,.86)
Beam=paint('939389',.56,.42,.67)
Blade=paint('cecab7',.51,.56,.63)
Zinc=paint('7c857c',.48,.46,.61)
Iron=paint('63594c',.57,.45,.71)
Chalk=paint('f9eddb',.92,0,.67,'aggregate')
Dust=paint('d9cdb6',.89,0,.74,'grit')
Cinder=paint('696562',.91,.09,.69,'grit')
Mortar=fade(Core,.81)

class Broken(Kit):
    def __init__(self,name,level):
        super().__init__(name,level,'Rubble')
        self.radius=18
        self.strength=.47
    def add(self,r,f):
        self.records.append(r)
        self.faces.append(f+self.nv)
        self.nv+=len(r)
        self.nt+=len(f)
    def finish(self):
        r=np.concatenate(self.records)
        f=np.concatenate(self.faces)
        points=r['pos'][f]
        n=np.cross(points[:,1]-points[:,0],points[:,2]-points[:,0])
        flip=(n*r['normal'][f].sum(1)).sum(1)<0
        f[flip]=f[flip][:,[0,2,1]]
        return r,f
    def faceuv(self,p,m,N=None,length=67,seed=0,shade=1):
        p=v(p)
        if N is None:N=unit(np.cross(p[1]-p[0],p[2]-p[0]))
        choose=np.argsort(np.abs(N))[:2]
        uv=texcoord(p[:,choose],length,seed)
        self.face(p,m,N,uv,shade)

def texcoord(p,scale=67,seed=0):
    """Preserve aspect on each face, at a repeatable physical grain size."""
    p=v(p)
    full=np.ptp(p,axis=0)
    scale=np.maximum(v(scale),full)
    size=full/scale
    lower=v([(seed*.754877666+.155)%1,(seed*.569840296+.091)%1])*(1-size)
    return (p-p.min(axis=0))/scale+lower

def signed_area(p):return np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1))*.5
def shrink_outline(p,n):
    """Remove inconspicuous vertices first, retaining worn corners and cuts."""
    p=v(p)
    while len(p)>n:
        a=np.roll(p,-1,0)-p;b=np.roll(p,1,0)-p
        i=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]).argmin()
        p=np.delete(p,i,axis=0)
    return p

def hull(L,p,h,skin=Cast,edge=Core,seed=0,bevel=.12,weather=1,thin=False):
    """Extrude a star-shaped shattered face. Secondary, chipped rims around the
    original faces transition to exposed aggregate inside the break.
    """
    r=np.random.default_rng(seed)
    p=v(p)
    if signed_area(p)<0:p=p[::-1]
    if L.low:p=shrink_outline(p,min(7,max(4,len(p)//2+1)))
    n=len(p)
    center=p.mean(0)
    scale=np.ptp(p,axis=0)
    small=max(2,min(h,scale.min()))
    raw=r.uniform(-1,1,(4,n))
    x0=p-center
    inset=np.maximum(.1,np.linalg.norm(x0,axis=1))
    cuts=(1+.72*raw)*bevel*small/inset[None,:]
    outer=[center+x0*(1-s[:,None]) for s in cuts]
    if L.hi:
        outer[1]=p+raw[1,:,None]*x0*.041
        outer[2]=p+raw[2,:,None]*x0*.052
    else:outer[0]=p
    levels=[-.5+.017*raw[0],-.31+.09*raw[1],.29+.12*raw[2],.5+.018*raw[3]]
    rings=[np.c_[q,h*z] for q,z in zip(outer,levels)]
    if not L.hi or thin:rings=[rings[0],rings[3]]
    tone=weather*r.uniform(.913,1.03)
    top=fade(skin,tone);bottom=fade(skin,.89*tone)
    for k,(ring,N,m) in enumerate([(rings[0],-Z,bottom),(rings[-1],Z,top)]):
        q=np.vstack((ring.mean(0),ring))
        ix=np.arange(n)+1
        tri=np.stack([ix*0,ix,np.roll(ix,-1)],axis=-1)
        uv=texcoord(q[:,:2],max(79,scale.max()),seed+3*k)
        L.mesh(q,np.tile(N,(len(q),1)),uv,tri,m)
    for j in range(len(rings)-1):
        for i in range(n):
            t=(i+1)%n
            q=v([rings[j][i],rings[j][t],rings[j+1][t],rings[j+1][i]])
            N=unit(np.cross(q[2]-q[0],q[3]-q[1]))
            shade=tone*r.uniform(.88,1.06)
            if L.hi and j==2:shade*=1.17
            elif j==0 and L.hi:shade*=.84
            L.faceuv(q,edge,N,51,seed+i*.74,shade)

def cracked(L,dims,seed,skin=Cast,edge=Core,chip=.19,n=11,thin=False):
    """Rough rectangular cast or brick fragment with an oblique break."""
    r=np.random.default_rng(seed*47+39)
    x,y,z=dims
    a=np.linspace(0,tau,n,endpoint=False)+r.uniform(-.24,.24,n)*tau/n
    # Superellipse perturbed radially rather than scaled rotated cubes.
    p=np.stack([curve(np.cos(a),.51),curve(np.sin(a),.51)],axis=1)
    p*=1-chip*r.uniform(0,1,(n,1))
    p[:,0]-=np.clip(p[:,1],0,1)*np.clip(p[:,0],0,1)*r.uniform(.13,.5)
    p*=v((x,y))/np.ptp(p,axis=0)
    p-=(p.max(0)+p.min(0))*.5
    hull(L,p,z,skin,edge,seed,thin=thin)

def gravel(L,dims,seed,m=Core,cap=None):
    """Fractured scree with a broad foot, a sloping top and an offset rim."""
    from scipy.spatial import ConvexHull
    r=np.random.default_rng(seed*271+56)
    dims=v(dims)
    count=4 if L.hi and dims[0]>13 else 3
    a=tau*(np.arange(count)+r.uniform(-.11,.11,count))/count
    foot=np.c_[np.cos(a),np.sin(a),r.uniform(-.79,-.67,count)]
    foot[:,:2]*=r.uniform(.74,1.18,(count,1))
    b=a+r.uniform(-.23,.68)
    upper=np.c_[np.cos(b),np.sin(b),r.uniform(-.18,1.06,count)]
    upper[:,:2]*=r.uniform(.45,1.23,(count,1))
    upper[:,:2]+=r.uniform(-.31,.31,2)
    if dims[0]<6:upper=upper[:1]
    p=np.vstack([foot,upper])
    p=(p-p.mean(0))*dims/np.ptp(p,axis=0)
    hull=ConvexHull(p)
    for i,(tri,eq) in enumerate(zip(hull.simplices,hull.equations)):
        N=eq[:3]
        L.faceuv(p[tri],cap if cap and N[2]>.5 else m,N=N,seed=seed+i,shade=r.uniform(.87,1.08))

def pane(L,dims,seed=0,m=Cotta,old=1,span=1):
    """A spalled curved pantile, with an open hollow and two broken ends."""
    r=np.random.default_rng(seed*47+83)
    x,y,z=dims
    n=6 if L.hi else 3
    a=np.linspace(-1,1,n+1)
    roll=a*span
    yy=y*.5*np.sin(roll*1.22)/sin(1.22*span)
    zz=z*((np.cos(roll*1.22)-cos(1.22*span))/(1-cos(1.22*span))-.5)
    damage=r.uniform(-1,1,7)
    jag=np.interp(a,np.linspace(-1,1,7),damage)
    left=-x*.5+.074*x*(jag+.27*a)
    right=x*.5+.12*x*(.74*a+jag*.66)
    T=min(1.66,.071*y)
    outside=np.stack([np.c_[left,yy*.94,zz],np.c_[right,yy,zz]])
    inside=outside.copy()
    inside[:,:,2]-=T*np.cos(roll*1.05)
    inside[:,:,1]-=T*np.sin(roll*1.05)
    u=texcoord(outside[:,:,:2].reshape(-1,2),42,seed).reshape(2,n+1,2)
    L.grid(outside,fade(m,old),uv=u,flip=True)
    L.grid(inside,fade(m,.82*old),uv=u)
    cut=fade(Brick,1.09)
    for j in (0,-1):
        L.grid(np.stack([inside[j],outside[j]]),cut,flip=j==0)
        L.grid(np.stack([inside[:,j],outside[:,j]]),cut,flip=j!=0)

def brick(L,dims=(25,14,9),seed=1,holes=False,tone=1):
    """An intact brick or an exposed hollow clay block."""
    w,d,h=dims
    m=fade(Brick,tone)
    if not (holes and L.hi):
        if L.hi:
            p=[(-.5,-.4),(-.42,-.49),(.43,-.5),(.5,-.38),(.48,.46),(.37,.5),(-.45,.5),(-.5,.42)]
            hull(L,v(p)*v((w,d)),h,m,m,seed,bevel=.064,thin=True)
        else:L.box(O,dims,m)
        return
    L.box(O,dims,m,skip={1})
    inner=fade(Brick,.61*tone)
    x=w*.5
    f=min(d,h)*.107
    for s in (-1,1):
        L.rect((x,s*(d-f)*.5,0),f,h,m,X)
        L.rect((x,0,s*(h-f)*.5),d-2*f,f,m,X)
    L.rect((x,0,0),f,h-2*f,m,X)
    for s in (-1,1):L.rect((x,s*(d-f)*.25,0),d*.5-1.5*f,f,m,X)
    for i in (-1,1):
        for j in (-1,1):
            y1,y2=[i*f*.5,i*(d*.5-f)]
            z1,z2=[j*f*.5,j*(h*.5-f)]
            q=[v([x,y,z]) for y,z in [(y1,z1),(y2,z1),(y2,z2),(y1,z2)]]
            L.face(v(q)-2.9*X,fade(Char,.77),X)
            for k,(a,b) in enumerate(zip(q,q[1:]+q[:1])):
                L.face([a,b,b-2.9*X,a-2.9*X],inner,[Z*j,-Y*i,-Z*j,Y*i][k])

def wood(L,dims=(63,13,7),seed=0,tone=1,m=Timber,split=.14):
    """Variable-width battens with split end grain and projecting fibers."""
    r=np.random.default_rng(seed*53+29)
    x,y,z=dims
    n=5 if L.hi else 2
    high=np.linspace(-.5,.5,n+1)
    YZ=np.vstack((np.c_[high*y,np.full(n+1,-z*.5)],np.c_[high[::-1]*y,np.full(n+1,z*.5)]))
    L0=r.uniform(-1,1,2*(5+1))
    R0=r.uniform(-1,1,2*(5+1))
    ix=np.round(np.linspace(0,len(L0)-1,len(YZ))).astype(int)
    endshift=np.column_stack([-.5+.39*L0[ix]*split,.5+R0[ix]*split])
    endshift[:,1]+=YZ[:,0]/y*.68*split
    start=np.c_[endshift[:,0]*x,YZ]
    finish=np.c_[endshift[:,1]*x,YZ]
    layers=[start,finish]
    for i in range(len(YZ)):
        j=(i+1)%len(YZ)
        p=v([start[i],start[j],finish[j],finish[i]])
        uv=texcoord(p[:,[0,np.argmax(np.ptp(p[:,1:],axis=0))+1]],v((119,26)),seed+(i>n)*.32)
        L.face(p,fade(m,tone),uv=uv)
    for j,q in enumerate(layers):
        n1=len(q);p=q.mean(axis=0);p[0]+=(-.27 if j else .19)*split*x
        for i in range(n1):
            pts=v([p,q[i],q[(i+1)%n1]])
            norm=unit(np.cross(pts[1]-p,pts[2]-p))
            if norm[0]*(1 if j else -1)<0:norm=-norm
            L.faceuv(pts,Heart,norm,length=(72,18),seed=seed+i*.66,shade=tone*r.uniform(.73,.98))

def tin(L,dims,seed=1,fold=1,style=Sheet,ribs=4):
    """Buckled corrugated steel. Successive yaws along the crease and a
    diagonal tear give each strip its own fold, exposed cut and silhouette.
    """
    x,y,z=dims
    rng=np.random.default_rng(seed*131+18)
    k=max(1,ribs)
    cols=k*(4 if L.hi else 2)
    rows=4 if L.hi else 2
    b=np.linspace(-1,1,cols+1)
    a=np.linspace(-1,1,rows+1)
    f=np.sin(b*pi*.53)
    warp=rng.uniform(-1,1,4*k+1)
    cut=np.interp(b,np.linspace(-1,1,len(warp)),warp)
    U,V=np.meshgrid(a,b,indexing='ij')
    t0=U+.14*V
    X=x*(.49*U+.035*V+.093*cut*U**4)
    Y=y*(.5*V+.033*U+.027*np.abs(U)*V)
    bend=np.sin(t0*1.79+.41)+1.08*np.abs(t0-.21)-.77
    bend+=.29*V*U*U+.23*np.sin(4*V+1.93*U)
    Z=z*.55*fold*bend
    Z+=np.clip(y/k*.12,.88,2.4)*np.cos(V*k*pi)
    Z+=np.outer(np.abs(a)**3,cut)*z*.11
    X-=x*.041*fold*np.maximum(U*.97+V*.16-.41,0)**2
    upper=np.stack([X,Y,Z],axis=2)
    underside=upper.copy()
    underside[:,:,2]-=.41
    uv=texcoord(upper[:,:,:2].reshape(-1,2),(121,68),seed).reshape(rows+1,cols+1,2)
    shade=.92+.04*np.cos(V*k*pi)+.041*U
    L.grid(upper,style,uv=uv,flip=True,shade=shade)
    L.grid(underside,fade(style,.71),uv=uv,shade=shade)
    if L.hi:
        for j in (0,-1):
            L.grid(np.stack([underside[j],upper[j]]),Blade,flip=j==0)
            L.grid(np.stack([underside[:,j],upper[:,j]]),Blade,flip=j!=0)

def girder(L,dims,seed=1,style=Steel,sag=0):
    """Three separate flanges follow a deformed steel section."""
    length,b,h=dims
    t=min(h,b)*.119
    rows=[(-.5,0),(-.14,sag*.33),(.21,sag),(.5,sag*.31)]
    if not L.hi:rows=[rows[0],rows[2],rows[-1]]
    for j,(d,y,width) in enumerate([(-h*.5,0,b),(h*.5,0,b),(0,0,t)]):
        depth=t if j<2 else h-t
        planes=[]
        for i,(u,lift) in enumerate(rows):
            p=[]
            for sign,e in ((-1,-1),(1,-1),(1,1),(-1,1)):
                dx=.027*length*sin(seed+sign*2.7+j) if i==len(rows)-1 else 0
                p.append([length*u+dx,y+sign*width*.5+lift*.43,d+e*depth*.5+lift])
            planes.append(v(p))
        for k in range(4):
            q=v([r[[k,(k+1)%4]] for r in planes])
            m=fade(style,.91 if j==2 else .99)
            uv=texcoord(q[:,:,[0,1 if k%2==0 else 2]].reshape(-1,2),(143,31),seed+j+k).reshape(len(q),2,2)
            L.grid(q,m,uv=uv)
        for k in (0,-1):L.face(planes[k],Zinc,-X if k==0 else X)
