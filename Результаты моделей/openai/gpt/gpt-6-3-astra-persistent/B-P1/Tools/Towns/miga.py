"""Miga, the corner bakery.

A blue-and-biscuit azulejo shop under a single striped canopy. Each pastry,
embossed plaque, cornice, ironwork fan and oven is made in this generator.
"""
from quarter import *

X0,X1=-3.214,4.584
Y0,Y1=-5.961,5.961
DEPTH,WIDTH,THICK,CX=X1-X0,Y1-Y0,.231,(X1+X0)*.5
HEIGHT=3.948
PEARL=plaster('eee2c3')
FLAN=plaster('e3c88e')
LOAF=plaster('be6e3f')
CARAMEL=plaster('b86b41')
PASTEL=plaster('ecc987')
SALT_BLUE=plaster('346073')
TILED=Mat('335983',.352,.097,.012,1,.416)
ENAMEL=Mat('496d92',.303,.075,0.,1,.513)
DELFT=Mat('f5dfb9',.356,.032,.014,1,.413)
INDIGO=timber('29445b')
HYACINTH=timber('436d7f')
SWEET=timber('955234')
ALOE=timber('508789')
WAX=timber('cb9765')
BANANA=fabric('dc9843')
SUNNY=fabric('eeb452')
BUNT=fabric('bb5f39')
GOLD_LEAF=Mat('ffe1a3',.49,.215,.336,1,.561)
LATTE=Mat('563622',.491,.028,0.,3,.573)
TOAST=Mat('bc6934',.678,.038,.019,3,.683)
CRUMB=Mat('db8c43',.704,.018,.021,1,.513)
CUSTARD=Mat('f2c56b',.613,.019,.018,1,.548)
FLOUR=Mat('f7e6bd',.848,.012,0.,3,.556)
APPLE=Mat('bb4933',.267,.034,0.,5)
APRICOT=Mat('ed9929',.313,.031,0.,5)
GLAZE=Mat('fae2ad',.292,.018,.037,5)
MARBLE=Mat('e5c4a4',.471,.164,0.,1,.417)
BRICK=plaster('a44e35')
FIRECLAY=plaster('bb714c')
BAYWOOD=timber('6b492e')
PLUME=aged('445769')

# Door and window opening sizes in metres. Only the top fan encroaches
# on the rectangular lintel, above the tallest standing player.
OPENINGS={
    'front': [(0.,2.318,FLOOR,3.349),(-3.587,2.646,1.204,3.234),(3.475,3.274,1.069,3.234)],
    'back': [(0.,2.059,FLOOR,2.826),(-3.473,2.134,1.382,2.869),(3.379,2.213,1.316,2.931)],
    'west': [(-1.826,1.763,1.376,2.722),(3.136,1.597,1.404,2.754)],
    'east': [(1.293,1.983,FLOOR,3.204),(-1.431,2.036,1.039,3.148),(3.403,1.184,1.287,3.172)],
}


def openings(side):
    sign=1 if side in ('front','east') else -1
    center=0. if side in ('front','back') else CX
    return [((y-center)*sign,w,a,b) for y,w,a,b in OPENINGS[side]]


def rosette(g,x,y,z,w,style=0):
    """Eight indigo petals around a warm yellow heart."""
    with g.frame((x,y,z)):
        g.sign(0,0,0,w,w,DELFT if not style else TILED)
        if not g.near:return
        m=TILED if not style else DELFT
        for k in range(8):
            with g.frame(roll=k*45):
                h=.446 if k%2==0 else .528
                g.ink(-.001,[(0,w*.102),(.071*w,.237*w),(0,h*w),(-.071*w,.237*w)],m)
        with g.frame(roll=45):
            g.sign(-.003,0,0,w*.133,w*.133,GOLDEN)


def pavement(g):
    site(g,'bakery','tile',plaster('d3b694'),rock('836961'))
    if g.near:
        # Inlaid border of encaustic flowers sets out an aisle from the road.
        with g.frame((-.162,0,FLOOR+.003),pitch=-90):
            for s in BOTH:
                y=1.147*s
                g.sign(0,y,0,.343,9.638,TILED)
                for i in range(-13,14):
                    z=.353*i
                    rosette(g,-.002,y,z,.306,i%3==1)
                g.sign(0,y+.254*s,0,.076,9.638,LOAF)
        with g.frame((-3.881,0,FLOOR+.004),pitch=-90):
            disc(g,0,0,0,.68,TILED,32)
            ring(g,-.001,0,0,.581,.04,DELFT)
            wheat(g,-.003,.014,0,.467)
    # A thin pattern continues into the shop, with no lip or step to catch.
    if g.mid:
        for i in range(6):
            with g.frame((-4.918,-3.775+1.549*i,FLOOR+.002),pitch=-90):
                g.sign(0,0,0,.112,.112,TILED)


def wheat(g,x,y,z,h,m=GOLD_LEAF):
    """A hand-drawn stem with eight paired kernels."""
    with g.frame((x,y,z),roll=-14):
        g.sign(0,0,-.116*h,.064*h,1.358*h,m)
        for k in range(4):
            for s in BOTH:
                v=s*.041*h
                u=(.281+.031*k)*h*s
                t=(-.457+.261*k)*h
                g.ink(-.001*s,[(v,t),(u*.797,t+.062*h),(u,t+.256*h),(v,t+.145*h)],m)
        g.ink(-.003,[(0,.471*h),(.097*h,.624*h),(0,.874*h),(-.097*h,.624*h)],m)


