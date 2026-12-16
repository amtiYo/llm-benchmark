"""Branded field equipment. Three readable silhouettes for overhead discovery."""
from markings import *

GREEN = Surface('2da86a',.59,.08,tex=3,scale=1.42)
PINE = Surface('176749',.53,.1,tex=3,scale=1.5)
PATCH = Surface('97ffb5',.34,.12,2.4,5)
LEMON = Surface('ffbc31',.4,.22)
CHARGE = Surface('ffda6f',.28,.19,2.5,5)
GOLD = Surface('ac652a',.36,.44)
BLUE = Surface('287ec3',.36,.32)
DEEP = Surface('19496d',.38,.29)
SHIELD = Surface('55caff',.28,.24,2.6,5)
RUBBER = Surface('283139',.61,.12,tex=3,scale=1.45)
OPAL = Surface('c9e8f4',.24,.47,.23,5)
STEALTH = Surface('19272e',.31,.45)
UP = face_axes('xy')


def plus(m,at,height,mat,x=0):
    p=np.array([(-.18,-.5),(.18,-.5),(.18,-.18),(.5,-.18),(.5,.18),(.18,.18),
                (.18,.5),(-.18,.5),(-.18,.18),(-.5,.18),(-.5,-.18),(-.18,-.18)])
    m.plate(x,p*height+at,mat)


def bolt(m,at,height,mat,x=0):
    p=np.array([(.12,.5),(-.34,-.065),(-.04,-.065),(-.18,-.5),(.35,.07),(.018,.07)])
    m.plate(x,p*height+at,mat)


def crest(m,at,height,mat,x=0):
    q=np.array([(-.41,.4),(0,.5),(.41,.4),(.38,-.16),(.23,-.33),(0,-.5),(-.23,-.33),(-.38,-.16)])
    m.plate(x,q*height+at,mat)


def medical(m,lod):
    d=lod==0
    body=[(-299,-132),(-234,-208),(236,-208),(299,-134),(299,136),(232,207),(-234,207),(-299,139)]
    m.panel(body,-19,201,PINE,24 if d else 0,face='xy')
    m.panel(body,71,112,GREEN,25 if d else 0,face='xy')
    if lod<2:
        m.panel(body,18,24,RUBBER,5 if d else 0,face='xy')
        m.panel(body,33,9,PATCH if lod else ICE,2 if d else 0,face='xy')
    m.box((0,0,-118),(519,364,42),C19,10 if d else 0)
    # Broad central cross survives distance and the low oblique camera.
    with face(m,(0,0,126),(0,0,1),(1,0,0)):
        if lod<2:
            m.box((1,0,0),(14,282,308),PINE,6 if d else 0)
            m.box((7,0,0),(14,263,287),GREEN,6 if d else 0)
            plus(m,(0,0),216,ICE,14.4)
            plus(m,(0,0),174,PATCH,15.)
        else:
            plus(m,(0,0),229,PATCH,2.)
        if d:
            for a in range(4):
                with m.at(rot=(a*90,0,0)):
                    stroke(m,[(74,111),(111,111),(111,73)],5,ICE,14.7)
            text(m,'PATCH',0,-124,15.2,WHITE,14.7,w=.64,bold=.14,slant=.12)
            slash(m,0,126,14.4,WHITE,14.7)
    for s in (-1,1):
        with m.at(scale=(s,1,1)):
            # High-visibility webbing across the lid wraps the lower shell.
            m.box((204,0,5),(54,425,247),RUBBER,11 if d else 0)
            if lod<2:
                m.box((204,0,121),(43,396,28),PINE,6 if d else 0)
                m.box((204,0,134),(14,374,6),ICE)
                for q in (-1,1):
                    m.box((204,q*151,-116),(149,99,66),RUBBER,14 if d else 0)
                    m.box((204,q*210,17),(76,37,96),ANOD,7 if d else 0)
                    m.box((204,q*225,24),(58,17,53),BLACK,5 if d else 0)
                    m.box((204,q*233,29),(39,10,19),PATCH,2 if d else 0)
                    if d:
                        m.box((205,q*216,91),(39,19,37),C19,4)
                        m.box((205,q*218,-68),(47,11,69),BELT,4)
                        m.rod((173,q*237,15),(235,q*237,15),6.6,NICKEL,8)
            m.box((293,0,4),(25,249,162),PINE,8 if d else 0)
            m.box((304,0,0),(15,142,128),GREEN,6 if d else 0)
            with face(m,(312,0,0),(1,0,0)):
                plus(m,(0,0),87,PATCH,1.)
            if d:
                for q in (-1,1):
                    m.rod((283,q*107,66),(316,q*107,66),17,RUBBER,10)
                    m.rod((283,q*107,-60),(316,q*107,-60),17,RUBBER,10)
                m.panel([(-149,105),(-129,150),(128,150),(149,105),(123,96),(92,122),
                         (-92,122),(-123,96)],306,33,RUBBER,5,face='yz')
                m.box((306,0,140),(41,176,35),C19,7)
                for y in range(-65,76,15):
                    m.box((306,y,142),(44,7,37),HARD,2)
    for side in (-1,1):
        with face(m,(0,side*207,0),(0,side,0)):
            m.box((1,0,0),(28,294,141),PINE,8 if d else 0)
            if lod<2:
                m.plate(15,rect(253,107,9),C19)
                plus(m,(-78,0),68,PATCH,16.)
                text(m,'PATCH',39,5,29,ICE,16.,bold=.19,w=.65,slant=.1)
                if d:
                    tickrow(m,37,-25,137,12,22,GREEN,16.3)
                    for y in (-131,131):
                        for z in (-53,53): screw(m,y,z,6,NICKEL,15.2,8,False)
            else:
                plus(m,(0,0),91,PATCH,16.)


