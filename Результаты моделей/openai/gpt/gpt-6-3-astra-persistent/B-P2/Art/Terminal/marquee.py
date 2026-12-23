"""Dimensional station lettering, suspended clocks and pedestrian canopies."""
from albabase import *
LETTER=paint('fff1d2',.36,.27,.12,'metal',glow=.22)
def stroke(L,a,b,width,depth,mat=LETTER):
    start=v([depth*.5,-a[0],a[1]])
    end=v([depth*.5,-b[0],b[1]])
    L.beam(start,end,width,depth,mat,L.pick(1.37,0,0),normal=X)
def bend(L,cx,cy,r,w,start,end,depth):
    t=bay(radians(start),radians(end),max(3,round((end-start)/L.pick(14.,21.,40.))))
    path=xyz(0.,-cx-(r+w/2)*np.cos(t),cy+(r+w/2)*np.sin(t))
    inset=xyz(0.,w*np.cos(t),-w*np.sin(t))
    L.stripbox(path,inset,X*depth,[MID,ALLOY,LETTER,ALLOY])
def glyph(L,ch):
    # Hand-shaped 110 cm capitals with a rigid 15 cm stroke.
    def bar(x0,y0,x1,y1,w=15,d=13):stroke(L,(x0,y0),(x1,y1),w,d)
    if ch in 'PRBL':
        bar(-35,-55,-35,55)
    if ch in 'PRB':
        bar(-37,47.5,9,47.5,d=13.2)
        bar(-35,-3,9,-3,d=13.2)
        bend(L,9,22.25,25.25,15,-90,90,13.2)
        if ch=='B':
            bar(-36,-47.5,13,-47.5,d=13.1)
            bend(L,13,-25.25,22.25,15,-90,90,13.1)
        if ch=='R':bar(3.,-4.,37.,-51.,16.8,13.41)
    elif ch=='O':
        bend(L,0.,0.,48.,15.,0,360,13.14)
    elif ch=='T':
        bar(0,-55,0,47)
        bar(-44,47.5,44,47.5,d=13.2)
    elif ch=='L':
        bar(-37,-47.5,39,-47.5,d=13.2)
    elif ch=='A':
        bar(-44,-54,0,51,17)
        bar(-1,51,44,-54,17,13.2)
        bar(-31,-21,31,-21,14,13.4)
        bar(-7,48,7,48,14,13.4)
    else:raise KeyError(ch)

