"""Architectural profiles and fittings for the Miraluz beachfront resort."""
from forge import *
from stencil import text, arrow, plate

SHELL=plaster('e9dfc5')
MILK=plaster('f1e8d1')
SALT=plaster('d3ceb9')
SAND=plaster('baac91')
LOTUS=plaster('d58a70')
COTTA=plaster('ba6046')
CLAY=plaster('9c4c39')
RUSSET=plaster('824636')
PATINA=plaster('447773')
POOL_BLUE=plaster('5eaba9')
DEEP_BLUE=plaster('23575d')
NIGHT=paint('172f37')
MARQUETRY=timber('7f4e35')
WALNUT=timber('5a3931')
SUNWOOD=timber('ac7250')
IPE=timber('8c5c3a')
JASMINE=timber('c4af86')
LOUVRE=timber('276563')
DECO=paint('2a6a6d')
BRASS=Mat('b88949',.352,.594,tex=4,scale=.713)
GOLD=Mat('d7aa68',.213,.655,tex=0)
PATTERN=plaster('928262')
BEACH=fabric('ddccb0')
CREAM_FABRIC=fabric('f3e7d2')
RED_FABRIC=fabric('bd5944')
MINT=fabric('4f9085')
MARBLE=Mat('d4c9ad',.392,.023,tex=1,scale=.424)
SOAPSTONE=Mat('335853',.427,.047,tex=1,scale=.609)
ROSE=Mat('b26554',.461,.023,tex=1,scale=.551)
PALE_GLOW=lamp('ffdea2',2.716)
CORAL_GLOW=lamp('fa8d56',3.874)
GOLD_GLOW=lamp('ffcf83',2.428)
DARK_GLASS=Mat('224756',.115,.579,tex=5)
WINDOW=Mat('336b79',.148,.624,tex=5)
LAGOON=Mat('579495',.172,.633,tex=5)
SEA_FOAM=Mat('a4cac0',.331,.278,tex=5)
FLOOR=.17


@contextmanager
def mirror(g,s):
    """Build matching wings. Correct winding after a reflected coordinate frame."""
    part=g.current
    start=len(part.tri)
    with g.frame(axes=(X,mul(Y,s),Z)):
        yield
    if part!=g.current:
        raise ValueError('A reflected frame must be confined to a single destruction piece')
    if s<0:
        part.tri[start:]=[(a,c,b) for a,b,c in part.tri[start:]]


def volume(g,x0,x1,y0,y1,z0,z1):
    if g.near:
        if not (x1>x0 and y1>y0 and z1>z0):
            raise ValueError(f'Bad structural limits {(x0,x1,y0,y1,z0,z1)}')
        g.solid(((x0+x1)*.5,(y0+y1)*.5,(z0+z1)*.5),(x1-x0,y1-y0,z1-z0))


def station(p,z=0.,d=0.):
    return p[0]+p[2]*d,p[1]+p[3]*d,z


def circular(cx,cy,r,a0,a1,n):
    return [(cx+r*cos(t),cy+r*sin(t),cos(t),sin(t)) for t in (a0+(a1-a0)*j/n for j in range(n+1))]


def line(a,b,n=1,normal=None):
    if normal is None:
        normal=unit((a[1]-b[1],b[0]-a[0],.0))
    return [(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n,normal[0],normal[1]) for i in range(n+1)]


def path(a,arc,b,arc2):
    return a[:-1]+arc[:-1]+b[:-1]+arc2


def offset(track,d):
    return [(x+nx*d,y+ny*d,nx,ny) for x,y,nx,ny in track]


