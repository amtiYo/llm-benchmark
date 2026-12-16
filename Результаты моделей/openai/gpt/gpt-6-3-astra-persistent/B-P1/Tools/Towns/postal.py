"""Correos. Island postal hall with a walk-up keeper's apartment.

A shallow, whitewashed shopfront opens onto the street. Beyond is a dark
mahogany counter, sorting pigeonholes and weathered route maps. The upper
house has its own entry on the external stair. Everything rests on the same
plot, stairs, headings and access points as the old Sol guest house.
"""
from quarter import *
from gardens import vine
from operations import paperwork

DEPTH,WIDTH,THICK,CX,CY=8.08,10.798,.226,.716,-.642
X0,X1=CX-DEPTH*.5,CX+DEPTH*.5
Y0,Y1=CY-WIDTH*.5,CY+WIDTH*.5
SOFFIT=3.422
TOP=SOFFIT+RISE
BAYS=(-5.843,-1.815,1.446,4.627)
CORREOS=aged('b43e30')
CLARET=aged('793527')
SAGEWOOD=timber('609590')
TINT=timber('d6d3ac')
POSTAGE=Mat('f2e7cb',.711,.018,.042,3,.632)
FROM=Mat('3d5959',.656,.023,.013,1,.538)
KRAFT=Mat('be9763',.826,.018,0.,3,1.211)
KNOT=fabric('d8bc8a')
SILVER=aged('9aa7a1')
GILT=Mat('d3a75d',.341,.562,0.,4,.817)
GLOW_LETTERS=Mat('ffebbc',.471,.119,.45,1,.463)

# Apertures given in world coordinates before framing each elevation.
APERTURES={
  'front': [
    [(0.,2.34,FLOOR,2.833),(-3.591,2.201,1.238,2.743),(2.931,1.922,1.236,2.743)],
    [(0.,2.261,FLOOR,2.867),(-3.435,1.922,1.122,2.691),(2.923,1.738,1.122,2.691)]],
  'back': [
    [(0.,2.131,FLOOR,2.732),(-4.505,1.556,1.341,2.697),(2.996,1.638,1.341,2.697)],
    [(-4.313,1.941,1.278,2.713),(1.803,2.46,1.278,2.713)]],
  'west': [
    [(-1.614,1.616,1.266,2.672),(1.917,2.149,FLOOR,2.782)],
    [(-1.558,1.686,1.315,2.643),(3.005,1.591,1.315,2.643)]],
  'east': [[],[(3.062,2.176,FLOOR,2.827),(-1.216,2.427,1.345,2.718)]],
}


def apertures(side,upper):
    sign=1 if side in ('front','east') else -1
    center=CY if side in ('front','back') else CX
    return [((y-center)*sign,w,a,b) for y,w,a,b in APERTURES[side][upper]]


def envelope(g,x,y,z,w,body=POSTAGE,seam=CLARET):
    h=w*.635
    g.sign(x,y,z,w,h,body)
    for s in BOTH:
        trace(g,x-.002-s*.0004,(y,z-.052*h),(y+s*.5*w,z+.465*h),.039*w,seam)
        if g.near:
            trace(g,x-.003,(y+s*.126*w,z+.039*h),(y+s*.481*w,z-.456*h),.023*w,seam)
    if g.near:
        disc(g,x-.005,y,z-.076*h,w*.065,CORREOS,8)


def postal_crest(g,p,r):
    """Carmine roundel with a stamped letter trailing three strokes of gold."""
    with g.frame(p):
        disc(g,-.002,0,0,r,CLARET,24)
        ring(g,-.004,0,0,r*.926,r*.058,GILT,24)
        with g.frame(roll=9):
            envelope(g,-.006,.195*r,.053*r,1.081*r)
            for i in range(3):
                g.sign(-.011,-r*(.627-.05*i),(.172-.189*i)*r,r*(.27-.101*i),r*.087,GILT)


