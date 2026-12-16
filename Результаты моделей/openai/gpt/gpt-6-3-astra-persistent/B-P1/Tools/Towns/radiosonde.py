"""Upper-air observation bay and the detachable sounding balloon.

The captive assembly's origin is the base of its instrument pack. The roof
leaves room for an unrestricted vertical launch from the cradle at Z 1.553.
"""
from barometer import *

BALLOON=(0.,3.744,1.553)
GORE=Mat('ffeed1',.393,.014,.093,3,.378)
PUMPKIN=Mat('f49238',.413,.011,.197,3,.412)
SAFETY=Mat('db5c31',.387,.032,.113,3,.423)
QUARTZ=Mat('ffe8ac',.422,.038,.193,3,.496)
SLING=Mat('725343',.717,.073,.0,3,.637)
FLAX=Mat('bfb896',.697,.057,.0,3,.749)
SHELTER=plaster('5a9293')
STUCCO=plaster('e3ded0')
ZINC=aged('608585')
MEMBRANE=(
    (.122,3.376),(.194,3.491),(.293,3.714),(.472,3.919),
    (.728,4.173),(1.074,4.542),(1.422,4.957),(1.717,5.361),
    (1.979,5.762),(2.156,6.136),(2.297,6.519),(2.337,6.679),
    (2.366,6.867),(2.381,7.049),(2.388,7.294),(2.378,7.484),
    (2.347,7.749),(2.306,7.961),(2.227,8.243),(2.125,8.471),
    (1.983,8.719),(1.799,8.969),(1.568,9.212),(1.283,9.457),
    (.962,9.645),(.687,9.766),(.419,9.851),(.221,9.894),(.069,9.921))


def envelope(g):
    """Sewn gores share a continuous meridian and independent folds."""
    indices=list(range(len(MEMBRANE))) if g.near else (
        [0,3,5,8,11,13,16,19,21,23,25,27,28] if g.mid else [0,5,8,11,16,20,23,27,28])
    sides=lod(g,48,20,10)
    def surface(k,i):
        r,z=MEMBRANE[i]
        t=k*tau/sides
        ripple=.011*cos(12*t) if g.near and i not in (0,len(MEMBRANE)-1) else .0
        radius=r*(1-ripple)
        a,b=MEMBRANE[max(i-1,0)],MEMBRANE[min(i+1,len(MEMBRANE)-1)]
        nr,nz=b[1]-a[1],a[0]-b[0]
        p=(radius*cos(t),radius*sin(t),z)
        n=unit((nr*cos(t),nr*sin(t),nz))
        return p,n,(z,t*r)
    for k in range(sides):
        gore=int(12.*(k+.5)/sides)
        for i,j in zip(indices,indices[1:]):
            middle=(i+j)*.5
            col=GORE
            if middle<3 or middle>25:col=SAFETY
            elif middle<5 or middle>23:col=PUMPKIN
            elif 10.1<middle<16.1:
                col=SAFETY if middle<12 or middle>15 else PUMPKIN
            elif gore%3==1:col=QUARTZ
            if (i>=13 and j<=15 and gore%3==0) or (i<12 and j>10 and gore%4==0):
                col=GORE
            batch=[surface(a,b) for a,b in ((k,i),(k+1,i),(k+1,j),(k,j))]
            pts,nrm,uv=zip(*batch)
            if g.near:
                tint=(.736 if k%4==0 else .981,.736 if k%4==3 else .995)
                tones=(*tint,tint[1]*1.026,tint[0]*1.026)
            else:tones=(.969,1.,1.,.969)
            g.poly(pts,col.vary(gore,.031),nrm[0],uv,nrm,tones)
    for i,n in ((0,NZ),(len(MEMBRANE)-1,Z)):
        pts=[surface(k,i)[0] for k in range(sides)]
        g.poly(pts,SAFETY,n,[p[:2] for p in pts])
    if not g.near:return
    cylinder(g,.0,.0,9.876,9.936,.199,SAFETY,15)
    cylinder(g,.0,.0,9.933,9.957,.088,FLAX,11)
    for k in range(6):
        with g.frame(yaw=60*k):
            # A stitched lower harness tab, sewn along the panel joint.
            g.beam((.658,.0,4.099),(1.116,.0,4.596),.117,.027,SAFETY)
            g.beam((.663,.0,4.097),(1.124,.0,4.597),.042,.031,FLAX)
            g.loop((.674,.0,4.098),Y,.058,.013,MERCURY,8,4)


