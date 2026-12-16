"""Road junction hardware and original airport and port wayfinding."""
from aerostyle import *
from operations import trace,ring

REFLECTOR=Mat('fbf7da',.37,.153,.104,4,.639)
DIRECTION=Mat('126056',.548,.239,.019,4,.672)
NAVY=Mat('1d4863',.494,.28,.018,4,.719)
DIAMOND=Mat('ffbc39',.466,.209,.081,4,.69)
DANGER=Mat('dc3826',.476,.216,.043,4,.671)
EDGE=Mat('b8c2bb',.432,.514,0.,4,.571)
ASPHALT=Mat('1b292e',.607,.198,0.,4,.584)


def footprint(g,pts,x0,x1,body,face):
    """Folded aluminium sheet with a contrasting, sealed front."""
    front=[(x0,y,z) for y,z in pts]
    back=[(x1,y,z) for y,z in pts]
    g.poly(front,face,NX)
    g.poly(back,body,X)
    for i,((a,u),(b,v)) in enumerate(zip(pts,pts[1:]+pts[:1])):
        j=(i+1)%len(pts)
        g.poly((front[i],front[j],back[j],back[i]),body,(0,(a+b)*.5,(u+v)*.5))

def softbox(w,h,r,n):
    return [p[:2] for p in rounded_outline(-w*.5,w*.5,-h*.5,h*.5,r,n)[:-1]]

def sign_leg(g,y,top,seed):
    with g.frame((0,y,0)):
        g.box((.063,0,.5*(top-.487)),(.114,.129,top+.487),IRON,.014)
        volume(g,-.012,.145,-.079,.079,-.26,top)
        if not g.mid:
            return
        g.box((.064,0,.079),(.313,.326,.299),FLINT,.031)
        g.box((.064,0,.254),(.209,.249,.071),SASH,.018)
        g.box((.061,0,.531),(.119,.135,.489),NACRE)
        for k in range(2):
            z=.409+k*.201
            g.box((.061,0,z),(.125,.141,.129),HULL)
        if g.near:
            for j in range(11):
                z=.878+j*.093
                disc(g,.003,0,z,.016,INK,7)
                g.face((.123,0,z),(0,.016,0),(0,0,.023),INK,X)
            g.sign(.002,0,.736,.072,.054,RUBY.tint(.686).glow(.263))
            for s in BOTH:
                g.box((.014,s*.059,1.421),(.041,.019,1.227),ZINC)
                g.cyl((.067,s*.099,.286),(.067,s*.099,.312),.022,STEEL,6)
            g.scuff(.001,0,1.401,.092,1.102,RUST,seed,18)
            g.face((.123,0,1.496),(0,.078,0),(0,0,.029),TANGERINE,X)
            g.box((.064,0,top-.014),(.159,.153,.044),STEEL,.013)


def airplane(g,x,y,h,m):
    """Conventional transport pictogram, distinct from the Highline crest."""
    g.ink(x,[(y+h*u,h*v) for u,v in ((-.071,-.427),(.071,-.427),(.064,.373),
                                                          (.029,.501),(-.029,.501),(-.064,.373))],m)
    for s in BOTH:
        for poly in (((.061,.194),(.471,-.056),(.471,-.158),(.064,-.048)),
                     ((.048,-.268),(.191,-.387),(.191,-.467),(.046,-.421))):
            g.ink(x-.0009,[(y+h*s*u,h*v) for u,v in poly],m)


def harbor(g,x,y,h,m):
    ring(g,x,y,.376*h,.101*h,.039*h,m,12)
    g.sign(x-.0004,y,.005*h,.093*h,.628*h,m)
    g.sign(x-.0007,y,.191*h,.417*h,.067*h,m)
    for s in BOTH:
        def xy(p):
            return y+h*p[0]*s,h*p[1]
        g.ink(x-.001,[xy(p) for p in ((0,-.254),(.247,-.177),(.301,-.242),(0,-.401))],m)
        g.ink(x-.001,[xy(p) for p in ((.247,-.177),(.341,-.058),(.372,-.136),(.301,-.242))],m)
        g.ink(x-.002,[xy(p) for p in ((.196,-.072),(.427,.047),(.432,-.237))],m)
        trace(g,x,xy((.029,-.49)),xy((.394,-.368)),h*.042,m)


