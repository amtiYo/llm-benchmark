"""Centro de Avisos. Storm warning hall below the curved weather canopy.

The reporting floor spans both return terraces. Each outside flight carries
its own curved head platform, emergency lamps, braces and approach marks.
"""
from barometer import *

HALF_X=8.791
HALF_Y=8.971
SKIN=.254
CEILING=4.359
STOREY=4.79
H_X=9.734
H_Y=9.762
BEAD=1.321
X_IN=-6.612
X_OUT=3.174
SOUTH=-6.641
NORTH=6.641
BAY_X=(X_OUT+X_IN)*.5
BAY_W=X_OUT-X_IN
TERRACE_X=8.353
LAND_END=12.821
SHIFT=1.513
WAVE_EDGE=7.691
WAVE_CENTER=8.726
WAVE_RISE=2.584
WAVE_T=.384
WEATHERED=plaster('deb166')
TUNA=aged('244052')
STUDIO=aged('457287')
SQUALL=aged('5d929a')
DUNES=plaster('d3b07b')
OCHRE=aged('e6a544')
TELEGRAM=Mat('efdfb9',.791,.034,.0,3,.534)
OIL=Mat('233b41',.539,.243,.0,5)


def pedestal(g):
    g.part('base','base')
    rim=slab(g,10.266,15.137,3.349,FLOOR,1.411,PIAZZA,BLUFF,n=8,grid=1.385)
    supplies(g,'forecast')
    if not g.mid:return
    edge(g,rim,.026,.148,.014,FOG)
    if not g.near:return
    for s in BOTH:
        with g.frame((0.,0.,.177),yaw=180 if s>0 else 0):
            for i in BOTH:
                g.face((-5.468,1.382*i,.0),(9.071,0.,0.),(.0,.043,0.),STUDIO,Z)
                g.face((-7.911,1.543*i,.0),(4.247,0.,0.),(.0,.091,0.),DUNES,Z)
            with g.frame((-9.581,.0,.0),pitch=-90):
                text(g,0.,0.,0.,'INFORMES' if s<0 else 'SALIDA',.287,TUNA,1.983,3.816)
        for x in (-6.18,SHIFT):
            for i in BOTH:
                g.face((x+i*.894,s*8.435,.178),(.059,0.,0.),(.0,12.31,0.),TUNA,Z)
        for i in range(-4,5):
            g.face((i*1.989,s*9.728,.174),(1.878,0.,0.),(.0,.023,0.),DUSK,Z)
    for i in range(-5,6):
        x=i*1.813
        g.face((x,.0,.172),(.017,0.,0.),(0.,25.233 if abs(i)==5 else 28.633,0.),TUFF,Z)
    for i in range(-7,8):
        y=i*1.767
        g.face((.0,y,.173),(19.877,0.,0.),(0.,.017,0.),TUFF,Z)
    with g.frame((-2.534,.0,.176),pitch=-90):
        badge(g,.0,.0,.0,1.719,TUNA,SCAR)


def ribs(g):
    """Four storm columns, with a continuous slab over a column-free crossing."""
    for x,y in product((-3.369,3.369),(-4.11,4.11)):
        n=lod(g,14,7,5)
        cylinder(g,x,y,FLOOR-.019,CEILING+.119,.481,CIRRUS,n,True,False)
        if not g.mid:continue
        cylinder(g,x,y,FLOOR-.021,1.217,.492,STUDIO,n)
        g.cyl((x,y,3.37),(x,y,CEILING+.13),.484,FAWN,n,r2=.89)
        if g.near:
            for z,h,m in ((.215,.14,TUNA),(1.014,.098,OCHRE),(3.494,.136,AERIE)):
                cylinder(g,x,y,z,z+h,.532 if z<2. else .612,m,n)
    if not g.mid:return
    for s in BOTH:
        g.box((.0,s*4.11,4.188),(17.471,.393,.384),CIRRUS,skip=(Z,))
        g.box((3.369*s,.0,4.179),(.478,17.832,.422),CHALKSTONE,skip=(Z,))
        if g.near:
            for v in BOTH:
                roof_light(g,(s*5.156,v*2.293,CEILING))
                roof_light(g,(s*5.156,v*6.376,CEILING))
                roof_light(g,(s*2.12,v*2.223,CEILING))
                g.cyl((s*3.682,.0,4.208),(s*3.682,v*8.757,4.208),.064,SILVERY,8,caps=False)
    if g.near:
        g.box((.0,.0,CEILING-.115),(16.76,.613,.266),FOG,skip=(Z,))
        for i in range(5):g.box(((i-2)*3.187,.0,CEILING-.267),(2.212,.159,.079),CLEAR,skip=(Z,))


def terrace(g):
    g.part('deck','roof')
    rim=slab(g,H_X,H_Y,BEAD,STOREY,STOREY-CEILING,TESSERA,TUNA,CIRRUS,n=6,grid=1.267)
    if g.mid:
        ribbon(g,rim,CEILING+.089,STOREY-.064,-.011,.066,RIME,closed=g.near)
        if g.near:
            ribbon(g,rim,CEILING+.123,CEILING+.241,.052,.09,OCHRE,closed=False)
            pinstripe(g,rim,STOREY+.005,-.649,.047,PEARL)
            pinstripe(g,rim,STOREY+.004,-.55,.069,OCHRE)
    for s in BOTH:
        # Keep a generous, uninterrupted walkway between both flight landings.
        if s<0:
            rail=[(HALF,H_Y,.0,1.),*circular(-H_X+BEAD,H_Y-BEAD,BEAD,.5*pi,pi,lod(g,5,3,2)),
                  *circular(-H_X+BEAD,BEAD-H_Y,BEAD,pi,1.5*pi,lod(g,5,3,2)),(HALF,-H_Y,.0,-1.)]
        else:
            rail=[(TERRACE_X,-H_Y,.0,-1.),*circular(H_X-BEAD,BEAD-H_Y,BEAD,-.5*pi,.0,lod(g,5,3,2)),
                  *circular(H_X-BEAD,H_Y-BEAD,BEAD,.0,.5*pi,lod(g,5,3,2)),(TERRACE_X,H_Y,.0,1.)]
        safety(g,offset(rail,-.121),STOREY,skirt=.247,rail=OCHRE,foot=TUNA,pitch=1.617,lights=True)
    if g.near:
        for i in range(-5,6):
            y=i*1.518
            g.face((.0,y,STOREY+.002),(18.042,0.,0.),(0.,.012,0.),BAYOU,Z)
        for i in range(-5,6):
            x=i*1.589
            g.face((x,.0,STOREY+.003),(.011,0.,0.),(0.,18.092,0.),BAYOU,Z)
        for s in BOTH:
            x=LAND+1.328*s
            g.face((x,.0,STOREY+.004),(.062,0.,0.),(0.,17.816,0.),PEARL,Z)
            for i in range(6):
                g.face((x+s*.141,2.573*(i-2.5),STOREY+.005),(.09,0.,0.),(0.,.861,0.),GINGER,Z)
    ribs(g)
    charting_room(g)


