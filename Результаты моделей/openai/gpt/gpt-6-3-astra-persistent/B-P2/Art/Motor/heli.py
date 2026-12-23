"""A-38 Shrike, a tandem military attack helicopter with a pilot's cockpit."""
from forge import *
from fleet import *
from instruments import screen,keypad,gauge,switches,lever,COAL,SCREEN,COVER,AMBERLED,REDLED,MINTLED
from look import view
from assemble import parts
import sys
MAIN=V(0,0,372)
TAIL=V(-769,-39,230)
GUN=V(376,0,64)
EYE=V(241,0,222)
FULL=True
def sp(a,p):return copysign(abs(a)**p,a)
def mapping(p,n):
    x,y,z=p
    return sat((x+923+y*.18)/1480),sat((387-z*.83+y*.56)/518)
CAM=paint('788675',.63,.18,0,.89,'camo').m(mapping=mapping)
GREY=paint('515c56',.63,.21,0,.77)
ACCENT=paint('5f685d',.54,.21,0,.86,'heli')
BORDER=paint('383f3d',.48,.37,0,.83)
DARKCAM=paint('3b4240',.57,.29,0,.81)
PANE=paint('334f56',.22,.42,.087,.16,'glass')
SHIELD=paint('424d46',.57,.21,0,.82)
SHAFT=paint('545b5a',.49,.43,0,.87)
RIM=paint('b9bca5',.41,.63,0,.66)
WARN=paint('d99735',.59,.1)
BLADE=paint('303635',.52,.17,0,.76)
NIGHTRED=paint('ff3422',.32,.06,11,.12)
NIGHTGREEN=paint('42ff9c',.32,.06,9,.12)
WHITEBEACON=paint('fbefce',.35,.04,11,.09)
def body():
    rows=[]
    for x,w,b,t in ((-307,32,151,216),(-239,58,118,241),(-171,78,79,256),(-58,87,52,242),(64,88,49,188),(176,84,50,167),(280,76,58,157),(370,64,87,147),(410,52,110,147),(456,31,114,141),(464,14,119,135)):
        z=b+(t-b)*.42
        rows.append([(x,-w*.58,b),(x,w*.58,b),(x,w*.92,b+(z-b)*.56),(x,w,z),(x,w*.961,t-21),(x,w*.82,t),(x,-w*.82,t),(x,-w*.961,t-21),(x,-w,z),(x,-w*.92,b+(z-b)*.56)])
    def skinmat(i,j):
        if FULL and j==5 and i in (5,6):
            return None  # Open footwell underneath the sealed pilot canopy.
        return CAM*rnd(.91,1.09) if j not in (0,1,9) else DARKCAM
    skin(rows,skinmat,smooth=False)
    # Belly spine and the shallow sponsons underneath the cockpit.
    for s in S:
        rows=[]
        for x,w,z,h in ((-178,69,117,19),(-92,85,104,38),(91,88,106,38),(266,78,106,31),(333,71,109,23),(386,57,121,11)):
            rows.append([(x,(w-12)*s,z-h),(x,(w+8)*s,z-h*.36),(x,(w+9)*s,z+h*.42),(x,(w-1)*s,z+h),(x,(w-21)*s,z+h)])
        skin(rows,CAM*.91,False)
        if FULL:
            for x in (-48,14,69):
                with frame((x,98*s,107),Z,-s*1.64):
                    box(O,(49,7,37),GREY,1.73)
                    label((0,s*3.6,0),X*44*s,Z*33,'heli',GREY*1.13)
                    for dx in S:bolt((dx*16,s*3.87,8),Y*s,1.39,MOUNT,6)
            # Armored access panels and side command markings.
            for x in (136,200,264):
                y=94-(x-136)*.048
                with frame((x,s*y,114),Z,-s*3.3):
                    box(O,(58,7.3,48),CAM,1.87)
                    label((0,s*3.8,0),X*51*s,Z*42,'heli',GREY*1.01)
                    handle((-8,4*s,12),(8,4*s,12),Y*s,3.1,.85,CAST)
            with frame((317,s*83,114),Z,-s*6.2):
                box(O,(47,6.1,37),GREY,1.4)
                label((0,s*3.1,0),X*41*s,Z*26,'strike',WHITE*.83)
            handle((237,86*s,89),(265,85*s,89),Y*s,14,1.46,BORDER,7)
            box((131,85*s,166),(71,9,23),GREY,2.1)
            bar((322,75*s,93),(368,61*s,117),7,8,CAM,1)
            box((263,70*s,85),(46,13,13),GREY,1.74)
            label((131,90*s,166),X*54*s,Z*15,'rescue',WHITE*.79)
            for x in (7,173,271):
                z=74 if x<220 else 81
                tie((x,s*59,z),Y,CAST,4.8,1.23)
            cylinder((363,69*s,127),(386,79*s,124),2.6,STEEL,9)
            cylinder((386,79*s,124),(428,79*s,123),1.33,DARK,8)
            label((61,s*102,103),X*36*s,Z*21,'serial',WHITE*.79)
    box((19,0,53),(211,67,13),DARKCAM,3 if FULL else 0)
    if FULL:
        for s in S:
            box((38,34*s,52),(155,7,12),BORDER,1.05)
            box((16,21*s,45),(102,17,6),SHAFT,.77)
            panel((16,21*s,41.8),X*99,Y*16,GREY.uv('vent'),-Z)
        sphere((-124,0,82),(44,28,21),BORDER,13,6)
        for x in (-119,105):
            pts=[V(x-15,-2,61),V(x+16,-2,61),V(x+4,-2,28),V(x-7,-2,28)]
            prism(pts,Y*4,BORDER)
        round_light((73,-41,52),-Z,7.1,WHITEBEACON,BORDER,12)
