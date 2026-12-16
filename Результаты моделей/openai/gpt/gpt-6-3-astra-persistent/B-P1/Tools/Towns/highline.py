"""Air traffic tower. The entire five-flight route survives the loss of all cladding."""
from aerostyle import *
from operations import control_room, lobby_equipment

TOWER_PARTS=('base','lower','upper','cab','cap','entry','west','east','gallery','spine','glazing','brow')
DECKS=(.17,4.37,8.57,12.77,16.97,21.17)
TOWER_RUN=7.6
TOWER_HALF=3.8
STAIR_RISE=4.2
TOWER_BEACON=26.28
TOWER_TOP=25.039
SECTIONS=((7.541,5.336,1.735,1.585),(6.267,4.611,1.748,.352),
          (6.879,5.184,2.005,.446),(6.239,3.712,1.344,.312),
          (6.252,3.726,1.347,.318),(8.656,7.36,4.497,.528))

def curve(g,k,offset_=0.,n=None):
    hx,hy,r,_=SECTIONS[k]
    count=n if n else ((9 if g.near else 5 if g.mid else 3) if k==5 else (6 if g.near else 3 if g.mid else 2))
    return rounded_outline(-hx-offset_,hx+offset_,-hy-offset_,hy+offset_,r+offset_,count)


def plate_box(g,x0,x1,y0,y1,z0,z1,surface):
    x,y=(x0+x1)*.5,(y0+y1)*.5
    for z,col,normal in ((z0,SILICA,NZ),(z1,surface,Z)):
        g.face((x,y,z),(x1-x0,0,0),(0,y1-y0,0),col,normal,grid=1.462)

def flight_deck(g,k):
    """Floor strips wrap a central stair opening, narrowed on the cab deck.
    Rounded quadrants have nested collision strips. The largest exposed error
    is behind the railing, outside the accessible extent of the deck.
    """
    hx,hy,r,thick=SECTIONS[k]
    xw,yw=hx-r,hy-r
    hi=DECKS[k]
    lo=hi-thick
    surface=(LINO,DECK,SALT,DECK,DECK,LINO)[k]
    track=curve(g,k)
    edge(g,track,lo,hi,0,SILICA if k not in (2,5) else HULL,False,True)
    if g.near:
        # Merge level support faces before adding corner strips. Only the two
        # balcony levels need full support under the curved external walk.
        ay0,ay1=-2.56,0 if k==5 else 2.56
        if k:
            volume(g,-xw,xw,-hy,ay0,lo,hi)
            volume(g,-xw,xw,ay1,hy,lo,hi)
            for s in BOTH:
                a,b=sorted((3.8*s,hx*s))
                volume(g,a,b,min(-yw,ay0),max(yw,ay1),lo,hi)
        else:
            volume(g,-hx,hx,-yw,yw,lo,hi)
            volume(g,-xw,xw,-hy,hy,lo,hi)
    if k:
        ay0,ay1=-2.56,0 if k==5 else 2.56
        plate_box(g,-3.8,3.8,-hy,ay0,lo,hi,surface)
        plate_box(g,-3.8,3.8,ay1,hy,lo,hi,surface)
        for s in BOTH:
            y=ay0 if s<0 else ay1
            g.face((0,y,(lo+hi)*.5),(7.6,0,0),(0,0,thick),HULL,mul(Y,-s))
            g.face((3.8*s,(ay0+ay1)*.5,(lo+hi)*.5),(0,ay1-ay0,0),(0,0,thick),SILICA,mul(X,-s))
            a,b=sorted((3.8*s,xw*s))
            plate_box(g,a,b,-hy,hy,lo,hi,surface)
    else:
        plate_box(g,-xw,xw,-hy,hy,lo,hi,surface)
    n=(len(track)-1)//4
    for s in BOTH:
        a,b=sorted((xw*s,hx*s))
        plate_box(g,a,b,-yw,yw,lo,hi,surface)
        for t in BOTH:
            for z,c,normal in ((lo,SILICA,NZ),(hi,surface,Z)):
                points=[(s*xw,t*yw,z)]+[(s*(xw+r*cos(pi*.5*i/(n-1))),t*(yw+r*sin(pi*.5*i/(n-1))),z)
                                              for i in range(n)]
                g.poly(points,c,normal,[p[:2] for p in points])
            if g.near:
                slices=5 if k==5 else 3 if k==2 else 1
                for j in range(slices):
                    a,b=sorted((t*(yw+j*r/slices),t*(yw+(j+1)*r/slices)))
                    dx=r*sqrt(1.-((j+.584)/slices)**2)
                    c,d=sorted((s*xw,s*(xw+dx)))
                    volume(g,c,d,a,b,lo,hi)
    if g.mid:
        border=NACRE if k==5 else TANGERINE if k==2 else SASH
        ribbon(g,track,hi-.208,hi-.069,-.01,.058,border)
        if g.near:
            ribbon(g,track,lo+.021,lo+.062,-.002,.036,STEEL)
            salt_bloom(g,track,lo+.004,hi-.223,.004,478+k)
    if k==0:
        if g.near:
            for x in (-5.984,-5.807):
                stripe(g,x,0,2.536,hi+.004,.092,15,SAFETY,HULL)
            for s in BOTH:
                g.face((-5.051,s*1.751,hi+.008),(3.796,0,0),(0,.065,0),NACRE,Z)
            floor_legend(g,(-6.962,0,hi+.006),0,'ENTRY',.409,NACRE)
            route_marks(g,-5.04,-1.28,hi,1)
            floor_legend(g,(2.776,1.336,hi+.006),0,'EXIT',.342,NACRE)
            route_marks(g,3.861,1.341,hi,1)
        return
    if k in (2,5):
        rail(g,offset(track,-.147),hi,SAFETY if k==2 else NACRE,HULL,1.098,.213)
        if g.near:
            # Painted offset lines follow the open walkway exactly.
            for col,d,w in ((BEAK,-.603,.078),(NACRE,-.707,.023)):
                for p,q in zip(track,track[1:]):
                    pts=[station(p,hi+.007,d),station(q,hi+.007,d),
                         station(q,hi+.007,d-w),station(p,hi+.007,d-w)]
                    g.poly(pts,col,Z)
    if k!=5:
        sign=-1 if k%2 else 1
        rail(g,line((sign*3.858,-2.613),(sign*3.858,2.613)),hi,SAFETY,h=1.094,plinth=.14)
        for s in BOTH:
            rail(g,line((-3.867,s*2.628),(3.867,s*2.628)),hi,HULL,h=.977,plinth=.103)
    else:
        rail(g,line((-3.861,-2.577),(-3.861,.01)),hi,TANGERINE,h=1.061,plinth=.133)
        for y in (-2.62,.052):
            rail(g,line((-3.878,y),(3.766,y)),hi,HULL,h=1.088,plinth=.173)
    if g.near:
        x=5.04*(1 if k%2 else -1)
        for y in BOTH:
            stripe(g,x-.893*math.copysign(1,x),1.279*y,2.213,hi+.004,.115,13,SAFETY,HULL)
        # A landing number readable from the top of the following flight.
        floor_legend(g,(x,-1.318 if k%2 else 1.318,hi+.006),0 if k%2 else 180,'0'+str(k+1),.719,NACRE)
        route_marks(g,x,1.318 if k%2 else -1.318,hi,-1 if k%2 else 1)


