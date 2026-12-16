"""Close-view engraved controls, coolant veins, winding cores and optics."""
from markings import *
from trims import specialize, VENTS, cooling_panel
import resonator
import resonance
import patina
import panels
from panels import SCREEN, SCREEN_NORMAL
from gear import NAMES, GLOW, DIAL, PEARL, ARCTIC, VIOLET, OCEAN, SUNSET, BRASS, make_gear

ACCENT = [REEF,SUNSET,VIOLET,HONEY]
SKIN = [ICE,FLARE,PEARL,OCEAN]
DARK = [LAGOON,Surface('852917',.42,.19),Surface('2c334a',.31,.45),Surface('1d4346',.4,.42)]


def dashboard(m,k):
    """Raised top display facing the operator, folding into the rear shroud."""
    paint=SKIN[k]
    trim=ACCENT[k]
    hot=replace(GLOW[k],glow=1.5)
    m.panel([(-209,13),(-209,27),(-184,24),(-117,65),(-112,56),(-103,18)],0,70,CARBON,4)
    for s in (-1,1):
        with m.at(scale=(1,s,1)):
            m.panel([(-201,-28),(-199,23),(-183,33),(-133,49),(-126,33),(-172,21),(-181,-22)],
                    -35,12,paint,3)
            m.panel([(-168,15),(-142,36),(-118,52),(-99,35),(-109,20),(-156,3)],
                    -33,16,DARK[k],3)
            m.panel([(-196,-28),(-191,-31),(-179,5),(-179,15),(-191,11)],-41,5,SEAL,1.3)
            for i in range(3):
                x=-154+8*i
                m.panel(rotate(rect(4,17,1,center=(x,20+i*4)),17,(x,20+i*4)),-41,3,BLACK,.5)
            with face(m,(-118,-41,32),(0,-1,0)):
                screw(m,-2,0,5,NICKEL)
                for i in range(3):
                    m.plate(.1,rotate(rect(2.2,12,center=(-7-i*4,2)),34,(-7-i*4,2)),HONEY)
    with face(m,SCREEN,SCREEN_NORMAL):
        m.box((-5.1,0,0),(12,75,73),BLACK,3)
        m.box((-1.15,0,0),(6,73,71),ANOD,2.4)
        m.box((.82,0,0),(3.3,69,67),C19,1.1)
        m.box((2.29,0,0),(2.2,58,51),SEAL,.7)
        panels.display(m,k)
        for corner in (-1,1):
            for side in (-1,1):
                screw(m,30.5*side,29*corner,2.25,STEEL,x=2.49)
            m.box((3.1,32*corner,-1),(3.1,3.8,43),trim,.95)
            for i in range(7):
                m.box((4.5,31.8*corner,-17+i*5.4),(.85,3.35,1.5),C19)
            m.plate(2.61,rect(18,1.1,center=(12*corner,28.5)),NICKEL)
        slash(m,0,28.6,4.7,WHITE,2.62)
        # Moulded lower lip with a single colour-keyed reflection.
        m.box((2.64,0.,-29.4),(1.15,38.,5.92),BLACK,.46)
        m.plate(3.34,rect(22.,2.19,.47,center=(0.,-29.45)),trim)
        m.plate(3.49,rect(11.9,1.14,.28,center=(0.,-29.45)),hot)
        for side in (-1,1):
            slash(m,15.1*side,-29.4,2.93,STEEL,3.54,w=.39,count=2)
        wear(m,[(-34,-30),(-34,30),(-30,33),(28,33)],917,n=11,x=2.61,width=.83)
        wear(m,[(33,-31),(33,29)],713,n=6,x=2.61,width=.53)
        wear(m,[(28,-32),(-26,-32)],510,n=6,x=2.63,width=.7)
    m.box((-195,0,29.3),(16,64,14.4),SEAL,1.5)
    for i in range(8):
        m.box((-195,-26.25+7.5*i,36),(9.4,4,4.2),C19,1)
    # A thin, recessed cam latch catches the light at the foot of the screen.
    m.box((-212,0,30),(19,59,9),SEAL,2.1)
    with face(m,(-212,0,34),(0,0,1),(1,0,0)):
        m.box((.13,0,0),(2.9,53,14),ANOD,.91)
        m.plate(1.71,rect(48,10.6,1.6),INK)
        m.plate(1.81,rect(24,8,.95),C19)
        slash(m,0.,0.,5.34,STEEL,1.93,w=.24)
        for side in (-1,1):
            screw(m,20.3*side,0.,3.1,STEEL,1.73,9,False)
            for j in range(3):
                m.plate(1.93,rect(1.18,4.,center=((7.1+j*1.83)*side,.0)),SEAL)
        wear(m,[(-24.,6.),(24.,6.)],438,n=6,x=1.84,width=.78)
    m.box((-99,0,43),(19,58,16),C19,2)
    for y in (-22,22):
        m.rod((-94,y,52),(-48,y,52),3.7,BLACK,10)
        m.rod((-91,y,52),(-69,y,52),4.6,ANOD,10)
        m.rod((-71,y,52),(-66,y,52),4.8,trim,10)


