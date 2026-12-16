"""Cooperativa Valle. A northlight citrus packing house on the freight plot."""
from civic import *

D,W,T,CX,CY=SHED
X0,X1=-D*.5,D*.5
Y0,Y1=-W*.5,W*.5
H=5.263
GUTTER=5.459
RIDGE=7.433
SKIN=.233
START=-8.227
BAY=5.486
PITCH=4.837
EDGE=6.206
PROFILE=[(START+BAY*j,GUTTER) if not k else (START+BAY*j+PITCH,RIDGE)
         for j in range(3) for k in (0,1)]+[(START+BAY*3,GUTTER)]
OLD_LIME=plaster('c7b491')
PUDDLE=plaster('978b72')
TERRA=plaster('8c4934')
WARM=plaster('b86749')
PINE=aged('365742')
VERDANT=aged('63805a')
LEAF=aged('89a273')
PIP=aged('d2c292')
WHEAT=aged('e6bc62')
CAUSTIC=aged('dfa336')
NECTAR=aged('eb8a29')
PULP=aged('ef6423')
TANGERINE=aged('bc5026')
JELLY=aged('7d3523')
RUSTY=aged('8f5643')
GREY=aged('656963')
RAFTER=aged('375146')
PRIMER=aged('9aa18a')
MACHINE=aged('297062')
GRADER=aged('539576')
WRAPS=aged('6c7249')
BAND=Mat('393c36',.841,.012,.0,3,.941)
HAZARD=Mat('f8c049',.571,.134,.0,1,.786)
OIL=Mat('344237',.389,.414,.0,5)
SKYLEAD=Mat('3d6369',.291,.419,.042,5)
LENS=Mat('639da3',.226,.518,.039,5)
DUSTY=Mat('a19987',.754,.022,.0,1,.758)
LOAM=Mat('716553',.889,.018,.0,1,1.144)
JUICE=Mat('ffa323',.496,.063,.029,1,.481)
ZEST=Mat('ef7525',.683,.026,.0,1,.848)
LEMON=Mat('ecad25',.662,.017,.0,1,.931)
LIMEFRUIT=Mat('a9be3f',.581,.017,.0,1,.919)
PAPER=Mat('f7e6ac',.575,.062,.015,1,.61)
PEEL=Mat('e85815',.491,.073,.0,1,.736)
LEAVES=Mat('518352',.539,.019,.0,1,.873)
DIODE=lamp('fff0c1',1.8)


def slice_mark(g,x,y,z,r,leaf=True):
    """Export crate stencil, a cut orange with its stems still attached."""
    n=lod(g,25,11,7)
    disc(g,x,y,z,r,PEEL,n)
    disc(g,x-.004,y,z,r*.846,PAPER,n)
    if g.mid:
        for i in range(8):
            lo=i*tau/8+.047
            hi=(i+1)*tau/8-.047
            pts=[(y+.071*r*cos((lo+hi)*.5),z+.071*r*sin((lo+hi)*.5))]
            for j in range(3):
                a=lo+(hi-lo)*j*.5
                pts.append((y+.774*r*cos(a),z+.774*r*sin(a)))
            g.ink(x-.008,pts,JUICE if i%2 else ZEST)
    if leaf:
        for s in BOTH:
            def at(u,v):
                return y+s*u*r,z+v*r
            g.ink(x-.013,[at(.0,.926),at(.193,1.274),at(.667,1.419),at(.981,1.423),
                          at(.714,1.041),at(.131,.887)],LEAVES.tint(1.+s*.195))
            if g.near:
                trace(g,x-.017,at(.102,.982),at(.796,1.327),.031*r,PINE)


def company(g):
    """Painted sign fixed to the shutter head, enamel overspray on the rails."""
    z=5.042
    y=LOAD_IN[0]
    x=-.312
    g.box((x,y,z),(.294,5.866,.967),PINE,.027)
    if g.mid:
        g.box((x-.067,y,z+.502),(.324,6.067,.073),NECTAR,skip=(X,))
        g.box((x-.063,y,z-.486),(.319,5.986,.063),PIP,skip=(X,))
        slice_mark(g,x-.166,y-2.287,z-.047,.384)
        text(g,x-.164,y+.451,z+.009,'NARANJA',.497,PAPER,2.391,5.189,1.123,.279)
        if g.near:
            for s in BOTH:
                g.sign(x-.167,y+.444,z+s*.372,4.372,.031,NECTAR)
                salt_line(g,x-.168,y,z+.43*s,5.701,VERDANT,s+4)
                for j in BOTH:
                    disc(g,x-.171,y+2.803*s,z+j*.412,.021,BRASS,8)
    else:
        g.sign(x-.17,y,z,5.641,.631,NECTAR)


def label_mural(g):
    """Screen-printed shipping label on a reclaimed patch of green siding."""
    with g.frame((-.086,-6.168,2.887)):
        g.box((-.056,.0,.0),(.137,2.634,3.456),TANGERINE,.021,skip=(X,))
        g.sign(-.131,.0,.0,2.481,3.273,PAPER)
        g.sign(-.135,.0,-.013,2.339,3.162,PINE)
        slice_mark(g,-.14,.0,.252,.867)
        if not g.mid:return
        text(g,-.142,.0,-.909,'VALLE',.368,PAPER,2.369,5.337,1.05)
        if g.near:
            text(g,-.143,.0,-1.318,'COOPERATIVA',.119,PAPER,1.661,4.519)
            g.sign(-.146,.0,-.65,1.912,.029,NECTAR)
            for s in BOTH:
                for i in range(7):
                    angle=.141+.142*i
                    def point(a):
                        return s*1.064*cos(a),.261+1.179*sin(a)
                    g.ink(-.139,[(.0,.261),point(angle),point(angle+.081)],HAZARD)
                for v in BOTH:
                    disc(g,-.145,1.237*s,1.611*v,.024,BRASS,6)


