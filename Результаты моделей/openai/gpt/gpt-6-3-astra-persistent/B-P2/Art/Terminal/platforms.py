"""Terrazzo hall, curved ferry overlook, two open staircases and quay paving."""
from albabase import *
def paving(g):
    # Stagger the slab joints so that the passages stay open if a single
    # edge of the structure is hit. All finished surfaces meet at Z=0.
    L=g.piece('HallFloor','Deck')
    L.tile(HALL,0,66,FLOOR,CAST,CAST,324)
    L=g.piece('Piazza','Deck')
    L.tile((-2189,-1460,-1002,1960),0,59,QUAY,CAST,CAST,311)
    L.tile((-1460,890,1550,1960),0,59,QUAY,CAST,CAST,311)
    L.tile((-1460,890,-1002,-890),0,59,QUAY,CAST,CAST,311)
    L=g.piece('Apron','Deck')
    L.tile((890,2175,-1002,1960),0,59,QUAY,CAST,CAST,311)
    L=g.piece('Road','Deck')
    L.tile((-2189,2175,-1980,-1002),0,59,ROAD,CAST,CAST,853)
    if L.mid:
        for y in [-1908,-1053]:
            for x in [-2017,-789,451,1640]:
                L.skin((x,y,.42),20.,327.,PAINT,Z,X)
            L.skin((0,y,.31),6.31,4312,PAINT,Z,X)
        # A dropped kerb and a marked crossing under the vehicle canopy.
        for i in range(-4,5):
            y=LANE+i*84.
            L.skin((-187,y,.38),43.,318.,PAINT,Z,X)
        for x in [-1839,1511]:
            for y in [-1158.,-1818.]:
                L.skin((x,y,.47),7.4,433.,SAFFRON,Z,X)
            L.skin((x,LANE,.44),134.,134.,'lane',Z,X)
        if L.hi:
            for x in [-1532,-644,641,1678]:
                L.skin((x,-1018,.41),24.7,92,'grate',Z,X)
            for x in [-1600.,-501.,709.,1794.]:
                for y in [-1947.,-1033.]:L.pin((x,y,.31),.97,.41,ALLOY,Z,6)
    L=g.get('HallFloor')
    if L.mid:
        # Brass dividing strips and an ochre guidance track.
        for y in [-791.,93.,581.,1445.]:
            L.skin((-286.,y,.26),5.41,2317.,COPPER,Z,X)
        for x in [-1367,-559,810]:
            L.skin((x,330,.28),8.,2386.,COPPER,Z,Y)
        guide(g)
def guide(g):
    strips=[('Piazza',(-2151.,319.),(-1460.,319.)),('HallFloor',(-1460,319.),(516.,319.)),
            ('HallFloor',(516.,-407.),(516.,941.)),('HallFloor',(516.,-407.),(890.,-407.)),
            ('HallFloor',(516.,941.),(890.,941.)),('Apron',(890.,-407.),(2141.,-407.)),
            ('Apron',(890.,941.),(2141.,941.))]
    for j,(key,a,b) in enumerate(strips):
        L=g.get(key)
        a=local(a,.41);b=local(b,.41)
        along=unit(b-a);cross=np.cross(Z,along)
        length=np.linalg.norm(b-a)
        if L.mid:
            L.skin((a+b)*.5,31.,length,fade(SAFFRON,.91),Z,along)
            if L.hi:
                for s in [-1,0,1]:
                    L.rod(a+cross*s*8.+Z*.13,b+cross*s*8.+Z*.13,1.26,PAINT,4,False)
            for p in (a,b):L.skin(p+Z*.67,41.,41.,SAFFRON,Z,X)