def stairway(g):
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
            g.face((x,y,z),(tread,0,0),(0,width,0),BISQUE.vary(i,.061),Z)
            g.face((x-tread*.5,y,z-riser*.5),(0,width,0),(0,0,riser),ARCHIVE,NX)
            for s in BOTH:
                dy=y+s*width*.5
                top=(z+FLOOR)*.5
                g.face((x,dy,top),(tread,0,0),(0,0,z-FLOOR),MINT,mul(Y,s))
            if g.near:
                g.box((x-tread*.5+.022,y,z-.014),(.073,width+.014,.032),TURQUOISE)
                for k in range(1,3):
                    g.face((x-.123+k*.043,y,z+.003),(.012,0,0),(0,width-.229,0),DUSK,Z)
                for k in range(7):
                    v=y+(k-3)*.203
                    m=(TURQUOISE,SHELLAC)[(i+k)%2].vary(i*k,.097)
                    with g.frame((x-tread*.5-.002,v,z-.101),roll=45):
                        g.sign(0,0,0,.074,.074,m)
    if not g.mid:
        g.face(((a+b)*.5,y,FLOOR+.5*RISE),(b-a,0,RISE),(0,width,0),BISQUE,Z)
        for side in BOTH:
            v=y+side*width*.5
            g.poly([(a,v,FLOOR),(b,v,FLOOR),(b,v,FLOOR2)],MINT,mul(Y,side))
    # A stone cheek wall follows the rise and keeps the original walkable width.
    g.beam((a,rail_y,FLOOR+.116),(b,rail_y,FLOOR2+.116),.164,.319,ARCHIVE)
    g.beam((a,rail_y,FLOOR+.976),(b,rail_y,FLOOR2+.976),.149,.093,LAGOON,.015)
    if g.mid:
        g.beam((a,rail_y,FLOOR+.392),(b,rail_y,FLOOR2+.392),.062,.081,SAGEWOOD)
        for i in range(n+1):
            t=i/n
            x,z=a+t*(b-a),FLOOR+t*RISE
            if i%3==0 or g.near:
                thick=.091 if i%3==0 else .058
                g.box((x,rail_y,z+.557),(thick,thick,.817),LAGOON)
            if i%3==0 and i<n:
                g.solid((x+1.5*tread,rail_y,z+.679),(3*tread,.123,1.04))
        g.box(((a+b)*.5+.011,end-.007,FLOOR+.102),(b-a-.049,.079,.218),TURQUOISE)
    landing=(b+4.836)/2
    g.box((landing,y,(FLOOR2+FLOOR)*.5),(4.836-b,width,RISE),MINT,.014,solid=True,grid=.947)
    if g.mid:
        g.face((landing,y,FLOOR2+.003),(4.836-b-.033,0,0),(0,width-.029,0),BISQUE,Z,grid=.711)
        g.box((landing,end,FLOOR2-.118),(4.836-b-.038,.109,.234),ARCHIVE,.017)
        g.box((4.829,y,FLOOR2-.118),(.108,width-.034,.243),ARCHIVE,.017)
        with g.frame((landing,end,1.917),yaw=270):
            g.box((-.038,0,0),(.116,2.68,1.394),HARBOR,.034)
            postal_crest(g,(-.097,-.742,0),.454)
            text(g,-.109,.598,.132,'POST',.36,CHALK,1.73,3.722,1.103,.126)
            g.sign(-.111,.59,-.193,1.187,.019,GILT)
            if g.near:
                text(g,-.109,.597,-.319,'ISLAND MAIL',.107,POSTAGE,1.37,3.185)
                g.bolts(-.099,0,0,2.489,1.178,.024)
                g.scuff(-.103,-.012,-.579,2.277,.112,BRASS,3,17)
                for s in BOTH:
                    scumbled(g,-.003,s*1.168,-1.681,.697,.664,TURQUOISE,6+s)
        if g.near:
            with g.frame((-.131,end,.271),yaw=270):
                g.box((-.036,0,.872),(.079,1.467,1.736),LAGOON,.02)
                for s in BOTH:
                    slatted_vent(g,s*.344,.943,.617,1.443,SAGEWOOD,BLUEWOOD)
                    g.box((-.147,s*.069,.888),(.051,.042,.18),GILT,.009)
                plate(g,-.111,-.291,1.569,'P 6',.306,.132,CLARET)
    with g.frame((landing,rail_y,FLOOR2),yaw=90):
        rail(g,ZERO,4.836-b,.978,LAGOON,SAGEWOOD)
    rail(g,(4.739,y,FLOOR2+.006),width-.134,.961,LAGOON,SAGEWOOD)


def floorboards(g):
    site(g,'post','tile',plaster('c7b394'),rock('836c57'))
    d,w=10.128,11.011
    z=.5*(FLOOR2+SOFFIT)
    h=FLOOR2-SOFFIT
    g.box((0,-.582,z),(d,w,h),ARCHIVE,.021,grid=1.38,solid=True)
    if g.mid:
        g.face((0,-.582,FLOOR2+.002),(d-.044,0,0),(0,w-.048,0),HONEY,Z,grid=.945)
        g.box((-5.053,-.582,z),(.096,w+.04,.121),LAGOON,.009)
        g.box((0,-6.083,z),(d-.072,.093,.122),LAGOON,.008)
        g.box((5.054,-.582,z),(.096,w+.04,.121),LAGOON,.008)
        if g.near:
            for i in range(41):
                x=(i-20)*.244
                g.face((x,-.582,FLOOR2+.005),(.236,0,0),(0,w-.059,0),HONEY.vary(i,.141),Z,grid=1.759)
            # Paving inlay and airmail blue border on the main public route.
            for s in BOTH:
                y=1.126*s
                g.face((-.127,y,FLOOR+.003),(9.774,0,0),(0.,.106,0),TURQUOISE,Z)
                for i in range(23):
                    x=-.127+(i-11)*.418
                    with g.frame((x,y,FLOOR+.004),yaw=45):
                        g.face(ZERO,(.043,0,0),(0,.043,0),ARCHIVE,Z)
    # The upper deck returns to the landing beyond the east wall.
    g.box((3.042,4.94575,z),(3.363,.0445,h),ARCHIVE,solid=True)
    stairway(g)
    reed_mat(g,(-2.613,0,FLOOR+.001),1.937,1.216,3,TWILL)
    reed_mat(g,(.278,-2.613,FLOOR2+.006),2.936,3.664,14,SUN)
    reed_mat(g,(-1.096,2.154,FLOOR2+.006),2.538,2.459,61,TWILL)
    ceiling_fan(g,(.577,2.039,SOFFIT+.021))
    for y in (-4.541,-2.141):
        pendant(g,(.039,y,SOFFIT+.017),.569,HARBOR)
    pendant(g,(-4.139,0,SOFFIT+.018),.486,CLARET)
    pendant(g,(3.651,-1.968,SOFFIT+.016),.497,HARBOR)


