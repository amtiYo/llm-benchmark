"""Roadside transit furniture. Local -X faces the street."""
from forge import *
from deco import rounded,volume,circular,edge,ribbon
from stencil import text,arrow,plate
from fallen import flyer,fallen_leaf,grit
from pavement import fissure

SEA=aged('237b7a')
STEEL_BLUE=aged('42585b')
CORRODED=aged('9c5935')
OXIDE=aged('76513e')
FENNEL=aged('d99b3a')
ICE=aged('dfd7b6')
TIMBER=timber('9b6b47')
BASE=plaster('aca896')
INKY=Mat('23373c',.718,.014,tex=1,scale=1.331)
CARD=Mat('efe4c5',.731,.017,tex=1,scale=1.61)
ORANGE_INK=Mat('d96836',.696,.021,tex=1,scale=1.743)
DEEP_INK=Mat('24545a',.791,.031,tex=1,scale=1.427)
BLUE_INK=Mat('458987',.678,.014,tex=1,scale=1.134)
SUN=Mat('e6a543',.613,.012,tex=1,scale=1.271)
WINDOW=Mat('3d7982',.173,.541,tex=5)
MIRROR=Mat('3e6269',.259,.439,tex=5)
GLINT=Mat('a7d2c7',.274,.417,tex=5)
STOP=.116


def disc(g,x,y,z,r,m,n=12):
    g.ink(x,[(y+r*cos(i*tau/n),z+r*sin(i*tau/n)) for i in range(n)],m)


def bus_mark(g,x,y,z,scale,body,ink):
    """A painted transit pictogram centred on the pole badge."""
    w=scale
    g.sign(x,y,z,w*.771,w*.754,body)
    if g.mid:
        g.sign(x-.004,y,z+w*.049,w*.647,w*.337,ink)
        g.sign(x-.004,y,z+w*.287,w*.376,w*.071,ink)
        for side in BOTH:
            g.sign(x-.002,y+w*.247*side,z-w*.407,w*.163,w*.124,body)
            disc(g,x-.004,y+w*.239*side,z-w*.239,w*.071,ink,7)


def badge(g):
    x,y=-.779,-2.427
    z=3.339
    n=21 if g.near else 11
    g.cyl((x,y,-.066),(x,y,z),.069,FENNEL,8)
    volume(g,x-.099,x+.099,y-.099,y+.099,.061,z)
    if g.mid:
        g.cyl((x,y,.079),(x,y,.257),.134,OXIDE,9,.089)
        for i in range(3):
            h=.367+i*.217
            g.cyl((x,y,h),(x,y,h+.128),.076,STEEL_BLUE,8,caps=False)
    with g.frame((x,y,z),yaw=90):
        g.cyl((-.087,0,0),(.087,0,0),.418,FENNEL,n)
        for side in BOTH:
            with g.frame(yaw=180 if side>0 else 0):
                disc(g,-.089,0,0,.359,DEEP_INK,n)
                bus_mark(g,-.096,0,.015,.554,ICE,DEEP_INK)
                if g.near:
                    g.scuff(-.103,0,.018,.582,.603,CARD,27,6)
    if g.mid:
        with g.frame((x,y,1.581)):
            g.box((-.073,0,0),(.124,.416,.721),STEEL_BLUE,.021)
            g.sign(-.141,0,0,.376,.662,CARD)
            g.sign(-.148,0,.219,.363,.191,DEEP_INK)
            text(g,-.151,0,.222,'07',.116,ICE)
            if g.near:
                for i in range(7):
                    g.sign(-.153,0,.077-i*.057,.291-.019*(i%3),.011,BLUE_INK)
                g.sign(-.149,-.091,-.097,.017,.399,ORANGE_INK)