def route_marks(g,x,y,z,sign):
    with g.frame((x,y,z+.007),yaw=-90*sign,pitch=-90):
        arrow(g,0,0,0,.864,.634,SAFETY)
        for side in BOTH:
            g.sign(-.001,-.059,side*.414,.692,.034,NACRE)
        for j in range(2):
            g.sign(-.001,-.509-.121*j,0,.074,.285,NACRE)


def flight(g,k):
    """Twenty identical risers. The stringers, rail posts and lighting are
    generated in the same frame as the stair collision, including the returns.
    """
    z=DECKS[k]
    y=-1.28 if k%2==0 else 1.28
    with g.frame((0,y,z),yaw=180 if k%2 else 0):
        for i in range(20):
            xa,xb=-3.8+.38*i,-3.8+.38*(i+1)
            lo,hi=.21*i,.21*(i+1)
            volume(g,xa,xb,-1.28,1.28,lo-.281 if k else 0,hi)
            if not g.mid:
                continue
            g.face(((xa+xb)*.5,0,hi),(.38,0,0),(0,2.56,0),FLINT.vary(i+k*21,.081),Z)
            g.face((xa,0,(lo+hi)*.5),(0,2.56,0),(0,0,.21),SASH,NX)
            for s in BOTH:
                v=s*1.28
                g.poly(((xa,v,lo),(xa,v,hi),(xb,v,hi)),DARK,mul(Y,s))
            if g.near:
                g.face((xa+.0425,0,hi+.004),(.082,0,0),(0,2.304,0),SAFETY,Z)
                g.face((xa+.104,0,hi+.004),(.028,0,0),(0,2.304,0),TAR,Z)
                g.sign(xa-.004,0,hi-.034,2.296,.063,IVORY)
                for s in BOTH:
                    g.sign(xa-.004,s*.982,hi-.117,.246,.044,TUBE if not i%3 else HULL)
        if not g.mid:
            g.face((0,0,2.21),(7.6,0,4.2),(0,2.56,0),FLINT,Z)
        if k:
            g.face((0,0,1.795),(7.6,0,4.2),(0,2.56,0),SILICA,NZ,grid=1.8)
        else:
            g.face((3.8,0,2.1),(0,2.56,0),(0,0,4.2),HULL,X,grid=1.1)
        def at(t,y,h=0.):
            return -3.8+t*7.6,y,t*4.2+h
        for s in BOTH:
            v=s*1.28
            edges=[at(0,v),at(1,v)]
            edges+=([at(1,v,-.305),at(0,v,-.305)] if k else [(3.8,v,0)])
            g.poly(edges,SILICA if k else HULL,mul(Y,s))
            u=s*1.174
            g.beam(at(0,u,.122),at(1,u,.122),.128,.314,HULL)
            g.beam(at(0,u,1.122),at(1,u,1.122),.088,.083,SAFETY,.017)
            if not g.mid:
                continue
            for i in range(6):
                t=i/5
                g.box(at(t,u,.672),(.073,.073,.902),STEEL,skip=(Z,NZ))
                if g.near:
                    g.box(at(t,u,.318),(.119,.113,.126),SASH)
                    g.box(at(t,u,1.061),(.107,.102,.069),HULL)
                    if i:
                        g.solid(at(t-.1,u,.721),(1.524,.134,1.661))
            if g.near:
                for h in (.551,.841):
                    g.beam(at(0,u,h),at(1,u,h),.028,.027,STEEL)
                if k:
                    g.beam(at(0,s*1.198,-.242),at(1,s*1.198,-.242),.092,.236,IVORY)
        if k and g.near:
            strip(g,(0,0,1.765),1.497,STRIP)
        if not k and g.mid:
            # Weather data locker wall below first flight.
            with g.frame((3.801,0,0),yaw=180):
                g.box((-.043,0,1.922),(.084,2.32,3.61),SASH,.023)
                if g.near:
                    for side in BOTH:
                        u=side*.551
                        g.box((-.103,u,1.916),(.048,1.068,3.438),PEBBLE,.017)
                        for j in range(8):
                            g.sign(-.131,u,3.3-.052*j,.848,.023,HULL)
                        g.box((-.173,side*.112,1.154),(.084,.048,.322),STEEL,.011)
                        plate(g,-.13,u,1.603,'HL-0'+str(side+2),.392,.196)
                    g.chevrons(-.134,0,.395,2.126,.133,HULL,SAFETY,17,.612)


