"""A municipal cycle rack and a parked step-through with a woven front basket."""
from forge import *
from deco import volume
from stencil import text
from transit import SEA,FENNEL,ICE,STEEL_BLUE,OXIDE,CARD,DEEP_INK
from fallen import fallen_leaf

FRAME=Mat('e5a331',.319,.379,tex=4,scale=.893)
CHROME=Mat('acb7ac',.244,.764,tex=0)
RIM=Mat('868c8a',.421,.579,tex=0)
TIRE=Mat('303531',.811,.046,tex=3)
WALL=Mat('b69e73',.871,.017,tex=3)
SEAT=Mat('885138',.543,.091,tex=3,scale=1.316)
CANE=timber('b4884c')
CANVAS=fabric('a44734')
PIPING=fabric('624432')
REAR=.528
FRONT=-.544
HUB=.348


def mudguard(g,x,a,b):
    n=21 if g.near else 9
    for i in range(n):
        u,v=a+(b-a)*i/n,a+(b-a)*(i+1)/n
        def q(t,y,r):
            return x-r*cos(t),y,HUB+r*sin(t)
        p,r=(-cos(u),0,sin(u)),(-cos(v),0,sin(v))
        pts=[q(u,-.047,.376),q(u,.047,.376),q(v,.047,.376),q(v,-.047,.376)]
        g.poly(pts,FRAME,p,normals=[p,p,r,r])
        if g.near:
            for side in BOTH:
                w=.047*side
                g.poly((q(u,w,.376),q(v,w,.376),q(v,w,.352),q(u,w,.352)),FRAME,mul(Y,side))
    if g.near:
        for side in BOTH:
            ends=(a+.074,b-.086)
            for t in ends:
                g.cyl((x,side*.078,HUB),q(t,.041*side,.361),.006,CHROME,5)


def wheel(g,x,spare=False):
    p=(x,0,HUB)
    segments=31 if g.near else 17 if g.mid else 9
    sides=8 if g.near else 5 if g.mid else 3
    g.loop(p,Y,.318,.032 if g.mid else .051,TIRE,segments,sides)
    if not g.mid:
        return
    g.loop(p,Y,.284,.014,CHROME,segments,5 if g.near else 3)
    g.cyl((x,-.093,HUB),(x,.093,HUB),.045 if x>0 else .03,RIM,9 if g.near else 5)
    if g.near:
        for s in BOTH:
            g.loop((x,s*.027,HUB),Y,.314,.007,WALL,segments,4)
            g.cyl((x,.081*s,HUB),(x,.099*s,HUB),.024,CHROME,6)
            g.cyl((x,.079*s,HUB),(x,.115*s,HUB),.012,INK,6)
        g.cyl((x+.227,0,HUB),(x+.291,0,HUB),.008,INK,6)
    n=23 if g.near else 8
    for i in range(n):
        if spare and i%7==3:
            continue
        v=tau*i/n
        start=(x+.021*cos(v),.047*(1 if i%2 else -1),HUB+.021*sin(v))
        angle=v+(.32 if i%2 else -.32)
        end=(x+.287*cos(angle),0,HUB+.287*sin(angle))
        if g.near:
            g.cyl(start,end,.003 if not spare else .004,RIM,3,caps=False)
        else:
            g.face(lerp(start,end,.5),sub(end,start),(-.009*sin(v),0,.009*cos(v)),RIM,Y)


def saddle(g):
    g.cyl((.238,0,.727),(.28,0,.897),.022,CHROME,8)
    if g.near:
        for s in BOTH:
            g.cyl((.333,s*.062,.842),(.333,s*.062,.911),.026,STEEL_BLUE,6)
            g.beam((.13,s*.026,.881),(.341,s*.069,.862),.014,.016,CHROME)
    profile=[(.107,-.033),(.229,-.047),(.314,-.092),(.373,-.094),(.391,-.031),
             (.391,.031),(.373,.094),(.314,.092),(.229,.047),(.107,.033)]
    top=[(x,y,.932+.022*cos(23*x)) for x,y in profile]
    center=(.272,0,.947)
    for a,b in zip(top,top[1:]+top[:1]):
        lo,hi=sub(a,(0,0,.048)),sub(b,(0,0,.048))
        g.poly((a,b,center),SEAT,Z)
        g.poly((a,b,hi,lo),SEAT.tint(.764),sub(lerp(lo,hi,.5),center))
        if g.near:
            g.cyl(a,b,.006,WALL,4,caps=False)