def roundel(g,p,r):
    n=lod(g,32,14,8)
    with g.frame(p):
        g.cyl((.011,0,0),(-.104,0,0),r,LOAF,n)
        disc(g,-.107,0,0,.932*r,INDIGO,n)
        if g.mid:
            ring(g,-.11,0,0,.877*r,.038*r,BRASS,n)
        wheat(g,-.115,0,0,.843*r)


def fascia(g):
    """Stepped faience sign on projecting brackets above the main entrance."""
    g.solid((-3.559,.064,4.785),(.39,5.291,1.278))
    with g.frame((X0-.419,.062,4.529)):
        if not g.mid:
            g.box(ZERO,(.283,5.463,1.239),TILED)
            disc(g,-.15,-1.96,.122,.847,LOAF,9)
            disc(g,-.153,-1.96,.122,.665,INDIGO,9)
            for i in range(4):
                g.sign(-.147,.767+.687*(i-1.5),.084,.416,.639,GOLD_LEAF)
            return
        for y in (-2.066,0.,2.066):
            g.box((.151,y,-.327),(.392,.129,.791),INDIGO)
        g.box(ZERO,(.283,5.463,1.239),TILED,.061)
        g.box((-.068,.003,.622),(.268,4.996,.161),OCHRE,.018)
        g.box((-.022,.003,.732),(.193,4.186,.099),CARAMEL,.014)
        g.box((-.113,.002,-.619),(.146,5.512,.122),CARAMEL,.014)
        roundel(g,(-.186,-1.96,.122),.849)
        text(g,-.147,.767,.146,'MIGA',.506,GOLD_LEAF,1.996,4.079,1.323)
        if g.mid:
            g.sign(-.145,.749,-.482,3.399,.025,BRASS)
            text(g,-.149,.787,-.331,'PANADERIA',.128,CHALK,1.426,5.632,1.197)
            trace(g,-.152,(1.291,-.246),(1.344,-.212),.017,CHALK)
            if g.near:
                for s in BOTH:
                    g.sign(-.151,.775+s*1.297,-.331,.579,.03,GOLDEN)
                    g.box((-.085,s*2.716,.0),(.139,.099,1.063),BRASS,.009)
                g.bolts(-.148,0,0,5.082,1.011,.023)
                salt_line(g,-.144,.003,.526,4.712,CARAMEL,4)


def canopy_edge(i,j,n,t):
    """Inner trim and the striped edge are joined at the rounded street corner."""
    u=(i+t)/n
    if j==0:
        return (-3.203,-5.779+11.354*u),(-5.041,-5.779+11.354*u),(-1.,0.,0.)
    if j==2:
        return (-2.923+7.343*u,5.954),(-2.923+7.343*u,6.839),(0.,1.,0.)
    a=pi*(1.-.5*u)
    return ((-2.923+.28*cos(a),5.575+.379*sin(a)),
            (-2.923+2.118*cos(a),5.575+1.264*sin(a)),(cos(a),sin(a),0.))


def striped(g,panel):
    """Scalloped cotton canvas with a deep hem stitched to the rounded frame."""
    counts=(27,7,17) if g.mid else (9,3,7)
    n=counts[panel]
    step=sum(counts[:panel])
    for i in range(n):
        def station(t,d):
            inner,outer,direction=canopy_edge(i,panel,n,t)
            pos=[inner[j]+(outer[j]-inner[j])*d for j in range(2)]
            z=3.639-.374*d-.178*sin(d*2.267)
            return (*pos,z)
        col=(BANANA if (i+step)%2==0 else MUSLIN).vary(i+step,.077)
        color=BUNT if (i+step)%2==0 else COTTON
        rows=5 if g.near else 1
        for k in range(rows):
            pts=[station(t,(k+v)/rows) for t,v in ((0,0),(1,0),(1,1),(0,1))]
            if g.near:cloth(g,pts,col,Z)
            else:
                g.poly(pts,col,Z)
                if g.mid:g.poly([add(p,(0,0,-.01)) for p in pts],col.tint(.821),NZ)
        # Corded valance. Each stripe has its own scallop and flashed welt.
        normal=canopy_edge(i,panel,n,.5)[2]
        def tip(u,h):
            a=station(u,1.)
            drop=.188+.131*sin(u*pi)
            return add(a,(0.,0.,-drop*h))
        cols=5 if g.near else 1
        for k in range(cols):
            a,b=k/cols,(k+1)/cols
            pts=[tip(u,h) for u,h in ((a,0),(a,1),(b,1),(b,0))]
            if g.near:
                cloth(g,pts,col,normal)
                g.poly([add(tip(u,h),mul(normal,.004)) for u,h in ((a,.731),(a,.844),(b,.844),(b,.731))],
                       color,normal)
            else:g.poly(pts,col,normal)
        if g.near and i%4==0 and panel!=1:
            inner=station(.5,.041)
            outer=station(.5,.957)
            g.beam(add(inner,(0,0,-.132)),add(outer,(0,0,-.103)),.023,.026,BRASS)
            g.beam(add(inner,(0,0,-.879)),add(outer,(0,0,-.092)),.029,.029,PLUME)
            g.box(add(inner,(0,0,-.497)),(.046,.044,.837),PLUME)
            g.box(add(inner,mul(normal,-.032)),(.151,.123,.241),BRASS)
    if g.near:
        g.cable([add(station0,(0,0,-.054)) for station0 in
                 [(*canopy_edge(i,panel,n,0.)[1],3.124) for i in range(n+1)]],.021,GILT_FRAME,5)


GILT_FRAME=aged('9d7143')


