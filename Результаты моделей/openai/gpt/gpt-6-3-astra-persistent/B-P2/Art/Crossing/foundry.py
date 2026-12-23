"""Surface finishes and assembly for the fixed, movable and support modules."""
from metadata import *
import cross_sheet as pigments
ROADWAY=paint('fbfbf9',.84,.01,.0,1.,'cRoad')
STONE=paint('ededea',.84,.01,.0,.98,'cStone')
CEMENT=paint('f3f4f4',.83,.01,.0,1.,'cWall')
PIER=paint('fcfcfa',.82,.02,.0,1.,'cPier')
LOWSTONE=paint('838982',.84,.01,.0,.97,'cGrit')
EDGE=paint('babbb4',.78,.04,.0,.99,'cGrit')
ASPHALT=paint('424749',.84,.01,.0,.99,'cGrit')
JOINT=paint('f4f4ea',.63,.37,.0,1.,'cJoint')
BEAM=paint('8dacb6',.59,.23,.0,.97,'cSteel')
SKY=paint('abc0c3',.57,.21,.0,.97,'cSteel')
SALT=paint('bcc8c6',.54,.23,.0,.97,'cRib')
BLUE=paint('6a8993',.59,.23,.0,.98,'cRib')
WEB=paint('89a6b0',.61,.26,.0,.98,'cRib')
ARCH=paint('8ba9ae',.56,.23,.0,.94,'cRail')
DARK=paint('49616a',.66,.26,.0,.97,'cRib')
BLUE0=paint('68838c',.66,.26,.0,.97,'cGrit')
PLATE=paint('94afba',.56,.27,.0,.94,'cGrit')
CAP0=paint('b9c9c8',.52,.23,.0,.93,'cGrit')
FLAT=paint('8e9896',.61,.28,.0,.91)
ZINC=paint('99a09a',.54,.39,.0,.86,'cGrit')
IRON=paint('596769',.61,.41,.0,.89,'cGrit')
TRIM=paint('717c7c',.61,.37,.0,.93,'cRail')
TAR=paint('363c3d',.87,.04,.0,.97,'cGrit')
RUB=paint('23282a',.82,.04,.0,.94,'cGrit')
CABLE=paint('2d3536',.73,.11,.0,.81,'cPipe')
INK=paint('171d21',.71,.08,.0,.94)
NUT=paint('8da19f',.49,.44,.0,.86)
RIVET=paint('5f7478',.56,.34,.0,.78)
STAIN=paint('7d6554',.79,.15,.0,.91,'cGrit')
RUST=paint('9a5837',.76,.17,.0,.98,'cGrit')
COPPER=paint('916e53',.66,.33,.0,.92,'cPipe')
HOOP=paint('b6beba',.44,.59,.0,.87,'cPipe')
CHROME=paint('c8cdca',.33,.79,.0,.74,'cPipe')
ALUM=paint('c2c7bd',.51,.49,.0,.89,'cGrit')
IVORY=paint('e3ded0',.62,.16,.0,.86,'cGrit')
NAVY=paint('1e3b46',.67,.17,.0,.92,'cGrit')
GRIP=paint('d5ddd9',.68,.37,.0,.98,'cLugs')
LATTICE=paint('c5c6bb',.59,.37,.0,.93,'cGrid')
PLUM=paint('833f37',.64,.21,.0,.94,'cGrit')
RED=paint('c94933',.61,.19,.0,.91,'cGrit')
ORANGE=paint('dd803e',.6,.19,.0,.92,'cGrit')
SUN=paint('e0ae55',.58,.16,.0,.89,'cGrit')
YELLOW=paint('f3b84e',.59,.19,.0,.94,'cPipe')
SIGNS=WHITE.m(detail=.79,rough=.55,metal=.12)*.94
TAPE=SIGNS.uv('cStripe')
GLOW=paint('ffe6bb',.31,.19,4.76,.12,'cFlash')
DAY=paint('e4f0ed',.33,.13,3.8,.24,'cFlash')
LAMP_R=paint('ff3020',.32,.19,4.3,.16,'cFlash')
LAMP_G=paint('44f8b4',.31,.19,3.94,.17,'cFlash')
LAMP_A=paint('ffb242',.31,.19,4.8,.17,'cFlash')
SIGNAL_R=paint('ff4b32',.27,.14,3.4,.13,'cLens')
SIGNAL_G=paint('63efa6',.27,.14,3.4,.13,'cLens')
REF_RED=paint('ed573d',.44,.25,.71,.21,'cLens')
REF_WHT=paint('e9e9cf',.44,.25,.78,.21,'cLens')
REF_YEL=paint('f9c355',.44,.25,.87,.21,'cLens')

def cap(c,n,r=2.1,mat=NUT,full=False):
    c=V(c);n=V(n).unit()
    if full:
        disk(c+n*.061,n,r*1.41,RIVET,8)
        cylinder(c,c+n*(r*.69),r,mat,6,cap=False,flat=True)
        stamp(c+n*(r*.71),n,r,mat*1.11,6)
    else:
        disk(c+n*.21,n,r,RIVET,6)
        disk(c+n*.29+n.orth()*(.13*r),n,r*.81,mat*1.07,6)
def strap(a,b,width,n,m):
    a=V(a);b=V(b);n=V(n).unit()
    u=(b-a).cross(n).unit()*width*.5
    quad(a-u,b-u,b+u,a+u,m,n)
def edge(path,r,m,n=6,loop=False):
    pipe([V(p)for p in path],r,m,n,loop=loop,caps=not loop)
