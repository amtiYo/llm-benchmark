"""Sol, an old guest house with a sea-facing double arcade and a walk-up suite."""
from homes import *

CREAM=plaster('efdfb9')
CORAL=plaster('c17b57')
QUIET=plaster('ece1cf')
GULF=timber('255562')
DOOR=timber('447f82')
PATIO=plaster('cbac84')
CAP=plaster('97462f')
FLOOR2=3.68
RISE=FLOOR2-FLOOR
SOFFIT=3.422
TOP=SOFFIT+RISE
BAYS=(-4.98,-1.172,2.105,4.983)


def stairs(g):
    """Eighteen risers with their own collision, all attached to the foundation."""
    a,b,start,end=-4.905,1.355,4.968,6.651
    n=18
    tread,riser=(b-a)/n,RISE/n
    y=(start+end)*.5
    width=end-start
    rail_y=end-.073
    for i in range(n):
        x=a+(i+.5)*tread
        z=FLOOR+(i+1)*riser
        g.solid((x,y,(z+FLOOR)*.5),(tread,width,z-FLOOR))
        if g.mid:
            g.face((x,y,z),(tread,0,0),(0,width,0),PATIO.vary(i,.059),Z)
            g.face((x-tread*.5,y,z-riser*.5),(0,width,0),(0,0,riser),CREAM,NX)
            for s in BOTH:
                dy=y+s*width*.5
                top=(z+FLOOR)*.5
                g.face((x,dy,top),(tread,0,0),(0,0,z-FLOOR),CORAL,mul(Y,s))
            if g.near:
                g.box((x-tread*.5+.024,y,z-.017),(.076,width+.018,.035),CAP,.006)
                for k in range(1,3):
                    g.face((x-.103+k*.043,y,z+.003),(.009,0,0),(0,width-.197,0),ASH,Z)
    if not g.mid:
        g.face(((a+b)*.5,y,FLOOR+.5*RISE),(b-a,0,RISE),(0,width,0),PATIO,Z)
        for side in BOTH:
            v=y+side*width*.5
            g.poly([(a,v,FLOOR),(b,v,FLOOR),(b,v,FLOOR2)],CORAL,mul(Y,side))
    # A stone cheek wall follows the pitch, even on the silhouette LOD.
    g.beam((a,rail_y,FLOOR+.12),(b,rail_y,FLOOR2+.12),.162,.317,CREAM,.013)
    g.beam((a,rail_y,FLOOR+.97),(b,rail_y,FLOOR2+.97),.103,.092,GULF,.011)
    if g.mid:
        g.beam((a,rail_y,FLOOR+.438),(b,rail_y,FLOOR2+.438),.064,.071,DOOR)
        for i in range(n+1):
            t=i/n
            x,z=a+t*(b-a),FLOOR+t*RISE
            if i%3==0 or g.near:
                thick=.083 if i%3==0 else .047
                g.box((x,rail_y,z+.566),(thick,thick,.801),GULF)
            if i%3==0 and i<n:
                g.solid((x+1.5*tread,rail_y,z+.679),(3*tread,.123,1.04))
        g.box(((a+b)*.5,end-.007,FLOOR+.112),(b-a,.077,.231),CAP,.009)
        # Recessed, louvred utility cupboard under the stairs.
        with g.frame((-.036,end,.238),yaw=270):
            g.box((-.037,0,.864),(.112,1.29,1.726),GULF,.018)
            for s in BOTH:
                slatted_vent(g,s*.307,.893,.564,1.475,DOOR,GULF)
                if g.near:
                    g.box((-.152,s*.061,.922),(.053,.038,.157),STEEL,.005)
    landing=(b+4.836)/2
    g.box((landing,y,(FLOOR2+FLOOR)*.5),(4.836-b,width,RISE),CORAL,.014,solid=True,grid=.91)
    if g.mid:
        g.face((landing,y,FLOOR2+.003),(4.836-b-.033,0,0),(0,width-.029,0),PATIO,Z,grid=.711)
        g.box((landing,end,FLOOR2-.118),(4.836-b,.112,.237),CREAM,.017)
        with g.frame((landing,end,1.796),yaw=270):
            g.sign(-.027,0,0,2.253,1.631,CORAL.tint(.927))
            if g.near:
                text(g,-.031,0,.173,'SOL',.553,CREAM,1.57,2.9,1.169,.138)
                text(g,-.031,0,-.331,'ROOMS',.207,CREAM,1.51,3.8,1.264)
        g.box((4.829,y,FLOOR2-.118),(.108,width,.237),CREAM,.017)
    with g.frame((landing,rail_y,FLOOR2),yaw=90):
        rail(g,ZERO,4.836-b,.978,GULF,DOOR)
    rail(g,(4.766,y,FLOOR2),width-.09,.978,GULF,DOOR)


