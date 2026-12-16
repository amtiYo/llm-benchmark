"""Luna, a stationary inshore fishing launch. The origin lies at the waterline."""
from common import *

HULL=aged('237277')
KEEL=aged('9e4632')
ENAMEL=aged('e4d8b8')
WELL=aged('759a8f')
CORD=timber('bd9e72')
BLADE=aged('517f81')
WINDOW=Mat('304858',.155,.692,tex=5)
GULF_PAINT=aged('2c4655')
DECK=.268
XS=-3.158
SPAN=6.417


def beam(t):
    return .912+.744*t-.832*t*t-.773*t**7


def profile(t,s):
    """Section through the keel, hard chine, water stripe and inner gunwale."""
    w=beam(t)*s
    bow=t**4
    aft=(1-t)**4
    x=XS+SPAN*t
    return (
        (x-.843*bow+.152*aft,.067*w,-.748+.461*bow+.093*aft),
        (x-.584*bow+.109*aft,.697*w,-.446+.269*bow+.099*aft),
        (x-.314*bow+.036*aft,.937*w,.044+.145*bow),
        (x-.266*bow+.031*aft,.947*w,.112+.172*bow),
        (x-.039*bow,.997*w,.537+.292*bow+.029*aft),
        (x,w,.614+.311*bow+.041*aft),
        (x+.023*bow,1.008*w,.674+.324*bow+.054*aft),
        (x-.077*bow+.061*aft,.903*w,.677+.324*bow+.054*aft),
        (x-.423*bow+.088*aft,.831*w,DECK),
    )


def hull(g):
    count=20 if g.near else 11 if g.mid else 6
    cols=(KEEL,KEEL,ENAMEL,HULL,ENAMEL,RUBBER,TEAK,WELL)
    rows=range(9) if g.mid else (0,1,2,4,6,7,8)
    both={}
    for s in BOTH:
        sections=[profile(i/count,s) for i in range(count+1)]
        both[s]=sections
        for r,q in zip(rows,rows[1:]):
            m=(cols[r] if g.mid or r!=2 else HULL)
            # Each strake is hard at its edges and smooth along the moulded hull.
            normals=[]
            for j in range(count+1):
                prev=sections[max(0,j-1)]
                after=sections[min(count,j+1)]
                across=sub(sections[j][q],sections[j][r])
                normals.append([])
                for k in (r,q):
                    tangent=sub(after[k],prev[k])
                    normals[-1].append(mul(unit(cross(tangent,across)),-s))
            for j in range(count):
                lo,hi=sections[j],sections[j+1]
                pts=(lo[r],hi[r],hi[q],lo[q])
                ns=(normals[j][0],normals[j+1][0],normals[j+1][1],normals[j][1])
                uv=((j*SPAN/count,0),((j+1)*SPAN/count,0),((j+1)*SPAN/count,math.dist(hi[r],hi[q])),
                    (j*SPAN/count,math.dist(lo[r],lo[q])))
                for ids in ((0,1,2),(0,2,3)):
                    g.poly([pts[i] for i in ids],m,ns[ids[0]],[uv[i] for i in ids],[ns[i] for i in ids])
        if g.mid:
            g.cable([add(x[5],(0,.026*s,0)) for x in sections],.047,RUBBER,7 if g.near else 4)
            if g.near:
                g.cable([add(x[4],(0,.008*s,-.012)) for x in sections],.014,TAN,6)
    left,right=both[-1],both[1]
    # The hull ends in a vertical transom and a slender stem.
    for j,direction in ((0,NX),(-1,X)):
        for r,q in zip(rows,rows[1:]):
            if r>=6:
                break
            a,b=left[j],right[j]
            m=cols[r] if r!=2 or g.mid else HULL
            g.poly((a[r],b[r],b[q],a[q]),m,direction)
        a,b=left[j],right[j]
        g.poly((a[6],b[6],b[7],a[7]),TEAK,Z)
        g.poly((a[7],b[7],b[8],a[8]),WELL,mul(direction,-1))
    for j in range(count):
        for row,direction,col in ((0,NZ,KEEL),(8,Z,timber('ac8357'))):
            a,b=left[j][row],right[j][row]
            c,d=left[j+1][row],right[j+1][row]
            g.poly((a,b,d,c),col,direction)
    g.solid((-.54,0,-.196),(5.16,1.943,.928))
    g.solid((2.394,0,.104),(.937,1.215,1.263))
    for s in BOTH:
        g.solid((-.584,s*.975,.461),(4.927,.157,.407))
    if g.mid:
        g.box((-3.128,0,.68),(.117,1.806,.104),TEAK,.014)
        g.box((-3.142,0,.388),(.063,1.422,.358),HULL,.023)
        text(g,-3.176,0,.407,'LUNA',.189,WHITE,1.624,3.737,1.412,.121)
        if g.near:
            for i in range(-4,5):
                y=i*.156
                g.face((-.591,y,DECK+.004),(4.916,0,0),(0,.148,0),OAK.vary(i,.11),Z,grid=.718)
            g.bolts(-3.177,0,.392,1.277,.233,.014)
            for s in BOTH:
                g.box((-3.166,s*.817,.491),(.052,.109,.254),STEEL,.013)
                g.cyl((-3.181,s*.817,.429),(-3.211,s*.817,.429),.041,DARK,9)
            # Faded mineral line and worn stripe just below the main strake.
            for s in BOTH:
                for j in range(72):
                    t=.019+noise(s,j)*.962
                    p=profile(t,s)[3]
                    v=profile(t,s)[4]
                    k=.053+(noise(j,s,1)**4)*.881
                    pt=add(lerp(p,v,k),(0,.007*s,0))
                    d=unit(sub(profile(t+.004,s)[3],p))
                    edge=mul(d,.008+.064*noise(j,8))
                    h=.004+.023*noise(j,s,7)
                    g.poly((sub(pt,edge),add(pt,(0,0,h)),add(pt,edge),add(pt,(0,0,-h*.64))),
                           (BLADE,RUST,HULL.tint(.579),ENAMEL)[j%4],mul(Y,s))


