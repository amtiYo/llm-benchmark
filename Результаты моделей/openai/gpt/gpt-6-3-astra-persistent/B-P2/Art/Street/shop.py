"""Shared architectural tools for the six shop conversions. Centimetres.
The four bays use the same local datum as the district's Casa ground floor.
"""
from pathlib import Path
import sys
ART=Path(__file__).resolve().parent
sys.path.insert(1,str(ART.parent/'Terminal'))
from albabase import *
import streetprint as printshop
printshop.activate()
ART=Path(__file__).resolve().parent
SHOPS=printshop.SHOPS
BLUEPRINT=printshop.CELLS
BASES=(-510.,-170.,170.,510.)
ENTRY=(0,-170,0)
WALL=orig('plaster',.81,0,.62)
BLOCK=orig('stone',.76,0,.57)
LIME=orig('ceramic',.36,.1,.23)
STONE=orig('terrazzo',.49,.07,.29)
BRICK=orig('brick',.84,.01,.69)
TIMBER=orig('planks',.68,.04,.57)
SHADE=orig('cloth',.82,0,.47)
TARNISH=orig('iron',.41,.63,.24)
ROLLER=orig('roller',.49,.49,.33)
GRATE=orig('grate',.51,.44,.49)
RATTAN=orig('cane',.68,.03,.42)
CARDBOARD=paint('b79062',.79,.02,.43,'cloth')
PAPER=paint('eae3ce',.84,.02,.39,'cloth')
GLASS=orig('glass',.14,.28,.08)
SEAL=paint('ddcdaf',.41,.08,.19)
SAND=paint('e2bf88',.55,.07,.42)
APPLE=paint('799568',.63,.02,.46,'leaf')
ROPE=paint('cdb589',.72,.05,.41,'cloth')
BRASS=paint('c79c65',.38,.67,.23)
COPPER=paint('bd7950',.41,.5,.37)
BLACK=paint('1e2625',.67,.17,.48)
IVORY=paint('ece7dc',.59,.08,.29)
CYAN=paint('60a7aa',.47,.16,.29)
NAVY=paint('173a52',.51,.37,.31)
RED=paint('bc4a33',.5,.18,.39)
SKY=paint('92c4c6',.21,.19,.09)
AMBER=paint('ffc671',.21,.05,.02,'white',glow=3.12)
LIGHT=paint('fff1da',.23,.04,.02,'white',glow=2.71)
ICELED=paint('dcfaff',.21,.04,.02,'white',glow=2.31)
SCREEN=paint('94d2b1',.28,.06,.02,'white',glow=.62)
def wood(L,fade0=1):
    return TIMBER.crop(L.r.uniform(.012,.19),L.r.randrange(8)/8+.012,.764,.094).tint(fade0*L.r.uniform(.92,1.08))
def printed(k,power=0):return replace(surface(k),glow=power,rough=.63,metal=.01,grain=.13)
def cut(k,x,y,w,h):
    a=surface(k);W,H=BLUEPRINT[a.tex][2:]
    return a.crop(x/W,y/H,w/W,h/H)
def label(L,i):return cut(printed(L.key+'Stock'),(i%4)*128+3,4,119,124)
def price(L,i):return cut(printed(L.key+'Stock'),(i%4)*128+3,146,119,56)
def motto(L):return cut(printed(L.key+'Stock'),6,211,500,43)
def strip(r,g,b):return '%02x%02x%02x'%(r,g,b)
def awn(t):return paint(t,.8,0,.48,'cloth')
def enamel(t):return paint(t,.49,.23,.39,'metal')
def spread(lo,hi,n):
    if n==1:return [(lo+hi)*.5]
    return np.linspace(lo,hi,n)
def yaw(a,b):return degrees(atan2(b[1]-a[1],b[0]-a[0]))
def project(g):
    return dict(Forno='Riva',Cesta='Cesta',Cala='Cala',Berto='Berto',Levante='Levante',Sole='Sole')[g.key]

