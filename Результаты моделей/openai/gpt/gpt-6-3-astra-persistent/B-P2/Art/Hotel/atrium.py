"""Reception, restaurant, lobby, terrazzo planters and a hurried evacuation."""
from arrival import *

def fronds(L,p,r,tall):
    if L.far:return
    Soil=orig('soil',.91,.02,.72)
    leaves=[paint(c,.67,.05,.41,'leaf') for c in ('547553','7e9354','467057','7a7542','95925b')]
    with L.at(p):
        L.lathe(O,[(0,r*.7),(17,r*.81),(r*1.21,r),(r*1.32,r)],IVORY,L.pick(11,7,5),flat=True)
        L.disc(Z*(r*1.32+.17),r*.87,Soil,Z,L.pick(11,7,5),up=X)
        h=r*1.32
        if tall:
            L.pin(Z*h,r*.27,r*1.81,VENEER,Z,8)
            h+=r*1.79
        count=L.pick(15 if tall else 10,7,4)
        t=np.linspace(0,1,L.pick(6,3,2))[:,None]
        for j in range(count):
            angle=j*2.399+.73
            e=az(angle);d=az(angle+pi*.5)
            f=(j+.5)/count
            length=r*(2.03 if tall else 1.49)*(.86+.23*sin(j*4.9))
            base=Z*h+t*e*(.23+f*.79)*length
            base+=Z*t*length*(1.18-f*.44-(.24+.77*f)*t*t)+d*(sin(4.3*j)*length*.16)*t*t
            width=d*(1.31 if tall else 1)*r*(.031+.171*np.sin(pi*t))
            m=leaves[j%len(leaves)]
            L.panel([base-width,base+width],m,Z,fade(m,.8) if L.hi else None,shift=.3)
def pedestal(L,x,y,z,c):
    L.box((x,y,z+6),(56,56,11),LEAD)
    L.pin((x,y,z+9),7,61,MID,Z,L.pick(7,4,3))
    L.box((x,y,z+75),(123,116,11),c,L.pick(3,0,0))
def cafechair(L,p,yaw,c,tipped=False):
    with L.at(p,angles=(79 if tipped else 0,0,yaw)):
        L.box((0,0,47),(53,47,9),c)
        if L.hi:
            L.box((-22,0,72),(11,52,39),c,3,angles=(0,-9,0))
            for x in [-17,17]:
                for y in [-18,18]:
                    L.beam((x*1.29,y*1.14,1),(x,y,46),4,4,GOLDMETAL)
        else:
            L.box((-22,0,68),(9,53,47),c)
            L.box((0,0,21),(32,34,41),VENEER)
def service(L,p,seat=0):
    with L.at(p,angles=(0,0,seat)):
        L.pin(O,14,2,CREAM,Z,10)
        L.disc(Z*2.4,11,WHITE,Z,9,up=X)
        if L.hi:
            L.pin((14,18,0),5,12,PALE,Z,7)
            L.disc((14,18,12.4),4,TRAVEL,Z,7,up=X)
            L.box((-3,-21,1),(24,9,2),TOWEL)
            L.box((-5,-23,3),(18,2,2),ALLOY)
            L.box((-5,-18,3),(22,2,2),ALLOY)