def glazing():
    # Pilot and mission-operator canopies. Outward-only tinted faces allow
    # a clear view out of the first-person cockpit.
    for s in S:
        a=V(374,63*s,147)
        b=V(292,57*s,270)
        c=V(181,59*s,273)
        d=V(172,77*s,167)
        e=V(148,58*s,306)
        f=V(39,53*s,308)
        g=V(24,78*s,184)
        h=V(-37,72*s,213)
        h2=V(0,55*s,292)
        quad(a,b,c,d,PANE,Y*s)
        quad(d,e,f,g,PANE,Y*s)
        quad(d,c,e,d+V(-6,0,1),GREY,Y*s)
        quad(g,f,h2,h,CAM,Y*s)
        quad(h,h2,h2-X*65,h-X*53,CAM,Y*s)
        quad(a,d,d+V(0,3*s,-14),a+V(6,0,-8),GREY,Y*s)
        quad(d,g,g+V(0,2*s,-16),d+V(0,4*s,-14),GREY,Y*s)
        quad(a,a+V(7,0,-8),V(428,40*s,133),V(398,44*s,145),GREY,Y*s)
        # Angled laminated frames and their overlapping seals.
        for p,q,w in ((a,b,6.4),(b,c,8),(c,d,8),(d,a,8.5),(d,e,6.8),(e,f,8),(f,g,9.3),(g,d,8),(f,h2,7),(h,h2,11),(h,g,7),(c,e,7)):
            bar(p,q,w,w,SHIELD,1.18 if FULL else 0,up=Y)
            if FULL:
                bar(p+Y*s*2.7,q+Y*s*2.7,w*.45,w*.48,BORDER,up=Y)
                for k in (1,3,5):
                    stamp(mix(p,q,k/6)+Y*s*(w*.64+.15),Y*s,1.23,RIM*.68,6)
        if FULL:
            pipe([d+V(17,7*s,3),d+V(24,13*s,3),d+V(44,13*s,1),d+V(51,7*s,-1)],1.13,STEEL,7)
            pipe([g+V(16,6*s,1),g+V(25,11*s,1),g+V(49,11*s,-2),g+V(51,6*s,-4)],1.22,STEEL,7)
            # Aft edge of the opening panel follows the angled canopy.
            lower=mix(d,a,.238)
            upper=mix(c,b,.20)
            bar(lower,upper,3.8,4.2,SHIELD,.53,up=Y)
            bar(lower+Y*s*2.7,upper+Y*s*2.7,1.7,1.8,BORDER,up=Y)
            with frame((237,76*s,157),Z,-s*4.6):
                label(O,X*74*s,Z*11,'pilot',WHITE*.85)
            for x in (191,253):
                box((x,69*s,266),(19,7,5),BORDER,.86)
                bolt((x,73*s,266),Y*s,1.16,STEEL)
            cylinder((80,67*s,307),(98,67*s,307),3.1,STEEL,9)
    # Single uninterrupted armoured forward windscreen.
    quad((374,-63,147),(374,63,147),(292,57,270),(292,-57,270),PANE,V(123,0,82).unit())
    quad((181,-59,273),(181,59,273),(148,58,306),(148,-58,306),PANE,V(1,0,1).unit())
    for z,x0,x1,y in ((274,179,294,59),(309,38,151,59)):
        box(((x0+x1)*.5,0,z),(x1-x0,y*2,8.5),CAM,2.4 if FULL else 0)
        if FULL:
            panel(((x0+x1)*.5,0,z+4.5),X*(x1-x0-7),Y*(y*2-7),ACCENT,Z)
            for s in S:
                bar((x0+11,y*.77*s,z+6),(x1-9,y*.77*s,z+6),3.5,4,SHIELD,.62)
    box((374,0,147),(13,129,8.5),GREY,1.48 if FULL else 0)
    box((292,0,270),(13,119,9.3),SHIELD,1.53 if FULL else 0)
    # Rear cockpit fairing.
    skin([[(-88,-68,219),(-88,68,219),(-88,48,294),(-88,-48,294)],
          [(-3,-74,213),(-3,74,213),(-3,57,302),(-3,-57,302)],
          [(41,-74,184),(41,74,184),(41,55,312),(41,-55,312)]],CAM,False)
    if FULL:
        cylinder((371,-41,152),(381,-40,155),4.35,BORDER,10)
        pipe([(378,-39,156),(359,-55,179),(339,-54,208),(326,-54,227)],1.03,DARK,7)
        bar((355,-54,187),(307,-54,252),2.8,1.85,RUBBER,.34,up=Y)
        box((378,0,148),(24,49,12),CAM,1.4)
        label((390,0,149),-Y*36,Z*9,'pilot',WHITE*.89)
