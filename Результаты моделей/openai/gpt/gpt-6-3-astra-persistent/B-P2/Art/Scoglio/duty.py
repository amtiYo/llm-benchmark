"""Lived-in watch, signal maintenance and storage rooms."""
from ironwork import *

def stool(L,p):
    with L.at(p):
        L.pin((0,0,42),23,7,Marine,Z,L.pick(13,8,4))
        L.pin((0,0,47),22,5,cloth('756547'),Z,L.pick(15,8,4))
        if L.hi:
            L.latheRing((0,0,19),21,1.9,Iron,13,Z)
        for t in range(3):L.rod(az(t*tau/3)*26,az(t*tau/3)*15+Z*45,2.1,Steel,5)
def desk(L,w,d,h):
    L.collider((0,0,h*.5),(w,d,h))
    L.box((0,0,h-4),(w,d,8),Slats,L.pick(1.7,0,0))
    if L.far:
        L.box((0,0,h*.45),(w-4,d-4,h*.9),Kelp)
        return
    for s in (-1,1):
        for t in (-1,1):
            L.box((s*(w*.5-6),t*(d*.5-6),(h-8)*.5),(7,7,h-8),Marine)
        L.box((0,s*(d*.5-6),h-12),(w-9,7,12),Bow)
        L.box((s*(w*.5-6),0,h-12),(7,d-9,12),Bow)
        if L.hi:L.box((s*(w*.5-6),0,13),(6,d-9,6),Kelp)
def manual(L,p,ang=0):
    with L.at(p,angles=(0,0,ang)):
        L.box((0,0,2),(27,35,4),Pale)
        L.box((0,0,4),(29,37,1),Kelp)
        L.rect((0,0,4.6),16,21,'station',Z,-X)
        if L.hi:
            L.box((0,16,2.1),(29,4,5),Marine)
            for x in range(-10,11,4):L.pin((x,16,.3),1.2,5.6,Iron,Z,5)
def radio(L,p,tag='rack'):
    with L.at(p):
        L.box((0,0,16),(52,59,32),Marine,L.pick(3,0,0))
        L.box((26,0,16),(6,56,28),Iron)
        L.rect((29.4,0,16),54,27,tag,X)
        if L.hi:
            for s in (-1,1):
                L.pipe([(22,s*25,5),(34,s*25,5),(34,s*25,27),(22,s*25,27)],1.5,Bronze,5)
                for x in (-17,19):L.box((x,s*30,16),(6,4,29),Bow)
            for y in range(-17,20,7):L.pin((29,y,7),2.3,3,Obsidian,X,6)
            L.pin((29,-12,21),4.4,5,Iron,X,10)
            L.pin((34,-12,21),2.1,1,Bolt,X,6)
def lampArm(L,p):
    with L.at(p):
        L.pin(O,13,6,Marine,Z,11)
        L.rod((0,0,6),(-16,2,47),2,Bronze,6)
        L.rod((-16,2,47),(17,12,65),2,Bronze,6)
        L.pin((-16,-1,47),5,7,Bow,Y,9)
        L.lathe((17,12,51),[(0,13),(5,13),(18,6),(26,5)],Kelp,12,flat=True)
        L.disc((17,12,50.7),10,Honey,-Z,12,up=X)
