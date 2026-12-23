"""A7 / Lancer 8x8, a stabilized command and fire-support vehicle."""
from forge import *
from fleet import *
from look import view
import sys
TURRET=V(-24,0,218)
PIVOT=V(78,6,57)
EYE=V(47,-42,102)
AXLES=(-252,-84,84,252)
HULL=camo()
TOP=camo(TURRET)
MANTLET=camo(TURRET+PIVOT)
HARD=paint('414741',.53,.39,0,.93)
BARREL=paint('3e4543',.49,.45,0,.72)
SKIRT=paint('746f58',.73,.11,0,1.,'dust')
def lower_hull(full):
    sections=[]
    for x,w,z0,z1 in ((-383,89,64,139),(-320,96,55,139),(259,96,55,139),(313,91,57,139),(384,111,105,135)):
        sections.append([(x,-w*.82,z0),(x,w*.82,z0),(x,w,z0+19),(x,w,z1),(x,-w,z1),(x,-w,z0+19)])
    skin(sections,OD*.77,smooth=False)
    if not full:return
    for s in S:
        for x in AXLES:
            cylinder((x,79*s,63),(x,122*s,63),17.8,DARK*.74,10)
            bar((x-19,87*s,58),(x+18,108*s,62),12,8,MOUNT)
            bar((x+19,91*s,111),(x+24,110*s,61),7,8,HARD)
            cylinder((x-21,97*s,66),(x-28,97*s,126),9,BLACK,8)
            for i in range(5):
                cylinder((x-22-i,97*s,77+i*9),(x-22-i,97*s,82+i*9),10,CAST*.76,7,cap=False)
        for x in (-333,-166,0,166,327):
            p=V(x,117*s,102)
            box(p,(8,39,66),MOUNT,1.3,omit=(3,))
            box(p+Z*8+Y*(22*s),(12,4,43),OD)
        with frame((-335,121*s,73),Y,6.4):
            box((0,0,0),(4,57,113),RUBBER,1.2)
            for yy in (-19,0,19):box((-2.5,yy,0),(1.6,2.9,98),TIRE,omit=(1,))
            box((-3,0,41),(2.8,56,9),CAST)
        with frame((333,121*s,103),Y,-11):
            box(O,(4,54,51),RUBBER,.91)
        box((-108,119*s,134),(527,48,8),MOUNT,1)
        for x in (-168,-1,167):
            handle((x-24,s*132,127),(x+24,s*132,127),-Z,8.4,1.87,DARK)
def upper_hull(full):
    sections=[]
    for x,w,z0,zc,zt in ((-392,134,126,176,208),(-364,142,129,181,212),(140,142,131,181,212),(204,142,130,177,200),(301,140,126,154,166),(345,135,112,137,150),(386,118,101,123,128)):
        sections.append([(x,-w+7,z0),(x,w-7,z0),(x,w,z0+8),(x,w,zc),(x,w-23,zt),(x,-w+23,zt),(x,-w,zc),(x,-w,z0+8)])
    skin(sections,HULL,smooth=False)
    for s in S:
        for j in range(7):
            x=-325+j*75
            mid=V(x,144.5*s,153)
            box(mid,(72,12,42),HULL*rnd(.89,1.12),2.6 if full else 0)
            with frame((x,132*s,192),X,s*34):
                box(O,(72,11.9,46),HULL*rnd(.88,1.09),1.96 if full else 0)
                if full:
                    for side in S:
                        for z in (-12,12):bolt((side*29,6*s,z),Y*s,1.44,CAST,6)
                    if j==6:label((0,6.1*s,1),X*41*s,Z*25,'mark',LABEL)
                    if j==2:label((0,6.1*s,1),X*26*s,Z*27,'chevron',LABEL)
            if full:
                panel(mid+Y*s*6.15,X*66,Z*37,SKIRT*rnd(.81,1.09),Y*s)
                for side in S:
                    bolt(mid+V(side*26,6.2*s,11),Y*s,1.72,MOUNT,6)
                handle(mid+V(-16,6*s,9),mid+V(16,6*s,9),Y*s,3.1,1.19,CAST)
                box((x,s*149,132),(72,4,5),MOUNT,omit=(3,-s*2))
        if full:
            for i,(x,h) in enumerate(((201,46),(267,34),(326,26))):
                with frame((x,143*s,151-i*6),Y,4 if i<2 else 12):
                    box(O,(60,10,h),HULL,2.1)
                    for sg in S:
                        bolt((sg*25,s*5.2,7),Y*s,1.51,CAST,6)
            label((201,s*148.25,149),X*36*s,Z*14,'code',LABEL)
            for x in (-291,-214,180):
                box((x,s*119,209),(17,11,8),OD,1.25)
                tie((x,s*119,216),Y,CAST,5.23,1.69)
