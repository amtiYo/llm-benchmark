"""Sawtooth clerestories, weathered tin roof and interior travelling hoist."""
from volta import *

WIDTH=14.238
END=10.832
EAVE=12.647
RISE=3.47
SLOPE=RISE/(WIDTH*.5)
PITCH=WIDTH*.5
GLARE=Mat('749fa0',.236,.551,.113,5)
GREY=Mat('43656b',.268,.459,.067,5)
PORCELAIN=plaster('c7c0a5')
RIB=aged('6a8880')
TIMBER=aged('50362c')


def span_y(i):
    return -WIDTH+i*PITCH


def height(y,s):
    return EAVE+(y-span_y(s))*SLOPE


def skylight(g,s):
    """Alternating pairs of stained wired-glass lights, with missing panes
    towards the middle of the hall where the old hoist used to be serviced.
    """
    y=span_y(s+1)+.012
    lo,hi=EAVE-.179,EAVE+RISE-.161
    if not g.mid:
        g.box((0.,y,(lo+hi)*.5),(2*END,.137,hi-lo),GREY)
        return
    g.box((0.,y-.031,lo),(2*END,.217,.254),BOILER)
    g.box((0.,y-.014,hi),(2*END,.192,.172),SALTWHITE)
    g.box((0.,y,(lo+hi)*.5),(2*END,.172,.143),RIB)
    count=12
    pitch=(2*END-.218)/count
    for i in range(count):
        x0=-END+.109+i*pitch
        x1=x0+pitch
        missing=0<s<3 and i in (4+s,5+s,7+s)
        if g.near and not missing:
            g.box((x0,y,(lo+hi)*.5),(.086,.203,hi-lo),STEAM,skip=(Z,NZ))
        for j in range(2 if g.near else 1):
            a=lo+(hi-lo)*.5*j
            b=hi if not g.near else a+(hi-lo)*.5
            m=(GLARE if (i+s+j)%3 else GREY).vary(7*s+i+j*241,.173)
            if missing:
                if not g.near or i!=4+s:continue
                with g.frame((x0,y,lo)):
                    u=0.07+.526*noise(i,j)
                    p=[(0,0,a-lo),(pitch*.747,0,a-lo),(pitch*u,0,b-lo-.141),(0,0,b-lo)]
                    g.poly(p,m,Y)
                    g.poly(p,m,NY)
                continue
            g.face(((x0+x1)*.5,y,(a+b)*.5),(pitch,0,0),(0,0,b-a),m,Y)
            g.face(((x0+x1)*.5,y-.027,(a+b)*.5),(pitch,0,0),(0,0,b-a),
                   GREY.tint(1.+.291*noise(i,j)).glow(.211),NY)
        if g.near and not i%3:
            g.box((x0-.076,y-.026,(lo+hi)*.5),(.139,.264,hi-lo+.094),CAST)
    if g.near:
        if s in (1,2):
            lo_x=-END+.109+(4+s)*pitch
            hi_x=lo_x+4*pitch
            for x0,x1 in ((-END,lo_x),(hi_x,END)):
                volume(g,x0,x1,y-.102,y+.04,lo,hi)
        else:
            volume(g,-END,END,y-.106,y+.058,lo,hi)


