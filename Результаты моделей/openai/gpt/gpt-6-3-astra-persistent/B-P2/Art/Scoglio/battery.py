"""Scoglio Alto, a second-life coastal battery on a faceted limestone headland.
The first gate looks inland along −X. The curved battery faces the sea, +X.
"""
from pathlib import Path
import sys
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART.parent/'Fort'))
from ramparts import *
import saltatlas
saltatlas.activate()
ART=Path(__file__).resolve().parent

DECK=540
ROOF=942
TOWER=1326
POS=[(-2660,-2130),(-1840,-2950),(1540,-2950),(2140,-2250),(2510,-1530),
     (2740,-760),(2800,-320),(2800,320),(2740,760),(2510,1530),(2140,2250),
     (1540,2950),(-1840,2950),(-2660,2130)]
RIDGE=[(1140,-2250),*POS[3:11],(1140,2250)]
Tide=orig('plaster',.86,0,.61)
Silk=orig('flag',.87,0,.48)
Salt=fade(Cut,.95)
Warm=fade(Cut,.85)
Toe=fade(Rock,.71)
Bronze=paint('ad8b54',.55,.65,.44)
Bow=paint('49605b',.61,.29,.68)
Bar=paint('365058',.68,.37,.71)
Port=paint('35565c',.68,.24,.63)
Chip=paint('a55640',.64,.25,.71)
Helm=paint('d5bc8d',.48,.61)
Bay=paint('79a6a0',.46,.36)
Kelp=paint('4d5c46',.67,.26,.61)
Marine=paint('324c50',.56,.31)
PaintedWhite=paint('f0eddc',.63,.19,.61)
Liner=paint('734c34',.83,.08,.51,'planks')
Pine=cloth('737556',tex='cloth')
Dust=paint('54473a',.91,.01,.79,'floor')
Flare=paint('c65c34',.51,.19,.61)
Sig=paint('b74229',.34,.08,.13,'white',glow=1.89)
Radar=replace(orig('screen',.34,.09,.04),glow=.61)
Base=paint('151e20',.62,.21)

def edge(a,b):
    a=planar(a);b=planar(b)
    return (a+b)*.5,np.linalg.norm(b-a),turn(a,b)
def boundaries(poly):
    for i,a in enumerate(poly):
        b=poly[(i+1)%len(poly)]
        yaw=turn(a,b)
        before=turn(poly[i-1],a)
        after=turn(b,poly[(i+2)%len(poly)])
        yield i,edge(a,b),-tan(radians(yaw-before)*.5),tan(radians(after-yaw)*.5)

class SaltPiece(FortPiece):
    def __init__(self,name,level,material,section):
        Kit.__init__(self,name,level,'Scoglio')
        self.boxes=[];self.material=material;self.section=section
    def plate(self,bounds,z,t,m,side=Rock,under=Joint,tile=374):
        if not self.far:
            super().plate(bounds,z,t,m,side,under,tile)
            return
        pts=v(bounds)
        if np.sum(pts[:,0]*np.roll(pts[:,1],-1)-pts[:,1]*np.roll(pts[:,0],-1))<0:pts=pts[::-1]
        pad(self,pts,z,t,m,side,under,1397.)
    def segment(self,p,q,d,z0,z1):
        # A continuous strip on the inner side of a rotated contour.
        c,length,yaw=edge(p,q)
        with self.at(c,angles=(0,0,yaw)):self.hit(-d,0,-length*.5,length*.5,z0,z1)

class Outpost:
    def __init__(self,level):
        self.level=level;self.name='Scoglio'
        self.parts={};self.links=[];self.lights=[]
        self.doors=[((-2660,0,0),180),((-340,2950,0),90),((2800,0,0),0)]
        self.stairs=[((-1220,s*930,0),(-1220,s*1820,DECK),212) for s in (-1,1)]
        self.stairs+=[((440,s*2028,DECK),(1140,s*2028,ROOF),188) for s in (-1,1)]
        self.stairs+=[((1695,-8,ROOF),(1695,-648,TOWER),184)]
        self.trees=[(-774,s*1120,0) for s in (-1,1)]+[(363,s*1375,0) for s in (-1,1)]
        self.props=[]
        self.loot=[]
    def piece(self,name,section='Wall',material='Concrete',parent=None):
        piece=SaltPiece(name,self.level,material,section)
        assert piece.name not in self.parts
        self.parts[piece.name]=piece
        if parent:self.link(parent,name)
        return piece
    def link(self,parent,name):
        self.links.append(('Scoglio'+parent,'Scoglio'+name))
    def light(self,name,p,radius,warm):
        self.lights.append(('Scoglio'+name,p,radius,warm))

