"""Modular tideway crossing. Span and bridge share their lane and bearing lines.

Position each 16 m piece at the road centre with its surface at local Z=0.
Put a pylon at a boundary between adjacent pieces, with the same Z as the road.
"""
from forge import *
from stencil import text, plate

CONC=plaster('9c9b8c')
CAP=plaster('bab6a3')
STAINS=plaster('5a594e')
DRAIN=aged('5e6057')
PAVING=Mat('696b69',.916,.008,tex=7,scale=.662)
WHITE_LINE=Mat('e1d9bf',.763,.017,tex=7,scale=.918)
YELLOW_LINE=Mat('edb047',.764,.017,tex=7,scale=.918)
WEB=aged('a34834')
EDGE=aged('db6d46')
GUSSET=aged('b9583e')
SPAR=aged('28535b')
FOG=aged('b4c3b9')
SALT=aged('c2af8e')
NAV_GREEN=lamp('80e6cc',3.3)
NAV_AMBER=lamp('ff9d38',3.65)
PROFILE=(-3.154,-1.051,1.051,3.154)
END=7.858


def marker(g,y,width,m,seed):
    """Faded lane paint with scoured edges and flecks of exposed aggregate."""
    n=43 if g.near else 5 if g.mid else 1
    def point(i,s):
        x=(i/n-.5)*15.647
        jitter=(noise(i,s,seed)-.5)*.021 if g.near else 0
        return x,y+.5*width*s+jitter,.005
    for i in range(n):
        col=m.vary(i+seed,.128 if g.near else .046)
        pts=(point(i,-1),point(i+1,-1),point(i+1,1),point(i,1))
        if g.near and noise(seed,i,3)>.923:
            col=col.tint(.807)
        g.poly(pts,col,Z,[v[:2] for v in pts])
        if g.near:
            for j in range(2 if i%2 else 4):
                x=(i+.148+.687*noise(i,j,seed))/n*15.647-7.8235
                v=y+width*(noise(j,seed,i)-.5)*.981
                a=.006+.042*noise(seed,i,j)**2
                b=.004+.013*noise(j,i,seed)
                g.poly([(x-a,v,.007),(x+.037*a,v-b,.007),(x+a,v+.211*b,.007),
                        (x+.43*a,v+b,.007)],PAVING.vary(i+j,.132),Z)


def joint(g,side):
    """One half of a metal expansion joint at the module boundary."""
    x=side*7.929
    g.box((x,0,-.041),(.142,7.823,.079),RUBBER,skip=[NZ])
    if not g.mid:
        return
    g.box((side*7.894,0,-.019),(.067,7.813,.04),IRON,.006)
    if g.near:
        for i in range(42):
            y=(i-20.5)*.184
            g.box((side*7.935,y,-.014),(.074,.086,.029),IRON)
            if i%2==0:
                g.face((side*7.894,y,.004),(.031,0,0),(0,.031,0),DARK,Z)


def scupper(g,x,s):
    """Sump grate, drain sleeve and a streak of mineral runoff on the fascia."""
    if not g.mid:
        return
    y=s*3.661
    g.face((x,y,.013),(.846,0,0),(0,.343,0),INK,Z)
    if g.near:
        for sign in BOTH:
            g.box((x,y+sign*.17,.011),(.862,.039,.017),IRON,.003)
            g.box((x+sign*.412,y,.012),(.039,.319,.018),DRAIN,.003)
        for j in range(12):
            g.box((x+(j-5.5)*.064,y,.012),(.029,.287,.019),DRAIN.vary(j,.139))
        g.face((x,y,.024),(.784,0,0),(0,.029,0),IRON,Z)
        with g.frame((x,s*4.388,-.254),yaw=-90*s):
            g.cyl((.009,0,0),(-.034,0,0),.137,IRON,12)
            g.cyl((-.03,0,0),(-.039,0,0),.108,INK,12)
            for i in range(5):
                v=.081*(noise(s,i)-.5)
                h=.051+noise(x,i)*.043
                g.ink(-.006,[(v-.017,-.094),(v+.028,-.096),(v+.007,-.082-h)],
                      STAINS.vary(i))
    else:
        g.cyl((x,s*4.372,-.246),(x,s*4.428,-.246),.137,DARK,7)


