"""Fort Iris. Original limestone curtains, raked bastions and firing walks."""
from pathlib import Path
import sys
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART.parent/'Coast'))
from masonry import *
import irisatlas
irisatlas.activate()
ART=Path(__file__).resolve().parent

Rock=orig('stone',.88,0,.81)
Cut=orig('concrete',.85,0,.71)
Joint=orig('ashlar',.88,0,.77)
Brick=orig('vault',.91,0,.69)
Ochre=orig('plaster',.87,0,.64)
Pave=orig('pave',.83,0,.64)
Flags=orig('floor',.86,0,.72)
Cotta=orig('tile',.77,0,.72)
Warm=fade(Cut,.94)
Damp=fade(Rock,.76)
Oxide=orig('oxide',.6,.41,.69)
Coal=paint('303733',.65,.43)
Pale=paint('ccc5aa',.71,.19)
Sage=paint('80816a',.67,.31)
Deep=paint('48534a',.59,.23)
Marine=paint('34535a',.59,.31)
Camo=orig('camo',.89,.01,.46)
Cable=paint('2c312d',.56,.04)
Hemp=orig('rope',.91,.01,.51)
Felt=orig('cloth',.89,.01,.57)
Slats=orig('planks',.8,.01,.59)
Flare=paint('e47841',.43,.17)
Honey=paint('f9d697',.21,.04,.031,'white',glow=3.41)
Tube=paint('edecd3',.21,.04,.031,'white',glow=4.4)
Rod=paint('625b47',.55,.47)
Quarry=paint('958776',.84,.01,.76,'concrete')
PAD=432.
SOFFIT=397.
DECK=432.
RISE=432./719.
def plank(L,tone=1):
    return fade(Slats,L.r.uniform(.86,1.08)*tone).crop(.06+L.r.uniform(0,.26),L.r.randrange(8)*.111+.014,.671,.089)
def blockmat(L,tone=1):
    return fade(Cut,L.r.uniform(.82,1.07)*tone).crop(L.r.uniform(0,.57),L.r.uniform(0,.48),.43,.49)
def turn(q,p):
    return degrees(atan2(p[1]-q[1],p[0]-q[0]))-90
def planar(xy):return np.r_[v(xy)[:2],0.]
def signletter(side):return 'R' if side>0 else 'L'
def rect(x0,x1,y0,y1):return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def wallboard(L,p,size,style,n=X,base=Coal,margin=3,height=3):
    with L.at(p,R=np.stack((n,unit(np.cross(Z,n)),Z),axis=-1)):
        w,h=size
        L.box((-height*.5,0,0),(height,w+2*margin,h+2*margin),base,L.pick(.46,0,0))
        L.rect((.29,0,0),w,h,style,X)
        if L.hi:
            for a in (-1,1):
                for b in (-1,1):L.pin((.24,a*(w*.5-.97),b*(h*.5-1.11)),.72,.37,Bolt,X,5)
def sag(L,a,b,drop,r=.97,m=Cable,n=None):
    t=np.linspace(0,1,n or L.pick(13,6,3))[:,None]
    p=v(a)+(v(b)-v(a))*t-4*drop*t*(1-t)*Z
    L.pipe(p,r,m,L.pick(5,3,3),caps=False)