def bow(g):
    # Triangulated raised foredeck under a curved stainless-steel pulpit.
    steps=10 if g.near else 6 if g.mid else 3
    start=.682
    side={}
    for s in BOTH:
        side[s]=[]
        points=[]
        for i in range(steps+1):
            t=start+(1.-start)*i/steps
            p=profile(t,s)[7]
            v=add(p,(0,.018*s,-.047))
            side[s].append(v)
            rail=add(v,(0,-.061*s*(1-i/steps),.524))
            points.append(rail)
            if g.mid and i%(2 if g.near else 3)==0 and i<steps:
                g.cyl(v,rail,.026,STEEL,6)
        if g.mid:
            g.cable(points,.031,STEEL,7 if g.near else 4)
            if g.near:
                g.cable([sub(p,(0,0,.236)) for p in points],.018,STEEL,6)
    a,b=side[-1],side[1]
    for j in range(steps):
        g.poly((a[j],a[j+1],b[j+1],b[j]),ENAMEL,Z)
    p,q=a[0],b[0]
    g.poly((p,q,(q[0],q[1],DECK),(p[0],p[1],DECK)),WELL,NX)
    if g.mid:
        g.cyl(a[-1],add(a[-1],(0,0,.517)),.033,STEEL,6)
        g.cyl(b[-1],add(b[-1],(0,0,.517)),.033,STEEL,6)
        g.cyl(add(a[-1],(0,0,.524)),add(b[-1],(0,0,.524)),.031,STEEL,6)
        with g.frame((1.831,0,.765),pitch=6):
            g.box(ZERO,(.654,.79,.087),HULL,.017)
            g.box((0,0,.049),(.511,.668,.047),WINDOW,.009)
            if g.near:
                for s in BOTH:
                    g.box((.272,s*.227,.061),(.114,.077,.037),STEEL,.006)
        g.cyl((2.817,0,.823),(2.817,0,1.112),.084,IRON,9)
        g.cyl((2.817,0,1.097),(2.817,0,1.148),.121,STEEL,10)
        if g.near:
            for j in range(5):
                g.loop((2.672,-.182,.923+j*.016),Z,.161+j*.012,.015,CORD,17,5)
            g.sag((2.664,-.049,.957),(2.82,-.023,1.054),.017,CORD,.017)


