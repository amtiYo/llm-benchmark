"""Biblioteca. A folded roof follows the spine of a book towards the street.

A coral reading room faces the road. The covered arcade on its east shoulder
borrows shade from a timber trellis without closing off the daylight.
"""
from civic import *
from gardens import vine

D,W,T,CX,CY=PUBLIC
X0,X1=CX-D*.5,CX+D*.5
Y0,Y1=-W*.5,W*.5
YS=4.2695
CORE=(D,YS-Y0,T,CX,(Y0+YS)*.5)
H=4.116
FOLD=[(-7.835,5.969),(-1.419,4.282),(4.798,6.061)]

CORAL=plaster('bb573e')
CLAY=plaster('893c31')
SALMON=plaster('df835b')
PARCHMENT=plaster('e5c597')
BISCUIT=plaster('d9af7c')
PEACOCK=timber('22564c')
FERN=timber('3d7460')
TALC=timber('eadcb6')
BRONZE=aged('5c4d34')
SPINE=aged('44584a')
COPPERPLATE=aged('637e6a')
BOTTLEGREEN=Mat('194638',.439,.236,.0,4,.837)
BRILLIANT=Mat('409056',.272,.369,.073,5)
CELESTE=Mat('7cad9c',.268,.459,.021,5)
PORCELAIN=Mat('f5dfa4',.421,.091,.032,5)
ACANTHUS=Mat('204d42',.411,.048,.0,1,.724)
ALMOND=Mat('e5c199',.687,.019,.0,1,.716)
BINDINGS=tuple(Mat(col,.683,.016,.0,3,.966) for col in (
    '884331','bb6233','375664','427777','a67933','654734','523832','87332e',
    'c09562','a88466','315342','677352','b6a486','8a5b41','8f5541','3a5550'))


def pages(g,x,y,z,h,m,accent):
    """Two page blocks, cut brass outlines and a raised paper leaf."""
    for s in BOTH:
        with mirror(g,s):
            a=s*y
            def leaf(points,col,r):
                g.ink(x-r,[(a+u*h,z+v*h) for u,v in points],col)
            leaf([(.039,-.251),(.41,-.09),(.41,.309),(.039,.145)],m,.0)
            leaf([(.41,-.09),(.546,-.09),(.546,.341),(.41,.309)],m,.0)
            leaf([(.049,-.369),(.577,-.168),(.577,-.118),(.439,-.132),(.049,-.298)],accent,.002)
            leaf([(.039,.227),(.183,.417),(.207,.314)],accent,.004)
            if g.near:
                for k in range(3):
                    a0=.057-.087*k
                    leaf([(.145,a0),(.441,a0+.118),(.441,a0+.139),(.145,a0+.023)],PARCHMENT,.007)


def colophon(g,x,y,z,r):
    n=lod(g,32,14,8)
    g.cyl((x+.087,y,z),(x-.062,y,z),r,BRONZE,n)
    disc(g,x-.065,y,z,r*.969,BRASS,n)
    if g.mid:
        disc(g,x-.068,y,z,r*.871,BOTTLEGREEN,n)
        pages(g,x-.072,y,z,r*1.336,PORCELAIN,GOLDEN)


def masthead(g):
    y=FRONT[0]
    z=3.758
    x=X0-.708
    g.box((x+.309,y,z+.227),(.771,6.092,.153),PARCHMENT,.019)
    g.box((x,y,z),(.234,5.741,.818),BOTTLEGREEN,.027)
    if not g.mid:return
    g.box((x-.023,y,z+.411),(.314,5.93,.098),BRONZE,.014)
    g.box((x-.018,y,z-.422),(.291,5.851,.084),BISCUIT,.011)
    text(g,x-.126,y,z,'BIBLIOTECA',.416,PORCELAIN,2.026,4.164,1.138)
    for s in BOTH:
        g.sign(x-.129,y,z+s*.317,5.479,.026,GOLDEN)
        v=y+2.643*s
        g.ink(x-.131,[(v-.091,z),(v,z+.15),(v+.091,z),(v,z-.15)],BRASS)
        if g.near:
            fan_bracket(g,(X0,y+s*1.559,z-.397),PEACOCK,FERN,.531,.705)
            lantern(g,X0-.014,y+s*1.623,2.479,BRONZE)
            salt_line(g,x-.13,y,z+s*.271,5.582,BOTTLEGREEN.tint(1.461),s+21)
    for v in (-5.172,2.257):
        colophon(g,X0-.149,v,4.677,.451)


