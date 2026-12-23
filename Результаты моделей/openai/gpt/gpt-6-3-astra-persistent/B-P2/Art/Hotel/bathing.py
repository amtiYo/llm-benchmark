"""Drained 25-yard lido and the former bandstand at its south end."""
from atrium import *

POOL_WALL=orig('ceramic',.55,.14,.42).tint(.84)
POOL_SURFACE=paint('87c4bd',.76,.11,.44,'ceramic')
SALT_STAIN=paint('aaa58e',.81,.06,.52,'quay')
LIDO=orig('deck',.71,.04,.58)
RESCUE=paint('e85e37',.69,.06,.52,'cloth')
DARKTILE=paint('2c465c',.41,.03,.35,'ceramic')
GAUZE=cloth('dac887')

def coping(L,x,y,normal,width):
    # Local +X is the dry face looking into the basin.
    with L.at((x,y,0),angles=(0,0,normal)):
        if L.far:
            L.rect((1,0,65),width,124,TILE)
            return
        n=ceil(width/L.pick(277,711,1501))
        for i in range(n):
            t=width*((i+.5)/n-.5)
            L.skin((1,t,58),width/n,118,POOL_WALL)
            if L.hi:
                L.skin((1.7,t,83),width/n,9,DARKTILE)
                L.skin((1.6,t,23),width/n,7,TEAL)
                if width>1510 and i%3==1:
                    L.pin((1,t,46),12,2,LEAD,X,9)
                    L.pin((3,t,46),9,2,CREAM,X,10)
                    L.disc((5.5,t,46),7,MILK,X,8)
        L.box((-7,0,121),(23,width,15),IVORY)
        if L.hi:
            L.box((-21,0,127),(12,width,3),DARK)
            for i in range(-int(width/46),int(width/46)+1):
                L.box((-21,i*23,128),(13,6,6),MID,skip=[-3])
            L.box((-52,0,127),(11,width,2),TILE,skip=[-3])
            if width<1400:
                for t in range(-460,536,308):
                    L.skin((2,t,59),14,119,COAST)
                    L.skin((2,t,74),67,13,COAST)