def bars(g):
    g.cyl((-.281,0,.814),(-.231,0,1.016),.021,CHROME,7)
    route=[(-.237,0,1.007),(-.239,.148,1.021),(-.226,.229,1.041),
           (-.172,.271,1.047),(-.027,.294,1.021)]
    for s in BOTH:
        pts=[(x,y*s,z) for x,y,z in route]
        g.cable(pts,.017,CHROME,7 if g.near else 4)
        g.cyl(pts[-2],pts[-1],.026,SEAT,8 if g.near else 4)
        if g.near:
            g.cyl(pts[-2],lerp(pts[-2],pts[-1],.16),.028,CHROME,7,caps=False)
            g.cyl((-.185,.244*s,1.041),(-.109,.197*s,1.002),.008,STEEL,5)
            g.cable([(-.183,.244*s,1.036),(-.248,.212*s,.983),
                     (-.337,.131*s,.873),(-.264,.063*s,.723)],.006,INK,4)
    if g.near:
        g.revolved((-.231,.146,1.028),(-.231,.146,1.099),
                   [(0.,.019),(.287,.046),(.687,.043),(.971,.021),(1.,.017)],CHROME,9)
        g.cyl((-.231,.167,1.061),(-.171,.177,1.047),.008,STEEL,5)
        g.cyl((-.323,0,.786),(-.457,0,.789),.049,CHROME,11,.073)
        g.cyl((-.454,0,.789),(-.469,0,.789),.058,ICE,11)


def basket(g):
    with g.frame((-.553,0,.909)):
        g.box((0,0,-.091),(.303,.357,.043),CANE,.007)
        if not g.near:
            g.box((0,0,.034),(.337,.396,.193),CANE)
            return
        def corner(a,b,t):
            return a*(.148+.049*t),b*(.171+.059*t),-.09+t*.252
        for i in range(7):
            t=i/6
            for s in BOTH:
                for a,b in ((corner(s,1,t),corner(s,-1,t)),(corner(1,s,t),corner(-1,s,t))):
                    m=CANE.vary(i+s,.156)
                    g.beam(a,b,.016,.028 if i<6 else .039,m)
        for s in BOTH:
            for i in range(6):
                u=.381*i-.949
                g.cyl(corner(s,u,0),corner(s,u,1),.01,WALL,5)
                g.cyl(corner(u,s,0),corner(u,s,1),.01,WALL,5)
            g.cyl((.071,.122*s,-.106),(.011,.09*s,HUB-.909),.011,CHROME,5)
            g.beam((.173,.141*s,.043),(.266,.086*s,-.057),.021,.028,STEEL)
        # A small wrapped parcel and a folded cloth.
        with g.frame((-.017,.019,.056),yaw=9):
            g.box(ZERO,(.261,.286,.247),ICE,.024)
            g.box((0,0,.121),(.061,.282,.013),TWINE,.004)
            g.box((0,0,.129),(.267,.043,.012),TWINE,.004)
            g.box((.013,-.012,.159),(.211,.241,.077),CANVAS,.029)
            g.face((.013,.051,.199),(.174,0,0),(0,.021,0),ICE,Z)


TWINE=timber('926f3e')


def carrier(g):
    if g.mid:
        mudguard(g,REAR,.206,pi+.136)
        mudguard(g,FRONT,.339,pi-.064)
    for s in BOTH:
        y=s*.114
        g.cyl((.289,y,.799),(.853,y,.799),.014,CHROME,5)
        g.cyl((.815,y,.796),(.528,s*.084,HUB),.012,RIM,5)
        if g.near:
            g.cyl((.531,y,.791),(.528,s*.081,HUB),.011,RIM,5)
    if g.near:
        for i in range(5):
            x=.348+.117*i
            g.cyl((x,-.122,.798),(x,.122,.798),.014,CHROME,6)
        g.box((.853,0,.761),(.062,.211,.081),FERROUS,.011)
        g.box((.886,0,.763),(.019,.133,.049),RED,.007)
        with g.frame((.576,-.179,.596),yaw=180,pitch=4):
            g.box(ZERO,(.311,.149,.389),CANVAS,.044)
            g.box((0,.047,.144),(.333,.128,.126),PIPING,.021)
            for x in (-.093,.093):
                g.box((x,.078,.073),(.041,.041,.293),SEAT,.007)
                g.box((x,.099,.017),(.054,.017,.041),CHROME,.005)
            g.box((0,.083,-.112),(.217,.012,.034),ICE,.004)
    elif g.mid:
        g.box((.576,-.179,.596),(.311,.149,.389),CANVAS)


FERROUS=aged('475555')


