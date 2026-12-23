"""External visual models for the patrol boat and truck swivel stations."""
from forge import *
from fleet import *
BY=paint('353b3b',.52,.47,0,.84)
MANG=paint('333a37',.56,.36,0,.86)
PHOS=paint('464b47',.55,.34,0,.91)
DULL=paint('56594f',.57,.31,0,.89)
GASKET=paint('161a19',.77,.04,0,.72)
CASE=paint('535d45',.68,.09,0,1)
PAINT=paint('616952',.59,.18,0,.89)
def cradle(jeep=False,full=True):
    x=24 if jeep else 13
    z=29 if jeep else 28
    r=31 if jeep else 19
    cylinder((0,0,-1.7),(0,0,5),r,BORDER,18 if full else 8)
    cylinder((0,0,5),(0,0,8),r*.77,PAINT,17 if full else 8)
    if full:
        for i in range(10):
            t=tau*i/10
            bolt((cos(t)*r*.86,sin(t)*r*.86,5),Z,1.14,CAST)
        label((-6,0,8.05),-Y*13,-X*5,'serial',WHITE*.8)
    for s in S:
        A=V(-3,12*s,6)
        B=V(x,12*s,z)
        C=V(x+5,12*s,z)
        bar(A,B,5.3,9.3,MANG,1.25 if full else 0,up=X)
        cylinder(B-Y*s*4.9,B+Y*s*4.6,6.6,CAST,10 if full else 6)
        if full:
            bolt(B+Y*s*5,Y*s,2.95,STEEL,6)
            for i in range(5):
                t=i*tau/5
                stamp(B+V(4.7*cos(t),4.8*s,4.7*sin(t)),s*Y,.81,BLACK,5)
            bar((x+4,s*12,z-2),(x+8,s*12,8),4.2,5.4,DULL,.61)
            cylinder((x+6,10*s,6),(x+6,17*s,6),4.2,PHOS,8)
            box((x+7,12*s,7),(13,8,7.4),MANG,1.2)
            handle((-7,8*s,4),(-4,8*s,15),Y*s,4,1.2,STEEL)
    if jeep:
        # Split armour cheeks preserve sight clearance for a depressed gun.
        for s in S:
            with frame((56,28*s,33),Z,-s*12):
                shape=[V(-2,-17,0),V(-2,-16,16),V(-2,-11,22),V(-2,13,22),V(-2,18,16),V(-2,18,-20),V(-2,-17,-20)]
                prism(shape,X*4.7,OD)
                if full:
                    panel((-2.2,0,0),Y*30,Z*35,PAINT.uv('armor'),-X)
                    for a,b in corners:bolt((-2.3,a*13,b*14),-X,1.34,CAST)
                    box((-3.5,0,-8),(3,21,5),PHOS,.63)
                    label((-5.1,0,-8),Y*14,Z*4,'serial',WHITE*.79)
                    p=V(-3.2,0,8)
                    label(p,Y*15,Z*13,'warningplate' if s>0 else 'tag',WHITE*.78)
                    label((2.83,0,3),-Y*25,Z*34,'armor',PAINT)
                    for aa,bb in corners:bolt((2.9,aa*12,bb*14),X,1.26,CAST)
                    handle((-2,6,-3),(-2,-6,-3),-X,4,1.26,BY)
            bar((12,14*s,4),(53,30*s,21),5,7,OD,.74 if full else 0)
    elif full:
        # Weather-sealed azimuth drive and small electro-optical director.
        box((-14,0,11),(18,19,15),OD,2.3)
        label((-23.1,0,11),Y*13,Z*9,'tag',WHITE*.91)
        box((10,26,17),(24,17,26),PAINT,1.8)
        box((13,27,33),(21,15,12),DARK,1.5)
        round_light((24,27,33),X,5,LENS,BY,10)
        label((2.31,26,33),Y*12,Z*7,'serial',WHITE*.69)
        pipe([(-13,6,9),(-18,17,13),(-13,28,21),(2,29,25)],1.26,CABLE,6)
