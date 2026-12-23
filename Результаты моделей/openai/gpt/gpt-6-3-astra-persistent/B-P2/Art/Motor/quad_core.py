"""Shared fittings, surface treatments, mesh data and rig inspection for Q7."""
from forge import *
import forge,sys,functools
from fleet import disk,handle
import quad_sheet
from wreck_core import DTYPE,move
from validate import check
import numpy as np
from pathlib import Path
STAGE='--temp' in sys.argv or 'QUAD_STAGE' in os.environ
PRODUCTION=DEST
if STAGE:
    DEST=WORK
    forge.DEST=WORK
STEM=V(42.,.0,116.)
CLUSTER=V(55.,.0,125.5)
PANEL=23.
PEG=V(-6.,39.,34.)
EXHAUST=V(-106.,28.,67.)
SIGNAL=V(103.,31.,78.)
def grip(s):return V(-5.,s*34.,7.)
def bearing(s):
    return tuple(rot(rot(a,X,-s*4.),Z,s*12.)for a in AX)
def pairs(a):return zip(a,a[1:])
def sym(s):return (X,Y*s,Z)
def projection(p,n,s=.0):
    x,y,z=p
    axis=max(range(3),key=lambda i:abs(n[i]))
    if axis==2:a,b=x,y
    elif axis==1:a,b=x,z-57.
    else:a,b=y,z-57.
    return sat(.5+a/247.+s),sat(.51-b/143.)
def spread(p,n):return projection(p,n)
def powder(p,n):return projection(p,n,.017)
def cradle(p,n):
    x,y,z=p
    return sat((x+122.)/249.),sat(.5+y/153.)
def mudmap(p,n):
    x,y,z=p
    return sat(.5+(.63*x-.36*y+.43*z)/178.),sat(.48-(.76*z+.33*x+.29*y-37.)/158.)
SHELL=paint('d5d8cf',.66,.08,.0,.98,'qplate').m(mapping=spread)
GUARD=paint('d1d1bf',.68,.04,.0,.93,'qplate').m(mapping=cradle)
OLIVE=paint('777f59',.56,.19,.0,.97,'qpaint')
PINE=paint('4d5942',.63,.19,.0,.98,'qpaint')
MOSS=paint('535e4a',.67,.17,.0,.98,'qpaint')
FADE=paint('9c9b73',.63,.21,.0,.95,'qpaint')
ARMOR=paint('77816c',.67,.17,.0,.98,'qpaint').m(mapping=powder)
SAND=paint('ad936b',.64,.13,.0,.94,'qpaint')
WHITE0=paint('dad9c8',.59,.18,.0,.91,'qpaint')
TRIM=paint('656764',.67,.08,.0,.96,'qpoly')
FENDER=paint('575a52',.67,.06,.0,.94,'qpoly').m(mapping=powder)
LIGHTTRIM=paint('93978a',.62,.11,.0,.92,'qpoly')
HARD=paint('747670',.68,.09,.0,.96,'qpoly')
DIRT=paint('e1d7bc',.91,.02,.0,1.,'qdirt').m(mapping=mudmap)
SEAT=paint('2b312f',.76,.04,.0,.96,'qseat').m(mapping=cradle)
VINYL=paint('373936',.66,.07,.0,.93,'qseat')
PAD=paint('464740',.75,.04,.0,.97,'qseat')
TWILL=paint('77775a',.83,.03,.0,.97,'qcloth')
CANVAS=paint('6a7055',.86,.02,.0,.96,'qcloth')
WEB=paint('645c43',.79,.03,.0,.94,'qcloth')
SACK=paint('98906a',.83,.04,.0,.91,'qcloth')
STITCH=paint('cdbb8e',.81,.02,.0,.88)
RUBBER=paint('454543',.84,.04,.0,.93,'qpoly')
CASE=paint('363934',.63,.22,.0,.86,'qpipe')
CRANK=paint('6d7268',.54,.41,.0,.88,'qpipe')
IRON=paint('4e5752',.56,.37,.0,.87,'qpipe')
CAGE=paint('323833',.56,.32,.0,.86,'qpipe')
DARK=paint('252a27',.61,.26,.0,.81,'qpipe')
ALU=paint('b9bbb2',.43,.57,.0,.74,'qpipe')
STEEL=paint('989e95',.48,.57,.0,.83,'qpipe')
BRASS=paint('bd9856',.47,.56,.0,.81,'qpipe')
SLIDE=paint('d5d8d1',.27,.81,.0,.41)
HARDWARE=paint('737872',.42,.51,.0,.67)
CLAY=paint('94714a',.86,.02,.0,.97)
RUST=paint('7c4930',.63,.26,.0,.98,'qpaint')
HOT=paint('c9bda5',.73,.26,.0,.98,'qscorch')
CHAR=paint('988d83',.86,.17,.0,.99,'qscorch')
MATT=paint('292d29',.79,.03,.0,.91)
TAR=paint('222420',.86,.01,.0,.88)
HOSE=paint('323735',.72,.08,.0,.81)
BRAID=paint('bbb09a',.68,.21,.0,.88,'qcloth')
CABLE=paint('272c29',.61,.26,.0,.91,'qpipe')
GOLD=paint('d5a246',.51,.18,.0,.89)
SUN=paint('da9c46',.53,.21,.0,.91,'qpaint')
SHOCK=paint('bb6e39',.47,.29,.0,.92,'qpaint')
RESCUE=paint('d96835',.61,.21,.0,.97,'qpaint')
FIRE=paint('b14933',.51,.19,.0,.91,'qpaint')
RIM=paint('737965',.55,.37,.0,.89,'qpaint')
INK=paint('131717',.71,.04,.0,.92)
GREY=paint('494f4a',.61,.28,.0,.91)
MARK=paint('eeebdb',.62,.12,.0,.74)
DIAL=paint('fcfbf2',.31,.16,.27,.12)
LCD=paint('fffbf6',.29,.12,.69,.09)
AMBER=paint('fbbf69',.31,.14,1.36,.1)
GREEN=paint('8bd9a3',.27,.17,.96,.08)
NEEDLE=paint('fa7032',.36,.09,.61,.09)
BULB=paint('fff1d2',.24,.21,1.71,.09,'qfront')
TAIL=paint('ffcfbc',.28,.22,.79,.13,'qrear')
REFLECT=paint('f8ad5b',.28,.21,.58,.21)
STOP=paint('f24329',.31,.18,.68,.18)
BRAKE=paint('c8caba',.42,.69,.0,.73,'qbrake')
def pipe0(points,r,m,n=6,loop=False):
    pipe([V(p)for p in points],r,m,n,loop=loop,caps=not loop)