def poster(g):
    """Offset-print ferry poster with a tucked and torn lower corner."""
    if not g.mid:
        return
    x=-.118
    g.sign(x,0,0,1.262,1.761,CARD)
    if not g.near:
        g.sign(x-.007,0,0,1.169,1.629,BLUE_INK)
        return
    g.sign(x-.007,0,0,1.164,1.621,BLUE_INK)
    disc(g,x-.011,.144,.178,.372,SUN,23)
    g.ink(x-.015,[(-.579,.213),(-.172,.081),(.106,-.112),(-.579,-.177)],DEEP_INK)
    g.ink(x-.018,[(.577,.091),(.577,-.136),(-.119,-.141),(.294,.069)],DEEP_INK)
    g.sign(x-.021,0,-.441,1.161,.737,DEEP_INK)
    g.sign(x-.023,0,-.493,1.158,.619,ORANGE_INK)
    g.sign(x-.027,0,-.511,1.151,.411,DEEP_INK)
    for i in range(5):
        g.sign(x-.029,.311-.113*i,-.039-.049*i,.344+.071*(i%2),.016,ICE if i%2 else BLUE_INK)
    # The boat sits on two thin foam crests over the afternoon bay.
    g.ink(x-.036,[(-.45,-.04),(.359,-.04),(.296,-.156),(-.383,-.156)],CARD)
    g.sign(x-.037,-.079,.024,.493,.148,CARD)
    g.sign(x-.039,-.118,.092,.573,.037,ORANGE_INK)
    for i in range(4):
        g.sign(x-.041,-.263+.119*i,.032,.081,.052,DEEP_INK)
    text(g,x-.026,.002,.657,'FERRY',.191,CARD,1.701,3.719,1.1,.071)
    text(g,x-.039,-.014,-.439,'PUERTO',.154,CARD,1.469,3.418,1.043)
    text(g,x-.039,.026,-.607,'COSTA',.091,SUN,1.544,4.817,1.319)
    g.ink(x-.048,[(.259,-.796),(.451,-.549),(.588,-.498),(.588,-.796)],CARD)
    g.poly([(x-.051,.258,-.796),(x-.051,.451,-.549),(x-.149,.244,-.618)],ICE,NX)
    for i in range(5):
        g.scuff(x-.056,0,(i-2)*.319,1.198,.309,CARD,19+i,4)


def paint_route(g,x,pts,m):
    for (a,b),(c,d) in zip(pts,pts[1:]):
        v=unit((0,c-a,d-b))
        normal=mul(cross(X,v),.028)
        g.face((x,(a+c)*.5,(b+d)*.5),(0,c-a,d-b),normal,m,NX)
    for u,v in pts[1:-1]:
        disc(g,x-.003,u,v,.041,INKY,8)
        disc(g,x-.007,u,v,.026,CARD,8)


def schedule(g):
    """Diagrammatic network, with the coast express and harbour connection."""
    g.sign(-.121,0,0,1.243,1.741,CARD)
    if g.mid:
        g.sign(-.13,0,.682,1.144,.258,DEEP_INK)
        text(g,-.135,0,.684,'COSTA',.132,CARD,1.739,3.482,1.14)
    if not g.near:
        return
    a=[(-.481,.391),(-.241,.391),(-.063,.216),(-.063,-.056),(.124,-.233),(.491,-.233)]
    b=[(-.507,-.171),(-.386,-.171),(-.219,-.002),(.174,-.002),(.402,.236),(.402,.479)]
    paint_route(g,-.137,a,BLUE_INK)
    paint_route(g,-.151,b,ORANGE_INK)
    for u,v,name in ((-.341,.113,'SOL'),(.183,.288,'07'),(-.273,-.308,'MANTA')):
        text(g,-.161,u,v,name,.057,DEEP_INK)
    for side in BOTH:
        col=BLUE_INK if side<0 else ORANGE_INK
        x=-.143
        g.sign(x,.277*side,-.413,.491,.062,col)
        for j in range(6):
            g.sign(x,.271*side,-.496-.047*j,.468-.109*noise(j,side,21),.013,DEEP_INK)