def roadway(g):
    g.solid((0,0,-.207),(16,8.782,.414))
    g.box((0,0,-.237),(16,8.782,.354),CONC,.021,grid=2.095)
    if g.near:
        # Weathered wheel paths are part of the continuous road surface.
        strips=[(0,.881),(.453,.941),(.768,.902),(1.21,.974),(2.014,1.033),
                (2.286,.981),(2.742,.866),(2.949,.977),(3.432,1.046)]
        for s in BOTH:
            for (a,value),(b,_) in zip(strips,strips[1:]):
                y=s*.5*(a+b)
                g.face((0,y,0),(END*2,0,0),(0,b-a,0),PAVING.tint(value),Z,grid=1.327)
    else:
        g.face((0,0,0),(END*2,0,0),(0,6.864,0),PAVING,Z)
    for s in BOTH:
        joint(g,s)
        g.face((0,s*3.666,0),(END*2,0,0),(0,.468,0),CONC.tint(.916),Z,grid=1.269)
        if g.mid:
            g.face((0,s*3.439,.002),(END*2,0,0),(0,.036,0),RUBBER,Z)
            g.face((0,s*3.84,.002),(END*2,0,0),(0,.067,0),CONC.tint(.633),Z)
            g.box((0,s*4.103,-.026),(15.956,.416,.072),CONC,.009)
        marker(g,3.251*s,.149,WHITE_LINE,17+s)
        marker(g,.123*s,.109,YELLOW_LINE,78+s)
        for end in BOTH:
            scupper(g,end*3.574,s)
        if g.near:
            for i in range(-2,3):
                x=i*3.189+s*.084
                g.face((x,3.669*s,.003),(.019,0,0),(0,.33,0),STAINS,Z)
            for i in range(16):
                # Discontinuous hairline surface cracks, drifting in from the curb.
                x=(i-7.5)*.954+.215*noise(i,s)
                y=3.381*s
                joints=3+int(noise(5,s,i)*5)
                for k in range(joints):
                    x2=x+.312*(noise(i,k,s)-.5)
                    y2=y-s*(.076+.203*noise(s,i,k))
                    r=(.009+.008*noise(i,s,k))*(1-.672*k/joints)
                    g.poly([(x-r,y,.003),(x+r,y,.003),(x2+r*.661,y2,.003),
                            (x2-r*.661,y2,.003)],PAVING.tint(.614),Z)
                    x,y=x2,y2
    if g.near:
        for x in (-5.882,-1.962,1.962,5.882):
            g.box((x,0,.013),(.108,.102,.027),DARK,.009)
            for s in BOTH:
                g.box((x+s*.037,0,.022),(.028,.075,.016),YELLOW.glow(.623),.004)