def sawtooth(g,s):
    a,b=span_y(s),span_y(s+1)
    h=EAVE+RISE
    col=(MACHINERY,STEAM,BOILER,STEAM)[s]
    # Corrugated sheet planes span between four exposed timber portal frames.
    down=(0.,b-a,RISE)
    run=unit(cross(X,down))
    center=(0.,.5*(a+b),.5*(EAVE+h))
    g.beam((0,a,EAVE),(0,b,h),2*END+.159,.267,col,grid=3.071 if g.near else 0)
    if g.near:
        for i in range(5):
            ya=a+PITCH*i/5
            yb=a+PITCH*(i+1)/5
            z=height((ya+yb)*.5,s)
            volume(g,-END,END,ya,yb,z-.427,z+.123)
    skylight(g,s)
    for sign in BOTH:
        # Tilted spandrels close the end walls along the sloping soffit.
        x=(END-.252)*sign
        top=EAVE+RISE-.067
        for side in BOTH:
            v=x+side*.117
            points=[(v,a,EAVE-.151),(v,b,EAVE-.151),(v,b,top)]
            g.poly(points,PORCELAIN if sign==side else BLISTER,mul(X,side))
        g.beam((sign*END,a-.078,EAVE),(sign*END,b+.031,h+.058),.209,.481,SALTWHITE)
        if g.near:
            for i in range(11):
                y=a+.933+(b-a-1.446)*(i+.5)/11
                z=height(y,s)
                mid=(EAVE+z)*.5
                d=z-EAVE-.25
                g.box((x+sign*.146,y,mid),(.141,.093,d),BAY if i%2 else STEAM)
            for i in range(3):
                y=a+PITCH*(i+.5)/3
                volume(g,x-.116,x+.116,y-PITCH/6,y+PITCH/6,EAVE-.156,height(y,s))
    if not g.mid:return
    g.box((0.,a+.081,EAVE-.056),(2*END+.041,.329,.284),TARNISH)
    g.box((0.,b-.067,h+.097),(2*END+.079,.391,.189),LAMINA)
    if g.near:
        for i in range(44):
            x=-END+(i+.5)*(2*END)/44
            p=add((x,a,EAVE),mul(run,.169))
            q=add((x,b,h),mul(run,.169))
            c=col.vary(421*s+i,.15)
            g.beam(p,q,.064,.073,c,up=Z)
            if noise(i,s,947)<.263:
                u,v=lerp(p,q,.511+.387*noise(i,s,61)),lerp(p,q,.912+.076*noise(i,s,88))
                g.beam(u,v,.086,.084,CORROSION)
        for t in (.281,.58,.881):
            # Secondary joists sit against the underside of the roof.
            p=add(lerp((0,a,EAVE),(0,b,h),t),mul(run,-.176))
            g.box(p,(2*END-.419,.136,.213),DUSK)
        if s!=0:
            with g.frame((0.,b-.167,h-.376)):
                g.box((0.,0.,0.),(21.316,.124,.194),MARKER)
    for i,x in enumerate((-9.978,-5.621,.033,5.619,9.977)):
        g.beam((x,a,EAVE-.194),(x,b,h-.194),.184,.292,WORN)
        if not g.near:continue
        g.box((x,(a+b)*.5,EAVE-.531),(.216,PITCH-.103,.211),BOILER)
        for j in range(4):
            y0=a+PITCH*j/4
            y1=a+PITCH*(j+1)/4
            if j%2:y0,y1=y1,y0
            g.beam((x,y0,EAVE-.526),(x,y1,height(y1,s)-.299),.081+.004*(s%2)+.002*(j%2),.136,CAST)
        if i in (1,3):
            strip(g,(x,(a+b)*.5,EAVE-.629),2.884,TUBE if (s+i)%3 else PILOT)


def travelling_beam(g):
    """A cross-bay hoist parked above the generator for maintenance."""
    x,y,z=2.372,-5.91,10.356
    for side in BOTH:
        u=side*9.127
        g.box((u,-2.149,z+.547),(.302,21.393,.414),BOILER)
        if g.near:
            for j in range(4):
                v=-11.723+j*6.047
                g.box((u,v,z+1.123),(.148,.171,1.683),CAST)
    g.box((0.,y,z),(19.747,1.446,.764),BRINE,solid=True)
    if not g.mid:return
    for side in BOTH:
        g.box((0.,y+side*.669,z-.296),(19.933,.297,.223),DUSK)
        g.box((0.,y+side*.693,z+.283),(19.939,.249,.163),MARKER)
    if not g.near:return
    with g.frame((0.,y,z),yaw=-90):
        for side in BOTH:
            g.chevrons(-.729,6.586*side,0.,4.319,.369,MARKER,DUSK,15,.569)
        text(g,-.729,.017,0.,'HOIST   03',.273,DUSK,2.13,3.825)
    g.box((x,y,z-.484),(2.329,1.576,.321),CORROSION,.086)
    g.box((x,y,z-.766),(1.532,1.172,.442),CAST,.046)
    for s in BOTH:
        g.cyl((x-.711,y+.312*s,z-1.078),(x+.711,y+.312*s,z-1.078),.231,BOILER,12)
        for k in range(4):
            u=x+s*(.138+.073*k)
            g.cyl((u,y+.312*s,z-1.078),(u+.05,y+.312*s,z-1.078),.247,RUBBER,12,caps=False)
        for t in BOTH:
            g.cyl((x+t*.43,y+.313*s,z-1.061),(x+t*.377,y+.191*s,z-3.287),.029,IRON,5,caps=False)
    g.box((x,y,z-3.373),(.936,.554,.687),MARKER,.088)
    for s in BOTH:
        with g.frame((x,y+s*.279,z-3.339),yaw=-90 if s>0 else 90):
            g.chevrons(-.004,0.,0.,.779,.398,BRINE,DUSK,7,.411)
    g.cyl((x,y,z-3.592),(x,y,z-3.882),.119,IRON,10)
    g.loop((x,y,z-4.044),Y,.247,.053,CAST,18,6)
    for k in range(2):
        g.sag((x,y+.194*k,z-.641),(-9.581,y+.147*k,z-.228),.042,RUBBER,.896+1.199*k,12,5)