def backplate(m,k):
    motor=ACCENT[k]
    with face(m,(-62,0,51),(0,0,1),(1,0,0)):
        m.box((.15,0,0),(4,39,47),STEEL,1.4)
        m.box((2.3,0,.1),(2.82,36,45),BLACK,1)
        m.box((3.65,0,0),(2.1,31,42),C19,.88)
        slash(m,0,-10,11.3,motor,x=4.83)
        text(m,'RIPTIDE',0,1,3.85,WHITE,x=4.82,w=.63,bold=.14,slant=.12)
        code(m,0,11.2,6.5,25,843,STEEL,x=4.8)
        for side in (-1,1):
            m.plate(2.24,rect(.82,18,center=(18.4*side,2)),NICKEL)
        for y in [-12.4,12.4]:
            screw(m,y,-15.5,1.6,ANOD,4.71)
    for side in (-1,1):
        with m.at(scale=(1,side,1)):
            m.panel([(-113,11),(-90,46),(-54,42),(-34,31),(-58,22),(-99,-16)],
                    -33,17,DARK[k],3.7)
            m.panel([(-103,-13),(-83,30),(-72,38),(-61,36),(-52,21),(-78,-28)],-42,7,ANOD,1.45)
            m.panel([(-101,-15),(-83,20),(-76,24),(-69,14),(-86,-25)],-45,4,BLACK,1)
            m.panel([(-63,-38),(-47,-38),(-5,23),(-22,38),(-50,29),(-74,-17)],-39,7,SKIN[k],2)
            m.panel([(-24,-33),(-10,1),(3,21),(31,28),(58,17),(81,-24),(66,-39),(29,-38)],
                    -37,12,ANOD,2.3)
            m.panel([(51,20),(76,36),(128,34),(129,-9),(99,-34),(80,-31)],-36,15,SKIN[k],2.5)
            m.panel([(70,-19),(89,-33),(120,-35),(136,-5),(128,4),(92,1)],-45,8,C19,1.8)
            m.panel([(-34,40),(-24,48),(42,49),(67,27),(57,18),(-21,24)],
                    -31,20,C19,2.2)
            m.panel([(-79,15),(-77,27),(-63,34),(-62,29)],-46,4,HONEY,1)
            with face(m,(-84,-47,0),(0,-1,0)):
                screw(m,0,0,5.5,NICKEL)
                screw(m,11,-12,2.75,STEEL)
                screw(m,-8,12,3,ANOD)
            with face(m,(-44,-42.5,-4),(0,-1,0)):
                screw(m,-13,-13,4,ANOD)
                screw(m,12,25,3,STEEL)
                slash(m,1,4,11,DARK[k])
                with m.at(scale=(1,side,1)):
                    text(m,'0'+str(k+1),2*side,-9,4.4,INK,.18,w=.67)
                wear(m,[(12,-17),(21,3),(8,27)],152,x=.19)
            with face(m,(100,-43.6,18),(0,-1,0)):
                with m.at(scale=(1,side,1)):
                    text(m,NAMES[k],0,3,5.66,WHITE if k in (1,3) else INK,.2,w=.63,bold=.14,slant=.16)
                m.plate(.16,rect(29,1,center=(0,-2.5)),WHITE if k in (1,3) else INK)
                screw(m,21,-4,3.3,ANOD)
                screw(m,-21,-4,3.1,STEEL)
            with face(m,(100,-49,-12),(0,-1,0)):
                for i in range(5):
                    m.plate(.15,rotate(rect(4.5,17,.6,center=(-21+9*i,-1)),18,(-21+9*i,-1)),BLACK)
                wear(m,[(17,-11),(-18,-16)],382,n=5,x=.17)
            with face(m,(0,-41,34),(0,-1,0)):
                m.plate(.15,rect(47,6.5,1.7,center=(-9,1)),BLACK)
                m.plate(.25,rect(43,3.4,.9,center=(-9,1)),GLOW[k])
                m.plate(.35,rect(41,1.2,center=(-9,1.7)),LIGHT)
                for i in range(5):
                    m.plate(.43,rect(.9,5,center=(i*8.6-26,1)),C19)
                screw(m,20,1,3.8,STEEL)
            m.pipe([(-63,-42,27),(-65,-48,42),(-54,-49,48),(-36,-46,47),(-28,-39,39)],2.8,
                   CARBON,8,samples=13)
            m.pipe([(-60,-43,26),(-62,-46,39),(-53,-46,43),(-38,-44,43),(-31,-39,39)],1.9,
                   motor,8,samples=12)
            m.rod((-30,-48,39),(-30,-32,39),5,STEEL,10,bevel=.8)
            m.rod((-28,-47,39),(-28,-46,39),3,NICKEL,8)
    m.box((-19,0,50),(35,61,11),BLACK,2.3)
    for i in range(5):
        m.box((-32+i*6,0,54),(4,54,6),ANOD,1.1)


