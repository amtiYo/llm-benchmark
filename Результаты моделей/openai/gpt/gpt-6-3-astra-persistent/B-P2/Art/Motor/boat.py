"""R-14 coastal patrol RIB. Z=0 at the resting waterline."""
from forge import *
from fleet import *
from instruments import screen,keypad,gauge,switches,lever,COAL,SCREEN,COVER,AMBERLED,MINTLED,REDLED,wheel
from look import view
from assemble import parts
import mount,sys
BASE=V(311,31,137)
GUN=BASE+V(13,0,28)
EYE=V(-103,-29,187)
HELM=V(-44,-29,151)
DRIVE=V(-356,58,43)
FULL=True
COAT=paint('535e60',.62,.25,0,.81)
PLATE=paint('646f6d',.54,.21,0,.83)
SEA=paint('454d4e',.64,.16,0,.87)
KEEL=paint('383f41',.62,.14,0,.84)
DECK=paint('797e7a',.74,.19,0,.91,'marine')
TUBE=paint('42494b',.65,.03,0,.97,'hypalon')
RUB=paint('24292c',.63,.02,0,.91)
TREAD=paint('363d3e',.72,.05,0,.95)
RAIL=paint('767e7e',.38,.68,0,.76)
DARKRAIL=paint('434949',.53,.39,0,.79)
BLUE=paint('333d42',.58,.22,0,.85)
LINE=paint('a89971',.82,.01,0,1)
LOOP=paint('df6530',.72,.04,0,.91)
CUSHION=paint('414b4a',.79,.02,0,.84,'sill')
MOTOR=paint('343b3e',.34,.31,0,.72)
MTRIM=paint('535b5c',.45,.39,0,.76)
BOW=paint('667067',.7,.16,0,.84)
STATIONS=[(-414,119,51,5),(-396,119,47,19),(-365,119,44,33.6),(-317,119,44,35),(-224,119,44,35),(-133,119,44,35),(-45,119,45,35),(57,119,48,35),(149,118,52,35),(221,114,56,35),(281,105,63,34),(339,88,73,33),(382,64,83,31),(413,37,93,29),(424,16,96,28),(426,0,97,28)]
def hull():
    rows=[]
    for x,w,z0,z1 in ((-365,113,-32,45),(-247,117,-44,45),(-83,118,-52,45),(117,119,-48,46),(221,113,-29,49),(295,101,-8,59),(357,82,11,69),(409,51,41,83),(442,18,74,95),(451,3,87,97)):
        dz=z1-z0
        rows.append([V(x,0,z0),V(x,w*.61,z0+dz*.23),V(x,w*.84,z0+dz*.47),V(x,w*.92,z0+dz*.48),V(x,w,z1),V(x,-w,z1),V(x,-w*.92,z0+dz*.48),V(x,-w*.84,z0+dz*.47),V(x,-w*.61,z0+dz*.23)])
    skin(rows,lambda i,j: DECK if j==4 else (COAT.uv('salt') if j in (3,5) else KEEL),False)
    if FULL:
        for s in S:
            for j in (1,3):
                pts=[row[j if s>0 else -j] for row in rows[:-2]]
                pipe(pts,2.4,COAT,6)
            # Deck edging, fasteners and narrow cargo runners.
            for y in (67,81):
                pipe([(-355,y*s,46),(-53,y*s,46.6),(130,y*s,47.3),(226,y*.94*s,51),(311,y*.84*s,63)],1.9,BLUE,7)
            for x in (-287,-168,-89,76,151):
                p=V(x,74*s,47.35 if x<117 else 49.6)
                box(p,(32,8,2.38),PLATE,.52)
                for t in S:bolt(p+X*11*t+Z*1.23,Z,.86,CAST)
                handle(p-X*6,p+X*6,Z,3.8,1.05,RAIL)
        for x in (-283,-196,-112,-29,57,139):
            z=45.4 if x<0 else (46.54 if x<118 else 47.8)
            panel((x,0,z),X*79,Y*130,DECK*rnd(.92,1.04),Z)
            for s in S:
                panel((x,s*53,z+.17),Y*16,X*73,TREAD.uv('ramp'),Z)
    # Splayed bow platform.
    shape=[(173,-83,46),(264,-79,46),(309,-65,46),(383,-25,46),(383,25,46),(309,65,46),(264,79,46),(173,83,46)]
    prism(shape,Z*28,SEA)
    if FULL:
        panel((228,0,74.3),X*98,Y*136,DECK,Z)
        with frame((313,0,75),Y,-4.4):
            box(O,(77,92,7),BOW,1.52)
            panel((0,0,3.62),X*72,Y*85,DECK,Z)
            box((-6,-24,5),(42,28,4),PLATE,.88)
            for x in (-21,9):bolt((x,-21,7),Z,1.48,STEEL)
            handle((-12,-27,7),(2,-27,7),Z,6,1.63,RAIL)
        # Hinged access panel behind the mount.
        box((221,2,75.2),(68,86,3.5),BOW,1.2)
        panel((221,2,77.04),X*63,Y*82,PLATE.uv('armor'),Z)
        for side in S:
            bolt((250,side*33+2,77.2),Z,1.4,STEEL)
            box((191,side*29+2,77.1),(7,17,3.2),BLUE,.77)
            cylinder((191,side*29-6,78.5),(191,side*29+10,78.5),1.37,DARKRAIL,8)
        handle((245,-8,77),(245,12,77),Z,4.1,1.26,RAIL)
        for s in S:
            pipe([(266,s*79,73),(324,s*61,88),(363,s*43,96),(399,s*19,104)],1.87,DARKRAIL,8)
            tie((337,56*s,87),Y,DARKRAIL,5.7,1.46)
        cylinder((370,0,88),(370,0,106),8.43,BLUE,12)
        cylinder((370,0,106),(370,0,112),10.18,RAIL,12)
    # Ring platform.
    cylinder((311,31,68),(311,31,86),28,BORDER,16 if FULL else 9)
    cylinder((311,31,86),(311,31,137),19,COAT,16 if FULL else 9,r2=14)
    cylinder((311,31,132),(311,31,138),20,DARKRAIL,16 if FULL else 9)
    if FULL:
        for i in range(10):
            t=tau*i/10
            bolt((311+24*cos(t),31+24*sin(t),86),Z,1.92,CAST)
            if not i%2:
                with frame((311,31,86),Z,i*36):
                    prism([(15,-1,0),(22,-1,0),(17,-1,21),(13,-1,21)],Y*2.4,PLATE)
        pipe([(311,12,87),(297,9,92),(297,11,127),(300,17,134)],1.32,CABLE,6)
        for z,r in ((101,18.3),(117,16.9),(129,15.7)):
            cylinder((311,31,z),(311,31,z+2),r,RAIL,16,cap=False)
        label((173,-32,58),Y*41,Z*17,'oils',WHITE*.87)