# Paving and three roof terraces. At each angled curtain, a rectangular deck
# overlaps the adjoining bay and closes the last triangle with a rotated strip.
def selva(L,s,x0,x1,y0,y1,y2,x2,z,t,m):
    hull=[(x0,y0),(x1,y0),(x1,y1),(x2,y2),(x0,y2)]
    if y0==y1:del hull[1]
    L.plate(v(hull)*[1,s],z,t,m,tile=482)
    if y1>y0:L.hit(x0,x1,y0*s,y1*s,z-t,z)
    L.hit(x0,x2,y1*s,y2*s,z-t,z)
    a=(x1,y1*s);b=(x2,y2*s)
    if s<0:a,b=b,a
    L.segment(a,b,abs((x1-x2)*(y1-y2))/np.linalg.norm(v(a)-v(b))+.5,z-t,z)
def west(L,s,z,t,m,y=620):
    hull=[(-2660,y),(-1840,y),(-1840,2950),(-2660,2130)]
    L.plate(v(hull)*[1,s],z,t,m,tile=478)
    L.hit(-2660,-1840,y*s,2130*s,z-t,z)
    a=(-1840,2950*s);b=(-2660,2130*s)
    if s<0:a,b=b,a
    L.segment(a,b,581,z-t,z)
def nose(L,x,z,t,m):
    hull=[(x,-760),*POS[5:9],(x,760)]
    L.plate(hull,z,t,m,tile=480)
    L.hit(x,2740,-760,760,z-t,z)
    L.hit(2740,2800,-320,320,z-t,z)
    for s in (-1,1):
        a=(2800,320*s);b=(2740,760*s)
        if s<0:a,b=b,a
        L.segment(a,b,62,z-t,z)
def wings(L,s,x,z,t,m):
    hull=[(x,760),(2740,760),(2510,1530),(2140,2250),(x,2250)]
    L.plate(v(hull)*[1,s],z,t,m,tile=478)
    for p,q in [((2740,760),(2510,1530)),((2510,1530),(2140,2250))]:
        a=(p[0],p[1]*s);b=(q[0],q[1]*s)
        L.hit(x,q[0],a[1],b[1],z-t,z)
        if s<0:a,b=b,a
        L.segment(a,b,abs((b[0]-a[0])*(b[1]-a[1]))/np.linalg.norm(v(a)-v(b))+.5,z-t,z)
def terraces(g):
    L=g.piece('Court','Deck')
    L.tiled((-1840,860,-1820,1820),0,78,Pave,tile=477)
    L.tiled((-2660,-1840,-620,620),0,78,Flags,tile=410)
    def paved(L,x0,x1,y0,y1,w,m=Cut):
        L.rect(((x0+x1)*.5,(y0+y1)*.5,.36),x1-x0,y1-y0,m,Z,-Y)
    if L.mid:
        for s in (-1,1):
            # Two narrow inlays outline the traditional rainwater runnels.
            for y,width,c in [(283,23,Warm),(301,9,Toe),(316,14,Warm)]:
                for x in range(-2640,850,499):paved(L,x,x+496,s*y-width*.5,s*y+width*.5,width,c)
            for x,width,c in [(-575,27,Warm),(-100,22,Warm),(-596,8,Toe),(-84,8,Toe)]:
                for j in range(3):paved(L,x-width*.5,x+width*.5,(324+j*498)*s,(818+j*498)*s,width,c)
        if L.hi:
            for x in [-2330,-1657,-742,177,745]:
                for s in (-1,1):
                    L.box((x,s*303,.35),(81,21,1.1),Coal)
                    for dx in range(-35,36,7):L.box((x+dx,s*303,1.18),(3.1,19,1.04),Iron)
    L=g.piece('Causeway','Deck')
    L.tiled((-2660,-1840,-620,620),DECK,42,Pave,tile=431)
    for s in (-1,1):
        k=signletter(s)
        L=g.piece('Floor'+k,'Deck')
        west(L,s,0,78,Flags)
        L.tiled((-1840,860,1820*s,2950*s),0,78,Flags,tile=466)
        selva(L,s,860,2140,2250,2250,2950,1540,0,78,Flags)
        wings(L,s,860,0,78,Flags)
        west(g.piece('Landing'+k,'Deck'),s,DECK,42,Pave)
        L=g.piece('Loggia'+k,'Deck')
        L.tiled((-1840,-338,1820*s,2950*s),DECK,42,Pave,tile=440)
        L=g.piece('Terrace'+k,'Deck')
        L.tiled((-338,860,1820*s,2950*s),DECK,42,Pave,tile=440)
        selva(L,s,860,2140,2250,2250,2950,1540,DECK,42,Pave)
        wings(g.piece('Flank'+k,'Deck'),s,860,DECK,42,Flags)
        wings(g.piece('Roof'+k,'Deck'),s,1140,ROOF,35,Pave)
    nose(g.piece('GateFloor','Deck'),860,0,78,Flags)
    nose(g.piece('Drum','Deck'),860,DECK,42,Flags)
    nose(g.piece('Roof','Deck'),1140,ROOF,35,Pave)

