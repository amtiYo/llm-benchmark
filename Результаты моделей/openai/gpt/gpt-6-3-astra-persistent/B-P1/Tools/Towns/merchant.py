"""Lima's shaded juice terrace and sun-faded festival flags."""
from forge import *
from stencil import text
from deco import volume
from arcades import cloth
from homes import basket
from market import produce
from fallen import flyer,fallen_leaf
from verge import grass

MILK=fabric('e8d8b8')
PEEL=fabric('cb6537')
TURMERIC=fabric('d59849')
TEAL=fabric('2b7774')
INK_BLUE=fabric('32566a')
ROSE=fabric('bf5851')
CANARY=aged('d99d39')
GULF=aged('286c6d')
FERRO=aged('445258')
ENAMEL=Mat('ddd0ac',.298,.327,tex=4,scale=.831)
LEMON=paint('e39d2a')
MINT=paint('9eb448')
TABLE=timber('9b6f46')
CHALK=Mat('e5dfc2',.868,.0,tex=1,scale=1.38)
SLATE=Mat('2c4441',.763,.03,tex=1,scale=1.16)
PEACH=plaster('ce7754')
TWINE=timber('83653e')
FLOOR=.114


def pennants(g):
    """The anchors are 19 m apart at X = ±9.5 and Z = 0."""
    g.part()
    def line(t):
        return (19*(t-.5),.107*sin(t*pi)+.052*sin(5*tau*t),-.823*4*t*(1.-t))
    count=25
    n=count*2 if g.near else count if g.mid else 13
    g.cable([line(i/n) for i in range(n+1)],.014 if g.near else .021,
            TWINE,5 if g.near else 3)
    colors=PEEL,TEAL,MILK,TURMERIC,ROSE,INK_BLUE
    for i in range(count):
        mid=(i+.5)/count
        shade=colors[(i+int(i/7))%len(colors)].vary(i,.094)
        height=.441+.186*noise(i,32)
        width=.436+.141*noise(i,51)
        phase=i*.931
        torn=i in (7,14,22)
        if i in (4,18):
            height*=.47
        def corner(s,t):
            taper=1.-(.184 if torn else .946)*t
            x,y,z=line(mid+(s-.5)*taper*width/19.)
            gust=.267+.386*noise(i,87)
            t*=1.-(.391*(1.-abs(2.*s-1.)) if torn and t>.99 else 0.)
            return (x+(.073+.052*sin(phase))*t*t,
                    y+gust*t*.379+.083*sin(3.64*s+phase)*t,
                    z-(height-.058*sin(3.14*s+phase))*t-.041*sin(2.531*t))
        if not g.mid:
            pts=[corner(0,0),corner(1,0),corner(.5,1)]
            for norm in (Y,NY):
                g.poly(pts,shade,norm)
            continue
        rows=3 if g.near else 1
        columns=2 if g.near or torn else 1
        for u in range(rows):
            a,b=u/rows,(u+1)/rows
            for v in range(columns):
                c,d=v/columns,(v+1)/columns
                cloth(g,[corner(c,a),corner(d,a),corner(d,b),corner(c,b)],shade,NY)
        if g.near:
            for s in (0,1):
                p=corner(s,0)
                g.cyl(sub(p,(.021,0,.0)),add(p,(.021,0,.0)),.023,IVORY,5)
        if i%4==1:
            tip=line((i+1)/count)
            g.cyl(tip,sub(tip,(0,0,.129)),.024,INK,5)
            g.cyl(sub(tip,(0,0,.117)),sub(tip,(0,0,.213)),.046,GLOW.glow(2.013),6,.017)


def citrus(g,x,y,z,r,peel=LEMON):
    """Original sliced citrus roundel, facing the street."""
    def disk(n):
        return [(y+r*cos(j*tau/n),z+r*sin(j*tau/n)) for j in range(n)]
    n=21 if g.near else 11
    g.ink(x,disk(n),CHALK)
    for i in range(7):
        a=i*tau/7+.261
        def pt(t,s):
            return y+r*s*cos(t),z+r*s*sin(t)
        g.ink(x-.004,[pt(a-.273,.161),pt(a-.393,.798),pt(a,.871),
                      pt(a+.393,.798),pt(a+.273,.161)],peel)
    g.ink(x-.006,[(y,z+r*.873),(y+r*.461,z+r*1.424),
                  (y+r*1.173,z+r*1.348),(y+r*.611,z+r*.988)],MINT)


