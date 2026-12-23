"""D-76 animated cargo deck, articulated ramp, actuators and signal lights."""
from forge import *
from look import view
from assemble import parts
from fleet import disk,handle
import hold,sys
HINGE=V(-670,0,0)
MAIN=255
LIP=hypot(380,80)-MAIN
DOWN=-degrees(atan2(80,380))
STEELGREY=paint('717c7c',.48,.46,0,.81,'skin')
DULL=paint('526061',.57,.28,0,.86,'skin')
EDGE=paint('86918b',.48,.34,0,.82)
GUNMETAL=paint('42494b',.51,.39,0,.86)
PAINT=paint('d4cda9',.61,.14,0,.88,'ramp')
GOLD=paint('e1a632',.61,.09,0,.93,'ramp')
HOSE=paint('272b2c',.74,.01)
TRACK=paint('696e68',.72,.24,0,.89,'floor')
TREAD=paint('a0a297',.59,.43,0,.84,'ramp')
SEAL=paint('272f2e',.78,.03,0,.93,'sill')
REDON=paint('ff180b',.28,.02,6.2,.11)
REDOFF=paint('6a201a',.26,.14,.02,.22)
GREENON=paint('11ff72',.29,.02,5.6,.09)
GREENOFF=paint('16402c',.28,.23,.02,.21)
WHITELED=paint('fff4d7',.47,.02,3.8,.14)
AMBERLED=paint('ff801a',.37,.02,4.4,.09)
STEPMARK=WHITE*.92

def hinges(x,z,radius,span):
    cylinder((x,-span,z),(x,span,z),radius*.86,DARK,12)
    for i in range(-6,7):
        y=i*31
        cylinder((x,y-8,z),(x,y+8,z),radius,STEEL,10)
        if i%2==0:
            box((x+4,y,z-2),(17,12,radius*1.63),EDGE,1)
            bolt((x+8,y,z+radius*.53),Z,1.43,BRIGHT)
    for s in S:
        cylinder((x,s*(span-19),z),(x,s*span,z),radius*1.11,EDGE,10)
        bolt((x,s*(span+.3),z),s*Y,radius*.61,BRIGHT)

