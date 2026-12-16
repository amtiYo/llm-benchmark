"""Concourse furnishings, island departure board and luggage handling."""
from aerostyle import *
from operations import display,paperwork,handset,operators_chair,keyboard,ring,trace

CLOUD=Mat('e6dabd',.693,.057,0.,1,.41)
MESH=Mat('aeb3a4',.324,.597,0.,0,.862)
LETTER=lamp('ffcf72',1.117)
COOL=lamp('dce9df',.815)


def destination_board(g,p,yaw):
    """Split-flap departures in a cast aluminium surround."""
    with g.frame(p,yaw=yaw):
        g.box(ZERO,(.221,4.217,1.719),NACRE,.071)
        g.box((-.118,0,0),(.103,4.128,1.609),HULL,.038)
        if not g.mid:
            return
        text(g,-.174,-.951,.59,'DEPARTURES',.169,NACRE,1.815,4.561)
        if g.near:
            insignia(g,-.175,1.612,.581,.281,NACRE,SAFETY)
            g.sign(-.172,0,.433,4.001,.019,TANGERINE)
            for label,y in [('FLIGHT',-1.621),('DESTINATION',-.437),('GATE',.586),('STATUS',1.466)]:
                text(g,-.173,y,.307,label,.064,SEA_FOAM,1.638,4.842)
        flights=[('HL 164','CORAL QUAY','03','WAIT'),
                 ('HL 052','SUNDIAL','01','BOARDING'),
                 ('HL 286','KITE BAY','02','CLOSED'),
                 ('HL 335','WINDWARD','04','DELAYED')]
        for j,row in enumerate(flights):
            z=.124-j*.233
            m=LETTER if j in (0,3) else COOL
            g.sign(-.175,0,z,3.951,.203,ONYX)
            if not g.near:
                for i,(y,w) in enumerate(((-1.631,.466),(-.447,1.167),(.61,.184),(1.398,.621))):
                    g.sign(-.183,y,z,w,.083,LETTER if i==3 else STEEL)
                continue
            for i,(word,y) in enumerate(zip(row,(-1.621,-.437,.586,1.46))):
                for k,letter in enumerate(word):
                    if letter==' ':
                        continue
                    u=y+.103*(k-.5*(len(word)-1))
                    g.sign(-.178,u,z,.098,.161,INK.vary(i+j+k,.161))
                    text(g,-.181,u,z,letter,.106,m if i==3 else COOL,1.409,3.691,1.037)
                g.sign(-.183,y,z+.009,.106*len(word),.006,NIGHT)
            for s in BOTH:
                g.sign(-.178,s*1.939,z,.021,.131,TANGERINE)
        if g.near:
            g.bolts(-.17,0,0,4.025,1.481,.018)
            g.scuff(-.184,-1.682,.728,.649,.064,STEEL,694,7)


def suitcase(g,p,yaw,tint,number):
    """A ribbed valise with paired swivelling castors and a paper tag."""
    with g.frame(p,yaw=yaw):
        g.box((0,0,.433),(.313,.516,.733),tint,.063)
        if not g.near:
            return
        g.box((.012,0,.433),(.021,.53,.712),TAR,.006)
        for i in range(-2,3):
            y=i*.091
            for s in BOTH:
                g.box((s*.157,y,.449),(.038,.031,.509),tint.edge(),.013)
        for s in BOTH:
            y=s*.169
            g.cyl((-.063,y,.071),(.064,y,.071),.062,TAR,9)
            cylinder(g,.014,y,.785,.858,.022,INK,7)
        g.box((.017,0,.864),(.061,.368,.053),TAR,.016)
        with g.frame((-.113,.134,.693),yaw=4,roll=-13,pitch=-16):
            g.box((0,0,0),(.013,.072,.237),CLOUD,.004)
            g.sign(-.009,0,.048,.057,.032,TANGERINE)
            for i in range(7):
                g.sign(-.009,0,.008-.013*i,.061,.007,INK)
        plate(g,-.173,-.101,.471,'HL'+str(number),.134,.063)