def gearbox():
    sections=[]
    for x,w,z,t in ((-225,49,192,246),(-177,65,215,282),(-92,73,230,305),(-34,79,236,319),(35,67,257,315),(78,45,279,306)):
        sections.append([(x,-w,z),(x,w,z),(x,w-3,t-18),(x,w*.64,t),(x,-w*.64,t),(x,-w+3,t-18)])
    skin(sections,CAM,False)
    cylinder((0,0,313),(0,0,331),44,BORDER,17 if FULL else 9)
    cylinder((0,0,329),(0,0,367),11,STEEL,14 if FULL else 8)
    if FULL:
        ring((0,0,327),Z,47,38,7,SHIELD,22)
        ring((0,0,347),Z,32,14,8,SHAFT,18)
        for i in range(8):
            with frame(O,Z,45*i):
                cylinder((33,0,326),(25,1,353),2.7,STEEL,7)
                cylinder((25,1,352),(31,12,368),1.84,BRIGHT,7)
                bolt((37,0,332),Z,2.51,CAST)
        bar((-149,0,300),(-62,0,316),92,8,ACCENT,1.24)
        for y in (-37,0,37):
            bar((-148,y,304),(-71,y,318),3,5,CAST,.82)
        box((-168,0,280),(54,85,8),HATCHMAT,.93)
        panel((-168,0,284.3),X*51,Y*81,SHIELD.uv('vent'),Z)
HATCHMAT=paint('525c55',.53,.21)
def engines():
    for s in S:
        with frame((0,s*93,232)):
            rows=[]
            for x,w,h,z in ((-247,24,24,5),(-202,38,33,7),(-145,48,43,9),(-57,51,48,9),(28,48,44,7),(79,42,37,2),(96,35,32,0)):
                rows.append([V(x,sp(cos(j*tau/14),.73)*w,z+sp(sin(j*tau/14),.73)*h) for j in range(14)])
            skin(rows,lambda i,j:CAM*rnd(.91,1.06) if i!=5 else SHIELD,True)
            cylinder((95,0,0),(101,0,0),32,DARK,15)
            disk((101.1,0,0),X,28.5,GREY.uv('perforate'),16,ref=-Y)
            ring((101,0,0),X,33,29,6,STEEL*.7,15)
            if FULL:
                for t in (0,60,120):
                    with frame((104,0,0),X,t):
                        box(O,(4,59,3.2),SHIELD,.54)
                cylinder((102,0,0),(111,0,0),8.43,BORDER,10)
                p=V(-42,51*s,8)
                box(p,(115,7,45),CAM,2.23)
                label(p+Y*3.5*s,X*107*s,Z*39,'vent',GREY*1.35)
                label((52,48*s,8),X*46*s,Z*21,'intake',WHITE*.75)
                for x in (-146,-113):
                    p=V(x,47*s,9)
                    box(p,(27,6,30),SHIELD,1.25)
                    label(p+Y*s*3,X*24*s,Z*27,'flare',WHITE*.77)
                for x in (-167,-32):
                    handle((x,0,51),(x+31,0,53),Z,7,1.65,BORDER)
                for x in (-130,-67,-1,48):
                    cylinder((x,31*s,42),(x,42*s,31),2.44,STEEL,7)
            with frame((-216,0,5),Z,-s*12):
                lathe(O,-X,[(0,28,BORDER),(21,34,STEEL*.73),(47,35,CAST),(67,32,SHAFT),(70,27,DARK),(28,25,BLACK)],DARK,18 if FULL else 9,False)
                cylinder((-31,0,0),(-35,0,0),25,BLACK*.5,14 if FULL else 7)
                if FULL:
                    for z in (-16,-7,2,11):
                        with frame((-54,0,z),Y,12):
                            box(O,(18,43,2.65),CAST)
                    for x in (-56,-24):
                        ring((x,0,0),X,35.9,32,3.4,STEEL*.82,14)
            # Engine support fairings and payload stubs.
            bar((-164,-28*s,-32),(-34,-26*s,-73),53,22,GREY,2.21 if FULL else 0)