def struts(g,k):
    lo=DECKS[k]
    hi=DECKS[k+1]-SECTIONS[k+1][-1]+.027
    for s,t in product(BOTH,repeat=2):
        x,y=s*3.831,t*(3.624 if k<2 else 3.217)
        w=.41 if k<2 else .309
        g.box((x,y,(lo+hi)*.5),(w,w,hi-lo+.039),CHALK,.071,grid=1.6,solid=True)
        if not g.mid:
            continue
        for z,h,m in ((lo+.39,.748,SASH),(hi-.156,.342,TANGERINE)):
            g.box((x,y,z),(w+.049,w+.053,h),m,.031)
        if g.near:
            g.box((x,y,lo+.856),(w+.01,w+.014,.102),TANGERINE)
            g.box((x,y,lo+.971),(w+.019,w+.016,.059),BEAK)
        if k==4:
            g.beam((x,y,hi-1.812),(x+.838*s,y+1.654*t,hi+.192),.227,.326,SILICA,.021)
    if g.near:
        for s in BOTH:
            strip(g,(s*4.86,.014,hi-.031),2.413,TUBE)


def structure(g,first,last):
    for k in range(first,last):
        flight(g,k)
        flight_deck(g,k+1)
        struts(g,k)

def windscreen(g,track,z,top,level):
    """High strip windows. An open band between the sill and upper pane keeps
    the islands visible at eye height. Projecting mullions cast striped shade.
    """
    base=z+(.911 if level<2 else 1.076)
    lintel=z+(2.782 if level<2 else 2.934)
    ribbon(g,track,z-.014,base,-.158,.059,SILICA,solid=True,paint=HULL)
    ribbon(g,track,lintel,top,-.145,.046,OPTIC,solid=True)
    if level==1:
        checkers(g,track,z+.021,base-.034,.064,rows=1)
    if g.mid:
        ribbon(g,track,base-.116,base+.023,-.231,.123,SASH,paint=NACRE,endcaps=False)
        ribbon(g,track,lintel-.034,lintel+.059,-.178,.099,IVORY,endcaps=False)
        ribbon(g,track,top-.187,top+.011,-.163,.111,HULL,endcaps=False)
        edge(g,track,top-.297,top-.207,.052,HORIZON)
        if g.near:
            salt_bloom(g,track,z+.026,base-.135,.067,412+level*16)
            edge(g,track,lintel+.094,lintel+.122,.052,LAGOON)
    if not g.mid:
        return
    for i,p in enumerate(joints(track,1.576 if g.near else 2.94,True)):
        x,y,nx,ny=p
        with g.frame((x,y,z),yaw=math.degrees(math.atan2(ny,nx))):
            g.box((-.039,0,(top-z)*.5),(.246,.108,top-z-.017),HULL,skip=(Z,NZ))
            if g.near:
                g.box((.102,0,(top-z)*.5),(.066,.082,top-z-.147),STEEL,skip=(Z,NZ))
                g.box((.086,0,base-z+.026),(.199,.184,.131),IVORY)

