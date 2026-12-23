"""Shared marine finishes, structure and camera helpers for the Lucerna 13."""
import forge
from forge import *
from fleet import disk,handle
import jet_sheet
from wreck_core import DTYPE,move
from validate import check
import numpy as np
from pathlib import Path
import sys
PRODUCTION=DEST
STAGE='--temp' in sys.argv or 'JET_STAGE' in os.environ
if STAGE:
    DEST=WORK
    forge.DEST=WORK
STERN=-595.
STEM=627.
BOW=665.
EYE=V(-131.,-46.,261.)
HUB=V(-74.,-46.,223.)
LEVER=V(-84.,-9.,196.)
TURRET=V(353.,0.,119.)
AXIS=V(18.,0.,95.)
RADAR=V(-208.,0.,468.)
DECK=107.
CAB=330.
def jet(s):return V(-595.,s*84.,-4.)
def nav(s):return V(77.,s*174.,322.)
def screen(i):return V(-40. if i else -33.,-46.+41.*i,219.)
def station_axes(i):return tuple(rot(rot(v,Y,19.),Z,i*19.)for v in AX)
def mirror(p,s):return V(p[0],p[1]*s,p[2])
def household(p,n):
    x,y,z=p
    if abs(n.y)>.54:return sat((x+385.)/538.),sat((338.-z)/239.)
    if abs(n.z)>.54:return sat((x+385.)/538.),sat((184.+y)/368.)
    return sat((y+181.)/362.),sat((338.-z)/239.)
def deckmap(p,n):
    x,y,z=p
    return sat(.5+(.7*y-.29*x)/721.),sat(.54-(x+.41*y)/1481.)
def plate_map(p,n):
    x,y,z=p
    a=x*.78-y*.64
    b=z*.88-y*.62
    return sat(.5+a/334.),sat(.56-b/342.)

# Blue-grey hull, pale crown and reserve identification in faded gold.
PLATE=paint('f3f4f0',.57,.23,0,.92,'jhull')
HOUSE=paint('f3f3f2',.56,.24,0,.91,'jhouse').m(mapping=household)
HELM=paint('707e83',.57,.24,0,.93,'jarmor')
GLOOM=paint('52636b',.59,.23,0,.94,'jarmor')
LEAD=paint('869493',.56,.25,0,.93,'jarmor')
CROWN=paint('a1a8a4',.59,.19,0,.94,'jarmor')
LIP=paint('b9bbb3',.57,.24,0,.88,'jarmor')
LOW=paint('414b51',.63,.19,0,.93,'jarmor')
MOUNT=paint('7c898c',.59,.23,0,.94,'jarmor').m(mapping=plate_map)
METAL=paint('b4b6b0',.44,.63,0,.87,'jpipe')
ALU=paint('c8cdc6',.38,.67,0,.81,'jpipe')
CABLE=paint('475357',.56,.35,0,.86,'jpipe')
BURNISH=paint('6a6964',.61,.39,0,.9,'jpipe')
NUT=paint('8a9394',.42,.51,0,.83)
DARK=paint('293439',.57,.26,0,.91)
DIE=paint('424d54',.51,.34,0,.88)
IRON=paint('475458',.53,.39,0,.96)
CHALK0=paint('d5d5c7',.56,.23,0,.87)
SPRING=paint('707779',.52,.41,0,.78)
TRIM=paint('313c40',.69,.13,0,.92)
GREY=paint('717c7c',.69,.14,0,.93)
PALE=paint('c2c7bf',.63,.25,0,.84)
MATT=paint('292d30',.86,.02,0,.95,'jseal')
TAR=paint('41464a',.78,.05,0,.91,'jseal')
RUB=paint('191d20',.84,.01,0,.98,'jseal')
HOSE=paint('333a3e',.77,.04,0,.92)
INK=paint('12181c',.73,.02,0,.89)
PAD=paint('41474b',.8,.03,0,.91,'jchair')
TWILL=paint('474e47',.8,.01,0,.97,'jchair')
CANVAS=paint('7e7b5c',.81,.02,0,.94,'jchair')
WEB=paint('7a704f',.78,.03,0,.97,'jweb')
ROPE=paint('a5a194',.88,.01,0,.92,'jweb')
SUN=paint('bd8b52',.57,.18,0,.9,'jarmor')
GOLD=paint('daaa5e',.51,.16,0,.91)
RESCUE=paint('dc6232',.63,.09,0,.89,'jarmor')
FIRE=paint('b04536',.61,.17,0,.91)
GRIP=paint('859491',.71,.21,0,.97,'jgrip')
NONSKID=paint('9fa7a9',.71,.22,0,.96,'jdecks').m(mapping=deckmap)
DECK0=paint('8e989b',.68,.22,0,.93,'jdecks')
GLASS=paint('dce1e0',.16,.45,.014,.15,'jglass')
LENS=paint('d7dede',.18,.43,.031,.13,'jlens')
VENT=paint('e1e2dd',.63,.33,0,.91,'jvent')
MESH=paint('e0ddd7',.68,.25,0,.94,'jsieve')
SCORCH=paint('dcdad4',.78,.23,0,.97,'jscorch')
CHIP=paint('8e8175',.62,.37,0,.93)
BROWN=paint('805840',.68,.23,0,.89,'jarmor')
LAMP=paint('faf3de',.27,.28,1.87,.14,'jlamp')
BULB=paint('ffe7c1',.31,.24,3.8,.11,'jlamp')
PORT=paint('fb3d2c',.22,.19,3.7,.15)
STBD=paint('50fdae',.22,.24,3.4,.15)
BEACON=paint('fff1da',.29,.19,4.14,.11)
FLARE=paint('f9d199',.26,.21,1.93,.16,'jflare')
MARK=WHITE.m(detail=.78,rough=.59,metal=.12)*.94
LCD=WHITE.m(detail=.12,rough=.32,metal=.18,glow=.62)*.91
DIODES=WHITE.m(detail=.14,rough=.32,metal=.24,glow=1.04)*.93
ICONS=paint('bee8e0',.36,.16,1.13,.14)
ORANGE=paint('ffc578',.33,.16,1.31,.13)
VERDE=paint('8cdda6',.33,.13,1.61,.12)
def cap(c,n,r=1.29,m=NUT,full=True):
    p=V(c);n=V(n)
    if full:
        disk(p+n*.071,n,r*1.29,DIE,8)
        cylinder(p,p+n*r*.57,r,m,6,cap=False,flat=True)
        stamp(p+n*r*.58,n,r,m*1.1,6)
    else:stamp(p+n*.11,n,r,m,6)