def baggage_loop(g,p):
    """Carousel. Large polished surface with fanned mechanical slats, broken
    up by elliptical end guards and a centre spine of customs-green enamel.
    """
    with g.frame(p):
        track=rounded_outline(-2.906,2.906,-1.199,1.199,1.107,11 if g.near else 5 if g.mid else 2)
        volume(g,-2.669,2.669,-.924,.924,.0,.791)
        volume(g,-1.919,1.919,-1.168,1.168,.0,.773)
        if not g.mid:
            rounded(g,-2.934,2.934,-1.213,1.213,.014,.783,1.101,SASH,4)
            return
        ribbon(g,track,.014,.535,-.287,-.109,SASH)
        ribbon(g,track,.536,.643,-.172,.028,STEEL)
        ribbon(g,track,.616,.671,-.052,.042,HULL)
        ribbon(g,track,.669,.709,-.043,.056,SAFETY)
        rounded(g,-2.072,2.072,-.363,.363,.236,1.013,.342,HULL,7)
        rounded(g,-2.099,2.099,-.398,.398,1.006,1.073,.367,IVORY,7)
        if g.near:
            for i,(a,b) in enumerate(zip(track,track[1:])):
                count=max(1,round(math.dist(a[:2],b[:2])/.207))
                for j in range(count):
                    points=[]
                    for d,z,u in ((-.023,.697,0.),(-.023,.697,1.),(-.852,.961,1.),(-.852,.961,0.)):
                        t=(j+u)/count
                        points.append(lerp(station(a,z,d),station(b,z,d),t))
                    g.poly(points,TAR.vary(930+i*5+j,.171),Z,tints=(.79,.893,1.187,.962))
                    q0=add(points[0],(0,0,.005))
                    q1=add(points[3],(0,0,.005))
                    g.poly((q0,lerp(q0,points[1],.047),lerp(q1,points[2],.067),q1),IRON,Z)
            edge(g,track,.327,.377,-.101,STEEL)
            for i,pt in enumerate(joints(track,.617,True)):
                if not i%3:
                    g.box(station(pt,.494,-.066),(.144,.144,.069),IVORY)
        else:
            panel(g,track,.694,.96,-.025,-.848,TAR)
        for x,y,a,m in ((-1.332,.794,91,LEATHER),(.452,-.814,-82,SAGE),(1.344,.819,88,TANGERINE)):
            with g.frame((x,y,.814),roll=-17 if y>0 else 17):
                case(g,ZERO,a,m,(.503,.756,.257))
        if g.near:
            with g.frame((-2.474,0,.864),pitch=16.5):
                case(g,ZERO,7,BINDER_BLUE,(.441,.667,.267))
        for s in BOTH:
            x=s*1.424
            cylinder(g,x,0,1.071,1.736,.036,STEEL,8)
            g.box((x,0,1.673),(.241,.376,.117),IVORY,.019)
            for t in BOTH:
                g.box((x,t*.166,1.661),(.201,.112,.082),CITRUS)
        for s in BOTH:
            with g.frame((0,0,1.46),yaw=90*s):
                g.box((-.052,0,0),(.096,2.884,.573),SASH,.018)
                text(g,-.106,0,.002,'BAGGAGE',.259,IVORY.glow(.236),1.838,3.659,1.297)
                if g.near:
                    for side in BOTH:
                        g.sign(-.106,side*1.256,0,.169,.346,BEAK)

BINDER_BLUE=paint('2c6367')

