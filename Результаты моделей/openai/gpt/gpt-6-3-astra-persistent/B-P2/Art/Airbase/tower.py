"""Vega control tower. A usable central ladder connects the lobby and glazed cab."""
from shared import *
FULL=True
SEA=paint('34484e',.64,.21,0,.92)
RIM=paint('43555b',.64,.29,0,.89)
SHELL=paint('a6afb1',.57,.14,0,.96,'liner')
IVORY=paint('e1ded1',.71,.04,0,.86,'stone')
SMOKE=paint('4d5250',.79,.02,0,.88,'oil')
TREAD=paint('424d53',.76,.04,0,.91,'cement')
WEAR=paint('a19d82',.57,.17,0,.97,'stone')
INSIDE=paint('babbb5',.7,.04,0,.85,'stone')
LINTEL=paint('808783',.66,.14,0,.92)
LIFT=paint('bdbeae',.62,.12,0,.91)
FUME=paint('323939',.72,.17,0,.78)
CLIP=paint('79888a',.51,.44,0,.83)
CAN=paint('535d60',.62,.18,0,.83,'liner')
SILL=paint('40484c',.68,.17,0,.89)
SEAT=paint('4e575c',.86,.02,0,.92,'aseat')
PAD=paint('2e373c',.75,.04,0,.91,'aseat')
MFD=paint('172126',.46,.17,0,.69)
SCREEN=paint('e1e9e9',.28,.07,.87,.08)
LETTER=paint('e9e3cb',.69,.01,0,.94,'cement')
STRIPE=paint('e28839',.61,.12,0,.94,'stone')
CABIN=paint('729092',.12,.51,.035,.15,'towerglass')
OFF=paint('f6e8cd',.34,.1,1.9,.13)
def b(a):return a if FULL else 0
def axes(code):
    return {'F':(Y,X,Z),'R':(Y,-X,Z),'N':(X,Y,Z),'S':(X,-Y,Z)}[code]
def plank(x0,x1,y0,y1,z0,z1,mat,edge=0,omit=()):
    box(((x0+x1)*.5,(y0+y1)*.5,(z0+z1)*.5),(x1-x0,y1-y0,z1-z0),mat,b(edge),omit=omit)
def fascia(x,y,z,w,h,m):
    panel((x,y,z),X*w,Z*h,m,Y)
def slab(p):
    p.begin('TSlab')
    box((0,0,-30),(844,882,60),STONE,omit=(3,))
    n=4 if FULL else 2
    for i in range(n):
        for j in range(n):
            x=-422+(i+.5)*844/n;y=-441+(j+.5)*882/n
            col=SLAB if abs(y)<135 else FLOOR
            panel((x,y,0),X*(844/n),Y*(882/n),col*rnd(.91,1.),Z)
    mark((403,-85),(323,-85),6,YELLOW)
    mark((403,85),(323,85),6,YELLOW)
    mark((358,-84),(358,84),11,PAINT,z=.42)
    if FULL:
        for i in (-1,1):
            mark((325,85*i),(-73,85*i),6,PAINT)
        mark((-73,-85),(-73,-224),6,YELLOW)
        for t in S:mark((-74,-141+t*84),(-317,-141+t*84),7,YELLOW)
        panel((306,0,.55),Y*147,X*52,GRATE*.71,Z)
        panel((-274,-140,.42),Y*152,X*84,GRATE*.73,Z)
        for t in S:
            panel((389,t*249,.48),Y*178,X*28,GRATE*.72,Z)
def shaft_panel(a,d,inside,outside,z,h):
    w=d-a;x=(a+d)*.5
    box((x,(inside+outside)*.5,z+h*.5),(w,36,h),STONE,omit=(-2,2))
    nx=max(1,round(w/289)) if FULL else 1
    for j in range(nx):
        u=a+(j+.5)*w/nx
        panel((u,outside,z+h*.5),X*(w/nx),Z*h,STONE*rnd(.91,1.04),Y)
        panel((u,inside,z+h*.5),-X*(w/nx),Z*h,INSIDE*rnd(.88,1.02),-Y)
def route_number(base,unit,face=1):
    # Stencilled 17 built from broad paint strips, projected onto the tower wall.
    with frame(base):
        signs=[(-.25,.25,.13,.42),(-.25,-.25,.13,.42),(-.32,.37,.09,.11),(.17,.397,.41,.13)]
        for x,z,w,h in signs:panel(V(x*unit*face,0,z*unit),X*w*unit,Z*h*unit,LETTER,Y)
        for a,b in ((-.45,-.04),(.02,.42)):
            p=V((.237+a*.33)*unit*face,0,a*unit);q=V((.237+b*.33)*unit*face,0,b*unit)
            quad(p-X*unit*.07,q-X*unit*.07,q+X*unit*.07,p+X*unit*.07,LETTER,Y)
