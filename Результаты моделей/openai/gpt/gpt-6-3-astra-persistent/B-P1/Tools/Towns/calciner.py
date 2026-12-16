"""Cooling chimney, ring walk, intake louvers and recirculation plant."""
from volta import *
from shellwork import shell,belly
from shift import gallery_station

OUTER=14.847
THROAT=10.334
STEPS=16

def channels(g):
    """Civil annulus, expansion seams and runoff staining around the spring."""
    outer=14.716
    count=choose(g,72,32,16)
    sector(g,3.951,outer,-.677,FLOOR,0.,tau,BLISTER,count,top=CRETE)
    circular_volume(g,3.972,outer,-.596,FLOOR,19,cover=True)
    if not g.near:return
    inner=4.084
    for i in range(count):
        a,b=i*tau/count,(i+1)*tau/count
        r=4.749+noise(i,208)*.771
        s=4.749+noise((i+1)%count,208)*.771
        p=[polar(inner,a,.174),polar(r,a,.174),polar(s,b,.174),polar(inner,b,.174)]
        g.poly(p,BLISTER,Z,[q[:2] for q in p],tints=(.618,1.091,1.153,.647))
        if g.near:
            # Hairline aggregate cracks along the centre gutter.
            t=a+.013
            u=a+.042
            pts=[polar(4.137,t,.177),polar(r-.21,u,.177),polar(r-.21,u+.003,.177),polar(4.127,t+.057,.177)]
            g.poly(pts,MOSS,Z,[q[:2] for q in pts])
            for rr in (6.216,11.418):
                A=rr+noise(i,608)*.148
                B=rr+noise((i+1)%count,608)*.148
                p=[polar(rr,a,.174),polar(A,a,.174),polar(B,b,.174),polar(rr,b,.174)]
                g.poly(p,SCALE,Z,[q[:2] for q in p])
        if i%2:continue
        d=.002 if g.near else .004
        p=[polar(5.215,a,.173),polar(outer-.086,a,.173),polar(outer-.086,a+d,.173),polar(5.215,a+d,.173)]
        g.poly(p,BLISTER,Z,[q[:2] for q in p])
    for r,w,m in ((4.039,.094,TARNISH),(5.38,.043,CAST),(6.143,.144,BRINE),(11.361,.038,BLISTER),(14.617,.156,MARKER)):
        decal_ring(g,r,0.,tau,.179,w,m,count)
    for i in range(4):
        with g.frame(yaw=90*i):
            for side in BOTH:
                g.face((-9.814,side*1.164,.183),(6.981,0.,0.),(0.,.109,0.),IVORY,Z)
                if g.near:
                    for j in range(6):
                        g.face((-6.686-j*1.241,side*1.167,.187),(.327,0.,0.),(0.,.114,0.),MARKER,Z)
            with g.frame((-7.472,0,.187),pitch=-90):
                for side in BOTH:
                    for z in (.164,-.218):
                        g.ink(-.002,[(0,z),(side*.721,z-.368),(side*.721,z-.156),(0,z+.223)],MARKER)
            stripe(g,-13.212,0,2.284,.191,.291,17,MARKER,DUSK,.446)
            if g.near:
                floor_legend(g,(-12.547,0,.188),0,'UPDRAFT',.291,DUSK)
                floor_legend(g,(-5.778,0,.189),0,'HOT',.231,WHITE)
                for side in BOTH:
                    g.face((-5.755,side*.704,.187),(.037,0,0),(0,.528,0),WHITE,Z)