def fracture(g,x,y0,y1,z0,z1,seed):
    """Remnant glass between a broad jagged opening and the aluminium frame."""
    cy,cz=(y0+y1)*.5,(z0+z1)*.5
    w,h=(y1-y0)*.5,(z1-z0)*.5
    n=7 if g.near else 4 if g.mid else 2
    corners=[(-1.,-1.),(1.,-1.),(1.,1.),(-1.,1.)]
    border=[]
    opening=[]
    for j,(a,b) in enumerate(zip(corners,corners[1:]+corners[:1])):
        for k in range(n):
            u=k/n
            v=a[0]+u*(b[0]-a[0])
            t=a[1]+u*(b[1]-a[1])
            extension=.527+.074*v+.211*t+.138*noise(j,k,seed)
            if k%3==0:
                extension-=.253*noise(k,seed,j)
            extension=max(.134,min(.932,extension))
            border.append((cy+w*v,cz+h*t))
            opening.append((cy+w*((v+.391)*extension-.391),
                            cz+h*((t-.137)*extension+.137)))
    for j,p in enumerate(border):
        i=(j+1)%len(border)
        q=border[i]
        a,b=opening[j],opening[i]
        face=[p,q,b,a]
        for s in BOTH:
            side=x+s*.011
            g.poly([(side,u,v) for u,v in face],WINDOW if s<0 else MIRROR,mul(X,s),face,
                   tints=(.877,.871,1.141,1.237))
        normal=unit((0,cy-a[0],cz-a[1]))
        g.poly([(x-.011,*a),(x+.011,*a),(x+.011,*b),(x-.011,*b)],GLINT,normal)
        if g.near and j%4==1:
            u,v=a
            w0=(p[0]+q[0])*.5
            h0=(p[1]+q[1])*.5
            tip=(.197*u+.803*w0,.197*v+.803*h0)
            g.ink(x-.014,[(u,v),(u+(b[0]-u)*.086,v+(b[1]-v)*.086),tip],GLINT)


def broken_side(g):
    """Only the triangular foot of this pane remains clamped in the sill."""
    xs=[-.653,-.597,-.411,-.327,-.237,-.172,-.063,.041,.134,.391,.536,.611,.661]
    high=[1.612,1.392,1.431,1.189,1.145,.939,1.098,.912,.953,.638,.744,.683,.857]
    if not g.near:
        xs,high=xs[::3],high[::3]
    for i,(a,b) in enumerate(zip(xs,xs[1:])):
        u,v=high[i:i+2]
        yz=[(a,.483),(b,.483),(b,v),(a,u)]
        for side in BOTH:
            pts=[(.012*side,y,z) for y,z in yz]
            g.poly(pts,WINDOW,mul(X,side),yz,tints=(.809,.839,1.216,1.141))
        g.poly([(-.012,a,u),(.012,a,u),(.012,b,v),(-.012,b,v)],GLINT,Z)
        if g.near and i in (0,2,5,7,9):
            g.ink(-.017,[(a,u),(.296*a+.704*b,.498),(a+.061*(b-a),u+.061*(v-u))],GLINT)


def panels(g):
    """A cracked rear windscreen and illustrated side panels."""
    for j,y in enumerate((-2.208,-.802,.735,2.218)):
        g.box((.793,y,1.362),(.156,.167,2.767),SEA,.021,solid=True)
        if g.mid:
            g.box((.789,y,.237),(.199,.214,.423),STEEL_BLUE,.023)
            for h in (.529,.631):
                g.box((.791,y,h),(.174,.183,.059),FENNEL)
            if g.near:
                g.scuff(.71,y,1.143,.106,1.271,CORRODED,41+j,14)
                for k in range(3):
                    g.cyl((.692,y,.766+k*.764),(.721,y,.766+k*.764),.024,ZINC,6)
    for z in (.421,2.312):
        g.box((.793,0,z),(.136,4.469,.113),STEEL_BLUE,.014,solid=True)
    for i,(a,b) in enumerate(((-2.141,-.878),(-.744,.674),(.813,2.166))):
        if i!=1:
            shade=MIRROR if i==0 else WINDOW
            cy=(a+b)*.5
            g.box((.821,cy,1.337),(.046,b-a,1.867),shade,solid=True)
            if g.mid:
                for j in range(2):
                    g.sign(.791,cy,1.629+.081*j,b-a-.026,.034,ICE)
                if i==0:
                    with g.frame((.848,cy,1.327),yaw=180):
                        schedule(g)
                elif g.near:
                    g.ink(.789,[(a+.317,.483),(a+.514,.483),(b-.096,2.214),(b-.283,2.214)],GLINT)
        else:
            fracture(g,.798,a,b,.446,2.373,91)
    with g.frame((.052,-2.218,1.371),yaw=90):
        g.box(ZERO,(.189,1.456,1.953),SEA,.034,solid=True)
        poster(g)
        with g.frame(yaw=180):
            schedule(g)
    for s in BOTH:
        g.box((-.654,s*2.222,1.368),(.129,.128,2.704),SEA,.013,solid=True)
        g.box((.044,s*2.233,.423),(1.377,.119,.149),STEEL_BLUE,.019)
    with g.frame((.047,2.219,0),yaw=-90):
        broken_side(g)
        volume(g,-.044,.044,-.698,.729,.363,.506)


