"""B4 / Jackal four-wheel scout with independent roof station."""
from forge import *
from fleet import *
from instruments import screen,keypad,gauge,switches,lever,COAL,SCREEN,COVER,AMBERLED,MINTLED,REDLED,wheel as steering_wheel
from look import view
from assemble import parts
import mount,sys
BASE=V(-56,0,224)
GUN=BASE+V(24,0,29)
EYE=V(8,-46,178)
HELM=V(58,-46,145)
FULL=True
PAINT=paint('918d6e',.64,.17,0,.91)
FRESH=paint('a39b7b',.62,.16,0,.87)
PLATE=paint('a8a384',.62,.19,0,.92,'desert')
LOW=paint('776f56',.69,.13,0,.95)
LIGHT=paint('9a9879',.61,.19,0,.83)
DARKOD=paint('5e604d',.62,.15,0,.84)
EDGE=paint('464940',.58,.29,0,.88)
GREY=paint('32383a',.6,.19,0,.84)
FENDER=paint('655f4e',.68,.09,0,.91)
UNDER=paint('353932',.69,.21,0,.92)
TRIM=paint('464846',.72,.05,0,.86)
SEAT=paint('64604e',.79,.02,0,.94,'sill')
GLAZE=paint('233743',.18,.54,.04,.14,'glass')
MARK=paint('e1d6b1',.67,.08,0,.85)
TYRE_SCALE=48./63
def tyre(full=True):
    with frame(axes=(X*TYRE_SCALE,Y*TYRE_SCALE,Z*TYRE_SCALE)):
        wheel(full,True)
def lower():
    # Skid plate, cabin tub, differential housings and links.
    rows=[]
    for x,w,z,t in ((-238,69,67,118),(-204,72,48,119),(-118,71,41,123),(112,70,41,116),(201,72,51,119),(231,68,72,120)):
        rows.append([V(x,-w+7,z),V(x,w-7,z),V(x,w,z+12),V(x,w,t),V(x,-w,t),V(x,-w,z+12)])
    skin(rows,lambda i,j: None if i==2 and j==3 else UNDER,False)
    box((-5,0,57),(193,197,24),DARKOD,3.8 if FULL else 0)
    if FULL:
        for x in (-157,157):
            cylinder((x,-91,48),(x,91,48),9.2,UNDER,11)
            sphere((x,0,48),(20,21,17),DARK,11,7)
            for s in S:
                bar((x-29,45*s,39),(x+18,82*s,47),7,8,UNDER)
                bar((x+19,64*s,78),(x,85*s,46),6,7,CAST)
                cylinder((x,68*s,48),(x+5,73*s,109),7.3,MOUNT,9)
                for j in range(7):
                    cylinder((x+4,72*s,66+j*5.2),(x+4,72*s,68+j*5.2),8.6,CAST*.76,8,cap=False)
                bar((x-32,48*s,43),(x+28,49*s,43),5.5,6.6,EDGE)
        cylinder((-157,0,48),(157,0,48),5.1,CAST,8)
        pipe([(84,31,45),(63,48,37),(-95,48,37),(-142,41,45),(-199,44,55),(-217,74,60),(-220,101,58)],4.49,DARKRAIL,8)
        cylinder((-61,48,37),(-124,48,37),7.8,EDGE,10)
    # Thick field fenders formed from a polygonal half-arch.
    for s in S:
        for x in (-157,157):
            knots=[(-58,45),(-58,78),(-37,104),(36,104),(57,82),(57,49)]
            for j,((u,z),(v,zz)) in enumerate(zip(knots,knots[1:])):
                a=V(x+u,90*s,z);b=V(x+v,90*s,zz)
                bar(a,b,7.8,44,LOW,1.3 if FULL else 0,up=Y)
                if z>=65 and zz>=65:
                    quad(a+Y*12*s,b+Y*12*s,V(b.x,102*s,122),V(a.x,102*s,122),PLATE,Y*s)
                if FULL:
                    bar(a+Y*21*s,b+Y*21*s,7.9,5.6,FENDER,.96,up=Y)
                    stamp((a+b)*.5+Y*24*s,Y*s,1.41,STEEL*.77,6)
            if FULL:
                box((x-59,91*s,37),(5,42,45),RUBBER,1.14)
                for yy in (-12,0,12):box((x-62,91*s+yy,37),(1.6,2.4,39),TIRE,omit=(1,))
                box((x-62,91*s,52),(3,43,6),EDGE)
                for yy in S:bolt((x-63.7,91*s+yy*14,52),-X,1.32,STEEL)
        box((1,99*s,53),(185,14,23),LOW,2 if FULL else 0)
        if FULL:
            pipe([(-96,94*s,51),(-82,111*s,39),(-71,113*s,36),(74,113*s,36),(87,109*s,41),(94,94*s,53)],3.7,EDGE,8)
            box((0,105*s,37),(153,19,4.1),UNDER,.83)
            panel((0,105*s,39.16),X*151,Y*17,CAST.uv('ramp'),Z)
            for xx in (-75,0,75):bar((xx,87*s,58),(xx,106*s,38),5.5,6,UNDER)
            for x in range(-85,90,25):bolt((x,106*s,53),s*Y,1.52,CAST)
