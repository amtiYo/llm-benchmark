"""Portable signals equipment, sleeping platforms and stores in the casemates."""
from ramparts import *
Tar=paint('2b322e',.58,.14)
Twill=fade(Felt,.86)
Green=paint('617049',.68,.22,.59)
Slate=paint('394448',.63,.19,.56)
Timber=fade(Slats,.79)
Mark=paint('d5bc78',.71,.19)
Screen=orig('scope',.31,.04,.06)
LitScope=replace(Screen,glow=.53)
Led=paint('a2df85',.31,.08,.07,'white',glow=1.27)
Ink=paint('262d2a',.67,.17,.48)
Leather=paint('67513b',.59,.08,.41)
def hardcase(L,p,yaw=0,m=Green,key='box',block=True):
    with L.at(p,angles=(0,0,yaw)):
        if block:L.hit(-27,27,-44,44,0,45)
        L.box((0,0,22.3),(53.,87,44.6),m,L.pick(2.03,0,0))
        if not L.far:
            L.box((0,0,38.94),(55,88,7),fade(m,1.14))
            L.box((0,0,33.21),(54.6,88,2.38),Coal)
            L.rect((26.9,0,20.),32,15.87,key)
        if L.hi:
            for s in (-1,1):
                for b in (-1,1):
                    L.box((26.1*s,b*36,19.5),(3.4,6.14,36.64),fade(m,1.18))
                L.box((28.4,26*s,31),(2.21,6.74,14.4),Coal)
                L.box((29.7,26*s,31.4),(1.6,3.8,8.7),Pewter)
                L.box((0,44.1*s,25),(22,2.96,9.3),Coal)
                L.rod((-7.6,47*s,23),(7.6,47*s,23),1.71,Iron,6,False)
            for x in [-18,0,18]:
                L.box((x,0,45.31),(5.4,75,2.71),fade(m,1.14))
            L.rect((-7.3,17,45.08),17,9.,'serial',Z,Y)

def pallet(L):
    if L.far:
        L.box((0,0,7),(122,108,14),Slats)
        return
    for s in [-1,0,1]:
        L.box((48*s,0,5.5),(14,108,11),plank(L))
    n=7 if L.hi else 4
    for i in range(n):
        L.box((0,54-(i+.5)*108/n,12.7),(122,108/n-1.6,4.2),plank(L))
    if L.hi:
        for i in range(n):
            for s in [-1,1]:
                L.pin((48*s,54-(i+.5)*108/n,14.74),.68,.44,Iron,Z,4)

def drum(L,p,m,marked=False):
    with L.at(p):
        L.rod(O,Z*88.6,28.17,m,L.pick(14,9,6))
        if L.mid:
            for z in [3,29.,61.,87]:
                L.rod(Z*(z-1.4),Z*(z+1.4),29.1,fade(m,1.11),L.pick(14,8,6),False)
            if L.hi:
                L.rod((13,12,88),(13,12,91),4.6,Iron,8)
                L.pin((13,12,91),3.37,1.64,Tin,Z,6)
            if marked:
                a=np.linspace(-.75,.75,L.pick(7,4,3))
                L.grid(xyz(28.24*np.cos(a),28.24*np.sin(a),v([54,37])[:,None]),orig('ribbon'),flip=True)
        L.collider((0,0,44.4),(57.,57.,88.8))

def board(L,p,yaw=0,key='map',w=164,h=151):
    with L.at(p,angles=(0,0,yaw)):
        L.box((0,0,0),(6,w+9,h+9),Timber,L.pick(.87,0,0))
        L.rect((3.43,0,0),w,h,key)
        L.collider((0,0,0),(9,w+8,h+8))
        if L.hi:
            for s in (-1,1):
                L.box((4,0,s*(h*.5+1.61)),(4.21,w+8,4.36),Iron)
                L.box((5,s*(w*.5+1.61),0),(4.33,4.36,h+6.41),Iron)
            for j in range(7):
                x=L.r.uniform(-w*.36,w*.4);y=L.r.uniform(-h*.42,h*.34)
                L.pin((3.6,x,y),.86,1.31,Flare if j%2 else GoldPaint,X,5)
            if key=='map':
                for i in (-1,1):
                    with L.at((3.83,-w*.5+17,i*h*.27),angles=(7*i,0,0)):
                        L.rect(O,21.1,28.74,'log',X)
                        L.pin((.09,0,12.4),.84,1.1,Flare,X,6)

GoldPaint=paint('d8ac49',.59,.12)
def stool(L,p):
    with L.at(p,angles=(0,0,-13)):
        L.box((0,0,44),(42,43,6.3),Leather,L.pick(1.81,0,0))
        L.collider((0,0,37),(43,42,74))
        if not L.far:
            for s in (-1,1):
                L.rod((-20,19*s,2),(22,19*s,41),1.74,Iron,L.pick(5,3,3),False)
                L.rod((21,16*s,2),(-24,16*s,42),1.74,Iron,L.pick(5,3,3),False)
                L.rod((18,17*s,43),(26,17*s,78),1.74,Iron,L.pick(5,3,3),False)
            L.box((24,0,75),(5.1,46,19),Sage,L.pick(1.34,0,0),angles=(0,6,0))
            if L.hi:
                for s in (-1,1):L.rod((20*s,-21,2),(20*s,21,2),2.,Coal,6)

