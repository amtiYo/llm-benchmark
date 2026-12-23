"""Cairn 74 panoramic observation hood, master grips and mechanical repeaters."""
from tank_core import *

# Painted alloy, glass-filled polymer and worn neoprene. Neutral steel catches
# the changing sky light. A little spill is baked into the switchgear.
BRACKET=paint('67726a',.58,.27,0,.91,'grit')
COAT=paint('525c57',.66,.26,0,.93,'milled')
STEPPED=paint('3b4341',.58,.22,0,.89,'milled')
SHADE=paint('181c1c',.84,.01,0,.97,'gasket')
TREAD=paint('343b38',.77,.02,0,.96,'gasket')
HARD=paint('283133',.55,.18,0,.89)
GROUND=paint('15191a',.71,.04,0,.94)
SOCKET=paint('52564f',.42,.49,0,.71)
WORN=paint('83847b',.53,.61,0,.87)
STUD=paint('a39c83',.43,.57,0,.86)
SWITCH=paint('616863',.57,.14,.012,.87,'grit')
IVORY=paint('e1d6b1',.53,.19,.09,.75)
SAFETY=paint('d6462e',.47,.16,.041,.59,'grit')
LABEL=paint('edead8',.54,.12,.028,.76)
DIAL=paint('f9fff8',.43,.02,1.34,.1)
LCD=paint('f0ffe6',.4,.02,1.18,.16)
BLACKOUT=paint('161e20',.62,.02,.28,.11)
LIME=paint('b9e8bc',.44,.08,1.62,.04)
CYAN=paint('94d9d4',.43,.09,1.82,.05)
AMBER=paint('ffb24c',.38,.1,1.7,.04)
WARM=paint('d4a654',.47,.14,.52,.52)
DULL=paint('3d4c46',.49,.18,.014,.7)
FUSE=paint('bc8a45',.68,.19,.0,.78)

def gasket(x,y,z,c):
    # A chamfered aperture with rounded transitions rather than a flat rectangle.
    base=[(y,z-c-.92),(y-.19,z-c-.37),(y-.53,z-c+.04),
          (y-c+.04,z-.53),(y-c-.37,z-.19),(y-c-.92,z)]
    pts=[]
    for s,t in ((1,1),(-1,1),(-1,-1),(1,-1)):
        pts.extend(V(x,s*u,t*v) for u,v in (base if s==t else reversed(base)))
    return pts

def hood():
    # Build from the outer dashboard toward the free aperture. The matte lens
    # baffle flares away from the pilot to leave a generous, unglazed field.
    sections=(
        (25.,61.,39.,9.,SHADE),(26.,44.,29.,8.,TREAD),
        (25.2,38.,22.,7.,TREAD),(26.87,36.14,20.86,7.,SHADE),
        (27.7,36.2,20.39,7.,GROUND),(28.18,36.19,19.93,7.,HARD),
        (27.63,34.8,19.32,7.,HARD),(27.94,34.39,18.95,7.,SHADE),
        (28.73,34.37,18.88,7.,TREAD),(29.61,34.86,19.02,7.,GROUND),
        (30.45,34.72,18.91,7.,STEPPED),(30.75,33.94,18.12,7.,COAT),
        (30.75,30.68,16.9,6.42,BRACKET),(30.98,30.38,16.5,6.13,HARD),
        (31.46,30.04,16.01,5.96,SHADE),(31.38,29.52,15.77,5.61,HARD),
        (31.39,29.14,15.55,5.37,STEPPED),(32.29,28.77,15.21,5.21,SOCKET),
        (32.91,28.47,14.95,5.14,GROUND),(33.53,28.25,14.87,4.92,BRACKET*.88),
        (33.72,27.87,14.48,4.69,HARD),(34.14,27.75,14.39,4.61,SHADE),
        (34.55,27.81,14.46,4.62,HARD),(35.04,28.22,14.89,4.77,HARD))
    for a,b in zip(sections,sections[1:]):
        left,right=gasket(*a[:4]),gasket(*b[:4])
        for i,j in run(list(range(len(left)))):
            p,q,r,s=left[i],left[j],right[j],right[i]
            n=(s-p).cross(q-p).unit()
            quad(p,q,r,s,a[4],n)
    for s in S:
        # Rounded bolsters keep stray light off the optics.
        with frame((28.4,33.*s,.06),Z,-s*4):
            box(O,(4.36,5.57,24.4),HARD,1.07)
            box((-1.4,0,0),(3.25,4.9,23.12),TREAD,1.06)
            for i in range(-4,5):
                box((-2.67,0,i*2.35),(.89,4.46,1.89),TREAD,.36)
        for t in S:
            with frame((30.94,s*28.29,t*11.07),X,-s*t*47):
                box(O,(3.3,4.39,3.8),COAT,.52)
                box((-1.61,0,0),(1.6,3.6,3.4),HARD,.46)
                quarter(V(-2.39,0,0),.9,t*22.)
            # Yellow registration marks on the four catches.
            bar((29.4,s*27.3,t*10.4),(29.4,s*28.1,t*9.6),.31,.38,FUSE,up=X)

