"""Model assembly, inspection and baking shared by the two airbase structures."""
from pathlib import Path
import sys,os,re,subprocess
ROOT=Path(__file__).parent.resolve()
MOTOR=ROOT.parent/'Motor'
sys.path.insert(0,str(MOTOR))
TEMP=ROOT/'.cache'
TEMP.mkdir(exist_ok=True)
os.environ['TMPDIR']=str(TEMP)
import forge,look,atlas
forge.WORK=look.WORK=TEMP
atlas.HERE=ROOT
os.environ['TMPDIR']=str(TEMP)
from forge import *
from fleet import disk,handle
import aero_sheet
def pieces(tag):
    return re.findall('TEXT\\("(Aero'+tag+'[A-Za-z]+)"\\)',(ROOT/'Airbase.inl').read_text())
class Assembly:
    def __init__(self,name,detail):
        self.name=name
        self.detail=detail
        self.parts=[]
    def begin(self,name):
        m=begin('',sum((i+1)*ord(c)for i,c in enumerate(name)))
        m.name='Aero'+name
        self.parts.append(m)
    def save(self):
        names=[m.name for m in self.parts]
        expected=pieces(self.name[0])
        assert sorted(expected)==sorted(names),(expected,names)
        full=Model('Aero'+self.name+('' if self.detail else 'Low'))
        for m in self.parts:
            shift=len(full.v)
            full.v+=m.v
            full.i.extend(i+shift for i in m.i)
        raw=TEMP/(full.name+'.raw.bwm');shade=TEMP/(full.name+'.lit.bwm')
        full.save(raw)
        if 'NOAO' not in os.environ:
            subprocess.run([tracer(),'ao',str(raw),str(shade),str(27 if self.detail else 15),'103','.44'],check=True)
        else:shade.write_bytes(raw.read_bytes())
        if self.detail:
            data=shade.read_bytes()
            offset=12
            for m in self.parts:
                if not m.i:raise ValueError(m.name+' has no geometry')
                path=TEMP/(m.name+'.bwm')
                length=len(m.v)*52
                with open(path,'wb')as f:
                    f.write(struct.pack('<4sII',b'BWM1',len(m.v),len(m.i)))
                    f.write(data[offset:offset+length])
                    f.write(struct.pack('<%dI'%len(m.i),*m.i))
                print(f'{m.name:21} {len(m.i)//3:6d} triangles {len(m.v):6d} verts')
                path.replace(DEST/path.name)
                offset+=length
            shade.unlink()
        else:shade.replace(DEST/(full.name+'.bwm'))
        raw.unlink()
def see(name,building,eye,target,fov=57,dim=(1240,728),detail=True,samples=2,skip=(),**kwargs):
    files=pieces(building[0]) if detail else ['Aero'+building+'Low']
    items=[(DEST/(m+'.bwm'),O)for m in files if m not in skip]
    look.view(name,items,eye,target,fov=fov,size=dim,samples=samples,atlas='Aero',**kwargs)
SLAB=paint('b9b7ac',.82,.01,0,1,'cement')
STONE=paint('a39f96',.83,.01,0,.98,'stone')
SALT=paint('bdbcb1',.79,.02,0,.91,'stone')
FRESH=paint('afb6b4',.63,.18,0,.93)
CLAD=paint('929f9f',.68,.22,0,.91,'zinc')
INNER=paint('b6b8ad',.71,.13,0,.89,'liner')
ROOF=paint('79868b',.65,.23,0,.91,'roof')
DULL=paint('667276',.62,.39,0,.92)
TRIM=paint('536167',.57,.32,0,.81)
PINE=paint('445354',.67,.17,0,.95)
RACK=paint('48504a',.69,.13,0,.92)
FRAME=paint('50585a',.62,.42,0,.96)
ASH=paint('8e9897',.56,.37,0,.84)
DEEP=paint('202a2d',.79,.03,0,.91)
WELD=paint('363d3e',.51,.49,0,.95)
ACCENT=paint('bcb89a',.63,.07,0,.91)
HAZARD=paint('f3b348',.58,.08,0,.97)
RUST=paint('976049',.79,.11,0,1)
ORANGE=paint('bc4828',.59,.08,0,.92)
BLAZE=paint('d6462e',.61,.12,0,.97,'stone')
FLOOR=paint('666867',.8,.02,0,1,'oil')
PAINT=paint('dedcc4',.75,.01,0,.92,'cement')
YELLOW=paint('f7ba45',.69,.04,0,1,'cement')
BLACKMAT=paint('1d2426',.79,.01,0,.77)
TINT=paint('adc0c1',.16,.41,.023,.14,'towerglass')
GLAIR=paint('bec8c8',.4,.11,.41,.24,'towerglass')
HDR=paint('eff6ff',.31,.07,6.4,.09)
AMBERLED=paint('ff7d16',.3,.04,4.2,.09)
REDLED=paint('ff1b12',.35,.04,8.4,.09)
TEALLED=paint('31ffad',.31,.04,5.3,.09)
REDLO=paint('b53d2b',.64,.11,0,.96)
BANNER=WHITE*.92
GRATE=WHITE.uv('agrid')*.87
def mark(a,b,width,m,z=.31):
    p=V(a[0],a[1],z);q=V(b[0],b[1],z)
    axis=Z.cross(q-p).unit()*width*.5
    quad(p+axis,p-axis,q-axis,q+axis,m,Z)
