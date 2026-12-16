"""Interior details shared between the flight desk and island observation cab."""
from aerostyle import *

SCREEN=Mat('0f2730',.188,.387,.149,5)
DISPLAY=lamp('67e5c1',1.933)
STANDBY=lamp('ff9057',1.703)
PAPER=Mat('e5dabd',.851,.039,0,1,.376)
BINDER=paint('486c71')


def trace(g,x,a,b,w,m):
    dy,dz=b[0]-a[0],b[1]-a[1]
    d=math.hypot(dy,dz)
    if d<.0004:
        return
    g.face((x,(a[0]+b[0])*.5,(a[1]+b[1])*.5),(0,dy,dz),(0,-w*dz/d,w*dy/d),m,NX)

def ring(g,x,y,z,r,w,m,n=24):
    for i in range(n):
        a,b=i*tau/n,(i+1)*tau/n
        g.ink(x,[(y+rr*cos(t),z+rr*sin(t)) for rr,t in ((r,a),(r,b),(r-w,b),(r-w,a))],m)

def meteorology(g,x,y,z,seed=1):
    """The weather trace uses concentric sweeps and displaced isobars."""
    a=.456*seed
    glow=DISPLAY.tint(.53).glow(.882)
    dim=DISPLAY.tint(.29).glow(.517)
    for i in range(3):
        ring(g,x,y,z,.052*(i+1),.0025,dim,18+i*6)
    for i in range(12):
        c,s=cos(tau*i/12),sin(tau*i/12)
        trace(g,x-.0007,(y+.162*c,z+.162*s),(y+.176*c,z+.176*s),.004,glow)
    for j in range(4):
        path=[]
        for i in range(8):
            u=i*.024-.086
            v=sin(i*.513+j*.742+seed)*.031+j*.017-.046
            path.append((y+u,z+v))
        for p,q in zip(path,path[1:]):
            trace(g,x-.0011,p,q,.008 if j==2 else .004,STANDBY if j==2 else glow)
    trace(g,x-.0023,(y,z),(y+.174*cos(a),z+.174*sin(a)),.004,DISPLAY)
    g.sign(x,y+.326,z+.118,.175,.012,glow)
    for j in range(5):
        h=.04+.107*noise(j,seed)
        g.sign(x,y+.242+h*.5,z+.074-.027*j,h,.009,STANDBY if j==seed%5 else glow)
    text(g,x,y+.329,z-.111,'WX '+str(12+seed),.031,DISPLAY,1.279,3.54)

def timetable(g,x,y,z,seed):
    for j in range(7):
        a=z+.145-.048*j
        g.sign(x,y-.273,a,.03,.021,STANDBY if j%3==0 else DISPLAY)
        for k in range(3):
            w=.041+.097*noise(k,j,seed)
            g.sign(x,y-.236+.176*k+w*.5,a,w,.023,DISPLAY.tint(.578+.26*noise(j,k)).glow(.898))
            if k==1:
                g.sign(x,y-.236+.176*k+w*.308,a-.017,.581*w,.006,STANDBY)

def display(g,p,yaw,mode=0,seed=2,profile='flight'):
    """An individual cased display. Local z = 0 is the worktop."""
    with g.frame(p,yaw=yaw):
        g.box((.081,0,.017),(.247,.34,.031),MICA,.012)
        g.box((.138,0,.186),(.078,.132,.368),IRON)
        with g.frame((0,0,.349),pitch=-10.3):
            g.box((0,0,0),(.163,.732,.491),INK,.023)
            g.sign(-.084,0,.009,.656,.399,SCREEN)
            if not g.near:
                return
            if mode==0:
                meteorology(g,-.086,-.136,.008,seed)
            elif mode==1:
                timetable(g,-.086,0,.007,seed)
            else:
                insignia(g,-.09,0,.034,.236,HORIZON,CITRUS)
                text(g,-.087,0,-.139,'HIGHLINE',.048,DISPLAY,1.77,3.51,1.07,.15)
            for i in range(7):
                g.sign(-.086,.309-i*.039,-.214,.023,.009,CITRUS if i==0 else STEEL)
            for i in range(8):
                g.face((.084,0,.171-i*.018),(0,.514,0),(0,0,.009),ONYX,X)
            g.box((.073,0,.003),(.079,.411,.19),MICA,.019)
            plate(g,-.082,-.259,-.215,profile[:4].upper(),.123,.042,INK,NACRE)


def paperwork(g,p,yaw,seed=2):
    if not g.near:
        return
    with g.frame(p,yaw=yaw):
        g.box((0,0,.007),(.293,.238,.014),BINDER,.004)
        g.face((0,0,.016),(.267,0,0),(0,.218,0),PAPER,Z)
        g.box((.123,0,.021),(.036,.131,.011),STEEL,.003)
        for i in range(13):
            w=.039+.135*noise(seed,i)
            g.face((.085-.016*i,-.083+w*.5,.017),(.006,0,0),(0,w,0),INK if i%4 else TANGERINE,Z)
        g.cyl((-.105,.077,.029),(.043,.024,.029),.008,BINDER,6)
        g.cyl((.043,.024,.029),(.061,.018,.029),.008,GOLD,6,r2=.001)

