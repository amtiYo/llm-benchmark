"""Front carrier with coiled recovery rope, rear field kit and rack hardware."""
from quad_core import *
RACK=paint('383f37',.56,.36,.0,.87,'qpipe')
BRONZE=paint('9a885a',.67,.22,.0,.86,'qpaint')
LINE=paint('a27949',.77,.04,.0,.94,'qcloth')
LOOP=paint('9f6439',.71,.12,.0,.94,'qcloth')
CRATE=paint('646953',.67,.09,.0,.94,'qpaint')
def belt(pts,width,thick,axis,m=WEB,edged=True):
    path=[V(v)for v in pts];left=V(axis).unit()
    tangent=[(path[min(k+1,len(path)-1)]-path[max(k-1,0)]).unit()for k in range(len(path))]
    side=[(left-u*left.dot(u)).unit()for u in tangent]
    rise=[t.cross(l).unit()for t,l in zip(tangent,side)]
    steps=[]
    for p,s,n in zip(path,side,rise):
        row=[p+s*(j*width*.5)+n*(k*thick*.5) for j,k in ((-1,-1),(1,-1),(1,1),(-1,1))]
        steps.append(row)
    skin(steps,lambda i,j:m*(.69 if j in (1,3)else 1.),False)
    if edged:
        for i in (0,2):
            for j in S:
                for a,b in pairs(steps):
                    p=mix(a[i],a[i+1],.5+j*.39)
                    q=mix(b[i],b[i+1],.5+j*.39)
                    u=(a[i+1]-a[i]).unit()*.051
                    n=(q-p).cross(u).unit()
                    for k in S:
                        d=n*(k*.064)
                        quad(p+d-u,p+d+u,q+d+u,q+d-u,STITCH*.77,n*k)
def keeper(c,n,w=3.1,light=False):
    p=V(c);n=V(n).unit()
    v=n.cross(Y)
    with frame(p,axes=(Y,v,n)):
        box((.0,.0,.0),(w+1.11,4.14,.91),HARD if light else DARK,.31)
        box((.0,.0,.44),(w-.36,4.34,.66),WEB,.17)
        for t in S:bar((-w*.54,t*1.41,.84),(w*.54,t*1.41,.84),.67,.69,STEEL if light else CASE)
        bar((.0,-.83,.77),(.0,.71,.77),w-.51,.51,IRON if light else TRIM)
def rack(front,f):
    # The carriers stand proud of the body and are rubber mounted at all
    # four corners. Open side loops form a grab rail and tie-down anchors.
    x0=68. if front else 58.
    x1=105. if front else 108.
    y=48. if front else 52.
    z=97. if front else 99.
    if not f:
        for x in (x0,x1):bar((x,-y,z),(x,y,z),3.7,3.7,RACK)
        for s in S:
            for x in (x0+6.,x1-8.):bar((x,s*(y-11.),z),(x-2.,s*(y-14.),z-16.),4.41,4.41,IRON)
            for k in (7.,y-13.,y):bar((x0,s*k,z),(x1,s*k,z),4.,3.7,RACK)
        return
    with frame((.0,.0,z)):
        corner=[(x0+2.,y-2.),(x0+5.,y),(x1-6.,y),(x1-2.,y-3.1),(x1,y-9.)]
        pts=[(x0,.0,.0),(x0,y-6.,.0)]
        pts.extend((x,k,.0)for x,k in corner)
        pts.extend((x,-k,.0)for x,k in reversed(corner))
        pts.append((x0,-y+6.,.0))
        pipe0(pts,1.43,RACK,8,True)
        for s in S:
            with frame(axes=sym(s)):
                rail=[(x0+4.,y-1.,-.3),(x0+8.,y+.31,4.71),(x0+13.,y+.31,6.31),
                      (x1-7.,y+.31,6.31),(x1-5.,y+.31,4.21),(x1-3.,y-1.,.0)]
                pipe0(rail,1.24,RACK,7)
                for x in (x0+6.,x1-8.):
                    p=V(x,y-11.,-.0)
                    d=V(x-2.,y-14.,-16.)
                    cylinder(p,d,2.1,IRON,9,2.43)
                    box(p-Z*1.41,(6.3,9.3,2.1),TRIM,.56)
                    bar(p,p+Y*11.,3.47,1.77,CRANK,.46)
                    cap(p+Z*1.03,Z,.76,STEEL)
                for k in (6.2,21.,34.):
                    cylinder((x0,k,.0),(x1,k,.0),1.31,RACK,7)
                for x in (x0,x1):
                    for k in (9.,26.):
                        p=V(x,k,.0)
                        cylinder(p-Y*1.41,p+Y*1.41,1.66,CRANK,7)
                        cap(p+Z*1.54,Z,.36,ALU,False)
        for u in (.14,.33,.51,.77,.89):
            x=x0+(x1-x0)*u
            bar((x,-y+2.,-1.11),(x,y-2.,-1.11),3.7,1.41,RACK,.41)
        box((x1,.0,-3.11),(1.21,17.33,6.41),TRIM,.47)
        badge((x1+.64,.0,-3.17),X,8.43,5.63,'qrack',MARK,DARK,False)
        for s in S:cap((x1+.71,s*6.41,-3.17),X,.54,ALU)