def wheelhouse(g):
    # Opaque polarised glazing set in a backward-raked cabin.
    low,high=1.332,2.273
    midx=.477
    g.box((midx,0,(DECK+low)*.5),(1.524,1.424,low-DECK),ENAMEL,.041,grid=.517,solid=True)
    g.solid((.391,0,(low+high)*.5),(1.327,1.362,high-low))
    bottom=[(-.273,-.699,low),(-.273,.699,low),(1.233,.699,low),(1.233,-.699,low)]
    top=[(-.265,-.643,high),(-.265,.643,high),(.961,.643,high),(.961,-.643,high)]
    for i,axis in enumerate((NX,Y,X,NY)):
        j=(i+1)%4
        a,b,c,d=bottom[i],bottom[j],top[j],top[i]
        g.poly((a,b,c,d),WINDOW,axis)
        if g.mid:
            g.beam(a,d,.099,.098,ENAMEL,.009)
            g.beam(a,b,.129,.143,ENAMEL,.008)
            g.beam(c,d,.071,.149,ENAMEL,.008)
            if i>0:
                g.beam(lerp(a,b,.5),lerp(d,c,.5),.072,.062,IVORY,.007)
            if g.near:
                for s in (0.,1.):
                    u=.054+.5*s
                    v=.45+.5*s
                    def glaze(x,y):
                        p=lerp(lerp(a,b,x),lerp(d,c,x),y)
                        return add(p,mul(axis,.009))
                    g.poly((glaze(u,.534),glaze(v,.684),glaze(v,.919),glaze(u,.919)),
                           WINDOW.tint(1.112),axis)
                # Recessed seals at the foot of the window.
                g.beam(lerp(a,d,.102),lerp(b,c,.102),.031,.055,RUBBER)
    g.box((.331,0,2.318),(1.811,1.763,.137),HULL,.029)
    g.box((.331,0,2.401),(1.708,1.686,.066),ENAMEL,.017)
    g.solid((.331,0,2.344),(1.811,1.763,.187))
    if not g.mid:
        return
    for s in BOTH:
        with g.frame((.456,s*.716,0),yaw=270 if s==1 else 90):
            g.box((-.023,0,.728),(.05,1.542,.213),HULL,.009)
            g.box((-.069,.387*s,1.016),(.064,.489,.244),GULF_PAINT,.011)
            if g.near:
                text(g,-.104,.387*s,1.018,'L-74',.119,WHITE,1.45,2.886,1.011,.133)
                life_ring(g,(-.112,-.247*s,1.011),.244)
                g.cable([(-.126,-.485*s,1.013),(-.139,-.255*s,1.311),(-.126,-.034*s,1.016)],.012,CORD,5)
                for k in range(5):
                    g.sign(-.003,(-.531+.049*k)*s,.509,.027,.161,DARK)
            else:
                g.cyl((-.034,-.247*s,1.011),(-.143,-.247*s,1.011),.268,ORANGE,9)
        # Direction-coloured running light on either side of the wheelhouse.
        m=lamp('67e49c',1.45) if s>0 else lamp('ff5c37',1.31)
        g.box((.942,s*.862,2.314),(.283,.083,.131),INK,.017)
        g.box((.988,s*.886,2.343),(.134,.061,.084),m,.009)
    # Sliding rear cabin door, jambs, pull and boarding step.
    g.box((-.305,0,1.226),(.077,.837,1.827),HULL,.014)
    g.sign(-.346,0,1.702,.681,.639,WINDOW)
    if g.near:
        g.box((-.342,0,.824),(.039,.681,.859),ENAMEL,.011)
        for k in range(5):
            g.sign(-.366,0,.593+k*.067,.491,.039,DARK)
        for s in BOTH:
            g.box((-.348,s*.404,1.257),(.074,.042,1.893),STEEL)
            g.box((-.361,s*.457,.93),(.084,.067,.634),IRON,.007)
        g.cyl((-.421,.299,1.061),(-.421,.299,1.247),.021,ZINC,8)
        g.box((-.412,0,.301),(.262,.853,.051),TEAK,.009)
        g.box((1.251,0,1.142),(.078,1.389,.219),HULL,.01)
        with g.frame((1.299,0,1.142),yaw=180):
            text(g,0,0,0,'LUNA',.128,WHITE,1.472,4.573,1.141,.135)