def side_shell(s):
    # Tail pressure shell ends at the folded lip of the jump deck.
    points=[(-673,-8),(-908,95),(-947,232),(-959,266),(-673,266)]
    prism([(x,s*218,z)for x,z in points],Y*s*20,DULL)
    for i in range(3):
        x=-680-i*78
        z1=9+35*i;z2=z1+35
        quad((x,s*217,z1),(x-78,s*217,z2),(x-78,s*217,239),(x,s*217,239),
             hold.PADDING*rnd(.81,.98),-Y*s)
        bar((x,s*214,z1),(x,s*214,243),7,8,EDGE,up=Y)
        for z in (z2+6,195):
            box((x,s*210,z),(11,6,9),GUNMETAL)
            bolt((x,s*206,z),-Y*s,1.81,STEEL)
    # Inner and outer sill rails with emergency access steps.
    bar((-681,s*215,1),(-909,s*215,103),13,18,GUNMETAL,1.3,up=Y)
    bar((-909,s*215,103),(-940,s*215,246),13,18,EDGE,1.3,up=Y)
    bar((-939,s*223,235),(-911,s*223,101),24,19,STEELGREY,1.8,up=Y)
    for j in range(4):
        x=-903-j*7.7;z=119+j*32
        box((x,s*209,z),(16,11,12),DARK,1.2)
        bolt((x,s*202,z),Y*(-s),2.1,STEEL)
        box((x-8,s*208,z),(4,7,9),hold.MARK)
    for k in range(3):
        z=203+9*k
        pipe([(-668,s*197,z+9),(-711,s*203,z),(-844,s*208,z),(-888,s*208,z-7),
              (-908,s*211,z-27)],2.3 if k else 3.1,HOSE if k!=1 else STEEL,7)
    for k in (0,1):
        x=-711-k*85
        box((x,s*210,137+32*k),(75,15,54),GUNMETAL,1.73)
        label((x,s*202,141+31*k),-X*69*s,Z*36,'vent',STEEL)
        for dy in S:bolt((x+29*dy,s*202,117+32*k),-Y*s,1.73)
        handle((x-28,201*s,152+32*k),(x+28,201*s,152+32*k),-Y*s,6.9,1.82,hold.MARK,7)
    # The upper pivot shares the same position as the moving ram axis.
    x=-656;z=217
    cylinder((x,s*183,z),(x,s*217,z),14.7,DARK,16)
    cylinder((x,s*163,z),(x,s*201,z),9.2,STEEL,15)
    disk((x,s*162.7,z),Y*(-s),5.2,BRIGHT,10)
    for y in (168,196):
        box((x,s*y,z+11),(32,7,42),EDGE,2.4)
        bolt((x,s*(y-4),z),Y*(-s),5.6,STEEL)
    for dz in (-8,6):
        pipe([(-609,s*206,216+dz),(-612,s*188,225+dz),(-626,s*162,227+dz),(-638,s*162,218+dz),
              (-648,s*174,216+dz)],1.86,CABLE,7)
    # Downward-facing deck lights along the rear soffit.
    for x in (-761,-882):
        box((x,s*158,241),(75,16,7),GUNMETAL,1.4)
        box((x,s*158,237),(62,9,3),WHITELED,1.15)
        for k in range(-2,3):box((x+13*k,s*158,235),(1.6,12,2),DARK)
    cylinder((-698,197*s,232),(-924,197*s,232),4,STEEL,10)
    for x in (-701,-796,-909):
        cylinder((x,197*s,232),(x-14,197*s,232),5.1,GUNMETAL,10,cap=False)
    # Two rear-facing equipment panels, seen along the sides in the late jump.
    with frame((-684,s*195,165)):
        box(O,(15,27,84),GUNMETAL,2.2)
        label((-7.56,0,1),Y*23,Z*41,'caution',WHITE*.89)
        for z in (-33,33):
            cylinder((-7,0,z),(-13,0,z),7,DARK,12)
            disk((-13.17,0,z),-X,5.3,AMBERLED.uv('lens'),12)
    # Sheathing outside the pressure bulkhead is visible from the ramp.
    quad((-677,243*s,16),(-907,241*s,105),(-1024,211*s,268),(-678,236*s,351),STEELGREY,Y*s)
    quad((-678,s*236,350),(-1024,s*211,268),(-1118,s*117,317),(-678,s*112,378),DULL,Y*s*.68+Z*.73)
    bar((-701,236*s,15),(-917,230*s,120),27,9,EDGE,up=Y)
    for x in (-759,-819,-879):
        bar((x,s*236,207),(x,s*226,278),7,7,STEEL)

def tail():
    # The first third of the upswept tail remains visible overhead as players leave.
    profile=[(-670,245,219),(-934,245,219),(-1018,249,210),(-1150,274,182),
             (-1344,309,134),(-1538,347,89),(-1678,371,58),(-1770,391,21)]
    for i,((x,z,w),(u,h,b)) in enumerate(zip(profile,profile[1:])):
        quad((x,-w,z),(x,w,z),(u,b,h),(u,-b,h),STEELGREY*rnd(.81,.97),-Z)
        quad((x,-w,z+22),(x,w,z+22),(u,b,h+22),(u,-b,h+22),DULL,Z)
        for s in S:
            quad((x,w*s,z),(u,b*s,h),(u,b*s,h+22),(x,w*s,z+22),DULL,Y*s)
            bar((x,(w-5)*s,z),(u,(b-5)*s,h),10,9,EDGE)
            if i>=2:
                bar((x,(w-21)*s,z),(u,(b-21)*s,h),5,7,GUNMETAL)
                cylinder((x,(w-39)*s,z),(u,(b-39)*s,h),1.69,STEEL,6)
        if i>0:
            bar((x,-w+12,z),(x,w-12,z),9,7,GUNMETAL)
        if i>=2:
            v=V(u-x,0,h-z)
            c=V(x+u,0,z+h)*.5
            m=BLACK*.75 if i>5 else STEEL*.57
            panel(c-Z*2.7,Y*b*.84,v*.72,m.uv('flap'),-Z)
            for s in S:
                bar(c-Z*2+s*Y*b*.42-v*.38,c-Z*2+s*Y*b*.42+v*.38,6,7,EDGE)
    for i in range(3):
        x=-713-85*i
        box((x,0,246),(82,342,8),DARK)
        for s in S:
            panel((x,78*s,241.7),Y*146,X*79,STEELGREY.uv('flap'),-Z)
        for y in (-83,0,83):
            box((x,y,240),(82,8,7),GUNMETAL)
        for y in (-129,-39,39,129):
            box((x-41,y,241),(6,66,8),EDGE)
            for t in S:bolt((x-41,y+26*t,237),-Z,1.39)
    box((-934,0,244),(28,437,22),DARK,2.1)
    box((-938,0,233),(17,424,6),SEAL,1.73)
    for s in S:
        for i in range(4):
            y=(25+i*51)*s
            box((-925,y,237),(14,21,11),STEEL,1.65)
            bolt((-917,y,237),X,2.2,BRIGHT)
        box((-911,139*s,238),(31,39,13),GUNMETAL,1.9)
        panel((-911,139*s,231),X*24,Y*31,AMBERLED.uv('lens'),-Z)
        side_shell(s)
    hinges(-670,-4,5.45,209)