def entry(g):
    g.part('entry','wall')
    lo=DECKS[0]
    hi=DECKS[1]-SECTIONS[1][-1]
    x=-6.107
    width=5.644
    for s in BOTH:
        y=s*2.114
        g.box((x,y,(lo+hi)*.5),(.182,1.402,hi-lo+.02),NIMBUS,.023,grid=1.27,solid=True)
        if not g.mid:
            continue
        for z,h,m in ((lo+.193,.383,HULL),(lo+.938,.063,CITRUS),(hi-.431,.789,SASH)):
            g.box((x,y,z),(.218,1.411,h),m)
        if g.near:
            g.sign(x-.097,y,lo+1.141,1.281,.019,SEA_FOAM)
            g.sign(x-.097,y,lo+2.519,1.273,.041,HORIZON)
            g.sign(x-.097,y,lo+2.584,1.274,.016,LAGOON)
            g.box((x-.134,1.476*s,lo+1.036),(.077,.059,.641),STEEL,.013)
            g.sign(x-.218,2.644*s,lo+1.112,.079,.631,SAFETY)
            g.box((x-.083,s*1.374,(lo+hi)*.5),(.249,.149,hi-lo+.019),NACRE,.014)
            g.box((x-.081,s*2.777,(lo+hi)*.5),(.223,.148,hi-lo+.051),HULL)
            g.sign(x-.198,2.777*s,lo+1.201,.113,2.286,TANGERINE)
    g.box((x,0,hi-.561),(.221,2.846,1.142),HULL,solid=True)
    track=rounded(g,-8.094,-5.982,-3.124,3.124,lo+3.173,lo+3.429,.693,SILICA,6,solid=True)
    if g.mid:
        ribbon(g,track,lo+3.224,lo+3.346,-.011,.036,TANGERINE)
        signpost(g,(x-.184,0,lo+2.913),0,'CONTROL','STAFF ACCESS',HULL,2.689)
        if g.near:
            for s in BOTH:
                strip(g,(-7.431,s*1.19,lo+3.167),1.713)
                g.beam((-7.463,s*2.467,lo+3.407),(-6.081,s*2.467,lo+3.863),.074,.089,HULL)
            with g.frame((-6.241,1.649,lo+1.428)):
                g.box(ZERO,(.117,.19,.32),HULL,.023)
                g.sign(-.063,0,.068,.142,.08,STRIP)
                for i,j in product(range(3),range(3)):
                    g.sign(-.064,(i-1)*.039,-.021-j*.037,.022,.021,IVORY)
    lo=DECKS[1]
    hi=DECKS[2]-SECTIONS[2][-1]
    g.box((x,0,(lo+hi)*.5),(.201,width,hi-lo+.018),SASH,.023,grid=1.3,solid=True)
    g.box((x-.152,0,lo+2.004),(.149,width-.224,2.437),HULL,.054)
    if g.mid:
        highline(g,x-.237,0,lo+2.127,.536,WHITE,TANGERINE,'ISLAND CONTROL TOWER')
        for s in BOTH:
            y=s*2.674
            g.box((x-.174,y,(lo+hi)*.5),(.206,.173,hi-lo+.041),TANGERINE)
            g.box((x+.164,y,(lo+hi)*.5),(.18,.162,hi-lo+.038),IVORY)
        if g.near:
            for i in range(7):
                g.box((x-.132,(i-3)*.708,lo+.469),(.076,.659,.471),STEEL,.019)
                for j in range(6):
                    g.sign(x-.173,(i-3)*.708,lo+.344+j*.057,.569,.023,NIGHT)
            _landing(g,(-5.992,0,lo),180,1)

def _landing(g,p,yaw,k):
    with g.frame(p,yaw=yaw):
        g.box((-.063,0,1.671),(.093,2.111,2.778),SILICA,.014)
        text(g,-.116,0,1.929,'0'+str(k+1),1.031,HULL,2.115,3.068,.92)
        text(g,-.117,0,1.044,'CONTROL  /  06',.119,HULL,1.731,3.26)
        g.chevrons(-.116,0,.673,1.942,.186,TANGERINE,CHALK,16,.617)
        g.box((-.144,0,2.888),(.086,1.84,.069),TUBE,.012)

