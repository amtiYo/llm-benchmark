"""Portable expedition equipment, harbour cargo, pier and shattered masonry."""
from math import atan2, degrees
from forge import *
from stencil import text, plate, arrow

def octagonal_case(g,z0,z1,depth,width,chamfer,m):
    x=depth/2
    y=width/2
    c=chamfer
    xy=[(-x,-y+c),(-x+c,-y),(x-c,-y),(x,-y+c),(x,y-c),(x-c,y),(-x+c,y),(-x,y-c)]
    lower=[(a,b,z0) for a,b in xy]
    upper=[(a,b,z1) for a,b in xy]
    g.poly(lower,m,NZ)
    g.poly(upper,m,Z)
    for i in range(8):
        j=(i+1)%8
        g.poly((lower[i],lower[j],upper[j],upper[i]),m)

def chest(g):
    g.part()
    g.solid((0,0,.29),(1.04,.59,.58))
    enamel=paint('f5872c')
    brass=paint('ffa735')
    amber=lamp('ffbf4a',6)
    with g.frame(yaw=90):
        if g.mid:
            octagonal_case(g,.02,.536,.546,.99,.053,DARK)
            octagonal_case(g,.355,.389,.567,1.008,.057,amber)
            octagonal_case(g,.391,.486,.56,1.001,.055,enamel)
        else:
            g.box((0,0,.272),(.55,.99,.53),enamel)
            g.box((0,0,.37),(.567,1.008,.043),amber)
        for side in BOTH:
            y=side*.363
            g.box((0,y,.294),(.592,.116,.583),INK,.023)
            if g.mid:
                g.box((0,y,.577),(.335,.082,.026),brass,.009)
                g.box((0,side*.457,.288),(.515,.091,.542),enamel,.029)
                g.box((0,side*.502,.298),(.326,.038,.266),DARK,.014)
                g.box((0,side*.518,.316),(.241,.014,.06),STEEL,.006)
                if g.near:
                    for side_x in BOTH:
                        g.box((side_x*.124,side*.518,.293),(.036,.014,.114),INK,.005)
                        g.cyl((side_x*.124,side*.514,.338),(side_x*.124,side*.525,.338),.011,ZINC,8)
                    g.box((0,side*.518,.245),(.229,.013,.046),RUBBER,.005)
                    for strip in (-1,0,1):
                        g.box((strip*.104,side*.493,.104),(.064,.036,.127),INK,.008)
                    g.box((0,side*.483,.033),(.378,.063,.051),RUBBER,.007)
        g.box((0,0,.543),(.418,.54,.036),enamel,.014)
        with g.frame((0,0,.565),pitch=-90):
            g.brand(0,0,0,.177,INK)
        for angle in (0,180):
            with g.frame(yaw=angle):
                if not g.mid:
                    g.sign(-.28,0,.198,.39,.113,INK)
                    g.brand(-.283,0,.198,.072,AQUA)
                    continue
                g.box((-.271,0,.177),(.033,.55,.245),enamel,.014)
                g.box((-.284,0,.3),(.019,.483,.121),INK,.008)
                g.brand(-.299,0,.3,.077,AQUA)
                for side in BOTH:
                    y=side*.363
                    g.box((-.29,y,.358),(.019,.097,.207),IRON,.007)
                    g.sign(-.301,y,.401,.071,.036,amber)
                    if g.near:
                        g.box((-.285,y,.192),(.027,.069,.076),RUBBER,.008)
                        g.cyl((-.285,y-.041,.338),(-.285,y+.041,.338),.015,ZINC,8)
                        g.sign(-.297,side*.15,.301,.104,.018,STEEL)
                        g.box((-.28,side*.239,.132),(.028,.039,.106),brass,.009)
                        for i in range(2):
                            g.sign(-.297,side*.237,.116+.027*i,.026,.008,INK)
                if g.near:
                    text(g,-.29,0,.151,'RESCUE',.044,INK,1.83,3.8)
                    g.sign(-.29,0,.105,.305,.005,INK)
                    for i in range(5):
                        g.sign(-.273,(i-2)*.064,.523,.048,.016,DARK)
                    g.bolts(-.289,0,.146,.372,.099,.009,INK)
                    g.scuff(-.29,0,.213,.4,.031,IVORY,6,9)
                    for i in range(2):
                        g.box((-.187,(i*2-1)*.142,.561),(.057,.147,.025),INK,.008)