def desk(L,p,yaw=0,large=True,chair=True):
    # A reusable desk faces its operator along local +X.
    with L.at(p,angles=(0,0,yaw)):
        L.collider((0,0,39.6),(72.,187.,79.2))
        L.box((0,0,76),(74,188,6.47),Slats,L.pick(1.24,0,0))
        if L.mid:
            for s in (-1,1):
                L.box((0,s*81,68),(71,9,9),Slate)
                for b in (-1,1):L.box((30*b,s*81,34.2),(6.,6.,69.),Iron)
                L.box((0,s*81,16),(62,6,5),Slate)
                L.beam((32*s,-81,39),(32*s,81,69),3.61,4.41,Slate)
            L.box((0,60,54),(61,48,31),Deep)
            L.box((34,60,55),(2.61,46,29),Sage)
            L.box((36,60,59),(3,16,2),Iron)
        else:
            for s in (-1,1):L.box((0,s*81,36),(59,4,72),Sage)
        deskZ=79.31
        if chair:stool(L,(70,21,0))
        # VHF set with separate power supply and rolled field notes.
        with L.at((-9,-54,deskZ)):
            L.collider((0,0,21),(43,57,42))
            L.box((0,0,21.3),(42,56,42.6),Deep,L.pick(2.6,0,0))
            if L.mid:
                for z in [12,31]:
                    L.box((21,0,z),(3,54,18.3),Ink,L.pick(.76,0,0))
                    L.rect((22.71,0,z),44.21,16,'radio' if z>22 else 'switch')
            if L.hi:
                for d in (-1,1):
                    L.pipe([(22,24*d,7),(26,24*d,7),(26,24*d,36),(22,24*d,36)],1.13,Iron,5)
                    L.box((0,25*d,43.11),(29,4.7,2.74),Coal)
                for z in [11,31]:
                    L.pin((22.9,-18,z+2),1.21,.64,Led,X,6)
                    L.pin((23,13,z+2),2.3,2.84,Pewter,X,7)
                L.pipe([(-19,-24,18),(-32,-32,37),(-33,-9,48),(-12,-7,44),(3,-7,46),(12,-4,45)],
                       1.17,Cable,5,samples=10)
                L.box((5,-8,47),(10.7,27,6.66),Coal,1.61)
                L.box((5,1,44),(13,8,9),Steel,1.17)
        if large:
            with L.at((-12,8,deskZ)):
                L.collider((0,0,28.1),(26,52,56))
                L.box((0,0,3),(29,36,5),Tar)
                L.box((-7,0,21),(7,6,38),Iron)
                L.box((-1,0,36),(11.3,54,45),Tar,L.pick(2.14,0,0))
                L.rect((4.9,0,36),46,39,LitScope,X)
                if L.mid:
                    L.box((29,0,2.6),(18,48,4.4),Coal,L.pick(.84,0,0))
                    L.rect((29,0,4.94),44,16,'keys',Z,X)
                if L.hi:
                    L.pin((4.81,24,16),.86,.39,Led,X,6)
                    L.pipe([(-8,0,23),(-23,0,11),(-28,-11,11),(-33,-34,24),(-22,-45,27)],.87,Cable,5,samples=9)
                    L.box((28,32,1.9),(8.44,6.,3.71),Ink,1.57)
        if L.mid:
            with L.at((15,61,deskZ),angles=(0,0,11)):
                L.box((0,0,1),(29,25,2.02),Leather)
                L.rect((0,0,2.17),22,26,'log',Z,-X)
                L.box((-11,0,2.7),(2.74,9.,1.31),Pewter)
                L.rod((-6,6,3.3),(8,4,3.3),.47,Marine,4,False)
        if L.hi:
            for j in range(4):
                L.box((-19.4,37.1+j*9.17,deskZ+13.41),(24,8.41,27.07),[Sage,Steel,Ink,Deep][j],.69)
                L.rect((-7.1,37.1+j*9.17,deskZ+17),5.41,8,'serial',X)
            L.lathe((15,83,deskZ),[(0,4.21),(.8,5.),(11,5.1),(11,4.37),(1,4.03)],Pale,9,caps=False)
            L.pipe([(15,87,9+deskZ),(15,91,9+deskZ),(15,91,3+deskZ),(15,87,4+deskZ)],.71,Iron,5)
            L.disc((15,83,deskZ+3),4.13,Leather,Z,9)