def payload(g):
    """Passive radiosonde, white louvred shield and wire observation mast."""
    g.box((.0,.0,.362),(.504,.548,.657),PEARL,.041)
    g.box((.0,.0,.056),(.52,.565,.104),TANGERINE,.021)
    if not g.mid:return
    g.box((.0,.0,.677),(.539,.588,.084),BAY,.019)
    g.sign(-.253,.0,.366,.417,.438,AERIE)
    if not g.near:return
    for s in BOTH:
        y=s*.217
        g.box((.0,y,.376),(.517,.042,.558),TITANIUM,skip=(NZ,Z))
        for x in (-.185,.185):
            g.box((x,y,.718),(.079,.067,.117),TITANIUM,.014)
            g.cyl((x,y,.73),(.0,.0,1.219),.014,SLING,5,caps=False)
        with g.frame((.0,s*.276,.361),yaw=-90*s):
            g.sign(-.003,.0,.0,.397,.351,GULF)
            for i in range(5):
                g.box((-.011,.0,.123-i*.059),(.039,.342,.032),INKBLUE,skip=(X,))
        with g.frame((s*.246,.0,.371),yaw=180 if s>0 else 0):
            badge(g,-.017,.0,.08,.157,ALABASTER,TANGERINE)
            text(g,-.018,.0,-.071,'SONDA',.063,PEARL,1.737,3.846)
            g.sign(-.02,.0,-.159,.251,.023,TANGERINE)
    g.cyl((.0,.271,.594),(.0,.521,.737),.027,MONSOON,7)
    g.cyl((.0,.524,.71),(.0,.524,1.138),.019,TITANIUM,7)
    cylinder(g,.0,.524,1.096,1.194,.036,ALERT,7)
    g.cyl((.0,-.248,.354),(.0,-.427,.354),.059,MERCURY,7)
    cylinder(g,.0,-.423,.232,.582,.084,MONSOON,9)
    for i in range(6):
        z=.262+i*.049
        g.cyl((.0,-.423,z),(.0,-.423,z+.033),.112,ALABASTER,9,r2=.093)


def aerostat(g):
    g.part()
    envelope(g)
    payload(g)
    if not g.mid:
        g.cyl((.0,.0,.678),(.0,.0,3.427),.044,SLING,4,caps=False)
        return
    n=lod(g,11,6,4)
    cylinder(g,.0,.0,3.183,3.516,.132,SAFETY,n)
    cylinder(g,.0,.0,3.193,3.353,.14,MONSOON,n)
    cylinder(g,.0,.0,2.966,3.199,.076,SILVERY,n)
    cylinder(g,.0,.0,2.841,3.024,.086,TANGERINE,n)
    cylinder(g,.0,.0,1.191 if g.near else .694,2.88,.013 if g.near else .037,SLING,5)
    cylinder(g,.0,.0,1.137,1.296,.056,TITANIUM,n)
    for i in range(6 if g.near else 3):
        with g.frame(yaw=i*(60 if g.near else 120)):
            g.cyl((.0,.0,2.934),(.674,.0,4.114),.014 if g.near else .022,FLAX,5,caps=False)
    if not g.near:return
    for i in range(4):cylinder(g,.0,.0,3.189+i*.056,3.214+i*.056,.149,MERCURY,n)
    g.loop((.0,.0,1.218),X,.073,.018,MERCURY,10,5)
    for i in range(4):
        z=1.437+i*.311
        g.cyl((.0,.0,z),(.0,.0,z+.073),.022,FLAX,7)


DEPTH=7.119
WIDTH=7.133
THICK=.243
EAVE=4.326
GAP=1.052
RAIL=2.817
WEST=-4.191
EAST=3.993
X_NORTH=4.247
CLAY_RED=aged('bc5433')
SKY=aged('366976')
TUNA_BLUE=aged("193b4a")
OCHRE=aged("e8a74e")
NUTMEG=aged('8f5946')


def radius(g):
    return lod(g,28,12,7)