def stern(full):
    ds=[(-391,-94,77),(-391,94,77),(-391,94,180),(-391,77,202),(-391,-77,202),(-391,-94,180)]
    prism(ds,(-5,0,0),OD)
    box((-398,0,138),(5,151,121),HULL,3.5 if full else 0)
    if not full:
        for s in S:box((-398,s*119,154),(8,31,16),STOP)
        return
    box((-401,0,138),(1.5,137,112),OD,.57)
    panel((-401.9,0,138),Y*127,Z*105,HULL,-X)
    label((-402,17,144),Y*28,Z*26,'chevron',LABEL)
    label((-402,-38,159),Y*42,Z*14,'license',LABEL)
    label((-402,26,106),Y*18,Z*18,'warningplate',LABEL)
    for s in S:
        box((-396,102*s,155),(17,31,96),HULL,2.15)
        box((-404,117*s,158),(11,43,23),MOUNT,1.25)
        for j,mat in enumerate((STOP,FOG,LAMP)):round_light((-410,(103+j*14)*s,158),-X,5.77,mat,HARD,9)
        box((-396,115*s,184),(6,34,16),CAST)
        panel((-400,115*s,184),Y*32,Z*13,OLIVE.uv('vent'),-X)
        box((-399,s*86,120),(11,13,85),DARK,1.39)
        cylinder((-405,86*s,119),(-405,s*86,179),3.14,BRIGHT,8)
        cylinder((-405,86*s,91),(-405,s*86,139),5.87,OD,9)
        box((-404,s*86,179),(7,16,13),HULL,1.16)
        bolt((-410,86*s,179),-X,4,CAST)
        handle((-402,s*58,118),(-402,s*58,169),-X,5.67,1.54,DARK)
        for y in (22,62):
            cylinder((-402,(y-10)*s,78),(-402,(y+10)*s,78),5.5,MOUNT,8)
            box((-401,y*s,87),(6,12,25),CAST)
        tie((-391,s*85,64),Y,CAST,8.7,2.4)
    for z in (88,121):handle((-403,-17,z),(-403,16,z),-X,11,2.07,CAST)
def nose(full):
    box((386,0,112),(12,227,22),OD,2.89 if full else 0)
    box((383,0,95),(7,199,15),CAST,1.89 if full else 0)
    for s in S:
        with frame((349,111*s,146),Y,14):
            box(O,(40,57,22),HULL,3.1 if full else 0)
            box((19.5,0,0),(6,52,18),BLACK,1.31 if full else 0)
            if full:
                for yy,m,r in ((-13,LAMP,7.63),(5,LAMP,6.87),(18,FOG,4.87)):
                    round_light((23,yy*s,0),X,r,m,CAST,12)
                for y in (-25,-4,25):handle((18,y,-11),(18,y,11),X,10,.95,MOUNT,5)
                for z in (-4,4):cylinder((28,-25,z),(28,25,z),1,HARD,6)
            else:
                box((24,0,0),(4,38,12),LAMP)
        if full:
            p=V(383,81*s,96)
            box(p,(14,23,23),HULL,2.25)
            tie(p+X*11,Y,CAST,8.66,2.34)
            bolt(p+Y*12,s*Y,4.18,STEEL,6)
            bar((376,115*s,103),(337,132*s,82),11,9,OD,1.2)
            for x,y,z in ((289,94,175),(331,74,158)):
                tie((x,y*s,z+2),Y,OD,6.7,1.71)
            box((379,114*s,121),(20,18,16),MOUNT,1.63)
            for i in range(3):bolt((392,(13+i*19)*s,111),X,2.18,STEEL*.84)
    if not full:return
    with frame((307,0,166.1),Y,19.5):
        box((0,0,2),(84,144,5),HULL,1)
        panel((0,0,4.56),-X*74,Y*131,HULL,Z)
        for yy in (-59,59):
            for xx in (-34,34):bolt((xx,yy,4.55),Z,2.23,OLIVE)
        label((7,-27,4.56),-Y*52,-X*18,'license',LABEL)
        disk((6,34,4.73),Z,16.3,WHITE.uv('bridge'),18,ref=-Y)
    pipe([(387,-93,99),(396,-69,95),(395,-15,84),(395,45,87),(394,87,102)],2.04,CAST,7)
    for s in S:box((394,40*s,89),(7,9,12),OD,.91)