def collision_track(g,track,z0,z1,t=.143):
    """Approximate each bend with aligned chords and a half-sagitta offset.

    With a 22.5 degree chord at 5.3 m radius the centre error stays below
    5.2 cm. A slightly enlarged end cap keeps neighbouring panels watertight.
    """
    if not g.near:
        return
    def chord(a,b,extra=.081):
        span=math.dist(a[:2],b[:2])
        if span<.001:
            return
        c=(a[0]+b[0])*.5,(a[1]+b[1])*.5,(z0+z1)*.5
        with g.frame(c,yaw=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))):
            g.solid(ZERO,(span+extra,t,z1-z0))
    i=0
    while i<len(track)-1:
        p,q=track[i:i+2]
        dn=math.dist(p[2:],q[2:])
        if dn<.0001:
            chord(p,q)
            i+=1
            continue
        r=math.dist(p[:2],q[:2])/dn
        cx,cy=p[0]-r*p[2],p[1]-r*p[3]
        a=math.atan2(p[3],p[2])
        angle=0.
        while i<len(track)-1:
            u,v=track[i:i+2]
            if math.hypot(v[0]-v[2]*r-cx,v[1]-v[3]*r-cy)>.0001:
                break
            angle+=math.atan2(u[2]*v[3]-u[3]*v[2],u[2]*v[2]+u[3]*v[3])
            i+=1
        if abs(angle)<1.e-6:
            raise ValueError(f'Unsupported collision curve between {p} and {q}')
        n=max(1,ceil(abs(angle)/(pi/(6 if r<2.1 else 8))-.0001))
        radius=2.*r/(1.+cos(angle/(2*n)))
        points=circular(cx,cy,radius,a,a+angle,n)
        for u,v in zip(points,points[1:]):
            chord(u,v,.109)


def edge(g,track,z0,z1,d,col,flip=False,fade=False):
    """A continuous vertical face with metre-scaled coordinates along a curve."""
    position=0.
    for i,(p,q) in enumerate(zip(track,track[1:])):
        a,b=station(p,z0,d),station(q,z0,d)
        c,e=station(q,z1,d),station(p,z1,d)
        span=length(sub(a,b))
        if span<.0005:
            continue
        uv=[(position,z0),(position+span,z0),(position+span,z1),(position,z1)]
        sign=-1. if flip else 1.
        u,v=(p[2]*sign,p[3]*sign,0.),(q[2]*sign,q[3]*sign,0.)
        tones=(.689,.722,1.116,1.093) if fade else None
        g.poly((a,b,c,e),col,u,uv,(u,v,v,u),tones)
        position+=span


def salt_bloom(g,track,z0,z1,d,seed):
    """Flakes of lime wash lifting at exterior joints and rain channels."""
    if not g.near:
        return
    for i,(p,q) in enumerate(zip(track,track[1:])):
        a,b=station(p,0,d+.004),station(q,0,d+.004)
        span=math.dist(a,b)
        if span<.27:
            continue
        outward=unit((p[2]+q[2],p[3]+q[3],0.))
        x,y,_=g.at(a)
        for j in range(ceil(span/3.3)):
            def f(k):return noise(i,j,seed,x,y,k)
            if f(54)>.309*min(1.,span/1.49):
                continue
            n=ceil(span/3.3)
            step=min(.071,span/n*.087)*(.478+.476*f(12))
            u=(j+.316+.368*f(22))/n-.5*step*6./span
            # A hairline border flares into longer streaks at a few joints.
            z=z1-.017*f(23)
            h=.615*(z-z0)
            old=None
            for k in range(7):
                loc=lerp(a,b,u+(k+f(k+24)*.531)*step/span)
                hi=z-h*f(k+32)*.131
                lo=z-h*(.181+.652*f(k+10)**2+(.671 if k==2 else 0.))*(.36+.64*sin(k*pi/6))
                lo=max(z0+.007,min(hi-.008,lo))
                points=add(loc,(0,0,hi)),add(loc,(0,0,lo))
                if old:
                    c=SAND if k!=3 else PATTERN
                    g.poly([old[0],old[1],points[1],points[0]],c,outward,tints=(.917,1.043,1.13,.983))
                old=points


def ribbon(g,track,z0,z1,inner,outer,col,closed=True,solid=False,paint=None,endcaps=True):
    """A rebated ledge, railing or solid wall following an architectural profile."""
    edge(g,track,z0,z1,outer,col)
    if not closed:
        return
    edge(g,track,z0,z1,inner,col,True)
    for p,q in zip(track,track[1:]):
        if math.hypot(p[0]-q[0],p[1]-q[1])<.0005:
            continue
        for z,normal in ((z0,NZ),(z1,Z)):
            pts=(station(p,z,inner),station(q,z,inner),station(q,z,outer),station(p,z,outer))
            g.poly(pts,paint if z==z1 and paint else col,normal,uv=[a[:2] for a in pts])
    if solid:
        collision_track(g,offset(track,.5*(inner+outer)),z0,z1,outer-inner)
    if endcaps and math.hypot(track[0][0]-track[-1][0],track[0][1]-track[-1][1])>.001:
        for i,j in ((0,1),(-1,-2)):
            p=track[i]
            q=track[j]
            normal=(p[0]-q[0],p[1]-q[1],0.)
            g.poly((station(p,z0,inner),station(p,z1,inner),station(p,z1,outer),station(p,z0,outer)),
                   col,normal)


