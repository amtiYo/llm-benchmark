"""First-person commander and pilot controls. All motion is driven by MotorPose."""
from forge import *
from fleet import disk,handle
from instruments import PANEL,COAL,COVER,BUTTON,PRINT,SCREEN,AMBERLED,MINTLED,REDLED,keypad
NIGHT=paint('171d1f',.78,.05,0,.92,'sill')
SCOPE=paint('3b4341',.58,.22,0,.88,'sill')
FRONT=paint('39423f',.53,.29,0,.83)
RIM=paint('545f5c',.48,.39,0,.75)
RUBBERIZED=paint('262b2c',.74,.01,0,.89,'hypalon')
TREAD=paint('474b45',.68,.17,0,.96,'sill')
CLAWS=paint('626c65',.47,.38,0,.83)
BEZEL=paint('697166',.54,.31,0,.75)
PAD=paint('464b3a',.81,.06,0,.91,'cargo')
GLOWRED=paint('ff4624',.36,.1,1.46,.21)
INACTIVE=paint('515854',.39,.14,.12,.43)
WING=paint('ffc967',.42,.09,.92,.16)
GRAB=paint('d9a141',.57,.14,.05,.66)
def needle():
    begin('Needle',1452)
    # Zero azimuth points right, along +Y. Rotation follows the painted dial.
    prism([(0,-1.62,-.25),(0,5.86,-.11),(0,5.86,.11),(0,-1.62,.25)],-X*.112,GLOWRED)
    panel((-.142,5.31,0),Y*.88,Z*.11,WHITE.m(glow=1.5),-X)
    cylinder((-0.32,0,0),(.03,0,0),.61,COAL,12,bv=.072)
    disk((-.34,0,0),-X,.34,STEEL,10)
    save(14,1.4,.32)
def horizon():
    begin('Horizon',721)
    disk(O,-X,5.79,SCREEN.uv('attitude').m(glow=1.17),28,ref=Y)
    save(0)
HDG=paint('8ef1db',.49,.02,1.96,.14)
LUBBER=paint('ffbc4c',.48,.02,1.84,.12)
READOUT=paint('0c1616',.59,.01,.37,.11)
def card(name,radius,glow):
    # One low-poly annulus over the panel at display depth. The centre
    # cutout preserves the fixed aircraft, car or vessel symbol beneath it.
    begin(name)
    m=SCREEN.uv('compass').m(glow=glow)
    for i in range(56):
        a=i*tau/56;b=(i+1)*tau/56
        p=[V(0,cos(t)*r,sin(t)*r) for t,r in ((a,.64),(a,1),(b,1),(b,.64))]
        uv=[(.5+v.y*.5,.5-v.z*.5) for v in p]
        face([v*radius for v in p],m,-X,uv)
    save(0)
def indicators():
    for name,radius,glow in (('APCCard',2.45,1.41),('BoatCard',9.76,1.86),
                             ('HeliCard',9.62,2.13),('JeepCard',7.26,1.58)):
        card(name,radius,glow)
    begin('Torque')
    for s in S:
        y=s*1.912
        panel((0,y,-.066*s),Y*1.86,Z*.34,LUBBER,-X)
        p=V(-.018,y-s*.13,-.066*s)
        face((p-Y*1.28*s,p-Y*.62*s+Z*.45,p-Y*.62*s-Z*.45),LUBBER,-X)
    save(0)
    begin('APCSilhouette')
    # Tracks of the 8x8 hull and a forward chevron. The turret stays up.
    panel(O,Y*.85,Z*1.64,HDG*.81,-X)
    face((V(0,0,1.23),V(0,-.43,.816),V(0,.43,.816)),HDG,-X)
    for s in S:
        for i in range(4):panel((0,s*.55,.56-i*.37),Y*.15,Z*.25,HDG,-X)
    panel((-.024,0,-.23),Y*.57,Z*.52,READOUT,-X)
    save(0)
    for name,radius,halfwidth in (('SteerMark',3.76,.49),('BowMark',5.49,.56)):
        begin(name)
        p=Z*radius
        face([p,p-Z*.91-Y*halfwidth,p-Z*.91+Y*halfwidth],LUBBER,-X)
        panel((0,0,radius-1.11),Y*.21,Z*.89,LUBBER,-X)
        save(0)

