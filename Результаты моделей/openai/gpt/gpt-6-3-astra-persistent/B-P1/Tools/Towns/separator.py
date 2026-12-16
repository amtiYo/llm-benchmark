"""Steam field. Salt-stained knock-out drums and the twin return headers."""
from volta import *

CELL=((3.83,5.26,15.48,2.195),(-4.938,-7.26,13.58,1.951))
POLLEN=aged('e5a331')
BONE=aged('dbd4b8')
AGED_MINT=aged('689691')
CLOVER=aged('296665')
MILL=aged('733725')
FERRIC=aged('914a31')


def works_pad(g):
    g.part('base','base')
    for p in YARD_POINTS:g.spot(p)
    g.box((0.,0.,-.16),(20.437,23.221,.66),CRETE,grid=2.76 if g.near else 0.,solid=True)
    if g.mid:
        for s in BOTH:
            y=s*1.67
            g.face((0.,y,.177),(20.216,0,0),(0.,.162,0.),MARKER,Z)
            g.face((0.,y+s*.131,.177),(20.216,0,0),(0.,.057,0.),SALTWHITE,Z)
            stripe(g,-9.613*s,0.,3.069,.181,.234,21,MARKER,CAST)
            if g.near:
                for i in range(7):
                    x=-9.746+3.263*i
                    if s>0:g.face((x,0.,.173),(.036,0,0),(0.,23.182,0.),BLISTER,Z)
                    g.face((x,y,.179),(.629,0,0),(0.,.167,0.),IVORY,Z)
                for i in range(3):
                    v=(i*3.94+2.831)*s
                    g.face((0.,v,.174),(20.4,0,0),(0.,.024,0.),BLISTER,Z)
                floor_legend(g,(-8.719*s,0.,.183),0 if s==1 else 180,'STEAM',.399,FOLD_PAD)
        for i,(x,y,z,r) in enumerate(CELL):
            annulus(g,x,y,.177,r+.626,r+.729,BRINE,36)
            annulus(g,x,y,.176,r+.839,r+.88,SALTWHITE,36)
    # A battered drive entrance. Break the left return at the rear gate.
    for k in range(4):
        s,t=(1 if k%2 else -1),(-1 if k<2 else 1)
        x,y=s*9.144,t*2.83
        if k!=1:
            g.box((x,y,.512),(.926,2.178,.716),BLISTER,.089,solid=True)
            g.box((x,y,1.161),(.537,2.049,.846),LIME,.06,solid=True)
            if g.mid:
                with g.frame((x,y,0.),yaw=180 if s>0 else 0):
                    g.chevrons(-.279,0,1.069,1.871,.387,BRINE,DUSK,15,.581)
                    g.box((0.,t*.743,1.627),(.217,.219,.141),CAST)
                    g.box((0.,t*.743,1.748),(.151,.153,.143),PILOT)
        elif g.mid:
            g.box((x,y,.283),(.817,2.016,.246),BLISTER,.023)
    for x,y,w in ((-8.061,11.154,3.777),(5.171,11.161,8.885),
                  (5.461,-11.133,7.486),(-6.14,-11.073,6.874)):
        g.box((x,y,.717),(w,.514,1.141),BLISTER,.052,solid=True)
        if g.near:
            g.box((x,y,1.241),(w+.087,.617,.171),CRETE)
            for i in range(int(w/1.211)):
                v=x-.5*w+.634+1.193*i
                g.box((v,y,.726),(.128,.544,.68),MOSS)

FOLD_PAD=plaster('5a6461')


def stain(g,r,z0,z1,seed,c):
    """Pitted oxide bands under condensate joints. Use many small tapered
    polygons so the rust and the identifying paint follow the cylindrical shell.
    """
    for i in range(27):
        t=tau*(i+.411)/27+seed
        f=lambda k:noise(i,seed,k)
        w=.013+.032*f(18)
        z=z0+(z1-z0)*(.082+.903*f(81))
        h=min(z-z0,.284+f(63)*1.412)
        coat=c if f(29)>.251 else WORN
        p=[polar(r+.026,t-w,z),polar(r+.027,t+w,z),polar(r+.028,t+w*.916,z-.341*h),
           polar(r+.028,t-w*.213,z-h)]
        g.poly(p,coat,polar(1,t),tints=(1.017,.81,.876,1.141))
        if i%2==0:
            a=t-.036
            q=[polar(r+.024,a,z),polar(r+.025,a+.011,z-.033*h),polar(r+.027,a-.007,z-1.071*h)]
            g.poly(q,c,polar(1,a))


