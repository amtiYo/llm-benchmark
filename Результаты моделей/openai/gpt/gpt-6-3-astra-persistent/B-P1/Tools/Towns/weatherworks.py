"""Public walkways and spiral landings of the summit meteorological station.

All the measuring platforms use the same local datum and circulation width.
Only near geometry writes collision. A common rail and two deck profiles tie
the observation deck and adjacent service buildings together.
"""
from climate import *


def chords(g,rail,z0,z1,t=.148):
    """Use a short tangent chord per 22.5 degrees for rolled safety rails."""
    if not g.near:return
    def add_box(a,b,extra=.057):
        length=math.dist(a[:2],b[:2])
        if length<.001:return
        c=(a[0]+b[0])*.5,(a[1]+b[1])*.5,(z0+z1)*.5
        oriented(g,c,(length+extra,t,z1-z0),math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])))
    i=0
    while i<len(rail)-1:
        a,b=rail[i:i+2]
        s=math.dist(a[2:],b[2:])
        if s<.001:
            add_box(a,b)
            i+=1
            continue
        r=math.dist(a[:2],b[:2])/s
        cx,cy=a[0]-a[2]*r,a[1]-a[3]*r
        da=math.atan2(a[3],a[2])
        angle=.0
        while i<len(rail)-1:
            p,q=rail[i:i+2]
            if math.hypot(q[0]-r*q[2]-cx,q[1]-r*q[3]-cy)>.0001:break
            angle+=math.atan2(p[2]*q[3]-p[3]*q[2],p[2]*q[2]+p[3]*q[3])
            i+=1
        if abs(angle)<1.e-6:raise ValueError(f'Unsupported curve at {a}')
        n=ceil(abs(angle)/(pi/(8 if r>2.519 else 6))-.0001)
        radius=2.*r/(1.+cos(.5*angle/n))
        track=circular(cx,cy,radius,da,da+angle,n)
        for u,v in zip(track,track[1:]):add_box(u,v,.099)