def reception(g):
    L=g.piece('Mural')
    with L.at((317,1056,0)):
        L.solid(-24,18,-457,459,0,414,BRICK)
        L.box((14,0,237),(27,892,232),GOLDMETAL)
        L.skin((28,0,238),876,219,'mural')
        if L.mid:
            L.box((49,0,379),(82,924,24),VENEER)
            L.box((62,0,364),(23,882,8),CANDLE)
            L.box((37,0,69),(68,881,97),VENEER)
            L.box((56,0,115),(69,902,8),IVORY)
            for s in (-1,1):
                L.box((23,441*s,213),(47,26,415),COAST)
                L.box((33,447*s,236),(37,14,414),COPPER)
                if L.hi:
                    L.box((-25,s*248,168),(18,158,228),VENEER)
                    L.skin((-35,s*248,168),138,208,'ad' if s>0 else 'bell',-X)
            if L.hi:
                for i in range(-14,15):
                    y=i*29
                    L.box((76,y,69),(13,8,83),COFFEE)
                for i in range(-12,13):
                    y=i*35
                    L.box((71,y,385),(42,8,59),VENEER)
                # Key cubbies and a paper ledger sit under the mural.
                for s in (-1,1):
                    L.box((79,s*211,79),(16,89,73),PLUM)
                    L.skin((88,s*211,79),82,69,'keys')
    A=g.piece('Counter','Fittings','Equipment')
    with A.at((754,1063,0)):
        A.collider((0,0,56),(124,757,112))
        A.collider((-103,-323,53),(151,96,106))
        A.box((0,0,53),(112,752,105),VENEER)
        A.box((0,0,108),(142,781,15),FLOOR,A.pick(3,0,0))
        A.box((-107,-325,55),(154,104,101),COAST)
        A.box((-109,-325,106),(172,119,15),FLOOR)
        if A.mid:
            A.box((57,0,59),(11,742,71),COAST)
            A.box((55,0,11),(12,756,19),PLUM)
            framepanel(A,(69,0,64),269,62,ink('lobby',.35),X,GOLDMETAL,4,9)
            if A.hi:
                for s in (-1,1):
                    for y in range(168,361,18):
                        A.box((67,s*y,59),(8,9,74),VENEER)
                    A.box((75,362*s,56),(14,24,94),GOLDMETAL)
                # Brass service bell and a period room telephone.
                A.lathe((42,16,115),[(0,13),(4,13),(6,11),(13,8),(14,4),(18,3)],GOLDMETAL,13,flat=True)
                A.box((2,-85,123),(38,33,16),PLUM,3)
                A.box((2,-85,134),(23,48,8),DARK,3)
                for y in (-104,-66):A.box((3,y,131),(27,14,13),LEAD,3)
                A.pipe([(8,-106,135),(14,-125,121),(27,-108,119),(33,-97,119),(18,-87,119)],1.5,DARK,5)
                for x,y,a in [(6,-176,17),(14,126,-24),(13,239,8),(-34,283,15)]:
                    with A.at((x,y,116),angles=(0,0,a)):
                        A.skin(Z*.4,33,43,REG,Z,-X)
                        A.box((6,14,1),(17,1.7,1.8),WHEAT)
                A.box((-22,39,127),(46,53,21),COFFEE,2)
                A.skin((-22,39,138),45,39,REG,Z,Y)
                A.pin((33,-253,116),9,22,GOLDMETAL,Z,8)
                for j in range(5):A.rod((33,-253,123),(27+j*3,-249,152+4*sin(2*j)),1.2,COAST,5)
                shade_lamp(A,(-22,339,116),CANDLE)
    A=g.piece('Keys','Fittings','Equipment')
    with A.at((367,1570,0)):
        A.solid(-69,68,-45,72,0,221,VENEER)
        A.box((54,16,151),(39,127,144),PLUM)
        A.skin((74,16,151),120,127,'keys')
        if A.hi:
            for j in range(6):A.box((77,14,88+j*25),(12,128,4),GOLDMETAL)
            A.box((8,13,226),(154,147,13),WHEAT)
            A.box((-39,89,126),(13,26,71),DEEP)
            for z in [81,138,196]:A.box((-53,76,z),(14,13,22),GOLDMETAL)
    g.light('Counter',(695,1100,278),665,True)