def guard(g,track,z,style=0,solid=True):
    """Ship-rail terraces. The opaque lower lip hides the floor joint."""
    if solid and g.near:
        collision_track(g,track,z,z+1.068,.142)
    if not g.mid:
        edge(g,track,z,z+.412,0,SALT)
        edge(g,track,z+.927,z+1.066,0,DEEP_BLUE)
        return
    glazed=style==1
    low=.301 if style==0 else .533 if style==2 else .149
    ribbon(g,track,z-.026,z+low,-.081,.081,SALT,paint=MILK)
    ribbon(g,track,z+.993,z+1.073,-.064,.064,LOUVRE if style!=2 else BRASS)
    if glazed:
        # Dark blue translucent-looking infill on the enclosed sun terraces.
        edge(g,track,z+low,z+.997,.009,LAGOON,False,True)
        edge(g,track,z+low,z+.997,-.009,WINDOW,True,True)
    elif g.near:
        for w in (.718,.891) if style==0 else (.77,):
            ribbon(g,track,z+w,z+w+.029,-.014,.014,BRASS)
    closed=math.dist(track[0][:2],track[-1][:2])<.001
    for i,(a,b) in enumerate(zip(track,track[1:])):
        distance=math.hypot(a[0]-b[0],a[1]-b[1])
        if distance<.001:
            continue
        n=max(1,round(distance/(1.361 if glazed or not g.near else .719)))
        for j in range(n+int(i==len(track)-2 and not closed)):
            p=lerp(station(a,z),station(b,z),j/n)
            size=.082 if glazed or j%3==0 else .043
            col=LOUVRE if size>.07 else BRASS
            g.box(add(p,(0,0,(low+1.)*.5)),(size,size,1.-low),col,skip=(Z,NZ))
            if g.near and not glazed and j%4==0:
                g.box(add(p,(0,0,.945)),(.091,.091,.069),GOLD)


def cylinder(g,x,y,z0,z1,r,m,n=12,solid=False,cap=True):
    g.cyl((x,y,z0),(x,y,z1),r,m,n,caps=cap)
    if g.near and solid:
        volume(g,x-.898*r,x+.898*r,y-.898*r,y+.898*r,z0,z1)


def pillar(g,x,y,z0,z1,r=.241,ornate=False,painted=False):
    """Round columns with a rose dado and a stepped bronze capital."""
    m=SHELL if not painted else LOTUS
    cylinder(g,x,y,z0-.015,z1+.009,r,m,14 if g.near else 9 if g.mid else 6,True,False)
    if g.mid:
        n=14 if g.near else 8
        cylinder(g,x,y,z0-.017,z0+.542,r+.024,COTTA if not painted else DEEP_BLUE,n)
        cylinder(g,x,y,z1-.221,z1+.009,r+.084,SALT,n)
        if g.near:
            for z,w,b,col in ((z0+.079,.172,.051,SAND),(z0+.538,.061,.041,BRASS),(z1-.244,.109,.047,SUNWOOD)):
                cylinder(g,x,y,z,z+w,r+b,col,n,cap=False)
            if ornate:
                for i in range(13):
                    t=i*360/13
                    with g.frame((x,y,z0),yaw=t):
                        g.box((-r+.007,0,1.749),(.041,.045,2.184),MARQUETRY)
                cylinder(g,x,y,z0+2.831,z0+2.887,r+.034,GOLD,n)