def handset(g,p):
    if not g.near:
        return
    with g.frame(p):
        g.box((0,0,.044),(.267,.238,.092),TAR,.014)
        g.box((0,-.061,.117),(.204,.057,.046),HULL,.018)
        for s in BOTH:
            g.box((s*.106,-.061,.125),(.064,.066,.079),MICA,.02)
        for i,j in product(range(4),range(3)):
            g.box((.018-.036*i,.014+.036*j,.093),(.024,.024,.009),NACRE if i<3 else TANGERINE)
        g.sign(-.135,-.013,.051,.041,.013,STANDBY)
        g.face((.081,.051,.093),(.047,0,0),(0,.107,0),DISPLAY.tint(.572),Z)
        path=[(-.092,-.069,.113),(-.143,-.088,.083),(-.164,-.113,.036)]
        for i in range(32):
            t=i/31
            path.append((-.152+.234*t,-.143-.024*sin(pi*t)+.014*cos(11*pi*t),.021+.012*sin(11*pi*t)))
        path.append((.094,-.106,.054))
        for a,b in zip(path,path[1:]): g.cyl(a,b,.005,TAR,5,caps=False)


def operators_chair(g,p,yaw,col=COBALT):
    if not g.mid:
        return
    with g.frame(p,yaw=yaw):
        g.solid((-.04,0,.414),(.519,.584,.826))
        cylinder(g,0,0,.08,.431,.073,STEEL,9 if g.near else 5)
        cushion(g,(0,0,.488),(.557,.612,.137),col,.098)
        with g.frame((-.296,0,.823),pitch=8):
            cushion(g,(0,0,0),(.137,.578,.611),col,.086)
            if g.near:
                g.box((-.073,0,-.136),(.063,.233,.336),INK,.023)
                g.box((0,0,.078),(.145,.568,.021),SAFETY)
        if g.near:
            for i in range(5):
                with g.frame(yaw=72*i+9):
                    g.beam((0,0,.131),(.286,0,.079),.058,.039,STEEL)
                    g.cyl((.286,-.046,.049),(.286,.046,.049),.052,TAR,8)
            for s in BOTH:
                g.box((-.031,.316*s,.707),(.312,.064,.061),TAR,.014)
                g.box((-.104,.303*s,.603),(.052,.031,.179),STEEL)

def keyboard(g,p):
    if not g.near:
        return
    with g.frame(p,pitch=4.5):
        g.box((0,0,0),(.152,.346,.023),MICA,.007)
        for i in range(5):
            n=(11,12,11,11,6)[i]
            for j in range(n):
                y=(j-(n-1)*.5)*(.027 if i<4 else .051)
                g.face((.054-.027*i,y,.014),(.021,0,0),(0,.023 if i<4 else .047,0),
                       IRON.vary(i+j,.19) if j or i!=1 else IVORY,Z)
        g.box((0,.241,.006),(.091,.059,.042),PEBBLE,.013)


def aviation_desk(g,p,yaw,modules=3,seed=0):
    width=modules*1.436
    with g.frame(p,yaw=yaw):
        volume(g,-.471,.456,-width*.5,width*.5,0,.911)
        g.box((.183,0,.404),(.451,width-.086,.808),HULL,.027)
        g.box((-.009,0,.798),(.975,width,.099),JASMINE,.023)
        if not g.mid:
            g.box((.182,0,1.112),(.317,width-.331,.525),MICA)
            return
        g.box((-.507,0,.795),(.041,width-.043,.077),BRAZIL,.012)
        for side in BOTH:
            y=side*(width*.5-.056)
            g.box((-.093,y,.386),(.738,.099,.727),SASH,.018)
        for i in range(modules):
            u=(i-(modules-1)*.5)*1.436
            a=i+seed
            display(g,(.106,u-.116,.847),0,a%3,a+1)
            if g.near:
                keyboard(g,(-.318,u-.142,.867))
                g.sag((.325,u,.931),(.361,u+.428,.899),.013,TAR,.052,6,4)
                if i==0:
                    handset(g,(-.194,u+.439,.853))
                else:
                    paperwork(g,(-.14,u+.491,.851),15,a)
                for j in range(6):
                    g.sign(-.048,u-.447,.549-.041*j,.334,.021,TAR)
                g.box((-.069,u+.412,.332),(.063,.331,.529),MICA,.018)
                for j in range(7):
                    y=u+.342+j*.023
                    g.sign(-.102,y,.481,.017,.127,IRON if j!=4 else TANGERINE)
                g.sign(-.105,u+.412,.351,.129,.033,CITRUS)
                plate(g,-.104,u+.412,.217,'AC-'+str(a+2),.174,.094)
                for j in range(9):
                    g.box((.281,u+.347+j*.031,.866),
                          (.113,.023,.041),(TANGERINE,PEBBLE,DISPLAY.tint(.744))[j%3],.004)
        if g.near:
            for s in BOTH:
                y=width*.47*s
                g.box((.378,y,.911),(.088,.098,.144),DARK)
                g.cable([(.379,y,.972),(.378,y,1.249),(.35,y,1.289),(.201,y,1.334)],.014,STEEL,5)
                g.cyl((.238,y,1.32),(.151,y,1.349),.028,ONYX,7)