BORDER=paint('3b4341',.58,.29,0,.85)
def weapon(jeep=False,full=True):
    length=140 if jeep else 142
    if not full:
        box((6,0,0),(63,16,15),MANG)
        cylinder((31,0,0),(74,0,0),6.8,PHOS,7)
        cylinder((54,0,0),(length,0,0),3.7,BY,7)
        box((13,-21,0),(31,19,25),CASE)
        return
    # Receiver and top cover are visual shells only.
    box((4,0,-.8),(61,14,13.4),MANG,1.16)
    box((3,0,5.8),(57,14.4,4.6),PHOS,.76)
    box((6,0,8.4),(42,11,1.6),BY,.44)
    box((0,0,-6.8),(43,12.7,3.8),BY,.86)
    for s in S:
        box((2,s*7.4,-1.2),(47,1.3,7.3),PHOS,.27)
        for x in (-19,-13,-2,8,19,23):
            stamp((x,8.13*s,1.33),Y*s,.55,STEEL*.7,7)
            stamp((x,8.17*s,-3.3),Y*s,.46,BLACK,6)
        cylinder((0,7*s,0),(0,11*s,0),4.3,DULL,10)
        box((28,6.8*s,1),(8,3,14),BY,.47)
        bolt((27,8.38*s,4),Y*s,1.14,STEEL*.61)
        box((1,5.6*s,8.52),(27,.89,2.7),PHOS,.27)
        for x in (-10,12):bolt((x,5.61*s,9.91),Z,.58,STEEL*.78)
        box((-19,5.8*s,5.2),(6.1,2.7,8.7),DULL,.58)
        bolt((-19,s*7.2,5.6),s*Y,1.04,DARK)
        cylinder((26,8.7*s,8),(26,4*s,8),1.8,DULL,9)
    # Hinged carrying loop folded down on the receiver.
    handle((15,1,9.3),(25,1,9.3),Z,2,.61,CAST,7)
    label((-1,0,9.27),Y*7,X*13,'tag',WHITE*.91)
    box((-22,0,8.57),(5,11,3.1),PHOS,.41)
    box((-25,0,0),(5,16,14),CAST,.71)
    label((-27.6,0,0),Y*10,Z*8,'mil',WHITE*.88)
    # Spade grips and thumb paddles.
    for s in S:
        for z in (-4.2,4.2):
            bar((-24,4*s,z),(-31,11*s,z),2.3,2.1,PHOS,.47)
        cylinder((-31,11*s,-9),(-31,11*s,8),1.8,BY,10)
        cylinder((-31,11*s,-7.3),(-31,11*s,6.3),2.22,RUBBER,10)
        for z in (-6.9,-4.8,-2.7,-.6,1.5,3.6,5.7):
            cylinder((-31,11*s,z),(-31,11*s,z+.46),2.34,DARK*.8,10,cap=False)
        box((-29,4.2*s,4),(3.8,4,4.1),BY,.57)
        stamp((-31,4.2*s,4),-X,1.2,RED*.79 if s>0 else STEEL*.59,9)
    # Visually distinct air jacket, barrel taper and short flash hider.
    lathe(O,X,[(32,7.1,BY),(36,7.1,CAST),(38,6.25,PHOS),(64,6.25,DULL),(66,5.27,MANG),(73,4.3,BY),(84,3.91,BY),(111,3.17,BY),(length-14,2.86,PHOS),(length-12,3.6,BY),(length-2,3.6,DULL),(length,3.3,DARK),(length,2.35,BLACK),(length-5,2.35)],BY,14,False)
    stamp((length-4.9,0,0),X,2.34,BLACK*.5,12)
    for x,r in ((35,7.34),(61,6.44),(71,4.88),(78,4.52),(118,3.67)):
        cylinder((x,0,0),(x+1.6,0,0),r,DULL,13)
    for k in range(10):
        with frame(O,X,k*36):
            for i in range(4):
                x=41+i*5.7+(k%2)*1.36
                stamp((x,0,6.28),Z,1.44,BLACK*.65,7)
    for k in range(6):
        with frame(O,X,k*60):
            panel((length-6,0,3.59),X*6.4,Y*1.52,BLACK,Z)
    # Box and the first few visible links of a feed belt.
    box((15,-23,-1),(31,19,24),CASE,1.03)
    box((15,-23,10.8),(32,20,3.2),PAINT,.77)
    box((15,-23,-12.1),(32,20,2.8),PAINT,.54)
    label((15,-32.6,0),-X*23,Z*17,'boxplate',WHITE*.93)
    label((-.6,-23,-1),Y*14,Z*14,'boxplate',WHITE*.88)
    label((14,-23,12.44),Y*14,X*21,'serial',WHITE*.83)
    for s in S:
        box((15+16*s,-23,8),(1.6,8,9),PHOS,.37)
        box((15+16.9*s,-23,8),(1.1,5.2,4.9),CAST)
        x=15+s*10
        box((x,-21,-14),(3.7,25,4.1),MANG,.49)
        bar((x,-10,-14),(x,-7,-4),4,3.1,DULL,.71)
    for t in range(7):
        k=t/6.
        y=-16.6+k*10.4;z=13.2-k*k*7
        cylinder((1.5,y,z),(9.9,y,z),.89,BRASS,8,r2=.76)
        cylinder((9.9,y,z),(12.3,y,z),.73,BRASS*.72,7,r2=.21)
        for x in (3.3,7.2):cylinder((x,y,z),(x+1.33,y,z),1.03,DARK,7)
    # Backup ring and painted front post.
    box((-16,0,10),(6,8.4,3),PHOS,.61)
    ring((-16,0,14.2),X,3.55,2.74,2.8,BY,16)
    for y in S:
        box((-16,y*3.1,12.7),(3.2,.85,5),MANG,.26)
    box((62,0,9),(3.4,2.9,8.3),BY,.43)
    stamp((60.22,0,12.2),-X,.44,WHITE*.66,7)
