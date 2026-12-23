"""Hotel Miralba. A 1968 modernist holiday slab converted to an evacuation post.
The drive runs along Y through the front canopy. The garden lies behind −X.
All positions, including door clearances and floor heights, are centimetres.
"""
from pathlib import Path
import sys
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART.parent/'Terminal'))
from albabase import *
import miratlas
miratlas.activate()
ART=Path(__file__).resolve().parent

ZONES=(0,456,816,1176,1536,1896)
COURT=126
ROOFZ=1896
CROWN=2358
HELIPAD=(-326,0,ROOFZ)
CENTER=260
ROOMX=1076
SIDE=1900
HEIGHT=328
PITCH=760
ENTRY=1560
POOL=-2685
EDGE=1382
EXT=1499
EAVES=738
PLUM=paint('523c4a',.57,.14,.56)
MINT=paint('88bcb7',.51,.21,.56)
CLAY=paint('c45e40',.64,.18,.63)
WHEAT=paint('c6a567',.58,.24,.68)
COFFEE=paint('5a3d31',.54,.21,.56)
GRASS=paint('65705a',.79,.02,.71)
FELT=cloth('795244')
MICA=orig('patina',.61,.38,.55)
BAND=orig('stripe',.82,.03,.58)
TERRA=paint('df6c41',.61,.11,.62)
BRICK=orig('brick',.81,.01,.64)
WOOL=orig('carpet',.91,.02,.49)
VENEER=orig('planks',.56,.09,.46)
IVORY=orig('ivory',.78,.03,.66)
PAPER=orig('paper',.79,.01,.4)
BLIND=paint('dfc99e',.73,.02,.53,'cloth')
GOLDMETAL=paint('c49654',.41,.63,.53)
CYAN=paint('397678',.53,.29,.74)
PALE=paint('f0d7b1',.71,.14,.54)
CAST=orig('concrete',.84,.01,.68)
MATTRESS=cloth('d8d1b4')
SIGNAL=paint('ffab59',.24,.05,.01,'white',glow=2.88)

def framepanel(L,p,w,h,key,n=X,base=DARK,sill=1.5,depth=3):
    p=v(p);s=unit(np.cross(Z,n))
    with L.at(p,R=np.stack((n,s,Z),axis=-1)):
        L.box((-depth*.5,0,0),(depth,w+sill*2,h+sill*2),base)
        L.skin((.31,0,0),w,h,key)
def poster(L,p,w,h,key,n=X):
    L.skin(v(p),w,h,key,n)
    if L.hi:
        axis=unit(np.cross(Z,n))
        with L.at(p,R=np.stack((n,axis,Z),axis=-1)):
            for s in (-1,1):
                L.box((0,s*(w+3)*.5,0),(6,3,h+6),GOLDMETAL)
                L.box((0,0,s*(h+3)*.5),(6,w+6,3),GOLDMETAL)
def localnum(k,side,slot):
    return int(k*100+slot+(1 if side<0 else 6))
def floorname(k,y):
    letter='A' if y<-379 else 'C' if y>379 else 'B'
    return 'Floor'+str(k)+letter
def label(s):return 'S' if s<0 else 'N'
def balcony(y,level,j):
    # A sequence of convex cast concrete bows, rising in a zigzag stack.
    peak=EXT-EDGE
    u=cl((v(y)+380)/760)
    return EDGE+peak*np.sin(pi*u)**1.37*(.59 if (level+j)%2 else 1.)