def compass_mount():
    # A recessed repeater in the upper port corner of the observation hood.
    with frame((29.6,-19.35,11.39),Z,-26),frame(O,Y,-17):
        cylinder((3.21,0,0),(.09,0,0),3.12,NIGHT,20)
        ring((.18,0,0),X,3.16,2.67,.43,FRONT,24)
        disk((.073,0,0),-X,2.69,READOUT,28)
        face([(-.056,0,2.34),(-.056,-.21,2.64),(-.056,.21,2.64)],LUBBER,-X)
        panel((-.056,0,1.23),Y*.08,Z*.74,LUBBER,-X)
        for s in S:
            panel((-.056,s*1.26,0),Y*.36,Z*.07,HDG*.6,-X)
            for t in S:bolt((-.034,2.06*s,2.06*t),-X,.146,BEZEL,6)
        box((1.3,0,3.02),(1.91,2.14,1.91),FRONT,.21)
        bar((1.3,0,3.38),(3.8,0,5.41),1.69,1.8,GUNMETAL,.13)
        box((1.13,-2.36,1.71),(1.7,1.37,1.3),DARK,.18)
        bolt((.26,-2.36,1.71),-X,.23,BEZEL,6)
def handhold(c,radius=2.1,h=12):
    with frame(c):
        cylinder((0,0,-h*.5-1.6),(0,0,h*.5+1.6),radius*.77,FRONT,10)
        cylinder((0,0,-h*.5),(0,0,h*.5),radius,RUBBERIZED,14,bv=.41)
        for k in range(6):
            z=-h*.429+k*h*.174
            cylinder((0,0,z),(0,0,z+.41),radius*1.028,RUBBER,12,cap=False)
        for s in S:
            z=s*h*.489
            cylinder((0,0,z),(0,0,z+s*1.1),radius*1.17,PANEL,12,bv=.19)
def boat_gate():
    begin('BoatThrottle',424)
    cylinder((0,-7.2,0),(0,7.2,0),2.75,STEEL,14)
    for t in S:
        y=t*4.4
        bar((0,y,0),(0,y,20),1.46,2.38,STEEL,.34)
        for z,r,h,col in ((0,1.65,7,COAL),(5,1.43,2,DARK),(18,1.91,4,NIGHT),(20,2.11,4,COAL)):
            cylinder((0,y,z),(0,y,z+h),r,col,10,bv=.19)
        box((0,y,23),(4.59,4.6,6),FRONT,.94)
        cylinder((0,t*6.6,25),(0,t*7.7,25),2.4,COAL,12,bv=.14)
        disk((0,t*7.8,25),t*Y,1.73,REDLED if t>0 else STEEL,12)
        for k in range(4):box((1.21,y,8+k*2.7),(.41,.89,.41),BUTTON)
    cylinder((0,-6.8,25),(0,6.8,25),2.22,RUBBERIZED,14,bv=.34)
    for k in range(-4,5):cylinder((0,k*1.46-.18,25),(0,k*1.46+.18,25),2.28,RUBBER,12,cap=False)
    save(32,7,.42)