def arcade(g,x,t,y,w,z0,z1,brow,m,trim):
    """A low elliptical arch with a shallow raised course following the soffit."""
    n=lod(g,14,7,4)
    for i in range(n):
        def point(i):
            a=pi*i/n
            return y-.5*w*cos(a),z0+(z1-z0)*sin(a)
        a,b=point(i),point(i+1)
        for u,normal in ((x,NX),(x+t,X)):
            g.poly([(u,*a),(u,*b),(u,b[0],brow),(u,a[0],brow)],m,normal,
                   [a,b,(b[0],brow),(a[0],brow)])
            if g.mid:
                u+=.011*normal[0]
                z=.112 if g.near else .146
                g.poly([(u,a[0],a[1]),(u,b[0],b[1]),(u,b[0],b[1]+z),(u,a[0],a[1]+z)],
                       trim.vary(i,.098),normal)
        g.poly([(x,*a),(x+t,*a),(x+t,*b),(x,*b)],trim.tint(.897),NZ)
    if g.near:
        # A dropped key frames the crown of the opening.
        g.box((x+.5*t,y,(z1+brow)*.5),(t+.087,.187,brow-z1+.081),trim,.009)
        for s in BOTH:
            v=y+s*.5*w
            g.box((x+.5*t,v,z0+.014),(t+.067,.216,.118),trim.tint(.876),skip=(X if s<0 else NX,))


def grille(g,y,w,h,t,sill):
    """Narrow scrolled shields fabricated from square-section brass."""
    if not g.near:return
    for s in BOTH:
        v=y+s*(.5*w-.159)
        g.box((t*.5,v,(h+sill)*.5),(.085,.074,h-sill+.064),PEACOCK,skip=(NZ,Z))
        for i in range(4):
            z=sill+.384+i*.291
            for sign in BOTH:
                # The two strips meet on the horizontal centre of each tip.
                a=(t*.5,v,z+sign*.142)
                b=(t*.5,v-.154*s,z)
                d=sub(b,a)
                for r in BOTH:
                    c=lerp(a,b,.5)
                    g.face(add(c,(.021*r,0.,0.)),d,(0.,.042,0.),BRASS,mul(X,r))
                    g.face(add(c,(0.,.021*r,0.)),d,(.042,0.,0.),BRASS,mul(Y,r))
        for z in (sill+.073,h-.098):
            g.box((t*.5,v+s*.067,z),(.096,.231,.063),BRONZE)


def portal(g,hole,t,shaped=True):
    y,w,a,b=hole
    door=a<FLOOR+.01
    if not g.mid:
        if not door:
            g.sign(-.056,y,a-.056,w+.263,.117,PARCHMENT)
        g.sign(-.044,y,b+.089,w+.238,.174,PARCHMENT)
        return
    if door or not shaped:
        casing(g,hole,t,PEACOCK,BISCUIT)
    else:
        casing(g,hole,t,PARCHMENT,PARCHMENT,False)
        arcade(g,-.046,t+.072,y,w,b-.616,b-.117,b+.002,CORAL,PARCHMENT)
        grille(g,y,w,b-.286,t,a)
        if g.near:
            for s in BOTH:
                v=y+s*(w*.5+.127)
                g.box((-.075,v,a-.238),(.189,.16,.29),BISCUIT,skip=(X,))
                g.box((-.069,v,b-.681),(.176,.159,.124),BISCUIT,skip=(X,))


def clerestory(g,w,h,t):
    """Clerestory glass shaded by deep vertical fins."""
    if not g.mid:
        g.sign(-.021,0.,(H+h)*.5,w-.197,h-H-.133,SPINE)
        return
    gap=h-H
    g.box((-.071,0.,H+.039),(.199,w-.009,.129),BISCUIT,skip=(X,))
    for x,s in ((-.039,-1),(t+.026,1)):
        g.face((x,0.,H+gap*.5),(0.,w-.124,0.),(0.,0.,gap-.132),FROST if s<0 else CELESTE.tint(.677),mul(X,s))
    n=28 if g.near else 11
    for i in range(n):
        v=w*((i+.5)/n-.5)
        g.box((-.119,v,(H+h)*.5),(.264,.077 if g.near else .126,gap-.023),PEACOCK.vary(i,.133),
              skip=(X,NZ,Z))
        if g.near and i%2==0:
            g.box((t+.048,v,(H+h)*.5),(.123,.127,gap-.041),HONEY,skip=(NX,NZ,Z))