def crate(g):
    g.part()
    g.solid((0,0,.606),(1.308,1.105,1.212))
    pale=timber('b98e5d')
    slat=timber('976b47')
    g.box((0,0,.605),(1.205,1.011,1.09),ASH,.011,grid=.42)
    for z in (.082,1.148):
        g.box((0,0,z),(1.31,1.11,.152),pale,.014)
    if not g.mid:
        for i in BOTH:
            g.box((.374*i,0,.612),(.075,1.117,1.23),INK)
        return
    for yaw,w,d in ((0,1.01,1.205),(90,1.204,1.011),(180,1.01,1.205),(270,1.204,1.011)):
        with g.frame(yaw=yaw):
            if g.near:
                for i in range(6):
                    g.box((-d/2-.009,0,.244+i*.149),(.023,w-.02,.142),
                          slat.vary(i+yaw,.14),.003,skip=[X])
            for s in BOTH:
                g.box((-d/2-.029,s*(w*.5-.045),.615),(.042,.1,.917),pale.vary(s+yaw),.007)
            if g.near:
                g.beam((-d/2-.025,-w*.5+.112,.204),(-d/2-.025,w*.5-.112,1.027),.042,.125,pale,.005)
                g.bolts(-d/2-.052,0,.616,w-.09,.758,.013,IRON)
                for s in BOTH:
                    z=.081 if s<0 else 1.15
                    g.sign(-d/2-.053,.28*w,z,w*.114,.015,ASH)
    if g.near:
        # Loose top boards with boxed nailheads and nonuniform end grain.
        for i in range(7):
            v=(i-3)*.153
            g.face((.0,v,1.226),(1.261,0,0),(0,.149,0),pale.vary(i+7,.14),Z)
            for s in BOTH:
                g.face((s*.593,v,1.229),(.019,0,0),(0,.019,0),DARK,Z)
    for s in BOTH:
        g.box((s*.372,0,.614),(.052,1.118,1.23),STRAP,.004)
        if g.near:
            for yaw in (90,270):
                with g.frame(yaw=yaw):
                    g.box((-.556,s*.372,.433),(.012,.07,.092),IRON,.004)
                    g.sign(-.564,s*.372,.431,.046,.023,INK)
    if g.near:
        for yaw in (90,180):
            with g.frame(yaw=yaw):
                x=-.56 if yaw==90 else -.657
                plate(g,x,.011,.64,'N-708',.38,.171,IVORY,INK)
                g.brand(x,.02,1.151,.092,INK)

def barrier(g):
    g.part()
    g.solid((0,0,.565),(2.98,.609,1.13))
    # Split profile keeps both shoulder ledges and a gently tapering spine.
    p=[(-.36,-.09),(.36,-.09),(.36,.245),(.17,.528),(.124,1.089),
       (.096,1.13),(-.096,1.13),(-.124,1.089),(-.17,.528),(-.36,.245)]
    if not g.mid:
        p=[(-.36,-.09),(.36,-.09),(.36,.245),(.17,.528),(.118,1.125),
           (-.118,1.125),(-.17,.528),(-.36,.245)]
    for s in BOTH:
        for i in range(len(p)):
            y,z=p[i]
            u,v=p[(i+1)%len(p)]
            # The polygon is star-shaped around the cross-section center.
            g.poly([(s*1.5,0,.41),(s*1.5,y,z),(s*1.5,u,v)],CONCRETE,(s,0,0))
    for k in range(len(p)):
        y,z=p[k]
        u,v=p[(k+1)%len(p)]
        m = CONCRETE if min(z,v)<.5 else CEMENT
        g.face((0,(y+u)/2,(z+v)/2),(3,0,0),(0,u-y,v-z),m,(0,v-z,y-u),.5)
    for yaw in (90,270):
        with g.frame(yaw=yaw):
            with g.frame((-.15,0,.805),pitch=-4.69):
                if g.mid:
                    g.chevrons(0,0,0,2.966,.326,YELLOW,INK,19,.585)
                else:
                    g.sign(0,0,0,2.962,.326,YELLOW)
                if g.near:
                    g.scuff(-.002,0,.06,2.6,.217,CONCRETE,yaw,35)
                    for side in BOTH:
                        g.sign(-.003,side*1.237,.207,.19,.05,AMBER.glow(.69))
                        for y in (.924,1.356):
                            g.cyl((.003,y*side,-.206),(-.006,y*side,-.206),.022,INK,8)
            if g.near:
                for s in BOTH:
                    g.sign(-.363,s*.724,.087,.34,.134,INK)
                    g.sign(-.365,s*.724,.124,.304,.044,ASH)
                text(g,-.363,0,.116,'PORT',.087,BLUE)
                g.scuff(-.364,0,.205,2.68,.049,IRON,yaw,31)
    if g.near:
        for s in BOTH:
            g.loop((s*.876,0,1.092),Y,.069,.014,RUST,8,6,0,pi)