def side_entry(q):
    # Inner side of the lobby entry.
    with frame((0,q-18,0)):
        door_frame(O,184,228,FULL)
        if FULL:
            for t in S:
                box((111*t,9,119),(12,49,236),SEA,1.6)
                handle((111*t,33,83),(111*t,33,184),Y,11,2.4,STEEL,6)
                with frame((188*t,-18,156),Z,180):warning(O,91,31,'astop')
            # Open blast door folded back alongside its frame.
            with frame((101,18,0),Z,7):
                box((86,2,111),(169,17,222),RIM,5)
                panel((86,11,111),X*151,Z*207,SHELL,Y)
                box((86,13,113),(155,11,101),TRIM,2)
                label((86,19,113),X*148,Z*92,'towerid',BANNER)
                for z in (21,198):
                    box((86,14,z),(157,7,17),SEA,1)
                    for x in (20,151):bolt((x,18,z),Y,2.1,STEEL,6)
                for z in (45,125,179):
                    cylinder((0,11,z-11),(0,11,z+11),6,STEEL,9)
                    box((7,13,z),(34,9,10),DULL,1)
                handle((156,13,68),(156,13,108),Y,7,1.9,STEEL,5)
            box((-152,37,139),(54,31,86),TRIM,2.5)
            label((-152,53,139),X*47,Z*76,'atele',BANNER)
            pipe([(-152,33,102),(-152,33,71),(-161,34,41),(-161,19,7)],3.3,DULL,6)
            # Drain cap and entry awning.
            box((0,46,289),(334,114,11),TRIM,2)
            panel((0,49,295.1),X*327,Y*98,DULL.uv('roof'),Z)
            for s in S:bar((s*134,24,239),(s*134,94,283),7,8,ASH)
            lamp((0,79,277),173,10)
            flashing=(V(-130,54,263),V(130,54,263))
            for u in flashing:
                box(u,(26,52,19),TRIM,2)
                disk(u+Y*26.6,Y,7,REDLED if u.x<0 else TEALLED,9)
        else:
            label((211,19,156),X*143,Z*96,'towerid',BANNER)
def utilities(code,inside,outside,h):
    # Recessed windows into the service levels and ventilation frames.
    if code in ('N','S'):
        u=-119 if code=='N' else 130
        box((u,outside+7,h),(291,23,106),RIM,b(3))
        panel((u,outside+19,h),X*275,Z*91,CABIN,Y)
        box((u,outside+26,h+59),(307,68,11),LINTEL,b(2))
        if FULL:
            for x in (-89,0,89):
                box((u+x,outside+22,h),(9,14,101),DULL,1)
            for z in (-33,33):box((u,outside+29,h+z),(291,8,5),FRAME)
        boxvent((169 if code=='N' else -170,outside+2,h),164,105,FULL)
    else:
        for t in S:
            boxvent((t*178,outside+3,h),195,109,FULL)
    if FULL:
        for t in S:
            box((198*t,inside-4,h),(179,21,102),RIM,2)
            label((198*t,inside-15,h),-X*164,Z*93,'avents',BANNER*.76)
def shaft(p,level,code):
    p.begin('T'+('Lower','Mid','Upper')[level]+code)
    h=level*308
    side=code in ('N','S')
    w=344 if side else 400
    outer=400 if side else 380
    inner=outer-36
    with frame(axes=axes(code)):
        segments=[(-w,w)] if level>0 or code!='F' else [(-w,-92),(92,w)]
        for a,d in segments:
            shaft_panel(a,d,inner,outer,h,308)
            m=(a+d)*.5
            width=d-a
            if level==0:
                box((m,outer+2,29),(width,13,58),SEA)
                if FULL:
                    panel((m,outer+9,27),X*width,Z*39,SEA.uv('stone'),Y)
                    box((m,inner-3,17),(width,14,34),TRIM)
                    label((m,inner-.32,113),-X*(width-.8),Z*21,'asleeve',HAZARD)
            if level==1:
                fascia(m,outer+.65,h+63,width,123,SEA.uv('stone'))
                fascia(m,outer+.83,h+121,width,24,BLAZE)
                fascia(m,outer+.52,h+146,width,19,IVORY)
            if level==2:
                fascia(m,outer+.55,h+204,width,197,IVORY)
                fascia(m,outer+.86,h+158,width,92,BLAZE)
                for v in S:
                    box((m,outer+5,h+158+47*v),(width,10,9),RIM)
        # Each wall module carries its own ring beam, corner cladding and conduit.
        box((0,outer,h+297),(w*2,22,22),LINTEL,b(1.3))
        box((0,inner,h+292),(w*2,32,31),TRIM)
        if not side:
            for s in S:
                box((s*378,outer-16,h+154),(45,64,308),SALT,b(2.4))
                box((s*364,inner-1,h+154),(49,42,308),LINTEL)
                if FULL:
                    box((s*378,outer+15,h+154),(23,11,308),ASH)
                    for z in (44,251):
                        box((s*378,outer+22,h+z),(29,7,17),RIM)
                        bolt((s*378,outer+26,h+z),Y,3,STEEL,6)
        if level==0:
            if code=='F':
                shaft_panel(-92,92,inner,outer,228,80)
                side_entry(outer)
            elif code=='R':
                boxvent((-167,outer+2,167),230,109,FULL)
                boxvent((105,outer+2,167),230,109,FULL)
                if FULL:
                    with frame((111,inner-2,146),Z,180):warning(O,155,57,'amaint')
                    with frame((251,inner-1,132),Z,180):fire_reel(O)
            elif code=='N':
                boxvent((77,outer+2,187),317,121,FULL)
                if FULL:
                    warning((-181,outer+5,186),109,39,'apower')
                    with frame((231,inner-1,128),Z,180):fire_reel(O)
            else:
                warning((19,outer+1,174),278,107,'amaint',FULL)
                if FULL:
                    with frame((-171,inner-1,144),Z,180):warning(O,177,71,'aexit')
                    with frame((174,inner-1,132),Z,180):fire_reel(O)
        if level==1:
            utilities(code,inner,outer,h+215)
            if FULL:
                if code=='F':
                    box((0,outer+8,h+64),(297,14,91),SEA,2)
                    label((0,outer+16,h+64),X*278,Z*79,'abase',BANNER)
                else:
                    width=149
                    box((0,outer+6,h+63),(width,17,89),PINE,2)
                    route_number((0,outer+15.2,h+63),72,-1 if code=='S' else 1)
        if level==2:
            if code in ('F','R'):
                box((0,outer+11,h+149),(319,21,188),RIM,b(4))
                label((0,outer+22,h+149),X*301,Z*177,'towerid',BANNER)
            else:
                for t in S:
                    box((t*145,outer+11,h+156),(143,24,121),RIM,b(3))
                    label((t*145,outer+24,h+157),X*129,Z*107,'avents',BANNER)
            if FULL:
                for t in S:
                    bar((204*t,outer+1,h+222),(204*t,outer+112,h+306),21,18,TRIM)
                    box((204*t,outer+8,h+213),(45,26,61),DULL)
                    for z in (193,233):bolt((204*t,outer+23,h+z),Y,3.8,STEEL,6)
        if FULL:
            # Full-height cable risers are aligned across the stacks.
            u=-291 if side else 302
            for t in S:
                y=outer+24 if t>0 else inner-20
                for j,dx in enumerate((0,14,31)):
                    cylinder((u+dx,y,h),(u+dx,y,h+308),4.4 if j==0 else 3.1,
                             DULL if j==0 else REDLO if j==2 else CABLE,6,cap=False)
                for z in (61,236):
                    box((u+16,y-5*t,h+z),(55,32,12),TRIM)
            if level>0:
                for s in S:
                    u=250 if code=='R' and s<0 else 91
                    bar((s*(w-27),inner-22,h+44),(s*u,inner-26,h+278),13,10,DULL,up=Y)
                spans=((-w,-211),(-71,w)) if code=='R' else ((-w,w),)
                for a,d in spans:
                    box(((a+d)*.5,inner-18,h+174),(d-a,37,17),RIM)
        if FULL and (level==0 or code in ('R','F')):
            for x in ((-154,154)if code in ('N','S')else(0,)):
                if code=='R' and x==0:x=99
                if code=='F' and level==0:continue
                lamp((x,inner-32,h+272),118,11,OFF,True)