def salon(g):
    L=g.piece('Lounge','Fittings','Equipment')
    with L.at((-754,1022,0)):
        if L.hi:L.skin((0,0,.8),751,829,'emerald',Z,Y)
        for t in (1,-1):
            with L.at((t*267,0,0),angles=(0,0,0 if t==-1 else 180)):
                L.collider((0,0,51),(123,453,102))
                L.box(Z*21,(117,449,41),VENEER)
                L.box((-43,0,73),(33,439,63),PEACOCK)
                if L.mid:
                    for j in range(4):
                        L.box((19,(j-1.5)*106,54),(85,103,23),PEACOCK,L.pick(7,0,0))
                    for s in (-1,1):
                        L.box((0,s*214,63),(106,29,53),WHEAT)
                        if L.hi:
                            pillow(L,(-12,s*139,89),37,s*26)
                            L.box((1,s*214,92),(107,33,10),VENEER,1.6)
                if L.hi:
                    localp=(t*28,219,66)
                    L.box((0,0,12),(121,461,17),GOLDMETAL)
        L.collider((0,0,27),(107,222,54))
        L.box((0,0,25),(67,150,46),PLUM)
        L.box((0,0,51),(113,232,13),FLOOR)
        if L.hi:
            for i in range(4):book(L,(13,36,58+i*5),[VENEER,PLUM,COAST,TEAL][i],7+i*10)
            L.skin((-6,-33,58.4),38,57,REG,Z,Y)
            L.lathe((-22,79,56),[(0,16),(23,19),(45,11),(51,11)],MINT,11)
    A=g.piece('Planters','Fittings','Concrete')
    for p,r,h in [((943,1547,0),56,True),((-1138,474,0),51,True),((1032,-358,0),44,False),((-1111,1557,0),57,False)]:
        A.collider(v(p)+Z*r*.6,(1.8*r,1.8*r,1.31*r))
        if A.far:A.box(v(p)+Z*34,(97,91,67),CAST)
        else:fronds(A,p,r,h)
    L=g.piece('Sunburst','Fittings','Steel','Floor1B')
    g.light('Sunburst',(131,0,256),755,True)
    with L.at((124,0,0)):
        L.collider((0,0,346),(354,354,121))
        if L.far:
            L.pin(Z*318,149,59,PLUM,Z,6)
            return
        L.pin(Z*339,16,89,COFFEE,Z,10)
        L.pin(Z*398,33,26,MICA,Z,11)
        L.pin(Z*329,37,29,GOLDMETAL,Z,11)
        # Three staggered radial tiers of elliptical milk-glass shades.
        for j in range(L.pick(16,8,5)):
            t=j*tau/L.pick(16,8,5)
            u=az(t)
            extent=141 if j%2==0 else 107
            p=u*extent+Z*(323+24*sin(4*t))
            L.rod(u*17+Z*342,p,3.8,GOLDMETAL,6)
            L.oval(p,(17,17,27),GLOW if j%5 else MILK,L.pick(9,5,4),L.pick(5,3,2))
            if L.hi:
                L.pin(p+Z*18,11,12,GOLDMETAL,Z,7)
                if j%2==0:L.rod(p+Z*18,u*extent+Z*424,1.4,ALLOY,5)
        if L.hi:
            for r in (57,73):L.latheRing(Z*345,r,4,GOLDMETAL,23,Z)
            L.oval(Z*307,(38,38,36),GLOW,12,7)
def cart(L,p,yaw):
    with L.at(p,angles=(0,0,yaw)):
        L.collider((0,0,67),(174,89,134))
        L.box(Z*21,(172,91,16),VENEER)
        if L.far:
            L.box(Z*69,(160,81,91),TERRA)
            return
        for s in (-1,1):
            for d in (-1,1):
                L.pin((73*s,35*d-5,11),11,9,RUBBER,Y,7)
                L.pin((73*s,35*d-7,11),6,14,GOLDMETAL,Y,6)
            L.pipe([(77*s,-37,31),(77*s,-37,124),(74*s,0,175),(77*s,37,124),(77*s,37,31)],4.4,GOLDMETAL,L.pick(7,4,3))
        L.rod((-76,0,175),(76,0,175),4.4,GOLDMETAL,6)
        for q,a,m,t in [((-34,1,29),13,COAST,False),((32,0,29),23,TRAVEL,True),((-32,6,66),-7,PLUM,False)]:
            luggage(L,q,a,m,t,False)
        if L.hi:
            L.pin(Z*173,11,16,COFFEE,Z,9)
            L.oval(Z*194,(12,12,13),GOLDMETAL,8,5)
def evacuation(g):
    L=g.piece('Baggage','Fittings','Equipment')
    cart(L,(996,526,0),-8)
    cart(L,(-591,-311,0),29)
    poses=[((930,373,0),19,TRAVEL,False),((810,277,0),-14,MOSS,True),((1131,383,0),26,WINE,False),
           ((-862,-412,0),43,TRAVEL,True),((-491,-232,0),61,COAST,False)]
    for p,y,c,t in poses:luggage(L,p,y,c,t)
    if L.hi:
        for i in range(24):
            p=L.r.choice([(-441,-329),(819,414)])
            with L.at((p[0]+L.r.uniform(-136,126),p[1]+L.r.uniform(-136,97),.97+.026*i),angles=(0,0,L.r.randint(0,180))):
                L.skin(O,23,36,REG if i%2 else 'paper',Z,Y)
    A=g.piece('Check','Fittings','Steel')
    with A.at((897,-794,0),angles=(0,0,-13)):
        # Folded guest lists sit beside a military evacuation notice stand.
        A.collider((0,0,94),(76,261,188))
        A.box(Z*122,(17,251,139),PLUM)
        A.skin((9,0,150),223,54,'rescue')
        A.skin((-9,0,124),221,106,'way',-X)
        if A.mid:
            for y in (-104,104):
                A.box((0,y,14),(83,27,28),LEAD)
                A.box((0,y,99),(21,19,198),VENEER)
            for j in range(4):
                A.skin((10,(j-1.5)*44,88),37,49,REG)
        if A.hi:
            for y in (-88,-42,7,59):
                A.pin((11,y,111),3,3,WHEAT,X,6)
            A.box((0,0,194),(24,263,18),GOLDMETAL)
    g.light('Check',(595,-745,231),493,True)