BORDER=paint('383d3c',.47,.38)
def tube_pt(i,s,a,offset=0):
    x,y,z,r=STATIONS[i]
    p=V(x,y*s,z)
    q=STATIONS[max(i-1,0)];t=STATIONS[min(i+1,len(STATIONS)-1)]
    along=V(t[0]-q[0],(t[1]-q[1])*s,0).unit()
    if i==len(STATIONS)-1:along=V(0,-s,0)
    outer=Z.cross(along)*s
    n=(outer*cosd(a)+Z*sind(a)).unit()
    return p+n*(r+offset),n
def tubes(resolution=22):
    for s in S:
        n=resolution if FULL else 10
        rows=[];norms=[]
        for i in range(len(STATIONS)):
            bases=[tube_pt(i,s,j*360/n) for j in range(n)]
            rows.append([p for p,v in bases]);norms.append([v for p,v in bases])
        skin(rows,lambda i,j:TUBE*rnd(.948,1.02),True,normals=norms,caps=False)
        face(rows[0],RUB,-X)
        # Outer rub rail and segmented seam bands.
        for a,w in ((-3,3.46),(10,1.73),(-13,1.6)):
            if FULL or a==-3:
                pipe([tube_pt(i,s,a,1)[0] for i in range(1,len(STATIONS))],w,RUB,7 if FULL else 4)
        if not FULL:continue
        for i in (2,4,6,8,10,12,14):
            pts=[tube_pt(i,s,j*360/n,.2)[0] for j in range(n)]
            pipe(pts,1.23,RUB,5,loop=True)
        for i in range(2,14):
            for a,b in ((58,89),(88,114)):
                p,q=tube_pt(i,s,a,.51);r,t=tube_pt(i+1,s,a,.54)
                u,v=tube_pt(i+1,s,b,.54);w,y=tube_pt(i,s,b,.53)
                quad(p,r,u,w,TREAD.uv('sill'),(q,t,v,y))
        # Non-slip pads, laced grab line and metal D rings.
        anchors=[]
        for i in range(2,14):
            p,n=tube_pt(i,s,51,1.1)
            t=V(STATIONS[i+1][0]-STATIONS[i][0],s*(STATIONS[i+1][1]-STATIONS[i][1]),0).unit()
            disk(p,n,9.13,RUB,12,ref=t)
            cylinder(p,p+n*1.86,5.7,TREAD,10)
            handle(p-t*3.23+n,p+t*3.23+n,n,4.41,1.08,DARKRAIL,6)
            anchors.append(p+n*3.8)
            if i in (4,8,11):
                c,m=tube_pt(i,s,129,1.27)
                cylinder(c,c+m*2.7,6.23,RUB,11)
                cylinder(c+m*2.57,c+m*4.5,4.77,DARKRAIL,11)
                disk(c+m*4.63,m,3.82,STEEL*.7,10)
        for i,(a,b) in enumerate(zip(anchors,anchors[1:])):
            mid=mix(a,b,.5)+Y*s*rnd(3.1,7.23)-Z*rnd(4.1,9.23)
            pipe([a,mix(a,mid,.45)+Y*1.2*s-Z,mid,mix(mid,b,.51)+Y*s-Z,b],1.29,LINE if i in (5,8,9) else DARKRAIL,6)
        # Unit patch draped across the outer tube in cylindrical coordinates.
        def drape(x,width,a,b,key,mat):
            for i in range(5):
                uv=[(0,i/5),(1,i/5),(1,(i+1)/5),(0,(i+1)/5)]
                ps=[];ns=[]
                for u,v in uv:
                    theta=mix(a,b,v)
                    xx=x+width*(u-.5)*s
                    zz=44+max(0,xx+133)*.017
                    nn=V(0,s*cosd(theta),sind(theta))
                    ps.append(V(xx,s*119,zz)+nn*35.68);ns.append(nn)
                face(ps,mat.uv(key),ns,[(u,1-v) for u,v in uv])
        drape(-128,83,14,48,'ribnumber',WHITE*.94)
        drape(-278,23,14,48,'marineflag',WHITE*.91)
        drape(21,46,16,45,'stripe',WHITE*.73)
        for a in (28,144):
            v=V(0,s*cosd(a),sind(a))
            for x in (-318,64):
                p=V(x,s*119,44)+v*36.4
                handle(p-X*14,p+X*14,v,5.11,2.19,RUB,7)
                for sign in S:disk(p+X*14*sign,v,5.37,TREAD,10,ref=X)
        # Paired orange bow bands and steering end caps.
        for i in (11,12):
            p0=V(STATIONS[i][0],STATIONS[i][1]*s,STATIONS[i][2])
            p1=V(STATIONS[i+1][0],STATIONS[i+1][1]*s,STATIONS[i+1][2])
            d=(p1-p0).unit()
            for j in range(11):
                a=10+j*10
                q,m=tube_pt(i,s,a,1.1)
                r,nm=tube_pt(i,s,a+10,1.1)
                quad(q,q+d*8,r+d*8,r,LOOP*.88,(m,m,nm,nm))
        x,y,z,r=STATIONS[1]
        cylinder((x-19,y*s,z+4),(x-12,y*s,z+2),6.7,RUB,11)
        tie((-419,119*s,51),Y,RAIL,5.7,1.45)
