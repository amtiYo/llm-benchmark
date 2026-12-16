"""Access through the turbine gallery, its steel return stair and lift landings."""
from volta import *
from shift import personal

WIDTH=3.04
HALF=5.84
RISE=4.2
RUN=11.68
BAY_END=10.169
BACK=14.27
Y0=5.02
Y1=8.06
Y2=11.1
SHEET=aged('546763')
FOLD=aged('3b5155')
WALK=Mat('667574',.746,.319,0,7,.432)
SALT_FLOOR=Mat('adb0a0',.729,.017,0,1,.46)


def pavement(g):
    g.box((0.,0.,-.269),(21.558,28.433,.878),CRETE,grid=2.11 if g.near else 0.,solid=True)
    for p in DYNAMO_POINTS:g.spot(p)
    if not g.mid:return
    g.face((.001,0.,FLOOR+.003),(21.564,0.,0.),(0.,4.47,0.),SALT_FLOOR,Z,grid=2.03)
    for s in BOTH:
        y=s*1.899
        g.face((0.,y,FLOOR+.009),(21.317,0,0),(0,.169,0),MARKER,Z)
        stripe(g,s*9.711,0.,3.572,FLOOR+.013,.326,23,MARKER,DUSK,.647)
        if g.near:
            y=s*1.716
            g.face((0.,y,FLOOR+.009),(21.316,0,0),(0,.054,0),WHITE,Z)
            # Old tram tracks and serrated grating at the drive-through.
            for j in range(2):
                g.face((.021,s*(1.008+j*.061),FLOOR+.011),(21.353,0,0),(0,.038,0),CAST,Z)
            for i in range(19):
                x=(i-9)*1.094
                g.face((x,1.914*s,FLOOR+.012),(.378,0,0),(0,.097,0),IVORY,Z)
                if i%6==0:
                    g.face((x,2.117*s,FLOOR+.008),(.981,0.,0.),(0.,.179,0.),CAST,Z)
                    for n in range(11):
                        g.face((x+.08*(n-5),2.117*s,FLOOR+.011),(.043,0,0),(0,.159,0),DUSK,Z)
            floor_legend(g,(-8.895*s,0.,FLOOR+.012),0 if s==1 else 180,'HALL 07',.289,DUSK)
    if g.near:
        # Saw-cut joints in the topping slab.
        for j in range(5):
            x=(j-2)*4.449
            g.face((x,0.,FLOOR+.002),(.024,0,0),(0,28.42,0),BLISTER,Z)
        for j in (-3,-2,-1,1,2,3):
            y=4.091*j
            g.face((0.,y,FLOOR+.003),(21.53,0.,0.),(0,.026,0),BLISTER,Z)
        for x,y,w,d in ((0.,-6.121,13.61,6.293),(-.029,8.205,13.101,7.621)):
            for s in BOTH:
                g.face((x+s*.5*w,y,FLOOR+.005),(.113,0.,0.),(0,d,0),WASH,Z)
                g.face((x,y+s*.5*d,FLOOR+.006),(w-.144,0.,0.),(0,.136,0),BRINE,Z)
        # Directional arrows land exactly in front of the bottom tread.
        for x in (-7.84,-7.196):
            with g.frame((x,6.54,FLOOR+.013),yaw=-90,pitch=-90):
                arrow(g,0.,0.,0.,.569,.981,MARKER)
        floor_legend(g,(-8.535,6.54,FLOOR+.009),0,'UP',.557,DUSK)
    for i,x in enumerate((-9.841,-5.993,5.993,9.841)):
        for y in (2.271,13.557):
            col=DUSK if y>10 else BOILER
            g.box((x,y,4.421),(.347,.339,8.486),col,solid=True)
            if not g.near:continue
            g.box((x,y,.593),(.697,.641,.887),BLISTER,.031)
            g.box((x,y,1.014),(.606,.587,.113),CAST)
            for z,c in ((1.327,BRINE),(1.639,MARKER),(1.856,IVORY)):
                g.box((x,y,z),(.361,.352,.121),c)
        if g.near:
            g.beam((x,2.273,6.691),(x,4.123,8.286),.168,.181,STEAM)
            g.beam((x,13.552,6.66),(x,11.917,8.221),.174,.182,STEAM)