def reveal(g,width,part,high,holes):
    render_wall(g,width,high,holes,T,CORAL,PARCHMENT,(.874,CLAY),part in ('front','back'),grid=1.617)
    for hole in holes:
        portal(g,hole,T,part!='east')
    if part in ('west','east'):
        clerestory(g,width,high,T)
    if g.mid:
        g.box((-.065,0.,H-.173),(.178,width-.003,.161),SALMON,skip=(X,))
        if g.near:
            g.box((-.141,0.,H-.088),(.106,width+.003,.063),PARCHMENT,skip=(X,))
            for s in BOTH:
                v=s*(width*.5-.379)
                g.box((-.052,v,H*.5),(.167,.257,H-.221),SALMON,skip=(X,NZ))
                g.box((-.077,v,.506),(.223,.345,.729),CLAY,skip=(X,NZ))
                g.box((-.081,v,.942),(.238,.329,.135),PARCHMENT,skip=(X,))
                g.box((-.099,v,H-.326),(.276,.362,.151),CLAY,skip=(X,))
                scumbled(g,-.139,v,.921,.211,1.817,CORAL,s+7,4)


def elevations_core(g):
    """Leave the covered outer arcade completely separate from the roof."""
    for part,(x,y,z),angle,width in elevations(*CORE):
        g.part(part,'wall')
        hi=H
        if part=='front':
            holes=[FRONT,(-5.141,2.654,1.163,3.226),(2.134,2.443,1.161,3.225)]
        elif part=='back':
            holes=[REAR,(-2.141,2.26,1.224,3.357)]
        elif part=='west':
            holes=[SIDE,(-2.97,2.218,1.196,3.314),(2.946,2.316,1.196,3.314)]
            hi=profile_z(FOLD,y)
        else:
            holes=[(-2.494,3.164,FLOOR,3.338),(2.449,3.197,FLOOR,3.338)]
            hi=profile_z(FOLD,y)
        shift=y*(1 if part=='front' else -1) if part in ('front','back') else 0
        with g.frame((x,y,z),angle):
            holes=[(cy-shift,w,a,b) for cy,w,a,b in holes]
            reveal(g,width,part,hi,holes)
            if g.near and part=='west':
                text(g,-.022,0.,3.597,'LECTURA',.252,PORCELAIN,1.866,3.872,1.118)
                for s in BOTH:
                    lantern(g,.004,s*1.466,2.384,BRONZE)
            if part=='back' and g.mid:
                yprint=4.73-shift
                colophon(g,-.089,yprint,2.374,.849)
                text(g,-.021,yprint,1.228,'ARCHIVO',.209,PORCELAIN,1.911,4.164,1.146)
        if part in ('front','back'):
            s=1 if part=='front' else -1
            rake(g,x,x+s*T,Y0,YS,FOLD,H,BOTTLEGREEN,PEACOCK,FERN,39)
            with g.frame((x,(Y1+YS)*.5,0.),angle):
                parapet(g,Y1-YS,T,part=='front')
        if part=='front':
            masthead(g)
            door_hours(g)
            with g.frame((X0+T+.014,-5.126,FLOOR),180):
                bookcase(g,2.832,2,63)
        elif part=='back':
            subjects(g)
            with g.frame((X1-T-.021,-4.793,FLOOR)):
                bookcase(g,3.91,7,11)
            with g.frame((X1-T-.013,2.129,FLOOR)):
                reading_bench(g,2.596)
        elif part=='east':
            with g.frame((CX,YS-T-.025,FLOOR),90):
                bookcase(g,1.47,6,6)
            reading_room(g)
            terrace(g)