def deck(full):
    # Engine deck, vents and front driving position.
    with frame((210,39,198),Y,18.7):
        box(O,(117,132,9),OD,2.2 if full else 0)
        if full:
            grille((0,0,4.61),Y*123,-X*109,Z,MOUNT,12,2.28)
            for y in (-45,2,45):box((0,y,8),(112,3.9,4),OLIVE,.53)
        else:panel((0,0,4.61),Y*123,-X*109,DARK.uv('vent'),Z)
    with frame((181,-73,208),Y,5):
        box(O,(89,86,17),HULL,4.2 if full else 0)
        cylinder((0,0,6),(0,0,12),37,OD,16)
        cylinder((0,0,12),(0,0,15),33,HULL,17)
        if full:
            for i in range(-1,2):
                with frame((34-i*i*8,i*24,15),Z,i*27):
                    obs_box(O,(16,24,12),HULL)
            handle((-13,-12,15),(-13,10,15),Z,4,1.48)
            for s in S:bolt((-19,s*19,15),Z,1.91)
    for s in S:
        box((-240,51*s,214),(116,86,8),HULL,2.4 if full else 0)
        if full:
            panel((-240,s*51,218.26),X*107,Y*79,OLIVE.uv('armor'),Z)
            handle((-189,42*s,218),(-189,61*s,218),Z,6,1.52,CAST)
            for x in (-215,-266):box((x,94*s,218),(18,13,7),CAST,1.23)
            box((-340,56*s,215),(58,108,14),HULL,2.14)
            grille((-340,s*56,222.3),Y*94,X*43,Z,OD,6,1.76)
            for x in (-293,-193,51,124):
                handle((x-9,s*109,214),(x+9,s*109,214),Z,5.71,1.61,CAST)
            for x in (-305,-240,-175):
                box((x,121*s,218),(8,8,26),HULL,.94)
            cylinder((-321,121*s,230),(-157,121*s,230),1.74,CAST,8)
            box((-366,111*s,210),(26,23,13),HULL,2)
            antenna((-369,111*s,216),183 if s>0 else 158,-7.2,CAST)
        else:
            cylinder((-369,111*s,216),(-390,111*s,376),1.18,CAST,5)
    if not full:return
    for i,x in enumerate((-282,-227,-179)):
        bundle((x,108,231),(48,28,29),BAG if i!=1 else BAG2,i!=0)
    for y in (-95,-79):
        cylinder((-306,y,230),(-164,y,230),6.2,ROPE_COLOR,8)
        for x in (-286,-208):
            cylinder((x-4,y,230),(x+4,y,230),6.7,WEB,8,cap=False)
    cylinder((0,0,209),(0,0,216),98,MOUNT,30)
    cylinder((-24,0,215),(-24,0,219),100,OD,36)
    for i in range(28):
        t=tau*i/28
        bolt((-24+96*cos(t),96*sin(t),219),Z,2.07,CAST,6)
ROPE_COLOR=paint('716e54',.79,.02)
def hull(full=True):
    lower_hull(full);upper_hull(full);stern(full);nose(full);deck(full)