def arc(g,hole,t):
    """A fanlight above the playable opening with radial wrought-iron spokes."""
    y,w,z0,z1=hole
    door=z0<=FLOOR+.01
    bottom=z1-.527
    if not g.mid:
        g.sign(-.027,y,z1-.173,w,.343,INDIGO)
        if not door:g.sign(-.029,y,z0-.072,w+.252,.143,DELFT)
        return
    n=lod(g,18,7,4)
    for s in BOTH:
        y0=y+s*(.5*w+.073)
        h=bottom-z0+.076
        g.box((-.03,y0,z0+.5*h+.001),(.137,.139,h-.008),INDIGO,.009)
        if g.mid:
            g.box((t+.017,y0,z0+.5*h),(.101,.144,h-.017),INDIGO)
            g.box((-.013,y0,bottom),(.263,.228,.121),DELFT,.009)
            if g.near:
                g.sign(-.103,y0,z0+h*.5,.087,h-.109,HYACINTH)
                g.box((-.093,y0,z0+.172),(.096,.168,.364),BRASS,.007)
    for i in range(n):
        def point(u):
            a=pi*u/n
            return y-.5*w*cos(a),bottom+.463*sin(a)
        a,b=point(i),point(i+1)
        pts=[a,b,(b[0],z1),(a[0],z1)]
        g.ink(-.002,pts,PEARL)
        if g.mid:
            g.poly([(t+.003,u,v) for u,v in pts],ARCHIVE,X)
            g.poly([(x,*p) for x,p in ((0,a),(0,b),(t,b),(t,a))],INDIGO,NZ)
            g.ink(-.034,[a,b,(b[0],b[1]+.101),(a[0],a[1]+.101)],TILED if i%2 else FLAN)
            if g.near:
                g.beam((-.054,*a),(-.054,*b),.062+.004*(i%2),.044,INDIGO)
    g.box((-.037,y,bottom),(.11,w+.087,.087),INDIGO)
    if g.near:
        for i in range(1,8):
            a=pi*i/8
            g.cyl((.066,y+.104*w*cos(a),bottom+.093*sin(a)),
                  (.066,y+.5*w*cos(a),bottom+.469*sin(a)),.015,BRASS,5,caps=False)
            arc0=(.066,y+.104*w*cos(a),bottom+.093*sin(a))
            b=a-pi/8
            g.cyl(arc0,(.066,y+.104*w*cos(b),bottom+.093*sin(b)),.013,BRASS,5,caps=False)
        g.cyl((.066,y-.104*w,bottom),(.066,y+.104*w*cos(pi*7/8),bottom+.093*sin(pi*7/8)),.013,BRASS,5,caps=False)
        disc(g,-.111,y,bottom,.067,BRASS,9)
    if not door:
        g.box((.018,y,z0-.077),(.476,w+.472,.153),DELFT,.013)
        if g.near:
            g.box((-.039,y,z0-.176),(.113,w+.058,.074),HYACINTH)
    elif g.near:
        g.box((.093,y,FLOOR+.014),(.466,w+.087,.027),MARBLE,.006)


def tiled(g,width,holes):
    """Frieze of ceramic stars above a hand-painted blue base."""
    if not g.near:return
    for a,b,z0,z1 in wall_sections(width,HEIGHT,holes):
        if z0>FLOOR+.01:continue
        n=round((b-a)/.304)
        for i in range(n):
            pitch=(b-a)/n
            y=a+(i+.5)*pitch
            rosette(g,-.026,y,.516,min(.296,pitch-.011),i%4==3)
            g.sign(-.025,y,.269,pitch-.012,.166,ENAMEL.vary(i,.211))
            g.sign(-.025,y,.735,pitch-.012,.123,ENAMEL.vary(i*9,.162))


def lights(g,x0,y0,sign=1):
    """A round cast-brass oven light with a ribbed opal shade."""
    if not g.mid:return
    lantern(g,x0,y0,2.287,INDIGO)
    if not g.near:return
    g.box((x0-.076,y0,1.577),(.071,.336,.442),TILED,.022)
    wheat(g,x0-.117,y0,1.568,.186)
    g.bolts(x0-.114,y0,1.576,.261,.367,.014)


def baguette(g,l,r,seed):
    """Twisted bâtard with flour scoring and a tapered blistered crust."""
    m=CRUMB.vary(seed,.124)
    z=.84*r
    g.revolved((0,-.5*l,z),(0,.5*l,z),[(0.,.241*r),(.091,.834*r),(.264,.99*r),(.804,r),(.931,.739*r),(1.,.139*r)],
               [TOAST,m,m,m,TOAST],8)
    for i in range(4):
        y=l*(i-1.5)*.167
        w=.466*r
        # Bend the score over the two top facets of the loaf.
        lift=(.911 if i==0 else .987 if i==3 else 1.034)*r
        for k in BOTH:
            a=(0.,y-.023,z+lift)
            b=(0.,y+.023,z+lift)
            c=(k*w,y+.039*k,z+lift-.168*r)
            g.poly([a,b,c],FLOUR if k>0 else CUSTARD,Z)