def air_register(x,s):
    # Diffuser fed through the ceiling blanket, bolted into the adjacent rib.
    with frame((x,85*s,307),axes=(X,Y*s,Z)):
        box((-6,3,17),(7.5,11,22),DULL,omit=(-3,3))
        box((-6,3,25.5),(10,15,3.8),EDGE,omit=(3,))
        bar((16,4,6),(-5,4,22),4.4,3.8,EDGE)
        cylinder((-6,3,7),(-6,3,10),7.6,SEAL,8,cap=False)
        box((0,0,0),(49,19,14),GUNMETAL,1.8)
        box((0,0,-6.8),(46,17,1.9),EDGE,omit=(3,))
        panel((0,0,-7.83),X*43,Y*15,WHITE.uv('vent')*.84,-Z)
        for i in range(-2,3):
            box((i*8.15,0,-7.96),(1.2,15.5,.9),STEEL*.88,omit=(3,-2,2))
        for t in S:
            box((17*t,-9.6,.1),(2.6,.74,12),DULL,omit=(2,1,-1))
            stamp((17*t,-10.03,3.4),-Y,.74,BRIGHT*.76,6)
        panel((24.68,0,0),-Y*15,Z*9,SEAL,X)
        label((24.75,.9,.42),-Y*11,Z*5.7,'serial',WHITE*.87)
        panel((24.85,-6,0),Y*1.35,Z*7.7,GOLD,X)
        for i in S:stamp((24.83,6.6,3*i),X,.69,EDGE,6)

def cabin():
    begin('Bay',413)
    hold.deck()
    hold.structure()
    hold.lights(True)
    hold.seats()
    hold.forward()
    hold.rear(True)
    hold.outer()
    tail()
    # Reflective deck studs, kick plates, and amber utility markers.
    for s in S:
        for i in range(12):
            x=-615+i*85
            box((x,109*s,.32),(12,4,.63),DARK,.13)
            panel((x,109*s,.72),X*7,Y*2.6,AMBERLED*.87,Z)
        with frame((-611,185*s,33)):
            box(O,(12,44,52),DARK,2)
            label((6.2,0,0),-Y*36,Z*44,'caution',WHITE*.86)
        for j in range(3):air_register(-589+j*170,s)
    save(38,39,.48)

def plate(length,main):
    box((-length*.5,0,-13),(length-.5,425,24),DARK,2.8)
    n=3 if main else 2
    for s in S:
        for i in range(n):
            x=-(i+.5)*length/n
            for y,width in ((32.5,64),(107,61),(149,21),(185,45)):
                panel((x,s*y,0),-Y*width,-X*(length/n-.88),
                      (TREAD if y!=149 else TRACK)*rnd(.79,1.03),Z)
            label((x,s*71,.11),X*(length/n-1.6),Y*11.3,'rail',STEEL)
            panel((x,s*104,.12),X*(length/n-.52),Y*3.41,GOLD,Z)
            for t in S:
                box((x,s*(71+5.73*t),.05),(length/n-.8,1.2,1.1),EDGE,omit=(1,-1,-3))
            if main and i==1 or not main and i==0:
                label((x,s*11,.18),-Y*11,-X*22,'arrow',STEPMARK)
            for y in (46,128,172):
                p=V(x+12,s*y,.14)
                stamp(p,Z,5.3,BLACK,10)
                ring(p+Z*.1,Z,4.2,2.8,.31,STEEL,10)
                box(p+Z*.3,(1.86,5.2,.47),BRIGHT*.79,omit=(-1,1,-3))
            if i%2==0:
                box((x,109*s,.36),(12,4,.68),DARK,.13)
                panel((x,109*s,.77),X*7,Y*2.6,AMBERLED*.86,Z)
        for y in (159,206):
            box((-length*.5,s*y,.3),(length-8,5.65,2.81),STEEL,omit=(-1,1,-3))
        box((-length*.5,210*s,3),(length-4,9,14),hold.FRAME,1.35)
        for i in range(n):
            label((-(i+.5)*length/n,s*210,10),X*(length/n-2),Y*8,'stripe',STEPMARK)
        for y in (0,98,173):
            if y or s>0:
                box((-length*.5,s*y,-26),(length-6,9,4),GUNMETAL)
        if main:
            for x in (-74,-153):
                box((x,s*185,1.4),(17,32,3.4),DARK,.86)
                handle((x,s*176,2.8),(x,s*194,2.8),Z,3,1.56,STEEL)
        else:
            label((-97,s*119,.16),-Y*59,-X*9,'step',STEPMARK)
            box((-58,s*185,2.1),(43,28,5),GUNMETAL,.87)
            handle((-43,s*185,5),(-74,s*185,5),Z,5.6,1.74,hold.MARK)
            for x in (-41,-76):
                for t in S:bolt((x,s*185+t*10,4.6),Z,1.4,STEEL)