def control_room(g,z):
    aviation_desk(g,(.482,4.383,z),90,3)
    aviation_desk(g,(.202,-4.536,z),-90,2,3)
    for x,y,a,col in ((1.952,3.299,101,COBALT),(.432,3.227,63,RED_FABRIC),(-.921,3.372,77,COBALT)):
        operators_chair(g,(x,y,z),a,col)
    if g.mid:
        # A rolling weather printer opposite the main control bank. Its paper
        # curls over a rubber drive roller onto striped continuous feed.
        with g.frame((4.799,3.209,z),yaw=33):
            g.box((0,0,.439),(.648,.984,.844),PEBBLE,.049,solid=True)
            g.box((-.022,0,.918),(.739,1.012,.143),SASH,.031)
            g.box((.13,0,1.091),(.352,.946,.233),IVORY,.043)
            if g.near:
                g.cyl((-.077,-.391,1.114),(-.077,.391,1.114),.069,MICA,10)
                g.cyl((.081,-.392,1.314),(.081,.392,1.314),.113,PAPER,14)
                g.cyl((.081,-.429,1.314),(.081,.429,1.314),.058,TAR,9)
                g.face((-.261,0,1.058),(-.287,0,-.119),(0,.64,0),PAPER,Z)
                for j in range(7):
                    w=.212+.311*noise(j,989)
                    g.face((-.145-.036*j,-.267+.5*w,1.108-.01492*j),(-.011,0,-.00457),(0,w,0),
                           TANGERINE if j%3==0 else HULL,Z)
                for j in range(5):
                    g.sign(-.327,0,.276+.047*j,.736,.02,HULL)
                for s in BOTH:
                    g.box((-.082,.42*s,1.221),(.241,.046,.255),HULL,.017)
                    cylinder(g,-.217,s*.402,.981,1.019,.044,DISPLAY if s>0 else TANGERINE,8)
                plate(g,-.326,0,.679,'WIND 05',.438,.169)
        # Stack of binders and rolled weather charts by the southern console.
        with g.frame((3.761,-3.363,z),yaw=138):
            g.box((0,0,.515),(.581,.914,1.019),SASH,.021,solid=True)
            g.box((0,0,1.063),(.634,.961,.083),IVORY,.012)
            if g.near:
                for i in range(3):
                    g.box((-.307,0,.217+.297*i),(.038,.867,.27),PEBBLE,.009)
                    g.box((-.346,.196,.269+.297*i),(.057,.278,.043),STEEL)
                    plate(g,-.327,-.216,.259+.297*i,'F-0'+str(i+1),.217,.106)
                for i in range(3):
                    g.cyl((-.28,-.291+i*.131,1.162),(.281,-.311+i*.131,1.161),.055,PAPER,11)
                paperwork(g,(0,.221,1.104),-12)
    g.spot((-3.614,3.046,z+.017))
    g.spot((.132,6.356,z+.017))


def lobby_equipment(g):
    """Clock-in desk, leather waiting bench and rain gear lockers."""
    z=.17
    with g.frame((-.936,3.692,z),yaw=90):
        g.box((0,0,.543),(1.051,2.692,1.086),HULL,.039,solid=True)
        g.box((-.013,0,1.135),(1.144,2.812,.11),BRAZIL,.021)
        if g.mid:
            g.box((-.536,0,.916),(.047,2.64,.083),SAFETY)
            insignia(g,-.531,0,.52,.618,IVORY)
            display(g,(-.058,-.626,1.191),172,2)
            if g.near:
                paperwork(g,(-.319,.438,1.192),-12)
                handset(g,(.028,1.089,1.192))
    banquette(g,(2.182,3.751,z),90,2.062,COBALT)
    if g.mid:
        with g.frame((1.216,-3.846,z),yaw=-90):
            g.box((0,0,1.063),(.583,2.486,2.106),HULL,.029,solid=True)
            if g.near:
                for j in range(6):
                    y=j*.401-1.0025
                    m=PEBBLE.vary(j,.117) if j!=4 else TANGERINE
                    g.box((-.311,y,1.065),(.042,.384,2.013),m,.008)
                    text(g,-.335,y,1.443,'0'+str(j+1),.144,IVORY,1.786,2.943)
                    for i in range(5):
                        g.sign(-.337,y,1.921-i*.052,.213,.019,HULL)
                    g.box((-.369,y+.078,.98),(.074,.042,.174),STEEL,.013)
                    disc(g,-.409,y+.078,.966,.014,TAR,9)
                    g.scuff(-.34,y,.312,.373,.359,HULL,j*8+91,7)
                case(g,(0,-.509,2.117),3.,HIDE)
    g.spot((-2.003,-3.48,.187))
    g.spot((5.079,-2.221,.187))
