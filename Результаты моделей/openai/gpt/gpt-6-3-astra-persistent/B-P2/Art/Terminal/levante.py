"""Caffè Levante. Enamel service counter, espresso equipment and café tables."""
from passengers import *
Jade=paint('26554c',.48,.21,.31)
Ceramic=paint('efe6d4',.32,.04,.16,'metal')
MilkCoffee=paint('85664d',.29,.21,.11)
Bean=paint('38251e',.31,.04,.09)
Foil=paint('b9bebd',.26,.79,.19)
Biscuit=paint('cd8743',.64,.01,.58,'cloth')
Marble=orig('floor',.32,.21,.23,1.14)
Coral=paint('c65a39',.63,.02,.46,'cloth')
Linen=paint('e7dbb2',.78,.02,.49,'cloth')
Mint=paint('347f7c',.63,.03,.43,'cloth')
def paper(L,p,angle=0):
    with L.at(p,angles=(0,0,angle)):
        L.lathe(O,[(0.,3.13),(12.,4.47)],Ceramic,10,caps=False)
        L.rod(Z*11.87,Z*13.47,4.87,Coal,10)
        L.rod(Z*13.11,Z*13.97,4.11,Coal,10)
        a=np.linspace(-pi,pi,13)
        p=xyz(v([4.21,3.54])[:,None]*np.cos(a),v([4.21,3.54])[:,None]*np.sin(a),v([9.11,3.4])[:,None])
        L.grid(p,'sleeve',flip=True,wrap=True)
def demitasse(L,p,handle=True,full=False,plate=False):
    with L.at(p):
        if plate:L.rod(Z*-.17,Z*1.,7.14,Ceramic,9)
        L.lathe(O,[(.71,2.77),(1.54,3.6),(5.97,4.39),(6.11,3.64),(2.14,2.67)],Ceramic,8,caps=False)
        if full:
            L.disc(Z*5.31,3.6,MilkCoffee,Z,8)
            L.disc(Z*5.47,2.67,Bean,Z,8)
        if handle:L.pipe([(0.,3.,5.),(0.,5.3,5.),(0.,6.41,3.11),(0.,5.7,1.61),(0.,3.,1.61)],.61,Ceramic,4,caps=False)

def espresso(L,p):
    with L.at(p):
        L.box((0.,0.,6.),(57.,91.,11.),Foil,L.pick(1.63,0,0))
        L.box((-7.,0.,27.),(42.,89.,42.),Jade,L.pick(3.43,0,0))
        L.box((1.,0.,43.),(57.,98.,23.),Foil,L.pick(3.41,0,0))
        L.box((2.,0.,53.),(54.,102.,7.4),Coal,L.pick(2.17,0,0))
        if not L.mid:return
        L.box((30.,0.,43.),(4.41,97.,12.31),Jade)
        L.box((16.,0.,12.),(29.,81.,4.11),Coal)
        for s in [-1,1]:
            L.box((34.,22.*s,43.),(4.41,24.,7.),Coal)
            if L.hi:
                for i in range(5):L.pin((36.31,22*s+(i-2)*4.77,43.),1.24,.71,LED if i==0 else Ivory,X,6)
                L.rod((22.,19.*s,26.),(22.,19.*s,35.),6.11,Foil,9)
                L.rod((22.,19.*s,29.),(42.,23.*s,28.),1.17,Foil,6)
                L.rod((36.,22.*s,28.),(48.,24.*s,28.),1.67,RUBBER,7)
                L.pipe([(24.,39.*s,38.),(34.,39.*s,37.),(37.,42.*s,29.),(32.,46.*s,17.)],.91,Foil,5)
                for i in range(4):demitasse(L,(-11.+8.31*i,14.*s,56.),False)
                demitasse(L,(23.,18.*s,13.7),True,True)
                for x in [-22.,22.]:
                    L.rod((x,43.*s,52.),(x,43.*s,69.),1.41,Foil,5)
                L.rod((-22.,43*s,69.),(22.,43*s,69.),1.41,Foil,5)
        if L.hi:
            L.pin((33.,0.,42.),5.31,3.41,STEEL,X,7)
            L.pin((36.4,0.,42.),4.41,.7,Ceramic,X,9)
            L.rod((37.41,0.,42.),(37.41,-2.,45.),.41,TERRA,4)
            L.box((3.,59.,8.),(24.,19.,14.),Coal,1.4)
            L.rod((2.,59.,7.),(2.,59.,29.),8.,STEEL,8)
            L.lathe((2.,59.,0.),[(27.,5.11),(39.,9.67),(54.,9.71)],Bean,11)
            L.rod((2.,59.,52.),(2.,59.,56.),10.,DARK,11)
            L.skin((11.93,59.,42.),13.,13.,'beans')