class Escarp(Curtain):
    def __init__(self,L,width,m0,m1,z0,z1,thick=80,toe=0,outer=Rock,inner=Tide):
        super().__init__(L,width,m0,m1,thick,outer,inner,toe,z0,z1)
        self.sole=z0
    def pos(self,x,y,z):
        x,y,z=np.broadcast_arrays(v(x),v(y),v(z))
        x=x+self.toe*cl((361.-z)/361.)*cl(1+x/self.d)
        u=cl((np.abs(y)-self.gap)/(self.w*.5-self.gap))
        return xyz(x,y+np.where(y<0,self.m0,self.m1)*x*u,z)
    def normal(self,x,p):
        n=np.broadcast_to(X,p.shape).copy()
        if x==0:n[...,2]=self.toe/361.*(p[...,2]<361)
        return unit(n)
    def uv(self,y,z):
        h=self.z1-self.z0
        # Rotate between half-course shifts while keeping wall seams aligned.
        w=min(1.,self.w/667.)
        u=(1-w)*self.u0+w*(.5-y/self.w)
        if self.u0>.48:u=1.-u
        return np.stack((u,(self.z1-z)/h),axis=-1)
    def bound(self,rad,sill,cap):
        L=self.L;w=self.w*.5;d=self.d;z0=self.z0;z1=self.z1
        if rad:
            L.hit(-d,7,-w,-rad,z0,z1)
            L.hit(-d,7,rad,w,z0,z1)
            if sill>z0+.5:L.hit(-d,17,-rad,rad,z0,sill)
            if cap<z1-.5:L.hit(-d,0,-rad,rad,cap,z1)
        else:L.hit(-d,7,-w,w,z0,z1)
        if self.toe:
            if rad and sill<81:
                L.hit(-1,self.toe,-w,-rad,z0,89)
                L.hit(-1,self.toe,rad,w,z0,89)
            else:L.hit(-1,self.toe,-w,w,z0,89)
    def sillband(self,z,h,d,mat,split=False):
        L=self.L
        w=self.w*.5
        spans=[(-w,-self.gap),(self.gap,w)] if split and self.gap else [(-w,w)]
        for y in spans:
            a=self.pos(d,y,z);b=self.pos(d,y,z+h)
            c=self.pos(-3,y,z+h);e=self.pos(-3,y,z)
            uv=np.stack(np.meshgrid([0.,1.],[.51,.51+h/390]),axis=-1)
            L.grid([a,b],mat,uv=uv)
            L.grid([b,c],mat,uv=uv)
            if L.hi:
                L.grid([e,a],fade(mat,.82),uv=uv)
                if split:
                    for j in (0,1):L.face([a[j],b[j],c[j],e[j]],mat,N=Y*(2*j-1))
    def bay(self,rad,sill,spring,arch,trim=0):
        L=self.L
        if L.far and sill>self.z0+15:
            # Keep the actual port open for scoped views. One span per jamb
            # and two above the crown suffice against the dark recess.
            self.gap=rad;self.bound(rad,sill,spring+.77*arch)
            w=self.w*.5;z0=self.z0;z1=self.z1
            for sign in (-1,1):
                self.skin(np.sort(v([rad,w])*sign),z0,z1,1)
                self.seam([rad*sign]*2,[sill,spring],flip=sign>0)
                self.seam([w*sign]*2,[z0,z1],flip=sign<0)
            a,b=v([-rad,rad]),v([-rad,0,rad])
            z=v([spring,spring+arch,spring])
            self.skin(a,z0,sill,1);self.skin(b,z,z1,1)
            self.seam(a,sill,flip=True);self.seam(b,z)
            self.seam([-w,w],z0);self.seam([-w,w],z1,flip=True)
        else:self.build(rad,sill,spring,arch)
        if rad>0 and L.mid and trim:
            if trim>1 or L.hi:self.molding(rad,spring,arch,wide=25 if trim==3 else 18,extrude=16 if trim==3 else 11,mat=Salt,seg=L.pick(15 if trim==3 else 11,7,4),sill=sill,foot=trim>1)
            if trim==1 and not L.hi:self.reveal(v([-rad-16,rad+16]),sill-10,sill+1,14,fade(Salt,.91))
        return self