def transom():
    box((-351,0,43),(16,192,69),SEA,2.9 if FULL else 0)
    for s in S:
        box((-348,58*s,54),(35,61,55),DARKRAIL,2 if FULL else 0)
        if FULL:
            for dy in S:
                bar((-356,58*s+21*dy,76),(-311,59*s+21*dy,47),7,8,RAIL,.99)
                cylinder((-372,58*s+17*dy,42),(-338,58*s+17*dy,42),5.17,RAIL,9)
            pipe([(-325,42*s,63),(-324,29*s,86),(-341,28*s,98),(-365,40*s,84),(-375,55*s,75)],3.73,CABLE,8)
            for x in (-319,-291):
                cylinder((x,0,45),(x,0,54),9.2,SEA,12)
                stamp((x,0,54.2),Z,6.2,RUB,10)
    if FULL:
        pipe([(-360,-16,63),(-380,-16,45),(-383,-16,-13),(-383,-14,-18),(-383,-9,-20),(-383,9,-20),(-383,14,-18),(-383,16,-13),(-380,16,45),(-360,16,63)],2.3,RAIL,8)
        for z in (4,24,44):cylinder((-383,-17,z),(-383,17,z),2,RAIL,7)
        for s in S:
            box((-287,54*s,63),(57,54,35),COAT,2)
            box((-287,54*s,82),(59,57,5),BOW,.89)
            panel((-287,54*s,84.6),X*54,Y*53,DECK,Z)
            handle((-269,44*s,84),(-269,64*s,84),Z,5.2,1.31,RAIL)
            label((-256.8,54*s,66),-Y*24,Z*12,'stripebox',WHITE*.83)