DARKRAIL=paint('555750',.51,.49)
def nose():
    rows=[]
    for x,w,z,t in ((82,103,103,147),(107,102,105,143),(164,102,107,135),(205,101,105,129),(227,98,93,125)):
        rows.append([(x,-w,z),(x,w,z),(x,w,t-7),(x,w-13,t),(x,-w+13,t),(x,-w,t-7)])
    skin(rows,lambda i,j:PLATE if j==3 else PAINT,False)
    box((218,0,96),(26,202,56),PAINT,4.3 if FULL else 0)
    box((231,0,100),(9,109,48),EDGE,2.2 if FULL else 0)
    panel((235.8,0,100),-Y*104,Z*41,BLACK.uv('perforate'),X)
    for y in range(-48,49,12):box((237,y,100),(7,4.2,42),DARKOD,1.1 if FULL else 0)
    box((232,0,68),(25,219,23),EDGE,2.7 if FULL else 0)
    for s in S:
        box((230,76*s,101),(9,45,36),DARKOD,1.58 if FULL else 0)
        if FULL:
            panel((234.7,76*s,101),Y*42,Z*34,EDGE.uv('armor'),X)
            round_light((236,69*s,102),X,11.8,LAMP,EDGE,14)
            round_light((236,88*s,107),X,5.6,FOG,UNDER,10)
            round_light((236,88*s,93),X,5.6,GLASS,UNDER,10)
            for z in (96,108):
                bar((244,53*s,z),(244,99*s,z),2,2,DARK)
            for y in (58,81,98):bar((244,y*s,87),(244,y*s,117),1.9,2.4,EDGE)
        else:
            cylinder((235,69*s,102),(237,69*s,102),11,LAMP,9)
            box((237,89*s,103),(3,8,14),FOG)
        handle((238,52*s,65),(238,91*s,65),X,8.7,2.46,EDGE,7 if FULL else 4)
    if not FULL:return
    # Hood seams, two air scoops, tow shackles and a blackout driving light.
    with frame((153,0,137),Y,8.5):
        box((0,0,0),(126,124,5),PAINT,1.54)
        panel((0,0,2.67),-Y*118,-X*123,PLATE,Z)
        for s in S:
            box((0,54*s,3.8),(121,3.1,2.8),LIGHT,.64)
            for x in (-38,47):
                box((x,66*s,-1.7),(19,7,7),EDGE,.71)
                handle((x-6,67*s,1),(x+6,67*s,1),Z,3.9,.95,CAST)
        box((-25,0,5),(54,81,7),DARKOD,1.97)
        grille((-23,0,8.66),Y*75,-X*45,Z,EDGE,9,1.7)
        for y in (-27,27):box((-23,y,11),(45,2.8,3),DARKOD)
        label((26,-14,2.71),-Y*48,-X*22,'carplate',WHITE*.8)
        disk((29,27,2.9),Z,12.37,WHITE.uv('bridge')*.84,18,ref=-Y)
    pipe([(239,-102,72),(252,-99,85),(252,-98,118),(247,-92,128),(247,-57,129),(247,-46,140),(247,46,140),(247,57,129),(247,92,128),(252,98,118),(252,99,85),(239,102,72)],3.28,DARKRAIL,8)
    for s in S:
        bar((244,52*s,66),(246,52*s,136),6,7,EDGE,1.17)
        bar((248,91*s,84),(243,59*s,84),4,4,EDGE,.78)
        p=V(244,66*s,64)
        box(p,(14,14,19),CAST,2.1)
        tie(p+X*11,Y,RED*.79,6,2.05)
        cylinder(p-Y*10,p+Y*10,3.61,STEEL,8)
        p=V(112,88*s,142)
        box(p,(19,16,9),LOW,1.6)
        round_light(p+X*9,X,4.9,FOG,EDGE,10)
        label((172,102*s,117),X*46*s,Z*14,'roadid',WHITE*.78)
    box((245,0,68),(16,69,27),CAST,3.3)
    box((254,0,68),(6,58,18),BLACK,1.4)
    for z in (-6,6):cylinder((258,-25,68+z),(258,25,68+z),2.95,STEEL,10)
    for y in S:cylinder((260,y*24,62),(260,y*24,75),3.12,RAIL,10)
    pipe([(252,0,68),(262,0,68),(262,-33,64),(254,-41,63)],1.27,STEEL,7)
    box((239,0,115),(6,26,13),EDGE,1.2)
    label((242.1,0,115),-Y*19,Z*11,'flag',WHITE*.94)