def climb(p):
    p.begin('TLadder')
    for s in S:
        y=-141+48*s
        pipe([(-336,y,0),(-317,y,19),(-317,y,989),(-317,y,1027),(-324,y,1047),(-352,y,1053),(-375,y,1032),(-375,y,958)],4.4,HAZARD,8 if FULL else 5)
        for z in range(35,952,148 if FULL else 292):
            bar((-349,y,z),(-317,y,z),9,11,TRIM)
            if FULL:
                box((-341,y,z),(9,27,29),FRAME)
                for dy in S:bolt((-336,y+dy*9,z),X,2.6,STEEL,6)
        if FULL:
            for z in (121,441,761):
                box((-339,y+50*s,z),(19,41,95),RIM,2)
                label((-329,y+50*s,z),-Y*36,Z*87,'astripes',BANNER)
                box((-331,y+68*s,z),(13,8,101),TRIM)
                panel((-323.6,y+68*s,z),Y*7,Z*69,OFF,X)
    for k in range(32):
        z=28+30*k
        bar((-316,-189,z),(-316,-93,z),7.8,6.1,ASH)
        if FULL:
            box((-315,-141,z+2.9),(8.2,76,1.9),SILL)
            box((-310.4,-141,z),(2,89,6),HAZARD if k%4==0 else TRIM)
    if FULL:
        # Safety cage with a clear lower entrance and open top.
        for z in (289,433,577,721,865):
            path=[V(-329,-226,z),V(-250,-226,z)]
            path+=[V(-250+87*sind(a),-141-85*cosd(a),z)for a in range(18,181,18)]
            path.append(V(-329,-56,z))
            pipe(path,2.7,DULL,6)
            for y in (-226,-56):bar((-344,y,z),(-298,y,z),12,12,ASH)
        for a in range(0,181,45):
            x=-250+87*sind(a);y=-141-85*cosd(a)
            bar((x,y,289),(x,y,865),6.5,4,ASH)
        # Guard at the cab hatch. Keep the +X exit fully clear.
        for s in S:
            y=-141+s*108
            pipe([(-351,y,960),(-351,y,1053),(-337,y,1068),(-147,y,1068),(-135,y,1054),(-135,y,960)],3.6,HAZARD,7)
            bar((-346,y,1014),(-135,y,1014),4,5,FRAME)
            for x in (-351,-135):
                box((x,y,966),(14,14,12),WELD)
