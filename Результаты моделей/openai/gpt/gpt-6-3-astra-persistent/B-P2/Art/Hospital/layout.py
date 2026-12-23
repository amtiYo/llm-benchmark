"""Art-directed dressing and navigable clearances in site-local centimetres."""
from store import *
from canvas import shelters
from fieldservice import grounds

def clinical(g):
    # Reception and supply are near the front door, separated by the
    # marked central corridor. Two clear side routes run between the bays.
    L=g.piece('Reception')
    intake(L,(702,318,0),0)
    L=g.piece('Pharmacy')
    pharmacy(L,(697,-510,0),90)
    L=g.piece('Treatment')
    treatment(L,(690,-268,0),90)
    chair(L,(529,-261,0),43,SlateCloth,True)
    L=g.piece('Surgery')
    stretcher(L,(191,375,0),-90,True,True)
    examLamp(L,(301,415,0),204)
    bedside(L,(91,377,0),7)
    chair(L,(281,289,0),151,DarkBlue,True)
    L=g.piece('Partition')
    screen(L,(399,398,0),4,255,190)
    L.flatSign((403,264,162),83,39,'station',n=-Y,both=True)
    for x in (396,411):L.tubeRail((x,273,138),(x,273,182),1.87,Iron)
    L=g.piece('BedA')
    cot(L,(-5,375,0),-85,1)
    bag(L,(28,312,.31),-83,True)
    L=g.piece('BedB')
    stretcher(L,(54,-380,0),90,False,True)
    bedside(L,(156,-361,0),111)
    cot(L,(291,-374,0),89,2)
    L=g.piece('Observation')
    stretcher(L,(-738,370,0),-87,False,True)
    cot(L,(-531,374,0),-92,3)
    bedside(L,(-640,431,0),-78)
    L=g.piece('NorthWard')
    cot(L,(-791,-375,0),89,1)
    cot(L,(-566,-380,0),92,0)
    ivpole(L,-664,-455,181,1)
    bedside(L,(-675,-378,0),84)
    L=g.piece('RearSupply')
    folded(L,(-1373,-367,0),3,3)
    case(L,(-1204,-483,0),(55,91,46),4,False,True)
    case(L,(-1204,-483,46),(55,91,46),-1)
    L.collider((-1204,-483,68),(56,92,47),-1)
    carton(L,(-1194,-469,92),(31,41,33),8,'supply')
    carton(L,(-1284,-482,0),(54,65,57),-12,'carton',True)
    case(L,(-1004,-437,0),(47,74,43),87,True,True)
    foldedChair(L,(-1081,-480,0),89,3)
    bag(L,(-1004,-437,43),87,True)
    L=g.piece('Radio')
    dispatch(L,(-1147,306,0),-90)
    L=g.piece('Command')
    boards(L,(-1155,515,0),-90)
    L=g.piece('RearScreen')
    screen(L,(-930,388,0),-2,226,169,openSide=-1)

def triage(g):
    L=g.piece('CanopyBeds')
    stretcher(L,(640,1442,0),-4,False,False)
    stretcher(L,(232,1452,0),-4,False,True)
    bedside(L,(404,1416,0),-81)
    L=g.piece('TriageCurtain')
    screen(L,(270,1552,0),90,336,185,openSide=-1)
    L=g.piece('TriageDesk')
    tablePos=(596,933,0)
    with L.at(tablePos,angles=(0,0,90)):
        table(L,207,69,77,Pearl,True)
        chair(L,(-72,18,0),-9,Cuff)
        clipboard(L,(9,3,77),13)
        case(L,(-2,64,77),(43,57,38),3,True)
        bag(L,(-1,-55,77),-5,False)
        if L.hi:
            bottle(L,(-5,21,77),25,4.81,Ice,Blue,'tag',True)
            bottle(L,(-15,9,77),21,3.98,Jar,Pearl,'seal')
    case(L,(813,903,0),(46,73,43),-4,False,True)
    carton(L,(818,891,43),(36,41,29),4,'supply')
    L=g.piece('TriageSeats')
    for j in range(3):chair(L,(63+83*j,897+(j%2)*13,0),78+9*j,Cuff)
    foldedChair(L,(306,891,0),-16,3)
    case(L,(27,1463,0),(37,57,37),-6,False,True)
    L=g.piece('TriageRear')
    with L.at((-419,1187,0),angles=(0,0,-1.7)):
        folded(L,(0,-197,0),2,3)
        table(L,174,64,76,Slate)
        radio(L,(-6,-18,76),7)
        carton(L,(-4,48,76),(42,49,32),-1,'carton')
        L.flatSign((-13,0,151),102,44,'dispatch',both=True)
        for t in (-1,1):
            L.tubeRail((-17,49*t,71),(-17,49*t,171),1.56,Steel)
        L.collider((-13,0,151),(7,102,44))
    L=g.piece('RearStretcher')
    stretcher(L,(-287,1416,0),-5,False,False)
    # Continuous exterior diamond mat defines the waiting lane, clear of the
    # tent's main side corridor and independent of the canopy collisions.
    L=g.piece('CanopyMat')
    L.box((221,1191,-9),(1434,786,17.4),Reef,0,skip=[3])
    L.collider((221,1191,-9),(1434,786,17.4))
    for j in range(3):
        L.rect((-257+478*j,1191,-.28),478,786,Mat,Z,Y)
        if L.mid:
            for t in (-1,1):
                L.rect((-257+478*j,1191+145*t,-.12),469,5,Tape,Z,Y)
                L.rect((-257+478*j,1191+134*t,-.11),469,3,Blue,Z,Y)

def build(level):
    g=Group(level)
    shelters(g)
    clinical(g)
    triage(g)
    grounds(g)
    # Ground-accessible loot points. Even spacing leaves the middle lane clear.
    g.loot=[
        (592,434,0), (841,-360,0), (238,194,0), (48,-196,0),
        (-520,211,0), (-687,-219,0), (-1309,212,0), (-1216,-334,0),
        (717,1346,0), (-72,1077,0), (689,-1067,0), (1306,-944,0)
    ]
    return g