def posted(g):
    """Enamel street pillar with a cornice, recessed slot and pick-up card."""
    p=(-4.796,-2.548,FLOOR)
    with g.frame(p):
        g.solid((0,0,.734),(.597,.602,1.462))
        if g.near:
            g.revolved(ZERO,(0,0,1.554),
              [(0.,.286),(.042,.323),(.104,.305),(.122,.273),(.723,.273),(.737,.292),
               (.847,.292),(.857,.326),(.884,.328),(.901,.297),(.935,.237),(.97,.153),(1.,.042)],
              [GUNMETAL,GUNMETAL,BRASS,CORREOS,CLARET,CORREOS,GILT,CLARET,
               CLARET,CORREOS,CORREOS,CORREOS],20)
            g.box((-.287,0,1.206),(.126,.435,.229),CORREOS,.028)
            g.sign(-.352,0,1.221,.367,.073,INKPAD)
            g.box((-.346,0,1.281),(.089,.409,.037),CLARET,.008)
            g.box((-.261,0,.715),(.059,.306,.733),CLARET,.012)
            g.sign(-.293,0,.824,.248,.347,BOND)
            text(g,-.297,0,.935,'POST',.049,CLARET,1.624,3.719)
            for i in range(6):
                g.sign(-.296,-.036,.864-i*.033,.122,.009,INKPAD)
                g.sign(-.296,.072,.864-i*.033,.039,.009,CINNAMON)
            envelope(g,-.296,0,.493,.181,GILT)
            g.box((-.298,.121,.574),(.031,.029,.052),GILT)
            g.scuff(-.293,0,.391,.226,.083,BRASS,8,7)
        else:
            g.cyl(ZERO,(0,0,1.372),.296,CORREOS,lod(g,14,9,5))
            g.cyl((0,0,1.291),(0,0,1.511),.358,CLARET,lod(g,14,9,5),.09)
            if g.mid:g.sign(-.317,0,1.147,.376,.092,DUSK)


def porch_sign(g):
    """Pinned copper letters on lacquered fascia, visible beyond the arcade."""
    with g.frame((-5.215,0.,3.425)):
        g.box(ZERO,(.192,4.657,.883),CORREOS,.043)
        if g.mid:
            for s in BOTH:
                g.box((-.046,0,s*.419),(.141,4.616,.068),BRASS,.014)
                g.box((.112,s*1.193,0),(.162,.11,.707),HARBOR)
                g.sign(-.099,1.986*s,-.239,.475,.034,POSTAGE)
            postal_crest(g,(-.107,-1.736,.026),.511)
            text(g,-.108,.453,.083,'CORREOS',.371,GLOW_LETTERS,1.892,3.863,1.116,.143)
            if g.near:
                text(g,-.113,.451,-.245,'ISLAND POST OFFICE',.102,POSTAGE,1.314,5.267)
                salt_line(g,-.101,.291,.349,3.678,BISQUE,11)
                g.bolts(-.098,0,0,4.451,.632,.021)
        else:
            for i in range(7):
                g.sign(-.107,.488+(i-3)*.417,.018,.306,.381,POSTAGE)
            disc(g,-.108,-1.719,0,.464,GILT,8)


def columns(g):
    x=-4.936
    for level in (0,1):
        z0=FLOOR+RISE*level
        z1=SOFFIT+RISE*level
        for i,y in enumerate(BAYS):
            g.box((x,y,(z0+z1)*.5),(.206,.207,z1-z0+.012),LAGOON,.011,solid=True)
            if not g.mid:continue
            g.box((x,y,z0+.226),(.304,.303,.459),ARCHIVE,.011)
            if g.near:g.box((x,y,z1-.222),(.319,.301,.172),TINT)
            if g.near:
                for z in (z0+.449,z1-.297):
                    g.box((x,y,z),(.332,.327,.055),HONEY)
                g.sign(x-.105,y,z0+1.452,.081,1.576,SAGEWOOD)
                g.beam((x,y,z1-.836),(x+.621,y,z1-.104),.106,.108,HONEY)
            for s in BOTH:
                if i+s<0 or i+s>=len(BAYS):continue
                g.beam((x,y+s*.076,z1-.759),(x,y+s*.722,z1-.135),.124,.116,SAGEWOOD,.009)
        # Repeated fretwork along the edge of the porch shade.
        g.box((x,-.608,z1-.112),(.267,10.839,.219),LAGOON,.013)
        if g.mid:
            g.box((x-.093,-.608,z1-.148),(.111,10.906,.057),HONEY)
            if g.near:
                for j,(a,b) in enumerate(zip(BAYS,BAYS[1:])):
                    n=round((b-a-.238)/.266)
                    for i in range(n):
                        p=a+.121+(b-a-.242)*(i+.5)/n
                        high=z1-.217
                        vertices=[(p-.107,high),(p-.088,high-.09),(p,high-.161),(p+.088,high-.09),(p+.107,high)]
                        for s in BOTH:
                            g.poly([(x+s*.065,y,z) for y,z in vertices],TINT,mul(X,s))
                        disc(g,x-.067,p,high-.061,.028,LAGOON,6)