def tank_skin(g,r,height_,second):
    n=choose(g,32,14,9)
    col=BONE if second else POLLEN
    alternate=CLOVER if second else MACHINERY
    z0=1.317
    z1=height_-3.661
    top=height_-1.054
    if g.near:
        # Rounded crown and knuckle at the transition into the skirt.
        profile=[(.836,r*.698),(1.209,r*.833),(1.654,r*.956),(2.076,r),
                 (2.711,r),(2.906,r),(3.561,r),(z1-1.79,r),(z1-.611,r),
                 (z1-.41,r),(z1,r),(z1+.271,r*.984),(z1+.692,r*.934),
                 (z1+1.258,r*.821),(top-.716,r*.651),(top-.281,r*.469),(top,r*.282)]
        mats=[CAST,TARNISH,BOILER,alternate,BONE,alternate,col,BONE,alternate,col,col,
              col,alternate,alternate,FERRIC,CAST]
        g.revolved(ZERO,(0,0,1.),profile,mats,n,caps=False)
        stain(g,r,3.733,z1-2.096,12 if second else 9,TARNISH if second else CORROSION)
    else:
        g.cyl((0.,0.,1.041),(0.,0.,z1),r,col,n)
        g.cyl((0.,0.,z1-.046),(0.,0.,top),r,alternate,n,r2=.583)
        if g.mid:
            cylinder(g,0,0.,z1-1.781,z1-.472,r+.011,BONE,n,cap=False)
    open_pipe(g,(0.,0.,height_),r*.259,MACHINERY if second else CAST,top-.239,True)
    cylinder(g,0,0,FLOOR,1.112,r*1.134,BLISTER,n)
    # Four boxes closely follow the tank, preserving a narrow service gap.
    if g.near:
        for a in range(4):
            with g.frame(yaw=45.*a):
                volume(g,-r*.899,r*.899,-r*.457,r*.457,FLOOR,z1+.883)
        volume(g,-r*.486,r*.486,-r*.486,r*.486,z1+.81,top)
    for z,col2 in ((1.064,CAST),(3.531,CORROSION),(z1,CAST)):
        if not g.mid and z<2:continue
        cylinder(g,0,0,z-.088,z+.079,r*1.045,col2,n,cap=False)
    if g.near:
        for i in range(12):
            with g.frame(yaw=30.*i):
                g.box((r*.926,0.,1.454),(.245,.264,.865),BOILER)
                cylinder(g,r*1.021,0.,1.067,1.267,.087,LAMINA,6)
        for k in range(3):
            z=4.611+k*(z1-6.718)*.469
            cylinder(g,0,0,z-.053,z+.042,r+.043,IRON,n,cap=False)


def collar(g,r,h,second):
    """Narrow inspection platform, steel toe plate and break for the ladder."""
    z=h-3.407
    n=choose(g,36,16,10)
    r0=r-.094
    r1=r+.736
    sector(g,r0,r1,z-.186,z,0.,tau,CAST,n,top=IRON)
    if not g.mid:return
    g.solid((0.,0.,z-.077),(r*1.75,r*1.75,.157))
    if g.near:
        circular_volume(g,r0,r1,z-.173,z,12,cover=True)
    a=.196
    line_=circular(0.,0.,r1-.058,a,tau-a,n)
    edge(g,line_,z+.912,z+.982,.026,MARKER)
    edge(g,line_,z+.912,z+.982,-.019,MARKER,True)
    if g.near:
        edge(g,line_,z+.477,z+.519,.023,CORROSION)
    for i in range(13):
        t=a+(tau-a*2)*i/12
        g.box(polar(r1-.069,t,z+.491),(.059,.063,1.012),BRINE)
        if g.near and i%2==0:
            g.beam(polar(r-.036,t,z-.83),polar(r1-.116,t,z-.151),.113,.092,FERRIC)
    if g.near:
        for s in BOTH:
            g.box((r+.624,.316*s,(1.043+z)*.5),(.082,.091,z+.447),BRINE)
        for i in range(29 if second else 33):
            v=1.108+.327*i
            g.box((r+.613,0.,v),(.051,.607,.046),IRON,skip=(Y,NY))
        for i in range(4):
            v=2.224+i*(z-2.763)/4
            for s in BOTH:
                g.box((r+.226,.319*s,v),(.831,.126,.088),CAST)