def strip(a,b,w,n,m):
    a=V(a);b=V(b);n=V(n).unit()
    t=(a-b).cross(n).unit()*(w*.5)
    quad(a+t,b+t,b-t,a-t,m,n)
def cap(c,n,r=.44,m=STEEL,full=True):
    p=V(c);n=V(n).unit()
    if full:
        disk(p+n*.013,n,r*1.41,IRON,9)
        cylinder(p,p+n*r*.69,r,m,6,cap=False,flat=True)
        stamp(p+n*r*.7,n,r,m*1.11,6)
    else:
        disk(p+n*.031,n,r*1.14,DARK,6)
        stamp(p+n*.061,n,r*.87,m,6)
def lamp(c,n,r,m,f):
    p=V(c);n=V(n).unit()
    if f:
        cylinder(p-n*r*.21,p+n*r*.19,r*1.29,DARK,9)
        cylinder(p+n*r*.14,p+n*r*.41,r,TRIM,9)
    disk(p+n*r*.43,n,r,m,10 if f else 6)
def sticker(c,n,w,h,key,m=MARK,off=.064):
    n=V(n).unit()
    u=n.cross(Z)
    if u.length()<.05:u=Y
    u=u.unit();v=u.cross(n)
    label(c,u*w,v*h,key,m,n=n,offset=off)
def badge(c,n,w,h,key,m=MARK,bg=DARK,f=True):
    c=V(c);n=V(n).unit()
    u=n.cross(Z).unit()
    if u.length()<.05:u=Y
    v=u.cross(n)
    with frame(c,axes=(u,n,v)):
        box((0.,.11,0.),(w+.61,.37,h+.51),bg,.17 if f else .0)
        label((0.,.31,0.),X*w,Z*h,key,m,n=Y,offset=.037)
        if f and w>10.:
            for s,t in corners:cap((s*w*.49,.35,t*h*.48),Y,.19,HARDWARE,False)
def polygon(ps,n,m):
    pts=[V(p)for p in ps];n=V(n).unit()
    u=n.cross(Z)
    if u.length()<.1:u=Y
    u=u.unit();v=u.cross(n)
    x,y=zip(*((p.dot(u),p.dot(v))for p in pts))
    lo,hi=min(x),min(y);w=max(x)-lo;h=max(y)-hi
    face(pts,m,n,[((a-lo)/max(w,.0001),1.-(b-hi)/max(h,.0001))for a,b in zip(x,y)])