def generators(p):
    p.begin('TPower')
    for i in range(3):
        x=-221+98*i
        box((x,291,105),(96,92,210),RIM,b(4))
        panel((x,244.5,113),-X*87,Z*171,ASH.uv('liner'),-Y)
        label((x,244.1,148),-X*74,Z*75,'afuse',BANNER)
        label((x,243.9,51),-X*61,Z*25,'apower',BANNER)
        if not FULL:continue
        box((x,242,88),(69,7,23),FRAME,1.4)
        for j,m in enumerate((REDLED,AMBERLED,TEALLED)):
            disk((x-21+j*19,237.9,89),-Y,3.1,m,8)
        handle((x+38,244,79),(x+38,244,129),-Y,7,1.9,STEEL,6)
        for z in (39,156):
            cylinder((x-44,242,z),(x-44,242,z+14),3,STEEL,7)
        for dx in (-17,0,17):
            pipe([(x+dx,319,209),(x+dx,319,229),(x+dx,333,242),(x+dx,364,242)],4,RIM,7)

def balcony(p):
    p.begin('TDeck')
    for x0,x1,y0,y1 in ((-590,-346,-680,680),(-134,590,-680,680),(-346,-134,-680,-243),(-346,-134,-39,680)):
        plank(x0,x1,y0,y1,924,960,STONE,omit=(3,))
        nx=max(1,round((x1-x0)/195)) if FULL else 1
        ny=max(1,round((y1-y0)/189)) if FULL else 1
        for i in range(nx):
            x=mix(x0,x1,(i+.5)/nx)
            for j in range(ny):
                y=mix(y0,y1,(j+.5)/ny)
                panel((x,y,960),X*((x1-x0)/nx),Y*((y1-y0)/ny),TREAD*rnd(.91,1.08),Z)
    for t in S:
        panel((514*t,0,960.6),X*147,Y*1268,GRATE*.74,Z)
        panel((0,596*t,960.7),Y*137,X*977,GRATE*.77,Z)
        mark((-574,658*t),(574,658*t),7,HAZARD,960.86)
        mark((564*t,-664),(564*t,664),7,HAZARD,960.9)
        box((0,t*682,946),(1185,13,38),SEA)
        box((590*t,0,946),(14,1364,38),SEA)
        if FULL:
            for x in (-490,-246,0,237,489):
                anchor=min(331,max(-331,x))
                box((x,543*t,919),(19,261,23),RIM)
                box((anchor,401*t,832),(35,19,57),RIM)
                bar((anchor,404*t,829),(x,657*t,914),16,21,TRIM)
                for z in (813,851):
                    bolt((anchor,411*t,z),Y*t,3.8,STEEL,6)
                box((x,682*t,941),(29,21,31),TRIM)
                bolt((x,693*t,942),Y*t,3.8,STEEL,6)
            for y in (-555,-281,0,278,553):
                box((472*t,y,919),(229,18,23),RIM)
                if abs(y)<380:bar((373*t,y,849),(561*t,y,919),17,21,TRIM)
                box((590*t,y,942),(19,37,29),TRIM)
            for y in (-584,584):
                # Corner warning lights, ballast boxes and drains.
                box((598*t,y,956),(33,29,25),TRIM,2)
                cylinder((600*t,y,968),(600*t,y,981),9.2,REDLED,8)
            box((0,t*409,917),(618,39,22),TRIM)
            for x in (-182,168):lamp((x,416*t,904),144,12,OFF)
            lamp((429*t,0,906),161,12,OFF)
    for x in (-346,-134):
        box((x,-141,942),(7,211,37),RIM)
    for y in (-243,-39):
        box((-240,y,942),(214,7,37),RIM)
    if FULL:
        for t in S:
            panel((-240,-141+t*121,960.9),X*212,Y*26,WHITE.uv('alines')*.91,Z)
        panel((-117,-141,961.1),Y*202,X*27,WHITE.uv('alines')*.91,Z)
        panel((-74,-141,961.4),-Y*92,-X*29,WHITE.uv('aexit')*.91,Z)
        for x in (-91,125):
            for y in (-378,301):
                panel((x,y,960.63),X*95,Y*64,GRATE*.47,Z)
        for y in (-338,-299,-255,286):
            mark((175,y),(197,y),5,HAZARD,960.63)
def rails(p):
    p.begin('TRail')
    for code in ('F','R','N','S'):
        with frame(axes=axes(code)):
            w=582 if code in ('N','S') else 672
            y=672 if code in ('N','S') else 582
            for z in ((965,1008,1060) if FULL else (1060,)):
                bar((-w,y,z),(w,y,z),6,7,ASH)
            n=8 if FULL else 5
            for i in range(n+1):
                if code in ('N','S') and i in (0,n):continue
                x=mix(-w,w,i/n)
                bar((x,y,960),(x,y,1064),8,8,ASH)
                if FULL:
                    box((x,y,967),(17,19,14),TRIM)
                    box((x,y,1055),(11,11,15),DULL)
                    for t in S:bolt((x+t*6,y,974),Z,2,STEEL,5)
            if FULL and code in ('F','R'):
                u=-w*.375
                box((u,y+4,1014),(102,4,35),SEA)
                label((u,y+6.6,1014),X*98,Z*31,'amaint',BANNER)
def side_data(code):
    # Local +Y points out, local X runs along the wall.
    if code in ('N','S'):return 421,508,404,491,513
    return 508,421,513,404,426
def glazing(code):
    width,depth,_,_,_=side_data(code)
    if code=='R':
        return [[(-width,-width-36),(-351,-375),(-182,-196),(-14,-18),(155,155)],[(323,323),(width,width+36)]]
    n=6 if code in ('F','R')else 5
    return [[(mix(-width,width,j/n),mix(-width-36,width+36,j/n))for j in range(n+1)]]