def croissant(g,s,seed):
    """Butter crescent bent around a line of rolled dough segments."""
    m=CRUMB.vary(seed,.133)
    pts=[]
    normals=[]
    n=7
    for i,r in enumerate((.014,.033,.031,.047,.044,.063,.071,.061,.041,.046,.026,.031,.011)):
        u=i/12
        a=2.673*(u-.5)
        p=((.117*cos(a)-.064)*s,.158*sin(a)*s,(.019+.039*sin(pi*u))*s)
        ring=[]
        row=[]
        for k in range(n):
            t=tau*k/n+.064
            normal=(cos(a)*cos(t),sin(a)*cos(t),sin(t))
            row.append(normal)
            ring.append(add(p,(normal[0]*r*s,normal[1]*r*s,.826*r*normal[2]*s)))
        pts.append(ring)
        normals.append(row)
    for j in range(len(pts)-1):
        a,b=pts[j:j+2]
        mat=TOAST if j in (1,3,7,9) else m
        for i in range(n):
            p,q,r,t=a[i-1],a[i],b[i],b[i-1]
            # The first side follows the tangent, the second the sweep.
            u,v=normals[j],normals[j+1]
            g.poly([p,t,r],mat,normals=(u[i-1],v[i-1],v[i]))
            g.poly([p,r,q],mat,normals=(u[i-1],v[i],u[i]))
    g.poly(pts[0],TOAST,NY)
    g.poly(pts[-1],TOAST,Y)


def tart(g,r,seed):
    m=CRUMB.vary(seed,.111)
    g.revolved(ZERO,(0,0,r*.527),[(0.,.764*r),(.122,.864*r),(.913,r),(1.,.87*r),(.829,.778*r)],
               [m,m,CUSTARD,TOAST],10)
    cylinder(g,0,0,.423*r,.494*r,r*.83,APRICOT if seed%2 else APPLE,9)
    for i in range(3):
        t=tau*i/3
        y=.356*r*cos(t)
        x=.356*r*sin(t)
        g.revolved((x,y,r*.471),(x,y,r*(.711+.122*noise(i,seed))),
                   [(0,.201*r),(.419,.273*r),(.843,.184*r),(1.,.049*r)],
                   [APPLE if seed%2 else CUSTARD,APRICOT if seed%2 else GLAZE,GLAZE],5)


def tray(g,p,w,d,kind,seed):
    with g.frame(p):
        g.box((0,0,.012),(d,w,.026),GUNMETAL,.007)
        for side in BOTH:
            g.box((side*(.5*d-.006),0,.031),(.016,w-.032,.033),SHELL)
            g.box((0,side*(.5*w-.007),.032),(d-.044,.014,.028),SHELL)
        if kind==0:
            for i in (0,1,2):
                with g.frame(((i-1)*.142,-.013,.028),yaw=-2+3.4*i):
                    baguette(g,w*(.72+.123*noise(seed,i)),.064,seed+i)
        elif kind==1:
            for i,j in product((-1,1),repeat=2):
                with g.frame((i*d*.237,j*w*.235,.027),yaw=27-52*noise(i,j,seed)):
                    croissant(g,.97+.099*noise(seed,j,i),seed+2*i+j)
        else:
            for i,j in product((-1,1),range(3)):
                with g.frame((i*d*.234,(j-1)*w*.327,.029)):
                    tart(g,.1,seed+3*i+j)


def chalk(g,p,w,h,title,seed):
    """Enamel nameplates clipped to the edge of a pastry tray."""
    with g.frame(p,pitch=-12):
        g.box((0,0,0),(.029,w,h),SLATE,.006)
        g.sign(-.017,0,.376*h,w-.039,.008,GOLDEN)
        text(g,-.019,0,.041*h,title,min(.394*h,(w-.083)/len(title)),CHALK,1.442,3.717)
        g.sign(-.017,0,-.349*h,w-.064,.009,GOLDEN)


def showcase(g):
    """Display window. Open air above the second tray keeps the view inside."""
    with g.frame((X0+.083,3.475,1.081)):
        if not g.mid:
            g.sign(-.428,0,.187,3.477,.224,MARBLE)
            return
        g.box((0,0,.029),(.887,3.569,.171),INDIGO,.027,solid=True)
        for s in BOTH:
            g.box((0,1.634*s,-.446),(.723,.117,.853),HYACINTH,.021)
            if g.mid:
                g.beam((-.341,1.634*s,-.053),(-.041,1.634*s,-.462),.066,.074,BRASS)
        if not g.mid:return
        g.box((-.032,0,.134),(.826,3.597,.073),MARBLE,.024)
        g.box((-.003,0,.553),(.624,3.141,.053),WAX,.009)
        for s in BOTH:
            for k in BOTH:
                g.box((s*.269,1.566*k,.364),(.041,.044,.404),BRASS)
        if not g.near:
            for i in range(2):
                g.box((-.081,0,.222+i*.414),(.483,2.833,.106),CRUMB)
            return
        names=('PAN','LUNA','TARTA')
        for k in range(2):
            for i in range(3):
                y=(i-1)*1.021
                choice=(k+i)%3
                tray(g,(.013,y,.171+k*.409),.919,.509,choice,i+17*k)
                x=-.406 if not k else -.306
                chalk(g,(x,y,.216+k*.391),.374,.119,names[choice],i)
        g.box((-.406,0,-.006),(.093,3.321,.109),BRASS,.013)