def number(g,r,h,second):
    z=6.511 if second else 8.594
    with g.frame((0.,0.,z),yaw=-21. if second else 19.):
        # A stencil on a flat plate clamped across the two old stiffeners.
        g.box((-r+.071,0.,0.),(.291,2.787,2.519),CLOVER if not second else MILL)
        if not g.mid:return
        g.sign(-r-.087,0.,1.022,2.61,.193,POLLEN)
        text(g,-r-.09,.019,.136,'02' if second else '01',1.281,SALTWHITE,2.116,3.792,.981)
        if g.near:
            text(g,-r-.091,0.,-.839,'SEPARATOR',.213,BONE,1.746,3.451)
            for s in BOTH:
                g.box((-r+.198,1.116*s,.021),(.631,.193,2.179),DUSK)
                for t in BOTH:
                    g.cyl((-r-.107,1.116*s,.984*t),(-r-.192,1.116*s,.984*t),.074,IRON,6)
    if g.near:
        with g.frame(yaw=155 if second else -121):
            x=-r
            g.cyl((x+.094,0.,2.037),(x-.145,0.,2.037),.563,CAST,16)
            disc(g,x-.149,0.,2.037,.447,DUSK,15)
            disc(g,x-.151,0.,2.037,.319,SPRAY,15)
            g.loop((x-.137,0.,2.037),X,.379,.049,BRASS,16,5)
            for s in BOTH:
                g.box((x-.186,.233*s,2.037),(.078,.039,.614),DUSK)


def vessel(g,i):
    x,y,z,r=CELL[i]
    g.part(YARD_PARTS[1+i],'wall')
    with g.frame((x,y,0.)):
        tank_skin(g,r,z,i)
        with g.frame(yaw=64. if not i else -139.):
            collar(g,r,z,i)
        number(g,r,z,i)
        rain_lines(g,r,z,i)
        # Condensate drain cart and its descending outlet. Keep the two
        # plant components independent when one part of the site is lost.
        angle=16. if not i else -42.
        with g.frame(yaw=angle):
            distance=r+1.739
            tube(g,[(r-.214,0.,6.403),(distance,0.,6.403),(distance,0.,.163)],.379,
                 MILL if i else BOILER,n=choose(g,11,6,4),bends=4 if g.near else 2,bands=g.near,solid=True)
            if g.mid:
                cylinder(g,distance,0.,FLOOR,.521,.627,BLISTER,12)
                if g.near:
                    joint(g,(distance,0.,1.172),Z,.371,CAST)
                    with g.frame((distance,0.,1.916),yaw=90):
                        g.cyl((.019,0.,0.),(-.519,0.,0.),.211,STEAM,9)
                        handwheel(g,(-.624,0.,0.),NX,.314,VERMILION)
                        dial(g,(-.417,0.,.526),.173,-17.+i*58)
                        g.cyl((-.214,0.,.526),(-.384,0.,.526),.067,CAST,6)


def receiver(g):
    """Low, saddle-mounted receiver with a ring of old bolted inspection doors."""
    with g.frame((-5.057,7.926,0.)):
        g.solid((0.,0.,2.218),(6.529,2.769,2.694))
        for s in BOTH:
            x=s*2.071
            g.box((x,0.,.646),(.866,3.41,.959),CRETE,.068,solid=True)
            g.box((x,0.,1.236),(.516,3.086,1.071),BAY)
        g.cyl((-2.974,0.,2.284),(2.974,0.,2.284),1.497,CLOVER,choose(g,18,10,7))
        for s in BOTH:
            with g.frame(yaw=180 if s>0 else 0):
                n=choose(g,18,9,6)
                g.cyl((-2.918,0.,2.284),(-3.621,0.,2.284),1.486,STEAM,n,r2=.822)
                if not g.mid:continue
                g.cyl((-3.581,0.,2.284),(-3.826,0.,2.284),.766,CAST,n)
                disc(g,-3.831,0.,2.284,.609,BOILER,n)
                g.cyl((-2.914,0.,2.284),(-3.049,0.,2.284),1.56,LAMINA,n)
                if g.near:
                    text(g,-3.836,0.,2.297,'03',.389,BONE,2.146,3.892)
                    for i in range(10):
                        p=(-3.807,.688*sin(tau*i/10),2.284+.688*cos(tau*i/10))
                        g.cyl(p,add(p,(-.094,0.,0.)),.063,STEEL,6,smooth=False)
                    for i in range(3):
                        x=-1.916+.236*i
                        g.cyl((x,0.,2.284),(x+.114,0.,2.284),1.516,BONE if i!=1 else MARKER,n,caps=False)