def bearing(m,k):
    """Exposed palette-coded fan that spins on discharge."""
    g=GLOW[k]
    m.lathe([(-6,29),(-4,32),(-2,32),(0,29)],BLACK,24,False)
    m.tube([(-2,31),(0,30),(1.5,28),(1.5,24),(-2,24)],STEEL,24)
    m.tube([(-1,23),(1,23),(1,19),(-1,19)],g,28)
    m.tube([(0,20),(1.4,19),(1.4,16),(0,16)],C19,28)
    m.lathe([(-1,16),(1,16),(2,13)],DARK[k],24)
    for i in range(7):
        with m.at(rot=(i*360/7,0,0)):
            m.plate(1.7,[(13,5),(21,10),(25,9),(20,-1),(15,-4)],ANOD)
            m.plate(1.83,[(17,2),(22,7),(23,5),(17,-1)],BLACK)
    m.lathe([(1.2,10),(2.5,10),(3,8)],ANOD,12)
    m.lathe([(2,7),(3.3,6)],g,10)
    m.plate(3.43,orbit(3,3,8),LIGHT)
    for i in range(12):
        with m.at(rot=(i*30,0,0)):
            m.plate(1.68,rect(2,2.7,.3,center=(26,0)),SEAL)


def body_trim(m,k):
    """Service cover and exposed bearing mount."""
    for side in (-1,1):
        with m.at(scale=(1,side,1)):
            with face(m,(23,-44,-6),(0,-1,0)):
                m.lathe([(-8,34),(-2,36),(0,34)],C19,24)
                m.tube([(-2,35),(1,35),(3,33),(3,30),(0,29)],ACCENT[k],24)
                if side<0:
                    with m.at((5,0,0)):
                        bearing(m,k)
                if side==1:
                    resonator.socket(m,k)
                m.arc((.7,0,0),35.4,1.2,STEEL,91,224,16,6)
    with face(m,(20,0,-37),(0,0,-1),(1,0,0)):
        m.box((-.25,0,0),(6,59,48),BLACK,2.5)
        for i in range(6):
            m.box((3,0,-18+7*i),(3,46,3),ANOD)


