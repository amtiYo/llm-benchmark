"""Individual surface language and forward casings."""
from markings import *
from gear import GLOW,PEARL,BRASS,ARCTIC,VIOLET,SUNSET,OCEAN


def front_grip(m,k):
    m.panel([(169,-46),(236,-42),(226,-73),(216,-130),(193,-139),(163,-131),(181,-91)],-14,32,BLACK,4)
    m.panel([(165,-116),(216,-110),(219,-134),(185,-142),(158,-132)],-14,37,CARBON,3)
    m.panel([(164,-132),(218,-136),(216,-145),(171,-144)],-14,43,ANOD,2)
    if m.detail:
        for i in range(7):
            x=202-2.25*i
            m.box((x,-14,-65-i*8),(48,35,3.8),SOFT,1.2)
        m.box((188,-14,-138),(43,45,5),[LAGOON,FLARE,BRASS,HONEY][k],1.6)


def corona(m,x,y,r,k):
    with face(m,(x,y,0),(1,0,0)):
        m.tube([(-2,r),(2,r),(4,r-3),(4,r-6),(0,r-7)],STEEL,18)
        m.tube([(-1,r-4),(5,r-5),(5,r-9),(-1,r-9)],C19,18)
        m.arc((5,0,0),r-7,1.24,GLOW[k],0,360,22)
        m.lathe([(0,r-10),(2,r-10)],BLACK,18)
        m.plate(2.6,orbit((r-10)*.64,(r-10)*.64,12),GLOW[k])
        m.plate(2.8,orbit((r-10)*.26,(r-10)*.26,8),LIGHT)


def surge_trim(m):
    # Flux channel and embossed radiator.
    with face(m,(280,0,52),(0,0,1),(1,0,0)):
        m.box((.2,0,0),(5,47,251),C19,1.8)
        m.box((2.3,0,-13),(4,41,194),BLACK,1.3)
        m.plate(4.5,rect(17,154,4,center=(0,-16)),ION)
        for s in (-1,1):
            m.box((4,s*22,-11),(5.5,4,201),LAGOON,1.1)
            for i in range(4): m.box((6.4,s*22,-95+51*i),(3,7,9),NICKEL,.85)
        m.box((3.7,0,96),(5.8,44,43),PEARL,2)
        slash(m,0,96,18,FLARE,6.84)
        m.box((.3,0,-146),(12,44,38),ANOD,2)
        warning(m,0,-146,19,HONEY,6.44)
    for s in (-1,1):
        with m.at(scale=(1,s,1)):
            with face(m,(229,-42.5,32),(0,-1,0)):
                m.plate(.2,[(23,-3),(28,3),(66,4),(60,-1)],LAGOON)
                m.plate(.2,rect(9,1.2,center=(-74,2)),INK)
                code(m,-34,1,7,35,173,INK,.18)
                for i in range(3):
                    m.plate(.21,rotate(rect(3.1,13,center=(3+i*6,1)),28,(3+i*6,1)),LAGOON)
                for i in (-59,17,75): screw(m,i,0,3.2,ANOD,.15,8,False)
                wear(m,[(-92,9),(0,12),(78,4)],137,n=9,x=.22,width=.64)
            with face(m,(345,-42,-1),(0,-1,0)):
                screw(m,-2,2,9,STEEL,.2,12)
                for s in (-1,1):
                    m.plate(.18,rotate(rect(12,2,center=(0,s*13)),15,(0,s*13)),SEAL)
            m.rod((432,-30,6),(481,-27,6),4,NICKEL,10)
            m.rod((451,-28,3),(465,-28,3),5,FLARE,9)
            m.rod((469,-21,14),(490,-12,14),3.7,BLACK,8)
    m.rod((469,0,0),(486,0,0),31,C19,16,bevel=2)
    m.rod((486,0,0),(491,0,0),29,ION,16,bevel=1)
    m.rod((497,0,0),(506,0,0),28,ANOD,16,bevel=2)
    corona(m,515,0,22,0)