def manifold(g,angle,seed):
    """Swan-neck return with a cast pipe seat and a pair of existing valves."""
    with g.frame(yaw=angle):
        y=.177 if seed%2 else -.129
        r=.475 if seed%2 else .426
        col=(MACHINERY,CAST,BOILER,BRINE)[seed]
        # Frame X is radial. All of these return lines lie outside the lift core.
        x=9.772
        g.box((x,y,.427),(2.238,4.474,.596),BLISTER,.071,solid=True)
        if not g.mid:
            g.box((x,y,1.608),(.97,3.98,.974),col)
            g.box((x,y+1.548,3.739),(.912,.936,3.921),col)
            return
        for s in BOTH:
            g.box((x,y+s*1.478,.846),(1.562,.557,.714),DUSK)
            if g.near:
                g.box((x,y+s*1.478,1.134),(1.283,.611,.178),TARNISH)
                g.box((x-.768,y+s*1.478,.879),(.062,.218,.204),MARKER)
        tube(g,[(x,y-1.534,-.122),(x,y-1.534,1.766),(x,y+1.548,1.766),
                (x,y+1.548,5.117),(11.4,y+1.548,5.117)],r,col,bands=g.near,n=12 if g.near else 5,bends=5 if g.near else 2)
        if g.near:
            volume(g,x-.694,x+.669,y-1.947,y+1.938,.693,2.238)
            volume(g,x-.468,x+.793,y+1.079,y+1.952,2.091,5.422)
        if g.near:
            # A wheel and gauge provide a human scale cue below the louvers.
            p=(x-r-.197,y,1.737)
            g.cyl((x+.087,y,1.737),p,r*.636,CAST,choose(g,10,6,5))
            handwheel(g,(x-r-.371,y,1.737),NX,.315,VERMILION if seed!=0 else MARKER)
            if g.near:
                dial(g,(x-r+.084,y-.479,2.116),.186,13*seed-18)
                g.cyl((x-.294,y-.479,1.814),(x-.294,y-.479,2.134),.031,TARNISH,7)
                g.box((x-1.128,y,.419),(.052,1.166,.366),DUSK)
                text(g,x-1.156,y,.475,'RV 0'+str(seed+1),.124,SALTWHITE,1.978,3.61)
                g.chevrons(x-1.158,y,.321,1.056,.082,SALTWHITE,MARKER,13,.67)
            if seed%2==0:
                tube(g,[(x+.719,y-1.831,.694),(x+.719,y-1.831,3.214),
                        (x+.719,y+.711,3.214),(x+.719,y+.711,1.021)],.163,INSULATION,
                        n=8 if g.near else 5,bends=3 if g.near else 2,bands=False)


def seep(g):
    x,y,z=8.491,-5.474,1.746
    if not g.near:
        cylinder(g,x,y,.149,z,.343,CORROSION,6)
        return
    turret_base(g,x,y,.514,.563,12)
    open_pipe(g,(x,y,z),.32,CORROSION,.568,True)
    if g.mid:
        joint(g,(x,y,.773),Z,.321,CAST,g.near)
        if g.near:
            annulus(g,x,y,.183,.617,.986,BRINE,24)
            for i in range(8):
                r=.931+.19*noise(i,7)
                p=add((x,y,.185),polar(r,tau*i/8))
                annulus(g,*p,.087,.119,SCALE,9)


def support(g,i):
    a=360.*(i+.5)/STEPS
    with g.frame(yaw=a):
        if not g.mid:
            g.beam((12.884,0.,.136),(11.347,0.,8.041),1.547,1.102,LIME)
            return
        g.box((12.72,0,.687),(2.277,2.147,1.09),CRETE,.083,solid=True)
        if g.near:
            g.box((12.721,0,1.179),(2.274,2.223,.196),MOSS)
            g.box((12.691,0,.354),(2.39,2.32,.361),BLISTER)
        # Paired concrete struts spread at the foot and meet the top collar.
        for s in BOTH:
            p=(12.864,.684*s,1.176)
            q=(11.296,.227*s,7.838)
            g.beam(p,q,.679,.926,LIME if s>0 else CRETE,grid=2.28 if g.near else 0)
            if g.mid:
                for t,col in ((.079,PAINT),(.219,CINNABAR),(.267,WASH)):
                    if not g.near and t!=.219:continue
                    g.beam(lerp(p,q,t),lerp(p,q,t+.045),.694,.948,col)
        if g.near:
            # Approximate the inclined span in two blocks so the open doorways
            # and access to the side fronts are retained after a panel falls.
            volume(g,11.64,13.249,-.967,.967,1.211,4.098)
            volume(g,10.919,12.455,-.802,.802,4.098,7.891)
        if not g.near:return
        g.beam((11.779,0.,4.31),(14.226,0.,7.981),.413,.536,CAST)
        g.box((11.313,0.,7.576),(1.897,1.671,.562),WASH)
        if g.near:
            with g.frame((13.868,0.,.781),yaw=180):
                g.chevrons(-.002,0,0.,1.966,.323,BRINE,DUSK,17,.664)
                g.scuff(-.004,0,.047,1.646,.236,CRETE,i,6)
            g.beam((12.199,0.,5.031),(13.031,0.,7.923),.177,.267,TARNISH)

PAINT=plaster('9e733a')