def gallery(g):
    x=-4.932
    for a,b in zip(BAYS,BAYS[1:]):
        y=(a+b)*.5
        w=b-a-.176
        g.solid((x,y,FLOOR2+.507),(.129,w,1.022))
        g.box((x,y,FLOOR2+1.016),(.163,w,.112),HONEY,.019)
        g.box((x,y,FLOOR2+.277),(.124,w,.404),SAGEWOOD,.009)
        if g.mid:
            g.box((x,y,FLOOR2+.483),(.14,w-.017,.08),LAGOON)
            n=round(w/.197)
            for i in range(n):
                u=y+w*((i+.5)/n-.5)
                if i%2==0 or g.near:
                    g.box((x,u,FLOOR2+.735),(.074,.067,.487),TINT)
                if g.near:
                    # Fret-sawn timber balusters and little quatrefoil cutouts.
                    g.box((x,u,FLOOR2+.754),(.082,.127,.148),TINT)
                    with g.frame((x-.064,u,FLOOR2+.275),roll=45):
                        g.sign(0,0,0,.097,.097,LAGOON)
                        g.sign(-.002,0,0,.039,.039,GILT)
            if g.near:
                salt_line(g,x-.065,y,FLOOR2+.14,w-.036,LAGOON,4)
        else:
            g.box((x,y,FLOOR2+.728),(.067,w-.019,.49),TINT)
    for y in (BAYS[0],BAYS[-1]):
        with g.frame((-4.101,y,FLOOR2+.003),yaw=90):
            rail(g,ZERO,1.369,1.015,LAGOON,TINT)
    # A shallow plant trough beside the pier. Vines trail over the rail,
    # leaving a completely open passage behind them.
    with g.frame((-4.895,3.019,FLOOR2+1.006)):
        g.box((0,0,.137),(.347,2.317,.291),SHELLAC,.019)
        if g.mid:
            g.box((0,0,.236),(.376,2.342,.073),ARCHIVE,.013)
            g.face((0,0,.286),(.273,0,0),(0,2.233,0),FRECKLE,Z)
            for i in range(7):
                y=(i-3)*.295
                p=(.081,y,.267)
                for k in range(4 if g.near else 2):
                    angle=k*2.39+i*1.416
                    blade(g,p,angle,.197+.261*noise(i,k),.279+.163*noise(k,i,17),.093,
                          Mat(('537443','668f42','354b31')[(i+k)%3],tex=2),4 if g.near else 2,.862)
                if i%2==0:
                    h=.517+.837*noise(i,5,4)
                    if g.near:
                        vine(g,p,31+i,h)
                    else:
                        g.poly([p,add(p,(0,.191,0)),add(p,(-.454,.132,-h))],Mat('5a8343'),NX)


def laundry(g):
    if not g.mid:
        for x,y,z,w,h,m in [(-5.131,-5.012,5.879,.594,.712,SUN),
                            (-5.13,-3.938,5.549,1.173,1.296,COTTON),(-5.126,-2.729,5.723,.731,1.069,TWILL)]:
            g.face((x,y,z),(0,w,0),(.186,0,h),m,NX)
        return
    # Hemmed sheets clipped to a line strung under the deep gallery eaves.
    def cord(t):
        return (-4.884-.018*sin(pi*t),BAYS[0]+t*(BAYS[1]-BAYS[0]),TOP-.523-.192*sin(t*pi))
    g.cable([cord(i/10) for i in range(11)],.013,COIR,4)
    for j,(u,span,h,m) in enumerate(((.184,.136,.731,SUN),(.46,.314,1.374,COTTON),(.777,.199,1.121,TWILL))):
        def sample(a,b):
            t=u+(a-.5)*span
            line=cord(t)
            phase=13.887*a+1.664*b+.448*j
            return add(line,(-.167*sin(b*2.436)-.167*b+(.011+.067*b)*cos(phase),
                             .042*b+.063*b*sin(3.43*a),-b*h+b*(.047*sin(phase)+.064*a)))
        nu,nv=(11,6) if g.near else (3,2)
        for k,r in product(range(nu),range(nv)):
            pts=[sample((k+a)/nu,(r+b)/nv) for a,b in ((0,0),(1,0),(1,1),(0,1))]
            col=(m.tint(.783) if r==nv-1 else m).vary(k+j*17,.044)
            cloth(g,pts,col,NX)
        if g.near:
            for s in BOTH:
                with g.frame(cord(u+s*span*.414),roll=s*9):
                    g.box(ZERO,(.061,.026,.153),HONEY)
                    g.sign(-.032,0,-.013,.018,.016,IRON)


def number(g,y,z,value):
    w=.331 if len(value)==2 else .427
    g.box((-.039,y,z),(.078,w,.293),LAGOON,.011)
    text(g,-.083,y,z,value,.128,POSTAGE,1.722,3.535)
    g.bolts(-.082,y,z,w-.046,.237,.011)


def front(g):
    columns(g)
    porch_sign(g)
    gallery(g)
    laundry(g)
    posted(g)
    with g.frame((X0,0,0)):
        planter(g,(-1.436,3.041,FLOOR),2.483,SHELLAC,48)
        g.solid((-1.436,3.041,FLOOR+.153),(.411,2.483,.302))
        if g.mid:
            lantern(g,-.034,-1.542,2.271)
            lantern(g,-.034,1.485,2.271)
            if g.near:
                label(g,-.041,-1.538,1.514,.421,.302,'8-18',BOND,HARBOR)
                number(g,1.498,1.684,'15')
                with g.frame((THICK,0,FLOOR),yaw=180):
                    wall_clock(g,1.816,1.986,.262)
                    wall_art(g,-1.565,1.756,.514,1.126,wood=LAGOON,style='botanical')
        with g.frame((THICK,0,FLOOR2),yaw=180):
            if g.near:
                wall_art(g,1.793,1.689,.872,1.182,wood=DUSK,style='regatta')
                wall_clock(g,-1.628,1.927,.222)


def parcel(g,p,w,d,h,angle,seed):
    """Small kraft and muslin parcels with a folded end and stamped paper bill."""
    with g.frame(p,yaw=angle):
        wrap=(KRAFT,BISQUE,SACK)[seed%3].vary(seed,.182)
        g.box((0,0,h*.5),(d,w,h),wrap,.009)
        if not g.near:return
        x=-d*.5
        for sign in BOTH:
            y=sign*(w*.5-.007)
            g.ink(x-.001,[(y,.011),(y,h-.011),(.186*y,.542*h)],wrap.tint(.838))
        for side in (-.156,.157):
            v=w*side
            g.sign(x-.002,v,h*.5,.007,h,KNOT)
            g.face((0,v,h+.001),(d,0,0),(0,.007,0),KNOT,Z)
        g.face((.061*d,0,h+.002),(.007,0,0),(0.,w,0.),KNOT,Z)
        g.sign(x-.003,.071*w,.553*h,.166*w,.383*h,POSTAGE)
        g.sign(x-.004,.071*w,.561*h,.123*w,.087*h,FROM)
        g.face((-.186*d,.131*w,h+.003),(d*.326,0,0),(0,w*.435,0),BOND,Z)
        for i in range(4):
            g.face(((-.123-.055*i)*d,.133*w,h+.004),(.006,0,0),(0,w*.34,0),INKPAD,Z)
        g.face((-.183*d,-.257*w,h+.003),(.061,0,0),(0,.063,0),CORREOS,Z)


