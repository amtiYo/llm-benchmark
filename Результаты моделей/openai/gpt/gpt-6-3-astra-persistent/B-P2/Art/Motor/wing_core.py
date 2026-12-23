"""Common hard-surface, curved skin and rig helpers for the Skua T.9."""
from forge import *
from fleet import disk,handle
from wreck_core import DTYPE,move
from validate import check
import numpy as np
import wing_sheet

HUB=V(413.,.0,168.)
RADIUS=142.5
EYE=V(70.,.0,263.)
OPTIC=V(486.,.0,211.)
HUD=V(146.,.0,262.)
PANEL=-18.5
ROOT=V(-69.5,61.,124.)
DIHEDRAL=4.
AIL=ROOT+rot(V(20.,259.,.0),X,DIHEDRAL)
ELEVATOR=V(-512.,.0,190.)
RUDDER=V(-532.,.0,186.)
HINGE=V(-40.,179.,129.8)
NOSE=V(244.,.0,128.)
MAIN_DELTA=V(-16.,8.,-98.3)
NOSE_DELTA=V(-5.,.0,-103.5)
CANNON=V(193.,235.,111.)
POD=V(166.,349.,103.)

SEA=paint('647682',.57,.19,.0,.83)
TOP=paint('707e83',.56,.18,.0,.82,'grit')
CLOUD=paint('9ba6a8',.59,.18,.0,.88,'grit')
TEAL=paint('52636c',.59,.14,.0,.87,'grit')
LOW=paint('b9bdbe',.6,.19,.0,.84,'grit')
LINING=paint('575e5c',.59,.2,.0,.81,'grit')
RING=paint('525c5f',.55,.29,.0,.79)
EDGE=paint('3b494e',.51,.27,.0,.81)
PANEL0=paint('323c3e',.54,.12,.0,.89)
SHIELD=paint('292d30',.69,.06,.0,.89,'seal')
SHADE=paint('1b2225',.71,.03,.0,.87,'grit')
LIP=paint('646f72',.43,.36,.0,.74,'grit')
METAL=paint('a5a9a7',.38,.68,.0,.75,'grit')
MAG=paint('d5d7ca',.51,.29,.0,.79,'grit')
TREAD=paint('333737',.85,.01,.0,.94,'seal')
BAG=paint('414b45',.82,.03,.0,.88,'weave')
PIPE=paint('585551',.44,.44,.0,.84,'grit')
HOT=paint('745442',.61,.39,.0,.91,'grit')
OXIDE=paint('d6d3ce',.78,.24,.0,.96,'char')
INK=paint('101417',.82,.04,.0,.89)
BRAKE=paint('deded9',.61,.23,.0,.89,'brake')
VENT=paint('d4d7d4',.56,.28,.0,.91,'vent')
TRIM=paint('ca8e39',.52,.17,.0,.87,'grit')
STRIPE=paint('cdb988',.54,.13,.0,.86)
BODY=paint('f0f3f5',.56,.17,.0,.91,'keel')
WING=paint('e9eeef',.55,.19,.0,.91,'wing')
UNDER=paint('f2f0eb',.58,.18,.0,.88,'under')
FIN=paint('f1f3eb',.55,.17,.0,.91,'fin')
MARK=paint('efede7',.56,.12,.0,.87)
GLASS=paint('d5dcdf',.13,.53,.018,.12,'glass')
IR=paint('d7dfe4',.21,.43,.031,.18,'lens')
BULB=paint('f5e6ba',.31,.23,.56,.27,'lamp')
NAVR=paint('fa4e32',.3,.14,3.8,.18)
NAVL=paint('52ffae',.3,.14,3.4,.15)
NAVW=paint('f5f1d8',.27,.13,4.1,.12)

def mirror(v,s):return V(v[0],v[1]*s,v[2])
def at(profile,x):
    if x<=profile[0][0]+1e-8:return profile[0][1:]
    for a,b in zip(profile,profile[1:]):
        if x<=b[0]+1e-7:
            t=sat((x-a[0])/(b[0]-a[0]))
            return [mix(u,v,t) for u,v in zip(a[1:],b[1:])]
    return profile[-1][1:]
def spow(t,p):return copysign(abs(t)**p,t)
def square(v):return v.dot(v)
def fold(fn,v):return V(*fn(np.array([v],dtype='d'))[0])
def patch(rows,uv,col,reference,close=False,normal=None):
    """Sampled open grid. Duplicate the first point in a closed row to keep
    an independent UV seam. Carry smooth transverse normals across it."""
    m=len(rows);n=len(rows[0]);ns=[]
    for i,row in enumerate(rows):
        normalrow=[]
        for j,p in enumerate(row):
            ref=reference(i,j,p) if callable(reference) else reference
            if normal is None:
                a=rows[min(m-1,i+1)][j]-rows[max(0,i-1)][j]
                l=n-2 if not j and close else max(j-1,0)
                r=1 if j==n-1 and close else min(j+1,n-1)
                b=row[r]-row[l]
                q=a.cross(b).unit()
                if q.dot(ref)<0:q=-q
                if q.length()<.8:q=V(ref).unit()
            else:q=V(normal(i,j,p)).unit()
            normalrow.append(q)
        ns.append(normalrow)
    for i in range(m-1):
        for j in range(n-1):
            mat=col(i,j) if callable(col) else col
            if not mat:continue
            cycle=((i,j),(i+1,j),(i+1,j+1),(i,j+1))
            p=[rows[a][b] for a,b in cycle]
            u=[uv[a][b] for a,b in cycle]
            q=[ns[a][b] for a,b in cycle]
            face(p,mat,q,u)