def corrugation(g,length,z0,z1,m,inside=False):
    """Sidewall. Local x=0 at the outermost crest, positive X into container."""
    count=max(1,round(length/.281))
    depth=.047
    width=length/count
    if not g.near:
        g.box((.023,0,(z1+z0)/2),(.049,length,z1-z0),m)
        if g.mid:
            for i in range(count):
                y=width*(i+.5)-length*.5
                g.sign(-.003,y,(z1+z0)/2,width*.38,z1-z0-.013,m.tint(.74))
        return
    for k in range(count):
        y0=k*width-length*.5
        p=[(.048,0),(depth,.19),(0,.308),(0,.692),(depth,.81),(.048,1)]
        for idx,((x,u),(x1,v)) in enumerate(zip(p,p[1:])):
            a=y0+u*width
            b=y0+v*width
            mat = m.vary(45.33+k,.052).tint(.79 if idx in (0,4) else 1.)
            g.face(((x+x1)/2,(a+b)/2,(z1+z0)/2),(x1-x,b-a,0),(0,0,z1-z0),mat,NX,grid=.92)
            if inside:
                g.face(((x+x1)/2+.008,(a+b)/2,(z1+z0)/2),(x1-x,b-a,0),(0,0,z1-z0),
                       mat.tint(.8),X,grid=1.5)
        if k%3==0:
            with g.frame((0,y0+width*.5,0)):
                g.scuff(-.002,0,z0+.086,.085,.136,RUST,k,4)
                g.scuff(-.002,0,z1-.081,.087,.141,BROWN,k+45,3)

def container_end(g,m):
    # Outside ends at x=0, center y=0 for either side of the door pair.
    for sign in BOTH:
        y=sign*.543
        g.box((.105,y,1.297),(.065,1.065,2.304),m,.014,grid=.67)
        if g.near:
            for z in (.43,.922,1.403,1.878,2.255):
                g.box((.066,y,z),(.031,.994,.209 if z>2.2 else .304),m.tint(.96),.014,skip=[X])
            for z in (.347,.96,1.632,2.255):
                g.box((.038,1.058*sign,z),(.054,.22,.069),IRON,.009)
                g.cyl((.014,1.092*sign,z-.06),(.014,1.092*sign,z+.06),.022,ZINC,8)
            for offset in (-.331,.331):
                v = y+offset
                g.cyl((.038,v,.114),(.038,v,2.46),.024,ZINC,9)
                for z in (.204,.893,1.72,2.37):
                    g.box((.041,v,z),(.065,.092,.057),IRON,.009)
                g.box((.024,v-sign*.101,1.144),(.045,.23,.043),STEEL,.008)
            if sign>0:
                text(g,.044,y,1.831,'RT-04',.097,WHITE)
                plate(g,.045,y,.653,'RIPTIDE',.39,.18)
            else:
                g.chevrons(.044,y,.416,.43,.143,YELLOW,INK,7)
                g.brand(.044,y,1.877,.224,WHITE)
        elif g.mid:
            for offset in (-.32,.32):
                g.box((.04,y+offset,1.281),(.041,.045,2.25),ZINC)
    g.box((.051,0,1.29),(.041,.037,2.328),DARK,.003)