def lower_side(g,s):
    g.part('west' if s<0 else 'east','wall')
    with mirror(g,s):
        n=6 if g.near else 3 if g.mid else 2
        track=circular(-4.498,2.819,1.609,pi,pi*.5,n)+circular(4.498,2.819,1.609,pi*.5,0,n)
        for k in range(2):
            z,hi=DECKS[k],DECKS[k+1]-SECTIONS[k+1][-1]
            windscreen(g,track,z,hi+.013,k)
            if k==1:
                g.box((6.083,1.4095,(z+hi)*.5),(.203,2.819,hi-z+.037),SILICA,grid=1.341,solid=True)
            else:
                g.box((6.083,2.1485,(z+hi)*.5),(.192,1.341,hi-z+.037),SASH,solid=True)
                g.box((6.072,.739,hi-.492),(.229,1.478,1.026),SILICA,solid=True)
            for x in (-3.937,3.937):
                g.box((x,4.467,(z+hi)*.5),(.421,.324,hi-z+.016),CHALK,.048,solid=True)
                if g.mid:
                    g.box((x,4.654,z+.962),(.352,.066,1.446),TANGERINE)
                    if g.near:
                        for j in range(5):
                            g.box((x,4.684,z+1.761+j*.084),(.311,.056,.042),HULL)
            if g.mid:
                # Shade blades taper vertically beside the corner panes.
                for x in (-2.541,2.541):
                    g.box((x,4.532,(z+hi)*.5),(.127,.563,hi-z+.027),IVORY,.032,solid=True)
                if g.near:
                    for side in (-1,1):
                        g.beam((side*2.523,4.757,hi-.058),(side*.172,4.56,hi-.047),.122,.151,STEEL)
                    for j in range(3):
                        g.box((0,4.66,hi-.339-j*.183),(5.118,.369,.073),HULL)
                    g.box((6.204,2.663,(z+hi)*.5),(.138,.241,hi-z+.069),IVORY,.019)
                    for j in range(5):
                        g.box((6.219,2.019,z+.751+j*.127),(.083,.723,.062),ZINC)
        if g.mid:
            g.box((6.198,1.348,6.237),(.086,2.643,3.209),TANGERINE,.023)
            if g.near:
                g.box((6.253,1.274,6.157),(.047,2.402,2.571),OXIDE,.019)
                for j in range(11):
                    g.box((6.329,1.283,5.094+j*.201),(.209,2.31,.153),SILICA,.013)
                g.cyl((6.211,1.558,.192),(6.211,1.558,3.989),.093,STEEL,9)
            # Structural back strip for the high gallery.
            g.box((6.103,2.797,6.238),(.389,.221,3.841),HULL,.021)
    if s<0 and g.near:
        _landing(g,(5.975,0,DECKS[1]),0,1)
    if g.mid:
        with g.frame((0,4.517*s,0),yaw=-90*s):
            text(g,-.028,0,1.021,'AIR SIDE',.255,HULL,1.872,4.082)
            if g.near:
                g.sign(-.031,0,.68,2.77,.053,HULL)
                for i in BOTH:
                    insignia(g,-.029,i*1.921,.86,.357,TANGERINE)