def outside_flight(g,s):
    g.part('west' if s<0 else 'east','roof')
    with mirror(g,s):
        with g.frame((0.,WING,FLOOR)):ascent(g,4 if s<0 else 5)
        x0,x1,y0,y1=HALF,TERRACE_X,H_Y,LAND_END
        r=(x1-x0)*.5
        a=(x0+x1)*.5
        z=STOREY
        arc=circular(a,y1,r,.0,pi,lod(g,14,7,3))
        rim=[(x1,y0,1.,.0),*arc,(x0,y0,-1.,.0)]
        edge(g,rim,CEILING,z,.0,TUNA)
        g.face((a,y0+.003,(z+CEILING)*.5),(2*r,0.,0.),(0.,0.,z-CEILING),TUFF,NY)
        for h,m,n in ((z,TESSERA,Z),(CEILING,CHALKSTONE,NZ)):
            g.face((a,.5*(y0+y1),h),(2*r,.0,.0),(.0,y1-y0,.0),m,n,grid=1.189)
            pts=[station(p,h) for p in arc]
            g.poly(pts,m,n,uv=[p[:2] for p in pts])
        volume(g,x0,x1,y0,y1,CEILING,z)
        for j in range(3):
            u,v=j*pi/6.,(j+1)*pi/6.
            dx=cos(.5*(u+v))*r
            volume(g,a-dx,a+dx,y1+r*sin(u),y1+r*sin(v),CEILING,z)
        if g.mid:
            ribbon(g,rim,CEILING+.09,z-.066,-.004,.064,RIME,closed=g.near)
            if g.near:ribbon(g,rim,CEILING+.123,CEILING+.241,.055,.092,OCHRE,closed=False)
        rail=[(x1,y0,1.,.0),*arc[:-1]]
        safety(g,offset(rail,-.124),z,rail=OCHRE,foot=TUNA,lights=True)
        for j in BOTH:
            x=a+j*1.583
            g.beam((x,y1-.246,CEILING+.098),(a+j*.691,WING,FLOOR),.344,.498,STUDIO,.037)
            g.beam((x,y0+.172,CEILING+.081),(a+j*.691,WING,FLOOR),.337,.383,FAWN,.035)
            volume(g,a+j*.691-.223,a+j*.691+.223,WING-.417,WING+.417,FLOOR,2.336)
            g.box((a+j*.691,WING,.533),(.639,.853,.798),TUFF,.037,skip=(NZ,))
        if g.mid:
            g.box((a,WING,4.174),(3.541,.426,.427),FOG,skip=(Z,))
            lamp_pole(g,(a,y1+r-.151,z),STUDIO)
        if g.near:
            for j in BOTH:
                g.face((a+j*1.477,WING,STOREY+.004),(.041,.0,.0),(.0,3.17,.0),GINGER,Z)
            annulus(g,a,13.114,z+.003,.863,.921,PEARL,24)
            # Symmetric emblems echo the compass pads at the top of each rise.
            with g.frame((a,13.114,z+.005),pitch=-90):
                badge(g,.0,.0,.0,1.219,TUNA,OCHRE)
    if g.near:
        with g.frame((-6.18,WING*s,.176),pitch=-90):
            text(g,.0,.0,.0,'AVISOS',.299,TUNA,2.041,3.771)
            for i in range(3):
                with g.frame((0.,0.,.531+i*.286),roll=90):
                    arrow(g,.0,.0,.0,.231,.963,STUDIO if i<2 else OCHRE)


def wave(y):
    f=abs(y)/WAVE_EDGE
    u=(sqrt(f*f+.071)-sqrt(.071))/(sqrt(1.071)-sqrt(.071))
    return WAVE_CENTER+WAVE_RISE*u**1.15


def ribs_y(g):
    n=lod(g,11,6,3)
    return [-WAVE_EDGE]+[NORTH*j/n for j in range(-n,n+1)]+[WAVE_EDGE]