def cradle(g):
    """Short isolated stand centred below the suspended telemetry pack."""
    with g.frame((.0,BALLOON[1],.0)):
        n=radius(g)
        cylinder(g,.0,.0,FLOOR-.019,.303,1.617,MONSOON,n)
        g.cyl((.0,.0,.277),(.0,.0,.548),1.433,SILVERY,n,r2=1.218)
        cylinder(g,.0,.0,.539,.648,1.223,SHELTER,n)
        cylinder(g,.0,.0,.625,.821,.824,TANGERINE,n)
        cylinder(g,.0,.0,.801,1.358,.414,TITANIUM,n)
        cylinder(g,.0,.0,1.327,1.491,.571,OBSIDIAN,n)
        cylinder(g,.0,.0,1.476,1.518,.531,SILVERY,n)
        for h,a,b in ((1.302,FLOOR,.638),(.447,.638,1.523)):
            for yaw in (0.,45.):oriented(g,(.0,.0,.5*(a+b)),(2*h,2*h,b-a),yaw)
        if not g.mid:return
        cylinder(g,.0,.0,.636,.689,1.161,TUNA_BLUE,n)
        cylinder(g,.0,.0,1.379,1.464,.59,TANGERINE,n)
        if not g.near:return
        annulus(g,.0,.0,.175,1.747,1.923,TUNA_BLUE,34)
        annulus(g,.0,.0,.177,1.781,1.867,FLAX,34)
        annulus(g,.0,.0,.175,2.13,2.196,GINGER,34)
        for j in range(24):
            with g.frame(yaw=j*15.):
                g.face((-1.822,.0,.18),(.132,0.,0.),(.0,.074,0.),TANGERINE if j%3==0 else FOG,Z)
                if j%3:continue
                g.box((-.878,.0,.743),(.397,.262,.111),AERIE,.013)
                g.box((-.916,.0,.809),(.197,.149,.046),AURORA if j%2==0 else STRIP)
                g.beam((-.549,.0,.806),(-.443,.0,1.383),.081,.07,ALABASTER)
                cylinder(g,-.851,.0,.806,.881,.037,MERCURY,6)
        g.loop((.0,.0,.774),Z,.854,.038,TITANIUM,24,5)
        for j in range(3):cylinder(g,.0,.0,.943+.142*j,.99+.142*j,.453,FOG,n,cap=False)
        with g.frame((.0,-2.496,.179),yaw=90,pitch=-90):
            text(g,.0,.0,.0,'ELEVACION',.187,MONSOON,1.681,4.832)


def worksurface(g):
    """Low windscreens, equalising panel and ventilated equipment rack."""
    x,y,z=4.163,-5.926,FLOOR
    with g.frame((x,y,z),yaw=-90):
        volume(g,-.458,.449,-1.665,1.665,.0,1.676)
        g.box((.0,.0,.837),(.907,3.257,1.693),MONSOON,.039,skip=(NZ,))
        if g.mid:
            g.box((-.446,.0,.926),(.118,3.168,1.371),AERIE,skip=(X,))
        if g.near:
            for j in range(3):
                with g.frame((-.511,j-1,.944)):
                    g.sign(.0,.0,.0,.971,1.181,RIME)
                    g.sign(-.003,.0,.237,.891,.574,MONSOON)
                    if j==2:readout(g,-.006,.0,.244,.806,.502,6)
                    else:
                        for k in BOTH:clock_face(g,-.006,.21*k,.263,.194,113.+29*k+21*j)
                    for i in range(5):g.sign(-.003,.0,-.466+i*.046,.789,.019,INKBLUE)
                    g.sign(-.003,.0,-.142,.846,.097,TUNA_BLUE)
                    for i in range(9):g.sign(-.006,-.326+i*.08,-.142,.044,.032,INDICATOR if i<6 else STRIP)
            g.box((-.036,.0,1.693),(.994,3.312,.144),RIME,.024)
            for s in BOTH:
                g.cyl((.217,s*1.223,1.711),(.217,s*1.223,2.291),.061,SILVERY,9)
            g.box((.217,.0,2.165),(.187,2.439,.521),TUNA_BLUE,.033)
            text(g,.118,.0,2.183,'CONTROL',.194,PEARL,1.963,4.743)
    if g.near:
        # White service line disappears into the floor channel in the bay.
        for u in BOTH:
            y=-6.654+.136*u
            g.cyl((2.876,y,.264),(.438,y,.264),.059,TANGERINE if u<0 else MERCURY,7)