def slab(g,hx,hy,r,z,t,top,facade,ceiling=None,slot=None,n=9,grid=1.618,solid=True):
    """Cantilevered slab with a real stairwell aperture and ruled soffit.

    Combine the square central area with two curved end bands. At the edges
    the collision follows short strips, while the top and soffit use a full
    quarter-circle. The continuous rail sits just inboard of the edge.
    """
    sides=lod(g,n,max(3,n//2),2)
    rim=rounded_outline(-hx,hx,-hy,hy,r,sides)
    edge(g,rim,z-t,z,0,facade)
    dx,dy=hx-r,hy-r
    def block(a,b,c,d):
        p=((a+b)*.5,(c+d)*.5,z)
        if solid:volume(g,a,b,c,d,z-t,z)
        g.face(p,(b-a,0,0),(0,d-c,0),top,Z,grid=grid)
        if ceiling:
            g.face(add(p,(0,0,-t)),(b-a,0,0),(0,d-c,0),ceiling,NZ,grid=grid*1.193)
    if slot:
        x0,x1,y0,y1=slot
        assert -dy<y0<y1<dy and -hx<x0<x1<hx
        block(-hx,x0,-dy,dy)
        block(x1,hx,-dy,dy)
        block(x0,x1,-dy,y0)
        block(x0,x1,y1,dy)
        for s in BOTH:
            g.face((x0 if s==1 else x1,(y0+y1)*.5,z-t*.5),(0,y1-y0,0),(0,0,t),facade,mul(X,s))
            g.face(((x0+x1)*.5,y0 if s==1 else y1,z-t*.5),(x1-x0,0,0),(0,0,t),facade,mul(Y,s))
    else:
        block(-hx,hx,-dy,dy)
    for s in BOTH:
        y=(hy+dy)*.5*s
        g.face((0,y,z),(2*dx,0,0),(0,r,0),top,Z,grid=grid)
        if ceiling:
            g.face((0,y,z-t),(2*dx,0,0),(0,r,0),ceiling,NZ,grid=grid*1.193)
        for u in BOTH:
            arc=circular(0.,0.,r,.0,.5*pi,sides)
            for h,col,nrm in ((z,top,Z),(z-t,ceiling,NZ)):
                if not col:continue
                center=(dx*u,dy*s,h)
                pts=[center]+[((p[0]+dx)*u,(p[1]+dy)*s,h) for p in arc]
                g.poly(pts,col,nrm,uv=[p[:2] for p in pts])
        if solid and g.near:
            count=max(1,ceil(r*.912))
            for i in range(count):
                lo=pi*.5*i/count
                hi=pi*.5*(i+1)/count
                a,b=(dy+r*sin(lo))*s,(dy+r*sin(hi))*s
                width=dx+r*cos((lo+hi)*.5)
                volume(g,-width,width,min(a,b),max(a,b),z-t,z)
    return rim


def safety(g,track,z,collide=True,skirt=.167,rail=TANGERINE,foot=MONSOON,pitch=1.374,lights=False):
    """Open, waist-height wind barriers. Curved runs have continuous caps."""
    if collide:chords(g,track,z,z+1.072,.141)
    if not g.mid:
        if skirt>.076:edge(g,track,z,z+skirt,0.,foot)
        return
    if skirt:
        ribbon(g,track,z-.014,z+skirt,-.067,.067,foot,closed=g.near,paint=FOG)
    ribbon(g,track,z+.991,z+1.079,-.054,.054,rail)
    if g.near:
        h=max(.668,.5*(skirt+.997))
        ribbon(g,track,z+h-.018,z+h+.018,-.015,.015,SILVERY)
        if skirt<.362:
            ribbon(g,track,z+.404,z+.438,-.014,.014,AERIE)
    closed=math.dist(track[0][:2],track[-1][:2])<.001
    index=0
    previous=None
    for i,(p,q) in enumerate(zip(track,track[1:])):
        span=math.dist(p[:2],q[:2])
        if span<.001:continue
        n=max(1,round(span/(pitch if g.near else pitch*2.)))
        for j in range(n+int(i==len(track)-2 and not closed)):
            xy=lerp(station(p),station(q),j/n)
            if previous is not None and math.dist(previous,xy)<(.372 if g.near else 1.473):
                continue
            previous=xy
            index+=1
            tone=RIME if index%4==0 else AERIE
            g.box(add(xy,(0,0,z+(.41*skirt+.499))),(.067,.067,1.005-.822*skirt),tone,skip=(Z,NZ))
            if g.near and (index%3==0 or span<.861):
                g.box(add(xy,(0,0,z+skirt+.048)),(.101,.103,.119),OBSIDIAN,skip=(NZ,))
                if lights and index%2==0:
                    g.box(add(xy,(0,0,z+.947)),(.083,.088,.074),STRIP,skip=(Z,NZ))


def step_rails(g,upper,lower,k):
    """Raked steel subframe, orange handrail and worn silver return strip."""
    for side in BOTH:
        y=side*1.229
        if g.near:
            for j in range(7):
                x=-HALF+3*j*TREAD
                z=3*j*STEP
                volume(g,x,x+3*TREAD,y-.073,y+.073,z-.124,z+1.578)
        def run(off,dx,w,h,col):
            g.beam((-HALF-dx,y,off-.5*dx),(HALF+dx,y,LEVEL+off+.5*dx),w,h,col)
        run(-.063,.041,.18,.397,lower)
        if not g.mid:continue
        run(1.165,.011,.094,.084,upper)
        for j in range(0,22,3 if g.near else 7):
            x=-HALF+j*TREAD
            h=.932 if j<STEPS else .989
            z=j*STEP
            g.box((x,y,z+.59),(.068,.073,1.116),FOG,skip=(Z,NZ))
            if g.near:
                g.box((x,y,z+.241),(.113,.091,.115),INKBLUE,skip=(NZ,Z))
                if j%2==0:
                    g.box((x,y,z+.999),(.077,.087,.078),AURORA if k==3 else STRIP,skip=(NZ,Z))
        if g.near:
            run(.512,.014,.031,.042,TITANIUM)
            run(.834,.014,.033,.043,RIME)
            run(.091,.022,.187,.041,SAFFRON)
            run(-.259,.023,.214,.052,FOG)
            for j in (1,9,17):
                x=-HALF+(j+.312)*TREAD
                z=j*STEP
                with g.frame((x,y+side*.091,z-.037),yaw=90*-side):
                    with g.frame(roll=26.565*side):
                        g.sign(-.003,0,0,.785,.178,upper)
                        for s in BOTH:
                            fastener(g,-.005,s*.316,.0,.021)


def ascent(g,k):
    """21 tread staircase about its midpoint in plan, datum at its foot."""
    span=2.637
    upper=(TANGERINE if k in (0,2,4,5) else GINGER)
    lower=(MONSOON if k in (0,3,4) else BAY)
    step_rails(g,upper,lower,k)
    def back(x,z):return (x,-span*.5,z),(x,span*.5,z)
    if not g.mid:
        g.face((0,0,LEVEL*.5+.106),(LENGTH,0,LEVEL),(0,span,0),FAWN,Z)
        return
    u,w=back(-HALF,-.193)
    v,b=back(HALF,LEVEL-.193)
    g.poly((u,w,b,v),CINDERS,NZ)
    for s in BOTH:
        ya=s*span*.5
        g.face((0,ya,LEVEL*.5-.0965),(LENGTH,0,LEVEL),(0,0,.193),DUSK,mul(Y,s))
    for j in range(STEPS):
        a,b=-HALF+j*TREAD,-HALF+(j+1)*TREAD
        x=(a+b)*.5
        z=(j+1)*STEP
        h=CHALKSTONE.vary(j+17*k,.057) if g.near else CHALKSTONE
        m=upper if j%3==0 else TUFF
        if not g.near and j%3:
            g.face((x,0,z-.11),(TREAD,0,STEP),(0,span,0),h,Z)
            continue
        g.face((x,0,z),(TREAD,0,0),(0,span,0),h,Z)
        g.face((a,0,z-STEP*.5),(0,span,0),(0,0,STEP),m,NX)
        if not g.near:continue
        volume(g,a,b,-.5*span,.5*span,z-.427,z)
        for s in BOTH:
            y=s*span*.5
            g.poly(((a,y,z-STEP),(a,y,z),(b,y,z)),h,mul(Y,s))
        g.face((a+.04,0,z+.003),(.079,0,0),(0,2.341,0),CARBON,Z)
        g.face((a+.106,0,z+.002),(.016,0,0),(0,2.302,0),TITANIUM,Z)
        for s in BOTH:
            g.face((x+.056,s*1.023,z+.003),(.257,0,0),(0,.068,0),upper,Z)
        if j==0 or j==STEPS-1:
            g.chevrons(a-.003,0.,z-.114,2.302,.171,INKBLUE,SAFFRON,14,.537)
    if g.near:
        a,b=back(-HALF,-.193)
        g.poly((a,b,*reversed(back(-HALF,0))),CINDERS,NX)
        for s in BOTH:
            y=s*.714
            g.beam((-HALF-.066,y,-.217),(HALF+.043,y,LEVEL-.141),.167,.149,FOG)
            if k<4:
                g.cyl((-HALF-.065,y-s*.118,-.291),(HALF+.043,y-s*.118,LEVEL-.238),.037,TITANIUM,7)


def lamp_pole(g,p,col=AERIE,emit=BOREAL):
    x,y,z=p
    n=lod(g,8,6,4)
    if not g.mid:return
    cylinder(g,x,y,z,z+1.526,.061,col,n)
    cylinder(g,x,y,z+1.491,z+1.699,.095,emit,n)
    if g.near:
        cylinder(g,x,y,z+1.681,z+1.742,.102,OBSIDIAN,n)
        cylinder(g,x,y,z+1.425,z+1.536,.113,MONSOON,n)
        cylinder(g,x,y,z-.018,z+.164,.121,FOG,n)


def platform(g,k):
    """Outside of the spiral has three semicircular observation bays."""
    z=LEVEL
    dx,y,r=8.062,-.081,1.633
    xlo=HALF
    arc=circular(dx,y,r,-pi*.5,pi*.5,lod(g,14,7,3))
    rim=[(xlo,y-r,0,-1),*arc,(xlo,y+r,0,1)]
    edge(g,rim,z-.488,z,0,MONSOON)
    if g.mid:
        ribbon(g,rim,z-.242,z-.086,.009,.038,TANGERINE,closed=g.near)
        if g.near:ribbon(g,rim,z-.515,z-.449,-.021,.067,ALABASTER)
    g.face((xlo+.002,y,z-.244),(0,2*r,0),(0,0,.488),TIDEWATER,NX)
    for h,m,n in ((z,LINER,Z),(z-.488,TUFF,NZ)):
        g.face(((xlo+dx)*.5,y,h),(dx-xlo,0,0),(0,2*r,0),m,n,grid=1.063)
        pts=[station(p,h) for p in arc]
        g.poly(pts,m,n,uv=[p[:2] for p in pts])
    volume(g,xlo,dx,y-r,y+r,z-.488,z)
    for j in range(3):
        a,b=pi*.5*j/3.,pi*.5*(j+1)/3.
        extent=r*cos((a+b)*.5)
        volume(g,dx+r*sin(a),dx+r*sin(b),y-extent,y+extent,z-.488,z)
    path=[(xlo,y-r,0,-1),*arc,(LAND+1.29,y+r,0,1)]
    safety(g,offset(path,-.124),z,skirt=.126,lights=True)
    if g.mid:
        lamp_pole(g,(dx+r-.189,y,z))
    if not g.near:return
    for s in BOTH:
        g.face((6.059,y+1.104*s,z+.002),(2.677,0,0),(0,.057,0),PEARL,Z)
    annulus(g,8.247,y,z+.003,1.136,1.182,SAFFRON,28)
    with g.frame((LAND,y,z+.004),pitch=-90):
        text(g,0.,0.,0.,str(k+1).zfill(2),.673,RIME,1.73,2.486)
    with g.frame((dx,y-r-.052,z-.331),yaw=90):
        text(g,0.,.644,.0,'B'+str(k+1),.177,PEARL,1.317,2.91)
    # A canted steel fork transmits the load to the concrete central pier.
    for j in BOTH:
        g.beam((3.331,2.963,1.679),(dx-.327,.816*j,z-.484),.259,.271,AERIE)
    g.beam((4.132,1.647,3.966),(8.398,1.033,z-.555),.447,.239,RIME)