def intake(g,k):
    """Three louvered bays per quadrant, partially stripped at two breaches."""
    g.part(STACK_PARTS[4+k],'wall')
    for j in range(1,4):
        a=90.*k+22.5*j
        with g.frame(yaw=a):
            broken=(k*3+j) in (4,8)
            col=(BOILER,STEAM,DUSK,CAST)[(k*3+j)%4]
            g.box((12.087,0.,.718),(.744,4.432,1.119),BLISTER)
            top=7.812
            if g.mid:
                g.box((12.105,0.,1.197),(.876,4.515,.179),LAMINA)
            bottom=3.914 if broken else 1.294
            width=3.627
            if g.near:
                count=8 if broken else 14
                dz=(top-bottom)/count
                for l in range(count):
                    z=bottom+dz*(l+.5)
                    r=12.218-(z-1.28)*.204
                    p=(r,0.,z)
                    with g.frame(p,pitch=-27.+(13.71*l if broken and l<2 else 0)):
                        g.box((0.,0.,0.),(.609,width,.101),col.vary(l+j*92,.223))
                        g.box((.261,0.,-.017),(.105,width+.014,.163),STEAM if l%3 else WORN)
                for s in BOTH:
                    g.beam((12.213,1.772*s,1.211),(10.921,1.772*s,7.781),.152,.537,DUSK)
                    if j==2:
                        g.beam((12.731,1.781*s,1.223),(11.374,-1.781*s,7.795),.123,.163,TARNISH)
            elif g.mid:
                count=4 if broken else 6
                dz=(top-bottom)/count
                for l in range(count):
                    z=bottom+dz*(l+.5)
                    r=12.218-(z-1.28)*.204
                    with g.frame((r,0.,z),pitch=-37.):
                        g.box((0.,0.,0.),(.82,width,.163),col.vary(l,.213),skip=(Y,NY))
            else:
                g.beam((12.218-(bottom-1.28)*.204,0.,bottom),(10.871,0.,top),width,.42,col)
            if g.near:
                if broken:volume(g,11.667,12.451,-2.14,2.14,.176,1.344)
                volume(g,10.68,12.548,-1.877,1.877,3.914 if broken else .162,7.773)


def warning(g,k):
    """Heavy portal beam directing people from the apron into the spring."""
    with g.frame(yaw=90.*k):
        g.box((-11.829,0.,5.781),(1.212,4.511,1.051),CRETE,solid=True)
        g.box((-12.41,0.,5.829),(.186,4.16,1.382),DUSK)
        if not g.near:
            if g.mid:g.sign(-12.508,0,5.916,3.046,.428,TOPAZ)
            return
        g.sign(-12.508,0,6.415,4.076,.103,MARKER)
        g.chevrons(-12.512,0,5.278,4.06,.169,SALTWHITE,MARKER,24,.516)
        text(g,-12.518,.344,5.936,'UPDRAFT',.459,TOPAZ,2.119,3.676,1.005)
        work_badge(g,-12.521,-1.618,5.931,.65)
        if g.near:
            strip(g,(-12.156,0.,5.262),2.749,PILOT)
            text(g,-12.524,.219,5.505,'INTAKE   S0'+str(k+1),.159,IVORY,1.782,3.782,1.067)
            for s in BOTH:
                g.beam((-11.913,1.476*s,5.956),(-11.433,1.471*s,8.136),.123,.195,DUSK)
                g.box((-12.334,1.871*s,5.856),(.41,.069,.831),MARKER)