def oven(g):
    """Masonry oven bank under a corbelled hood and a raised terracotta flue."""
    if not g.mid:return
    with g.frame((.692,Y0+THICK,FLOOR),yaw=270):
        w=2.803
        g.solid((-.593,0,1.741),(1.159,w,3.472))
        g.box((-.591,0,.418),(1.091,w,.789),BRICK,.042)
        g.box((-.577,0,1.753),(1.107,w-.059,1.811),FIRECLAY,.033)
        g.box((-.564,0,3.206),(.834,1.561,1.193),BRICK,.017)
        if not g.mid:return
        g.box((-.627,0,.834),(1.256,w+.077,.156),MARBLE,.018)
        for i in range(4):
            g.box((-.579,0,2.571+i*.133),(1.22-.094*i,w-.161*i,.142),FIRECLAY.vary(i),.011)
        for i in range(2):
            y=(i-.5)*1.331
            g.box((-1.162,y,1.582),(.173,1.246,1.212),INDIGO,.039)
            g.box((-1.211,y,1.664),(.152,1.136,.857),PLUME,.038)
            g.sign(-1.293,y,1.641,.937,.574,ONYX)
            if g.near:
                g.sign(-1.296,y,1.651,.826,.468,LATTE)
                g.sign(-1.3,y,1.481,.809,.048,TOAST.glow(.92))
                g.sign(-1.301,y,1.564,.813,.084,TOAST.glow(.526))
                for k in range(4):
                    v=y-.297+.197*k
                    g.ink(-1.303,[(v-.081,1.534),(v-.078,1.581),(v-.041,1.604),(v+.047,1.61),
                                  (v+.076,1.58),(v+.081,1.534)],LATTE.tint(.476))
                for k in range(2):
                    g.sign(-1.305,y,1.514+.164*k,.862,.017,PLUME)
                trace(g,-1.306,(y-.371,1.801),(y-.206,1.864),.019,TOAST)
                trace(g,-1.306,(y-.324,1.784),(y-.143,1.857),.013,TOAST)
                for s in BOTH:
                    g.box((-1.334,y+s*.342,2.016),(.132,.076,.056),BRASS,.008)
                g.cyl((-1.383,y-.428,2.018),(-1.383,y+.428,2.018),.037,DUSK,9)
                for k in range(4):
                    v=y-.354+.233*k
                    g.cyl((-1.213,v,1.119),(-1.274,v,1.119),.061,GUNMETAL,10)
                    disc(g,-1.276,v,1.119,.053,BRASS,8)
                    with g.frame((-1.278,v,1.119),roll=45*sin(4.451*k+i)):
                        g.sign(0,0,.017,.007,.041,INKPAD)
                disc(g,-1.276,y+.484,1.119,.032,REEF,9)
                # Airing slots at the base of each range.
                g.box((-1.133,y,.417),(.099,1.203,.512),INDIGO,.018)
                for k in range(7):
                    g.sign(-1.188,y,.248+.055*k,.97,.033,GUNMETAL)
        if g.near:
            for i in range(2):
                for k in range(8):
                    y=(k-3.5)*.328
                    g.sign(-1.134,y,2.317+.146*i,.314,.133,BRICK.vary(k+i*5,.233))
            g.box((-1.211,0,2.636),(.087,1.364,.247),TILED,.013)
            text(g,-1.261,0,2.626,'HORNO 03',.126,CHALK,1.481,3.776)


def flour_sack(g,p,r,h,seed):
    """Glazed flour jar and open sack. A folded lip surrounds the flour."""
    with g.frame(p,yaw=seed*17):
        g.revolved(ZERO,(0,0,h),[(0,.663*r),(.213,.964*r),(.476,r),(.819,.876*r),(.843,.928*r),
                    (.976,.867*r),(1.,.776*r),(.883,.743*r)],SACK,9,caps=False)
        cylinder(g,.0,.0,.835*h,.893*h,.771*r,FLOUR,9)
        s=seed%2
        g.cyl((0.,0.,h*.839),(-.163+.34*s,.046,h*1.287),.021,HONEY,6)


def kitchen(g):
    """Stone kneading table, pastry scales and racks of drying pans."""
    with g.frame((0,Y0+THICK,FLOOR),yaw=270):
        for x in (-1.677,2.947):
            counter(g,(-.491,x,0),1.797,.886,.939,HYACINTH,MARBLE)
            if not g.near:continue
            if x>0:
                flour_sack(g,(-.419,x-.551,.943),.197,.427,4)
                flour_sack(g,(-.354,x+.012,.943),.213,.441,11)
                crock(g,(-.663,x+.537,.943),CHINA,.116,.277,7,9)
            else:
                g.box((-.533,x,.971),(.543,1.396,.061),WAX,.013)
                with g.frame((-.498,x-.242,1.081),yaw=-14):
                    g.cyl((0,-.366,0),(0,.366,0),.029,DUSK,9)
                    g.cyl((0,-.247,0),(0,.247,0),.079,RATTAN,10)
                for i in range(3):
                    v=x+.247+.139*i
                    g.revolved((-.524,v,1.003),(-.524,v,1.11),
                               [(0,.059),(.341,.077),(.727,.063),(1.,.021)],FLOUR,7)
                for i in range(23):
                    u=-.706+.356*noise(i,5)
                    v=x-.581+1.187*noise(49,i)
                    g.face((u,v,1.005),(.008+.036*noise(i),0,0),(0,.012,0),FLOUR,Z)


