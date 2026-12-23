"""Shared joins, finishes and art-directed damage for the D-76L relief flight."""
from forge import *
from fleet import disk,handle,round_light
from ferry_core import (limits,bound,slope,axisbox,skyline,nfmt,cppvec,cppbox,spans,
                        sections,oriented,mirrored,tiled,line)
from wreck_core import DTYPE,move,clip,ramp,blend,between,axes,norm
from validate import check
import numpy as np
import forge,plane,mistral_sheet,sys,json

STAGE='--temp' in sys.argv or 'MISTRAL_STAGE' in os.environ
if STAGE:DEST=WORK
PUBLISH=not STAGE
BASE='MotMistral'
DECK=54.
END=-720.
BULK=1140.
GATE=932.
GAP=124.
DOOR=(GATE-GAP,GATE+GAP)
BREAK=850.
U=V(360.,0.,DECK)
T=V(-40.,0.,DECK)
FLIGHT=(O,V(255.,1395.,376.),V(396.,1186.,174.))
LOCATIONS={
    'Nose':(V(900.,0.,0.),V(1180.,77.,0.),4.6),
    'Tail':(V(-900.,0.,0.),V(-1180.,-152.,0.),-12.),
    'Wing':(FLIGHT[1],V(-751.,1378.,78.),-29.),
    'Pod':(FLIGHT[2],V(570.,1843.,92.),-31.),
}
def pivot(g):
    a,b,_=LOCATIONS[g]
    return V(a.x,a.y,b.z)
def to_rest(g,p):
    a,b,yaw=LOCATIONS[g]
    return rot(V(p)-pivot(g),Z,yaw)+b
def air_pos(i,p):
    return V(p)-FLIGHT[i]
def localbox(block,origin):
    return (block[0]-origin,*block[1:])
def addtube(a,b,d,m,detail=True):
    if detail:cylinder(a,b,d,m,6)
    else:bar(a,b,d*1.6,d*1.6,m)

# Baked sRGB values sit under the equipment shader's micro-scratches and dust.
SAGE=paint('82938c',.59,.18,0,.91,'mskin')
GREY=paint('8a9a96',.63,.19,0,.89,'mplate')
BELLY=paint('586461',.67,.17,0,.96,'mskin')
CHIN=paint('465250',.68,.17,0,.97,'mplate')
FIR=paint('4d605b',.64,.18,0,.91,'mgrit')
DARK0=paint('354142',.69,.13,0,.92,'mgrit')
PLATE=paint('7c8984',.58,.27,0,.89,'mplate')
PALE=paint('b9c3bc',.59,.22,0,.91,'mplate')
WHITE0=paint('f9f8e6',.59,.13,0,.88,'mskin')
IVORY=paint('f1edd3',.57,.14,0,.93,'mgrit')
ORANGE=paint('ff762c',.57,.12,0,.92,'mgrit')
FLARE=paint('ff5c1f',.57,.12,0,.78)
RUST=paint('c78448',.75,.28,0,.95,'mgrit')
YELLOW=paint('ffc45e',.57,.13,0,.87,'mgrit')
DUSK=paint('996533',.77,.16,0,.95,'mgrit')
INK=paint('172126',.69,.16,0,.95,'mgrit')
LEAD=paint('777e77',.64,.38,0,.91,'mgrit')
SPAR=paint('bdbdaf',.54,.5,0,.94,'malu')
ALU=paint('cdcdc7',.47,.69,0,.92,'malu')
CUT=paint('d4d3ca',.42,.71,0,.92,'mgrit')
WARM=paint('a89982',.56,.54,0,.87,'malu')
DROSS=paint('878780',.71,.36,0,.97,'moxide')
ASH=paint('747472',.77,.21,0,.96,'mgrit')
CHAR=paint('363834',.84,.12,0,.97,'mgrit')
SLAG=paint('f9f5e4',.75,.29,0,.98,'moxide')
RUBBER0=paint('252828',.81,.02,0,.97,'mgrit')
VOID=paint('121516',.8,.07,0,.89)
STRUT=paint('5c6562',.59,.39,0,.91,'malu')
CAST=paint('949994',.63,.44,0,.94,'mplate')
GLAZE=paint('dadeda',.14,.47,.018,.13,'mglass')
CRACK=paint('233439',.31,.45,.012,.67,'malu')
EQUIP=paint('687668',.64,.13,0,.93,'mgrit')
DECKING=paint('c4cac4',.73,.19,0,.97,'mdeck')
RAIL=paint('b6bdba',.67,.24,0,.91,'mrail')
VENT=paint('c4c6be',.67,.23,0,.93,'mvent')
QUILT=paint('aaafa3',.87,.02,0,.98,'mwall')
MOSS=paint('788161',.76,.04,0,.98,'mcloth')
HAZE=paint('9a9e80',.81,.02,0,.96,'mcloth')
CLOTH=paint('c4b998',.83,.03,0,.93,'mcloth')
LASH=paint('b1a683',.79,.02,0,.97,'mweb')
TAPE=paint('525446',.78,.02,0,.94,'mweb')
RED0=paint('c54a34',.63,.12,0,.89,'mgrit')
SEAT=paint('9b4331',.79,.04,0,.94,'mcloth')
RELIEF=paint('339fa0',.79,.03,0,.94,'mcloth')
NET=paint('4bafaf',.83,.03,0,.97,'mnet')
TEAL=paint('308587',.61,.14,0,.95,'mgrit')
BEACON=paint('fff1d2',.26,.08,4.27,.14)
TUBE=paint('9bfff2',.37,.11,4.92,.17)
CAUTION=paint('ff802c',.31,.13,5.87,.17)
ALERT=paint('ff3817',.29,.12,7.81,.14)
NAV=paint('61ff99',.24,.13,8.51,.12)
PRINT=WHITE.m(detail=.78,rough=.58)*.93
STRIPE=PRINT.uv('mstripe')
CHEVRON=PRINT.uv('mchevron')