def aerial(g):
    # Compact radio mast and a pair of roof-mounted work lights.
    base=(.188,0,2.389)
    mast=(.188,0,3.647)
    g.cyl(base,mast,.049,ZINC,8 if g.near else 5,.033)
    g.cyl((.188,0,3.611),(.188,0,3.747),.082,LOCAL_LIGHT,9 if g.near else 6)
    if not g.mid:
        return
    g.box((.188,0,3.078),(.092,1.065,.089),IVORY,.01)
    g.cyl(base,(.188,0,2.507),.137,IRON,10)
    for s in BOTH:
        p=(.189,.433*s,3.092)
        g.cyl(add(p,(-.048,0,0)),add(p,(.069,0,0)),.097,IRON,10)
        g.cyl(add(p,(.061,0,0)),add(p,(.081,0,0)),.08,LOCAL_LIGHT,10)
        g.cyl((.186,.511*s,2.413),(.186,0,2.965),.022,STEEL,5)
        if g.near:
            g.cyl((-.309,s*.598,2.426),(-.613,s*.598,3.387+.117*s),.021,DARK,6,.007)
            g.sag((-.333,s*.598,2.438),(.184,0,3.575),.009,DARK,.103,9)
    g.box((.737,0,2.463),(.49,.816,.097),IVORY,.017)
    if g.near:
        for i in range(5):
            g.face((.737,(i-2)*.136,2.518),(.388,0,0),(0,.086,0),HULL,Z)
        g.cyl((.188,0,3.739),(.188,0,3.77),.087,DARK,10)


def tarp(g):
    # Canvas shade stretched over two stainless bows. Its worn back edge sags
    # a little more between the stanchions.
    for s in BOTH:
        y=s*.882
        foot=(-2.712,y,.553)
        high=(-2.509,y,2.174)
        g.cyl(foot,high,.032,STEEL,7 if g.near else 4)
        g.cyl(high,(-.41,y,2.261),.029,STEEL,7 if g.near else 4)
        if g.near:
            g.cyl((-2.592,y,1.566),(-1.938,y,2.148),.021,DARK,6)
            g.cyl((-2.69,y,.713),(-2.688,y,.814),.049,IVORY,7)
    def canopy(t,v):
        x=-2.526+2.087*t
        y=(v-.5)*1.768
        z=2.204+.072*t-.134*(1.-t)*sin(pi*v)-.054*sin(t*pi)
        return x,y,z
    n,m=(8,14) if g.near else (3,6) if g.mid else (1,2)
    for i in range(n):
        for j in range(m):
            a,b=canopy(i/n,j/m),canopy(i/n,(j+1)/m)
            c,d=canopy((i+1)/n,(j+1)/m),canopy((i+1)/n,j/m)
            col=fabric('dd963e') if j%7 else fabric('e8cea5')
            if not g.mid:
                col=ORANGE
            g.poly((a,b,c,d),col,Z)
            g.poly((a,b,c,d),col.tint(.787),NZ)
    if g.mid:
        g.cable([canopy(0,i/m) for i in range(m+1)],.029,IVORY,6)
        if g.near:
            for x in (.287,.631):
                g.cable([sub(canopy(x,i/m),(0,0,.037)) for i in range(m+1)],.02,STEEL,5)