def deck(g):
    count=choose(g,80,40,20)
    sector(g,THROAT,OUTER,7.773,TRANSFER,0.,tau,BLISTER,count,top=CRETE)
    circular_volume(g,THROAT,OUTER,7.781,TRANSFER,32,cover=True)
    for z,col,h in ((7.734,DUSK,.152),(7.996,MACHINERY,.277),(8.346,WASH,.268)):
        if not g.mid and col!=MACHINERY:continue
        edge(g,circular(0.,0.,OUTER,0.,tau,count),z,z+h,.022,col)
    if g.near:
        inward=circular(0.,0.,THROAT,0.,tau,count)
        edge(g,inward,7.811,8.479,-.031,CAST,True)
        edge(g,inward,7.953,8.118,-.048,PILOT,True)
        for i in range(16):
            a=tau*i/16
            b=a+tau/16
            sector(g,10.494,10.921,7.659,7.806,a,b,BRINE,3,caps=False)
            if not i%2:
                with g.frame(yaw=math.degrees(a)):
                    strip(g,(13.416,0.,7.766),1.964,IRIDESCENT if i%8 else PILOT)
    gap=.145
    n=choose(g,54,30,18)
    walkrail(g,circular(0.,0.,OUTER-.202,gap-pi/2,1.5*pi-gap,n),TRANSFER,MARKER,DUSK)
    if not g.near:return
    decal_ring(g,14.279,gap-pi/2,1.5*pi-gap,TRANSFER+.007,.084,BRINE,count)
    decal_ring(g,11.382,0.,tau,TRANSFER+.008,.239,BLISTER,count)
    for j in range(32):
        a=tau*j/32
        g.face(polar(12.95,a,TRANSFER+.005),polar(2.94,a),polar(.025,a+.5*pi),BLISTER,Z)
        if j==24:
            with g.frame((0.,-13.741,TRANSFER+.014),yaw=-90,pitch=-90):
                g.chevrons(-.003,0.,.058,3.18,.181,MARKER,DUSK,17,.321)
                if g.near:
                    text(g,-.004,0.,-.263,'TURBINE HALL',.217,DUSK,2.021,3.682)
        if j%2==0 and g.near:
            with g.frame(polar(11.744,a,TRANSFER+.014),yaw=math.degrees(a)+180,pitch=-90):
                g.sign(-.001,0,0,1.191,.446,BOILER)
                text(g,-.003,0,0,'R '+str(j//2+1).zfill(2),.247,IVORY,1.997,4.172)


def apron(g):
    g.part('apron','roof')
    deck(g)
    if g.near:
        for k in range(8):
            with g.frame(yaw=45.*(k+.5)):
                # Numbered amber access lights in the cap above each of the bays.
                with g.frame((10.483,0.,7.384)):
                    g.box((.063,0.,.142),(.424,.687,.371),DUSK)
                    g.box((-.073,0.,.126),(.281,.494,.224),PILOT)
                    for side in BOTH:
                        g.box((-.176,side*.137,.116),(.131,.027,.311),CAST)
    if g.mid:
        for i,t in enumerate((59.,132.,-34.)):gallery_station(g,i,t)
    for i in range(STEPS):
        support(g,i)
    for i in range(4):
        warning(g,i)


def stack(g):
    g.part('base','base')
    channels(g)
    for seed,angle in enumerate((56.,131.,-118.,-52.)):
        manifold(g,angle,seed)
    seep(g)
    if g.near:
        return_grilles(g)
        for i in range(4):locker(g,i)
    for p in STACK_POINTS:g.spot(p)
    apron(g)
    for upper in (False,True):
        g.part('rim' if upper else 'waist','roof')
        shell(g,upper)
    for k in range(4):
        intake(g,k)


def return_grilles(g):
    """Wet deck, emergency lights and slotted catch basins for the spring."""
    for k in range(8):
        t=tau*(k+.5)/8
        with g.frame(yaw=math.degrees(t)):
            # An old curved grate set flush alongside the mineral runoff.
            a=.209
            annulus(g,0.,0.,.179,5.55,5.943,MUTED,7,-a,a)
            for s in BOTH:
                annulus(g,0.,0.,.182,5.741+s*.181-.019,5.741+s*.181+.019,STEEL,7,-a,a)
            for j in range(19):
                b=a*(j*.108-.971)
                x=polar(5.742,b,.185)
                g.face(x,polar(.381,b),polar(.046,b+pi/2),IRON,Z)
            # Puddles trailing back to the grilles, beneath the old valves.
            for i in range(2):
                count=10 if i==0 else 6
                center=(7.258+i*1.229,-.167-.714*i,.177+.001*i)
                p=[]
                for j in range(count):
                    theta=tau*j/count
                    r=.276+.39*noise(i,j,177)
                    p.append(add(center,(r*cos(theta)*1.11,r*sin(theta),0)))
                for u,v in zip(p,p[1:]+p[:1]):
                    g.poly([center,u,v],Mat('645b44',.16,.411,0,1,.344),Z,
                           tints=(.889,1.161,1.131))



def locker(g,i):
    """Weathered receiver cabinets facing the spring, with backlit status rows."""
    angle=(-159.75,20.25,69.75,-69.75)[i]
    with g.frame(yaw=angle):
        with g.frame((11.186,0.,.155)):
            g.box((.173,0.,.219),(.729,1.26,.473),BLISTER,.071,solid=True)
            g.box((.166,0.,1.293),(.561,1.146,1.733),BOILER,.051,solid=True)
            g.box((.144,0.,2.148),(.624,1.208,.103),STEAM)
            g.sign(-.119,0.,1.377,1.057,1.356,CAST)
            g.sign(-.121,0.,1.574,.939,.66,DUSK)
            text(g,-.126,0,1.739,'WATER 0'+str(i+1),.101,SALTWHITE,1.964,3.618)
            for j in range(4):
                u=.177*(j-1.5)
                g.box((-.126,u,1.494),(.048,.107,.116),IRIDESCENT if j<=i else PILOT)
            for j in range(5):
                g.box((-.131,-.092,.871+.046*j),(.057,.659,.017),DUSK,skip=(X,NZ))
            g.box((-.153,.407,.953),(.073,.037,.233),STEEL)
            g.scuff(-.124,.068,1.277,1.074,1.219,CORROSION,i,13)
            for side in BOTH:
                g.cable([(.18,side*.464,.934),(.14,side*.688,.742),(.211,side*.726,.424),(.189,side*.713,.018)],
                        .031,RUBBER,4)
