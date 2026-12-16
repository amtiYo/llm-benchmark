"""Small island terminal. A butterfly canopy over an open, through-running hall."""
from aerostyle import *
from operations import display,paperwork,handset,operators_chair,keyboard,ring,trace

TERMINAL_PARTS=('base','front','back','west','east','roof')
HALL_FLOOR=.17
HINGE=1.712
PITCH=.309
SIDE=7.981
FRONT=-4.851
BACK=5.474
RADIUS=2.924
GATE_LIMIT=SIDE-RADIUS
LOW_EDGE=4.389


def soffit(y):
    return LOW_EDGE+max(abs(y)-HINGE,0.)*PITCH


def wing(g,x0,x1,y0,y1,under,over,col,lining=None,fascia=None,omit=()):
    """A sloping roof prism between two transverse bend lines."""
    lo,hi=soffit(y0),soffit(y1)
    a,b,c,d=(x0,y0,lo+under),(x1,y0,lo+under),(x1,y1,hi+under),(x0,y1,hi+under)
    top=[add(p,(0,0,over-under)) for p in (a,b,c,d)]
    g.poly(top,col,Z)
    g.poly((a,b,c,d),lining or col,NZ)
    for i,normal in enumerate((NY,X,Y,NX)):
        if normal in omit:
            continue
        j=(i+1)%4
        g.poly(((a,b,c,d)[i],(a,b,c,d)[j],top[j],top[i]),fascia or col,normal)

def slope_panel(g,track,z0,z1,d,col,flip=False):
    """High glazing attached to a curved wall under the sloped wing."""
    for p,q in zip(track,track[1:]):
        a,b=station(p,0,d),station(q,0,d)
        upper,lower=soffit(a[1]),soffit(b[1])
        hi=upper+z1
        hj=lower+z1
        s=-1 if flip else 1
        normals=[(s*pt[2],s*pt[3],0.) for pt in (p,q,q,p)]
        g.poly(((*a[:2],z0),(*b[:2],z0),(*b[:2],hj),(*a[:2],hi)),col,
               normals[0],normals=normals,tints=(.658,.74,1.116,1.18))

def bracing(g,p,height,angle=0,col=CHALK,flare=.961):
    """Forked concrete supports and their blue stone impact plinths."""
    with g.frame(p,yaw=angle):
        w=.392
        g.box((0,0,height*.5),(w,w,height+.037),col,.064,grid=1.69,solid=True)
        if g.mid:
            g.box((0,0,.354),(.467,.471,.723),HULL,.038)
            g.box((0,0,.811),(.406,.409,.126),TANGERINE,.013)
            if flare:
                for s in BOTH:
                    g.beam((0,.121*s,height-1.159),(0,flare*s,height),.198,.221,col,.021)
            if g.near:
                for i in range(3):
                    g.box((0,0,.924+i*.053),(.419,.411,.018),STEEL)
                g.box((0,0,height-.194),(.473,.487,.281),HULL,.023)
                g.box((0,0,height-.109),(.498,.516,.046),BEAK)

def ticket_plate(g,p,yaw,code,color=HULL):
    with g.frame(p,yaw=yaw):
        g.box((0,0,0),(.311,1.103,.703),color,.062)
        if g.mid:
            g.sign(-.159,0,.264,.956,.049,CITRUS)
            text(g,-.162,0,-.013,code,.359,WHITE,1.877,3.376)
            if g.near:
                for s in BOTH:
                    g.sign(-.16,s*.426,-.008,.02,.303,PEBBLE)
                g.scuff(-.163,0,-.262,.91,.086,IRON,274,11)


