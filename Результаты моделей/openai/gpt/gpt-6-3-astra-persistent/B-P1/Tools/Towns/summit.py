"""APEX. Four rising observation landings wrap the monsoon instrument mast.

A circular weather gallery, a separate radar, and an independently supported
operations floor share this one concrete spine. Z in assembly-local metres.
"""
from barometer import *

GROUND=9.02
LOBBY=4.116
GC=3.538
T=.251
PIER=3.683
HUB=3.239
SLOT=(-7.543,-4.829,-HALF,HALF)
RING=11.382
ROUND=4.816
CROWN=18.65
LAB=8.517
LC=2.443
SILL=.862
SPAN=3.784
SOFFIT=CROWN+SPAN


def metal_band(g,rim,z0,z1,d,col,lip=.048,closed=True):
    ribbon(g,rim,z0,z1,d,d+lip,col,closed=g.near and closed)


def radial(g,rim,points,colours,soft=False):
    """Streaming profiles on a ruled compound curve, including mitred corners."""
    for u,((d0,z0),(d1,z1)) in enumerate(zip(points,points[1:])):
        dist=.0
        for p,q in zip(rim,rim[1:]):
            a,b,c,e=station(p,z0,d0),station(q,z0,d0),station(q,z1,d1),station(p,z1,d1)
            w=math.dist(a,b)
            if w<.0001:continue
            t=math.hypot(d1-d0,z1-z0)
            n,m=[unit((v[2]*(z1-z0),v[3]*(z1-z0),d0-d1)) for v in (p,q)]
            g.poly((a,b,c,e),colours[u],n,[(dist,0),(dist+w,0),(dist+w,t),(dist,t)],
                   (n,m,m,n),(.791,.803,1.022,1.031) if soft else None)
            dist+=w


def ground(g):
    g.part('base','base')
    rim=slab(g,11.347,10.698,3.713,FLOOR,1.448,PIAZZA,BLUFF,n=9,grid=1.114)
    supplies(g,'apex')
    if not g.mid:return
    ribbon(g,rim,.011,FLOOR-.019,-.006,.065,FAWN,closed=g.near)
    if not g.near:return
    for s in BOTH:
        g.face((.0,s*7.689,.173),(17.92,0,0),(0,.047,0),DUSK,Z)
        g.face((8.185*s,.0,.173),(.036,0,0),(0,15.31,0),TIDEWATER,Z)
        for i in range(-4,5):
            g.face((i*1.443,5.63*s,.173),(1.376,0,0),(0,.017,0),TUFF,Z)
            if s>0:g.face((i*1.443,.0,.172),(.011,0,0),(0,20.746,0),TUFF,Z)
    for i in range(-4,5):
        g.face((.0,i*1.493,.174),(22.152,0,0),(0,.013,0),TUFF,Z)
    mark_rose(g)
    for s in BOTH:
        with g.frame((GROUND*s,.0,.177),yaw=180 if s>0 else 0):
            for j in BOTH:
                g.face((-.146,j*1.273,.0),(3.732,0,0),(0,.094,0),GULF,Z)
                g.face((-.828,j*1.122,.0),(2.416,0,0),(0,.037,0),RIME,Z)
            with g.frame((-1.42,.0,.0),pitch=-90):
                text(g,0,0,0,'APEX  03',.292,MONSOON,1.702,3.531)
            for i in range(-4,5):
                g.face((-.475,i*.249,.0),(.716,0,0),(0,.172,0),GINGER,Z)
    with g.frame((-6.18,-2.618,FLOOR+.007),yaw=-90,pitch=-90):
        text(g,0.,0.,-.818,'MIRADOR',.306,MONSOON,1.862,3.761)
        for i in range(4):
            chevron(g,.0,.0,.0+i*.598,1.192,.458,SCAR if i==3 else TIDEWATER)


def chevron(g,x,y,z,w,h,m):
    for s in BOTH:
        g.ink(x,[(y,z+h*.5),(y+w*.5*s,z-h*.194),(y+w*.5*s,z-h*.5),(y,z+h*.201)],m)