def turret(full=True):
    # Armoured shell, split cheek guards and rear bustle.
    cylinder((0,0,-1),(0,0,9),92,TOP if full else OD,28 if full else 14)
    perim=[(-121,-58),(-101,-93),(32,-98),(65,-79),(65,80),(31,98),(-102,93),(-121,58)]
    sections=[]
    for z,fx,fy in ((7,.94,.87),(16,1,1),(57,.98,.92),(74,.83,.73)):
        sections.append([(x*fx,y*fy,z) for x,y in perim])
    skin(sections,TOP if full else HULL,smooth=False)
    for s in S:
        with frame((0,s*48+6,0)):
            paths=[]
            for x,y,w,z,b in ((43,-1,68,13,70),(70,-1,64,15,68),(105,-5*s,45,29,59),(113,-6*s,39,37,53)):
                paths.append([(x,y-w*.5,z),(x,y+w*.5,z),(x,y+w*.5,b),(x,y-w*.5,b)])
            skin(paths,TOP if full else HULL,smooth=False)
            if full:
                with frame((84,-4*s,64),Y,15):
                    box(O,(53,39,5),TOP,1)
                    for x in S:
                        for y in S:bolt((x*19,y*13,2.8),Z,1.31,CAST)
                for y in (-11,11):
                    bolt((113,-s*6+y,44),X,2.14,CAST)
        if full:
            box((-32,94*s,36),(103,17,42),TOP,3.21)
            for x in (-71,-38,-5):
                panel((x,103*s,37),X*29,Z*34,OLIVE.uv('armor'),Y*s)
                handle((x-7,s*103,46),(x+7,s*103,46),Y*s,3.4,.93,MOUNT)
            label((-39,103.2*s,32),X*41*s,Z*21,'mark',LABEL)
            box((34,93*s,39),(35,18,37),OD,3.13)
            for k in range(4):
                c=V(18+k*11,s*(100-k*2),35)
                axis=V(.65+k*.08,.92*s,1.36-k*.086).unit()
                lathe(c,axis,[(0,5.9,MOUNT),(17,5.9,TOP),(23,6.2,BLACK),(26,6.2,CAST),(27,5.5)],TOP,8)
                stamp(c+axis*27.13,axis,4.7,RUBBER,8)
            box((-83,s*76,55),(36,15,21),TOP,1.8)
            tie((-71,s*74,64),Y,CAST,5.4,1.5)
            bar((-64,s*70,70),(23,s*74,72),2.9,2.8,MOUNT)
            for x in (-60,0,21):bolt((x,s*69,74),Z,1.57,CAST)
        else:
            box((-32,94*s,36),(103,17,42),HULL)
    # Gunner's optic cupola and commander's independent panoramic sensor.
    cylinder((1,-31,72),(1,-31,78),34,OD,20 if full else 10)
    cylinder((1,-31,78),(1,-31,82),31,TOP if full else HULL,20 if full else 10)
    obs_box((-5,42,84),(34,31,21),TOP if full else HULL,SIGHT,full)
    box((-125,0,41),(27,163,53),OD,2 if full else 0)
    if not full:return
    for a in range(-80,100,40):
        with frame((1,-31,82),Z,a):
            obs_box((28,0,1),(9,16,8),TOP,GLASS)
    cylinder((-5,42,95),(-5,42,99),23,MOUNT,20)
    box((-5,42,108),(37,38,19),TOP,2)
    for y,r in ((49,6.8),(33,5.1)):
        round_light((14,y,107),X,r,LENS,DARK,13)
    label((5,61.1,106),X*14,Z*12,'tag',LABEL)
    for s in S:
        for x in (-138,-114):
            pipe([(x,s*2,16),(x,s*87,16),(x,s*87,75),(x,s*2,75)],1.77,CAST,6)
        for y in (15,58,79):cylinder((-140,y*s,17),(-140,y*s,75),1.64,CAST,6)
        with frame((-133,39*s,54),Z,90):bundle(O,(65,29,41),BAG2 if s>0 else BAG,True)
    for i in range(3):
        handle((-95,-51+i*41,72),(-95,-31+i*41,72),Z,5,1.26)
    antenna((-74,-61,71),143,-8.4,TOP)
    cylinder((-59,13,74),(-59,13,83),15,OD,13)
    round_light((-59,13,83),Z,9,LENS,OD,13)
    label((-58,-22,74.18),-Y*25,-X*11,'serial',LABEL)
    # Sight-housing hood below the simulated commander's eye line.
    box((28,-31,83),(23,33,5),TOP,1.2)
    panel((28,-31,85.6),-Y*29,-X*18,OD.uv('armor'),Z)
    for s in S:
        bolt((34,-31+s*12,85.6),Z,1.07,CAST)
    label((32,-31,85.74),-Y*13,-X*6,'serial',LABEL)