def boom():
    panels=[]
    for x,w,z,h in ((-176,70,169,72),(-248,64,174,61),(-349,52,185,51),(-521,37,196,37),(-688,26,211,27),(-771,20,220,23),(-831,17,230,19)):
        panels.append([V(x,w*sp(cos(j*tau/10),.69),z+h*sp(sin(j*tau/10),.78)) for j in range(10)])
    skin(panels,CAM,False)
    for s in S:
        wing=[]
        for y,lead,trailing,z in ((12,-478,-631,177),(112,-539,-640,181),(189,-592,-648,194)):
            wing.append([V(lead,s*y,z),V(lead-19,s*y,z+9),V(trailing,s*y,z+2),V(trailing,s*y,z-3),V(lead-16,s*y,z-6)])
        skin(wing,GREY,False)
        cylinder((-607,177*s,193),(-633,180*s,193),4.5,NIGHTGREEN if s>0 else NIGHTRED,8)
        if FULL:
            def boom_mark(x,w,h,tag):
                def mapped(u,v):
                    k=x+w*(u-.5)*s
                    if k>-521:
                        f=(k+521)/172
                        wide,rad,base=37+15*f,37+14*f,196-11*f
                    else:
                        f=(-521-k)/167
                        wide,rad,base=37-11*f,37-10*f,196+15*f
                    dz=(v-.5)*h
                    return V(k,s*(wide*(1-.18*abs(dz)/rad)+1.2),base+dz)
                for j in (0,1):
                    uv=[(0,j/2),(1,j/2),(1,(j+1)/2),(0,(j+1)/2)]
                    face([mapped(u,v) for u,v in uv],WHITE.uv(tag)*.77,Y*s,[(u,1-v) for u,v in uv])
            boom_mark(-409,89,43,'strike')
            boom_mark(-618,94,22,'rotor')
            for x,y,z in ((-321,55,186),(-517,38,199),(-682,28,210)):
                pipe([(x+7,y*s,z+15),(x,1.01*y*s,z),(x,y*s,z-14)],1.14,CAST,5)
            bar((-278,s*23,227),(-676,s*13,239),3,3.9,SHAFT,.48)
            box((-624,s*186,197),(37,6,22),GREY,1.24)
    # Swept vertical blade, fin and tail gearbox.
    rows=[]
    for z,front,back,w in ((107,-812,-842,4),(184,-744,-833,13),(233,-695,-829,22),(267,-727,-841,13),(340,-793,-861,6)):
        rows.append([(front,0,z),(front-18,w,z),(back,w*.32,z),(back,-w*.32,z),(front-18,-w,z)])
    skin(rows,GREY,False)
    cylinder((-769,-4,230),(-769,-34,230),16,BORDER,13 if FULL else 7)
    cylinder((-769,-26,230),(-769,-41,230),8.51,STEEL,10)
    if FULL:
        for s in S:
            bar((-749,14*s,264),(-808,8*s,336),3.1,5.1,EDGEFIN,up=Y)
            bar((-782,10*s,323),(-855,6*s,323),5.5,9.3,WARN,up=Z)
            disk((-793,14*s,285),Y*s,21.5,WHITE.uv('roundel')*.72,19,ref=X*s)
            bar((-824,13*s,275),(-845,6*s,332),2.6,3.2,EDGEFIN,up=Y)
        pipe([(-801,0,169),(-837,0,78),(-864,0,58)],3.22,BORDER,8)
        antenna((-376,0,229),75,-31.2,BORDER)
        antenna((-265,0,225),118,-48,CAST)
        round_light((-828,0,341),Z,6.3,NIGHTRED,BORDER,9)
        round_light((-832,0,221),-X,5.95,WHITEBEACON,BORDER,9)