def cargo(g,open_):
    g.part()
    m = aged('b7432c') if open_ else aged('28676a')
    edge = m.tint(.9)
    rust = aged('8f4936')
    if not open_:
        g.solid((0,0,1.29),(6.1,2.44,2.59))
    else:
        g.solid((0,0,.076),(6.1,2.44,.152))
        g.solid((0,0,2.537),(6.1,2.44,.106))
        for s in BOTH:
            g.solid((0,s*1.137,1.31),(6.1,.166,2.42))
        g.spot((0,0,.159))
    g.box((0,0,.075),(6.075,2.403,.15),IRON,.012,grid=.96)
    g.box((0,0,2.504),(6.067,2.386,.09),m.tint(1.09),.008,grid=1.2)
    if open_ and g.near:
        for i in range(15):
            g.face(((i-7)*.4,0,.153),(.397,0,0),(0,2.17,0),ASH.vary(i),Z)
            g.box(((i-7)*.402,0,2.43),(.062,2.212,.062),DARK,.004)
    if g.near:
        for i in range(23):
            g.box(((i-11)*.249,0,2.549),(.121,2.19,.045),m,.014,skip=[NZ])
    for yaw in (0,180):
        with g.frame(yaw=yaw):
            for side in BOTH:
                g.box((-2.957,side*1.129,1.294),(.166,.172,2.477),edge,.014)
                if g.near:
                    for z in (.083,2.508):
                        g.box((-2.96,side*1.13,z),(.18,.18,.163),m.tint(.75),.014)
                        g.sign(-3.052,side*1.13,z,.068,.084,INK)
            if g.mid:
                for z in (.089,2.518):
                    g.box((-2.973,0,z),(.141,2.208,.133),edge,.009)
            if not open_:
                with g.frame((-3.05,0,0)):
                    container_end(g,m)
            elif g.mid:
                g.chevrons(-3.048,0,2.518,2.04,.09,YELLOW,INK,21,.58)
                if g.near:
                    for s in BOTH:
                        g.sign(-3.044,s*1.127,.812,.106,.428,YELLOW)
                        g.sign(-3.046,s*1.127,.812,.111,.22,IVORY)
                    g.box((-2.46,0,2.407),(.103,1.216,.066),GLOW.glow(1.8),.005)
    for yaw in (90,270):
        with g.frame(yaw=yaw):
            with g.frame((-1.164,0,0)):
                corrugation(g,5.808,.124,2.477,m,open_)
            for z in (.082,2.523):
                g.box((-1.14,0,z),(.129,5.84,.132),edge,.009)
            if g.mid:
                for side in BOTH:
                    g.sign(-1.207,side*2.503,.086,.328,.074,YELLOW)
                # Raised identity on the outer ribs, framed by front and rear castings.
                g.box((-1.17,-.37,1.516),(.017,3.227,.769),m.tint(.94),.005)
                g.brand(-1.183,-1.47,1.513,.477,WHITE)
                text(g,-1.183,.061,1.576,'RIPTIDE',.318,WHITE,1.65,2.91,1,.165)
                g.sign(-1.182,.069,1.29,1.973,.047,WHITE)
                if g.near:
                    plate(g,-1.169,2.27,1.919,'N-904',.749,.354)
                    g.scuff(-1.184,-.302,1.672,2.584,.386,m,14,32)
                    g.scuff(-1.207,-.352,2.503,4.981,.077,rust,2,28)
                    with g.frame((-1.176,2.277,.962),roll=45):
                        g.sign(0,0,0,.354,.354,YELLOW)
                        g.sign(-.002,0,0,.309,.309,INK)
                        g.sign(-.004,0,0,.271,.271,YELLOW)
                    text(g,-1.183,2.277,.962,'08',.133,INK)

def container(g):
    cargo(g,False)

def container_red(g):
    cargo(g,True)

def life_ring(g,p,r=.305):
    """Orange foam buoy with woven bands and a hanging grab line."""
    with g.frame(p):
        g.loop(ZERO,X,r,r*.244,ORANGE,28 if g.near else 16,7 if g.near else 4)
        if g.near:
            for i in range(4):
                t=i*pi/2+pi/4
                g.loop(ZERO,X,r,r*.259,WHITE,4,8,t-.268,t+.268)
                a=(0,r*1.14*cos(t),r*1.14*sin(t))
                b=(0,r*1.14*cos(t+pi/2),r*1.14*sin(t+pi/2))
                mid=(0,r*1.396*cos(t+pi/4),r*1.396*sin(t+pi/4))
                path=[lerp(lerp(a,mid,u/6),lerp(mid,b,u/6),u/6) for u in range(7)]
                g.cable(path,r*.037,TAN,5)

