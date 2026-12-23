"""Common geometry, interaction volumes and assembly for Vela Bianca."""
from forge import *
import forge
from fleet import disk,handle
import ferry_sheet
from validate import check
import numpy as np
from wreck_core import DTYPE

SEA=.0
CAR=340.
PROM=820.
SUN=1160.
ROOF=1490.
STERN=825.
RAMP=850.
BOW=9025.
# Hull stations, measured along the upper edge of the freeboard.
STATIONS=[(825.,885.),(1150.,948.),(1730.,960.),(6610.,960.),
          (7340.,942.),(7870.,864.),(8420.,682.),(8780.,441.),(8960.,204.),(9025.,42.)]
LANDING=(1550.,2370.,680.,CAR,PROM)
FORE=(7440.,6620.,-680.,CAR,PROM)
AFTSUN=(2090.,2670.,-320.,PROM,SUN)
FORSUN=(7450.,6870.,330.,PROM,SUN)
STAIRS=(LANDING,FORE,AFTSUN,FORSUN)
BOARDS=((2765.,-1),(6410.,1))

def half(x):
    for (a,y),(b,z) in zip(STATIONS,STATIONS[1:]):
        if x<=b:return mix(y,z,sat((x-a)/(b-a)))
    return STATIONS[-1][1]
def stations(a,b):
    return [a]+[x for x,w in STATIONS if a<x<b]+[b]
def spans(a,b,step):
    n=max(1,int(ceil(abs(a-b)/step)))
    return [mix(a,b,i/n)for i in range(n+1)]
def sections(values):return zip(values,values[1:])

# All finish colors are multiplied by their own surface sheet and the shared
# equipment shader. Normalized emission is reserved for actual light sources.
HULL=paint('fbfbf4',.59,.18,0,.91,'fhull')
IVORY=paint('f6f7ee',.57,.14,0,.87,'fenamel')
WHITE0=paint('dfdfd1',.58,.14,0,.78)
GHOST=paint('a5ada6',.63,.19,0,.88,'fgrit')
MIST=paint('b9c3bd',.62,.21,0,.83)
STORM=paint('899996',.69,.13,0,.94,'fgrit')
TRIM=paint('606c70',.56,.33,0,.79)
TEAL=paint('26787f',.58,.19,0,.84,'fgrit')
TIDE=paint('5ba8a3',.57,.16,0,.79,'fgrit')
NAVY=paint('183445',.54,.21,0,.84,'fhull')
BLUE=paint('1e5266',.58,.19,0,.83,'fgrit')
DARK=paint('172d36',.58,.23,0,.88)
TAR=paint('262d30',.86,.02,0,.94,'fseal')
BLACK0=paint('131c21',.85,.03,0,.92)
IRON=paint('4d5659',.61,.39,0,.86,'fgrit')
STEEL0=paint('a4a8a6',.44,.58,0,.83,'fgrit')
CHROME=paint('adb5b1',.34,.73,0,.69)
ZINC=paint('c8c8bc',.51,.47,0,.79,'fgrit')
GREEN0=paint('527069',.57,.17,0,.89,'fgrit')
RED0=paint('ad4334',.61,.14,0,.91,'fgrit')
RUST=paint('8c5241',.77,.16,0,.98,'fhull')
STONE=paint('b3b09e',.67,.11,0,.92,'fgrit')
COIR=paint('b59c76',.8,.01,0,.93,'fweb')
ORANGE=paint('fd672e',.54,.09,0,.89,'fgrit')
YELLOW=paint('eaba57',.57,.13,0,.84,'fgrit')
BANNER=WHITE.m(detail=.78,rough=.59)*.91
STRIPE=BANNER.uv('fstripe')
REDTAIL=paint('ff3721',.24,.17,3.98,.17)
TEALTAIL=paint('56ffba',.23,.16,3.87,.18)
AMBER=paint('ffaf3d',.29,.17,2.73,.19)
BEACON=paint('ffecd1',.26,.15,4.87,.22)
TUBE=paint('e5f5ff',.37,.17,5.81,.16)
SOFT=paint('ffeac7',.38,.13,2.97,.25)
GLASS0=paint('adb7bb',.17,.43,.018,.13,'fglass')
VENT=paint('dfddd5',.62,.26,0,.87,'fvent')
GRILL=paint('d5d7cf',.64,.31,0,.93,'fdrain')
TREAD=paint('7c898c',.67,.22,0,.94,'ftread')
ROAD=paint('778988',.71,.12,0,.96,'froad')
APRON=paint('78908c',.67,.16,0,.91,'froad')
WALK=paint('577578',.69,.13,0,.94,'froad')
FLOOR=paint('d6d3c2',.71,.04,0,.91,'froad')
WOOD=paint('ede8d6',.67,.04,0,.89,'fwood')
TEAK=paint('e3ded2',.71,.03,0,.93,'fplank')
CANVAS=paint('317283',.78,.02,0,.94,'fchair')
TAN=paint('d2a872',.76,.03,0,.93,'fchair')
SEAT=paint('6fada8',.79,.02,0,.93,'fchair')