def command(g):
    L=g.piece('Chart','Fittings','Equipment','RoofL')
    with L.at((1846,-896,ROOF)):
        desk(L,232,138,88)
        L.collider((135,-7,26),(43,44,51))
        if L.mid:
            L.box((-11,-2,89),(177,126,2),Pale)
            L.rect((-11,-2,90.23),166,121,'chart',Z,Y)
            stool(L,(136,-7,0))
            manual(L,(-94,42,90),-14)
            if L.hi:
                for x in (-75,66):
                    for y in (-55,47):L.pin((x,y,90),3,3,Bronze,Z,8)
                for x in (11,45,33,-29):
                    L.pin((x,21+13*sin(x),91),3.7,5,Flare if x>21 else Marine,Z,7)
                L.pipe([(-73,2,91.4),(-34,28,92),(34,22,92),(37,2,91),(66,4,92)],.74,Chip,5)
                lampArm(L,(-91,-50,89))
                L.pin((92,-37,89),7,14,Cream,Z,10)
                L.disc((92,-37,103.3),6.1,Base,Z,10,up=X)
                L.latheRing((99,-37,96),4.8,1.6,Cream,9,Y)
                L.box((89,35,92),(42,45,8),Slats,1.6)
                L.rect((89,35,96.2),37,39,'range',Z,-X)
                L.pin((89,35,97),8.5,2.4,Bronze,Z,10)
                L.rod((43,27,91),(61,56,91),1.25,Saffron,6)
                L.box((-66,19,92),(23,3,2),Helm,angles=(0,0,-36))
                # Curled charts stored horizontally below.
                for j in range(4):
                    L.pin((-107,26+j*9,33),5.6,130+j*7,Pale,X,8)
                L.box((-24,43,24),(165,51,7),plank(L))
                for x in [-91,53]:L.box((x,43,56),(6,37,58),Kelp)
    L=g.piece('Command','Fittings','Equipment','RoofL')
    with L.at((1504,-1137,ROOF)):
        desk(L,107,303,79)
        L.collider((0,-2,121),(81,288,84))
        L.collider((83,41,26),(45,39,52))
        if L.mid:
            for y in [-113,-51]:
                radio(L,(-7,y,79),'panel' if y==-113 else 'rack')
                if y==-113:radio(L,(-7,y,111))
            with L.at((0,55,80)):
                L.box((-6,0,44),(40,98,87),Bow,4 if L.hi else 0)
                L.box((16,0,45),(12,92,79),Marine)
                L.rect((22.2,0,43),83,70,Radar,X)
                L.box((39,2,5),(28,93,9),Iron,1.4)
                L.rect((39,2,10),81,24,'rack',Z,-X)
                if L.hi:
                    for side in (-1,1):
                        L.box((-4,49*side,42),(57,6,81),Iron,2)
                        for i in range(9):L.box((-7,53*side,26+5*i),(36,2,2),Cable)
                    for i in range(11):
                        L.pin((46,-34+7*i,11),2.1,3.8,Black,Z,6)
                    L.pin((-21,21,84),4,55,Iron,Z,7)
                    L.pipe([(-19,22,93),(-39,89,87),(-40,86,17),(-17,46,-7),(22,49,-41)],2.3,Cable,6)
            stool(L,(82,40,0))
            manual(L,(22,125,80),-7)
            if L.hi:
                for j in range(6):
                    y=-13+j*3
                    L.box((-10,y,93),(28,3,29+j),[Pale,Marine,Chip][j%3])
                L.pipe([(26,-62,89),(47,-58,81),(59,-46,47),(67,-39,36),(67,-19,39),(59,12,58),(43,27,86)],2.2,Cable,6)
                L.pipe([(-7,-65,111),(-7,-65,138),(-7,-37,156),(-7,-23,136),(-7,-21,112)],2.2,Coal,7)
                for y in (-61,-26):L.pin((-7,y,120),9.2,7,Gasket,Y,10)
                for j in range(3):
                    L.box((0,-106,12+21*j),(79,69,18),Kelp,2)
                    L.rect((40,-106,12+21*j),49,16,'gear')
                # Vessel plotting chart on the return wall.
                wallboard(L,(95,-308,177),(136,143),'chart',n=Y,base=Slats,height=9)
                wallboard(L,(487,-307,167),(116,58),'panel',n=Y,base=Iron,height=8)
    A=g.parts['ScoglioWatch2']
    if A.mid:
        lantern(A,(1884,-704,1171),-Y)
        if A.hi:
            A.pipe([(1884,-704,1188),(1884,-704,1267),(1581,-704,1267),(1482,-790,1267),(1466,-850,1149)],2.7,Cable,7)
            A.box((1456,-850,1139),(25,32,63),Bar,2)
            A.rect((1469,-850,1137),27,33,"panel",X)
    g.light('Command',(1701,-1044,1153),464,False)
    A=g.parts['ScoglioWatchRoof']
    if A.mid:
        A.box((1698,-1091,1255),(43,163,14),Marine)
        A.box((1698,-1091,1247),(34,148,5),Tube)
        for y in [-1153,-1031]:A.pin((1698,y,1256),3,40,Iron,Z,6)