def upper(g):
    # The west third of the lounge overlooks the ticket hall. A separate
    # bridge receives the stair flight. The east terrace rounds toward the sea.
    L=g.piece('Bridge','Deck','Concrete','SpineLand')
    L.tile((-1230,-560,1200,1550),DECK,32,FLOOR,WHITE,WHITE,324)
    L.box((-1205,1375,371),(43,350,37),WHITE)
    L=g.piece('Lounge','Deck','Concrete','SideRoad')
    L.tile((-560,273,-890,-464),DECK,39,FLOOR,WHITE,WHITE,324)
    L.tile((-560,273,1124,1550),DECK,39,FLOOR,WHITE,WHITE,324)
    y=bay(-464.,1124.,8)
    x=overlook(y)
    for lo,hi,x0,x1 in zip(y,y[1:],x,x[1:]):
        L.plate([(x0,lo),(273.,lo),(273.,hi),(x1,hi)],DECK,39,FLOOR,WHITE,WHITE,324)
        L.hit(min(x0,x1),273.,lo,hi,DECK-39,DECK)
    L.stripbox(xyz(x-1,y,377),Z*28.,X*9.,TILE)
    if L.mid:L.stripbox(xyz(x-3,y,402),Z*8.7,X*9.,STEEL)
    L=g.piece('Coffee','Deck','Concrete','Mosaic')
    L.tile((273,890,-890,1550),DECK,39,FLOOR,WHITE,WHITE,324)
    for s in [-1,1]:
        k='WalkNorth' if s>0 else 'WalkSouth'
        L=g.piece(k,'Deck','Concrete','ArchEastN' if s>0 else 'ArchEastS')
        a,b=((330.,1550.) if s>0 else (-890.,330.))
        y=bay(a,b,L.pick(12,7,4))
        x=hood(y)
        pts=[(890,a),*(zip(x,y)),(890,b)]
        L.plate(pts,DECK,49,BOARD,WHITE,CYPRESS,419)
        for j in range(5):
            lo=a+j*244.
            hi=lo+244.
            L.hit(890,hood((lo+hi)*.5),lo,hi,365,DECK)
        # Curved bronze shadow gap and ceramic fascia.
        p=xyz(x,y,378)
        L.stripbox(p+X*1.1,Z*18.,-X*4.,[TILE,MID,CAST,MID])
        if L.mid:
            L.stripbox(p+X*1.66-Z*6.,Z*5.2,-X*3.,LEAD)
            L.stripbox(p+X*1.86+Z*25.,Z*4.6,-X*3.,STEEL)
            L.box((1334.,a+14.,357),(891.,29.,39.),WHITE)
            for y0 in np.linspace(a+38,b-38,5):
                x0=hood(y0)
                L.box(((x0+923)*.5,y0,356),(x0-944,16,27),WHITE,L.pick(1.37,0,0))
        L=g.piece('Rail'+('N' if s>0 else 'S'),'Fittings','Steel',k)
        if s>0:rail(L,(1432,1532),(1788,1532))
        else:rail(L,(678,-871),(1788,-871))
        for lo,hi in zip(np.linspace(a,b,5)[:-1],np.linspace(a,b,5)[1:]):
            if lo==-890:lo+=18
            if hi==1550:hi-=18
            rail(L,(hood(lo)-21,lo),(hood(hi)-21,hi))
    L=g.piece('Landing','Deck','Concrete','WalkNorth')
    L.tile((926,1432,1550,1900),DECK,33,BOARD,WHITE,CYPRESS,419)
    L=g.piece('RailLanding','Fittings','Steel','Landing')
    rail(L,(1417,1531),(1417,1889))
    rail(L,(1417,1889),(938,1889))
    rail(L,(938,1889),(938,1847))
    rail(L,(938,1637),(938,1533))
    L=g.piece('RailVoid','Fittings','Steel','Lounge')
    rail(L,(-543,-867),(-543,-464))
    rail(L,(-543,1124),(-543,1216))
    yy=bay(-464.,1124.,8)
    for lo,hi in zip(yy[:-1],yy[1:]):
        rail(L,(overlook(lo)+17,lo),(overlook(hi)+17,hi))
    L=g.piece('RailBridge','Fittings','Steel','Bridge')
    rail(L,(-1213,1530),(-1213,1216))
    rail(L,(-1213,1216),(-1170,1216))
    rail(L,(-950,1216),(-544,1216))

def stair(L,w):
    # Twenty-three even rises. The sloped collision surface passes through
    # each tread centre with clearance for the under-stair route.
    length=782.;n=23;run=length/n;h=DECK/n
    slope=DECK/length
    half=w*.5
    L.collider((length*.5,0,DECK*.5-18.),(length,w,36.),rise=slope)
    for s in (-1,1):L.collider((length*.5,s*(half-4),DECK*.5+49),(length,11,121),rise=slope)
    if not L.far:
        for j in range(n):
            x=(j+.5)*run
            z=(j+1)*h
            L.box((x-1.,0,z-10.1),(run+2.6,w,20.2),fade(CAST,L.r.uniform(.94,1.11)),L.pick(1.21,0,0))
            if L.hi:
                L.box((x-run*.5+1,0,z-1.6),(6.,w-9,4.7),fade(STEEL,1.19))
                if j in (0,1,n-1):L.skin((x-7.,0,z+.31),w-14.,8.41,SAFFRON,Z,X)
        L.beam((8,0,-12),(length-8,0,DECK-19),w-19,25,WHITE)
        for y in (half*.59,-half*.59):
            L.beam((14,y,-16),(length-6,y,DECK-34),19.,26.,WHITE)
    else:L.beam((0,0,-12),(length,0,DECK-12),w,29,CAST)
    for s in (-1,1):
        a=Y*(half-4)*s
        b=a+X*length+Z*DECK
        L.beam(a,b,14.4,46.,WHITE,L.pick(1.67,0,0))
        L.rod(a+Z*102,b+Z*102,4.2,timber(L),L.pick(8,4,3))
        count=L.pick(7,6,3)
        for i in range(count+1):
            p=blend(a,b,i/count)
            L.box(p+Z*57,(6.4,6.4,89),STEEL)
            if L.hi:
                L.pin(p+Z*23,6.1,5.2,LEAD,Z,6)
        if L.mid:
            for z in ([39,58,77] if L.hi else [62]):
                L.rod(a+Z*z,b+Z*z,1.57,ALLOY,L.pick(5,3,3),False)

def platforms(g):
    paving(g)
    upper(g)
    for j,(a,b,w) in enumerate(g.stairs):
        L=g.piece('FlightQuay' if j else 'FlightHall','Deck','Concrete','Landing' if j else 'Bridge')
        with L.at(a,angles=(0,0,0 if j else 90)):stair(L,w)