def rack(g):
    """High and low loops, two outlets, insulated lagging and tripod supports."""
    x=.292
    points=[(-5.141,7.926,3.033),(-5.141,7.926,5.641),(x,7.926,5.641),
            (x,-7.876,5.641),(5.316,-7.876,5.641),(5.316,-7.876,.163)]
    if not g.mid:
        for i,(a,b) in enumerate(zip(points,points[1:])):g.cyl(a,b,.483+.024*(i%2),CORROSION,6)
        return
    tube(g,points,.483,CORROSION,n=choose(g,12,8,6),bends=5 if g.near else 3,bands=g.near,solid=True)
    for s in BOTH:
        y=s*2.913
        g.box((x-.431,y,.493),(2.987,.837,.723),BLISTER,.036,solid=True)
        g.box((x-.411,y,4.956),(2.918,.456,.366),BOILER,solid=True)
        for side in BOTH:
            u=x-.421+side*1.181
            g.box((u,y,2.887),(.321,.389,4.321),BRINE,solid=True)
            if g.near:
                for j in range(3):
                    g.box((u,y,1.107+j*.486),(.333,.401,.193),DUSK)
                g.beam((u,y,3.736),(x-.378,y,4.879),.197+.007*side,.157,STEAM)
        if g.near:
            g.box((x-.421,y,5.581),(2.929,.264,1.652),DUSK)
            with g.frame((x-.421,y,5.572),yaw=90 if s<0 else -90):
                text(g,-.137,0,0.,'STEAM',.391,IVORY,2.13,3.667)
    trestle_skin(g)
    receiver_console(g)
    if not g.near:return
    tube(g,[(-7.321,7.787,3.457),(-7.321,7.787,4.372),(-7.321,5.889,4.372),
            (-.657,5.889,4.372),(-.657,-5.985,4.372),(6.697,-5.985,4.372),(6.697,-5.985,.184)],
            .231,INSULATION,n=9,bends=3,solid=True,bands=False)
    for y in (-4.811,1.613,5.16):
        joint(g,(-.657,y,4.372),Y,.236,CAST)
    with g.frame((-.347,0.,4.174)):
        g.box((-.095,0.,0.),(.362,5.791,.496),DUSK)
        g.chevrons(-.281,0.,0.,5.469,.328,MARKER,SALTWHITE,23,.521)
        strip(g,(-.073,0.,-.236),2.474,PILOT)


def reducing_station(g):
    if not g.mid:return
    for i,(x,y,r) in enumerate(((5.316,-7.876,.474),(6.697,-5.985,.223))):
        turret_base(g,x,y,.653,r+.426,24+i)
        if i and not g.near:continue
        with g.frame((x,y,1.941),yaw=-90):
            g.cyl((-.629,0.,0.),(.246,0.,0.),r*.637,BOILER,9)
            if not g.near:continue
            handwheel(g,(-.891,0.,0.),NX,.392,VERMILION if not i else BRINE)
            g.cyl((-.317,0.,-.071),(-.317,0.,.526),.103,STEEL,9)
            g.cyl((-.316,0.,.526),(-.678,0.,.526),.098,CAST,9)
            dial(g,(-.68,0.,.534),.208,41.-53*i)
    if g.near:
        for x in (4.013,7.689):
            g.box((x,-7.25,.693),(.456,4.483,1.149),BLISTER,.063,solid=True)
            g.box((x,-7.246,1.274),(.539,4.547,.136),MOSS)
            g.box((x,-7.223,1.739),(.063,4.478,.098),BRINE)
            for s in BOTH:
                g.box((x,-7.251+s*2.174,1.483),(.082,.076,.541),CAST)


def wellhead(g):
    works_pad(g)
    if g.near:sump(g)
    for i in range(2):vessel(g,i)
    g.part('pipes','wall')
    receiver(g)
    rack(g)
    reducing_station(g)


def trestle_skin(g):
    """Cold rolled gate label and the valve station for the return header."""
    x=-1.674
    g.box((x,0.,5.491),(.286,5.971,1.243),BOILER,solid=True)
    for s in BOTH:
        y=s*2.761
        g.box((-1.442,y,5.416),(.714,.167,1.464),CAST)
        g.beam((x,y,4.931),(-1.266,s*2.913,3.682),.139,.173,DUSK)
    if not g.near:return
    g.sign(x-.149,0.,5.485,5.521,1.043,DUSK)
    g.sign(x-.152,0.,5.938,5.46,.103,POLLEN)
    text(g,x-.154,.29,5.564,'STEAM FIELD',.431,IVORY,2.035,3.438,.969)
    text(g,x-.156,.231,5.174,'ACCESS  07',.159,MARKER,1.991,3.743,1.069)
    work_badge(g,x-.158,-2.262,5.437,.654)
    strip(g,(x-.139,0.,4.891),2.671,PILOT)
    for s in BOTH:
        y=s*2.611
        for z in (5.186,5.799):
            g.cyl((x-.133,y,z),(x-.201,y,z),.053,STEEL,6,smooth=False)
        # Through flanges and a cap plate either side of the main riser.
        for t in BOTH:
            y=s*2.913+t*.214
            g.cyl((.292,y,5.641),(.292,y+t*.067,5.641),.616,CAST,14)
            for i in range(8):
                p=(.292+.542*sin(tau*i/8),y,5.641+.542*cos(tau*i/8))
                g.cyl(add(p,(0,-.021*t,0)),add(p,(0,.132*t,0)),.041,LAMINA,6,smooth=False)
        g.box((-.073,2.909*s,6.382),(2.921,.411,.117),BRINE)