def breaker_trim(m):
    with face(m,(219,0,55),(0,0,1),(1,0,0)):
        m.box((-2,0,-25),(10,59,142),SUNSET,3)
        m.box((3,0,-25),(7,49,133),ANOD,2)
        m.box((6,0,-13),(4,43,95),BLACK,1.5)
        m.plate(8.13,rect(27,88,5,center=(0,-13)),GLOW[1])
        slash(m,0,-75,14,WHITE,6.75)
        for s in (-1,1):
            m.box((2,25*s,71),(12,29,53),SEAL,3)
            m.box((7,25*s,71),(6,20,47),ICE,2)
            screw(m,25*s,81,4.7,STEEL,10.06)
            m.plate(10.3,rect(14,8,center=(25*s,59)),INK)
    for s in (-1,1):
        with m.at(scale=(1,s,1)):
            corona(m,413,-39,33,1)
            m.rod((362,-39,0),(379,-39,0),40,C19,16,bevel=2)
            m.rod((379,-39,0),(386,-39,0),40,BRASS,16,bevel=1)
            m.rod((330,-39,0),(336,-39,0),37,STEEL,16)
            m.rod((343,-39,0),(349,-39,0),39,STEEL,16)
            m.rod((352,-39,0),(357,-39,0),39,GLOW[1],16)
            with face(m,(287,-63.5,0),(0,-1,0)):
                for j in range(5): m.plate(.34,rotate(rect(3.6,11,center=(j*7.5-16,21)),22,(j*7.5-16,21)),HONEY)
                for y,z in [(-27,4),(23,33),(19,-24)]: screw(m,y,z,4.4,ANOD,.34)
                wear(m,[(-29,30),(19,39),(31,29)],562,n=6,x=.2)
            with face(m,(180,-48.5,0),(0,-1,0)):
                m.plate(.14,rect(62,11,1.5,center=(9,-5)),BLACK)
                for i in range(5):
                    m.plate(.27,rect(7,7,.6,center=(-14+11*i,-5)),FLARE)
                    m.plate(.38,rect(2,7,center=(-15+11*i,-5)),GLOW[1])


def prism_trim(m):
    m.rod((315,0,0),(593,0,0),15,ANOD,12)
    for x,r in [(441,25),(470,26),(527,22),(563,23),(641,18)]:
        m.rod((x,0,0),(x+9,0,0),r,STEEL,14,bevel=1.5)
        m.rod((x+10,0,0),(x+14,0,0),r-1,BRASS,14,bevel=.8)
    for s in (-1,1):
        with m.at(scale=(1,s,1)):
            m.panel([(329,12),(433,20),(558,15),(598,10),(594,4),(361,4)],-19,9,C19,2)
            m.panel([(377,-11),(441,-17),(547,-14),(584,-9),(580,-5),(372,-4)],-20,8,C19,2)
            m.rod((375,-23,10),(570,-19,8),3.4,BRASS,10)
            m.rod((367,-23,-10),(575,-18,-8),3.3,BRASS,10)
            with face(m,(374,-34,19),(0,-1,0)):
                m.plate(.25,rect(32,3.2,.3),GLOW[2])
                screw(m,27,0,3.3,ANOD,.2,8,False)
            with face(m,(617,-26,0),(0,-1,0)):
                slash(m,0,-4,8,VIOLET,.38)
            m.rod((610,-18,0),(666,-12,0),8.4,C19,10,5.6)
            m.rod((640,-18,0),(664,-14,0),5,GLOW[2],10,3.7)
            m.rod((215,-16,26),(406,-15,21),5,ANOD,12)
    m.rod((653,0,0),(684,0,0),14,BRASS,16,bevel=1)
    m.rod((670,0,0),(676,0,0),17,VIOLET,16,bevel=1.4)
    corona(m,684,0,14,2)


def vortex_trim(m):
    with face(m,(161,0,54),(0,0,1),(1,0,0)):
        m.box((-1,0,0),(9,60,158),C19,3)
        m.box((3,0,12),(5,53,128),OCEAN,1.5)
        m.box((5.6,0,15),(3.3,39,113),SEAL,.95)
        m.plate(7.43,rect(23,91,5,center=(0,12)),GLOW[3])
        warning(m,0,-57,16,HONEY,3.7)
    for i in range(5):
        with m.at(rot=(i*72+36,0,0)):
            with face(m,(379,0,95),(0,0,1),(1,0,0)):
                m.box((-4,0,0),(5,35,91),ANOD,2)
                for s in (-1,1):
                    m.plate(2.33,rotate(rect(13,2.1,center=(0,s*7-4)),21,(0,s*7-4)),BLACK)
                for j in (-31,30): screw(m,0,j,5,NICKEL,-1.23)
            m.rod((272,0,46),(333,0,83),8,CARBON,10)
            m.rod((290,0,55),(327,0,79),9.2,BRASS,10,bevel=1)
            m.rod((306,0,65),(314,0,71),9.7,HONEY,10)
            m.rod((464,0,71),(491,0,46),7.3,NICKEL,10)
    for x,r,material in [(306,71,C19),(316,80,STEEL),(320,82,GLOW[3]),(342,90,C19),
                         (356,85,BRASS),(441,84,BRASS),(470,70,BLACK),(479,64,STEEL)]:
        m.rod((x,0,0),(x+5,0,0),r,material,22,bevel=1.3)
    corona(m,505,0,47,3)
    for s in (-1,1):
        with m.at(scale=(1,s,1)):
            with face(m,(141,-60,0),(0,-1,0)):
                m.arc((.62,0,0),13,1.4,BRASS,0,360,18)
                m.plate(.76,orbit(5,5,8),LIGHT)
            with face(m,(259,-55,19),(0,-1,0)):
                slash(m,0,0,14,INK,.22)
                screw(m,14,20,4.4,STEEL,.12)


