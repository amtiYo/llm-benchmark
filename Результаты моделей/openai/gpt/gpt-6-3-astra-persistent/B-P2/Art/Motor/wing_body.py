"""Airframe, tandem canopy, cowling, underbody systems and field damage."""
from wing_core import *
from wing_foils import wing,store,fin

FUSE=[
 (-598.,3.1,166.,179.),(-589.,8.,159.,186.),(-565.,13.,152.,196.),
 (-512.,19.4,145.,207.),(-443.,26.,134.,210.),(-383.,31.,118.,211.),
 (-316.,36.,109.,214.),(-274.,39.,101.,221.),(-241.,42.,93.,223.),
 (-209.,45.,89.,223.),(-174.,50.,82.,221.),(-138.,53.,80.,217.),
 (-92.,55.,79.,215.),(-44.,57.,77.,216.),(-3.,59.,76.,217.),
 (42.,61.,78.,217.),(95.,60.,81.,216.),(139.,59.,84.,216.),
 (172.,58.,88.,216.),(209.,57.,89.,218.),(238.,56.,92.,219.),
 (272.,55.,98.,218.),(312.,52.,105.,216.),(352.,48.,112.,212.),
 (382.,43.,121.,209.),(397.,39.,128.,207.),(402.,38.,130.,206.)]

# Unlike the keel, the canopy bulges slightly at shoulder height.
ARCH=[
 (-219.,223.1),(-203.,234.),(-182.,258.),(-155.,278.),(-137.,289.),
 (-107.,300.),(-71.,304.),(-47.,303.),(-11.,299.),(9.,297.),(36.,297.),
 (66.,298.),(92.,296.),(116.,292.),(129.,287.),(148.,277.),
 (168.,264.),(184.,250.),(198.,235.),(211.,225.),(225.,219.)]
SILL=52.5
BOW=116.
SEAL=paint('232a2e',.59,.08,.0,.86,'seal')
CAP=paint('757b7c',.48,.29,.0,.86,'grit')
HATCH=paint('5a6c76',.54,.21,.0,.88,'grit')
EXHAUST=paint('887667',.49,.53,.0,.91,'grit')
SLEEVE=paint('645445',.56,.44,.0,.91,'grit')
BURNISH=paint('967959',.47,.62,.0,.85,'grit')

def point(x,angle,offset=.0):
    w,b,t=at(FUSE,x)
    a=spow(sind(angle),.897);c=spow(cosd(angle),.927)
    return V(x,(w+offset)*a,.5*(b+t)+(.5*(t-b)+offset)*c)
def radial(x,angle):
    w,b,t=at(FUSE,x)
    return (point(x,angle)-V(x,0.,.5*(b+t))).unit()
def canopy(x,angle,offset=.0):
    z,=at(ARCH,x)
    sill=point(x,SILL)
    f=sat((z-sill.z-20.)/61.)
    y=spow(sind(angle),.948)*(sill.y+.91+offset+f*4.31*cosd(angle))
    v=sill.z+(z-sill.z+offset)*spow(cosd(angle),.943)
    return V(x,y,v)
def body(full):
    n=48 if full else 16
    profile=FUSE if full else [FUSE[i]for i in (0,2,4,6,9,10,12,16,18,19,21,23,25,26)]
    rows=[];uv=[]
    for x,w,b,t in profile:
        rows.append([point(x,360.*j/n-180.)for j in range(n+1)])
        uv.append([((x+624.)/1038.,j/n) for j in range(n+1)])
    def col(i,j):
        x=.5*(profile[i][0]+profile[i+1][0])
        angle=abs(360.*(j+.5)/n-180.)
        if full and -174.<x<172. and angle<SILL:return None
        return BODY
    patch(rows,uv,col,lambda i,j,p:p-V(p.x,0.,.5*sum(profile[i][2:])),True)
    face(rows[0][:-1],TEAL,-X);face(rows[-1][:-1],EDGE,X)