def lamp(c,n,r,m,full=True,clock=O):
    p=V(c);n=V(n).unit()
    if full:
        cylinder(p-n*r*.65,p+n*r*.21,r*1.24,TRIM,11,bv=.78)
        cylinder(p+n*r*.19,p+n*r*.41,r*1.05,RUB,11)
        disk(p+n*r*.425,n,r*.93,m,11)
    else:disk(p+n*r*.44,n,r,m,7)
def decal(c,n,w,h,key,m=MARK,off=.18):
    p=V(c);n=V(n).unit();u=n.cross(Z)
    if u.length()<.1:u=Y
    u=u.unit()
    v=u.cross(n)
    label(p,u*w,v*h,key,m,n=n,offset=off)
def plate(c,n,w,h,key,m=MARK,bg=DIE,bv=.7,full=True):
    p=V(c);n=V(n).unit();u=n.cross(Z).unit()
    if u.length()<.1:u=Y
    v=u.cross(n)
    with frame(p,axes=(u,n,v)):
        box((0.,.61,0.),(w+2.,1.62,h+2.),bg,bv if full else .0)
        label((0.,1.48,0.),X*w,Z*h,key,m,n=Y)
        if full and w>40:
            for a,b in corners:cap((a*(w*.5-1.6),1.58,b*(h*.5-1.4)),Y,.63,METAL,False)
def stripe(a,b,width,n,m):
    a=V(a);b=V(b);n=V(n).unit()
    u=(b-a).cross(n).unit()*width*.5
    quad(a-u,b-u,b+u,a+u,m,n)
def edge(path,r,m,n=6,loop=False):
    pipe([V(p)for p in path],r,m,n,loop=loop,caps=not loop)
def panel_face(points,n,m):
    # Project decal axes from the face normal so that both sides stay upright.
    n=V(n).unit();u=n.cross(Z)
    if u.length()<.05:u=Y
    u=u.unit();v=u.cross(n)
    pts=[V(p)for p in points]
    xy=[(p.dot(u),p.dot(v))for p in pts]
    a,b=zip(*xy);l=min(a);r=max(a);d=min(b);t=max(b)
    face(pts,m,n,[((x-l)/max(.001,r-l),(t-y)/max(.001,t-d))for x,y in xy])