def hangar_floor(g):
    g.part('base','base')
    rim=slab(g,7.391,7.429,.693,FLOOR,1.392,PIAZZA,BLUFF,n=6,grid=1.343)
    supplies(g,'sonde')
    cradle(g)
    worksurface(g)
    chamber(g)
    calibration(g)
    if not g.mid:return
    edge(g,rim,.02,.146,.008,TUNA_BLUE)
    if not g.near:return
    for i in range(-4,5):
        g.face((.0,1.558*i,.172),(14.215,0.,0.),(.0,.011,0.),TUFF,Z)
        g.face((1.438*i,.0,.173),(.013,0.,0.),(.0,14.271,.0),TUFF,Z)
    for s in BOTH:
        y=s*1.044
        g.face((.0,y,.178),(14.646,.0,.0),(.0,.089,.0),BAY,Z)
        g.face((.0,y*.867,.177),(14.656,.0,.0),(.0,.046,.0),GINGER,Z)
        for j in range(5):
            x=s*(4.338+.449*j)
            g.face((x,y-.361*s,.179),(.256,.0,.0),(.0,.136,.0),OCHRE,Z)
    for x,s in ((WEST,-1),(X_NORTH,1)):
        for i in BOTH:
            u=x+.943*i
            g.face((u,s*4.026,.178),(.061,0.,0.),(.0,5.721,.0),SKY,Z)
    with g.frame((-.0,.0,.18),pitch=-90):
        text(g,.0,.0,.0,'METEO',.239,TUNA_BLUE,1.998,4.135)
    for s in BOTH:
        x=2.512*s
        g.face((x,3.699,.179),(.259,0.,0.),(0.,4.343,.0),TUNA_BLUE,Z)
        for j in range(12):
            with g.frame((x,1.798+j*.351,.181),yaw=22.311):
                g.face((.0,.0,.0),(.258,.0,.0),(.0,.166,.0),SAFFRON,Z)


def arch_z(y):
    u=2.*(y+WIDTH)/(WIDTH+GAP)-1.
    return EAVE+1.846*sqrt(max(.0,1.134-u*u))-1.846*sqrt(.134)


def arc_coords(g):
    n=lod(g,16,8,4)
    return [-WIDTH+(WIDTH+GAP)*i/n for i in range(n+1)]


def hangar_end(g,s):
    g.part('front' if s<0 else 'back','wall')
    # Both gables run from the south eave to the lintel at the launch bay.
    t=THICK
    with g.frame((DEPTH*s,.0,.0),yaw=0 if s<0 else 180):
        door=(.0,2.988,FLOOR,3.287)
        wins=[(s*4.169,3.717,1.12,3.11),(-s*4.346,4.118,.893,3.21)]
        render_wall(g,2*WIDTH,EAVE,[door]+wins,t,STUCCO,FAWN,(.819,SKY))
        portal(g,door,t,SKY,'SALIDA',safety=True)
        for j,win in enumerate(wins):glazing(g,win,t,MONSOON,j==0 and s>0)
        pts=arc_coords(g)
        for j,(a,b) in enumerate(zip(pts,pts[1:])):
            u,v=-a*s,-b*s
            ha,hb=arch_z(a),arch_z(b)
            for x,m,n in ((.0,SKY,NX),(t,STUCCO,X)):
                lo=(x,u,EAVE),(x,v,EAVE)
                quad=[*lo]
                if hb>EAVE+.001:quad.append((x,v,hb))
                if ha>EAVE+.001:quad.append((x,u,ha))
                g.poly(quad,m,n,uv=[p[1:] for p in quad])
            if g.near:
                volume(g,.0,t,min(u,v),max(u,v),EAVE,.5*(ha+hb))
                if j>0:g.box((-.023,u,.5*(EAVE+ha)),(.072,.048,ha-EAVE),AERIE,skip=(Z,NZ,X))
        if not g.mid:return
        g.box((-.087,.0,3.796),(.181,13.988,.612),SKY,skip=(X,))
        g.box((-.14,.0,4.131),(.29,14.353,.14),RIME,skip=(X,))
        text(g,-.181,.0,3.798,'SONDA' if s<0 else 'APEX',.338,ALABASTER,2.091,6.071,1.271)
        if g.near:
            for j in BOTH:
                g.chevrons(-.181,j*4.219,3.823,2.347,.391,TANGERINE,SILVERY,8,.534)
                with g.frame((.022,.0,.0)):
                    downpipe(g,j*6.864,4.239,AERIE)
            y=s*3.073
            g.sign(-.066,y,4.811,3.763,.866,TUNA_BLUE)
            text(g,-.071,y,4.821,'AIRE ALTO',.268,ALABASTER,1.911,4.667)
            livery(g,-.016,-s*4.186,.617,4.482,.218,SKY,23+s)
            for side in BOTH:
                y=1.958*side
                g.box((-.114,y,2.174),(.242,.159,1.539),MONSOON)
                g.sign(-.24,y,2.174,.081,1.302,STRIP)
    if s>0 and g.near:
        with g.frame((DEPTH-THICK,.0,.0),yaw=0):
            g.box((-.071,.0,3.731),(.144,2.391,.461),MONSOON)
            text(g,-.147,.0,3.731,'PATIO',.211,RIME,1.887,4.617)