def limits(x0,x1,y0,y1,z0,z1):
    assert x0<x1 and y0<y1 and z0<z1,(x0,x1,y0,y1,z0,z1)
    return (V(.5*(x0+x1),.5*(y0+y1),.5*(z0+z1)),V(.5*(x1-x0),.5*(y1-y0),.5*(z1-z0)),.0,.0)

def bound(c,size,yaw=.0,rise=.0):
    return V(c),V(size)*.5,yaw,rise
def axisbox(a,b,w,h):
    a=V(a);b=V(b)
    d=b-a
    l=hypot(d.x,d.y)
    assert l>.0
    return bound((a+b)*.5,(l,w,h),degrees(atan2(d.y,d.x)),d.z/l)
def slope(a,b,w,thickness):
    return axisbox(V(a)-Z*(thickness*.5),V(b)-Z*(thickness*.5),w,thickness)
def stair_bounds(args):
    # Ease the last few treads into the landing. A broad walking disc reaches
    # the slab before its centre passes the lip, particularly on grid turns.
    x0,x1,y,z0,z1=args
    crest=V(x1-84.*(1. if x1>x0 else -1.),y,z1-36.)
    return slope((x0,y,z0),crest,213.,23.),slope(crest,(x1,y,z1),213.,23.)
def oriented(tag,s):return tag+('L'if s<0 else 'R')
def mirrored(p,s):return V(p[0],p[1]*s,p[2])
def skyline(m):
    # Reversed curved caps can occur where deeply curved plating twists.
    a=np.frombuffer(b''.join(m.v),dtype=DTYPE)
    i=np.asarray(m.i,dtype='u4').reshape(-1,3)
    p=a['p'][i].astype('d')
    fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    flip=(fn*a['n'][i].mean(axis=1)).sum(axis=1)>0.
    i[flip]=i[flip,::-1]
    i=i[np.linalg.norm(fn,axis=1)>1.e-7]
    used,inv=np.unique(i,return_inverse=True)
    m.v=[z.tobytes()for z in a[used]];m.i=inv.astype('u4').reshape(-1).tolist();m.unique={}
def nfmt(x):
    s=f'{float(x):.6f}'.rstrip('0').rstrip('.')
    return '0'if s=='-0'else s
def cppvec(v):return 'FVector('+','.join(nfmt(x)for x in v)+')'
def cppbox(b):
    pos,ext,yaw,rise=b
    return '{'+cppvec(pos)+','+cppvec(ext)+',float('+nfmt(yaw)+'),float('+nfmt(rise)+')}'