def sight_hood(m,k):
    """An open holographic instrument frame with a clear center."""
    h=DIAL[k]
    color=ACCENT[k]
    glow=GLOW[k]
    m.box((25,0,59 if k!=3 else 62),(93,61,15 if k!=3 else 24),CARBON,4)
    m.box((26,0,65 if k!=3 else 73),(81,65,10 if k!=3 else 21),ANOD,3)
    m.box((-8,0,67 if k!=3 else 75),(21,73,17),C19,3)
    for s in (-1,1):
        m.rod((28,s*27,62),(28,s*38,62),10,BLACK,12)
        m.rod((28,s*37,62),(28,s*40,62),8.35,STEEL,10,bevel=1)
    if k==0:
        ring=rect(73,64,17,3)
    elif k==1:
        ring=np.array([[-23,-33],[23,-33],[45,-4],[45,18],[27,33],[-27,33],[-45,18],[-45,-4]])
    else:
        ring=orbit(45,45,24,phase=pi/24)
    def band(x1,x2,outer,inner,material):
        a,b = inset(ring,-outer),inset(ring,-inner)
        m.loft([(x1,a),(x2,a)],material,False,False)
        m.loft([(x2,b),(x1,b)],material,False,False)
        m.loft([(x1,b),(x1,a)],material,False,False)
        m.loft([(x2,a),(x2,b)],material,False,False)
    with m.at((13,0,h)):
        band(-17,27,6.3,0,SEAL)
        band(-15,19,10.6,6.2,C19)
        band(10,20,11.6,10.3,ANOD)
        band(20,25,9.3,6.2,color)
        band(-15.7,-13.6,9,7.2,STEEL)
        band(-17.7,-14,5.1,2.2,ANOD)
        band(-17.85,-16.3,2.2,.7,BLACK)
        band(19,23,.4,-.92,replace(glow,glow=1.8))
        with face(m,(-17.75,0,0)):
            edge_path=inset(ring,-4.97)
            wear(m,np.vstack([edge_path,edge_path[:1]]),672+k,n=25,x=.025,width=.74)
            lip_path=inset(ring,-2.36)
            wear(m,np.vstack([lip_path,lip_path[:1]]),817+k,n=17,x=.059,width=.56)
        r=[36,45,0,44][k]
        for s in (-1,1):
            with m.at(scale=(1,s,1)):
                m.box((1,-r-6,-1),(37,13,22),ANOD,2.8)
                m.box((-17.2,-r-6,-1),(4.5,10,16),C19,1)
                m.box((-19.4,-r-6,1),(1.2,5.5,7.8),glow,.48)
                m.box((-20.15,-r-6,1),(.41,2.2,6.8),LIGHT)
                m.box((1,-r-12,-1),(24,6,14),color,1.7)
                with face(m,(1,-r-15,-1),(0,-1,0)):
                    screw(m,0,0,5.1,NICKEL)
                with face(m,(-17.88,-r+1,0)):
                    m.plate(.2,[(-3.9,-1.7),(-3.9,1.7),(1,0)],glow)
                if k!=3:
                    m.panel([(-12,-27),(-6,-34),(24,-34),(31,-9),(20,-6),(-5,-13)],-r-3,13,color,2)
                    with face(m,(-13.1,-r-2,-23)):
                        screw(m,1,-1,3.3,STEEL)
        with face(m,(-17.9,0,[32,33,0,45][k])):
            m.plate(.05,rect(11,2,center=(0,2.2)),glow)
            m.plate(.18,rect(5,1,center=(0,2.2)),LIGHT)
    with face(m,(-18.5,0,67 if k!=3 else 75)):
        for y in [-29,29]:
            screw(m,y,0,3.8,STEEL)