def hangar_side(g,s):
    g.part('east' if s>0 else 'west','wall')
    if s>0:bay_display(g)
    t=THICK
    gate=(X_NORTH*s if s>0 else WEST*s,2.182,FLOOR,3.171)
    wins=([(-3.17,4.738,1.024,3.029)] if s>0 else [(-2.127,6.243,1.191,3.061)])
    h=EAVE
    with g.frame((.0,WIDTH*s,.0),yaw=-90*s):
        render_wall(g,2*(DEPTH-t),h,[gate]+wins,t,STUCCO,FAWN,(.915,SKY),ends=False)
        portal(g,gate,t,SKY,'SALIDA')
        for win in wins:glazing(g,win,t,MONSOON,s>0)
        if not g.mid:return
        g.box((-.079,.0,3.841),(.179,13.623,.731),SKY,skip=(X,))
        g.box((-.162,.0,4.193),(.215,13.729,.147),RIME,skip=(X,))
        if g.near:
            livery(g,-.17,.0,4.018,13.19,.137,AERIE,31+s)
            text(g,-.178,gate[0],3.843,'ENTRADA',.254,ALABASTER,1.997,4.281)
            y=-3.828
            g.sign(-.174,y,3.811,4.376,.491,MONSOON)
            for i in range(9):g.sign(-.177,y+(i-4)*.459,3.837,.308,.181,ALABASTER if i<6 else OCHRE)
            v=.942 if s>0 else 1.983
            g.box((-.057,v,1.783),(.116,1.318,1.444),TUNA_BLUE,.042)
            badge(g,-.12,v,1.981,.829,RIME,TANGERINE)
            text(g,-.12,v,1.292,'METEO',.144,PEARL,1.93,4.389)


def vaulted(g):
    ys=arc_coords(g)
    half=7.283
    for j,(a,b) in enumerate(zip(ys,ys[1:])):
        p,q=arch_z(a),arch_z(b)
        for h,col,nrm in ((.0,CHALKSTONE,NZ),(.241,AERIE if j%3 else ZINC,Z)):
            g.face((.0,(a+b)*.5,(p+q)*.5+h),(2*half,0.,0.),(.0,b-a,q-p),col,nrm,grid=1.61)
        for s in BOTH:
            x=half*s
            g.poly(((x,a,p),(x,b,q),(x,b,q+.241),(x,a,p+.241)),RIME,mul(X,s))
            if g.near:
                g.face((x+s*.004,(a+b)*.5,(p+q)*.5+.121),(.0,b-a,q-p),(.0,.0,.072),TANGERINE,mul(X,s))
        volume(g,-half,half,a,b,(p+q)*.5,(p+q)*.5+.241)
        if g.near:
            for i in range(-3,4):
                x=2.239*i
                g.face((x,.5*(a+b),.5*(p+q)+.278),(.087,.0,.0),(.0,b-a,q-p),PEARL,Z)
                for k in BOTH:
                    g.face((x+k*.0435,.5*(a+b),.5*(p+q)+.253),(.0,.0,.064),(.0,b-a,q-p),SILVERY,mul(X,k))
                if i%2==0:
                    g.face((x,.5*(a+b),.5*(p+q)-.253),(.169,.0,.0),(.0,b-a,q-p),TUNA_BLUE,NZ)
                    for k in BOTH:
                        g.face((x+k*.0845,.5*(a+b),.5*(p+q)-.113),(.0,.0,.281),(.0,b-a,q-p),SKY,mul(X,k))
    for j,y in enumerate((-WIDTH,GAP)):
        n=NY if not j else Y
        g.face((.0,y,EAVE+.1205),(2*half,0.,0.),(.0,.0,.241),RIME,n)
    # Clearance between the retracted covers allows a free upward balloon path.
    for s in BOTH:
        x=(half+RAIL)*s*.5
        w=half-RAIL
        h=WIDTH-GAP
        y=(GAP+WIDTH)*.5
        g.box((x,y,EAVE+.122),(w,h,.244),TUFF,grid=1.73,solid=True)
        if g.mid:
            g.box((x,y,EAVE+.392),(w-.181,h-.639,.301),SKY,.038)
            if g.near:
                for i in range(19):
                    u=x+(i-9)*.216
                    g.box((u,y,EAVE+.564),(.079,h-.684,.119),RIME if i%4==0 else AERIE,skip=(NZ,))
                g.box((x,y,EAVE-.064),(.152,h-.628,.133),FOG,skip=(Z,))
                for sign in BOTH:
                    v=y+1.252*sign
                    roof_light(g,(x,v,EAVE-.157))
    g.box((.0,(6.526+WIDTH)*.5,EAVE+.109),(2*RAIL,WIDTH-6.526,.218),AERIE,solid=True)
    if g.mid:
        for i in range(3):
            x=(i-1)*4.838
            g.box((x,-2.945,EAVE-.073),(.167,7.916,.363),TUNA_BLUE,skip=(Z,))
            if g.near:
                for s in BOTH:
                    y=-2.912+s*2.452
                    g.beam((x,y,EAVE), (x,y-s*1.429,5.541),.138,.137,FOG)
                    roof_light(g,(x,y,EAVE-.279))