BELT=Surface('1d272d',.62,.085,tex=3,scale=1.6)
HARD=Surface('3e4c51',.44,.2)


def cells(m,lod):
    d=lod==0
    # Open three-cell carrier with beveled impact guards.
    m.box((0,0,-107),(579,432,72),C19,14 if d else 0)
    m.box((0,0,-68),(551,427,27),ANOD,7 if d else 0)
    for j in (-1,0,1):
        y=j*142
        z=7 if j else 19
        n=16 if d else 9 if lod==1 else 6
        m.rod((-279,y,z),(279,y,z),66,LEMON,n,bevel=6 if d else 0)
        if lod<2:
            m.rod((-137,y,z),(137,y,z),68,CHARGE,n)
            for s in (-1,1):
                m.rod((s*146,y,z),(s*162,y,z),73,ANOD,n)
                m.rod((s*243,y,z),(s*289,y,z),70,BLACK,n)
                m.rod((s*285,y,z),(s*305,y,z),55,GOLD,n,bevel=4 if d else 0)
                m.rod((s*299,y,z),(s*312,y,z),38,CHARGE,n)
                if d:
                    m.rod((s*312,y,z),(s*316,y,z),24,STEALTH,n)
                    m.rod((s*306,y,z),(s*318,y,z),16,NICKEL,n)
                    m.rod((s*165,y,z),(s*242,y,z),68,LEMON,n)
                    for i in range(3):
                        x=183+16*i
                        m.rod((s*x,y,z),(s*(x+6),y,z),69.7,TRIM,n)
                    with m.at((s*143,y,z)):
                        m.arc((0,0,0),68,4.7,C19,0,360,16,5)
        else:
            m.rod((-102,y,z),(103,y,z),69,CHARGE,n)
    for s in (-1,1):
        m.box((s*252,0,-4),(43,467,202),BLACK,11 if d else 0)
        m.box((s*251,0,82),(52,463,41),LEMON,8 if d else 0)
        for q in (-1,1):
            m.box((s*252,q*220,-7),(73,47,218),ANOD,11 if d else 0)
            if lod<2:
                m.box((s*252,q*230,0),(41,37,101),LEMON,7 if d else 0)
                m.box((s*256,q*248,0),(22,7,68),CHARGE)
            if d:
                m.box((s*252,q*199,103),(86,77,32),C19,6)
                with face(m,(s*252,q*199,119),(0,0,1),(1,0,0)):
                    screw(m,0,0,18,STEEL,.1,10)
        if d:
            m.rod((s*239,-174,94),(s*239,174,94),10,NICKEL,8)
            m.rod((s*255,-174,94),(s*255,174,94),10,RUBBER,8)
            m.rod((s*106,-224,0),(s*106,224,0),10,C19,8)
    # The raised black carrier bridge carries a battery symbol at a distance.
    m.box((0,0,88),(242,224,59),C19,12 if d else 0)
    with face(m,(0,0,116),(0,0,1),(1,0,0)):
        if lod<2:
            m.box((1,0,0),(16,192,209),GOLD,5 if d else 0)
            m.plate(9.4,rect(173,190,20),BLACK)
            bolt(m,(0,0),152,CHARGE,10.)
            if d:
                for s in [-1,1]:
                    for i in range(3):
                        m.plate(10.3,rect(11,28,center=(s*68,-39+i*39)),LEMON)
        else: bolt(m,(0,0),164,CHARGE,3.)
    for s in (-1,1):
        with face(m,(0,s*213,-25),(0,s,0)):
            m.box((0,0,0),(30,333,119),C19,8 if d else 0)
            if lod<2:
                m.box((10,0,0),(17,292,96),LEMON,4 if d else 0)
                m.plate(19,rect(266,77,7),INK)
                bolt(m,(-94,0),54,CHARGE,20)
                text(m,'POWER',26,2,34,ICE,20,w=.62,slant=.12,bold=.165)
                if d:
                    for side in (-1,1):
                        screw(m,151*side,0,10,STEEL,15.,8,False)
                        m.plate(16.,rect(93,7,center=(side*72,-52)),CHARGE)
            else:
                m.plate(16.,rect(287,68),CHARGE)
    if d:
        for i in (-1,1):
            m.rod((-237,138*i,80),(237,138*i,80),13.3,C19,10)
            m.rod((-113,138*i,80),(113,138*i,80),16,ANOD,10)