def counter_bar(g):
    """Wood, stone and pressed tin with an open side facing the oven."""
    if not g.mid:return
    with g.frame((.581,-2.323,FLOOR)):
        g.solid((0,0,.546),(1.019,2.273,1.091))
        g.box((.0,0,.547),(.96,2.178,.997),INDIGO,.033)
        g.box((0,0,1.052),(1.086,2.271,.111),MARBLE,.022)
        if not g.mid:return
        g.box((-.461,0,.529),(.063,2.133,.906),HYACINTH,.021)
        g.box((0,0,.093),(.993,2.214,.154),INDIGO)
        g.box((-.491,0,.283),(.071,2.136,.334),TILED)
        if not g.near:return
        for i in range(-3,4):
            rosette(g,-.529,.29*i,.276,.264,i%2==1)
        for s in BOTH:
            y=s*1.053
            g.box((-.496,y,.661),(.078,.073,.713),BRASS)
        g.sign(-.496,0,.727,1.998,.474,INDIGO)
        text(g,-.499,.212,.726,'MIGA',.247,GOLD_LEAF,2.048,4.35,1.165)
        wheat(g,-.504,-.533,.719,.256)
        g.box((-.529,0,.499),(.049,2.137,.045),BRASS,.009)
        # Recessed pay side and worn brass service bell.
        for j in range(3):
            y=(j-1)*.669
            g.box((.477,y,.627),(.033,.628,.548),HYACINTH)
            g.box((.504,y,.767),(.044,.153,.041),BRASS)
        with g.frame((-.311,.693,1.11)):
            g.revolved(ZERO,(0,0,.134),[(0,.104),(.21,.117),(.313,.107),(.368,.079),
                       (.453,.094),(.762,.081),(.946,.047),(1.,.026)],
                       [DUSK,DUSK,DUSK,BRASS,BRASS,BRASS,BRASS],12)
            cylinder(g,0,0,.117,.164,.015,BRASS,7)
            cylinder(g,0,0,.157,.181,.031,BRASS,7)
        with g.frame((-.068,-.494,1.109),yaw=9):
            tray(g,ZERO,.874,.556,1,7)
        # A small wooden till with mechanical keys, viewed from the service side.
        with g.frame((.193,.433,1.109),yaw=176):
            g.box((0,0,.06),(.446,.529,.117),BAYWOOD,.018)
            g.box((.079,0,.177),(.296,.491,.217),HULL_TILL,.022)
            g.box((.166,0,.311),(.128,.536,.193),INDIGO,.039)
            g.sign(.095,0,.332,.4,.086,GOLD_LEAF)
            for i,j in product(range(3),range(5)):
                cylinder(g,-.167+i*.063,(j-2)*.064,.099,.156+i*.041,.023,
                         BRASS if j==4 else DELFT,6)
            g.sign(-.224,0,.064,.423,.059,DRIFT_COFFEE)
            g.box((-.227,0,.066),(.023,.126,.024),BRASS)
            with g.frame((.223,0,.306),yaw=180):
                g.sign(-.006,0,0,.433,.117,INKPAD)
                text(g,-.008,0,0,'12.50',.069,GOLD_LEAF,1.431,4.014)


HULL_TILL=aged('5e827c')
DRIFT_COFFEE=timber('965938')


def rack(g):
    """The last trays are cooling on a baker's trolley by the service door."""
    with g.frame((X1-THICK,-3.563,FLOOR)):
        g.solid((-.447,0,1.112),(.741,1.766,2.217))
        if not g.mid:return
        for i in range(5):
            z=.292+.423*i
            g.box((-.466,0,z),(.724,1.72,.069),WAX)
            if g.near:
                for s in BOTH:
                    g.box((-.826,.684*s,z),(.04,.087,.089),BRASS)
                with g.frame((-.467,0,z+.036),yaw=0):
                    if i in (0,3):
                        tray(g,ZERO,1.289,.537,0,21+i)
                    elif i==2:
                        for k in range(4):
                            g.box((-.012,0,.043+.046*k),(.574,1.402,.042),GUNMETAL,.007)
                    elif i==4:
                        for k in range(3):
                            crock(g,(.047,(k-1)*.396,0),[CHINA,MARINA,CHINA][k],.111,.298,8+k,8,True)
        for s,t in product(BOTH,repeat=2):
            x=-.461+s*.334
            y=t*.821
            g.box((x,y,1.139),(.067,.067,2.078),PLUME)
            if g.near:
                g.cyl((x,y-.024,.097),(x,y+.024,.097),.094,INKPAD,7)
                g.cyl((x,y-.038,.097),(x,y+.038,.097),.039,STEEL,7)
        if g.near:
            for s in BOTH:
                g.beam((-.114+.018*s,.819*s,.391),(-.114+.018*s,-.819*s,2.037),.027,.028,STEEL)
            g.box((-.468,.821,2.15),(.711,.049,.044),PLUME)
            g.box((-.468,-.821,2.15),(.711,.049,.044),PLUME)


def coffee(g):
    """Pearl café machine, stacked demitasses and hand-lettered order board."""
    with g.frame((X1-THICK,.0,FLOOR)):
        counter(g,(-.367,4.731,0),1.811,.687,.997,HYACINTH,MARBLE)
        if not g.mid:return
        with g.frame((-.403,4.342,1.001)):
            g.box((0,0,.31),(.536,.811,.513),BRICK,.037)
            g.box((-.126,0,.103),(.486,.871,.143),PLUME,.017)
            g.box((-.109,0,.586),(.511,.899,.171),BRICK,.013)
            if g.near:
                g.sign(-.369,0,.597,.681,.116,INDIGO)
                text(g,-.371,0,.599,'MIGA',.081,DELFT,1.717,5.531)
                for s in BOTH:
                    v=s*.24
                    cylinder(g,-.32,v,.398,.526,.061,BRASS,8)
                    cup(g,(-.333,v,.176),25*s,CHINA,.059,.101,s)
                    cup(g,(-.07,v,.672),-41*s,CHINA,.058,.097,s)
                    g.cyl((-.314,v,.416),(-.516,v+.104*s,.392),.024,DUSK,7)
                cylinder(g,-.081,0,.661,.797,.117,COPPER,10)
        if g.near:
            crock(g,(-.317,5.321,.998),NAVY,.119,.342,9,10)
            crock(g,(-.404,5.011,.998),CHINA,.113,.297,3,9)
            # A menu goes in the solid bay between the oven rack and the door.
            with g.frame((0,-1.691,1.816)):
                g.box((-.081,0,0),(.143,.833,1.389),WAX,.013)
                g.sign(-.156,0,0,.756,1.31,SLATE)
                text(g,-.161,0,.473,'HOY',.127,CHALK,1.544,4.513,1.092,.131)
                g.sign(-.161,0,.302,.634,.019,GOLDEN)
                for i,(name,price) in enumerate((('TARTA','3'),('PAN','1'),('LUNA','2'),('CAFE','2'))):
                    z=.191-.154*i
                    text(g,-.161,-.117,z,name,.072,CHALK,1.336,3.713)
                    text(g,-.161,.256,z,price,.076,GOLDEN,1.386)
                trace(g,-.163,(-.023,-.222),(.003,-.197),.009,CHALK)
                g.sign(-.161,0,-.409,.61,.011,GOLDEN)
                wheat(g,-.162,0,-.519,.109)