EDGEFIN=paint('424948',.6,.21)
def skid():
    for s in S:
        y=s*109
        pipe([(-226,y,21),(-206,y,8),(-188,y,6.8),(287,y,6.8),(316,y,11),(341,y,28),(353,y,51)],6.61,SHAFT,10 if FULL else 6,caps=True)
        for x in (-110,211):
            pipe([(x,31*s,81),(x,74*s,73),(x,92*s,53),(x,108*s,12)],6.71,GREY,9 if FULL else 6,caps=True)
            cylinder((x-13,y,6.8),(x+13,y,6.8),8,BORDER,10 if FULL else 6)
            if FULL:
                box((x,69*s,74),(21,29,19),CAM,2)
                for t in S:bolt((x+t*6,84*s,73),s*Y,1.83,RIM)
                cylinder((x-7,y,7),(x+7,y,7),8.53,STEEL*.71,10,cap=False)
        if FULL:
            cylinder((-174,y,6.8),(278,y,6.8),6.88,BORDER,10,cap=False)
            for x in (-170,-28,109,275):
                cylinder((x-8,y,6.8),(x+8,y,6.8),7.58,SHAFT,9,cap=False)
            bar((219,99*s,42),(296,99*s,42),18,3,HATCHMAT,.74)
            panel((258,99*s,43.58),X*68,Y*13,BORDER.uv('ramp'),Z)
            for x in (219,293):cylinder((x,73*s,93),(x,99*s,42),2.71,CAST,7)
def wings():
    for s in S:
        rows=[]
        for y,lead,rear,z in ((68,123,-57,158),(133,108,-63,171),(223,72,-66,179),(252,66,-64,182)):
            rows.append([(lead,s*y,z),(lead-17,s*y,z+10),(rear,s*y,z+3),(rear,s*y,z-5),(lead-18,s*y,z-13)])
        skin(rows,CAM,False)
        box((15,s*210,160),(98,41,26),GREY,2 if FULL else 0)
        with frame((0,206*s,133)):
            n=24 if FULL else 10
            lathe(O,X,[(-40,23,CAST),(-37,26.5,GREY),(-24,27.1,CAM),(137,27.1,CAST),(148,26.9,SHIELD),(157,25.9)],BORDER,n)
            if FULL:
                for x in (-17,127):
                    cylinder((x-4,0,0),(x+4,0,0),27.92,BORDER,21,cap=False)
                    cylinder((x-1,0,0),(x+1,0,0),28.3,RIM*.62,21,cap=False)
                for i in range(19):
                    radius=0 if i==0 else (9 if i<=6 else 18.37)
                    theta=i*tau/(6 if i<=6 else 12)
                    p=V(157,radius*cos(theta),radius*sin(theta))
                    stamp(p+X*.17,X,4.51,STEEL*.86,9)
                    stamp(p+X*.25,X,3.74,BLACK*.43,9)
                    stamp(p+X*.32,X,1.88,DARKCAM,8)
                    stamp(p-X*197.2,-X,3.81,BLACK,8)
                label((88,s*27.42,0),X*35*s,Z*15,'serial',WHITE*.82)
                for i in range(3):
                    box((i*37-12,0,26),(19,38,8),CAST,1.2)
            else:stamp((157.3,0,0),X,23.2,DARK,10)
        # Secondary wingtip stores on captive rails.
        y=s*254
        box((-8,y,181),(144,19,17),BORDER,2 if FULL else 0)
        for z in (164,198):
            cylinder((-103,y,z),(136,y,z),6.7,OLIVE,10 if FULL else 6)
            cylinder((136,y,z),(154,y,z),6.71,SHIELD,10 if FULL else 6,r2=2.8)
            if FULL:
                for x in (-92,114):
                    cylinder((x,y,z),(x+3,y,z),7.23,WARN,9,cap=False)
                for a in range(4):
                    with frame((-83,y,z),X,a*90+45):
                        prism([(-22,-.86,4),(-19,-.86,15),(-11,-.86,15),(10,-.86,4)],Y*1.72,OLIVE)
        if FULL:
            for y0 in (129,185,235):
                bar((-41,y0*s,181),(59,y0*s,187),2.3,2.3,CAST,.38)
            label((21,173*s,188),Y*43,-X*25,'step',WHITE*.84,n=Z)
            round_light((51,264*s,181),Y*s,5.13,NIGHTGREEN if s>0 else NIGHTRED,CAST,9)
def sensor():
    sphere((444,0,142),(31,29,27),GREY,17 if FULL else 10,8 if FULL else 4)
    for s in S:
        cylinder((445,25*s,141),(445,33*s,141),14,SHAFT,12 if FULL else 7)
        cylinder((445,27*s,141),(445,35*s,141),8.4,BORDER,10 if FULL else 6)
    box((469,0,143),(12,36,29),BORDER,3.7 if FULL else 0)
    if FULL:
        round_light((476,-6,143),X,9,LENS,CAST,13)
        round_light((476,9,149),X,5.7,LENS,CAST,11)
        round_light((476,9,136),X,5.44,LENS,CAST,11)
        for s in S:
            box((391,56*s,128),(34,21,26),CAM,3)
            round_light((409,57*s,128),X,9.21,LENS,BORDER,11)
    else:cylinder((474,-4,144),(480,-4,144),10,GLOSSMAT,8)
    cylinder((376,0,65),(376,0,102),19,DARKCAM,15 if FULL else 8)
    cylinder((376,0,77),(376,0,90),29,GREY,16 if FULL else 8)