def brand(g,x,y,z,width,height):
    if g.mid:
        g.sign(x,y,z,width,height,GULF)
        text(g,x-.007,y+width*.124,z,'LIMA',height*.536,CHALK,1.552,3.669,1.132,-.069)
        citrus(g,x-.008,y-width*.317,z-height*.052,height*.327)
        if g.near:
            for s in BOTH:
                g.sign(x-.004,y,z+height*.446*s,width*.957,.017,CANARY)


def cafe_base(g):
    g.box((0,0,-.262),(4.189,5.622,.678),CONCRETE,.024,solid=False)
    volume(g,-2.097,2.097,-2.814,2.814,-.361,FLOOR)
    if g.mid:
        count=20 if g.near else 6
        for i in range(count):
            d=4.173/count
            x=(i-(count-1)*.5)*d
            g.box((x,0,.091),(d-.008,5.599,.046),TABLE.vary(i,.117),skip=(NZ,))
            if g.near:
                for s in BOTH:
                    g.face((x,s*2.661,.116),(.013,0,0),(0,.021,0),IRON,Z)
        for s in BOTH:
            g.box((0,s*2.798,.046),(4.199,.062,.141),ASH)
            g.box((s*2.091,0,.031),(.043,5.511,.162),GULF)
            for i in range(12 if g.near else 3):
                y=(i-5.5)*.443 if g.near else (i-1)*1.549
                g.box((s*2.107,y,.033),(.027,.217 if g.near else .917,.113),ENAMEL)
    else:
        g.face((0,0,FLOOR),(4.176,0,0),(0,5.611,0),TABLE,Z)


def awning(g):
    """Torn scallops and battened canvas over a timber frame."""
    x0,x1=-1.776,1.751
    z0,z1=2.456,3.036
    for side in BOTH:
        y=2.463*side
        for x,z in ((x0,z0),(x1,z1)):
            g.box((x,y,(z+FLOOR)*.5),(.122,.124,z-FLOOR+.184),OAK,.016,solid=True)
            if g.mid:
                g.box((x,y,.343),(.159,.153,.477),GULF,.011)
                g.beam((x,y,z-.649),(x,y-.78*side,z-.031),.067,.084,TEAK)
                if g.near:
                    g.beam((x,y,z-.467),(x+.421*(-1 if x>0 else 1),y,z-.023),.059,.071,TEAK)
                    for j in range(4):
                        g.box((x,y,z-.173+j*.031),(.137,.142,.023),TWINE,.006)
        track=[(x0-.182,y,z0),(-.888,y,2.528),(.649,y,2.732),(x1+.139,y,z1)]
        for i,(a,b) in enumerate(zip(track,track[1:])):
            g.beam(a,b,.137 if i!=1 else .141,.097,TEAK)
    for x,z in ((x0,z0),(x1,z1)):
        g.box((x,0,z),(.149,5.346,.129),TEAK,.019)
    volume(g,-1.943,1.841,-2.593,2.593,2.427,2.846)
    count=15 if g.mid else 7
    def point(u,v):
        droop=.186*sin(v*pi)
        w=.076+.051*sin(u*tau*5+.721*sin(v*4.181))
        t=.051*sin(u*37.2+1.771*v)*sin(v*pi)
        return -2.046+3.983*v,5.394*(u-.5),2.697+.632*v-droop-w*sin(u*pi)+t
    for i in range(count):
        a,b=i/count,(i+1)/count
        col=(MILK if i%2 else TURMERIC if i in (4,10) else PEEL).vary(i,.084)
        n=6 if g.near else 3 if g.mid else 1
        for j in range(n):
            lo,hi=j/n,(j+1)/n
            corners=[point(a,lo),point(b,lo),point(b,hi),point(a,hi)]
            if g.mid:
                cloth(g,corners,col,Z)
            else:
                g.poly(corners,col,Z)
        if g.mid:
            p,q=point(a,0),point(b,0)
            h=.222+.063*sin(i*.783)
            # The loose outer panel has a split and an incomplete hem.
            if i==12:
                for t in (0,.413):
                    u=lerp(p,q,t)
                    v=lerp(p,q,t+.382)
                    tri=(u,v,add(u,(-.112,.031,-.289+.218*t)))
                    for side in (NX,X):
                        g.poly(tri,col,side)
            else:
                p0,q0=add(p,(-.027,0,-h*.693)),add(q,(-.026,0,-h*.693))
                lo,hi=add(p,(-.043,.068,-h)),add(q,(-.041,-.068,-h))
                face=[p,p0,lo,hi,q0,q]
                g.poly(face,col,NX)
                g.poly([add(pt,(.006,0,0)) for pt in face],col.tint(.817),X)
                if g.near:
                    g.poly([sub(lo,(.006,0,.0)),sub(hi,(.006,0,.0)),
                            add(hi,(-.006,0,.024)),add(lo,(-.006,0,.024))],MILK,NX)
        if g.near and i%2==0:
            x,y,z=point(a,.972)
            g.cyl((1.736,y,3.036),(x,y,z),.014,TWINE,5)
            x,y,z=point(a,.028)
            g.cyl((-1.769,y,2.459),(x,y,z),.014,TWINE,5)
    if g.mid:
        for s in BOTH:
            x=1.334*s
            height=2.799 if s>0 else 2.588
            g.sag((x,-2.459,height),(x,2.459,height),.014,INK,.17,12,4)
            for side in BOTH:
                g.cyl((x,side*2.459,height),(x,side*2.459,2.921 if s>0 else 2.484),.016,INK,5)
            if g.near:
                for i in range(6):
                    u=(i+.5)/6
                    y=4.918*u-2.459
                    z=height-.68*u*(1-u)
                    g.cyl((x,y,z),(x,y,z-.059),.034,RUBBER,5)
                    g.cyl((x,y,z-.051),(x,y,z-.149),.049,GLOW.glow(2.134),7,.026)