RAIL=paint('92968e',.37,.64)
def rear():
    box((-160,0,113),(116,204,23),PAINT,3.3 if FULL else 0)
    box((-219,0,100),(22,203,74),DARKOD,2.4 if FULL else 0)
    box((-229,0,64),(24,221,22),EDGE,2.9 if FULL else 0)
    for s in S:
        box((-176,98*s,135),(103,10,39),PLATE,2.1 if FULL else 0)
        box((-221,s*84,103),(27,37,35),DARKOD,1.5 if FULL else 0)
        if FULL:
            for z,m in ((115,FOG),(102,STOP),(89,LAMP)):
                box((-236,84*s,z),(7,29,9.87),EDGE,.91)
                panel((-239.8,84*s,z),Y*25,Z*7.8,m,-X)
            for y in (74,92):handle((-235,s*y,81),(-235,s*y,122),-X,8.3,1.22,MOUNT)
            for x in (-206,-143):bolt((x,103.3*s,143),Y*s,1.8,DARKRAIL)
            handle((-211,103*s,135),(-188,103*s,135),Y*s,5.7,1.42,CAST)
            bar((-217,97*s,154),(-145,97*s,154),7,6,LOW,.78)
            bolt((-241,89*s,68),-X,3.7,STEEL)
            tie((-238,76*s,52),Y,CAST,6.2,1.78)
        else:box((-236,84*s,107),(6,31,14),STOP)
    panel((-230.2,0,104),Y*144,Z*56,PLATE,-X)
    box((-231,23,124),(14,76,41),DARKOD,2.14 if FULL else 0)
    # Spare wheel carried on the rear armour swing arm.
    with frame((-242,22,126),Z,90):
        with frame(axes=(X*.69,Y*.62,Z*.69)):wheel(FULL,True)
    if not FULL:return
    for z in (91,128):
        bar((-234,66,z),(-240,-8,129),7,6,CAST,1.16)
    cylinder((-258,22,126),(-263,22,126),14,PAINT,14)
    bolt((-263,22,126),-X,4.17,STEEL)
    box((-234,-48,98),(6,51,16),EDGE,1.11)
    label((-237.3,-48,98),Y*47,Z*12,'roadid',WHITE*.95)
    # Auxiliary cans, restrained tools and the open-bed cargo carrier.
    for x,y in ((-219,-54),(-190,-54)):
        box((x,y,139),(21,34,52),OD,2.3)
        for s in S:
            bar((x-11,y+s*14,119),(x-11,y-s*14,159),2.21,2.27,OLIVE,up=X)
        handle((x,y-8,164),(x,y+8,164),Z,6.1,1.73,CAST)
        cylinder((x,y+11,164),(x,y+11,169),4.4,BLACK,10)
    box((-204,-73,142),(51,3.9,8),EDGE)
    box((-231,-54,142),(3.9,39,8),EDGE)
    label((-233,-54,142),Y*26,Z*6.3,'initial',WHITE*.8)
    for s in S:
        box((-201,77*s,159),(16,16,21),DARKOD,1.8)
        antenna((-201,77*s,169),131 if s>0 else 109,-9.6,OD)
        with frame((-168,87*s,175),Z,0 if s>0 else 180):
            bundle(O,(45,25,37),BAG2 if s>0 else BAG,False)
    box((-173,22,148),(48,86,42),OD,2.6)
    box((-173,22,170),(50,87,7),OLIVE,1.3)
    for y in (-8,49):
        bar((-198,y,143),(-198,y,177),5,2,WEB,up=X)
        box((-173,y,174),(52,5,2),WEB)
    bundle((-178,18,187),(44,76,24),BAG,True)