def cabwall(p,code):
    p.begin('TCab'+code)
    w,d,half,inside,outside=side_data(code)
    with frame(axes=axes(code)):
        runs=[(-half,half)] if code!='R' else[(-half,155),(323,half)]
        for a,b1 in runs:
            x=(a+b1)*.5
            length=b1-a
            plank(a,b1,inside,outside,960,1044,SHELL,1.2)
            fascia(x,outside+.32,1002,length,74,SEA.uv('liner'))
            panel((x,inside-.41,1002),-X*length,Z*75,INSIDE,-Y)
            box((x,d,1038),(length,35,12),TRIM,b(1.7))
            if FULL:
                box((x,inside-3,969),(length,13,19),RIM)
                box((x,outside+1,993),(length,6,9),ORANGE)
                count=max(1,round(length/137))
                for i in range(count):
                    u=a+length*(i+.48)/count
                    box((u,d,1045),(29,29,7),DULL)
                    bolt((u,inside-1,1024),-Y,2.4,STEEL,6)
        if code=='R':
            # Balcony egress occupies one full bay.
            plank(154,324,inside,d+37,1198,1258,TRIM,2)
            for u in (151,327):
                box((u,d+2,1107),(8,44,292),RIM,b(1.6))
            box((239,d-21,1226),(137,7,45),SEA,b(1.7))
            label((239,d-25,1226),-X*122,Z*36,'aexit',WHITE.m(glow=.79))
            label((239,d+38,1226),X*124,Z*36,'astop',BANNER)
            if FULL:
                for t in S:
                    handle((239+91*t,d+21,998),(239+91*t,d+21,1132),Y,12,2.9,STEEL,6)
                    label((239+91*t,d-21,1088),-X*11,Z*183,'astripes',BANNER)
                lamp((239,d-51,1242),123,9)
        # Angled mullions shared by the exterior panes and the inside view.
        for group in glazing(code):
            for i,(l,h) in enumerate(group):
                at_corner=abs(l)==w
                if at_corner and code in ('N','S'):continue
                a=V(l,d,1040);c=V(h,d+36,1260)
                bar(a,c,17 if at_corner else 11,16 if at_corner else 13,TRIM,b(1.2),up=Y)
                if FULL:
                    bar(a-Y*6,c-Y*6,7,5,RIM,up=Y)
                    if at_corner:
                        box((l,d,1044),(26,26,17),SILL,2)
                        box((h,d+36,1249),(26,26,21),SILL,2)
                    for frac in (.12,.86):
                        at=mix(a,c,frac)
                        box(at,(13,14,9),DULL)
                        bolt(at-Y*7,-Y,1.8,STEEL,5)
        box((0,d+34,1250),(2*w+79,35,18),TRIM,b(1.8))
        if FULL:
            # Visor tracks and recessed solar filters above the eye line.
            box((0,d+12,1246),(2*w+43,13,17),DULL)
            for t in S:
                panel((t*w*.489,d+18,1228),X*(w*.954),Z*31,SEA,-Y)
                bar((t*w*.038,d+17,1212),(t*w*.96,d+17,1212),7,6,DARK)
            for u in range(-int(w)+62,int(w),143):
                box((u,d+51,1251),(37,14,18),SEA)
                disk((u,d+59,1251),Y,5.3,OFF,8)
def panes(p,code):
    # Exterior surfaces are strictly one-sided. The local player's camera can
    # see through all four facades, and each set of panes can break separately.
    p.begin('TPane'+code)
    w,d,_,_,_=side_data(code)
    with frame(axes=axes(code)):
        n=V(0,1,-36/214).unit()
        for row in glazing(code):
            for (a,l),(b1,r) in zip(row,row[1:]):
                lo=V(a,d,1043);hi=V(l,d+36,1258)
                q=V(b1,d,1043);t=V(r,d+36,1258)
                quad(lo,q,t,hi,TINT.m(glow=.13)*rnd(1.18,1.31),n,tone=[.79,.79,1.,1.])
                if FULL:
                    for m,k in ((.1,.118),(.87,.902)):
                        quad(mix(lo,hi,m)+n*.22,mix(q,t,m)+n*.22,mix(q,t,k)+n*.22,
                             mix(lo,hi,k)+n*.22,CABIN,n)
