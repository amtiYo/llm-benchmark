"""Common hard-surface fittings for land, naval and aviation assets."""
from forge import *
OLIVE=paint('676d55',.67,.12,0,.92)
OD=paint('505747',.69,.13,0,.88)
BASE=paint('989c81',.62,.12,0,.88)
DUST=paint('7c6d55',.81,.03,0,.96)
BAG=paint('8a8864',.87,.01,0,1,'cargo')
BAG2=paint('615f4a',.84,.01,0,1,'cargo')
WEB=paint('938a6f',.83,.01,0,.97,'tape')
TIRE=paint('3b3b37',.78,.02,0,.92)
TREAD=paint('4a453f',.78,.01,0,.93)
MOUNT=paint('373c37',.57,.22,0,.86)
CAST=paint('55574e',.61,.39,0,.83)
SIGHT=paint('243438',.23,.38,.03,.24)
LENS=paint('abc4c3',.19,.47,.02,.1,'infra')
LAMP=paint('ffeab9',.22,.31,.52,.08,'lens')
FOG=paint('f89826',.26,.17,.4,.06,'lens')
STOP=paint('da3121',.3,.16,.3,.06,'lens')
BULB=paint('ffe9b7',.3,.11,3.8,.11,'lens')
LABEL=WHITE*.92
def camomap(shift=O):
    def f(p,n):
        x,y,z=p+shift
        return sat((450+x*.91+y*.34)/900),sat((365-z*.76+y*.68)/525)
    return f
def camo(shift=O):
    return BASE.uv('camo').m(mapping=camomap(shift))
def disk(c,n,r,m,steps=16,clock=0,ref=None):
    c=V(c);n=V(n).unit()
    vx=V(ref).unit() if ref is not None else n.orth()
    vy=vx.cross(n)
    uv=[];ps=[]
    for i in range(steps):
        t=i*tau/steps+radians(clock)
        cs=cos(t);ss=sin(t)
        ps.append(c+(vx*cs+vy*ss)*r)
        uv.append((.5+.5*cs,.5-.5*ss))
    face(ps,m,n,uv)
def handle(a,b,n,depth,r,mat=CAST,segments=6):
    a=V(a);b=V(b);n=V(n).unit();dx=(b-a).unit()
    h=min(depth*.33,(b-a).length()*.13)
    pipe([a,a+n*(depth-h),a+n*depth+dx*h,b+n*depth-dx*h,b+n*(depth-h),b],r,mat,segments)
def grille(c,right,up,n,mat=CAST,count=8,depth=1.5,rails=True):
    c=V(c);a=V(right);b=V(up);n=V(n).unit()
    panel(c,a,b,mat.uv('vent'),n)
    for i in range(count):
        q=c+b*((i+.5)/count-.5)+n*depth*.67
        bar(q-a*.48,q+a*.48,b.length()/count*.32,depth,mat*.76,up=n)
    if rails:
        for s in S:
            q=c+a*.49*s+n*depth
            bar(q-b*.5,q+b*.5,max(1.7,a.length()*.031),depth*1.6,mat,up=n)
            q=c+b*.48*s+n*depth
            bar(q-a*.5,q+a*.5,max(1.7,b.length()*.04),depth*1.6,mat,up=n)
def bundle(c,d,mat=BAG,roll=False):
    x,y,z=d
    with frame(c):
        box(O,(x,y,z),mat,min(x,y,z)*.19,edge=1)
        for s in S:
            # Front face is local +Y.
            if not roll:
                box((x*s*.22,y*.48,-z*.05),(x*.4,y*.18,z*.67),mat*.93,min(x*.06,y*.047),edge=1)
                box((x*s*.22,y*.55,z*.16),(x*.41,y*.14,z*.27),mat*1.03,min(x*.06,y*.041),edge=1)
                box((x*s*.22,y*.63,-z*.02),(x*.085,1.5,z*.52),WEB)
                box((x*s*.22,y*.65,z*.035),(x*.1,1.8,z*.093),DARK)
            else:
                bar((x*s*.276,-y*.41,z*.49),(x*s*.276,y*.38,z*.49),x*.083,1.7,WEB)
                box((x*s*.276,y*.49,0),(x*.083,1.8,z*.86),WEB)
                box((x*s*.276,y*.51,0),(x*.11,1.8,z*.19),DARK)
        handle((-x*.15,0,z*.43),(x*.15,0,z*.43),Z,z*.16,.85,BAG*.75,5)