def daylight(g,lo,hi):
    """Sawtooth northlight with rolled zinc laps on the back of each rise."""
    peak=lo+PITCH
    span=2*EDGE
    dz=RIDGE-GUTTER
    v=peak+.5*(hi-peak)
    z=(GUTTER+RIDGE)*.5
    n=lod(g,17,8,2)
    for lower,upper,za,zb,outer,liner in ((lo,peak,GUTTER,RIDGE,PRIMER,OLD_LIME),
                                            (peak,hi,RIDGE,GUTTER,SKYLEAD,LENS)):
        delta=(.0,upper-lower,zb-za)
        c=(.0,(upper+lower)*.5,z)
        g.face(c,(span,0.,0.),delta,liner,NZ,grid=2.176)
        g.face(add(c,(0.,0.,SKIN)),(span,0.,0.),delta,outer,Z,grid=2.534)
        for s in BOTH:
            g.face((s*EDGE,c[1],z+.5*SKIN),delta,(0.,0.,SKIN),PINE,mul(X,s))
            if g.mid:
                bar(g,s*(EDGE+.026),(lower,za+SKIN-.043),(upper,zb+SKIN-.043),.173,.167,RAFTER)
        for i in range(n):
            x=-EDGE+span*(i+.5)/n
            if g.near:
                g.face((x,c[1],z+SKIN+.003),(span/n-.021,0.,0.),delta,outer.vary(i+lo,.142),Z)
                if lower==lo:
                    # Mineral tracks below a flashing joint.
                    w=.031+.145*noise(i,lo)
                    g.face((x+.139,lower+PITCH*.787,GUTTER+dz*.787+SKIN+.006),(w,0.,0.),mul(delta,.409),
                           outer.tint(.831),Z)
            if i and g.mid:
                width=.046 if lower==lo else .098
                z0=SKIN if lower==lo else .087
                bar(g,x-.5*span/n,(lower,za+z0),(upper,zb+z0),width,.078 if lower==lo else .34,
                    GREY if lower==lo else RAFTER)
    g.box((.0,peak,RIDGE+SKIN),(span+.274,.224,.117),TANGERINE)
    g.box((.0,lo,GUTTER+SKIN-.046),(span+.198,.222,.134),PINE)
    if g.mid:
        g.box((.0,v,z+.062),(span+.183,.155,.239),RAFTER)
    if g.near:
        # Seven tread-height colliders across each broad slope. The steeper
        # glazed face is a single drop, with no nonexistent horizontal shelves.
        for u,w,q in levels([(lo,GUTTER),(peak,RIDGE)],.304):
            volume(g,-EDGE,EDGE,u,w,q-.156,q+SKIN)
        volume(g,-EDGE,EDGE,peak-.013,hi+.012,GUTTER-.143,RIDGE+SKIN-.031)
        for s in BOTH:
            g.box((s*EDGE,peak,RIDGE+.032),(.119,.27,.273),NECTAR)
        for x in (-5.443,-2.698,.066,2.764,5.416):
            bar(g,x,(lo,GUTTER-.061),(peak,RIDGE-.061),.176,.189,RAFTER)
            bar(g,x,(peak,RIDGE-.101),(hi,GUTTER-.106),.19,.166,RAFTER)
            g.box((x,(lo+hi)*.5,5.291),(.147,hi-lo-.041,.151),RAFTER)
            for k in range(3):
                v0=lo+.634+1.414*k
                v1=v0+1.036
                g.beam((x,v0,5.279),(x,v1,GUTTER+dz*(v1-lo)/PITCH-.064),.078,.097,RAFTER)
            g.box((x,peak,6.299),(.128,.143,2.099),RAFTER)


def worklight(g,x,y):
    stem=.421 if -4.7<y<1.17 else .0
    with g.frame((x,y,5.294+stem)):
        g.cyl((0.,0.,.042-stem),(0.,0.,-.721),.02,CAST,6)
        g.cyl((0.,0.,-.687),(0.,0.,-.875),.124,RAFTER,9,r2=.163)
        g.cyl((0.,0.,-.826),(0.,0.,-.997),.117,GRADER,13,r2=.393)
        g.cyl((0.,0.,-.992),(0.,0.,-1.024),.346,DIODE,13,r2=.231)
        g.cyl((0.,0.,-1.018),(0.,0.,-1.107),.167,DIODE,9,r2=.091)


def roof(g):
    g.part('roof','roof')
    for j in range(3):
        lo=START+BAY*j
        daylight(g,lo,lo+BAY)
        if g.near:
            for x in (-2.698,2.764):
                worklight(g,x,lo+2.664)
    for s,y in ((-1,START),(1,START+3*BAY)):
        g.face((0.,y,GUTTER+.5*SKIN),(EDGE*2,0.,0.),(0.,0.,SKIN),RAFTER,mul(Y,s))
        if g.mid:
            g.box((.0,y,GUTTER+.032),(2*EDGE+.217,.236,.202),GREY)