def cover(g):
    """Double-skin butterfly roof and upward flared rain rails."""
    g.part('cap','roof')
    shortwave(g)
    x0,x1=-8.396,4.724
    ys=ribs_y(g)
    for i,(a,b) in enumerate(zip(ys,ys[1:])):
        p,q=wave(a),wave(b)
        for side in BOTH:
            x=x0 if side<0 else x1
            g.poly(((x,a,p),(x,b,q),(x,b,q+WAVE_T),(x,a,p+WAVE_T)),CIRRUS,mul(X,side))
            if g.mid:
                u=x+.013*side
                g.poly(((u,a,p+.123),(u,b,q+.123),(u,b,q+.327),(u,a,p+.327)),OCHRE,mul(X,side))
                if g.near:
                    x2=x+.027*side
                    g.poly(((x2,a,p+.09),(x2,b,q+.09),(x2,b,q+.119),(x2,a,p+.119)),TUNA,mul(X,side))
        g.face(((x0+x1)*.5,(a+b)*.5,(p+q)*.5+WAVE_T),(x1-x0,0.,0.),(.0,b-a,q-p),
               RIME.vary(i,.048),Z,grid=2.217)
        g.face(((x0+x1)*.5,(a+b)*.5,(p+q)*.5),(x1-x0,0.,0.),(.0,b-a,q-p),CIRRUS,NZ,grid=1.881)
        if g.near:
            for j in range(5):
                x=x0+.631+j*2.941
                for d,h,dz,m in ((.172,-.071,.124,FOG),(.066,WAVE_T+.046,.072,SILVERY)):
                    g.face((x,(a+b)*.5,(p+q)*.5+h),(d,0.,0.),(.0,b-a,q-p),m,Z if m==SILVERY else NZ)
                    for s in BOTH:
                        u=x+d*.5*s
                        g.face((u,(a+b)*.5,(p+q)*.5+h-.5*dz if m==SILVERY else (p+q)*.5+h+.5*dz),
                               (0.,0.,dz),(.0,b-a,q-p),m.tint(.881),mul(X,s))
    for s in BOTH:
        y=s*WAVE_EDGE
        t=wave(y)
        g.face(((x0+x1)*.5,y,t+WAVE_T*.5),(x1-x0,.0,.0),(.0,.0,WAVE_T),TUNA,mul(Y,s))
        if g.near:
            # Consistent 21.5 cm height differential for parachute landings.
            old=.0
            for i in range(12):
                h=(i+1)/12.
                hi=(sqrt(1.071)-sqrt(.071))*h**(1/1.15)+sqrt(.071)
                stop=WAVE_EDGE*sqrt(max(.0,hi**2-.071))*s
                top=WAVE_CENTER+WAVE_RISE*(i+.5)/12.
                volume(g,x0,x1,min(old,stop),max(old,stop),top,top+WAVE_T)
                old=stop
        if not g.mid:continue
        g.box(((x0+x1)*.5,y,t+.216),(x1-x0+.187,.192,.299),TUNA,.041)
        g.box(((x0+x1)*.5,y,t+.353),(x1-x0+.211,.213,.113),OCHRE)
        for x in (-7.523,3.911):lamp_pole(g,(x,y-.619*s,t-.176),STUDIO,OBSTRUCTION)
        if g.near:
            for j in range(13):
                x=x0+.471+(x1-x0-.942)*j/12.
                g.beam((x,s*(WAVE_EDGE-.066),t+.127),(x,s*(WAVE_EDGE-.273),t-.234),.088,.132,SILVERY)
    if not g.mid:return
    g.box((-1.781,.0,WAVE_CENTER+WAVE_T+.067),(13.429,.772,.167),TUNA,skip=(NZ,))
    if g.near:
        for s in BOTH:
            y=s*.373
            g.box((-1.781,y,WAVE_CENTER+WAVE_T+.139),(13.472,.083,.167),SQUALL,skip=(NZ,))
            for i in range(4):
                x=-5.427+2.486*i
                with g.frame((x,s*3.71,wave(3.71)-.477),roll=s*19.751):
                    roof_light(g,(0.,0.,0.))
                for u in BOTH:
                    g.cyl((x,s*3.71+u*.739,wave(s*3.71+u*.739)+.022),
                          (x,s*3.71+u*.739,wave(3.71)-.554+u*s*.268),.022,SILVERY,6,caps=False)
        for i in range(29):
            x=-8.211+.461*i
            g.box((x,.0,WAVE_CENTER+WAVE_T+.168),(.079,.775,.046),RIME,skip=(NZ,))


def eyebrow(g,t):
    """The high transom runs into one continuous curved lintel."""
    ys=ribs_y(g)[1:-1]
    lo=8.191
    for i,(a,b) in enumerate(zip(ys,ys[1:])):
        za,zb=wave(a),wave(b)
        p,q=(.0 if not g.mid else .059,.169)
        for x,n,m in ((p,NX,GLAZED if i%3 else OPAL),(q,X,LACUNA)):
            g.poly(((x,a,lo),(x,b,lo),(x,b,zb),(x,a,za)),m,n,
                   uv=[(a,lo),(b,lo),(b,zb),(a,za)],tints=(.586,.622,1.083,1.114))
        if g.mid:
            for d,material,n in ((-.149,STUDIO,NX),(.181,SQUALL,X)):
                g.poly(((d,a,za-.16),(d,b,zb-.16),(d,b,zb+.026),(d,a,za+.026)),material,n)
            g.poly(((-.149,a,za-.16),(-.149,b,zb-.16),(.181,b,zb-.16),(.181,a,za-.16)),TUNA,NZ)
            volume(g,.0,t,a,b,lo,.5*(za+zb))
        if g.near and i>0:
            g.box((.063,a,(lo+za)*.5),(.317,.063,za-lo+.026),RIME,skip=(NZ,Z))
    if g.mid:
        g.box((.027,.0,lo+.048),(.51,2*NORTH,.164),TUNA,skip=(Y,NY))