def settee(g):
    """Arc table with a fixed bench, outdoor menu and ceramic cups."""
    if not g.mid:return
    with g.frame((-1.221,Y1-THICK,FLOOR),yaw=90):
        g.solid((-.434,0,.529),(.779,2.213,1.036))
        g.box((-.43,0,.267),(.742,2.177,.481),INDIGO,.043)
        g.box((-.124,0,.711),(.188,2.138,.619),HYACINTH,.027)
        if g.near:
            for i in range(3):
                g.box((-.509,.704*(i-1),.519),(.696,.677,.174),MUSLIN,.063)
                g.box((-.255,.704*(i-1),.793),(.152,.674,.462),TOWEL_BAKE,.051)
        g.solid((-1.509,0,.398),(.993,.994,.792))
        if not g.mid:return
        cylinder(g,-1.509,0,.033,.128,.346,PLUME,lod(g,14,7,5))
        cylinder(g,-1.509,0,.113,.723,.089,BRASS,9)
        cylinder(g,-1.509,0,.696,.776,.521,MARBLE,lod(g,19,10,5))
        if g.near:
            cylinder(g,-1.509,0,.715,.764,.531,BRASS,18,cap=False)
            crock(g,(-1.509,.176,.779),NAVY,.068,.207,8)
            cup(g,(-1.428,-.266,.779),-16,MARINA)
            cup(g,(-1.276,.226,.779),17,CHINA)
            for i in range(6):
                a=tau*i/6
                blade(g,(-1.509,.176,.968),a,.116,.176,.047,Mat(('5c763c','598044')[i%2]),3,.773)
            g.face((-1.714,-.099,.781),(.244,0,0),(0,.163,0),BOND,Z)
            g.face((-1.631,-.099,.783),(.031,0,0),(0,.124,0),CINNAMON,Z)
            for i in range(7):
                g.face((-1.679-.019*i,-.107,.783),(.008,0,0),(0,.096,0),INKPAD,Z)


TOWEL_BAKE=fabric('bd6b40')


def flue(g):
    """Sun-baked brick stack and terracotta chimney pots above the oven bank."""
    with g.frame((.692,-5.061,4.223)):
        g.box((0,0,.131),(1.428,1.411,.376),PLUME,.041)
        g.solid((0,0,1.076),(1.214,1.219,2.211))
        g.box((0,0,1.214),(1.161,1.167,1.983),FIRECLAY,.026)
        g.box((0,0,2.176),(1.391,1.364,.217),FLAN,.022)
        if g.mid:
            g.box((0,0,.302),(1.34,1.351,.156),BRICK,.012)
            g.box((0,0,2.018),(1.242,1.251,.109),BRICK,.011)
        for side in BOTH:
            y=.312*side
            g.cyl((0,y,2.183),(0,y,2.632),.234,BRICK,lod(g,13,7,5),.221)
            if g.near:
                cylinder(g,0,y,2.563,2.678,.243,FIRECLAY,12)
                cylinder(g,0,y,2.654,2.681,.183,ONYX,12)
        if g.near:
            for yaw in range(0,360,90):
                with g.frame(yaw=yaw):
                    for row in range(9):
                        for i in range(-2,3):
                            x=(i+.5*(row%2))*.339
                            a,b=max(-.576,x-.164),min(.576,x+.164)
                            if b-a>.027:
                                g.sign(-.588,(a+b)*.5,.465+.173*row,b-a,.163,
                                       BRICK.vary(i*38+row+yaw,.211))
                    g.sign(-.594,0,1.827,1.099,.121,INDIGO)


def skybox(g):
    """Little doghouse rooflight over the shop. A dark blue strip breaks up the roof."""
    with g.frame((.931,1.246,4.221)):
        g.solid((0,0,.399),(3.177,3.664,.857))
        g.box((0,0,.12),(3.221,3.673,.303),CARAMEL,.027)
        g.box((0,0,.527),(3.039,3.458,.564),PEARL,.026)
        g.box((0,0,.876),(3.351,3.708,.176),FLAN,.028)
        if g.mid:
            for a in range(0,360,90):
                d,w=(3.039,3.458) if a%180==0 else (3.458,3.039)
                with g.frame(yaw=a):
                    g.sign(-.5*d-.007,0,.559,w-.213,.383,PANES)
                    if g.near:
                        for i in range(-4,5):
                            g.box((-.5*d-.023,i*(w-.331)/8,.547),(.066,.061,.502),INDIGO)
            if g.near:
                g.face((0,0,.968),(2.846,0,0),(0,3.379,0),PANES,Z)
                for i in range(-3,4):
                    g.box((.478*i,0,.971),(.067,3.484,.072),SHELL)
                for side in BOTH:g.box((0,1.689*side,.969),(2.917,.057,.086),PLUME,.007)