def notice(c,n,w,h,key,m=PRINT,off=.24):
    n=V(n).unit()
    right=n.cross(Z).unit()
    label(V(c),right*w,Z*h,key,m,n=n,offset=off)
def sheetpair(ps,mat,n=None,other=None,uv=UV):
    ps=[V(q)for q in ps]
    if n is None:n=(ps[1]-ps[0]).cross(ps[-1]-ps[0]).unit()
    if n.length()<.1:return
    q=uv if len(ps)==4 else [(0,1),(1,1),(.41,.0)]
    face(ps,mat,n,q)
    face(ps,other or mat*.79,-n,q)
def seed(name):return sum((i+1)*ord(c)for i,c in enumerate(name))
def blendcolor(a,b,t):return a*(1.-t)+b*t
def seg(a,b,n):return [mix(a,b,i/n)for i in range(n+1)]
def spike(a,b,c,mat=SLAG):
    sheetpair([a,b,c],mat)
def shift(points,axis,n):return [p+V(axis)*n for p in points]
def distort(first,fn):
    m=forge.M
    v=np.frombuffer(b''.join(m.v[first:]),dtype=DTYPE).copy()
    move(v,fn)
    m.v[first:]=[q.tobytes()for q in v]
    m.unique={}
def pressed(first,origin,axis,angle):
    # At impact a few high assemblies rotate relative to the cabin. Preserve
    # their pivot centre so collision can use the same local incline.
    rotm=np.array([rot(a,axis,angle)for a in AX],dtype='d')
    return distort(first,lambda p:(p-origin)@rotm+origin)
def tear_x(angle):
    t=radians(angle)
    return 17.*cos(t*3.)+13.*sin(t*8.+.47)+19.*sin(t*19.)+7.*cos(t*41.+.81)
def torn(a,nose):
    sign=1. if nose else -1.
    return tear_x(a)+sign*6.
def worn(v,hot,group=''):
    p=v['p'].astype('d')
    x,y,z=p.T
    albedo=v['c'][:,:3].astype('d')
    rough,metal,glow,detail=v['m'].copy().T
    # Flaked soot forms a continuous pattern on lap joints and edge trims.
    # An elongated hot streak runs back from the separated starboard wing.
    if hot:
        f=between(p,(435.,799.,330.),(622.,293.,290.))
        f+=.83*between(p,(266.,1088.,252.),(481.,207.,263.))
        f+=1.17*between(p,(573.,1196.,149.),(179.,118.,147.))
        f+=.57*between(p,(-131.,719.,366.),(583.,447.,167.))
        if group:
            f+=1.03*between(p,(161.,-1094.,107.),(351.,267.,203.))
            f+=.67*between(p,(1390.,-102.,67.),(448.,173.,190.))
            f+=.83*between(p,(-812.,244.,292.),(293.,182.,167.))
            f+=.95*between(p,(24.,-197.,369.),(311.,234.,276.))
            f+=.78*between(p,(4.,97.,115.),(139.,347.,244.))
            f+=.74*between(p,(492.,632.,85.),(266.,283.,218.))
            if group=='Wing':
                f+=1.34*between(p,(295.,1301.,78.),(237.,298.,175.))
            if group=='Pod':
                f+=.77*between(p,(313.,1210.,133.),(217.,195.,224.))
        q=np.sin(.066*x+.034*y+.031*z)+.61*np.cos(.022*x-.211*y-.094*z)
        q+=.78*np.sin(.007*x-.047*y+.037*z)+.58*np.cos(.209*x+.014*y-.179*z)
        b=ramp(f*(.991+.114*q),.24,1.31)
        grime=blend((74.,67.,57.),(32.,29.,26.),ramp(f+.098*q,.54,1.33))
        # Cooled soot leaves the metal visible where it has torn cleanly.
        b*=1.-.49*ramp(metal,.47,.75)
        b*=1.-.84*ramp(glow,.22,1.03)
        albedo=blend(albedo,grime*(1.+q[:,None]*.081),b*.86)
        rough=rough+(np.maximum(.83,rough)-rough)*b
        metal*=1.-.47*b
        if group:
            soil=ramp(z+6.6*q,69.,-1.)
            albedo=blend(albedo,(86.,68.,48.),soil*.57)
            rough+=.08*soil*(1.-rough)
    v['c'][:,:3]=np.clip(albedo+.5,1,255)
    v['m'][:,0]=rough
    v['m'][:,1]=metal