def mark_rose(g):
    """An old survey rose under the square circulation ring."""
    annulus(g,.0,.0,.175,2.079,2.177,BAYOU,52)
    annulus(g,.0,.0,.176,1.692,1.733,SILVERY,52)
    annulus(g,.0,.0,.176,.401,.479,OXIDE,24)
    for i in range(32):
        with g.frame((0,0,.177),yaw=11.25*i):
            w=.061 if i%4==0 else .024
            g.face((1.853,0,0),(.184,0,0),(0,w,0),BAYOU,Z)
            if i%4:continue
            p,q=(.516,.0,.0),(1.628 if i%8==0 else 1.226,0.,.0)
            for s in BOTH:
                g.poly((p,q,(.716,s*.208,.0)),(SCAR if i==24 else MONSOON) if s==1 else SILVERY,Z)
    with g.frame((.0,.0,.178),pitch=-90):
        badge(g,.0,.0,.0,.642,MONSOON,SCAR)


def pier(g,k,z0,z1):
    """Fluted hurricane-proof piers with a bolted collar at each lift."""
    a=.722 if k==0 else .592
    r=.186
    for u,v in product(BOTH,repeat=2):
        x,y=u*PIER,v*PIER
        volume(g,x-a,x+a,y-a,y+a,z0,z1)
        if not g.mid:
            g.box((x,y,(z0+z1)*.5),(2*a,2*a,z1-z0),CHALKSTONE,skip=(Z,NZ))
            continue
        with g.frame((x,y,.0),yaw=90*(int(u*v>0)+2*int(v<0))):
            rim=rounded(g,-a,a,-a,a,z0+.005,z1-.003,r,CHALKSTONE,4)
            if k==0:
                metal_band(g,rim,z0-.006,1.05,-.008,BAY,.049)
                if g.near:
                    metal_band(g,rim,.998,1.092,-.018,SAFFRON,.062)
                    metal_band(g,rim,1.092,1.289,-.013,MONSOON,.044)
                    for rad in (0,-90):
                        with g.frame(yaw=rad):
                            livery(g,-a-.048,0.,.673,.929,.581,GULF,19)
                            for s in BOTH:
                                g.sign(-a-.003,.272*s,2.598,.048,2.443,TUFF)
            if g.near:
                for s in BOTH:
                    for side in (0,90):
                        with g.frame(yaw=side):
                            g.box((-a+.006,s*a*.397,(z1+max(z0,4.039))*.5),(.041,.107,z1-max(z0,4.039)-.184),TUFF,
                                  skip=(X,NZ,Z))
                metal_band(g,rim,z1-.214,z1-.071,-.011,FOG,.076)


def lobby_ceiling(g):
    """Open slot along the first flight. The return flight is above the roof."""
    # The northwest strip ends just shy of the landing for the first turn.
    def wing(x0,x1,y0,y1):
        p=((x0+x1)*.5,(y0+y1)*.5,LOBBY+.13)
        g.box(p,(x1-x0,y1-y0,.26),CHALKSTONE,grid=1.637,solid=True)
    wing(-9.183,9.183,-4.558,5.485)
    wing(-5.485,5.485,5.485,9.172)
    wing(-9.179,-4.894,-5.482,-4.558)
    wing(-5.485,-4.894,-9.173,-5.482)
    wing(-4.894,5.478,-9.173,-7.759)
    for s,u in product(BOTH,repeat=2):
        if s==1 and u==-1:continue
        cx,cy=5.485*s,5.485*u
        # The flank along X is always aligned with the return cap.
        arc=circular(0.,0.,3.693,.0,.5*pi,lod(g,8,4,2))
        pts=[(cx+p[0]*s,cy+p[1]*u,p[2]*s,p[3]*u) for p in arc]
        edge(g,pts,LOBBY,LOBBY+.26,.0,CHALKSTONE)
        for z,nrm in ((LOBBY,NZ),(LOBBY+.26,Z)):
            route=[(cx,cy,z)]+[station(p,z) for p in pts]
            g.poly(route,CHALKSTONE,nrm,[p[:2] for p in route])
        oriented(g,(cx+1.293*s,cy+1.293*u,LOBBY+.13),(2.586,2.586,.26))
    if not g.mid:return
    for s in BOTH:
        g.box((.0,PIER*s,3.973),(17.62,.421,.343),CIRRUS,grid=1.232)
        g.box((PIER*s,.0,3.956),(.546,17.625,.326),CHALKSTONE,grid=1.311)
    if g.near:
        for i in (-6.77,-2.119,2.119,6.77):
            for u in (-2.44,2.44):
                g.box((i,u,LOBBY-.079),(.208,1.609,.167),AERIE,.016)
                g.face((i,u,LOBBY-.164),(.103,0,0),(0,1.534,0),CLEAR,NZ)
        g.cyl((0.,0.,LOBBY+.064),(0.,0.,LOBBY-.253),1.187,MONSOON,24,r2=1.327)
        g.cyl((0.,0.,LOBBY-.25),(0.,0.,LOBBY-.366),1.18,TITANIUM,24)
        g.cyl((0.,0.,LOBBY-.364),(0.,0.,LOBBY-.38),.913,AURORA,24)
        g.loop((0.,0.,LOBBY-.332),Z,1.11,.072,CIRRUS,26,6)


