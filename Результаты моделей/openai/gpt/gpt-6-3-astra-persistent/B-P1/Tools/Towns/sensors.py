"""Instrument enclosure and independent masthead anemometer for APEX."""
from barometer import *

MX,MY,MP=ACCESSORIES['cups'][2]
MT_CROWN=12.127
BEARING=15.08
LEG=aged('d86036')
STRUT=aged('e6dec3')
ZINC=aged('698588')
ALLOY=Mat('98a7a5',.287,.811,.0,4,.647)
COPPER=Mat('aa734d',.337,.539,.0,4,.613)
HAZE=Mat('4e94af',.139,.623,.067,5)
PICKETS=timber('d4d4b8')
STILES=timber('8c9a89')
STONE=rock('737770')
FLINT=rock('868777')
BRIGHT=aged('f7f1cf')
REDWOOD=timber('8a5745')
DUST=plaster('aca184')
WEATHER=aged('347675')
TUNA_BLUE=aged('193b4a')
SKY=aged('366976')
ANCHORS=((6.934,2.117),(4.692,7.628),(1.593,1.849))


def hemisphere(g):
    """Thin spun scoop. The tangent at each lip matches the inside shell."""
    n=lod(g,13,7,5)
    def p(i,a,r):
        b=tau*i/n
        return (r*sin(a)*cos(b),-r*cos(a),r*sin(a)*sin(b))
    def normal(i,a,k):return mul(p(i,a,1.),k)
    for r,sign,col in ((.317,1.,TANGERINE),(.283,-1.,MONSOON)):
        if sign<0. and not g.mid:continue
        angles=[.068+(pi*.5-.068)*j/lod(g,5,2,2) for j in range(lod(g,5,2,2)+1)]
        for a,b in zip(angles,angles[1:]):
            for i in range(n):
                pairs=((i,a),(i+1,a),(i+1,b),(i,b))
                pts=[p(j,t,r) for j,t in pairs]
                norms=[normal(j,t,sign) for j,t in pairs]
                g.poly(pts,col,norms[0],[(j*tau*r/n,t*r) for j,t in pairs],norms)
        pts=[p(j,angles[0],r) for j in range(n)]
        g.poly(pts,col,mul(Y,-sign))
    if not g.mid:
        g.poly([p(j,.5*pi,.317) for j in range(n)],MONSOON,Y)
    else:
        for i in range(n):
            g.poly([p(j,.5*pi,r) for j,r in ((i,.317),(i+1,.317),(i+1,.283),(i,.283))],STRUT,Y)
    if g.near:g.loop((.0,.0,.0),Y,.301,.021,SILVERY,n,5)


def cups(g):
    """Three cups share one Z pivot. All paired metalwork turns as a unit."""
    g.part()
    n=lod(g,14,7,4)
    cylinder(g,.0,.0,.0,.479,.203,ALLOY,n)
    g.cyl((.0,.0,.461),(.0,.0,.71),.196,TANGERINE,n,r2=.074)
    if g.mid:cylinder(g,.0,.0,.192,.408,.219,MONSOON,n)
    for k in range(3):
        with g.frame(yaw=120*k):
            with g.frame((1.028,.116,.389)):hemisphere(g)
            g.beam((.166,.0,.313),(.781,.0,.369),.061,.059,STRUT)
            if g.near:
                g.cyl((.643,.0,.353),(.791,.0,.369),.047,TITANIUM,7)
                g.cyl((.198,.0,.317),(.317,.0,.326),.054,ALLOY,7)