def quarter(c,r,angle):
    with frame(c,X,angle):
        cylinder((.14,0,0),(-r*.21,0,0),r*1.17,HARD,10)
        cylinder((-r*.17,0,0),(-r*.48,0,0),r,SOCKET,10,r*.937)
        disk((-r*.501,0,0),-X,r*.91,WORN,10)
        panel((-r*.537,0,0),Y*r*.28,Z*1.46*r,GROUND,-X)
        panel((-r*.558,.104*r,0),Y*r*.057,Z*1.386*r,STUD,-X)

def hinge(s):
    # Starboard release lever. Port quadrant carries the dioptre drum.
    with frame((30.3,s*28.81,.06),Z,7*s):
        box((1.3,0,0),(4.27,4.87,16.97),STEPPED,.84)
        box((-.48,0,0),(1.23,4.27,15.89),COAT,.43)
        for t in S:
            quarter(V(-1.11,.16*s,t*6.79),.61,t*37)
        if s>0:
            with frame((-1.5,-.51,0)):
                cylinder((0,0,-5.43),(0,0,5.43),1.1,HARD,10)
                for t in S:
                    box((0.,.21,4.53*t),(2.83,2.69,1.59),BRACKET,.28)
                    bolt((0,0,5.33*t),Z*t,.64,SOCKET)
                cylinder((0,0,-3.19),(0,0,3.19),1.27,TREAD,14,bv=.21)
                for j in range(6):
                    z=-2.56+j*1.03
                    cylinder((0,0,z-.16),(0,0,z+.16),1.37,STEPPED,12,cap=False)
                for t in S:
                    cylinder((0,0,3.34*t),(0,0,3.73*t),1.19,FUSE,10,cap=False)
        else:
            c=V(-1.23,.3,0)
            cylinder(c,c-X*2.18,2.24,HARD,20,bv=.28)
            for i in range(12):
                with frame(c,X,i*30):
                    box((-1.19,0,2.19),(1.21,.38,.32),SWITCH,.07)
            disk(c-X*2.206,-X,1.95,COAT,16)
            with frame(c-X*2.23,X,-34):
                panel(O,Y*.27,Z*2.64,IVORY,-X)
                panel((-0.013,0,0),Y*2.64,Z*.27,IVORY,-X)
            for t in S:
                for i in range(5):
                    p=V(-1.15,.22,(3.11+i*.51)*t)
                    panel(p,Y*(.48 if i%2 else .96),Z*.14,IVORY,-X)
        for j in range(4):
            y=(2.65-.36)*s
            z=4.26-j*2.68
            box((.15,y,z),(2.73,1.12,1.92),BRACKET,.21)
            panel((-1.24,y,z),Y*.39,Z*1.31,(AMBER,DULL,LIME,LIME)[j if s<0 else 3-j],-X)