def foundation(g):
    from checkin import baggage_loop,tickets,row_seats,suitcase
    g.part('base','base')
    lo,hi=-1.227,HALL_FLOOR
    x0,x1=-6.882,6.819
    hy,r=8.714,2.638
    outline=rounded(g,x0,x1,-hy,hy,lo,hi,r,SILICA,10)
    volume(g,x0,x1,-hy+r,hy-r,lo,hi)
    for s in BOTH:
        for i in range(4):
            a,b=sorted((s*(hy-r+i*r/4),s*(hy-r+(i+1)*r/4)))
            cut=r-r*sqrt(1-((i+.618)/4)**2)
            volume(g,x0+cut,x1-cut,a,b,lo,hi)
    edge(g,outline,-.074,.147,.011,HULL,False,True)
    if g.mid:
        # A continuous wayfinding spine and contrasting metal joints.
        g.face((.014,0,hi+.004),(13.641,0,0),(0,3.892,0),LINO,Z,grid=1.553)
        for s in BOTH:
            for i,col in enumerate((HULL,BEAK)):
                g.face((.019,s*(1.747+i*.139),hi+.008),(13.557,0,0),(0,.078,0),col,Z)
            g.face((-.749+s*.941,4.817,hi+.007),(.072,0,0),(0,5.812,0),SASH,Z)
        for x,y,a in ((-6.118,.0,0),(6.094,.0,180),(-.694,7.577,-90)):
            with g.frame((x,y,hi+.012),yaw=a):
                stripe(g,.556,0,1.816,.0,.108,17,SAFETY,HULL)
                if g.near:
                    word='TOWER' if y>1 else 'GATES' if x>0 else 'CHECK IN'
                    floor_legend(g,(-.021,0,.001),0,word,.349 if y>1 else .462,IVORY)
        if g.near:
            for i in range(14):
                x=-5.852+i*.901
                g.face((x,0,hi+.009),(.012,0,0),(0,3.328,0),PEBBLE,Z)
            for s in BOTH:
                for j in range(8):
                    y=s*(2.362+j*.798)
                    hw=5.516 if j>6 else 6.284
                    g.face((0,y,hi+.004),(hw*2,0,0),(0,.014,0),FLINT,Z)
            annulus(g,.047,0,hi+.012,1.269,1.32,HULL,36)
            annulus(g,.047,0,hi+.012,1.14,1.176,SILICA,36)
            with g.frame((.047,0,hi+.014),pitch=-90):
                insignia(g,0,0,.023,1.048,HULL,TANGERINE)
    baggage_loop(g,(.083,-3.489,hi))
    tickets(g,(2.291,4.376,hi))
    row_seats(g,(.611,-6.912,hi),5,-90,4)
    row_seats(g,(-4.032,3.771,hi),3,180,1)
    if g.mid:
        suitcase(g,(-3.531,4.751,hi),20,HULL,617)
        suitcase(g,(2.775,-6.565,hi),-42,TANGERINE,803)
        case(g,(-1.802,-6.711,hi),17,SAGE,(.481,.658,.246))
        if g.near:
            suitcase(g,(3.243,-6.307,hi),-34,NACRE,841)
            case(g,(1.937,6.946,hi),12,LEATHER,(.443,.631,.24))
        for x,y,seed in ((-2.785,-6.797,636),(4.437,1.973,157),(-5.663,5.281,137)):
            urn(g,(x,y,hi),seed,1.632,.331)
    if g.near:
        from fallen import fallen_leaf,flyer
        # A few pocket tickets have blown through both ends of the hall.
        for i,(x,y,a) in enumerate(((-5.824,2.847,13),(-5.311,-2.712,-27),(-2.772,4.16,77),
                                   (3.861,-.725,41),(1.226,2.647,131),(-.535,5.769,67))):
            with g.frame((x,y,hi+.019),yaw=a,pitch=-90):
                g.sign(0,0,0,.203,.093,WHITE)
                g.sign(-.001,-.034,.024,.121,.023,TANGERINE)
                for j in range(10):
                    g.sign(-.001,.041+.0053*j,-.006,.002,.058,HULL)
                text(g,-.002,-.032,-.014,'HL 0'+str(i+1),.018,HULL,1.757,3.713)
        for i,(x,y) in enumerate(((-6.07,5.373),(6.341,-2.444),(-.162,8.286))):
            for j in range(7):
                a=noise(j,i,233)*tau
                p=x+.311*cos(a),y+.357*sin(a),hi+.012
                fallen_leaf(g,p,1.314*a,.793+noise(j,i)*.347,i*11+j+18)
        flyer(g,(1.83,-5.796,hi+.012),-34,0)
        flyer(g,(-5.743,-4.919,hi+.012),13,0)
    for x,y in ((-3.818,-3.562),(4.101,-4.537),(-.796,-5.677),(-2.358,3.207),(4.571,4.471)):
        g.spot((x,y,hi+.017))