def cabin():
    # Door hinges and cross-member structure support a low armoured roof.
    box((-15,0,75),(215,198,19),PLATE,3 if FULL else 0)
    box((-29,0,211),(207,194,12),PAINT,3 if FULL else 0)
    box((-28,0,217),(197,184,6),LIGHT,1.93 if FULL else 0)
    panel((-28,0,220.3),X*191,Y*178,PLATE,Z)
    box((-136,0,167),(12,194,92),LOW,1.64 if FULL else 0)
    panel((-142.17,0,173),Y*152,Z*54,GLAZE,-X)
    box((96,0,147),(23,196,13),LOW,1.36 if FULL else 0)
    for s in S:
        # A pillar and rearward sections. Local seal follows the windscreen rake.
        a=V(103,95*s,145);b=V(71,90*s,209)
        bar(a,b,12,11,PAINT,1.36 if FULL else 0,up=Y)
        box((-132,94*s,170),(12,13,87),LOW,1.19 if FULL else 0)
        box((-14,95*s,172),(14,12,76),PAINT,1.17 if FULL else 0)
        panel((98,47*s,143),X*22,Y*82,LOW,Z)
        zfront=146
        frontA=V(99,95*s,146);frontB=V(70,90*s,207)
        frontC=V(-8,90*s,207);frontD=V(-8,97*s,146)
        backA=V(-21,97*s,146);backB=V(-21,90*s,207)
        backC=V(-127,90*s,207);backD=V(-127,97*s,146)
        for pts in ((frontA,frontB,frontC,frontD),(backA,backB,backC,backD)):
            face(pts,GLAZE,Y*s,((1,1),(1,0),(0,0),(0,1)))
            for p,q in run(pts):
                bar(p,q,7.1,8.2,LOW,1.1 if FULL else 0,up=Y)
                if FULL:
                    bar(p-Y*s*2.7,q-Y*s*2.7,8.3,3.8,TRIM,.65,up=Y)
        for x in (-73,42):
            if x<0:
                outline=[(-127,111),(-117,111),(-97,84),(-95,69),(-19,69),(-19,145),(-127,145)]
                # Concave lower rear corner is cut back for the wheel arch.
                for corner in [[(-127,111),(-93,111),(-93,145),(-127,145)],
                               [(-117,111),(-97,84),(-95,69),(-93,69),(-93,111)],
                               [(-93,69),(-19,69),(-19,145),(-93,145)]]:
                    prism([(xx,s*95,zz) for xx,zz in corner],s*Y*10,PAINT)
                if FULL:
                    pts=[(-121,115),(-93,91),(-89,76),(-26,76),(-26,138),(-121,138)]
                    for a,b in run(pts):
                        bar((a[0],s*105.9,a[1]),(b[0],s*105.9,b[1]),2.2,2.3,FRESH,.31,up=Y)
                    panel((-60,s*105.27,106),X*64*s,Z*58,PLATE,Y*s)
            else:
                box((x,s*100,107),(108,10,77),PLATE,2.67 if FULL else 0)
                if FULL:panel((x,s*105.27,107),X*94*s,Z*63,PLATE,Y*s)
            if FULL:
                for y0 in (77,135):
                    short=x<0 and y0==77
                    box((x+(15 if short else 0),106*s,y0),(64 if short else 94,3.3,5.7),FRESH,1.12)
                for k in (-1,1):
                    box((x+41,106.3*s,106+k*22),(14,6,12),LOW,1.12)
                    cylinder((x+46,109*s,101+k*22),(x+46,109*s,111+k*22),1.75,STEEL*.84,8)
                    for z in (83,131):bolt((x+k*(13 if x<0 and k<0 and z==83 else 40),106*s,z),Y*s,1.42,DARKRAIL)
                box((x-29,107*s,128),(20,4.1,9),TRIM,.94)
                handle((x-37,108*s,127),(x-21,108*s,127),Y*s,4.7,1.54,EDGE,7)
                label(((x+11 if x<0 else x),105.49*s,104),X*s*(43 if x<0 else 32),Z*(24 if x<0 else 33),'carplate' if x<0 else 'jeepflag',WHITE*.9)
        if FULL:
            # Side-view mirror brackets and antenna fairings.
            pipe([(73,96*s,144),(78,119*s,146),(81,125*s,154),(79,125*s,185)],2.26,EDGE,8)
            with frame((76,124*s,175),Z,-s*18):
                box(O,(9,20,33),DARKOD,2.61)
                label((-4.6,0,0),Y*16,Z*29,'glass',GLAZE*1.52)
                box((-4.83,0,-6),(.62,17,1.1),BLACK)
            for x in (-105,34):
                handle((x-14,84*s,219),(x+14,84*s,219),Z,5.12,1.29,EDGE)
            bar((-132,98*s,204),(71,97*s,204),5.77,5.71,LOW,.85)
            cylinder((-118,104*s,151),(-118,100*s,195),2.26,CAST,8)
            box((-146,79*s,208),(19,23,15),DARKOD,1.22)
            round_light((-156,79*s,208),-X,5.6,STOP,DARKRAIL,9)
            for x in (-19,-119):tie((x,92*s,221),Y,DARKRAIL,4.32,1.12)
        # Two-piece angled windscreen with a dead centre divider.
        quad((101,s*1,147),(101,s*95,147),(71,s*90,208),(71,s*1,208),GLAZE,V(61,0,30).unit())
        if FULL:
            a=V(102,7*s,148);b=V(101,83*s,151)
            bar(a,b,6.3,5.1,DARKOD,.94)
            cylinder((102,12*s,150),(105,12*s,154),2.71,EDGE,8)
            pipe([(106,13*s,154),(103,27*s,158),(100,64*s,161)],1.31,DARK,6)
            bar((101,28*s,161),(99,83*s,162),2.42,2.38,RUBBER,.42)
    bar((101,0,147),(71,0,208),6.2,5.2,LOW,.73 if FULL else 0)
    box((72,0,207),(11,186,8),PAINT,1 if FULL else 0)
    cylinder((-56,0,219),(-56,0,225),49,EDGE,23 if FULL else 13)
    if FULL:
        ring((-56,0,225),Z,47,37,5,OLIVE,25)
        for i in range(14):bolt((-56+43*cos(i*tau/14),43*sin(i*tau/14),227.64),Z,1.74,CAST)
        for y in (-75,75):
            bar((-117,y,223),(49,y,223),4,5,OLIVE,.9)
        # Armored LED work bar.
        box((58,0,221),(19,127,11),EDGE,1.45)
        for i in range(-7,8):
            box((68,i*8,221),(3,7.5,7.2),DARK,.56)
            panel((69.6,i*8,221),-Y*6.01,Z*6.31,LAMP,X)
        # Snorkel on passenger side.
        pipe([(151,88,135),(145,92,151),(114,98,152),(100,101,162),(76,100,213),(65,99,225)],5.24,GREY,9)
        cylinder((65,99,216),(65,99,233),8.43,EDGE,11)
        box((65,99,234),(24,17,6),TRIM,1.31)