TRIM=Surface('283138',.4,.32)


def armor(m,lod):
    d=lod==0
    n=24 if d else 12 if lod==1 else 6
    # Low-profile shield dynamo, with a large six-sided illuminated wafer.
    with m.at(rot=UP):
        m.lathe([(-148,184),(-133,243),(-105,298),(-71,313)],STEALTH,12,False)
        if d:
            m.tube([(-132,239),(-129,254),(-116,271),(-113,254)],ANOD,18)
        m.lathe([(-96,274),(16,308),(52,271),(78,219)],DEEP,n,False)
        m.lathe([(-59,301),(-46,314),(3,315),(14,302)],SHIELD,n,False)
        m.lathe([(24,265),(57,263),(71,236)],BLUE,n,False)
        m.lathe([(58,204),(90,193),(104,166)],C19,12,False)
        m.lathe([(96,173),(116,154),(133,149)],DEEP,6,False,phase=pi/6)
        if lod<2:
            m.tube([(90,181),(97,185),(108,176),(108,166),(93,164)],SHIELD,n)
            m.tube([(55,238),(65,237),(79,221),(74,205),(56,209)],STEEL,n)
            if d:
                m.tube([(68,213),(89,218),(95,208),(94,189),(70,190)],ANOD,24)
                m.arc((112,0,0),156,7,OPAL,0,360,18,6)
    with face(m,(0,0,133),(0,0,1),(1,0,0)):
        crest(m,(0,0),224,SHIELD,1.)
        if lod<2:
            crest(m,(0,0),166,DEEP,1.9)
            crest(m,(0,0),118,OPAL,2.6)
            m.plate(3.1,[(0,50),(39,38),(33,-13),(0,-48)],BLUE)
    for i in range(6):
        with m.at(rot=(0,0,i*60)):
            m.panel([(-65,-113),(65,-113),(103,-65),(92,69),(43,92),(-47,92),(-99,61),(-108,-47)],
                    268,106,BLUE,14 if d else 0,face='yz')
            m.box((306,0,-12),(58,92,172),C19,12 if d else 0)
            m.box((333,0,-4),(17,49,121),SHIELD,5 if d else 0)
            if lod<2:
                m.panel([(175,57),(219,109),(293,108),(321,63),(299,21),(211,40)],0,116,
                        ICE if i%2==0 else ANOD,10 if d else 0)
                m.box((265,0,106),(72,86,20),C19,4 if d else 0)
                with face(m,(263,0,117),(0,0,1),(1,0,0)):
                    if i%2==0:
                        slash(m,0,0,33,SHIELD,.1)
                    else:
                        m.plate(.2,rect(55,14,2),SHIELD)
                if d:
                    with face(m,(321,0,0),(1,0,0)):
                        for y in [-69,69]:
                            screw(m,y,-37,12,NICKEL,.1,8,False)
                            m.plate(.38,rect(22,46,3,center=(y,14)),DEEP)
                    m.box((302,-51,-20),(55,12,121),ANOD,4)
                    m.box((302,51,-20),(55,12,121),ANOD,4)
                    m.box((274,0,-117),(72,105,24),RUBBER,5)
                    m.rod((215,-49,100),(215,49,100),8,STEEL,8)


def build(samples=48):
    for name,create in [('medical',medical),('power',cells),('armor',armor)]:
        for lod in range(3):
            m=Mesh()
            create(m,lod)
            bounds=np.array([m.arrays()[0][:,:3].min(0),m.arrays()[0][:,:3].max(0)])
            print(name,lod,'limits',np.round(bounds,3).tolist())
            m.write(name+('' if not lod else '_lod'+str(lod)),ao=samples,reach=.08,weight=.49)


if __name__=='__main__':
    build()
