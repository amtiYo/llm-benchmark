"""Geometric and placement primitives for the Mediterranean landmarks.

The local +X axis faces out of a facade. The foundation's walkable surface
is at Z=0. Collision, ladder sockets and meshes all use this same frame.
"""
from pathlib import Path
import sys
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART.parent/'Props'))
from workshop import *
import coastatlas
coastatlas.activate()

Wash=orig('wash',.86,0,.68)
Signal=orig('redwash',.81,0,.71)
Plaster=orig('plaster',.86,0,.62)
Ashlar=orig('ashlar',.88,0,.73)
Stone=orig('stone',.89,0,.81)
Cut=orig('concrete',.84,0,.63)
Buff=fade(Cut,.87)
Lime=fade(Wash,.93)
Damp=fade(Stone,.79)
Cotta=orig('tile',.78,0,.66)
Pavers=orig('pave',.76,0,.57)
Flags=orig('floor',.86,0,.72)
Teak=orig('pew',.63,0,.55)
Copper=orig('oxide',.58,.51,.57)
Patina=fade(Copper,.76)
Bronze=paint('b59058',.54,.59,.56)
Aged=paint('7c6b53',.54,.64,.59)
Cord=cloth('ac8f69',tex='rope')
Ochre=paint('d49e4c',.66,.08,.53)
Chipped=paint('af4a35',.66,.16,.63)
DoorBlue=paint('385f64',.63,.24,.71)
Wrought=paint('323833',.62,.45,.56)
Tin=paint('9a9e90',.48,.53,.52)
SlateBlue=paint('364c51',.62,.26,.61)
ColdBulb=paint('f9f0c9',.23,.1,.02,'white',glow=1.94)
WarmBulb=paint('ffe29d',.25,.04,.05,'white',glow=3.65)