def image(c,normal,w,h,key,m=SIGNS,offset=.17):
    c=V(c);normal=V(normal).unit()
    u=normal.cross(Z)
    if u.length()<.1:u=Y
    u=u.unit();v=u.cross(normal)
    label(c,u*w,v*h,key,m,n=normal,offset=offset)
def sign(c,n,w,h,key,full=True,mat=IRON,m=SIGNS):
    c=V(c);n=V(n).unit()
    u=n.cross(Z)
    if u.length()<.1:u=Y
    u=u.unit();v=u.cross(n)
    with frame(c,axes=(u,n,v)):
        box((.0,.0,.0),(w+3.1,3.91,h+3.1),mat,.81 if full else .0)
        label((.0,2.,.0),X*w,Z*h,key,m,n=Y)
        if full:
            for a,b in corners:cap((a*(w*.5-3.1),2.21,b*(h*.5-2.7)),Y,min(1.33,h*.057),NUT)
def beam(a,b,w,h,mat=BEAM,flange=SKY,f=True,web=None,thick=None,up=Z):
    a=V(a);b=V(b);u=(b-a).unit()
    t=V(up)
    v=t.cross(u).unit()
    if v.length()<.1:v=Y
    d=u.cross(v)
    length=(b-a).length()
    with frame((a+b)*.5,axes=(u,v,d)):
        if not f:
            box(O,(length,w*.77,h),mat)
            return
        tw=web if web else w*.23
        tf=thick if thick else min(h*.137,4.11)
        box(O,(length,tw,h-tf*1.67),mat)
        for t in S:box(Z*(t*(h-tf)*.5),(length,w,tf),flange)
def body(a,b,mat,bevel=.0):
    low=V(a);d=V(b)-low
    box(low+d*.5,d,mat,bevel)
def cover(p,n,r,mat,full=True):
    p=V(p);n=V(n)
    cylinder(p-n*r*.19,p+n*r*.23,r*1.24,TRIM,11 if full else 6)
    if full:cylinder(p+n*r*.21,p+n*r*.45,r*1.08,RUB,11)
    disk(p+n*r*(.47 if full else .26),n,r,mat,11 if full else 6)
def rows(values):return zip(values,values[1:])
def rectify(m):
    a=np.frombuffer(b''.join(m.v),dtype=DTYPE)
    i=np.asarray(m.i,dtype='u4').reshape(-1,3)
    p=a['p'][i].astype('d')
    fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    flip=(fn*a['n'][i].mean(axis=1)).sum(axis=1)>0.
    i[flip]=i[flip,::-1]
    i=i[np.linalg.norm(fn,axis=1)>1.e-7]
    used,inv=np.unique(i,return_inverse=True)
    m.v=[z.tobytes()for z in a[used]];m.i=inv.astype('u4').reshape(-1).tolist();m.unique={}
def create(name):
    m=begin('',sum((i+17)*ord(c)for i,c in enumerate(name)))
    m.name='Cross'+name
    return m
def bake(meshes,name,split=True,samples=22,radius=105.,strength=.44):
    # Shade in assembly space, then keep the narrow UV seams and vertex
    # indices of each breakable piece when exporting the shared results.
    assert meshes
    whole=Model('Cross'+name)
    for m in meshes:
        assert m.i,m.name
        rectify(m)
        k=len(whole.v)
        whole.v.extend(m.v)
        whole.i.extend(j+k for j in m.i)
    v=np.frombuffer(b''.join(whole.v),dtype=DTYPE)['p']
    print(f'{name:17s} {len(whole.i)//3:6d} triangles {len(whole.v):6d} vertices',
          'bounds',v.min(axis=0).round(1),v.max(axis=0).round(1),flush=True)
    raw=CACHE/(whole.name+'.raw.bwm');shade=CACHE/(whole.name+'.lit.bwm')
    whole.save(raw)
    if 'NOAO' not in os.environ and samples>0:
        subprocess.run([tracer(),'ao',str(raw),str(shade),str(samples),str(radius),str(strength)],check=True)
    else:shade.write_bytes(raw.read_bytes())
    if split:
        data=shade.read_bytes();offset=12
        targets=[]
        for m in meshes:
            target=OUTPUT/(m.name+'.bwm')
            path=CACHE/(m.name+'.fresh')
            length=len(m.v)*52
            with open(path,'wb')as f:
                f.write(struct.pack('<4sII',b'BWM1',len(m.v),len(m.i)))
                f.write(data[offset:offset+length])
                f.write(struct.pack('<%dI'%len(m.i),*m.i))
            path.replace(target)
            targets.append(target)
            offset+=length
        shade.unlink()
    else:
        target=OUTPUT/(whole.name+'.bwm')
        shade.replace(target)
        targets=[target]
    raw.unlink()
    for path in targets:
        row=check(path)
        assert not max(row[2:]),(path.name,row)
class Module:
    def __init__(self,name,full):
        self.name=name
        self.full=full
        self.parts=[]
    def part(self,name):
        m=create(name)
        self.parts.append(m)
        return m
    def save(self):
        names=[m.name[5:]for m in self.parts]
        assert names==FAMILIES.modules[self.name],(names,FAMILIES.modules[self.name])
        if self.full:
            bake(self.parts,self.name+'Near',samples=25)
        else:
            bake(self.parts,self.name+'Low',False,14)
            if self.name=='Light':
                bake(self.parts[:-2],'FixedLow',False,14)