GLOSSMAT=paint('19282c',.22,.47)
def cannon(full=True):
    box((3,0,0),(51,31,26),BORDER,3 if full else 0)
    cylinder((0,-18,0),(0,18,0),12.8,SHAFT,14 if full else 8)
    cylinder((19,0,0),(55,0,0),9.44,CAST,12 if full else 7)
    if full:
        for x in (31,40,52):
            cylinder((x,0,0),(x+2.4,0,0),10.1,BORDER,11,cap=False)
        for s in S:
            cylinder((0,16*s,0),(0,20*s,0),9.5,SHIELD,11)
            for i in range(5):bolt((6*cos(i*tau/5),s*20,6*sin(i*tau/5)),Y*s,1.23)
        for i in range(5):
            p=V(0,4.2*cos(i*tau/5),4.2*sin(i*tau/5))
            cylinder(p+X*51,p+X*122,1.84,SHAFT,7)
            stamp(p+X*122.1,X,1.12,BLACK,7)
        for x in (61,79,110):cylinder((x,0,0),(x+5,0,0),7.31,CAST,11)
        box((-18,17,-2),(24,12,25),GREY,1.44)
        label((-18,23,1),X*15,Z*13,'warningplate',WHITE*.74)
        pipe([(-21,-9,0),(-36,-10,2),(-39,1,16),(-19,12,19)],3.28,DARK,6)
    else:cylinder((48,0,0),(122,0,0),6.4,SHAFT,7)
def rotor(full=True):
    n=21 if full else 10
    lathe(O,Z,[(-15,13,STEEL),(-7,21,SHAFT),(-3,27,BORDER),(6,26,GREY),(12,19,DARK),(16,16)],SHAFT,n)
    for i in range(4):
        with frame(O,Z,i*90+13):
            box((42,0,0),(53,18,12),SHAFT,1.7 if full else 0)
            cylinder((46,0,0),(92,0,0),7.8,CAST,10 if full else 6)
            if full:
                for x in (26,54):
                    cylinder((x,0,-9),(x,0,9),6,STEEL,9)
                    bolt((x,0,9),Z,3.17,BORDER)
                cylinder((21,20,3),(69,8,3),3.2,STEEL,8)
                box((59,12,2),(19,8,8),BORDER,1.32)
                cylinder((72,0,0),(85,0,0),9.77,BORDER,9)
            rows=[]
            for x,w,d,z in ((76,7,0,0),(116,17,0,0),(438,17,0,4),(558,16,-7,7),(580,14,-13,9),(610,11,-24,11)):
                rows.append([(x,d+w,z+1.24),(x,d+w*.57,z+2.51),(x,d-w,z+.36),(x,d-w,z-1.17),(x,d+w,z-1.46)])
            skin(rows,lambda j,k:WARN if j==4 else (RIM*.63 if k in (0,4) else BLADE),False)
            if full:
                for x in (101,113):
                    box((x,0,2.2),(4,29,1.21),WARN if x<110 else RIM,omit=(-3,))
                for x in (549,555):
                    box((x,-7,9.1),(2,29,1.4),RIM*.79,omit=(-3,))
                cylinder((576,-14,7),(609,-24,13),1.1,DARK,6)
    if full:
        for i in range(8):
            bolt((12*cos(i*tau/8),12*sin(i*tau/8),16),Z,2.08,RIM)
def tailrotor(full=True):
    cylinder((0,8,0),(0,-9,0),13,CAST,14 if full else 8)
    for angle in (0,81,180,261):
        with frame(O,Y,angle):
            box((17,0,0),(28,8,9),SHAFT,.71 if full else 0)
            rows=[]
            for x,w,d in ((25,5,0),(38,9,1),(102,9,4),(123,7,8)):
                rows.append([(x,-1.2,d-w),(x,1.2,d-w),(x,1.34,d+w),(x,-1.14,d+w)])
            skin(rows,lambda i,j:WARN if i==2 else BLADE,False)
            if full:
                box((96,0,4),(4,3.1,18),WHITE*.72)
                cylinder((19,6,0),(19,-6,0),3.27,STEEL,8)
    if full:
        cylinder((0,-7,0),(0,-15,0),6.8,STEEL,10)
        bolt((0,-15,0),-Y,3.24,CAST)