def skywalls(g):
    t=.221
    for s,name in zip(BOTH,('plot','signals')):
        g.part(name,'wall')
        front=s<0
        with g.frame((X_IN if front else X_OUT,.0,.0),yaw=0 if front else 180):
            windows=[(j*4.417,3.391,5.641,7.77) for j in BOTH]
            gates=[] if front else [(.0,3.621,STOREY,7.684)]
            render_wall(g,2*NORTH,8.191,windows+gates,t,WEATHERED,CIRRUS,(5.503,TUNA),low=STOREY)
            for win in windows:glazing(g,win,t,STUDIO,False)
            for door in gates:portal(g,door,t,STUDIO,'TERRAZA')
            eyebrow(g,t)
            if front:
                g.box((-.078,.0,6.432),(.198,4.733,3.041),STUDIO,.147,skip=(X,))
                if g.mid:
                    badge(g,-.181,.0,6.893,1.621,PEARL,OCHRE)
                    text(g,-.183,0.,5.607,'METEO',.471,ALABASTER,2.127,5.198,1.186)
                    if g.near:
                        for k in BOTH:
                            g.sign(-.181,2.176*k,6.411,.033,2.867,OCHRE)
                        for j in range(21):
                            with g.frame((-.201,.0,6.934),roll=150.+j*12.):
                                g.sign(.0,1.299,.0,.216 if j%5==0 else .109,.019,PEARL)
                command_display(g,t)
            elif g.near:
                for j in BOTH:
                    g.box((-.134,j*2.291,6.429),(.319,.221,3.163),TUNA,skip=(X,))
                    g.sign(-.296,j*2.291,6.831,.091,1.793,STRIP)
    g.part('outlook','wall')
    w=BAY_W-2*t
    for s in BOTH:
        with g.frame((BAY_X,NORTH*s,.0),yaw=-90*s):
            y=(SHIFT-BAY_X)*s
            door=(y,2.263,STOREY,7.71)
            win=((-3.219-BAY_X)*s,4.808,5.647,8.023)
            render_wall(g,w,wave(NORTH),[door,win],t,CIRRUS,CHALKSTONE,(5.29,STUDIO),low=STOREY,ends=False)
            portal(g,door,t,STUDIO,'SALIDA')
            glazing(g,win,t,TUNA)
            if not g.mid:continue
            g.box((-.072,.0,8.361),(.284,w-.037,.583),STUDIO,skip=(X,))
            g.box((-.031,.0,9.259),(.131,w-.328,1.048),LACUNA,skip=(X,))
            if g.near:
                text(g,-.218,.0,8.376,'METEOROLOGIA',.29,PEARL,1.741,4.632)
                for i in range(7):
                    v=(i-3)*w/7.6
                    g.box((-.158,v,9.264),(.132,.082,1.243),RIME)
                for j in range(4):
                    with g.frame((-.259,.0,8.931+j*.254),pitch=-31):
                        g.box((0.,0.,0.),(.391,w+.143,.061),TUNA,skip=(X,))
                g.box((t+.027,.0,8.821),(.123,w-.012,.197),SQUALL)
                for u in BOTH:
                    g.box((t+.026,u*3.051,9.292),(.111,2.187,.468),STUDIO,skip=(NX,))
                    with g.frame((t+.091,u*3.051,9.295),yaw=180):
                        text(g,.0,.0,.0,'AVISOS',.198,PEARL,1.889,4.771)


def marque(g,front):
    if not g.mid:
        g.box((-.681,.0,3.778),(1.392,8.183,.556),TUNA,skip=(X,))
        return
    rim=rounded(g,-1.617,.168,-4.213,4.213,3.483,4.145,.662,TUNA,6)
    ribbon(g,rim,3.524,3.613,-.046,.043,OCHRE,closed=g.near)
    if front:
        text(g,-1.62,0.,3.876,'CENTRO DE AVISOS',.35,PEARL,2.13,4.968,1.083)
    else:
        text(g,-1.62,0.,3.876,'APEX',.368,PEARL,2.36,5.127,1.309)
    if not g.near:return
    g.box((-.99,.0,3.472),(.131,6.336,.099),TITANIUM,skip=(Z,))
    g.face((-.99,.0,3.419),(.066,0.,0.),(0,5.989,0.),STRIP,NZ)
    for s in BOTH:
        y=s*2.287
        g.box((-.094,y,1.863),(.292,.231,3.441),SQUALL,.034)
        g.beam((-.139,y,2.187),(-1.438,y,3.547),.157,.217,TUNA)
        g.box((-.228,y,1.538),(.187,.252,.836),TUNA,.022)
        g.sign(-.324,y,1.538,.108,.722,AURORA)
        for k in range(3):g.sign(-1.621,(2.988+.133*k)*s,3.877,.058,.332,STUDIO)


def walls(g):
    for i,name in enumerate(PARTS['forecast'][5:9]):
        g.part(name,'wall')
        if i<2:
            windows=[(s*5.752,4.237,1.076,3.041) for s in BOTH]
            doors=[(.0,3.904,FLOOR,3.137)]
            w=2*HALF_Y
            x=-HALF_X
        else:
            s=-1 if i==2 else 1
            windows=[(-2.528*s,3.904,1.293,3.114),(5.566*s,4.642,1.084,3.044)]
            doors=[(-LAND*s,2.611,FLOOR,3.047),(SHIFT*s,2.439,FLOOR,3.041)]
            w=2*(HALF_X-SKIN)
            x=-HALF_Y
        with g.frame(yaw=(0.,180.,90.,270.)[i]):
            with g.frame((x,.0,.0)):
                render_wall(g,w,CEILING,windows+doors,SKIN,CIRRUS,CHALKSTONE,(1.049,STUDIO),ends=i<2)
                for u,win in enumerate(windows):
                    glazing(g,win,SKIN,TUNA,screen=(i==1 and u==0),slats=9 if i==1 and u==0 else 0)
                for u,door in enumerate(doors):portal(g,door,SKIN,STUDIO,'SALIDA',safety=i>=2)
                if i<2:marque(g,i==0)
                if not g.mid:continue
                if i<2:
                    for side in BOTH:
                        v=side*8.331
                        g.box((-.121,v,2.259),(.388,.537,4.211),STUDIO,.066)
                        if g.near:
                            g.box((-.29,v,1.221),(.152,.299,1.997),TUNA,.043)
                            g.sign(-.369,v,1.473,.151,1.178,OCHRE)
                            downpipe(g,v+.429*side,4.314,SILVERY)
                            livery(g,-.013,5.874*side,.828,3.919,.328,STUDIO,9+i*2+side)
                            for j in range(5):
                                v1=side*(4.344+.732*j)
                                with g.frame((-.184,v1,3.785),yaw=41):
                                    g.box((.0,.0,.0),(.516,.112,.966),OCHRE if j%3==1 else TUNA)
                if i>=2:
                    g.box((-.107,.0,3.813),(.283,w-.127,.641),STUDIO,skip=(X,))
                    if g.near:
                        for u,door in enumerate(doors):
                            text(g,-.251,door[0],3.848,'AVISOS' if not u else 'PATIO',.274,PEARL,2.014,4.714)
                        for j in range(4):g.sign(-.25,4.682*s,3.658+j*.096,2.342-j*.151,.039,OCHRE)