def drive(full=True):
    # Twin swivel outboards. Pivot is at the transom mounting pin.
    rows=[]
    for z,x,w,length,r in ((-14,-46,42,66,8),(-4,-47,53,81,12),(18,-50,60,92,13),(55,-50,61,95,13),(71,-45,54,88,14),(82,-43,45,75,14),(86,-44,36,55,15)):
        rows.append([V(x+a,b,z) for a,b in rounded(length,w,r,2 if full else 1)])
    skin(rows,lambda i,j:MOTOR if i>0 else RUB,True)
    cylinder((0,-26,0),(0,26,0),12.8,DARKRAIL,13 if full else 8)
    box((-12,0,-12),(26,35,43),MTRIM,2.7 if full else 0)
    leg=[[(x-51,y,z) for x,y in rounded(w,d,3,1)] for w,d,z in ((47,26,-4),(33,19,-47),(39,14,-91),(28,10,-127))]
    skin(leg,BLUE,False)
    box((-51,0,-74),(61,34,4),MTRIM,.77 if full else 0)
    cylinder((-28,0,-103),(-89,0,-103),10,MTRIM,12 if full else 7,r2=8)
    if not full:return
    q=rows[3]
    pipe(q,1.4,RUB,6,loop=True)
    pipe(rows[1],1.4,MTRIM,6,loop=True)
    box((-96.7,0,37),(3,47,31),MOTOR,.64)
    label((-98.33,0,37),Y*44,Z*23,'outboard',WHITE*.93)
    with frame((-90,0,69),Y,29):
        box(O,(9,44,14),MTRIM,.67)
        label((-4.55,0,0),Y*40,Z*12,'vent',STEEL)
    for s in S:
        label((-50,31*s,35),X*63*s,Z*27,'outboard',WHITE*.91)
        box((-5,21*s,-17),(29,9,47),GREYBLUE,1.21)
        bolt((0,26*s,0),Y*s,4.43,STEEL)
        cylinder((-10,19*s,-29),(-44,16*s,-53),3.7,RAIL,9)
        bar((-30,21*s,78),(-69,21*s,78),3,3,RUB,.46)
    cylinder((-84,0,-103),(-99,0,-103),5.57,STEEL,10)
    for j in range(3):
        with frame((-88,0,-103),X,j*120+15):
            prism([V(-2,0,4),V(-3,4,15),V(1,8,19),V(4,8,10)],X*1.7,RAIL)