def entrance(g,front):
    from checkin import destination_board
    g.part('front' if front else 'back','wall')
    x=FRONT if front else BACK
    z=HALL_FLOOR
    with g.frame((x,0,0),yaw=0 if front else 180):
        # The open vestibule passes through both faces on the same axis.
        for s in BOTH:
            a=2.013
            w=GATE_LIMIT-a
            y=(a+GATE_LIMIT)*.5*s
            g.box((0,y,.695),(.274,w,1.069),CHALK,.027,grid=1.041,solid=True)
            g.box((0,y,1.221),(.352,w+.081,.121),HULL,solid=True)
            g.box((0,y,2.945),(.273,w,.371),SASH,solid=True)
            if g.mid:
                g.sign(-.14,y,.567,w-.071,.417,TANGERINE)
                g.sign(-.143,y,.881,w-.107,.061,HULL)
                for k in range(3):
                    v=(a+(k+.5)*w/3)*s
                    g.box((0,v,2.004),(.174,.081,1.556),SASH,skip=(Z,NZ))
                    if g.near:
                        g.box((-.108,v,2.074),(.062,.041,1.831),STEEL,skip=(Z,NZ))
                for k in range(4):
                    v=(a+(k+.5)*w/4)*s
                    g.box((-.236,v,3.007),(.309,.091,.459),SILICA)
                if g.near:
                    for side in BOTH:
                        g.sign(-.148,y+side*.97,.577,.317,.113,NACRE)
                    for j in range(6):
                        g.scuff(-.147,y+(j-2.5)*.51,.479,.278,.277,SILICA,63+s+j*9,2)
                    g.box((-.187,s*2.087,1.374),(.131,.144,.772),TANGERINE,.023)
                    strip(g,(-.264,s*2.076,1.572),.363,CITRUS,True)
            g.box((0,s*2.028,1.742),(.412,.239,3.214),NACRE,.033,solid=True)
            bracing(g,(-.716,s*3.727,z),soffit(3.727)-z,90,col=CHALK,flare=.961 if front else .457)
        # Long steel lintel across both spandrels above the opening.
        g.box((0,0,3.224),(.434,2*GATE_LIMIT+.076,.393),HULL,.023,grid=1.9,solid=True)
        profiles=[(-GATE_LIMIT,-HINGE),(-HINGE,HINGE),(HINGE,GATE_LIMIT)]
        for a,b in profiles:
            track=line((0,a),(0,b))
            slope_panel(g,track,3.377,.036,.091,OPTIC)
            slope_panel(g,track,3.391,.029,-.094,NIMBUS.tint(1.31).glow(.069),True)
            volume(g,-.113,.113,a,b,3.377,soffit((a+b)*.5))
            if g.mid:
                count=max(1,round((b-a)/1.34))
                for i in range(count):
                    y=a+(b-a)*i/count
                    top=soffit(y)
                    g.box((0,y,(top+3.354)*.5),(.249,.109,top-3.32),SILICA,skip=(Z,NZ))
                u=-.128 if a==-HINGE else -.118
                g.beam((u,a,soffit(a)-.126),(u,b,soffit(b)-.126),.206,.202,NACRE)
                if g.near:
                    g.beam((-.104,a,soffit(a)-.336),(-.104,b,soffit(b)-.336),.024,.061,HORIZON)
        if g.mid:
            g.box((-.179,0,3.13),(.196,3.786,.813),HULL,.051)
            g.sign(-.282,0,3.446,3.63,.036,CITRUS)
            text(g,-.284,0,3.118,'DEPARTURES' if front else 'ARRIVALS',.299,WHITE,1.916,4.247)
            if g.near:
                for s in BOTH:
                    g.sign(-.283,s*1.692,3.078,.124,.366,TANGERINE)
                    g.bolts(-.28,s*1.694,3.073,.134,.471,.012)
                strip(g,(-.19,0,2.73),3.466)
                with g.frame((.228,0,3.136),yaw=180):
                    signpost(g,ZERO,0,'EXIT' if front else 'GATES','MAIN CONCOURSE',HULL,2.973)
    if not front:
        destination_board(g,(4.87,4.297,3.607),0)
        if g.mid:
            for y in (2.913,5.744):
                g.box((5.084,y,3.632),(.611,.169,1.236),HULL)
                g.beam((4.948,y,4.009),(5.317,y,soffit(y)),.067,.097,STEEL)