def upper_deck(g):
    thickness=FLOOR2-SOFFIT
    d,w=10.128,11.011
    z=.5*(FLOOR2+SOFFIT)
    g.box((0,-.582,z),(d,w,thickness),CREAM,.023,grid=1.233,solid=True)
    if g.mid:
        g.face((0,-.582,FLOOR2+.004),(d-.05,0,0),(0,w-.05,0),PATIO,Z,grid=.73)
        g.box((-5.053,-.582,z),(.096,w+.04,.121),CAP,.009)
        g.box((0,-6.083,z),(d,.093,.122),CAP,.008)
        g.box((5.054,-.582,z),(.096,w+.04,.121),CAP,.009)
        if g.near:
            for i in range(-5,7):
                x=(i-.27)*.839
                g.face((x,-.59,FLOOR2+.006),(.008,0,0),(0,w-.058,0),ASH.tint(1.377),Z)
            for j in range(-6,7):
                y=-.582+j*.828
                g.face((0,y,FLOOR2+.006),(d-.06,0,0),(0,.008,0),ASH.tint(1.377),Z)
    # A short return closes the gap between the landing and the east wall.
    g.box((3.042,4.942,z),(3.363,.062,thickness),CREAM,solid=True)
    stairs(g)
    mat(g,(-1.568,0,FLOOR),(2.066,2.519),fabric('96573b'))
    mat(g,(.51,0,FLOOR2+.006),(2.216,3.971),fabric('336264'))
    mat(g,(.999,-3.246,FLOOR2+.006),(3.521,2.287),fabric('c99768'))
    ceiling_fan(g,(.558,-2.681,SOFFIT+.021))
    pendant(g,(-1.228,2.355,SOFFIT+.023),.463,DOOR)
    pendant(g,(1.571,2.356,SOFFIT+.022),.463,DOOR)


def arcade(g,upper):
    """Masonry arches with an inset soffit and projecting plaster moulding."""
    x=-1.482
    base=FLOOR
    cap=SOFFIT+.018
    for y in BAYS:
        g.box((x,y,(base+cap)*.5),(.244,.256,cap-base),CREAM,.011,solid=True)
        if g.mid:
            for z,h,m in ((base+.217,.445,CORAL),(cap-.762,.109,CAP),(base+.451,.089,CAP)):
                trim=.024 if m==CAP else .0
                g.box((x,y,z),(.328+trim,.338+trim,h),m,.012)
    for k,(a,b) in enumerate(zip(BAYS,BAYS[1:])):
        span=b-a
        n=12 if g.near else 7 if g.mid else 3
        curve=[]
        for i in range(n+1):
            t=i/n
            z=cap-.189-.714*(t*2-1)**2
            curve.append((a+span*t,z))
        for (u,z0),(v,z1) in zip(curve,curve[1:]):
            for side in BOTH:
                front=x+side*.117
                g.poly([(front,u,cap),(front,v,cap),(front,v,z1),(front,u,z0)],CREAM,mul(X,side))
            g.poly([(x-.117,u,z0),(x-.117,v,z1),(x+.117,v,z1),(x+.117,u,z0)],CREAM,NZ)
            if g.mid:
                g.ink(x-.123,[(u,z0),(v,z1),(v,z1+.097),(u,z0+.097)],CORAL)
            if g.near:
                g.beam((x-.138,u,z0+.014),(x-.138,v,z1+.014),.049,.043,CAP)
        if upper:
            rail(g,(x+.006,(a+b)*.5,FLOOR),span-.244,.952,GULF,DOOR)
        if g.near:
            g.box((x-.018,(a+b)*.5,cap-.098),(.315,.206,.238),CORAL,.01)
    if upper:
        for dy in (BAYS[0],BAYS[-1]):
            with g.frame((x*.5,dy,FLOOR),yaw=90):
                rail(g,ZERO,-x-.156,.943,GULF,DOOR)
    else:
        for i in (0,2):
            lo,hi=BAYS[i:i+2]
            planter(g,(x+.121,(lo+hi)*.5,FLOOR+.006),hi-lo-.571,CAP,i+32)
            g.solid((x+.121,(lo+hi)*.5,FLOOR+.152),(.422,hi-lo-.571,.29))