GREYBLUE=paint('444f50',.58,.23)
def arch():
    # Aft navigation arch, detector pedestal, running lamps and radio whips.
    for s in S:
        for x in (-192,-161):
            pipe([(x,86*s,43),(x-18,79*s,227),(x-21,68*s,241),(x-21,0,241)],4.2,COAT,8 if FULL else 5)
            if FULL:
                box((x,86*s,57),(11,12,37),BLUE,1.4)
                for z in (47,65):bolt((x,92.4*s,z),Y*s,1.86,STEEL)
        if FULL:
            for z in (96,139,186,219):
                x=-176-(z-43)*.094
                y=86-(z-43)*.037
                box((x,y*s,z),(37,6,6),PLATE,.9)
            pipe([(-158,87*s,57),(-169,82*s,154),(-184,82*s,231),(-197,63*s,249),(-193,24*s,249)],1.68,CABLE,7)
            p=V(-193,79*s,228)
            box(p,(37,17,14),BLUE,1.34)
            cylinder(p+Y*9*s,p+Y*14*s,6.1,LOOP.m(glow=4) if s<0 else MINTLED,11)
            box((-190,56*s,248),(27,27,9),BLUE,1.12)
            round_light((-174,s*56,250),X,8.52,LAMP,CAST,11)
            antenna((-198,45*s,255),115 if s>0 else 96,-14.5,COAT)
            box((-192,70*s,189),(35,17,37),SEA,1.72)
            label((-192,79*s,189),X*29*s,Z*32,'marineflag',WHITE*.79)
            # Flotation rescue collar and coiled utility line.
            if s==1:
                torus((-184,94,147),Y,23,6.41,LOOP,22,8)
                for angle in (0,90,180,270):
                    with frame((-184,94,147),Y,angle):
                        cylinder((-5,0,23),(5,0,23),6.7,IVORY,10,cap=False)
                pipe([(-155,94,140),(-164,98,165),(-183,97,179),(-212,96,168),(-215,97,144),(-197,94,114),(-170,94,116)],1.13,LINE,6)
            else:
                for i in range(4):
                    torus((-184,-89-i*2.65,144),Y,17.4+i*.44,1.56,LINE,17,6)
                pipe([(-182,-97,126),(-173,-98,112),(-175,-96,100),(-187,-96,97)],1.49,LINE,6)
                box((-184,-89,164),(12,26,9),SEA,1.4)
    box((-197,0,246),(42,156,11),COAT,1.83 if FULL else 0)
    cylinder((-197,0,250),(-197,0,268),9.4,PLATE,11 if FULL else 7)
    n=21 if FULL else 10
    lathe((-197,0,0),Z,[(264,25,COAT),(268,31,IVORY),(280,31,IVORY),(284,28,IVORY),(286,15)],IVORY,n)
    if FULL:
        cylinder((-197,0,272),(-197,0,274),31.4,DARKRAIL,n,cap=False)
        cylinder((-197,0,284),(-197,0,293),6.2,LAMP.m(glow=4),11)
        label((-197,31.43,276),X*28,Z*7,'serial',WHITE*.81)
IVORY=paint('bebfb4',.52,.17)
def seat(x,y,z,rear):
    with frame((x,y,z)):
        box((0,0,17),(39,37,34),COAT,3 if FULL else 0)
        z0=35 if rear else 49
        box((0,0,z0-5),(53,44,11),DARKRAIL,2 if FULL else 0)
        box((0,0,z0+4),(56,44,12),CUSHION,4.5 if FULL else 0)
        with frame((-24,0,z0+31),Y,-6):
            box(O,(11,44,62),CUSHION,4.1 if FULL else 0)
            if FULL:
                box((6,0,-4),(8,34,42),CUSHION*.86,2.25)
                for i in range(3):box((10,0,-17+i*13),(3,32,8),CUSHION,1.1)
                box((-7,0,-4),(4.1,36,46),DARKRAIL,1.34)
                handle((-8,-14,13),(-8,14,13),-X,8.2,1.75,RAIL,7)
                label((-9.31,0,-8),Y*18,Z*9,'serial',WHITE*.92)
            if not rear:
                box((0,0,37),(16,34,18),CUSHION,5 if FULL else 0)
                for s in S:cylinder((0,9*s,22),(0,9*s,37),1.35,STEEL,7)
        if FULL:
            for s in S:
                bar((-24,21*s,z0+22),(6,21*s,z0+22),5.42,5.33,CUSHION,1.21)
                cylinder((-11,22*s,z0+2),(-11,22*s,z0+21),1.58,RAIL,7)
                bar((-16,20*s,z0+13),(6,5*s,z0+11),4.3,1.5,WEB)
                box((6,5*s,z0+12),(5.4,5.6,2.2),COAL,.49)
                cylinder((0,13*s,28),(0,13*s,z0),3.49,STEEL,10)
                box((0,15*s,25),(35,6,12),PLATE,1.48)
            for x0 in (-16,16):bolt((x0,0,z0+10.14),Z,.87,DARK)