def roof(g):
    g.part('roof','roof')
    g.box((CX,0,4.083),(8.346,12.377,.288),FLAN,.044,solid=True,grid=1.579)
    if g.mid:
        g.face((CX,0,4.232),(8.197,0,0),(0,12.262,0),PEARL,Z,grid=1.223)
        if g.near:
            for i in range(-3,4):
                g.face((CX+i*1.018,0,4.234),(.013,0,0),(0,11.919,0),BISQUE,Z)
            for i in range(-4,5):
                g.face((CX,i*1.294,4.236),(8.167,0,0),(0,.011,0),FRECKLE,Z)
    for side,p,yaw,w in elevations(8.146,12.158,.187,CX):
        with g.frame(p,yaw=yaw):
            g.box((.093,0,4.414),(.186,w,.413),PEARL,.013,solid=True)
            g.box((.101,0,4.642),(.264,w-(.108 if side in ('west','east') else .007),.066),BRICK,.011)
            if g.mid:
                g.sign(-.002,0,4.497,w-.019,.121,TILED)
                if g.near:
                    for j in range(16):
                        y=(j-7.5)*(w-.367)/15.
                        g.sign(-.004,y,4.505,.057,.091,GOLDEN)
                    g.scuff(-.003,0,4.293,w-.091,.079,FLAN,11,17)
            if side=='front':
                with g.frame((0,0,.011)):
                    g.box((-.104,0,4.971),(.216,4.715,.724),PEARL,.024,solid=True)
            elif side=='east' and g.mid:
                g.box((-.087,-.108,4.457),(.177,3.272,.803),TILED,.037)
                text(g,-.181,.186,4.443,'MIGA',.408,GOLD_LEAF,2.113,4.759,1.174)
                wheat(g,-.187,-1.082,4.431,.369)
    flue(g)
    skybox(g)
    if g.mid:
        for i in range(5):
            y=(i-2)*2.272
            g.box((CX,y,3.867),(7.412,.126,.178),BAYWOOD)
        for x,y in ((-1.153,-2.272),(2.824,-2.272),(-1.217,2.272),(2.617,2.272)):
            pendant(g,(x,y,3.897),.769,PLUME)
        ceiling_fan(g,(.049,0,3.853))
        if g.near:
            for s in BOTH:
                for j in range(-2,3):
                    g.box((CX+s*2.169,2.268*j,3.784),(.075,.204,.085),BRASS)


def back(g):
    rack(g)
    coffee(g)
    with g.frame((X1,0,0),yaw=180):
        for y in (-5.355,5.347):
            downpipe(g,y,4.011,PLUME)
        if g.mid:
            lights(g,-.014,-1.648)
            g.box((-.061,1.698,1.873),(.117,.879,.674),INDIGO,.014)
            if g.near:
                text(g,-.127,1.694,1.981,'MIGA',.142,GOLD_LEAF,1.862,4.11,1.073)
                g.sign(-.13,1.697,1.861,.726,.018,BRASS)
                text(g,-.129,1.689,1.741,'DELIVERY',.079,CHALK,1.429,3.883)


def west(g):
    oven(g)
    kitchen(g)
    if not g.mid:return
    with g.frame((0,Y0,0),yaw=90):
        g.box((-.091,-.593,1.922),(.189,2.411,1.441),LOAF,.036)
        g.sign(-.189,-.593,1.916,2.299,1.347,PEARL)
        if g.mid:
            wheat(g,-.191,-.607,2.273,.273,CARAMEL)
            text(g,-.196,-.593,1.841,'MIGA',.327,TILED,1.936,4.367,1.166)
            if g.near:
                text(g,-.196,-.593,1.464,'PAN DE MAR',.091,LOAF,1.461,4.361)
                g.bolts(-.194,-.592,1.926,2.19,1.217,.019)
                g.scuff(-.191,-.576,1.331,2.122,.094,FRECKLE,3,14)
                meter(g,.979,1.479)
                wall_lamp(g,-2.077,2.212)


def bakery(g):
    pavement(g)
    for side,p,yaw,width in elevations(DEPTH,WIDTH,THICK,CX):
        g.part(side,'wall')
        holes=openings(side)
        with g.frame(p,yaw):
            skin=PEARL if side in ('front','east') else FLAN
            render_wall(g,width,HEIGHT,holes,THICK,skin,plaster('e9cda1'),
                        base=(.822,SALT_BLUE),ends=side in ('front','back'))
            for hole in holes:
                if side in ('front','east'):
                    arc(g,hole,THICK)
                else:
                    casing(g,hole,THICK,INDIGO,PEARL)
            if side in ('front','east'):
                tiled(g,width,holes)
            if g.mid:
                g.box((-.058,0,3.738),(.146,width-.013,.231),LOAF,.009)
                for s in BOTH:
                    y=s*(width*.5-.089)
                    g.box((-.035,y,1.952),(.147,.184,3.607),FLAN,.011)
                    g.box((-.023,y,.489),(.173,.218,.647),SALT_BLUE)
            if side=='front':
                lights(g,-.026,1.497)
                lights(g,-.026,-1.681)
        if side=='front':
            showcase(g)
            striped(g,0)
            striped(g,1)
            fascia(g)
            counter_bar(g)
        elif side=='east':
            striped(g,2)
            settee(g)
        elif side=='back':
            back(g)
        else:
            west(g)
    roof(g)