def tile_marks(g,x0,x1,y0,y1,z,pitch=.813,col=PATTERN):
    if not g.near:
        return
    nx,ny=max(1,round((x1-x0)/pitch)),max(1,round((y1-y0)/pitch))
    for k in range(1,nx):
        u=x0+(x1-x0)*k/nx
        g.face((u,(y0+y1)*.5,z+.003),(.009,0,0),(0,y1-y0,0),col,Z)
    for j in range(1,ny):
        v=y0+(y1-y0)*j/ny
        g.face(((x0+x1)*.5,v,z+.004),(x1-x0,0,0),(0,.009,0),col,Z)


def annulus(g,x,y,z,r0,r1,col,n=48,start=0.,end=tau):
    for i in range(n):
        a,b=start+(end-start)*i/n,start+(end-start)*(i+1)/n
        def p(angle,r):return (x+r*cos(angle),y+r*sin(angle),z)
        pts=(p(a,r0),p(a,r1),p(b,r1),p(b,r0))
        g.poly(pts,col,Z,[q[:2] for q in pts])


def shell_mark(g,x,y,z,h,col):
    """Miraluz fan-shell emblem, cut from one sheet of brass."""
    for k in range(-4,5):
        a,b=k*.251-.091,k*.251+.091
        r=h*(.669+.118*cos(k*.73))
        def p(angle,t):return y+sin(angle)*t,z+cos(angle)*t-h*.294
        g.ink(x,[p(a,h*.079),p(a,r*.96),p((a+b)*.5,r),p(b,r*.96),p(b,h*.079)],col)
    g.ink(x,[(y-.221*h,z-.401*h),(y-.097*h,z-.306*h),
             (y+.097*h,z-.306*h),(y+.221*h,z-.401*h)],col)


def fluted(g,p,w,h,depth=.093,col=MARQUETRY,pitch=.101):
    x,y,z=p
    g.box(p,(depth,w,h),WALNUT)
    if g.near:
        n=max(2,round(w/pitch))
        for i in range(n):
            v=y+w*((i+.5)/n-.5)
            g.box((x-.5*depth-.011,v,z),(.047,.54*w/n,h-.022),col.vary(y+i,.165),
                  skip=(X,Z,NZ))


def sconce(g,p,h=.796):
    if not g.mid:
        return
    with g.frame(p):
        g.box((-.073,0,0),(.159,.211,h),BRASS,.021)
        g.box((-.169,0,0),(.153,.161,.76*h),PALE_GLOW,.024)
        if g.near:
            for k in BOTH:
                g.box((-.178,0,.381*h*k),(.179,.217,.078),GOLD)
            g.box((-.25,0,0),(.023,.026,.769*h),BRASS)


def stepped_glass(g,track,z,h,color=WINDOW,solid=True,louvre=False):
    """Glazed curtain wall, brass mullions, operable top lights and curtains."""
    if solid:
        collision_track(g,track,z,z+h,.167)
    if not g.mid:
        edge(g,track,z,z+h,0,color,False,True)
        return
    edge(g,track,z,z+h,0,color,False,True)
    edge(g,track,z,z+h,-.074,DARK_GLASS,True,True)
    for i,(p,q) in enumerate(zip(track,track[1:])):
        u=(p[0],p[1])
        v=(q[0],q[1])
        w=math.dist(u,v)
        if w<.17:
            continue
        n=max(1,round(w/1.211))
        angle=math.degrees(math.atan2(u[0]-v[0],v[1]-u[1]))
        for j in range(n+(i==len(track)-2)):
            loc=lerp(station(p,z),station(q,z),j/n)
            with g.frame(loc,yaw=angle):
                size=.116 if j%3==0 else .061
                g.box((.012,0,h*.5),(.212,size,h+.016),BRASS if size>.1 else DECO,skip=(NZ,Z))
                if g.near and j<n and louvre and (i+j)%3==0:
                    g.box((-.082,w/n*.5,h*.783),(.115,w/n,.078),SALT)
                    for k in range(3):
                        g.box((-.091,w/n*.5,h*.814+.147*k),(.255,w/n,.039),IPE)
    ribbon(g,track,z-.012,z+.261,-.126,.113,COTTA)
    ribbon(g,track,z+h-.272,z+h+.018,-.133,.116,SALT)
    if g.near:
        ribbon(g,track,z+h-.871,z+h-.806,-.098,.041,BRASS)