def console():
    # Sloped command console with weather lip. Wheel and throttle have open clearance.
    rows=[]
    for z,x,w,h in ((46,35,145,78),(82,33,145,77),(121,29,149,82),(149,31,147,72),(159,35,142,58)):
        rows.append([V(x+u,v,z) for u,v in rounded(h,w,6.7,2 if FULL else 1)])
    skin(rows,SEA,False)
    box((30,0,159),(63,146,7),COAT,1 if FULL else 0)
    for s in S:
        pipe([(40,s*78,47),(47,s*79,143),(42,s*76,172),(39,s*69,177),(39,s*57,177),(39,s*50,171),(39,s*50,160)],2.33,RAIL,8 if FULL else 5)
        if FULL:
            handle((45,s*75,86),(46,s*75,136),s*Y,7.4,2.08,RAIL,8)
            box((31,76*s,113),(44,5,45),PLATE,1.4)
            label((31,78.79*s,113),X*38*s,Z*37,'marineflag',WHITE*.9)
            round_light((51,77*s,154),Y*s,3.72,MINTLED if s>0 else REDLED,BLUE,10)
    if not FULL:return
    panel((29,0,163),X*54,Y*134,COVER,Z)
    for y in (-43,41):
        box((68,y,107),(6,42,72),COAT,1.51)
        label((71.1,y,107),-Y*35,Z*64,'armor',PLATE)
        for z in (81,133):handle((71.3,y-9,z),(71.3,y+9,z),X,4.55,1.52,RAIL)
        if y<0:label((71.27,y,107),-Y*17,Z*33,'caution',WHITE*.82)
        else:
            label((71.31,y,108),-Y*31,Z*23,'tag',WHITE*.86)
            box((73,y,92),(4,24,6.1),BLUE,.54)
        for z in (81,128):bolt((71.15,y+15,z),X,1.4,STEEL)
    # Amber quick-release float strapped to the forward face.
    cylinder((78,0,67),(78,0,143),10.8,LOOP,13)
    for z in (79,122):cylinder((78,0,z),(78,0,z+7),11.8,DARKRAIL,13,cap=False)
    cylinder((78,0,73),(78,0,76),11.3,IVORY,12)
    box((68,0,104),(10,22,82),COAT,1.52)
    label((89.2,0,104),-Y*12,Z*22,'caution',WHITE*.68)
    # Dashboard in front of the seated helmsman.
    with frame((-11,-29,142),Y,20):
        box((5,0,0),(17,67,35),PANEL,2.1)
        for y in (-20,0,20):gauge((-3.9,y,5),8.1,'rpms' if y else 'dial',0,.92)
        switches((-3.7,0,-9),55,8.1,'breaker',0)
    cylinder((-8,-29,126),HELM,5.1,BLUE,12,r2=3.74)
    cylinder((-33,-29,144),HELM,4.2,STEEL,11)
    # Two hooded chart displays sit to the starboard side.
    with frame((-8,24,148),Z,-9):
        box((7,0,1),(16,36,38),COAL,1.67)
        screen((-6.7,0,2),33,33,'sonar',16,1.74)
        keypad((-10.5,0,-18),29,7.4,'radios',13,1.64)
    with frame((0,54,143),Z,-18):
        box((0,0,0),(15,23,35),BLUE,1.47)
        keypad((-11.4,0,0),17,29,'trim',9,1.51)
    with frame((-55,5,121)):
        box((23,0,-13),(65,19,23),PLATE,2.47)
        box((1,0,-3),(22,18,7),BLUE,1.25)
        panel((3.5,0,.7),X*15,Y*15,COAL,Z)
        for side in S:
            box((.7,4.4*side,.85),(14,3.1,2),RUBBER,.56)
            for h in range(5):
                box((h*2.7-5,7.8*side,1.1),(1.2,2,.56),AMBERLED*.78 if h==2 else IVORY)
        label((-9.8,0,-10),Y*14,Z*9,'oils',WHITE)
        bar((46,0,-22),(54,0,-43),14,11,COAT,1.74)
        label((26,0,-1.37),Y*14,X*22,'shift',WHITE)
        for y in (-7,7):bolt((17,y,-1.5),Z,.93,STEEL)
    # Magnetic compass and forward accessories.
    cylinder((13,-29,162),(13,-29,166),7.51,COAL,16)
    sphere((13,-29,166),(6.66,6.66,5.3),GLASS,16,7)
    cylinder((13,-29,166),(13,-29,167),6.95,IVORY,14,cap=False)
    for i in range(13):
        t=i*tau/13
        p=V(13+6.84*cos(t),-29+6.84*sin(t),168)
        box(p,(.41,.4,1.2),IVORY)
    for s in S:
        box((31,60*s,165),(23,11,3.6),COAT,.76)
        handle((23,60*s,166),(37,60*s,166),Z,5.7,1.28,RAIL)
        box((0,69*s,106),(16,10,31),BLUE,1)
        box((-9,69*s,110),(6,8,17),COAL,.74)
        label((-12.1,69*s,110),Y*6,Z*11,'status',SCREEN.m(glow=.81))
        pipe([(-8,69*s,101),(-14,68*s,96),(-14,67*s,87),(-9,69*s,86),(-6,69*s,91)],1.02,CABLE,7)
    # Primary cut-off pull cord and horn button.
    cylinder((-17,-64,122),(-27,-64,122),2.95,RED,12)
    pipe([(-27,-64,122),(-31,-63,119),(-34,-63,103),(-38,-54,98),(-36,-46,111)],.58,LOOP,6)
    box((-17,-63,135),(7,8,9),COAL,1)
    round_light((-20,-63,136),-X,2.94,AMBERLED,BLUE,9)
    box((-13,-34,108),(10,43,22),BLUE,1.11)
    label((-18.1,-34,108),Y*34,Z*17,'tag',WHITE*.76)
    for s in S:
        # Bolster seats put the crew's boots on the raised deck rails.
        box((-51,29*s,80.8),(32,49,3.4),BORDER,.86)
        panel((-51,29*s,82.61),X*29,Y*45,TREAD.uv('ramp'),Z)
        for t in S:
            y=29*s+19*t
            bar((-64,y,80),(-5,y,63),3.7,3.7,RAIL,.45)
            bar((-51,y,47),(-51,y,79),2.6,2.7,DARKRAIL)
            bolt((-62,y,82.61),Z,.98,STEEL)
    # Two console hinges and the covered hand mic.
    for y in (-57,52):
        box((3,y,163.4),(14,10,3.8),BLUE,.91)
        for dy in S:bolt((1,y+dy*3,165.4),Z,.68,RAIL)
    box((11,10,164.5),(19,12,4),COAL,.63)
    label((11,10,166.61),Y*9,X*16,'equipment',WHITE*.74,n=Z)