def forecast(g):
    pedestal(g)
    reports(g)
    terrace(g)
    for s in BOTH:outside_flight(g,s)
    cover(g)
    walls(g)
    skywalls(g)


def isobars(g,x,y,z,r,seed=1):
    """Continuous bands on a rotating synoptic chart, sampled radially."""
    for k,col in enumerate((TELEMETRY,INDICATOR,GLINT,STRIP)):
        old=None
        n=37-k*5
        for j in range(n+1):
            t=tau*j/n
            d=(.982-.218*k)*(.913+.113*sin(t*3+seed+k*.156)+.052*cos(7*t+seed)-.038*sin(t+k))
            points=[(y+r*((d+w)*cos(t)-.034*k),z+r*((d+w)*sin(t)+.031*k)) for w in (.0,.018)]
            if old:g.ink(x,old+list(reversed(points)),col)
            old=points
    eye=(y-r*.106,z+r*.08)
    disc(g,x-.002,*eye,r*.111,ALERT,16)
    disc(g,x-.005,*eye,r*.086,PORTHOLE,13)
    for k in range(3):
        old=None
        for j in range(18):
            t=j/17
            a=t*tau*.383+k*tau/3.+.16
            u=r*(.107+.513*t)
            width=.078*r*(1.-t*.949)
            points=[(eye[0]+(u+d)*cos(a),eye[1]+(u+d)*sin(a)) for d in (.0,width)]
            if old:g.ink(x-.008,old+list(reversed(points)),STRIP)
            old=points


def pressure_board(g,x,y,z,patch):
    """Never assume an island outline. Plot the approach to a virtual station."""
    g.sign(x,y,z,3.376,2.38,PORTHOLE)
    if not g.near:return
    with g.frame((x,y,z)):
        dim=STUDIO.glow(.149)
        for i in range(-8,9):
            g.sign(-.002,i*.18,.0,.004,2.284,dim)
        for i in range(-5,6):
            g.sign(-.004,.0,i*.18,3.271,.004,dim)
        for i in range(29):
            for s in BOTH:
                g.sign(-.007,(i-14)*.113,1.121*s,.008,.088 if i%4==0 else .039,TELEMETRY)
        isobars(g,-.008,-.287,.0,.844,5+patch)
        # Forecast fixes lead along the flank of the cyclone.
        def center(u):
            return -1.418+2.617*u,.593-1.621*u+.113*u*u+.184*sin(9.*u)
        for k in range(15):
            trace(g,-.019,center(k/15.),center((k+.48)/15.),.014,PEARL)
        for j in range(6):
            a,b=center(j/5.)
            disc(g,-.022,a,b,.027,PEARL,7)
        g.sign(-.011,1.131,.483,.851,.957,OIL)
        g.sign(-.013,1.131,.856,.802,.137,RUSSET)
        text(g,-.015,1.131,.851,'AVISO',.091,ALABASTER,1.938,5.344)
        text(g,-.015,1.131,.559,'983',.207,INDICATOR,1.852,4.573)
        text(g,-.015,1.131,.326,'HPA',.082,TELEMETRY,1.746,5.742)
        for i in range(6):g.sign(-.014,.811+i*.123,.124,.086,.051,ALERT if i<4 else STUDIO)
        text(g,-.019,-.914,-.913,'T + 24',.082,TELEMETRY,1.983,4.715)


def charting_room(g):
    """Dark brass plotting table with a replaceable plan chest in its plinth."""
    z=STOREY
    with g.frame((-1.889,0.,z)):
        volume(g,-1.579,1.579,-2.083,2.083,.0,1.039)
        rounded(g,-1.277,1.277,-1.834,1.834,.0,.267,.274,TUNA,5)
        rounded(g,-1.206,1.206,-1.831,1.831,.228,.864,.213,STUDIO,4)
        rounded(g,-1.633,1.633,-2.116,2.116,.814,1.026,.336,TUNA,5)
        if g.mid:
            rim=rounded(g,-1.538,1.538,-2.016,2.016,.991,1.061,.267,AMARANTH,6)
            with g.frame((.0,.0,1.066),yaw=180,pitch=-90):pressure_board(g,.0,.0,.0,4)
            if g.near:
                ribbon(g,rim,1.003,1.072,-.033,.021,TITANIUM)
                for s in BOTH:
                    with g.frame(yaw=180 if s>0 else 0):
                        for i in range(4):
                            h=.341+.134*i
                            g.box((-1.221,.0,h),(.084,2.942,.119),RIME,skip=(X,))
                            for j in BOTH:g.box((-1.272,.788*j,h),(.066,.375,.047),TITANIUM,skip=(X,))
                            g.sign(-1.266,.0,h,.311,.074,MONSOON)
                        g.sign(-1.637,.0,.919,3.242,.077,OCHRE)
                        for j in range(8):
                            y=-1.52+j*.434
                            fastener(g,-1.642,y,.916,.018)
                        for j in BOTH:
                            g.box((-1.512,1.398*j,.913),(.344,.241,.287),AERIE,.029)
                        with g.frame((-1.353,.0,1.072),pitch=-90):
                            for j in BOTH:
                                strip_keys(g,.0,j*.901,.0,.687,.164,8+j)
                                g.sign(.0,j*1.487,.0,.347,.172,TUNA)
                                for k in range(4):
                                    disc(g,-.003,j*(1.38+k*.074),.0,.022,GLINT if k==1 else SILVERY,8)
                            text(g,.0,.0,.0,'BANDA 5',.093,RIME,1.637,5.111)
                    with g.frame((.0,s*1.842,.0),yaw=-90*s):
                        g.sign(-.001,.0,.517,2.096,.384,TUNA)
                        for i in range(5):g.sign(-.003,.0,.411+.051*i,1.972,.021,RIME)
                path=rounded_outline(-2.082,2.082,-2.582,2.582,.651,8)
                pinstripe(g,path,.009,.0,.048,SAFFRON)
                pinstripe(g,path,.011,.117,.033,BAYOU)
                for s in BOTH:
                    for j in range(5):
                        g.face((.489*j-.963,2.586*s,.013),(.113,0.,0.),(.0,.08,.0),PEARL,Z)
    # Workspaces under the north and south ventilation banks.
    console(g,(-2.091,-5.747,z),-90,3,7)
    cabinet(g,(-4.617,5.964,z),90,2,2,'AVISO')
    stool(g,(-1.614,-4.857,z),17)
    if g.mid:
        terrace_sensors(g)