def release_frame(g):
    """Fixed retracting hatch, motor rollers and hand-set overhead winch."""
    low=EAVE+.216
    high=8.451
    y0,y1=.986,6.564
    for s in BOTH:
        x=RAIL*s
        # The lower jambs stop clear of the main brass line.
        for v in (y0,y1):
            g.box((x,v,.5*(high+FLOOR)),(.281,.311,high-FLOOR),BAY,.019,grid=1.296,solid=True)
            if g.mid:
                g.box((x,v,.0+.481),(.349,.402,.674),SKY,skip=(NZ,))
                g.box((x,v,low+.916),(.321,.329,1.467),CLAY_RED)
            if g.near:
                g.box((x,v,low-.146),(.377,.393,.392),SILVERY)
                g.box((x,v,3.358),(.336,.357,.118),TANGERINE)
                g.box((x,v,high-.179),(.366,.428,.313),SILVERY)
        # Diagonal braces stay well outside the swept radius of the envelope.
        g.box((x,BALLOON[1],high),(.294,5.832,.257),SKY)
        volume(g,x-.149,x+.149,y0,y1,high-.127,high+.127)
        if not g.mid:continue
        g.box((x,BALLOON[1],low+.073),(.343,5.736,.278),OCHRE)
        for j in BOTH:
            v=y0 if j<0 else y1
            g.beam((x,v,high-.157),(x,BALLOON[1],low+.177),.113+j*.004,.171,FOG)
            g.beam((x,v,low+.159),(x,BALLOON[1],high-.096),.179+j*.004,.159,RIME)
            if g.near:
                h=.5*(high+low)
                g.box((x,v-j*1.351,h),(.259,.388,.471),SKY,.036)
                g.cyl((x-s*.167,v-j*1.351,h),(x+s*.167,v-j*1.351,h),.146,TANGERINE,10)
                g.cyl((x-s*.194,v-j*1.351,h),(x+s*.194,v-j*1.351,h),.073,MERCURY,8)
        if not g.near:continue
        # Guides for the shutters roll along the narrow edge of the opening.
        for side in BOTH:
            v=.873 if side<0 else 6.916
            g.box((s*4.872,v,low+.349),(4.631,.208,.264),TUNA_BLUE,skip=(NZ,))
            g.box((s*4.868,v,low+.497),(4.657,.265,.058),SILVERY)
            for i in range(7):
                u=s*(3.174+.573*i)
                g.cyl((u,v-.173,low+.252),(u,v+.173,low+.252),.093,FOG,8)
        with g.frame((x+.181*s,BALLOON[1],high-.089),yaw=180 if s>0 else 0):
            g.box((.0,.0,.0),(.139,5.254,.408),TUNA_BLUE,.026)
            g.chevrons(-.071,.0,.009,5.026,.251,TANGERINE,PEARL,19,.731)
        for v in (y0,y1):
            lamp_pole(g,(x,v,high+.103),RIME,OBSTRUCTION)
    # Headers face away from the aperture and hold the intake lamps.
    for side in BOTH:
        v=y0 if side<0 else y1
        g.box((.0,v,high+.041),(2*RAIL+.229,.223,.238),SKY,skip=(X,NX))
        if g.mid:
            g.box((.0,v,high-.383),(2*RAIL-.057,.186,.121),RIME,skip=(X,NX))
            if g.near:
                for i in range(8):
                    x=-2.661+.677*i
                    z0=high-.363 if i%2 else high+.029
                    z1=high-.363 if i%2==0 else high+.029
                    g.beam((x,v,z0),(x+.674,v,z1),.061+(i%2)*.008,.068,TITANIUM)
                for i in range(3):
                    g.box((-1.933+1.915*i,v,high-.459),(.664,.111,.066),STRIP)