def body(g,k,z0,z1):
    """Teal storm shutters and pale service bays between the concrete forks."""
    z0=max(z0,LOBBY+.263)
    x=HUB
    n=lod(g,6,3,1)
    rim=rounded_outline(-x,x,-x,x,1.319,n)
    edge(g,rim,z0,z1,0.,(RIME,MONSOON,FAWN)[k],fade=g.near)
    volume(g,-x,x,-x,x,z0,z1)
    if not g.mid:return
    if k==2:
        metal_band(g,rim,z1-.855,z1-.268,-.006,BAY,.166)
    metal_band(g,rim,z0+.079,z0+.257,-.006,TANGERINE,.113)
    for i in range(4):
        with g.frame(yaw=i*90):
            y=(i%2*2-1)
            mat=RIME if k==1 else MONSOON
            if k==1:
                g.box((-x-.049,0.,z1-1.833),(.148,3.469,2.716),BAY,.107)
                g.sign(-x-.129,.0,z1-1.384,2.898,1.417,INKBLUE)
                if g.near:
                    for j in range(7):
                        g.box((-x-.161,.0,z1-.824-j*.186),(.113,2.929,.083),RIME,skip=(X,))
            if k!=1:
                g.box((-x-.034,.0,z0+.949),(.13,3.291,1.188),INKBLUE,skip=(X,))
                if g.near:
                    for j in range(7):
                        with g.frame((-x-.125,0.,z0+.472+.145*j),pitch=-18):
                            g.box((0.,0.,0.),(.102,3.282,.069),GULF,skip=(X,Y,NY))
                    if k==2:
                        g.sign(-x-.004,0,z0+4.417,3.174,1.251,BAY)
                        text(g,-x-.011,0.,z0+4.417,'03',.915,PEARL,2.074,5.33,1.447)
            if not g.near:continue
            for s in BOTH:
                g.box((-x-.029,s*1.792,(z0+z1)*.5),(.083,.11,z1-z0-.119),ALABASTER)
                g.cyl((-.0-x-.027,s*2.381,z0-.026),(-.0-x-.027,s*2.381,z1-.03),.183,
                      OXIDE if s<0 else RIME,9,caps=False)
                g.cyl((-.0-x-.027,s*2.381,z1-.225),(-.0-x-.027,s*2.381,z1-.107),.211,TITANIUM,10)
                g.box((-x-.039,s*2.105,(z0+z1)*.5),(.088,.098,z1-z0-.232),TANGERINE)
            if k==1:
                with g.frame((-x-.129,.0,z1-2.32)):
                    g.sign(-.003,0.,.0,2.914,.091,INKBLUE)
                    for r in range(7):g.sign(-.006,-1.192+.396*r,.0,.259,.051,AURORA if r==i else FOG)


def spine(g,k):
    lo,hi=(FLOOR,7.12,11.76,18.212)[k:k+2]
    g.part(PARTS['apex'][k+1],'roof')
    if k==0:
        lobby_ceiling(g)
        ground_instruments(g)
        relay_roof(g)
    pier(g,k,lo,hi)
    body(g,k,lo,hi)
    if k==2:
        for i in range(4):
            with g.frame(yaw=90*i):
                for s in BOTH:
                    y=s*3.764
                    if i==0:continue
                    g.beam((-3.683,y,16.217 if i==3 else 14.116),(-9.222,y,17.947),.814,.674,FAWN,.096)
                    if g.mid:
                        g.beam((-3.713,y+.026,16.052 if i==3 else 13.745),(-9.541,y+.026,17.764),.367,.312,RIME)
                if g.mid:
                    for s in BOTH:
                        g.beam((-3.683,s*3.61,8.226),(-3.683,s*.139,11.61),.38,.387,FOG)
    with g.frame((0,0,FLOORS[k]),yaw=90*k):
        with g.frame((0,-LAND,0)):
            ascent(g,k)
            platform(g,k)