def commuter(g):
    wheel(g,FRONT)
    wheel(g,REAR)
    seat=(.241,0,.764)
    crank=(.094,0,.319)
    headset=(-.339,0,.646)
    count=8 if g.near else 5 if g.mid else 3
    for side in BOTH:
        x=REAR
        tip=(x,.081*side,HUB)
        g.cyl(tip,seat,.017,FRAME,count)
        g.cyl(tip,crank,.019,FRAME,count)
        g.cable([headset,(-.414,.066*side,.476),(-.537,.066*side,.349)],.019,FRAME,count)
    g.cyl(crank,seat,.031,FRAME,count)
    g.cyl((-.351,0,.586),(-.278,0,.851),.034,FRAME,count)
    g.cable([headset,(-.293,0,.491),(-.209,0,.392),(-.064,0,.338),crank],.036,FRAME,count)
    g.cable([(-.316,0,.756),(-.147,0,.556),(-.017,0,.493),(.151,0,.491)],.021,FRAME,count)
    g.cyl((.094,-.113,.319),(.094,.116,.319),.039,STEEL_BLUE,count)
    if g.mid:
        g.cyl((.094,-.089,.319),(.094,-.107,.319),.117,SEA,13)
        g.cyl((.094,-.108,.319),(.094,-.118,.319),.081,FRAME,13)
        g.cyl((.531,-.086,HUB),(.531,-.109,HUB),.073,STEEL_BLUE,11)
        g.beam((.094,-.099,.409),(.531,-.103,.391),.039,.042,SEA)
        for s in BOTH:
            end=(.094+.118*s,.121*s,.319-.09*s)
            g.cyl((.094,.12*s,.319),end,.014,CHROME,5)
            g.box(add(end,(0,.059*s,0)),(.079,.111,.031),TIRE,.005)
        if g.near:
            g.cyl((.094,-.093,.202),(.534,-.09,.282),.007,INK,4)
            for x,y,z in ((-.295,0,.799),(-.339,0,.651),(.241,0,.763)):
                g.cyl((x,y,z-.017),(x+.008,y,z+.016),.039,ICE,8)
    carrier(g)
    saddle(g)
    bars(g)
    basket(g)


def cycle_symbol(g):
    for x in (-.111,.111):
        g.loop((x,0,0),Y,.067,.009,CARD,11,4)
    pts=[(-.111,0,0),(-.056,0,.137),(-.096,0,.16)]
    g.cable(pts,.009,CARD,4)
    pts=[(-.061,0,.093),(.011,0,.0),(.111,0,0),(.039,0,.104),
         (-.055,0,.101)]
    g.cable(pts,.008,CARD,4)
    g.cyl((.041,0,.117),(.011,0,0),.009,CARD,4)
    g.cyl((.011,0,.127),(.088,0,.127),.011,CARD,4)


def stand(g,y,index):
    m=FENNEL if index%2 else SEA
    with g.frame((0,y,0),roll=-8 if index==2 else 0):
        path=[(-.406,0,-.116),(-.406,0,.671),(-.393,0,.718),
              (-.353,0,.776),(-.281,0,.803),(.291,0,.803),
              (.353,0,.784),(.394,0,.737),(.407,0,.671),(.407,0,-.116)]
        if not g.near:
            path=[path[i] for i in (0,1,3,6,8,9)]
        g.cable(path,.041,m,9 if g.near else 5 if g.mid else 3)
        if g.near:
            for s in BOTH:
                g.cyl((.173*s,0,.803),(.117*s,0,.803),.044,ICE,8,caps=False)
                g.cyl((.406*s,0,.561),(.406*s,0,.651),.043,OXIDE,8,caps=False)
    volume(g,-.447,.451,y-.047,y+(.139 if index==2 else .047),.032,.821)
    for x in (-.406,.407):
        if g.mid:
            g.cyl((x,y,-.079),(x,y,.037),.112,STEEL_BLUE,9 if g.near else 5)
            if g.near:
                for j in range(3):
                    a=tau*j/3
                    p=(x+.077*cos(a),y+.077*sin(a),.029)
                    g.cyl(p,add(p,(0,0,.023)),.014,CHROME,6)


def bikes(g):
    g.part()
    for i in range(4):
        stand(g,(i-1.5)*.738,i)
    with g.frame((.043,-.592,0),yaw=3.1,roll=-3.7):
        commuter(g)
        volume(g,-.868,.869,-.101,.179,.01,.867)
    if g.mid:
        with g.frame((-.131,.928,0),yaw=-8,roll=-5):
            wheel(g,.0,True)
            g.cable([(.036,.054,.619),(.062,.061,.806),(.087,.137,.853),
                     (.066,.194,.747),(.039,.145,.633),(.036,.054,.619)],.017,INK,6)
        clip=[(.182,-.553,.631),(.299,-.631,.689),(.366,-.481,.809),
              (.218,-.297,.857),(.093,-.419,.737),(.182,-.553,.631)]
        g.cable(clip,.017,INK,6)
        g.box((.237,-.586,.684),(.077,.071,.061),CHROME,.011)
    p=(.446,1.379,0)
    g.cyl(add(p,(0,0,-.249)),add(p,(0,0,1.466)),.044,STEEL_BLUE,8)
    volume(g,.389,.508,1.312,1.448,.0,1.591)
    g.box((.446,1.379,1.408),(.451,.081,.484),ICE,.021)
    if g.mid:
        for s in BOTH:
            with g.frame((.446,1.379,1.408),yaw=90 if s<0 else -90):
                g.sign(-.044,0,0,.409,.443,DEEP_INK)
                if g.near:
                    with g.frame((-.058,0,-.132),yaw=90):
                        cycle_symbol(g)
                text(g,-.052,0,.127,'P',.111,CARD,1.71)
    if g.near:
        for i in range(6):
            p=.369*cos(i*3.571),1.924*(noise(i,5)-.5),.004
            fallen_leaf(g,p,1.442*i,.813,89+i)
