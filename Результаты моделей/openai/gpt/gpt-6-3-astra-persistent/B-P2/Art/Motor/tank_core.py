"""Centimetre-scale surfaces, inspection helpers and rig constants of Cairn 74."""
from forge import *
from fleet import disk,handle,antenna
from wreck_core import DTYPE,move
from validate import check
import tank_sheet
import numpy as np

SPAN=141.
PITCH=tau*SPAN/56.
STEP=5.*PITCH
CURVE=16.*SPAN/56.
PAD=CURVE-36.
ROAD_Z=CURVE+PAD
CLIMB=22.5
HUB_X=(3.+cosd(CLIMB))*STEP
HUB_Z=ROAD_Z+sind(CLIMB)*STEP
ARMOR=V(-9.,0.,160.)
PIVOT=V(142.,0.,61.)
PERISCOPE=V(115.,-62.,142.)
OPTIC=V(107.,-55.,130.)
CANNON=545.
STROKE=32.

def skin_map(offset=O):
    def f(p,n):
        x,y,z=p+offset
        if abs(n.x)>.819:
            return sat(.51+(.82*y+.143*x)/469.),sat(.74+(.12*y-.854*z)/391.)
        return sat(.49+(.91*x-.31*y+.121*z)/970.),sat(.642+(.86*y-.89*z+.117*x)/633.)
    return f
def enamel(offset=O):
    return paint('e2e0d9',.64,.18,0,.91,'field').m(mapping=skin_map(offset))
PLATE=enamel()
HEAD=enamel(ARMOR)
PIV=enamel(ARMOR+PIVOT)
MAP=paint('8a8869',.65,.21,0,.91,'grit')
RIB=paint('636855',.66,.22,0,.91,'grit')
FAWN=paint('aa9a73',.72,.14,0,.91,'grit')
SIDE=paint('b9b9b2',.74,.12,0,.96,'apron')
STEADY=paint('71745c',.66,.24,0,.9)
FIELD=paint('515644',.73,.14,0,.87)
CHIP=paint('999881',.58,.42,0,.73)
PATT=paint('979578',.71,.12,0,.94)
SPRING=paint('51514a',.6,.37,0,.91)
WELD=paint('58574e',.51,.51,0,.94,'grit')
CHAR=paint('393e39',.69,.13,0,.96)
BOLT=paint('7a7768',.52,.46,0,.91)
MUD=paint('655744',.89,.02,0,.99,'grit')
GRIME=paint('433b32',.88,.04,0,.94)
ASH=paint('2b2c2a',.81,.06,0,.96)
REDHOT=paint('e1dad0',.76,.18,0,.98,'rusted')
IRON=paint('65625a',.57,.51,0,.91)
STEEL2=paint('9c9b8c',.43,.68,0,.78,'milled')
TRACK=paint('868073',.66,.53,0,.93,'grit')
GRIP=paint('4d493e',.89,.03,0,.99,'shoe')
LUG=paint('57564e',.64,.39,0,.93)
SOFT=paint('4c4941',.84,.01,0,.91)
PADDED=paint('6f6a56',.8,.03,0,.94,'gasket')
WRAP=paint('857553',.84,.02,0,.97,'weave')
TIE=paint('554e3e',.84,.06,0,.95,'weave')
SACK=paint('95845e',.86,.02,0,.93,'fabric')
KIT=paint('777c58',.84,.03,0,.94,'fabric')
FRAME=paint('3b4341',.53,.39,0,.89,'milled')
DIE=paint('454b49',.61,.28,0,.9)
ETCH=paint('cdc8b4',.51,.31,0,.74)
VIEW=paint('d9dedd',.21,.34,.017,.19,'slit')
EYE=paint('e7e7e3',.21,.36,.027,.11,'optic')
ALU=paint('b8b8b2',.44,.61,0,.66)
MARK=paint('edeadf',.57,.16,0,.79)
VENT=WHITE.uv('louver').m(rough=.68,metal=.19,detail=.96)*.89
SCREEN=WHITE.uv('mesh').m(rough=.71,metal=.21,detail=.94)*.78
BULB=paint('e8e4d7',.31,.24,.055,.34,'lamp')
ORANGE=paint('ede1c5',.34,.19,.021,.43,'reflector')
STOP=paint('e4d6c6',.3,.24,.042,.32,'stop')
GLOWGREEN=paint('bbefa3',.44,.08,1.67,.02)
GLOWAMBER=paint('f9a858',.38,.11,1.68,.04)