def lintel(g,x,s):
    rake(g,x,x+s*T,Y0,Y1,PROFILE,H,VERDANT,PUDDLE,PINE,37,False)
    for j in range(3):
        a=START+BAY*j
        b=a+PITCH
        h=RIDGE-GUTTER
        if g.near:
            for k in range(3):
                lower=a+PITCH*k/3
                upper=a+PITCH*(k+1)/3
                z=GUTTER+h*(k+.5)/3.
                volume(g,min(x,x+s*T),max(x,x+s*T),max(Y0,lower),min(Y1,upper),H,z)
            volume(g,min(x,x+s*T),max(x,x+s*T),b,min(Y1,a+BAY),H,GUTTER+.659*h)
        if g.mid:
            # Louvered eaves keep the fruit shed cool below the glazing.
            with g.frame((x,b-1.137,6.086),0 if s>0 else 180):
                g.box((-.126,.0,.0),(.189,1.381,.612),RAFTER,.013,skip=(X,))
                if g.near:
                    for i in range(4):
                        g.face((-.232,.0,.193-.127*i),(0.,1.26,.0),(.093,0.,.105),PIP,NX)


def lap_siding(g,width,holes,top):
    """Individual pressed steel flutes and three exposed courses of fired brick."""
    if not g.near:return
    for j,(a,b,base,hi) in enumerate(wall_sections(width,top,holes)):
        w=b-a
        lo=max(base,1.437)
        if hi>lo+.123:
            n=max(1,round(w/.297))
            for i in range(n):
                y=a+(i+.5)*w/n
                h=hi-lo-.058
                z=(hi+lo)*.5
                tint=VERDANT.vary(j*17+i,.154)
                g.face((-.044,y,z),(0.,.041,.0),(0.,0.,h),tint,NX)
                for s in BOTH:
                    g.face((-.022,y+s*.042,z),(.044,s*.043,0.),(0.,0.,h),tint.tint(.957+s*.177),NX)
                if i%3==0:
                    g.sign(-.013,y+w*.233/n,lo+.079,w*.391/n,.136,LEAF.tint(.788))
        if base>FLOOR+.067:continue
        hi=min(1.386,hi-.039)
        ht=hi-FLOOR
        if ht<.16:continue
        rows=round(ht/.209)
        for row in range(rows):
            z=FLOOR+ht*(row+.5)/rows
            n=max(1,round(w/.451))
            for i in range(-1,n):
                v=a+(i+.5*(row%2))*w/n
                p,q=max(a,v),min(b,v+w/n)
                if q-p<.064:continue
                g.sign(-.021,(p+q)*.5,z,q-p-.018,ht/rows-.016,
                       WARM.vary(row+29*i+37*j,.207).tint(.741+.267*(row+1)/rows))
        if hi>1.31:
            g.box((-.059,.5*(a+b),1.411),(.143,w-.013,.088),OLD_LIME,skip=(X,NZ,Y,NY))


def cargo(g,hole,front):
    y,w,a,b=hole
    for s in BOTH:
        v=y+s*(.5*w+.176)
        g.box((-.072,v,(a+b)*.5),(.246,.262,b-a+.019),RAFTER,skip=(X,NZ))
        if g.mid:
            g.box((-.119,v,.803),(.224,.333,1.286),NECTAR,skip=(X,NZ))
            if g.near:
                g.chevrons(-.237,v,.766,.305,.923,BAND,CAUSTIC,2,.581)
                g.box((T+.024,v,(a+b)*.5),(.183,.216,b-a+.043),PINE,skip=(NX,NZ))
                for i in range(6):
                    disc(g,-.199,v,1.649+.516*i,.026,STEEL,6)
        v=y+s*2.824
        g.box((-.411,v,.713),(.237,.241,1.114),CAUSTIC,.041,solid=True,skip=(NZ,))
        if g.near:
            for h in (.583,1.036):
                g.box((-.411,v,h),(.249,.266,.159),BAND,skip=(Z,NZ))
            g.box((-.411,v,.216),(.283,.291,.092),PINE,skip=(NZ,))
    if g.mid:
        g.box((.237,y,b+.321),(.474,w+.431,.599),GREY,.019,skip=(NX,))
        if g.near:
            for i in range(6):
                g.box((.479,y,b+.052+.087*i),(.047,w+.177,.051),PRIMER,skip=(NX,Y,NY))
    if front:
        company(g)
        label_mural(g)
    else:
        g.box((-.121,y,b+.363),(.304,w+.597,.693),PINE,.017)
        if g.mid:
            text(g,-.286,y,b+.351,'CARGA',.398,PAPER,2.124,5.998,1.067)
            for s in BOTH:
                g.chevrons(-.282,y+s*1.969,b+.341,.942,.374,HAZARD,RAFTER,5,.394)


def lower_gate(g,hole):
    y,w,a,b=hole
    casing(g,hole,T-.003,PINE,TANGERINE,False)
    if g.mid:
        g.box((-.251,y,b+.412),(.554,w+.683,.111),NECTAR,.018)
        if g.near:
            for s in BOTH:
                v=y+s*(.5*w+.226)
                g.beam((-.07,v,b-.17),(-.443,v,b+.416),.072,.081,RAFTER)
            g.box((-.166,y,b+.214),(.211,w+.141,.312),PINE)
            text(g,-.278,y,b+.217,'PERSONAL',.172,PAPER,1.857,3.718)