def beam(a,b,w,h,m=FRAME,web=4.,up=Z,trim=None):
    a=V(a);b=V(b)
    l=(b-a).length()
    with frame((a+b)*.5,axes=local_frame(b-a,up)):
        box(O,(l,web,h-web),m,omit=(-3,3))
        for s in S:box((0,0,s*(h-web)*.5),(l,w,web),trim or m*1.09)
def warning(p,w,h,sign='adanger',detail=True,metal=TRIM):
    # Local +Y visible.
    with frame(p):
        box((0,1,0),(w+4,3.8,h+4),metal,1.3 if detail else 0)
        label((0,3.1,0),X*w,Z*h,sign,BANNER)
        if detail:
            for i,j in corners:bolt((i*(w*.5-.8),3.7,j*(h*.5-.8)),Y,1.23,BRIGHT,5)
def door_frame(p,w,h,detail=True):
    # +Y points outside, leave the aperture open.
    with frame(p):
        for s in S:
            box((s*(w*.5+7),0,h*.5),(14,56,h),TRIM,2 if detail else 0)
            if detail:
                for t in S:
                    label((s*(w*.5+7),28.3*t,h*.47),X*11*t,Z*h*.77,'astripes',BANNER)
                    for z in (21,h-22):bolt((s*(w*.5+7),28.6*t,z),Y*t,2,STEEL,6)
        box((0,0,h+8),(w+35,56,16),TRIM,2 if detail else 0)
        if detail:
            for t in S:
                box((0,31*t,h+29),(83,8,27),PINE,2)
                label((0,35.6*t,h+29),X*78*t,Z*23,'aexit',WHITE.m(glow=.72,detail=.18))
                box((0,41*t,h+48),(99,32,8),TRIM,1.6)
                panel((0,42*t,h+43.5),X*88,Y*22,HDR,-Z)
def boxvent(p,w,h,detail=True):
    with frame(p):
        box((0,2,0),(w+13,13,h+13),TRIM,2 if detail else 0)
        label((0,9,0),X*w,Z*h,'avents',BANNER)
        if detail:
            for s in S:
                box((s*(w*.5+1),11,0),(8,9,h+7),ASH)
                box((0,11,s*(h*.5+1)),(w+11,8,7),FRESH)
            for i in range(-1,2):box((w*.29*i,13,0),(5,9,h),TRIM)
def fire_reel(p):
    with frame(p):
        box((0,12,0),(65,24,93),REDLO,3)
        label((0,24.3,0),X*59,Z*86,'afire',BANNER)
        pipe([(0,8,-46),(0,8,-113),(0,0,-121),(0,-12,-121)],4.7,REDLO,6)
        cylinder((0,4,-72),(0,28,-72),9,BRASS,8)
        cylinder((0,26,-72),(0,33,-72),10.2,WELD,8)
        disk((0,33.2,-72),Y,7.3,BRASS,8)
        for t in S:box((-30,25,t*28),(6,4,11),STEEL)
        handle((30,24,-10),(30,24,10),Y,6.8,1.4,STEEL,5)
def safety_post(c,h=105,r=10,detail=True):
    with frame(c):
        box((0,0,4),(r*3,r*3,8),TRIM,1.5 if detail else 0)
        cylinder((0,0,0),(0,0,h),r,HAZARD,9)
        for z in (h*.59,h*.81):cylinder((0,0,z),(0,0,z+h*.11),r*1.024,BLACKMAT,9,cap=False)
        if detail:
            for s,t in corners:bolt((r*s,r*t,8),Z,2.1,STEEL,6)
def lamp(p,length=127,height=12,bulb=HDR,detail=True):
    # Industrial downward-facing strip.
    with frame(p):
        box(O,(length,36,height),TRIM,2 if detail else 0)
        box((0,0,-height*.5),(length-12,31,5),bulb)
        if detail:
            for y in S:box((0,16*y,-height*.5),(length-6,4,7),ASH)
            for x in (-.39,0,.39):box((x*length,0,-height*.5),(3,39,9),TRIM)