class FortPiece(Piece):
    def __init__(self,name,level,material,section):
        Kit.__init__(self,name,level,'Fort')
        self.boxes=[];self.material=material;self.section=section
    def face(self,points,m,N=None,uv=None,shade=1):
        m=surface(m)
        if m.tex in ('concrete','metal','oxide','ashlar','plaster','stone','vault','cloth','camo','planks') and uv is not None and len(points)==4:
            if tuple(uv[0])==(0,0) and tuple(uv[2])==(1,1):
                p=v(points)
                size=np.linalg.norm(p[[1,3]]-p[0],axis=1)
                span=np.maximum(.032,size/max(1,np.max(size),161 if m.tex in ('stone','concrete','ashlar') else 17))
                if m.tex=='planks' and m.uv[3]<.5:span=np.ones(2)
                uv=(v(uv)-.5)*span+.5
        Kit.face(self,points,m,N,uv,shade)
    def plate(self,bounds,z,t,m,side=Rock,under=Joint,tile=374):
        pts=v(bounds)
        if np.sum(pts[:,0]*np.roll(pts[:,1],-1)-pts[:,1]*np.roll(pts[:,0],-1))<0:pts=pts[::-1]
        if self.far:tile=4000
        pad(self,pts,z,t,m,side,under,tile)
    def tiled(self,bounds,z,t,m=Pave,side=Rock,under=Joint,tile=374,blocking=True):
        self.plate(rect(*bounds),z,t,m,side,under,tile)
        if blocking:self.hit(*bounds,z-t,z)
    def panel(self,p,m,aim,back=None,uv=None,shift=.4):
        p=v(p);N=unit(np.cross(deriv(p,1),deriv(p,0)))
        if np.mean(N.reshape(-1,3),axis=0)@v(aim)<0:N=-N
        self.grid(p,surface(m),N,uv=uv)
        if back is not None:self.grid(p-shift*N,surface(back),-N,uv=uv,shade=.88)

class Fort:
    def __init__(self,level):
        self.level=level;self.name='Fort'
        self.parts={};self.links=[];self.lights=[]
        self.doors=[((804,0,0),0),((-1020,0,0),180),((-143,1540,0),90)]
        self.stairs=[((251,115,0),(251,834,DECK),184),((-429,-115,0),(-429,-834,DECK),184)]
        self.loot=[]
        self.spawn=[]
    def piece(self,name,section='Wall',material='Concrete',parent=None):
        piece=FortPiece(name,self.level,material,section)
        assert piece.name not in self.parts
        self.parts[piece.name]=piece
        if parent:self.link(parent,name)
        return piece
    def link(self,parent,name):
        self.links.append(('Fort'+parent,'Fort'+name))
    def light(self,name,p,radius,warm):
        self.lights.append(('Fort'+name,p,radius,warm))