def upper_side(g,s):
    g.part('gallery' if s<0 else 'spine','wall')
    for k in range(2,5):
        z=DECKS[k]
        hi=DECKS[k+1]-SECTIONS[k+1][-1]
        with mirror(g,s):
            n=5 if g.near else 3 if g.mid else 2
            track=circular(-4.871,2.314,1.283,pi,pi*.5,n)+circular(4.871,2.314,1.283,pi*.5,0,n)
            if k>2:
                windscreen(g,track,z,hi+.019,k)
            elif g.mid:
                ribbon(g,track,hi-.612,hi+.009,-.092,.043,SASH)
            for t in BOTH:
                x=t*4.371
                g.box((x,3.672,(z+hi)*.5),(.438,.562,hi-z+.017),SILICA,.041,grid=1.438,solid=True)
                if g.mid:
                    g.box((x,3.946,(z+hi)*.5),(.337,.023,hi-z-.044),TANGERINE if k==3 else HULL)
                    g.beam((x,3.731,hi-.046),(x-t*1.046,3.774,hi-1.356),.13,.207,IVORY)
            if k>2:
                xoff=2.673 if k==3 else -2.677
                g.beam((-xoff,3.733,z+.149),(xoff,3.733,hi-.113),.233,.316,CHALK,.031)
                if g.mid:
                    g.beam((-xoff,3.85,z+.175),(xoff,3.85,hi-.156),.025,.143,BEAK)
                if g.near:
                    for j in range(4):
                        g.box((0,3.758,z+.469+.135*j),(6.087,.119,.052),HULL)
            elif g.near:
                for x in BOTH:
                    g.cyl((4.618*x,3.612,z+.086),(4.618*x,3.612,hi-.035),.067,SASH,7)
        # One end of the oblong stair enclosure belongs to each side shell.
        with g.frame(yaw=0 if s<0 else 180):
            if k==2 and s<0:
                for side in BOTH:
                    g.box((-6.126,side*1.931,(z+hi)*.5),(.192,.764,hi-z+.018),SILICA,solid=True)
                g.box((-6.114,0,hi-.513),(.243,3.106,1.062),SILICA,solid=True)
                if g.mid:
                    signpost(g,(-6.256,0,hi-.507),0,'GALLERY','LEVEL 03',SASH,2.813)
            else:
                g.box((-6.123,0,(z+hi)*.5),(.191,4.627,hi-z+.041),SILICA,.034,grid=1.51,solid=True)
                for side in BOTH:
                    g.box((-6.231,side*2.117,(z+hi)*.5),(.255,.293,hi-z+.089),HULL,.019)
                if g.near:
                    _landing(g,(-6.017,0,z),180,k)
            if s>0:
                g.box((-6.317,0,(z+hi)*.5),(.345,3.823,hi-z+.087),HULL,.031)
                if g.mid:
                    for j in range(-4,5):
                        g.box((-6.544,j*.411,(z+hi)*.5),(.171,.134,hi-z-.206),NACRE)
                    g.box((-6.464,0,z+.221),(.278,3.891,.219),TANGERINE)
                if g.near:
                    for y in BOTH:
                        g.cyl((-6.646,1.867*y,z-.117),(-6.646,1.867*y,hi+.316),.065,STEEL,8)
    if s<0:
        g.box((-6.275,0,16.758),(.226,3.992,7.408),TANGERINE,.11,grid=1.21)
        g.box((-6.362,0,17.334),(.116,3.819,3.879),OXIDE,.051)
        text(g,-6.431,0,17.505,'05',2.262,NACRE,1.887,3.26,.934)
        if g.mid:
            insignia(g,-6.395,0,19.914,1.149,NACRE,SAFETY)
            text(g,-6.391,0,14.611,'CONTROL',.437,NACRE,1.89,4.218,1.082)
            t=line((-6.391,-1.811),(-6.391,1.811))
            checkers(g,t,13.246,14.084,.008,rows=2)
            if g.near:
                for y in BOTH:
                    g.box((-6.435,1.914*y,16.746),(.056,.067,7.107),STEEL)
                    g.box((-6.484,1.914*y,16.854),(.054,.039,6.833),CITRUS)
                    g.scuff(-6.429,1.569*y,17.219,.672,3.642,SAND,251+int(y),14)
    else:
        if g.mid:
            # One continuous external shaft covers the service duct joints.
            for s in BOTH:
                g.box((6.289,s*2.137,14.587),(.378,.347,12.188),SASH)