def curved_wall(g,track,seed):
    """Continuous clerestory, louvres and alternating vertical sun blades."""
    ribbon(g,track,.156,1.07,-.19,.041,SILICA,solid=True)
    ribbon(g,track,1.074,1.197,-.218,.159,HULL,solid=True)
    ribbon(g,track,2.663,3.056,-.133,.128,IVORY,solid=True)
    slope_panel(g,track,3.024,.013,.043,OPTIC)
    slope_panel(g,track,3.019,.011,-.128,NIMBUS.tint(1.31).glow(.069),True)
    # Curved high glazing is divided into short sill-to-soffit collision spans.
    if g.near:
        for p,q in zip(track,track[1:]):
            a,b=station(p,0,-.041),station(q,0,-.041)
            angle=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
            z=soffit((a[1]+b[1])*.5)
            with g.frame(((a[0]+b[0])*.5,(a[1]+b[1])*.5,(z+3.048)*.5),yaw=angle):
                g.solid(ZERO,(math.dist(a,b)+.047,.136,z-3.031))
    if g.mid:
        edge(g,track,.289,.873,.047,TANGERINE)
        edge(g,track,.952,.997,.047,HULL)
        ribbon(g,track,2.949,3.071,-.164,.271,SASH,endcaps=False)
        ribbon(g,track,3.447,3.566,-.153,.214,HULL)
        edge(g,track,3.127,3.201,.053,HORIZON)
        if g.near:
            salt_bloom(g,track,.187,1.037,.053,seed)
            edge(g,track,.466,.574,.05,OXIDE)
    for i,p in enumerate(joints(track,1.062 if g.near else 1.821,True)):
        if not g.mid and i%2:
            continue
        x,y,nx,ny=p
        angle=math.degrees(math.atan2(ny,nx))
        with g.frame((x,y,0),yaw=angle):
            h=soffit(y)
            g.box((-.074,0,(h+.203)*.5),(.323,.137,h-.191),HULL,skip=(Z,NZ))
            if g.mid:
                g.box((.238,0,(h+.32)*.5),(.468,.114,h-.514),SILICA,.021)
                if g.near:
                    g.box((.481,0,h*.53),(.031,.084,h-.664),TANGERINE if (i+seed)%3==0 else PEBBLE)
                    g.box((.223,0,1.052),(.658,.161,.086),STEEL)
                    g.box((.229,0,3.079),(.619,.174,.059),BEAK)
                    g.solid((.047,0,1.916),(.586,.146,1.522))
    if g.near:
        for j in range(3):
            ribbon(g,track,3.79+j*.169,3.838+j*.169,.083,.392,BRAZIL)
        for s in BOTH:
            a=track[0 if s<0 else -1]
            g.box(station(a,2.477,-.094),(.263,.277,4.597),NACRE,.023)