def gallery(g):
    g.part('gallery','roof')
    with g.frame((-LAND,0.,FLOORS[3]),yaw=270):
        ascent(g,3)
    rim=slab(g,RING,RING,ROUND,CROWN,.438,LINER,CHALKSTONE,CIRRUS,SLOT,n=10,grid=1.371)
    radial(g,rim,[(-2.082,17.119),(-1.839,17.231),(-.481,18.247)],
           [TIDEWATER,CHALKSTONE],True)
    if not g.mid:edge(g,rim,18.247,18.622,.029,TANGERINE)
    if g.mid:
        metal_band(g,rim,18.273,18.589,-.033,MONSOON,.068)
        if g.near:
            metal_band(g,rim,18.366,18.536,.027,TANGERINE,.048)
            metal_band(g,rim,18.143,18.238,-.057,FOG,.092)
            metal_band(g,offset(rim,-1.95),17.076,17.202,-.193,TIDEWATER,.157)
            for i in range(4):
                with g.frame(yaw=i*90):
                    for j in (-3,-2,-1,0,1,2,3):
                        g.beam((-9.31,1.742*j,17.139),(-10.992,1.742*j,18.316),.139,.137,CIRRUS)
        for i in range(4):
            with g.frame(yaw=i*90):
                g.box((-RING-.112,0.,18.385),(.232,6.942,.923),MONSOON,.122)
                autograph(g,-RING-.237,0.,18.424,.619,ALABASTER,SAFFRON)
                if g.near:
                    for s in BOTH:
                        g.sign(-RING-.236,s*2.551,18.383,1.338,.131,TANGERINE)
                        g.sign(-RING-.238,s*2.553,18.201,1.381,.022,PEARL)
    safety(g,offset(rim,-.172),CROWN,skirt=.313,lights=True)
    if g.near:
        for z,d,m in ((CROWN+.004,-.683,SAFFRON),(CROWN+.003,-.815,PEARL)):
            a=offset(rim,d)
            for p,q in zip(a,a[1:]):
                quad=(station(p,z),station(q,z),station(q,z,.05),station(p,z,.05))
                g.poly(quad,m,Z)
    a,b,c,d=SLOT
    for s in BOTH:
        x=a-.076 if s<0 else b+.076
        safety(g,line((x,c),(x,d)),CROWN,rail=GINGER)
    safety(g,line((a-.084,d+.079),(b+.081,d+.079)),CROWN,rail=GINGER)
    level_lab(g)


def level_lab(g):
    gallery_desk(g)


def cap(g):
    g.part('cap','roof')
    rim=slab(g,10.159,10.159,4.314,SOFFIT+.481,.481,TUFF,TIDEWATER,CIRRUS,n=9,grid=1.528)
    z=SOFFIT+.481
    if not g.mid:edge(g,rim,z-.213,z+.021,.056,TANGERINE)
    if g.mid:
        metal_band(g,rim,z-.438,z-.078,-.01,ALABASTER,.09)
        metal_band(g,rim,z-.154,z+.051,-.032,TANGERINE,.149)
    n=lod(g,44,21,10)
    g.cyl((0,0,z-.01),(0,0,23.467),7.546,FAWN,n,r2=5.311)
    cylinder(g,0,0,23.426,23.929,4.48,MONSOON,n)
    g.cyl((0,0,23.877),(0,0,24.544),4.328,ALABASTER,n,r2=3.768)
    cylinder(g,.0,.0,24.517,24.86,3.682,TITANIUM,n)
    volume(g,-5.814,5.814,-5.814,5.814,z,23.466)
    volume(g,-3.762,3.762,-3.762,3.762,23.464,24.86)
    if not g.mid:return
    cylinder(g,.0,.0,24.642,24.821,3.709,TANGERINE,n)
    if not g.near:return
    annulus(g,.0,.0,z+.003,8.572,8.862,ALABASTER,48)
    annulus(g,.0,.0,z+.004,7.981,8.126,SAFFRON,48)
    for i in range(16):
        with g.frame(yaw=360*i/16):
            g.beam((-3.694,0.,24.474),(-4.399,0.,23.917),.291,.164,TITANIUM)
            g.beam((-5.29,0.,23.469),(-7.661,0.,z),.144,.176,RIME)
            g.box((-4.445,.0,23.659),(.191,.717,.346),AERIE)
            for j in range(3):g.sign(-4.544,.0,23.761-j*.094,.594,.041,CARBON)
            if i%2==0:
                lamp_pole(g,(-9.457,.0,z),ALABASTER,OBSTRUCTION)