def gun(full=True):
    case=MANTLET if full else HULL
    cylinder((0,-20,0),(0,20,0),25,case,15 if full else 9)
    box((19,0,0),(41,38,39),case,3.1 if full else 0)
    if not full:
        cylinder((31,0,0),(93,0,0),11,OD,8)
        cylinder((82,0,0),(232,0,0),5.5,BARREL,7)
        cylinder((218,0,0),(232,0,0),7.8,CAST,7)
        cylinder((39,19,-4),(100,19,-4),3.41,DARK,6)
        return
    for s in S:
        cylinder((0,19*s,0),(0,21*s,0),20,CAST,13)
        cylinder((0,20*s,0),(0,23*s,0),15,MANTLET,13)
        for i in range(6):
            a=i*tau/6
            bolt((11*cos(a),23*s,11*sin(a)),Y*s,1.72,STEEL*.73)
        box((21,16*s,16),(25,4,12),OD,1.17)
        for x in (11,30):bolt((x,16*s,22),Z,1.18,STEEL)
    # Recoil collar, ventilated shroud, thermal cover and muzzle compensator.
    lathe(O,X,[(37,16,MANTLET),(45,16,CAST),(46,14,DARK),(50,14,MANTLET),(53,12),(93,12,CAST),(99,9,DARK),(104,9,CAST),(106,7.5,BARREL),(190,6.2),(204,5.7)],BARREL,16)
    for x in (57,69,81,91):
        cylinder((x-1,0,0),(x+1,0,0),12.65,CAST,16,cap=False)
    for i in range(7):
        with frame(O,X,i*360/7):
            for x in (63,75,86):panel((x,0,12.12),X*7.7,Y*2.7,BLACK,Z)
    for x,r in ((115,8.3),(119,8.2),(174,7.3),(198,6.7)):
        cylinder((x-1.6,0,0),(x+1.6,0,0),r,CAST,15)
    lathe(O,X,[(202,6),(205,8),(209,8),(211,7.3),(225,7.3),(227,8.4),(231,8.4),(232,7.1),(232,4.1),(213,4.1)],HARD,14,False)
    stamp((214,0,0),X,4.14,BLACK*.51,14)
    for t in (0,90,180,270):
        with frame(O,X,t):
            for x in (214,219,224):panel((x,0,7.29),X*2.87,Y*4.82,BLACK,Z)
    box((43,17,-4),(28,14,15),MANTLET,1.22)
    lathe((47,19,-4),X,[(0,5),(14,5),(16,3),(44,3),(46,4.3),(53,4.3)],BARREL,10)
    stamp((100.1,19,-4),X,2.48,BLACK,9)
    for x in (55,65,76):
        cylinder((x,19,-4),(x+2,19,-4),4.3,CAST,9)
    label((22,0,19.56),-Y*16,-X*13,'warningplate',LABEL*.82)
    # Aft recoil-housing clamps and safety wire visible through the commander's optic.
    for y in (-7.8,7.8):
        box((1,y,25.1),(12,4,2.1),CAST,.66)
        for x in (-3,5):bolt((x,y,26.2),Z,1.14,BRIGHT*.79)
    for i in range(4):
        t=radians(109+i*12)
        a=V(25.15*cos(t),-15,25.15*sin(t))
        b=V(a.x,-2,a.z)
        bar(a,b,1.7,.43,MOUNT,up=a.unit())
    pipe([(-3,-16,20),(6,-21,18),(22,-21,13),(37,-21,12),(43,-17,9),(44,-12,7)],1.26,RUBBER,7)
    for x in (11,30):box((x,-21,14),(3,3,7),CAST,.44)
    for x in (49,54):
        cylinder((x,0,0),(x+.79,0,0),14,BRIGHT*.68,16,cap=False)
def make():
    begin('APC',27);hull();save(41,36,.48)
    begin('APCWheel',7);wheel();save(35,21,.41)
    begin('APCTurret',16);turret();save(44,34,.43)
    begin('APCGun',28);gun();save(36,26,.42)
    begin('APCLow',27);hull(False)
    for x in AXLES:
        for s in S:
            with frame((x,122*s,63),Z,0 if s==1 else 180):wheel(False)
    with frame(TURRET):
        turret(False)
        with frame(PIVOT):gun(False)
    save(27,39,.48)
def preview():
    import assemble
    items=[('APC',O),('APCTurret',TURRET),('APCGun',TURRET+PIVOT)]
    for x in AXLES:
        for s in S:
            items.append(('APCWheel',V(x,122*s,63),(Z,0 if s==1 else 180)))
    opts=dict(size=(1120,690),samples=2,fov=38,dir=(.71,-.42,.74),sky=(.4,.48,.66),sun=(2.18,2.01,1.74),bg=(.46,.57,.72))
    with assemble.parts(items) as src:
        view('apc',src,(910,-1180,580),(0,0,140),**opts)
        opts['dir']=(-.51,.68,.76)
        view('apcback',src,(-1150,995,530),(-20,0,153),**opts)
        opts['dir']=(.6,-.83,.82)
        view('apctop',src,(700,780,998),(30,0,150),**opts)
        view('apcgun',src,TURRET+EYE,TURRET+EYE+X*500,fov=79,size=(1200,675),samples=3)
    view('apclow',['APCLow'],(912,-1180,584),(0,0,140),fov=38,size=(850,540))
if __name__=='__main__':
    if 'look' not in sys.argv:make()
    if 'save' not in sys.argv:preview()
