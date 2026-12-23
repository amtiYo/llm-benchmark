"""The C-74 Kestrel, original 95-metre littoral escort with a walk-in hangar.
Coordinates correspond to Frigate.inl. Geometry and markings are handcrafted.
"""
from forge import *
from fleet import disk,handle
import naval_sheet
import sys
HULL=paint('aab6bd',.62,.12,0,.92)
PLATE=paint('a9b5b9',.61,.12,0,.81,'plate')
ASH=paint('89969d',.56,.14,0,.85)
SHADOW=paint('616f79',.61,.17,0,.93)
FRESH=paint('a5b1b8',.59,.12,0,.91)
DARKER=paint('47535b',.62,.23,0,.92)
GUNMETAL=paint('4d595b',.44,.55,0,.7)
RAIL=paint('a2acae',.49,.33,0,.84)
DECK=paint('687479',.86,.02,0,1,'nonskid')
INK=paint('e1dfc7',.73,.02,0,.94,'nonskid')
YELLOW=paint('efb749',.68,.04,0,.91,'nonskid')
RUST=paint('9a6447',.73,.08,0,.96)
BELOW=paint('632e27',.77,.04,0,.91)
FOAM=paint('e0e1dc',.59,.08,0,.6)
TINT=paint('e6edef',.21,.31,.016,.09,'windows')
OFF=paint('efd8b5',.34,.1,.82,.22)
LIT=paint('e0f6ff',.31,.11,5.9,.13)
NAV_L=paint('ff321c',.34,.12,6.1,.12)
NAV_R=paint('43ff9a',.31,.11,5.3,.12)
DEEP=paint('222b32',.61,.18,0,.9)
RUBBER=paint('232a2d',.81,.01)
RACK=paint('6c7270',.67,.11,0,.93)
FLOOR=420
STATIONS=[(-4750,638),(-4570,680),(-2800,700),(-2430,708),(-1140,720),(1390,720),(2240,680),(2970,610),(3600,475),(4130,322),(4490,185),(4695,68),(4750,13)]
def breadth(x):
    for (a,y),(b,v) in zip(STATIONS,STATIONS[1:]):
        if a<=x<=b:return mix(y,v,(x-a)/(b-a))
    return 0
def section(xa,xb,y,z,bevel):
    b=min((xb-xa)*.47,y*.93,bevel)
    return [V(xa+b,-y,z),V(xb-b,-y,z),V(xb,-y+b,z),V(xb,y-b,z),V(xb-b,y,z),V(xa+b,y,z),V(xa,y-b,z),V(xa,-y+b,z)]
def form(levels,mat,roof=None,bottom=None):
    rows=[section(*q) for q in levels]
    skin(rows,mat,False,True,False)
    roof=roof or (mat(0,0) if callable(mat) else mat)
    bottom=bottom or roof*.75
    face(rows[0],bottom,-Z)
    face(rows[-1],roof,Z)
    return rows
def edge(p,q,depth,height,mat):
    bar(p,q,depth,height,mat)
def flashing(c,n,r=7.8,lit=OFF,metal=ASH,seg=10):
    c=V(c);n=V(n)
    cylinder(c-n*r*.11,c+n*r*.41,r*1.1,metal,seg)
    disk(c+n*r*.435,n,r*.83,lit,seg)
def hatch(c,detail):
    # Local surface normal is +Y.
    with frame(c):
        box((0,3,102),(115,9,204),ASH,4 if detail else 0)
        label((0,7.6,102),X*107,Z*202,'hatch')
        if not detail:return
        for z in (31,78,132,174):
            box((-52,10,z),(16,7,9),RAIL)
            cylinder((-54,14,z-7),(-54,14,z+7),3,DARK,5,cap=False)
            box((51,11,z),(18,8,7),DARKER)
            cylinder((51,15,z-5),(51,15,z+5),2.6,STEEL,5,cap=False)
        cylinder((18,7,100),(18,19,100),8,DARKER,8)
        bar((18,19,100),(36,20,104),4,4,RAIL)
        bar((18,19,100),(7,22,93),4,4,RAIL)
        handle((64,1,79),(64,1,132),Y,9,2,RAIL,5)
        box((0,9,4),(118,15,7),DARKER)
        label((0,17,4),X*108,Z*6,'strips')
