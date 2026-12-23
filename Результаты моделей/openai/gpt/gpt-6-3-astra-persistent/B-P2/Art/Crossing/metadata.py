"""The geometry and collapse metadata share bay positions and dimensions."""
from workshop import *

LENGTH=2400.
BAY=600.
ROAD=350.
OUTSIDE=525.
TOP=319.
TRUSS=502.
BEAR=-41.
LOWER=-124.
CAP=-136.
BASE=-1160.
FOOT=600.
LAMP=660.
GRATE=5.
POST=482.
CURB=364.
WALK=431.
SWITCH=V(-492.,364.,.0)
GATE=V(-312.,-348.,111.)
SIGNAL=V(-393.,-364.,276.)
RAM=V(162.,.0,-639.)
LUG=V(456.,.0,-135.)
def box0(x0,x1,y0,y1,z0,z1):
    assert x0<x1 and y0<y1 and z0<z1
    return (V((x0+x1)*.5,(y0+y1)*.5,(z0+z1)*.5),V((x1-x0)*.5,(y1-y0)*.5,(z1-z0)*.5),.0,.0)
def bound(c,size,yaw=.0,rise=.0):
    return V(c),V(size)*.5,yaw,rise
def mirror(box,s):
    p,h,yaw,rise=box
    return V(p.x,p.y*s,p.z),h,yaw*s,rise
def suffix(s):return 'L' if s<0 else 'R'
def side(tag,s):return tag+suffix(s)
def bay(tag,i,s):return side(tag+str(i),s)
def span(x0,x1,y0,y1,z0,z1,s):
    return mirror(box0(x0,x1,y0,y1,z0,z1),s)
def top_chord(i):
    return max(300.,i*BAY),min(2100.,(i+1)*BAY)
def posts(i):
    return [x for x in range(300,2101,300) if i*BAY<x<=(i+1)*BAY]
def webs(i):
    pieces=[]
    if i==0:pieces.append((21.,BEAR,300.,TOP))
    if i==3:pieces.append((2100.,TOP,2379.,BEAR))
    for j in (0,1):
        a=i*BAY+j*300.
        if a<300. or a>=2100.:continue
        low,high=(TOP,BEAR) if a<1200. else (BEAR,TOP)
        pieces.append((a,low,a+300.,high))
    return pieces
def beam_box(e,s):
    a,z0,b,z1=e
    h=48. if a==21. or b==2379. else 36.
    return bound(((a+b)*.5,s*TRUSS,(z0+z1)*.5),(b-a,31.,h),rise=(z1-z0)/(b-a))
@dataclass(frozen=True)
class Group:
    name:str
    mat:str
    section:str
    boxes:list