def xyz(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
def rim(a,r,z):
    a=v(a)
    return xyz(np.cos(a)*r,np.sin(a)*r,z)
def calcBox(x0,x1,y0,y1,z0,z1):
    a=v([x0,y0,z0]);b=v([x1,y1,z1])
    return (a+b)*.5,np.abs(b-a)
def hewn(seed=None,tint=1):
    r=random.Random(seed)
    return fade(Cut,r.uniform(.81,1.05)*tint).crop(r.uniform(0,.66),r.uniform(0,.73),.31,.24)
def beamwood(seed,dark=1):
    r=random.Random(437+seed*3)
    return fade(Teak,r.uniform(.89,1.06)*dark).crop(r.uniform(.02,.39),r.uniform(.06,.68),.59,.23)
def frontPanel(L,p,width,height,m,around=Wrought,border=2.3):
    L.box(v(p)-X*border*.5,(border,width+border*2,height+border*2),around,L.pick(.63,0,0))
    L.rect(v(p)+X*.19,width,height,m,X)
def bandring(L,r,z,h,t,m,n=24,offset=0):
    """Continuous hollow annulus, including underside and internal return."""
    a=np.linspace(offset,tau+offset,n+1)
    z0=z-h*.5;z1=z+h*.5
    p=[rim(a,r,z0),rim(a,r,z1),rim(a,r-t,z1),rim(a,r-t,z0)]
    for j in range(4):
        L.grid([p[j],p[(j+1)%4]],m,wrap=True)
def wedge(L,angles,profile,style,center=O,closed=False,wrap=False):
    """Turn a radial section around the vertical axis."""
    p=[rim(v(angles),r,z)+v(center) for r,z in profile]
    n=len(p) if closed else len(p)-1
    for i in range(n):
        mat=style[i] if isinstance(style,(list,tuple)) else style
        patch=v([p[i],p[(i+1)%len(p)]])
        uv=None
        if mat.tex in ('stone','concrete','ashlar','plaster'):
            length=abs(angles[-1]-angles[0])*profile[0][0]
            depth=np.linalg.norm(patch[0,0]-patch[1,0])
            if mat.tex=='stone':
                z=patch[:,0,2]
                t=.89-z/443
            else:
                ratio=min(1.,depth/max(227,length))
                t=v([.5+ratio*.5,.5-ratio*.5])
            if abs(t[1]-t[0])<.001:t[1]+=min(.11,depth/480)
            uv=np.stack(np.meshgrid(np.linspace(0,1,len(angles)),t),axis=-1)
        L.grid(patch,mat,wrap=wrap,uv=uv)
    if not wrap and closed:
        L.face([e[0] for e in p],style[0] if isinstance(style,list) else style,-az(angles[0]+pi/2))
        L.face([e[-1] for e in p],style[0] if isinstance(style,list) else style,az(angles[-1]+pi/2))
def wallrail(L,points,z,h,metal=Iron):
    p=v(points)
    for z0,r in [(z+h,3.8),(z+h*.44,2.1)]:
        L.pipe(p+Z*z0,r,metal,L.pick(7,4,3))
    for j,pt in enumerate(p):
        L.rod(pt+Z*z,pt+Z*(z+h),3.7,metal,L.pick(7,4,3),False)
        if L.hi:L.pin(pt+Z*z,6.6,6.1,Tin,Z,7)

def cutrect(poly,x0,x1,y0,y1):
    """Clip a convex floor outline to a single real-size UV patch."""
    result=poly
    for i,s,bound in [(0,1,x0),(0,-1,x1),(1,1,y0),(1,-1,y1)]:
        if len(result)<3:return []
        points=result;result=[]
        p=points[-1]
        for q in points:
            e,f=s*(p[i]-bound),s*(q[i]-bound)
            if (e<0)!=(f<0):result.append(p+e/(e-f)*(q-p))
            if f>=0:result.append(q)
            p=q
    return v(result)

def pad(L,bound,z,thick,top,side=Stone,under=Plaster,tile=334,opening=None):
    """Horizontal slab with exposed sides, optional rectangular opening."""
    poly=v(bound)[:,:2]
    q0=poly.min(axis=0);q1=poly.max(axis=0)
    xl,yl=q0-1;xh,yh=q1+1
    masks=[[xl,xh,yl,yh]]
    if opening:
        x0,x1,y0,y1=opening
        masks=[[xl,x0,yl,yh],[x1,xh,yl,yh],[x0,x1,yl,y0],[x0,x1,y1,yh]]
    def cover(mask):
        xa,xb,ya,yb=mask
        ca=v(cutrect(poly,xa,xb,ya,yb))
        if len(ca)<3:return
        x0,y0=ca.min(axis=0);x1,y1=ca.max(axis=0)
        origin=-v([tile,tile])*.5
        a,b=np.floor((v([x0,y0])-origin)/tile).astype(int)
        c,d=np.ceil((v([x1,y1])-origin)/tile).astype(int)
        for i in range(a,c):
            for j in range(b,d):
                o=origin+v([i*tile,j*tile])
                sub=v(cutrect(ca,o[0],o[0]+tile,o[1],o[1]+tile))
                if len(sub)<3:continue
                L.face(np.c_[sub,np.full(len(sub),z)],top,Z,(sub-o)/tile)
        L.face(np.c_[ca,np.full(len(ca),z-thick)],under,-Z,(ca-q0)/(q1-q0),shade=.87)
    for mask in masks:cover(mask)
    def returnFace(p,q,style):
        if np.linalg.norm(q-p)<.001:return
        N=unit(np.cross(np.r_[q-p,0],Z))
        length=np.linalg.norm(q-p)
        size=min(1,length/tile)
        aspect=min(1,thick/tile)
        uv=[(0,aspect),(size,aspect),(size,0),(0,0)]
        L.face([np.r_[p,z-thick],np.r_[q,z-thick],np.r_[q,z],np.r_[p,z]],style,N,uv)
    for p,q in zip(poly,np.roll(poly,-1,axis=0)):returnFace(p,q,side)
    if opening:
        inner=v([(x0,y0),(x0,y1),(x1,y1),(x1,y0)])
        for p,q in zip(inner,np.roll(inner,-1,axis=0)):returnFace(p,q,Iron)

class Piece(Kit):
    def __init__(self,name,level,material,section):
        super().__init__(name,level,'Coast')
        self.boxes=[];self.material=material;self.section=section
    def collider(self,p,dims,yaw=0,rise=0):
        pos=self.offset+self.frame@v(p)
        assert np.all(v(dims)>.001),(self.name,dims)
        assert np.max(np.abs(self.frame[:,2]-Z))<1e-5
        heading=yaw+degrees(atan2(self.frame[1,0],self.frame[0,0]))
        self.boxes.append((pos,v(dims)*.5,heading,rise))
        assert len(self.boxes)<=10,self.name
    def hit(self,x0,x1,y0,y1,z0,z1):self.collider(*calcBox(x0,x1,y0,y1,z0,z1))
    def face(self,points,m,N=None,uv=None,shade=1):
        m=surface(m)
        if m.tex in ('concrete','metal','pew','oxide','ashlar','plaster','wash','stone') and uv is not None and len(points)==4:
            if tuple(uv[0])==(0,0) and tuple(uv[2])==(1,1):
                p=v(points)
                size=np.linalg.norm(p[[1,3]]-p[0],axis=1)
                span=np.maximum(.043,size/max(1,np.max(size),104 if m.tex in ('stone','concrete','ashlar') else 8))
                uv=(v(uv)-.5)*span+.5
        super().face(points,m,N,uv,shade)
    def solid(self,x0,x1,y0,y1,z0,z1,m,bevel=0,blocking=True):
        p,d=calcBox(x0,x1,y0,y1,z0,z1)
        self.box(p,d,m,bevel)
        if blocking:self.collider(p,d)
    def square(self,x0,x1,y0,y1,z0,z1,top=Pavers,side=Stone,tile=332,cutout=None):
        pad(self,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z1,z1-z0,top,side,Plaster,tile,cutout)
        if not cutout:self.hit(x0,x1,y0,y1,z0,z1)
        else:
            a,b,c,d=cutout
            for values in [(x0,a,y0,y1),(b,x1,y0,y1),(a,b,y0,c),(a,b,d,y1)]:self.hit(*values,z0,z1)

class Group:
    def __init__(self,name,prefix,level):
        self.name=name;self.level=level;self.prefix=prefix
        self.parts={};self.loot=[];self.ladder=None
    def piece(self,name,section='Wall',material='Concrete'):
        p=Piece(self.prefix+name,self.level,material,section)
        assert p.name not in self.parts
        self.parts[p.name]=p
        return p
    def socket(self,bottom,top,exit,radius=102):
        self.ladder=(bottom,top,exit,radius)
    def yaw(self,name,angle):
        part=self.parts['Coast'+self.prefix+name]
        R=rot(0,0,angle)
        for r in part.records:
            r['pos']=r['pos']@R.T
            r['normal']=r['normal']@R.T
        part.boxes=[(R@p,d,yaw+angle,rise) for p,d,yaw,rise in part.boxes]
        if part.section=='Ladder':
            b,t,e,radius=self.ladder
            self.socket(R@b,R@t,R@e,radius)
    @property
    def deck(self):return self.ladder[1][2]

class Panel:
    """A closed wall with an optional round-headed opening.

    Positive X is the exterior. A tapered tower bay can supply outer and inner
    radii as linear functions of height and the half-angle of its meridian.
    """
    def __init__(self,L,width,z0,z1,thick=59,outer=Ashlar,inner=Plaster,curve=None,seed=1):
        self.L=L;self.w=width;self.z0=z0;self.z1=z1;self.d=thick
        self.outer=outer;self.inner=inner;self.curve=curve
        rng=random.Random(311+seed*317)
        self.v0=rng.random();self.u0=rng.random()
        self.gap=0
    def pos(self,x,y,z):
        x,y,z=np.broadcast_arrays(v(x),v(y),v(z))
        if self.curve:
            outer,inner,h=self.curve
            r=outer(z)+(outer(z)-inner(z))*x/self.d
            u=np.minimum(self.gap,np.abs(y))
            # The opening is plumb to allow a straight reveal. All remaining
            # material tapers into an exact circular surface at both corners.
            w=self.w/2-self.gap
            yp=np.sign(y)*(u+(np.abs(y)-u)*(r*sin(h)-self.gap)/w)
            return xyz(np.sqrt(np.maximum(.001,r*r-yp*yp)),yp,z)
        return xyz(x,y,z)
    def normal(self,x,p):
        if self.curve:
            outer,inner,_=self.curve
            f=outer if x==0 else inner
            return unit(xyz(p[...,0],p[...,1],(f(0)-f(1))*f(p[...,2])))
        return np.broadcast_to(X,p.shape)
    def uv(self,y,z):
        t=self.z1-self.z0
        # The same coordinates on each reveal maintain the quoin courses.
        w=min(1,self.w/max(347,t));h=min(1,t/max(self.w,381))
        if self.outer.tex in ('redwash','wash'):
            h*=.68+.21*self.u0
            w*=.76+.18*self.v0
            if self.u0>.45:y=-y
        return np.stack((self.u0*(1-w)+w*(.5-y/self.w),self.v0*(1-h)+h*(self.z1-z)/t),axis=-1)
    def skin(self,ys,base,cap,n):
        if np.max(v(cap)-v(base))<.001:return
        L=self.L
        t=np.linspace(0,1,n+1)[:,None]
        z=base+(v(cap)-v(base))*t
        y,z=np.broadcast_arrays(v(ys)[None,:],z)
        uv=self.uv(y,z)
        for x,m,s in [(0,self.outer,1),(-self.d,self.inner,-1)]:
            p=self.pos(x,y,z)
            front=np.minimum(1,.79+.21*soft(z/98))
            shade=front*(1 if s==1 else .94)
            L.grid(p,m,N=self.normal(x,p)*s,uv=uv,shade=shade)
    def seam(self,y,z,flip=False,mat=Buff,nx=1):
        y,z=np.broadcast_arrays(v(y),v(z))
        x=np.linspace(-self.d,0,nx+1)[:,None]
        p=self.pos(x,y,z)
        self.L.grid(p,mat,flip=flip,shade=.92)
    def bound(self,rad,sill,cap):
        L=self.L
        x0=-self.d;x1=0
        w=self.w*.5
        if self.curve:
            outer,inner,h=self.curve
            x0=min(inner(self.z0),inner(self.z1))*cos(h)
            x1=max(outer(self.z0),outer(self.z1))
            w=x1*sin(h)+.28
        if rad:
            L.hit(x0,x1,-w,-rad,self.z0,self.z1)
            L.hit(x0,x1,rad,w,self.z0,self.z1)
            if sill>self.z0+.01:L.hit(x0,x1,-rad,rad,self.z0,sill)
            if cap<self.z1-.01:L.hit(x0,x1,-rad,rad,cap,self.z1)
        else:L.hit(x0,x1,-w,w,self.z0,self.z1)
    def build(self,rad=0,sill=0,spring=0,arch=None,boxing=True):
        L=self.L
        arch=rad if arch is None else arch
        w=self.w*.5
        z0,z1=self.z0,self.z1
        self.gap=rad
        steps=max(1,int(round((z1-z0)/L.pick(117,251,477))))
        n=L.pick(6,3,2) if self.curve else min(5,max(1,int(self.w/116))) if L.hi else 1
        if rad>0:
            assert rad<w and z0<=sill<spring and spring+arch<z1,(L.name,rad,w,sill,spring,arch,z1)
            mid=L.pick(11,6,3) if arch else L.pick(6,3,2)
            half=max(1,round(n*(w-rad)/self.w))
            for s in [-1,1]:
                y=np.linspace(rad,w,half+1)*s
                self.skin(np.sort(y),z0,z1,steps)
                self.seam([rad*s]*2,[sill,spring],flip=s>0)
            a=np.linspace(pi,0,mid+1)
            y=rad*np.cos(a);z=spring+arch*np.sin(a)
            if sill>z0:
                self.skin(y,z0,sill,max(1,steps//3))
                self.seam(y,sill,flip=True)
            self.skin(y,z,z1,max(1,steps//2))
            self.seam(y,z)
            for s in [-1,1]:
                yz=[-w,-rad] if s<0 else [rad,w]
                self.seam(np.linspace(*yz,half+1),z0)
            if sill>z0:self.seam(y,z0)
            self.seam(np.r_[np.linspace(-w,-rad,half,endpoint=False),y,np.linspace(rad,w,half+1)[1:]],z1,flip=True)
        else:
            y=np.linspace(-w,w,n+1)
            self.skin(y,z0,z1,steps)
            self.seam(y,z0)
            self.seam(y,z1,flip=True)
        for s in [-1,1]:
            self.seam(w*s,np.linspace(z0,z1,steps+1),flip=s<0)
        if boxing:self.bound(rad,sill,spring+arch*.77)
        return self
    def molding(self,r,spring,rise,wide=17,extrude=13,mat=Cut,seg=None,keystone=True,sill=0,foot=False):
        L=self.L
        n=seg or L.pick(13,9,5)
        if L.far:n=min(n,7)
        a=np.linspace(0,pi,n+1)
        for i,(t0,t1) in enumerate(zip(a,a[1:])):
            key=i==n//2 and keystone
            shorten=.0027 if L.hi else 0
            d=extrude*(1.38 if key else 1)*L.r.uniform(.96,1.04)
            h=wide*(1.43 if key else 1)
            b0=t0+shorten;b1=t1-shorten
            u=v([cos(b0),cos(b1)])
            t=v([sin(b0),sin(b1)])
            edge=r-(1 if key else .77)
            fold=rise-(1 if key else .77)
            y0=edge*u;z0=spring+fold*t
            y1=(r+h)*u;z1=spring+(rise+h)*t
            m=fade(mat,L.r.uniform(.88,1.03))
            p0=self.pos(d,y0,z0);p1=self.pos(d,y1,z1)
            q0=self.pos(-1,y0,z0);q1=self.pos(-1,y1,z1)
            L.grid([p1,p0],m)
            L.grid([p0,q0],m)
            L.grid([q1,p1],m)
            if L.hi:
                for j in (0,1):L.face([p0[j],q0[j],q1[j],p1[j]],m,N=unit(xyz(0,-t[j],u[j]))*(2*j-1))
        if spring<=sill:return
        for sign in (-1,1):
            nsteps=max(1,round((spring-sill)/38)) if L.hi else 1
            for j in range(nsteps):
                a=(j/nsteps)*(spring-sill)+sill
                b=((j+1)/nsteps)*(spring-sill)+sill
                depth=extrude*L.r.uniform(.91,1.03)
                margin=.32 if nsteps>1 else 0
                low=a+margin;high=b-margin
                width=wide*(1.13 if j%2==0 and L.hi else 1)
                y=np.sort(v([r-.71,r+width])*sign)
                c=fade(mat,L.r.uniform(.89,1.04))
                self.reveal(y,low,high,depth,c)
            if foot:
                self.reveal(np.sort(v([r-3,r+wide*1.52])*sign),sill,sill+28,extrude+6.6,mat)
                self.reveal(np.sort(v([r-3,r+wide*1.38])*sign),spring-8,spring+5,extrude+4.1,mat)
        if sill>self.z0+.2:
            self.reveal(np.linspace(-r-wide*1.52,r+wide*1.52,L.pick(5,3,2)),sill-10,sill+1.6,extrude+5.1,mat)
    def reveal(self,y,z0,z1,d,m):
        L=self.L
        f0=self.pos(d,y,z0);f1=self.pos(d,y,z1)
        b0=self.pos(-1,y,z0);b1=self.pos(-1,y,z1)
        L.grid([f0,f1],m)
        if not L.far:
            L.grid([f1,b1],m);L.grid([b0,f0],m)
            for j,s in [(0,-1),(-1,1)]:L.face([f0[j],b0[j],b1[j],f1[j]],m,Y*s)

def ladder(L,zTop,half=45,colors=(Iron,Saffron),z0=0,climb=62,topRise=106):
    """Climber on local X=0, feet facing the ladder at X=-climb."""
    rail,rung=colors
    for s in (-1,1):
        y=s*half
        L.box((-climb,y,(z0+zTop)*.5),(9.83,6.74,zTop-z0),rail,L.pick(.74,0,0))
        L.box((-climb,y,zTop+topRise*.5),(10.2,7.2,topRise),rung,L.pick(.81,0,0))
        L.box((-climb,y,z0+4.1),(33.14,18.42,8.2),Iron,L.pick(.53,0,0))
        if L.mid:
            L.pipe([(-climb,y,zTop+topRise),(-climb+11,y,zTop+topRise+8),(-climb+36,y,zTop+topRise+8),
                    (-climb+45,y,zTop+topRise),(-climb+45,y,zTop)],4.17,rung,L.pick(7,4,3))
            L.box((-climb+45,s*(half+28),zTop+3.4),(23.1,62.54,6.81),Tin,L.pick(1.1,0,0))
        if L.hi:
            for sx in (-1,1):L.pin((-climb+45+sx*6,s*(half+52),zTop+6.8),2.71,2.31,Iron,Z,6)
    count=max(1,round((zTop-z0)/30.6))
    for j in range(0,count,2 if L.far else 1):
        z=zTop-j*(zTop-z0)/count
        L.rod((-climb,-half,z),(-climb,half,z),2.39,rung if j<=3 or j>count-4 else Tin,L.pick(6,4,3),False)
    L.hit(-climb-17,-climb+7,-half-5,half+5,z0,zTop)