def bollard(g,p):
    with g.frame(p):
        g.box((0,0,.033),(.456,.284,.066),DARK,.012)
        for s in BOTH:
            y=s*.125
            g.cyl((y,0,.053),(y,0,.313),.091,IRON,9,.079)
            g.cyl((y+.015*s,0,.276),(y+.015*s,0,.35),.118,YELLOW,10)
            if g.near:
                for j in BOTH:
                    g.cyl((y*1.48,j*.099,.057),(y*1.48,j*.099,.085),.02,ZINC,6)

def pier(g):
    g.part('','base')
    g.solid((16,0,-.196),(32,5.697,.392))
    g.spot((12.4,1.33,.012))
    g.spot((27.02,-1.34,.012))
    wood=timber('947857')
    piling=timber('564437')
    rope=timber('ac9873')
    # Deck strips with end-grain caps and dark water shadows below.
    g.box((16,0,-.194),(31.98,5.68,.23),ASH,grid=2.58)
    if g.mid:
        count=117 if g.near else 40
        step=31.98/count
        for i in range(count):
            x=.01+(i+.5)*step
            m=wood.vary(34+i,.194)
            if g.near:
                g.box((x,0,-.045-noise(i,5)*.004),(step-.011,5.688,.091),m,0,skip=[NZ])
                if i%2==1:
                    for side in BOTH:
                        for k in BOTH:
                            g.face((x+k*.078,side*2.35,.003),(.019,0,0),(0,.019,0),DARK,Z)
            else:
                g.face((x,0,0),(step-.021,0,0),(0,5.65,0),m,Z)
    else:
        g.box((16,0,-.049),(31.98,5.68,.096),wood)
    for side in BOTH:
        y=side*2.342
        g.box((16,side*2.718,-.273),(31.974,.206,.371),piling,grid=1.49)
        g.box((16,side*2.75,.061),(31.969,.135,.129),wood.tint(.84))
        if g.mid:
            g.box((16,side*2.727,-.557),(31.915,.154,.139),DARK)
            for x in (4.11,18.434,28.46):
                bollard(g,(x,y+.084*side,0))
            for ix in (3,5,7):
                x=.644+ix*3.839-.374
                g.loop((x,2.85*side,-1.558),Y,.338,.112,RUBBER,18 if g.near else 9,7 if g.near else 4)
                for sign in BOTH:
                    line=[(x+sign*.189,side*2.737,.124),(x+sign*.193,side*2.93,-.016),
                          (x+sign*.181,side*2.972,-1.301)]
                    if g.near:
                        line.extend([(x+sign*.161,side*2.953,-1.395),
                                     (x+sign*.148,side*2.867,-1.439),
                                     (x+sign*.158,side*2.762,-1.418),
                                     (x+sign*.181,side*2.729,-1.321),
                                     (x+sign*.189,side*2.788,-1.179)])
                    g.cable(line,.024,TAN,6 if g.near else 3)
                if g.near:
                    for sign in BOTH:
                        g.loop((x,2.926*side,-1.558),Y,.338+sign*.054,.024,RUBBER,17,5)
        for i in range(9):
            x=.644+i*3.839
            top=.756+(noise(i,side)-.5)*.123 if i<8 else 1.438
            g.solid((x,side*2.5,-.4),(.34,.34,2*top+.8))
            sides=10 if g.near else 7 if g.mid else 5
            g.cyl((x,side*2.5,-12),(x,side*2.5,top),.207,piling.vary(i),sides,.147,smooth=False)
            if g.mid:
                g.cyl((x,side*2.5,top-.128),(x,side*2.5,top-.041),.159,YELLOW,sides)
                if i==8:
                    g.cyl((x,side*2.5,top-.04),(x,side*2.5,top+.036),.183,INK,10)
                    g.cyl((x,side*2.5,top+.038),(x,side*2.5,top+.236),.11,NEON if side<0 else AQUA,10,.089)
                    g.cyl((x,side*2.5,top+.218),(x,side*2.5,top+.284),.137,DARK,10,.091)
                if i<8 and i not in (1,4,6):
                    a=(x,side*2.5,top-.208)
                    b=(x+3.839,side*2.5,(1.438 if i==7 else .756)-.208)
                    g.sag(a,b,.029,rope,.273,7 if g.near else 4,5 if g.near else 3)
                if g.near:
                    g.cyl((x,side*2.5,top-.358),(x,side*2.5,top-.157),.165,rope,10)
                    g.cyl((x,side*2.5,-1.72),(x,side*2.5,-.888),.211,DARK,9,.196)
                    g.cyl((x,side*2.5,-3.18),(x,side*2.5,-1.711),.214,timber('363d2c'),9,.177)
                    if i<8:
                        g.beam((x,side*2.38,-1.519),(x+2.873,side*2.38,-.306),.161,.163,piling)
                    if i in (0,5,8):
                        for j in range(4):
                            g.loop((x,side*2.5,top-.325+.048*j),Z,.161,.029,rope,11,4)
        if g.near:
            for i in range(14):
                g.face((1.196+i*2.27,side*2.156,.007),(.99,0,0),(0,.073,0),YELLOW,Z)
            if side<0:
                with g.frame((15.99,side*2.462,0),yaw=270):
                    g.box((.0,0,.608),(.116,1.14,1.206),TIDE,.013)
                    life_ring(g,(-.147,0,.656),.359)
                g.solid((15.99,side*2.462,.611),(1.142,.15,1.223))
                with g.frame((15.99,side*2.462,.755),yaw=90):
                    g.sign(-.062,0,0,.865,.419,WHITE)
                    text(g,-.065,0,0,'PIER',.177,BLUE,1.643)
        if side>0 and g.mid:
            ladder_x=25.1
            for shift in (-.349,.349):
                x=ladder_x+shift
                g.cable([(x,2.6,.01),(x,2.6,.618),(x,2.623,.77),(x,2.816,.801),
                         (x,2.978,.679),(x,2.978,-3.16)],.04,STEEL,8 if g.near else 4)
            for k in range(10):
                z=-.118-.32*k
                g.cyl((ladder_x-.349,2.978,z),(ladder_x+.349,2.978,z),.029,STEEL,7 if g.near else 4)
            if g.near:
                for shift in (-.349,.349):
                    x=ladder_x+shift
                    g.cyl((x,2.6,.028),(x,2.6,.213),.054,YELLOW,8)
                    g.cyl((x,2.981,.064),(x,2.978,.434),.056,YELLOW,8)
                with g.frame((ladder_x+1.141,2.847,-.196),yaw=270):
                    g.box((0,0,0),(.137,1.342,.358),YELLOW,.018)
                    text(g,-.076,.125,0,'LADDER',.168,INK,1.58)
                    g.ink(-.076,[(-.592,0),(-.419,.107),(-.419,-.107)],INK)
    if g.near:
        # Jetty designation is readable while descending from above.
        with g.frame((29.942,0,.009),pitch=-90):
            text(g,0,0,0,'JETTY',.416,WHITE)
            g.brand(.001,0,-.89,.364,YELLOW)
        for x in (10.117,17.704,24.039):
            g.box((x,0,-.462),(.391,5.72,.274),piling)