def cab_half(g,front):
    z=DECKS[5]
    top=TOWER_TOP
    g.part('glazing' if front else 'brow','wall')
    with g.frame(yaw=0 if front else 180):
        for s in BOTH:
            with mirror(g,s):
                n=7 if g.near else 5 if g.mid else 3
                curve_=circular(-2.992,2.067,3.187,pi,pi*.5,n)
                track=[] if front else [(-6.179,0,-1.,0.)]
                track+=curve_+[(0.,5.254,0.,1.)]
                ribbon(g,track,z-.019,z+.988,-.166,.027,HULL,solid=True,paint=SASH)
                panel(g,track,z+.893,z+1.106,.013,.141,OPTIC)
                panel(g,track,z+.887,z+1.106,-.119,-.031,SASH,True)
                ribbon(g,track,z+1.045,z+1.122,-.157,.19,NACRE,endcaps=False)
                # Full clear vision band from the console top to the visor.
                panel(g,track,z+2.617,top-.044,.476,.808,OPTIC)
                if g.mid:
                    panel(g,track,z+2.61,top-.014,.381,.713,NIMBUS,True)
                    panel(g,track,z+2.729,z+2.792,.524,.543,HORIZON)
                    ribbon(g,track,z+2.576,z+2.675,.321,.564,HULL)
                    ribbon(g,track,z+.666,z+.851,.014,.112,TANGERINE,endcaps=False)
                    edge(g,track,z+.129,z+.176,.033,PEBBLE)
                    if g.near:
                        panel(g,track,top-.363,top-.329,.744,.753,LAGOON)
                        edge(g,track,z+.613,z+.644,.037,NACRE)
                        for i,q in enumerate(joints(track,1.389,True)):
                            if not front and s<0 and i==0:
                                continue
                            p=station(q,z+.431,.036)
                            g.box(p,(.068,.068,.299),PEBBLE)
                if g.near:
                    collision_track(g,offset(track,.563),z+2.578,top,.229)
                pitch=1.521 if g.near else 3.09
                for i,p in enumerate(joints(track,pitch,True)):
                    if not front and s<0 and i==0:
                        continue
                    if not g.near and i%2 and i!=n:
                        continue
                    base,upper=station(p,z+1.073,.063),station(p,top,.771)
                    g.beam(base,upper,.114,.138,HULL)
                    if g.near:
                        g.beam(station(p,z+1.094,.147),station(p,top,.864),.071,.041,NACRE)
                        g.box(station(p,z+1.144,.088),(.197,.206,.081),TANGERINE)
                        g.solid(station(p,z+1.862,.283),(.147,.173,1.763))
                    elif not g.mid and i:
                        continue
                if front:
                    g.box((-6.15,1.81,z+.502),(.218,.529,1.022),HULL,solid=True)
                    g.beam((-6.15,1.563,z+1.007),(-6.957,1.563,top+.022),.168,.196,NACRE)
                    g.solid((-6.292,1.563,z+1.84),(.231,.188,1.831))
                    if g.near:
                        g.box((-6.302,1.795,z+.718),(.116,.337,.148),TANGERINE,.023)
        if front:
            g.box((-6.832,0,top-.534),(.313,4.173,1.102),SASH,.018,solid=True)
            if g.mid:
                signpost(g,(-7.031,0,top-.674),0,'TOWER  05','HIGHLINE CONTROL',HULL,3.669)
                strip(g,(-6.796,0,top-1.088),2.365,TUBE)
            if g.near:
                for s in BOTH:
                    g.box((-7.019,s*1.969,top-.581),(.081,.091,.756),CITRUS)
                # Wall clock, visible from the operators' seats.
                with g.frame((-6.653,0,top-.628),yaw=180):
                    for j in range(3):
                        y=(j-1)*1.092
                        g.cyl((0,y,0),(-.084,y,0),.318,INK,24)
                        disc(g,-.089,y,0,.273,NACRE,24)
                        for k in range(12):
                            c,t=cos(k*tau/12),sin(k*tau/12)
                            a=(y+.205*c,.205*t)
                            b=(y+.254*c,.254*t)
                            from operations import trace
                            trace(g,-.091,a,b,.018,INK)
                        trace(g,-.093,(y,0),(y+.136*cos(j*2.7),.136*sin(j*2.7)),.024,INK)
                        trace(g,-.094,(y,0),(y+.131,-.159),.016,OXIDE)
                        disc(g,-.095,y,0,.027,RED,9)
                        text(g,-.036,y,.434,('SOUTH','LOCAL','NORTH')[j],.092,NACRE,1.813,3.487)
        else:
            g.beam((-6.243,0,z+1.067),(-6.962,0,top),.236,.25,NACRE)
        if front:
            for t in BOTH:
                g.beam((0,t*5.313,z+1.074),(0,t*6.002,top),.151,.153,HULL)
                g.solid((0,t*5.556,z+1.794),(.142,.179,1.688))


def aerial(g,p,height,style=0):
    """Stepped aerials and a small crossbar with red marker lamps."""
    with g.frame(p):
        n=12 if g.near else 7
        cylinder(g,0,0,-.093,.218,.348,HULL,n,True)
        g.cyl((0,0,.155),(0,0,height-.069),.113,IVORY,n,r2=.041)
        cylinder(g,0,0,height-.091,height+.084,.084,RUBY,9)
        if not g.mid:
            return
        for j in range(3):
            z=.26+height*(.527+j*.133)
            cylinder(g,0,0,z,z+.147,.082,TANGERINE,8)
        if style:
            for j in range(3):
                z=height-.497-j*.336
                w=.617-j*.091
                g.box((0,0,z),(.089,2*w,.044),HULL)
                for s in BOTH:
                    g.box((0,s*w,z),(.176,.138,.136),PEBBLE,.024)
        elif g.near:
            for j in range(3):
                t=tau*j/3+.927
                g.cyl((0,0,height*.648),(.987*cos(t),.987*sin(t),-.032),.016,STEEL,6)
            g.box((0,0,height*.676),(.392,.081,.271),TANGERINE,.013)

