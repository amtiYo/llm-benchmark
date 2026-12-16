"""The night shift, a few minutes after the annunciator went off."""
from volta import *
from operations import PAPER,paperwork

OVERALLS=fabric('365b6b')
WAX=fabric('b5842e')
PLASTIC=Mat('f4ac26',.322,.129,0,4,.447)
BADGE=paint('dd8133')
TAPE=Mat('ebdaa4',.41,.138,.059,3,.471)
NOTICE=paint('ddded1')


def hard_hat(g,p,yaw,blue=False):
    """Short brim safety helmet, raised crown ridge and two reflective panels."""
    col=STEAM if blue else PLASTIC
    with g.frame(p,yaw=yaw):
        cylinder(g,-.024,0.,.001,.013,.162,col,12)
        g.revolved(ZERO,(0,0,.148),[(.039,.146),(.396,.137),(.728,.114),(.92,.074),(1.,.026)],col,12)
        g.box((.012,0.,.142),(.119,.021,.022),col,.006)
        g.box((-.126,0.,.074),(.015,.074,.023),TAPE)
        for s in BOTH:
            g.box((.006,.139*s,.068),(.061,.007,.019),TAPE)


def oilskin(g,x,y,z,seed):
    """A folded work jacket on its hook, with reflective cuffs and pockets."""
    col=OVERALLS if seed%2 else WAX
    with g.frame((x,y,z),roll=-4 if seed%2 else 4):
        g.cyl((-.051,0.,.011),(.161,0.,.011),.033,STEEL,6)
        g.poly([(-.002,-.176,-.143),(-.003,0.,.031),(-.005,.183,-.128),
                (-.024,.213,-.738),(-.015,-.163,-.794)],col,NX)
        for s in BOTH:
            g.box((-.042,.092*s,-.443),(.089,.146,.576),col,.023)
            g.sign(-.091,.089*s,-.267,.118,.043,TAPE)
            g.sign(-.091,.098*s,-.615,.127,.069,TAPE)
            g.sign(-.094,.088*s,-.43,.107,.116,col.tint(.7))
            g.beam((.021,.151*s,-.133),(-.021,.231*s,-.631),.122,.086,col)
            g.box((-.033,.239*s,-.584),(.091,.103,.057),TAPE)
        g.sign(-.095,0.,-.461,.022,.548,CAST)