def obs_box(c,d,case=OD,glass=SIGHT,accent=True):
    # Protected optical block facing forward.
    x,y,z=d
    with frame(c):
        box(O,d,case,min(d)*.089)
        box((x*.506,0,0),(x*.13,y*.89,z*.77),BLACK,min(d)*.041)
        panel((x*.578,0,0),-Y*y*.82,Z*z*.64,glass.uv('glass'),X)
        if accent:
            for s in S:
                box((x*.54,s*y*.46,0),(x*.26,y*.08,z*.85),case*.9)
            box((x*.56,0,z*.414),(x*.36,y*.91,z*.1),case*1.04)
def antenna(c,h,angle,mat=OD,axis=Y):
    with frame(c,axis,angle):
        lathe(O,Z,[(0,5),(2,5),(4,3.1),(8,3.1),(9,2.4),(14,2.4),(15,1.1),(17,1.1)],mat,8)
        cylinder((0,0,14),(0,0,h),.88,CABLE,6,r2=.46)
        cylinder((0,0,h-4),(0,0,h),.86,RUBBER,6)
def tie(c,axis=Y,mat=OLIVE,r=5,wire=1.45):
    torus(c,axis,r,wire,mat,11,5)
def round_light(c,n,r,mat=LAMP,case=OD,steps=12):
    n=V(n).unit();c=V(c)
    cylinder(c-n*r*.32,c+n*r*.34,r*1.11,case,steps)
    cylinder(c+n*r*.3,c+n*r*.4,r,RUBBER,steps)
    disk(c+n*r*.44,n,r*.87,mat,steps)
def wheel(detailed=True,small=False):
    # Standard shell is 126 cm tall, 49 cm wide. +Y is the outboard side.
    if not detailed:
        lathe(O,Y,[(-23,48),(-16,62,TREAD),(16,62),(23,51),(23,30)],TIRE,16,False)
        cylinder((0,19,0),(0,23,0),31,OD,13)
        cylinder((0,22,0),(0,26,0),13,CAST,9)
        for i in range(6):
            stamp((23*cos(tau*i/6),23.17,23*sin(tau*i/6)),Y,4.7,MOUNT,6)
        for i in range(16):
            with frame(O,Y,22.5*i):
                box((0,11,61),(11,19,4),TREAD*.87,omit=(-2,-3))
        return
    n=26 if not small else 24
    lathe(O,Y,[(-21,32,TIRE*.82),(-23,46),(-20,54),(-15,59,TREAD*.79),(15,59),(20,54),(22,49)],TIRE,n,False)
    # Molded lettering and reinforcing ribs on a continuous UV disc.
    disk((0,22.16,0),Y,50,paint('4a4844',.74,.01,0,1.,'tire'),n,ref=-X)
    cylinder((0,-21.5,0),(0,-18,0),32,DARK*.8,13)
    lathe(O,Y,[(21.8,34,BLACK),(22.5,34,OD),(23.9,32,OLIVE),(23.9,28,OD),(22.8,27,CAST)],OD,n,True)
    cylinder((0,22.9,0),(0,23.5,0),22,MOUNT,n)
    lathe(O,Y,[(23,17),(25,16),(25,12),(27,11),(27,8)],CAST,13)
    for i in range(10):
        p=V(cos(tau*i/10),0,sin(tau*i/10))
        disk(p*25+Y*23.4,Y,2.7,DARK*.75,7)
        if i%2==0:
            with frame(p*20+Y*23.6,Y,-i*36):
                box(O,(7,2.5,6),OD,omit=(-2,))
        bolt(p*14+Y*25,Y,1.72,STEEL*.81,5)
    cylinder((0,27,0),(0,28,0),6.61,OD,10)
    stamp((0,28.2,0),Y,4.59,STEEL*.68,8)
    # Chevron tread blocks alternate direction along the contact patch.
    for i in range(24):
        for s in S:
            angle=15*(i+.22*s)
            with frame(O,Y,angle):
                a=V(-4.3,.35*s,60.3);b=V(3.9,18.3*s,60.3)
                bar(a,b,8.52,5.2,TREAD*rnd(.86,1.05))
                with frame((4.3,18.73*s,55.7),X,-s*44):
                    box(O,(8.65,7,5.1),TREAD*rnd(.87,1.),omit=(-3,-1))
    pipe([(5,28,2),(15,29,6),(26,26,4)],1.27,RUBBER,6)
    bolt((25,25,4),Y,1.85,BRASS,6)