def decal(x,angle,w,h,key,s=1,mat=MARK,raise_=.56):
    # Both sides read correctly from outboard, even near the tapering tail.
    radius=.5*sum(at(FUSE,x)[:1])+.25*(at(FUSE,x)[2]-at(FUSE,x)[1])
    step=degrees(h/radius)
    rows=[];uv=[]
    for j in range(5):
        a=angle+step*(j/4.-.5)
        rows.append([point(x+w*(i/6.-.5)*s,a,raise_)for i in range(7)])
        uv.append([(i/6.,j/4.)for i in range(7)])
    patch(rows,uv,mat.uv(key),lambda i,j,p:radial(p.x,angle))
def emblem(x,angle,size,s):
    w,b,t=at(FUSE,x)
    radius=.5*w+.25*(t-b)
    step=degrees(size/radius)
    rows=[]
    for r in (.02,.39,.69,1.):
        ring=[]
        for i in range(22):
            a=tau*i/22.
            u=r*cos(a);v=r*sin(a)
            q=point(x+size*u*s,angle+step*v,.51)
            ring.append((q,(.5+.5*u,.5+.5*v)))
        rows.append(ring)
    for a,b in zip(rows,rows[1:]):
        for i,j in run(list(range(22))):
            points=[a[i],b[i],b[j],a[j]]
            ps=[q[0]for q in points]
            n=(ps[1]-ps[0]).cross(ps[3]-ps[0]).unit()
            if n.y<0.:n=-n
            face(ps,MARK.uv('emblem'),n,[q[1] for q in points])
    face([q[0]for q in rows[0]],MARK.uv('emblem'),Y,[q[1]for q in rows[0]])

def canopy_band(x,width,full,mat=HATCH):
    n=31 if full else 13
    rows=[];uv=[]
    profile=[(-.5,-1.7),(-.49,.8),(-.34,1.91),(.34,1.91),(.49,.8),(.5,-1.7)] if full else [(-.5,1.73),(.5,1.73)]
    for i,(side,offset) in enumerate(profile):
        rows.append([canopy(x+width*side,-90.+180.*j/n,offset)for j in range(n+1)])
        uv.append([(i/(len(profile)-1),j/n)for j in range(n+1)])
    patch(rows,uv,mat,lambda i,j,p:p-V(p.x,0.,point(p.x,SILL).z))
    if full:
        pipe([canopy(x-width*.43,-90.+i*180./n,1.5)for i in range(n+1)],.83,SEAL,6)
        pipe([canopy(x+width*.43,-90.+i*180./n,1.5)for i in range(n+1)],.91,EDGE,6)
        pipe([canopy(x,-90.+i*180./n,-.91)for i in range(n+1)],2.14,SEAL,7)
        for i in range(13):
            a=-84.+14*i
            p=canopy(x,a,2.1)
            n=(p-V(p.x,.0,point(p.x,SILL).z)).unit()
            cap(p,n,.79,METAL,False)