def narrow_quoin(L,S,side):
    if L.far:return
    top=S.z1;bot=max(0,S.z0)
    n=ceil((top-bot)/54)
    for j in range(n):
        low=bot+(top-bot)*j/n+1.4
        high=bot+(top-bot)*(j+1)/n
        w=62+(j%2)*35
        span=np.sort(v([S.w*.5-w,S.w*.5])*side)
        if L.hi:S.reveal(span,low,high,9,blockmat(L))
        elif j%2==0:
            L.grid([S.pos(5,span,low),S.pos(5,span,high)],Warm)

def parapet(L,width,z,m0,m1,solid=False):
    """Merlons with chamfered individual caps tied to their support curtain."""
    n=max(1,round(width/283))
    h=72
    S=Escarp(L,width,m0,m1,z,z+h,thick=66,outer=Joint,inner=Joint)
    if solid:
        S.z1=z+147
        S.build()
        if L.mid:S.sillband(z+131,21,15,blockmat(L))
        return
    S.build()
    if L.mid:S.sillband(z+61,17,11,blockmat(L))
    pitch=width/n
    w=pitch*.56
    for i in range(n):
        y=-width*.5+pitch*(i+.5)
        S0=z+h-1
        L.hit(-65,4,y-w*.5,y+w*.5,S0,z+146)
        if L.far:
            L.box((-31,y,z+108),(66,w,73),Joint,skip=[-3])
            continue
        L.box((-31,y,z+103),(67,w,65),fade(Joint,L.r.uniform(.89,1.07)),skip=[-3])
        L.box((-31,y,z+140),(79,w+11,15),blockmat(L),2 if L.hi else 0)
        if L.hi:
            for yy in (y-w*.5+3,y+w*.5-3):
                L.box((4,yy,z+105),(6,11,54),blockmat(L,.97),skip=[-1])
    if L.hi:
        for y in np.arange(-width*.5+51,width*.5,181):
            L.box((-36,y,z+75),(69,1.8,5.6),Damp,skip=[-3])
def guardian(g,name,c,width,yaw,m0,m1,z,parent,solid=False):
    # Crenels are independent of their supporting floors during destruction.
    L=g.piece(name,'Wall','Concrete',parent)
    with L.at(c,angles=(0,0,yaw)):parapet(L,width,z,m0,m1,solid)