def gardens(g):
    L=g.piece('GardenGrade','Deck')
    L.tile((-1560,-1250,-2220,2220),0,61,QUAY,tile=424)
    L.tile((-2430,-1250,2220,2638),0,67,QUAY,tile=429)
    R=g.piece('Swim','Deck')
    R.tile((-3240,-1960,-1160,1160),0,56,TILE,tile=392)
    if R.mid:
        for i in range(-2,3):
            x=-2600+i*273
            R.skin((x,0,.61),14,2016,DARKTILE,Z,Y)
            for t in (-1,1):
                R.skin((x,t*1004,.91),114,14,DARKTILE,Z,Y)
                if i%2==0 and R.hi:
                    R.skin((x-86,t*995,.73),49,65,LEAD,Z,Y)
                    for j in range(7):
                        R.skin((x-86,t*995-26+j*9,1.21),42,4,ALLOY,Z,Y)
        R.skin((-2600,0,1.43),997,249,'mural',Z,X)
        if R.hi:
            for x in (-2726,-2474):R.skin((x,0,1.52),1004,4,GOLDMETAL,Z,X)
            # Faded mineral line and handfuls of small chips in the corners.
            for j in range(84):
                x=R.r.choice([-3184,-2986,-2186,-2022])
                y=R.r.choice([-972,-821,782,973])
                p=(x+R.r.uniform(-37,47),y+R.r.uniform(-91,116),R.r.uniform(.76,2.2))
                R.box(p,(R.r.uniform(6,19),R.r.uniform(4,17),R.r.uniform(2,7)),
                      R.r.choice([MICA,IVORY,CAST,DARKTILE,TILE,SALT_STAIN]),angles=(8,9,j*137),skip=[-3])
    for key,bounds,wall in [
        ('Sunwalk',(-1960,-1560,-1160,1160),(-1960,0,180,2320)),
        ('Viewwalk',(-3675,-3240,-1160,1160),(-3240,0,0,2320)),
        ('DeckN',(-3675,-1560,1160,2220),(-2600,1160,-90,1280)),
        ('DeckS',(-3675,-1560,-2220,-1160),(-2600,-1160,90,1280))]:
        L=g.piece(key,'Deck')
        L.tile(bounds,COURT,187,QUAY,side=CAST,tile=372)
        coping(L,*wall)
        if L.mid:
            x0,x1,y0,y1=bounds
            if key[0]=='D':
                s=1 if key[-1]=='N' else -1
                L.box((-2618,2212*s,99),(2116,21,24),BRICK)
                for x in (-3662,-1572):L.box((x,1690*s,92),(27,1060,24),TILE)
            else:
                x=x0 if key[0]=='V' else x1
                L.box((x,0,94),(11,2320,26),TILE)
    spreads=[
        ('Garden',(-1351,0,0),(-1560,0,COURT),366,'Sunwalk'),
        ('North',(-2095,2490,0),(-2095,2220,COURT),361,'DeckN'),
        ('Basin',(-2230,0,0),(-1960,0,COURT),399,'Sunwalk'),
        ('Vista',(-2970,664,0),(-3240,664,COURT),319,'Viewwalk')]
    for name,p,q,w,parent in spreads:
        g.stairs.append((p,q,w))
        L=g.piece('Flight'+name,'Deck',parent=parent)
        e=v(q)-p
        yaw=degrees(atan2(e[1],e[0]));run=np.linalg.norm(e[:2]);h=e[2]
        with L.at(p,angles=(0,0,yaw)):
            L.collider((run*.5,0,h*.5-16),(run,w,32),rise=h/run)
            if L.far:
                L.face([(0,-w/2,0),(run,-w/2,h),(run,w/2,h),(0,w/2,0)],FLOOR,unit(Z-X*h/run))
            else:
                step=run/7.
                for i in range(7):
                    x=i*step;z=(i+1)*h/7
                    L.skin((x+step*.5,0,z),step,w,FLOOR,Z,Y)
                    L.skin((x,0,z-9),w,18,IVORY,-X,Z)
                    if L.hi:
                        L.box((x+1,0,z-1.6),(6,w,4),TEAL,skip=[1])
                        for s in (-1,1):
                            v1=(x,s*w*.5,z)
                            L.face([v1,(x+step,s*w*.5,z),(x+step,s*w*.5,0),(x,s*w*.5,0)],IVORY,Y*s)
            for s in (-1,1):
                a=v((0,s*(w*.5+7),9));b=a+X*run+Z*h
                L.collider((run*.5,a[1],h*.5+42),(run,13,84),rise=h/run)
                L.beam(a,b,24,44,CAST)
                if L.mid:
                    L.beam(a+Z*75,b+Z*75,7,8,STEEL)
                    for u in (0.,.5,1.):
                        L.box(blend(a,b,u)+Z*41,(8,8,69),ALLOY,skip=[3,-3])
                    if L.hi:
                        L.beam(a+Z*51,b+Z*51,6,7,MID)
                        L.beam(a+Z*21,b+Z*21,19,6,TILE)
                        for u in [0.,1.]:L.pin(blend(a,b,u)+Z*73,6,9,GOLDMETAL,Z,7)
def ring(L,p,yaw):
    with L.at(p,angles=(0,0,yaw)):
        L.collider((0,0,89),(37,96,178))
        L.box((0,0,86),(16,19,174),MID)
        L.box((-7,0,125),(14,79,79),COAST)
        if L.far:return
        L.latheRing((19,0,127),32,9,RESCUE,L.pick(22,9,5),X)
        if L.hi:
            L.latheRing((14,0,126),45,1.2,GAUZE,24,X)
            for i in range(4):
                t=i*pi*.5+.51
                a=np.linspace(t-.17,t+.17,4)
                p=xyz(19,32*np.cos(a),127+32*np.sin(a))
                L.pipe(p,9.73,TOWEL,7)
            L.box((0,0,7),(47,53,14),LEAD)
            L.box((18,0,61),(19,116,29),TERRA)
            L.skin((28,0,61),97,22,'rope')
def decksign(g):
    A=g.piece('Lifering','Fittings','Steel','Sunwalk')
    ring(A,(-1735,-635,COURT),169)
    with A.at((-1686,857,COURT),angles=(0,0,180)):
        A.collider((0,0,96),(52,197,192))
        A.box(Z*141,(15,191,109),LEAD)
        A.skin((8,0,142),181,91,'water')
        A.skin((-8,0,142),181,91,'water',-X)
        for t in (-1,1):
            A.box((0,t*64,56),(11,17,112),MID)
            if A.mid:A.box((0,t*64,11),(54,37,22),CAST)
    A=g.piece('Springboard','Fittings','Steel','Viewwalk')
    with A.at((-3441,-419,COURT)):
        A.collider((0,0,27),(108,127,54))
        A.collider((81,0,81),(424,81,18))
        A.box((0,0,21),(101,121,42),IVORY)
        A.box((81,0,81),(424,81,18),PALE)
        if A.mid:
            A.box((0,0,49),(67,106,38),TEAL)
            A.box((0,0,68),(96,106,18),CAST)
            A.box((81,0,91),(421,79,5),COAST)
            if A.hi:
                for x in range(-118,290,13):A.box((x,0,94),(4,77,2),MINT,skip=[-3])
                for s in (-1,1):
                    A.pipe([(-66,s*58,42),(-66,s*58,134),(-49,s*58,153),(72,s*58,153),
                            (84,s*58,137),(84,s*58,73)],4,ALLOY,7)
                    A.box((31,s*43,83),(125,9,21),TRAVEL)
                    A.pin((12,s*34,91),5,7,STEEL,Z,9)
    ring(A,(-3475,76,COURT),-9)