def cyclic():
    begin('HeliCyclic',119)
    lathe(O,Z,[(-1,4.8),(2,5.2),(3,4.3),(5,4.7),(6,3.8),(8,4.1),(9,2.9),(12,2.5)],RUBBERIZED,13)
    cylinder((0,0,5),(0,0,25),1.7,COAL,12)
    cylinder((0,0,14),(0,0,22),1.85,RIM,12,cap=False)
    for z in (14,19,21):
        cylinder((0,0,z),(0,0,z+.55),1.92,DARK,12,cap=False)
    handhold((0,0,31),2.12,12)
    box((.7,-.46,38.44),(6.3,7.4,5.3),PANEL,1.24)
    box((.6,.33,39.7),(4.6,5.3,3.2),FRONT,.74)
    cylinder((0,.63,40),(0,.63,42.1),1.48,BUTTON,12)
    disk((0,.63,42.12),Z,1.27,RUBBER,12)
    for s in S:
        box((0,.63,42.13),(.36,1.7,.17)if s<0 else(1.7,.36,.17),BUTTON)
    cylinder((-2.1,-.77,39),(-3.17,-.77,39),1.41,COAL,10)
    torus((-3.17,-.77,39),X,1.18,.19,GUNMETAL,16,6)
    cylinder((-3.11,-.77,39),(-3.38,-.77,39),.95,RED,14,bv=.12)
    disk((-3.42,-.77,39),-X,.72,RED*1.21,12)
    for z in (38.4,39.6):
        bolt((-2.39,-2.61,z),-X,.29,STEEL,6)
    box((-1.96,1.67,38.2),(1.72,2.1,3.01),GREY,.37)
    for i in range(5):box((-2.88,1.6,37.41+i*.4),(.17,1.42,.27),RUBBER,.06)
    label((.53,-2.51,41.09),Y*1.15,X*2.83,'serial',WHITE*.91,offset=.025)
    box((-1.23,-.8,40.86),(.51,2.17,.77),PANEL,.16)
    for y in (-1.41,-.8,-.19):box((-1.56,y,40.91),(.27,.29,.41),BUTTON)
    for y in (-.87,2.26):bolt((1.72,y,41.31),Z,.28,STEEL,6)
    cylinder((3,0,35),(3.1,0,37.6),1.2,RED,9)
    handle((1.8,0,29),(2.1,0,37.1),X,4.1,.82,COAL,6)
    save(35,7,.44)
def collective():
    begin('HeliLever',124)
    cylinder((0,-3.6,0),(0,3.6,0),7,RIM,13)
    cylinder((0,-4,0),(0,4,0),4.6,DARK,12)
    bar((0,0,1),(24,0,1),5.4,4.2,COAL,.79)
    bar((21,0,1),(34,0,6),5.1,4.2,FRONT,.71)
    for x in (4,13,22):
        box((x,0,3.11),(4.1,3.1,.19),BUTTON)
        bolt((x,0,3.24),Z,.75)
    for y in (-2.4,2.4):
        box((17,y,1),(16,1.4,2.4),DARK,.61)
        label((17,y*1.32,1),X*14*(1 if y>0 else -1),Z*2,'serial',WHITE*.81)
    handhold((34,0,13),2.22,12)
    box((33,-1,20.87),(7,8,4),PANEL,1.06)
    label((32,-1,22.94),Y*6,X*4,'alerts',WHITE*.91)
    for s in S:
        cylinder((29,-1+1.7*s,21),(29.9,-1+1.7*s,21),1.11,RED if s<0 else BUTTON,8)
    save(34,8,.45)