def chair(g,p,yaw,col):
    """Bent and painted tube frame with a slatted teak seat."""
    with g.frame(p,yaw=yaw):
        volume(g,-.233,.256,-.231,.231,.013,.712)
        if not g.near:
            g.box((0,0,.441),(.512,.456,.063),TABLE)
            g.box((.211,0,.733),(.039,.442,.42),col)
            if g.mid:
                for s in BOTH:
                    g.box((0,s*.181,.234),(.207,.052,.424),col)
            return
        for s in BOTH:
            y=.191*s
            g.cable([(-.226,y,0),(-.172,y,.392),(-.142,y,.413),
                     (.169,y,.413),(.22,y,.002)],.019,col,6)
            g.cyl((-.179,y,.169),(.198,y,.169),.011,col,5)
        g.cable([(.181,-.211,.113),(.219,-.217,.611),(.259,-.218,.831),
                 (.269,-.168,.901),(.271,0,.933),(.269,.168,.901),
                 (.259,.218,.831),(.219,.217,.611),(.181,.211,.113)],.024,col,7)
        for i in range(5):
            x=(i-2)*.094
            g.box((x,0,.444),(.086,.467,.041),TABLE.vary(i,.113),.005)
        for i in range(2):
            g.box((.244+i*.011,0,.696+.109*i),(.061,.441,.093),col,.013)
            for side in BOTH:
                g.cyl((.203+i*.011,side*.174,.682+i*.113),(.222+i*.011,side*.174,.682+i*.113),
                      .012,STEEL,6)


def juice(g,p,col=ORANGE):
    """Enamel tumbler with a paper straw."""
    with g.frame(p):
        g.revolved(ZERO,(0,0,.143),[(0,.037),(.182,.041),(.949,.054),(1.,.049)],
                   [IVORY,col,ENAMEL],8)
        g.cyl((0,0,.143),(0,0,.149),.043,LEMON,8)
        g.cyl((.014,.011,.147),(.037,.029,.234),.005,WHITE,5)


def round_table(g,y,side):
    with g.frame((-.338,y,FLOOR)):
        volume(g,-.393,.393,-.392,.392,0,.749)
        n=16 if g.near else 8
        g.cyl((0,0,.701),(0,0,.762),.486,ENAMEL,n)
        g.cyl((0,0,.039),(0,0,.706),.064,GULF,7)
        g.cyl(ZERO,(0,0,.054),.287,FERRO,n,.244)
        if g.near:
            g.cyl((0,0,.739),(0,0,.758),.497,CANARY,n,caps=False)
            juice(g,(-.126,.224,.763))
            juice(g,(.106,.094,.763),GULF)
            if side>0:
                basket(g,(.114,-.208,.767),.711)
            else:
                flyer(g,(-.021,-.177,.76),38,0)
        chair(g,(-.823,.027*side,.0),180-12*side,CANARY)
        chair(g,(.784,-.168*side,.0),23*side,GULF)