def sonde(g):
    hangar_floor(g)
    for s in BOTH:hangar_end(g,s)
    for s in BOTH:hangar_side(g,s)
    g.part('roof','roof')
    vaulted(g)
    release_frame(g)


def bay_display(g):
    """The static wall instrument stays clear of the ascending package."""
    with g.frame((.896,WIDTH-THICK,.0),yaw=90):
        volume(g,-.302,.0,-1.496,1.496,.834,3.396)
        g.box((-.108,.0,2.097),(.243,3.042,2.613),SKY,.041,skip=(X,))
        if not g.mid:return
        g.box((-.221,.0,1.971),(.171,2.931,2.129),TUNA_BLUE,.033)
        g.sign(-.31,-.694,1.982,1.289,1.861,PORTHOLE)
        g.sign(-.31,.733,1.982,1.207,1.865,ZINC)
        if not g.near:return
        text(g,-.233,.0,3.223,'SONDA 03',.201,PEARL,1.824,5.121)
        for k in range(13):
            y=(k-6)*.083-.699
            g.sign(-.312,y,1.842,.007,1.428,GLAZED)
        for k in range(8):
            z=1.211+.187*k
            g.sign(-.313,-.691,z,1.209,.011,GLAZED)
            g.sign(-.315,-1.187,z,.108,.023,RIME)
        for j in range(3):
            def line(k):
                u=k/18.
                d=.069*sin(k*.519+j)+noise(j,k,2)*.082
                return -.977+u*.323+j*.181+d,1.176+1.317*u
            for k in range(18):
                a,b=line(k),line(k+1)
                g.ink(-.316-j*.002,[(a[0]-.012,a[1]),(a[0]+.012,a[1]),(b[0]+.012,b[1]),
                                      (b[0]-.012,b[1])],(STRIP,GLINT,TELEMETRY)[j])
        text(g,-.324,-.703,2.727,'ALT',.137,INDICATOR,2.183,6.324)
        readout(g,-.315,.736,2.549,1.061,.509,8)
        for i in BOTH:clock_face(g,-.315,.736+i*.277,1.924,.247,84+i*63,'M')
        strip_keys(g,-.315,.736,1.404,.921,.242,7)
        for s in BOTH:
            v=s*1.277
            g.cyl((-.114,v,.191),(-.114,v,.893),.066,AERIE,7)
            g.box((-.117,v,.491),(.19,.178,.073),FOG)
        g.box((-.166,.0,.861),(.384,3.089,.091),FOG,skip=(X,))
        g.chevrons(-.361,.0,.861,2.861,.061,OCHRE,TUNA_BLUE,24)
        g.box((-.154,.0,3.417),(.396,3.189,.109),MONSOON)
        g.sign(-.356,.0,3.415,2.931,.053,STRIP)