def panels(g,upper=False):
    outline=RIDGE if upper else POS
    z0=DECK if upper else 0
    z1=ROOF-35 if upper else DECK-42
    thick=77 if upper else 96
    for idx,(center,width,yaw),m0,m1 in boundaries(outline):
        # Directions are those of a CCW tour. Front is local +X in each bay.
        names=['ChamferL','ShoreL','PierL','WaveL','ReefL','ArcL','Water','ArcR',
               'ReefR','WaveR','PierR','ShoreR','ChamferR','Gatehouse']
        if upper:names=['UpperL','GunL','BatteryL','LookL','Sea','LookR','BatteryR','GunR','UpperR','Balcony']
        name=names[idx]
        center=np.round(center,6)
        top=upper or idx not in range(3,10)
        # Multiple spans allow the visual rhythm to follow local circulation.
        if name=='Gatehouse':parts=[(818,'slot'),(817,'slot'),(990,'gate'),(817,'slot'),(818,'slot')]
        elif name.startswith('Shore'):
            parts=[(1020,'port'),(960,'passage' if name.endswith('R') else 'port'),(680,'slot'),(720,'port')]
            if name.endswith('R'):parts=parts[::-1]
        elif name.startswith('Chamfer'):parts=[(width*.5,'slot')]*2
        elif name=='Water':parts=[(width,'passage')]
        elif name=='Balcony':parts=[(640,'brick'),(620,'arc'),(661,'arc'),(658,'arc'),(661,'arc'),(620,'arc'),(640,'brick')]
        elif name.startswith('Upper'):
            parts=[(width,'upper')]
        elif name.startswith('Arc') or name.startswith('Look'):parts=[(width,'slot')]
        else:parts=[(width,'port')]
        assert abs(sum(i[0] for i in parts)-width)<.01,(name,parts,width)
        if len(parts)==2 and parts[-1][0]<160:
            parts=[(width,'upper')]
        done=0
        for j,(w,mode) in enumerate(parts):
            label=name+str(j) if len(parts)>1 else name
            a=m0 if j==0 else 0;b=m1 if j==len(parts)-1 else 0
            c=center+rot(0,0,yaw)@Y*(-width*.5+done+w*.5)
            done+=w
            support=None
            if upper:
                support='Drum' if abs(c[1])<760 else 'Flank'+signletter(c[1])
            L=g.piece(label,parent=support)
            with L.at(c,angles=(0,0,yaw)):
                outer=Joint if upper and name=='Balcony' else Rock
                inner=Joint if mode=='gate' else Tide
                S=Escarp(L,w,a,b,z0,z1,thick,0 if upper else 55,outer,inner)
                data={'slot':(62,115,206,27,1),'port':(146,97,211,53,1),'gate':(264,0,426,58,3),
                      'passage':(121,0,243,79,2),'upper':(113,0,236,64,2),'brick':(0,0,0,0,0),
                      'arc':(188,0,219,92,2)}
                r,h,k,arch,trim=data[mode]
                if upper and mode=='port':r,h,k,arch=178,94,199,61
                S.bay(r,h+z0,k+z0,arch,trim)
                if L.mid:
                    if not upper:
                        S.sillband(10,55,17,Toe,mode in ('gate','passage'))
                        S.sillband(65,13,16,Warm,mode in ('gate','passage'))
                        S.sillband(342,19,15,blockmat(L,.88),mode=='gate')
                    if mode!='gate':S.sillband(z1-31,31,16,blockmat(L,.89))
                    if L.hi and mode!='gate':S.sillband(z1-44,11,8,Damp)
                    if a:narrow_quoin(L,S,-1)
                    if b:narrow_quoin(L,S,1)
                    if mode in ('slot','port'):
                        # Recessed gun sill and hinge plates.
                        L.box((-thick*.57,0,h+z0+1.7),(thick*.96,2*r+15,6),Salt,skip=[-3])
                        if L.hi:
                            for side in (-1,1):
                                L.box((-thick-4,side*(r+15),z0+k-27),(9,14,72),Oxide)
                                for dz in (-51,0):L.pin((-thick-8,side*(r+15),z0+k+dz),5,7,Bronze,-X,6)
                if mode=='gate':
                    if L.mid:
                        for s in (-1,1):
                            # Return-bonded gate piers and dock bumper strips.
                            L.box((37,s*383,241),(79,142,498),Joint,skip=[-1])
                            for z,h,m,depth in [(21,42,Damp,168),(68,47,Warm,161),(408,25,Salt,163),(462,34,Salt,176)]:
                                L.box((39,s*383,z),(104,depth,h),m,L.pick(2,0,0))
                            wallboard(L,(105,s*383,228),(111,111),'station' if s<0 else 'crest',base=Bar,margin=4,height=28)
                            if L.hi:
                                L.box((88,s*383,147),(5,151,5),Bronze)
                                for i in range(6):L.box((78,s*383,103+i*51),(6,143,3),Warm)
                                L.box((41,s*285,74),(66,41,151),Marine)
                                L.rect((74.2,s*285,76),38,75,'strip',X)
                    L.box((15,0,492),(69,995,36),Salt)
                    if L.mid:L.box((18,0,519),(80,1059,25),Warm)
            if top and name!='Balcony':
                parent='Roof' if upper and abs(c[1])<760 else 'Roof'+signletter(c[1]) if upper else 'Causeway' if abs(c[1])<620 else 'Landing'+signletter(c[1]) if c[0]<-1840 else 'Loggia'+signletter(c[1]) if c[0]<-338 else 'Terrace'+signletter(c[1])
                guardian(g,'Cap'+label,c,w,yaw,a,b,ROOF if upper else DECK,parent,mode=='gate')
                if mode=='gate':
                    D=g.parts['ScoglioCap'+label]
                    with D.at(c,angles=(0,0,yaw)):
                        D.box((-16,0,DECK+98),(123,669,209),Joint)
                        D.hit(-78,45,-331,331,DECK,DECK+198)
                        D.box((-12,0,DECK+212),(157,722,31),Salt)
                        wallboard(D,(67,0,DECK+99),(568,142),'name',base=Bronze,margin=6,height=24)
                        if D.mid:
                            for s in (-1,1):
                                D.box((-6,s*321,DECK+110),(141,34,196),Warm)
                                D.pin((-10,s*293,DECK+225),36,23,Oxide,Z,10)
                                D.oval((-10,s*293,DECK+279),(34,34,42),Bronze,D.pick(13,7,4),D.pick(7,4,3))
                    g.link(label,'Cap'+label)