def nameplate(g):
    L=g.piece('Name','Fittings','Steel','RibWest')
    with L.at((-1845,330,489),angles=(0,0,180)):
        L.box((-22,0,-8),(48.,1371.,159.),NAVY,L.pick(4.3,1.9,0))
        L.collider((-17,0,-8),(63.,1374.,158.))
        if L.far:
            L.skin((3,0,-4),1254.,129.,ink('title',.19).crop(.216,.212,.779,.416))
        else:
            for z in [69.,-84.]:
                L.box((-11.,0,z),(44.,1383.,9.),STEEL)
                if L.hi:L.box((12.,0,z),(3.1,1361.,3.7),COPPER)
            for s in (-1,1):
                L.box((-11.,s*684.,-8),(44.,10.,151.),STEEL)
                L.box((-34.,s*719.,-8),(81.,71.,149.),WHITE,L.pick(2.84,0,0))
                L.box((-58.,s*749.,-9.),(291.,31.,144.),CAST,L.pick(2.1,0,0))
                L.box((-194.,s*686.,-6.),(37.,113.,58.),MID)
                L.rod((-159,s*628,22),(-159,s*628,371),4.3,STEEL,L.pick(8,5,4))
                L.rod((-15,s*638,49),(-164,s*638,340),3.7,STEEL,L.pick(7,4,3))
            start=-570.
            for i,ch in enumerate('PORTO ALBA'):
                if ch!=' ':
                    with L.at((1.7,-start,-3)):
                        glyph(L,ch)
                start+=73 if ch==' ' else 134
            if L.hi:
                for y in bay(-654,654,14):
                    L.pin((2.,y,58.),1.54,1.14,STEEL,X,5)
                    L.pin((2.,y,-72.),1.54,1.14,STEEL,X,5)
    L=g.piece('Marquee','Roof','Steel','Main')
    # Sheltered threshold below the lettering, with a timber ceiling,
    # weathered bronze drip edge and warm recessed light strips.
    L.tile((-2021,-1460,-407,1067),403,28,ROOF,WHITE,CYPRESS,362)
    L.box((-2016,330,389),(34.,1479.,39.),WHITE,L.pick(2.3,0,0))
    if L.mid:
        for y in [-346.,1006.]:
            L.beam((-1460,y,389.),(-1997,y,368.),19.,26.,MID)
        L.box((-2032.,330.,385.),(11.,1486.,7.31),COPPER)
        for x in [-1959,-1680]:
            L.box((x,330.,373.),(16.,1254.,6.),DARK)
            L.box((x,330.,368.),(8.7,1242.,4.7),CANDLE)
        if L.hi:
            for y in bay(-401,1061,26):
                L.box((-1749,y,371.),(513.,7.11,9.17),timber(L))
            for y in [-329.,989.]:
                L.rod((-1981,y,395),(-1618,y,581),3.21,LEAD,7)
                L.pin((-1981,y,397),11.7,10.7,LEAD,Z,8)
    g.light('Marquee',(-1761,330,319),562,True)
    # The clock and station pennant face the ferry rather than the road.
    L=g.piece('Clock','Fittings','Steel','WalkNorth')
    with L.at((1591,287,278)):
        L.collider((0,0,0),(33,551,139))
        sign(L,(0,-91.,0.),406.,101.5,'title',0,NAVY,15,4,dual='hall')
        h=188.
        L.rod((-12,h,0),(12,h,0),62.13,LEAD,L.pick(21,11,7))
        for s in (-1,1):
            L.disc((12.3*s,h,0),58.74,ink('clock',.38),X*s,L.pick(20,12,8))
            if L.hi:L.latheRing((12*s,h,0),59.4,2.77,STEEL,23,axis=X)
        if L.mid:
            for y in [-239.,81.,188.]:
                L.rod((0,y,51.),(0,y,94.),3.61,STEEL,7)
                L.box((0,y,85),(39.,31.,16.),MID)
    L=g.piece('Departures','Fittings','Equipment','Lounge')
    with L.at((-265,330,427),angles=(0,0,180)):
        L.collider((0,0,0),(44,484,252))
        L.box((-8,0,0),(35.,491.,251.),DARK,L.pick(5.41,0,0))
        L.skin((10.,0.,0.),476.,238.,ink('board',.57))
        L.skin((-26.,0.,0.),401.,99.,ink('hall',.24),-X)
        if L.mid:
            for y in [-186.,186.]:
                L.box((-52.,y,-32.),(96.,14.,21.),LEAD)
                L.box((-49.,y,39.),(96.,14.,21.),LEAD)
                L.box((-82.,y,-7.),(21.,21.,127.),MID)
            L.box((6.,0.,127.),(17.,499.,6.7),STEEL)
            L.box((6.,0.,-128.),(17.,499.,6.7),STEEL)
            if L.hi:
                L.box((-21.,0.,-121.),(27.,474.,27.),MID)
                L.box((-24.,0.,-137.),(14.,438.,7.),GLOW)
    g.light('Departures',(-328.,326.,261.),562,True)

def arcade(g):
    # Public footway along the northern street, terminating beside the stairs.
    L=g.piece('Arcade','Roof','Concrete','Inland')
    L.tile((-1684.,123.,1550.,1944.),374.,31.,ROOF,WHITE,CYPRESS,354.)
    if L.mid:
        L.box((-780.,1943.,357.),(1816.,29.,47.),WHITE,L.pick(1.74,0,0))
        L.box((-780.,1960.,348.),(1818.,7.,6.),LEAD)
        for x in [-1521.,-1034.,-392.,64.]:
            L.box((x,1742.,326.),(37.,404.,36.),CAST)
        for x in [-1293.,-711.,-179.]:
            L.box((x,1723.,338.),(207.,11.,11.),DARK)
            L.box((x,1723.,332.),(201.,8.,5.4),CANDLE)
    L=g.piece('PiersNorth')
    for x in [-1521.,-1034.,-392.,64.]:
        baypole(L,(x,1881.,0),349.,38.)
        if L.mid:L.beam((x,1881.,198.),(x,1725.,327.),27.,25.,CAST,L.pick(2.41,0,0))
    L=g.piece('PierShade','Fittings','Steel','Arcade')
    L.collider((-1354.,1619.,229.),(519.,48.,101.))
    sign(L,(-1305.,1629.,253.),404.,101.,'tickets',90,dual='arrivals')
    if L.mid:
        for x in [-1443,-1167]:L.rod((x,1629.,261.),(x,1629.,348.),2.74,MID,6,False)

def entrance(g):
    nameplate(g)
    arcade(g)