def chamber(g):
    """Instrument stabiliser and cooling loop behind the calibration bench."""
    with g.frame((.0,-6.146,FLOOR),yaw=-90):
        volume(g,-.598,.59,-1.194,1.194,.0,2.477)
        g.box((.0,.0,.229),(1.133,2.361,.458),TUNA_BLUE,.038,skip=(NZ,))
        for s in BOTH:
            y=.584*s
            n=lod(g,16,8,6)
            g.revolved((.0,y,.392),(.0,y,2.34),[(.0,.414),(.067,.539),(.89,.539),(1.,.34)],ZINC,n)
            if not g.mid:continue
            cylinder(g,.0,y,2.298,2.433,.356,SILVERY,n)
            if not g.near:continue
            for i in range(3):
                z=.481+.713*i
                cylinder(g,.0,y,z,z+.147,.561,ALABASTER if i==1 else MONSOON,n)
            g.box((-.561,y,1.487),(.182,.511,.428),INKBLUE,.038)
            clock_face(g,-.656,y,1.497,.184,91+s*67,'P')
            g.cyl((.0,y,2.403),(.0,y,2.816),.086,RIME,9)
            cylinder(g,.0,y,2.648,2.772,.129,STEEL,9)
        if g.near:
            g.cyl((.0,-.789,2.791),(.0,.789,2.791),.089,FOG,9)
            g.cyl((.0,.0,2.76),(.0,.0,4.114),.096,TANGERINE,11)
            for s in BOTH:
                g.cyl((.0,s*1.126,.336),(.0,s*1.126,1.474),.039,SILVERY,7)
            g.cyl((-.061,.036,2.841),(-.061,.036,3.338),.047,RIME,7)
            g.box((.0,.0,3.467),(.366,.496,.563),TUNA_BLUE,.037)
            badge(g,-.188,.0,3.486,.337,ALABASTER,OCHRE)


def calibration(g):
    """Field assembly table. Spool, elastic line, lamp and barometric head."""
    with g.frame((.067,-3.491,FLOOR),yaw=-90):
        w=3.271
        volume(g,-.647,.617,-w*.5,w*.5,.0,.983)
        g.box((.019,.0,.496),(.946,w-.271,.886),ZINC,.036)
        g.box((.0,.0,.939),(1.309,w,.11),AMARANTH,.018,skip=(NZ,))
        if not g.mid:return
        g.box((-.669,.0,.924),(.062,w+.027,.106),MONSOON,skip=(X,))
        for i in BOTH:
            g.box((-.491,.723*i,.509),(.089,1.367,.699),RIME,skip=(X,))
            if g.near:
                for j in range(3):
                    g.sign(-.538,.723*i,.328+.181*j,1.282,.139,AERIE)
                    g.box((-.553,.723*i,.419+.181*j),(.062,.424,.035),TITANIUM,skip=(X,))
                g.box((.0,1.534*i,.47),(1.141,.089,.852),SKY,skip=(Z,))
        # A low instrument lamp and its enamel shade.
        with g.frame((.371,.934,1.011)):
            cylinder(g,.0,.0,-.028,.051,.172,TUNA_BLUE,11 if g.near else 5)
            g.beam((.0,.0,.023),(-.223,.0,.53),.041,.051,FOG)
            g.beam((-.232,.0,.526),(-.151,-.294,.746),.052,.049,MONSOON)
            g.cyl((-.151,-.294,.742),(-.181,-.331,.58),.081,CLAY_RED,12 if g.near else 6,r2=.172)
            if g.near:
                cylinder(g,-.184,-.327,.536,.597,.108,STRIP,11)
        if not g.near:return
        g.face((.0,.0,.997),(1.126,0.,0.),(.0,2.934,0.),BAYOU,Z)
        for i in range(-4,5):g.face((i*.119,.0,.999),(.004,0.,0.),(.0,2.796,0.),FOG,Z)
        for i in range(-11,12):g.face((.0,i*.119,1.001),(1.033,0.,0.),(.0,.004,0.),FOG,Z)
        # A partial bundle of elastic line and the unpacked sensor shield.
        for j in range(3):
            x=.134*j
            with g.frame((.11,-.956,1.012)):
                if j==0:
                    cylinder(g,.0,.0,.0,.361,.246,FLAX,18)
                    cylinder(g,.0,.0,.351,.412,.101,BLACK,13)
                cylinder(g,.0,.0,-.011+j*.169,.043+j*.169,.278,MONSOON,17)
            with g.frame((-.072,.231,1.015)):
                cylinder(g,.0,.0,x,x+.057,.22,SILVERY,10)
                cylinder(g,.0,.0,x+.054,x+.113,.17,TUNA_BLUE,10)
        g.cyl((-.181,-.277,1.033),(.229,-.381,1.033),.022,RIME,7)
        g.cyl((-.231,-.366,1.039),(.175,-.504,1.039),.021,OXIDE,7)
        with g.frame((-.296,.994,1.019),yaw=-7,pitch=-90):
            g.box((.0,.0,.0),(.026,.533,.372),INKBLUE,.008)
            readout(g,-.016,.0,.0,.49,.318,3)