def pit():
    # Raised seat position and lower cockpit tub.
    box((245,0,129),(186,136,16),COAL,3.1)
    box((232,0,148),(56,55,21),COVER,3.4)
    for s in S:panel((288,24*s,137.14),X*49,Y*37,COAL.uv('ramp'),Z)
    box((189,0,210),(21,119,104),COAL,2.4)
    box((211,0,184),(14,63,88),COVER,3.9)
    for s in S:
        box((252,56*s,162),(119,26,37),PANELPIT,1.63)
        quad((183,66*s,126),(370,58*s,127),(373,63*s,149),(178,72*s,168),COVER,-Y*s)
        bar((289,64*s,157),(367,56*s,148),16,17,COVER,2.1)
        bar((305,54*s,163),(341,47*s,158),18,18,PANELPIT,1.5)
        pipe([(287,58*s,171),(326,54*s,167),(343,51*s,172)],1.9,SHAFT,8)
        for x in (306,313,321):box((x,55*s,166),(3.8,7.3,9.1),BORDER,.64)
        panel((215,56*s,180.8),-X*24*s,Y*23*s,PRINTMAT.uv('equipment'),Z)
        panel((240,56*s,180.8),-X*24*s,Y*23*s,PRINTMAT.uv('sill'),Z)
        for i,key in enumerate(('autopilot','breaker')):
            panel((240,(50.7+10.3*i)*s,180.94),-X*22*s,Y*9*s,PRINTMAT.uv(key),Z)
        panel((265,56*s,180.8),-X*24*s,Y*23*s,PRINTMAT.uv('equipment'),Z)
        panel((290,56*s,180.8),-X*24*s,Y*23*s,BUTTONMAT.uv('sill'),Z)
        for x in (217,231,245,268,277):
            cylinder((x,55*s,181),(x,55*s,182.74),2.2,BUTTONMAT,9)
            cylinder((x,55*s,182.51),(x,55*s,183.77),1.42,RUBBER,8)
        # Canopy seals, exposed fasteners, ejection handles and stops.
        a=V(368,59*s,152);b=V(289,54*s,267)
        bar(a,b,4.2,5.6,COAL,.83,up=Y)
        bar(a+Y*(-2*s)-X*2,b+Y*(-2*s)-X*2,1.38,1.61,SHIELD,.28,up=Y)
        pipe([V(177,70*s,173),V(247,67*s,168),V(331,62*s,161),a+Z*2],2.42,RUBBER,8)
        bar((175,63*s,264),(292,53*s,263),5,6.5,COVER,.92,up=Y)
        pipe([(174,67*s,218),(187,66*s,249),(198,61*s,259),(276,53*s,258),(292,51*s,255)],1.7,CABLE,8)
        for j in range(9):
            c=mix(a,b,(j+.5)/9)-Y*s*3-X*2.09
            stamp(c,V(-.76,-.38*s,-.46).unit(),.54,STEEL,7)
        handle((222,63*s,170),(269,61*s,166),-Y*s,6.7,1.18,AMBER*.79,8)
        with frame((287,61*s,169),Z,-s*3):
            box(O,(34,5,11),COAL,.7)
            label((0,-s*2.53,0),-X*31*s,Z*8,'pilot',PRINTMAT)
        with frame((202,51*s,236),Y,15):
            box(O,(12,17,52),DARK,.9)
            label((-6.15,0,0),Y*14,Z*42,'status',SCREEN.m(glow=.71))
        for x in (221,244,268):
            box((x,52*s,261),(3.7,7.7,7.1),PANELPIT,.54)
            bolt((x,52*s,257),-Z,.78,STEEL)
    panel((368,0,122),Y*125,Z*51,COVER,-X)
    panel((355,0,137),X*54,Y*109,COVER,Z)
    # Anti-glare shroud with an open centre channel and two redundant screens.
    for s in S:
        c=V(330,27*s,178)
        with frame(c,Y,23):
            box((8,0,-6),(19,44,48),COAL,1.83)
            box((3,0,17.41),(19,46,3),COVER,.86)
            for y in (-21.5,21.5):box((2,y,9),(15,2,16),COVER,.55)
            for y in (-17,17):bolt((-6.62,y,17.39),-X,.53,STEEL)
        screen(c,32.4,31,'radar' if s<0 else 'engines',23,2.41,False)
        with frame((330,48*s,179),Z,-s*18):
            keypad(O,8.7,22.5,'status',22,1.92)
            cylinder((-.4,0,-12.2),(-3.1,0,-11),1.88,BUTTONMAT,10)
        switches((313,27*s,157),33.8,8.3,'breaker' if s<0 else 'autopilot',21)
        bar((348,57*s,157),(304,53*s,162),7.6,21,COAL,1.35)
        pipe([(308,50*s,177),(317,49*s,190),(329,49*s,196),(338,46*s,197)],1.31,RUBBER,7)
    with frame((332,0,176),Y,23):
        box((5,0,-3),(18,21,48),PANELPIT,1.33)
        box((1,0,16),(19,22,3),COVER,.62)
        gauge((-4,0,3),6.18,'attitude',0,1.36)
        keypad((-4.1,0,-9.7),19,6.8,'radios',0,2.36)
        keypad((-4.1,0,-19.9),19,7.4,'alerts',0,1.53)
        for s in S:
            cylinder((-4,8*s,3),(-5.4,8*s,3),.76,BUTTONMAT,8)
            box((-4.3,8*s,8),(.71,1.44,.55),MINTLED if s<0 else AMBERLED)
    for s in S:
        # Projector housing and windsill accessories.
        box((347,47*s,189),(15,12,11),PANELPIT,1.4)
        with frame((326,42*s,193),Y,22):
            box(O,(6,8,4),COAL,.49)
            label((-3.05,0,0),Y*7,Z*2.4,'pilot',PRINTMAT)
            for i in S:bolt((-3.1,3.2*i,0),-X,.34,STEEL)
        c=V(301,57*s,175)
        with frame(c,Z,-s*8):
            box(O,(7,9,22),PANELPIT,.77)
            keypad((-3.6,0,2),8,16,'status',0,.87)
            box((-4.4,0,-8),(1.2,3.4,1.7),REDLED if s>0 else AMBERLED)
        round_light((340,47*s,189),-X,3.6,LENS,COAL,10)
        box((296,57*s,239),(9,6,17),COAL,.84)
        label((291,57*s,239),Y*5,Z*14,'status',SCREEN.m(glow=.57))
    # Overhead panel, grab rails and cockpit lighting.
    box((248,0,265),(81,61,9),PANELPIT,1.2)
    panel((249,0,260.3),X*73,Y*57,PRINTMAT.uv('equipment'),-Z)
    for s in S:
        handle((218,37*s,265),(264,37*s,265),-Z,5.14,1.28,COVER,7)
        for i in range(6):
            x=218+11*i
            cylinder((x,22*s,260.4),(x,22*s,257.3),1.8,BUTTONMAT,8)
            stamp((x,22*s,257.1),-Z,.94,AMBERLED if i==1 else RUBBER,7)
    box((288,0,262),(12,88,6.9),COAL,.97)
    keypad((282,0,261),24,5.4,'alerts',0,.82)
    from controls import heli_fascia
    heli_fascia()