def siding(g):
    for part,(x,y,z),angle,width in elevations(*SHED):
        g.part(part,'wall')
        hi=H
        if part=='front':
            holes=[LOAD_IN,PACKERS]
        elif part=='back':
            holes=[LOAD_OUT,(-3.186,2.658,2.194,4.076)]
        elif part=='west':
            holes=[(-2.919,4.155,2.727,4.589),(2.914,4.156,2.727,4.589)]
            hi=profile_z(PROFILE,Y0)
        else:
            holes=[GROWERS,(-3.173,2.377,1.617,3.939),(3.139,2.459,1.871,4.093)]
            hi=profile_z(PROFILE,Y1)
        with g.frame((x,y,z),angle):
            render_wall(g,width,hi,holes,T,VERDANT,OLD_LIME,(1.382,MARL),part in ('front','back'),grid=1.837)
            lap_siding(g,width,holes,hi)
            for hole in holes:
                y0,w,a,b=hole
                if w>4.8:cargo(g,hole,part=='front')
                elif a<.25:lower_gate(g,hole)
                else:
                    casing(g,hole,T,PINE,PIP,False)
                    if part=='west' or part=='east' and y0>0.:
                        glazed(g,hole,T,SKYLEAD,5 if part=='west' else 3,PINE)
                        if g.mid:g.box((T*.5,y0,(a+b)*.5),(.188,w+.062,.088),PINE,skip=(Y,NY))
            if g.mid:
                g.box((-.062,.0,H-.104),(.178,width-.019,.174),PINE,skip=(X,))
                for s in BOTH:
                    v=s*(width*.5-.148)
                    g.box((-.091,v,(H+FLOOR)*.5),(.201,.233,H-FLOOR+.014),PINE,skip=(X,NZ))
                    if g.near:
                        g.box((-.119,v,.589),(.233,.272,.864),RUSTY,skip=(X,NZ))
                        g.box((T+.073,v-s*.119,(H+FLOOR)*.5),(.181,.153,H-FLOOR-.019),PINE,skip=(NX,NZ))
        if part in ('front','back'):
            lintel(g,x,1 if part=='front' else -1)
        if part=='front':
            intake(g)
        elif part=='back':
            dispatch(g)
        elif part=='west':
            orchard_line(g)
            for s in BOTH:feed_pipe(g,(s*5.297,Y0,.0),90)
        else:
            produce(g)
            for s in BOTH:feed_pipe(g,(s*5.332,Y1,.0),270)


def citrus(g):
    paving(g,'citrus',DUSTY,VOLCANIC)
    traffic(g)
    siding(g)
    roof(g)


def fruit(g,p,r,m,seed,stem=False,buried=False,hero=False):
    """Sun-warmed fruit with a shallow navel, deflected twigs and uneven rind."""
    if not g.near:return
    with g.frame(p,yaw=seed*117.6):
        n=11 if hero else 8 if buried else 7
        color=m._replace(tex=5,metal=.011,rough=.583).vary(seed,.122)
        # Shared latitude normals keep this lightweight in the full harvest
        # bins. The lower ring of a packed orange terminates inside the pile.
        rows=([(-.812,.574),(-.319,.937),(.264,.966),(.793,.609)] if hero else
              [(-.584,.804),(.051,.985),(.704,.709)])
        points=[]
        for j,(z,radius) in enumerate(rows):
            ring=[]
            for i in range(n):
                t=tau*(i+.323*j)/n
                d=radius*r*(.959+.063*noise(seed,i))
                ring.append((cos(t)*d,sin(t)*d,z*r))
            points.append(ring)
        # Wrap one cylindrical chart on the fruit instead of projecting
        # every individual triangle. Adjacent faces now share vertices.
        def surface(q,uv):
            nn=tuple(unit(v) for v in q)
            g.poly(q,color,nn[0],uv,nn)
        def chart(i,j):
            return ((i+.323*j)*r*.839,j*.781*r)
        for i in range(n):
            for j,(lower,upper) in enumerate(zip(points,points[1:])):
                a,b,c,d=lower[i-1],lower[i],upper[i],upper[i-1]
                u,v,w,t=chart(i-1,j),chart(i,j),chart(i,j+1),chart(i-1,j+1)
                surface([a,b,d],[u,v,t])
                surface([b,c,d],[v,w,t])
            if not buried:
                surface([(.0,.0,-.965*r),points[0][i],points[0][i-1]],
                        [chart(i-.5,-1),chart(i,0),chart(i-1,0)])
            last=len(points)-1
            surface([(.0,.0,.961*r),points[-1][i-1],points[-1][i]],
                    [chart(i-.5,last+1),chart(i-1,last),chart(i,last)])
        if stem:
            a=(.0,.0,.862*r)
            b=(1.299*r,.0,1.336*r)
            for s in BOTH:
                coords=[a,(r*.467,s*r*.364,r*1.373),b]
                g.poly(coords,LEAVES,Z)
                g.poly(coords,LEAVES.tint(.773),NZ)