def prism_hood(m):
    glow=GLOW[2]
    with m.at((0,0,DIAL[2])):
        # Optical tunnel stays physically open through its full length.
        m.tube([(-71,51),(-59,56),(-23,56),(-5,48),(105,51),(121,57),(180,58),(188,56),
                (188,53),(160,52),(50,43),(-44,41),(-71,42)],C19,48)
        m.tube([(-77,52),(-71,58),(-57,58),(-52,53),(-56,47),(-69,42),(-77,42)],ANOD,48)
        m.tube([(-78,46),(-76,47),(-75,44),(-78,44)],BLACK,48)
        m.tube([(-78.4,44),(-77,44),(-77,43),(-78.4,43)],replace(glow,glow=1.26),48)
        m.tube([(-48,58),(-35,58),(-34,55),(-48,55)],VIOLET,48)
        m.tube([(136,56),(180,64),(189,61),(189,53),(157,53)],VIOLET,48)
        m.tube([(125,58),(132,58),(132,52),(125,52)],BRASS,48)
        for x in [-47,-1,60,101,156,182]:
            r=39+max(0,(x-8)*.07)
            m.tube([(x,r+4),(x+1.6,r+4),(x+1.6,r),(x,r)],BLACK,48)
        for x in [125,166]:
            r=39+max(0,(x-8)*.07)
            m.tube([(x,r+4),(x+1.3,r+4),(x+1.3,r),(x,r)],glow,48)
        for i in range(12):
            with m.at(rot=(i*30,0,0)):
                m.box((-40,0,58),(14,5,2.23),ANOD,.8)
        for i in range(4):
            with m.at(rot=(i*90,0,0)):
                m.plate(-78.66,[(-2.2,43.3),(0,39.6),(2.2,43.3)],LIGHT,-1)
                m.plate(181,[(-1.25,52.4),(0,47),(1.25,52.4)],glow,-1)
        for x in [9,97]:
            m.tube([(x-8,54),(x+8,54),(x+8,47),(x-8,47)],STEEL,32)
            for s in [-1,1]:
                m.box((x,s*50.5,-18),(21,10,27),ANOD,2.6)
                with face(m,(x,s*55.5,-18),(0,s,0)):
                    screw(m,0,0,5.7,NICKEL)
        with face(m,(53,-48,0),(0,-1,0)):
            m.lathe([(-.4,21),(7,23),(12,22),(14,18)],BLACK,24)
            m.lathe([(10,18),(15,18),(17,16)],ANOD,24)
            m.arc((16,0,0),16,1.3,BRASS,0,360,24)
            slash(m,0,0,13,ICE,17.4)
            for i in range(18):
                with m.at(rot=(20*i,0,0)):
                    m.box((10,0,22),(8,2.75,2.1),ANOD,.74)
        with face(m,(53,0,48),(0,0,1),(1,0,0)):
            m.lathe([(-1,16),(9,17),(16,14)],C19,24)
            m.arc((14,0,0),15,1.3,BRASS,0,360,24)
            tickrow(m,0,0,14,2,7,WHITE,16.2)
            text(m,'XR',0,6,3,WHITE,16.3)
        m.pipe([(-2,-43,-24),(6,-54,-25),(39,-57,-32),(119,-58,-4),(156,-57,-6)],
               3.8,BLACK,8,samples=14)
        m.rod((41,-59,-27),(68,-59,-18),5.2,BRASS,12,bevel=1.)
    with face(m,(-22,0,50)):
        m.box((0,0,0),(15,51,13),C19,2)
        text(m,'PRISM',0,0,5.8,WHITE,x=7.6,slant=.14)


def iris_leaf(m):
    """A closed PRISM uses eight curved vanes, each stowing in the bezel."""
    # The outline is repeated every 45 degrees. A second layer underlaps the
    # bevel by a fraction of a degree so the closed aperture has no pinholes.
    def point(r,t):
        a = radians(t+28.*(1-r/43.5)**1.37)
        return (r*cos(a),r*sin(a))

    def arc_path(r0,r1,a0,a1,n):
        return ([point(r,a0) for r in np.linspace(r0,r1,n)]+
                [point(r,a1) for r in np.linspace(r1,r0,n)])

    for r0,r1 in [(0,9),(9,20),(20,32),(32,43.5)]:
        for i in range(4):
            a0,a1 = (-22.5+i*11.25,-22.5+(i+1)*11.25)
            a0-=.27 if i==0 else 0
            a1+=.27 if i==3 else 0
            points=[point(r0,a0),point(r1,a0),point(r1,a1)]
            if r0>0: points.append(point(r0,a1))
            c=['14182e','222744','3a385f','252549'][i]
            mat=Surface(c,.24,.62,.09,5)
            if r0==0: mat=Surface('1a1933',.21,.66,.23,5)
            if r0>=32: mat=mat.tint(.86)
            m.plate(.0,points,mat,-1)
    m.plate(-.08,arc_path(4.5,43,-22.5,-20.4,9),BLACK,-1)
    m.plate(-.16,arc_path(16,39,-20.4,-19.,7),VIOLET,-1)
    m.plate(-.19,arc_path(32,40,-18.7,-14.5,4),replace(GLOW[2],glow=.64),-1)
    m.plate(-.11,arc_path(8.7,10,-16,10,2),replace(GLOW[2],glow=.55),-1)
    m.plate(-.11,arc_path(0.7,4.5,-39,-9,2),GLOW[2],-1)
    for j in range(3):
        a=j*7-1
        m.plate(-.09,arc_path(36,38+j,a,a+3.1,2),STEEL,-1)


