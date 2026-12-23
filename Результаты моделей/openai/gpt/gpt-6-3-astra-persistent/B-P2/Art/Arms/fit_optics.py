"""MX/3 companion optic. The clear aperture sits behind one reflex sight."""
from fit_hardware import *

FOLD=(0.,2.08,-2.731)
ARC=104.
REAR=-6.637
MOUNT=-2.783

def bezel(g,key,x,r,w,h,ang=0.,light=.9,n=42):
    """Etched text around the rear-facing focus bezel."""
    if g.low:return
    x0,y0,x1,y1=MARK[key]
    with g.group(rot=(0,0,ang)):
        for j in range(n):
            t=j/n;u=(j+1)/n
            a=(t-.5)*w/r;b=(u-.5)*w/r
            uv=[(mix(x0,x1,t),y1),(mix(x0,x1,u),y1),(mix(x0,x1,u),y0),(mix(x0,x1,t),y0)]
            points=[(x,(r+s*h)*sin(p),(r+s*h)*cos(p)) for p,s in [(a,-.5),(b,-.5),(b,.5),(a,.5)]]
            g.face(points,NX,WHITE.tint(light),uv)

def magnifier_base(g,key=0):
    """Stationary shoes, side catch and hinge fork."""
    axis_y,axis_z=FOLD[1:]
    bottom=-5.58 if key==0 else -4.58
    base=OIL
    rail_mount(g,MOUNT,bottom,4.637,width=3.817,side=-1,label=False)
    high=axis_z-.327
    top=bottom+.84
    # Lowered shoulders leave clearance for the lock and moving yoke.
    shoe=[(-1.831,top-.073),(1.691,top-.073),(2.643,top+.142),
          (2.674,high-.139),(1.341,high+.123),(.877,top+.393),
          (-1.112,top+.393),(-1.861,top+.144)]
    profile(g,'x',shoe,-5.071,-.476,base,b=.073)
    plate_base=bottom+.643
    fork=[(.546,plate_base),(1.934,plate_base),(2.631,plate_base+.319),
          (2.794,axis_z+.104),(2.576,axis_z+.523),(2.194,axis_z+.719),
          (1.761,axis_z+.651),(1.421,axis_z+.336),(1.337,axis_z-.113),(.646,plate_base+.667)]
    for start,end in ((-5.027,-4.119),(-1.391,-.497)):
        profile(g,'x',fork,start,end,BLACK,b=.069,r=.091,steps=2)
        cyl(g,'x',((start+end)*.5,axis_y,axis_z),.721,end-start+.112,SMOKE,b=.073,n=20)
    cyl(g,'x',(MOUNT,axis_y,axis_z),.447,4.937,DARK,b=.046,n=16)
    screw(g,NX,(-5.195,axis_y,axis_z),r=.411,m=STEEL,kind='torx',out=.087,ring=True,angle=-17)
    screw(g,X,(-.313,axis_y,axis_z),r=.371,m=STEEL,kind='hex',out=.063)
    # Left latch and small return spring.
    box(g,(MOUNT,-1.534,top+.269),(3.798,1.173,.539),GUN,b=.084,r=.147,steps=2)
    if g.low:return
    for side in (-1,1):
        for j in range(2):
            xx=MOUNT+(-1.611+3.173*j)
            screw(g,mul(Y,side),(xx,1.92*side,bottom+.511),r=.259,m=OIL,kind='hex',out=.041,angle=21.+j*14.)
    for j in range(2):
        xx=MOUNT-1.024+j*2.117
        cyl(g,'z',(xx,-1.413,top+.431),.26,.367,BLACK,b=.049,n=12)
        screw(g,Z,(xx,-1.413,top+.619),r=.197,m=STEEL,kind='torx',out=.047)
    cyl(g,'x',(MOUNT,-1.953,top+.333),.34,2.127,BLACK,b=.071,n=18)
    for j in range(5):cyl(g,'x',(MOUNT-.677+j*.338,-1.953,top+.333),.387,.153,GUN,b=.041,n=16)
    box(g,(-5.072,-1.133,top+.229),(.194,1.477,.567),DULL,b=.067,r=.149,axis='x')
    mark(g,'fitQD',(-5.194,-1.149,top+.244),1.116,.321,'back',m=WHITE.tint(.777))
    if key==0:
        mark(g,'fitIndex',(-2.717,2.709,-3.783),2.971,.392,'r',m=WHITE.tint(.791))
    for j in range(7):
        xx=-4.611+j*.623
        box(g,(xx,2.668,top+.234),(.247,.114,.341),GUN,b=.047)
    box(g,(-5.139,1.646,axis_z+.239),(.039,.147,.089),ORANGE,b=.013)