def porch(g,code,main):
    """The steel-lipped rain hood also carries the high-altitude station plate."""
    col=MONSOON if main else BAY
    if not g.mid:
        g.box((-.874,0.,3.637),(1.794,6.937,.468),col,skip=(X,))
        return
    outline=rounded(g,-2.132,.128,-3.508,3.508,3.184,3.696,.841,col,7)
    volume(g,-1.993,.0,-3.248,3.248,3.184,3.696)
    metal_band(g,outline,3.213,3.292,-.017,TANGERINE,.07)
    g.box((-2.01,.0,3.662),(.397,5.336,.845),col,.139)
    autograph(g,-2.214,.0,3.687,.673,PEARL,SAFFRON)
    if not g.near:return
    g.box((-1.764,0,3.201),(.168,5.312,.157),TITANIUM,skip=(Z,))
    g.face((-1.764,0,3.119),(.113,0,0),(0,5.128,0),STRIP,NZ)
    for s in BOTH:
        y=s*2.636
        g.beam((.016,y,2.638),(-1.651,y,3.201),.179,.197,MONSOON,.012)
        g.beam((-.019,y,2.919),(-.739,y,3.275),.071,.083,FOG)
        g.box((-.036,y,2.698),(.134,.273,.551),MONSOON,.025)
        g.box((-.014,y,3.869),(.263,.092,.387),RIME)
        g.box((-1.211,y,3.174),(1.731,.111,.149),RIME)
        for j in range(3):g.sign(-2.219,s*(2.227+j*.145),3.676,.066,.551,FOG)
    if main:
        g.box((-.059,2.652,1.666),(.114,1.212,1.491),TIDEWATER,.048)
        g.sign(-.119,2.652,1.646,1.111,1.368,MONSOON)
        badge(g,-.123,2.652,1.969,.559,PEARL,TANGERINE)
        text(g,-.127,2.652,1.472,'METEO',.161,PEARL,1.879,3.479)
        text(g,-.127,2.652,1.171,'OBS 03',.09,GULF,1.531,4.14)
        for s,k in product(BOTH,repeat=2):fastener(g,-.122,2.652+s*.478,1.638+k*.611,.019)
    else:
        text(g,-.006,2.336,1.647,code,.115,MONSOON,1.837,3.898)


def lower_walls(g):
    h=GROUND-GC
    for i,name in enumerate(PARTS['apex'][6:10]):
        g.part(name,'wall')
        angle=(0,180,90,270)[i]
        with g.frame(yaw=angle):
            if i<2:
                for s in BOTH:
                    corner(g,-h,GC,FLOOR,LOBBY,s,True,MONSOON if i else BAY)
            with g.frame((-GROUND,0,0)):
                center=(.0,.0,-2.191,2.191)[i]
                door=(center,3.256 if i<2 else 2.449,FLOOR,3.136 if i<2 else 3.053)
                if i<2:
                    windows=[(-3.679,2.759,1.12,2.777)]
                    if i==1:windows.append((3.761,2.14,1.213,2.883))
                else:windows=[(-center*.969,3.631,1.039,2.893)]
                main=MONSOON if i==1 else BAY
                render_wall(g,2*h,LOBBY,[door]+windows,T,CIRRUS,FAWN,(.953,main),ends=False)
                portal(g,door,T,main,'SALIDA')
                for win in windows:
                    glazing(g,win,T,AERIE,i==2,7 if i==2 else 0)
                if i<2:porch(g,'PATIO',i==0)
                if g.mid:
                    if i>=2:
                        g.box((-.264,center,3.589),(.653,5.051,.502),main,.052)
                        if g.near:
                            text(g,-.593,center,3.615,'OBSERVATORIO',.288,ALABASTER,1.862,3.93)
                    y=(4.47,-5.264,5.077,-5.109)[i]
                    if g.near:
                        downpipe(g,y,4.298,RIME)
                        livery(g,-.006,.0,3.956,9.999,.233,FAWN,16+i)
                        if not i:
                            g.box((-.143,3.857,1.838),(.259,.692,.861),FOG,.039)
                            g.sign(-.276,3.857,1.809,.589,.673,RIME)
                            g.sign(-.283,3.857,1.998,.416,.123,MONSOON)
                            text(g,-.288,3.857,1.998,'WX03',.063,PEARL,1.981,3.2)
                            for j in range(6):g.sign(-.288,3.857,1.822-j*.044,.352,.021,TITANIUM)
                            for j in BOTH:
                                g.cyl((-.124,3.857+j*.148,.191),(-.124,3.857+j*.148,1.512),.041,TITANIUM,7)