def command_display(g,t):
    """Double monitor and brass predictor dials fixed to the inside of the crest."""
    with g.frame((t,.0,STOREY),yaw=180):
        oriented(g,(-.133,.0,1.512),(.327,4.581,2.872))
        g.box((-.113,.0,1.53),(.366,4.621,2.896),TUNA,.041,skip=(X,))
        if not g.mid:return
        g.box((-.261,.0,1.659),(.212,4.583,2.573),AERIE,.02,skip=(X,))
        g.sign(-.373,.0,1.649,4.457,2.453,CARBON)
        if g.near:
            storm_screen(g,-.376,-.984,1.647,2.109,7)
            g.sign(-.376,1.134,1.649,1.91,2.116,PORTHOLE)
            readout(g,-.379,1.13,1.759,1.683,.837,18)
            text(g,-.38,1.12,2.476,'VIGILANCIA',.119,INDICATOR,1.781,5.328)
            text(g,-.38,1.12,2.293,'NORTE',.083,TELEMETRY,1.735,4.441)
            for i in range(3):
                y=.568+.571*i
                clock_face(g,-.382,y,.939,.227,14.4+i*78.5,('T','N','P')[i])
            for i in BOTH:
                x=-.397
                y=i*2.186
                g.box((x,y,1.681),(.097,.168,2.359),MONSOON,.017)
                for j in range(7):
                    k=.701+j*.304
                    fastener(g,x-.051,y,k,.026)
            g.sign(-.302,.0,.236,3.991,.051,OBSIDIAN)
            for j in range(19):
                g.sign(-.304,(j-9)*.209,.233,.132,.029,STRIP if j<13 else TITANIUM)
            g.box((-.231,.0,3.121),(.456,4.711,.194),TUNA,skip=(X,))
            g.sign(-.466,.0,3.114,4.557,.099,SILVERY)
            for j in range(11):g.sign(-.469,(j-5)*.381,3.114,.294,.037,INDICATOR if j%2 else FOG)


def terrace_sensors(g):
    """Tiling weather instruments on the sheltered side of both landings."""
    for s in BOTH:
        with g.frame((8.29,s*4.667,STOREY)):
            m=STUDIO if s>0 else MONSOON
            oriented(g,(0.,0.,.61),(1.074,1.736,1.22))
            rounded(g,-.564,.564,-.896,.896,.0,.309,.139,TUNA,4)
            g.box((.0,.0,.708),(.923,1.537,.918),m,.041,skip=(NZ,))
            g.box((.0,.0,1.19),(1.013,1.626,.109),RIME,.021,skip=(NZ,))
            for j in BOTH:cylinder(g,.0,.378*j,1.223,1.323,.319,TITANIUM,12 if g.near else 7)
            if not g.near:continue
            g.sign(-.465,.0,.714,1.321,.766,INKBLUE)
            for i in range(7):g.sign(-.466,.0,.407+.101*i,1.282,.044,FOG)
            for j in BOTH:
                with g.frame((.0,.378*j,1.303)):
                    if j==s:
                        g.cyl((0.,0.,0.),(.0,.0,.347),.196,SILVERY,13,r2=.291)
                        cylinder(g,.0,.0,.331,.384,.317,MONSOON,14)
                        cylinder(g,.0,.0,.362,.431,.287,TELEMETRY,14)
                    else:
                        cylinder(g,.0,.0,.0,.087,.297,MONSOON,13)
                        g.revolved((.0,.0,.069),(.0,.0,.315),
                            [(0.,.252),(.516,.208),(.871,.129),(1.,.04)],OPAL,12)
                        g.loop((.0,.0,.093),Z,.271,.027,MERCURY,13,5)
                        for k in range(3):
                            with g.frame(yaw=k*120):
                                g.beam((.264,.0,.091),(.091,.0,.346),.025,.029,RIME)
                g.face((.0,j*.772,.736),(.718,.0,.0),(.0,.0,.672),RIME,mul(Y,j))
                g.face((.0,j*.775,.85),(.577,.0,.0),(.0,.0,.184),TUNA,mul(Y,j))
            g.chevrons(-.568,.0,.167,1.349,.118,OCHRE,TUNA,12,.681)


def printed_trace(g,x,y,z,w,h,seed):
    """Weather facsimile strip, alternating bands and a stepped pressure trace."""
    g.sign(x,y,z,w,h,TELEGRAM)
    if not g.near:return
    g.sign(x-.002,y,z+.371*h,w*.877,.038*h,TUNA)
    for k in range(6):
        g.sign(x-.002,y,z+h*(.218-k*.091),w*.919,.008*h,FOG)
    for k in range(11):
        g.sign(x-.003,y+w*(k-5)*.084,z,.004*w,.584*h,AERIE)
    def value(j):
        v=.08*cos(seed+j*.459)+.086*noise(seed,j)-.103*sin(seed+j*.314)
        return y+(j/22.-.5)*w*.831,z+h*v
    for i in range(22):trace(g,x-.004,value(i),value(i+1),.012*h,MONSOON)
    for i in range(3):
        length=w*(.233-.046*i)
        g.sign(x-.004,y-.432*w+length*.5,z-h*(.332+.048*i),length,.018*h,SCAR if i==0 else GULF)