def louver(c,w,h,detail=True):
    with frame(c):
        box(O,(w+8,11,h+8),SHADOW,2 if detail else 0)
        label((0,5.65,0),X*w,Z*h,'shutter')
        if not detail:return
        for i in S:
            box((i*w*.48,8,0),(6,10,h),RAIL)
            box((0,8,i*h*.48),(w+3,11,7),ASH)
        for i in range(1,int(h//21)+1):
            box((0,7,i*h/(int(h//21)+1)-h*.5),(w,6,3),RAIL)
def safety(c,w,h,tex='strips',front=1):
    label(c,X*w*front,Z*h,tex,WHITE,n=Y*front)
def bow_skin(x,s,z):
    # Outside profile evaluated at a deck station, above the waterline.
    a=sat((406-z)/375.)
    y=breadth(x)
    return V(x-a*(4+232*sat((x-2130)/2620.)**1.8-40*sat((-x-3540)/1210.)),s*y*(1-a*(.061+.117*sat((x-1440)/2510.))),z)
def hullskin(detail):
    stations=[STATIONS[0][0]]
    for (x,w),(x1,w1) in zip(STATIONS,STATIONS[1:]):
        n=max(1,round((x1-x)/(630 if detail else 1510)))
        stations.extend(mix(x,x1,k/n) for k in range(1,n+1))
    # Crown of the flight deck. Adjacent plates share the physical edge.
    for i,(a,b) in enumerate(zip(stations,stations[1:])):
        for j in range(3 if detail else 1):
            den=3 if detail else 1
            u=j/den*2-1;v=(j+1)/den*2-1
            x0=V(a,u*breadth(a),420);x1=V(a,v*breadth(a),420)
            x2=V(b,v*breadth(b),420);x3=V(b,u*breadth(b),420)
            col=DECK*(.97 if i%2==0 else .99)*(.84 if abs(a)<1350 else .97)
            quad(x0,x1,x2,x3,col,Z)
    def row(x,s):
        d=sat((x-2550)/2200)
        y=breadth(x)
        return [V(x,s*y,420),bow_skin(x,s,406),bow_skin(x,s,33),
            bow_skin(x,s,31)-V(22*d,9*s,-0.0)-Z*77,
            V(x-233*d+34*sat((-x-3340)/1410),s*y*.787,-171),
            V(x-199*d+74*sat((-x-3340)/1410),s*y*.462,-299),
            V(x-198*d+100*sat((-x-3340)/1410),s*y*.16,-332)]
    for s in S:
        for i,(a,b) in enumerate(zip(stations,stations[1:])):
            A=row(a,s);B=row(b,s)
            for j,(p,q) in enumerate(zip(A,B)):
                if j==len(A)-1:continue
                r=A[j+1];t=B[j+1]
                n=(t-p).cross(r-q).unit()
                if n.y*s<0:n=-n
                sheet='tide' if (i%2==0) else 'weather'
                col=[ASH,HULL.uv(sheet)*(.976 if i%3==0 else 1.),DEEP,BELOW,BELOW*.81,BELOW*.72][j]
                quad(r,t,q,p,col,n,tone=[.87,.87,1.,1.] if j==1 else None)
            if s==1:
                quad(A[-1],B[-1],row(b,-1)[-1],row(a,-1)[-1],BELOW*.65,-Z)
        # Bow identification numbers and stern draft marks.
        a=bow_skin(3034,s,89);b=bow_skin(3458,s,89)
        c=bow_skin(3458,s,367);d=bow_skin(3034,s,367)
        uv=UV if s==1 else [(1-u,v) for u,v in UV]
        n=(d-a).cross(b-a).unit()*s
        quad(a+n*2.9,b+n*2.9,c+n*2.9,d+n*2.9,WHITE.uv('number')*.97,n,uv)
        for x in (-4430,3730):
            p=bow_skin(x,s,118)
            up=bow_skin(x,s,218)-bow_skin(x,s,21)
            right=(bow_skin(x+8,s,118)-bow_skin(x-8,s,118)).unit()*s
            label(p,up,right*-52,'depth',WHITE*.82,n=up.cross(right).unit(),offset=3.4)
        # Anchor pocket and shank inset into the sloped forward side.
        p=bow_skin(4080,s,221)
        q=(bow_skin(4110,s,221)-bow_skin(4050,s,221)).unit()
        z=(bow_skin(4080,s,300)-bow_skin(4080,s,120)).unit()
        n=z.cross(q).unit()*s
        with frame(p+n*1,axes=(q,n,q.cross(n)*s)):
            ellipse((0,3,0),X*84,Z*63,SHADOW,14,Y)
            ellipse((0,5,0),X*73,Z*56,DEEP,14,Y)
            with frame((0,9,0),Y,-22):
                box((0,0,-8),(19,13,98),GUNMETAL)
                bar((-49,0,-21),(0,0,-53),19,16,STEEL*.7)
                bar((49,0,-21),(0,0,-53),19,16,STEEL*.7)
                for k in S:
                    bar((47*k,0,-23),(33*k,0,14),22,18,DARKER)
        if detail:
            for x in (-4326,-3610,-2690,-1640,-480,740,1510,1870,2510,3512):
                at=bow_skin(x,s,344)
                q=(bow_skin(x+11,s,344)-bow_skin(x-11,s,344)).unit()
                u=(bow_skin(x,s,398)-bow_skin(x,s,286)).unit()
                n=u.cross(q).unit()*s
                # Scuppers and vents.
                ps=[at+n*2.8+q*a+u*b for a,b in rounded(84,26,10,2)]
                face(ps,SHADOW,n)
                face([at+n*3.1+q*a+u*b for a,b in rounded(74,19,8,2)],DEEP,n)
                bar(at+n*5+u*13-q*42,at+n*5+u*13+q*42,8,6,RAIL)
                if x<2800:
                    disk(at+n*3-u*67,n,10.5,SHADOW,8)
                    disk(at+n*3.5-u*67,n,7,DEEP,8)
        if detail:
            # Port and starboard skegs and inboard shafts.
            box((-4220,302*s,-235),(266,24,189),BELOW,9)
            cylinder((-4325,313*s,-230),(-3710,296*s,-159),19,DARKER,10)
            cylinder((-4451,319*s,-243),(-4318,313*s,-230),16,BRASS,8,r2=36)
            for i in range(4):
                with frame((-4320,313*s,-230),X,i*90):
                    with frame((0,0,59),Z,32):
                        box(O,(10,49,82),BRASS*.72,4)
    for x,s in [(-4750,-1),(4750,1)]:
        a=row(x,-1);b=row(x,1)
        for j,m in enumerate((ASH,HULL.uv('tide'),DEEP,BELOW,BELOW*.81,BELOW*.72)):
            quad(a[j+1],b[j+1],b[j],a[j],m,X*s)
    label((-4734,286,242),Y*316,Z*102-X*10,'name',WHITE,n=(-X-Z*.095).unit(),offset=3)
    # Mooring recesses on transom.
    for s in S:
        box((-4737,519*s,342),(22,160,63),SHADOW,6)
        panel((-4748.2,519*s,342),Y*146,Z*47,DEEP,-X)
        if detail:
            for t in S:
                cylinder((-4749,519*s+56*t,317),(-4749,519*s+56*t,367),11,STEEL,8)

def railing(a,b,h=96,count=0,detail=True,end=True):
    a=V(a);b=V(b)
    length=(b-a).length()
    n=count or max(1,round(length/215))
    bar(a+Z*6,b+Z*6,7,12,ASH)
    if not detail:return
    for j in range(n+(1 if end else 0)):
        p=mix(a,b,j/n)
        cylinder(p,p+Z*h,2.7,RAIL,5,cap=False)
        box(p+Z*5,(9,9,15),SHADOW,omit=(-3,))
    for k in (.35,.67,1):
        up=Z*(h*k)
        cylinder(a+up,b+up,1.05 if k<1 else 2.26,RAIL,5,cap=False)
def board_ladder(base,detail):
    # +Y points outboard.
    with frame(base):
        if not detail:
            for s in S:box((s*30,22,261),(6,6,545),YELLOW)
            return
        for s in S:
            with frame((s*34,0,0)):
                pipe([(0,23,-81),(0,23,464),(0,16,483),(0,-1,501),(0,-16,493),(0,-32,470),(0,-33,420)],3.7,YELLOW,6)
                cylinder((0,24,392),(0,24,425),4.3,DARKER,7)
                for z in (12,159,309,401):
                    bar((0,23,z),(0,-69,z),4,7,SHADOW)
        for z in range(-60,421,30):
            bar((-33,23,z),(33,23,z),8,5,RAIL)
            panel((0,23,z+2.8),X*61,Y*7,DARKER,Z)
        panel((0,-28,420.5),X*90,Y*54,WHITE.uv('grate'),Z)
        label((0,-91,420.43),-X*108,Y*35,'board',n=Z)
        # Yellow recovery marker extends below the highest rung for swimmers.
        for s in S:
            c=V(49*s,8,305)
            panel(c,X*17,Z*194,AMBER,Y)
            panel(c+Y*.4,X*15,Z*182,WHITE.uv('strips'),Y)
        box((0,0,378),(72,6,30),DARKER,1)
        label((0,3.2,378),X*68,Z*23,'board')
def mooring(p,detail):
    with frame(p):
        box((0,0,4),(108,59,9),SHADOW,3 if detail else 0)
        for s in S:
            cylinder((27*s,0,6),(26*s,0,41),16,DEEP,10)
            cylinder((26*s,0,38),(26*s,0,46),20,STEEL*.75,10)
            if detail:
                cylinder((27*s,0,8),(27*s,0,13),21,DARKER,9)
                for t in S:bolt((43*s,21*t,8),Z,3,STEEL,6)
def safety_rails(detail):
    for s in S:
        for lo,hi in ((-4690,-4092),(-3988,2162),(2276,4652)):
            lis=[lo]+[x for x,w in STATIONS if lo<x<hi]+[hi]
            for a,b in zip(lis,lis[1:]):
                p=V(a,s*(breadth(a)-13),420);q=V(b,s*(breadth(b)-13),420)
                railing(p,q,92,detail=detail,end=b==hi)
        for x in (-4040,2220):
            with frame((x,s*breadth(x),0),axes=(X,Y*s,Z)):board_ladder(O,detail)
        for x in (-4500,-2340,1390,3610):
            mooring(V(x,s*(breadth(x)-85),420),detail)
        if detail:
            for x in (-4485,-3900,-3400,-2900,-2300,-1490,-200,960,1780,2430,3090,3450,4150):
                p=V(x,s*(breadth(x)+8),431)
                box(p,(32,46,15),DARKER,3)
                cylinder(p+Z*8,p+Z*14,7.9,LIT if x< -2480 else OFF,8)
            # Padded fenders along the freeboard.
            for x in (-2870,-2822,480,529,1875):
                p=V(x,s*(breadth(x)+13),337)
                lathe(p,Z,[(-92,9),(-78,18),(-71,19),(-56,16),(40,16),(49,19),(59,19),(74,10)],RUBBER,8)
                bar(p+Z*69,p+Z*96-Y*s*33,6,6,CABLE)
    with frame((-4750,0,0),Z,90):board_ladder(O,detail)
    for s in S:
        bar((-4743,s*61,426),(-4743,s*629,426),12,12,ASH)
        if detail:
            for y in [135,312,455,608]:
                box((-4747,y*s,432),(35,27,19),DARKER,2)
                flashing((-4755,y*s,440),Z,8.2,LIT)
                bar((-4741,y*s,428),(-4822,y*s,376),5,7,ASH)
            # Netting tilted just off the edge of the deck.
            a=V(-4738,s*97,411);b=V(-4738,s*593,411)
            off=V(-87,0,-31)
            quad(a,b,b+off,a+off,WHITE.uv('mesh'),Z)
            quad(a,b,b+off,a+off,DARKER.uv('mesh'),-Z)
            bar(a+off,b+off,5,5,RAIL)

def floorstripe(a,b,width,m,z=.55):
    p=V(a[0],a[1],420+z);q=V(b[0],b[1],420+z)
    axis=Z.cross(q-p).unit()*width*.5
    quad(p+axis,p-axis,q-axis,q+axis,m,Z)
def circle(c,r,w,m,n=72,z=.56,parts=1):
    p=V(c[0],c[1],420+z)
    v=rings(Z,n,ref=X)
    for j,(a,b) in enumerate(run(v)):
        if j%parts:continue
        quad(p+a*(r-w),p+a*r,p+b*r,p+b*(r-w),m,Z)
def deck_markings(detail):
    # Original naval landing grid, centred at X=-3600.
    with frame((-3600,0,0)):
        circle((0,0),541,18,INK,72 if detail else 36)
        circle((0,0),559,9,YELLOW,96 if detail else 48,z=.69,parts=2)
        for s in S:
            floorstripe((235,s*113),(-235,s*113),54,INK,.7)
            floorstripe((0,350*s),(0,592*s),16,INK,.73)
            floorstripe((332*s,0),(752*s,0),15,INK,.74)
            floorstripe((719*s,-571),(719*s,571),11,YELLOW,.57)
            floorstripe((-719,s*571),(719,s*571),11,YELLOW,.67)
            if detail:
                for k in range(3):
                    a=626-k*28
                    floorstripe((a*s,-69),(a*s,69),9,INK,.8)
                floorstripe((-364,s*571),(-364,s*623),17,YELLOW,.79)
        floorstripe((0,-100),(0,100),48,INK,.87)
        if detail:
            for x in range(-790,891,180):
                for y in range(-480,481,160):
                    if (x+y)%11==1:continue
                    p=V(x,y,420.97)
                    disk(p,Z,11,SHADOW,9)
                    disk(p+Z*.13,Z,8.4,DEEP,8)
                    for k in (0,90):
                        v=rot(X,Z,k)*7.5
                        bar(p-v+Z*.25,p+v+Z*.25,2.6,.64,STEEL)
            # Recessed circular wheel track.
            circle((0,0),86,4,SHADOW,32,z=.31)
            for s in S:
                panel((s*306,0,420.37),Y*178,X*45,WHITE.uv('grate')*.54,Z)
    for s in S:
        floorstripe((-2477,s*581),(1578,s*581),6.5,YELLOW,.33)
        floorstripe((1578,s*581),(1994,s*504),6.5,YELLOW,.33)
        panel((-2649,s*263,420.25),Y*176,X*58,WHITE.uv('catwalk'),Z)
        panel((3007,s*365,420.65),Y*127*s,X*42*s,WHITE.uv('gun'),Z)
        if detail:
            for x in (-2140,-960,-369,1020):
                label((x,s*620,420.4),X*125,Y*36,'arrowship',n=Z)
            for x in range(-2340,1830,311):
                floorstripe((x,s*675),(x+40,s*675),6.2,INK,.62)
                panel((x,s*654,420.3),X*74,Y*19,WHITE.uv('grate')*.62,Z)
    circle((3050,0),325,11,YELLOW,64 if detail else 32)
    circle((3050,0),351,9,INK,64 if detail else 32,z=.74,parts=2)

def firelocker(p,detail=True):
    # Hydrants, dry riser and warning marks face +Y.
    with frame(p):
        box((0,11,0),(65,22,92),RED,3 if detail else 0)
        label((0,22.2,0),X*59,Z*86,'fire')
        if not detail:return
        pipe([(0,8,-45),(0,8,-104),(0,4,-111),(0,-22,-111)],5.2,RED,7)
        cylinder((0,8,-77),(0,26,-77),8.9,BRASS,8)
        cylinder((0,25,-77),(0,29,-77),10.4,DARKER,8)
        cylinder((0,28,-77),(0,32,-77),7.4,BRASS,8)
        for k in S:
            bolt((8*k,29,-77),Y,2.1,STEEL,6)
            box((-32,24,29*k),(5,5,11),STEEL)
        handle((31,22,-9),(31,22,9),Y,6,1.3,STEEL,5)
def lifering(p):
    with frame(p):
        for i in S:bar((i*24,-2,-27),(i*24,9,-14),6,9,SHADOW)
        n=22;c=V(0,11,0)
        torus(c,Y,31,8.5,paint('df4e28',.76,.04),n,7)
        for i in range(4):
            with frame(c,Y,i*90+45):
                cylinder((-6,0,30.5),(6,0,30.5),9.2,FOAM,8,cap=False)
        pipe([c+u*40 for u in rings(Y,12)],1.26,INK,4,loop=True)
def cargo(c,d,detail=True,tarpaulin=True):
    w,b,h=d
    fabric=paint('939177',.9,.01,0,1,'tarpaulin')
    web=paint('9f956b',.86,.02,0,.92,'lashing')
    with frame(c):
        box((0,0,-h*.5+6),(w,b,12),DARKER,2 if detail else 0)
        box((0,0,5),(w-4,b-4,h-13),fabric if tarpaulin else RACK,11 if detail else 0)
        if not detail:return
        for s in S:
            with frame((s*w*.301,0,0)):
                box((0,0,h*.5-1),(8,b-15,2.4),web)
                for t in S:
                    box((0,t*(b*.5-1),0),(8,2.4,h-18),web)
                    box((0,t*(b*.5-1),-13),(12,4,17),DARKER,1)
                    bar((0,t*(b*.5-1),h*.5-14),(0,t*(b*.5-14),h*.5-1),8,2.4,web)
                    box((0,t*(b*.5-3),-h*.5+5),(23,11,8),DEEP)
            label((0,s*(b*.5-1),7),X*61*s,Z*21,'stow')
            with frame((s*(w*.5-2),0,0),Z,-90*s):
                box((0,0,0),(11,2,h-23),web)
                label((28,1,1),X*32,Z*11,'outlet')
                for t in S:
                    handle((t*b*.27-14,0,-13),(t*b*.27+14,0,-13),Y,5,1.7,STEEL,5)
        for t in S:
            box((0,t*b*.31,h*.5-1.6),(w-24,8,2.1),web)
        if not tarpaulin:
            for t in S:box((0,t*b*.36,h*.5-1.3),(w-27,5,4),RAIL)
def hangar(detail):
    # Open aft bay with protected side compartments.
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            box((-1860,393.5,701),(1240,173,562),PLATE,5 if detail else 0)
            for x in (-2324,-2014,-1704,-1394):
                panel((x,306.6,651),X*310,Z*461,PLATE.uv('rib')*.87,-Y)
                panel((x,480.7,670),X*309,Z*472,PLATE,Y)
            box((-1860,484,952),(1248,22,48),ASH,4 if detail else 0)
            box((-1860,487,432),(1238,14,24),SHADOW)
            box((-2478,307,649),(23,21,457),DARKER,2 if detail else 0)
            label((-2490,307,649),Y*19,Z*446,'strips')
            box((-2479,465,649),(18,23,452),ASH)
            label((-2480.4,387,590),Y*95,Z*31,'zone')
            box((-2489,390,819),(32,76,15),DARKER)
            flashing((-2505,390,821),-X,8.4,NAV_R if s>0 else NAV_L)
            label((-2481,390,704),Y*60,Z*59,'plenum')
            if detail:
                for x in (-2450,-2168,-1858,-1548,-1271):
                    box((x,298,653),(13,19,464),ASH,1.9)
                    box((x,286,651),(21,7,462),SHADOW)
                    bar((x,287,760),(x,170,883),13,18,ASH)
                    box((x,491,654),(13,19,464),ASH)
                for k,mc in enumerate((DARKER,ASH,RAIL,RED*.8)):
                    z=717+k*20
                    pipe([(-2477,294,z),(-2450,277,z),(-1310,277,z),(-1268,238,z),(-1238,219,z)],4 if k!=3 else 3.4,mc,7)
                pipe([(-2458,307,613),(-2443,278,613),(-2385,282,590),(-2280,293,565),
                      (-2207,288,581),(-2168,278,625),(-2010,289,604),(-1858,278,623),
                      (-1711,286,594),(-1548,278,648),(-1453,292,611),(-1284,278,650),(-1243,306,646)],3.3,CABLE,6)
                for x,z in [(-2443,613),(-2168,625),(-1858,623),(-1548,648),(-1284,650)]:
                    box((x,294,z),(13,42,19),ASH,2)
                    bolt((x,272,z),-Y,3,STEEL,5)
                for x in (-2324,-2014,-1704,-1394):
                    box((x,295,698),(112,24,107),RAIL,5)
                    label((x,282.7,698),-X*102,Z*99,'plenum')
                    box((x,276,672),(83,7,5),DARKER)
                    box((x,201,843),(53,30,18),DARKER)
                    panel((x,201,833.6),X*41,Y*23,LIT,-Z)
                box((-1860,216,864),(1230,20,33),ASH)
                box((-1860,216,848),(1230,43,9),SHADOW)
                box((-1860,40,866),(1210,17,19),DARKER)
                box((-1860,40,855),(1210,28,8),RAIL)
                box((-1860,270,427),(1230,15,13),SHADOW)
                with frame((-2040,307,557),Z,180):firelocker(O)
                for x in (-1720,-1360):
                    louver((x,483,803),206,132,True)
                hatch((-2081,480.4,432),True)
                firelocker((-1891,481,563))
                lifering((-2290,481,586))
                for i in range(2):
                    z=657+i*14
                    cylinder((-2421,497,z),(-1243,497,z),4 if i==0 else 3.2,RAIL,7)
                for x in (-2395,-1860,-1640,-1345):
                    box((x,487,661),(8,26,38),ASH)
                box((-2437,501,515),(27,27,178),ASH,3)
                safety((-2437,515,515),24,155)
                for z in range(462,850,42):
                    bolt((-2490.6,323,z),-X,2.6,BRIGHT,6)
                for x in (-2410,-2130,-1810,-1540):
                    box((x,503,920),(81,40,12),DARKER,2)
                    panel((x,503,913),X*72,Y*28,OFF,-Z)
    # Back wall at X=-1240 coincides with the start of the closed central house.
    box((-1248,0,650),(16,615,460),PLATE.uv('rib'))
    if detail:
        with frame((-1257,0,434),Z,90):hatch(O,True)
        label((-1257,0,708),Y*181,Z*60,'hangar')
        for s in S:
            with frame((-1259,171*s,730),Z,90):louver(O,144,177)
        # Primary transverse beams and rails.
        for x in (-2450,-2168,-1858,-1548,-1271):
            box((x,0,859),(22,613,48),ASH)
            box((x,0,833),(28,605,8),SHADOW)
        for s in S:
            floorstripe((-2481,s*211),(-1260,s*211),7,YELLOW,.6)
            floorstripe((-2462,s*117),(-1284,s*117),8,SHADOW,.77)
            floorstripe((-2462,s*117),(-1284,s*117),3.7,STEEL,.94)
        # Overhead winch carriage and reeved falls, above head height.
        box((-1644,0,820),(133,153,41),AMBER,5)
        cylinder((-1644,-59,786),(-1644,59,786),24,DARKER,12)
        for s in S:
            cylinder((-1644,22*s,776),(-1644,7*s,704),2.6,CABLE,6)
        torus((-1644,0,689),X,18,5,YELLOW,12,6)
    box((-1860,0,932),(1241,970,108),PLATE)
    box((-2485,0,932),(35,657,108),SHADOW,4 if detail else 0)
    label((-2502.8,0,934),Y*247,Z*81,'hangar')
    for s in S:
        label((-2503,233*s,935),Z*63,Y*177*s,'strips',n=-X)
        if detail:
            box((-2493,220*s,863),(31,118,23),DARKER)
            panel((-2509.2,220*s,863),Y*99,Z*13,LIT,-X)
    panel((-1860,0,986.4),Y*960,X*1231,DECK,Z)
    for x,y,z,d,t in ((-1460,205,486,(242,170,132),True),(-1500,-220,486,(292,140,132),False),(-2155,-234,474,(184,112,108),False)):
        cargo((x,y,z),d,detail,t)
    for s in S:
        cargo((-2670,558*s,497),(274,126,154),detail,s==1)
    # Deckhead sensor room with enclosed aft observation system.
    form([(-2072,-1468,243,985,28),(-2040,-1500,225,1201,27),(-2020,-1510,202,1226,21)],
         PLATE,DECK)
    for s in S:
        with frame((-1780,240*s,1088),axes=(X,Y*s,Z)):
            louver(O,304,129,detail)
            bar((-223,5,-99),(-164,88,121),6,7,SHADOW)
            bar((202,5,-99),(164,88,121),6,7,SHADOW)
            cylinder((-164,88,119),(164,88,119),3.9,RAIL,6)
        if detail:
            railing((-2429,441*s,986),(-1269,441*s,986),88,6,True)
    cylinder((-1802,0,1223),(-1802,0,1278),108,ASH,14)
    cylinder((-1802,0,1274),(-1802,0,1283),115,SHADOW,14)
    # Aft navigation radome.
    if detail:
        lathe((-1802,0,1280),Z,[(0,92),(12,99),(44,99),(72,92),(95,79),(113,56),(123,32),(128,8)],FOAM,18)
        cylinder((-1802,0,1289),(-1802,0,1298),101,PLATE,18)
        label((-1902.4,0,1317),Y*35,Z*12,'outlet')
    else:sphere((-1802,0,1342),(102,102,83),FOAM,12,6)
    for s in S:
        p=V(-2210,s*281,985)
        cylinder(p,p+Z*50,49,SHADOW,9)
        cylinder(p+Z*43,p+Z*117,36,PLATE,9,r2=26)
        box(p+Z*135,(93,64,61),RAIL,9 if detail else 0)
        label(p+Z*137-X*47,Y*52,Z*36,'windows')
        if detail:
            for k in S:
                cylinder(p+V(-48,k*16,136),p+V(-66,k*16,136),12,DARKER,9)
                disk(p+V(-67,k*16,136),-X,10,TINT,10)
            cylinder(p+V(0,0,159),p+V(0,0,318),1.9,BLACK,5)
def life_canister(c,detail):
    # Enclosed inflatable life raft, long axis along X.
    with frame(c):
        if not detail:
            cylinder((-85,0,0),(85,0,0),36,FOAM,8)
            return
        lathe(O,X,[(-91,20),(-82,33),(-70,37),(69,37),(82,33),(88,24)],FOAM,10)
        for s in S:
            cylinder((s*48,0,0),(s*57,0,0),39,DARKER,10,cap=False)
            bar((s*49,-22,-48),(s*49,24,-47),8,17,SHADOW)
            bar((s*49,23,-47),(s*49,44,12),8,8,ASH)
            cylinder((s*70,0,0),(s*76,0,0),37.4,AMBER,10,cap=False)
        label((0,37.6,0),X*59,Z*20,'board')
        disk((88.3,0,0),X,18,ASH,9)
def house(detail):
    # Stepped cabin and chamfered upper deck.
    form([(-1240,1630,460,419,28),(-1240,1630,460,739,28),(-1240,1540,409,965,41)],
         lambda i,j: PLATE if j in (0,4,2) else PLATE*.91,DECK)
    form([(-1220,1550,429,944,57),(-1220,1550,429,974,57)],ASH,DECK)
    form([(-1120,1540,386,968,79),(-1088,1469,348,1190,95),(-1079,1462,330,1205,99)],
         PLATE,DECK)
    box((1630.5,0,642),(11,693,13),ASH)
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            box((169,465,436),(2828,14,30),SHADOW)
            box((166,463,724),(2810,18,11),RAIL)
            for j in range(7):
                x=-1016+j*396
                panel((x,460.31,578),X*394,Z*277,PLATE*(.94+.033*(j%3)),Y)
            for x in (-1138,-94,847,1466):hatch((x,460.8,439),detail)
            for x in (100,341,574,1098,1285):louver((x,466,614),167,121,detail)
            for x in (-1024,-823,-622,-421):
                life_canister((x,511,482),detail)
                life_canister((x,511,585),detail)
                box((x,498,427),(193,90,16),SHADOW,3 if detail else 0)
                box((x,500,531),(193,86,8),SHADOW)
            # Porthole row in the upper, slightly sloping wall.
            for x in (-1039,-870,-701,-532,-363,-194,-25,144,313,482,651,820,989,1158,1327):
                p=V(x,437,846)
                n=V(0,1,.226).unit()
                if detail:
                    cylinder(p-n*4,p+n*4,24,SHADOW,10)
                    cylinder(p+n*3,p+n*7,20.8,STEEL,10)
                    disk(p+n*7.6,n,17,TINT,12)
                    bar(p-X*25+Z*27,p+X*26+Z*27,18,6,ASH)
                else:disk(p+n*6,n,23,DEEP,9)
            # Hangar side exit points and equipment runs.
            if detail:
                for x in (-948,-748,-548,-350):
                    box((x,503,526),(10,91,209),RAIL)
                    cylinder((x,542,433),(x,542,635),4.3,SHADOW,6)
                for j in range(3):
                    z=652+16*j
                    c=RAIL if j==0 else SHADOW if j==1 else RED*.77
                    cylinder((-1210,480,z),(1566,480,z),3.1 if j!=1 else 4.7,c,7)
                for x in range(-1195,1520,235):
                    box((x,477,669),(7,32,55),DARKER)
                    box((x,490,723),(53,47,11),ASH,1.8)
                    panel((x,492,717),X*36,Y*33,OFF,-Z)
                firelocker((730,461,558))
                lifering((-227,464,542))
                lifering((964,464,546))
                for x in (141,425,1260):
                    label((x,461,487),X*135,Z*43,'outlet')
                label((25,461,570),X*51,Z*101,'caut')
                for x in (-662,-209,217,860):
                    box((x,378,1080),(272,30,141),ASH,7)
                    louver((x,394,1082),248,111,True)
                # Raised maintenance catwalk, high enough for the walkable deck below.
                box((-697,483,982),(933,191,21),SHADOW,3)
                panel((-697,483,992.7),X*921,Y*177,WHITE.uv('grate')*.91,Z)
                railing((-1157,568,993),(-239,568,993),92,5,True)
                for x in (-1117,-880,-640,-399):
                    bar((x,437,821),(x,554,973),18,18,ASH)
                # Rescue station lines and davit.
                bar((-1208,479,910),(-990,636,1114),14,16,ASH)
                bar((-996,401,968),(-990,636,1114),15,14,RAIL)
                cylinder((-990,636,1114),(-924,636,1065),7.2,DARKER,7)
                bar((-251,468,916),(-445,636,1114),14,16,ASH)
                bar((-431,395,974),(-445,636,1114),15,14,RAIL)
                cylinder((-445,636,1114),(-990,636,1114),8,RAIL,9)
                for x in (-887,-542):
                    cylinder((x,635,1105),(x,635,989),2.5,DARKER,5)
                    torus((x,635,980),Y,10,3,YELLOW,11,5)
    with frame((1631,0,438),Z,-90):
        hatch(O,detail)
        for s in S:
            louver((219*s,2,131),218,132,detail)
            label((220*s,1,59),X*179,Z*50,'gun')
            if detail:
                bar((72*s,11,2),(72*s,11,182),6,6,RAIL)
                safety((72*s,15,81),6,132)
        label((0,1,268),X*153,Z*50,'warningnav')
    # Shield and navigation lights on the sloped forward bulkhead.
    with frame((1584,0,855),Y,-21.7):
        cylinder((-6,0,0),(10,0,0),76,SHADOW,18)
        disk((10.4,0,0),X,72,WHITE.uv('badge'),22,ref=-Y)
        for t in S:
            with frame((0,t*204,0),Z,-90):louver(O,184,99,detail)
            if detail:
                bar((9,t*298,73),(9,t*119,73),14,11,ASH)
                flashing((18,t*287,72),X,8.5,OFF)
    with frame((1507,0,1074),Y,-18):
        for t in S:
            c=V(7,146*t,0)
            box(c,(26,184,75),SHADOW,5 if detail else 0)
            label(c+X*13.4,-Y*169,Z*61,'shutter',n=X)
            if detail:
                bar(c+V(12,-94,44),c+V(12,94,44),22,12,RAIL)
                for k in S:
                    box(c+V(16,k*69,-1),(7,8,66),RAIL)
    # Low-profile deck cap array between the bridge and foregun.
    form([(1761,2319,283,420,15),(1761,2319,283,477,15),(1770,2310,275,492,15)],SHADOW,ASH)
    for i in range(5):
        for j in range(5):
            p=V(1830+i*105,-210+j*105,492.6)
            if detail:box(p-Z*.5,(102,102,5.6),DARKER)
            label(p+Z*(2.64 if detail else .0),Y*99,X*99,'lock')
    for s in S:
        label((2040,s*284,450),X*147*s,Z*47,'warningnav')
        if detail:
            box((2040,s*286,430),(527,10,12),DEEP)
            for x in (1799,1905,2175,2281):
                box((x,s*287,458),(9,14,77),ASH)

def bridge(detail):
    # Slanted wheelhouse glazing and bridge wings over a continuous visor.
    form([(380,1506,412,1171,108),(370,1540,480,1199,151),(370,1540,480,1229,151)],ASH,DECK)
    form([(392,1504,449,1226,123),(423,1463,410,1318,114)],PLATE)
    base=section(421,1467,413,1314,115)
    top=section(388,1541,467,1444,137)
    for i,(l,r) in enumerate(run(base)):
        a=top[i];b=top[(i+1)%8]
        n=(r-l).cross(a-l).unit()
        if n.dot((l+r)*.5-V(948,0,1314))<0:n=-n
        count=(8,2,6,2,8,2,4,2)[i]
        quad(l,r,b,a,SHADOW,n)
        for j in range(count):
            u=(j+.058)/count;v=(j+.942)/count
            p=mix(l,r,u)+n*2;q=mix(l,r,v)+n*2
            t=mix(a,b,u)+n*2;k=mix(a,b,v)+n*2
            glass=TINT*rnd(.79,1.14)
            quad(p,q,k,t,glass,n,tone=[.85,.85,1.,1.])
            if detail:
                bar(p,t,5,7,DEEP,up=n)
                bar(q,k,5,7,DEEP,up=n)
                bar(p,q,5,6,DARKER,up=n)
                bar(t,k,4,7,ASH,up=n)
                if i in (1,2,3) or j%3==0:
                    pivot=mix(p,q,.38)+n*11
                    w=mix(q,k,.65)+n*11
                    bar(pivot,w,3.8,4,BLACK,up=n)
                    bar(mix(p,t,.28)+n*11,mix(q,k,.76)+n*11,3.4,6,DEEP,up=n)
        if detail:
            bar(l+n*6,r+n*6,7,14,RAIL)
            bar(a+n*8,b+n*8,9,16,DARKER)
    form([(357,1551,487,1444,145),(358,1548,482,1465,143)],FRESH,DECK)
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            p=V(908,469,1242)
            box(p,(218,86,47),SHADOW,5 if detail else 0)
            box(p+Z*31,(83,66,21),DARKER)
            label(p+Y*43.5,X*145,Z*42,'name')
            cylinder(p+Y*38+Z*29,p+Y*38+Z*49,11,NAV_R if s>0 else NAV_L,8)
            # Deck tracking pedestals.
            cylinder((950,300,1463),(950,300,1505),38,ASH,10)
            cylinder((950,300,1503),(950,300,1537),27,SHADOW,10)
            box((950,300,1568),(97,72,61),FRESH,8 if detail else 0)
            for x in (1322,560):
                cylinder((x,338,1462),(x,338,1511),27,RAIL,8)
                cylinder((x,338,1503),(x,353,1824 if x<700 else 1750),3.1,CABLE,6,r2=1.5)
            if detail:
                for k in S:
                    cylinder((994,300+15*k,1568),(1013,300+15*k,1568),11,DARKER,8)
                    disk((1013.4,300+15*k,1568),X,8.7,TINT,9)
                railing((638,413,1464),(1343,413,1464),77,4,True)
                for x in (667,736,1253):
                    box((x,301,1501),(52,93,76),FRESH,4)
                    label((x,348,1501),X*44,Z*55,'plenum')
                for i in range(4):
                    p=V(1388-i*215,481,1462)
                    box(p,(32,18,23),DARKER)
                    flashing(p+Y*9,Y,8,OFF)
                pipe([(426,489,1447),(424,470,1494),(428,445,1522),(527,395,1490),(607,367,1465)],4.3,RAIL,6)
    # Centreline optical station and weather receiver.
    cylinder((1269,0,1460),(1269,0,1497),75,SHADOW,14)
    cylinder((1269,0,1494),(1269,0,1521),59,FRESH,12)
    sphere((1269,0,1541),(56,56,57),PLATE,14 if detail else 9,7)
    if detail:
        cylinder((1320,0,1541),(1329,0,1541),27,SHADOW,12)
        disk((1329.6,0,1541),X,22,TINT,13)
        for s in S:
            cylinder((1311,s*24,1558),(1329,s*24,1558),11,GUNMETAL,9)
            disk((1329.6,s*24,1558),X,9,TINT,9)
            cylinder((930,s*65,1460),(930,s*65,1509),17,RAIL,8)
            cylinder((949,s*65,1509),(1065,s*65,1509),11,ASH,8,r2=31)
            disk((1066,s*65,1509),X,26,DEEP,9)
        with frame((1489,0,1263),Y,-24):
            box(O,(15,189,62),SHADOW,3)
            label((8,0,0),-Y*173,Z*55,'name',n=X)
def ventstack(detail):
    form([(-1130,-552,280,1199,84),(-1128,-626,236,1440,74),(-1127,-638,230,1504,69)],
        lambda i,j: PLATE if i==0 else SHADOW,DECK)
    form([(-1136,-628,238,1481,69),(-1147,-667,224,1531,69)],DEEP,DARKER)
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            louver((-862,266,1321),303,173,detail)
            # Pair of swept uptakes with insulated rims.
            for x in (-761,-977):
                with frame((x,94,1520),Y,-17):
                    cylinder(O,(0,0,105),88,DEEP,12,r2=79)
                    cylinder((0,0,96),(0,0,119),86,SHADOW,12)
                    disk((0,0,119.7),Z,72,BLACK*.5,12)
                    if detail:
                        ring((0,0,118),Z,83,74,7,GUNMETAL,14)
                        for t in S:bar((-55,t*21,120),(55,t*21,120),6,4,DEEP)
            if detail:
                box((-829,231,1452),(324,29,25),ASH)
                for x in (-983,-695):
                    box((x,277,1330),(12,17,185),SHADOW)
                lifering((-842,263,1251))
                pipe([(-616,235,1212),(-651,253,1410),(-669,214,1467),(-697,212,1502)],8,ASH,7)
    # SATCOM fairings flank the midships platforms.
    for s in S:
        p=V(-387,302*s,1190)
        box(p,(267,231,47),ASH,8 if detail else 0)
        cylinder(p+Z*11,p+Z*193,97,PLATE,14)
        cylinder(p+Z*184,p+Z*211,108,SHADOW,14)
        if detail:
            lathe(p+Z*205,Z,[(0,105),(17,119),(49,124),(79,122),(116,112),(150,89),(177,55),(188,12)],FOAM,18)
            cylinder(p+Z*224,p+Z*245,124,RAIL,18)
            cylinder(p+Z*271,p+Z*276,124.4,ASH,18)
            cylinder(p+Z*43,p+Z*56,103,SHADOW,16)
            disk(p+Y*s*98+Z*120,Y*s,41,WHITE.uv('badge'),16,ref=X*s)
        else:sphere(p+Z*280,(124,124,116),FOAM,10,6)
        # Cluster of slender aerials behind the dome.
        q=V(-616,393*s,1198)
        box(q,(95,91,36),ASH)
        cylinder(q,q+Z*89,12,SHADOW,8)
        cylinder(q+Z*85,q+Z*515-Y*s*17,4.5,DARKER,6,r2=1.6)
        if detail:
            bar(q+Z*3,q+Y*s*78-Z*116,9,9,RAIL)
            cylinder(q-X*57,q-X*49+Z*372,3,CABLE,5,r2=1.65)
def mast(detail):
    # The array tower is distinct from the turning surface-search antenna.
    body=form([(-213,349,247,1200,102),(-180,334,218,1563,106),(-121,276,160,1912,73),
               (-82,223,122,2113,62),(-53,184,102,2207,45)],PLATE,SHADOW)
    for i,h in enumerate((1589,1921,2118)):
        c=V(68,0,h)
        r=(243,183,138)[i]
        form([(69-r-24,69+r+24,r,h-8,.44*r),(69-r-24,69+r+24,r,h+8,.44*r)],ASH,DECK)
        if detail:
            for x in (-1,1):
                for y in (-1,1):
                    p=c+V((r+19)*x,47*y,0)
                    cylinder(p,p+Z*42,13,DARKER,7)
                    cylinder(p+Z*37,p+Z*58,11,FOAM,7)
    # Planar arrays follow the actual taper at all four faces.
    for j in (0,2,4,6):
        a,b=body[1][j],body[1][(j+1)%8]
        d,c=body[2][j],body[2][(j+1)%8]
        n=(b-a).cross(d-a).unit()
        if n.dot(a-V(68,0,a.z))<0:n=-n
        ll=mix(a,d,.145)+n*7;lr=mix(b,c,.145)+n*7
        ul=mix(a,d,.89)+n*7;ur=mix(b,c,.89)+n*7
        quad(ll,lr,ur,ul,WHITE.uv('scan')*.87,n)
        for x,y in run([ll,lr,ur,ul]):
            bar(x,y,10,15,SHADOW,up=n)
        if detail:
            for x,y in ((ll,lr),(ul,ur)):
                bar(x+n*4,y+n*4,7,10,FRESH,up=n)
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            for h,w in ((1600,526),(1932,421),(2115,305)):
                bar((72,69,h),(72,w,h),31,27,RAIL)
                bar((72,80,h-181),(72,w-36,h-5),13,14,SHADOW)
                cylinder((72,w-6,h),(72,w-6,h+45),13,ASH,9)
                cylinder((72,w-6,h+38),(72,w-6,h+53),11,NAV_R if s>0 else NAV_L,8)
                if detail:
                    bar((72,92,h-176),(72,w*.6,h),11,12,ASH)
                    bar((-49,153,h-61),(69,w*.86,h),9,10,RAIL)
                    cylinder((72,w-39,h),(72,w-39,h+194),2.6,SHADOW,6,r2=1.5)
                    cylinder((72,w-58,h),(72,w-58,h+135),2.4,CABLE,6,r2=1.4)
                    cylinder((72,w-112,h),(72,w-112,h+64),24,FOAM,10)
            # Broadband link housings on the lower antenna cross member.
            p=V(75,347,1636)
            cylinder(p-Z*39,p+Z*51,31,SHADOW,10)
            cylinder(p+Z*50,p+Z*137,45,FOAM,11)
            cylinder(p+Z*61,p+Z*74,47,ASH,11)
            if detail:
                for z in (1367,1488,2017):
                    y=222 if z<1600 else 149
                    box((69,y,z),(116,40,88),ASH,7)
                    label((69,y+21,z),X*101,Z*74,'shutter')
                # Downleads and mast stays.
                for k in range(3):
                    pipe([(73,462-k*18,1582),(73,257-k*8,1556),(69,224-k*5,1466),
                          (69,229-k*5,1330),(64,240-k*5,1211)],2.3,CABLE,5)
                cylinder((72,489,1581),(-691,323,1136),1.2,DARKER,4)
                cylinder((72,475,1581),(1272,354,1467),1.2,DARKER,4)
                cylinder((72,406,1921),(72,502,1605),1.2,DARKER,4)
                cylinder((72,290,2100),(72,403,1933),1.2,DARKER,4)
    form([(-70,202,115,2201,52),(-55,185,101,2270,43)],RAIL,SHADOW)
    cylinder((68,0,2262),(68,0,2303),67,SHADOW,14)
    cylinder((68,0,2298),(68,0,2337),44,ASH,12)
    if detail:
        for i in range(17):
            z=1618+i*29;x=-167+(z-1560)*.179
            bar((x-38,-54,z),(x-38,54,z),5,6,ASH)
        for s in S:bar((-207,s*54,1608),(-115,s*54,2119),6,6,RAIL)
    # Aft-raked jackstaff carrying a folded signal ensign.
    p=V(-1184,0,1031)
    q=V(-1475,0,1802)
    cylinder(p,q,7.5,SHADOW,7,r2=3.4)
    if detail:
        cylinder((-1130,241,1088),q-Z*93,1.7,DARKER,5)
        cylinder((-1130,-241,1088),q-Z*93,1.7,DARKER,5)
    pts=[]
    n=13 if detail else 5
    for j in range(n+1):
        a=j/n
        p=V(-1466-a*270,22*sin(a*8)+8*sin(a*17),1787-38*a+7*sin(a*11))
        pts.append([p+V(31,13*sin(a*13),-148+13*sin(a*12)),p])
    for j in range(n):
        a,b=pts[j];c,d=pts[j+1]
        normal=(b-a).cross(a-c).unit()
        uv=((j/n,1),((j+1)/n,1),((j+1)/n,0),(j/n,0))
        for s in S:quad(a,c,d,b,WHITE.uv('pennant'),normal*s,uv)
def foredeck(detail):
    # Windlasses and covered anchor leads on the narrowed foredeck.
    for s in S:
        with frame((3950,121*s,420),axes=(X,Y*s,Z)):
            box((0,0,11),(210,158,23),SHADOW,8 if detail else 0)
            box((-55,0,48),(92,119,76),ASH,7 if detail else 0)
            cylinder((21,0,20),(21,0,67),64,DARKER,12)
            cylinder((21,0,60),(21,0,92),55,ASH,12)
            cylinder((21,0,83),(21,0,116),43,DEEP,12)
            cylinder((21,0,111),(21,0,129),54,SHADOW,12)
            cylinder((21,0,126),(21,0,141),31,GUNMETAL,10)
            if detail:
                label((-55,0,86.4),Y*66,X*66,'plenum')
                for k in range(8):
                    p=V(21+39*cos(k*tau/8),39*sin(k*tau/8),129.3)
                    bolt(p,Z,2.4,STEEL,6)
                cyl=V(196,49,10)
                cylinder(cyl-Z*12,cyl+Z*19,46,DARKER,11,r2=37)
                disk(cyl+Z*20,Z,27,BLACK,10)
                # Raised alternating chain links.
                for j in range(11):
                    a=j/10
                    p=V(54+144*a,52+8*sin(a*pi),97-69*a-32*sin(a*pi))
                    torus(p,Y if j%2==0 else Z,12.4,4,GUNMETAL,9,5)
                label((0,80,11),X*117,Z*17,'outlet')
                for j in S:
                    bar((-84,j*44,10),(-46,j*44,97),7,8,RAIL)
    box((4399,0,438),(99,108,37),DARKER,5 if detail else 0)
    cylinder((4399,0,440),(4399,0,511),37,DEEP,11)
    cylinder((4399,0,506),(4399,0,521),47,ASH,11)
    cylinder((4608,0,417),(4639,0,685),5.4,RAIL,7,r2=3.2)
    cylinder((4638,0,674),(4641,0,705),10,OFF,8)
    if detail:
        for s in S:
            bar((4620,0,562),(4519,95*s,421),4.3,5,ASH)
            cylinder((4635,0,629),(4609,65*s,426),1.4,CABLE,5)
    cylinder((3050,0,419),(3050,0,436),215,SHADOW,28 if detail else 16)
    cylinder((3050,0,432),(3050,0,446),201,DEEP,27 if detail else 15)
    if detail:
        for t in range(32):
            a=t*tau/32
            bolt((3050+205*cos(a),205*sin(a),436),Z,4,STEEL,6)
def ship(detail):
    m=begin('Frigate' if detail else 'FrigateLow',93)
    for func in (hullskin,safety_rails,deck_markings,hangar,house,bridge,ventstack,mast,foredeck):
        a=len(m.i)//3
        func(detail)
        print(f'{func.__name__:20} {len(m.i)//3-a:7d}')
    save(samples=28 if detail else 17,range_cm=116.,strength=.41 if detail else .35)

def turret():
    begin('FrigateTurret')
    shell=FRESH.uv('dome')
    cylinder((0,0,20),(0,0,60),189,SHADOW,21)
    cylinder((0,0,39),(0,0,61),203,RAIL,22)
    form([(-222,210,195,49,82),(-222,210,195,85,82),(-200,202,178,150,81),
          (-196,182,168,173,68)],shell,SHADOW)
    form([(-198,87,169,168,58),(-140,52,128,271,41),(-92,34,98,302,31)],shell,FRESH)
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            # Sloping cheek panels with a channel left open for elevation.
            rows=[
                [V(-116,45,161),V(171,45,161),V(184,103,161),V(113,169,161),V(-118,169,161)],
                [V(-82,45,247),V(147,45,247),V(141,84,247),V(81,136,247),V(-89,136,247)],
                [V(-71,41,300),V(87,41,300),V(83,68,300),V(34,99,300),V(-76,99,300)]]
            skin(rows,lambda i,j: DEEP if j==0 else shell,False)
            box((31,39,223),(46,9,67),DEEP)
            cylinder((115,32,225),(115,77,225),43,SHADOW,12)
            cylinder((115,31,225),(115,51,225),34,DARKER,12)
            # Inspection covers and towing lugs.
            with frame((-52,195.5,83),X,18):
                box(O,(125,6,56),ASH,2)
                label((0,3.8,0),X*117,Z*51,'weld')
            label((49,195.7,66),X*74,Z*24,'gun')
            with frame((-73,148,219),X,22):
                box(O,(115,12,65),FRESH,4)
                label((0,6.6,0),X*103,Z*56,'shutter')
            handle((-51,77,295),(4,77,295),Z,14,2.7,STEEL,6)
            torus((-175,105,155),Y,12,3,SHADOW,10,5)
            bar((-198,104,75),(-155,104,160),9,7,RAIL)
            label((-221,74,100),Y*49,Z*52+X*13,'plenum',n=-X)
    with frame((205,0,121),Y,-7):
        box((0,0,0),(10,107,39),ASH,2)
        label((5.1,0,0),-Y*100,Z*33,'gun',n=X)
        for s in S:
            with frame((1,s*84,0)):
                box(O,(14,23,52),SHADOW,4)
                handle((7,0,-13),(7,0,13),X,12,2.7,STEEL,6)
    box((-220,0,101),(19,122,98),ASH,4)
    label((-230,0,101),Y*112,Z*91,'lock')
    for s in S:
        handle((-227,63*s,69),(-227,63*s,135),-X,9,2.4,STEEL,5)
    cylinder((-52,0,298),(-52,0,307),41,SHADOW,11)
    cylinder((-52,0,303),(-52,0,314),34,RAIL,11)
    label((-52,0,314.5),Y*35,X*35,'lock')
    for j in range(19):
        t=tau*j/19
        bolt((194*cos(t),194*sin(t),60),Z,3.5,BRIGHT,6)
    save(28,66,.42)
    begin('FrigateGun')
    # Exterior sleeve and barrel with recessed muzzle cap.
    cylinder((0,-42,0),(0,42,0),42,DARKER,14)
    lathe(O,X,[(-31,35),(22,35),(28,33),(72,28),(83,23),(179,18),
               (186,17),(193,14),(298,12,SHADOW),(302,13,ASH),(315,13),
               (321,10),(394,8),(402,10),(410,10),(415,9),(435,9)],GUNMETAL,12)
    cylinder((28,0,0),(80,0,0),31,shell*.87,12,r2=26)
    cylinder((77,0,0),(87,0,0),26,SHADOW,11)
    cylinder((172,0,0),(188,0,0),19,SHADOW,11)
    disk((435.3,0,0),X,7.3,BLACK*.32,12)
    save(20,33,.32)
    begin('FrigateRadar')
    cylinder((0,0,-38),(0,0,23),53,DEEP,11)
    cylinder((0,0,-18),(0,0,26),62,ASH,11)
    box((0,0,15),(126,128,31),SHADOW,5)
    with frame((0,0,61),Y,-7):
        box((0,0,0),(56,439,101),DARKER,10)
        label((28.4,0,0),-Y*414,Z*86,'scan')
        for s in S:
            box((-20,111*s,0),(69,82,74),ASH,5)
            label((-55,111*s,0),Y*63,Z*52,'shutter')
            box((0,s*215,0),(49,13,92),RAIL)
            for k in range(3):
                y=s*(19+k*64)
                bar((-46,y,-41),(-32,y+57*s,42),6,7,SHADOW)
        box((15,0,-49),(25,433,11),ASH)
        box((15,0,49),(25,433,11),RAIL)
    cylinder((0,0,109),(0,0,161),8,RAIL,7)
    cylinder((0,0,156),(0,0,175),12,NAV_L,8)
    save(16,54,.36)

def previews():
    from look import view
    from assemble import parts
    def setup(low=False):
        a=29;b=9
        origin=V(3050,0,420)
        pivot=origin+rot(V(115,0,225),Z,a)
        return parts([('FrigateLow' if low else 'Frigate',O),('FrigateTurret',origin,(Z,a)),
                    ('FrigateGun',pivot,tuple(rot(rot(v,Y,-b),Z,a) for v in AX)),('FrigateRadar',V(68,0,2350),(Z,-31))])
    with setup() as items:
        def see(name,eye,target,fov,size=(1260,756),direction=(.7,.76,.9),samples=2,**kw):
            view(name,items,eye,target,fov=fov,size=size,samples=samples,atlas='MotFleet',dir=direction,**kw)
        see('keeling',(8060,8470,3800),(690,0,520),47,(1520,810))
        see('stern',(-8480,-4740,3640),(-1550,0,650),45,(1280,790),(-.66,-.81,.88))
        see('flightdeck',(-4230,-170,586),(-1900,71,682),72,(1250,723),(-.72,.59,.79))
        see('navalgun',(3880,345,590),(3000,71,613),79)
        see('starboard',(1367,601,586),(-599,494,624),84,direction=(.4,.91,.56))
        see('hangar',(-2540,117,582),(-1600,-51,584),82,direction=(-.7,.7,.9),lights=[((-2220,0,827),(1.,.86,.75),142),((-1520,0,821),(.76,.87,1.),172)])
    with setup(True) as items:
        view('keelinglow',items,(8060,8470,3800),(690,0,520),47,(1220,680),2,dir=(.7,.76,.9),atlas='MotFleet')
if __name__=='__main__':
    if 'look' not in sys.argv:
        if 'parts' not in sys.argv:
            ship(False);ship(True)
        turret()
    if 'save' not in sys.argv:previews()
