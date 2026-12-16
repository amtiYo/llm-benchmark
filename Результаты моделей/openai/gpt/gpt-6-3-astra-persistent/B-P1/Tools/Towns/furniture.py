"""Miraluz interiors. Portable furniture, linen, travel luggage and guest fittings."""
from deco import *

LEATHER=Mat('7d4b37',.521,.084,tex=3,scale=1.2)
HIDE=Mat('a26b42',.58,.021,tex=3,scale=1.41)
SAGE=paint('63817a')
COBALT=fabric('335a62')
BISCUIT=fabric('c3a76f')
TOWEL=fabric('ece4d1')


def cushion(g,p,size,m,r=.103):
    """Upholstered seat pad with a compressed sidewall and rounded top seam."""
    x,y,z=p
    d,w,h=size
    if not g.near:
        g.box(p,size,m)
        return
    radius=min(r,d*.387,w*.387)
    curve=rounded_outline(x-.5*d,x+.5*d,y-.5*w,y+.5*w,radius,3)
    amount=min(.54*radius,h*.263)
    chamfer=h*.258
    lo=z-h*.5
    hi=z+h*.5
    edge(g,curve,lo+chamfer,hi-chamfer,0,m)
    for s in BOTH:
        level=z+h*.5*s
        ridge=level-chamfer*s
        flat=[station(v,level,-amount) for v in curve[:-1]]
        g.poly(flat,m,mul(Z,s),[a[:2] for a in flat])
        u=0.
        for a,b in zip(curve,curve[1:]):
            p,q=station(a,ridge),station(b,ridge)
            i,j=station(a,level,-amount),station(b,level,-amount)
            span=length(sub(p,q))
            v=unit((a[2],a[3],.376*s))
            t=unit((b[2],b[3],.376*s))
            g.poly((p,q,j,i),m,v,[(u,0),(u+span,0),(u+span,amount),(u,amount)],
                   [v,t,mul(Z,s),mul(Z,s)])
            u+=span


def lounge(g,p,yaw=0,m=BEACH,towel=True):
    """Timber sun lounger, positioned along X with the headrest at +X."""
    with g.frame(p,yaw=yaw):
        volume(g,-1.081,.391,-.373,.373,-.028,.393)
        volume(g,.39,1.027,-.371,.371,.086,.941)
        g.box((-.346,0,.226),(1.528,.784,.138),IPE,.027)
        g.beam((.296,0,.208),(1.119,0,.887),.762,.128,IPE,.019)
        cushion(g,(-.369,0,.356),(1.479,.796,.167),m,.077)
        with g.frame((.664,0,.648),pitch=39):
            cushion(g,ZERO,(1.004,.787,.178),m,.064)
            if g.mid:
                cushion(g,(.279,0,.136),(.312,.679,.152),TOWEL,.071)
                if g.near:
                    for side in BOTH:
                        g.face((.274,side*.227,.219),(.222,0,0),(0,.019,0),MINT,Z)
        for t in BOTH:
            y=t*.323
            g.beam((-.941,y,-.021),(-.78,y,.231),.063,.068,MARQUETRY)
            g.beam((.836,y,-.023),(.621,y,.51),.064,.079,MARQUETRY)
            if g.near:
                g.beam((.207,y,.204),(.953,y,.138),.064,.083,MARQUETRY,.008)
                g.cyl((.941,.334*t,.113),(.941,.395*t,.113),.136,RUBBER,10)
                g.cyl((.941,.393*t,.113),(.941,.412*t,.113),.083,BRASS,8)
                for x in (-.844,.264):
                    g.cyl((x,.391*t,.248),(x,.407*t,.248),.019,GOLD,6)
        if g.near and towel:
            with g.frame((-.741,0,.448),yaw=-8):
                fabric_color=RED_FABRIC if m==MINT else MINT
                g.box((0,0,.009),(.419,.795,.017),fabric_color,.005)
                for t in BOTH:
                    g.face((t*.146,0,.021),(.034,0,0),(0,.77,0),TOWEL,Z)
                g.box((0,.404,-.117),(.419,.023,.264),fabric_color,.007)
                g.face((0,.418,-.196),(.412,0,0),(0,0,.022),TOWEL,Y)