def recorder(g,p,yaw):
    """Roll chart plotter with a creased output sheet and wandering paper edge."""
    with g.frame(p,yaw=yaw):
        oriented(g,(.0,.0,.632),(1.205,2.476,1.264))
        g.box((.0,.0,.133),(.871,2.454,.269),MONSOON,skip=(NZ,))
        g.box((.0,.0,.537),(.943,2.287,.716),FOG,.039,skip=(NZ,))
        g.box((-.071,.0,.914),(1.214,2.527,.119),RIME,.022)
        g.box((.221,.0,1.169),(.604,2.393,.416),STUDIO,.047)
        if not g.mid:return
        g.box((-.095,.0,1.131),(.084,1.923,.18),OBSIDIAN,skip=(X,))
        if not g.near:return
        for sign in BOTH:
            y=sign*1.03
            g.box((.0,y,1.217),(.76,.272,.484),TUNA,.029)
            g.box((.013,y,1.531),(.248,.119,.237),MERCURY,.018)
            g.cyl((-.165,y,1.556),(.15,y,1.556),.09,FOG,9)
            g.cyl((-.141,.41*sign,1.121),(-.141,sign*.865,1.121),.056,MERCURY,8)
            g.box((-.511,.374*sign,.486),(.123,.641,.327),TUNA,.013)
            for i in range(5):g.sign(-.576,.374*sign,.373+i*.054,.503,.023,AERIE)
            g.sign(-.382,y,1.288,.216,.12,GLINT if sign<0 else RIME)
            for i in range(4):g.sign(-.382,y,1.073+.032*i,.14,.014,FOG)
        g.cyl((.0,-1.167,1.591),(.0,1.167,1.591),.063,MERCURY,10)
        g.cyl((.0,-.851,1.591),(.0,.851,1.591),.155,TELEGRAM,14)
        # Exposed leading lip of the roll and two small tension rollers.
        g.face((.155,.0,1.449),(.0,1.692,.0),(.0,.0,.294),TELEGRAM,X)
        for side in BOTH:g.cyl((.0,.862*side,1.591),(.0,.901*side,1.591),.172,TUNA,11)
        # The top of the output lifts under the slot, then folds over the tray.
        with g.frame((-.402,.0,1.034),pitch=-78.963):
            printed_trace(g,.0,.0,.0,1.571,.544,9)
        profile=((-.669,.984),(-.734,.967),(-.778,.897),(-.789,.697),(-.807,.545),(-.829,.486))
        for (u,h),(v,k) in zip(profile,profile[1:]):
            def sheet(a,b):
                return [(u,a,h),(u,b,h),(v,b,k),(v,a,k)]
            g.poly(sheet(-.7855,.7855),TELEGRAM,NX)
            for j in range(7):
                y=-.751+j*.221
                width=.011 if j%2 else .02
                g.poly([(x-.002,y,z) for x,y,z in sheet(y,y+width)],FOG,NX)
        for i in range(6):
            w=.171+.689*noise(i,2)
            g.sign(-.819,-.663+w*.5,.641-.021*i,w,.009,STUDIO)
        g.sign(-.834,.36,.549,.572,.018,SCAR)
        for s in BOTH:
            with g.frame((-.448,s*1.076,.98),pitch=-90):
                strip_keys(g,.0,.0,.0,.211,.242,2)


def weather_board(g,p,yaw):
    """Pinned notices, wet marine paper, a divider ruler and three clips."""
    with g.frame(p,yaw=yaw):
        oriented(g,(.0,.0,1.522),(.119,3.349,3.035))
        g.box((.0,.0,2.19),(.107,3.248,1.633),AMARANTH,.018)
        for s in BOTH:
            g.box((.0,s*1.632,1.545),(.138,.111,3.081),STUDIO,skip=(NZ,))
        if not g.mid:return
        g.box((.0,.0,3.031),(.164,3.441,.201),TUNA)
        g.box((-.041,.0,1.367),(.236,3.449,.129),FOG)
        if not g.near:return
        text(g,-.086,.0,3.035,'ULTIMO BOLETIN',.109,ALABASTER,1.936,5.384)
        for i in range(4):
            with g.frame((-.063,-1.188+i*.794,2.169+.123*noise(i,1)),roll=(noise(11,i)-.5)*11):
                g.sign(.0,.0,.0,.68,1.104,TELEGRAM)
                g.sign(-.002,.0,.474,.623,.086,MONSOON if i%2 else RUSSET)
                if i%2:
                    printed_trace(g,-.004,.0,.18,.611,.448,i)
                    printed_trace(g,-.005,.0,-.268,.593,.41,17+i)
                else:
                    for j in range(17):
                        w=.327+.244*noise(i,j)
                        g.sign(-.004,-.281+w*.5,.364-.047*j,w,.018,STUDIO if j%4 else TUNA)
                    g.sign(-.004,-.131,-.456,.296,.024,RUBY)
                for s in BOTH:disc(g,-.011,.287*s,.48,.016,RUBY if i!=1 else OCHRE,7)
        g.box((-.094,-1.133,1.461),(.071,.511,.047),RIME)
        g.box((-.088,1.182,1.483),(.131,.416,.105),TUNA,.014)
        g.face((.056,.0,2.212),(.0,3.104,0.),(.0,.0,1.442),STUDIO,X)
        with g.frame((.062,.0,2.216),yaw=180):
            badge(g,.0,.0,.138,.817,ALABASTER,OCHRE)
            text(g,.0,.0,-.448,'COSTA',.137,ALABASTER,2.133,4.234)