def annunciator():
    # Reticle buses, quarter-turn latches, seam screws and an etched fascia.
    for s in S:
        for i in range(2):
            c=V(30.42,s*(6.78+i*10.68),16.34)
            box(c+X*.48,(2.79,2.3,2.71),STEPPED,.42)
            quarter(c-X*.95,.67,s*31.*(1-i)+13*i)
        with frame((30.13,12.12*s,16.48)):
            box((.43,.0,.0),(3.57,8.35,3.18),COAT,.47)
            box((-1.18,0,.0),(1.09,7.77,2.41),HARD,.29)
            for i in range(4):
                y=s*(i-1.5)*1.78
                with frame((-1.68,y,0.)):
                    box((-.06,0,0),(.71,1.37,1.59),SWITCH,.19)
                    m=(LIME,LIME,DULL,AMBER)[i if s<0 else 3-i]
                    panel((-.436,0,.204),Y*.91,Z*.34,m,-X)
                    panel((-.44,0,-.372),Y*.64,Z*.11,IVORY,-X)
                    panel((-.44,0,-.138),Y*.64,Z*.08,IVORY,-X)
    with frame((31.51,0,17.),Y,-17.5):
        box((1.26,0,.03),(4.3,11.44,5.73),STEPPED,.56)
        box((-.82,0,.03),(.51,10.48,4.99),HARD,.14)
        label((-1.12,0,.06),Y*10.08,Z*4.68,'trim',LABEL,offset=.025)
        for i in range(3):
            y=(i-1)*3.
            with frame((-1.25,y,-1.45),X,(-8,37,-31)[i]):
                cylinder((0,0,0),(-.78,0,0),.68,HARD,12,bv=.11)
                cylinder((-.71,0,0),(-1.22,0,0),.56,SWITCH,10,bv=.1)
                panel((-1.234,.0,.28),Y*.15,Z*.43,IVORY,-X)

def repeater(s):
    # Recessed can, sealing bead, spun locking ring and engraved datum.
    with frame((31.7,22.9*s,11.1),Z,31*s),frame(O,Y,-16):
        box((3.42,s*.2,.21),(3.76,8.62,8.08),STEPPED,1.06)
        cylinder((4.92,0,0),(.048,0,0),4.12,HARD,28,4.14,bv=.27)
        ring((.18,0,0),X,4.38,3.47,.78,COAT,32)
        ring((-.184,0,0),X,3.78,3.43,.36,WORN*.8,32)
        ring((-.268,0,0),X,3.62,3.34,.51,HARD,32)
        disk(O,-X,3.46,BLACKOUT,32,ref=Y)
        for i in range(4):
            with frame(O,X,45.+90.*i):
                quarter(V(-.206,0,4.06),.223,21.+i*28)
        box((2.44,0,4.44),(3.11,4.12,1.78),COAT,.34)
        box((2.64,4.29*s,.14),(3.41,1.67,3.62),HARD,.36)
        cylinder((2.43,4.2*s,0),(2.43,5.43*s,0),1.23,SOCKET,8,flat=True)
        pipe([(2.43,5.12*s,0),(2.43,5.83*s,0),(2.43,6.74*s,.62),
              (2.43,6.98*s,1.46),(2.43,6.83*s,2.16),(2.54,5.92*s,3.5),
              (2.64,5.53*s,5.12),(2.51,5.21*s,7.52)],.42,TREAD,7)
        if s>0:
            face([(-.58,0.,2.83),(-.58,-.34,3.43),(-.58,.34,3.43)],AMBER,-X)
            panel((-.58,0,1.54),Y*.089,Z*.79,AMBER,-X)
            for t in S:
                panel((-.58,1.54*t,0),Y*.43,Z*.079,LIME,-X)
        else:disk((-.079,0,0),-X,3.4,DIAL.uv('motion'),36,ref=Y)