def extent(low,high):
    lo=np.floor(low-.28);hi=np.ceil(high+.28)
    return V(*((hi+lo)*.5)),V(*((hi-lo)*.5))
def transform(m,origin,hot,group):
    v=np.frombuffer(b''.join(m.v),dtype=DTYPE).copy()
    worn(v,hot,group)
    v['p']-=origin
    m.v=[z.tobytes()for z in v]
    m.unique={}
    skyline(m)
def merge(path,m,vertices=None):
    if vertices is None:vertices=b''.join(m.v)
    tmp=WORK/(m.name+'.fresh')
    with open(tmp,'wb')as f:
        f.write(struct.pack('<4sII',b'BWM1',len(m.v),len(m.i)))
        f.write(vertices)
        f.write(struct.pack('<%dI'%len(m.i),*m.i))
    tmp.replace(path)
    row=check(path)
    assert not max(row[2:]),(m.name,row)
class Kit:
    def __init__(self,name,detail=False,hot=True,air=None,debris=None):
        self.air=air
        self.group='' if air is not None or debris else name
        self.detail=detail
        self.debris=debris
        self.hot=hot
        self.name=name
        if self.group:self.origin=pivot(name)
        elif debris:self.origin=O
        else:self.origin=FLIGHT[air]
        self.parts=[]
        self.points={k:[]for k in ('Heat','Skid','Lights','Loot')}
        if not self.group:self.piece(name,())
    def piece(self,name,blocks,part='Foundation',material='Steel'):
        if self.group:
            assert 0<len(blocks)<=10,name
            assert name not in [q[0]for q in self.parts],name
        m=begin('Mistral'+name,seed(name))
        self.parts.append((name,m,part,material,[localbox(b,self.origin)for b in blocks]))
        return m
    def mark(self,tag,p,r):
        self.points[tag].append((V(p)-self.origin,r))
    def lamp(self,p,r=279.):self.mark('Lights',p,r)
    def loot(self,p,r=47.):self.mark('Loot',p,r)
    def heat(self,p,r=84.):self.mark('Heat',p,r)
    def skid(self,p,r=89.):self.mark('Skid',p,r)
    def save(self):
        split=self.detail and bool(self.group)
        name=self.name+('Combined'if split else 'Low')if self.group else self.name
        joined=Model(BASE+name)
        pieces=[];boxes=0
        for tag,m,part,mat,blocks in self.parts:
            if not m.i:
                if split:raise ValueError(m.name+' has no geometry')
                continue
            transform(m,self.origin,self.hot,self.group)
            off=len(joined.v)
            joined.v+=m.v;joined.i.extend(i+off for i in m.i)
            boxes+=len(blocks)
            pieces.append(dict(name=m.name,part=part,material=mat,blocks=blocks))
        p=np.frombuffer(b''.join(joined.v),dtype=DTYPE)['p']
        lo=p.min(axis=0).astype('d');hi=p.max(axis=0).astype('d')
        print('bounds',lo.round(2),hi.round(2),flush=True)
        if split:print(len(self.parts),'pieces,',boxes,'blockers.')
        raw=WORK/(joined.name+'.raw.bwm');shade=WORK/(joined.name+'.lit.bwm')
        joined.save(raw)
        if 'NOAO'not in os.environ:
            subprocess.run([tracer(),'ao',str(raw),str(shade),str(30 if self.detail else 15),'116','.49'],check=True)
        else:shade.write_bytes(raw.read_bytes())
        raw.unlink()
        if split:
            data=shade.read_bytes();off=12
            for tag,m,part,mat,blocks in self.parts:
                size=len(m.v)*52
                merge(DEST/(m.name+'.bwm'),m,data[off:off+size])
                off+=size
                if '--counts' in sys.argv:print(f'  {tag:19}  {len(m.i)//3:6d} triangles')
            shade.unlink()
        else:
            path=DEST/(joined.name+'.bwm')
            shade.replace(path)
            row=check(path)
            assert not max(row[2:]),(joined.name,row)
        out=dict(name=joined.name,low=tuple(lo),high=tuple(hi),tris=len(joined.i)//3,vertices=len(joined.v))
        if split:out.update(pieces=pieces,spots=self.points)
        (WORK/(joined.name+'.json')).write_text(json.dumps(out))
        return out