def pad(g):
    g.part('base','base')
    rim=slab(g,8.231,8.572,1.683,FLOOR,1.402,DUST,STONE,n=6,grid=1.931)
    supplies(g,'gauge')
    roots(g)
    if not g.mid:return
    g.face((.0,.0,.174),(16.453,0.,0.),(.0,2.846,.0),PIAZZA,Z,grid=1.449)
    for s in BOTH:
        y=s*4.944
        g.face((.0,y,.174),(2.764,0.,0.),(.0,7.031,.0),PIAZZA,Z,grid=1.519)
    if not g.near:return
    pinstripe(g,rim,.177,-.239,.054,TUFF)
    for s in BOTH:
        for k in range(13):
            d=(k-6)*1.162
            g.face((d,s*1.231,.176),(1.098,0.,0.),(.0,.038,.0),TIDEWATER,Z)
            g.face((s*1.231,d,.177),(.038,0.,0.),(.0,1.092,.0),TIDEWATER,Z)
        for k in BOTH:
            x,y=s*4.651,k*4.844
            g.face((x,y,.173),(5.754,0.,0.),(.0,6.237,.0),FLINT,Z,grid=1.481)
            path=rounded_outline(x-2.773,x+2.773,y-3.011,y+3.011,.477,4)
            pinstripe(g,path,.175,.0,.038,DUST)
        for i in range(6):
            n=s*(i+1)*1.158
            g.face((n,.0,.178),(.017,0.,0.),(.0,2.394,.0),TUFF,Z)
            g.face((.0,n,.179),(2.383,.0,.0),(.0,.017,.0),TUFF,Z)
    with g.frame((0.,0.,.179),pitch=-90):
        badge(g,.0,.0,.0,1.558,TUNA_BLUE,TANGERINE)