def heli_fascia():
    # Projector and combiner supports. The centre is left clear for the live world view.
    box((326,0,195.2),(20,28,5),COVER,1.18)
    box((321,0,196),(15,24,3),PANEL,.88)
    box((323,0,197.6),(14,22,1.35),RUBBER,.42)
    panel((323,0,198.32),X*13,Y*19,GLASS.uv('glass'),Z)
    for s in S:
        p=V(321,14*s,194)
        q=V(315,17*s,206)
        r=V(311,18.3*s,217)
        bar(p,q,3.2,3.8,FRONT,.71,up=Y)
        bar(q,r,1.78,1.71,RIM,.32,up=Y)
        cylinder(q-Y*2.21,q+Y*2.21,2.31,GUNMETAL,10)
        bolt(q-Y*s*2.21,-s*Y,1.23)
        # Exposed edge of the laminated glass above the small brackets.
        bar(r,r+V(-4,.88*s,13.8),.264,.35,GLARE,up=Y)
        bar(r+V(-4,.88*s,13.8),V(306.62,16.3*s,234),.239,.34,GLARE,up=Y)
        bar((306.62,16.3*s,234),(306.62,.1*s,234),.238,.28,GLARE,up=Y)
        box((314,14.4*s,203),(5,3.7,5),GUNMETAL,.68)
        bolt((311.4,14.4*s,203),-X,.72)
        disk((311,14.4*s,201.6),-X,.38,MINTLED if s<0 else AMBERLED,9)
        box((335,32*s,193),(11,19,6.2),GUNMETAL,.77)
        with frame((328.5,31*s,196.1),Y,12):
            box(O,(3.7,16,3.3),COVER,.43)
            for i in range(5):
                box((-2.01,-4.5+2.25*i,.35),(.77,1.61,1.41),BUTTON,.21)
                panel((-2.42,-4.5+2.25*i,.35),Y*.76,Z*.23,
                      (MINTLED,INACTIVE,INACTIVE,INACTIVE,AMBERLED)[i if s<0 else 4-i],-X)
            for t in S:bolt((-1.91,6.69*t,.12),-X,.46,STEEL)
    box((314.5,0,195.46),(4.1,23.3,4.4),PANEL,.65)
    label((312.41,0,195.61),Y*19,Z*3.5,'alerts',SCREEN.m(glow=.89),offset=.063)
    bar((317,14,198.33),(317,-14,198.33),1.59,1.59,COAL,.37)
    for k in range(4):
        y=(k-1.5)*5.49
        box((315.8,y,197.97),(.81,3.6,.83),GUNMETAL,.12)
        box((315.3,y,197.98),(.23,2.9,.45),MINTLED if k!=2 else AMBERLED)
    with frame((332,0,176),Y,23):
        # The blue/brown bank card moves below these fixed reference bars.
        for s in S:
            bar((-5.1,s*4.7,3),(-5.1,s*1.6,3),.33,.23,WING)
            bar((-5.1,s*1.6,3),(-5.1,s*1.2,2.31),.35,.27,WING)
        disk((-5.13,0,3),-X,.24,WING,9)
    # Levers pivot through the edges of these consoles.
    box((286,10,147),(15,14,19),PANEL,.94)
    panel((286,10,156.61),X*13,Y*12,NIGHT,Z)
    for x in (-5.9,5.9):
        for y in (-5.4,5.4):bolt((286+x,10+y,156.62),Z,.47,STEEL,6)
    pipe([(278,10,149),(271,8,145),(270,3,142),(278,-1,139),(305,-1,138)],1.12,RUBBER,7)
    box((238,-35,164),(23,11,13),PANEL,1.49)
    panel((238,-35,170.59),X*18,Y*8,NIGHT,Z)
    for y in (-32,-38):
        bolt((231,y,170.65),Z,.91)
        bar((231,y,169),(273,y,168),2.3,2,GUNMETAL,.26)
    for s in S:
        # Protected emergency handles and the side console cable loom.
        with frame((279,s*47,180),Z,90):
            box(O,(15,6,6),PANEL,1)
            handle((-4,0,1),(4,0,1),Z,6,1.3,GRAB,8)
            for x in (-2.2,2.2):
                cylinder((x-.87,0,7),(x+.87,0,7),1.35,RUBBER,9,cap=False)
        pipe([(211,s*46,167),(232,s*46,172),(268,s*44,166),(291,s*41,169),
              (305,s*43,165),(318,s*42,169)],1.26,RUBBER,7)
        for x in (216,251,301):
            box((x,s*46,171),(4,6,19),FRONT,.7)
        with frame((293,s*53,181),Z,-90*s):
            box(O,(19,17,1.36),PANEL,.54)
            label((.33,0,.71),Y*15,X*15,'equipment',BUTTON*1.65,n=Z)
            for u,v in corners:
                bolt((u*8,v*6.8,.73),Z,.52,STEEL)
            for row in (-4.2,4.2):
                for i in range(3):
                    c=V(-4.3+4.3*i,row,.77)
                    cylinder(c,c+Z*.83,1.4,COAL,9)
                    if row>0:
                        cylinder(c+Z*.6,c+Z*2.4,1.05,RUBBER,10)
                        box(c+Z*2.46+X*.42,(.77,.22,.11),PRINT)
                    else:
                        cylinder(c+Z*.44,c+Z*2.92+X*.62,.32,STEEL,7)
                        cylinder(c+Z*2.1+X*.46,c+Z*3.17+X*.77,.46,RED if i==0 else BUTTON,8)
        with frame((303,s*21,143),Y,29):
            box((.7,0,0),(3.8,17,12),NIGHT,.87)
            for i in range(5):
                box((-1.29,0,i*1.9-3.8),(.61,14,1.11),TREAD,.23)
            for t in S:bar((1,t*5.7,1),(9,t*5.7,-9),1.9,1.91,STEEL,.39)