def energy_core(m):
    """A caged hot gyroscope, kept separate for animation."""
    g=GLOW[3]
    m.ball((0,0,0),(56,60,60),g,20,10)
    m.tube([(-41,71),(-36,77),(-27,77),(-23,67),(-27,57),(-37,54)],BRASS,28)
    m.tube([(27,64),(30,74),(39,74),(43,69),(40,53),(31,51)],ANOD,28)
    for i in range(8):
        with m.at(rot=(i*45,0,0)):
            m.panel([(-36,55),(-28,71),(-12,76),(24,70),(33,66),(33,59),(3,62),(-23,56)],
                    0,17,C19,2)
            m.box((-9,0,74),(18,13,5),STEEL,1.5)
            m.box((-8,0,76),(11,6,2),HONEY,.7)
    m.arc((12,0,0),73,2,g,0,360,30)
    m.arc((19,0,0),73,3,NICKEL,0,360,30)


def finish(m,k):
    make_gear(m,k)
    specialize(m,k)
    dashboard(m,k)
    backplate(m,k)
    body_trim(m,k)
    if k==2: prism_hood(m)
    else: sight_hood(m,k)
    resonance.trim(m,k)
    patina.finish(m,4111+k,285)


def generate(bake=48,keys=(0,1,2,3)):
    panels.alerts()
    resonance.build(bake)
    resonator.energy()
    for k in keys:
        model=Mesh()
        finish(model,k)
        main_path=model.write(NAMES[k],ao=bake,reach=.059,weight=.59,close=True)
        moving=Mesh()
        if k==3: energy_core(moving)
        else: resonator.pod(moving,k,bearing)
        patina.finish(moving,782+k,58)
        core_path=moving.write(NAMES[k]+'_core',ao=min(36,bake),reach=.031,weight=.52,close=True)
        vent=Mesh()
        cooling_panel(vent,k)
        vent_path=vent.write(NAMES[k]+'_vent',ao=min(32,bake),reach=.024,weight=.43,close=True)
        c=Mesh()
        panels.bar(c,k)
        cell_path=c.write(NAMES[k]+'_cell')
        # Up close, the pickup retains the same finish and markings as the held version.
        close=Mesh.from_export(main_path)
        if k==3:
            with close.at((398,0,0)):
                close.append(Mesh.from_export(core_path))
            latch=Mesh()
            resonator.pod(latch,k,bearing)
            patina.finish(latch,785,58)
            core_path=latch.write('vortex_pod',ao=min(36,bake),reach=.031,weight=.52,close=True)
        with close.at((23,-54,-6),(0,0,-90)):
            # The cage is entirely internal on the sealed pickup model.
            inset_pod=Mesh.from_export(core_path)
            tri=inset_pod.t[0]
            inset_pod.t[0]=tri[inset_pod.v[0][tri,0].max(axis=1)>-.011]
            close.append(inset_pod)
        with close.at(VENTS[k]):
            close.append(Mesh.from_export(vent_path))
        panels.still(close,k)
        resonance.still(close,k)
        with close.at(panels.GAUGE):
            close.append(Mesh.from_export(cell_path))
        if k==2:
            iris=Mesh()
            iris_leaf(iris)
            iris.write('prism_iris')
            for i in range(8):
                with close.at((-61,0,110),(i*45,0,0)):
                    close.append(iris)
        close.write(NAMES[k]+'_world')

if __name__=='__main__':
    import sys
    generate(int(sys.argv[1]) if len(sys.argv)>1 else 48,
             [int(k) for k in sys.argv[2:]] or (0,1,2,3))