def gallery_walls(g):
    h=LAB-LC
    za,zb=CROWN,SOFFIT
    def straight(i):
        if i==0:
            doors=()
            windows=[(-3.486,4.016,za+SILL,zb-.592),(2.111,5.982,za+SILL,zb-.592)]
        elif i==1:
            doors=((.0,3.04,za,za+2.982),)
            windows=[(s*3.793,3.346,za+SILL,zb-.581) for s in BOTH]
        else:
            c=3.948 if i==2 else -3.948
            doors=((c,2.684,za,za+3.03),)
            windows=[(-.991*c,2.978,za+SILL,zb-.495),(.0,3.637,za+SILL,zb-.495)]
        render_wall(g,2*h,zb,[*doors,*windows],.18,ALABASTER,FAWN,
                    (za+.583,TIDEWATER),ends=False,low=za)
        for hole in doors:portal(g,hole,.18,MONSOON,'MIRADOR')
        for j,hole in enumerate(windows):glazing(g,hole,.18,BAY,i==0 and j==1)
        if g.mid:
            g.box((-.131,.0,zb-.164),(.461,2*h-.039,.221),MONSOON,skip=(X,))
            if g.near:
                g.sign(-.362,.0,zb-.149,2*h-.091,.072,SAFFRON)
                for s in BOTH:
                    g.box((-.068,s*(h-.189),(za+zb)*.5),(.146,.241,zb-za-.027),MONSOON,.016)
    for k,name in enumerate(PARTS['apex'][10:]):
        g.part(name,'wall')
        for i in ((k,) if k<2 else (2,3)):
            with g.frame(yaw=(0,180,90,270)[i]):
                if i<2:
                    for s in BOTH:corner(g,-h,LC,za,zb,s,i==0,MONSOON)
                with g.frame((-LAB,.0,.0)):straight(i)


def apex(g):
    ground(g)
    for k in range(3):spine(g,k)
    gallery(g)
    cap(g)
    lower_walls(g)
    gallery_walls(g)


def datum(g):
    """Octagonal viewing station around the drive column at the storm lab."""
    z=CROWN
    n=lod(g,32,14,7)
    cylinder(g,.0,.0,z-.011,SOFFIT+.007,1.148,TUFF,n,True,False)
    with g.frame((.0,.0,z)):
        for angle in (0.,45.):
            oriented(g,(0.,0.,.974),(3.076,3.076,1.948),angle)
        cylinder(g,0,0,.0,.323,1.701,OBSIDIAN,n)
        g.cyl((0.,0.,.31),(0.,0.,2.183),1.526,MONSOON,n,r2=1.332)
        cylinder(g,0,0,2.218,2.553,1.247,BAY,n)
        g.cyl((.0,.0,2.88),(.0,.0,SPAN+.01),1.172,RIME,n,r2=2.073)
        if not g.mid:return
        cylinder(g,0,0,.249,.335,1.736,TANGERINE,n)
        cylinder(g,0,0,2.076,2.226,1.514,ALABASTER,n)
        cylinder(g,0,0,2.199,2.248,1.546,STRIP,n)
        cylinder(g,0,0,2.779,2.877,1.249,INKBLUE,n)
        cylinder(g,0,0,SPAN-.183,SPAN-.011,2.173,MONSOON,n)
        if g.near:
            g.loop((0.,0.,SPAN-.193),Z,2.071,.063,AURORA,34,6)
            for i in range(24):
                with g.frame(yaw=15*i):
                    g.beam((-1.184,0.,2.811),(-1.994,0.,SPAN-.121),.112,.132,FOG)
                    g.box((-1.221,.0,2.553),(.103,.111,.561),INKBLUE,skip=(NZ,Z))
        for i in range(8):
            with g.frame(yaw=45*i):
                g.box((-1.427,.0,1.146),(.329,1.187,1.663+.007*(i%2)),AERIE if i%2 else FOG,.033)
                g.box((-1.543,.0,1.526),(.244,1.162,.913),MONSOON if i%2 else OBSIDIAN,.026)
                g.box((-1.605,.0,.973),(.428,1.114,.144),AMARANTH,.018)
                if not g.near:continue
                g.box((-1.662,.0,1.952),(.147,1.142,.091),TITANIUM,skip=(X,))
                g.sign(-1.594,.0,.624,1.041,.468,MONSOON)
                g.sign(-1.597,.0,.611,.881,.347,FOG)
                for j in range(5):g.sign(-1.6,.0,.491+.057*j,.809,.031,TITANIUM)
                if i%2:
                    for s in BOTH:
                        clock_face(g,-1.669,.246*s,1.581,.212,9.534*i+43*s,'H' if s>0 else 'N')
                    g.sign(-1.668,.0,1.239,.962,.122,INKBLUE)
                    for j in range(12):g.sign(-1.671,(j-5.5)*.069,1.239,.052,.066,GLINT if j<8 else FOG)
                elif i==0 or i==6:
                    storm_screen(g,-1.67,-.109,1.524,.721,5+i)
                    for j in range(8):
                        g.sign(-1.668,.369,1.829-j*.084,.206,.038,TELEMETRY if j<6 else RIME)
                else:
                    readout(g,-1.668,.0,1.538,.996,.639,i+1,i==2)
                with g.frame((-1.696,.0,1.049),pitch=-90):
                    strip_keys(g,.0,.0,.0,.812,.166,11+i)
        if not g.near:return
        for r,w,m,h in ((2.621,.382,TESSERA,.003),(2.581,.061,SAFFRON,.005),(3.086,.041,ALABASTER,.004)):
            annulus(g,.0,.0,h,r,r+w,m,47)
        for i in range(24):
            with g.frame(yaw=i*15):
                g.face((2.826,.0,.006),(.203,0,0),(0,.047,0),PEARL if i%3==0 else BAYOU,Z)
                if i%3==0:
                    g.face((4.589,.0,.005),(2.937,0,0),(0,.051,0),PIAZZA,Z)


