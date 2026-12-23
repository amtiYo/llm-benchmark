"""Common geometry and shared station placement coordinates. All lengths in cm."""
from pathlib import Path
import sys
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART.parent/'Coast'))
from masonry import *
import alba_atlas
alba_atlas.activate()
ART=Path(__file__).resolve().parent
DECK=414.
HALL=(-1460.,890.,-890.,1550.)
CENTRE=330.
ENTRY=-1460.
GATE=890.
PORTICO=1550.
LANE=-1480.
FASCIA=741.
WINGS=[(-1035.,-477.,158.),(-477.,1137.,274.),(1137.,1695.,158.)]
# Aft hall, sea gates and the two side doors.
DOORS=[((-1460,330,0),180),((890,-400,0),0),((890,940,0),0),
       ((-700,1550,0),90),((-175,-890,0),-90)]
STAIRS=[((-1060,418,0),(-1060,1200,DECK),218.),((144,1742,0),(926,1742,DECK),211.)]
CAST=orig('concrete',.77,0,.72)
WHITE=orig('ivory',.76,0,.51)
FLOOR=orig('floor',.53,.1,.49)
QUAY=orig('quay',.79,.02,.69)
CYPRESS=orig('planks',.68,.04,.57)
BOARD=orig('deck',.73,.02,.57)
ROOF=orig('roof',.51,.3,.38)
TILE=orig('ceramic',.37,.11,.29)
ROAD=orig('road',.94,.04,.8)
GLASS=orig('glass',.14,.29,.066)
MILK=paint('eae8db',.49,.18,.39)
CREAM=paint('ecd6ae',.73,.09,.57)
DARK=paint('2b3537',.51,.33,.41)
MID=paint('606e70',.46,.51,.31)
ALLOY=paint('afb5b2',.37,.67,.29)
STEEL=paint('9ca8a7',.46,.51,.33)
LEAD=paint('3b494a',.51,.41,.38)
SALT=paint('728889',.61,.37,.31)
NAVY=paint('1e3c4c',.41,.2,.29)
TEAL=paint('26757b',.53,.19,.38)
DEEP=paint('1e534e',.51,.21,.33)
COPPER=paint('b77d4e',.47,.53,.26)
GOLD=paint('e4ac49',.53,.26,.41)
TERRA=paint('cd6847',.68,.08,.51)
SAFFRON=paint('edaf34',.63,.18,.47)
PAINT=paint('ecdfbc',.69,.06,.64)
RUBBER=paint('232a28',.76,.04,.51,'rubber')
DARKGLASS=paint('1b3439',.16,.41,.08)
CANDLE=paint('ffdf98',.19,.04,.011,'white',glow=3.76)
GLOW=paint('fff0c8',.23,.04,.011,'white',glow=2.62)
LED=paint('7fe3b3',.28,.07,.07,'white',glow=2.17)
WARN=paint('ee4630',.29,.07,.09,'white',glow=1.77)

def local(xy,z=0):return np.r_[v(xy)[:2],z]
def normal(yaw):return az(radians(yaw))
def ink(m,power=.21):return replace(surface(m),glow=power,rough=.41,metal=.08,grain=.14)
def timber(L):
    return CYPRESS.crop(L.r.uniform(0,.27),L.r.randrange(16)/16+.004,.69,.055).tint(L.r.uniform(.83,1.12))
def bound(x0,x1,y0,y1):return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def bay(a,b,n,ends=True):return np.linspace(a,b,n+1) if ends else np.linspace(a,b,n+2)[1:-1]
def hood(y):
    f=(v(y)-CENTRE)/1220.
    return 1812+179.*(1.-f*f)
def overlook(y):
    q=(v(y)-330.)/794.
    return -560.+371.*np.maximum(0.,1.-q*q)
def baypole(L,p,h,width=44):
    with L.at(p):
        L.box(Z*h*.5,(width,width,h),CAST,L.pick(3.,0,0))
        L.collider(Z*h*.5,(width,width,h))
        if L.mid:
            L.box(Z*18,(width+6,width+6,36),LEAD,L.pick(1.63,0,0))
            L.box(Z*(h-14),(width+8,width+8,27),WHITE,L.pick(1.63,0,0))
            if L.hi:
                L.box(Z*39,(width+4.4,width+4.4,6.1),ALLOY)
                L.box(Z*(h-26),(width+9,width+9,4.7),NAVY)