def guide(g,left,airport):
    g.part()
    seed=551 if airport else 262
    w,h=3.726,1.112
    z=2.734
    for s in BOTH:
        sign_leg(g,1.209*s,3.239,seed+s)
    volume(g,-.135,.038,-w*.5,w*.5,z-h*.5,z+h*.5)
    with g.frame((0,0,z)):
        col=NAVY if airport else DIRECTION
        n=5 if g.near else 3 if g.mid else 1
        footprint(g,softbox(w,h,.116,n),-.111,-.051,EDGE,REFLECTOR)
        g.ink(-.116,softbox(w-.095,h-.095,.086,n),col)
        sign=-1 if left else 1
        with mirror(g,sign):
            # The icon stays upright. Only the single arrow and panel layout
            # change at the opposite junction. Lettering is emitted afterwards.
            arrow(g,-.121,1.357,.002,.654,.608,REFLECTOR)
            if g.mid:
                g.sign(-.119,-1.384,0,.664,.694,REFLECTOR)
                if airport:
                    airplane(g,-.123,-1.384,.578,col)
                else:
                    harbor(g,-.123,-1.384,.587,col)
                g.sign(-.12,.919,0,.018,.748,REFLECTOR)
        if g.mid:
            word='AIRFIELD' if airport else 'PORT'
            text(g,-.121,-.061*sign,.063,word,.266 if airport else .319,
                 REFLECTOR,1.94,3.411,.923 if airport else 1.181)
            if g.near:
                word='HIGHLINE' if airport else 'QUAYSIDE'
                text(g,-.121,-.057*sign,-.236,word,.096,REFLECTOR,1.321,5.745,1.224)
                for s in BOTH:
                    g.box((-.011,0,s*.369),(.071,3.487,.071),STEEL,.007)
                    for t in BOTH:
                        y=1.209*t
                        g.box((.127,y,s*.369),(.081,.314,.092),ZINC,.013)
                        for u in BOTH:
                            g.cyl((.131,y+.113*u,s*.369),(.185,y+.113*u,s*.369),.021,IRON,6)
                        g.cyl((-.125,1.739*t,.428*s),(-.144,1.739*t,.428*s),.024,STEEL,7)
                    g.scuff(-.129,0,.47*s,3.528,.092,EDGE,seed+7*s,13)
                    g.scuff(-.13,1.782*s,0,.13,.853,EDGE,seed+3*s,7)
                with g.frame((-.042,.012,0),yaw=180):
                    plate(g,0,0,0,'COASTAL  /  08',.654,.138,SASH,NACRE)
                # Galvanic corrosion below two rivets and a creased corner.
                for s in BOTH:
                    g.ink(-.13,[(s*1.717,.409),(s*1.758,.407),(s*1.754,.31),(s*1.739,.187)],RUST)
                    g.scuff(-.133,s*1.739,.312,.127,.21,RUST,seed-5*s,8)

def guide_air(g):guide(g,False,True)
def guide_air_left(g):guide(g,True,True)
def guide_port(g):guide(g,False,False)
def guide_port_left(g):guide(g,True,False)


def hazard(g,left=False):
    g.part()
    sign_leg(g,0,2.663,45)
    z=2.171
    volume(g,-.14,.033,-.583,.583,z-.568,z+.568)
    with g.frame((0,0,z)):
        n=4 if g.near else 2 if g.mid else 1
        with g.frame(roll=45):
            footprint(g,softbox(1.11,1.11,.079,n),-.114,-.069,EDGE,DIAMOND)
            g.ink(-.119,softbox(1.019,1.019,.046,n),ASPHALT)
            g.ink(-.124,softbox(.961,.961,.036,n),DIAMOND)
        with mirror(g,-1 if left else 1):
            g.sign(-.129,-.132,-.183,.137,.397,ASPHALT)
            for i in range(6):
                a=pi-.5*pi*i/6
                b=pi-.5*pi*(i+1)/6
                g.ink(-.129,[(.0645+r*cos(t),.0155+r*sin(t)) for r,t in
                            ((.265,a),(.265,b),(.128,b),(.128,a))],ASPHALT)
            g.sign(-.129,.129,.212,.129,.137,ASPHALT)
            g.ink(-.129,[(.1935,.376),(.414,.212),(.1935,.048)],ASPHALT)
        if g.near:
            for s in BOTH:
                g.box((-.029,0,s*.319),(.066,.624,.073),STEEL)
                g.box((.122,0,s*.319),(.093,.284,.071),ZINC)
                g.cyl((-.137,0,s*.541),(-.149,0,s*.541),.019,HULL,7)
                with g.frame(roll=45):
                    g.scuff(-.135,s*.486,0,.086,.906,OXIDE,65+s,9)
            g.scuff(-.135,0,-.317,.604,.176,EDGE,146,11)

def turn(g):hazard(g)
def turn_left(g):hazard(g,True)


def give_way(g):
    g.part()
    sign_leg(g,0,2.479,659)
    z=2.361
    volume(g,-.142,.034,-.518,.518,1.842,2.665)
    with g.frame((0,0,z)):
        def corner(r):
            points=[]
            for i in range(3):
                a=tau*i/3-pi*.5
                d=.071
                for j in range(5 if g.near else 3):
                    t=a-pi/3+tau/3*j/(4 if g.near else 2)
                    points.append(((r-d)*cos(a)+d*cos(t),(r-d)*sin(a)+d*sin(t)))
            return points
        footprint(g,corner(.816),-.114,-.064,EDGE,REFLECTOR)
        g.ink(-.119,corner(.772),DANGER)
        g.ink(-.123,corner(.524),REFLECTOR)
        if g.mid:
            text(g,-.127,0,.051,'YIELD',.132,DANGER,1.952,3.171,1.019)
        if g.near:
            for s in BOTH:
                g.box((-.029,0,s*.283),(.066,.347,.071),STEEL)
                g.box((.132,0,s*.283),(.071,.286,.061),IVORY)
                g.cyl((-.117,s*.551,.31),(-.141,s*.551,.31),.019,HULL,7)
            g.scuff(-.129,0,.35,1.139,.083,EDGE,833,24)
            g.scuff(-.13,0,-.449,.102,.329,RUST,362,7)