def belt(g,lo,hi,z0,z1):
    """A continuous grooved belt passing under painted channel sections."""
    v=hi-lo
    h=z1-z0
    y,z=(lo+hi)*.5,(z0+z1)*.5
    volume(g,-.494,.494,lo,hi,.0,max(z0,z1)+.097)
    if not g.mid:
        g.box((0.,y,z*.483),(.994,v,z*.963),GRADER,skip=(NZ,))
        return
    bar(g,0.,(lo,z0-.144),(hi,z1-.144),.939,.258,BAND,lo<0,hi>4)
    if g.near:
        # Tall skirting on the level section conceals the return mechanism.
        g.box((.0,y,.537),(.81,v-.092,.691),MACHINE,skip=(NZ,Z))
        for i in range(max(2,round(v/.307))):
            a=(i+.5)/round(v/.307)
            g.beam((-.397,lo+a*v,z0+a*h),(.397,lo+a*v,z0+a*h),.021,.053,BAND.tint(1.528))
    for s in BOTH:
        bar(g,.436*s,(lo,z0-.173),(hi,z1-.173),.128,.293,GRADER)
        bar(g,.444*s,(lo,z0+.061),(hi,z1+.061),.073,.143,WHEAT)
        if g.near:
            for i in range(round(v/.587)):
                a=(i+.46)/round(v/.587)
                v1,q=lo+a*v,z0+a*h
                g.box((s*.449,v1,q-.093),(.164,.056,.416),MACHINE)
                g.cyl((s*.507,v1,q-.171),(s*.544,v1,q-.171),.041,STEEL,6)
            for j in range(round(v/1.316)):
                v1=lo+v*(j+.5)/round(v/1.316)
                g.box((s*.389,v1,.448),(.133,.166,.921),PINE,skip=(NZ,))
                g.box((s*.389,v1,.048),(.188,.244,.092),TANGERINE,skip=(NZ,))
    if g.near:
        for i in range(round(v/.887)):
            a=(i+.5)/round(v/.887)
            q=z0+a*h
            g.cyl((-.399,lo+a*v,q-.37),(.399,lo+a*v,q-.37),.091,IRON,9)


def feed(g):
    """Flaring feed chute with a heavy cast rim and shutter at the throat."""
    y=-3.911
    volume(g,-.639,.619,-4.848,-3.024,0.,2.278)
    if not g.mid:
        g.box((0.,y,1.094),(1.286,1.839,2.214),GRADER,skip=(NZ,))
        return
    g.box((0.,y,.526),(1.054,1.461,1.07),MACHINE,.023)
    for s in BOTH:
        g.box((s*.489,y,1.33),(.167,1.477,.741),GRADER,skip=(NZ,))
        if g.near:
            for v in BOTH:
                g.box((s*.472,y+v*.621,.761),(.207,.173,1.549),PINE,skip=(NZ,))
                g.box((s*.474,y+v*.621,.074),(.259,.221,.151),TANGERINE,skip=(NZ,))
    base=[(-.417,-.503),(.417,-.503),(.417,.503),(-.417,.503)]
    def at(i,q):
        a,b=base[i]
        return a*(1.+q*.513),y+b*(1.+q*.767),1.41+q*.921
    for i in range(4):
        pts=[at(i-1,.0),at(i,.0),at(i,1.),at(i-1,1.)]
        g.poly(pts,VERDANT)
        g.poly(pts,MACHINE.tint(.811),Z)
    g.face((.0,y,2.049),(1.044,0.,0.),(.0,1.404,.0),ZEST.tint(.547),Z)
    if g.near:
        for s in BOTH:
            g.box((.0,y+s*.886,2.319),(1.397,.144,.139),PINE)
            g.box((.632*s,y,2.332),(.112,1.746,.164),GRADER)
        g.sign(-.611,y,.714,1.174,.439,NECTAR)
        text(g,-.616,y,.731,'ALBA 03',.126,PAPER,2.113,3.389)
        for i,j in product(range(5),range(7)):
            r=.102+.023*noise(i,j)
            z=2.133+.114*sin(pi*i/4.)*sin(pi*j/6.)
            p=((i-2)*.21,(j-3)*.204+y,z)
            fruit(g,p,r,ZEST if (j-i)%3 else LEMON,i+j*5,(j+i)%7==0,True)


def roller(g,p):
    with g.frame(p):
        g.cyl((.0,.0,.0),(-.227,.0,.0),.431,MACHINE,16)
        g.cyl((-.211,.0,.0),(-.293,.0,.0),.348,PINE,16)
        if g.near:
            disc(g,-.302,.0,.0,.297,GRADER,17)
            g.cyl((-.296,.0,.0),(-.333,.0,.0),.147,CAST,10)
            for i in range(12):
                a=tau*i/12
                disc(g,-.314,.251*sin(a),.251*cos(a),.023,BRASS,6)


def separator(g):
    y=3.951
    volume(g,-.687,.521,3.054,4.918,.0,1.848)
    volume(g,-.481,.481,3.466,4.907,1.848,2.574)
    if not g.mid:
        g.box((0.,y,1.029),(1.03,1.863,2.051),MACHINE,skip=(NZ,))
        return
    g.box((.0,y,.797),(.951,1.869,1.616),GRADER,.038)
    g.box((.0,y,1.457),(1.019,1.948,.143),PINE,skip=(NZ,))
    g.box((.0,y+.213,2.136),(.938,1.402,.839),MACHINE,.054)
    g.box((.0,y+.213,2.539),(1.107,1.501,.143),NECTAR,.018)
    g.box((.0,y-.613,2.49),(1.018,.431,.129),PINE,skip=(Y,))
    g.box((.0,y+.849,1.732),(.829,.153,1.614),MACHINE)
    roller(g,(-.432,y+.216,.868))
    if g.near:
        for s in BOTH:
            g.box((s*.44,y-.491,1.924),(.168,.153,1.097),GRADER,skip=(NZ,))
        for i in range(5):
            g.box((-.503,y+.284,1.899+i*.102),(.103,.926,.038),PINE,skip=(X,))
        g.chevrons(-.519,y-.612,.797,.187,1.074,HAZARD,RAFTER,2,.491)
        slice_mark(g,-.481,y-.207,2.167,.177,False)
        g.box((.0,y+.42,.161),(.987,1.091,.311),GREY,skip=(NZ,))
        # Drive motor with cooling fins and armoured return cable.
        g.cyl((-.41,y-.376,1.287),(-.41,y+.669,1.287),.172,IRON,11)
        for j in range(7):
            v=y-.279+.103*j
            g.cyl((-.414,v,1.293),(-.414,v+.044,1.293),.19,PINE,10)
        g.cable([(-.432,y+.458,1.303),(-.611,y+.695,1.621),
                 (-.594,y+.814,2.157),(-.391,y+.644,2.372)],.046,BAND,6)