def roof(p):
    p.begin('TRoof')
    box((0,0,1285),(998,1162,54),SEA,omit=(3,-3))
    n=5 if FULL else 2
    for i in range(n):
        for j in range(n):
            x=mix(-499,499,(i+.5)/n);y=mix(-581,581,(j+.5)/n)
            panel((x,y,1258),X*(998/n),Y*(1162/n),SHELL*rnd(.89,1.),-Z)
            panel((x,y,1312),X*(998/n),Y*(1162/n),ROOF*rnd(.94,1.05),Z)
    for code in ('F','R','N','S'):
        with frame(axes=axes(code)):
            w,d=(499,581)if code in ('N','S')else(581,499)
            box((0,d,1265),(w*2,22,17),RIM)
            box((0,d,1310),(w*2,26,12),ASH)
            count=12 if code in ('N','S')else 14
            for j in range(count):
                x=mix(-w,w,(j+.5)/count)
                m=IVORY if j%2==0 else BLAZE
                panel((x,d+.48,1289),X*(w*2/count),Z*29,m,Y)
            if FULL:
                for t in S:
                    box((t*(w-61),d+4,1305),(28,35,36),RIM,3)
                    cylinder((t*(w-61),d+3,1320),(t*(w-61),d+3,1337),9.4,REDLED,9)
                    box((t*(w-61),d+3,1339),(18,17,5),FRAME)
                for u in (-211,0,211):
                    box((u,d-44,1258),(36,31,9),DULL)
                    panel((u,d-44,1253),X*28,Y*25,OFF,-Z)
    if FULL:
        for t in S:
            for u in (-277,277):
                lamp((u,286*t,1247),174,12,HDR)
                panel((u,133*t,1257.5),X*104,Y*75,WHITE.uv('avents'),-Z)
            bar((-418,371*t,1255),(418,371*t,1255),13,13,TRIM)
            bar((362*t,-477,1254),(362*t,477,1254),13,13,TRIM)
        # Inside fixtures and aerial cable runs.
        box((0,0,1241),(174,123,33),DULL,4)
        panel((0,0,1223.9),X*156,Y*104,WHITE.uv('avents')*.79,-Z)
        for t in S:
            pipe([(68*t,0,1231),(99*t,0,1234),(173*t,0,1251),(322*t,1,1251),
                  (388*t,12,1244),(416*t,13,1241)],4.4,CABLE,6)
            box((401*t,-332,1246),(43,38,19),TRIM,2)
            sphere((401*t,-332,1232),(13,13,13),GLASS,10,5)
def crown(p):
    p.begin('TCrown')
    # Radome and an air-conditioning pack with separate fan skins.
    with frame((-204,-68,1312)):
        cylinder(O,Z*36,106,DULL,14)
        cylinder(Z*32,Z*95,92,RIM,13)
        cylinder(Z*75,Z*98,97,ASH,14)
        if FULL:
            lathe(O,Z,[(88,76),(97,89),(128,95),(157,93),(182,84),(207,67),(223,45),(231,19),(233,3)],IVORY,21)
            cylinder(Z*132,Z*138,95.3,FRESH,21,cap=False)
            for k in range(10):
                a=tau*k/10
                v=V(cos(a),sin(a),0)
                cylinder(v*98+Z*31,v*92+Z*81,4.7,TRIM,6)
                bolt(v*101+Z*36,Z,3.5,STEEL,6)
        else:sphere((0,0,150),(95,95,85),LIFT,10,6)
    with frame((214,204,1312)):
        box((0,0,49),(282,216,99),CAN,b(6))
        box((0,0,103),(285,220,15),DULL,b(2))
        for t in S:
            with frame((0,108*t,53),axes=(X,Y*t,Z)):boxvent(O,233,54,FULL)
            q=V(69*t,0,110)
            cylinder(q,q+Z*13,57,RIM,13)
            disk(q+Z*14,Z,48,DEEP,14)
            if FULL:
                for i in range(6):
                    a=tau*i/6
                    u,v=V(cos(a),sin(a),0),V(-sin(a),cos(a),0)
                    quad(q+Z*15+u*5,q+Z*15+u*42-v*16,q+Z*15+u*41,q+Z*15+u*13+v*9,ASH,Z)
                for k in range(-3,4):
                    width=sqrt(50**2-(k*13)**2)
                    bar(q+V(13*k,-width,17),q+V(13*k,width,17),3.7,3.7,DULL)
                disk(q+Z*17.6,Z,13,FRAME,10)
    # Tall weather and communication arrays, kept asymmetrical in silhouette.
    for i,(x,y,h) in enumerate(((-358,423,341),(391,-407,429),(86,-344,224),(-276,-362,271))):
        with frame((x,y,1312)):
            box((0,0,18),(73,73,36),TRIM,b(5))
            cylinder(O,Z*78,17,ASH,9)
            cylinder(Z*58,Z*h,8,FRAME,8,r2=4.2)
            cylinder(Z*(h-5),Z*(h+17),10.2,REDLED,9)
            if i<2:
                for j in range(4):
                    z=h-157+j*37
                    bar((-63,0,z),(63,0,z),5.5,6.6,ASH)
                    for t in S:
                        cylinder((55*t,0,z),(55*t,0,z+24),4.4,FRESH,6)
                box((0,0,h-177),(32,30,39),DULL)
                if FULL:
                    for t in S:
                        cylinder((0,0,h*.66),(91*t,57,1),1.6,CABLE,5)
                        box((91*t,57,4),(24,17,11),TRIM)
                        bar((0,0,31),(42*t,0,3),6,8,ASH)
            elif FULL:
                for t in S:
                    cylinder((0,0,h-55),(0,t*64,h-55),3.6,DULL,6)
                    cylinder((0,t*64,h-68),(0,t*64,h+7),6.6,IVORY,7)
    if FULL:
        pipe([(-222,-86,1327),(-151,-133,1333),(-46,-118,1321),(9,-41,1321),
              (128,-29,1327),(141,119,1358)],6.6,DULL,7)
        for y in (-348,333):
            box((0,y,1317),(867,24,14),TRIM)
            panel((0,y,1324.5),X*852,Y*22,GRATE,Z)
        for i in range(4):
            x=-117+i*83
            box((x,-164,1323),(62,63,22),RIM,3)
            label((x,-164,1334.2),X*56,Y*53,'afuse',BANNER,n=Z)