def front_kit(f,hit):
    rack(True,f)
    if not f:
        box((87.,3.,101.6),(22.,59.,8.),LINE,3.41)
        box((84.,-35.,102.),(19.,14.,8.),CANVAS)
        for y in (-9.,15.):box((87.,y,102.),(23.,4.,8.7),WEB)
        return
    with frame((86.,3.,98.4),Z,4.):
        # Four loops of synthetic tow line secured by straps. Stagger the
        # coils slightly to keep a hand-wound feel around the clevis.
        for k in range(5):
            n=24
            pts=[]
            for j in range(n):
                a=(j+.21*k)*360./n
                p=V((7.51+k*.63)*sind(a),(25.31+k*1.16)*cosd(a),1.1+k*1.34)
                pts.append(p+V(rnd(-.36,.41),rnd(-.61,.71),rnd(-.33,.33)))
            pipe0(pts,1.07,LINE*rnd(.79,1.11) if not hit else WEB*.87,7,True)
        for s in S:
            with frame(axes=sym(s)):
                belt([(-11.,12.,-2.67),(-10.7,12.,1.),(-10.7,12.,6.1),(-8.1,12.,7.83),
                      (7.7,12.,7.84),(10.53,12.,6.41),(10.7,12.,1.),(11.,12.,-2.53)],
                     3.74,.61,Y,WEB)
                keeper((.0,12.,8.37),Z,3.8,True)
        # Thimble and forged lifting hook.
        pipe0([(3.,29.,6.1),(-3.,29.,7.9),(-7.,24.,8.19),(-6.,21.,8.41),
               (-2.31,18.,8.41),(1.37,19.,8.41),(2.31,22.,8.31),(-2.,26.,7.73)],1.13,LINE,8)
        with frame((-1.37,19.,8.51),Z,17.):
            ring(O,Z,2.44,1.16,1.43,BRASS,11)
            pipe0([(.0,-1.,.0),(-2.,-2.,.0),(-3.,-4.,.0),(-1.61,-6.11,.0),
                   (.47,-6.31,.0),(2.3,-4.73,.0),(2.66,-3.91,.0)],1.24,SUN,7)
            bar((2.3,-4.11,.0),(1.11,-.74,.0),.67,.77,STEEL)
    # Anchor strap hooks a small tool roll on the left end.
    with frame((84.,-35.,102.),Y,1.5):
        knots=[V(9.*cosd(k*22.5),.0,4.1*sind(k*22.5))for k in range(16)]
        traces=[]
        for y,s in ((-8.,.61),(-7.3,.96),(-5.3,1.),(-3.7,.91),(-1.,1.04),(3.1,1.03),(6.1,.93),(7.,.71)):
            traces.append([V(u.x*s,y,u.z*s)for u in knots])
        skin(traces,CANVAS)
        for i in (-7.3,6.41):
            pipe0([p+Y*i for p in knots],.26,WEB,5,True)
        belt([(-10.,-3.1,-4.),(-10.,-3.1,1.71),(-8.,-3.1,3.23),(-3.,-3.1,4.36),
              (3.,-3.1,4.31),(9.41,-3.1,1.61),(10.,-3.1,-3.81)],2.73,.47,Y,RACK)
        keeper((.0,-3.1,4.87),Z,2.91)
