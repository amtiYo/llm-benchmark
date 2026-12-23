"""Small common tools for the mobile field hospital.
All dimensions are in UE centimetres. Outpost coordinates are used in each
piece so breakup doesn't cost an extra node for each part in the game."""
from pathlib import Path
import sys
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART.parent/'Props'))
from workshop import *
import fieldatlas
from softgoods import cushion,blanket
fieldatlas.activate()

def molded(value,r=.47,m=.08,w=.26):return paint(value,r,m,w,'vinyl')

Fly=orig('fly',.77,.01,.77)
Wall=orig('duck',.79,.02,.69)
Liner=orig('liner',.78,.01,.54)
Skin=orig('shade',.83,0,.61)
Tape=orig('tape',.8,.01,.66)
Trim=orig('trim',.83,0,.7)
Hem=orig('seam',.72,.05,.57)
Zip=orig('zip',.61,.12,.43)
Mesh=orig('screen',.59,.07,.45)
Mat=orig('floor',.79,.0,.76)
Textile=cloth('ddd9c8')
Sail=cloth('b2ae92')
SlateCloth=cloth('697163')
Flap=cloth('82836b')
Lining=cloth('e7dbb8')
Corner=cloth('585d51')
DarkBlue=paint('2e596a',.67,.04)
Blue=paint('416d80',.62,.13)
Ocean=molded('568381',.54,.15)
Pearl=molded('dddcca',.46,.08)
Mist=molded('afbbae',.48,.06)
Aluminium=paint('c8c9bc',.37,.7,.41)
Pine=paint('586453',.67,.15)
Moss=paint('747456',.63,.19)
Honey=paint('efaf5a',.45,.17)
Bar=paint('817d6a',.52,.38)
Brass=paint('bca379',.41,.63)
Twine=cloth('dbcfaa')
Belt=cloth('5b6859',tex='tape')
Reef=paint('424d46',.54,.24)
CreamLamp=paint('f3e7c7',.35,.18,.11,glow=3.1)
WhiteLamp=paint('e2f4ff',.37,.19,.1,glow=3.5)
GreenLED=paint('6ad7a3',.31,.04,.08,glow=2.2)
OrangeLED=paint('ea9d52',.31,.04,.08,glow=2.4)
Mark=orig('mark',.73,.02,.47)
Pack=orig('pack',.71,.0,.33)

def calcBox(x0,x1,y0,y1,z0,z1):
    p=v([x0,y0,z0]);q=v([x1,y1,z1])
    return (p+q)*.5,np.abs(q-p)
def grid(x,y):return np.meshgrid(np.array(x,float),np.array(y,float))
def coords(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
def vv(x,y):return np.stack(np.broadcast_arrays(x,y),axis=-1)
def seq(count):return np.linspace(0,1,count)
class Piece(Kit):
    def __init__(self,name,level,material,section):
        super().__init__(name,level,'Hospital')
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
        if m.tex in ('cloth','metal','vinyl') and uv is not None and len(points)==4:
            if tuple(uv[0])==(0,0) and tuple(uv[2])==(1,1):
                p=v(points)
                size=np.linalg.norm(p[[1,3]]-p[0],axis=1)
                span=np.maximum(.043,size/max(2,np.max(size),28 if m.tex=='cloth' else 17))
                uv=(v(uv)-.5)*span+.5
        super().face(points,m,N,uv,shade)
    def solid(self,x0,x1,y0,y1,z0,z1,m,bevel=0,blocking=True):
        p,d=calcBox(x0,x1,y0,y1,z0,z1)
        self.box(p,d,m,bevel)
        if blocking:self.collider(p,d)
    def canvas(self,ps,skin,back=None,aim=None,uv=None,shade=1,inside=.87):
        p=v(ps)
        n=unit(np.cross(deriv(p,1),deriv(p,0)))
        if aim is not None and np.mean(n.reshape(-1,3),axis=0)@v(aim)<0:n=-n
        self.grid(p,surface(skin),N=n,uv=uv,shade=shade)
        if back:
            self.grid(p-.39*n,surface(back),N=-n,uv=uv,shade=shade*inside)
    def rope(self,a,b,r=.75,m=Twine,sag=6,between=None):
        k=seq(self.pick(8,4,3))[:,None]
        p=a*(1-k)+b*k-Z*(4*sag*k*(1-k))
        if between is not None:p+=v(between)*(4*k*(1-k))
        self.pipe(p,r,m,self.pick(5,3,3),caps=False)
        return p
    def flatSign(self,p,width,height,key,n=X,up=Z,frame=Iron,both=False,back=None):
        n=unit(n)
        right,down=basis(n,up)
        basis0=np.stack([n,-right,-down],axis=1)
        with self.at(p,R=basis0):
            self.box(O,(2.2,width+2.7,height+2.7),frame,self.pick(.55,0,0),skip=[1])
            self.rect(1.16*X,width,height,key)
            if both:self.rect(-1.16*X,width,height,back or key,-X)
    def tubeRail(self,a,b,r=2,m=Galv):
        self.rod(a,b,r,surface(m),self.pick(7,5,4),caps=False)

class Group:
    def __init__(self,level):
        self.name='Hospital';self.level=level;self.parts={};self.loot=[];self.links=[]
        self.doors=[((960,0,0),0),((-1440,0,0),180),((-240,570,0),90),((-240,-570,0),-90)]
    def piece(self,name,section='Fittings',material='Equipment'):
        p=Piece(name,self.level,material,section)
        assert p.name not in self.parts
        self.parts[p.name]=p
        return p
    def link(self,a,b):
        self.links.append((a.name,b.name))