def lockers(L,p,yaw=0):
    with L.at(p,angles=(0,0,yaw)):
        L.collider((0,0,93),(49,132,186))
        L.box((0,0,94),(49,132,184),Deep,L.pick(1.21,0,0))
        if L.mid:
            for j in [-1,0,1]:
                y=43.7*j
                L.box((25.7,y,94),(4.1,42.3,181.),fade(Sage,1.+.094*j),L.pick(.51,0,0))
                L.box((29,y+14,81),(4.6,4,13),Coal)
                if L.hi:
                    L.rect((28.07,y,134),22,11,'serial',X)
                    for z in [27,162]:
                        for k in range(4):
                            L.box((28.31,y,z+3.1*k),(1.14,28,1.61),Coal)
                    L.pin((31.67,y+14,93),2.14,1.37,Pewter,X,6)

def bed(L,p,yaw=0,blanket=False):
    with L.at(p,angles=(0,0,yaw)):
        L.collider((0,0,25),(197,77,50))
        L.box((0,0,44),(194.,74,12),Felt,L.pick(4.2,0,0))
        L.box((-68,0,55),(37,57,13),fade(Felt,1.28),L.pick(5.3,0,0))
        if L.mid:
            for s in (-1,1):
                L.box((0,37.8*s,38),(197,4,4),Iron)
            for x in [-84,1,84]:
                for s in [-1,1]:L.rod((x,32*s,2),(x,-36*s,39),2.1,Iron,L.pick(6,4,3),False)
                L.pin((x,0,19),3.31,3.61,Pewter,X,5)
        else:
            for x in [-81,81]:L.box((x,0,21),(6,71,41),Coal)
        if blanket:
            t=np.linspace(0,1,L.pick(13,5,3))
            x,y=np.meshgrid(-41.+t*132.,(t-.5)*79.)
            z=51.93+.97*np.sin(.39*x+.21*y)+.72*np.sin(.44*y)
            z-=21.41*soft((abs(y)-33.)/6.)
            L.panel(xyz(x,y,z),Camo,Z,Camo)
            if L.hi:
                L.pipe(xyz(x[:,0],y[:,0],z[:,0]),1.51,Twill,4,caps=False)
                L.pipe(xyz(x[:,-1],y[:,-1],z[:,-1]),1.51,Twill,4,caps=False)
        elif L.mid:
            L.rod((54,-31,63),(54,31,63),13.11,fade(Felt,.76),L.pick(11,6,3))
            if L.hi:
                for y in [-18,18]:L.rod((54,y-3,63),(54,y+3,63),13.67,Deep,10,False)
        if L.hi:
            for s in [-1,1]:L.rod((-95,s*25,1.5),(95,s*25,1.5),1.61,Ink,4,False)
            L.box((21,17,17),(67,32,28),Olive,2.11)
            L.rect((21,33.2,17),30,15,'kit',Y)

def supplies(g):
    L=g.piece('ChartDesk','Fittings','Equipment')
    desk(L,(-464,-1355,0),90,False,True)
    board(L,(-464,-1442,181),90,'map',174,163)
    board(L,(-281,-1441,164),90,'notice',91,93)
    L=g.piece('Cabinets','Fittings','Equipment')
    lockers(L,(225,-928,0),-90)
    hardcase(L,(358,-958,0),-79,Sage,'serial')
    L=g.piece('Magazines','Fittings','Equipment')
    for j in [-1,1]:
        hardcase(L,(613+j*48,-1363,0),90,Green if j<0 else Sage)
    hardcase(L,(637,-1362,46),84,Sage,'kit')
    drum(L,(434,-1359,0),Deep,True)
    L=g.piece('Berths','Fittings','Equipment')
    bed(L,(-570,1015,0),0,True)
    hardcase(L,(-389,991,0),86,Green,'gym')
    bed(L,(306,1362,0),180,False)
    board(L,(-398,903,143),90,'notice',119,114)
    L=g.piece('Batteries','Fittings','Equipment')
    hardcase(L,(665,1330,0),-111,Deep,'serial')
    hardcase(L,(671,1327,45),-113,Green,'box')
    hardcase(L,(572,1293,0),-88,Sage,'gym')
    drum(L,(797,1183,0),Iron)
    L=g.piece('Control','Fittings','Equipment','RearWalkR')
    desk(L,(-843,1074,DECK),0,True,True)
    L=g.piece('Archive','Fittings','Equipment','RearWalkR')
    hardcase(L,(-573,954,DECK),94,Green,'kit')
    hardcase(L,(-579,956,DECK+46),87,Deep,'gym')
    L=g.piece('CourtStack','Fittings','Equipment')
    with L.at((-64,-467,0),angles=(0,0,13)):
        pallet(L)
        L.hit(-61,61,-54,54,0,14.8)
        hardcase(L,(-29,0,14.7),0,Sage)
        hardcase(L,(29,0,14.7),0,Green,'serial')
        hardcase(L,(3,6,60),10,Deep,'kit')
        drum(L,(13,-104,0),Steel,True)
        drum(L,(-46,-118,0),Olive)