def glass(L,G,ya,yb,z0,z1,n=3,lower=False,broken=False):
    """Fixed tinted panes break out separately from the sliding tracks."""
    ys=np.linspace(ya,yb,n+1)
    if not broken:G.hit(1,8,ya,yb,z0,z1)
    for i,(a,b) in enumerate(zip(ys[:-1],ys[1:])):
        if i and L.mid:L.box((3,a,.5*(z0+z1)),(14,7,z1-z0),LEAD)
        if broken:continue
        origin=min(.98-(b-a)/1010,G.r.random()*.55)
        tint=GLASS.tint(.88+.17*sin(i*1.71+z0*.03))
        extent=max(.13,(b-a)/1010)
        G.skin((5,.5*(a+b),.5*(z0+z1)),b-a,z1-z0,tint.crop(origin,.02,extent,.94))
        if lower and G.mid:
            for d in (-1,1):G.skin((5+d*.33,(a+b)*.5,z0+85),b-a-2,7,MILK,X*d)
            if G.hi:
                for t in (a+.33*(b-a),a+.67*(b-a)):G.skin((5.39,t,z0+101),36,2.4,CREAM)
    if L.hi or (L.mid and lower):
        for y in (ya,yb):L.box((2,y,.5*(z0+z1)),(16,10,z1-z0+7),MID)
        for z in (z0,z1):L.box((2,.5*(ya+yb),z),(16,yb-ya+9,8),LEAD)
    if L.hi and z1-z0>292:
        L.box((2,(ya+yb)*.5,z1-56),(17,yb-ya,7),MID)
def curtain(L,x,ya,yb,z0,z1,m=BLIND):
    # A stitched linen blind, wind fanning the hem away from the recess.
    u,t=np.meshgrid(np.linspace(0,1,L.pick(18,9,3)),np.linspace(0,1,L.pick(4,2,2)))
    y=ya+u*(yb-ya)+7.1*t*t*t*np.sin(3*u)
    z=z1-(z1-z0)*t+4.1*t*t*t*np.cos(8.7*u+.61*t)
    xx=x+5.73*np.sin(28*u-.57*t)+2.8*np.sin(37*u+t)-12*t*t*t
    L.panel(xyz(xx,y,z),m,X,fade(m,.93),shift=.47)
def curb(L,a,b,h=91,w=26,details=1,material=IVORY):
    a=local(a);b=local(b)
    e=unit(b-a);length=np.linalg.norm(a-b)
    yaw=degrees(atan2(e[1],e[0]))
    with L.at((a+b)*.5,angles=(0,0,yaw)):
        L.hit(-length*.5,length*.5,-w*.5,w*.5,0,h)
        L.box((0,0,h*.433),(length,w,h*.867),material)
        if L.mid:
            L.box((0,0,h*.884),(length,w+5,9),IVORY)
            if details:
                L.rod((-length*.5,0,h),(length*.5,0,h),3.7,MID,L.pick(7,4,3))
                if L.hi:
                    for x in np.linspace(-length*.5+7,length*.5-7,max(2,round(length/167))):
                        L.pin((x,0,h-19),3,22,LEAD,Z,5)
def join(g,dest,src):
    dest='Hotel'+dest;src='Hotel'+src
    D=g.parts[dest];S=g.parts.pop(src)
    assert D.material==S.material and D.section==S.section
    D.records.extend(S.records);D.faces.extend([f+D.nv for f in S.faces])
    D.nv+=S.nv;D.nt+=S.nt
    D.boxes.extend(S.boxes)
    assert len(D.boxes)<=10,(dest,src)
    swap=lambda k:dest if k==src else k
    g.links=list(dict.fromkeys([(swap(a),swap(b)) for a,b in g.links if swap(a)!=swap(b)]))
    g.lights=[(swap(p),q,r,w) for p,q,r,w in g.lights]

class ResortPart(Module):
    def __init__(self,name,level,material,section,proxy):
        Kit.__init__(self,name,level,'Hotel')
        self.boxes=[];self.material=material;self.section=section;self.proxy=proxy
    def plate(self,bounds,z,t,m,side=IVORY,under=WHITE,tile=392):
        pts=v(bounds)
        if np.sum(pts[:,0]*np.roll(pts[:,1],-1)-pts[:,1]*np.roll(pts[:,0],-1))<0:pts=pts[::-1]
        if self.far:tile=5100
        elif not self.hi:tile=max(811,tile)
        pad(self,pts,z,t,m,side,under,tile)
    def frameglass(self,g,ya,yb,z,h,panes,key):
        glass(self,g,ya,yb,z,z+h,n=panes,lower=True)