def dispatch(g):
    """Two clerk stations, a measured scale, parcels and letter slots."""
    p=(.087,-3.077,FLOOR)
    with g.frame(p):
        width=3.651
        g.solid((0,0,.549),(.886,width,1.086))
        if not g.mid:return
        g.box((0,0,.526),(.807,width-.077,1.023),LAGOON,.019)
        timber_board(g,(0,0,1.034),(.906,width,.111),HONEY,5)
        g.box((-.397,0,.532),(.067,width-.097,.863),SAGEWOOD,.013)
        for s in BOTH:
            g.box((-.077,s*1.713,1.679),(.068,.074,1.222),HONEY,.007)
        g.box((-.077,0,2.251),(.173,width-.036,.241),LAGOON,.018)
        if not g.near:return
        # The carved frieze puts the service counter in context from the door.
        for k in range(17):
            v=(k-8)*.194
            g.sign(-.433,v,.522,.152,.749,LAGOON.vary(k,.122))
        for s in BOTH:
            g.box((-.432,0,.518+s*.414),(.056,width-.058,.076),HONEY,.007)
            g.box((-.077,s*.196,1.688),(.053,.056,1.278),HONEY)
            with g.frame((-.126,s*.943,2.149)):
                g.box((0,0,0),(.116,1.296,.265),POSTAGE,.012)
                text(g,-.06,0,.023,'PARCELS' if s<0 else 'LETTERS',.119,HARBOR,1.655,4.383)
                g.sign(-.061,0,-.077,.994,.009,CINNAMON)
            for k in range(5):
                g.box((.395,s*(.259+k*.321),.492),(.046,.306,.703),SAGEWOOD)
        g.box((-.451,0,.523),(.051,1.163,.581),LAGOON,.019)
        postal_crest(g,(-.491,0,.531),.372)
        # A spring balance with fluted base, ringed dial and a dished top pan.
        with g.frame((.076,1.186,1.091),yaw=4):
            g.box((.041,0,.037),(.271,.341,.074),HARBOR,.023)
            g.box((.044,0,.144),(.178,.183,.192),SEAFOAM,.016)
            g.cyl((-.051,0,.153),(-.137,0,.153),.125,BRASS,16)
            disc(g,-.14,0,.153,.106,CHALK,16)
            for k in range(12):
                a=k*tau/12
                trace(g,-.142,(.077*cos(a),.153+.077*sin(a)),(.091*cos(a),.153+.091*sin(a)),.008,FROM)
            trace(g,-.144,(0,.148),(.032,.227),.009,CORREOS)
            cylinder(g,.047,0,.231,.317,.063,HARBOR,8)
            g.revolved((.047,0,.303),(.047,0,.363),[(0.,.093),(.323,.124),(.919,.187),(1.,.188)],
                       [CLARET,BRASS,BRASS],13)
        parcel(g,(.047,-1.266,1.091),.557,.414,.241,7,13)
        parcel(g,(.083,-1.221,1.335),.341,.224,.128,-7,7)
        paperwork(g,(.149,-.531,1.092),172,81)
        paperwork(g,(-.149,.563,1.092),-7,37)
        cup(g,(.195,.336,1.092),+27,MARINA)
        with g.frame((-.241,-.686,1.092)):
            g.box((0,0,.014),(.14,.181,.027),DUSK,.008)
            cylinder(g,0,0,.021,.112,.027,HONEY,8)
            g.revolved((0,0,.104),(0,0,.173),[(0,.023),(.612,.042),(1.,.022)],CEDAR,9)