def controls(g):
    y=.072
    volume(g,-.775,-.483,y-.653,y+.653,.257,1.421)
    g.box((-.489,y,.82),(.267,1.296,1.183),PINE,.027)
    g.box((-.644,y,.827),(.127,1.233,1.087),PRIMER,.022)
    g.sign(-.716,y,1.041,.949,.458,PINE)
    g.sign(-.724,y,.562,.911,.142,OLD_LIME)
    text(g,-.727,y,.561,'CALIBRE',.084,PINE,2.043,3.546)
    for i in range(3):
        v=y+(i-1)*.291
        col=(SIGNAL_RED,NEON_GREEN,CAUSTIC)[i]
        g.cyl((-.71,v,1.028),(-.759,v,1.028),.107,CAST,11)
        g.cyl((-.75,v,1.028),(-.793,v,1.028),.071,col,11)
        g.sign(-.718,v,.726,.196,.059,PINE)
    for s in BOTH:
        g.cable([(-.533,y+.104*s,.339),(-.591,y+.126*s,.089),
                 (-.544,y+.941*s,.096),(-.426,y+1.23*s,.74)],.036,BAND,5)


SIGNAL_RED=lamp('e4451b',.479)
NEON_GREEN=lamp('8fca62',.717)


def orchard_line(g):
    with g.frame((.0,-6.869,FLOOR),270):
        belt(g,-3.314,1.417,1.204,1.204)
        belt(g,1.417,3.576,1.204,1.809)
        feed(g)
        separator(g)
        if g.near:
            controls(g)
            for i in range(54):
                y=-2.917+i*.113
                x=.263*sin(i*2.351)
                h=1.204+.605*max(.0,y-1.417)/(3.576-1.417)
                r=.082+.019*noise(17,i)
                m=(LEMON,ZEST,JUICE,ZEST,ZEST,PEEL,JUICE,LIMEFRUIT,PEEL)[i%9]
                fruit(g,(x,y,h+r),r,m,4*i,i%8==0)
            for s in BOTH:
                v=s*2.184
                g.box((-.423,v,.346),(.071,.929,.369),RAFTER,skip=(X,))
                g.sign(-.466,v,.347,.78,.203,PIP)
                text(g,-.47,v,.347,'PV-03',.108,PINE,2.236,3.463)
    if g.near:
        with g.frame((.0,Y0+T,3.473),270):
            g.box((-.117,.0,.0),(.258,1.449,1.168),PINE,.027)
            slice_mark(g,-.251,.0,-.071,.412)
            for x in (-5.146,5.146):
                g.cyl((-.159,x,-3.266),(-.159,x,1.764),.069,GREY,9)
                for z in (-2.97,-1.741,-.514,.614,1.313):
                    g.cyl((-.159,x,z),(-.159,x,z+.061),.094,IRON,9)
                    g.box((-.093,x,z+.034),(.217,.084,.093),STEEL,skip=(X,))


def bushel(g,p,yaw,seed,filled=False,brand=True):
    """Reusable orchard slats. Packed fruit is visible from either aisle."""
    if not g.mid:return
    with g.frame(p,yaw):
        m=(HONEY,GRADER,BASKET,TANGERINE)[seed%4]
        if not g.near:
            g.box((.0,.0,.323),(.964,1.321,.647),m,skip=(NZ,))
            if g.mid and filled:g.face((.0,.0,.657),(.87,0.,0.),(.0,1.219,0.),ZEST,Z)
            return
        g.box((.0,.0,.061),(.851,1.188,.123),DUSK,skip=(NZ,))
        for s in BOTH:
            for t in BOTH:
                g.box((s*.394,t*.562,.346),(.127,.126,.68),BASKET,skip=(NZ,))
            for j in range(3):
                z=.144+.201*j
                g.box((.451*s,0.,z),(.057,1.299,.174),m.vary(seed+j,.109))
                g.box((.0,.632*s,z+.002),(.907,.054,.168),m.vary(seed+2*j,.139))
            for t in BOTH:
                g.box((.481*s,.544*t,.337),(.036,.054,.649),WHEAT)
        if brand:
            g.sign(-.482,.0,.341,.691,.154,PAPER)
            text(g,-.487,.0,.342,'VALLE',.105,PINE,2.411,4.113)
        if filled:
            g.face((.0,.0,.578),(.862,.0,0.),(.0,1.203,0.),TERRA,Z)
            for i,j in product(range(4),range(6)):
                u=(i-1.5)*.177+.027*(noise(i,j)-.5)
                v=(j-2.5)*.184+.027*(noise(j,i)-.5)
                z=.594+.032*noise(seed,i,j)+.042*sin(i*pi/3)*sin(j*pi/5)
                r=.091+.017*noise(i,j,seed)
                col=(ZEST,JUICE,LEMON,PEEL)[(i+j+seed)%4]
                fruit(g,(u,v,z),r,col,7*i+j+seed,(i+j+seed)%9==0,True)