def parasol(L,p,r,tilt,col,wind,frayed=False):
    with L.at(p):
        L.collider(Z*108,(19,19,216))
        L.collider(Z*259,(r*1.41,r*1.43,31))
        L.box(Z*13,(74,74,26),CAST)
        L.pin(Z*22,5,242,MID,Z,L.pick(10,6,4))
        angle=23+tilt
        with L.at(Z*246,angles=(tilt*.3,tilt,angle)):
            n=12 if not L.far else 8
            for i in range(n):
                if frayed and i in (0,1,5):continue
                a=tau*i/n;b=tau*(i+1)/n
                col0=col if i%2 else GAUZE
                u,t=np.meshgrid(np.linspace(a,b,L.pick(5,2,2)),np.linspace(.019,1,L.pick(5,2,2)))
                ripple=np.sin((u-a)*pi/(b-a))*(1+wind*.18)
                q=t*r*(1-.036*ripple)
                off=np.sin(u*3.1)*t*2.7
                z=53-17*t-42*t*t-7*ripple*t*t+off
                shape=xyz(q*np.cos(u),q*np.sin(u),z)
                L.panel(shape,col0,Z,col0 if not L.far else None,shift=.58)
                if L.hi:
                    L.pipe(shape[:,0]-Z*1.9,1.51,MID,5)
                    L.panel([shape[-1],shape[-1]+Z*(-13+3.1*sin(i*3))],col0,az((a+b)*.5),col0,shift=.36)
                    L.rod(-Z*32,shape[2,0],1.3,ALLOY,5)
            if L.mid:L.pin(-Z*49,4,108,ALLOY,Z,7)
            if L.hi:
                L.pin(Z*51,12,8,GOLDMETAL,Z,9)
                L.pin(-Z*44,10,12,TRAVEL,Z,9)
def lounger(L,p,yaw,m,fold=False,toss=False):
    with L.at(p,angles=(0,0,yaw)):
        L.collider(Z*(34 if fold else 22),(187,69,67 if fold else 44))
        if L.far:
            L.box((0,0,21),(183,72,37),m)
            return
        a=v([-101,0,42 if not fold else 87]);b=v([-31,0,34]);c=v([94,0,31])
        for p,q in [(a,b),(b,c)]:L.beam(p,q,64,11,m)
        for s in (-1,1):
            pts=[a+Y*(34*s),b+Y*(34*s),c+Y*(34*s)]
            if L.hi:
                L.pipe(pts,4,VENEER,6)
                L.beam((-75,s*28,0),(47,s*28,29),9,9,VENEER)
                L.beam((76,s*28,0),(-52,s*28,32),9,9,VENEER)
            else:L.box((0,s*30,14),(138,8,25),VENEER)
        if L.hi:
            L.beam(a+Z*9,blend(a,b,.31)+Z*9,63,12,LINEN,3)
            if toss:
                u,t=np.meshgrid(np.linspace(0,1,6),np.linspace(-1.,1.,14))
                x=-23+83*u+5.9*np.sin(t+u*3)
                y=np.clip(t*57,-41,39)
                z=41+2.9*np.sin(17*u+t)-np.maximum(0,np.abs(t)*57-37)*1.44
                L.panel(xyz(x,y,z),BAND,Z,GAUZE,shift=.39)
def sunchairs(g):
    A=g.piece('Shades','Fittings','Steel','DeckN')
    B=g.piece('Sunloungers','Fittings','Equipment','DeckN')
    for x,y,a in [(-3072,1742,0),(-2489,1788,1)]:
        parasol(A,(x,y,COURT),176,1+a*3,CLARET if not a else PEACOCK,a,frayed=bool(a))
        for t in (-1,1):
            lounger(B,(x+121*t,y+43*t,COURT),-84+9*a+29*t*a,PEACOCK if not a else CLARET,t>0,t<0)
    if B.hi:luggage(B,(-2748,1846,COURT),-63,TRAVEL,False,False)
    C=g.piece('Shade','Fittings','Steel','Viewwalk')
    parasol(C,(-3527,-893,COURT),152,-4,PEACOCK,3)
    lounger(C,(-3517,-684,COURT),23,CLARET,True,True)