def substructure(g,truss):
    """Continuous parallel beams with rubber pads above the transverse caps."""
    g.solid((0,0,-.747),(15.861,6.888,.666))
    if not g.mid:
        g.box((0,0,-.747),(15.901,6.921,.666),CONC)
        return
    for y in PROFILE:
        g.box((0,y,-.691),(15.931,.328,.594),CONC.tint(.726),.017,grid=1.387)
        g.box((0,y,-.984),(15.946,.609,.192),CONC,.023,grid=1.669)
        if g.near:
            g.box((0,y,-.477),(15.908,.629,.164),CONC.tint(.84),.026)
            for sign in BOTH:
                with g.frame((0,y+sign*.308,-.984),yaw=-sign*90):
                    g.scuff(-.003,0,0,15.92,.166,STAINS,69+sign,31)
    for x in (-7.549,0,7.549):
        g.box((x,0,-.691),(.466,7.675,.603),CONC.tint(.913),.024)
    for s in BOTH:
        g.box((0,s*4.271,-.4),(15.896,.186,.166),CONC.tint(.752),.015)
        if g.near:
            g.cyl((-7.981,s*3.921,-.575),(7.981,s*3.921,-.575),.094,IRON,9)
            for i in range(5):
                x=(i-2)*3.685
                g.cyl((x-.067,s*3.921,-.575),(x+.067,s*3.921,-.575),.113,RUST,9)
                g.box((x,s*3.921,-.486),(.103,.087,.344),IRON,.007)
            g.sag((-7.792,s*4.083,-.431),(-.028,s*4.083,-.431),.026,DARK,.334,9)
            g.sag((-.018,s*4.083,-.431),(7.792,s*4.083,-.431),.026,DARK,.373,9)
        if truss:
            g.box((0,s*4.431,-.203),(15.971,.723,.412),SPAR,.037,grid=1.46)
            for x in (-7.542,-3.771,0,3.771,7.542):
                g.beam((x,s*3.235,-.954),(x,s*4.576,-.281),.307,.223,IRON,.016)


def parapet_panel(g,s,start,end,seed):
    cross_section=[(3.9,.001),(3.9,.119),(3.994,.238),(4.044,.562),
                   (4.081,.633),(4.277,.633),(4.324,.586),(4.348,-.054)]
    halves=[]
    colors=[CONC.tint(.679),CONC.tint(.851),CAP,CONC,CAP,CONC,CONC.tint(.839)]
    n=5 if g.near else 1
    for j in range(n+1):
        x=start+(end-start)*j/n
        halves.append([(x,s*y,z) for y,z in cross_section])
    for j in range(n):
        a,b=halves[j],halves[j+1]
        for k,m in enumerate(colors):
            dy=cross_section[k+1][0]-cross_section[k][0]
            dz=cross_section[k+1][1]-cross_section[k][1]
            tint=m.vary(seed,.048)
            pts=(a[k],b[k],b[k+1],a[k+1])
            uv=[(p[0],p[2]+abs(p[1])*.817) for p in pts]
            g.poly(pts,tint,(0,-s*dz,dy),uv)
    for corner,side in ((halves[0],-1),(halves[-1],1)):
        origin=(corner[0][0],s*4.18,.268)
        for a,b in zip(corner,corner[1:]):
            g.poly((origin,a,b),CONC.tint(.72),mul(X,side))
        g.poly((origin,corner[-1],corner[0]),CONC.tint(.652),mul(X,side))