def ramp():
    begin('Ramp',849)
    plate(MAIN,True)
    hinges(-255,-5,5.7,210)
    for s in S:
        # Clevis cheeks straddle the lower end of each hydraulic ram.
        box((-231,s*182,3),(41,43,9),GUNMETAL,1.6)
        for y in (169,195):
            box((-232,s*y,12),(32,9,21),EDGE,3)
            cylinder((-232,s*(y-4),13),(-232,s*(y+4),13),13,EDGE,14)
            bolt((-232,s*(y-4),13),-Y*s,5.9,STEEL)
            bolt((-232,s*(y+4),13),Y*s,5.9,STEEL)
        for y in (164,200):
            for x in (-241,-220):bolt((x,s*y,7.6),Z,2.2)
        label((-173,s*184,.49),-Y*29,-X*13,'stripebox',STEPMARK)
        label((-243,s*78,.61),-Y*128,-X*10,'stripe',STEPMARK)
    save(34,24,.46)
    begin('RampLip',853)
    plate(LIP,False)
    label((-LIP+15,0,.32),-Y*312,-X*19,'stripe',STEPMARK)
    for y in range(-195,215,34):
        box((-LIP+1,y,-9),(13,29,18),STEEL*.81,1.18)
    for s in S:
        box((-112,s*182,3),(28,46,7),DARK,1.13)
        label((-112,s*182,6.58),-Y*42,-X*18,'stripe',STEPMARK)
        for y in (88,151):
            for x in (-21,-91):
                box((x,s*y,.7),(12,9,1.6),GUNMETAL,.46)
                stamp((x,s*y,1.56),Z,3.2,STEEL,8)
                stamp((x,s*y,1.66),Z,2.2,BLACK,6)
    save(34,24,.46)

def actuator():
    begin('RampStrut',901)
    cylinder((0,-11,0),(0,11,0),13,STEEL,14)
    cylinder(O,-X*202,8.7,DARK,14)
    cylinder(-X*12,-X*177,9.3,DULL,14,cap=False)
    cylinder(-X*188,-X*200,9.9,STEEL,14)
    cylinder(-X*198,-X*206,8.73,GUNMETAL,14)
    for x in (-27,-107,-169):
        cylinder((x,0,0),(x-4,0,0),9.89,STEEL,12,cap=False)
        box((x-2,0,9),(9,9,4),STEEL,1.2)
        bolt((x-2,0,11),Z,1.96)
    pipe([(-13,0,4),(-21,0,12),(-33,0,14),(-167,0,14),(-178,0,11),(-178,0,7)],1.55,STEEL,8)
    for s in S:
        box((-68,s*9,0),(39,2,8),GUNMETAL,.65)
        label((-68,s*10.1,0),X*35*s,Z*7,'serial',STEPMARK)
        box((-151,s*9,0),(15,2,9),DARK,.33)
        label((-151,s*10.1,0),X*13*s,Z*8,'stripe',STEPMARK)
    save(31,18,.48)
    begin('RampRod',902)
    cylinder((0,-9,0),(0,9,0),11.8,GUNMETAL,16)
    cylinder(O,X*179,5.78,BRIGHT,16)
    cylinder(X*5,X*22,8.44,DARK,14)
    cylinder(X*20,X*32,7.31,STEEL,14)
    cylinder(X*32,X*39,6.39,GUNMETAL,12)
    save(31,17,.47)