def extractor(g):
    x,y,z=3.916,-7.921,17.42
    h=height(y,0)
    if not g.mid:
        cylinder(g,x,y,h-.211,z,.667,CAST,8)
        return
    g.box((x,y,h-.239),(2.361,1.659,1.821),DUSK,solid=True)
    open_pipe(g,(x,y,z),.617,MACHINERY,h+.257,True)
    cylinder(g,x,y,h+.579,h+.714,.671,LAMINA,12)
    if g.near:
        for s in BOTH:
            g.cyl((x+s*.991,y,h-1.661),(x+s*.991,y,h+.387),.148,CORROSION,8)
        cylinder(g,x,y,h-2.84,h-.812,.536,CAST,12)
        joint(g,(x,y,h-2.341),Z,.538,STEAM)
        for s in BOTH:
            g.box((x,y+s*.844,h-.138),(1.711,.087,.316),WORN)


def roof(g):
    g.part('roof','roof')
    for s in range(4):sawtooth(g,s)
    travelling_beam(g)
    extractor(g)
    roof_service(g)


def roof_service(g):
    """Louvered copper heat exchangers and three drain lines. The two
    service units sit above a solid mount that follows the roof pitch.
    """
    for k,(x,y,s) in enumerate(((-5.614,-10.071,0),(4.16,4.378,2))):
        z=height(y,s)
        a,b=(2.831,1.763) if k==0 else (3.647,1.94)
        g.box((x,y,z+.237),(a,b,1.514),CAST,solid=True)
        if not g.mid:continue
        g.box((x,y,z+.929),(a+.198,b+.161,.197),WORN)
        if not g.near:continue
        g.box((x,y,z+.79),(a+.061,b+.084,.066),BOILER)
        for i in range(7):
            h=z-.232+.144*i
            g.box((x,y-b*.5,h),(a-.173,.133,.079),STEAM if i%3 else LAMINA)
        for s0 in BOTH:
            u=x+s0*(.5*a-.131)
            g.box((u,y,z+.327),(.104,b+.187,1.233),DUSK)
            c=x+s0*.219*a
            cylinder(g,c,y,z+1.019,z+1.133,.562,MUTED,18)
            annulus(g,c,y,z+1.134,.453,.559,CAST,18)
            for i in range(9):
                t=tau*i/9
                p=[add((c,y,z+1.136),polar(r,t+d)) for r,d in
                   ((.081,.0),(.388,.123),(.427,.297),(.128,.439))]
                g.poly(p,STEAM if i%2 else FOLD_GRILLE,Z)
            g.loop((c,y,z+1.132),Z,.469,.036,TARNISH,14,4)
            cylinder(g,c,y,z+1.112,z+1.212,.139,LAMINA,9)
            for i in range(-2,3):
                g.beam((c-.467,y+i*.131,z+1.182),(c+.467,y+i*.131,z+1.182),
                       .019,.021,CAST)
        for i in range(2):
            v=y+.214*i
            tube(g,[(x-.871,v,z+.413),(x-a*.5-.871,v,z+.413),
                    (x-a*.5-.871,v,z-.417)],.087,CORROSION if i==0 else INSULATION,
                 n=7,bends=3,bands=False)
    if g.mid:
        x,y,z=3.916,-7.921,17.42
        cylinder(g,x,y,z-.497,z-.286,.629,MARKER,16 if g.near else 9,cap=False)

FOLD_GRILLE=aged('5d7777')