def hood(g):
    """Ribbed steel canopy. The seaward corner has buckled downwards."""
    def profile(x,y):
        drop=min(1.,max(.0,(y-1.482)/1.14))*max(.0,.326-x*.883)
        return x,y,3.041-.264*(x+.347)**2-.311*drop*drop
    ys=[-2.539,-1.694,-.847,0.,.877,1.693,2.484]
    n=11 if g.near else 7 if g.mid else 3
    def rib(y):return [profile(-1.106+2.213*i/n,y) for i in range(n+1)]
    for j,(y0,y1) in enumerate(zip(ys,ys[1:])):
        a,b=rib(y0),rib(y1)
        m=SEA.vary(j,.128)
        for i in range(n):
            corners=[a[i],a[i+1],b[i+1],b[i]]
            g.poly(corners,m,Z,[(p[0],p[1]) for p in corners])
            if g.mid:
                g.poly([sub(p,(0,0,.043)) for p in corners],m.tint(.861),NZ,[(p[0],p[1]) for p in corners])
        if g.mid:
            g.cable(a,.049,STEEL_BLUE,6 if g.near else 4)
            if g.near:
                for k in range(1,4):
                    g.cable(rib(y0+(y1-y0)*k/4),.018,GLAZE,4)
    if g.mid:
        g.cable(rib(ys[-1]),.058,CORRODED,6)
    volume(g,-1.107,1.107,-2.54,2.487,2.538,2.947)
    g.box((1.059,0,2.556),(.117,5.057,.171),STEEL_BLUE,.016)
    g.box((-.966,-.462,2.743),(.264,4.101,.422),SEA,.037)
    g.box((-.843,0,2.465),(.097,4.724,.132),STEEL_BLUE)
    if g.mid:
        g.box((-1.093,-.473,2.753),(.067,4.019,.348),DEEP_INK,.011)
        bus_mark(g,-1.139,-2.153,2.743,.311,CARD,DEEP_INK)
        g.sign(-1.132,-1.676,2.75,.531,.322,SUN)
        text(g,-1.141,-1.672,2.744,'07',.202,INKY,1.723,3.832)
        text(g,-1.141,-.423,2.751,'COSTA',.236,CARD,1.462,4.722,1.202,.111)
        for i in range(3):
            u=.784+.127*i
            g.ink(-1.137,[(u,2.618),(u+.081,2.618),(u+.191,2.873),(u+.111,2.873)],FENNEL)
        g.beam((-.941,1.533,2.742),(-1.024,2.427,2.469),.137,.254,OXIDE)
        g.cable([(-.863,1.472,2.729),(-.946,1.847,2.441),(-.879,2.039,2.319),
                 (-.886,2.377,2.623)],.019,RUBBER,5)
        for s in BOTH:
            y=s*2.221
            g.box((.034,y,2.382),(1.751,.136,.127),SEA,.018)
            g.beam((.443,y,2.403),(-.607,y,2.831),.079,.117,STEEL_BLUE)
            g.beam((-.649,y,2.362),(-.871,y,2.677),.099,.088,STEEL_BLUE)
            g.box((-.217,1.058*s,2.775),(.249,1.632,.151),FERRIC,.024)
            g.box((-.217,1.058*s,2.683),(.169,1.481,.041),GLOW.glow(2.35))
        if g.near:
            for i in range(8):
                g.scuff(-1.144,-.463+.479*(i-3.5),2.751,.43,.294,CEMENT.tint(.887),71+i,5)
            for i in range(11):
                y=.079+.01*noise(i,51)
                g.box((-.998,1.733+.062*i,2.742-.019*i),(.172,.028,y),CORRODED)