def display(loc,w,h,key,angle=0):
    with frame(loc,Z,angle):
        box((9,0,-13),(7,7,32),MFD,b(1))
        box((7,0,-28),(24,38,5.3),FUME,b(.91))
        with frame(O,Y,11):
            box(O,(8,w,h),MFD,b(1.7))
            label((-4.23,0,1.3),Y*(w-5),Z*(h-7),key,SCREEN)
            if FULL:
                box((-2,0,-h*.5+2),(6,w-3,4),SILL,.81)
                label((-5.1,0,-h*.5+1.9),Y*(w*.72),Z*3.1,'abezel',BANNER)
                disk((-5.3,w*.43,-h*.5+2),-X,1.1,TEALLED,7)
                label((4.3,0,2),-Y*(w*.73),Z*(h*.54),'avents',BANNER*.68)
        if FULL:
            pipe([(7,8,2),(11,11,-6),(11,5,-21),(25,1,-29)],1.35,CABLE,5)
def chair(loc,angle):
    with frame(loc,Z,angle):
        cylinder((0,0,7),(0,0,46),5.5,STEEL,8)
        cylinder((0,0,8),(0,0,26),8.4,FRAME,8)
        for k in range(5 if FULL else 3):
            a=360*k/(5 if FULL else 3)
            q=V(27*cosd(a),27*sind(a),7)
            bar((0,0,11),q,6,6,RIM)
            if FULL:
                n=V(-sind(a),cosd(a),0)
                cylinder(q-Z*2.7-n*4,q-Z*2.7+n*4,4.2,BLACKMAT,7)
        box((0,0,43),(48,55,14),SEAT,b(5.1))
        with frame((-24,0,69),Y,-9):
            box(O,(13,49,61),SEAT,b(5.3))
            if FULL:
                box((-7,0,0),(6,32,49),PAD,2.4)
                box((-11,0,0),(3,21,39),FUME,.72)
                box((1,0,37),(12,32,17),PAD,4)
                for t in S:bar((1,t*9,28),(1,t*9,39),3,3,ASH)
        if FULL:
            for t in S:
                bar((-14,t*23,36),(-8,t*31,65),5.3,4.7,TRIM)
                box((2,t*31,64),(35,8,6),PAD,2.4)
        else:
            box((-20,0,98),(14,43,9),PAD)
def keyboard(c):
    with frame(c,Z,-3):
        box(O,(19,60,3.8),MFD,.89)
        for i in range(4):
            x=-6+4*i
            for j in range(12):
                if i==0 and 4<=j<=8:continue
                mc=PAD if (i+j)%3!=0 else DULL
                if i==3 and j==11:mc=REDLO
                box((x,-24+j*4.3,2.56),(3.2,3.6,1.6),mc,omit=(-3,))
        box((-6,1.7,2.56),(3.1,20,1.6),PAD)
def headphone(c):
    with frame(c,Z,-21):
        for t in S:
            cylinder((0,t*6,5),(0,t*10,5),6.2,PAD,10)
            cylinder((0,t*10,5),(0,t*13,5),5.2,SEA,10)
        pipe([(0,11,6),(0,11,15),(0,8,22),(0,0,24),(0,-8,22),(0,-11,15),(0,-11,6)],2.1,PAD,6)
        pipe([(0,12,5),(-8,14,4),(-16,9,3),(-17,5,3)],.78,CABLE,5)
        box((-17,4,3),(4,6,3),RUBBER,.75)
def radio(c):
    with frame(c,Y,19):
        box(O,(18,52,29),FRAME,2)
        label((-9.2,0,5),Y*49,Z*13,'aradio',SCREEN)
        for j in range(5):
            y=(j-2)*9.1
            cylinder((-9,y,-8),(-12,y,-8),2.6,SILL,7)
            disk((-12.2,y,-8),-X,1.57,AMBERLED if j==3 else STEEL,7)
def mug(c,spilled):
    stain=paint('483223',.18,.01)
    with frame(c,Z,-26 if spilled else 4):
        if spilled:
            ellipse((0,-7,.16),X*6,Y*8,stain,11)
            for x,y,r in ((-6,-8,1.1),(5,-9,.82),(6,-13,.49),(-3,-16,1.9),(5,-16,.54)):
                disk((x,y,.2),Z,r,stain,7)
        with frame((0,5,5) if spilled else O,X,90 if spilled else 0):
            lathe(O,Z,[(0,3.8),(1,4.6),(10,5.1),(10.4,4.7),(10,4.3),(1.2,3.9)],IVORY,12)
            handle((0,4.1,2.1),(0,4.7,8.6),Y,3.6,.89,IVORY,5)
            if not spilled:disk((0,0,9),Z,4.23,stain,12)