class Curtain(Panel):
    """The scarp flares into a sloping foot below the cordon.

    Mitered corners meet at every height. Recessed windows retain their clear
    widths as the outside face grows and the inner hall remains plumb.
    """
    def __init__(self,L,width,m0=0,m1=0,thick=86,outer=Rock,inner=Joint,batter=39,z0=-19,z1=SOFFIT):
        super().__init__(L,width,z0,z1,thick,outer,inner,seed=sum(map(ord,L.name)))
        self.toe=batter;self.m0=m0;self.m1=m1
    def pos(self,x,y,z):
        x,y,z=np.broadcast_arrays(v(x),v(y),v(z))
        offset=self.toe*np.clip((339.-z)/339.,0,1)*np.clip(1+x/self.d,0,1)
        x=x+offset
        w=self.w*.5
        u=np.clip((np.abs(y)-self.gap)/(w-self.gap),0,1)
        y=y+np.where(y<0,self.m0,self.m1)*x*u
        return xyz(x,y,z)
    def normal(self,x,p):
        n=np.broadcast_to(X,p.shape).copy()
        if x==0:n[...,2]=self.toe/339.*(p[...,2]<339)
        return unit(n)
    def uv(self,y,z):
        h=self.z1-self.z0
        w=min(1.,self.w/487)
        u=(1-w)*self.u0+w*(.5-y/self.w)
        if self.u0>.41:u=1.-u
        ratio=min(1.,h/384.)
        return np.stack((u,(1-ratio)*self.v0+ratio*(self.z1-z)/h),axis=-1)
    def bound(self,rad,sill,cap):
        L=self.L
        w=self.w*.5
        d=self.d
        z0=self.z0;z1=self.z1
        L0=min(0.,-.56*d*self.m0)
        R0=max(0.,-.56*d*self.m1)
        if rad:
            L.hit(-d,10,-w+L0,-rad,z0,z1)
            L.hit(-d,10,rad,w+R0,z0,z1)
            if sill>.1:L.hit(-d,21,-rad,rad,z0,sill)
            L.hit(-d,0,-rad,rad,cap,z1)
        else:L.hit(-d,10,-w+L0,w+R0,z0,z1)
        if self.toe:
            if not rad or sill>88:
                L.hit(-1,self.toe,-w,w,z0,86)
            else:
                L.hit(-1,self.toe,-w,-rad,z0,86)
                L.hit(-1,self.toe,rad,w,z0,86)
    def course(self,z,h,depth,m,inner=0):
        w=self.w*.5
        A=[(-w,w)] if not self.gap or z>322 else [(-w,-self.gap),(self.gap,w)]
        for a,b in A:
            y=v([a,b])
            p=self.pos(depth,y,z)
            q=self.pos(depth,y,z+h)
            top=self.pos(inner,y,z+h)
            under=self.pos(inner,y,z)
            if b-a>28:
                span=min(1.,(b-a)/411.)
                uv=np.stack(np.meshgrid([0.,span],[0.,max(.081,h/331)]),axis=-1)
                L=self.L
                L.grid([p,q],m,uv=uv)
                L.grid([q,top],m,uv=np.stack(np.meshgrid([0.,span],[0.,max(.081,abs(inner-depth)/331)]),axis=-1))
                if L.mid:
                    L.grid([under,p],fade(m,.84))
                    if inner<-self.d:L.grid([top,under],m,uv=uv)
                    for i,s in [(0,-1),(-1,1)]:
                        L.face([p[i],q[i],top[i],under[i]],m,N=s*Y)
    def quoins(self,left=True):
        L=self.L
        if not L.mid:return
        s=-1 if left else 1
        w=self.w*.5
        n=L.lod(11,5)
        for k in range(n):
            gap=.59 if L.hi else .27
            z0=SOFFIT*k/n+gap;z1=SOFFIT*(k+1)/n-gap
            y0=w-(L.r.uniform(35,42) if k%2 else L.r.uniform(64,78))
            y0=max(y0,self.gap+6.)
            if y0>w-4:continue
            y=np.sort(v([s*y0,s*w]))
            d=L.r.uniform(2.07,5.64)
            self.reveal(y,z0,z1,d,blockmat(L))

def edges():
    # Counter-clockwise outline. Every segment is one breakable wall.
    chain=[
        ('Return',(804,290),(804,620),'slot'),
        ('Face',(804,620),(1106,1280),'port'),
        ('Rake',(1106,1280),(618,1660),'port'),
        ('Neck',(618,1660),(540,1540),'solid'),
        ('Fore',(540,1540),(88,1540),'slot'),
        ('Mid',(88,1540),(-374,1540),'slot'),
        ('Aft',(-374,1540),(-1020,1540),'port'),
        ('Corner',(-1020,1540),(-1020,936),'port'),
        ('Back',(-1020,936),(-1020,252),'slot')]
    loop=[('Gate',(804,-290),(804,290),'gate')]
    loop.extend((n+'R',a,b,'side' if n=='Mid' else k) for n,a,b,k in chain)
    loop.append(('Postern',(-1020,252),(-1020,-252),'rear'))
    loop.extend((n+'L',(b[0],-b[1]),(a[0],-a[1]),k) for n,a,b,k in chain[::-1])
    for i,(name,a,b,k) in enumerate(loop):
        origin=.5*(planar(a)+planar(b))
        yaw=turn(a,b)
        before=turn(*loop[i-1][1:3])
        after=turn(*loop[(i+1)%len(loop)][1:3])
        low=-tan(radians(yaw-before)*.5)
        high=tan(radians(after-yaw)*.5)
        yield name,origin,yaw,float(np.linalg.norm(v(a)-v(b))),low,high,k