def mast(g):
    g.part('mast','wall')
    x,y=MX,MY
    n=lod(g,13,7,4)
    with g.frame((x,y,.0)):
        rim=rounded(g,-1.152,1.152,-1.126,1.126,FLOOR-.027,.561,.269,TUFF,4,True)
        cylinder(g,.0,.0,.543,.704,1.023,WEATHER,n)
        if g.mid:ribbon(g,rim,.263,.379,-.004,.037,STRUT,closed=False)
        height=MT_CROWN
        level=9
        def rail(i,j):
            t=tau*i/3.+.4843
            k=j/level
            r=.82-.498*k
            return r*cos(t),r*sin(t),.559+(height-.559)*k
        oriented(g,(.0,.0,3.291),(1.274,1.231,5.501))
        oriented(g,(.0,.0,9.048),(.776,.784,6.087))
        oriented(g,(.0,.0,13.544),(.302,.295,3.072))
        for i in range(3):
            a=rail(i,0)
            if g.near:
                cylinder(g,a[0],a[1],.681,.866,.167,TITANIUM,9)
                cylinder(g,a[0],a[1],.827,.916,.141,TANGERINE,9)
            if not g.mid:
                g.beam(a,rail(i,level),.149,.124,STRUT if i==0 else LEG)
                continue
            for j in range(level):
                start,stop=rail(i,j),rail(i,j+1)
                col=LEG if (j//2)%2==0 else RIME
                if g.near:g.cyl(start,stop,.073,col,7,caps=False)
                else:g.beam(start,stop,.118,.123,col)
                low,high=rail(i+1,j),rail(i+1,j+1)
                if g.near:
                    g.beam(start,high,.049,.043,TITANIUM if j%2 else FOG)
                    g.beam(low,stop,.063,.071,col)
                    g.beam(stop,high,.089,.092+.004*i,STRUT)
                else:
                    g.beam(start,high,.068,.071,col)
        cylinder(g,.0,.0,height-.137,height+.193,.421,TUNA_BLUE,n)
        g.cyl((.0,.0,height+.17),(.0,.0,13.161),.314,STRUT,n,r2=.146)
        cylinder(g,.0,.0,13.159,14.631,.114,TANGERINE,n)
        cylinder(g,.0,.0,14.598,BEARING,.123,TITANIUM,n)
        if g.mid:
            cylinder(g,.0,.0,14.838,15.071,.177,WEATHER,n)
            cylinder(g,.0,.0,13.628,14.151,.124,STRUT,n)
            g.box((.0,.0,12.936),(2.772,.129,.125),FOG)
            for s in BOTH:
                g.beam((s*.063,.0,12.348),(s*1.112,.0,12.967),.058,.061,LEG)
                cylinder(g,s*1.264,.0,12.866,13.167,.098,TUNA_BLUE,7)
                cylinder(g,s*1.264,.0,13.153,13.439,.067,OBSTRUCTION,7)
        if g.near:
            for k in BOTH:
                def stile(j):
                    p=lerp(rail(1,j*.248),rail(2,j*.248),.5)
                    return (p[0]+k*.098,p[1]-k*.182,.716+.316*j)
                g.beam(stile(-.1),stile(35.5),.041,.039,TITANIUM)
            for i in range(36):
                h=.737+.316*i
                a,b=rail(1,i*.248),rail(2,i*.248)
                u,v,_=lerp(a,b,.5)
                g.beam((u+.108,v-.203,h),(u-.108,v+.203,h),.043,.044,MERCURY)
            g.cyl((-.0,.0,.696),(.0,.0,height-.058),.101,AERIE,9,caps=False)
            g.box((-.878,-.041,1.563),(.361,.813,1.039),SKY,.041)
            g.sign(-1.063,-.041,1.575,.701,.916,RIME)
            text(g,-1.067,-.041,1.854,'VIENTO',.105,INKBLUE,1.73,3.781)
            clock_face(g,-1.068,-.041,1.487,.25,81,'MS')
        for k,(u,v) in enumerate(ANCHORS):
            x0,y0=u-x,v-y
            if g.mid:
                g.cyl((.0,.0,10.719),(x0,y0,.423),.023 if g.near else .046,ALLOY,5,caps=False)
                g.box((x0,y0,.357),(.534,.532,.412),TUFF,.048,solid=True,skip=(NZ,))
                if g.near:
                    a=(x0,y0,.386)
                    b=(.0,.0,10.719)
                    g.cyl(lerp(a,b,.02),lerp(a,b,.152),.069,TANGERINE,7)
                    g.cyl(lerp(a,b,.071),lerp(a,b,.11),.074,STRUT,7)
                    g.cyl(lerp(a,b,.143),lerp(a,b,.178),.043,TITANIUM,7)


def louvre(g,p,yaw,open_panel=False):
    """White double-louvred thermometer shelter on a timber trestle."""
    with g.frame(p,yaw=yaw):
        volume(g,-.601,.601,-.844,.844,.0,2.427)
        g.box((.0,.0,.061),(1.428,2.047,.139),TUFF,skip=(NZ,))
        for s in BOTH:
            for j in BOTH:
                g.beam((.531*s,.792*j,.107),(.441*s,.656*j,1.261),.106,.102,STILES)
            if g.near:
                g.beam((-.527,s*.774,.28),(.447,s*.662,1.116),.059,.063,WEATHER)
                g.beam((.534,s*.778,.28),(-.447,s*.662,1.116),.049,.056,PICKETS)
        g.box((.0,.0,1.154),(1.257,1.783,.127),STILES)
        g.box((.0,.0,1.717),(.991,1.381,1.06),STILES if g.near else PICKETS)
        g.box((.0,.0,2.281),(1.361,1.914,.162),PICKETS,.028)
        if not g.mid:return
        g.box((.0,.0,2.406),(1.47,1.977,.103),WEATHER,.021)
        if g.near:
            for i in range(-4,5):g.face((.0,.221*i,2.462),(1.441,.0,.0),(.0,.012,.0),TUNA_BLUE,Z)
            g.box((.0,.0,2.502),(1.481,.112,.087),RIME,skip=(NZ,))
        for k in range(4):
            x=.565 if k%2==0 else .798
            half=.832 if k%2==0 else .56
            with g.frame(yaw=90*k):
                g.sign(-x+.024,.0,1.719,2*half,1.071,MONSOON)
                for s in BOTH:
                    g.box((-x+.031,s*(half-.071),1.713),(.107,.112,1.089),PICKETS,skip=(NZ,Z))
                if not g.near:
                    g.sign(-x,.0,1.744,2*half-.176,.976,PICKETS)
                    continue
                if k==0 and open_panel:
                    instruments(g,x)
                    continue
                for j in range(10):
                    u=1.234+j*.101
                    with g.frame((-x-.037,.0,u),pitch=36.824):
                        g.box((.0,.0,.0),(.186,2*half-.188,.044),PICKETS.vary(j+k,.071),skip=(X,))
                g.box((-x-.084,.0,1.71),(.048,.072,.984),PICKETS,skip=(NZ,Z))
                for i in BOTH:
                    g.box((-x-.041,i*(half-.041),1.722),(.068,.063,.982),STILES,skip=(NZ,Z))
        if g.near:
            g.sign(-.634,.0,1.151,1.146,.089,SKY)
            text(g,-.636,.0,1.15,'METEO 03',.062,STRUT,1.712,5.992)


def instruments(g,x):
    g.sign(-x,.0,1.726,1.452,1.047,MONSOON)
    for k in range(3):
        y=(k-1)*.233-.316
        g.sign(-x-.004,y,1.699,.183,.862,ALABASTER)
        g.box((-x-.021,y,1.691),(.029,.032,.729),ALLOY)
        g.sign(-x-.039,y,1.499+.049*k,.016,.349+.098*k,RUBY)
        for j in range(11):
            g.sign(-x-.007,y+.052,1.373+j*.063,.044 if j%2==0 else .029,.009,INKBLUE)
        disc(g,-x-.043,y,1.346,.046,COPPER,10)
    clock_face(g,-x-.005,.357,1.857,.296,121,'RH',ALABASTER)
    g.sign(-x-.003,.357,1.385,.592,.197,STILES)
    text(g,-x-.007,.351,1.383,'HUMEDAD',.071,MONSOON,1.733,4.573)


def sunshine(g):
    """Brass sunshine recorder, curved recording card and a polished glass ball."""
    with g.frame((-5.524,-5.537,FLOOR),yaw=137.):
        n=lod(g,16,8,5)
        oriented(g,(.0,.0,.969),(.993,1.297,1.938))
        cylinder(g,.0,.0,.0,.271,.767,TUFF,n)
        g.cyl((.0,.0,.233),(.0,.0,1.076),.342,STRUT,n,r2=.244)
        cylinder(g,.0,.0,1.026,1.149,.524,ALLOY,n)
        cylinder(g,.0,.0,1.113,1.216,.561,COPPER,n)
        with g.frame((.0,.0,1.716),roll=17.032):
            lens(g,n)
            for s in BOTH:g.cyl((.0,s*.313,.0),(.0,s*.551,.0),.071,COPPER,7)
            if g.mid:
                track=circular(.0,.0,.574,-1.471,1.471,14 if g.near else 5)
                ribbon(g,track,-.137,.137,-.021,.021,COPPER,closed=g.near)
                if g.near:
                    edge(g,track,-.088,.088,-.03,ALABASTER,True)
                    for i,p in enumerate(track):
                        with g.frame(station(p,.0,-.032),yaw=math.degrees(math.atan2(p[3],p[2]))):
                            g.sign(-.001,.0,.0,.007,.13 if i%2 else .081,INKBLUE)
                    g.loop((.0,.0,.0),X,.511,.047,COPPER,21,6,start=-.25*pi,end=1.237*pi)
            if g.near:
                for s in BOTH:
                    g.beam((.11,.014,-.614),(.0,s*.561,.0),.091,.082,COPPER)
                    g.cyl((.0,.532*s,.0),(.0,.624*s,.0),.109,TITANIUM,10)
                    g.cyl((.0,.611*s,.0),(.0,.65*s,.0),.071,SILVERY,9)
        if g.near:
            for i in range(12):
                with g.frame(yaw=30*i):cylinder(g,.0,.481,1.199,1.247,.039,TITANIUM,6)
            g.box((-.322,.0,.671),(.131,.639,.289),TUNA_BLUE,.017)
            text(g,-.39,.0,.674,'SOL',.157,STRUT,1.71,5.311)


def rain(g,x,y,h):
    with g.frame((x,y,FLOOR)):
        n=lod(g,16,9,5)
        oriented(g,(.0,.0,.5*h),(.792,.781,h))
        cylinder(g,.0,.0,.0,.237,.531,TUFF,n)
        cylinder(g,.0,.0,.233,.434,.316,WEATHER,n)
        cylinder(g,.0,.0,.42,h-.479,.281,ALLOY,n)
        g.cyl((.0,.0,h-.473),(.0,.0,h),.28,COPPER,n,r2=.477,caps=False)
        if not g.mid:return
        cylinder(g,.0,.0,h-.561,h-.379,.303,WEATHER,n)
        # Reverse the inner cone so a view from above sees its inside.
        g.cyl((.0,.0,h),(.0,.0,h-.412),.433,STRUT,n,r2=.109,caps=False)
        cylinder(g,.0,.0,h-.506,h-.457,.173,OBSIDIAN,n)
        if not g.near:return
        g.loop((.0,.0,h),Z,.459,.037,SILVERY,16,5)
        g.box((-.279,.0,.451+(h-1.11)*.5),(.073,.21,h-1.097),SKY,skip=(X,))
        g.sign(-.321,.0,.441+(h-1.11)*.5,.161,h-1.183,ALABASTER)
        for k in range(13):g.sign(-.323,.0,.509+k*(h-1.317)/12.,.113 if k%2 else .079,.012,MONSOON)


def field(g):
    g.part('screens','wall')
    louvre(g,(-5.939,3.452,FLOOR),180.,True)
    louvre(g,(-2.893,6.541,FLOOR),90.,False)
    g.part('instruments','wall')
    sunshine(g)
    rain(g,4.889,-4.821,2.126)
    rain(g,4.714,-6.881,1.768)
    if g.mid:
        with g.frame((5.927,-5.618,FLOOR)):
            oriented(g,(.0,.0,.609),(.527,1.298,1.218))
            g.box((.0,.0,.634),(.514,1.235,1.216),WEATHER,.027)
            g.box((.0,.0,1.241),(.607,1.347,.134),RIME,.021)
            if g.near:
                for p,y,s in ((4.889,-4.821,1.),(4.714,-6.881,-1.)):
                    v=y+5.618
                    points=[(p-5.927,v,.311),(-.143,v,.311),(-.044,v-.039*s,.311),(.0,v-.123*s,.311),(.0,s*.394,.311)]
                    g.cable(points,.047,ALLOY,7)
                    g.cyl((.0,s*.613,.311),(.0,s*.688,.311),.077,FOG,8)
                readout(g,-.259,.0,.874,1.089,.498,3,1)
                g.sign(-.26,.0,.348,1.05,.377,TUNA_BLUE)
                text(g,-.263,.0,.364,'LLUVIA',.133,RIME,1.792,4.47)


def perimeter(g):
    """Four open gates and waist-height marks at the edge of the survey pad."""
    g.part('fence','wall')
    dx,dy=7.788,8.018
    for s,k in product(BOTH,repeat=2):
        x,y=s*dx,k*dy
        track=[(x,k*1.873,s,.0),(x,y-k*1.282,s,.0)]
        p1,p2=(x,y-k*1.282),(x-s*1.282,y)
        diagonal=line(p1,p2,normal=(s*.7071,k*.7071))
        second=[(*p2,.0,k),(s*1.822,y,.0,k)]
        for segment in (track,diagonal,second):
            a,b=station(segment[0],FLOOR),station(segment[1],FLOOR)
            chords(g,segment,FLOOR,1.217,.118)
            g.beam(add(a,(.0,.0,.943)),add(b,(.0,.0,.943)),.119,.181 if segment is diagonal else .174,WEATHER)
            if not g.mid:
                for p in ((a,b) if segment is second else (a,)):
                    g.box(add(p,(.0,.0,.507)),(.156,.152,1.015),STILES,skip=(NZ,Z))
                continue
            n=ceil(math.dist(a,b)/2.111)
            for i in range(n+int(segment is second)):
                p=lerp(a,b,i/n)
                g.box(add(p,(.0,.0,.511)),(.11,.11,1.018),STILES,skip=(NZ,Z))
                if g.near:
                    g.box(add(p,(.0,.0,.135)),(.191,.197,.279),TUFF,skip=(NZ,))
                    g.box(add(p,(.0,.0,1.038)),(.149,.15,.077),RIME,skip=(NZ,))
            if g.near:
                g.beam(add(a,(.0,.0,.446)),add(b,(.0,.0,.446)),.068,.117 if segment is diagonal else .111,STILES)
                g.beam(add(a,(.0,.0,.249)),add(b,(.0,.0,.249)),.026,.03 if segment is diagonal else .028,TITANIUM)
    for s in BOTH:
        y=s*1.816
        g.box((-7.654,y,1.82),(.193,.217,3.344),TUNA_BLUE,solid=True,skip=(NZ,))
        if g.near:
            g.box((-7.654,y,.709),(.292,.307,1.124),WEATHER,.021,skip=(NZ,))
            g.box((-7.654,y,2.14),(.24,.247,.828),LEG)
            g.sign(-7.779,y,2.156,.116,.519,STRIP)
    g.box((-7.649,.0,3.066),(.329,4.679,.888),TUNA_BLUE,.051,solid=True)
    if g.mid:
        g.box((-7.644,.0,3.491),(.537,4.869,.082),STRUT,skip=(NZ,))
        text(g,-7.816,.0,3.13,'INSTRUMENTOS',.246,ALABASTER,1.824,5.248)
        g.sign(-7.816,.0,2.818,4.213,.072,TANGERINE)
    if g.near:
        for i in BOTH:fastener(g,-7.818,i*2.176,3.086,.041)
        with g.frame((-7.42,.0,3.132),yaw=180):
            autograph(g,.049,.0,.0,.408)


def gauge(g):
    pad(g)
    mast(g)
    field(g)
    perimeter(g)


def lens(g,n):
    """Continuous glass normals hold the small highlight across latitudes."""
    m=lod(g,11,5,4)
    for i in range(m):
        a,b=pi*(.018+.964*i/m),pi*(.018+.964*(i+1)/m)
        def normal(j,t):return (sin(t)*cos(tau*j/n),sin(t)*sin(tau*j/n),-cos(t))
        for j in range(n):
            ids=((j,a),(j+1,a),(j+1,b),(j,b))
            norms=[normal(k,t) for k,t in ids]
            pts=[mul(u,.332) for u in norms]
            g.poly(pts,HAZE,norms[0],[(.332*tau*k/n,.332*t) for k,t in ids],norms)
    for t,s in ((pi*.018,NZ),(pi*.982,Z)):
        pts=[mul(normal(j,t),.332) for j in range(n)]
        g.poly(pts,HAZE,s,[p[:2] for p in pts])


def roots(g):
    """Small tufts of reeds take root at expansion joints and post feet."""
    if not g.near:return
    from verge import grass
    for i,(x,y) in enumerate(((-6.839,5.864),(-7.474,6.11),(-7.403,-5.413),(5.774,-7.428),
                               (6.491,-7.482),(6.972,6.74),(-3.871,-7.778),(1.91,-7.476),
                               (7.21,2.973),(6.916,3.051),(-6.481,3.116),(-7.623,-5.838))):
        grass(g,(x,y,FLOOR+.026),.281+.467*noise(37,i),541+i)