class Vessel:
    """The same geometry coordinates feed collision, navigation and rendering."""
    def __init__(self,full,path=DEST):
        self.full=full;self.path=path
        self.parts=[];self.lamps=[];self.links=[];self.levels=[]
    def piece(self,name,blocks,section='Foundation',material='Steel'):
        assert len(blocks)<=4
        if not self.full and not blocks:return
        assert name not in [q[0]for q in self.parts]
        # A ship side may span several pieces within a common reflected frame.
        pose=forge.M.mat if forge.M else Matrix()
        m=begin('Ferry'+name,sum((i+1)*ord(c)for i,c in enumerate(name)))
        m.mat=pose
        self.parts.append((name,m,material,section,blocks))
        return m
    def lamp(self,p,r=605.):
        if self.full:self.lamps.append((V(p),r,self.parts[-1][0]))
    def link(self,parent,child):self.links.append((parent,child))
    def header(self,loot):
        names={q[0]for q in self.parts}
        lines=['#pragma once','// Vela Bianca. Include after Airbase.inl. +X is the bow, +Y starboard.',
            '// The origin is at sea level below the ramp foot. All pieces share it.',
            '// Foundation marks the fixed structure. The other pieces can be damaged.',
            'namespace BWFerry','{',
            '    static constexpr const TCHAR* Atlas=TEXT("MotFerry");',
            '    static constexpr const TCHAR* Low=TEXT("MotFerryLow");',
            '    static constexpr double QuayZ=280., CarZ=340., PromenadeZ=820., SunZ=1160., RoofZ=1490.;',
            '    static constexpr double Stern=825., Bow=9025., Beam=1920.;',
            '    static constexpr double RampEnd=850., RampHalf=480.;',
            '    inline const FVector Center(4520,0,970);',
            '    inline const FVector HalfSize(4530,1090,1240);',
            '    inline const FVector Span(9060,2180,2480);',
            '    inline const FVector Exhaust[] = {FVector(3359,-497,1842),FVector(3359,497,1842)};',
            '    inline const BWAero::FPiece Pieces[] = {']
        for name,m,material,section,blocks in self.parts:
            assert 0<len(blocks)<=4,name
            lines.append('        {TEXT("'+m.name+'"), BWAero::'+material+', BWAero::'+section+', '+str(len(blocks))+', {')
            lines.append('            '+',\n            '.join(cppbox(v)for v in blocks)+'}},')
        lines.extend(['    };','    enum : int { PieceCount=int(sizeof(Pieces)/sizeof(Pieces[0])) };',
                      '    inline const FVector Loot[] = {'])
        for p in loot:lines.append('        '+cppvec(p)+',')
        lines.extend(['    };','    inline const BWAero::FLadder Ladders[] = {'])
        for x,s in BOARDS:
            y=half(x)+46.
            pts=[(x,s*y,-22.),(x,s*y,PROM),(x,s*(half(x)-94.),PROM)]
            lines.append('        {'+', '.join(cppvec(p)for p in pts)+', 87.f},')
        lines.extend(['    };','    struct FLight { FVector Center; float Radius; const TCHAR* Part; };',
                      '    inline const FLight Lights[] = {'])
        for p,r,n in self.lamps:
            assert n in names
            lines.append('        {'+cppvec(p)+',float('+nfmt(r)+'),TEXT("MotFerry'+n+'")},')
        lines.extend(['    };','    struct FLink { const TCHAR* Parent; const TCHAR* Child; };',
                      '    inline const FLink Links[] = {'])
        for parent,child in self.links:
            assert parent in names and child in names,(parent,child)
            lines.append('        {TEXT("MotFerry'+parent+'"),TEXT("MotFerry'+child+'")},')
        lines.extend(['    };','}',''])
        text='\n'.join(lines)
        path=WORK/'Ferry.inl'
        path.write_text(text)
        if self.path==DEST:path.replace(HERE/'Ferry.inl')
    def save(self,loot):
        joined=Model('MotFerry'+('All' if self.full else 'Low'))
        boxes=0
        for name,m,mat,part,blocks in self.parts:
            if not m.i:
                if self.full:raise ValueError(name+' has no geometry')
                continue
            skyline(m)
            offset=len(joined.v)
            joined.v+=m.v
            joined.i.extend(i+offset for i in m.i)
            boxes+=len(blocks)
        raw=WORK/(joined.name+'.raw.bwm');shade=WORK/(joined.name+'.lit.bwm')
        joined.save(raw)
        pts=np.frombuffer(b''.join(joined.v),dtype=DTYPE)['p']
        print('bounds',pts.min(axis=0).round(2),pts.max(axis=0).round(2),flush=True)
        if 'NOAO' not in os.environ:
            subprocess.run([tracer(),'ao',str(raw),str(shade),str(26 if self.full else 14),'130','.48'],check=True)
        else:shade.write_bytes(raw.read_bytes())
        if self.full:
            data=shade.read_bytes();offset=12
            for name,m,mat,part,blocks in self.parts:
                path=WORK/(m.name+'.fresh')
                length=len(m.v)*52
                with open(path,'wb')as f:
                    f.write(struct.pack('<4sII',b'BWM1',len(m.v),len(m.i)))
                    f.write(data[offset:offset+length])
                    f.write(struct.pack('<%dI'%len(m.i),*m.i))
                print(f'{m.name:27} {len(m.i)//3:6d} triangles {len(m.v):6d} vertices',flush=True)
                output=self.path/(m.name+'.bwm')
                path.replace(output)
                row=check(output)
                assert not max(row[2:]),(m.name,row)
                offset+=length
            print(len(self.parts),'pieces,',boxes,'blockers,',len(self.lamps),'lamp sockets,',len(loot),'loot sites.')
            shade.unlink()
            self.header(loot)
        else:
            output=self.path/(joined.name+'.bwm')
            shade.replace(output)
            row=check(output)
            assert not max(row[2:]),(joined.name,row)
        raw.unlink()