def shipping(g):
    # The low stack leaves both the side door and pedestrian lane visible.
    volume(g,-4.897,-2.047,6.354,7.411,FLOOR,1.517)
    volume(g,-4.471,-3.117,5.279,6.326,FLOOR,.842)
    for i,x in enumerate((-4.217,-2.717)):
        for j in range(2):
            bushel(g,(x,6.886,FLOOR+.684*j),90,2*i+j+2,j==1 and i==1,True)
    bushel(g,(-3.801,5.803,FLOOR),87,8,True,False)
    # Returned slats stand beneath the centre truss, ready for the next truck.
    volume(g,-1.994,-.978,1.891,3.271,FLOOR,1.527)
    for k in range(2):
        bushel(g,(-1.484,2.588,FLOOR+.684*k),180,4+k,False,k==1)
    if g.mid:
        with g.frame((-1.486,2.588,FLOOR+1.366)):
            g.box((.0,.0,.058),(.829,1.246,.112),HONEY,.009)
            if g.near:
                for i in range(6):
                    g.box((-.347+i*.137,.0,.122),(.127,1.216,.034),POLISHED.vary(i),skip=(NZ,))
                for y in (-.457,.457):
                    g.box((.0,y,.139),(.889,.063,.029),LEAF,skip=(NZ,))


def weigh(g,p):
    with g.frame(p):
        rounded(g,-.283,.284,-.357,.357,.0,.104,.099,MACHINE,4)
        g.box((.02,.0,.317),(.347,.442,.526),GRADER,.038)
        g.cyl((-.211,.0,.354),(-.32,.0,.354),.33,RAFTER,27)
        g.cyl((-.316,.0,.354),(-.357,.0,.354),.298,STEEL,27)
        disc(g,-.361,.0,.354,.266,CHINA,29)
        for i in range(29):
            a=2.437*(i/14-1.)
            r=.189 if i%4==0 else .222
            trace(g,-.364,(r*sin(a),.354+r*cos(a)),(.249*sin(a),.354+.249*cos(a)),.011,CAST)
        g.ink(-.367,[(-.028,.332),(.173,.474),(.021,.382)],TANGERINE)
        disc(g,-.371,.0,.354,.046,BRASS,8)
        text(g,-.374,.0,.279,'KG',.045,CAST,1.961,3.677)
        g.cyl((.0,.0,.557),(.0,.0,.759),.079,STEEL,9)
        g.cyl((.0,.0,.705),(.0,.0,.787),.127,ZINC,16,r2=.316)
        for i in range(5):
            angle=tau*i/5
            fruit(g,(.17*cos(angle),.17*sin(angle),.867),.096,ZEST if i%2 else LEMON,i,hero=True)
        fruit(g,(.0,.0,.914),.117,JUICE,12,True,hero=True)


def weighbridge(g):
    with g.frame((3.363,6.816,FLOOR),90):
        volume(g,-.447,.421,-1.773,1.763,0.,.964)
        g.box((.0,.0,.913),(.926,3.549,.114),HONEY,.023,skip=(NZ,))
        if g.mid:
            g.box((.0,.0,.327),(.843,3.428,.198),MACHINE,skip=(NZ,))
            for s in BOTH:
                g.box((.0,s*1.637,.471),(.781,.123,.941),PINE,skip=(NZ,))
        if not g.near:return
        volume(g,-.284,.284,.497,1.211,.97,1.862)
        weigh(g,(.0,.861,.97))
        # Blackened roller stamps, an open dispatch ledger and the dock copy.
        with g.frame((-.11,-.441,.976),yaw=11):
            g.box((.0,.0,.027),(.434,.647,.054),LEATHER,.012)
            for s in BOTH:
                g.box((.0,.146*s,.064),(.406,.276,.039),PAPER,skip=(NZ,))
                for i in range(9):
                    line_floor(g,.12-.028*i,.129-.028*i,.146*s,.197,INKPAD,.086)
                g.face((.158,.146*s,.084),(.028,0.,0.),(.0,.209,0.),MACHINE,Z)
        rounded(g,.029,.352,-1.498,-1.093,.967,1.044,.044,CAST,3)
        g.box((.182,-1.287,1.073),(.268,.332,.058),MACHINE,.018)
        g.cyl((.182,-1.287,1.096),(.182,-1.287,1.21),.056,CAST,9,r2=.041)
        g.cyl((.182,-1.372,1.21),(.182,-1.204,1.21),.051,TANGERINE,9)
        for i in range(2):
            g.box((.255,.03-.473*i,1.046),(.216,.331,.174),WARM,skip=(NZ,))
        for s in BOTH:
            g.chevrons(-.472,s*1.127,.916,.961,.076,HAZARD,BAND,12,.519)


def handcart(g):
    if not g.mid:return
    with g.frame((1.893,2.691,FLOOR),90):
        volume(g,-.459,.497,-.697,.697,.0,.97)
        g.box((.0,.0,.223),(.921,1.409,.119),MAHOGANY,.013,skip=(NZ,))
        bushel(g,(.0,.0,.283),0,17,True)
        if not g.near:return
        for s in BOTH:
            for t in BOTH:
                v=.532*t
                g.cyl((s*.336,v,.119),(s*.431,v,.119),.119,BAND,9)
                g.cyl((s*.426,v,.119),(s*.439,v,.119),.073,ZINC,7)
            g.beam((.371*s,-.677,.231),(.371*s,-.808,1.193),.059,.063,PINE)
        g.cyl((-.423,-.811,1.183),(.423,-.811,1.183),.045,NECTAR,8)


MAHOGANY=timber('875137')