def pit():
    # Sloped instrument panel, driver's sight line and vehicle wiring.
    box((0,0,81),(206,185,9),COAL,1.27)
    for y in (-51,51):panel((35,y,85.6),X*103,Y*79,GREY.uv('ramp'),Z)
    box((95,0,134),(16,183,35),TRIM,1.9)
    box((99,0,150),(20,183,6),COVER,1.2)
    box((95,0,109),(16,170,49),COAL,1.4)
    box((81,0,111),(12,161,39),TRIM,1.2)
    panel((74.8,-44,115),Y*59,Z*19,COAL.uv('vent'),-X)
    box((-77,0,155),(21,171,94),TRIM,1.61)
    for y in (-59,-33):
        bar((72,y,114),(70,y,94),4.4,3.8,TRIM,.65)
        bar((70,y,94),(65,y,97),4.4,3.71,GREY,.43)
        with frame((65,y,97),Y,21):
            w=12 if y<-50 else 8.6
            box(O,(3.59,w,12.6),BUTTON,1.1)
            box((-1.74,0,0),(1.1,w-.7,11.9),RUBBER,.43)
            for j in range(6):box((-2.31,0,(j-2.5)*1.78),(.66,w-1.6,.91),GREY,.16)
            for j in S:bolt((-2.37,j*(w*.5-1.7),0),-X,.39,DARK,6)
    box((67,0,205),(12,187,6),TRIM,1.2)
    bar((98,0,148),(67,0,206),6.4,5.4,TRIM,.73)
    for s in S:
        bar((99,s*92,148),(67,s*87,206),8.6,9.1,TRIM,1.1,up=Y)
        box((0,90*s,142),(172,13,21),TRIM,2.26)
        bar((-2,86*s,151),(84,86*s,151),7,3.2,COVER,.74)
        handle((13,s*84,147),(49,s*84,147),-Y*s,8.3,1.89,DARK)
        for x in (11,29):
            box((x,83*s,152),(16,5,7),GREY,.67)
            box((x,83*s,155.7),(7,3.17,1.23),BUTTON,.34)
        box((-13,s*90,174),(17,12,68),COVER,1.53)
        box((-31,46*s,149),(16,47,99),SEAT,4.1)
        box((-2,46*s,99),(63,52,19),SEAT,4.3)
        box((31,90*s,116),(122,14,52),COAL,2.1)
        box((-26,46*s,192),(16,38,27),SEAT,4.2)
        box((13,46*s,202),(48,12,9),COVER,.98)
        handle((7,74*s,201),(41,74*s,201),-Z,7,1.32,COAL)
        p=V(85,s*85,174)
        with frame(p,Y,-25):
            handle((0,0,-16),(0,0,16),-X,7.2,1.78,COAL,7)
        a=V(76,s*72,157)
        box(a,(12,18,9),PANEL,1.7)
        label(a-X*6.11,Y*14,Z*7,'vent',PLATE*.76)
        box((57,s*36,204),(16,67,5),COVER,.71)
        box((56,s*36,201.28),(9.9,54,.96),GREY,.39)
        for dy in (-23,23):
            cylinder((56,s*36+dy,201.51),(56,s*36+dy,200.3),.87,STEEL,8)
            stamp((56,s*36+dy,200.21),-Z,.48,DARK,6)
        if s>0:
            label((56,s*36,200.76),Y*21,-X*7,'warning',WHITE*.74,n=-Z)
        else:
            label((56,s*36,200.76),Y*29,-X*7,'serial',MARK,n=-Z)
    # Instrument binnacle has a rubberized lip that catches low side light.
    with frame((84,-46,145),Y,16):
        box((3,0,-1),(15,59,25),PANEL,2.21)
        box((-3,0,10),(17,61,5),COVER,1.7)
        gauge((-5.1,-13,0),8.48,'speed',0,.76)
        gauge((-5.1,5,0),7.45,'rpms',0,.72)
        keypad((-5.7,20,.17),12.8,15.4,'cluster',0,.82)
        for i in (-1,0,1):
            box((-6.18,20+i*3.5,8),(.61,1.65,.91),MINTLED if i!=0 else AMBERLED)
        for y in (-26,27):
            bolt((-5,y,-7),-X,.56,STEEL)
    cylinder((85,-46,133),HELM,5.3,GREY,12,r2=3.7)
    cylinder((69,-46,140),HELM,4.1,COAL,12)
    for s in S:
        p=HELM+V(6,4*s,-1.8)
        bar(p,p+V(-.4,s*21,4.1),1.74,1.63,TRIM,.34)
        cylinder(p+Y*s*14+Z*3,p+Y*s*22+Z*4.3,1.68,GREY,8)
        cylinder(p+Y*s*19+Z*3.96,p+Y*s*21+Z*4.2,1.78,STEEL,8)
    # Navigation display and central switch console.
    with frame((76,1,147),Z,-12):
        box((7,0,0),(17,34,32),COVER,2.11)
        screen((-6,0,0),26,26,'roadnav',13,1.38)
        keypad((-11,0,-17),31,8.5,'drive',11,.62)
        keypad((-10.5,0,-25),29,6.2,'radio',9,1.19)
        for v in S:
            for y in S:bolt((-1.87,v*14.6,y*11.31),-X,.68,STEEL)
    with frame((78,29,143),Z,-7):
        box((5,0,0),(13,19,26),TRIM,1.24)
        keypad((-3.9,0,0),13,23,'bank',8,.81)
    box((84,59,143),(15,37,24),COVER,1.6)
    label((76.36,59,142),Y*29,Z*11,'tag',WHITE*.87)
    handle((77,41,150),(77,74,150),-X,6.4,1.53,COAL)
    box((33,0,112),(74,28,46),TRIM,2.74)
    label((27,0,135.2),Y*18,X*23,'shift',WHITE*.88,n=Z)
    lever((39,6,134),15,-14,True)
    lever((46,-6,133),12,2)
    # Thermal mirror, radio handset and lanyard.
    box((61,0,192),(6,29,11),COAL,.79)
    bar((61,0,195),(68,0,205),3,3,TRIM,.41)
    box((57.94,0,192),(.79,26.8,9.37),TRIM,.37)
    label((57.49,0,192),Y*25.8,Z*8.48,'glass',paint('adc1c9',.15,.42,.09,.13))
    for y in (-13.6,13.6):bolt((57.87,y,192),-X,.51,STEEL,6)
    box((58.73,0,186.34),(2.24,10.36,1.81),COAL,.41)
    for j in range(3):
        box((57.61,2.8*(j-1),186.4),(.31,2.29,.9),GREY,.11)
        panel((57.41,2.8*(j-1),186.4),Y*1.18,Z*.19,MARK if j!=1 else MINTLED,-X)
    box((72,-77,137),(11,11,23),GREY,1.24)
    label((66.4,-77,137),Y*9,Z*19,'status',SCREEN.m(glow=.76))
    pipe([(68,-77,127),(61,-77,119),(58,-77,104),(64,-77,101),(70,-73,107)],1.13,CABLE,6)
    switches((55,-46,199),31,6.8,'breaker',-7)
    # Windshield retainers and protective rubber channel.
    for y in (-83,-14,14,83):
        box((77,y,158.2),(9.8,5.6,4.2),TRIM,.69)
        bolt((74,y,160.4),Z,1.12,STEEL)
    for y in (-57,57):
        bar((73,y-29,204),(73,y+29,204),3.7,3.8,TRIM,.81)
        box((65,y,201),(3.1,18,5),GREY,.67)
        for i in (-6,6):bolt((63.4,y+i,201),-X,.72,STEEL)
        pipe([(96,y-29,151),(95,y,150),(95,y+29,151)],1.26,RUBBER,7)
    for s in S:
        for i in range(5):
            p=mix(V(99,92*s,148),V(67,87*s,206),.12+.19*i)
            box(p-X*2,(5.4,6.1,3.6),TRIM,.71)
            bolt(p-X*4.8,-X,.84,STEEL)
        pipe([(91,89*s,151),(76,87*s,185),(65,86*s,202)],1.2,RUBBER,8)
    # Tethered panel radio, pass card and a coiled lead at the sill.
    with frame((74,-76,129),Y,8):
        pipe([(-3,-2,0),(-8,-2,-2),(-10,1,-7)]+[
            V(-10+1.52*cos(tau*i/5),1+1.52*sin(tau*i/5),-7-i*.185)for i in range(1,54)]+[
            V(-8,2,-18),V(-4,3,-19),V(0,5,-18)],.52,RUBBER,5)
    box((83,24,156),(8,17,5),GREY,.79)
    label((78.8,24,156),Y*14,Z*3.2,'roadid',WHITE*.93)
    for s in S:
        p=V(75,77*s,149)
        cylinder(p,p+Z*5,4.78,GREY,10)
        stamp(p+Z*5.1,Z,3.64,RUBBER,10)