def concourse_end(g,s):
    g.part('west' if s<0 else 'east','wall')
    n=8 if g.near else 5 if g.mid else 3
    x0,x1=FRONT+RADIUS,BACK-RADIUS
    with mirror(g,s):
        front=circular(x0,GATE_LIMIT,RADIUS,pi,pi*.5,n)
        back=circular(x1,GATE_LIMIT,RADIUS,pi*.5,0,n)
        if s>0:
            # The right-hand portal opens towards the tower.
            back=[(.697,SIDE,0.,1.)]+back
        curved_wall(g,front,53)
        curved_wall(g,back,47)
        if s>0:
            a,b=x0,.697
            z=soffit(SIDE)
            g.box(((a+b)*.5,SIDE,(z+2.895)*.5),(b-a,.237,z-2.894),HULL,solid=True)
            for x in (a,b):
                g.box((x,SIDE,1.576),(.21,.336,2.87),SILICA,.019,solid=True)
                if g.mid:
                    g.box((x,SIDE-.148,1.063),(.227,.068,1.781),TANGERINE)
        else:
            width=x1-x0
            c=(x0+x1)*.5
            z=soffit(SIDE)
            g.box((c,SIDE,(z+.142)*.5),(width,.281,z-.123),CHALK,.021,grid=1.114,solid=True)
            g.box((c,SIDE+.178,3.392),(width-.164,.131,4.671),HULL,.043)
            if g.mid:
                for j in range(5):
                    g.box((c,SIDE+.263,1.338+j*.17),(width-.397,.216,.114),SILICA)
                for j in range(7):
                    g.box((c,SIDE+.247,4.46+j*.163),(width-.413,.171,.089),BRAZIL)
    if s>0:
        if g.mid:
            signpost(g,(-.596,SIDE-.164,3.331),90,'CONTROL','TO TOWER 05',HULL,2.312)
            signpost(g,(-.594,SIDE+.163,3.351),-90,'TERMINAL','FLIGHT HALL',HULL,2.304)
            with g.frame((-.601,SIDE,4.842),yaw=-90):
                insignia(g,-.123,0,0,1.066,NACRE,TANGERINE)
                if g.near:
                    for j in range(6):
                        g.box((-.184,0,.451+j*.108),(.192,2.508,.073),IVORY)
    else:
        with g.frame(((x0+x1)*.5,-SIDE-.254,3.164),yaw=90):
            highline(g,-.013,0,0,.411,NACRE,TANGERINE,'DEPARTURES AND ARRIVALS')
        if g.mid:
            travel_mural(g,((x0+x1)*.5,-SIDE+.178,3.26),-90)
            if g.near:
                # Top lights on the poster cause a warm line above the seats.
                with g.frame(((x0+x1)*.5,-SIDE+.466,5.131),yaw=-90):
                    strip(g,ZERO,3.514,TUBE)
                    for y in BOTH:
                        g.box((.134,y*1.268,.011),(.336,.069,.081),STEEL)

def travel_mural(g,p,yaw):
    """Sunset, headland and two outriggers in a period travel poster."""
    with g.frame(p,yaw=yaw):
        g.box(ZERO,(.119,3.994,3.553),BRAZIL,.044)
        g.sign(-.063,0,0,3.811,3.363,NACRE)
        for i,col in enumerate((HONEY,TANGERINE,OXIDE,SASH,HULL)):
            g.sign(-.067,0,.084+(2-i)*.54,3.592,.54,col)
        disc(g,-.071,.563,.679,.651,SAFETY,19 if g.near else 11)
        g.sign(-.073,0,.117,3.589,.067,IVORY)
        if g.near:
            for j in range(13):
                w=.149+.687*noise(348,j)
                y=.516+.363*(noise(32,j)-.5)
                g.sign(-.074,y,.02-j*.061,w,.031,SAFETY if j%2 else NACRE)
            # Distinct overlapping headlands, cut into small convex areas.
            u=-1.795
            old=.62
            for i,h in enumerate((.566,.711,.946,.482,.207,.324,.196,.083,.061)):
                v=u+.222
                g.ink(-.079,[(u,old),(v,h),(v,.041),(u,.041)],DEEP_BLUE)
                u,old=v,h
            for i,(y,z,h) in enumerate(((1.201,-.549,.896),(-.597,-.671,.722))):
                g.ink(-.083,[(y-.083*h,z),(y-.527*h,z),(y-.07*h,z+h)],NACRE)
                g.ink(-.083,[(y-.014*h,z),(y+.341*h,z),(y-.016*h,z+.719*h)],CHALK)
                g.ink(-.083,[(y-.568*h,z-.047*h),(y+.432*h,z-.047*h),
                             (y+.317*h,z-.173*h),(y-.413*h,z-.173*h)],NIGHT)
                for k in range(3):
                    g.sign(-.084,y+(k-1)*.059,z-(.246+k*.084)*h,(.901-.218*k)*h,.017,HORIZON)
            for i in range(3):
                y=-.231+.298*i
                z=1.061+.193*sin(i+1.)
                for s in BOTH:
                    trace(g,-.085-.0008*s,(y,z),(y+s*.104,z+.066),.024,HULL)
            text(g,-.087,0,-1.461,'CORAL QUAY',.203,HULL,1.836,5.144,1.232)
            for s in BOTH:
                g.bolts(-.054,1.924*s,0,.042,3.381,.017)