class Rooms:
    def __init__(self,level):
        self.level=level;self.name='Hotel'
        self.parts={};self.links=[];self.lights=[]
        self.doors=[((1560,0,0),0),((-1250,0,0),180),((594,2678,0),90),((-594,-2678,0),-90)]
        self.stairs=[]
        for k in range(5):
            for s in (-1,1):
                self.stairs.append(((-380*s,2470*s,ZONES[k]),(380*s,2470*s,ZONES[k+1]),242))
        self.loot=[];self.trees=[];self.props=[]
        self.rooms=[];self.ground=[]
    def piece(self,name,section='Wall',material='Concrete',parent=None,proxy=None):
        if proxy is None:proxy=section in ('Deck','Wall','Roof','Pane')
        p=ResortPart(name,self.level,material,section,proxy)
        assert p.name not in self.parts
        self.parts[p.name]=p
        if parent:self.link(parent,name)
        return p
    def get(self,name):return self.parts['Hotel'+name]
    def link(self,parent,name):
        self.links.append(('Hotel'+parent,'Hotel'+name))
    def light(self,name,p,radius,warm=True):
        self.lights.append(('Hotel'+name,p,radius,warm))
def interior_wall(L,x0,x1,y0,y1,z0,z1,outside=IVORY,inside=CAST):
    L.hit(x0,x1,y0,y1,z0,z1)
    L.box(((x0+x1)*.5,(y0+y1)*.5,(z0+z1)*.5),(x1-x0,y1-y0,z1-z0),outside)
    if L.hi:
        L.skin((x1+.31,(y0+y1)*.5,(z0+z1)*.5),y1-y0,z1-z0,inside,X)
def archslab(L,z,s,y0,y1,k,j):
    with L.at((0,(y0+y1)*.5,z),angles=(0,0,0 if s==1 else 180)):
        y=np.linspace(-380,380,L.pick(11,5,3))
        a=np.full_like(y,ROOMX)
        b=balcony(y,k,j)
        h=0
        near=xyz(a,y,h)
        far=xyz(b,y,h)
        L.grid([far,near],QUAY,N=np.broadcast_to(Z,(2,len(y),3)))
        L.grid([near-32*Z,far-32*Z],IVORY,N=np.broadcast_to(-Z,(2,len(y),3)))
        L.grid([far-32*Z,far],IVORY)
        for i,side in [(0,-1),(-1,1)]:L.face([far[i],near[i],near[i]-32*Z,far[i]-32*Z],IVORY,Y*side)
        if L.mid:
            L.grid([far-31*Z+X*2,far-22*Z+X*2],TILE)
            if L.hi:
                L.grid([far-21*Z+X*2,far-17*Z+X*2],ALLOY)
                for yy in (-351,351):L.box((1356,yy,-37),(206,23,11),CAST,skip=[3,-2,2])
def terracewall(L,k,j,h=79):
    """Bowed balcony ribbons with flat parapets at the two roof edges."""
    y=np.linspace(-380,380,L.pick(10,4,3))
    x=balcony(y,k,j)
    p=xyz(x,y,0.)
    q=xyz(x-32,y,0.)
    r=p+Z*h
    d=q+Z*h
    L.grid([p,r],IVORY);L.grid([d,q],CAST)
    L.grid([r,d],IVORY)
    for side,i in [(-1,0),(1,-1)]:L.face([p[i],q[i],d[i],r[i]],IVORY,Y*side)
    for s in (-1,1):
        a,b=v([EDGE,380*s,0]),v([balcony(0,k,j),0,0])
        L.collider((a+b)*.5+Z*(h+11)*.5-X*15,(np.linalg.norm(b-a),44,h+11),yaw=degrees(atan2((b-a)[1],(b-a)[0])))
    if L.mid:
        a=r-X*15+Z*14
        L.grid([a,a+Z*8],ALLOY)
        L.grid([a+Z*8,a],MID)
        if L.hi:
            L.grid([a+Z*8,a+Z*8-X*7],ALLOY)
            L.grid([p+Z*6+X*1.6,p+Z*11+X*1.6],TILE)
            L.grid([r-X*36+Z*.56,r+X*3+Z*.56],WHITE,shade=.95)
            for yy in np.linspace(-354,354,5):
                x0=balcony(yy,k,j)-17
                L.rect((x0,yy,h+9),5,18,LEAD,X,two=True)
                L.rect((x0,yy,h+9),5,18,LEAD,Y,two=True)