def gallery_desk(g):
    datum(g)
    z=CROWN
    console(g,(7.162,4.478,z),0,3,3)
    console(g,(1.937,-7.324,z),-90,4,7)
    stool(g,(6.189,4.226,z),-34)
    stool(g,(2.374,-6.216,z),37)
    cabinet(g,(2.953,7.383,z),90,4,2,'RADAR')
    if not g.mid:return
    for i in range(4):
        with g.frame((0.,0.,z),yaw=90*i):
            g.box((-4.823,.0,SPAN-.129),(7.188,.347,.248),AERIE,skip=(Z,))
            if g.near:
                for s in BOTH:
                    roof_light(g,(-5.248,s*2.824,SPAN))
                    roof_light(g,(-3.037,s*1.164,SPAN))
                    g.cyl((-1.839,s*.281,SPAN-.114),(-8.426,s*.281,SPAN-.114),.064,TITANIUM,8,caps=False)
                for j in range(4):
                    g.box((-2.537-1.773*j,.0,SPAN-.183),(.064,.738,.084),MONSOON,skip=(Z,))
    if g.near:
        # Segmented resilient flooring, inset route marks back to the stairs.
        for j in range(-5,6):
            x=.422+1.482*j
            if abs(x)>2.98 and x>-4.7:
                g.face((x,.0,z+.0015),(.011,0,0),(0,14.365,0),DUSK,Z)
            if abs(x)>3.148:
                g.face((1.437,x,z+.002),(11.873,0,0),(0,.012,0),DUSK,Z)
        for x,y in ((1.821,-6.661),(7.163,4.053)):
            with g.frame((x,y,z+.004),yaw=0 if x>3 else 90):
                g.face((-.747,.0,.0),(1.796,0,0),(0,4.064,0),CARPET,Z,grid=.937)
                for s in BOTH:
                    g.face((-.75,1.937*s,.002),(1.741,0,0),(0,.041,0),RIME,Z)
        for k in range(3):
            with g.frame((-6.18,-5.271-.378*k,z+.007),yaw=90,pitch=-90):
                chevron(g,.0,.0,.0,1.137,.277,SAFFRON)