def sol_badge(g,y):
    with g.frame((-1.764,y,3.567)):
        g.box((0,0,0),(.166,2.837,.787),GULF,.052)
        if g.mid:
            for s in BOTH:
                g.box((0,0,s*.381),(.193,2.791,.051),OAK,.008)
                g.box((.126,s*.939,.016),(.168,.104,.656),DARK,.012)
            # Sunset over a cut line of sea.
            arc=[(-.872+.219*cos(pi*i/12),.022+.219*sin(pi*i/12)) for i in range(13)]
            g.ink(-.087,arc,YELLOW.glow(.419))
            for i in range(3):
                g.sign(-.089,-.872,-.044-.079*i,.59-.11*i,.042,YELLOW.glow(.493))
            text(g,-.089,.338,.013,'SOL',.483,WHITE.glow(.436),1.84,3.31,1.236,.147)
            g.bolts(-.085,0,0,2.581,.476,.017)
            if g.near:
                g.scuff(-.088,.084,.307,2.213,.069,OAK,9,16)


def king_bed(g,p):
    with g.frame(p):
        g.solid((0,0,.329),(2.114,2.126,.642))
        if g.mid:
            g.box((0,0,.229),(2.119,2.121,.341),TEAK,.019)
            g.box((-.014,0,.493),(2.016,2.074,.271),fabric('e4d7b4'),.073)
            g.box((.994,0,.659),(.113,2.253,1.295),GULF,.023)
            if g.near:
                for s in BOTH:
                    with g.frame((.514,s*.519,.685),yaw=4*s,pitch=8):
                        g.box(ZERO,(.528,.883,.212),fabric('e8e4d7'),.088)
                g.box((-.471,0,.658),(.745,2.173,.093),fabric('b06042'),.042)
                for sign in BOTH:
                    g.face((-.472+sign*.251,0,.707),(.026,0,0),(0,2.112,0),WHITE,Z)
                    g.box((.59,1.38*sign,.279),(.547,.551,.548),DOOR,.019)
                    g.cyl((.631,1.38*sign,.578),(.631,1.38*sign,.944),.084,TEAK,9,.033)
                    g.cyl((.631,1.38*sign,.869),(.631,1.38*sign,1.084),.168,LOCAL_LIGHT,10,.117)


def sol_lobby(g):
    # Local -X points into the room, Y runs along its eastern wall.
    counter(g,(-1.946,0,0),3.774,.718,1.025,GULF,OAK)
    if g.near:
        # A strip of hand-painted stained enamel across the front of the desk.
        g.box((-2.319,0,.493),(.059,3.692,.809),DOOR,.019)
        for i in range(-9,10):
            g.sign(-2.351,i*.187,.504,.014,.683,GULF)
        g.box((-2.367,0,.503),(.045,1.647,.49),GULF,.019)
        text(g,-2.392,0,.502,'SOL',.289,CREAM,1.421,4.117,1.264,.138)
        g.box((-1.941,-.741,1.067),(.369,.238,.024),fabric('ded6b1'),.007)
        g.box((-1.941,-.736,1.083),(.343,.115,.011),WHITE)
        basket(g,(-1.968,1.37,1.029),.826)
        # Rows of cubbyholes on the back wall.
        g.box((-.045,0,1.715),(.086,2.833,1.241),ASH,.011)
        for i in range(9):
            g.box((-.129,(i-4)*.35,1.712),(.227,.041,1.266),TEAK,.004)
        for j in range(5):
            g.box((-.129,0,1.111+j*.303),(.233,2.868,.039),TEAK,.004)
            if j<4:
                for i in range(8):
                    y=(i-3.5)*.35
                    g.sign(-.248,y,1.113+j*.303,.083,.032,YELLOW)
                    for k in range(int(noise(i,j)*3.56)):
                        g.box((-.154,y-.077+k*.043,1.242+j*.303),(.122,.032,.221),[OAK,MARINE,CREAM][k])
        text(g,-.011,0,2.642,'RECEPTION',.192,GULF,1.47,3.885)