class Module(Piece):
    def __init__(self,name,level,material,section):
        Kit.__init__(self,name,level,'Terminal')
        self.boxes=[];self.material=material;self.section=section
    def face(self,points,m,N=None,uv=None,shade=1):
        m=surface(m)
        if uv is not None and len(points)==4 and tuple(uv[0])==(0,0) and tuple(uv[2])==(1,1):
            if m.tex in ('concrete','metal','planks','ivory','deck','ceramic','cloth','quay'):
                p=v(points)
                size=np.linalg.norm(p[[1,3]]-p[0],axis=1)
                minsize=297 if m.tex in ('concrete','ivory','deck','ceramic','quay') else 17
                span=np.maximum(.032,size/max(minsize,max(size)))
                if m.tex=='planks' and m.uv[3]<.5:span=np.ones(2)
                uv=(v(uv)-.5)*span+.5
        Kit.face(self,points,m,N,uv,shade)
    def plate(self,bounds,z,t,m,side=WHITE,under=WHITE,tile=356):
        pts=v(bounds)
        if np.sum(pts[:,0]*np.roll(pts[:,1],-1)-pts[:,1]*np.roll(pts[:,0],-1))<0:pts=pts[::-1]
        if self.far:tile=6900
        pad(self,pts,z,t,m,side,under,tile)
    def tile(self,ext,z,t,m=FLOOR,side=WHITE,under=WHITE,tile=356,block=True):
        self.plate(bound(*ext),z,t,m,side,under,tile)
        if block:self.hit(*ext,z-t,z)
    def panel(self,p,m,aim,back=None,uv=None,shift=.4):
        p=v(p);N=unit(np.cross(deriv(p,1),deriv(p,0)))
        if np.mean(N.reshape(-1,3),axis=0)@v(aim)<0:N=-N
        self.grid(p,surface(m),N,uv=uv)
        if back is not None:self.grid(p-shift*N,surface(back),-N,uv=uv,shade=.88)
    def skin(self,p,w,h,m,n=X,up=Z,shade=1):
        # A rect with unit UV domain for lettering and architectural inlays.
        u,d=basis(n,up);a,b=u*w*.5,d*h*.5
        Kit.face(self,[p-a-b,p+a-b,p+a+b,p-a+b],surface(m),n,[(0,0),(1,0),(1,1),(0,1)],shade)
    def edge(self,p,q,dims,m,bevel=None):
        self.beam(p,q,*dims,m,0 if not self.hi or not bevel else bevel)
    def stripbox(self,path,rise,sweep,m,caps=True):
        # Sweep a corner section through a curved cable tray or fascia.
        a=v(path)
        b=np.broadcast_to(v(rise),a.shape)
        c=np.broadcast_to(v(sweep),a.shape)
        points=[a,b+a,b+a+c,a+c]
        for j in range(4):
            q0,q1=points[j],points[(j+1)%4]
            n=unit(np.cross(deriv(q0,0),q1-q0))
            aim=(q0+q1)*.5-(a+.5*(b+c))
            if np.mean(np.sum(n*aim,axis=1))<0:n=-n
            self.grid([q0,q1],surface(m[j] if isinstance(m,(tuple,list)) else m),N=np.stack([n,n]))
        if caps:
            for i,axis in [(0,a[0]-a[1]),(-1,a[-1]-a[-2])]:
                self.face([q[i] for q in points],m[0] if isinstance(m,(tuple,list)) else m,unit(axis))

class Station:
    def __init__(self,level):
        self.level=level;self.name='Terminal'
        self.parts={};self.links=[];self.lights=[]
        self.doors=DOORS;self.stairs=STAIRS;self.loot=[]
    def piece(self,name,section='Wall',material='Concrete',parent=None):
        piece=Module(name,self.level,material,section)
        assert piece.name not in self.parts
        self.parts[piece.name]=piece
        if parent:self.link(parent,name)
        return piece
    def get(self,name):return self.parts['Terminal'+name]
    def link(self,parent,name):
        self.links.append(('Terminal'+parent,'Terminal'+name))
    def light(self,name,p,radius,warm=True):
        self.lights.append(('Terminal'+name,p,radius,warm))

def sign(L,p,w,h,key,yaw=0,m=NAVY,depth=7,edge=3,live=.21,dual=None):
    with L.at(p,angles=(0,0,yaw)):
        L.box(O,(depth,w+2*edge,h+2*edge),m,L.pick(1.06,0,0))
        L.skin(X*(depth*.5+.2),w,h,ink(key,live))
        if dual:L.skin(-X*(depth*.5+.2),w,h,ink(dual,live),-X)
        if L.hi:
            for s in (-1,1):
                L.box((0,0,s*(h+edge)*.5),(depth+2.6,w+2*edge,edge+.2),MID)
                for d in (-1,1):
                    L.pin((depth*.5+.23,s*(w*.5-.67),d*(h*.5-1.11)),.57,.79,ALLOY,X,5)

def rail(L,start,end,block=True,h=106,style=0):
    a=local(start,DECK);b=local(end,DECK)
    diff=b-a;length=np.linalg.norm(diff)
    yaw=degrees(atan2(diff[1],diff[0]))
    if block:L.collider((a+b)*.5+Z*h*.5,(length,11,h),yaw)
    count=max(1,round(length/L.pick(131,183,371)))
    # Fine railing with a timber top above a brushed aluminium frame.
    for z,r,c in [(h,4.46,timber(L)),(17,2.4,LEAD)]:
        L.rod(a+Z*z,b+Z*z,r,c,L.pick(8,4,3),False)
    for i in range(count+1):
        p=a+(b-a)*i/count
        L.box(p+Z*h*.5,(6.4,6.4,h),STEEL)
        if L.hi:
            L.box(p+Z*5.,(11.,11.,10.),MID,.73)
    if L.mid:
        for j in range(1,L.pick(6,3,2)):
            z=17.+j*(h-17)/L.pick(6,3,2)
            L.rod(a+Z*z,b+Z*z,1.17,SALT,L.pick(4,3,3),False)
        if L.hi and style:
            for i in range(count):
                p=a+(b-a)*(i+.5)/count
                L.beam(p-Z*2+Z*43,p+Z*90,4.1,4.1,MID)