def shell(poly,n,depth,m,bevel=.0):
    p=[V(v)for v in poly];n=V(n).unit()
    q=[a-n*depth for a in p]
    c=sum(p,O)/len(p)
    side=[]
    for a,b in run(p):
        u=(b-a).cross(n).unit()
        side.append(-u if (c-a).dot(u)>.0 else u)
    polygon(q,-n,m*.66)
    lip=[a-n*bevel for a in p]
    if bevel:
        core=[a-(side[i-1]+side[i])*(bevel/max(.16,1.+side[i-1].dot(side[i])))for i,a in enumerate(p)]
        for i,j in run(list(range(len(p)))):
            quad(core[i],core[j],lip[j],lip[i],m*1.13,(n+side[i]).unit())
        polygon(core,n,m)
    else:polygon(p,n,m)
    for i,j in run(list(range(len(p)))):
        quad(lip[i],lip[j],q[j],q[i],m*.81,side[i])
def ding(c,n,r,bright=ALU):
    p=V(c);n=V(n).unit()
    u=n.orth();v=n.cross(u)
    rings=[p+(u*cosd(t*36.)+v*sind(t*36.))*(r*rnd(.64,1.31))for t in range(10)]
    for a,b in run(rings):
        q=mix(p,a,.56)+n*.16;w=mix(p,b,.56)+n*.16
        quad(a,b,w,q,bright*rnd(.49,1.04),n)
        face([q,w,p+n*.11],INK,n)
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
def start(tag,seed=217):return begin('Quad'+tag,seed)
def finish(m,samples=26,radius=18.,strength=.47):
    rectify(m)
    path=save(samples,radius,strength)
    row=check(path)
    assert not max(row[2:]),(m.name,row)
    return path
def path_for(name):
    return (DEST if name.startswith('MotQuad') else PRODUCTION)/(name+'.bwm')
def load(name):
    data=path_for(name).read_bytes()
    sig,n,nt=struct.unpack_from('<4sII',data)
    assert sig==b'BWM1'
    a=np.frombuffer(data,dtype=DTYPE,offset=12,count=n).copy()
    i=np.frombuffer(data,dtype='<u4',offset=12+n*52,count=nt).copy().reshape(-1,3)
    return a,i
@functools.cache
def controls():
    exe=WORK/'quadcheck';src=HERE/'quad_check.cpp'
    if not exe.exists()or any(f.stat().st_mtime>exe.stat().st_mtime for f in (src,*HERE.glob('*.inl'),HERE.parent/'People/ManPose.inl')):
        subprocess.run(['clang++','-O2','-Wall','-Wextra','-Werror','-std=c++17',str(src),'-o',str(exe)],check=True)
    return exe
def pose(steer=.0,travel=.0,throttle=.0,speed=.0,course=.0,yaw=.0,pitch=.0,inside=False,low=False,
         wheels=(.0,.0,.0,.0),stand=.0,landing=.0,damage=False,rider=False,manlow=False,gear=0):
    args=(steer,travel,throttle,speed,course,yaw,pitch,int(inside),int(low),*wheels,stand,landing,
          int(damage),int(rider),int(manlow),gear)
    rows=subprocess.check_output([controls(),'--pose',*map(str,args)],text=True).splitlines()
    def vecs(data):
        vals=list(map(float,data))
        return [V(*vals[i:i+3])for i in range(0,len(vals),3)]
    cam,x,y,z,hip,chest,head,eye=vecs(rows[0].split())
    items=[]
    for row in rows[1:]:
        name,atlas,*data=row.split()
        loc,a,b,c,k=vecs(data)
        items.append((name,loc,(a,b,c),k,atlas))
    return cam,(x,y,z),items,(hip,chest,head,eye)
def transform(a,loc,axes,scale):
    r=np.asarray(axes)
    a['p']=(a['p']*np.asarray(scale))@r+np.asarray(loc)
    n=(a['n']/np.asarray(scale))@r
    a['n']=n/np.linalg.norm(n,axis=1)[:,None]
def add_model(m,item):
    name,p,r,k,_=item
    a,i=load(name)
    transform(a,p,r,k)
    i+=len(m.v)
    m.v.extend(v.tobytes()for v in a)
    m.i.extend(i.flatten().tolist())