def ground_instruments(g):
    """Storm recorder arcade at the lower landing, decoding bench through the door."""
    z=FLOOR
    cabinet(g,(-.819,-3.873,z),-90,4,4,'CANAL')
    console(g,(-.843,3.877,z),90,3,2,'ground')
    stool(g,(-.466,2.754,z),63)
    cabinet(g,(7.671,-3.481,z),0,2,2,'LUZ')
    if not g.mid:return
    # Stub boards and cable ladders fastened under the entrance cross-beams.
    for s in BOTH:
        y=4.272 if s>0 else -3.847
        g.box((-.841,y,3.685),(3.661,.397,.287),BAY,skip=(Z,))
        if not g.near:continue
        for i in range(4):
            x=-1.118+.137*i
            g.cyl((x,y,1.982 if s<0 else 1.116),(x,y,3.722),.049,TANGERINE if i==0 else AERIE,7,caps=False)
        for j in range(2):
            z1=2.526+.687*j
            g.box((-.929,y,z1),(.669,.172,.074),FOG)
    if g.near:
        with g.frame((-.679,4.201,.0),yaw=90):
            g.box((.0,.0,2.727),(.198,3.723,.822),MONSOON,.025)
            text(g,-.103,.0,2.836,'TELEMETRIA',.218,ALABASTER,1.561,3.783)
            for i in range(15):
                g.sign(-.103,(i-7)*.213,2.555,.169,.04,TANGERINE if i<9 else GULF)
            g.box((-.056,.0,3.166),(.309,3.427,.063),FOG)
            g.face((-.162,.0,3.132),(.066,0,0),(0,3.198,0),STRIP,NZ)
        with g.frame((.0,-3.681,.0),yaw=-90):
            g.box((.0,.0,3.076),(.181,3.129,.577),MONSOON,.023)
            arrow(g,-.096,-1.043,3.078,-.608,.333,TANGERINE)
            text(g,-.097,.287,3.08,'MIRADOR',.223,ALABASTER,1.971,3.952)
        for y in (-7.79,7.79):
            side=y/abs(y)
            for i in range(4):
                x=-3.912+i*1.024
                g.face((x,y,.176),(.876,0.,0.),(0,.289,0),TIDEWATER,Z)
            g.face((-.764,y-.311*side,.177),(6.569,0.,0.),(0,.043,0.),TIDEWATER,Z)
        for x in (-5.069,5.069):
            for y in (-3.237,3.237):
                cylinder(g,x,y,LOBBY-.131,LOBBY+.003,.179,MONSOON,9)
                cylinder(g,x,y,LOBBY-.247,LOBBY-.116,.113,STRIP,9)


def relay_roof(g):
    """Raised service hatches and stranded power lines to the two down leads."""
    z=LOBBY+.26
    if not g.mid:return
    track=rounded_outline(-9.081,9.081,-9.081,9.081,3.546,lod(g,9,4,2))
    if g.near:
        # Keep the south-east corner free for the open stair turn.
        for i,(p,q) in enumerate(zip(track,track[1:])):
            if p[0]>4.9 and (p[1]<-5.0 or q[1]<-5.0):continue
            if p[1]<-5.0 and q[1]<-5.0 and p[0]>0:continue
            pinstripe(g,[p,q],z+.004,-.218,.142,FOG)
        for k in range(6):
            x=-8.621+.567*k
            g.face((x,.0,z+.003),(.019,0.,0.),(.0,9.134,.0),DUSK,Z)
        for s in BOTH:
            y=s*3.937
            for k in range(3):
                g.cyl((-3.489,y+s*k*.169,z+.106),(-7.614,y+s*k*.169,z+.106),.079,
                      RUSSET if k==1 else SILVERY,8)
            for x in (-7.503,-6.026,-4.593):
                g.box((x,y+s*.138,z+.089),(.087,.682,.213),AERIE,skip=(NZ,))
                g.box((x,y+s*.138,z+.21),(.13,.694,.057),TITANIUM,skip=(NZ,))
    for x,y,a in ((-6.113,2.411,-90),(2.36,6.682,0)):
        with g.frame((x,y,z),yaw=a):
            g.box((.0,.0,.341),(1.38,2.253,.667),AERIE,.052,solid=True,skip=(NZ,))
            g.box((0.,0.,.685),(1.446,2.314,.126),RIME,.026,skip=(NZ,))
            if not g.near:continue
            for s in BOTH:
                with g.frame((0.,s*.527,.0)):
                    cylinder(g,0,0,.732,.796,.47,MONSOON,15)
                    cylinder(g,0,0,.784,.813,.4,OBSIDIAN,14)
                    for k in range(4):
                        g.loop((.0,.0,.824),Z,.122+.086*k,.014,FOG,13,4)
                    for k in range(4):
                        u=.191*k-.287
                        g.face((u,0.,.841),(.029,0,0),(0,1.661*sqrt(.41**2-u**2),0),SILVERY,Z)
                for k in range(6):
                    g.sign(-.696,s*.532,.187+k*.068,.937,.04,MONSOON)
            g.sign(-.699,0.,.437,.152,.168,SAFFRON)
            g.chevrons(-.701,0.,.437,.131,.119,INKBLUE,SAFFRON,4)