def route_map(g,p):
    """Colour-keyed local mail routes on an illustrated enamel district map."""
    with g.frame(p):
        g.box((-.054,0,0),(.112,3.257,1.844),LAGOON,.019)
        g.sign(-.112,0,0,3.142,1.731,POSTAGE)
        if not g.near:return
        g.sign(-.114,-.328,.006,2.303,1.189,plaster('87acae'))
        g.sign(-.116,0,.731,3.136,.247,CLARET)
        text(g,-.119,-.773,.743,'ISLAND ROUTES',.117,POSTAGE,1.66,3.393)
        text(g,-.119,1.138,.749,'04 / B',.094,POSTAGE,1.419,4.493)
        # Paper chart with a chain of cays, folded creases, faded shoals,
        # principal roads and a second dotted ferry crossing.
        for j,(u,v,a,b) in enumerate(((-.568,.005,.622,.416),(.247,.177,.223,.126),
                                       (.128,-.246,.316,.171),(-1.207,-.238,.131,.078))):
            for depth,tone in enumerate((BOND,plaster('bdc980'),plaster('8ca15c'))):
                for i in range(17):
                    pts=[]
                    for k in (i,(i+1)%17):
                        t=tau*k/17
                        r=(1-.144*depth)*(.76+.41*noise(j,k,47))
                        pts.append((u+a*cos(t)*r,v+b*sin(t)*r))
                    g.ink(-.118-depth*.001-j*.000219,[(u,v),*pts],tone)
        lines=[([(-1.189,-.227),(-.93,.11),(-.711,.076),(-.511,.197),(-.104,.198),(.283,.172)],CINNAMON),
               ([(-.831,-.232),(-.663,-.074),(-.711,.076),(-.973,.281)],HARBOR),
               ([(-.711,.076),(-.432,-.027),(-.181,-.156),(.129,-.243),(.309,-.197)],NAVY)]
        for k,(points,ink) in enumerate(lines):
            for i,(a,b) in enumerate(zip(points,points[1:])):
                trace(g,-.123-.0005*(i%2)-k*.0008,a,b,.023,ink)
            for i,(y,z) in enumerate(points):
                if k and (y,z)==(-.711,.076):continue
                disc(g,-.126,y,z,.041,ink,8)
                disc(g,-.127,y,z,.021,CHALK,8)
            y=1.162
            z=.438-.343*k
            g.sign(-.118,y,z,.603,.137,ink)
            text(g,-.121,y,z,['PORT','COAST','FERRY'][k],.078,CHALK,1.316,4.021)
            for j in range(4):
                w=.434*noise(4,k,j)+.107
                g.sign(-.119,.869+w*.5,z-.102-.031*j,w,.011,FROM)
        for i in range(19):
            g.sign(-.116,-1.426+.156*i,-.716,.095,.044,CORREOS if i%2 else LAGOON)
        for i in range(4):
            u,v=-1.148+.229*i,-.493+.032*sin(3.12*i)
            g.sign(-.121,u,v,.166,.031,CHALK)
        g.bolts(-.118,0,0,3.192,1.761,.014)


def sorter(g,p):
    with g.frame(p):
        w=2.911
        g.solid((-.273,0,1.162),(.54,w,2.32))
        if not g.mid:return
        g.box((-.261,0,.409),(.516,w,.798),LAGOON,.017)
        g.box((-.246,0,1.571),(.461,w-.019,1.548),HONEY,.009)
        g.box((-.241,0,2.299),(.512,w+.031,.117),DUSK,.011)
        g.box((-.296,0,.804),(.601,w+.02,.078),RATTAN,.011)
        if not g.near:
            for j in range(4):
                g.sign(-.478,0,.994+j*.341,w-.126,.243,DUSK)
            return
        for i,j in product(range(8),range(5)):
            y,z=(i-3.5)*.352,.991+j*.276
            col=HONEY.vary(i+j*11,.366)
            g.sign(-.478,y,z,.31,.234,DUSK)
            g.sign(-.481,y,z-.025,.289,.141,col)
            g.sign(-.484,y,z+.077,.243,.023,INKPAD)
            g.sign(-.484,y,z-.039,.103,.057,BOND)
            g.sign(-.486,y,z-.041,.073,.016,FROM)
            g.sign(-.487,y+.106,z-.039,.037,.033,BRASS)
            if noise(i,j,7)>.689:
                g.face((-.537,y,z+.053),(.1,0.,.041),(0.,.189,0.),POSTAGE,Z)
                g.face((-.527,y,z+.06),(.052,0.,.021),(0.,.136,0.),BOND,Z)
        for i in range(5):
            y=(i-2)*.556
            g.box((-.515,y,.433),(.051,.536,.613),SAGEWOOD)
            g.box((-.554,y,.623),(.042,.146,.039),GILT)
        g.box((-.146,0,2.558),(.11,2.283,.304),CLARET,.013)
        text(g,-.208,0,2.557,'P.O. BOXES',.161,POSTAGE,1.632,5.119)


def east(g):
    with g.frame((0,Y1-THICK,FLOOR),yaw=90):
        if g.mid:route_map(g,(0,1.096,1.717))
        sorter(g,(0,-2.671,.003))
    with g.frame((0,Y1,RISE),yaw=270):
        lantern(g,-.015,1.614,2.233)
        if g.near:
            number(g,1.532,1.737,'15A')
            label(g,-.021,.739,1.347,.895,.241,'PRIVATE',HARBOR,POSTAGE)
    with g.frame((0,Y1-THICK,FLOOR2+.006),yaw=90):
        sofa(g,(-.581,1.092,0),3.201,LAGOON,MUSLIN)
        table(g,(-2.127,1.174,.018),1.617,.711,.559,HONEY)
        if g.near:
            cup(g,(-2.053,1.638,.579),-30,MARINA)
            paperwork(g,(-2.116,1.044,.579),-18,21)
            crock(g,(-2.054,.672,.579),CHINA,.097,.241,5,9)


def mailroom(g):
    dispatch(g)
    with g.frame((X1-THICK,0,FLOOR)):
        counter(g,(-.394,-2.558,0),2.511,.746,1.028,LAGOON,HONEY)
        if g.mid:
            g.box((-.139,-2.553,2.189),(.286,2.336,.099),HONEY,.009)
            if g.near:
                for s in BOTH:
                    g.box((-.073,-2.553+s*1.019,1.966),(.078,.066,.376),DUSK)
                    g.beam((-.071,-2.553+s*1.019,1.873),(-.257,-2.553+s*1.019,2.173),.039,.039,BRASS)
                parcel(g,(-.154,-1.842,2.242),.331,.192,.177,4,91)
                parcel(g,(-.164,-2.464,2.242),.597,.241,.284,-3,24)
                parcel(g,(-.171,-3.117,2.242),.397,.21,.203,7,7)
                label(g,-.044,-2.51,1.786,1.306,.297,'RETURNS',BOND,CINNAMON)
                parcel(g,(-.347,-2.321,1.031),.713,.416,.331,-2,31)
                parcel(g,(-.346,-2.381,1.366),.413,.369,.166,13,72)
                parcel(g,(-.479,-3.254,1.031),.611,.431,.252,15,28)
                paperwork(g,(-.423,-1.627,1.03),33,21)
    with g.frame((X1,0,0),yaw=180):
        for s in BOTH:
            downpipe(g,.585+s*5.021,TOP-.036,HARBOR)
        lantern(g,-.013,-1.614,2.042)
        if g.near:meter(g,1.861,1.613)