GLAZE=aged('398782')
FERRIC=aged('807e70')


def bench(g):
    with g.frame((.396,-.362,STOP)):
        volume(g,-.261,.29,-1.524,1.521,.014,.61)
        if not g.near:
            g.box((.0,0,.471),(.549,3.062,.129),TIMBER)
            g.box((.249,0,.763),(.081,3.094,.496),TIMBER)
        else:
            for i in range(5):
                x=-.227+.112*i
                y=-.119 if i==0 else 0.
                g.box((x,y,.474),(.098,3.093+2*y,.066),TIMBER.vary(i,.159),.009)
            for i in range(4):
                g.box((.256+.021*i,0,.639+i*.131),(.071,3.043,.114),TIMBER.vary(i+4,.171),.014)
            flyer(g,(-.043,.274,.51),13,1)
        for i in (-1,0,1):
            y=i*1.299
            g.box((0,y,.229),(.112,.107,.476),STEEL_BLUE,.009)
            if g.mid:
                g.box((0,y,.076),(.507,.143,.078),STEEL_BLUE)
                g.box((0,y,.381),(.568,.133,.127),STEEL_BLUE,.022)
                g.beam((.213,y,.393),(.348,y,1.081),.074,.089,STEEL_BLUE)
                if g.near:
                    g.cable([(-.249,y,.428),(-.249,y,.641),(-.173,y,.691),(.118,y,.696),
                             (.243,y,.639)],.026,SEA,7)
                    for j in range(5):
                        x=-.227+.112*j
                        g.cyl((x,y,.497),(x,y,.514),.014,ZINC,6)


def shelter(g):
    g.part()
    rounded(g,-1.093,1.097,-2.754,2.754,-.437,STOP,.166,BASE,4,True)
    if g.mid:
        g.face((-.891,0,STOP+.004),(.082,0,0),(0,5.392,0),FENNEL,Z)
        if g.near:
            for i in range(-4,5):
                g.face((.082,i*.546,STOP+.006),(1.898,0,0),(0,.009,0),STONE,Z)
    panels(g)
    badge(g)
    bench(g)
    hood(g)
    if g.near:
        for i in range(19):
            x=.399+(.411*noise(i,5)-.227)
            y=1.868+.336*(noise(i,8)-.5)
            grit(g,(x,y,STOP-.002),.013+.021*noise(i,38),.012+.019*noise(i,34),7+i)
        for i in range(17):
            x=.544*(noise(i,5)-.27)
            y=1.769+.676*(noise(i,8)-.5)
            z=STOP+.009+.005*noise(i,61)
            yaw=tau*noise(i,37)
            d=.057+.119*noise(i,111)
            p=(x,y,z)
            a=(x+d*cos(yaw),y+d*sin(yaw),z+.01)
            b=(x-.033*sin(yaw),y+.033*cos(yaw),z)
            g.poly((p,a,b),GLINT if i%2 else MIRROR,Z)
        for i in range(9):
            x=.647*noise(i,52)
            y=-1.582+.984*(noise(i,76)-.5)
            fallen_leaf(g,(x,y,STOP+.004),i*2.39,.676,i+5)
        for i,coords in enumerate((((-.957,-1.899),(-.366,-1.341)),
                                   ((-.629,1.349),(-.157,2.126)),
                                   ((-.143,2.678),(.309,2.114)))):
            fissure(g,*coords,lambda x,y:STOP,41+i,.012,8)
    g.spot((-.519,.113,STOP+.019))


STONE=plaster('796e5c')