def front(g,upper,t):
    arcade(g,upper)
    if not upper:
        sol_badge(g,.47)
    for s in BOTH:
        wall_lamp(g,.467+s*1.553,2.345)
    porch_number(g,-1.502,1.867,'02' if upper else '01')
    if upper:
        pendant(g,(-.791,.476,SOFFIT+.024),.396,GULF)
        with g.frame((t,.467,FLOOR),yaw=180):
            wall_art(g,1.957,1.814,1.026,1.314,style='botanical')
            wall_clock(g,-1.665,1.933,.293)


def back(g,upper,t):
    for s in BOTH:
        downpipe(g,s*4.912,SOFFIT-.026)
    with g.frame((t,0,FLOOR),yaw=180):
        if upper:
            counter(g,(-.376,-.536,0),3.238,.694,1.081,GULF,OAK)
            wall_art(g,-.543,1.858,2.11,1.087,style='regatta')
        else:
            kitchen(g,(-.381,-3.393,0),3.125)
            wall_art(g,-1.966,1.932,.92,1.003,style='botanical')
    if upper:
        fanbox(g,(0,-.747,2.201),IVORY,.878)
    else:
        meter(g,-2.156,1.645)
        wall_lamp(g,.918,2.347)


def west(g,upper,t):
    if not upper:
        wall_lamp(g,1.027,2.125)
        with g.frame((t,0,FLOOR),yaw=180):
            sofa(g,(-.573,-2.324,0),1.85,GULF,fabric('b5a484'))
    else:
        with g.frame((t,0,FLOOR+.004),yaw=180):
            king_bed(g,(-1.108,.118,0))
            wall_art(g,.124,1.953,1.317,.796)
        if g.mid:
            planter(g,(-.252,.012,.858),2.461,CAP,4)
            for s in BOTH:
                g.box((-.223,s*.774,.821),(.491,.126,.098),GULF,.011)


def east(g,upper,t):
    with g.frame((t,0,FLOOR+.004),yaw=180):
        if upper:
            sofa(g,(-.559,1.099,0),3.018,GULF,fabric('c3af8b'))
            table(g,(-1.877,1.196,0),1.599,.644,.519)
            basket(g,(-1.845,1.42,.527),.792)
        else:
            sol_lobby(g)
    if upper:
        wall_lamp(g,1.031,2.262)
        porch_number(g,.389,1.83,'02')
    else:
        slatted_vent(g,-2.08,2.618,1.747,.629,DOOR,GULF)


def water_heater(g,p):
    with g.frame(p):
        g.solid((0,0,.512),(.963,2.429,1.092))
        g.box((0,0,.101),(.969,2.474,.201),CONCRETE,.024)
        g.cyl((0,-1.079,.716),(0,1.079,.716),.389,IVORY,18 if g.near else 9)
        if g.mid:
            for s in BOTH:
                y=.772*s
                g.box((0,y,.344),(.717,.168,.342),STEEL,.013)
                g.cyl((0,y-.045,.716),(0,y+.045,.716),.408,DARK,12)
                if g.near:
                    g.cyl((0,1.073*s,.716),(0,1.132*s,.716),.356,STEEL,17,.309)
                    g.cable([(0,1.129*s,.681),(0,1.214*s,.681),(0,1.261*s,.62),
                             (0,1.261*s,.076),(.053,1.261*s,.026),(.84,1.261*s,.026)],.047,RUST,7)