def signal(green):
    begin('BayGreen' if green else 'BayRed',947)
    color=GREENON if green else REDON
    for s in S:
        # Recessed red/green go lights have raised glass, gaskets and a stepped reflector.
        for z,lit in ((197,not green),(166,green)):
            tint=color if lit else GREENOFF if z==166 else REDOFF
            p=V(-620,207*s,z)
            lathe(p,X,[(0,10.4),(.7,10.7),(1.6,10.4),(2.7,9.3),(3.1,8.1)],tint*.76,20)
            disk(p+X*3.25,X,8.1,tint.uv('lens')*1.14,20)
            if lit:
                for u,v in ((0,0),(-4,-2),(0,-4),(4,-2),(-4,2),(4,2),(0,4)):
                    stamp(p+V(3.41,u,v),X,1.29,tint.m(glow=10),8)
        for x in (-594,85):
            with frame((x,117*s,281),X,-s*27):
                box((0,0,-1.7),(68,11,3.7),color,1.5,edge=.82)
        box((-635,98*s,244),(9,11,9),GUNMETAL,1.5)
        disk((-630,98*s,244),X,3.5,color.uv('lens'),10)
    save(0)

def make():
    cabin();ramp();actuator();signal(False);signal(True)

def slide(a):
    t=sat(a);b=.21
    if t<b:return .5*t*t/(b*(1-b))
    if t>1-b:return 1-.5*(1-t)*(1-t)/(b*(1-b))
    return (t-.5*b)/(1-b)
def pose(clock,clear=5.8):
    k=1+(clock-clear)/3.8
    alpha=slide(k);extend=slide((k-.085)/.87)
    angle=mix(24,DOWN,alpha)
    beta=angle+55*(1-extend)
    joint=HINGE+rot(-X*MAIN,Y,angle)
    items=[('Bay',O),('Ramp',HINGE,(Y,angle)),('RampLip',joint,(Y,beta))]
    for s in S:
        a=V(-656,s*182,217)
        c=HINGE+rot(V(-232,s*182,13),Y,angle)
        rotator=Y,degrees(atan2(c.z-a.z,a.x-c.x))
        items.extend([('RampStrut',a,rotator),('RampRod',c,rotator)])
    items.append(('BayGreen' if clock>=clear else 'BayRed',O))
    tip=joint+rot(-X*LIP,Y,beta)
    return items,sat((234.5-tip.z)/314.5)
def preview():
    eye=V(196,-12,164)
    positions=[('alert',.5,eye,(-671,0,94)),('half',4.01,eye,(-671,0,94)),
               ('green',5.81,eye,(-671,0,94)),('lock',1.9,(-554,47,163),(-916,-4,118)),
               ('beam',3.04,(-506,-50,154),(-911,10,131)),('sweep',4.35,(-602,0,156),(-936,0,74)),
               ('jump',6.3,(-527,-33,162),(-987,-7,44)),('ram',6.3,(-764,-63,133),(-818,178,61)),
               ('edge',6.3,(-842,31,129),(-1210,0,-49)),('reverse',6.7,(-942,51,116),(-488,0,128))]
    if 'subset' in sys.argv:positions=positions[:3]
    for name,t,a,c in positions:
        items,hole=pose(t)
        lights=[]
        tab=(.43,6.2,2.3)if t>=5.8 else (6.4,.31,.16)
        for x,mc in [(-586,tab),(-240,(2.43,3.2,3.9)),(96,tab),(425,(3.2,2.7,2.1))]:
            for s in S:lights.append(((x,s*107,239),mc,408))
        lights.append(((-811,0,222),(.58+hole*2.8,.66+hole*3.6,.76+hole*4.8),478))
        with parts(items) as src:
            view('air'+name,src,a,c,fov=87,size=(1240,712),samples=2,sky=(.24,.34,.48),dir=(-.94,.28,.23),sun=(3.3,2.7,2.1),exposure=1.16,bg=(1.68,2.36,3.4),lights=lights)
if __name__=='__main__':
    if 'look' not in sys.argv:make()
    if 'save' not in sys.argv:preview()