def parapet(g,w,t,front):
    z=.872
    h=2.16
    y0=w*.5-.189
    g.box((t*.5,0.,(FLOOR+z)*.5),(t,w-.012,z-FLOOR),CLAY if front else CORAL,solid=True)
    g.box((t*.5,0.,z+.031),(t+.133,w-.006,.103),PARCHMENT,.018)
    span=w-2*.383
    for s in BOTH:
        v=s*y0
        g.box((t*.5,v,1.814),(t+.027,.383,3.296),CORAL,solid=True)
        if g.mid:
            g.box((t*.5,v,.559),(t+.094,.443,.779),CLAY,skip=(NZ,))
            g.box((t*.5,v,2.504),(t+.186,.503,.171),BISCUIT)
    arcade(g,.012,t-.024,0.,span,2.472,3.318,3.571,CORAL,PARCHMENT)
    volume(g,0.,t,-span*.5,span*.5,3.123,3.571)
    if g.mid:
        for i in range(5):
            v=span*(i-2)/5.
            diamond_floor_vertical(g,-.021,v,.517,.238,LIME)
            if g.near:
                diamond_floor_vertical(g,-.023,v,.517,.121,SALMON)
    if g.near and front:
        for i in range(4):
            vine(g,(.021,-.825-.092*i,3.723),11+i,.684+.518*noise(i,81))


def diamond_floor_vertical(g,x,v,z,w,m):
    r=.5*w
    g.ink(x,[(v-r,z),(v,z+r),(v+r,z),(v,z-r)],m)


def terrace(g):
    # Three smaller bays look across the courtyard, with recessed seats.
    xspan=D-2*T
    y=Y1-T*.5
    with g.frame((CX,Y1,0.),270):
        for i in range(3):
            w=xspan/3
            v=(i-1)*w
            with g.frame((0.,v,0.)):
                arcade(g,.013,T-.02,.0,w-.306,2.479,3.247,3.563,CORAL,PARCHMENT)
        g.box((T*.5,0.,.52),(T,xspan-.019,.716),CORAL,solid=True)
        g.box((T*.5,0.,.896),(T+.126,xspan-.004,.121),PARCHMENT,.014)
        volume(g,0.,T,-xspan*.5,xspan*.5,3.147,3.563)
        for i in range(4):
            v=xspan*(i/3-.5)
            if i in (0,3):v+=.068 if i==0 else -.068
            g.box((T*.5,v,1.817),(T+.034,.319,3.241),CORAL,solid=True)
            if g.mid:
                g.box((T*.5,v,2.457),(T+.183,.379,.179),BISCUIT)
                g.box((T*.5,v,.544),(T+.112,.394,.781),CLAY)
        if g.near:
            for i in range(22):
                v=xspan*((i+.5)/22-.5)
                diamond_floor_vertical(g,-.008,v,.531,.197,PARCHMENT)
    with g.frame((CX,Y1-T-.074,FLOOR),270):
        reading_bench(g,2.809)
    for x,angle in ((X0+T+.068,180),(X1-T-.053,0)):
        with g.frame((x,5.676,FLOOR),angle):
            reading_bench(g,1.884)
    if g.near:
        for s in BOTH:
            with g.frame((CX+s*2.35,Y1-T-.043,FLOOR),270):
                gallery_table(g)