def curb(g,s):
    g.solid((0,s*4.124,.551),(16,.448,1.102))
    if not g.mid:
        g.box((0,s*4.124,.331),(16,.448,.662),CONC)
        g.box((0,s*4.175,1.038),(16,.107,.116),SPAR)
        return
    sections=4 if g.near else 2
    for k in range(sections):
        u=(k/sections-.5)*16
        v=((k+1)/sections-.5)*16
        parapet_panel(g,s,u+.016,v-.016,k+20*s)
        if k:
            g.box((u,s*4.153,.304),(.034,.252,.604),STAINS)
    # Continuous handrail and posts with a bolted base shoe.
    g.cyl((-7.982,s*4.169,1.056),(7.982,s*4.169,1.056),.067,SPAR,9 if g.near else 5)
    if g.near:
        g.cyl((-7.964,s*4.169,.828),(7.964,s*4.169,.828),.038,IRON,7)
    for i in range(9 if g.near else 5):
        x=(i/(8 if g.near else 4)-.5)*15.336
        g.box((x,s*4.166,.831),(.096,.117,.459),SPAR,.009)
        if g.near:
            g.box((x,s*4.171,.652),(.252,.167,.044),IRON,.009)
            for v in BOTH:
                g.cyl((x+.094*v,s*4.171,.666),(x+.094*v,s*4.171,.696),.021,ZINC,6)
            if i%2==0:
                g.box((x,s*4.087,.951),(.181,.044,.138),DARK,.006)
                g.box((x,s*4.057,.954),(.141,.018,.104),YELLOW.glow(.81),.007)
    for t in BOTH:
        x=t*6.834
        g.cyl((x-.146,s*4.169,1.056),(x+.146,s*4.169,1.056),.073,YELLOW,8)
        with g.frame((x,s*4.01,.385),yaw=90*s,pitch=-8.776):
            g.chevrons(-.013,0,0,1.752,.245,YELLOW_LINE,INK,10,.572)
            if g.near:
                g.scuff(-.018,0,0,1.761,.235,STAINS,31+s*t,18)
    if g.near:
        for j in range(25):
            x=-7.739+15.461*noise(s,j,3)
            z=.548
            span=.039+.086*noise(s,j,71)
            h=.116+.168*noise(4,s,j)
            def point(u,v):
                return u,s*(3.994+(v-.238)*.1543-.003),v
            g.poly((point(x-span,z),point(x+.016,z),point(x+.004,z-h),point(x-.767*span,z-h*.849)),
                   CAP,mul(Y,-s),tints=(.758,.627,1.026,.981))
        with g.frame((0,s*4.387,-.17),yaw=-90*s):
            g.sign(-.008,0,0,15.911,.071,CONC.tint(.697))
            g.scuff(-.013,0,0,15.857,.267,STAINS,198+s,61)
            for k in range(12):
                x=(k-5.5)*1.311
                g.cyl((-.009,x,.026),(-.023,x,.026),.043,DARK,9)
                g.cyl((-.019,x,.026),(-.046,x,.026),.03,STEEL,6,smooth=False)
        # Recessed tie holes and salt deposits in the seaward face.
        for j in range(8):
            x=(j-3.5)*1.901
            for z in (.093,.452):
                y=s*(4.348-.0375*(z+.054))
                g.cyl((x,y-.006*s,z),(x,y+.004*s,z),.023,STAINS,7)
                if z>.36:
                    u=s*(abs(y)+.005)
                    g.poly([(x-.021,u,z),(x+.019,u,z),(x+.016,u+.004*s,z-.088),
                            (x-.004,u+.011*s,z-.206)],CONC.tint(.733),mul(Y,s))


def crossing(g,truss):
    g.part()
    roadway(g)
    substructure(g,truss)
    for s in BOTH:
        curb(g,s)


def bridge(g):
    crossing(g,False)