def plank(g,x0,x1,y0,y1,z,color=WALK):
    """Sandwich-deck construction with transverse steel plate joints."""
    x,y=(x0+x1)*.5,(y0+y1)*.5
    a,b=x1-x0,y1-y0
    g.box((x,y,z-.216),(a,b,.432),SHEET,solid=True)
    if not g.mid:return
    g.face((x,y,z+.003),(a,0,0),(0,b,0),color,Z,grid=1.727 if g.near else 0)
    if g.near:
        n=max(1,round(a/.734))
        for i in range(1,n):
            v=x0+i*a/n
            g.face((v,y,z+.006),(.016,0.,0.),(0.,b-.09,0.),DUSK,Z)
            if i%3==1:
                g.box((v,y,z-.478),(.19,b-.138,.139),DUSK,skip=(Y,NY))
        for s in BOTH:
            v=y+.5*(b-.217)*s
            g.face((x,v,z+.013),(a-.187,0.,0.),(0.,.098,0.),BRINE,Z)
            g.box((x,v,z-.469),(a-.034,.169,.149),CAST)


def land(g,upper):
    z=TRANSFER if upper else MEZZ
    if not upper:
        plank(g,HALF,BAY_END,Y0,Y2,z)
        walkrail(g,line((HALF+.027,Y0+.109),(BAY_END-.078,Y0+.109)),z)
        walkrail(g,line((BAY_END-.069,Y0+.118),(BAY_END-.069,Y2-.119)),z)
        walkrail(g,line((BAY_END-.078,Y2-.121),(HALF+.027,Y2-.121)),z)
        for x in (6.071,9.912):
            for y in (5.236,10.854):
                g.box((x,y,2.169),(.248,.249,4.045),BOILER,solid=True)
                if g.near:
                    for h in (.543,1.061,1.329):
                        g.box((x,y,h),(.279,.276,.196),MARKER if h>.6 else CAST)
        if g.near:
            floor_legend(g,(7.553,8.143,z+.017),90,'02',.569,IVORY)
            for y,s in ((6.541,1),(9.581,-1)):
                with g.frame((7.617,y,z+.022),yaw=90,pitch=-90):
                    arrow(g,0.,0.,0.,s*1.26,.621,SAFETY)
            strip(g,(8.012,8.061,z-.459),1.393,TOPAZ)
        return
    plank(g,-BAY_END,BAY_END,Y2,BACK,z)
    for s in BOTH:
        lo,hi=(HALF,BAY_END) if s>0 else (-BAY_END,-HALF)
        plank(g,lo,hi,2.232,Y2,z)
        walkrail(g,line((lo+.057,2.341),(hi-.059,2.341)),z)
        end=Y2+.01 if s>0 else Y1+.019
        walkrail(g,line(((HALF+.101)*s,2.372),((HALF+.101)*s,end)),z)
        walkrail(g,line(((BAY_END-.103)*s,2.384),((BAY_END-.103)*s,BACK-.143)),z)
        walkrail(g,line(((BAY_END-.131)*s,BACK-.141),(2.262*s,BACK-.141)),z)
        if g.near:
            stripe(g,-.970+4.57*s,12.681,2.638,z+.014,.211,13,BRINE,SALTWHITE)
            floor_legend(g,(s*(7.302 if s<0 else 8.342),6.393,z+.018),90,'03',.791,IVORY)
            strip(g,(s*8.966,5.279,z-.48),1.731,STRIP)
    walkrail(g,line((HALF+.034,Y2+.101),(-HALF-.036,Y2+.101)),z)
    if g.mid:
        g.box((0.,11.161,z-.358),(11.651,.332,.531),STEAM)
    if g.near:
        floor_legend(g,(.086,13.049,z+.017),90,'TOWER',.476,NACRE)
        for x in (-1.574,1.573):
            with g.frame((x,13.115,z+.018),pitch=-90):
                arrow(g,0.,0.,0.,.793,.517,MARKER)
        strip(g,(0.,12.826,z-.469),1.166,TUBE)