def locker_row(g):
    for i in range(5):
        y=(i-2)*.646
        col=(BOILER,STEAM,BAY,BOILER,CAST)[i]
        g.box((0.,y,.993),(.71,.631,1.883),col,.024)
        if i not in (2,4):
            g.sign(-.359,y,1.017,.576,1.706,col.tint(.864))
            g.box((-.379,y+.216,.965),(.063,.039,.159),STEEL,.011)
            for k in range(6):
                g.box((-.369,y,1.758-.044*k),(.059,.413,.023),DUSK,skip=(Y,NY,X,NZ))
            plate(g,-.364,y,1.266,'N '+str(41+i),.246,.143,DUSK,TAPE)
            g.sign(-.364,y,.449,.482,.017,MARKER)
            g.scuff(-.366,y,.371,.574,.265,BLISTER,i+67,7)
        else:
            g.sign(-.358,y,1.023,.572,1.727,DUSK)
            g.box((-.431,y,1.603),(.198,.534,.043),IRON)
            g.box((-.418,y,.432),(.148,.53,.063),IRON)
            oilskin(g,-.443,y,1.379,i//2)
            for s in BOTH:
                g.box((-.438,y+.126*s,.328),(.182,.138,.136),RUBBER,.036)
            with g.frame((-.361,y-.292,1.017),yaw=76.):
                g.box((0.,.287,0.),(.043,.573,1.704),col,.016)
                g.face((.027,.276,.11),(0.,.277,0.),(0.,0.,.417),PAPER,X)
                for k in range(7):
                    w=.192*noise(i,k)
                    g.face((.029,.184+w*.5,.243-.041*k),(0.,w+.016,0.),(0.,0.,.011),DUSK,X)
    hard_hat(g,(-.067,-.912,1.941),11)
    hard_hat(g,(-.022,-.411,1.943),127,True)
    hard_hat(g,(-.141,1.104,1.948),-16)


def rec_board(g):
    """A shift roster, a callout strip and a coloured section of the plant."""
    g.box((.223,0.,1.261),(.171,3.018,2.426),STEAM,.029)
    g.box((.11,0.,1.69),(.103,2.822,1.328),BRINE,.022)
    g.sign(.054,0.,1.697,2.748,1.214,DUSK)
    g.sign(.049,0.,2.142,2.731,.203,CAST)
    text(g,.047,-.173,2.157,'SHIFT C',.154,WHITE,1.919,4.104)
    work_badge(g,.045,-1.182,2.144,.181)
    for k in range(6):
        y=-1.118+k*.268
        g.sign(.045,y,1.681,.224,.497,PAPER)
        g.sign(.042,y,1.809,.162,.061,BADGE if k==1 else BOILER)
        for i in range(7):
            w=.067+.092*noise(i,k)
            g.sign(.04,y-.078+.5*w,1.732-.039*i,w,.008,CAST)
        g.sign(.034,y,1.899,.051,.023,MARKER)
        g.sign(.032,y,1.272,.164,.052,PILOT if k==3 else STEAM)
    g.sign(.042,.91,1.593,.753,.751,BOILER)
    ring(g,.036,.911,1.619,.281,.036,STEEL,18)
    ring(g,.034,.911,1.619,.159,.036,POLLEN_SHIFT,16)
    for i in range(4):
        t=tau*i/4
        trace(g,.029,(.911+.144*cos(t),1.619+.144*sin(t)),(.911+.314*cos(t),1.619+.314*sin(t)),.041,NACRE)
    g.sign(.027,.911,1.618,.081,.093,TOPAZ)
    for y in (-1.111,1.111):
        g.box((-.071,y,.481),(.643,.609,.941),BOILER,.032)
        for k in range(3):
            g.box((-.411,y,.207+.254*k),(.067,.553,.226),CAST,.017)
            g.box((-.465,y,.243+.254*k),(.051,.217,.044),STEEL)
    g.box((-.111,0.,.951),(.817,3.196,.094),LAMINA,.017)
    g.box((.037,0.,2.441),(.49,3.111,.131),CAST)
    strip(g,(-.159,0.,2.381),2.416,TUBE)
    paperwork(g,(-.193,-.447,.998),-8,3)
    paperwork(g,(-.138,.064,.998),11,7)
    hard_hat(g,(-.14,.977,1.001),-59)
    cup_x,cup_y=-.267,-1.119
    cylinder(g,cup_x,cup_y,1.001,1.159,.063,SALTWHITE,9,cap=False)
    cylinder(g,cup_x,cup_y,1.002,1.154,.058,MUTED,9)
    g.loop((cup_x,cup_y-.072,1.064),X,.046,.009,SALTWHITE,9,4)

POLLEN_SHIFT=paint('ebbe4f')


def personal(g,upper):
    if upper:
        p,yaw=(-9.529,6.937,TRANSFER),180.
    else:
        p,yaw=(9.671,-4.271,FLOOR),0.
    with g.frame(p,yaw=yaw):
        if g.near:
            if upper:
                volume(g,-.827,.371,-1.61,1.61,0.,2.049)
                locker_row(g)
            else:
                volume(g,-.51,.361,-1.623,1.623,0.,2.451)
                rec_board(g)
        elif g.mid:
            g.box((0.,0.,.991),(.741,3.219,1.986),BOILER)
            for j in range(4):
                g.sign(-.377,(j-1.5)*.637,1.049,.048,1.758,DUSK)


def gallery_station(g,i,t):
    """A circular walkway's pressure cabinets. The concrete foot is built
    into the annular deck and survives even if the upper stack falls.
    """
    with g.frame((0.,0.,TRANSFER),yaw=t):
        with g.frame((11.67,0.,0.),yaw=180):
            w=1.913 if i!=1 else 2.441
            col=(MACHINERY,CAST,BOILER)[i]
            h=1.757 if i!=1 else 1.268
            g.box((0.,0.,.154),(.953,w+.18,.319),BLISTER,.049,solid=True)
            g.box((0.,0.,h*.5+.214),(.769,w,h),col,.038,solid=True)
            g.box((.016,0.,h+.218),(.907,w+.109,.148),CAST)
            if not g.near:return
            g.sign(-.39,0.,h*.5+.227,w-.153,h-.172,DUSK)
            g.sign(-.395,0.,h+.026,w-.196,.147,BRINE)
            g.chevrons(-.397,0.,.479,w-.213,.166,MARKER,SALTWHITE,18,.376)
            text(g,-.399,-.359,.826,'P 0'+str(i+1),.266,IVORY,1.928,3.817)
            if i!=1:
                dial(g,(-.456,-.427,1.319),.216,61*i)
                for j in range(7):
                    g.box((-.396,.384,1.537-.093*j),(.069,.636,.051),STEAM,
                          skip=(Y,NY,X,NZ))
            else:
                g.box((-.431,.476,.871),(.119,.724,.139),MARKER)
            for j in range(6):
                v=.166+.085*j
                g.box((-.441,v,.713),(.093,.067,.053),PILOT if (j+i)%2 else CORROSION)
            for s in BOTH:
                g.box((.391,.467*w*s,h*.5+.136),(.176,.13,h+.106),CORROSION)
                g.box((.145,.514*w*s,h*.5+.31),(.137,.087,.467),TARNISH)
            strip(g,(-.416,0.,h+.183),w-.217,TOPAZ)