def debris_height(x,y):
    # The low skirt buries stray fragments on both a surviving floor slab and
    # bare ground, whose heights differ by the thickness of the threshold.
    r=((x+.086)/2.111)**2+((y-.053)/1.517)**2
    return .031+.447*max(.0,1-r)**1.421


def broken_ground(g):
    n=21 if g.near else 13 if g.mid else 8
    rings=[]
    for i,r in enumerate((1.115,1.053,.941,.751,.518,.232)):
        ring=[]
        for j in range(n):
            angle=tau*(j+.594*noise(j,1))/n
            radius=r*(.878+.184*noise(j,4))
            x=-.086+2.139*radius*cos(angle)
            y=.053+1.556*radius*sin(angle)
            z=-.261 if i==0 else -.063 if i==1 else debris_height(x,y)+.089*(noise(i,j)-.5)
            ring.append((x,y,z))
        rings.append(ring)
    m=rock('776f63')
    start=len(g.current.tri)
    for j in range(n):
        k=(j+1)%n
        for i in range(len(rings)-1):
            a,b=rings[i],rings[i+1]
            g.poly((a[j],a[k],b[k]),m.vary(i+j,.181))
            g.poly((a[j],b[k],b[j]),m.vary(i-j,.156))
        g.poly((rings[-1][j],rings[-1][k],(-.086,.053,.426)),m.vary(j,.112),Z)
    # Barycentric height query on this exact skirt. Even the smallest loose
    # chips need to stay grounded if the building's floor is removed later.
    triangles=[[g.current.vertex[k][:3] for k in tri] for tri in g.current.tri[start:]]
    def support(x,y):
        hits=[-.172]
        for a,b,c in triangles:
            dx,dy=x-a[0],y-a[1]
            i,j=sub(b,a),sub(c,a)
            determinant=i[0]*j[1]-j[0]*i[1]
            if abs(determinant)<1.e-9:
                continue
            u=(dx*j[1]-dy*j[0])/determinant
            v=(i[0]*dy-i[1]*dx)/determinant
            if u>=0 and v>=0 and u+v<=1.:
                hits.append(a[2]+u*i[2]+v*j[2])
        return max(hits)
    return support