def floors(g):
    L=g.piece('Grade','Deck')
    L.tile((-1250,1560,-1900,1900),0,68,FLOOR,tile=441)
    for k in range(1,6):
        z=ZONES[k];east=ROOMX if k<5 else EAVES
        for ya,yb,group in [(-1900,-380,[0,1]),(-380,380,[2]),(380,1900,[3,4])]:
            key=floorname(k,(ya+yb)*.5)
            L=g.piece(key,'Deck')
            L.tile((-ROOMX,east,ya,yb),z,32,QUAY if k==5 else FLOOR,tile=457)
            if k<5 and L.mid:
                for y0 in range(ya,yb,380):
                    L.skin((0,y0+190,z+.45),341,380,WOOL,Z,Y)
                for s in (-1,1):
                    L.box((s*172,(ya+yb)*.5,z+.43),(5,yb-ya-1,.64),GOLDMETAL)
            if k==5 and L.mid:
                # The landing circle spans three slabs and breaks with them.
                c=local(HELIPAD[:2],z+.69)
                a=max(ya,-901);b=min(yb,901)
                style=orig('pad',.74,.07,.63).crop(0,(901-b)/1802,1,(b-a)/1802)
                L.skin((HELIPAD[0],(a+b)*.5,c[2]),1802,b-a,style,Z,Y)
            for i in group:
                y0=-1900+i*760;y1=y0+760
                for s in (-1,1):
                    if k==5 and s==1:continue
                    localj=i if s==1 else 4-i
                    archslab(L,z,s,y0,y1,k,localj)
                    # Collision follows the inner slab with gently projecting bows.
                    L.hit(s*ROOMX,s*(EDGE+46),y0,y1,z-32,z)
            if k==5:
                L.hit(east-36,east,ya,yb,z,z+79)
                L.box((east-18,(ya+yb)*.5,z+39),(36,yb-ya,78),IVORY)
                if L.mid:L.box((east-18,(ya+yb)*.5,z+78),(44,yb-ya,11),MINT)
            if k==4 or k==5:
                s=1 if k==4 else -1
                A=g.piece('Deckrail'+key,parent=key)
                for i in group:
                    y0=-1900+i*760;y1=y0+760
                    with A.at((0,(y0+y1)*.5,z),angles=(0,0,0 if s==1 else 180)):
                        terracewall(A,k,i if s==1 else 4-i)
            if k==1:
                if ya<=-380<yb:
                    L.tile((ROOMX,1560,ya,yb),z-3.,32,QUAY,block=False)
    # End caps on the setback roof terrace and on the two outer balconies.
    for s in (-1,1):
        L=g.piece('Returns'+label(s))
        for k in range(1,6):
            with L.at((0,1882*s,ZONES[k])):
                if k<4: 
                    L.solid(-1379,-ROOMX,-16,16,0,328,IVORY)
                    L.solid(ROOMX,1379,-16,16,0,328,IVORY)
                elif k==4:
                    L.solid(-1379,-ROOMX,-16,16,0,328,IVORY)
                    L.solid(EAVES,1379,-16,16,0,84,IVORY)
                else:L.solid(-1379,-821,-16,16,0,86,IVORY)