GREY=paint('697271',.56,.31)
GUNMETAL=paint('404749',.54,.21)
GLARE=paint('86a8a2',.18,.41,.13,.16)
def rim_points(x,y,z,bevel):
    pts=[]
    for s,t,offset in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for i in range(5):
            a=offset+i*22.5
            pts.append(V(x,(y-bevel)*s+cosd(a)*bevel,(z-bevel)*t+sind(a)*bevel))
    return pts
def rim_band(a,b,m):
    ra=rim_points(*a);rb=rim_points(*b)
    for i in range(len(ra)):
        j=(i+1)%len(ra)
        u=ra[i];v=ra[j];w=rb[j];d=rb[i]
        # Profile ordered from the outer leather wrap into the aperture.
        n=(d-u).cross(v-u).unit()
        quad(u,v,w,d,m,n)
def commander():
    begin('APCPit',384)
    # Layered gasket and recessed periscope hood. The outer armoured frame wraps
    # around the camera, with no opaque lens over the aperture.
    profile=[
        (24.3,54,34,8),(26.7,46,29,7),
        (28.8,42,27,6),(26.7,36,22,6),(26.4,33,19,6),(26.7,32.2,17.8,6),
        (27.7,31.7,17.8,6),(28.3,31.9,18.4,6),(29.1,33,19,6),
        (30.4,33,19,6),(31.3,32,18,6),(31.6,31.5,17.4,6),
        (31.7,30.4,16.6,6),(32.4,30.1,16.1,6),(32.4,29.3,15.2,6),
        (32.7,29,14.7,6),(33.7,29,14.7,6),(34.5,29.7,15.4,6)]
    mats=[NIGHT,PAD,RUBBERIZED,TREAD,NIGHT,NIGHT,RUBBER,DARK,COAL,FRONT,RIM,FRONT,GUNMETAL,
          PANEL,EDGEWASH,COAL,NIGHT]
    for a,b,m in zip(profile,profile[1:],mats):rim_band(a,b,m)
    for s in S:
        # Side clips, hinge locks and stencilled adjustments.
        with frame((30.7,s*30.4,0),Z,-s*12):
            box((0,0,0),(4,5.9,33.2),PANEL,1.12)
            box((-1.9,0,0),(2,5.3,30.8),SCOPE,.72)
            for z in (-12.6,12.6):
                bolt((-3.2,0,z),-X,.71,BEZEL)
                stamp((-3.69,0,z),-X,.32,STEEL,7)
            label((-3.,0,0),Y*3.89,Z*15,'status',SCREEN.m(glow=.74))
        box((32,s*29.,.1),(2.4,2,14.8),SCOPE,.61)
        for z in (-9.1,8.9):
            box((31.3,s*28.3,z),(2.3,3.8,3),PANEL,.43)
            bolt((30.,s*27.5,z),-X,.69,STEEL)
            box((29.58,s*27.5,z),(.11,.18,.89),DARK)
        for j in range(6):
            z=4.3-1.78*j
            box((30.4,s*28.4,z),(.64,1.4,.51),RIM,.09)
            if j in (1,4):
                box((29.99,s*28.24,z),(.32,.58,.21),MINTLED if j==1 else AMBERLED)
        # Top and bottom quarter-turn fasteners.
        for y in (12.7,22.7):
            for t in S:
                c=V(31.,s*y,16.5*t)
                cylinder(c,c-X*.94,.73,RUBBER,10)
                cylinder(c-X*.86,c-X*1.16,.52,STEEL,10)
                box(c-X*1.23,(.13,.14,.68),COAL)
        for j in range(3):
            y=(17.9+j*1.17)*s
            box((31.1,y,16.3),(.89,.82,.77),GUNMETAL,.17)
            panel((30.6,y,16.3),Y*.62,Z*.37,
                  (MINTLED,AMBERLED,INACTIVE)[j if s>0 else 2-j],-X)
        # Master controllers stay below the aperture on both sides.
        box((32,s*20,-22.1),(12,12,11),FRONT,1.6)
        with frame((27,s*19,-16.5)):
            handhold(O,2.08,11.3)
            box((0,0,6.48),(5.2,5.7,3.2),RIM,.93)
            box((-.3,0,6.92),(4.7,5.6,2.49),PANEL,.72)
            cylinder((-1,0,7.49),(-1,0,8.61),1.36,GUNMETAL,11)
            disk((-1,0,8.69),Z,1.15,RED if s>0 else BUTTON,12)
            disk((-2.82,-s,6.4),-X,.33,AMBERLED if s>0 else MINTLED,9)
            box((-2.92,s*.8,6.6),(.98,1.22,1.46),RUBBERIZED,.18)
            for h in range(3):box((-3.44,s*.8,6.22+.37*h),(.16,1.01,.12),RIM)
            for j in S:
                bolt((.89,j*1.65,8.13),Z,.29,STEEL,6)
                bolt((-2.6,-s*1.61,6.48+j*.81),-X,.21,GUNMETAL,6)
            label((.99,0,8.11),Y*1.92,X*1.53,'tag',WHITE*.87)
            if s<0:
                box((-1,0,8.77),(.24,1.39,.14),RUBBER)
                box((-1,0,8.77),(1.39,.24,.14),RUBBER)
    # A thin upper fold catches reflections around the brow.
    box((31.9,0,16.59),(1.6,19,2.4),FRONT,.44)
    box((31.,0,16.5),(.81,17,1.9),COAL,.27)
    for i in range(8):
        y=(i-3.5)*1.95
        box((30.39,y,16.29),(.5,1.36,.59),RIM,.13)
    compass_mount()
    # Recessed radio and squelch knobs.
    with frame((30.5,0,-15.71),Y,13):
        box((2.1,0,0),(5,26,7.5),FRONT,.68)
        box((-.55,0,.03),(.93,18.3,5.49),PANEL,.37)
        box((-1.01,0,.29),(.34,16.9,4.7),NIGHT,.15)
        label((-1.18,0,.21),Y*16.1,Z*4.2,'radio',SCREEN.m(glow=1.16),offset=.045)
        for t in S:
            for z in (-2.71,2.71):
                bolt((-.5,t*11.37,z),-X,.43,STEEL)
            y=t*10.79
            cylinder((-.41,y,.42),(-1.26,y,.42),1.48,PANEL,14)
            cylinder((-1.23,y,.42),(-1.71,y,.42),1.12,RUBBER,14)
            cylinder((-1.68,y,.42),(-1.88,y,.42),.94,BUTTON,14)
            with frame((-1.98,y,.42),X,t*39):
                box((0,0,.61),(.11,.14,.72),PRINT)
            for j in range(3):
                y=t*(3.1+j*2.9)
                box((-.65,y,-2.98),(.89,2.3,1.09),BUTTON,.23)
                panel((-1.12,y,-2.98),Y*1.6,Z*.19,PRINT,-X)
    for s in S:
        with frame((31,23.1*s,-13.6),X,-s*18):
            box(O,(1.9,7.2,3.4),COAL,.69)
            label((-1.04,0,0),Y*5.7,Z*2,'serial',PRINT)
    save(42,14,.46)
EDGEWASH=paint('747f78',.47,.29)
def make():
    needle();horizon();indicators();boat_gate();cyclic();collective();commander()
if __name__=='__main__':make()