def station(width,idx):
    # Work surface at Z=74. Procedural terminal displays are static dressing.
    box((25,0,71),(118,width,10),RIM,b(2))
    panel((25,0,76.4),Y*(width-5),X*113,TREAD,Z)
    box((-33,0,70),(6,width,13),SILL,b(1.8))
    box((75,0,48),(17,width,62),FRAME,b(1.7))
    for t in S:
        y=(width*.5-36)*t
        box((28,y,34),(92,68,67),SEA,b(3))
        if FULL:
            if idx!=1 or t==1:
                label((-18.2,y,37),Y*55,Z*55,'afuse',BANNER)
                label((-18.3,y,13),Y*51,Z*11,'aserial',BANNER)
                for j in range(3):disk((-18.7,y+16*j-16,49),-X,2.1,TEALLED if j==1 else AMBERLED,8)
            else:
                for z in (14,35,56):
                    box((-18,y,z),(7,59,19),TRIM,1.8)
                    handle((-22,y-9,z),(-22,y+9,z),-X,3.6,1.2,STEEL,5)
            box((78,y,89),(19,69,32),MFD,2)
            label((88,y,89),-Y*58,Z*24,'avents',BANNER*.73)
    displays=[('ascop','aflights'),('aflights','ascop'),('aflights','astrip')][idx]
    for j,key in enumerate(displays):
        s=1 if j else -1
        display((48,51*s,105),83 if idx<2 else 77,51,key,-s*12)
    if FULL:
        for t in S:
            keyboard((-15,61*t,78))
            if idx==2:
                with frame((28,t*122,82),Y,-12):
                    box(O,(61,52,13),FRAME,2)
                    label((0,0,6.8),Y*49,X*54,'ascanner',BANNER)
            elif t==1:
                radio((33,124,91))
            else:
                # Clipboard and flight progress strips.
                with frame((13,-118,77.4),Z,7 if idx==0 else -6):
                    box(O,(52,40,2),ACCENT,.63)
                    label((0,0,1.2),Y*39,X*49,'astrip',WHITE*.96)
                    box((24,0,2),(4,19,3),STEEL,.84)
                cylinder((1,-138,79),(37,-135,79),1.2,CABLE,6)
        # Desk mic, push buttons and signs of an interrupted shift.
        box((6,-5,81),(31,29,8),SILL,1.3)
        label((6,-5,85.3),Y*26,X*29,'akeypad',BANNER)
        cylinder((25,-7,76),(25,-7,82),4.6,SILL,8)
        pipe([(25,-7,77),(24,-6,89),(16,-5,104),(1,-3,111),(-12,-2,111)],1.56,BLACKMAT,6)
        cylinder((-11,-2,111),(-20,-2,111),3.1,FUME,8)
        if idx==0:
            mug((-21,99,76.4),False)
            headphone((-8,124,76.7))
        if idx==1:
            mug((-15,124,76.4),True)
            with frame((-14,102,76.57),Z,-9):
                box(O,(15,9,.29),ACCENT)
                label((0,0,.24),Y*8,X*14,'abadge',BANNER)
        if idx==2:
            headphone((-16,-121,76.7))
            with frame((-16,121,76.5),Z,-4):
                for j in range(3):
                    box((0,j*1.55,j*3+1.5),(24,38,3),[RIM,PAINT,ORANGE][j],.72)
                label((0,4,9),Y*34,X*17,'amaint',BANNER)
        for t in S:
            q=V(-12,t*21.6,80)
            box(q,(29,13,6),MFD,.93)
            sphere(q+Z*3,(5.2,5.2,4.8),REDLO if t<0 else STEEL,9,5)
        for s in S:pipe([(52,s*92,73),(53,s*91,55),(59,s*86,28),(66,s*78,14)],1.75,CABLE,5)
    chair(((-54,-52,-34)[idx],-26 if idx==0 else 28,0),(-11,24,-8)[idx])
def consoles(p):
    p.begin('TConsole')
    for s in S:
        with frame((306,151*s,960)):station(299,0 if s<0 else 1)
    with frame((-18,397,960),Z,90):station(345,2)
def make(detail):
    global FULL
    FULL=detail
    p=Assembly('Tower',detail)
    slab(p)
    for k in range(3):
        for code in ('F','R','N','S'):shaft(p,k,code)
    climb(p);generators(p);balcony(p);rails(p)
    for code in ('F','R','N','S'):cabwall(p,code);panes(p,code)
    roof(p);crown(p);consoles(p)
    p.save()
def preview():
    see('tower','Tower',(2360,2152,1614),(0,0,817),47,dim=(1143,1034),dir=(.71,.86,.75))
    see('towerlow','Tower',(2360,2152,1614),(0,0,817),47,dim=(965,850),dir=(.71,.86,.75),detail=False)
    see('towerrear','Tower',(-1812,-2115,1750),(0,0,865),49,dim=(1075,921),dir=(-.66,-.81,.71))
    see('cab','Tower',(-303,217,1121),(377,-79,1071),88,dir=(.83,-.47,.73))
    see('control','Tower',(38,-152,1124),(353,-127,1057),73,dir=(.85,.56,.81))
    see('hatch','Tower',(87,-25,1119),(-310,-125,1010),82,dir=(.41,-.73,.9))
    see('lobby','Tower',(291,-11,164),(-231,-16,151),78)
    see('entry','Tower',(926,-195,170),(261,2,172),78,dir=(.79,-.56,.84))
    see('climb','Tower',(-185,-133,181),(-312,-141,649),88)
    see('observation','Tower',(-508,-544,1126),(-388,244,1081),83,dir=(-.92,-.59,.78))
    see('towerbreach','Tower',(952,-42,1103),(211,43,1082),87,skip=('AeroTPaneF',),dir=(.73,.56,.72))
if __name__=='__main__':
    if 'look' not in sys.argv:make(False);make(True)
    if 'save' not in sys.argv:preview()