def receiver_console(g):
    with g.frame((-3.614,3.473,0.),yaw=58):
        g.box((0.,0.,.441),(.986,2.637,.57),BLISTER,.044,solid=True)
        g.box((.021,0.,1.183),(.742,2.334,1.416),BOILER,.066,solid=True)
        g.box((-.046,0.,1.891),(.961,2.515,.148),STEAM,.029)
        if not g.near:return
        g.sign(-.354,0.,1.279,2.153,.954,CAST)
        for k in range(3):
            y=(k-1)*.706
            g.sign(-.359,y,1.291,.681,.869,DUSK)
            dial(g,(-.448,y,1.446),.196,-23+k*44.)
            for i in range(4):
                g.box((-.389,y+.127*(i-1.5),1.113),(.081,.087,.067),PILOT if k==i else BOILER)
            for i in range(3):
                g.sign(-.366,y,.982-.024*i,.437,.012,TARNISH)
        g.sign(-.499,0.,.463,1.821,.364,CAST)
        text(g,-.504,0.,.481,'HOT RETURN',.151,SALTWHITE,1.947,3.672)
    for j in range(3):
        x=-4.042+j*.331
        tube(g,[(x,3.738,.914),(x,4.718,.914),(x,4.718,2.526),(x,7.043,2.526)],
             .11 if j!=1 else .126,(CORROSION,STEAM,INSULATION)[j],n=7 if g.near else 5,
             bends=3 if g.near else 1,bands=False)
    if g.near:
        g.box((-3.698,4.704,1.814),(1.428,.337,.159),CAST)
        for s in BOTH:
            g.box((-3.694+s*.604,4.694,1.143),(.174,.231,1.926),CAST)


def rain_lines(g,r,h,second):
    """Instrument conduits, upper service rail and level glass."""
    if not g.near:return
    with g.frame(yaw=122 if second else -54):
        g.box((r+.102,0.,4.967),(.269,.493,6.369),CAST)
        g.box((r+.232,0.,4.969),(.097,.284,6.102),DUSK)
        z=3.186 if second else 3.956
        g.box((r+.28,0.,z),(.034,.159,2*(z-1.987)),SPRAY)
        for j in range(25):
            z=2.021+j*.241
            g.box((r+.292,-.129,z),(.032,.19 if j%5==0 else .094,.038),BONE)
        for s in BOTH:
            u=s*.327
            cylinder(g,r+.116,u,1.003,h-3.417,.058,INSULATION,6)
            for v in (2.171,4.921,7.71):
                g.box((r+.163,u,v),(.197,.158,.126),LAMINA)
    for i in range(4):
        t=tau*(.123+i*.25)
        p=polar(r*.867,t,h-3.271)
        q=polar(r*.448,t,h-1.256)
        g.beam(p,q,.075,.132,FERRIC)


def sump(g):
    """Inlaid strip drains and mineral bloom around the salt-water tanks."""
    for side in BOTH:
        y=side*1.944
        x=-4.977+side*.731
        g.face((x,y,.184),(4.795,0.,0.),(0.,.214,0.),DUSK,Z)
        for j in range(32):
            u=x-2.283+j*.147
            g.face((u,y,.187),(.083,0.,0.),(0.,.201,0.),IRON,Z)
        x,y,z,r=CELL[int(side<0)]
        with g.frame((x,y,0.)):
            for i in range(7):
                a=tau*(i+.411)/7
                b=a+.193+noise(i,37)*.387
                pts=[]
                for k in range(5):
                    u=a+(b-a)*k/4
                    w=.037+.15*noise(i,k,3)
                    pts.append((polar(r+.307,u,.178),polar(r+.307+w,u,.178)))
                for j,(p,q) in enumerate(zip(pts,pts[1:])):
                    g.poly([p[0],p[1],q[1],q[0]],MOSS,Z)