def wall(g,name,p,yaw,width,m0,m1,kind):
    L=g.piece(name)
    r,sill,spring,rise={
        'gate':(164,0,209,111),'side':(106,0,218,82),'rear':(125,0,218,87),
        'solid':(0,0,0,0),'port':(91,106,191,65),'slot':(51,123,207,41)}[kind]
    dust=fade(Rock,L.r.uniform(.93,1.01))
    if kind=='gate':dust=Joint
    with L.at(p,angles=(0,0,yaw)):
        panel=Curtain(L,width,m0,m1,outer=dust,inner=Joint,z0=0 if r and not sill else -19)
        panel.build(r,sill,spring,rise)
        if L.mid:
            panel.course(331,14,9.3,Warm,-2)
            panel.course(375,21,10.1,Cut,-2)
            if L.hi:
                panel.course(345,5.9,12.4,fade(Cut,.91),-2)
                panel.course(32,23,4.7,fade(Cut,.74),-3)
            if abs(m0)>.27:panel.quoins(True)
            if abs(m1)>.27:panel.quoins(False)
        if not r:return
        door=kind in ('gate','rear','side')
        if L.mid or door:
            wide=36 if kind=='gate' else 24 if door else 17
            depth=17 if kind=='gate' else 12 if door else 8
            panel.molding(r,spring,rise,wide,depth,Cut,seg=L.pick(15 if door else 11,7,5),sill=sill,foot=door)
        if not door and L.mid:
            # Splayed limestone sills and tie bars below the gun opening.
            L.box((-87,0,sill-6),(8,2*r+28,12),blockmat(L),L.pick(1.1,0,0))
            if L.hi:
                for s in (-1,1):
                    q=panel.pos(5.3,(r+41)*s,sill-49)
                    L.box(q,(7.,20.13,22.),Coal,1.21)
                    L.pin(q+X*3.1,4.21,6.8,Iron,X,7)
        if door:
            L.tiled((-92,96,-r-2,r+2),.84,21,Flags,blocking=False)
            if L.hi:
                for s in (-1,1):
                    for z in [53,181]:
                        q=v([-36,s*(r-1),z])
                        L.box(q,(20,5,21),Coal,1)
                        L.rod(q-Z*13-Y*s*4,q+Z*13-Y*s*4,4.2,Iron,7)

def parapet(g,name,p,yaw,width,m0,m1,kind):
    if kind=='solid':return
    L=g.piece('Cap'+name,'Wall','Concrete',name)
    cutA=169. if name=='RakeR' else (43. if name=='FaceL' else 0.)
    cutB=172. if name=='FaceR' else (74. if name=='RakeL' else 0.)
    left=-width*.5+cutA;right=width*.5-cutB
    w=right-left;mid=.5*(left+right)
    with L.at(p,angles=(0,0,yaw)):
        with L.at(Y*mid):
            c=Curtain(L,w,m0 if not cutA else 0,m1 if not cutB else 0,thick=57,outer=Rock,
                      inner=Joint,batter=0,z0=DECK,z1=DECK+72)
            c.build(boxing=False)
            L.hit(-57,0,-w*.5,w*.5,DECK,DECK+78.)
            if L.mid:
                c.course(DECK+71.,10.,5.3,Cut,-62.)
                if L.hi:c.course(DECK+60.,6.1,4.7,fade(Cut,.93),-1.)
        if name=='Gate':
            L.solid(-57,0,-213,213,DECK+71.,DECK+122,Joint)
            if L.mid:L.box((-25,0,DECK+128),(72,449,13),Cut,1.4)
            return
        slots=max(2,int(round(w/206)))
        for j in range(slots):
            if name in ('FaceL','RakeL','AftR') and j==0:continue
            u0=left+(j+.5)*w/slots
            half=min(53.,.269*w/slots)
            top=DECK+(145 if kind=='port' else 157)
            L.solid(-54,-1,u0-half,u0+half,DECK+71.,top,Joint,1.3 if L.hi else 0)
            if L.mid:
                L.box((-27.,u0,top+4.3),(62,half*2+9.1,12),blockmat(L),L.pick(1.9,0,0))
                if L.hi:
                    L.box((.68,u0,top-29),(4.1,2*half+1.23,31.17),blockmat(L),.86)
                    for sign in (-1,1):
                        L.box((-26,u0+(half-.57)*sign,top-51),(54,4.7,22.76),blockmat(L),.71)

def exterior(g):
    for row in edges():
        wall(g,*row)
        parapet(g,*row)