PANELPIT=paint('323a3d',.62,.12,0,.78)
PRINTMAT=paint('d5d4cb',.61,.12,.17,.48)
BUTTONMAT=paint('525a5a',.52,.17)
def make_full(full):
    global FULL
    FULL=full
    suffix='' if full else 'Low'
    m=begin('Heli'+suffix,412)
    for fn in (body,glazing,gearbox,engines,boom,skid,wings,sensor):
        n=len(m.i);fn()
        print(fn.__name__,(len(m.i)-n)//3)
    if not full:
        with frame(GUN):cannon(False)
    save(38 if full else 23,41,.44)
    begin('HeliRotor'+suffix);rotor(full);save(22,33,.44)
    begin('HeliTail'+suffix);tailrotor(full);save(20,21,.41)
    if full:
        begin('HeliGun');cannon();save(29,25,.41)
        begin('HeliPit');pit();save(44,19,.49)
def preview():
    items=[('Heli',O),('HeliRotor',MAIN,(Z,15)),('HeliTail',TAIL,(Y,27)),('HeliGun',GUN)]
    opts=dict(fov=39,size=(1190,708),samples=2,sky=(.46,.53,.65),sun=(2.4,2.21,1.92),dir=(.6,-.84,.86))
    with parts(items) as src:
        view('helifront',src,(1223,-1510,664),(-111,0,173),**opts)
        opts['dir']=(-.51,.72,.69)
        view('heliback',src,(-1680,1032,419),(-180,0,161),**opts)
        view('heliside',src,(-175,-2194,232),(-164,0,186),fov=40,size=(1400,600),samples=2,dir=(.6,-.84,.86))
        view('helinose',src,(878,-624,404),(216,0,152),fov=50,size=(1024,630),samples=2)
        opt=dict(size=(1220,690),fov=89,samples=3,sky=(.45,.54,.74),sun=(2.15,1.87,1.66),dir=(.7,.64,.71),bg=(.32,.51,.73),exposure=1.14)
        view('helipit',src+['HeliPit'],EYE,EYE+X*130,**opt)
        view('helipitdown',src+['HeliPit'],EYE,EYE+X*130-Z*46,**opt)
    view('helilow',[('HeliLow',O),('HeliRotorLow',MAIN),('HeliTailLow',TAIL)],(1223,-1510,664),(-111,0,173),fov=39,size=(870,510),samples=2,dir=(.6,-.84,.86))
if __name__=='__main__':
    if 'look' not in sys.argv:make_full(True);make_full(False)
    if 'save' not in sys.argv:preview()