def bubble(full):
    n=32 if full else 14
    profile=ARCH if full else [ARCH[i]for i in (0,3,5,7,9,11,13,16,18,20)]
    rows=[];uv=[]
    for x,z in profile:
        rows.append([canopy(x,-90.+180.*j/n)for j in range(n+1)])
        uv.append([((x+219.)/444.,abs(2.*j/n-1.))for j in range(n+1)])
    def color(i,j):
        x=.5*(profile[i][0]+profile[i+1][0])
        a=abs(2.*(j+.5)/n-1.)
        if x<-165. or x>202.:return HATCH*.87
        tone=(.89 if x<0 else 1.)*(1.12-.49*a**1.36)
        return GLASS*tone
    patch(rows,uv,color,lambda i,j,p:p-V(p.x,0.,point(p.x,SILL).z))
    for x,width in ((-162.,12.),(-11.,5.74),(BOW,5.74),(199.,8.3)):
        canopy_band(x,width,full)
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            line=[canopy(x,90.)for x,z in profile[1:-1]]
            pipe(line,4.14,HATCH,8 if full else 5)
            if full:
                pipe([p+V(.0,1.3,3.8)for p in line],1.61,SEAL,7)
                pipe([p+V(.0,2.4,-2.)for p in line],1.14,TEAL,6)
                for x in (-133.,10.,83.,144.):
                    p=canopy(x,90.)
                    box(p,(14.76,9.34,9.52),HATCH,1.46)
                    cylinder(p+V(-8.,3.,1.),p+V(8.,3.,1.),2.36,LIP,9)
                    cap(p+V(.0,5.12,.0),Y,1.13,METAL,False)
                # Lower windshield braces tuck into the instrument coaming.
                pipe([canopy(x,a,1.14)for x,a in ((117.,67.),(151.,71.),
                     (172.,73.),(194.,77.),(207.,83.))],1.46,EDGE,7)
                for x in (-78.,56.):
                    p=canopy(x,90.)
                    bar(p-X*13.+Z*2.,p+X*11.+Z*2.,5.,4.4,EDGE,.74)
                    bar(p-X*11.+V(.0,2.71,2.1),p+X*9.+V(.0,2.71,2.1),1.32,2.11,LIP,.23)

def engine(s,damage):
    # Rear-facing outlet with a burnished, hollow projecting lip. Heat bloom
    # follows the hot side of the fairing painted into the fuselage sheet.
    with frame((.0,49.,.0)):
        shell([(247.,3.2,155.,180.),(273.,10.4,151.,186.),(312.,14.1,150.,187.),
               (344.,9.2,157.,183.),(356.,3.1,161.,177.)],11,TEAL,.87)
    p=V(255.,56.,168.)
    n=V(-1.,.276,.03).unit()
    a=p-n*77.
    lathe(a,n,[(.0,12.3),(14.,14.81),(34.,14.43),(57.,12.98),(69.,13.41),
               (76.,13.8),(77.,13.6),(77.1,11.23),(67.,11.14)],EXHAUST,18,False)
    disk(p-n*9.41,n,11.26,INK,18,ref=Z)
    for t,col in ((26.,SLEEVE),(49.,HOT),(62.,BURNISH),(72.,LIP)):
        r=14.79 if t<34. else 13.72
        cylinder(a+n*t,a+n*(t+2.64),r,col,17,cap=False)
    torus(p,n,12.4,.74,SLEEVE,16,6)
    # Heat shield and cover fasteners.
    for a in (64.,113.):
        pipe([point(x,a,.41)for x in (194.,241.,272.,319.,355.)],.66,LIP,5)
    for x in (200.,222.,250.,280.,318.,345.):
        for a in (69.,107.):cap(point(x,a,.66),radial(x,a),1.06,SPAR,False)
    decal(320.,74.,38.,13.,'vent',s,MARK*.77)
    decal(343.,100.,27.,11.,'power',s)
    decal(215.,114.,23.,9.,'tape',s)
    if damage:
        hit(point(270.,114.,.37),X,Z,Y,7.8)
        hit(point(288.,61.,.41),X,Z,Y,4.31)
SPAR=paint('afb3a8',.48,.35,.0,.79)

def scoop(full):
    profile=[(267.,18.,98.,113.),(295.,26.,94.,126.),(331.,32.,93.,132.),
             (359.,32.6,94.,137.),(378.,31.9,95.,137.),(388.,28.67,99.,134.)]
    shell(profile,17 if full else 9,CLOUD,.68)
    with frame((388.3,.0,116.4)):
        edge=[V(.0,y,z)for y,z in rounded(54.,32.,10.,4)]
        face(edge,SHADE,X)
        pipe(edge,1.27,LIP,6,loop=True)
        if full:
            panel((.18,.0,.0),-Y*44.,Z*25.8,BRAKE*.56,X)
            for s in S:
                bar((.31,23.*s,-11.),(.31,23.*s,11.),1.81,2.31,SHIELD)
            for y in (-7.2,7.2):box((.46,y,.0),(2.21,1.23,28.61),LIP,.27)
    lamp((372.,.0,94.1),-Z,4.87,NAVW*.51,full)
    cylinder((396.,.0,168.),(401.,.0,168.),37.51,EDGE,22 if full else 10)