def rounded_outline(x0,x1,y0,y1,r,n):
    if min(x1-x0,y1-y0)<2*r:
        raise ValueError('Corner radius exceeds its rectangular profile')
    pts=[]
    for cx,cy,a in ((x0+r,y1-r,pi),(x1-r,y1-r,.5*pi),(x1-r,y0+r,0),(x0+r,y0+r,-.5*pi)):
        pts.extend(circular(cx,cy,r,a,a-.5*pi,n))
    return pts+[pts[0]]


def rounded(g,x0,x1,y0,y1,z0,z1,r,m,n=6,solid=False):
    """Rounded slab or masonry fin with continuous tiled walls."""
    profile=rounded_outline(x0,x1,y0,y1,r,n if g.near else max(2,n//2) if g.mid else 2)
    if solid:
        volume(g,x0,x1,y0,y1,z0,z1)
    edge(g,profile,z0,z1,0,m)
    for z,normal in ((z0,NZ),(z1,Z)):
        pts=[station(p,z) for p in profile[:-1]]
        g.poly(pts,m,normal,[p[:2] for p in pts])
    return profile


def arch_spandrel(g,x0,x1,y,z0,z1,r,m):
    """A segmental opening carved in a rectangular lintel."""
    n=21 if g.near else 11 if g.mid else 6
    def level(a):
        u=(a-y)/r
        return z0+(z1-z0)*.781*sqrt(max(.0,1.-u*u))
    for k in range(n):
        a,b=y-r*cos(pi*k/n),y-r*cos(pi*(k+1)/n)
        p,q=level(a),level(b)
        for x,s in ((x0,NX),(x1,X)):
            g.poly([(x,a,p),(x,b,q),(x,b,z1),(x,a,z1)],m,s,[(a,p),(b,q),(b,z1),(a,z1)])
        g.poly([(x0,a,p),(x1,a,p),(x1,b,q),(x0,b,q)],m.tint(.81),NZ)
        if g.near:
            for x,s in ((x0-.006,NX),(x1+.006,X)):
                g.poly([(x,a,p),(x,b,q),(x,b,q+.079),(x,a,p+.079)],BRASS,s)
    g.face(((x0+x1)*.5,y,z1),(x1-x0,0,0),(0,2*r,0),m,Z)
    volume(g,x0,x1,y-r,y+r,z1-.281*(z1-z0),z1)


def hotel_name(g,x,y,z,h,bright=True):
    """Raised ivory channel letters with a warm centre and a cast bronze return."""
    if g.mid:
        text(g,x,y+.027*h,z-.047*h,'MIRALUZ',h,WALNUT,1.555,3.519,1.012)
    text(g,x-.034,y,z,'MIRALUZ',h,SHELL if bright else GOLD,1.384,3.519,1.012)
    if g.near:
        text(g,x-.056,y,z,'MIRALUZ',h,PALE_GLOW if bright else GOLD_GLOW,.687,3.519,1.012)


def fanlight(g,p,w,h):
    """An inset golden sunrise over a door."""
    x,y,z=p
    g.sign(x,y,z,w,h,DEEP_BLUE)
    if g.mid:
        shell_mark(g,x-.011,y,z+.016,h*.917,GOLD_GLOW)
        for s in BOTH:
            for i in range(3):
                u=h*(.798+.211*i)
                extent=w*.5-u-.256
                if extent>.01:
                    g.sign(x-.014,y+s*(u+extent*.5),z+h*(.182-.147*i),extent,h*.041,BRASS)


def hanging_lamp(g,p,drop=.87,scale=1.):
    if not g.mid:
        return
    x,y,z=p
    r=.133*scale
    bottom=z-drop
    if g.near:
        g.cyl((x,y,z+.013),(x,y,bottom+.153*scale),.019*scale,BRASS,6)
        g.cyl((x,y,z-.084),(x,y,z+.022),r,GOLD,8,.117*scale)
        g.revolved((x,y,bottom-.173*scale),(x,y,bottom+.191*scale),
                   [(0.,.039*scale),(.124,r*.951),(.284,r),(.817,r),(.889,r*.939),(1.,r*.383)],
                   [BRASS,PALE_GLOW,PALE_GLOW,GOLD,BRASS],10)
    else:
        g.cyl((x,y,bottom-r),(x,y,bottom+r),r,PALE_GLOW,5)