def bag(f,damaged):
    # A loaded ripstop duffel. The end panels are drawn in at their seam,
    # and the shell draws tight where the two straps press into it.
    if not f:
        box(O,(33.,46.,22.),CANVAS,4.43)
        for y in (-12.,12.):box((.0,y,.0),(34.41,3.91,22.71),WEB*.77)
        return
    stations=[(-25.73,.72),(-24.6,.91),(-22.1,1.01),(-16.6,1.02),(-13.1,.92),
              (-10.9,.94),(-8.41,1.01),(-3.71,1.04),(2.,1.01),(7.,1.04),(10.9,.91),
              (13.1,.93),(15.51,1.03),(19.,1.01),(22.,.91),(23.43,.74)]
    section=rounded(32.,21.23,5.61,4)
    q=[]
    for j,(y,r)in enumerate(stations):
        trace=[]
        for k,(x,z) in enumerate(section):
            fold=sin(y*1.03+k*1.13)+.6*cos(y*.36-k*3.47)
            p=V(x*(r+.026*fold),y+rnd(-.37,.37),z*(r+.041*fold))
            if damaged:
                p-=Z*(max(.0,p.z+11.)*(.23+.14*sind(y*6.)))
            trace.append(p)
        q.append(trace)
    material=(CANVAS if not damaged else WEB*.73).m(mapping=lambda p,n:(sat(.5+(p.y+23.)/62.),sat(.5-(p.z-111.)/34.)))
    skin(q,material,smooth=True)
    for i in (1,-2):
        pipe0([p for p in q[i]],.31,WEB,6,True)
        ring0=[p-Y*(.7 if i==1 else -.71)for p in q[i]]
        pipe0(ring0,.137,STITCH*.74,5,True)
    with frame((.0,-25.1,.0),Z,2.):
        box((.0,-.26,.0),(21.1,3.91,12.41),WEB,1.56)
        box((.0,-1.69,.13),(19.7,2.13,11.63),SACK,.97)
        badge((.0,-2.81,.0),-Y,13.41,6.74,'qpatch',MARK,CANVAS,False)
        for s in S:
            cap((s*8.14,-2.79,2.51),-Y,.37,BRASS,False)
            pipe0([(s*8.,-1.31,5.),(s*9.1,-2.,6.13),(s*9.1,-3.1,3.17)],.24,DARK,5)
    # Webbing at the top forms the zip placket and a pair of collapsed handles.
    with frame((.0,.0,-4.7 if damaged else .0)):
        belt([(.0,y,11.41*r)for y,r in stations],3.71,.44,X,WEB)
        for s in S:
            pipe0([(s*.44,y,11.71*r)for y,r in stations],.31,DARK,6)
            path=[V(5.3*s,-13.,10.4),V(5.3*s,-7.3,12.1),V(1.11*s,-3.,12.41),V(1.11*s,4.61,12.41),V(5.31*s,8.1,12.1),V(5.31*s,13.,10.4)]
            pipe0(path,.91,TWILL,7)
        bar((.0,-4.,12.7),(.0,4.1,12.66),4.17,1.83,RACK,.76)
        for y in (-12.,12.):
            pull=[(-18.7,y,-13.1),(-17.1,y,4.17),(-15.7,y,8.41),(-10.51,y,10.36),
                  (-1.,y,10.93),(11.,y,10.31),(14.6,y,9.1),(17.,y,4.1),(18.1,y,-13.)]
            belt(pull,3.91,.66,Y,WEB*.77)
            keeper((-7.3,y,11.09),Z,3.91,True)
        belt([(-15.83,-7.,6.31),(-16.8,-7.,7.7),(-16.71,7.,7.3),(-16.37,8.,6.3)],1.43,.39,X,TWILL,False)
    box((-15.73,.0,-.11),(3.71,17.3,11.6),WEB,1.44)
    box((-17.2,.0,-.11),(1.86,16.3,10.87),SACK,.73)
    box((-18.16,.0,2.36),(.97,17.2,5.31),TWILL,.36)
    for s in S:
        box((-18.87,s*5.31,.0),(.71,2.11,7.11),WEB,.24)
        keeper((-19.31,s*5.31,-.23),-X,1.98)
    if damaged:
        for y in (-18.,-3.,7.):ding((-18.19,y,3.),-X,1.42,HOT)