def power(g):
    L=g.piece('Power','Fittings','Equipment','FloorL')
    with L.at((1348,-972,0),angles=(0,0,90)):
        # Portable station generator and isolated switch frame.
        L.collider((0,0,72),(121,255,144))
        L.collider((-41,0,181),(42,218,87))
        L.collider((0,-168,44),(66,66,88))
        L.box((0,0,18),(128,258,33),Iron,L.pick(3,0,0))
        L.box((0,0,86),(117,242,113),Kelp,L.pick(4,0,0))
        L.box((-49,0,183),(21,216,98),Bar)
        L.pin((0,-168,0),31,87,Chip,Z,L.pick(18,9,5))
        if L.mid:
            for y in [-78,0,77]:
                L.box((55,y,85),(11,75,97),Bow)
                L.rect((61,y,84),68,34,'gear' if y==0 else 'panel')
                if L.hi:
                    L.box((60,y,126),(7,53,6),Iron)
                    L.box((62,y,119),(4,36,4),Helm)
            for z in [12,74]:L.pin((0,-168,z),32,5,Iron,Z,12)
            for s in (-1,1):
                L.pipe([(53,s*122,32),(53,s*122,147),(-52,s*122,147),(-52,s*122,32)],5,Bow,6)
                if L.hi:
                    for z in range(47,131,12):L.box((0,s*122,z),(84,4,7),Iron)
                    L.box((62,s*81,57),(5,35,6),Iron)
            for y in [-64,6]:
                L.rect((-38,y,177),66,33,'rack')
                L.rect((-38,y,211),66,30,'panel')
            L.box((-34,72,187),(18,49,61),Iron)
            L.rect((-24,72,187),45,45,'station')
            L.box((0,-58,148),(101,86,14),Kelp)
            L.rect((0,-58,155.3),68,47,'strip',Z,-X)
            if L.hi:
                L.pin((6,-168,83),11,9,Iron,Z,9)
                L.pipe([(6,-168,95),(7,-165,111),(26,-149,126),(54,-98,140),(53,-51,151)],2.6,Rubber,6)
                L.pipe([(-36,-74,161),(91,-78,119),(112,-44,13),(93,78,4),(35,135,6),(12,133,78)],3,Cable,7)
                L.pipe([(-41,111,205),(-85,144,211),(-94,155,376)],3.7,Cable,7)
                for side in (-1,1):
                    L.pin((61,side*33,115),5,9,Sig if side>0 else Tube,X,9)
                    L.box((-34,side*102,176),(15,19,61),Galv)
                for j in range(7):L.pin((-21,-88+22*j,202),3.2,6,Flare if j%3 else Tube,X,7)
    L=g.piece('Manuals','Fittings','Equipment','FlankR')
    with L.at((2197,1372,DECK),angles=(0,0,87)):
        desk(L,138,287,88)
        L.collider((0,-88,116),(89,92,56))
        if L.mid:
            radio(L,(-20,-93,88))
            L.rect((3,45,88.3),111,135,'chart',Z,-X)
            manual(L,(25,-21,89),17)
            if L.hi:
                lampArm(L,(-50,126,88))
                L.pin((-55,-75,100),4.1,67,Iron,Z,9)
                L.pipe([(-33,-56,121),(-15,-29,115),(43,-14,91),(49,54,93)],2.6,Cable,6)
                L.box((31,85,91),(53,6,3),Pale,angles=(0,0,-36))
                L.box((28,76,108),(3,3,36),Saffron)
                L.pin((24,71,88),11,16,SlateBlue,Z,11)
                for j in range(5):L.box((-21,-12,12+13*j),(74,65,11),Slats,2)

def stores(g):
    # Individually destructible storage rows line two of the lower casemates.
    for i,(center,yaw,where) in enumerate([((-2150,-2327,0),45,'FloorL'),((128,-2771,0),90,'FloorL'),
                                          ((-1014,2766,0),-90,'FloorR'),((2373,524,0),90,'GateFloor')]):
        L=g.piece('Store'+str(i),'Fittings','Equipment',where)
        with L.at(center,angles=(0,0,yaw)):
            L.collider((0,0,108),(81,318,216))
            L.collider((0,214,44),(84,93,88))
            if L.far:
                L.box(O+Z*104,(81,318,208),Kelp)
                L.box((0,211,42),(83,96,81),Slats)
                continue
            for y in [-154,-3,154]:
                for x in (-37,37):L.box((x,y,107),(6,7,214),Marine)
            for j in range(4):
                z=14+62*j
                L.box((0,0,z),(84,319,7),Kelp)
                if L.hi:L.box((0,0,z+4),(78,311,5),plank(L))
            for j in range(3):
                for k in range(4):
                    if (i+j*3+k*2)%7==3:continue
                    y=-111+k*74;z=22+62*j
                    if j==2 and k==1 and i%2==1:
                        radio(L,(3,y,z))
                    elif j==1 and k==3 and i%2==0:
                        for f in range(7):
                            L.box((0,y-27+f*8,z+17),(35,7,34),[Marine,Pale,Iron,Chip][f%4])
                    else:
                        m=Bow if (j+k+i)%3 else Slats
                        L.box((2,y,z+22),(68,66,44),m)
                        if (j+k)%2:L.rect((36.4,y,z+24),47,19,'gear')
                        if L.hi:
                            L.box((0,y,z+42),(73,69,7),Marine if (j+k+i)%3 else Slats)
                            for d in (-1,1):L.box((37,y+d*23,z+20),(5,5,39),Bar)
            L.box((0,212,43),(83,97,86),Slats)
            if L.hi:
                for y in (178,245):L.box((0,y,44),(87,11,89),Bow)
                L.rect((42,212,44),46,19,'gear')
                manual(L,(0,212,88),23)
                for s in (-1,1):L.beam((-39,s*146,14),(-39,-s*146,193),5,6,Iron)