def row_seats(g,p,n=4,yaw=-90,seed=1):
    """Perforated moulded shells on a shared chrome beam."""
    width=n*.688
    with g.frame(p,yaw=yaw):
        volume(g,-.338,.379,-width*.5,width*.5,0,.889)
        g.box((.041,0,.329),(.181,width-.128,.111),DARK)
        for s in BOTH:
            y=s*(width*.5-.428)
            g.box((.033,y,.158),(.107,.102,.273),STEEL)
            g.box((0,y,.041),(.656,.116,.067),SASH,.017)
        for j in range(n):
            col=(TANGERINE if (j+seed)%3==0 else SASH).vary(seed+j,.083)
            y=(j-(n-1)*.5)*.688
            if g.near:
                cushion(g,(-.03,y,.453),(.579,.584,.119),col,.119)
                with g.frame((.249,y,.722),pitch=-12):
                    cushion(g,ZERO,(.103,.592,.537),col,.076)
                    for i in range(4):
                        g.sign(-.054,0,.073-.037*i,.378,.014,INK)
            else:
                g.box((0,y,.442),(.627,.576,.117),col)
                g.box((.271,y,.687),(.132,.57,.566),col)
        if g.mid:
            for j in range(n+1):
                y=(j-.5*n)*.688
                if g.near:
                    g.cable([(.135,y,.326),(.152,y,.533),(.107,y,.637),
                             (.011,y,.677),(-.204,y,.676)],.024,STEEL,6)
                g.box((-.062,y,.686),(.352,.063,.043),TAR,.013)


def tickets(g,p):
    """Two linked ticket counters and low divider units."""
    with g.frame(p):
        for j in BOTH:
            y=1.1*j
            with g.frame((0,y,0)):
                volume(g,-.559,.548,-1.018,1.018,0,1.199)
                g.box((0,0,.527),(1.087,2.008,1.054),SASH,.036,grid=1.116)
                g.box((-.013,0,1.097),(1.183,2.081,.11),BRAZIL,.024)
                g.box((-.447,0,1.189),(.336,2.103,.099),IVORY,.021)
                if g.mid:
                    g.box((-.559,0,.873),(.042,1.923,.061),CITRUS)
                    g.box((-.558,0,.176),(.044,1.857,.141),HULL)
                    text(g,-.553,-.458,.559,'0'+str(2 if j>0 else 1),.406,NACRE,1.986,3.417)
                    insignia(g,-.556,.478,.539,.403,NACRE,BEAK)
                    display(g,(.034,.248,1.157),176,1,j+1)
                    if g.near:
                        for k in range(9):
                            g.box((-.587,.905-k*.222,.171),(.019,.032,.136),STEEL)
                        keyboard(g,(.334,.217,1.177))
                        if j>0:
                            handset(g,(.046,-.741,1.157))
                        else:
                            paperwork(g,(.168,-.589,1.163),166)
                        for k in range(5):
                            g.scuff(-.555,(k-2)*.38,.287,.264,.131,PEBBLE,92+j+k*13,2)
                        g.sign(-.581,0,.982,1.934,.012,NACRE)
        for side in BOTH:
            y=side*2.047
            g.box((0,y,.615),(1.129,.097,1.203),TANGERINE,.021)
        operators_chair(g,(1.242,1.14,0),183,COBALT)
        operators_chair(g,(1.147,-1.106,0),161,RED_FABRIC)
        if g.mid:
            # Telescopic web belt on return springs.
            for y in (-1.162,1.167):
                x=-1.944
                cylinder(g,x,y,0,.062,.197,HULL,12)
                cylinder(g,x,y,.048,.936,.034,STEEL,8)
                cylinder(g,x,y,.828,1.002,.087,SASH,9)
                cylinder(g,x,y,.981,1.037,.091,BEAK,9)
            g.box((-1.944,0,.907),(.019,2.317,.113),TANGERINE)
            volume(g,-2.019,-1.869,-1.268,1.273,.043,1.011)
            if g.near:
                for i in range(4):
                    text(g,-1.96,(i-1.5)*.544,.907,'HIGHLINE',.05,NACRE,1.361,3.756,1.012,.188)