def cap(g):
    g.part('cap','roof')
    z=TOWER_TOP
    # Bellied underside and a narrow checkered ring give the cab a distinct
    # outline against both sky and forest from offshore.
    hx,hy,r=8.008,7.018,4.307
    track=rounded_outline(-hx,hx,-hy,hy,r,10 if g.near else 6 if g.mid else 3)
    panel(g,track,z-.009,z+.241,-.69,0,NACRE)
    edge(g,track,z+.236,z+.778,0,HULL)
    checkers(g,track,z+.257,z+.771,.008,rows=1,pitch=.718 if g.mid else 1.316)
    if g.mid:
        ribbon(g,track,z+.761,z+.832,-.234,.053,SILICA)
        ribbon(g,track,z+.153,z+.243,-.233,.039,TANGERINE)
    for h,d,c,n in ((z,-.69,CHALK,NZ),(z+.778,0,DECK,Z)):
        pts=[station(p,h,d) for p in track[:-1]]
        g.poly(pts,c,n,[v[:2] for v in pts])
    # Support the full observation roof, with smaller outer corner boxes.
    volume(g,-hx,hx,-hy+r,hy-r,z,z+.778)
    for s in BOTH:
        for i in range(5):
            x=hx-r+r*sqrt(1-((i+.511)/5)**2)
            a,b=sorted((s*(hy-r+i*r/5),s*(hy-r+(i+1)*r/5)))
            volume(g,-x,x,a,b,z,z+.778)
    level=z+.778
    if g.near:
        ribbon(g,track,z-.031,z+.041,-1.521,-1.353,HULL)
        for i in range(16):
            with g.frame((0,0,z),yaw=i*22.5):
                g.box((3.503,0,-.049),(4.998,.116,.123),SILICA)
                if i%2:
                    strip(g,(4.309,0,-.094),.812,TUBE)
        cylinder(g,0,0,z-.161,z+.025,1.238,SASH,24)
        cylinder(g,0,0,z-.193,z-.149,1.031,STRIP,24)
        for p in joints(track,1.651,True):
            x,y,nx,ny=p
            a,b=(x-.141*nx,y-.141*ny,z+.827),(x-1.612*nx,y-1.612*ny,z+.776)
            g.beam(a,b,.061,.071,SILICA)
    # Rotor pedestal is flush at the documented mounting height.
    g.revolved((0,0,level-.013),(0,0,TOWER_BEACON),[(0,1.39),(.363,1.172),(.47,.661),
                 (.722,.488),(1,.472)],[SILICA,TANGERINE,IRON,HULL],24 if g.near else 12)
    volume(g,-.681,.681,-.681,.681,level,TOWER_BEACON)
    if g.mid:
        for i in range(3):
            annulus(g,0,0,level+.009,1.54+i*.308,1.647+i*.308,SAFETY if i==0 else NACRE,32)
        for s in BOTH:
            floor_legend(g,(-5.726*s,.121,level+.011),0 if s==1 else 180,'05',1.973,NACRE)
            g.box((0,s*6.345,level+.084),(.612,.453,.178),NIGHT,.031)
            cylinder(g,0,s*6.345,level+.171,level+.383,.126,RUBY,10 if g.near else 6)
    for x,y,h,style in ((2.942,-2.083,3.874,0),(4.812,-2.036,2.357,1),(3.266,2.711,2.047,0)):
        aerial(g,(x,y,level),h,style)
    if g.mid:
        for s in BOTH:
            y=s*3.976
            g.box((.342,y,level+.254),(2.921,1.172,.51),NACRE,.071,solid=True)
            g.box((.342,y,level+.519),(2.733,1.066,.084),HULL,.019)
            for x in (-.287,.968):
                cylinder(g,x,y,level+.539,level+.623,.472,MICA,16 if g.near else 8)
                if g.near:
                    for j in range(7):
                        dy=.112*(j-3)
                        w=sqrt(.196-dy*dy)
                        g.box((x,y+dy,level+.627),(2*w,.019,.016),STEEL)
                    g.loop((x,y,level+.634),Z,.426,.018,STEEL,18,4)
        if g.near:
            g.cable([(1.617,3.982,level+.18),(2.498,3.982,level+.18),
                     (2.742,3.713,level+.162),(2.749,1.355,level+.132),(1.932,.784,level+.079),
                     (1.411,.781,level+.064)],.062,HULL,7)

def tower(g):
    g.part('base','base')
    flight_deck(g,0)
    lobby_equipment(g)
    g.part('lower','roof')
    structure(g,0,2)
    g.spot((4.976,2.581,DECKS[1]+.017))
    g.spot((-.766,4.143,DECKS[2]+.017))
    g.part('upper','roof')
    structure(g,2,4)
    for k in (3,4):
        g.spot((4.983 if k==3 else -4.983,2.184,DECKS[k]+.017))
    g.part('cab','roof')
    structure(g,4,5)
    control_room(g,DECKS[5])
    cap(g)
    entry(g)
    for s in BOTH:lower_side(g,s)
    for s in BOTH:upper_side(g,s)
    cab_half(g,True)
    cab_half(g,False)
    assert [p.name for p in g.pieces]==[g.name+'_'+s for s in TOWER_PARTS]