def fruit(L,p):
    with L.at(p):
        L.lathe(O,[(0,11.),(5.,17.),(7.,19.),(8.,17.),(3.,11.)],Jade,10,caps=False)
        for j in range(12):
            q=az(j*2.39)*(sqrt(j)*3.71)+Z*(7.4+3.1*cos(j*.31))
            L.oval(q,(4.71,4.87,4.71),[SAFFRON,Amber,TERRA][j%3],n=6,k=4)
            L.pin(q+Z*4.11,.61,1.7,Weave,Z,4)

def pastry(L,p):
    with L.at(p):
        L.box((0,0,6.),(68.,137.,11.4),Jade,L.pick(1.41,0,0))
        L.box((0,0,58.),(69.,139.,6.71),Foil,L.pick(1.31,0,0))
        if L.far:return
        for s in [-1,1]:
            for t in [-1,1]:
                L.box((s*30.,t*65.,32.),(5.41,5.67,48.),ALLOY)
                L.box((s*31.,0.,25.),(4.14,129.,3.67),Foil)
                L.box((s*31.,0.,43.),(4.14,129.,3.67),Foil)
        L.box((0.,0.,32.),(54.,124.,3.61),LEAD)
        L.box((-32.,0.,32.),(3.,128.,42.),LEAD)
        if L.hi:
            L.box((20.,0.,53.),(4.,121.,4.),CANDLE)
            for i in range(7):
                y=(i-3)*16.7
                L.box((14.,y,17.1),(26.,12.41,9.7),fade(Biscuit,.89+.12*(i%3)),3.31)
                L.box((8.,y,39.1),(24.,12.,9.4),fade(Biscuit,.71+.17*(i%3)),3.41)
                L.box((7.,y,38.),(24.41,12.41,2.1),fade(Amber,.67))
                L.box((13.,y,41.),(6.,13.41,5.4),Biscuit,1.4)
            L.box((34.,0.,18.),(3.4,134.,3.7),Foil)
            for y in [-35,35]:
                L.skin((35.,y,11.),26.,12.,'receipt')