def stepflight(L,h):
    run=760;w=121
    n=25 if h>370 else 20
    step=run/n;dz=h/n
    L.collider((run*.5,0,h*.5-16),(run,w*2,32),rise=h/run)
    for s in (-1,1):
        L.collider((run*.5,s*(w+4),h*.5+44),(run,12,88),rise=h/run)
        a=v((0,s*(w+4),12));b=a+X*run+Z*h
        L.beam(a,b,21,35,IVORY)
        if L.mid:
            L.beam(a+Z*79,b+Z*79,7,7,LEAD)
            if L.hi:L.rod(a+Z*43,b+Z*43,2.1,ALLOY,5)
            for j in np.linspace(0,1,L.pick(5,3,2)):
                p=blend(a,b,j)
                L.box(p+Z*46,(6,6,68),MID,skip=[3,-3])
                if L.hi:L.box(p+Z*15,(9,9,9),COPPER,skip=[-3])
    if L.far:
        L.face([(0,-w,0),(run,-w,h),(run,w,h),(0,w,0)],FLOOR,unit(Z-X*h/run))
    else:
        for i in range(n):
            x=i*step;z=(i+1)*dz
            L.skin((x+step*.5,0,z),step,w*2,FLOOR,Z,Y)
            L.skin((x,0,z-dz*.5),2*w,dz,CAST,-X,Z)
            if L.hi:
                L.box((x+.4,0,z-1.6),(5,2*w,4.4),WHEAT,skip=[1])
                for s in (-1,1):
                    L.face([(x,s*w,z),(x+step,s*w,z),(x,s*w,z-dz)],IVORY,Y*s)
    a=xyz([0,run],-w,[-21,h-21]);b=a+Y*w*2
    L.grid([a,b],IVORY,N=np.broadcast_to(unit(X*h/run-Z),(2,2,3)))
    for s in (-1,1):
        q=a if s<0 else b
        L.grid([q,q+Z*29],CAST,N=np.broadcast_to(s*Y,(2,2,3)))
    L.box((run+1,0,h-13),(6,w*2,27),CAST)
def wingpath():
    return [(-840,1900),(840,1900),(840,2486),(821,2563),(774,2638),(705,2678),
            (646,2694),(-646,2694),(-705,2678),(-774,2638),(-821,2563),(-840,2486)]
def towerbase(L,z,slotted):
    t=68 if z==0 else 32
    poly=v(wingpath())
    if not slotted:
        L.plate(poly,z,t,FLOOR,tile=497)
        L.hit(-840,840,1900,2558,z-t,z)
        L.hit(-760,760,2558,2694,z-t,z)
    else:
        L.tile((-840,840,1900,2329),z,t,FLOOR,tile=531)
        for s in (-1,1):
            c=v([(380,2329),(840,2329),*wingpath()[2:7],(380,2694)])*[s,1]
            L.plate(c,z,t,FLOOR,tile=441)
            L.hit(s*380,s*840,2329,2560,z-t,z)
            L.hit(s*380,s*762,2560,2694,z-t,z)
        L.tile((-380,380,2612,2694),z,t,QUAY,tile=411)
    if L.hi and z<ROOFZ:
        L.skin((0,2093,z+.52),702,166,WOOL,Z,Y)
        for s in (-1,1):
            L.skin((s*575,2267,z+.61),102,311,WOOL,Z,Y)
    if slotted:
        L.hit(-380,380,2306,2325,z,z+98)
        L.box((0,2314,z+18),(760,21,36),IVORY)
        if L.mid:
            for h in (54,96):L.rod((-380,2315,z+h),(380,2315,z+h),3.8,LEAD,L.pick(6,4,3))
            for x in np.linspace(-372,372,L.pick(5,3,2)):L.box((x,2315,z+66),(6,6,64),MID,skip=[3,-3])
def slat(L,c,yaw,h):
    p=v(c)
    with L.at(p,angles=(0,0,yaw)):
        if L.hi:L.box((0,-4,h*.5),(33,29,h),CAST,skip=[3,-3,2])
        if L.hi:
            L.box((0,19,h*.5),(34,31,h-6),CLAY,skip=[3,-3,-2])
            L.skin((0,35,h*.5),7,h-14,PALE,Y)
        else:
            L.box((0,17,h*.5),(32,64,h),TERRA,skip=[3,-3,-2])
