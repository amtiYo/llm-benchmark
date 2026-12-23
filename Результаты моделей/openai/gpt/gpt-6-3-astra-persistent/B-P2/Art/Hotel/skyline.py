"""Hotel roof garden, mid-century lettering, pavilion and extraction deck."""
from guestroom import *
FROST=paint('ffefce',.41,.21,.33,'metal',glow=.55)
TARNISH=orig('patina',.61,.39,.62)
SHELL=paint('f0d7b4',.66,.08,.51)
SUN=paint('f6aa47',.42,.24,.31,'metal',glow=.39)

def capglyph(L,ch):
    """Stencil capitals on a rolled bronze and teal sign."""
    def stem(a,b,h=20):
        L.beam((7,-a[0],a[1]),(7,-b[0],b[1]),h,18,FROST,0,normal=X)
    def loop(cx,cy,r):
        angle=bay(-pi*.5,pi*.5,L.pick(11,5,3))
        path=xyz(-2,-cx-(r+10)*np.cos(angle),cy+(r+10)*np.sin(angle))
        inset=xyz(0,20*np.cos(angle),-20*np.sin(angle))
        L.stripbox(path,inset,18*X,[ALLOY,FROST,FROST,FROST])
    if ch=='I':stem((0,-81),(0,81),24)
    if ch=='A':
        stem((-59,-79),(-7,76),22)
        stem((59,-79),(7,76),22)
        stem((-39,-24),(39,-24),19)
        stem((-13,72),(13,72),21)
    if ch=='M':
        for s in (-1,1):
            stem((s*61,-81),(s*61,81),23)
            stem((s*54,72),(0,-11),21)
        stem((-7,-9),(7,-9),21)
    if ch in ('R','B','L'):stem((-51,-81),(-51,81),23)
    if ch in ('R','B'):
        stem((-48,71),(12,71));stem((-48,0),(12,0));loop(12,35.5,35.5)
        if ch=='B':stem((-48,-71),(12,-71));loop(12,-35.5,35.5)
        if ch=='R':stem((3,-3),(56,-77),22)
    if ch=='L':stem((-48,-71),(56,-71))
def crestsign(g):
    L=g.piece('Neon','Fittings','Steel','Floor5B',True)
    with L.at((719,0,ROOFZ)):
        L.collider((0,0,201),(73,1862,304))
        L.box((0,0,222),(62,1845,236),PLUM)
        for y in (-815,-374,374,815):L.box((-13,y,59),(58,48,121),MID)
        if L.far:
            L.skin((32,0,216),1813,234,ink('title',.24))
            return
        L.box((30,0,223),(13,1792,222),DEEP)
        for z in [111,327]:
            L.box((19,0,z),(84,1858,17),GOLDMETAL)
            if L.hi:L.box((61,0,z),(6,1855,7),SUN)
        for j,ch in enumerate('MIRALBA'):
            with L.at((40,573-j*191,224),angles=(-7 if j==5 else 0,0,0)):capglyph(L,ch)
        for s in (-1,1):
            L.skin((38,s*796,228),165,173,ink('room',.23))
            L.box((19,s*922,219),(84,16,222),GOLDMETAL)
            if L.hi:
                for y in (159,605,818):
                    L.beam((-72,y*s,61),(-18,y*s,311),11,9,ALLOY)
                    L.box((-31,y*s,201),(23,19,284),MID)
                for z in (147,283):L.box((-34,450*s,z),(19,907,11),STEEL)
                for j in range(3):
                    y=270*j+113
                    a=np.linspace(0,1,7)
                    L.pipe(xyz(-46-np.sin(pi*a)*17,s*(y+270*a),143-81*np.sin(pi*a)),2.7,DARK,5)
                for j in range(5):L.pin((57,913*s,134+44*j),4,7,FROST,X,7)
    # Distinct beacon crosses are small enough to leave the arrival area clear.
    for a in range(4):
        p=v(HELIPAD)+az(a*pi/2+pi/4)*916
        if L.mid:
            L.pin(p,14,9,CLAY,Z,9)
            L.pin(p+Z*8,9,13,WARN,Z,8)
            L.pin(p+Z*21,10,4,ALLOY,Z,8)