class Unit(Module):
    def __init__(self,name,shop,material,section,front):
        Kit.__init__(self,name,shop.level,shop.prefix)
        self.shop=shop
        self.key=shop.key;self.s=shop.trade
        self.material=material;self.section=section
        self.primary=enamel(self.s.primary);self.secondary=enamel(self.s.secondary)
        self.trim=enamel(self.s.trim);self.bkg=enamel(self.s.back)
        self.base=paint(self.s.back,.74,.03,.54,'plaster')
        self.boxes=[]
        self.front=front or name in ('Stoop','Street','Pavement','Pots','Stand')
    def face(self,points,m,N=None,uv=None,shade=1):
        m=surface(m)
        if uv is not None and len(points)==4 and tuple(uv[0])==(0,0) and tuple(uv[2])==(1,1):
            if m.tex in ('stone','plaster','metal','planks','brick','ceramic','terrazzo','cloth','roller','rust'):
                p=v(points)
                size=np.linalg.norm(p[[1,3]]-p[0],axis=1)
                minsize=dict(stone=261,plaster=227,metal=18,brick=173,ceramic=164,terrazzo=160,roller=107).get(m.tex,32)
                span=np.maximum(.043,size/max(minsize,max(size)))
                if m.tex in ('stone','plaster'):span=np.minimum(1,span*[.61,1.23])
                if m.tex=='planks' and m.uv[3]<.5:span=np.ones(2)
                uv=(v(uv)-.5)*span+.5
        Kit.face(self,points,m,N,uv,shade)
    def fixed(self,p,dims,m,bevel=0,skip=None,top=None):
        self.box(p,dims,m,self.pick(bevel,0,0),skip=skip,top=top)
        self.collider(p,dims)
    def sign(self,p,w,h,detail,n=X,fill=None,depth=4,edge=2,glow=.03,dual=False,fasten=False):
        if not isinstance(detail,Surface):
            key=self.key+detail
            if key not in BLUEPRINT:key=detail
            detail=printed(key,glow)
        n=v(n)
        angle=degrees(atan2(n[1],n[0]))
        with self.at(p,angles=(0,0,angle)):
            self.box(O,(depth,w+2*edge,h+2*edge),self.primary if fill is None else fill,self.pick(min(1.13,.37*edge),0,0))
            self.skin(X*(depth*.5+.2),w,h,detail)
            if dual:self.skin(-X*(depth*.5+.2),w,h,detail,-X)
            if self.hi and fasten:
                for s in (-1,1):
                    for d in (-1,1):self.pin((depth*.5+.27,s*(w*.5-.99),d*(h*.5-.74)),.63,.78,ALLOY,X,5)
    def leaflet(self,p,w,h,key,roll=0,n=X,pins=False):
        angle=degrees(atan2(n[1],n[0]))
        with self.at(p,angles=(roll,0,angle)):
            self.skin(O,w,h,printed(key))
            self.skin(-X*.044,w,h,PAPER,-X)
            if pins:
                for s in [-1,1]:
                    self.box((.13,s*w*.42,h*.421),(.14,w*.074,6.),fade(SAND,.96),angles=(12*s,0,0))
    def plate(self,p,w,h,key,rot=0):
        with self.at(p,angles=(0,0,rot)):self.skin(O,w,h,printed(key),Z,-X)
    def bar(self,p0,p1,r,m=MID,caps=False):
        self.rod(p0,p1,r,m,self.pick(8,5,4),caps)
    def cap(self,p,r,h,m=LEAD,n=Z):
        self.rod(p,v(p)+v(n)*h,r,m,self.pick(12,7,5),True)

class Shop:
    def __init__(self,trade,level):
        self.trade=trade;self.key=trade.key;self.name=trade.name
        self.prefix='Street'+self.key
        self.level=level;self.index=SHOPS.index(trade)
        self.parts={};self.links=[];self.lights=[];self.loot=[]
    def piece(self,name,section='Fittings',material='Equipment',parent=None,front=False):
        u=Unit(name,self,material,section,front)
        assert u.name not in self.parts
        self.parts[u.name]=u
        if parent:self.link(parent,name)
        return u
    def get(self,name):return self.parts[self.prefix+name]
    def link(self,parent,name):
        self.links.append((self.prefix+parent,self.prefix+name))
    def light(self,name,p,radius,warm=True):
        self.lights.append((self.prefix+name,p,radius,warm))
    @property
    def proxy(self):return self.prefix+'Low'
    @property
    def power(self):return self.prefix+'Power'
    def lootAt(self,*p):self.loot.append(tuple(p))