def risers(g):
    for s in (-1,1):
        wing=label(s)
        for k,z in enumerate(ZONES):
            deck='Landing'+wing+str(k)
            cover='Drum'+wing+str(k)
            L=g.piece(deck,'Deck')
            if k:
                g.link('Drum'+wing+str(k-1),deck)
                g.link(deck,'Steps'+wing+str(k-1))
            yaw=0 if s==1 else 180
            with L.at(angles=(0,0,yaw)):towerbase(L,z,k>0)
            if k<5:
                h=ZONES[k+1]-z
                L=g.piece('Steps'+wing+str(k),'Deck',proxy=False)
                with L.at((-380*s,2470*s,z),angles=(0,0,yaw)):stepflight(L,h)
            height=(ZONES[k+1]-z-32) if k<5 else 99
            L=g.piece(cover,'Wall',parent=deck if k else None)
            with L.at((0,0,z),angles=(0,0,yaw)):
                # One gap opens to the roadside at grade. Rounded stair drums
                # wrap both ends, with an open centre above the parapet.
                if k==0:
                    L.hit(-691,444,2642,2694,0,height)
                    L.hit(739,782,2535,2649,0,height)
                    L.hit(444,742,2631,2692,291,height)
                else:L.hit(-713,713,2643,2694,0,height)
                for side in (-1,1):
                    L.hit(side*775,side*839,1900,2560,0,height)
                    L.collider((side*743,2626,height*.5),(63,212,height),yaw=side*43.)
                    L.box((side*815,2195,height*.5),(51,590,height),IVORY)
                    u=np.linspace(0,pi*.5,L.pick(8,4,3))
                    x=side*(643+197*np.cos(u));y=2485+208*np.sin(u)
                    q=xyz(x,y,0)
                    d=xyz(-47*np.cos(u)*side,-47*np.sin(u),0.)
                    L.stripbox(q,Z*height,d,IVORY)
                    if L.mid:
                        L.grid([q+Z*21-d*.09,q+Z*56-d*.09],TILE,flip=side<0)
                        if L.hi:L.grid([q+Z*(height-32)-d*.2,q+Z*(height-21)-d*.2],IVORY,flip=side<0)
                        if k<5:
                            L.box((side*848,2167,height*.5),(24,434,height-46),BRICK)
                            for yy in np.linspace(1980,2332,L.pick(5,2,2)):
                                L.box((side*871,yy,height*.5),(36,24,height-6),TERRA)
                            for a in np.linspace(.18,1.27,L.pick(4,2,2)):
                                if k==0 and side==1 and a>.81:continue
                                slat(L,(side*(643+197*cos(a)),2485+209*sin(a),0),-side*(90-degrees(a)),height)
                # Upper stairwell screens have narrow slots. The wall collider
                # represents a full bank of closely spaced concrete fins.
                xend=444 if k==0 else 645
                xc=(xend-645)*.5;dx=xend+645
                if k==0:
                    L.box((551,2664,(height+291)*.5),(246,58,height-291),IVORY)
                    if L.mid:framepanel(L,(578,2695,355),194,83,'welcome',Y,LEAD,4,7)
                L.box((xc,2667,35),(dx,51,70),IVORY)
                if L.mid:
                    L.box((xc,2697,31),(dx,13,33),TILE)
                if k<5:
                    L.box((xc,2667,height-32),(dx,51,65),CAST)
                    if L.far:
                        L.box((xc,2659,height*.5),(dx,37,height-65),TERRA)
                    else:
                        for x in np.linspace(-627,xend-24,L.pick(17,9,6)):
                            slat(L,(x,2680,64),19,height-121)
                        L.box((xc,2651,74),(dx,14,16),LEAD)
                        if L.hi:
                            for yy in (2637,2651):L.box((xc,yy,156),(dx,9,9),ALLOY)
                else:
                    L.box((xc,2667,83),(dx,52,29),IVORY)
                if k<5:
                    framepanel(L,(-783,2180,177),159,82,'way',X,PLUM,3,12)
                    if L.mid:
                        L.skin((784,2128,172),121,119,'map',-X)
                        L.box((-760,2180,274),(44,151,14),DARK)
                        L.box((-760,2180,265),(32,133,6),CANDLE)
                if k in (0,2,4):g.light(cover,(-603*s,2201*s,z+204),483,True)