def specialize(m,k):
    [surge_trim,breaker_trim,prism_trim,vortex_trim][k](m)


# Hinged cooling panels are authored around their rear mounting pivots.
# PRISM uses a rotary optical phase ring around its open visual axis.
VENTS = [(179,0,55),(166,0,61),(0,0,110),(128,0,60)]


def cooling_panel(m,k):
    glow=GLOW[k]
    if k==2:
        m.tube([(-77.5,51),(-76,52),(-75,47),(-77.5,46)],BRASS,48)
        for i in range(36):
            with m.at(rot=(10*i,0,0)):
                m.box((-64,0,57),(11,4.9,3),SEAL,1)
                m.plate(-77.83,rect(1.4,2.4 if i%3==0 else 1.3,.2,center=(0,48.5)),
                        glow if i%9==0 else BLACK,-1)
                if i%9==0:
                    m.plate(-77.87,rect(5.3,1,.2,center=(0,50.2)),GLOW[2],-1)
                if i%9 in (2,7):
                    m.plate(-77.92,orbit(1.42,1.42,10,(0,48.2)),C19,-1)
                    m.plate(-78.02,orbit(.9,.9,8,(0,48.2)),STEEL,-1)
                    m.plate(-78.1,rotate(rect(.5,1.4,center=(0,48.2)),42,(0,48.2)),BLACK,-1)
                if i%6==0:
                    m.box((-63,0,58.74),(6.4,2.1,1.1),BRASS,.31)
                elif i%3==0:
                    m.box((-63,0,58.58),(6.4,2.1,.95),ANOD,.25)
        m.tube([(-56,56.2),(-55.3,57.4),(-53.5,57.4),(-52.3,56.1)],BRASS,40)
        return
    length,half,width,step,count,mat=[(166,22,7.1,15.2,12,ANOD),(77,18.5,8,13,7,C19),
                                     (0,0,0,0,0,C19),(94,20,7,13.4,8,BRASS)][k]
    for side in (-1,1):
        m.box((length*.5,side*(half-1),.29),(length+8,4.2,8.6),STEEL,1.1)
        m.box((length*.5,side*(half-1),4.37),(length+6,3.8,1.67),C19,.5)
        for x in [5,length-4]:
            m.box((x,side*(half-1),4.6),(8.3,5.3,2.9),NICKEL,.71)
            with face(m,(x,side*(half-1),6.1),(0,0,1),(1,0,0)):
                m.plate(.07,orbit(1.47,1.47,7),BLACK)
    for j in range(count):
        x=j*step
        with m.at((x,0,2)):
            m.box((0,0,0),(width,2*half,5.6),mat,1.13)
            m.box((0,0,2.1),(width*.73,half*1.24,2.58),STEEL if k else C19,.69)
            m.box((0,0,-2.62),(width*.72,half*1.46,4.6),BLACK,.78)
            m.box((0,0,-4.55),(width*.48,half*1.54,2.55),glow,.55)
            m.box((0,0,3.41),(width*.41,half*.74,.52),
                  glow if j in (0,1,count-1) else SEAL)
            if j in (0,2,count-1):
                for s in (-1,1):
                    m.box((0,half*.71*s,2.8),(width*.63,half*.15,.82),HONEY)
    m.rod((-3,-half-3,0),(-3,half+3,0),4.8,C19,10,bevel=.77)
    for side in (-1,1):
        m.rod((-3,(half+1)*side,0),(-3,(half+4)*side,0),3.7,BRASS,10,bevel=.51)