def movers():
    m=open_mesh('Compass')
    disk((-.112,0,0),-X,3.4,DIAL.uv('heading'),36,ref=Y)
    finish(m,0)
    # This miniature plan tracks the hull independently of the compass card.
    m=open_mesh('Bearing')
    with frame((-.226,0,0)):
        panel(O,Y*.96,Z*1.92,CYAN,-X)
        face([(0,0.,1.26),(0,.48,.96),(0,-.48,.96)],CYAN,-X)
        for s in S:
            panel((0,.63*s,0),Y*.18,Z*1.77,CYAN*.72,-X)
            for i in range(3):
                panel((-.033,.63*s,.439*(i-1)),Y*.18,Z*.085,BLACKOUT,-X)
        disk((-.04,0,.16),-X,.34,BLACKOUT,10)
        panel((-.054,0,-.59),Y*.68,Z*.28,BLACKOUT,-X)
    finish(m,0)
    m=open_mesh('Needle')
    with frame((-.223,0,0)):
        face([(0,-.144,-.68),(0,.144,-.68),(0,.063,3.029),(0,-.063,3.029)],AMBER,-X)
        panel((-.016,0,2.64),Y*.079,Z*.74,WHITE.m(glow=1.49),-X)
        cylinder((.083,0.,0.),(-.244,0,0),.42,STEPPED,12,bv=.064)
        disk((-.265,0,0),-X,.24,STUD,10)
    finish(m,0)

def master(s):
    # Matched to the same clenched glove sockets as the pilot's seat.
    with frame((26.,19.1*s,-15.86),Z,-s*23.):
        box((3.03,0,-7.41),(9.,8.81,7.4),STEPPED,1.31)
        cylinder((0,0,-6.8),(0,0,6.5),1.79,HARD,12)
        cylinder((0,0,-5.91),(0,0,5.68),2.02,TREAD,14,bv=.35)
        for t in S:
            cylinder((0,0,t*5.09),(0,0,t*5.91),2.37,STEPPED,12,bv=.13)
        for j in range(6):
            z=-4.55+j*1.62
            cylinder((0,0,z),(0,0,z+.42),2.091,TREAD*.91,12,cap=False)
    with frame((26.,19.1*s,-15.86),Z,s*16.):
        box((-.25,.0,6.17),(5.27,5.26,3.28),STEPPED,.89)
        box((-.55,0,6.38),(5.42,5.26,2.33),HARD,.62)
        box((-.47,0,7.36),(4.92,5.08,1.42),COAT,.44)
        box((-.21,2.33*s,7.7),(3.44,.48,1.81),STEPPED,.17)
        cylinder((-.91,-.6*s,7.96),(-.91,-.6*s,8.4),1.48,HARD,12,bv=.09)
        cylinder((-.91,-.6*s,8.34),(-.91,-.6*s,8.71),1.21,SOCKET,12)
        if s>0:
            cylinder((-.91,-.6*s,8.55),(-.91,-.6*s,9.12),1.04,SAFETY,14,bv=.2)
            torus((-.91,-.6*s,9.074),Z,.69,.041,SAFETY*.78,14,4)
        else:
            cylinder((-.91,-.6*s,8.55),(-.91,-.6*s,8.92),1.09,TREAD,12,bv=.14)
            for angle in (0,90):
                with frame((-.91,-.6*s,8.962),Z,angle):box(O,(1.58,.29,.17),SWITCH,.067)
        for t in S:
            quarter(V(-3.26,1.66*s,6.31+t*.4),.192,t*42)
            bolt((1.13,1.69*t,8.07),Z,.263,SOCKET)
        with frame((-3.21,-.74*s,6.43),Y,-11):
            box(O,(1.03,1.86,1.71),GROUND,.27)
            box((-.38,0,0),(.83,1.42,1.57),STEPPED,.22)
            for i in range(4):
                z=-.53+.344*i
                box((-.79,0,z),(.23,1.14,.167),SWITCH,.063)
        cylinder((-3.08,.88*s,6.43),(-3.38,.88*s,6.43),.48,HARD,10)
        disk((-3.39,.88*s,6.43),-X,.315,AMBER if s>0 else LIME,10)
        # Knuckle guard, remote lead and an insulated elbow.
        bar((2.11,-1.*s,5.8),(3.52,-1.*s,3.4),1.41,.84,GROUND,.23)
        pipe([(2.,1.07*s,6.73),(3.72,1.07*s,6.73),(4.61,.94*s,5.97),
              (5.79,0.,1.38),(6.09,0.,-2.95),(6.,0.,-6.02)],.37,TREAD,8)