def canopy_plaque(g):
    """Rounded casting below an aluminium visor, with relief lettering."""
    with g.frame((-6.841,0,5.186)):
        back=rounded_outline(-4.281,4.281,-.899,.899,.507,7 if g.near else 4 if g.mid else 2)[:-1]
        def loop_points(track,x):return [(x,y,z) for y,z,_,_ in track]
        face=loop_points(back,-.097)
        inside=loop_points(back,.374)
        g.poly(face,HULL,NX)
        g.poly(inside,NACRE,X)
        for i in range(len(back)):
            j=(i+1)%len(back)
            a,b=back[i],back[j]
            n=(0,a[2],a[3])
            m=TANGERINE if n[2]>-.02 else IVORY
            g.poly((face[i],face[j],inside[j],inside[i]),m,n)
        g.solid((.128,0,.028),(.462,8.29,1.671))
        h=.828
        highline(g,-.11,0,.064,h,WHITE,TANGERINE,'ISLAND AIR TERMINAL')
        if not g.mid:
            return
        for s in BOTH:
            y=s*3.989
            g.sign(-.111,y,.029,.127,.876,TANGERINE)
            g.sign(-.113,y,.032,.056,.712,CITRUS)
        if g.near:
            # Drop shadow and inline trim give the type depth at ground level.
            text(g,-.104,h*1.026+.036,.013,'HIGHLINE',h,INK,2.184,3.097,.952,.168)
            for s in BOTH:
                g.bolts(-.105,s*3.632,.028,.274,1.392,.026)
                for i in range(4):
                    g.box((.263,s*(.785+i*.783),-.271),(.231,.113,1.187),STEEL)
                g.scuff(-.117,s*3.867,-.406,.313,.718,IVORY,942+s,19)
                g.box((-.039,1.726*s,.886),(.182,3.069,.066),NACRE,.011)
                g.sign(-.135,1.726*s,.887,2.871,.031,TUBE)