def arcade(g):
    # Repeated three-centre gallery portals around the inner court.
    for side in ('Land','East','South','North'):
        if side=='Land':a=(-1840,-1820);b=(-1840,1820);parts=[(662,'arch'),(663,'arch'),(990,'gate'),(663,'arch'),(662,'arch')]
        if side=='East':a=(860,1820);b=(860,-1820);parts=[(720,'arch'),(710,'arch'),(780,'arch'),(710,'arch'),(720,'arch')]
        if side=='South':a=(860,-1820);b=(-1840,-1820);parts=[(740,'arch'),(920,'arch'),(1040,'blank')]
        if side=='North':a=(-1840,1820);b=(860,1820);parts=[(1040,'blank'),(920,'arch'),(740,'arch')]
        p,width,yaw=edge(a,b)
        assert abs(sum(x for x,_ in parts)-width)<.001
        done=0.
        for j,(w,mode) in enumerate(parts):
            c=p+rot(0,0,yaw)@Y*(-width*.5+done+w*.5)
            done+=w
            label=side+str(j)
            L=g.piece(label)
            with L.at(c,angles=(0,0,yaw)):
                S=Escarp(L,w,0,0,0,498,71,0,Joint,Tide)
                if mode=='gate':S.bay(264,0,426,58,3)
                elif mode=='arch':S.bay(min(251,w*.325),0,243,139,2)
                else:S.bay(0,0,0,0,0)
                if L.mid:
                    S.sillband(451,32,14,Salt,mode=='gate')
                    S.sillband(483,14,27,Damp)
                    if mode!='gate':S.sillband(42,19,6,blockmat(L),True)
                    if L.hi and mode!='blank':
                        for s in (-1,1):
                            L.box((9,s*(w*.5-17),221),(29,32,447),Rock,skip=[-1])
                            L.box((18,s*(w*.5-17),47),(41,43,89),Warm)
                            L.box((16,s*(w*.5-19),431),(42,39,39),Salt)
                    if mode=='blank':
                        wallboard(L,(9,366 if side=='North' else -366,257),(198,99),'post' if side=='North' else 'path',base=Marine,height=12)
                    if side=='East' and j==2:
                        wallboard(L,(9,0,432),(276,68),'post',base=Marine,height=12)
                if mode=='gate':
                    L.box((9,0,507),(36,951,47),Warm)
                    if L.mid:
                        for s in (-1,1):
                            L.box((16,s*377,243),(45,108,481),Joint)
                            L.disc((39,s*377,243),52,'crest',X,19)
                if (side=='South' and j==1) or (side=='East' and j==4):
                    if L.mid:
                        # Two wooden doors still hang back against the wall.
                        radius=min(251,w*.325)
                        for s in (-1,1):
                            span=w*.5-radius-28
                            with L.at((1,s*(radius+5),0),angles=(0,0,(-12 if side=='East' else -24)*s)):
                                L.box((16,s*span*.5,124),(9,span,238),Slats)
                                for z in [38,176,213]:
                                    L.box((22,s*span*.5,z),(4,span*.96,12),Iron)
                                if L.hi:
                                    for yy in np.arange(10,span-5,17):L.box((21,s*yy,124),(.85,1.5,236),Liner)
                                    L.latheRing((25,s*(span-26),114),11,2.1,Bronze,12,X)