def living(g):
    with g.frame((X1-THICK,0,FLOOR2+.006)):
        kitchen(g,(-.381,2.039,0),3.441)
        if g.mid:
            wall_art(g,-1.544,1.974,1.468,.936,wood=HONEY,style='botanical')
            counter(g,(-.362,-1.571,0),2.893,.626,.831,BLUEWOOD,HONEY)
        if g.near:
            # Little wood-cased wireless, books and a jug.
            with g.frame((-.346,-1.351,.833),yaw=-8):
                g.box((0,0,.174),(.313,.643,.342),DUSK,.033)
                g.sign(-.159,0,.166,.571,.256,HONEY)
                for i in range(11):g.sign(-.162,-.235+i*.024,.172,.013,.222,LEATHER)
                g.sign(-.163,.143,.208,.184,.073,BOND)
                for k in range(7):
                    g.sign(-.165,.071+.024*k,.204,.004,.046,INKPAD)
                for y in (.072,.205):
                    g.cyl((-.163,y,.103),(-.206,y,.103),.039,GILT,10)
            crock(g,(-.356,-.512,.834),MARINA,.117,.329,2)
            for j,m in enumerate((MISPRINT,HARBOR,BRASS)):
                with g.frame((-.413,-2.327,.874+j*.079),yaw=j*16-14):
                    g.box(ZERO,(.351,.253,.078),m,.006)
                    g.sign(-.177,0,0,.241,.056,POSTAGE)


def bunk(g):
    x=.761
    with g.frame((x,Y0+THICK,FLOOR2+.005),yaw=270):
        # A quilted bolster bed below a family print. Bedside furniture doubles
        # as the low return at the back of the walking lane.
        g.solid((-1.151,0,.321),(2.163,2.038,.653))
        if g.mid:
            g.box((-1.128,0,.251),(2.144,2.063,.412),DUSK,.017)
            g.box((-.089,0,.686),(.128,2.168,1.25),HONEY,.023)
            g.box((-1.188,0,.516),(2.119,1.996,.279),MUSLIN,.076)
            g.box((-1.736,0,.638),(1.019,2.073,.148),TWILL,.062)
        if not g.near:return
        for j in range(9):
            y=(j-4)*.211
            g.sign(-.162,y,1.004,.127,.459,RATTAN)
        for s in BOTH:
            with g.frame((-.571,s*.468,.716),pitch=12,yaw=7*s):
                g.box(ZERO,(.564,.821,.237),COTTON,.093)
            g.face((-1.733+s*.283,0,.714),(.063,0,0),(0,1.983,0),COTTON,Z)
        for i in range(10):
            with g.frame((-1.736,(i-4.5)*.183,.714),yaw=45):
                g.face(ZERO,(.111,0,0),(0,.111,0),SUN,Z)
                g.face((0,0,.002),(.051,0,0),(0,.051,0),MUSLIN,Z)
        g.box((-.411,1.474,.314),(.634,.617,.614),SAGEWOOD,.024,solid=True)
        crock(g,(-.418,1.461,.627),MARINA,.114,.302,4,11)
        g.cyl((-.418,1.461,.887),(-.418,1.461,1.085),.187,LOCAL_LIGHT,12,.132)
        postcard(g,(0,0,2.073),1.696,.924,HONEY)


def west(g):
    with g.frame((0,Y0+THICK,FLOOR),yaw=270):
        # Timber waiting bench with slats on wall brackets.
        x,y=-.423,-1.768
        g.solid((x,y,.242),(.67,2.144,.487))
        if g.mid:
            g.box((x,y,.403),(.671,2.192,.174),LAGOON,.023)
            for s in BOTH:
                g.box((x,y+s*.821,.219),(.498,.112,.429),DUSK,.022)
                g.beam((-.173,y+s*.821,.37),(-.087,y+s*.821,.964),.111,.086,LAGOON)
        if g.near:
            for j in range(4):
                g.box((-.652+j*.153,y,.492),(.137,2.161,.04),HONEY.vary(j,.101),.006)
                g.box((-.21+j*.016,y,.559+j*.111),(.062,2.101,.092),HONEY.vary(j*11,.117),.007)
            wall_art(g,.171,1.875,.93,1.296,HONEY,'regatta')
    with g.frame((0,Y0,0),yaw=90):
        lantern(g,-.041,-.396,2.182)
        if g.near:
            label(g,-.055,-.407,1.574,.548,.308,'B-15')
            with g.frame((-.015,-.376,5.768)):
                g.box((-.271,0,0),(.508,1.217,.819),ECRU,.027)
                disc(g,-.529,-.127,0,.356,DUSK,20)
                for i in range(6):
                    with g.frame((-.531,-.127,0),roll=i*60):
                        g.ink(-.0004*i,[(.003,.064),(.076,.11),(.123,.254),(.046,.307),(-.029,.251)],GUNMETAL)
                g.cyl((-.531,-.127,0),(-.563,-.127,0),.087,HARBOR,11)
                for k in range(3):ring(g,-.569,-.127,0,.155+.094*k,.009,SILVER,19)
                for i in range(9):g.sign(-.529,.412,.061*(i-4),.229,.028,SLATE)
                for s in BOTH:
                    g.beam((0,s*.479,-.766),(-.456,s*.479,-.405),.061,.068,GUNMETAL)
                    g.box((-.25,s*.479,-.424),(.511,.083,.051),GUNMETAL)
                g.cable([(-.115,.5,-.4),(-.115,.497,-.582),(-.088,.446,-.63),(.039,.426,-.63)],.026,COPPER,5)
    bunk(g)


