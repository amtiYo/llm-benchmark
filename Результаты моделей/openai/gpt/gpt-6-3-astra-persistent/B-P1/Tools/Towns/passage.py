"""Maritime station. White tide mark, a barrel vault and a harbour clock.

The old company still paints its name in sunshine yellow. The new operator
has fitted a gate counter, folding seats and a departures board in the lobby.
"""
from civic import *

D,W,T,CX,CY=PUBLIC
X0,X1=CX-D*.5,CX+D*.5
Y0,Y1=-W*.5,W*.5
H=3.781
SPRING=3.937
WAVE0,WAVE1=-7.739,2.733
CENTRE=(WAVE0+WAVE1)*.5
ROYAL=plaster('21557d')
BODY=plaster('357292')
SALT=plaster('e9e4c9')
BLUEWASH=plaster('95b6bc')
ANCHOR=aged('1f344e')
PORT=aged('225681')
WHEEL=aged('548697')
SIGNAL=aged('e24f2e')
BUOY=aged('f68828')
SUNFLOWER=aged('efb42f')
WEATHER=aged('9aaea8')
BONE=aged('eee6cb')
KELP=Mat('458773',.564,.142,.0,1,.661)
SURF=Mat('b3c5bf',.633,.072,.0,1,.722)
TIDEPOOL=Mat('152a39',.324,.152,.0,5)
BALTIC=Mat('27445d',.311,.313,.0,5)
GLAZE=Mat('386476',.248,.467,.0,5)
AIR=Mat('508799',.197,.511,.0,5)
SKY=Mat('65a4ad',.172,.427,.0,5)
GROTTO=Mat('214f70',.291,.061,.0,5)
POLY=Mat('34729a',.421,.028,.0,5)
MUSTARD=Mat('daa43c',.436,.031,.0,5)
SHADEBLUE=Mat('446980',.592,.093,.0,1,.526)
SUNSET=Mat('ffaa3b',.329,.082,.159,5)
SUNDIAL=lamp('fff0c1',.234)
NEPTUNE=lamp('ffd284',1.386)


def tide(g):
    n=lod(g,13,7,5)
    pts=[]
    for i in range(n+1):
        a=i/n
        pts.append((WAVE0+(WAVE1-WAVE0)*a,SPRING+1.933*sin(pi*a)**.767))
    return pts+[(7.736,SPRING)]


def wake(g,p,w,h,m):
    """Two linked waves rolled onto the enamel fascia."""
    x,y,z=p
    n=max(8,8*round(w/.987))
    u=w/n
    def crest(i):
        return y-.5*w+i*u,z+h*sin(i*pi/4.)
    for i in range(n):
        a,b=crest(i),crest(i+1)
        g.ink(x,[a,b,(b[0],b[1]+h*.776),(a[0],a[1]+h*.776)],m)


def packet(g,x,y,z,h,m,deck):
    """An island packet boat viewed broadside."""
    def shape(poly,col,off):
        g.ink(x-off,[(y+h*u,z+h*v) for u,v in poly],col)
    shape([(-.733,-.056),(.891,-.056),(.593,-.331),(-.604,-.331)],m,.0)
    shape([(-.546,.014),(-.546,.201),(.397,.201),(.546,.014)],m,.0)
    shape([(-.351,.206),(-.351,.512),(-.158,.512),(-.106,.206)],deck,.001)
    shape([(.154,.262),(.154,.417),(.278,.417),(.333,.262)],m,.001)
    if g.near:
        for i in range(5):
            g.sign(x-.004,y+(.305-.163*i)*h,z+.093*h,.076*h,.061*h,ANCHOR)
        for i in range(3):
            shape([(-.921-.101*i,-.118+.127*i),(-.793-.1*i,-.118+.127*i),
                   (-.766-.1*i,-.068+.127*i),(-.889-.1*i,-.068+.127*i)],deck,.002)