def fragment(g,r,m,seed):
    """Fractured aggregate with a random sloping cut across a flatter face."""
    n=4+int(noise(seed,11)*3)
    squash=.476+.573*noise(seed,53)
    top=[]
    bottom=[]
    h=r*(.397+.632*noise(seed,6))
    for j in range(n):
        angle=tau*(j+.582*noise(j,seed,23))/n
        v=r*(.621+.322*noise(j,seed))
        x,y=v*cos(angle),v*sin(angle)*squash
        s=.442+.548*noise(j,seed,4)
        top.append((x*s,y*s,h*(.236+.786*noise(j,seed,1))))
        bottom.append((x,y,-h*(.276+.447*noise(j,seed,5))))
    up=(0,0,.732*h)
    low=(0,0,-.753*h)
    for j in range(n):
        k=(j+1)%n
        g.poly((top[j],top[k],up),m.vary(seed+j,.113),Z)
        g.poly((bottom[j],bottom[k],low),m.tint(.681),NZ)
        g.poly((bottom[j],bottom[k],top[k]),m.tint(.701+.247*noise(seed,j)))
        g.poly((bottom[j],top[k],top[j]),m.tint(.826+.293*noise(seed,j,2)))


def wall_remnant(g,p,rotation,size,m,seed,bars=True):
    """Painted plaster peels away to reveal the fractured aggregate section."""
    d,w,h=size
    ends={-1:[],1:[]}
    n=8 if g.near else 4 if g.mid else 2
    stone=rock('938b78')
    coat=.021
    with g.frame(p,*rotation):
        for s in BOTH:
            for j in range(n+1):
                y=w*(j/n-.5)
                x=s*d*(.5-.131*noise(j,s,seed))
                ends[s].append([(x+s*offset,y,z) for offset,z in
                                ((.032*noise(seed,j,s),-.5*h),(.011,.5*h-coat),(0,.5*h))])
        a,b=ends[-1],ends[1]
        for j in range(n):
            k=j+1
            top=(a[j][-1],a[k][-1],b[k][-1],b[j][-1])
            g.poly(top,m,Z,[(v[0],v[1]) for v in top])
            g.poly((a[j][0],a[k][0],b[k][0],b[j][0]),stone.tint(.76),NZ)
            for s in BOTH:
                v=ends[s]
                for i in (0,1):
                    col=stone.vary(seed+j*s,.146) if i==0 else m.tint(.866)
                    g.poly((v[j][i],v[k][i],v[k][i+1],v[j][i+1]),col,mul(X,s))
                if g.near:
                    for q in range(3):
                        center=lerp(v[j][0],v[k][0],.213+.283*q)
                        x,y,_=center
                        z=h*(noise(seed,q,j,s)-.5)*.636
                        r=.012+noise(q,seed,j)*.021
                        with g.frame((x,y,z),yaw=seed+j,roll=q*61):
                            fragment(g,r,stone.tint(.648),j*7+q)
        for s in BOTH:
            j=0 if s<0 else -1
            g.poly((a[j][0],a[j][-1],b[j][-1],b[j][0]),stone,mul(Y,s))
        if g.mid:
            g.face((-.224*d,0,h*.5+.002),(.071*d,0,0),(0,w-.017,0),m.tint(.743),Z)
        if g.near:
            for k in BOTH:
                x=(noise(k,seed)-.5)*.183*d+.119*d*k
                y=.5*w*k
                r=.004+.005*noise(seed,k)
                for j in range(11):
                    x2=x+(.081*noise(k,j,seed)-.043)
                    y2=y-w*k*(.033+.042*noise(seed,k,j,2))
                    z=.5*h+.004
                    t=r*(.596+.628*noise(j,k,seed))
                    g.poly([(x-r,y,z),(x+r,y,z),(x2+t,y2,z),(x2-t,y2,z)],rock('655a4d'),Z)
                    if j in (3,7):
                        u,v=x+k*.067,y-k*.026
                        q=z+.001
                        g.poly([(x,y,q),(u,v,q),(u,v+.006,q),(x,y+.01,q)],BASALT,Z)
                        g.poly([(u,v,q),(u+.039*k,v-.046*k,q),(u,v+.006,q)],BASALT,Z)
                    x,y,r=x2,y2,t
            for j in range(73):
                u=d*(noise(j,seed)-.5)*.637
                v=w*(noise(j,seed,71)-.5)*.853
                r=.002+.026*noise(j,seed,7)**2
                z=.5*h+.0045
                g.poly([(u,v-r,z),(u+.448*r,v+r*.236,z),(u-.22*r,v+.811*r,z)],
                       stone.vary(j,.27),Z)
        if bars and g.mid:
            for j in range(3):
                y=(j-1)*w*.327
                x=.426*d
                p=(x,y,.013)
                a=(x+.228,y+.031,.014)
                b=(x+.324,y-.059,.057)
                c=(x+.441,y-.139+.229*noise(j,seed),.14*noise(j,seed)-.07)
                g.cable((p,a,b,c),.014,aged('77412c'),6 if g.near else 4)