def roof(g):
    """Folded zinc hip and raised ridge louvre with a separate landing shade."""
    g.part('roof','roof')
    side,outer=1.033,5.217
    width=11.961
    cy=-.58
    eave,rise=7.117,.693
    slit=eave+rise
    color=aged('678887')
    # A shallow coffer over the porch gives the ground decorations a dark edge.
    g.box((0,cy,6.998),(10.237,width-.192,.147),ARCHIVE,grid=1.691,solid=True)
    for k in range(3):
        size=outer-(outer-side)*(k+.5)/3.
        g.solid((0,cy,eave+(k+.5)*rise/3-.058),(size*2,width,rise/3+.112))
    g.solid((0,cy,8.027),(side*2,width-.478,.596))
    g.box((0,cy,7.963),(side*2,width-.683,.549),LAGOON)
    for i,angle in enumerate((0,180)):
        with g.frame((0,cy,0),yaw=angle):
            with g.frame((-outer,0,0)):
                roof_plane(g,outer-side,eave,rise,width,0.,color,'metal',36*i+1)
            with g.frame((-1.232,0,0)):
                roof_plane(g,1.232,8.294,.129,width-.204,0.,CORREOS,'metal',36*i+2)
            with g.frame((-side,0,0)):
                g.sign(-.012,0,7.966,width-.737,.271,BLUEWOOD)
                if g.mid:
                    for j in range(10):
                        y=(j-4.5)*(width-.887)/9
                        g.box((-.039,y,7.96),(.089,.078,.297),TINT)
                    if g.near:
                        for k in range(3):
                            g.face((-.044,0,7.848+k*.102),(0,width-.801,0),(.049,0,.057),HONEY,NX,grid=2.329)
            # End wall below a continuous raised ridge.
            with g.frame((0,-width*.5+.342,0),yaw=90):
                for s in BOTH:
                    g.poly([(0,s*outer,eave-.144),(0,s*side,eave-.144),(0,s*side,slit-.064)],TINT,NX)
                    if g.mid:
                        g.beam((-.272,s*outer,eave-.103),(-.272,s*side,slit-.07),.121,.177,LAGOON)
                        if g.near:
                            for j in range(8):
                                y=s*(side+(outer-side)*(j+.5)/8)
                                h=(1.-(j+.5)/8)*rise+.042
                                g.box((-.015,y,eave-.129+h*.5),(.057,.062,h),HONEY)
                g.box((.034,0,7.591),(.099,2.1,1.146),SAGEWOOD)
                if g.mid:
                    slatted_vent(g,0,7.756,1.37,.412,LAGOON,BLUEWOOD)
                    g.box((-.071,0,7.054),(.157,10.311,.168),LAGOON,.011)
                if g.near:postal_crest(g,(-.041,0,7.346),.201)
    g.box((0,cy,8.416),(.124,width-.169,.112),CLARET,.017)
    if not g.mid:
        g.face((3.088,6.042,7.12),(3.877,0,0),(0,1.434,-.041),CORREOS,Z)
    g.box((3.088,5.884,6.978),(3.833,2.089,.183),ARCHIVE,.019,solid=True)
    if g.mid:
        with g.frame((3.088,6.764,0),yaw=270):
            roof_plane(g,1.451,7.078,.047,3.873,0.,CORREOS,'metal',76)
        for x in (1.477,4.676):
            g.box((x,6.629,5.308),(.122,.129,3.275),LAGOON)
        if g.near:
            for i in range(-4,5):
                g.box((0,cy+i*1.214,6.898),(10.211,.107,.079),HONEY)
            ceiling_fan(g,(.541,-3.126,TOP+.016))
            ceiling_fan(g,(-.397,2.433,TOP+.016))
        pendant(g,(3.072,5.837,TOP+.016),.441,HARBOR)
        pendant(g,(-4.132,0,TOP+.016),.342,HARBOR)


def post(g):
    floorboards(g)
    for side,p,yaw,width in elevations(DEPTH,WIDTH,THICK,CX,CY):
        g.part(side,'wall')
        for level in (0,1):
            cut=apertures(side,level)
            with g.frame(add(p,mul(Z,level*RISE)),yaw):
                render_wall(g,width,SOFFIT,cut,THICK,MINT if level else ARCHIVE,
                     OYSTER if level else plaster('ddd3bd'),base=(.699,ARCHIVE if level else TURQUOISE),ends=side in ('front','back'),grid=1.31)
                for hole in cut:
                    casing(g,hole,THICK,LAGOON if not level else TINT,ARCHIVE,lintel=side!='east',sill_depth=.459)
                    if hole[2]>FLOOR+.01 and side in ('front','west'):
                        louvres(g,hole,(LAGOON,SAGEWOOD) if level else (CEDAR,HONEY),
                                .446 if side=='front' else .329,-1 if side=='front' and level==0 and hole[0]>2. else 0)
                if g.mid:
                    for s in BOTH:
                        u=s*(width*.5-.061)
                        g.box((-.032,u,1.795),(.089,.146,3.252),TINT,.005)
                        if g.near:
                            scumbled(g,-.028,u-s*.201,FLOOR+.014,.239,.417,FRECKLE,3+s+level*5,5)
        if side=='front':
            front(g)
        elif side=='back':
            mailroom(g)
            living(g)
        elif side=='west':
            west(g)
        else:
            east(g)
    roof(g)