def clock(g):
    x,y,z=X0+.324,4.914,5.169
    # Deep cast housing, bolted into the eave rather than floating over it.
    g.box((x+.056,y,4.437),(1.016,2.212,1.278),PORT,.037)
    volume(g,x-.677,x+.644,y-1.134,y+1.134,3.911,6.189)
    front=x-.619
    n=lod(g,41,20,11)
    if g.near:
        g.revolved((x+.512,y,z),(front,y,z),
                   [(0.,1.081),(.06,1.144),(.806,1.145),(.844,1.206),(.937,1.256),(1.,1.178)],
                   [BONE,PORT,BONE,ANCHOR,SUNFLOWER],n)
    else:
        g.cyl((x+.549,y,z),(front,y,z),1.221,SUNFLOWER,n)
    disc(g,front-.016,y,z,1.079,SUNDIAL,n)
    if not g.mid:return
    g.box((x+.013,y,4.199),(1.146,3.371,.197),ANCHOR,.026)
    g.box((x+.071,y,4.381),(.978,2.768,.178),BONE,.014)
    count=60 if g.near else 12
    if g.near:
        ring(g,front-.028,y,z,1.097,.063,ANCHOR,n)
        ring(g,front-.033,y,z,.778,.016,GOLDEN,n)
        for s in BOTH:
            v=y+1.315*s
            g.box((x+.158,v,4.787),(.457,.237,1.131),PORT,.013)
            g.cyl((x+.158,v,5.273),(x+.158,v,5.473),.195,BONE,10,r2=.098)
            g.cyl((x+.158,v,5.437),(x+.158,v,5.681),.116,NEPTUNE,10,r2=.069)
    for i in range(count):
        hour=i%(count//12)==0
        t=tau*i/count
        r=.851 if hour else .956
        trace(g,front-.042,(y+r*sin(t),z+r*cos(t)),(y+1.006*sin(t),z+1.006*cos(t)),.058 if hour else .017,ANCHOR)
    # 08.08, just before the first crossing on the board inside.
    for i,(r,f,w,m) in enumerate(((.634,8.1333/12,.077,ANCHOR),(.884,8./60,.054,SIGNAL))):
        t=tau*f
        trace(g,front-.057-i*.011,(y-.113*sin(t),z-.113*cos(t)),(y+r*sin(t),z+r*cos(t)),w,m)
    if g.near:
        disc(g,front-.072,y,z,.093,BRASS,16)
        text(g,front-.042,y,z+.417,'MUELLE',.116,ANCHOR,1.476,3.187)


def vent(g,p):
    x,y,z=p
    g.box((x,y,z+.217),(2.681,1.711,.431),ANCHOR,.041,solid=True)
    if not g.mid:return
    g.box((x,y,z+.432),(2.813,1.876,.129),BONE,.026)
    if not g.near:return
    for s in BOTH:
        with g.frame((x,y+.86*s,z+.232),yaw=-90*s):
            for i in range(3):
                g.box((-.022,0.,-.092+i*.096),(.087,2.491,.043),WHEEL,skip=(X,))
        x0=x+s*.713
        g.cyl((x0,y,z+.473),(x0,y,z+.531),.604,PORT,22)
        g.cyl((x0,y,z+.522),(x0,y,z+.573),.536,ONYX,22)
        for i in range(7):
            with g.frame((x0,y,z+.581),yaw=360*i/7):
                g.poly([(.092,-.014,0.),(.511,-.083,0.),(.46,.104,0.),(.121,.038,0.)],IRON,Z)
        g.cyl((x0,y,z+.577),(x0,y,z+.593),.128,STEEL,12)
        for j in range(6):
            y1=y+.173*(j-2.5)
            g.box((x0,y1,z+.613),(.712+.392*cos(.573*(j-2.5)),.027,.023),ZINC)


def yardarm(g):
    # A shallow V with two diagonals. Everything stays below the clock.
    x,y,z=4.376,5.686,4.213
    h=6.441
    g.cyl((x,y,z-.139),(x,y,h),.062,ANCHOR,lod(g,9,5,4),r2=.031)
    if not g.mid:return
    g.box((x,y,h-.274),(.095,2.056,.087),BONE)
    g.cyl((x,y,h-.116),(x,y,h+.018),.072,NEPTUNE,7)
    for s in BOTH:
        a=(x,y+s*.884,h-.249)
        b=(x,y+s*1.178,z-.074)
        g.beam(a,(x,y,h-1.077),.031+s*.004,.034,BONE)
        g.beam(a,b,.021,.022,CAST)
        for i in range(3):
            p=lerp(a,b,.076+.243*i)
            with g.frame(p):
                m=(SIGNAL,BUOY,PORT)[(i+s)%3]
                q=[(0.,0.,0.),(.337,s*.044,.036),(.678,s*.148,-.086),
                   (.676,s*.156,-.451),(.336,s*.077,-.352),(.0,s*.044,-.373)]
                for j in range(2):
                    a0,b0=q[j],q[j+1]
                    a1,b1=q[5-j],q[4-j]
                    for sign in BOTH:
                        g.poly((a0,b0,b1,a1),m,mul(Y,sign))
                        if g.near:
                            def at(u,v):
                                return add(lerp(lerp(a0,b0,u),lerp(a1,b1,u),v),(0.,sign*.012,0.))
                            u=.813 if j==0 else .0
                            g.poly([at(u,.0),at(u+.177,0.),at(u+.177,1.),at(u,1.)],BONE,mul(Y,sign))


def vault(g,profile):
    g.part('roof','roof')
    folded(g,-5.459,5.781,profile,.271,WEATHER,SALT,PORT,BONE,.947,.684,g.near)
    low=SPRING+.239
    for v in (WAVE0,WAVE1,7.736):
        g.box((.176,v,low),(11.487,.161,.119),ANCHOR)
    clock(g)
    vent(g,(1.631,4.811,SPRING+.273))
    yardarm(g)
    mariner(g)
    if g.near:
        # Riveted ribs stay inside the plane of the gable lettering.
        for x in (-4.174,-1.327,1.522,4.374):
            for j,(a,b) in enumerate(zip(profile[:-1],profile[1:])):
                bar(g,x,(a[0],a[1]-.047),(b[0],b[1]-.047),.111,.148,WHEEL)
            g.box((x,CENTRE,3.836),(.118,10.431,.138),BONE)
            for s in BOTH:
                v=CENTRE+2.831*s
                g.beam((x,CENTRE+3.356*s,3.841),(x,v,profile_z(profile,v)-.025),.059,.064,PORT)
                g.beam((x,CENTRE+.713*s,3.85),(x,v,profile_z(profile,v)-.119),.079,.078,PORT)
            for v in (-4.343,.281):
                g.box((x,v,3.736),(.21,1.419,.121),ANCHOR)
                for s in BOTH:
                    g.box((x+s*.043,v,3.669),(.069,1.354,.031),NEPTUNE,skip=(Z,))


def round_light(g,x,y,z,r):
    n=lod(g,21,10,6)
    if g.near:
        g.cyl((x+.077,y,z),(x-.053,y,z),r,BONE,n)
        g.cyl((x-.046,y,z),(x-.086,y,z),r*.883,BRASS,n)
        disc(g,x-.089,y,z,r*.764,BALTIC,n)
        for t in range(7):
            a=t*tau/7
            disc(g,x-.091,y+.818*r*sin(a),z+.818*r*cos(a),.017,ANCHOR,5)
        for s in BOTH:
            g.box((x-.104,y+s*r*.291,z),(.047,.031,1.472*r),BRASS)
    elif g.mid:
        disc(g,x-.019,y,z,r,BONE,n)
        disc(g,x-.023,y,z,r*.816,ANCHOR,n)


def station_name(g):
    y=CENTRE
    z=4.763
    x=X0-.076
    if not g.mid:
        g.sign(x,y,z,6.218,.539,SUNFLOWER)
        return
    if g.near:
        text(g,x+.032,y+.026,z-.046,'FERRY',.769,ANCHOR,2.683,5.014,1.171,.492)
        wake(g,(x,y,4.159),5.064,.047,BONE)
    text(g,x-.023,y,z,'FERRY',.769,SUNSET,2.583,5.014,1.171,.492)
    for s in BOTH:
        round_light(g,x,y+s*3.296,4.668,.362)
        if g.near:
            for i in range(2):
                v=y+s*(3.836+.063*i)
                g.sign(x,v,4.389-.111*i,.429,.04,SUNFLOWER)


def canopy(g):
    # Rounded overhang with three layers of enamel and a lit underside.
    x=X0-.351
    if g.mid:
        rounded(g,-5.888,X0+.163,-7.577,7.577,3.41,3.728,.384,BONE,5)
        rounded(g,-5.941,X0+.11,-7.631,7.631,3.539,3.663,.392,SUNFLOWER,5)
        if g.near:
            rounded(g,-5.803,X0+.082,-7.51,7.51,3.356,3.442,.353,ANCHOR,5)
            for s in BOTH:
                for i in range(3):
                    g.box((x-.311,s*(1.189+i*2.311),3.347),(.091,1.971,.034),NEPTUNE,skip=(Z,))
            for v in (-7.051,-3.18,.427,4.626,7.021):
                fan_bracket(g,(X0,v,3.398),PORT,ANCHOR,.474,.943)
    else:
        g.box((x-.047,0.,3.563),(1.446,15.267,.366),BONE)
    volume(g,-5.876,X0+.036,-7.505,7.505,3.397,3.729)


def breakwater(g,width,holes):
    if not g.near:return
    # Rounded ceramic wave band over the mineral-stained blue tile base.
    for a,b,lo,hi in wall_sections(width,H,holes):
        if lo>.25 or hi<.936:continue
        w=b-a
        y=(a+b)*.5
        g.sign(-.021,y,.653,w,.249,BLUE_TILE)
        g.sign(-.026,y,.478,w,.034,SKY)
        if w>.396:wake(g,(-.031,y,.614),w-.044,.071,LUSTRE)
        for k in range(round(w/.389)):
            u=a+(k+.5)*.389
            if u>b-.01:continue
            g.sign(-.035,u,.559,.005,.698,ANCHOR)


def door(g,hole,front):
    if not g.mid:return
    y,w,a,b=hole
    for s in BOTH:
        v=y+s*(w*.5+.123)
        g.box((-.061,v,(a+b)*.5),(.179,.234,b-a+.011),BONE,skip=(X,NZ,Z))
        if g.near:
            g.box((-.102,v,a+.256),(.182,.216,.519),PORT,skip=(X,NZ))
            g.sign(-.154,v,(a+b+.331)*.5,.034,b-a-.563,SUNFLOWER)
            g.box((T+.031,v,(a+b)*.5),(.141,.224,b-a+.036),WHEEL,skip=(NX,NZ,Z))
    g.box((-.091,y,b+.071),(.266,w+.527,.139),ANCHOR,skip=(X,))
    if g.near:
        g.box((.113,y,FLOOR+.009),(.416,w+.021,.018),ANCHOR,.004,skip=(NZ,))
        g.box((.143,y,b+.082),(.394,w+.214,.092),BONE)
        if not front:
            for s in BOTH:
                g.box((-.147,y+s*(w*.5+.127),b+.141),(.181,.221,.112),NEPTUNE)


def awning_light(g,hole,t):
    y,w,a,b=hole
    if not g.mid:
        g.sign(-.017,y,a-.084,w+.213,.145,SALT)
        return
    casing(g,hole,t,BONE,PORT,False)
    loft=b-.436
    g.box((t*.5,y,loft),(t+.133,w+.059,.098),PORT)
    if g.near:
        for i in range(5):
            v=y+w*((i+.5)/5-.5)
            g.box((t*.5,v,(loft+b)*.5),(.056,w/5-.019,b-loft-.042),GLAZE.vary(i+y))
            g.box((t*.5,v+w/10,(loft+b)*.5),(.133,.041,b-loft+.021),ANCHOR,skip=(Z,NZ))
        for s in BOTH:
            v=y+s*(w*.5-.231)
            g.box((t*.5,v,(a+loft)*.5),(.132,.073,loft-a+.057),PORT,skip=(NZ,Z))
    else:
        g.box((t*.5,y,(b+loft)*.5),(.063,w,b-loft),GLAZE,skip=(Z,NZ,Y,NY))
    volume(g,.086,.165,y-w*.5,y+w*.5,loft-.044,b)


def facade(g,profile):
    for part,(x,y,z),angle,width in elevations(*PUBLIC):
        g.part(part,'wall')
        hi=H
        if part=='front':
            holes=[FRONT,(-5.029,2.863,1.067,3.139),(2.607,3.238,1.083,3.139)]
        elif part=='back':
            holes=[REAR,(-2.218,2.853,1.113,3.08)]
        elif part=='west':
            holes=[SIDE,(-3.037,2.329,1.087,3.119),(2.923,2.323,1.087,3.119)]
            hi=profile_z(profile,Y0)
        else:
            holes=[(.044,6.742,2.183,3.371)]
            hi=SPRING
        with g.frame((x,y,z),angle):
            render_wall(g,width,hi,holes,T,ROYAL,BLUEWASH,(.953,PORT),part in ('front','back'),grid=1.647)
            breakwater(g,width,holes)
            for hole in holes:
                if hole[2]<.54:door(g,hole,part=='front')
                elif part=='east':
                    glazed(g,hole,T,AIR,8,ANCHOR)
                    casing(g,hole,T,BONE,PORT)
                else:awning_light(g,hole,T)
            if part!='front':
                height=hi-3.464
                g.sign(-.013,.0,3.464+.5*height,width,height,SALT)
                if g.mid:
                    g.box((-.056,0.,3.53),(.172,width-.021,.096),SUNFLOWER,skip=(X,))
                    if g.near:
                        salt_line(g,-.145,0.,3.54,width-.097,BONE,angle)
                        for s in BOTH:
                            v=s*(width*.5-.249)
                            g.box((-.059,v,1.903),(.163,.342,3.413),BODY,skip=(X,NZ))
                            g.box((-.091,v,.529),(.194,.399,.771),ANCHOR,skip=(X,NZ))
                    if part in ('back','west'):
                        text(g,-.029,holes[0][0],3.249,'SALIDA',.237,SALT,1.884,4.118)
            if part=='east' and g.mid:
                text(g,-.037,0.,1.493,'FERRY',.534,SUNSET,2.53,4.518,1.197,.534)
                for s in BOTH:
                    packet(g,-.041,2.811*s,1.557,.779,BONE,SIGNAL)
        if part in ('front','back'):
            s=1 if part=='front' else -1
            rake(g,x,x+s*T,Y0,Y1,profile,H,PORT if part=='front' else GLAZE,BODY,WHEEL,0 if part=='front' else 17)
        if part=='front':
            canopy(g)
            station_name(g)
            embark(g)
        elif part=='back':
            arrival(g)
        elif part=='west':
            seating(g)
        else:
            tickets(g)
            ticket_office(g)


def ferry(g):
    paving(g,'ferry',SURF,VOLCANIC,1.016)
    floor_guides(g)
    profile=tide(g)
    facade(g,profile)
    vault(g,profile)


def preserver(g,p):
    with g.frame(p):
        g.box((-.078,0.,.213),(.169,.234,.437),ANCHOR,.017,skip=(X,))
        if not g.mid:
            disc(g,-.184,0.,0.,.392,BUOY,7)
            return
        c=(-.173,0.,0.)
        g.loop(c,X,.373,.108,SIGNAL,24 if g.near else 11,7 if g.near else 4)
        if g.near:
            for i in range(4):
                t=i*pi*.5+.279
                g.loop(c,X,.373,.119,BONE,4,8,t-.213,t+.213)
                pts=[]
                for j in range(5):
                    a=t+j*pi/8.
                    r=.399+.184*sin(j*pi/4.)
                    pts.append((-.181,r*cos(a),r*sin(a)))
                g.cable(pts,.017,LIME,5)
            g.box((-.146,.0,.494),(.343,.134,.093),STEEL,.014)


def embark(g):
    with g.frame((X0,5.741,2.184)):
        preserver(g,ZERO)
        if g.mid:
            g.box((-.061,.0,-.771),(.141,1.611,.431),ANCHOR,.024)
            text(g,-.136,0.,-.771,'PUERTO',.173,SALT,1.924,4.267)
    if g.mid:
        with g.frame((X0-.161,-3.217,1.937)):
            g.box((0.,0.,0.),(.122,.516,.694),SUNFLOWER,.013)
            if g.near:
                packet(g,-.064,.0,.073,.204,ANCHOR,PORT)
                text(g,-.066,.0,-.141,'01',.105,ANCHOR,2.681,4.019)
        with g.frame((X0+T+.014,-3.161,2.047),180):
            postcard(g,(.0,0.,0.),.728,.917)
        with g.frame((X0+T+.012,5.841,2.023),180):
            timetable(g,False)


def timetable(g,large=True):
    """Enameled board with individually slotted, light-on-dark split flaps."""
    w=3.607 if large else 2.013
    h=2.042 if large else 1.527
    g.box((-.064,.0,.0),(.138,w,h),ANCHOR,.022)
    if not g.mid:return
    g.sign(-.137,.0,h*.314,w-.081,h*.294,SUNFLOWER)
    if not g.near:
        packet(g,-.139,0.,h*.313,.446,PORT,BUOY)
        return
    if large:
        text(g,-.139,-.461,.659,'SALIDAS',.329,ANCHOR,2.137,3.407)
        packet(g,-.141,1.167,.661,.497,GROTTO,BONE)
        rows=[('08.15','MIRALUZ','1'),('09.20','PLAYA','2'),('10.30','FARO','2'),('11.00','PUERTO','1')]
        for i,(time,place,pier) in enumerate(rows):
            z=.144-.296*i
            g.box((-.148,0.,z),(.034,w-.14,.274),TIDEPOOL,skip=(X,))
            text(g,-.169,-1.082,z,time,.174,SUNSET,1.863,3.332)
            text(g,-.169,.126,z,place,.174,SUNDIAL,1.729,3.472)
            g.sign(-.169,1.268,z,.046,.179,PORT)
            text(g,-.172,1.474,z,pier,.156,NEPTUNE,2.141,3.307)
            g.sign(-.173,0.,z,w-.156,.009,TIDEPOOL)
            g.sign(-.168,-1.612,z,.093,.081,SIGNAL if i==0 else KELP)
        g.sign(-.142,0.,-.916,3.369,.037,SALT)
    else:
        text(g,-.139,.0,.494,'HORARIO',.18,ANCHOR,2.027,3.718)
        for i,time in enumerate(('08.15','09.20','10.30','11.00')):
            z=.097-.201*i
            g.sign(-.142,.0,z,1.797,.171,TIDEPOOL)
            text(g,-.147,.0,z,time,.107,NEPTUNE,2.135,4.289)
            for s in BOTH:
                g.sign(-.146,s*.622,z,.273,.024,SALT)


def arrival(g):
    with g.frame((X1-T,-4.711,2.241)):
        timetable(g)
    if g.near:
        with g.frame((X1-T-.018,5.444,2.031)):
            crossing_map(g)
        with g.frame((X1,5.31,2.13),180):
            preserver(g,ZERO)
            for s in BOTH:
                round_light(g,-.061,s*.926,.095,.257)
        with g.frame((X1,-4.753,2.301),180):
            text(g,-.046,.0,.178,'ISLAS',.65,SUNDIAL,2.471,4.173,1.116,.497)
            wake(g,(-.043,0.,-.397),3.19,.073,SUNFLOWER)
    if g.mid:
        with g.frame((X1-T-.053,-4.744,FLOOR)):
            slat_rack(g)


def crossing_map(g):
    """Painted map with a chain of cays and dotted crossings."""
    g.box((-.073,0.,.0),(.146,2.298,1.969),PORT,.023)
    g.sign(-.152,.0,.0,2.161,1.833,SALT)
    g.sign(-.154,.0,.0,2.061,1.739,SHADEBLUE)
    cmap=[(-.697,.367),(-.088,.541),(.713,.197),(.133,-.361),(-.483,-.194)]
    for i,(y,z) in enumerate(cmap):
        r=.117+.06*noise(i,3)
        coords=[]
        for j in range(11):
            a=tau*j/11
            s=r*(.632+.553*noise(i,j,5))
            coords.append((y+s*cos(a),z+s*sin(a)))
        for j in range(11):
            g.ink(-.157,[(y,z),coords[j-1],coords[j]],SALT)
        disc(g,-.161,y,z,.041,SIGNAL,8)
        u,v=cmap[i-1]
        for j in range(4):
            t=(j+1)*.201
            disc(g,-.164,y+(u-y)*t,z+(v-z)*t,.016,SUNFLOWER,6)
    text(g,-.166,.0,-.691,'LAS ISLAS',.122,SALT,1.891,4.051)
    packet(g,-.171,.106,.133,.244,WHITE,SUNFLOWER)


def slat_rack(g):
    # A shallow parcel rack tucked below the departures board.
    w=3.389
    volume(g,-.671,-.04,-.5*w,.5*w,0.,.824)
    for i in range(2):
        z=.193+.451*i
        g.box((-.361,0.,z),(.636,w,.081),ANCHOR,.014,skip=(X,))
        if g.near:
            for j in range(5):
                g.box((-.079-.129*j,0.,z+.047),(.105,w-.038,.037),TEAK.vary(i+j,.146),skip=(NZ,))
    for s in BOTH:
        y=s*(.5*w-.113)
        g.box((-.308,y,.372),(.477,.091,.742),WHEEL,skip=(NZ,))
        if g.near:
            g.box((-.386,y,.781),(.71,.127,.072),SUNFLOWER,.013)


def folded_seat(g,y,m):
    """A formed, thickened polypropylene shell with a rounded front return."""
    path=[(-.329,.431),(-.283,.501),(-.187,.505),(.063,.452),
          (.144,.498),(.177,.571),(.189,.736),(.27,.956),(.33,.995)]
    # Rail profile offset to the outside of the bend, from toe to crest.
    sizes=[(.034,-.012),(.021,-.039),(.007,-.048),(.016,-.051),
           (.039,-.026),(.051,-.017),(.054,-.011),(.047,-.021),(.013,-.042)]
    def at(i,s,back):
        x,z=path[i]
        dx,dz=sizes[i]
        half=.259-.038*max(.0,(z-.691)/.3)
        return x+back*dx,y+s*half,z+back*dz
    for i in range(len(path)-1):
        for b in (0,1):
            q=[at(i,-1,b),at(i+1,-1,b),at(i+1,1,b),at(i,1,b)]
            g.poly(q,m if not b else m.tint(.742),mul(unit(cross(sub(q[1],q[0]),Y)),1-2*b))
        for s in BOTH:
            g.poly([at(i,s,0),at(i+1,s,0),at(i+1,s,1),at(i,s,1)],m.tint(.811),mul(Y,s))
    for k in (0,-1):
        g.poly([at(k,-1,0),at(k,-1,1),at(k,1,1),at(k,1,0)],m,NX if not k else X)
    g.box((.0,y,.371),(.453,.296,.113),ANCHOR,skip=(Z,))
    with g.frame((.214,y,.829),pitch=-18):
        g.sign(-.009,0.,.0,.319,.047,m.tint(.726))


def seats(g,n,seed):
    stride=.612
    w=n*stride
    volume(g,-.313,.303,-w*.5,w*.5,0.,.886)
    if not g.near:
        g.box((0.,0.,.421),(.622,w,.143),POLY,skip=(NZ,))
        g.box((.256,.0,.657),(.138,w-.031,.551),POLY,skip=(NZ,))
        if g.mid:
            g.box((-.014,.0,.277),(.169,w-.301,.543),ANCHOR,skip=(NZ,))
        return
    g.box((-.043,.0,.346),(.132,w,.129),ANCHOR)
    for i in range(n):
        y=(i+.5-.5*n)*stride
        col=MUSTARD if i==seed else POLY.vary(i+seed,.219)
        folded_seat(g,y,col)
    for s in BOTH:
        y=s*(.5*w-.426)
        g.box((.0,y,.029),(.574,.173,.059),PORT,.009,skip=(NZ,))
        g.beam((.13,y,.041),(-.061,y,.315),.124,.124,WHEEL)
        g.beam((-.21,y,.041),(-.061,y,.315),.118,.109,WHEEL)
        a=s*(.5*w-.024)
        g.box((-.048,a,.527),(.119,.067,.407),WHEEL)
        g.box((-.068,a,.697),(.539,.088,.093),ANCHOR,.031)


def seating(g):
    for i,x in enumerate((-2.599,3.141)):
        with g.frame((x,Y0+T+.61,FLOOR),270):
            seats(g,4,1+i)
    with g.frame((.107,1.348,FLOOR),90):
        seats(g,5,3)
    if g.mid:
        with g.frame((.281,Y0,0.),90):
            for s in BOTH:
                if g.near:
                    lantern(g,.007,1.528*s,2.264,PORT)
                g.box((-.031,1.499*s,1.616),(.121,.511,.263),ANCHOR,.021)
                if g.near:text(g,-.108,1.499*s,1.616,'A1',.134,SALT,2.671,3.364)


def billets(g,v,s):
    x=-.471
    top=1.114
    # Return flanges and a partition between adjacent service windows.
    g.box((.011,v,.537),(.836,2.405,1.067),PORT,.023)
    g.box((0.,v,1.071),(1.003,2.478,.086),BONE,.017)
    g.box((.0,v,2.612),(.733,2.444,.451),ANCHOR,.021)
    if not g.near:
        g.box((.079,v,1.843),(.051,2.344,1.067),GLAZE)
        return
    for j in range(12):
        y=v+(j-5.5)*.192
        g.box((-.421,y,.524),(.056,.179,.821),ROYAL.vary(j,.096),skip=(X,NZ,Z))
    g.box((-.443,v,.919),(.067,2.389,.082),SUNFLOWER,skip=(X,))
    g.box((-.408,v,.116),(.124,2.402,.187),ANCHOR,skip=(X,NZ))
    g.sign(-.371,v,2.632,2.213,.316,BONE)
    g.sign(-.374,v-.817,2.632,.293,.311,SUNFLOWER)
    text(g,-.381,v-.817,2.631,'1' if s<0 else '2',.193,ANCHOR,2.53)
    text(g,-.379,v+.172,2.629,'BILLETES',.171,ANCHOR,2.12,3.287)
    # Dark, back-painted glazing around the open service hatch.
    for sign in BOTH:
        y=v+sign*.787
        g.box((.084,y,1.752),(.073,.733,1.272),GLAZE)
        g.box((.061,v+sign*.407,1.748),(.127,.062,1.293),WHEEL,skip=(NZ,Z))
        for j in range(3):
            g.sign(.032,y,1.451+j*.065,.674,.031,BONE)
    if s>0:
        g.box((.081,v,1.97),(.055,.768,.813),WHEEL)
        for i in range(9):
            g.box((.043,v,1.532+i*.098),(.03,.772,.049),IRON,skip=(X,))
        g.box((.082,v,1.527),(.164,.846,.081),SUNFLOWER)
        g.box((-.229,v-.421,1.204),(.027,.554,.184),SIGNAL,.008)
        text(g,-.249,v-.421,1.215,'CERRADO',.063,BONE,1.663,2.417)
    else:
        g.box((.081,v,2.217),(.055,.768,.339),SKY)
        g.box((.061,v,2.042),(.119,.81,.051),ANCHOR)
        g.box((-.12,v+.024,1.129),(.613,.613,.026),STEEL,.013)
        g.face((-.108,v+.024,1.144),(.496,0.,0.),(0.,.536,0.),TIDEPOOL,Z)
        for i in range(3):
            with g.frame((-.237,v+.041,1.147+i*.004),yaw=11*i-34,pitch=-90):
                g.sign(.0,.0,.0,.233,.097,BONE)
                g.sign(-.001,-.077,.0,.041,.092,SUNFLOWER)
                g.sign(-.001,.031,.011,.106,.039,PORT)


def tickets(g):
    with g.frame((.075,4.839,FLOOR),90):
        volume(g,-.462,.491,-2.564,2.564,0.,1.126)
        volume(g,-.046,.169,-2.513,2.513,1.127,2.817)
        for s in BOTH:
            billets(g,s*1.243,s)
        for i in range(3):
            v=2.493*(i-1)
            g.box((.019,v,1.417),(.482,.131,2.833),ANCHOR,skip=(NZ,))
            if g.near:
                g.box((-.249,v,1.836),(.085,.163,1.057),SUNFLOWER,.012)
                g.box((-.188,v,2.626),(.41,.174,.417),PORT)
        if g.mid:
            g.box((0.,0.,2.876),(.747,5.324,.114),SUNFLOWER,.016)
            if g.near:
                for s in BOTH:
                    g.box((-.276,s*1.249,2.373),(.089,2.164,.036),NEPTUNE,skip=(Z,))
    if g.near:
        for i in range(6):
            with g.frame((.18+(-2.01+.804*i),3.322,FLOOR+.003),yaw=90,pitch=-90):
                g.sign(.0,.0,.0,.518,.067,SUNFLOWER)
        with g.frame((.141,2.885,FLOOR+.003),yaw=90,pitch=-90):
            text(g,.0,0.,0.,'FILA',.264,ANCHOR,2.179,3.91)


def floor_guides(g):
    if not g.near:return
    y=FRONT[0]
    for s in BOTH:
        u=y+.89*s
        line_floor(g,-5.737,5.73,u,.116,PORT)
        line_floor(g,-5.737,5.73,u+s*.13,.051,SUNFLOWER)
        for j in range(9):
            x=-5.219+1.293*j
            line_floor(g,x-.236,x+.236,u,.079,BONE,FLOOR+.005)
    for x in (-5.309,4.614):
        with g.frame((x,y,FLOOR+.003),pitch=-90):
            packet(g,.0,.0,.0,.633,PORT,BUOY)
            wake(g,(-.002,0.,-.289),1.144,.034,PORT)


def mariner(g):
    if not g.near:return
    # Hinged service panel facing the clock movement.
    with g.frame((X0+.843,4.914,5.569),180):
        g.box((-.038,.0,.0),(.103,1.087,.67),PORT,.037)
        for v in (-.039,.039):
            g.box((-.094,v,.0),(.024,.031,.509),ANCHOR)
        for i in range(5):
            for s in BOTH:
                g.box((-.104,.294*s,.219-.107*i),(.061,.368,.042),WHEEL,skip=(X,NZ))
        for s in BOTH:
            for t in BOTH:
                disc(g,-.104,s*.47,t*.257,.016,BONE,6)
    # Backlit swing sign suspended from a tie beam above the main aisle.
    with g.frame((1.522,FRONT[0],3.069)):
        for s in BOTH:
            g.cyl((.0,s*1.214,.0),(.0,s*1.214,.799),.017,ANCHOR,5)
        g.box((.0,.0,.0),(.147,2.895,.634),ANCHOR,.026)
        for i,title in ((0,'EMBARQUE'),(180,'ENTRADA')):
            with g.frame(yaw=i):
                g.sign(-.079,.0,.0,2.747,.487,PORT)
                g.sign(-.084,-1.056,.0,.539,.478,SUNFLOWER)
                packet(g,-.089,-1.051,.0,.198,ANCHOR,BONE)
                text(g,-.087,.287,.0,title,.218,SUNDIAL,1.937,4.269,1.009)


def ticket_office(g):
    if not g.near:return
    with g.frame((.075,4.839,FLOOR),90):
        # Ticket rolls on a desk spindle, geared punch and stamped counterfoil.
        x=.318
        g.box((x,.731,1.142),(.279,.381,.057),PORT,.013)
        for y in (.576,.886):
            g.box((x,y,1.223),(.077,.044,.194),ANCHOR)
        g.cyl((x,.564,1.286),(x,.91,1.286),.027,STEEL,7)
        for i in range(2):
            a=.618+.121*i
            g.cyl((x,a,1.286),(x,a+.107,1.286),.125,BOND,15)
            g.cyl((x,a+.026,1.286),(x,a+.048,1.286),.128,BUOY,15,caps=False)
        x=-.196
        g.box((x,.831,1.138),(.231,.264,.05),ANCHOR,.011)
        g.cyl((x,.831,1.149),(x,.831,1.237),.099,SIGNAL,12)
        g.cyl((x,.831,1.227),(x,.831,1.26),.072,BONE,12)
        g.cyl((x,.831,1.249),(x,.831,1.34),.043,SIGNAL,9,r2=.033)
        g.cyl((x,.831,1.322),(x,.831,1.382),.068,SIGNAL,9)
        for i in range(3):
            p=.29,1.706,1.117+.011*i
            with g.frame(p,yaw=31.316+11.73*i,pitch=-90):
                g.sign(.0,.0,.0,.329,.257,BOND)
                g.sign(-.002,.0,.067,.29,.076,PORT)
                packet(g,-.004,.0,.059,.074,SALT,BUOY)
                for j in range(3):
                    g.sign(-.003,0.,-.017-j*.031,.244,.011,TIDEPOOL)
        # Blue carbon copies, left in a brass organiser under the last window.
        g.box((.181,-1.614,1.323),(.191,.645,.308),ANCHOR,.011)
        for i in range(5):
            g.box((.183,-1.859+.122*i,1.312),(.166,.093,.376+.083*noise(i,92)),BONE.vary(i),skip=(NZ,))
        g.box((.286,-1.611,1.393),(.026,.679,.197),BRASS,.011)
    # Maritime colours and an assigned berth number behind the clerks.
    with g.frame((.086,Y1-T,1.483),90):
        g.box((-.091,.0,.0),(.179,2.745,.724),PORT,.024)
        text(g,-.184,.0,.089,'MUELLE 01',.193,SALT,2.154,4.793)
        wake(g,(-.188,.0,-.163),2.271,.038,SUNFLOWER)