def pier_shaft(g,y):
    # Slightly battered concrete columns, octagonal at the corners.
    g.solid((0,y,-16.067),(1.541,1.617,27.866))
    def ring(z,r):
        b=r*1.092
        return [(x,y+v,z) for x,v in [(-r,-.662*b),(-.662*r,-b),(.662*r,-b),(r,-.662*b),
                                       (r,.662*b),(.662*r,b),(-.662*r,b),(-r,.662*b)]]
    rows=[(-30,.861,rock('40453b')),(-10.447,.796,rock('56584a')),
          (-6.794,.768,plaster('585b51')),(-5.752,.753,plaster('726e61')),
          (-4.414,.741,CONC.tint(.794)),(-3.663,.737,plaster('b05532')),
          (-3.095,.731,CONC),(-2.482,.724,CAP),(-1.912,.933,CAP)]
    if not g.mid:
        rows=[rows[0],rows[3],rows[5],rows[6],rows[-1]]
    for j in range(len(rows)-1):
        z,r,m=rows[j]
        a=ring(z,r)
        b=ring(*rows[j+1][:2])
        for k in range(8):
            q=(k+1)%8
            col=m.vary(k+y,.096 if g.mid else .03)
            pts=(a[k],a[q],b[q],b[k])
            g.poly(pts,col,uv=[(0,z),(math.dist(a[k],a[q]),z),
                               (math.dist(b[k],b[q]),b[k][2]),(0,b[k][2])])
    if not g.mid:
        return
    for z,r,h,m in [(-2.474,.767,.134,IRON),(-3.048,.749,.062,WHITE),(-4.153,.768,.12,TIDE)]:
        a,b=ring(z,r),ring(z+h,r)
        for k in range(8):
            u=(k+1)%8
            g.poly((a[k],a[u],b[u],b[k]),m)
            if g.near:
                lower=ring(z+h,r-.048)
                g.poly((b[k],b[u],lower[u],lower[k]),m.tint(1.13),Z)
    if g.near:
        # Tide scales face approaching traffic from either side of the water.
        for s in BOTH:
            with g.frame((s*.773,y,-5.368),yaw=180 if s>0 else 0):
                g.box((.008,0,0),(.074,.312,4.496),DARK,.012)
                for j in range(18):
                    z=2.095-j*.247
                    g.sign(-.034,0,z,.244,.234,WHITE if j%2==0 else YELLOW)
                    for i in range(3):
                        g.sign(-.036,-.074,z+(i-1)*.059,.067,.013,DARK)
                    if j%4==0:
                        text(g,-.038,.052,z,str(3+j//4),.117,INK,1.717)
                g.bolts(-.043,0,0,.24,4.321,.017)
            with g.frame((s*.738,y,-2.841),yaw=180 if s>0 else 0):
                for v in BOTH:
                    g.cyl((.026,v*.386,0),(-.08,v*.386,0),.052,DARK,8)
                    g.cyl((-.073,v*.386,0),(-.09,v*.386,0),.038,STEEL,6,smooth=False)
        with g.frame((0,y+math.copysign(.809,y),-3.417),yaw=-math.copysign(90,y)):
            g.ink(-.006,[(-.35,.217),(0,-.153),(.35,.217)],WHITE)
            for k in range(15):
                x=.055*(k-7)
                z=-.25
                h=.073+.306*noise(y,k)
                g.poly([(-.012,x-.022,z),(-.012,x+.026,z),(-.012,x+.016,z-h),
                        (-.012,x-.013,z-h*.911)],CONC,NX,tints=(.528,.571,.799,.823))


def pylon(g):
    g.part()
    g.solid((0,0,-1.621),(2.448,8.094,1.082))
    g.box((0,0,-1.687),(2.416,8.041,.889),CONC,.097,grid=1.124)
    for y in PROFILE:
        for s in BOTH:
            g.box((s*.491,y,-1.168),(.713,.813,.176),RUBBER,.017)
            if g.mid:
                g.box((s*.491,y,-1.229),(.794,.903,.069),IRON,.014)
                if g.near:
                    for side in BOTH:
                        g.box((s*.491,y+side*.393,-1.158),(.711,.049,.024),SALT)
    for s in BOTH:
        y=s*2.569
        pier_shaft(g,y)
        if g.mid:
            g.box((0,y,-2.119),(2.03,2.117,.236),CAP,.029)
            for sign in BOTH:
                g.beam((0,y,-3.117),(0,y+sign*1.21,-1.976),1.121,.312,CONC,.034)
            with g.frame((0,s*4.011,-1.631),yaw=-s*90):
                g.box((-.028,0,0),(.082,1.889,.432),DARK,.011)
                g.chevrons(-.071,0,0,1.852,.405,YELLOW,INK,9,.623)
                if g.near:
                    g.box((-.038,0,.216),(.081,.587,.112),NAV_AMBER,.012)
                    g.scuff(-.078,0,0,1.873,.38,STAINS,s,23)
        if g.near:
            with g.frame((s*1.208,0,-1.652),yaw=180 if s>0 else 0):
                for j in range(7):
                    y=(j-3)*1.107
                    g.cyl((0,y,.178),(-.047,y,.178),.067,IRON,9)
                    g.cyl((-.043,y,.178),(-.065,y,.178),.044,ZINC,6,smooth=False)
                    for i in range(5):
                        k=(i-2)*.026
                        h=.068+.329*noise(j,i)
                        g.poly([(-.003,y+k-.012,.166),(-.003,y+k+.012,.166),
                                (-.003,y+k+.009,.166-h),(-.003,y+k-.008,.166-h*.826)],
                               CONC,NX,tints=(.508,.437,.973,.925))
                g.sign(-.006,0,-.302,7.823,.026,STAINS)


def plate_girder(g,a,b,width,depth,paintwork=WEB,flange=EDGE):
    """Built-up I-section in the vertical truss plane."""
    delta=sub(b,a)
    i=unit(delta)
    k=cross(i,Y)
    with g.frame(lerp(a,b,.5),axes=(i,Y,k)):
        span=length(delta)
        if g.near:
            g.box((0,0,0),(span,width*.269,depth-.053),paintwork,grid=1.221)
            for sign in BOTH:
                g.box((0,0,sign*(depth*.5-.028)),(span,width,.056),flange,.007)
        else:
            g.box((0,0,0),(span,width,depth),paintwork)


def node(g,p,sign,upper):
    with g.frame(p):
        col=GUSSET if upper else SPAR
        g.box(ZERO,(.631,.442,.592),col,.033)
        if g.near:
            with g.frame((0,sign*.204,0),yaw=-90*sign):
                g.box((-.014,0,0),(.056,.548,.515),col.tint(1.119),.023)
                g.bolts(-.046,0,0,.438,.374,.024,DARK)
                g.bolts(-.046,0,0,.27,.249,.018,STEEL)
                g.scuff(-.047,0,-.107,.488,.241,RUST,15+sign,12)
                if upper:
                    g.sign(-.049,0,0,.231,.068,IVORY)


def survey_light(g,p,s):
    with g.frame(p):
        g.cyl((0,0,-.09),(0,0,.413),.067,DARK,9)
        g.cyl((0,0,.317),(0,0,.429),.129,IRON,10)
        g.cyl((0,0,.409),(0,0,.644),.102,NAV_AMBER if s<0 else NAV_GREEN,11,.078)
        g.cyl((0,0,.612),(0,0,.688),.109,DARK,10,.081)
        if g.near:
            for i in range(4):
                x,y=.097*cos(i*pi*.5),.097*sin(i*pi*.5)
                g.cyl((x,y,.426),(x,y,.622),.012,IRON,5)


def truss_wall(g,s,stations,heights):
    y=4.541*s
    lower=[(x,y,.469) for x in stations]
    upper=[(x,y,z) for x,z in zip(stations,heights)]
    plate_girder(g,lower[0],lower[-1],.397,.527,SPAR,IRON)
    for j in range(4):
        plate_girder(g,upper[j],upper[j+1],.387,.411)
        if j<2:
            a,b=lower[j],upper[j+1]
        else:
            a,b=upper[j],lower[j+1]
        plate_girder(g,a,b,.237,.266,WEB,EDGE)
        # Keep the collision approximation close to the diagonals so view
        # through the open lattice matches the visible truss.
        for k in range(4):
            q=lerp(a,b,(k+.5)/4)
            g.solid(q,(abs(b[0]-a[0])*.25+.084,.247,abs(b[2]-a[2])*.25+.101))
        if g.near:
            plate_girder(g,lerp(a,b,.441),lerp(a,b,.52),.276,.307,GUSSET,SPAR)
            g.cyl(add(lower[j],(0,-s*.168,.461)),add(lower[j+1],(0,-s*.168,.461)),.037,DARK,6)
    for j,(a,b) in enumerate(zip(lower,upper)):
        w=.367 if j in (0,4) else .262
        plate_girder(g,a,b,w,w,SPAR if j==2 else WEB,FOG if j==2 else EDGE)
        g.solid(lerp(a,b,.5),(w,.373,b[2]-a[2]+.371))
        if g.mid:
            node(g,a,s,False)
            node(g,b,s,True)
            if j in (0,4):
                x=stations[j]
                g.box((x,y,1.35),(.46,.389,1.677),GUSSET,.018)
                for sign in BOTH:
                    g.box((x,y,1.37+sign*.447),(.48,.41,.224),YELLOW,.009)
                if g.near:
                    with g.frame((x,y-.191*s,2.597),yaw=90*s):
                        g.box((0,0,0),(.051,.367,.747),SPAR,.011)
                        g.brand(-.032,0,.176,.173,WHITE)
                        plate(g,-.028,0,-.126,'B-06',.273,.226)
            elif j==2:
                survey_light(g,add(b,(0,0,.279)),s)
            elif g.near:
                for i in range(4):
                    z=1.7+i*1.098
                    g.box((a[0],y,z),(.315,.308,.113),GUSSET,.013)
    # Large warning triangles and bolts on the seaward chord.
    if g.near:
        with g.frame((0,s*4.758,.263),yaw=-90*s):
            for v in (-5.703,-1.911,1.911,5.703):
                g.box((-.004,v,0),(.034,.744,.409),FOG,.008)
                g.ink(-.023,[(v-.221,.132),(v+.221,.132),(v,-.16)],WEB)
                g.bolts(-.027,v,0,.62,.307,.017,IRON)


def clearance_sign(g,x,z,s):
    # Enamel direction panel and paired tunnel lights, visible on either
    # approach to the centre section of the bridge.
    with g.frame((x,0,z),yaw=180 if s>0 else 0):
        g.box((-.194,0,-.043),(.268,3.717,.827),SPAR,.046,solid=True)
        if g.mid:
            g.sign(-.333,0,-.043,3.583,.719,FOG)
            g.sign(-.336,0,-.043,3.497,.641,SPAR)
            text(g,-.344,.345,-.048,'SEA LINK',.294,WHITE,1.657,3.319,1.146,.117)
            g.brand(-.344,-1.271,-.042,.369,YELLOW)
            if g.near:
                g.bolts(-.341,0,-.043,3.36,.511,.021,ZINC)
        for sign in BOTH:
            # Compact work lights tucked under the header beam.
            y=sign*2.716
            g.box((0,y,-.294),(.438,1.097,.164),DARK,.027)
            g.box((-.043,y,-.357),(.369,.934,.067),GLOW.glow(2.379),.011)
            if g.near:
                g.box((-.138,sign*3.913,-.268),(.277,.763,.648),SPAR,.021)
                g.sign(-.278,sign*3.913,-.268,.658,.551,YELLOW)
                text(g,-.283,sign*3.913,-.239,'5.5',.179,INK,1.628,2.946,1.083)
                g.ink(-.287,[(sign*3.913-.083,-.398),(sign*3.913+.083,-.398),(sign*3.913,-.491)],INK)


def span(g):
    crossing(g,True)
    stations=(-7.54,-3.77,0,3.77,7.54)
    heights=(6.528,7.131,7.437,7.131,6.528)
    for sign in BOTH:
        truss_wall(g,sign,stations,heights)
    for j,(x,z) in enumerate(zip(stations,heights)):
        g.box((x,0,z-.074),(.396,9.069,.431),SPAR,.029,grid=1.268,solid=True)
        if j in (0,4):
            clearance_sign(g,x,z,-1 if j==0 else 1)
        if g.mid:
            g.box((x,0,z+.118),(.466,9.088,.079),FOG,.009)
            if g.near:
                g.box((x,0,z-.277),(.469,9.103,.069),EDGE,.008)
                for s in BOTH:
                    g.beam((x,s*4.476,z-1.232),(x,s*3.303,z-.124),.163,.172,SPAR,.013)
                    g.box((x,s*4.519,z-1.215),(.394,.366,.402),EDGE,.021)
        if j>0:
            previous=stations[j-1]
            prev_z=heights[j-1]
            for s in BOTH:
                if g.mid:
                    off=.052*s
                    g.beam((previous,s*4.348,prev_z+off),(x,-s*4.348,z+off),.102,.089,IRON)
                    if g.near:
                        g.cyl((previous,s*4.083,prev_z-.22),(x,s*4.083,z-.22),.043,DARK,7)
                g.solid(((x+previous)*.5,s*4.541,(z+prev_z)*.5),
                        (x-previous,.39,.386+abs(z-prev_z)))