def dorsal(full,damaged):
    for x,h in ((-284.,23.),(-237.,13.)):
        z=point(x,.0).z
        with frame((x,0.,z)):
            prism([(-9.,-1.6,-4.),(11.,-1.6,-4.),(-7.,-1.6,h),(-16.,-1.6,h)],Y*3.2,TEAL)
            if full:box((.0,.0,.0),(29.,9.,4.),TEAL,1.41)
    lamp((-255.,.0,223.1),Z,4.16,NAVR,full)
    if not full:return
    cylinder((-310.,.0,215.),(-362.,.0,247.),2.56,LIP,8,1.08)
    cylinder((-362.,.0,247.),(-400.,.0,267.),1.08,EDGE,7,.63)
    with frame((-311.,.0,214.)):
        box(O,(29.,13.,7.),TEAL,1.66)
        cap((9.,.0,3.61),Z,1.24,METAL)
    if damaged:
        q=point(-239.,19.,1.43)
        hit(q,X,Y,Z,9.)
        for i in range(4):
            q=point(-237.+i*4.,21.,.0)
            pipe([q,q+V(-11.,4.,8.),q+V(-17.,4.,12.+rnd(-4.,5.)),q+V(-38.,8.,5.)],.62,EDGE,6)

def belly(full):
    # Dark bay surround. Struts and doors move separately on their pivots.
    a=V(110.,.0,81.1);b=V(256.,.0,92.31)
    bar(a,b,37.4,3.62,EDGE,.81 if full else 0.)
    for s in S:
        r=Y*s*17.82
        bar(a+r,b+r,4.,7.,LOW,.81 if full else 0.)
    # Sensor fairing to the rear of the main gear.
    p=V(-143.,.0,70.)
    cylinder(p,p+Z*23.,18.9,TEAL,16 if full else 8)
    sphere(p,V(20.3,20.3,19.),CLOUD,17 if full else 9,9 if full else 5)
    d=V(.862,.0,-.51).unit()
    q=p+d*17.9
    cylinder(q-d*2.7,q+d*2.83,13.41,EDGE,14 if full else 8)
    disk(q+d*2.91,d,11.41,IR,15 if full else 8,ref=Y)
    if full:
        torus(q+d*3.08,d,11.3,.64,LINING,13,5)
        for s in S:cap(p+Y*s*19.73,Y*s,5.61,LIP)
        box((-243.,.0,94.),(63.,12.,8.41),CLOUD,1.3)
        prism([(-218.,-1.81,91.),(-233.,-1.81,91.),(-265.,-1.81,66.),
               (-252.,-1.81,66.)],Y*3.62,LOW)
        bar((-489.,.0,149.),(-559.,.0,144.),4.34,7.2,LIP,.91)
        bar((-559.,.0,144.),(-570.,.0,149.),5.12,6.51,METAL,.99)
        handle((-322.,-8.,108.),(-322.,8.,108.),-Z,7.2,1.73,TEAL)