def banquette(g,p,yaw,w,m=COBALT):
    with g.frame(p,yaw=yaw):
        volume(g,-.484,.496,-w*.5,w*.5,.014,.938)
        g.box((0,0,.219),(.904,w,.357),IPE,.042)
        g.box((.374,0,.653),(.248,w-.044,.802),MARQUETRY,.041)
        if not g.mid:
            g.box((-.089,0,.473),(.816,w-.067,.232),m)
            return
        n=max(1,round(w/.893))
        for i in range(n):
            y=(i+.5-n*.5)*w/n
            cushion(g,(-.073,y,.449),(.856,w/n-.018,.248),m,.116)
            with g.frame((.163,y,.777),pitch=76):
                cushion(g,ZERO,(.631,w/n-.039,.218),m.tint(.934),.096)
            if g.near and i in (0,n-1):
                with g.frame((-.141,y,.744),yaw=21 if i else -13,pitch=77,roll=27 if i else 18):
                    cushion(g,ZERO,(.397,.413,.147),BISCUIT if i else RED_FABRIC,.106)
                    for k in (-1,0,1):
                        g.face((.081*k,0,.076),(.034,0,0),(0,.277,0),CREAM_FABRIC,Z)
        for s in BOTH:
            g.box((-.068,(w*.5-.053)*s,.509),(.89,.124,.502),MARQUETRY,.049)
            g.box((-.067,(w*.5-.063)*s,.759),(.901,.157,.052),IPE,.013)


def ottoman(g,p,col=MINT,r=.369):
    with g.frame(p):
        volume(g,-r*.88,r*.88,-r*.88,r*.88,.013,.553)
        if g.near:
            g.revolved(ZERO,(0,0,.551),[(.012,r*.74),(.123,r*.837),(.13,r*.934),(.874,r),(.97,r*.937),(1,r*.741)],
                       [WALNUT,BRASS,col,col,col],14)
            cylinder(g,0,0,.414,.433,r*1.013,BEACH,14,cap=False)
        else:
            cylinder(g,0,0,.014,.542,r,col,7)


def pedestal(g,p,r=.427,h=.576,m=MARBLE):
    with g.frame(p):
        volume(g,-r*.76,r*.76,-r*.76,r*.76,.003,h)
        n=15 if g.near else 7
        cylinder(g,0,0,.0,.061,r*.57,BRASS,n)
        g.cyl((0,0,.061),(0,0,h-.039),r*.179,MARQUETRY,n,r*.127)
        cylinder(g,0,0,h-.081,h,r,m,n)
        if g.near:
            cylinder(g,0,0,h-.057,h-.033,r+.008,GOLD,n,cap=False)


def case(g,p,yaw,m=HIDE,size=(.512,.739,.254)):
    d,w,h=size
    with g.frame(p,yaw=yaw):
        g.box((0,0,h*.5),(d,w,h),m,.041)
        if not g.near:
            return
        g.box((0,0,.521*h),(d+.014,w+.014,.021),WALNUT)
        for s in BOTH:
            y=.341*w*s
            g.box((0,y,.5*h),(d+.021,.056,h+.013),WALNUT,.008)
            g.box((-.5*d-.019,y,.521*h),(.022,.071,.058),GOLD,.003)
            g.box((-.5*d-.037,y,.521*h),(.017,.046,.017),HIDE)
            for xsign in BOTH:
                g.box((xsign*(d*.5-.036),s*(w*.5-.039),h-.022),(.081,.087,.059),BRASS,.013)
        x=-.5*d-.016
        g.cable([(x,-.116,.69*h),(x-.041,-.09,.711*h),(x-.059,-.058,.746*h),
                 (x-.059,.057,.746*h),(x-.046,.089,.709*h),(x,.103,.681*h)],.014,LEATHER,6)
        g.face((-.132,.109,h+.005),(.083,.017,0),(-.027,.129,0),IVORY,Z)