def canopy(g):
    g.part('roof','roof')
    x0,x1=-6.813,6.771
    wingtip=8.778
    top=.603
    spans=[(-wingtip,-HINGE),(-HINGE,HINGE),(HINGE,wingtip)]
    for k,(a,b) in enumerate(spans):
        wing(g,x0,x1,a,b,0,top,SILICA,BRAZIL,NACRE,omit=(NY,Y) if k==1 else (Y,) if k==0 else (NY,))
        n=1 if k==1 else 16
        for i in range(n):
            l,m=a+(b-a)*i/n,a+(b-a)*(i+1)/n
            h=soffit((l+m)*.5)
            volume(g,x0,x1,l,m,h,h+top)
        if not g.mid:
            continue
        for x,s in ((x0,-1),(x1,1)):
            u,v=sorted((x+.036*s,x-.043*s))
            omit=(Y,NY)
            wing(g,u,v,a,b,.096,.408,TANGERINE,omit=omit)
            wing(g,u-.014,v+.017,a,b,.449,.514,HULL,omit=omit)
            if g.near:
                for j in range(1,1+ceil((b-a)/.86)):
                    y=a+(j-.48)*(b-a)/ceil((b-a)/.86)
                    g.box((x+s*.056,y,soffit(y)+.266),(.07,.063,.52),IVORY)
        if k!=1:
            # The deep coffered overhang is carried by paired tapered beams.
            for x in (-5.703,-2.163,1.144,4.487,6.115):
                wing(g,x-.119,x+.119,a,b,-.214,.016,SILICA,NACRE,CHALK)
                if g.near:
                    wing(g,x-.104,x+.104,a+.012,b-.012,-.267,-.201,HULL)
            if g.near:
                for j in range(12):
                    x=-6.336+j*1.113
                    wing(g,x-.029,x+.029,a+.017,b-.017,-.076,.023,BRAZIL.tint(1.167))
                    wing(g,x-.014,x+.014,a+.014,b-.014,top-.009,top+.036,IVORY)
                for j in range(16):
                    y=a+(b-a)*(j+.5)/16
                    g.box((.011,y,soffit(y)-.042),(13.392,.044,.059),BEACH)
        else:
            for x in (-5.721,-2.119,1.206,4.464,6.092):
                g.box((x,0,LOW_EDGE-.118),(.202,2*HINGE,.252),SILICA)
                strip(g,(x,0,LOW_EDGE-.218),2.749,TUBE)
    canopy_plaque(g)
    # Painted folds, rooftop vents and two opaque blue skylight strips.
    flat=LOW_EDGE+top
    for s in BOTH:
        y=s*wingtip
        h=soffit(y)
        g.box((-.011,y,h+.266),(13.732,.221,.713),IVORY,.043)
        g.box((-.013,y+.101*s,h+.204),(13.597,.076,.307),HULL)
        if g.mid:
            for x in (-3.119,3.114):
                g.box((x,y+.143*s,h+.224),(4.396,.013,.124),TANGERINE)
                if g.near:
                    g.box((x,y+.151*s,h+.221),(3.711,.012,.038),CITRUS)
            y=s*4.667
            for x in (-3.391,.644,4.587):
                z=soffit(y)
                strip(g,(x,y,z-.179),1.177)
                if g.near:
                    for side in BOTH:
                        u=y+side*.413
                        cylinder(g,x,u,z-.196,soffit(u)+.016,.031,STEEL,6)
            a,b=sorted((s*2.319,s*3.564))
            wing(g,-5.623,5.72,a,b,top-.018,top+.123,HULL)
            wing(g,-5.531,5.61,a+.089,b-.089,top+.119,top+.168,OPTIC)
            # Diffused light below the clerestory. Ribs on both sides line
            # up with the roof glazing for a continuous daylight effect.
            wing(g,-5.461,5.571,a,b,-.106,-.047,HULL,lamp('bde5f2',1.567),HULL)
            for j in range(9):
                x=-5.41+j*1.356
                wing(g,x-.049,x+.049,a+.033,b-.033,top+.118,top+.216,NACRE)
                wing(g,x-.048,x+.048,a-.012,b+.012,-.148,-.071,HULL)
            if g.near:
                a,b=sorted((s*7.271,s*8.116))
                for i in range(21):
                    x=-6.763+i*.641
                    wing(g,x,x+.634,a,b,top+.011,top+.019,TANGERINE if i%2 else IVORY)
            for x in (-4.213,4.118):
                cylinder(g,x,s*8.733,h+.529,h+.789,.101,HULL,8)
                cylinder(g,x,s*8.733,h+.786,h+.938,.086,RUBY,8)
        # Longitudinal rain gutters feed downpipes attached to each end.
        y=s*1.416
        g.box((-.026,y,flat+.038),(13.264,.138,.104),HULL)
        if g.near:
            g.box((-.021,y,flat+.094),(13.083,.076,.036),MICA)
    if g.mid:
        for i in range(3):
            x=-2.459+2.641*i
            g.box((x,0,flat+.204),(2.046,1.491,.416),NACRE,.052,solid=True)
            g.box((x,0,flat+.439),(1.942,1.401,.089),TANGERINE,.021)
            for s in BOTH:
                cylinder(g,x+.473*s,0,flat+.461,flat+.551,.386,TAR,13 if g.near else 7)
                if g.near:
                    g.loop((x+.473*s,0,flat+.56),Z,.341,.026,STEEL,17,5)
                    for j in range(5):
                        g.box((x+.473*s,(j-2)*.116,flat+.561),(.456,.024,.021),ZINC)
    # Interior pendant signs and flight desks face arriving passengers.
    for side in BOTH:
        y=side*3.516
        h=soffit(y)
        if g.mid:
            for s in BOTH:
                u=y+s*1.137
                cylinder(g,-2.764,u,3.378,soffit(u)+.009,.024,STEEL,7)
            signpost(g,(-2.764,y,3.324),0,'CHECK IN' if side>0 else 'BAGGAGE',
                     'DESKS  1 / 2' if side>0 else 'CAROUSEL  1',HULL,2.751)
    if g.mid:
        for j in BOTH:
            y=4.376+j*1.1
            cylinder(g,1.944,y,2.379,soffit(y),.036,STEEL,9)
            ticket_plate(g,(1.944,y,2.413),0,'01' if j<0 else '02',TANGERINE if j<0 else SASH)

def terminal(g):
    foundation(g)
    entrance(g,True)
    entrance(g,False)
    for s in BOTH:
        concourse_end(g,s)
    canopy(g)
    assert [p.name for p in g.pieces]==[g.name+'_'+s for s in TERMINAL_PARTS]