def adjustment(g,x,n,ang,hero):
    with g.group(rot=(0,0,ang)):
        cyl(g,'z',(x,0,2.139),.794,.462,BLACK,b=.079,n=20)
        knurl(g,'z',(x,0,2.461),.723,.384,OIL,n=n)
        if g.low:return
        screw(g,Z,(x,0,2.659),r=.471,m=STEEL,kind='slot',out=.121,angle=26)
        tube(g,'z',(x,0,2.667),.677,.569,.123,SMOKE,b=.023,n=18)
        for j in range(10):
            with g.group(at=(x,0,2.713),rot=(0,j*36.,0)):
                box(g,(.633,0,.03),(.106,.037,.019),SALT if j else ORANGE)
        if hero:
            box(g,(x,.63,2.321),(.089,.236,.319),ORANGE,b=.026)

def magnifier(g):
    """Open optic with a second recessed baffle. Its tapered shadow catches
    the reflex hood around the edges so there is only one clear sight picture.
    """
    if g.low:
        tube(g,'x',(-3.2,0,0),2.112,1.143,6.35,BLACK,n=22)
        tube(g,'x',(-5.774,0,0),2.397,1.685,1.72,SMOKE,n=24)
        tube(g,'x',(-.791,0,0),2.213,1.143,1.523,BLACK,n=22)
        for xx in (-6.257,-5.514):tube(g,'x',(xx,0,0),2.44,2.297,.214,FLAT,n=18)
    else:
        rear=[(-6.583,1.824),(-6.583,2.237),(-6.519,2.307),(-6.233,2.313),
              (-6.119,2.237),(-5.933,2.237),(-5.831,2.284),(-4.689,2.284),
              (-4.571,2.116),(-4.483,2.039),(-4.357,2.039),(-4.283,2.104),
              (-.913,2.104),(-.873,2.057),(-.753,2.057),(-.699,2.147),(-.357,2.147),
              (-.133,1.997),(-.133,1.528),(-.24,1.458),(-.681,1.458),(-.846,1.486),
              (-2.141,1.589),(-4.423,1.677),(-5.769,1.677),(-6.481,1.693)]
        lathe(g,'x',O,rear,BLACK,n=54,closed=True,bands={
            0:OIL,1:SMOKE,2:FLAT,3:DARK,4:SLOT,5:STEEL,6:FLAT,7:OIL,8:STEEL,
            9:SLOT,10:OIL,11:SMOKE,12:STEEL,13:DARK,14:GUN,15:DARK,16:STEEL,17:BLACK,
            18:GUN,19:VIOLET,20:BLUE,21:SLOT.tint(.439),22:SLOT.tint(.421),23:SLOT.tint(.533),24:SAGE,25:VIOLET})
        # The front aperture defines the limiting cone for both receiver heights.
        tube(g,'x',(-.258,0,0),1.589,1.314,.393,BLACK,b=.037,n=52,inside=SLOT,rear=SAGE)
        tube(g,'x',(-.631,0,0),1.511,1.355,.086,SAGE,b=.018,n=52,inside=VIOLET,rear=BLUE)
        # Clear rear recess. Surface is an annular reflection, not an opaque lens.
        tube(g,'x',(-6.486,0,0),1.874,1.691,.243,VIOLET,b=.021,n=54,inside=SAGE)
        tube(g,'x',(-6.539,0,0),1.766,1.72,.143,BLUE,b=.021,n=54,inside=VIOLET)
        tube(g,'x',(-6.584,0,0),2.301,2.229,.107,OIL,b=.026,n=52)
        tube(g,'x',(-5.489,0,0),1.705,1.622,.133,SLOT,b=.026,n=50,inside=DARK)
        for j in range(6):
            rr=1.627-j*.026
            xx=-4.116+j*.491
            tube(g,'x',(xx,0,0),rr+.128,rr-.043,.12,SLOT.tint(.654),b=.024,n=44,inside=SLOT.tint(.429))
        # Lettered, rubberized diopter collar, with recessed drive grooves.
        bezel(g,'fit3x',-6.596,2.046,4.127,.316,light=.879)
        bezel(g,'fitEye',-6.596,2.027,3.546,.251,ang=180.,light=.833)
        for side in (-1,1):
            with g.group(rot=(0,0,side*90)):
                for j in range(6):
                    with g.group(rot=(0,0,(j-2.5)*7.247)):
                        box(g,(-6.598,0,2.016),(.039,.079,.153 if j in (0,5) else .096),SALT,b=.012)
        for j in range(22):
            with g.group(rot=(0,0,j*360/22)):
                box(g,(-5.311,0,2.307),(1.063,.417,.193),FLAT,b=.064,r=.171,steps=2)
                if j%4==0:box(g,(-5.311,0,2.404),(.547,.083,.044),GUN,b=.017)
        for j in (0,5,11,16):
            with g.group(rot=(0,0,j*360/22)):
                box(g,(-6.319,0,2.331),(.233,.133,.066),ORANGE if not j else SALT,b=.021)
        tube(g,'x',(-4.436,0,0),2.171,2.036,.223,GUN,b=.023,n=36)
        tube(g,'x',(-1.17,0,0),2.197,2.036,.224,BLAST,b=.021,n=34)
        for ang in (-25.,38.,72.):
            with g.group(rot=(0,0,ang)):
                box(g,(-2.834,0,2.099),(2.639,.477,.183),BLACK,b=.047,r=.177,steps=2)
        stencil(g,'fit3x',-2.721,2.137,2.647,.39,ang=25.,color=.816)
        stencil(g,'fitCanID',-2.721,2.136,2.437,.211,ang=-21.,color=.658)
        stencil(g,'fitArc',-2.721,2.136,2.437,.319,ang=183.,color=.776)
        # Irregular, tapered ghost reflections on the inner bevel. Keep all
        # of them well outside the clear cone for both receiver heights.
        ghost=BLUE._replace(metal=.31,glow=.147)
        dusk=SAGE._replace(metal=.34,glow=.089)
        rose=VIOLET._replace(c=(81,53,64),metal=.43,glow=.082)
        for start,end,m,x,r,w in [(-83.,-11.,ghost.tint(1.47),-6.623,1.661,.034),
                                    (-64.,-29.,ghost.tint(1.89),-6.631,1.654,.013),
                                    (108.,151.,dusk.tint(1.37),-6.602,1.665,.043),
                                    (-151.,-87.,rose.tint(1.61),-6.599,1.671,.028),
                                    (-122.,19.,dusk,-.492,1.322,.043),
                                    (54.,148.,ghost,-.497,1.335,.031)]:
            for j in range(24):
                def edge(k,out):
                    t=k/24.
                    a=math.radians(mix(start,end,t))
                    h=r+w*(out-.25)*(.018+.982*sin(pi*t))+.007*cos(5.3*a)
                    return (x,h*sin(a),h*cos(a))
                power=.368+.632*sin(pi*(j+.5)/24.)
                g.face([edge(k,h) for k,h in ((j,0),(j+1,0),(j+1,1),(j,1))],NX,m.tint(power))
    adjustment(g,-2.866,16,.0,False)
    adjustment(g,-2.433,14,-90.,True)
    with g.group(at=FOLD):
        # The movable knuckle sits between the two fixed cheeks.
        cyl(g,'x',(-2.758,0,0),.724,2.471,OIL,b=.073,n=22)
        if not g.low:
            for xx in (-3.81,-3.492,-2.017,-1.731):
                tube(g,'x',(xx,0,0),.781,.684,.171,STEEL,b=.033,n=22)
    yoke=[(.081,-1.871),(.118,-2.316),(1.931,-3.316),(2.501,-3.056),
          (2.53,-2.421),(1.957,-2.01),(1.136,-1.311)]
    profile(g,'x',yoke,-3.843,-1.69,BLACK,b=.085,r=.133,steps=2)
    if not g.low:
        for xx in (-3.341,-2.247):
            screw(g,Y,(xx,2.179,-1.994),r=.267,m=STEEL,kind='torx',angle=42)
        box(g,(-2.836,1.143,-2.517),(1.317,.733,.237),DARK,b=.061)