PANEL=paint('343b3c',.68,.13)
BUTTON=paint('4a5454',.59,.19)
def make(full):
    global FULL
    FULL=full
    m=begin('Jeep' if full else 'JeepLow',27)
    for fn in (lower,nose,rear,cabin):
        n=len(m.i);fn();print(fn.__name__,(len(m.i)-n)//3)
    if not full:
        for x in (-157,157):
            for s in S:
                with frame((x,91*s,48),Z,0 if s>0 else 180):tyre(False)
        with frame(BASE):mount.cradle(True,False)
        with frame(GUN):mount.weapon(True,False)
    save(38 if full else 23,29,.46)
    if full:
        begin('JeepWheel',71);tyre(True);save(34,17,.42)
        begin('JeepMount');mount.cradle(True);save(32,19,.43)
        begin('JeepGun');mount.weapon(True);save(32,21,.43)
        begin('JeepSteer');steering_wheel(False);save(29,13,.44)
        begin('JeepPit');pit();save(37,18,.48)
def preview():
    items=[('Jeep',O),('JeepGun',GUN),('JeepMount',BASE),('JeepSteer',HELM,(Y,24))]
    for x in (-157,157):
        for s in S:items.append(('JeepWheel',V(x,91*s,48),(Z,0 if s>0 else 180)))
    opts=dict(fov=39,size=(1120,680),samples=2,sky=(.44,.55,.69),sun=(2.51,2.23,1.93),dir=(.6,-.84,.85))
    with parts(items) as src:
        view('jeep',src,(700,-728,365),(-5,0,122),**opts)
        opts['dir']=(-.51,.72,.69)
        view('jeepback',src,(-739,568,386),(-12,0,119),**opts)
        view('jeepside',src,(-11,-962,173),(0,0,126),fov=37,size=(1104,616),samples=2,dir=(.5,-.87,.91))
        view('jeepdash',src+['JeepPit'],EYE,EYE+X*111,fov=90,size=(1200,675),samples=3)
        view('jeepdashdown',src+['JeepPit'],EYE,EYE+X*111-Z*31,fov=90,size=(1200,675),samples=3)
        v=BASE+V(-37,-14,58)
        view('jeepgun',src,v,v+X*122,fov=86,size=(1200,675),samples=2)
    view('jeeplow',['JeepLow'],(700,-728,365),(-5,0,122),fov=39,size=(850,510))
if __name__=='__main__':
    if 'look' not in sys.argv:make(True);make(False)
    if 'save' not in sys.argv:preview()