def produce(g):
    shipping(g)
    weighbridge(g)
    handcart(g)
    if g.near:
        # Painted grade chart visible from the weighing station.
        with g.frame((1.482,Y1-T,2.137),90):
            g.box((-.05,.0,.0),(.106,.671,.969),PINE,.016)
            text(g,-.113,.0,.363,'KG',.123,PAPER,1.993,4.599)
            for i in range(3):
                z=.125-.214*i
                v=(NECTAR,LEMON,LEAF)[i]
                disc(g,-.119,-.161,z,.097-i*.011,v,13)
                text(g,-.117,.076,z,('20','15','10')[i],.117,PAPER,1.994,3.113)
        with g.frame((.0,Y1,4.476),270):
            g.box((-.128,.0,.0),(.174,2.661,.578),PINE,.013,skip=(X,))
            text(g,-.227,.0,.017,'PESAJE',.276,PAPER,1.881,4.553,1.173)
            for s in BOTH:
                slice_mark(g,-.236,1.041*s,.0,.134,False)


def feed_pipe(g,p,yaw):
    """Weathered service conduit on the outside of a masonry pier."""
    if not g.mid:return
    with g.frame(p,yaw):
        g.cyl((-.172,.0,.214),(-.172,.0,5.514),.093,SPIGOT,10 if g.near else 5)
        if not g.near:return
        g.cyl((-.172,.0,5.383),(-.346,.0,5.536),.093,SPIGOT,9)
        g.cyl((-.172,.0,.231),(-.283,.0,.081),.093,SPIGOT,9)
        for j in range(4):
            z=.638+j*1.454
            g.cyl((-.172,.0,z),(-.172,.0,z+.079),.117,PIP,9)
            g.box((-.091,.0,z+.038),(.241,.094,.069),GREY,skip=(X,))


SPIGOT=aged('685344')


def intake(g):
    with g.frame((X0,2.062,2.71)):
        g.box((-.12,.0,.0),(.191,1.657,1.988),PINE,.021)
        if g.mid:
            text(g,-.223,.0,.103,'03',.791,NECTAR,2.354,3.989)
            g.sign(-.227,.0,-.469,1.249,.063,PAPER)
            if g.near:
                text(g,-.229,.0,-.67,'ALMACEN',.114,PAPER,2.169,4.822)
                # Omitted accents in the export stencil are fitted by hand.
                trace(g,-.233,(.222,-.579),(.269,-.526),.026,PAPER)
    if g.mid:
        with g.frame((X0,4.212,4.496)):
            g.box((-.122,.0,.0),(.146,5.276,.781),PIP,.017)
            text(g,-.201,.0,.0,'EMPAQUE',.442,PINE,2.346,4.383,1.161)
            for s in BOTH:
                g.sign(-.204,s*2.174,.0,.446,.09,NECTAR)
    if g.near:
        with g.frame((X0,6.759,2.117)):
            g.box((-.151,.0,.0),(.238,.883,1.091),RAFTER,.023)
            for i in range(7):
                g.face((-.282,.0,.391-.129*i),(.0,.721,.0),(.126,0.,.096),PRIMER,NX)
        with g.frame((X0+T,2.186,2.663),180):
            g.box((-.057,.0,.0),(.117,1.347,1.731),PINE,.023)
            g.sign(-.123,.0,.0,1.188,1.599,PAPER)
            slice_mark(g,-.128,.0,.091,.491)
            text(g,-.133,.0,-.579,'VALLE',.176,PINE,2.199,4.067)


def dispatch(g):
    with g.frame((X1,-5.954,2.737),180):
        g.box((-.111,.0,.0),(.123,2.537,1.461),PINE,.027)
        if g.mid:
            text(g,-.18,.0,-.209,'VALLE',.373,PAPER,2.114,4.363)
            slice_mark(g,-.191,.0,.296,.257)
        if g.near:
            for s in BOTH:
                g.box((-.191,s*1.114,-1.761),(.29,.299,2.178),PRIMER,.018)
                for k in range(3):
                    g.box((-.339,s*1.114,-.944-.147*k),(.029,.201,.054),GREY,skip=(X,))
            g.cable([(-.218,-1.114,-1.703),(-.311,-.651,-1.891),
                     (-.196,.278,-1.914),(-.226,1.114,-1.761)],.027,BAND,5)


def traffic(g):
    if not g.mid:return
    for s in BOTH:
        y=LOAD_IN[0]+2.219*s
        line_floor(g,-6.199,6.199,y,.109,CAUSTIC)
        if g.near:
            for j in range(17):
                x=-5.813+.713*j
                h=.061+.233*noise(j,s)
                line_floor(g,x-h*.5,x+h*.5,y,.074,PUDDLE,FLOOR+.006)
            line_floor(g,-6.014,6.101,LOAD_IN[0]+s*.931,.144,LOAM.tint(1.158))
            for i in range(15):
                x=(noise(i,s,3)-.5)*11.61
                v=LOAD_IN[0]+s*(.848+.136*noise(i,21))
                line_floor(g,x-.186,x+.181,v,.025,DUSTY,FLOOR+.006+.0003*i)
    if g.near:
        for i in range(9,17):
            with g.frame((-.046,-5.851+i*.742,FLOOR+.005),yaw=90,pitch=-90):
                g.sign(.0,.0,.0,1.309,.067,OLD_LIME)
        for x in (-5.276,5.268):
            with g.frame((x,LOAD_IN[0],FLOOR+.005),yaw=0 if x<0 else 180,pitch=-90):
                g.ink(.0,[(-.559,-.114),(.0,.417),(.559,-.114)],CAUSTIC)
                g.sign(-.002,.0,-.247,.287,.317,CAUSTIC)