def tiled(c,u,v,n,m,repeat=(411.,335.),variation=.036):
    c=V(c);u=V(u);v=V(v)
    ku,kv=(max(1,int(ceil(a.length()/r)))for a,r in zip((u,v),repeat))
    a=u/ku;b=v/kv
    for i in range(ku):
        for j in range(kv):
            q=c-.5*u-.5*v+a*(i+.5)+b*(j+.5)
            tone=1.+variation*sin(.017*q.x+.003*q.y+.033*q.z)
            panel(q,a,b,m*tone,n)
def floor(x0,x1,y0,y1,z,col,base=IVORY,thick=36.,step=(275.,301.),full=True):
    c=V((x0+x1)*.5,(y0+y1)*.5,z)
    size=V(x1-x0,y1-y0,thick)
    box(c-Z*(thick*.5),size,base,omit=(3,))
    if full:tiled(c,Y*size.y,X*size.x,Z,col,step)
    else:panel(c,Y*size.y,X*size.x,col,Z)
def wall(x0,x1,y0,y1,z0,z1,m=IVORY,b=.0):
    pos,half,_,_=limits(x0,x1,y0,y1,z0,z1)
    box(pos,half*2.,m,b)
def line(a,b,width,mat,normal=Z):
    a=V(a);b=V(b);normal=V(normal)
    axis=normal.cross(b-a).unit()*width*.5
    quad(a+axis,a-axis,b-axis,b+axis,mat,normal)
def stripface(c,d,n,w,h,key,m=BANNER,off=.4):
    p=V(c);n=V(n).unit()
    right=n.cross(Z).unit()
    if right.length()<.1:right=Y
    label(p+V(d),right*w,Z*h,key,m,n=n,offset=off)
def logo(c,n,w,h,key,mat=BANNER,base=None,full=True):
    c=V(c);n=V(n).unit();u=n.cross(Z).unit()
    if base:
        with frame(c,axes=(u,n,Z)):
            box((.0,1.9,.0),(w+5.,4.7,h+5.),base,.94 if full else .0)
        c+=n*4.51
    label(c,u*w,Z*h,key,mat,n=n,offset=.36)
def boltcap(p,n,r=2.2,m=STEEL0,full=True):
    n=V(n);p=V(p)
    if full:
        cylinder(p-n*r*.19,p+n*r*.31,r*1.14,TRIM,7)
        cylinder(p+n*r*.26,p+n*r*.67,r,m,6,flat=True)
    else:stamp(p,n,r,m,6)
def lamp(c,w=112.,bulb=TUBE,full=True):
    with frame(c):
        box((.0,.0,.0),(w,29.,11.),TRIM,1.71 if full else .0)
        box((.0,.0,-6.),(w-8.,24.,6.1),bulb)
        if full:
            for s in S:bar((s*(w*.5-11.),-14.,-9.),(s*(w*.5-11.),14.,-9.),3.8,3.6,ZINC)
def railing(a,b,full=True,height=102.,pitch=151.,main=WHITE0,base=TRIM,wood=False):
    a=V(a);b=V(b);u=(b-a).unit()
    reach=(b-a).length()
    if reach<2.:return
    if not full:
        # At several hundred metres a double-sided strip retains the visible
        # outer contour. Keep depth on the timber top rail for aerial views.
        nrm=Z.cross(u).unit()
        mid=(a+b)*.5
        for normal in (nrm,-nrm):
            panel(mid+Z*height,b-a,Z*8.6,main,normal)
            panel(mid+Z*11.,b-a,Z*22.,base,normal)
        panel(mid+Z*(height+3.1),b-a,nrm*8.,main,Z)
        n=max(1,int(ceil(reach/392.)))
        for i in range(n+1):
            p=mix(a,b,i/n)
            for normal in (nrm,-nrm):
                panel(p+Z*(height*.5),u*9.,Z*height,main,normal)
        return
    bar(a+Z*5.,b+Z*5.,7.6,10.,base)
    if wood:
        bar(a+Z*height,b+Z*height,10.,6.8,WOOD,1.42)
    else:cylinder(a+Z*height,b+Z*height,3.25,main,7)
    for z in (.38*height,.67*height):
        cylinder(a+Z*z,b+Z*z,1.93,main,5,cap=False)
    n=max(1,int(ceil(reach/pitch)))
    for i in range(n+1):
        p=mix(a,b,i/n)
        bar(p,p+Z*height,4.81,5.4,main)
        box(p+Z*8.,(9.1,9.1,9.1),base)