def restaurant(g):
    for s in (-1,1):
        L=g.piece('Eating'+label(s),'Fittings','Equipment')
        for j,(x,y) in enumerate([(506,-901),(472,-1316),(906,-1266)]):
            p=(x*s,y,0)
            a=(j-1)*11*s
            with L.at(p,angles=(0,0,a)):
                L.collider((0,0,46),(153,227,92))
                if L.far:
                    L.box((0,0,44),(116,198,85),VENEER)
                    continue
                pedestal(L,0,0,0,FLOOR)
                for t in (-1,1):
                    if j==2 and t==1:
                        cafechair(L,(-14,t*103,29),71,TRAVEL,True)
                    else:cafechair(L,(4,t*88,0),-t*90,[COAST,CLAY,WINE][(j+t)%3])
                    if L.hi:service(L,(7,t*36,81),-90*t)
                if L.hi:
                    if j==0:
                        L.lathe((-31,-9,81),[(0,9),(16,13),(31,7),(37,7)],TILE,9)
                        for i in range(5):L.rod((-31,-9,118),(-23+i*3,-11+i*2,139+9*sin(i)),1.2,GRASS,5)
                    else:L.skin((24,7,81.1),29,36,'menu',Z,Y)
    L=g.piece('Buffet','Fittings','Equipment')
    with L.at((589,-1756,0),angles=(0,0,90)):
        L.solid(-88,113,-324,311,0,94,VENEER)
        L.box((22,0,95),(231,673,16),FLOOR)
        L.collider((-63,0,175),(59,623,168))
        L.box((-79,0,176),(36,615,169),TILE)
        if L.mid:
            for y in (-199,0,199):
                L.box((91,y,72),(71,186,61),COAST)
                L.skin((128,y,73),143,42,'buffet' if not y else 'room')
                L.box((64,y,118),(126,166,21),MID)
                L.box((54,y,137),(126,156,22),ALLOY)
                L.box((61,y,152),(44,61,9),GOLDMETAL)
            for y in (-293,293):L.pin((91,y,101),7,121,ALLOY,Z,7)
            L.box((64,0,226),(147,652,28),COFFEE)
            L.box((66,0,211),(63,583,9),CANDLE)
            framepanel(L,(-38,0,246),118,118,'menu',X,GOLDMETAL,5,27)
            if L.hi:
                for i in range(7):
                    y=154+19*i
                    L.pin((19,y,106),8,51,CREAM,Z,8)
                    L.pin((19,y,156),9,7,CLAY,Z,7)
                for j in range(8):
                    L.pin((54,-281,104+j*3),17,2,CREAM,Z,12)
                for y in (-194,196):framepanel(L,(-49,y,181),134,73,'emerald',X,MID,5,24)
    g.light('Buffet',(536,-1501,271),463,True)
    P=g.piece('Power','Fittings','Equipment')
    with P.at((-898,-1747,0),angles=(0,0,90)):
        P.solid(-83,61,-178,133,0,139,GRASS)
        P.solid(-63,66,139,250,0,88,MOSS)
        P.collider((-51,-17,192),(52,255,109))
        if P.mid:
            P.box((-51,-17,188),(44,253,113),LEAD)
            P.box((1,-22,141),(153,314,17),GRASS)
            for i,y in enumerate([-139,-39,64]):
                P.box((64,y,79),(12,93,93),TEAL)
                P.skin((71,y,78),76,37,'crate' if not i else 'rope')
                P.skin((-27,y,201),89,51,'fan' if i else 'crate')
            P.box((69,196,45),(12,81,78),VENEER)
            if P.hi:
                for s in (-1,1):
                    P.pipe([(67,142*s,16),(67,142*s,152),(-63,142*s,152),(-63,142*s,16)],6,ALLOY,7)
                    P.pin((69,66*s,105),6.1,8,WARN if s==1 else LED,X,7)
                P.pipe([(-58,-89,236),(-44,-212,199),(-66,-259,133),(-69,-274,11),(-56,-279,4),(-33,-312,5)],4,RUBBER,7)
                for y in (-23,114,208):P.box((66,y,59),(14,11,129),DARK)
                P.box((7,223,105),(61,56,18),STEEL)
                P.pin((9,223,110),11,9,CLAY,Z,8)

def interior(g):
    reception(g);salon(g);evacuation(g);restaurant(g)