def stair(g,upper):
    """A closed feeder flight with a weather-sealed instrument wall below it.
    The second flight is open steel. The narrow end remains clear underneath.
    """
    base=MEZZ if upper else FLOOR
    y=9.58 if upper else 6.54
    with g.frame((0.,y,base),yaw=180 if upper else 0):
        for i in range(20):
            xa,xb=-HALF+.584*i,-HALF+.584*(i+1)
            lo,hi=.21*i,.21*(i+1)
            volume(g,xa,xb,-1.52,1.52,lo-.292 if upper else 0.,hi)
            if not g.mid:continue
            g.face(((xa+xb)*.5,0.,hi),(.584,0,0),(0.,3.04,0.),WALK.vary(i,.159),Z)
            g.face((xa,0.,(lo+hi)*.5),(0.,3.04,0.),(0.,0.,.21),FOLD,NX)
            for s in BOTH:
                v=s*1.52
                g.poly(((xa,v,lo),(xa,v,hi),(xb,v,hi)),DUSK,mul(Y,s))
            if g.near:
                for a,w,col in ((.061,.12,MARKER),(.161,.041,IRON),(.535,.025,FOLD)):
                    g.face((xa+a,0,hi+.004),(w,0,0),(0.,2.737,0.),col,Z)
                g.sign(xa-.004,0,hi-.048,2.716,.076,SALTWHITE)
                for s in BOTH:
                    g.sign(xa-.004,s*1.108,hi-.157,.314,.048,PILOT if not i%4 else DUSK)
        if not g.mid:
            g.face((0.,0.,2.221),(RUN,0.,4.2),(0.,3.039,0.),SHEET,Z)
        if upper:
            g.face((0.,0.,1.819),(RUN,0.,RISE),(0.,WIDTH,0.),FOLD,NZ,grid=2.083 if g.near else 0.)
        else:
            g.face((HALF,0.,RISE*.5),(0.,WIDTH,0.),(0.,0.,RISE),FOLD,X,grid=2.174 if g.near else 0.)
        def point(t,y,h=0.):
            return -HALF+t*RUN,y,t*RISE+h
        for s in BOTH:
            v=1.52*s
            panel=[point(0,v),point(1,v)]
            panel+=([point(1,v,-.281),point(0,v,-.281)] if upper else [(HALF,v,0)])
            g.poly(panel,FOLD if upper else BOILER,mul(Y,s))
            u=s*1.421
            g.beam(point(0,u,.121),point(1,u,.121),.176,.347,CAST)
            g.beam(point(0,u,1.178),point(1,u,1.178),.098,.089,MARKER,.014)
            if not g.mid:continue
            for i in range(9):
                t=i/8
                g.box(point(t,u,.698),(.079,.081,.922),STEAM,skip=(NZ,Z))
                if g.near:
                    if i:
                        g.solid(point(t-.0625,u,.69),(1.463,.142,1.686))
                    g.box(point(t,u,1.12),(.097,.109,.149),DUSK)
                    g.box(point(t,u,.314),(.141,.163,.098),BRINE)
            if g.near:
                for h in (.579,.893):
                    g.beam(point(0,u,h),point(1,u,h),.033,.036,STEEL)
                if upper:
                    g.beam(point(0,1.347*s,-.223),point(1,1.347*s,-.223),.117,.283,IRON)
        if upper and g.near:
            strip(g,(0.,0.,1.793),1.489,TUBE)


def relay_wall(g):
    """Lacquered switchgear doors, end-of-shift checklist and amber meters."""
    with g.frame((1.474,5.017,FLOOR),yaw=90):
        g.box((-.111,0.,.677),(.229,6.513,1.106),IRON,.019,solid=True)
        for j in range(5):
            y=1.244*(2-j)
            h=1.249+.412*j
            g.box((-.064,y,h*.5+.116),(.357,1.202,h),BOILER if j<4 else STEAM,.033)
            if not g.near:continue
            g.sign(-.248,y,h*.5+.126,1.103,h-.115,SHEET)
            for k in range(7):
                g.box((-.26,y,h-.074*k),(.056,.906,.026),DUSK,skip=(X,NZ))
            g.box((-.281,y+.442,.884),(.078,.039,.239),STEEL)
            g.sign(-.259,y-.12,.866,.688,.292,DUSK)
            text(g,-.262,y-.12,.871,'RT '+str(45+j),.108,IVORY,1.851,3.375)
            g.scuff(-.258,y,.516,1.073,.358,TARNISH,j,13)
            for k in range(3):
                g.box((-.273,y-.245+.214*k,.565),(.091,.088,.054),PILOT if k==j%3 else BAY)
            if j in (3,4):
                dial(g,(-.324,y-.166,1.484),.224,34*j)
                dial(g,(-.324,y+.26,1.44),.149,14*j)
        if g.near:
            g.box((-.161,-3.622,1.691),(.361,.898,2.267),MARKER,.052)
            g.sign(-.346,-3.622,1.971,.767,.961,DUSK)
            work_badge(g,-.351,-3.623,2.085,.467)
            text(g,-.352,-3.622,1.676,'07',.193,SALTWHITE,2.113,3.46)


def decks(g):
    g.part('base','base')
    pavement(g)
    personal(g,False)
    g.part('lower','roof')
    stair(g,False)
    land(g,False)
    if g.mid:relay_wall(g)
    g.part('upper','roof')
    stair(g,True)
    land(g,True)
    personal(g,True)