def reel_recorder(g,p,yaw,seed):
    """Pair of old magnetic recorders and exposed spokes in the data floor."""
    with g.frame(p,yaw=yaw):
        oriented(g,(0.,0.,1.092),(.912,2.181,2.161))
        g.box((0.,0.,1.094),(.85,2.128,2.186),MONSOON,.044,skip=(NZ,))
        if not g.mid:return
        g.box((-.414,.0,1.077),(.181,2.017,1.933),FOG,.019,skip=(X,))
        for side in BOTH:
            with g.frame((-.514,side*.466,1.441)):
                disc(g,.0,.0,.0,.398,INKBLUE,16 if g.near else 7)
                if not g.near:continue
                g.cyl((-.002,.0,.0),(-.086,.0,.0),.34,CARBON,18)
                disc(g,-.09,.0,.0,.334,TITANIUM,20)
                disc(g,-.093,.0,.0,.316,CARBON,20)
                for i in range(4):
                    with g.frame(roll=90*i+.5*seed):
                        g.ink(-.097,[(-.049,.078),(.047,.081),(.023,.321),(-.092,.321)],MERCURY)
                g.cyl((-.088,.0,.0),(-.134,.0,.0),.1,FOG,11)
                disc(g,-.136,.0,.0,.041,OCHRE,8)
        if not g.near:return
        for s in BOTH:
            trace(g,-.571,(s*.75,1.284),(s*.598,.931),.028,OBSIDIAN)
            for j in (.253,.511,.602):
                g.cyl((-.512,j*s,.933),(-.61,j*s,.933),.043,SILVERY,9)
            g.box((-.524,s*.767,.599),(.126,.314,.413),TUNA,.018)
            for i in range(6):g.sign(-.591,s*.767,.459+.062*i,.239,.027,FOG)
        trace(g,-.567,(-.599,.903),(.599,.903),.024,CARBON)
        g.sign(-.51,.0,.597,1.081,.533,TUNA)
        for s in BOTH:clock_face(g,-.514,s*.29,.617,.219,s*37+(85+seed*3),'DB')
        g.sign(-.51,.0,1.909,1.803,.129,STUDIO)
        text(g,-.512,.0,1.91,'ARCHIVO '+str(seed),.081,PEARL,1.893,4.57)
        for j in range(9):g.sign(-.51,(j-4)*.142,.219,.077,.061,ALERT if j==2 else TITANIUM)
        for side in BOTH:
            g.face((.0,1.067*side,1.427),(.582,0.,0.),(.0,.0,.773),AERIE,mul(Y,side))
            for j in range(5):
                g.face((.0,1.071*side,1.621-.084*j),(.491,0.,0.),(.0,.0,.048),TUNA,mul(Y,side))


def reports(g):
    z=FLOOR
    recorder(g,(-1.667,-2.61,z),-90)
    weather_board(g,(-1.667,-3.471,z),-90)
    console(g,(-1.323,3.83,z),90,2,6,'ground')
    stool(g,(-1.027,2.668,z),17)
    cabinet(g,(4.082,-7.907,z),-90,3,7,'METEO')
    reel_recorder(g,(4.361,7.901,z),90,9)
    reel_recorder(g,(-2.282,7.916,z),90,7)
    if not g.near:return
    with g.frame((-1.348,3.712,z),yaw=90):
        for s in BOTH:
            g.cyl((.32,1.094*s,1.274),(.32,1.094*s,4.02),.044,TITANIUM,7,caps=False)
            g.box((.32,1.094*s,3.988),(.271,.222,.148),FOG)
        g.box((.279,.0,2.507),(.142,2.687,.862),TUNA,.024)
        text(g,.202,.0,2.681,'EMISION',.217,ALABASTER,1.769,5.592)
        g.sign(.201,.0,2.29,2.091,.161,OBSIDIAN)
        for i in range(21):
            g.sign(.197,(i-10)*.093,2.29,.061,.092,GLINT if i<9 else ALERT if i in (9,10) else TITANIUM)
        g.face((.357,.0,2.501),(.0,2.324,.0),(.0,.0,.271),STUDIO,X)
    for s in BOTH:
        y=s*7.849
        for j in range(4):
            x=4.32+(j-2)*.173
            g.cyl((x,y,1.913),(x,y,4.231),.071,RUSSET if j==0 else TITANIUM,8,caps=False)
        for j in range(4):g.box((4.183,y,2.653+.426*j),(.889,.181,.076),AERIE)
    for s in BOTH:
        y=s*4.221
        for j in range(4):
            x=4.811+j*.521
            g.face((x,y+s*1.976,z+.006),(.371,.0,.0),(.0,.489,.0),DUNES if j%3 else OCHRE,Z)


def shortwave(g):
    """The wire service uplink rises through a cast boot in the centre gutter."""
    if not g.mid:return
    with g.frame((2.112,-.071,WAVE_CENTER+WAVE_T)):
        n=lod(g,11,6,4)
        g.cyl((0.,0.,.044),(0.,0.,.517),.434,TUNA,n,r2=.244)
        cylinder(g,.0,.0,.498,.841,.159,SILVERY,n)
        cylinder(g,.0,.0,.811,3.126,.074,TANGERINE,n)
        oriented(g,(0.,0.,1.477),(.408,.407,2.911))
        for k in range(2):
            z=2.156+.811*k
            with g.frame((.0,.0,z),yaw=40.+k*82.):
                g.beam((-.98,.0,.0),(1.322,.0,.0),.071,.063,FOG)
                for i in range(6 if g.near else 3):
                    x=-.817+(2.016/(5 if g.near else 2))*i
                    dy=.599-.143*x
                    g.cyl((x,-dy,.0),(x,dy,.0),.023 if g.near else .046,SILVERY if i%2 else FOG,5)
                if g.near:
                    for side in BOTH:
                        g.beam((.039*side,.0,-.331),(.643*side,.0,.0),.05,.05,TITANIUM)
                    g.box((.0,.0,.0),(.337,.264,.17),TUNA)
        if not g.near:return
        cylinder(g,.0,.0,3.124,3.389,.056,OBSTRUCTION,n)
        for i in range(3):
            with g.frame(yaw=120*i):
                g.cyl((.0,.0,1.793),(-1.527,.0,.094),.012,OBSIDIAN,5)
                g.box((-1.524,.0,.149),(.143,.296,.278),TITANIUM)
        for i in range(3):
            x=-8.065+3.606*i
            g.box((x,.0,.237),(.473,.814,.287),AERIE,.024)
            for s in BOTH:
                g.sign(x-.241,s*.193,.251,.251,.123,MONSOON)
            for k in range(4):g.face((x,.107*k-.164,.384),(.386,0.,0.),(.0,.081,.0),FOG,Z)