def fishing_box(g,p,col,open_top=False):
    with g.frame(p):
        g.box((0,0,.203),(.638,.574,.409),col,.023)
        if g.mid:
            g.box((0,0,.395),(.681,.625,.077),col.tint(.81),.014)
            if open_top:
                g.face((0,0,.434),(.577,0,0),(0,.523,0),INK,Z)
            else:
                g.box((0,0,.437),(.666,.613,.063),IVORY,.013)
        if g.near:
            for s in BOTH:
                with g.frame(yaw=90 if s==1 else -90):
                    g.sign(-.292,0,.316,.171,.046,INK)
                    for i in range(8):
                        g.sign(-.292,(i-3.5)*.069,.184,.039,.123,col.tint(.44))
                with g.frame(yaw=0 if s==1 else 180):
                    for i in range(7):
                        g.sign(-.324,(i-3)*.069,.187,.041,.19,col.tint(.455))


def gear(g):
    g.solid((-2.712,0,.492),(.568,1.371,.46))
    g.solid((-1.355,-.584,.593),(1.427,.664,.641))
    g.box((-2.697,0,.502),(.589,1.428,.443),WELL,.022)
    g.box((-2.697,0,.733),(.676,1.456,.071),TEAK,.014)
    fishing_box(g,(-1.779,-.547,DECK+.003),HULL,True)
    fishing_box(g,(-1.062,-.547,DECK+.003),ORANGE)
    if not g.mid:
        return
    fishing_box(g,(-1.087,-.572,.737),ENAMEL,True)
    if g.near:
        # Loose line on the workbench, surrounded by small hook-shaped cleats.
        for j in range(7):
            g.loop((-2.704,.287,.791+j*.012),Z,.17+.018*sin(j*.69),.014,CORD,16,5)
        g.cable([(-2.639,.491,.843),(-2.405,.493,.789),(-2.303,.406,.588),
                 (-2.315,.338,.339),(-2.204,.168,.294),(-2.107,.091,.285)],.014,CORD,5)
        for i in range(8):
            x=-1.781+.141*cos(i*2.39)
            y=-.547+.117*sin(i*2.39)
            z=.702+.031*noise(i)
            g.revolved((x,y,z),(x,y,z+.168),[(0,.044),(.47,.077),(.89,.062),(1,.013)],
                       [ORANGE,ENAMEL,ORANGE],7)
        g.cyl((-2.51,-.738,.771),(-2.411,-.734,1.748),.024,IRON,5)
        g.cyl((-2.488,-.741,.927),(-2.523,-.738,.714),.049,WELL,8)
    for s in BOTH:
        for t in (.216,.619):
            gunwale=profile(t,s)[6]
            x,y,z=gunwale
            a=(x,y+s*.074,.348)
            radius=.246 if t<.4 else .237
            g.loop(a,Y,radius,.089,RUBBER,22 if g.near else 10,7 if g.near else 4)
            if g.near:
                for k in BOTH:
                    g.loop(add(a,(0,.058*k,0)),Y,radius+.029,.023,ONYX,19,4)
                for k in BOTH:
                    g.cable([(x+.126*k,y*.894,z),(x+.139*k,y+s*.04,z+.018),
                             (x+.148*k,y+s*.129,z-.048),(x+.132*k,y+s*.163,.49)],.016,CORD,5)
                g.cyl((x-.193,y*.93,z+.073),(x+.193,y*.93,z+.073),.033,STEEL,7)
                g.box((x,y*.931,z+.031),(.137,.063,.071),IRON,.008)


def skiff(g):
    g.part()
    hull(g)
    bow(g)
    wheelhouse(g)
    gear(g)
    tarp(g)
    aerial(g)
