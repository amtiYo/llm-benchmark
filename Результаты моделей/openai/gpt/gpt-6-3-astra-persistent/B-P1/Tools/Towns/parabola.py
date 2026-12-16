"""Rotating precipitation radar. The reflector, elevation yoke, slip ring,
waveguide and service access rotate as one isolated model about the +Z axis.
"""
from climate import *

ELEVATION=34.263
VERTEX=9.221
RADIUS=10.347
FOCAL=9.023
HUB=2.422
TILT=radians(ELEVATION)
PIVOT=(HUB*cos(TILT),.0,VERTEX-HUB*sin(TILT))
CERAMIC=Mat('e5e3d2',.537,.182,.0,4,.232)
SPAR=Mat('d3d5bf',.517,.288,.0,4,.514)
PANEL=Mat('acbeba',.464,.394,.0,4,.361)
APRON=aged('5e8582')
RUST=aged('987458')
RIM=aged('edf0df')
AMBER_EDGE=aged('ee6b2b')
GRID=aged('536762')
NICKEL=Mat('969e92',.487,.479,.0,4,.397)


def radius_point(r,t,depth=.0):
    return depth-r*r/(4*FOCAL),r*cos(t),r*sin(t)


def radius_normal(r,t,back=False):
    v=unit((1.,r*cos(t)/(2*FOCAL),r*sin(t)/(2*FOCAL)))
    return v if back else mul(v,-1.)


def segments(g):
    return lod(g,64,32,16)


def ring_radii(g):
    return [1.124,2.489,3.763,5.226,6.873,8.514,9.791,RADIUS] if g.near else (
           [1.124,3.763,6.873,9.791,RADIUS] if g.mid else [1.124,6.873,RADIUS])


def panel(g,r0,r1,a,b,depth,m,back,fade):
    r=.5*(r0+r1)
    pairs=[(r0,a),(r0,b),(r1,b),(r1,a)]
    pts=[radius_point(q,t,depth) for q,t in pairs]
    norms=[radius_normal(q,t,back) for q,t in pairs]
    g.poly(pts,m,norms[0],[(q,t*r) for q,t in pairs],norms,fade)


def reflector(g):
    """Individually stained rectangular petals with a machined rim.
    The antenna faces local -X. Both faces use the derivative of the parabola
    so the glint moves continuously as the azimuth drive turns.
    """
    rings=ring_radii(g)
    n=segments(g)
    for k in range(n):
        a,b=tau*k/n,tau*(k+1)/n
        key=int(64*(k+.5)/n)
        for j,(r,s) in enumerate(zip(rings,rings[1:])):
            front=CERAMIC.vary(key*41+j,.077)
            rear=PANEL.vary(key*53+j,.081)
            fade=(.911,.967,1.046,.985) if g.near else (.923,.948,1.,1.)
            if (r>9.2 or not g.mid and j) and key%16 in range(2,7):
                front=AMBER_EDGE
                rear=RUSSET
            panel(g,r,s,a,b,.0,front,False,fade)
            panel(g,r,s,a,b,.161,rear,True,fade)
            if not g.near:continue
            # A narrow return under the join in each pair of petals.
            if k%2==0:
                panel(g,r,s,a,a+.0037,-.015,GRID.tint(.874),False,None)
            if j in (1,3,5):
                panel(g,r+.063,r+.097,a,b,-.013,NICKEL,False,None)
        for r,sign in ((rings[0],-1),(RADIUS,1)):
            u,v=(0.,sign*cos(a),sign*sin(a)),(0.,sign*cos(b),sign*sin(b))
            pts=(radius_point(r,a),radius_point(r,b),radius_point(r,b,.161),radius_point(r,a,.161))
            g.poly(pts,RIM,u,[(r*a,.0),(r*b,.0),(r*b,.161),(r*a,.161)],[u,v,v,u])
    # Cast centre hub at the blind spot.
    g.cyl((1.841,.0,.0),(-.138,.0,.0),1.179,GRID,lod(g,32,13,7),r2=1.161)
    if not g.mid:return
    g.cyl((-.051,.0,.0),(-.231,.0,.0),1.018,AMBER_EDGE,lod(g,32,12,7),r2=.797)
    g.cyl((-.229,.0,.0),(-.296,.0,.0),.721,RIM,lod(g,23,11,7),r2=.667)
    if g.near:
        badge(g,-.301,.0,.0,.952,MONSOON,TANGERINE)
        g.loop(radius_point(RADIUS,.0,.084)[:1]+(.0,.0),X,RADIUS,.132,RIM,n,5)
        for k in range(16):
            t=tau*k/16
            p=radius_point(9.924,t,-.03)
            g.cyl(add(p,(.047,.0,.0)),p,.058,GRID,6)
            g.cyl((-.226,.911*cos(t),.911*sin(t)),(-.266,.911*cos(t),.911*sin(t)),.041,TITANIUM,6)


