"""Small-scale street scenes at the roadside and ferry landing."""
from homes import *
from industry import terminal
from greenery import greenery, blade

def produce(g,p,seed,style,base_width=.764):
    with g.frame(p):
        tray=timber('987143')
        g.box((0,0,.048),(.499,base_width,.089),ASH,.009)
        for side in BOTH:
            g.box((0,side*.365,.129),(.456,.051,.23),tray,.008)
            for i in range(2):
                g.box((side*.238,0,.087+i*.104),(.039,.764,.074),tray.vary(i),.006)
        if not g.near:
            g.box((0,0,.186),(.411,.672,.201),(YELLOW,RED,paint('7b913f'),ORANGE)[style])
            return
        colors=(paint('e5992d'),paint('c65b2b'),paint('8c9a43'),paint('ed852a'))
        for i in range(9):
            x=-.126+(i%3)*.125
            y=-.213+(i//3)*.213
            shift=seed+i
            height=(.216,.161,.136,.178)[style]+.051*noise(4,shift)
            fruit=colors[style].vary(shift,.11)
            with g.frame((x,y,.105),yaw=shift*57.77,pitch=(noise(i)-.5)*39,roll=noise(i)*16):
                g.revolved(ZERO,(0,0,height),[(0,.061),(.496,.084),(.916,.049),(1,.019)],fruit,7)
                if i%2==0:
                    g.cyl((0,0,height-.014),(.009,.013,height+.027),.008,ASH,5)
        g.box((-.232,0,.173),(.094,.241,.142),IVORY,.004)
        text(g,-.282,0,.171,('MANGO','APPLE','LIME','CITRUS')[style],.042,BLUE,1.721,2.492,.941)

def stall(g):
    g.part()
    g.spot((.54,.015,.027))
    g.box((0,0,-.071),(2.269,3.988,.173),ASH,.014,solid=True)
    for s,t in product(BOTH,repeat=2):
        p=(s*.992,t*1.806,1.311)
        g.box(p,(.132,.132,2.718),TEAK,.011,solid=True)
        if g.mid:
            g.box((p[0],p[1],.213),(.158,.159,.404),DARK,.012)
            g.beam((p[0],p[1],2.026),(p[0],p[1]-.5*t,2.524),.079,.089,ASH)
    for s in BOTH:
        g.box((s*1.009,0,2.596),(.163,3.953,.184),TEAK,.014)
        g.box((0,s*1.816,2.582),(2.346,.156,.141),ASH,.011)
        if g.mid:
            g.box((0,s*1.771,.653),(2.046,.075,.123),TEAK,.006)
            g.solid((0,s*1.771,.357),(2.046,.075,.713))
            g.solid((.982,s*1.299,.576),(.063,.983,.997))
            g.beam((-.996,s*1.812,2.648),(.076,s*1.812,3.115),.121,.109,OAK)
            g.beam((1.081,s*1.812,2.606),(.071,s*1.812,3.119),.121,.109,OAK)
            if not g.near:
                g.box((.982,s*1.299,.576),(.063,.983,.997),TEAK)
    g.box((.0,0,3.09),(.139,4.217,.107),ASH,.011)
    g.solid((0,0,2.842),(2.576,4.174,.467))
    # A scalloped salt-faded canvas sun roof.
    panels=13 if g.mid else 5
    def roof_point(x,y):
        return x,y,3.219-.414*abs(x)-.058*sin(abs(x)*pi/1.316)
    for i in range(panels):
        lo,hi=4.293*(i/panels-.5),4.293*((i+1)/panels-.5)
        color=fabric('e69034' if i%2==0 else 'dfd0a8').vary(i,.085)
        for s in BOTH:
            n=4 if g.near else 1
            for j in range(n):
                x0=j/n*1.316*s
                x1=(j+1)/n*1.316*s
                corners=(roof_point(x0,lo),roof_point(x0,hi),roof_point(x1,hi),roof_point(x1,lo))
                g.poly(corners,color,Z)
                if g.mid:
                    g.poly([sub(q,(0,0,.012)) for q in corners],color.tint(.829),NZ)
            x,_,z=roof_point(s*1.316,0)
            p=[(x,lo,z),(x,hi,z),(x,hi,z-.147),(x,hi-.069,z-.211),
               (x,lo+.069,z-.211),(x,lo,z-.147)]
            if g.mid:
                g.poly(p,color,(s,0,0))
                g.poly([sub(q,(s*.014,0,0)) for q in p],color.tint(.876),(-s,0,0))
    g.box((-.589,0,.514),(.793,3.693,.991),TEAK,.018,solid=True)
    g.box((-.607,0,1.045),(.91,3.813,.107),OAK,.017)
    if g.mid:
        with g.frame((-1.026,0,0)):
            g.box((-.014,0,.576),(.064,3.576,.761),MARINE,.014)
            text(g,-.052,.317,.589,'FRESH',.387,LINEN,1.667,3.697,1.235,.141)
            g.brand(-.054,-1.233,.579,.448,ORANGE)
            if g.near:
                for s in BOTH:
                    g.box((-.037,0,.581+s*.358),(.052,3.667,.093),ASH,.009)
                g.scuff(-.055,0,.581,3.271,.456,MARINE,12,26)
        for index in range(4):
            produce(g,(-.642,(index-1.5)*.844,1.096),index*11,(0,1,2,3)[index])
        if g.near:
            with g.frame((.982,0,0)):
                for s in BOTH:
                    for k in range(6):
                        g.box((0,s*1.299,.157+k*.169),(.063,.983,.149),TEAK.vary(k+s),.007)
            for s in BOTH:
                g.sag((-.922,1.778*s,2.531),(.831,1.778*s,2.536),.014,INK,.21,7)
                for k in range(3):
                    x=-.468+k*.443
                    z=2.281+k%2*.011
                    g.cyl((x,s*1.761,z),(x,s*1.761,z+.126),.034,DARK,6)
                    g.cyl((x,s*1.761,z-.148),(x,s*1.761,z+.024),.089,AMBER.glow(2.917),8,.054)
            bunting(g,.996,0,3.534,2.551,.096,(RED,WHITE,MARINE),length=.631)
            g.box((-.34,-1.483,1.778),(.087,.538,.288),TEAK,.014)
            g.box((-.34,-1.483,1.474),(.041,.041,.684),ASH)
            g.sign(-.387,-1.483,1.778,.477,.221,INK)
            text(g,-.39,-1.483,1.774,'LOCAL',.082,IVORY)

def ferry_mark(g,x,y,z,h,mat):
    with g.frame((x,y,z)):
        g.ink(0,[(-.687*h,.056*h),(.712*h,.056*h),(.413*h,-.247*h),(-.477*h,-.251*h)],mat)
        g.ink(0,[(-.047*h,.114*h),(.494*h,.114*h),(-.047*h,.651*h)],mat)
        g.ink(0,[(-.122*h,.114*h),(-.525*h,.114*h),(-.122*h,.537*h)],mat)
        g.sign(0,0,-.362*h,1.302*h,.068*h,mat)

def kiosk(g):
    g.part()
    g.box((0,0,-.021),(2.757,3.521,.381),CONCRETE,.016,solid=True)
    d,w,t=2.32,3.274,.126
    sea=paint('2c7375')
    for side,p,yaw,width in elevations(d,w,t):
        with g.frame(p,yaw):
            if side=='front':
                holes=[(0,2.368,1.186,2.486)]
            elif side=='east':
                holes=[(-.129,1.695,FLOOR,2.583)]
            elif side=='back':
                holes=[(0,1.834,1.482,2.477)]
            else:
                holes=[]
            wall(g,width,2.81,holes,sea,t,IVORY,base=(.663,CONCRETE),siding='standing')
            for h in holes:
                trim(g,h,t,IVORY,TEAK,False,sill_depth=.316 if side=='front' else .517)
            if side=='west':
                if g.mid:
                    g.box((-.083,0,1.713),(.091,1.571,1.422),BROWN,.014)
                    g.sign(-.133,0,1.704,1.46,1.307,IVORY)
                    text(g,-.139,0,2.118,'FERRY',.199,BLUE,1.645)
                    if g.near:
                        for i in range(4):
                            z=1.852-i*.194
                            text(g,-.139,-.358,z,('NORTH','BAY','EAST','COVE')[i],.081,BLUE,1.661)
                            text(g,-.139,.389,z,('0840','1015','1310','1445')[i],.081,TIDE,1.674)
                            g.sign(-.139,0,z-.091,1.212,.013,BLUE)
            if side=='front':
                g.box((-.071,0,1.136),(.566,2.779,.082),TEAK,.014,solid=True)
                if g.mid:
                    ferry_mark(g,-.047,0,.847,.371,WHITE)
                    wall_lamp(g,-1.444,2.118,LOCAL_LIGHT)
                    if g.near:
                        g.box((-.051,1.428,1.719),(.093,.306,.492),YELLOW,.009)
                        g.sign(-.103,1.428,1.74,.248,.322,INK)
                        g.sign(-.108,1.428,1.773,.172,.051,AQUA.glow(1.266))
            if side=='back':
                if g.mid:
                    life_ring(g,(-.144,0,.863),.328)
                with g.frame((t,0,FLOOR),yaw=180):
                    counter(g,(-.252,0,0),2.936,.47,.991,TEAK,PLASTER)
                    terminal(g,(-.248,.579,1.0),.764)
    g.box((0,0,2.841),(2.989,3.759,.183),IVORY,.044,solid=True)
    g.box((0,0,2.969),(2.406,3.301,.143),SEA_COLOR,.014)
    g.box((-1.194,0,3.153),(.194,2.878,.609),SEA_COLOR,.014)
    g.spot((-.204,0,.194))
    if g.mid:
        text(g,-1.299,.282,3.167,'FERRY',.344,WHITE.glow(.521),1.732,3.18,1.189)
        ferry_mark(g,-1.299,-1.016,3.134,.383,ORANGE)
        g.box((-1.346,0,2.736),(.211,2.421,.066),LOCAL_LIGHT,.013)
        if g.near:
            for k in range(5):
                g.box((.042,(k-2)*.581,3.051),(2.081,.067,.039),TIDE,.006)

SEA_COLOR=paint('2b545f')

def surface_patch(g,points,m):
    """Split a non-planar patch to follow the tension of a sail shade."""
    for ix in ((0,1,2),(0,2,3)):
        verts=[points[i] for i in ix]
        g.poly(verts,m,Z)
        g.poly([sub(q,(0,0,.019)) for q in verts],m.tint(.834),NZ)

def palm_cluster(g,p):
    """Small split-crown fan palm that grows beside the shelter."""
    if not g.mid:
        return
    with g.frame(p):
        crown=(-.129,.134,1.479)
        g.cyl((0,0,0),crown,.097,ASH,9,.069)
        if g.near:
            for j in range(14):
                g.cyl(lerp(ZERO,crown,j/14),lerp(ZERO,crown,(j+.469)/14),
                      .115-.002*j,OAK.vary(j,.211),9,.105-.002*j)
        for j in range(7 if g.near else 4):
            t=2.39996323*j+1.273
            direction=(cos(t),sin(t),0)
            side=(-sin(t),cos(t),0)
            reach=.591+.268*noise(j,637)
            tip_height=(-.084+.414*noise(j))
            def point(u):
                return add(crown,add(mul(direction,reach*u),mul(Z,.432*sin(pi*u)+tip_height*u)))
            n=12 if g.near else 5
            m=paint(('50753a','5a8b39','617c3c','547534')[j%4])
            if g.near:
                g.cable([point(i/n) for i in range(n+1)],.014,SEAGRASS,5)
            for i in range(2,n):
                u0=i/n
                u1=(i+1)/n
                a,b=point(u0),point(u1)
                width=.219*sin(u0*pi)**.49
                for s in BOTH:
                    e=add(add(b,mul(side,width*s)),mul(Z,-.131))
                    f=add(add(a,mul(side,width*s)),mul(Z,-.116))
                    surface_patch(g,[a,b,e,lerp(f,e,.071+.393*noise(i,j))],m.vary(i,.159))

def shade(g):
    g.part()
    g.box((0,0,-.076),(3.477,5.641,.322),CONCRETE,.022,grid=1.133,solid=True)
    g.spot((-.506,.827,.091))
    g.solid((0,0,3.206),(3.343,5.463,.261))
    def point(u,v):
        x=(u-.5)*3.496
        y=(v-.5)*5.468
        z=3.502+.633*(2*u-1)*(2*v-1)-.362*sin(u*pi)-.227*sin(v*pi)
        offset=.131*sin(v*pi)
        return x*(1-offset),y*(1-.143*sin(u*pi)),z
    cols=6 if g.near else 4 if g.mid else 2
    rows=15 if g.near else 9 if g.mid else 5
    for i in range(cols):
        for j in range(rows):
            p=[point(k/cols,l/rows) for k,l in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
            m=(fabric('2c7174'),fabric('ece2ca'),fabric('ebad42'))[(j%2) if j not in (0,rows-1) else 2]
            surface_patch(g,p,m)
    for s,t in product((0,1),repeat=2):
        p=point(s,t)
        x,y,z=p
        g.cyl((x,y,-.217),p,.084,ASH,10 if g.near else 6)
        g.solid((x,y,z*.5),(.179,.179,z))
        if g.mid:
            g.cyl((x,y,z-.159),(x,y,z+.059),.111,STEEL,8)
            g.cyl((x,y,.021),(x,y,.531),.116,DARK,8)
    if g.mid:
        for i in (0,1):
            g.cable([point(i,j/rows) for j in range(rows+1)],.031,TEAK,5)
            g.cable([point(j/cols,i) for j in range(cols+1)],.031,TEAK,5)
        g.sag((1.742,-2.729,2.709),(1.742,2.729,3.639),.021,INK,.528,10)
        if g.near:
            for i in range(1,10):
                u=i*.1
                y=-2.729+5.458*u
                z=2.709+.93*u-2.112*u*(1-u)
                g.cyl((1.742,y,z),(1.742,y,z-.063),.041,DARK,6)
                g.cyl((1.742,y,z-.061),(1.742,y,z-.157),.058,LOCAL_LIGHT,7,.073)

    # Slat bench and arrival board leave most of the canopy open for cover.
    g.solid((.846,.379,.542),(.709,3.626,1.107))
    if g.near:
        for k in range(5):
            g.box((.573+k*.126,.379,.558),(.114,3.629,.061),TEAK.vary(k),.008)
            g.box((1.155+.027*k,.379,.679+.107*k),(.059,3.631,.097),TEAK.vary(k+13),.008)
    else:
        g.box((.849,.379,.558),(.697,3.626,.059),TEAK)
        g.box((1.165,.379,.849),(.075,3.627,.574),TEAK)
    for k in (-1,0,1):
        g.box((.876,.376+k*1.529,.317),(.579,.108,.464),DARK,.011)
        g.beam((1.142,.376+k*1.529,.41),(1.308,.376+k*1.529,1.132),.089,.094,DARK)
    g.box((1.398,1.332,1.981),(.153,1.383,.892),SEA_COLOR,.017)
    if g.mid:
        text(g,1.313,1.534,2.066,'BAY',.216,WHITE,1.88)
        ferry_mark(g,1.312,.943,2.036,.264,YELLOW)
        g.sign(1.313,1.324,1.821,1.119,.036,WHITE)
        for s in BOTH:
            g.box((1.459,1.329+s*.46,.913),(.073,.069,1.646),DARK,.008)
    g.solid((.647,-1.927,.368),(.751,.765,.739))
    g.cyl((.647,-1.927,.079),(.647,-1.927,.658),.299,TERRACOTTA,12,.428)
    g.cyl((.647,-1.927,.61),(.647,-1.927,.714),.455,CEMENT,13)
    palm_cluster(g,(.647,-1.927,.703))
    if g.near:
        greenery(g,(.654,-1.92,.687),55,.684,.496,7,False)