def bandstand(g):
    L=g.piece('Club','Wall','Concrete','DeckS')
    with L.at((-2630,-2155,COURT)):
        L.solid(-628,628,-34,19,0,284,IVORY)
        if L.mid:
            L.box((0,24,148),(866,21,224),TILE)
            L.box((0,32,151),(636,23,199),GOLDMETAL)
            L.skin((0,46,149),617,177,'title',Y)
            for s in (-1,1):
                L.box((486*s,39,174),(169,17,272),VENEER)
                L.skin((486*s,48,174),127,251,'bather' if s>0 else 'ad',Y)
            if L.hi:
                for i in range(-19,20):
                    L.box((i*33,-32,122),(16,26,232),TERRA,skip=[3,-3])
                for s in (-1,1):
                    L.box((601*s,-4,146),(43,99,296),TERRA)
                    L.box((601*s,49,133),(21,19,224),CANDLE)
                L.box((0,56,262),(891,32,13),MID)
                L.box((0,57,249),(763,18,12),CANDLE)
        for s in (-1,1):
            L.collider((s*441,336,149),(52,64,298))
            L.box((s*441,336,132),(46,58,264),CAST)
            if L.mid:
                L.box((s*441,336,34),(68,68,67),TILE)
                for t in (-1,1):
                    # The supporting V branches meet the actual shell soffit.
                    x=s*441+84*t
                    f=1-((x-476*s)/238)**2
                    q=376/(711+93*f)
                    z=292+q*68+f*(89+83*q)-24*q*(1-q)
                    L.beam((s*441,336,124),(x,336,z-9),25,41,IVORY)
    # Three cantilevered shells face the water. Raised tips and a lower central
    # valley carry the old bandshell's white fascia into the skyline.
    R=g.piece('Shell','Roof','Concrete','Club')
    with R.at((-2630,-2168,COURT)):
        for i in range(-1,2):
            x=i*476.
            u,t=np.meshgrid(np.linspace(-1,1,R.pick(15,8,5)),np.linspace(0,1,R.pick(6,3,2)))
            f=np.maximum(0,1-u*u)
            y=-27+t*(711+93*f)
            z=292+t*68+f*(89+83*t)-24*t*(1-t)
            p=xyz(x+u*238,y,z)
            R.panel(p,IVORY,Z,IVORY,shift=23)
            for j in (-1,0,1):
                f=1-(2*j/3)**2
                length=711+93*f
                R.collider((x+j*158,-27+length*.5,309+f*131),
                           (length,158,57 if not j else 82),yaw=90,rise=(68+83*f)/length)
            R.grid([p[-1]-Z*32,p[-1]+Z*12],IVORY)
            R.grid([p[0],p[0]-Z*24],CAST)
            for j in (0,-1):R.grid([p[:,j],p[:,j]-Z*26],CAST)
            if R.mid:
                R.grid([p[-1]+Y*3-Z*21,p[-1]+Y*3-Z*9],TILE)
                if R.hi:
                    R.pipe(p[-1]+Y*4-Z*25,4,GOLDMETAL,6)
                    for j in [1,3]:
                        R.stripbox(p[j]-Z*43,Z*22,Y*22,VENEER)
                    for j in (2,7,12):
                        R.beam(p[0,j]-Z*21,p[-1,j]-Z*22,11,11,MID)
                        R.pin(p[3,j]-Z*56,12,32,MID,Z,8)
                        R.disc(p[3,j]-Z*57,10,CANDLE,-Z,7,up=X)
    A=g.piece('Piano','Fittings','Equipment','DeckS')
    with A.at((-2812,-1915,COURT),angles=(0,0,77)):
        A.solid(-37,36,-86,86,0,132,COFFEE)
        A.box((22,0,61),(71,178,42),VENEER)
        A.box((41,0,77),(43,181,15),DARK)
        A.box((49,0,85),(39,159,6),CREAM)
        if A.mid:
            A.box((5,0,137),(89,191,16),VENEER)
            A.box((37,0,113),(16,174,42),PLUM)
            if A.hi:
                # The faded ivory keys and brass sustain pedals survive.
                for j in range(51):
                    y=-77+j*3.
                    A.box((53,y,89),(31,2.83,6),TOWEL if j%7!=2 else VENETIAN,skip=[-1,-3])
                    if j%7 in (0,1,3,4,5):A.box((48,y+1.5,94),(19,1.6,6),RUBBER,skip=[-1,-3])
                for t in (-1,1):
                    A.box((55,86*t,44),(13,15,85),VENEER)
                    A.box((55,86*t,13),(17,18,18),GOLDMETAL)
                    A.pin((41,t*79,117),6,9,GOLDMETAL,X,8)
                for y in (-7,0,7):A.box((43,y,8),(21,6,7),GOLDMETAL)
                A.skin((46,0,114),47,19,'title')
                A.box((36,0,93),(28,87,6),COFFEE)
                A.box((32,0,147),(43,76,3),GAUZE)
                A.skin((34,0,149),41,55,REG,Z,-X)
    with A.at((-2775,-1741,COURT),angles=(0,0,74)):
        A.solid(-24,24,-46,46,0,57,PLUM)
        if A.mid:A.box((0,0,44),(52,97,11),GOLDMETAL)
        if A.hi:A.box((0,0,61),(53,99,13),CLARET,5)
    B=g.piece('Dance','Fittings','Equipment','DeckS')
    for p,yaw in [((-2401,-1843,COURT),69),((-2239,-1967,COURT),124),((-2521,-1956,COURT),201)]:
        with B.at(p,angles=(0,0,yaw)):
            B.collider(Z*59,(83,67,118))
            B.box(Z*64,(77,63,109),PLUM)
            if B.mid:
                B.box((36,0,64),(9,62,107),LEAD)
                B.disc((41,0,82),24,DARK,X,B.pick(13,7,5))
                B.disc((41,0,33),17,DARK,X,B.pick(13,7,5))
                if B.hi:
                    B.latheRing((41,0,82),24,2.8,RUBBER,14,X)
                    B.pin((41,0,82),8,4,ALLOY,X,9)
                    for z in (14,116):B.box((0,0,z),(82,67,7),MID)
                    for y in (-31,31):B.box((17,y,64),(13,8,101),COFFEE)
                    B.box((0,0,123),(13,41,7),DARK)
                    B.pipe([(-26,0,47),(-41,13,34),(-76,44,3),(-37,49,3),(7,61,3)],1.9,DARK,5)
    if B.hi:
        B.pin((-2543,-1683,COURT),23,8,LEAD,Z,8)
        B.pin((-2543,-1683,COURT),3.7,148,MID,Z,8)
        B.rod((-2542,-1683,COURT+136),(-2591,-1679,COURT+161),3.6,DARK,7)
        B.oval((-2595,-1679,COURT+161),(9,6,7),SALT,10,6)
        B.pipe([(-2595,-1679,COURT+158),(-2561,-1679,COURT+109),(-2552,-1683,COURT+36),(-2548,-1659,COURT+3),(-2433,-1654,COURT+3),(-2398,-1731,COURT+3)],1.9,DARK,6)
    g.light('Club',(-2600,-1758,COURT+222),539,True)