def facet(points,n,depth,m,bevel=.0,back=True):
    p=[V(v)for v in points];n=V(n).unit()
    q=[a-n*depth for a in p]
    c=sum(p,O)/len(p)
    side=[]
    for a,b in run(p):
        u=(b-a).cross(n).unit()
        side.append(-u if (c-a).dot(u)>.0 else u)
    if back:panel_face(q,-n,m*.77)
    lip=[a-n*bevel for a in p]
    if bevel:
        core=[a-(side[i-1]+side[i])*(bevel/max(.16,1.+side[i-1].dot(side[i])))for i,a in enumerate(p)]
        for i,j in run(list(range(len(p)))):
            quad(core[i],core[j],lip[j],lip[i],m*1.14,(n+side[i]).unit())
        panel_face(core,n,m)
    else:panel_face(p,n,m)
    for i,j in run(list(range(len(p)))):
        quad(lip[i],lip[j],q[j],q[i],m*.87,side[i])
def vent(c,n,w,h,full=True,key=VENT):
    p=V(c);n=V(n).unit();u=n.cross(Z)
    if u.length()<.1:u=Y
    u=u.unit();v=u.cross(n)
    with frame(p,axes=(u,n,v)):
        box((0.,1.35,0.),(w+4.,3.1,h+4.),DIE,1.37 if full else .0)
        panel((0.,3.07,0.),X*w,Z*h,key,Y)
        if full:
            for s in S:bar((s*w*.49,3.51,-h*.5),(s*w*.49,3.51,h*.5),2.1,3.2,HELM)
            for x in (-w*.27,w*.27):bar((x,3.19,-h*.5),(x,3.19,h*.5),2.3,1.94,GREY)
            for a,b in corners:cap((a*w*.49,5.,b*h*.43),Y,.88,SPRING,False)
def crater(c,n,r=8.,deep=False):
    c=V(c);n=V(n).unit();u=n.orth();v=n.cross(u)
    points=[c+(u*cosd(30.*j)+v*sind(30.*j))*(r*rnd(.73,1.22))for j in range(12)]
    for i,(a,b)in enumerate(run(points)):
        q=mix(c,a,.56)+n*.73;w=mix(c,b,.56)+n*.73
        quad(a,b,w,q,CHIP*rnd(.64,1.19),n)
        face([q,w,c+n*.36],INK,n)
        if deep and i%3==1:
            t=mix(q,w,.56)+n*rnd(.31,1.21)*r
            face((q,w,t),SCORCH);face((w,q,t),BROWN)
def start(tag,seed=241):return begin('Jet'+tag,seed)
def correct(m):
    # Resolve any folded cap triangles after a curved patch or damage warp.
    a=np.frombuffer(b''.join(m.v),dtype=DTYPE)
    i=np.asarray(m.i,dtype='u4').reshape(-1,3)
    p=a['p'][i].astype('d')
    fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    flip=(fn*a['n'][i].mean(axis=1)).sum(axis=1)>0.
    i[flip]=i[flip,::-1]
    i=i[np.linalg.norm(fn,axis=1)>1.e-7]
    used,inv=np.unique(i,return_inverse=True)
    m.v=[z.tobytes()for z in a[used]];m.i=inv.astype('u4').reshape(-1).tolist();m.unique={}
def finish(m,samples=20,radius=36.,strength=.49):
    correct(m)
    path=save(samples,radius,strength)
    row=check(path)
    assert not max(row[2:]),(m.name,row)
    return path
def pose(yaw=.0,pitch=.0,fire=.0,course=.0,speed=.0,steer=.0,throttle=.0,rotor=.0,
         inside=False,low=False,damaged=False):
    src=HERE/'test_pose.cpp';exe=WORK/'test_pose'
    if not exe.exists()or any(f.stat().st_mtime>exe.stat().st_mtime for f in (src,*HERE.glob('*.inl'))):
        subprocess.run(['clang++','-O2','-Wall','-Wextra','-Werror','-std=c++17',str(src),'-o',str(exe)],check=True)
    args=(yaw,pitch,fire,course,speed,steer,throttle,rotor,int(inside),int(low),int(damaged))
    rows=subprocess.check_output([exe,'--jet',*map(str,args)],text=True).splitlines()
    def vecs(data):
        vals=list(map(float,data))
        return [V(*vals[i:i+3])for i in range(0,len(vals),3)]
    cam,opt,gun,x,y,z,aux=vecs(rows[0].split()[:-1])
    auto=int(rows[0].split()[-1])
    items=[]
    for row in rows[1:]:
        name,atlas,*data=row.split()
        loc,*mat=vecs(data)
        items.append((name[3:],loc,mat,atlas if atlas!='MotJet' else None))
    return cam,opt,gun,(x,y,z),items,aux,auto