def luggage(g,p,yaw=0.):
    """Bellman's cart with a brass birdcage and stacked leather cases."""
    with g.frame(p,yaw=yaw):
        volume(g,-.332,.332,-.581,.581,.06,1.476)
        rounded(g,-.396,.396,-.621,.621,.156,.284,.143,BRASS,4)
        rounded(g,-.367,.367,-.596,.596,.276,.317,.121,RED_FABRIC,3)
        for s in BOTH:
            y=.532*s
            points=[(-.292,y,.312),(-.292,y,1.343)]
            for i in range(1,7):
                t=pi*(1-i/6)
                points.append((.292*cos(t),y,1.343+.367*sin(t)))
            points.append((.292,y,.312))
            g.cable(points,.041,GOLD,8 if g.near else 4)
            for t in BOTH:
                x=.282*t
                g.cyl((x-.043,y,.098),(x+.043,y,.098),.103,RUBBER,10 if g.near else 5)
                if g.near:
                    g.cyl((x-.051,y,.098),(x+.051,y,.098),.057,BRASS,9)
                    cylinder(g,x,y,.308,.413,.058,MARQUETRY,8)
            if g.near:
                g.cyl((-.291,y,.727),(.291,y,.727),.023,BRASS,8)
        g.cyl((0,-.55,1.719),(0,.55,1.719),.047,GOLD,8)
        if g.near:
            g.revolved((0,0,1.751),(0,0,1.971),[(0,.086),(.25,.041),(.57,.099),(.873,.074),(1,.028)],
                       GOLD,12)
            g.cyl((.29,-.536,.441),(.29,.536,.441),.026,BRASS,8)
        case(g,(0,0,.321),2.,LEATHER,(.51,.917,.28))
        case(g,(-.012,-.052,.622),-6.,SAGE,(.447,.699,.244))
        if g.mid:
            case(g,(.013,-.009,.879),1.,HIDE,(.404,.552,.21))


def wall_picture(g,x,y,z,w,h,style=0):
    """An original graphic print of a reef, evening sun and distant headland."""
    g.box((x,y,z),(.093,w,h),MARQUETRY,.022)
    if not g.mid:
        return
    x-=.051
    sky=(PLAIN_SUN,JADE,LOTUS)[style%3]
    water=(PATINA,DEEP_BLUE,SOAPSTONE)[style%3]
    g.sign(x,y,z,w-.122,h-.122,CREAM_FABRIC)
    d,b=.398*w,.351*h
    g.sign(x-.005,y,z,d*2,b*2,sky)
    if g.near:
        r=.366*min(d,b)
        off=.318*d*(1 if style%2 else -1)
        sun=[(y+off+r*cos(tau*i/21),z+.436*b+r*sin(tau*i/21)) for i in range(21)]
        g.ink(x-.008,sun,PALE_YELLOW)
        for i in range(4):
            q=z+b*(.357-.171*i)
            a=y+d*(.251-.464*noise(i,style))
            g.ink(x-.012-i*.002,[(y-d,z-.181*b),(a,q),(y+d,z-.18*b)],water.tint(.621+.145*i))
        g.sign(x-.024,y,z-.589*b,2*d,.822*b,water)
        for i in range(7):
            q=z-(.211+.106*i)*b
            v=y+off+.119*noise(i,style)
            g.sign(x-.028,v,q,d*(.16+.257*noise(i,38)),.018,PALE_YELLOW)


PLAIN_SUN=plaster('ce7444')
JADE=plaster('76a397')
PALE_YELLOW=paint('edc783')


def bed(g,p,yaw,duvet=CREAM_FABRIC,throw=MINT):
    """King-sized bed with a timber headboard and hotel runner."""
    with g.frame(p,yaw=yaw):
        volume(g,-1.163,1.184,-1.001,1.001,.041,.694)
        g.box((0,0,.252),(2.205,1.912,.391),MARQUETRY,.037)
        cushion(g,(-.061,0,.541),(2.223,2.035,.316),duvet,.122)
        g.box((1.104,0,.722),(.179,2.411,1.421),IPE,.063)
        if g.mid:
            g.box((-.627,0,.713),(.741,2.017,.043),throw,.011)
            for s in BOTH:
                cushion(g,(.61,.473*s,.781),(.558,.873,.216),CREAM_FABRIC,.113)
                with g.frame((.279,s*.431,.834),pitch=61):
                    cushion(g,ZERO,(.36,.448,.179),BISCUIT,.087)
                if g.near:
                    g.box((-.627,s*1.02,.568),(.74,.034,.323),throw,.006)
                    g.face((-.627+s*.294,0,.743),(.026,0,0),(0,1.991,0),TOWEL,Z)
            if g.near:
                for i in range(13):
                    g.box((.994,.173*(i-6),.954),(.044,.075,.873),WALNUT)
                g.box((1.,0,1.384),(.103,2.278,.076),BRASS)