def lifering(c,n,full=True):
    n=V(n);p=V(c);x=n.cross(Z)
    with frame(p,axes=(x,n,Z)):
        r=32.
        if not full:
            for i in range(8):
                a=45.*i;b=a+45.
                u=X*cosd(a)+Z*sind(a);v=X*cosd(b)+Z*sind(b)
                quad(u*38.,v*38.,v*22.,u*22.,ORANGE,Y)
            return
        box((.0,.0,.0),(9.,8.,78.),STONE,.91)
        ring((.0,5.,.0),Y,38.,23.,9.,ORANGE,20)
        torus((.0,6.,.0),Y,30.5,7.2,ORANGE,20,6)
        for i in range(4):
            with frame(O,Y,90.*i+45.):
                box((.0,6.,30.6),(10.,14.76,16.3),IVORY,2.1)
        path=[V((39.+3.6*sin(i*tau/6.))*sin(tau*i/24.),8.,(39.+3.6*sin(i*tau/6.))*cos(tau*i/24.))for i in range(24)]
        pipe(path,1.14,COIR,5,loop=True)
def fire(c,n):
    n=V(n);p=V(c);u=n.cross(Z)
    with frame(p,axes=(u,n,Z)):
        box((.0,12.,.0),(68.,26.,89.),RED0,2.4)
        label((.0,25.3,4.),X*59.,Z*59.,'ffire',BANNER,n=Y)
        pipe([(0.,11.,-41.),(0.,11.,-87.),(0.,3.,-99.),(0.,-7.,-103.)],4.6,RED0,7)
        handle((28.,24.,-13.),(28.,24.,17.),Y,6.1,1.6,CHROME,6)
        cylinder((.0,12.,-71.),(.0,28.,-71.),9.4,BRASS,8)
        disk((.0,28.27,-71.),Y,7.1,IRON,9)
def louver(c,n,w,h,full):
    n=V(n);p=V(c);u=n.cross(Z)
    with frame(p,axes=(u,n,Z)):
        box((.0,2.6,.0),(w+9.,7.,h+9.),TRIM,1.75 if full else .0)
        panel((.0,6.4,.0),X*w,Z*h,VENT,Y)
        if full:
            for s in S:box((s*(w*.5+1.),7.,.0),(6.,5.,h+5.),ZINC)
            for x in (-.25*w,.0,.25*w):box((x,8.,.0),(4.,6.,h),GHOST)
def deck_ladder(x,s,full):
    y=half(x)
    with frame((x,s*y,.0),axes=(X,Y*s,Z)):
        if not full:
            for t in S:bar((34.*t,34.,-29.),(34.*t,34.,PROM+74.),7.1,7.1,IVORY)
            for i in range(14):panel((.0,34.,4.+i*60.),X*68.,Z*8.,ZINC,Y)
            return
        for t in S:
            path=[V(34.*t,34.,-29.),V(34.*t,34.,PROM+55.),V(34.*t,32.,PROM+72.),
                  V(34.*t,21.,PROM+81.),V(34.*t,-14.,PROM+81.),V(34.*t,-23.,PROM+69.),
                  V(34.*t,-23.,PROM+2.)]
            pipe(path,3.3,WHITE0,7 if full else 5,caps=True)
            for z in (53.,292.,471.,698.):
                bar((34.*t,-17.,z),(34.*t,34.,z),5.4,5.4,TRIM)
        for i in range(27):
            z=4.+i*30.
            if full:cylinder((-34.,34.,z),(34.,34.,z),2.77,YELLOW if i>23 else ZINC,6)
            elif not i%2:bar((-34.,34.,z),(34.,34.,z),4.,4.,ZINC)