class Families:
    def __init__(self):
        self.items={}
        self.modules={}
        self.bounds={}
        self.proxies={}
    def add(self,module,name,mat,section,*boxes):
        assert len(boxes)<=10 and len(boxes)>0 and name not in self.items
        self.items[name]=Group(name,mat,section,boxes)
        self.modules.setdefault(module,[]).append(name)
    def extents(self,name,lo,hi):
        self.bounds[name]=((V(lo)+V(hi))*.5,(V(hi)-V(lo))*.5)
        self.proxies[name]=name+'Low'
    def road(self,ramp=False):
        mod='Ramp' if ramp else 'Fixed'
        k='Ramp' if ramp else ''
        n=2 if ramp else 4
        for i in range(n):
            x0=i*BAY;x1=x0+BAY
            for s in S:
                self.add(mod,bay(k+'Lane',i,s),'Concrete','Deck',span(x0,x1,.0,ROAD,-43.,.0,s))
                self.add(mod,bay(k+'Barrier',i,s),'Concrete','Wall',span(x0,x1,347.,381.,.0,78.,s))
                self.add(mod,bay(k+'Walk',i,s),'Steel','Deck',
                         span(x0,x1,381.,483.,-21.,GRATE,s),span(x0,x1,478.,487.,GRATE,118.,s))
                if not ramp:
                    a,b=top_chord(i)
                    self.add(mod,bay('Truss',i,s),'Steel','Wall',
                             span(x0,x1,483.,521.,-79.,-8.,s),
                             span(a,b,484.,520.,TOP-19.,TOP+19.,s),
                             *(span(x-14.,x+14.,486.,518.,BEAR,TOP,s)for x in posts(i)),
                             *(beam_box(e,s)for e in webs(i)))
            # The transverse member is on the bay centre. Longitudinal girders
            # hold the slabs clear of the maintenance walkway and boat route.
            self.add(mod,k+'Frame'+str(i),'Steel','Fittings',
                     box0(x0,x1,-355.,355.,-95.,-43.),
                     box0(x0+284.,x0+316.,-511.,511.,LOWER,-43.))
        if not ramp:
            self.extents(mod,(-2.,-541.,-142.),(2402.,541.,348.))
            self.modules['Light']=list(self.modules[mod])
            for s in S:
                self.add('Light',side('Lamp',s),'Equipment','Fittings',
                         span(1187.,1213.,488.,522.,TOP,681.,s),
                         span(1181.,1219.,246.,516.,625.,684.,s))
            self.extents('Light',(-2.,-541.,-142.),(2402.,541.,693.))
        else:self.extents(mod,(-3.,-530.,-142.),(1203.,530.,129.))
    def supports(self):
        for mod in ('Pier','Pivot'):
            anchor=mod=='Pivot'
            n=mod
            self.add(mod,n+'Cap','Concrete','Foundation',
                     box0(-183. if anchor else -112.,75. if anchor else 112.,-511.,511.,-266.,CAP))
            for s in S:
                self.add(mod,side(n+'Stem',s),'Concrete','Foundation',
                         span(-115. if anchor else -74.,115. if anchor else 74.,194.,343.,BASE,-263.,s))
                self.add(mod,side(n+'Bearing',s),'Steel','Foundation',
                         span(-73.,73.,311.,501.,CAP,-79.,s))
            self.add(mod,n+'Sill','Concrete','Foundation',box0(-121.,121.,-403.,403.,-1123.,-984.))
            if anchor:
                self.add(mod,'PivotSocket','Steel','Foundation',
                         box0(-71.,215.,-364.,364.,-711.,-592.))
                self.add(mod,'GatePost','Equipment','Fittings',
                         box0(-343.,-281.,-386.,-343.,76.,152.))
                self.add(mod,'SignalPost','Equipment','Fittings',
                         box0(-414.,-369.,-386.,-339.,76.,332.))
                for s in S:
                    self.add(mod,side('PivotRim',s),'Steel','Foundation',
                             span(-58.,171.,488.,528.,-103.,113.,s))
            self.extents(mod,(-435. if anchor else -164.,-562.,BASE-3.),
                         (241. if anchor else 164.,562.,343. if anchor else -51.))
        self.add('Foot','Extension','Concrete','Foundation',
                 *(span(-115.,115.,194.,343.,-FOOT,.0,s)for s in S))
        self.extents('Foot',(-119.,-359.,-FOOT-2.),(119.,359.,2.))
        self.add('Switch','Operator','Equipment','Fittings',box0(-23.,21.,-26.,26.,.0,151.))
        self.extents('Switch',(-36.,-31.,-.7),(30.,31.,173.))
    def emit(self):
        lines=['#pragma once','// Generated placement and damage groups for Ponte Alto.',
               '// Include Crossing.inl, which supplies the enclosing interface.',
               'namespace BWCrossing','{']
        for mod,parts in self.modules.items():
            if mod=='Fixed':continue
            lines.append('    inline const BWAero::FPiece '+mod+'Parts[]={')
            for name in parts:
                g=self.items[name]
                lines.append('        {TEXT("Cross'+name+'"), BWAero::'+g.mat+', BWAero::'+g.section+', '+str(len(g.boxes))+', {')
                lines.append('            '+',\n            '.join(cppbox(b)for b in g.boxes)+'}},')
            lines.append('    };')
        for mod,parts in self.modules.items():
            arr='Light' if mod=='Fixed' else mod
            c,h=self.bounds[mod]
            lines.append('    inline const FModule '+mod+'Data={'+arr+'Parts,'+str(len(parts))+',TEXT("Cross'+self.proxies[mod]+'"),'+cppvec(c)+','+cppvec(h)+'};')
        lines.extend(['}',''])
        path=CACHE/'CrossingData.inl'
        path.write_text('\n'.join(lines))
        if not TEMP:path.replace(ROOT/path.name)
def nfmt(x):
    s=f'{float(x):.6f}'.rstrip('0').rstrip('.')
    return '0'if s=='-0'else s
def cppvec(v):return 'FVector('+','.join(nfmt(x)for x in v)+')'
def cppbox(b):
    pos,ext,yaw,rise=b
    return '{'+cppvec(pos)+','+cppvec(ext)+',float('+nfmt(yaw)+'),float('+nfmt(rise)+')}'
FAMILIES=Families()
FAMILIES.road();FAMILIES.road(True);FAMILIES.supports()
if __name__=='__main__':FAMILIES.emit()