def shell(profile,segments,col,p=.92,ends=True):
    # Fast accessory pods and cowlings. Stations are x, beam radius, keel, roof.
    ring=[];coord=[];mid=[]
    for i,(x,w,a,b) in enumerate(profile):
        mid.append(V(x,0.,.5*(a+b)))
        ring.append([mid[-1]+V(0.,w*spow(sin(j*tau/segments),p),
                    .5*(b-a)*spow(cos(j*tau/segments),p))for j in range(segments+1)])
        coord.append([(i/(len(profile)-1),j/segments)for j in range(segments+1)])
    patch(ring,coord,col,lambda i,j,p:p-mid[i],True)
    if ends:
        first=1 if profile[-1][0]>profile[0][0] else -1
        face(ring[0][:-1],col(0,0)if callable(col)else col,-X*first)
        face(ring[-1][:-1],col(len(profile)-2,0)if callable(col)else col,X*first)
def cap(c,n,r,m,full=True):
    n=V(n).unit();c=V(c)
    if full:
        cylinder(c-n*.29,c+n*r*.34,r*1.12,EDGE,8)
        cylinder(c+n*r*.26,c+n*r*.63,r,m,7,flat=True)
    else:stamp(c,n,r,m,6)
def lamp(c,n,r,m,full=True):
    c=V(c);n=V(n).unit()
    if full:
        cylinder(c-n*.94*r,c+n*r*.31,r*1.21,TEAL,12,bv=r*.23)
        cylinder(c+n*r*.3,c+n*r*.47,r*1.02,EDGE,12)
        disk(c+n*r*.49,n,r*.93,m,12)
    else:disk(c,n,r,m,7)
def hit(c,up,right,n,size,full=True):
    # Surface-only chipped crater on an exterior panel.
    p=V(c);n=V(n).unit();u=V(up).unit();v=V(right).unit()
    pts=[p+size*rnd(.72,1.27)*(u*cos(tau*i/11.)+v*sin(tau*i/11.)) for i in range(11)]
    for i,(a,b) in enumerate(run(pts)):
        e=mix(p,a,.56)+n*.73;f=mix(p,b,.56)+n*.73
        quad(a,b,f,e,(METAL if i%3==0 else HOT)*rnd(.65,1.22),n)
        face([p+n*.42,e,f],INK,n)
        if full and i%3==1:
            q=mix(e,f,.43)+n*size*rnd(.31,.91)
            norm=(q-e).cross(f-e).unit()
            face([e,f,q],HOT,norm);face([q,f,e],OXIDE,-norm)
def start(tag,seed=218):
    return begin('Wing'+tag,seed)
def finish(m,samples=20,radius=36.,strength=.47):
    path=save(samples,radius,strength)
    row=check(path)
    if max(row[2:]):print('check',m.name,row,flush=True)
    return path
def correct(m):
    # Large bends can fold normals across the original triangulation.
    a=np.frombuffer(b''.join(m.v),dtype=DTYPE)
    i=np.asarray(m.i,dtype='u4').reshape(-1,3)
    p=a['p'][i].astype('d')
    fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    flip=(fn*a['n'][i].mean(axis=1)).sum(axis=1)>0.
    i[flip]=i[flip,::-1]
    i=i[np.linalg.norm(fn,axis=1)>1.e-7]
    used,inv=np.unique(i,return_inverse=True)
    m.v=[z.tobytes()for z in a[used]];m.i=inv.astype('u4').reshape(-1).tolist();m.unique={}

def pose(turn=0.,lift=0.,throttle=.0,course=.0,bank=.0,travel=.0,speed=.0,rotor=.0,
         inside=False,low=False,gear=1.,flaps=.0,rudder=.0,damaged=False,pitch=.0,altitude=.0,power=-1.):
    exe=WORK/'test_pose'
    source=HERE/'test_pose.cpp'
    if not exe.exists() or any(exe.stat().st_mtime<f.stat().st_mtime for f in (source,*HERE.glob('*.inl'))):
        subprocess.run(['clang++','-std=c++17','-Wall','-Wextra','-Werror','-O2',str(source),'-o',str(exe)],check=True)
    args=(turn,lift,throttle,course,bank,travel,speed,rotor,int(inside),int(low),gear,flaps,
          rudder,int(damaged),pitch,altitude,power)
    lines=subprocess.check_output([exe,'--wing',*map(str,args)],text=True).splitlines()
    def vecs(data):
        vals=list(map(float,data))
        return [V(*vals[i:i+3]) for i in range(0,len(vals),3)]
    cam,opt,gun,*cols=vecs(lines[0].split())
    items=[]
    for row in lines[1:]:
        name,atlas,*coords=row.split()
        loc,*mat=vecs(coords)
        items.append((name[3:],loc,mat,atlas if atlas!='MotWing' else None))
    return cam,opt,gun,cols,items