def rooftop(g):
    # The restaurant is set back on the final level. The eastern promenade
    # continues uninterrupted along outer glass and sliding shutters.
    for i,(ya,yb) in enumerate([(-1900,-380),(-380,380),(380,1900)]):
        key='Sky'+str(i)
        L=g.piece(key,parent=floorname(4,(ya+yb)*.5))
        G=g.piece('Glass'+key,'Pane','Glass',key)
        center=.5*(ya+yb);w=yb-ya
        with L.at((623,center,ZONES[4])),G.at((623,center,ZONES[4])):
            L.solid(-24,17,-w*.5,w*.5,273,328,IVORY)
            for s in (-1,1):
                a,b=sorted([s*w*.5,s*(w*.5-29)])
                L.solid(-27,37,a,b,0,273,BRICK)
                a,b=sorted([s*(w*.5-30),s*161])
                L.solid(-28,17,a,b,0,47,IVORY)
                glass(L,G,a,b,46,271,max(1,round((b-a)/166)),True)
                if L.mid:
                    L.box((25,(a+b)*.5,44),(33,b-a,9),TERRA)
                    L.box((33,s*162,136),(61,18,269),VENEER)
                    if i!=1:
                        for y in np.linspace(a+15,b-15,L.pick(5,2,2)):
                            L.box((45,y,137),(42,11,266),WHEAT)
            if L.mid:
                L.box((12,0,312),(103,w-54,17),GOLDMETAL)
                if i==1:
                    framepanel(L,(33,0,298),216,49,ink('terrace',.22),base=PLUM,depth=19)
                    framepanel(L,(-31,0,298),216,49,ink('terrace',.22),-X,PLUM,depth=19)
                if L.hi:
                    L.box((17,0,260),(63,391,13),LEAD)
                    L.box((36,0,251),(27,369,8),CANDLE)
                if i!=1 and L.hi:
                    curtain(L,-42,-w*.5+49,-295,8,247,BLIND)
    for s in (-1,1):
        L=g.piece('Pergola'+label(s),'Fittings','Steel',floorname(4,s*1620),True)
        with L.at((0,0,ZONES[4]),angles=(0,0,0 if s==1 else 0)):
            y=s*1327
            L.hit(641,1291,y-493,y+493,262,282)
            L.box((936,y,269),(656,1012,26),VENEER)
            for x in (696,1201):
                for yy in (y-434,y+434):
                    L.solid(x-16,x+16,yy-16,yy+16,0,267,COAST)
            if L.mid:
                for d in (-1,1):L.box((937,y+d*489,254),(691,29,44),VENEER)
                for x in np.linspace(683,1217,L.pick(12,4,2)):L.box((x,y,286),(22,1006,28),VENEER)
                if L.hi:
                    u,t=np.meshgrid(np.linspace(0,1,17),np.linspace(0,1,7))
                    p=xyz(1291+6*np.cos(17*u+2.7*t),y+981*(u-.5),277-68*t+4*np.sin(23*u))
                    L.panel(p,BAND,X,BAND,shift=.4)
                    for d in (-1,1):
                        L.pin((915,y+d*188,218),2,44,ALLOY,Z,6)
                        L.oval((915,y+d*188,211),(17,17,17),CANDLE,8,4)
        A=g.piece('SkyBench'+label(s),'Fittings','Equipment',floorname(4,s*1590))
        with A.at((1011,1451*s,ZONES[4])):
            A.collider((39,5,42),(109,337,84))
            A.box((81,0,43),(58,341,82),COAST)
            if A.mid:
                A.box((26,0,33),(81,343,37),VENEER)
                for j in range(4):A.box((31,(j-1.5)*82,56),(77,78,19),[TABAC,PEACOCK][j%2],A.pick(5,0,0))
                if A.hi:
                    for side in (-1,1):pillow(A,(76,112*side,72),27,21*side)
            A.collider((-127,14,34),(68,135,68))
            A.box((-127,14,63),(71,141,12),VENEER)
            A.box((-127,14,29),(25,91,58),TARNISH)
            if A.hi:
                A.pin((-118,45,68),11,4,WHITE,Z,9)
                A.pin((-118,45,72),7,13,CREAM,Z,9)
                book(A,(-131,-31,68),PLUM,9)
    # One enclosed service lift head and a pair of roof cooling units.
    L=g.piece('MotorRoom','Wall','Concrete','Floor5A')
    with L.at((-944,-1442,ROOFZ)):
        L.solid(-246,247,-293,290,0,245,IVORY)
        L.box((0,0,246),(529,635,35),CAST)
        if L.mid:
            L.box((0,0,266),(511,625,13),ROOF)
            for j in range(3):
                x=-146+146*j
                L.box((x,293,149),(127,16,94),DARK)
                if L.hi:
                    for i in range(7):
                        L.box((x,305,113+12*i),(111,18,6),ALLOY,angles=(21,0,0))
            L.box((253,-65,114),(17,195,226),COAST)
            L.box((264,-66,144),(8,136,54),TARNISH)
            L.skin((269,-66,144),127,46,'rope',X)
            if L.hi:
                L.box((267,6,104),(9,37,8),GOLDMETAL)
                for y in [-251,-219,175]:
                    L.pipe([(309,y,6),(298,y,237),(274,y,275),(106,y,279)],8,ALLOY,7)
                L.pin((133,-72,274),47,61,STEEL,Z,9)
                L.pin((133,-72,331),59,13,LEAD,Z,11)
                L.box((172,233,324),(93,83,111),TEAL)
                L.pin((172,233,376),7,69,ALLOY,Z,8)
                L.pin((172,233,439),11,15,WARN,Z,8)
    A=g.piece('Air','Fittings','Steel','Floor5C',True)
    with A.at((-932,1429,ROOFZ)):
        for y in (-142,122):
            A.solid(-146,145,y-93,y+93,0,146,MID)
            if A.mid:
                A.box((0,y,147),(311,203,13),CREAM)
                for x in (-75,75):
                    A.skin((x,y,154),124,124,'fan',Z,Y)
                    if A.hi:
                        A.latheRing((x,y,159),65,3.8,ALLOY,14)
                        for j in range(6):A.box((x-46+16*j,y+98,66),(7,16,106),LEAD)
                A.box((148,y,64),(9,163,91),TARNISH)
                if A.hi:
                    for z in range(31,111,12):A.box((156,y,z),(14,153,7),ALLOY)
                    A.skin((168,y,69),107,45,'crate',X)
        if A.hi:
            for x in [-96,-35,7,92]:
                A.pipe([(x,-236,54),(x,-293,53),(x,-308,37),(x,-308,6)],8.7,Iron,7)
    # Elevator machine house has no passenger shaft. The exposed stairs make
    # both approaches readable from the roof and the outside balconies.
    for s in (-1,1):
        name='Crown'+label(s)
        L=g.piece(name,'Roof','Concrete','Landing'+label(s)+'5')
        with L.at((0,0,ROOFZ),angles=(0,0,0 if s==1 else 180)):
            L.plate(wingpath(),325,37,ROOF,tile=562)
            L.hit(-824,824,1900,2643,288,325)
            for x in (-739,739):
                for y in (1942,2576):L.solid(x-24,x+24,y-31,y+31,0,294,IVORY)
            if L.mid:
                L.box((0,1911,277),(1619,64,42),IVORY)
                L.box((0,1893,276),(874,54,39),PLUM)
                L.skin((0,1864,277),719,40,'rescue',-Y)
                for x in (-744,744):
                    L.box((x,2266,144),(22,473,289),BRICK)
                for x in np.linspace(-657,657,L.pick(15,7,5)):
                    L.box((x,2671,182),(31,31,210),TERRA)
                if L.hi:
                    for x in (-446,366):
                        L.box((x,2244,287),(147,39,9),LEAD)
                        L.box((x,2244,279),(131,23,9),CANDLE)
                    for y in np.linspace(1945,2598,11):L.box((0,y,328),(1396,17,7),MICA)
            # Side panels on the cap close the space between the posts.
            for x in (-744,744):L.hit(x-24,x+24,1942,2576,0,289)
            L.hit(-736,736,2651,2687,81,288)
    crestsign(g)