PANEL=paint('363e40',.64,.17,0,.82)
def make(full):
    global FULL
    FULL=full
    m=begin('Boat' if full else 'BoatLow',47)
    for fn in (hull,tubes,transom,arch,console):
        n=len(m.i);fn();print(fn.__name__,(len(m.i)-n)//3)
    for s in S:
        seat(-102,s*29,46,False)
        seat(-231,s*38,46,True)
        if not full:
            with frame((-356,s*58,43)):drive(False)
    if not full:
        with frame(BASE):mount.cradle(False,False)
        with frame(GUN):mount.weapon(False,False)
    save(38 if full else 24,36,.43)
    if full:
        begin('BoatMount');mount.cradle();save(31,28,.41)
        begin('BoatGun');mount.weapon();save(31,26,.42)
        begin('BoatWheel');wheel(True);save(28,16,.47)
        begin('BoatDrive');drive();save(31,33,.44)
def preview():
    items=[('Boat',O),('BoatGun',GUN),('BoatMount',BASE),('BoatWheel',HELM,(Y,31)),('BoatDrive',DRIVE),('BoatDrive',V(-356,-58,43))]
    opts=dict(fov=40,size=(1160,680),samples=2,sky=(.44,.55,.71),sun=(2.51,2.23,1.93),dir=(.6,-.84,.85))
    with parts(items) as src:
        view('boat',src,(1002,-985,577),(0,0,96),**opts)
        opts['dir']=(-.51,.72,.69)
        view('boatback',src,(-1090,845,483),(0,0,92),**opts)
        view('boathigh',src,(-287,-521,1234),(0,0,91),fov=47,size=(1190,680),samples=2,dir=(.5,-.87,.91))
        view('boathelm',src,EYE,EYE+X*111,fov=88,size=(1200,675),samples=3)
        view('boathelmdown',src,EYE,EYE+X*111-Z*34,fov=88,size=(1200,675),samples=3)
        view('boatgun',src,(11,-203,211),(234,0,122),fov=43,size=(980,580),samples=2)
    view('boatlow',['BoatLow'],(998,-999,583),(0,0,97),fov=40,size=(850,510))
if __name__=='__main__':
    if 'look' not in sys.argv:make(True);make(False)
    if 'save' not in sys.argv:preview()