def menu(g,p):
    with g.frame(p,yaw=14):
        volume(g,-.271,.271,-.337,.337,.021,1.129)
        for s in BOTH:
            g.beam((.302,.269*s,.021),(.014,.269*s,1.116),.071,.063,ASH)
            g.beam((.228,.283*s,.352),(-.217,.283*s,.352),.047,.061,OAK)
        if g.mid:
            with g.frame((-.154,0,.585),pitch=-14):
                g.box(ZERO,(.081,.706,1.144),TABLE,.021)
                g.sign(-.048,0,0,.637,1.041,SLATE)
                if g.near:
                    text(g,-.054,0,.363,'LIMA',.135,CHALK,1.413,4.163,.973,.064)
                    g.sign(-.054,0,.241,.414,.021,PEEL)
                    for i,fruit in enumerate(('MANGO','GUAVA','PAPAYA')):
                        text(g,-.055,0,.123-.108*i,fruit,.074,CHALK,1.213,3.678,.987)
                    citrus(g,-.055,0,-.314,.108,MINT)
            g.box((0,0,1.119),(.142,.782,.088),OAK,.018)
        else:
            g.box((-.126,0,.593),(.084,.682,1.097),SLATE)


def counter(g):
    with g.frame((1.321,.124,FLOOR)):
        volume(g,-.419,.429,-1.183,1.187,.0,1.022)
        g.box((0,0,.638),(.756,2.358,.726),CANARY,.036)
        g.box((0,0,1.036),(.907,2.507,.099),ENAMEL,.018)
        if g.mid:
            for s in BOTH:
                y=.946*s
                g.cyl((-.281,y,.23),(-.443,y,.23),.239,RUBBER,11)
                g.cyl((-.422,y,.23),(-.463,y,.23),.193,FERRIC,11)
                g.cyl((-.461,y,.23),(-.479,y,.23),.073,STEEL,9)
                g.box((.227,y,.148),(.107,.123,.311),GULF)
                g.box((0,s*1.153,.647),(.811,.113,.717),GULF)
            if g.near:
                for i in range(13):
                    v=.161*(i-6)
                    g.box((-.383,v,.651),(.079,.141,.624),PEACH.vary(i,.119))
                produce(g,(-.034,-.756,1.091),21,0,.746)
                produce(g,(-.017,.039,1.092),33,2,.746)
                basket(g,(-.122,.731,1.092),1.016)
                for i in range(3):
                    g.cyl((.218,.639+.136*i,1.086),(.218,.639+.136*i,1.394),.06,IVORY,7,.051)
                    for j in range(4):
                        z=1.182+j*.041
                        g.cyl((.218,.639+.136*i,z),(.218,.639+.136*i,z+.019),.064,GULF,7,caps=False)
            g.box((-.423,0,.652),(.082,1.686,.541),IVORY,.023)
            brand(g,-.471,0,.651,1.574,.457)
        for s in BOTH:
            g.cyl((.349,s*1.116,1.047),(.349,s*1.116,2.509),.047,GULF,7)
        g.box((.329,0,2.076),(.166,2.498,.711),TEAK,.036)
        brand(g,.237,0,2.077,2.407,.637)
        if g.near:
            for side in BOTH:
                g.box((.311,side*1.177,2.041),(.188,.071,.832),OAK)
                g.box((.207,side*.857,1.748),(.088,.411,.077),GLOW.glow(2.181),.01)


FERRIC=aged('737568')


def cafe(g):
    g.part()
    cafe_base(g)
    awning(g)
    counter(g)
    for s in BOTH:
        round_table(g,1.673*s,s)
    menu(g,(-1.781,-1.209,FLOOR))
    if g.mid:
        with g.frame((1.349,-1.852,FLOOR),yaw=-8):
            g.box((0,0,.221),(.621,.883,.431),TABLE,.021,solid=True)
            produce(g,(0,0,.442),17,3,.746)
        if g.near:
            with g.frame((1.312,1.936,FLOOR),yaw=8):
                g.box((0,0,.247),(.623,.773,.506),GULF,.039)
                basket(g,(0,0,.508),1.172)
            grass(g,(1.226,2.469,FLOOR),.761,64)
            for i in range(6):
                v=4.931*(noise(i,9)-.5)
                fallen_leaf(g,(-1.737+.177*sin(i*2.319),v,FLOOR+.003),i*2.39,.811,i+19)
    g.spot((.087,0,FLOOR+.018))