def cage(g):
    """The back of the reflector is a spatial frame. Straight struts between
    separate rings leave an open triangulated web under every radial rib.
    """
    n=lod(g,24,12,6)
    if not g.mid:
        for i in range(n):
            t=tau*i/n
            g.beam((2.26,1.126*cos(t),1.126*sin(t)),radius_point(RADIUS,t,.189),.212,.238,SPAR)
        return
    levels=[(1.379,2.097),(3.748,1.796),(6.843,1.416),(9.311,.789),(RADIUS,.212)] if g.near else [
            (1.379,2.097),(6.843,1.416),(RADIUS,.212)]
    for k,(r,d) in enumerate(levels[:-1]):
        p=(radius_point(r,.0,d)[0],.0,.0)
        if g.near:
            g.loop(p,X,r,.117 if k<2 else .081,SPAR,n,5)
        else:
            g.loop(p,X,r,.103,SPAR,n,4)
    for i in range(n):
        t=tau*i/n
        q=t+tau/n
        m=AMBER_EDGE if i%(n//4)==0 else SPAR
        for j,((r,dr),(s,ds)) in enumerate(zip(levels,levels[1:])):
            a,b=radius_point(r,t,dr),radius_point(s,t,ds)
            g.beam(a,b,.148-.013*j,.187-.021*j,m)
            if not g.near:
                continue
            c=radius_point(s,t,.071)
            g.beam(a,c,.066,.081,GRID)
            if j<3:
                g.beam(b,c,.084,.085,m)
            if j<2:
                p=radius_point(r,q,dr)
                g.beam(b,p,.061,.071,GRID)
        if g.near:
            p=radius_point(1.379,t,2.122)
            g.beam(p,(2.674,.861*cos(t),.861*sin(t)),.124,.126,SPAR)
    if g.near:
        # Broad radio-frequency feed enters at the service side.
        for s in BOTH:
            path=[(1.279,s*.881,-.616),(1.766,s*1.52,-.934),(.943,s*2.761,-1.841),
                  (-.091,s*4.095,-2.671),(-.728,s*4.889,-3.558)]
            g.cable(path,.103,FERROUS,5)


def horn(g):
    """Receiver, feed horn and triangular outriggers at the focus."""
    n=lod(g,18,9,5)
    x=-FOCAL
    if g.near:
        g.revolved((x-.581,.0,.0),(x+1.382,.0,.0),
                   [(.0,.287),(.121,.487),(.319,.487),(.422,.367),(.541,.281),(.777,.231),(.932,.731),(1.,.758)],
                   [RUSSET,AMBER_EDGE,RUSSET,RIM,MONSOON,SPAR,AMBER_EDGE],n)
        g.cyl((x+1.351,.0,.0),(x+1.397,.0,.0),.659,MONSOON,n)
        g.cyl((x+1.391,.0,.0),(x+1.423,.0,.0),.381,APRON,n)
        g.cyl((x-.548,.0,.0),(x-.739,.0,.0),.123,OBSTRUCTION,11)
        g.loop((x+.087,.0,.0),X,.541,.113,RIM,17,5)
    else:
        g.cyl((x-.47,.0,.0),(x+1.389,.0,.0),.379,TANGERINE,n,r2=.751)
    for i in range(3):
        t=tau*i/3+.517
        tip=(x+.144,.44*cos(t),.44*sin(t))
        for s in BOTH:
            a=t+s*.158
            base=radius_point(8.852,a,-.041)
            if g.mid:
                p=lerp(tip,base,.411)
                g.beam(tip,p,.149,.153,AMBER_EDGE)
                g.beam(p,base,.132,.138,GRID)
                if g.near:
                    g.cyl(add(base,(.153,.0,.0)),add(base,(-.181,.0,.0)),.194,SPAR,8)
            elif s<0:g.beam(tip,base,.216,.224,GRID)
        if g.near:
            a,b=radius_point(8.852,t-.158,-.041),radius_point(8.852,t+.158,-.041)
            for k in range(3):
                g.beam(lerp(tip,a,.268+.239*k),lerp(tip,b,.461+.219*k),.053,.052,GRID)
            g.beam(lerp(tip,a,.769),lerp(tip,b,.772),.073,.089,RIM)
            if i==1:
                g.cable([tip,lerp(tip,a,.55),add(a,(-.21,.0,.0)),radius_point(8.829,t,.314)],.048,INKBLUE,6)


def balance(g):
    """Rear feed cabinet and removable counterweight plates."""
    g.box((2.462,.0,.0),(2.694,3.423,2.427),APRON,.143)
    if not g.mid:return
    g.box((4.349,.0,.0),(1.489,2.67,1.881),MONSOON,.081)
    for s in BOTH:
        g.box((4.863,.0,s*.668),(.294,2.836,.419),AMBER_EDGE)
    if g.near:
        for i in range(5):
            g.box((3.946+i*.214,.0,.0),(.158,2.871,1.986),GRID)
        with g.frame((5.107,.0,.0),180):
            g.sign(-.011,.0,.0,2.428,1.085,SILVERY)
            autograph(g,-.023,.0,.0,.346,INKBLUE,TANGERINE)


def trunnion(g):
    """Azimuth bearing, yoke and caged service winding."""
    x,y,z=PIVOT
    n=lod(g,36,17,9)
    if g.near:
        g.revolved(ZERO,(.0,.0,1.197),[(.0,3.462),(.116,3.733),(.316,3.719),
                   (.421,3.428),(.846,3.391),(.887,3.614),(1.,3.644)],
                   [MONSOON,AMBER_EDGE,GRID,RIM,APRON,SPAR],n)
        for i in range(36):
            with g.frame(yaw=10.*i):
                m=AMBER_EDGE if i%4==0 else TITANIUM
                g.box((3.414,.0,.776),(.128,.206 if i%2 else .109,.518),m,skip=(NX,))
        for s in BOTH:
            g.box((.0,s*2.264,1.621),(4.124,1.471,.91),APRON,.067)
            g.box((-1.865,s*1.647,1.788),(1.211,1.876,1.256),MONSOON,.071)
            for k in range(5):
                g.box((-2.492,s*1.647,1.409+.176*k),(.108,1.462,.079),SPAR,skip=(X,))
        g.cyl((x,-3.691,z),(x,3.691,z),.516,TITANIUM,17)
    else:
        g.cyl(ZERO,(.0,.0,1.263),3.657,SPAR,n,r2=3.538)
    for s in BOTH:
        bottom=(-1.343,s*2.438,1.057)
        bend=(.177,s*2.942,4.031)
        head=(x,s*3.189,z)
        if g.mid:
            g.beam(bottom,bend,1.131,1.987,RUSSET)
            g.beam(bend,head,.988,1.57,AMBER_EDGE)
            g.beam((1.947,s*2.116,1.141),head,.847,1.339,SPAR)
            g.cyl((x,s*2.584,z),(x,s*3.852,z),1.243,MONSOON,lod(g,18,10,6))
            g.cyl((x,s*3.831,z),(x,s*4.019,z),1.032,AMBER_EDGE,lod(g,18,10,6))
        else:
            g.beam(bottom,head,1.278,1.618,AMBER_EDGE)
            g.beam((1.846,s*2.176,1.063),head,1.146,1.41,SPAR)
        if g.near:
            g.cyl((x,s*3.886,z),(x,s*4.098,z),.666,RIM,17)
            g.cyl((x,s*4.083,z),(x,s*4.214,z),.448,TITANIUM,13)
            for j in range(10):
                a=tau*j/10.
                u,v=x+.837*cos(a),z+.837*sin(a)
                g.cyl((u,s*3.992,v),(u,s*4.077,v),.067,TITANIUM,6)
            g.cable([(-2.141,s*1.839,2.116),(-1.928,s*2.989,2.538),
                    (-.167,s*3.449,3.41),(1.162,s*3.894,5.427),(2.131,s*3.718,z-.793)],.089,MERCURY,6)
            for i in range(6):
                a=lerp(bend,head,(i+.5)/7)
                g.beam(add(a,(-.621,s*.488,.0)),add(a,(.427,s*.488,-.31)),.091,.084,PEG)


PEG=aged('d4ac64')


def radar(g):
    g.part()
    trunnion(g)
    with g.frame((.0,.0,VERTEX),pitch=-ELEVATION):
        reflector(g)
        cage(g)
        horn(g)
        balance(g)