def side(s,full,damaged):
    emblem(-278.,83.,22.,s)
    decal(-214.,82.,48.,23.,'serial',s,raise_=.91)
    decal(125.,71.,39.,14.,'rescue',s)
    if not full:
        with frame((285.,50.,168.),Z,167.):
            cylinder(-X*16.,X*31.,12.,EXHAUST,9)
            disk(X*31.21,X,9.9,INK,9)
        return
    engine(s,damaged and s<0)
    decal(68.,88.,21.,12.,'warning',s)
    decal(-73.,76.,32.,12.,'rescue',s)
    decal(-127.,73.,19.,10.,'warning',s)
    decal(-169.,103.,27.,11.,'tape',s)
    decal(-372.,88.,32.,13.,'vent',s)
    decal(-347.,67.,29.,8.,'nostep',s)
    decal(156.,87.,34.,12.,'vent',s)
    # Root fairing, short pilot step and two canopy emergency releases.
    with frame((.0,53.,134.)):
        shell([(-178.,6.,-4.,4.),(-134.,15.,-13.,7.),(-77.,19.,-18.,12.),
               (34.,21.,-17.,14.),(105.,17.,-11.,12.),(153.,4.,-3.,3.)],11,TEAL,.77)
    for x in (-112.,43.):
        q=point(x,72.,.81)
        disk(q,Y,4.43,EDGE,12,ref=X)
        disk(q+Y*.23,Y,3.24,TRIM,11,ref=X)
        panel(q+Y*.31,X*4.3,Z*1.41,INK,Y)
    for a in (65.,117.):
        pipe([point(x,a,.31)for x in (-445.,-383.,-319.,-284.,-213.,-176.)],.43,EDGE,5)
    for x in (-375.,-315.,-275.,-199.,-124.,54.,117.,167.):
        for a in (66.,112.):
            p=point(x,a,.64);cap(p,radial(x,a),.78,METAL,False)
    with frame((-181.,53.,112.)):
        handle((-11.,0.,1.2),(11.,0.,1.2),Y,11.3,1.76,LIP,7)
        bar((-14.,11.,1.),(14.,11.,1.),5.,1.41,EDGE,.37)
        bar((-11.,-12.,4.),(-11.,2.,.0),5.24,4.18,LIP)
        bar((11.,-12.,4.),(11.,2.,.0),5.24,4.18,LIP)
    if s<0:
        q=point(367.,71.,.0)
        bar(q,q+V(13.,6.,4.),2.9,2.8,LIP)
        cylinder(q+V(13.,6.,4.),q+V(40.,6.,4.),1.26,METAL,8,.74)
        cylinder(q+V(39.,6.,4.),q+V(46.,6.,4.),.87,CAP,8)
    if damaged:
        for x,a,r in ((-167.,87.,6.7),(-217.,100.,7.1),(-259.,64.,4.2),
                      (126.,116.,5.17),(26.,74.,4.11)):
            if s<0:x+=23.
            q=point(x,a,.47);n=radial(x,a)
            hit(q,X,X.cross(n),n,r)

def damage(m):
    a=np.frombuffer(b''.join(m.v),dtype=DTYPE).copy()
    p=a['p'].astype(float);x,y,z=p.T
    heat=np.maximum.reduce([np.exp(-(((p-c)/r)**2).sum(axis=1)) for c,r in (
        ((-182.,51.,154.),(97.,74.,61.)),((273.,-39.,160.),(113.,72.,43.)),
        ((8.,-332.,149.),(81.,97.,41.)),((-33.,532.,166.),(71.,71.,61.)),
        ((-432.,.0,252.),(91.,91.,53.)))])
    smear=.29*np.sin(.073*y+.049*x+.034*z)+.27*np.cos(.017*x+.227*y-.163*z)
    soot=np.clip((.74+.34*smear)*heat,.0,.89)
    clr=a['c'][:,:3].astype(float)
    a['c'][:,:3]=np.clip(clr*(1.-soot[:,None]*np.array((.93,1.,1.04))),3,255).astype('u1')
    m.v=[z.tobytes()for z in a]
def build(full,damaged=False):
    m=start('Hit' if damaged else '' if full else 'Low',seed=388)
    body(full);bubble(full);scoop(full);dorsal(full,damaged);belly(full)
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            side(s,full,damaged)
            wing(full,s,damaged)
            store(s,False,full)
            store(s,True,full)
    fin(full,damaged)
    if damaged:damage(m)
    correct(m)
    finish(m,22 if full else 11,45.,.43)
if __name__=='__main__':
    build(True);build(True,True);build(False)