def pool(g):
    gardens(g)
    decksign(g)
    sunchairs(g)
    bandstand(g)
def recommendations(g):
    g.trees=[(-3449,-2498,0),(-1896,-2519,0),(-3445,2471,0),(-1269,-2453,0),(1434,2336,0)]
    g.props=[
        ('KitBags',(-2607,926,0),102), ('KitStack',(-2796,759,0),24),
        ('KitDrum',(-3081,-1024,0),0), ('KitDrum',(-3024,-931,0),13),
        ('KitTimber',(-2093,-908,0),46), ('KitDrum',(-2149,-743,0),8),
        ('KitPallet',(-2546,2077,COURT),113),
        ('KitPot',(-3582,1881,COURT),176),('KitPot',(-1644,-1585,COURT),155),
        ('KitBin',(-1734,-1926,COURT),192),
        ('KitBike',(1651,-1197,0),74),
        ('KitBench',(3376,-283,0),184),('KitKiosk',(3397,308,0),180),
        ('KitBench',(3414,-868,0),218),('KitTrash',(3441,627,0),110),
        ('KitPot',(1703,-499,0),-49),
    ]
    g.loot=[
        (949,821,0),(-921,-697,0),(-509,1266,1896),
        (346,-622,0),(-578,1477,0),(-175,743,0),
        (-2742,-601,0),(-3425,-1473,COURT),(-2276,1378,COURT),
        (3356,81,0),(1027,338,1536),(424,1678,1536),
        (-859,-254,1896),(493,-1686,1896),
    ]
    live={no:p for no,p,door,b in g.rooms}
    for i in (102,105,106,109,201,204,208,210,302,304,306,309,401,403,405):
        g.loot.append(live[i])