def leaves(g):
    g.part('roof','roof')
    folded(g,-5.799,5.776,FOLD,.269,COPPERPLATE,TALC,PARCHMENT,SPINE,.652,.876)
    y,h=FOLD[1]
    g.box((-.026,y,h+.287),(11.724,.344,.132),SPINE)
    for s in BOTH:
        v,z=FOLD[1+s]
        g.box((-.023,v,z+.261),(11.783,.188,.181),SPINE)
    # Bolted timber trusses terminate at the valley beam.
    if g.mid:
        n=8 if g.near else 4
        for i in range(n):
            x=-5.524+i*11.129/(n-1)
            for s in BOTH:
                v,z=FOLD[1+s]
                bar(g,x,*sorted(((y,h-.018),(v,z-.019))),.168,.207,HONEY,s<0,s>0)
                if g.near and X0+T<x<X1-T:
                    g.beam((x,y+s*.139,h-.073),(x,y+s*5.856,h-.067),.113,.119,LACQUER)
                    for j in range(3):
                        u=y+s*(1.482+1.426*j)
                        g.beam((x,u,h-.091),(x,u+s*1.131,profile_z(FOLD,u+s*1.131)-.061),.079,.088,LACQUER)
    # Eastern pergola. A short continuous slab is needed under each lath
    # only in collision, the narrow gaps let daylight through the foliage.
    v0,v1=YS-.016,7.707
    if g.mid:
        g.box((CX,(v0+v1)*.5,3.433),(10.567,v1-v0,.181),PEACOCK,skip=(NZ,Z,Y,NY))
        for y in (v0+.097,v1-.367):
            g.box((CX,y,3.538),(10.695,.176,.224),PEACOCK)
        n=29 if g.near else 16
        for i in range(n):
            x=CX+((i+.5)/n-.5)*10.588
            g.box((x,(v0+v1)*.5,3.714),(.183 if g.near else .378,v1-v0,.184),HONEY.vary(i,.166))
        if g.near:
            for j in range(3):
                g.box((CX,YS+.491+j*1.182,3.785),(10.655,.089,.092),TALC)
            for x in (-3.82,-1.39,2.041,4.71):
                with g.frame((x,Y1-.162,3.813),270):
                    for i in range(2):
                        vine(g,(.026,.167*i,-.028*i),i+round(13+x),.584+.574*noise(x,i))
    else:
        g.box((CX,(v0+v1)*.5,3.658),(10.63,v1-v0,.256),HONEY)
    volume(g,-4.979,5.587,v0,v1,3.486,3.799)


def library(g):
    paving(g,'library',ALMOND,VOLCANIC,.947)
    mosaic(g)
    elevations_core(g)
    leaves(g)
    pendants(g)