def drinks(L,p):
    with L.at(p):
        L.collider((0.,0.,105.),(81.,115.,210.))
        L.box((-6.,0.,107.),(67.,113.,205.),Jade,L.pick(3.41,0,0))
        L.box((0.,0.,193.),(82.,118.,31.),LEAD,L.pick(2.31,0,0))
        L.skin((42.,0.,193.),102.,23.,ink('bar',.51))
        L.box((21.,0.,94.),(27.,102.,167.),DARK)
        if L.mid:
            for s in [-1,1]:
                L.box((37.,s*52.,94.),(13.,6.7,166.),STEEL)
                L.box((42.,s*48.,94.),(3.6,3.6,164.),GLOW)
            L.box((28.,0.,16.),(31.,109.,32.),DARK)
            L.skin((44.,0.,17.),71.,21.,'grate')
            for j in range(5):
                z=36.+j*29.
                L.box((31.,0.,z),(31.,98.,4.4),ALLOY)
                if L.hi:
                    for i in range(9):
                        if (j,i) in [(0,1),(3,2),(4,7),(4,6)]:continue
                        c=[TERRA,Amber,Mint,MILK,TEAL][(j+i//4)%5]
                        L.rod((39.,(i-4)*9.4,z+2.),(39.,(i-4)*9.4,z+20.),4.11,c,6)
                    L.box((44.,0.,z+8.),(1.7,98.,1.41),Foil)
            L.box((43.,0.,94.),(7.11,4.7,166.),STEEL)

def barwall(g):
    L=g.piece('Backbar','Fittings','Equipment','Coffee')
    with L.at((181.,1454.,DECK),angles=(0,0,-90)):
        L.box((0.,0.,52.),(81.,694.,101.),CYPRESS)
        L.box((0.,0.,103.),(87.,709.,11.),Marble,L.pick(1.71,0,0))
        L.collider(Z*53.,(84.,704.,106.))
        drinks(L,(0.,-433.,0.))
        sign(L,(-36.,-198.,209.),163.,165.,'menu',0,DARK,9,6,.17)
        L.collider((-34.,-198.,209.),(13.,175.,177.))
        sign(L,(-31.,83.,277.),332.,83.,'bar',0,LEAD,8,4,.21)
        L.collider((-32.,83.,277.),(12.,342.,92.))
        if L.mid:
            for i in range(6):
                y=(i-2.5)*111.
                L.box((42.,y,54.),(5.,106.,76.),Jade,L.pick(.94,0,0))
                L.box((47.,y,78.),(5.,37.,4.61),STEEL)
            for j in range(2):
                z=148.+j*43.
                L.box((-22.,83.,z),(51.,342.,6.4),CYPRESS)
                L.box((0.,83.,z-1.11),(5.4,344.,9.),COPPER)
                if L.hi:
                    L.box((-4.,83.,z-4.11),(6.31,336.,3.),CANDLE)
                    for i in range(13):
                        y=85.+(i-6)*24.
                        h=19.+3.11*(i%3)
                        c=[Amber,TEAL,Jade,TERRA,Ceramic][(j+4*i)%5]
                        L.rod((-14.,y,z+3.),(-14.,y,z+h),7.4,c,7)
                        L.rod((-14.,y,z+h),(-14.,y,z+h+2.7),7.71,Foil,7)
                        L.skin((-6.96,y,z+h*.5+3.),8.,8.,'sail')
            # Stainless sink and loop faucet on the back counter.
            L.box((4.,247.,109.),(56.,84.,3.4),STEEL)
            L.skin((4.,247.,111.),71.,42.,LEAD,Z,X)
            if L.hi:
                L.pipe([(-28.,244.,108.),(-28.,244.,132.),(-28.,244.,145.),(-18.,244.,151.),(-3.,244.,146.),(-3.,244.,139.)],1.61,Foil,7,samples=11)
                L.skin((15.,-249.,109.11),31.,21.,'lucia',Z,X)
                L.rod((0.,-152.,108.),(0.,-152.,124.),9.11,Foil,8)
    L=g.piece('Cafe','Fittings','Equipment','Coffee')
    with L.at((269.,1086.,DECK),angles=(0,0,-90)):
        L.collider((0,0,56.),(107.,591.,112.))
        L.box((0,0,54.),(91.,591.,101.),CYPRESS)
        L.box((2.,0.,9.),(94.,599.,18.),LEAD)
        L.box((0.,0.,106.),(114.,603.,12.),Marble,L.pick(2.17,0,0))
        L.box((41.,0.,89.),(17.,594.,13.),TEAL)
        L.skin((46.1,0.,51.),531.,64.,TILE)
        L.collider((0,-137.,141.),(74.,143.,62.))
        L.collider((0,108.,137.),(65.,104.,51.))
        pastry(L,(7.,-138.,112.))
        espresso(L,(-9.,118.,112.))
        till(L,(4.,222.,112.),180)
        if L.mid:
            sign(L,(48.,0.,53.),249.,62.,'bar',0,LEAD,8,3,.34)
            for y in [-267.,267.]:
                L.box((44.,y,56.),(13.,21.,86.),CYPRESS)
            if L.hi:
                for s in [-1.,1.]:
                    for i in range(9):
                        L.box((47.,s*(148.+i*12.),48.),(9.71,7.37,63.),timber(L))
                L.rod((73.,-266.,27.),(73.,266.,27.),3.71,COPPER,7)
                for y in np.linspace(-262.,262.,4):L.rod((44.,y,27.),(73.,y,27.),3.41,COPPER,6)
                for j in range(4):paper(L,(33.,-19.+12*j,112.),j*19.)
                fruit(L,(-13.,-24.,112.))
                demitasse(L,(21.,-247.,112.),True,True,True)
                L.skin((34.,222.,112.31),17.,19.,'receipt',Z,X)
    L=g.piece('CafeLamps','Fittings','Steel','RibBar')
    with L.at((245.,1091.,DECK)):
        L.collider(Z*265.,(589.,64.,47.))
        L.rod((-337.,0.,364.),(344.,0.,364.),3.41,DARK,L.pick(7,4,3))
        for x in [-240.,-80.,80.,240.]:
            L.rod((x,0.,279.),(x,0.,467.),1.31,LEAD,L.pick(5,3,3),False)
            L.lathe((x,0.,0.),[(239.,29.),(245.,29.),(264.,16.),(281.,6.47),(289.,6.)],COPPER,L.pick(12,7,5),caps=False)
            L.disc((x,0.,241.),27.,CANDLE,-Z,L.pick(11,7,5))
            if L.hi:L.oval((x,0.,239.),(9.,9.,8.),GLOW,n=8,k=5)
    g.light('CafeLamps',(246.,1094.,630.),658,True)
def bistro(L,angle,radius,m,skew=0):
    # A bent aluminium tube follows the front legs and seat. Independent
    # rear tubes terminate at the timber carriage for the slatted backrest.
    p=az(radians(angle))*radius
    with L.at(p,angles=(0,0,angle+180.+skew)):
        if L.far:
            L.box((0.,0.,48.),(43.,43.,6.),m)
            L.box((-22.,0.,66.),(4.,42.,39.),m)
            return
        if L.hi:
            for j in range(5):L.box(((j-2.)*8.6,0.,45.),(7.7,43.,4.7),m)
        else:L.box(Z*45.,(44.,43.,5.11),m)
        for s in (-1,1):
            y=18.41*s
            L.pipe([(23.,y+1.6*s,1.3),(17.,y,40.),(-18.,y,40.),(-22.,y+s,1.3)],1.74,STEEL,L.pick(5,3,3),caps=False)
            L.rod((-17.,y,34.),(-24.,y,84.),1.81,STEEL,L.pick(5,3,3),False)
        if L.hi:
            for j in range(3):L.box((-22.-j*1.41,0.,65.+8.31*j),(4.1,43.,7.14),m,angles=(0,-8,0))
            L.rod((19.,-18.,21.),(19.,18.,21.),1.47,MID,5,False)
        else:L.box((-23.,0.,74.),(4.1,43.,23.4),m,angles=(0,-8,0))
def table(L,p,angle,colors,details=1):
    with L.at(p,angles=(0,0,angle)):
        # The table and its chairs are one compact obstacle for navigation.
        L.collider((0,0,39.),(161.,146.,78.))
        L.rod(Z*69.,Z*76.,51.,Ceramic,L.pick(14,8,5))
        L.rod(Z*5.,Z*69.,7.4,STEEL,L.pick(8,5,3))
        if L.mid:
            L.rod(Z*1.,Z*7.,32.,LEAD,L.pick(11,6,3))
            L.rod(Z*4.,Z*13.,10.,STEEL,L.pick(9,5,4))
            L.rod(Z*70.,Z*73.,51.87,ALLOY,L.pick(14,8,4),False)
            if L.hi:
                if details%2:
                    demitasse(L,(28.,21.,75.71),True,True,True)
                    L.rod((31.,22.,77.),(39.,18.,78.),.51,Foil,5)
                    L.skin((-17.,13.,76.31),19.,27.,'vero' if details%3 else 'lucia',Z,X)
                else:
                    paper(L,(-16.,28.,76.),-13.)
                    L.skin((19.,-22.,76.31),13.,21.,'receipt',Z,-Y)
                L.box((-9.,-31.,82.),(11.,16.41,11.76),Jade,1.71)
                L.box((-8.,-31.,87.),(7.4,12.,7.83),WHITE)
        k=len(colors)
        for j,c in enumerate(colors):
            bistro(L,j*360./k,[65.,68.,75.,69.][j],c,[-3.,5.,-12.,4.][j])
def parasol(L,p,clr):
    with L.at(p):
        L.collider((0,0,250.),(241.,232.,33.))
        n=8
        L.rod((0,0,68.),(0,0,291.),3.14,LEAD,L.pick(8,5,3))
        step=tau/n
        for i in range(n):
            angle=step*i
            mat0=clr if i%2 else Linen
            nrad=L.pick(5,2,1);outer=L.pick(4,2,1)
            t=np.linspace(0,1,outer+1)
            r=np.linspace(.021,1.,nrad+1)[:,None]
            edge=az(angle)+t[:,None]*(az(angle+step)-az(angle))
            p=139.*edge*r[...,None]
            drape=(.5-.5*np.cos(t*tau))*r
            p[...,2]+=287.-21.*r-25.*r*r-drape*5.31
            L.panel(p,mat0,Z,back=mat0 if L.mid else None)
            if not L.far:
                L.panel([p[-1],p[-1]-Z*(16.+11.7*np.sin(t*pi))[:,None]],mat0,az(angle+step*.5),mat0)
                path=p[:,0]-Z*1.9
                L.pipe(path,1.1,STEEL,L.pick(4,3,3),caps=False)
                if L.hi:L.rod(Z*209.,path[3],1.61,LEAD,5,False)
        if L.mid:
            L.lathe(O,[(279.,9.),(288.,12.),(295.,6.),(298.,5.)],Brass,L.pick(8,5,4))
            L.rod(Z*202.,Z*218.,6.,ALLOY,7)
Brass=paint('b18f55',.53,.39,.39)
def tables(g):
    L=g.piece('CafeInside','Fittings','Equipment','Lounge')
    table(L,(204.,-278.,DECK),31.,[SeatBlue,Jade,CYPRESS])
    table(L,(-223.,-663.,DECK),-6.,[Jade,SeatBlue],2)
    L=g.piece('CafeDoors','Fittings','Equipment','WalkSouth')
    table(L,(902.,-573.,DECK),17.,[Jade,CYPRESS,Amber],3)
    table(L,(936.,-62.,DECK),43.,[CYPRESS,Jade],4)
    L=g.piece('CafeOuter','Fittings','Equipment','WalkNorth')
    table(L,(979.,837.,DECK),7.,[CYPRESS,Amber,SeatBlue],4)
    table(L,(1447.,447.,DECK),31.,[SeatBlue,Amber],7)
    L=g.piece('TableRed','Fittings','Equipment','WalkSouth')
    table(L,(1642.,-364.,DECK),43.,[TEAL,Amber,TEAL,CYPRESS],5)
    L=g.piece('TableMint','Fittings','Equipment','WalkNorth')
    table(L,(1639.,878.,DECK),81.,[Jade,CYPRESS,TEAL],2)
    L=g.piece('ShadeRed','Fittings','Equipment','TableRed')
    parasol(L,(1642.,-364.,DECK),Coral)
    L=g.piece('ShadeMint','Fittings','Equipment','TableMint')
    parasol(L,(1639.,878.,DECK),Mint)
def coffee(g):
    barwall(g);tables(g)