def rubble(g):
    g.part()
    g.solid((.092,0,.291),(2.09,1.772,.682))
    g.solid((-.124,.08,.102),(3.943,2.911,.231))
    support=broken_ground(g)
    wall_remnant(g,(-.429,-.188,.427),(23.4,21.6,-9.32),(2.19,1.138,.231),plaster('c7b593'),41)
    wall_remnant(g,(.953,.237,.268),(-52,-17.3,16),(1.989,.839,.271),CONCRETE,52,False)
    wall_remnant(g,(-.481,.549,.468),(106,-20.4,11),(2.011,.347,.212),CEMENT,27,False)
    if g.mid:
        with g.frame((-.367,.707,.411),yaw=146,pitch=-17,roll=36):
            g.box((0,0,0),(2.592,.058,.197),aged('794b38'),.013)
            for s in BOTH:
                g.box((.013,0,s*.119),(2.637,.179,.048),IRON,.008)
        for j in range(9 if g.near else 3):
            theta=tau*noise(j,25)
            x=1.236*cos(theta)
            y=1.078*sin(theta)
            p=(x,y,support(x,y))
            end=(x*1.41+.292*sin(theta),y*1.365-.293*cos(theta),.073)
            g.beam(p,end,.084,.093,ASH if j%2 else TEAK,.009)
        if g.near:
            for j in range(3):
                x=-1.047+.257*j
                y=.279+.046*j
                g.cable([(x,y,.293),(x+.102,y,.499),(x+.093,y+.084,.668),
                         (x+.067,y+.144,.773),(x-.036+.12*noise(j),y+.156,.801+.151*noise(j,2))],
                        .013,aged('764333'),6)
            g.cable([(-.971,.358,.652),(-.658,.426,.669),(-.449,.457,.661),(-.287,.419,.589)],
                    .016,aged('6d4332'),6)
    count=232 if g.near else 36 if g.mid else 9
    for i in range(count):
        theta=i*2.39996323+.51*noise(49,i)
        scale=.544 if i<9 else .389 if i<36 else .224 if i<86 else .109 if i<143 else .061
        r=scale*(.483+.502*noise(i,5))
        radius=.31+.703*sqrt(noise(i,14)) if i<143 else .755+.199*noise(i,14)
        x=(2.264-.677*r)*cos(theta)*radius
        y=(1.649-.364*r)*sin(theta)*radius
        z=support(x,y)-r*.073
        m=[CONCRETE,BASALT,CEMENT,rock('7f7766'),rock('97604e'),CONCRETE,rock('57534c')][i%7]
        with g.frame((x,y,z),yaw=i*103,pitch=61*(noise(i,17)-.5),roll=47*(noise(i,29)-.5)):
            fragment(g,r,m,i+73)