def facet(poly,n,depth,col,e=.0,back=True,contrast=1.):
    """Convex welded plate. The given polygon is its outside face."""
    p=[V(v) for v in poly];n=V(n).unit()
    c=sum(p,O)/len(p)
    U=n.cross(Z)
    U=U.unit() if U.length()>.01 else X
    Vv=U.cross(n).unit()
    u=[v.dot(U) for v in p];v=[a.dot(Vv) for a in p]
    uv=[((x-min(u))/max(.01,max(u)-min(u)),(max(v)-z)/max(.01,max(v)-min(v))) for x,z in zip(u,v)]
    q=[pt-n*depth for pt in p]
    edge=[(p[(i+1)%len(p)]-u).unit() for i,u in enumerate(p)]
    norm=[]
    for i,a in enumerate(edge):
        b=a.cross(n).unit()
        norm.append(-b if (c-p[i]).dot(b)>0. else b)
    if back:face(q,col*.73,-n,uv)
    if e>0.:
        lip=[v-n*e for v in p]
        inset=[a-(norm[i-1]+norm[i])*(e/max(.22,1.+norm[i].dot(norm[i-1]))) for i,a in enumerate(p)]
        for i,j in run(list(range(len(p)))):
            m=(norm[i]+n).unit()
            quad(inset[i],inset[j],lip[j],lip[i],col*(1.1*contrast),m)
        face(inset,col,n,uv)
    else:
        lip=p;face(p,col,n,uv)
    for i,j in run(list(range(len(p)))):
        quad(lip[i],lip[j],q[j],q[i],col*.87,norm[i])
def skin_box(c,d,col,full,bevel=1.4,omit=()):
    box(c,d,col,bevel if full else 0.,omit=omit)
def hexnut(p,n,r=1.6,col=BOLT,full=True):
    n=V(n);p=V(p)
    if full:
        disk(p+n*.061,n,r*1.21,SPRING,7)
        cylinder(p,p+n*r*.57,r,col,6,cap=False,flat=True)
        stamp(p+n*r*.578,n,r,col*1.12,6)
    else:
        stamp(p,n,r,col,6)
def strap_eyes(c,n,scale=1.):
    n=V(n);c=V(c)
    v=n.cross(X if abs(n.x)<.8 else Y)
    up=v.cross(n).unit()
    bar(c-up*scale*6,c+up*scale*6,5*scale,5*scale,FIELD,up=n)
    torus(c+up*scale*1.3,n,5.1*scale,1.72*scale,STEADY,10,5,ref=up)
def glass_block(p,d,paintwork=MAP,lens=VIEW,full=True):
    x,y,z=d
    with frame(p):
        box(O,d,paintwork,min(d)*.092 if full else 0.)
        box((x*.42,0.,.0),(x*.31,y*.914,z*.826),CHAR)
        panel((x*.579,.0,.0),-Y*y*.846,Z*z*.686,lens,X)
        if full:
            for s in S:box((x*.46,s*y*.466,0.),(x*.36,y*.082,z*.869),paintwork*.91)
            box((x*.506,0.,z*.411),(x*.42,y*.89,z*.136),paintwork*.89)
def bar_light(p,n,r,col,full=True):
    p=V(p);n=V(n).unit()
    if full:
        cylinder(p-n*r*.3,p+n*r*.42,r*1.138,FIELD,12)
        cylinder(p+n*r*.4,p+n*r*.57,r,CHAR,12,.912*r)
    disk(p+n*r*.611,n,r*.882,col,12 if full else 7)
def hit_plate(p,n,r=6.,burn=False):
    """Chipped paint and a crater blister on an exterior panel."""
    n=V(n).unit();p=V(p)
    u=n.orth();v=n.cross(u)
    points=[]
    for i in range(13):
        t=tau*i/13.
        points.append(p+(u*cos(t)+v*sin(t))*r*rnd(.72,1.26))
    for a,b in run(points):
        e=mix(p,a,.59)+n*.372;f=mix(p,b,.59)+n*.372
        u=mix(p,a,.34)+n*.107;v=mix(p,b,.34)+n*.107
        quad(a,b,f,e,(IRON if burn else CHIP)*rnd(.46,1.03),n)
        quad(e,f,v,u,GRIME*rnd(.71,1.18),n)
        face((p,u,v),ASH*.7,n)
def open_mesh(tag,seed=217):
    return begin('Tank'+tag,seed)
def finish(m,samples=22,radius=41.,strength=.5):
    path=save(samples,radius,strength)
    row=check(path)
    if max(row[2:]):print('check',m.name,row,flush=True)
    return path

def pose(yaw=0.,pitch=0.,fire=.0,course=.0,travel=.0,speed=.0,inside=False,low=False,damaged=False):
    exe=WORK/'test_pose'
    source=HERE/'test_pose.cpp'
    if not exe.exists() or any(exe.stat().st_mtime<f.stat().st_mtime for f in (source,*HERE.glob('*.inl'))):
        subprocess.run(['clang++','-std=c++17','-Wall','-Wextra','-Werror','-O2',str(source),'-o',str(exe)],check=True)
    args=(yaw,pitch,fire,course,travel,speed,int(inside),int(low),int(damaged))
    lines=subprocess.check_output([exe,'--tank',*map(str,args)],text=True).splitlines()
    def vecs(data):
        vals=list(map(float,data))
        return [V(*vals[i:i+3]) for i in range(0,len(vals),3)]
    cam,opt,gun,*cols=vecs(lines[0].split())
    items=[]
    for row in lines[1:]:
        name,atlas,*coords=row.split()
        loc,*mat=vecs(coords)
        items.append((name[3:],loc,mat,atlas if atlas!='MotTank' else None))
    return cam,opt,gun,cols,items