def bookcase(g,w,n,seed):
    """Stained laurel case with calfskin folios and stitched paper bindings."""
    h=.347*n+.153
    d=.421
    mid=-d*.5
    volume(g,-d-.042,0.,-.5*w,.5*w,0.,h)
    if not g.near:
        g.box((mid,0.,.5*h),(d,w,h),LACQUER,skip=(X,NZ))
        if g.mid:
            for i in range(n):
                y=w*(.339*sin(i*3.67))
                z=.273+i*.347
                g.sign(-d-.003,0.,z,w-.125,.272,BINDINGS[(i*5+seed)%len(BINDINGS)])
                g.sign(-d-.006,y,z,w*.203,.251,BINDINGS[(i*4+seed)%len(BINDINGS)])
        return
    g.box((-.037,0.,.5*h),(.089,w-.019,h-.019),DUSK,skip=(X,NZ))
    g.box((mid-.026,0.,.059),(d+.077,w+.039,.118),LACQUER,.012)
    g.box((mid-.014,0.,h-.032),(d+.057,w+.072,.079),POLISHED,.008)
    cols=max(1,round(w/1.056))
    w0=w-.076
    for j in range(cols+1):
        v=w0*(j/cols-.5)
        g.box((mid,v,h*.5),(d,.074,h-.056),LACQUER,skip=(X,Z,NZ))
        g.sign(-d-.002,v,.5*h,.017,h-.218,POLISHED)
        if j==cols:continue
        for i in range(n):
            z=.116+i*.347
            span=w0/cols-.071
            y=v+w0/(2*cols)
            if i:
                g.box((mid+.002,y,z-.019),(d+.013,span,.043),POLISHED,skip=(X,Y,NY))
            # Keep each row spatially ordered. Height, faded dyes and the
            # gilded bands still vary between otherwise matching editions.
            key=seed+11*j+19*i
            count=max(1,round(span/(.072+.035*noise(key,5))))
            pitch=span/count
            for b in range(count):
                yb=y+pitch*(b+.5-count*.5)
                wb=pitch-.006
                xb=-d+.028+.04*noise(key,b)
                hc=.203+.084*noise(key,b//3,3)+.014*noise(key,b,8)
                z0=z+.002
                k=int(13*noise(key,b//3))
                col=BINDINGS[(k+int(4*noise(b,key)))%len(BINDINGS)].vary(key-7*b,.146)
                g.face((xb,yb,z0+.5*hc),(0.,wb,0.),(0.,0.,hc),col,NX)
                g.face((xb+.154,yb,z0+hc),(.308,0.,0.),(0.,wb,0.),ALMOND,Z)
                on_end=b==count-1
                side=1 if on_end or noise(key,b,7)>.49 else -1
                g.face((xb+.158,yb+side*.5*wb,z0+.5*hc),(.316,0.,0.),(0.,0.,hc),col.tint(.636),mul(Y,side))
                gilt=CLOISONNE if (k+b)%4 else PARCHMENT
                g.sign(xb-.002,yb,z0+hc*.806,wb*.782,.009 if b%2 else .021,gilt)
                if (b+i)%3:
                    g.sign(xb-.002,yb,z0+.063,.647*wb,.039 if b%3==0 else .008,gilt)
                if (b+i)%5==0:
                    g.sign(xb-.002,yb,z0+hc*.616,wb*.248,.014,PORCELAIN)


def reading_bench(g,w):
    """Built-in wooden banquette with turned legs and worn edges."""
    volume(g,-.542,0.,-.5*w,.5*w,0.,.496)
    if not g.mid:return
    g.box((-.284,0.,.403),(.566,w,.136),LACQUER,.018,skip=(X,))
    if not g.near:
        g.box((-.163,0.,.287),(.322,w-.255,.573),POLISHED,skip=(X,NZ))
        return
    for j in range(3):
        x=-.067-.19*j
        g.box((x-.018,0.,.479),(.178,w-.018,.044),HONEY.vary(4+j,.143),skip=(NZ,))
    for s in BOTH:
        y=s*(.5*w-.177)
        g.box((-.273,y,.192),(.416,.103,.371),LACQUER,skip=(Z,NZ))
        for x in (-.11,-.452):
            g.box((x,y,.063),(.111,.129,.124),CAST,skip=(NZ,))
        g.beam((-.503,y,.423),(-.449,y,.716),.062,.07,BRASS)
        g.box((-.294,y,.717),(.491,.108,.073),LACQUER,.014)
        g.beam((-.142,y,.485),(-.037,y,1.008),.063,.073,CAST)
    for i in range(3):
        g.box((-.136+.027*i,0.,.627+.138*i),(.062,w-.031,.123),HONEY.vary(i,.181))


def periodicals(g,p,seed,n):
    if not g.near:return
    x,y,z=p
    for i in range(n):
        with g.frame((x+.036*noise(seed,i),y+.016*noise(i,seed),z+i*.058),yaw=24.*(noise(i,3)-.5)):
            col=BINDINGS[(seed+3*i)%len(BINDINGS)]
            g.box((.008,0.,.029),(.247,.34,.047),PARCHMENT,skip=(NX,NZ))
            for s in BOTH:
                g.box((.0,0.,.029+.025*s),(.269,.358,.007),col,skip=(mul(Z,-s),))
            g.box((-.125,0.,.029),(.027,.356,.056),col,skip=(X,))
            for s in BOTH:
                g.sign(-.14,s*.119,.029,.005,.051,CLOISONNE)
            g.sign(-.14,0.,.029,.145,.013,PORCELAIN)


def atlas(g,p):
    """A two-leaf chart of the islands with its own inset hand-drawn coastline."""
    with g.frame(p,yaw=13):
        for s in BOTH:
            y=s*.169
            g.box((.0,y,.014),(.427,.334,.028),CINNAMON,skip=(NZ,))
            g.box((.0,y,.044),(.409,.321,.035),PARCHMENT,skip=(NZ,))
            with g.frame((0.,y,.065),roll=-s*4.196):
                g.face(ZERO,(.407,0.,0.),(0.,.319,0.),CHALK,Z)
                with g.frame((0.,0.,.002),pitch=-90):
                    g.sign(-.001,0.,.011,.287,.311,HAZE)
                    g.sign(-.002,0.,.011,.278,.303,BOND)
                    if s<0:
                        text(g,-.003,.0,.118,'COSTA',.04,INKPAD,1.702,4.)
                        for i in range(11):
                            w=.124+.109*noise(i,9)
                            g.sign(-.003,w*.5-.116,.075-.018*i,w,.006,SHELLAC if i in (0,7) else SLATE)
                    else:
                        g.sign(-.003,0.,.013,.248,.273,CELESTE)
                        for i in range(5):
                            v=.137-i*.051
                            g.sign(-.004,0.,v,.245,.002,CHALK)
                        shape=[(-.071,-.056),(-.114,.038),(-.078,.043),(-.047,.098),(.008,.113),(.074,.042),(.041,-.027),(-.004,-.043),(-.018,-.073)]
                        for i in range(len(shape)):
                            g.ink(-.005,[(-.028,.013),shape[i-1],shape[i]],LIME)
                        disc(g,-.006,.082,-.091,.018,LIME,7)
                        disc(g,-.006,.099,-.064,.009,LIME,6)
                        g.ink(-.006,[(.091,.102),(.103,.082),(.109,.13)],CINNAMON)
                        for k in range(4):
                            disc(g,-.007,.064-.026*k,-.007+.026*k,.006,CINNAMON,6)
                    g.sign(-.003,0.,-.164,.106,.007,MARL)
        g.face((-.128,.011,.078),(.245,.007,0.),(0.,.018,0.),SUN,Z)


def gallery_table(g):
    g.cyl((-.371,0.,.021),(-.371,0.,.116),.238,LACQUER,9,r2=.093)
    g.cyl((-.371,0.,.112),(-.371,0.,.734),.071,BRONZE,7)
    g.cyl((-.371,0.,.711),(-.371,0.,.776),.374,POLISHED,14)
    volume(g,-.682,-.037,-.32,.32,0.,.776)
    periodicals(g,(-.386,.0,.776),13,2)


def library_lamp(g,p):
    if not g.near:return
    with g.frame(p):
        g.revolved(ZERO,(0.,0.,.124),[(0.,.143),(.194,.133),(.368,.079),(.832,.046),(1.,.049)],
                   [CAST,BRASS,BRONZE,BRASS],10)
        g.cyl((0.,0.,.119),(0.,0.,.323),.024,BRASS,7)
        g.cyl((.0,0.,.318),(.0,0.,.369),.041,BRONZE,8)
        for s in BOTH:
            g.beam((.0,0.,.349),(.0,s*.197,.389),.029,.023,BRASS)
            g.beam((.0,s*.197,.384),(-.037,s*.197,.536),.023,.019,BRASS)
            g.cyl((-.037,s*.153,.536),(-.037,s*.221,.536),.031,BRASS,7)
        g.box((-.079,0.,.476),(.166,.293,.074),WARM_BULB,.031)
        g.cyl((-.068,-.177,.527),(-.068,.177,.527),.127,BRILLIANT,10)
        for s in BOTH:
            g.cyl((-.063,s*.159,.521),(-.063,s*.183,.521),.136,BRONZE,10)
        g.box((-.078,.0,.477),(.297,.352,.051),BRILLIANT,.017)
        g.box((-.074,0.,.444),(.272,.325,.013),WARM_BULB)


def reading_room(g):
    with g.frame((.226,1.573,FLOOR),90):
        volume(g,-.481,.481,-1.147,1.147,0.,1.039)
        if g.near:
            rounded(g,-.484,.484,-1.148,1.148,.941,1.041,.17,POLISHED,5)
            rounded(g,-.411,.411,-1.083,1.083,.113,.956,.128,LACQUER,4)
            rounded(g,-.44,.44,-1.116,1.116,.007,.13,.138,CAST,4)
            for i in range(6):
                for j in range(3):
                    v=(i-2.5)*.303
                    z=.274+j*.259
                    g.box((-.425,v,z),(.044,.284,.235),HONEY.vary(19*i+j,.138),skip=(X,))
                    g.sign(-.451,v,z+.041,.113,.058,BRASS)
                    g.sign(-.453,v,z+.041,.085,.034,ALMOND)
                    g.box((-.467,v,z-.039),(.051,.138,.035),CAST,skip=(X,NZ))
            library_lamp(g,(.091,.691,1.041))
            atlas(g,(-.064,.014,1.041))
            periodicals(g,(-.134,-.678,1.041),2,3)
            cup(g,(.297,-.531,1.041),m=CELESTE)
        else:
            g.box((0.,0.,.509),(.861,2.214,1.021),LACQUER,skip=(NZ,))
            if g.mid:
                g.box((0.,0.,.981),(.967,2.29,.129),HONEY,skip=(NZ,))
                g.box((.091,.691,1.341),(.182,.29,.607),FERN)


def mosaic(g):
    if not g.near:return
    y=FRONT[0]
    for s in BOTH:
        y0=y+s*.932
        line_floor(g,-5.787,5.791,y0,.204,ACANTHUS)
        for t in BOTH:
            line_floor(g,-5.777,5.772,y0+t*.125,.024,CINNAMON)
        for i in range(24):
            x=(i-11.5)*.4786
            diamond_floor(g,(x,y0,FLOOR+.005),.317,.136,LUSTRE)
    with g.frame((-5.29,y,FLOOR+.003),pitch=-90):
        disc(g,-.002,0.,0.,.438,ACANTHUS,23)
        ring(g,-.004,0.,0.,.401,.021,LUSTRE,23)
        pages(g,-.007,0.,0.,.558,LUSTRE,GOLDEN)


def pendants(g):
    if not g.near:return
    for x,y in product((-2.344,2.426),(-4.326,1.486)):
        z=3.433
        g.cyl((x,y,z+.124),(x,y,profile_z(FOLD,y)+.023),.013,BRONZE,5)
        g.revolved((x,y,z-.291),(x,y,z+.191),
                   [(.0,.091),(.071,.117),(.081,.069),(.179,.164),(.354,.183),
                    (.67,.143),(.721,.264),(.887,.128),(.896,.084),(1.,.049)],
                   [BRASS,BRONZE,WARM_BULB,WARM_BULB,WARM_BULB,PORCELAIN,PEACOCK,BRASS,BRONZE],9)


def door_hours(g):
    if not g.near:return
    with g.frame((X0-.014,-3.246,1.851)):
        g.box((-.024,.0,.0),(.054,.547,.641),BRONZE,.014)
        g.sign(-.053,0.,.0,.481,.567,PARCHMENT)
        g.sign(-.054,0.,.164,.448,.194,ACANTHUS)
        text(g,-.056,0.,.166,'L - S',.075,LUSTRE,4.117,4.021)
        text(g,-.056,0.,-.032,'9 - 18',.065,INKPAD,1.672,4.413)
        for i in range(4):
            w=.216+.11*noise(7,i)
            g.sign(-.056,w*.5-.169,-.115-i*.033,w,.012,PLASTER.tint(.421))
    with g.frame((X0+T+.014,.42,2.09),180):
        postcard(g,ZERO,.794,.991)
    planter(g,(X0-.417,2.094,FLOOR),1.893,PARCHMENT,42)
    volume(g,X0-.623,X0-.209,1.149,3.04,FLOOR,FLOOR+.342)


def subjects(g):
    if not g.near:return
    with g.frame((X1-T,-4.763,3.316)):
        g.box((-.071,0.,.0),(.139,3.627,.543),PEACOCK,.014)
        for k,m in enumerate(('MAPAS','FLORA','FAUNA')):
            y=-1.145+k*1.145
            text(g,-.146,y,.021,m,.168,PORCELAIN,1.761,5.473)
            for i in BOTH:
                g.sign(-.148,y,.182*i,1.012,.011,BRASS)
        for s in BOTH:
            diamond_floor_vertical(g,-.151,s*.579,.003,.103,BRASS)
    with g.frame((X1-T-.018,.442,2.138)):
        g.box((-.054,0.,.0),(.093,.812,1.126),LACQUER,.015)
        g.sign(-.109,.0,.0,.731,1.04,PARCHMENT)
        g.sign(-.111,.0,.0,.627,.936,PEACOCK)
        text(g,-.113,.0,-.331,'ATLAS',.103,PORCELAIN,1.991,4.175)
        for r in (.126,.218,.268):
            ring(g,-.114,.0,.073,r,.009,BRASS,23)
        for i in range(8):
            t=tau*i/8.
            h=.296 if i%2==0 else .169
            tip=(h*cos(t),.073+h*sin(t))
            for s in BOTH:
                spoke=t+s*pi/8.
                base=(.064*cos(spoke),.073+.064*sin(spoke))
                g.ink(-.119,[(0.,.073),tip,base],LUSTRE if s<0 else BISCUIT)