def awning(g):
    # Shallow clay-tile visor resting on the balcony wall and the arcade heads.
    x,y,z=-4.264,-.459,TOP+.454
    d,w=2.232,11.176
    with g.frame((x,y,z),pitch=23.744):
        g.box(ZERO,(d,w,.132),CAP,.023)
        if g.mid:
            n=round(w/.241)
            step=w/n
            for i in range(n):
                y0=-w*.5+(i+.5)*step
                col=TERRACOTTA.vary(i+93,.143)
                if g.near:
                    for j in range(5):
                        a=-d*.5+j*d/5
                        g.face((a+d/10,y0,.082),(d/5-.004,0,.021),(0,step-.005,0),
                               col.vary(i+7.61*j,.127),Z)
                    g.revolved((-d*.5-.027,y0-step*.5,.082),(d*.5,y0-step*.5,.082),
                               [(0,.069),(1,.061)],col,5,False,0,pi)
                else:
                    g.face((0,y0,.082),(d,0,0),(0,step-.005,0),col,Z)
            g.box((d*.5,0,.097),(.187,w+.046,.208),CAP,.019)
    for sign in BOTH:
        v=y+sign*(w*.5-.027)
        g.poly([(-5.195,v,TOP+.047),(-3.432,v,TOP+.047),(-3.432,v,TOP+.809)],CREAM,mul(Y,sign))
    g.box((-3.394,-.459,TOP+.523),(.201,w,.892),CORAL,.021,solid=True)
    for i in range(3):
        x=-5.219+.594*(i+.5)
        h=.119+(i+.5)*.258
        g.solid((x,-.459,TOP+h*.5),(.594,w,h))


def casita(g):
    d,w,t,cx,cy=7.982,10.381,.237,.575,-.467
    foundation(g,10.478,13.472,(0,0),rock('776351'),PATIO,'tile')
    upper_deck(g)
    for x,y,z in ((-1.698,-2.65,FLOOR),(2.85,-1.993,FLOOR),(-2.027,2.183,FLOOR),
                  (3.077,1.292,FLOOR2),(-4.17,-3.778,FLOOR2)):
        g.spot((x,y,z+.018))
    openings={
        'front': [[(.467,2.068,FLOOR,2.769),(-3.165,1.842,1.175,2.691),(3.542,1.717,1.175,2.691)],
                  [(.467,2.261,FLOOR,2.726),(-3.153,1.844,1.16,2.647),(3.523,1.711,1.16,2.647)]],
        'back': [[(-.467,1.936,FLOOR,2.734),(-3.416,1.538,1.354,2.713),(3.399,1.691,1.354,2.713)],
                 [(-3.18,1.957,1.156,2.666),(3.18,1.957,1.156,2.666)]],
        'west': [[(-.44,1.917,FLOOR,2.789),(-2.528,1.196,1.136,2.664),(2.489,1.288,1.136,2.664)],
                 [(-2.394,1.618,1.216,2.682),(2.317,1.603,1.216,2.682)]],
        'east': [[],[(2.475,1.866,FLOOR,2.732),(-1.461,2.983,1.316,2.702)]]
    }
    for side,p,yaw,width in elevations(d,w,t,cx,cy):
        g.part(side,'wall')
        for level,holes in enumerate(openings[side]):
            with g.frame(add(p,mul(Z,level*RISE)),yaw):
                wall(g,width,SOFFIT,holes,CORAL if level else CREAM,t,QUIET,
                     base=(.737,CAP if level else CORAL),grid=1.155)
                for hole in holes:
                    trim(g,hole,t,GULF,CREAM)
                    if hole[2]>FLOOR+.01 and side in ('front','west'):
                        shutters(g,hole,(GULF,DOOR),.342 if side=='west' else .407)
                if g.mid:
                    for sign in BOTH:
                        g.box((-.033,sign*(width*.5-.076),1.823),(.108,.177,3.238),CREAM,.008)
                {'front':front,'back':back,'west':west,'east':east}[side](g,level,t)
    with g.frame((.896,-.467,0)):
        flat(g,8.626,11.156,TOP,CREAM,CONCRETE,CORAL,.284,.426)
    g.box((-4.279,-.459,TOP+.033),(1.728,11.162,.097),CREAM,.017)
    g.box((3.056,5.673,TOP+.04),(3.684,2.233,.209),CREAM,.017,solid=True)
    for x in (1.533,4.663):
        g.box((x,6.578,(TOP+FLOOR2)*.5),(.143,.143,TOP-FLOOR2),GULF,.011,solid=True)
    awning(g)
    solar(g,(.721,-2.099,TOP+.302),2,3,1.758,1.14,16)
    water_heater(g,(3.127,2.611,TOP+.293))
    ceiling_fan(g,(.543,-3.458,TOP+.037))
    ceiling_fan(g,(.417,2.374,TOP+.026))
    pendant(g,(3.069,5.746,TOP+.019),.377,GULF)