def lower():
    # Split eyebrow panels reveal the stabilisation display and etched controls.
    with frame((29.42,0,-14.16),Y,17.4):
        box((2.47,0.,-.81),(5.83,31.72,10.14),COAT,.96)
        box((-.007,0.,-.11),(2.48,29.31,7.74),STEPPED,.57)
        for s in S:
            with frame((-1.17,s*5.71,.38)):
                box(O,(.67,11.28,5.97),HARD,.31)
                box((-.31,0,0),(.64,10.89,5.59),GROUND,.18)
                label((-.65,0,0),Y*10.38,Z*4.82,'ready' if s<0 else 'bank',
                      LCD if s<0 else LABEL,offset=.022)
            for t in S:
                quarter(V(-.91,s*13.32,t*2.79),.39,t*23)
            with frame((-1.44,s*12.98,.2),X,27*s):
                cylinder((.27,0,0),(-.63,0,0),1.47,GROUND,14,bv=.16)
                cylinder((-.51,0,0),(-1.41,0,0),1.21,TREAD,12,bv=.17)
                for i in range(9):
                    with frame(O,X,i*40):box((-.99,0,1.146),(.64,.19,.23),STEPPED)
                disk((-1.446,0,0),-X,1.036,SWITCH,12)
                panel((-1.474,0,.59),Y*.199,Z*.83,IVORY,-X)
        for i in range(8):
            y=(i-3.5)*2.71
            box((-1.62,y,-3.07),(1.86,2.07,1.07),SWITCH,.24)
            panel((-2.574,y,-3.04),Y*1.44,Z*.22,IVORY,-X)
        for s in S:
            # Front switch guards under the lower panel.
            handle((-1.12,s*11.27,-3.79),(-1.12,s*.48,-3.79),-X,2.16,.31,SOCKET,7)
        box((-.67,.0,-6.76),(2.86,27.37,5.49),COAT,.54)
        box((-2.,0,-6.62),(.81,9.54,4.77),HARD,.24)
        label((-2.43,.0,-6.62),Y*8.92,Z*4.26,'status',LCD,offset=.032)
        for s in S:
            for i in range(4):
                with frame((-1.69,s*(6.27+i*1.86),-6.61)):
                    cylinder(O,(-1.,0,0),.74,HARD,8)
                    cylinder((-.92,0,0),(-2.41,0,.44*s),.26,WORN,8)
                    cylinder((-2.32,0,.42*s),(-3.28,0,.68*s),.361,SAFETY if i==3 else IVORY,8)
    for s in S:
        pipe([(32.,17.54*s,-16.97),(30.76,16.42*s,-13.21),(30.48,15.72*s,-12.63),
              (30.37,14.92*s,-12.52),(30.12,13.63*s,-12.91),(30.03,13.31*s,-16.81)],.42,HARD,8)

def build():
    movers()
    m=open_mesh('Pit',519)
    hood()
    for s in S:
        hinge(s);repeater(s);master(s)
    annunciator();lower()
    finish(m,43,9.45,.49)
if __name__=='__main__':build()