def case(f,damaged):
    # O-ring sealed composite case with molded corner ribs, two latches,
    # an inset folding handle and a ratchet strap.
    m=CRATE if not damaged else paint('5b4f3e',.77,.13,.0,.91,'qpaint')
    box((.0,.0,-1.31),(35.41,37.31,15.41),m,2.31 if f else .0)
    box((.0,.0,6.67),(36.13,37.71,4.71),m,1.03 if f else .0)
    if not f:return
    box((.0,.0,4.17),(36.41,38.17,1.11),DARK,.43)
    box((.0,.0,9.13),(28.41,32.33,1.16),MOSS,.41)
    for s in S:
        with frame(axes=sym(s)):
            bar((-17.,16.71,9.43),(17.,16.71,9.43),3.13,1.71,m,.54)
            bar((16.6,.0,9.43),(16.6,15.71,9.43),2.73,1.71,m,.54)
            bar((-16.6,.0,9.43),(-16.6,15.71,9.43),2.73,1.71,m,.54)
            for x in (-12.3,10.47):
                box((x,18.43,.3),(4.13,1.51,14.61),m,.71)
            for x in (-6.36,6.36):bar((x,.0,9.67),(x,16.,9.67),2.91,1.37,m,.34)
            with frame((-18.1,s*1.+12.66,.0)):
                box(O,(2.11,5.1,12.31),IRON,.74)
                box((-1.19,.0,.0),(1.83,3.91,8.1),DARK,.51)
                cylinder((-1.66,-2.17,2.73),(-1.66,2.17,2.73),.59,STEEL,7)
                cap((-2.13,.0,-3.1),-X,.49,ALU,False)
            with frame((.0,19.1,.0)):
                box((.0,.0,.0),(15.11,1.31,11.1),IRON,.63)
                pipe0([(-5.91,.0,1.31),(-5.91,1.61,1.31),(-4.41,2.,-3.31),
                       (4.41,2.,-3.31),(5.91,1.61,1.31),(5.91,.0,1.31)],.71,CRANK,7)
                bar((-4.41,2.,-3.31),(4.41,2.,-3.31),1.91,1.71,TRIM,.41)
    badge((-17.81,1.7,.0),-X,11.1,7.81,'qhelm',MARK,DARK,True)
    sticker((-11.,3.,9.79),Z,13.,6.43,'qpatch')
    belt([(-18.,-7.1,-12.),(-18.91,-7.1,4.7),(-17.31,-7.1,10.61),(-13.,-7.1,10.63),
          (13.,-7.1,10.63),(17.31,-7.1,10.61),(18.91,-7.1,4.7),(18.,-7.1,-12.)],
         3.11,.61,Y,BRONZE)
    keeper((7.,-7.1,11.01),Z,3.7)
    if damaged:
        for x,y in ((11.,3.),(14.,6.),(-9.,-13.),(5.,-7.)):ding((x,y,10.11),Z,2.33,IRON)
def rear_kit(f,hit):
    with frame(axes=(-X,Y,Z)):rack(False,f)
    with frame((-83.3,-21.,111.1),Z,-2.67):
        bag(f,hit)
    with frame((-82.,27.,109.3),Z,1.13):
        case(f,hit)
    # License plate, rear guard hoop, tow ball and under-seat crossmember.
    box((-99.,.0,69.),(13.71,35.,21.71),FENDER,2.31 if f else .0)
    badge((-105.93,.0,69.3),-X,16.73,10.71,'qserial',MARK,DARK,f)
    if not f:return
    for s in S:
        with frame(axes=sym(s)):
            pipe0([(-84.,14.,32.),(-95.,18.,39.),(-103.,19.,49.),(-105.,18.,61.),
                   (-104.,23.,76.),(-103.,38.,75.)],1.83,RACK,8)
            pipe0([(-74.,14.,53.),(-89.,14.,61.),(-99.,16.,72.),(-104.,16.,84.),
                   (-103.,21.,98.)],1.53,IRON,7)
            box((-104.,16.,66.),(6.11,6.1,14.31),IRON,.94)
            cap((-107.17,16.,69.),-X,.91,STEEL)
            lamp((-106.,13.,77.),-X,1.21,STOP if not hit else DARK,True)
            bar((-82.,17.,31.),(-103.,2.,32.),4.41,4.74,IRON,.61)
            cylinder((-95.,16.,42.),(-99.,16.,46.),2.6,CRANK,9)
            cap((-97.,18.1,42.),Y,.89,STEEL)
    for z in (51.,56.):bar((-104.,-19.,z),(-104.,19.,z),4.11,3.73,RACK,.94)
    box((-104.,.0,34.),(12.,9.7,5.61),IRON,.73)
    cylinder((-108.,.0,36.),(-108.,.0,39.61),1.97,STEEL,9)
    sphere((-108.,.0,40.31),(2.81,2.81,2.81),SLIDE,11,6)
    for s in S:cap((-107.76,s*3.41,34.),-X,.51,ALU,False)
    badge((-104.,.0,56.31),-X,8.71,4.81,'qdelta',MARK,OLIVE,False)
def load_all(f,damaged=False):
    front_kit(f,damaged)
    rear_kit(f,damaged)
if __name__=='__main__'and STAGE:
    for f in (True,False):
        m=start('Kit'if f else'KitLow')
        load_all(f)
        finish(m,31 if f else 12,17.)

