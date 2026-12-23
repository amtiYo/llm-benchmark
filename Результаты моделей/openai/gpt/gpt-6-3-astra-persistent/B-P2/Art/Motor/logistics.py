"""Brigant T-9 six-wheel logistics carrier and its fire-damaged counterpart."""
from forge import *
from fleet import disk,handle,round_light,antenna,OLIVE,OD,CAST,WEB,FOG,LAMP,STOP,TREAD,tie
from look import view
import sys
FULL=True
BURN=False
PAINT=paint('72745b',.64,.13,0,.92)
FRESH=paint('86886c',.67,.11,0,.93)
MOTOR=paint('8a896c',.66,.14,0,.95,'dust')
BODY=paint('868568',.65,.18,0,.97,'armor')
LOWER=paint('5e604b',.69,.13,0,.97)
RACK=paint('494f43',.64,.21,0,.91)
ALLOY=paint('777c74',.53,.39,0,.87)
FRAME=paint('353932',.74,.19,0,.94)
TARP=paint('91906c',.88,.01,0,1,'cargo')
CORD=paint('736c50',.86,.02,0,.91)
DUST=paint('998368',.79,.04,0,1,'dust')
GLAZE=paint('476070',.16,.52,.025,.17,'glass')
TINT=paint('28383f',.21,.48,.012,.16,'glass')
RUBBER=paint('262827',.79,.02,0,.94)
DEEP=paint('1d2224',.71,.14,0,.78)
TAG=WHITE*.93
DARKMET=paint('454a48',.49,.47,0,.81)
SEAT=paint('565945',.82,.02,0,.97,'sill')
HOT=paint('6c4834',.72,.23,0,.95,'dust')
CHAR=paint('393430',.81,.16,0,1,'dust')
RAW=paint('77665a',.67,.32,0,1,'dust')
SOOT=paint('222423',.84,.12,0,1)
AXLES=(-337,-194,328)

def bevel(x):return x if FULL else 0
def oxidized(m):
    # World-locked thermal discoloration gives a continuous falloff across fittings.
    prior=m.index
    def index(p,n,mat,uv,tone):
        x,y,z=m.mat.point(p)
        pattern=sin(x*.037+y*.021+z*.098)+.46*sin(x*.13-y*.083-z*.24)+.34*sin(x*.37+z*.49)
        broader=sin(.009*x-.024*y-.019*z)+.61*sin(.021*x-.037*z)
        heat=sat(.19+broader*.28+pattern*.228+.00075*kappa(x,z))
        ash=sat(.1+.22*pattern+.15*cos(z*.047-x*.073)+.07*broader)
        if mat in (BLACK,DEEP,RUBBER,SOOT):heat*=.22;ash*=.23
        col=mix(V(32,34,35),V(109,55,33),heat)
        col=mix(col,V(87,86,83),ash)
        if mat in (STEEL,DARKMET,TITANIUM,BRIGHT):col=mix(col,V(97,91,79),.37)
        tex=mat.tex if mat.tex in ('armor','perforate','vent','dust','skin','sill','tire','ramp') else 'armor'
        mat=Mat(col,.64+.15*ash,.23+.19*(1-heat),0,.99,tex)
        return prior(p,n,mat,uv,tone)
    def kappa(x,z):
        return 81*cos(x*.011+.44)-.31*z
    m.index=index
TITANIUM=paint('8c8a83',.46,.65,0,.72)
def hub(full):
    n=18 if full else 10
    lathe(O,Y,[(-21,31,SOOT),(-19,35,HOT),(-15,33,HOT),(-9,27),(.9,26),
               (12,31,HOT),(18,35),(21,34,CHAR),(21,29),(15,26)],HOT,n,False)
    disk((0,13,0),Y,27,SOOT,n)
    cylinder((0,-15,0),(0,17,0),23,CHAR,n)
    cylinder((0,16.9,0),(0,23,0),14,RAW,12)
    if full:
        for j in range(10):
            p=V(cosd(j*36),0,sind(j*36))
            disk(p*20+Y*17.25,Y,3.8,SOOT,7)
            bolt(p*10+Y*22.9,Y,1.67,STEEL,6)
            if j%2==0:
                bar(p*13+Y*17,p*24+Y*16,6.1,3.1,HOT,up=Y)
        # Warped bead, short remnants of reinforcing wire.
        torus((0,18,0),Y,34.4,1.87,CHAR,19,5)
        for t in (0,87,135,278):
            pts=[]
            for j in range(5):
                p=V(cosd(t+9*j),0,sind(t+9*j))*(34+j*1.53)
                pts.append(p+Y*(15+j*.76))
            pipe(pts,.77,SOOT,4)
        for t in (0,103,166):
            with frame(O,Y,t):
                for i in range(3):
                    with frame(O,Y,11*i):
                        box((0,3,35.9),(9,17,4.4),SOOT)
def field_tire():
    # A lighter wheel than the drivable 8x8, baked into the stationary truck.
    tire=paint('403e39',.78,.01,0,.98)
    n=21
    lathe(O,Y,[(-21,32),(-21,45),(-15,59,TREAD*.76),(15,59),(21,48),(22,32)],tire,n,False)
    disk((0,22.17,0),Y,50,paint('4d4942',.72,.02,0,.97,'tire'),n,ref=-X)
    cylinder((0,-20,0),(0,21,0),32,RACK,12)
    lathe(O,Y,[(21,34,OD),(23,34,OLIVE),(24,31,OD),(24,26,CAST),(23,23)],RACK,17)
    cylinder((0,22,0),(0,27,0),15,OD,12)
    cylinder((0,27,0),(0,28,0),8,CAST,9)
    for i in range(8):
        v=V(cosd(i*45),0,sind(i*45))
        disk(v*24+Y*24.2,Y,3.8,FRAME,6)
        bolt(v*11+Y*27,Y,1.8,STEEL,5)
    for i in range(21):
        for s in S:
            with frame(O,Y,(i+.22*s)*360/21):
                with frame((0,s*8.6,59.35),Z,s*23):
                    box(O,(10,21,7.3),TREAD*rnd(.85,1.06),omit=(-3,-2*s))
                with frame((-3.9,17.4*s,55.95),X,-s*37):
                    box(O,(10,11,5.7),TREAD*.91,omit=(-3,-2*s))
def stencil():
    # Stencilled T-9 division code. Local face is +Y.
    ink=paint('d3d0b4',.66,.08,0,.94,'dust')
    panel(O,X*81,Z*44,LOWER,Y)
    for x,z,w,h in [(-23,14,18,6),(-23,5,6,14),(-23,-10,6,15),(-4,-2,10,5),
                    (18,14,16,6),(27,8,6,13),(27,-10,6,15),(9,8,6,13),(18,-1,16,5),(18,-15,16,5)]:
        panel(V(x,.24,z),X*w,Z*h,ink,Y)
    for x in (-37,37):
        for z in (-19,19):disk(V(x,.3,z),Y,1.25,CAST,6)
def running():
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            for x in AXLES:
                loc=(x,104,61)
                if BURN:
                    with frame(loc,Y,(x*.153)%39):hub(FULL)
                else:
                    # Slight deflection on the loaded tire wall.
                    with frame(loc,axes=(X*.977,Y*.954,Z*.969)):
                        if FULL:field_tire()
                        else:
                            lathe(O,Y,[(-22,43),(-21,53),(-15,62,TREAD),(15,62),(22,49),(22,32)],RUBBER,13,False)
                            cylinder((0,18,0),(0,24,0),32,OD,10)
                            cylinder((0,22,0),(0,28,0),14,CAST,8)
                            disk((0,28.3,0),Y,8,DARK,8)
            box((-1,51,101),(892,18,42),FRAME,bevel(2.3))
            if FULL:
                for z in (81,120):box((-4,51,z),(891,26,6),DARKMET,.95)
                for x in (-435,-378,-311,-228,-151,-79,38,127,263,348,416):
                    box((x,53,102),(12,23,46),RACK)
                    bolt((x,64,103),Y,2.1,STEEL,6)
                for x in AXLES:
                    # Leaf packs and shock mounts inside each arch.
                    for k in range(3):
                        z=61+k*4.
                        bar((x-57+k*7,62,z+15),(x,62,z),11,3.4,DARKMET)
                        bar((x+57-k*7,62,z+15),(x,62,z),11,3.4,DARKMET)
                    cylinder((x+12,67,61),(x-22,63,122),5.4,DARKMET,7)
                    cylinder((x-3,65,84),(x-22,63,122),7.2,RACK,8)
                    box((x,60,67),(29,21,18),FRAME,2)
                    for dx in S:bar((x+13*dx,70,53),(x+13*dx,70,84),4,4,STEEL)
            # Field fenders and mud flaps.
            for lo,hi in ((-404,-129),(255,401)):
                pts=[V(lo,103,67),V(lo,103,92),V(lo+22,103,132),V(hi-23,103,132),V(hi,103,94),V(hi,103,61)]
                if BURN and lo>0 and s==1:
                    pts[0]+=V(-19,5,-18);pts[1]+=V(-11,9,0);pts[-1]+=V(13,0,-12)
                for j,(a,b) in enumerate(zip(pts,pts[1:])):
                    bar(a,b,7,56,LOWER,bevel(1.1),up=Y)
                    if FULL:bar(a+Y*28,b+Y*28,9,5,RACK,.76,up=Y)
                if not BURN:
                    box((lo-2,105,47),(5,47,45),RUBBER,bevel(1.1))
                    if FULL:
                        for k in (-16,-7,7,16):box((lo-5,105+k,48),(1.6,3,43),TREAD*.66,omit=(1,))
                        box((lo-5,105,69),(5,53,7),RACK)
                if FULL and lo<0:
                    box((-265,103,114),(11,58,37),RACK)
                    for dx in (-183,-39,23,168):
                        x=-258+dx*.74
                        box((x,131.7,128),(14,5,12),DARKMET)
                        bolt((x,135,128),Y,2,STEEL,5)
    for x in AXLES:
        cylinder((x,-101,61),(x,101,61),11,FRAME,8)
        if FULL:
            sphere((x,0,61),(22,25,24),RACK,12,6)
            cylinder((x,-29,61),(x,29,61),17,FRAME,9)
            for s in S:
                cylinder((x,s*62,61),(x,s*89,61),17,DARKMET,8)
    cylinder((-367,0,60),(348,0,60),6.2,FRAME,8)
    box((160,0,89),(242,101,65),FRAME,bevel(9))
    for x in (-421,-280,-123,49,185,334,426):
        box((x,0,112),(18,119,21),FRAME,bevel(1.1))
    if FULL:
        cylinder((-126,0,60),(58,0,73),10,CAST,10)
        box((174,0,73),(106,99,36),DARKMET,7)
        for k in range(4):box((139+22*k,0,56),(9,93,7),FRAME)
        pipe([(265,-55,74),(217,-61,64),(84,-59,57),(-44,-62,61),(-99,-85,74),(-123,-89,76)],5.4,STEEL,7)
def cabinets():
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            if s==1:
                # Armoured tank and recessed straps.
                box((-10,90,88),(198,62,81),RACK,bevel(13))
                if FULL:
                    for x in (-75,56):
                        box((x,91,88),(9,65,84),ALLOY,2.8)
                        box((x,123,69),(13,6,17),LOWER,1.)
                    cylinder((47,105,121),(47,107,137),12,DARKMET,10)
                    cylinder((47,108,134),(47,108,141),14.7,STEEL,11)
                    if not BURN:
                        label((-13,121.3,91),X*54,Z*20,'code',WHITE*.88)
                        label((72,122.4,95),X*21,Z*27,'warningplate',WHITE*.81)
            else:
                for x in (-60,37):
                    box((x,89,87),(94,66,79),LOWER,bevel(5))
                    panel((x,122.3,88),X*86,Z*71,BODY,Y)
                    if FULL:
                        box((x,127,105),(34,5,12),RACK,1)
                        handle((x-11,130,103),(x+11,130,103),Y,6.1,1.8,DARKMET,5)
                        for t in S:box((x+t*27,124,56),(19,5,9),ALLOY)
                        if not BURN:label((x,122.8,80),X*39,Z*19,'tag',TAG)
            for x in (-103,-16,82):
                bar((x,57,99),(x,90,45),8,7,FRAME)
                bar((x,92,45),(x,127,45),8,8,FRAME)
            box((-8,128,45),(208,8,9),DARKMET)
            # Double boarding step beneath cab door.
            for j in range(3):
                x=187+j*12
                z=49+29*j
                if BURN and s>0:z+=-8+j*4
                box((x,106,z),(87,55,7),RACK,bevel(1.3))
                panel((x,106,z+3.7),X*81,Y*48,ALLOY.uv('ramp'),Z)
                box((x,133,z),(87,4,6),DARKMET)
            if FULL:
                for t in S:
                    bar((187+t*38,100,43),(221+t*38,100,139),8,7,FRAME)
                    bar((187+t*38,126,43),(221+t*38,126,139),6,6,RACK)
                    bolt((187+t*38,129,46),Y,2.1,STEEL,6)
                box((167,95,124),(23,52,36),LOWER,3)
                if not BURN:
                    disk((167,121.6,126),Y,7,FOG,9)
                    label((36,132.5,46),X*64,Z*8,'beam',TAG)
    # Vertical stack behind cab, with perforated heat shield.
    pipe([(277,-52,92),(209,-60,92),(157,-79,132),(156,-80,208)],9,BURNT if BURN else DARKMET,8)
    cylinder((157,-80,164),(157,-80,298),17,DARKMET,11)
    cylinder((157,-80,201),(157,-80,293),19.7,ALLOY.uv('perforate'),13,cap=False)
    top=V(116,-83,331) if BURN else V(130,-81,347)
    pipe([(157,-80,264),(157,-80,310),top],9.2,STEEL*.7,10)
    disk(top+V(-.22,0,.27),(top-V(157,-80,310)).unit(),7.4,DEEP,10)
    if FULL:
        for z in (203,258,292):
            cylinder((157,-80,z),(157,-80,z+6),21,RACK,10,cap=False)
            bar((157,-76,z+3),(200,-76,z+3),11,7,FRAME)
        for z in (155,188,213):
            box((166,34,z),(23,82,21),RACK,3)
        if not BURN:
            cylinder((163,40,253),(163,40,284),24,RACK,10)
            cylinder((163,40,283),(163,40,296),28,LOWER,11)
BURNT=paint('55493d',.59,.48,0,.89)
def front():
    # Cab-over front, bumper step and inset grille in heavy gauge trim.
    box((327,0,174),(277,245,80),MOTOR,bevel(8))
    box((427,0,123),(58,211,69),LOWER,bevel(5))
    box((450,0,154),(37,236,107),PAINT,bevel(5))
    box((456,0,68),(45,265,38),RACK,bevel(4))
    box((469,0,145),(7,141,104),FRAME,bevel(2))
    panel((472.63,0,148),-Y*133,Z*94,DEEP.uv('perforate'),X)
    for z in (108,124,140,156,172,188):
        if BURN and z in (124,172):
            bar((475,-65,z),(481,14,z-7),5.3,6,LOWER)
            if z==124:bar((475,65,z),(484,29,z+5),5.3,6,LOWER)
        else:box((474,0,z),(6,139,6.6),RACK,bevel(.86))
    if FULL:
        for y in (-64,-32,0,32,64):
            box((474,y,152),(4,5,97),DARKMET)
        if not BURN:
            box((479,0,174),(5,33,17),RACK,1.5)
            label((481.6,0,174),-Y*31,Z*14,'code',TAG)
        box((469,0,85),(11,218,8),DARKMET,1)
        # Reinforcement gussets around a closed winch cover.
        box((479,0,65),(14,81,35),FRAME,3)
        box((486,0,66),(8,73,28),ALLOY,1.4)
        box((490,0,66),(2,49,13),DEEP)
        for s in S:
            cylinder((489,30*s,56),(489,30*s,76),4,STEEL,8)
            cylinder((489,-25,66+9*s),(489,25,66+9*s),3.7,STEEL,7)
        if not BURN:label((479.1,84,66),-Y*69,Z*19,'license',TAG)
        for y in (-93,-71,-49,48,116):
            bolt((479.4,y,78),X,2.1,STEEL,6)
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            box((468,97,145),(13,51,76),RACK,bevel(3))
            panel((475,97,145),-Y*44,Z*68,DEEP.uv('armor'),X)
            if FULL:
                for y,z,r,m in ((96,153,15,LAMP),(87,123,7.8,FOG),(106,123,7.8,LAMP)):
                    if BURN:
                        cylinder((473,y,z),(478,y,z),r,DARKMET,10)
                        disk((478.5,y,z),X,r*.83,SOOT,11)
                        if s<0 or y<101:
                            for i in range(3):
                                a=V(479,y,z)+V(0,cosd(120*i),sind(120*i))*r*.79
                                bar(a,mix(a,V(481,y,z),.42),1.2,1.3,STEEL)
                    else:round_light((477,y,z),X,r,m,FRAME,12)
                for y in (78,113):
                    bar((480,y,107),(480,y,177),2.6,2.6,ALLOY)
                for z in (111,137,161,176):
                    bar((481,73,z),(481,120,z),2.4,2.6,ALLOY)
                box((469,95,193),(8,52,22),BODY,1.6)
                if not BURN:round_light((474,100,192),X,6.1,FOG,RACK,9)
                bar((417,123,111),(446,123,131),14,8,LOWER)
                box((451,119,125),(21,8,53),LOWER,1.4)
                for z in (102,126,149):bolt((451,124,z),Y,2.1,STEEL,6)
                if not BURN:
                    disk((455,125.3,152),Y,6.7,FOG,10)
                    label((478.9,122,66),-Y*16,Z*19,'beam',WHITE*.76)
            else:
                disk((476,96,152),X,15,LAMP,8)
                panel((476,96,120),-Y*33,Z*9,FOG,X)
            # Anti-brush tubing.
            upper=V(471,119,204)
            if BURN and s>0:upper=V(494,131,194)
            pipe([(474,119,65),(483,119,96),(484,119,175),upper,(474,109,209),(474,67,209)],3.3,DARKMET,7 if FULL else 4)
            bar((477,68,73),(478,68,208),7,8,FRAME,bevel(1.18))
            if FULL:
                p=V(481,54,64)
                box(p,(13,16,24),CAST,2)
                tie(p+X*11,Y,RED*.75,7.5,2.5)
                cylinder((481,41,64),(481,67,64),4.1,STEEL,8)
                handle((449,129,56),(465,129,56),Y,9,2.5,STEEL,6)
    if FULL:
        if BURN:
            bar((476,-64,208),(487,-7,188),8,9,RACK)
            bar((484,65,208),(488,22,196),8,9,RACK)
        else:
            box((477,0,208),(8,143,9),RACK,1.3)
            label((481.4,0,208),-Y*99,Z*8,'stripe',TAG)

def cabinterior():
    # The burned-out cab is hollow above the belt line.
    box((198,0,254),(21,237,90),LOWER,bevel(3))
    box((421,0,222),(62,222,22),RACK,bevel(5))
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            box((265,64,237),(26,68,67),SEAT,bevel(7))
            box((270,64,273),(20,38,19),RUBBER,bevel(4))
            if FULL:
                for t in S:
                    bar((248,64+t*28,212),(265,64+t*28,261),5,7,ALLOY)
                box((419,62,235),(51,84,11),DEEP,3)
                for k in range(3):
                    disk((389,41+21*k,225),-X,8.7,SOOT,9)
                    disk((388.3,41+21*k,225),-X,6.2,CHAR,9)
                bar((335,118,293),(357,118,235),3,3,ALLOY)
    if FULL:
        wheel=V(367,-62,247);axis=V(-.61,0,.79).unit()
        cylinder((397,-62,217),wheel,6,RACK,8)
        torus(wheel,axis,24.7,2.4,SOOT,17,5)
        for u in rings(axis,3):bar(wheel,wheel+u*24,3.8,4,ALLOY)
        cylinder(wheel-axis*6,wheel+axis*4,7,RACK,8)
        pipe([(315,10,212),(307,11,245),(328,11,258)],2,DARKMET,6)
        for k in S:
            pipe([(426,k*93,227),(419,k*89,246),(389,k*94,235),(387,k*94,226)],1.8,DARK,5)
def cab_roof():
    # Gutter, roof hatch, filtered intake and low-profile radio rack.
    if not BURN:
        box((314,0,304),(256,256,17),PAINT,bevel(4))
        for s in S:
            box((315,127*s,302),(252,9,10),RACK,bevel(1.7))
            box((312,115*s,315),(218,8,7),LOWER,bevel(1))
        cylinder((313,-49,312),(313,-49,328),48,RACK,14)
        cylinder((313,-49,324),(313,-49,334),51,FRESH,14)
        box((295,65,326),(142,76,27),RACK,bevel(4))
        if FULL:
            disk((313,-49,334.3),Z,43,BODY,16)
            handle((291,-49,335),(338,-49,335),Z,7,2.3,ALLOY,6)
            for x in (267,358):box((x,-50,331),(14,43,9),LOWER,1.3)
            label((295,65,340.1),X*124,Y*59,'vent',WHITE*.81,n=Z)
            for t in S:
                box((295,65+t*35,331),(143,5,21),PAINT,.92)
                for x in (245,289,336):bolt((x,65+t*35,342),Z,2,STEEL,6)
            for x in (210,410):
                pipe([(x,-117,311),(x,-114,327),(x,-106,331),(x,106,331),(x,114,327),(x,117,311)],3.3,DARKMET,7)
            antenna((193,100,310),126,-18,DARKMET)
            for s in S:
                for x in (227,322,394):
                    box((x,125*s,312),(19,12,11),RACK,1.2)
                    disk((x,131.2*s,312),Y*s,4.7,FOG,8)
            box((427,0,318),(24,225,11),RACK,1.6)
            panel((440,0,318),-Y*215,Z*9,DEEP.uv('perforate'),X)
            for y in (-97,-56,-12,12,56,97):
                box((440,y,318),(6,26,10),RUBBER)
                panel((443.3,y,318),-Y*21,Z*7,LAMP,X)
    else:
        # Split, buckled roof skin, framing and exposed bows. No intact glass.
        for s in S:
            bar((191,123*s,299),(437,125*s,298),11,9,LOWER)
            bar((193,122*s,296),(192,0,310),10,10,RACK)
            bar((304,121*s,298),(319,12*s,287),7,8,RACK)
            a=V(193,s*123,302);b=V(242,s*124,301)
            c=V(276,s*41,292);d=V(235,s*5,304)
            quad(a,b,c,d,CHAR,Z)
            quad(a,b,c,d,SOOT,-Z)
            if s==1:
                with frame((248,0,302),Y,7):box((0,0,0),(51,236,8),CHAR,bevel(2))
            if FULL:
                for k in range(8):
                    x=264+k*22
                    a=V(x,119*s,302);b=V(x+22,119*s,302)
                    c=V(x+10+sin(x)*13,s*(87-22*cos(.4*k)),289+sin(k*2)*16)
                    n=(b-a).cross(c-a).unit()
                    face([a,b,c],HOT,n)
                    face([a,b,c],CHAR,-n)
                pipe([(403,119*s,304),(371,81*s,293),(345,67*s,271),(336,49*s,281)],2.1,SOOT,5)
        if FULL:
            cylinder((223,101,303),(181,110,374),1.5,SOOT,6,r2=.96)
            box((412,0,307),(21,74,16),SOOT,2)
            for k in range(5):box((416,-25+k*12,307),(26,4,11),CHAR)
def windscreen():
    with frame((464,0,210),Y,-18):
        for z in (4,91):
            box((0,0,z),(18,244,11),LOWER,bevel(2))
        box((0,0,46),(14,14,92),RACK,bevel(2))
        for s in S:
            with frame(axes=(X,Y*s,Z)):
                box((0,116,46),(18,15,96),PAINT,bevel(2))
                if not BURN:
                    box((1,58,47),(6,109,84),DEEP,bevel(1.2))
                    panel((4.3,58,47),-Y*99,Z*71,GLAZE*rnd(.91,1.07),X,tone=[.71,.71,1.,1.])
                    if FULL:
                        for z in (10,84):
                            box((6,58,z),(6,105,6.5),RUBBER,1)
                        for y in (8,108):
                            box((6,y,47),(6,6,78),RUBBER,1)
                        box((9,58,88),(16,114,6),LOWER,1.4)
                        for p in (13,28,83,104):
                            for z in (4,90):bolt((9,p,z),X,1.61,STEEL,5)
                        cylinder((7,28,9),(16,28,9),5,DARKMET,8)
                        bar((16,28,9),(15,71,35),2.6,2.7,DARKMET)
                        bar((17,39,19),(17,104,51),3.7,3.8,RUBBER)
                        bar((12,45,21),(12,99,47),3.3,1.8,DARKMET)
                elif FULL:
                    bar((11,28,8),(18,76,27),3.1,2.2,CHAR)
                    for k in range(8):
                        y=9+11*k
                        a=V(4,y,9);b=a+Y*12;c=a+V(-2,rnd(4,17),rnd(6,23))
                        face([a,b,c],SOOT,X)
                        face([a,b,c],CHAR,-X)
                    for z in (24,51,78):bolt((10,116,z),X,1.95,STEEL,5)
def cabside(s):
    # Local +Y is the outside.
    box((199,116,256),(24,16,96),PAINT,bevel(2.5))
    box((241,120,255),(59,12,87),LOWER,bevel(2))
    bar((434,120,295),(464,120,211),11,13,PAINT,bevel(1.4))
    box((351,121,212),(195,12,13),RACK,bevel(1.6))
    if not BURN:
        box((337,124,179),(213,8,77),RACK,bevel(3.1))
        box((336,128,180),(207,9,73),MOTOR,bevel(4))
        corners=[V(258,124,215),V(455,124,215),V(430,124,297),V(258,124,297)]
        face(corners,RUBBER,Y)
        pts=[V(270,124.5,226),V(442,124.5,226),V(423,124.5,288),V(270,124.5,288)]
        face(pts,TINT*1.14,Y,UV,[.78,.78,1.,1.])
        for a,b in run(pts):
            bar(a+Y*1.8,b+Y*1.8,5.5,6.3,LOWER,bevel(1.1),up=Y)
        box((287,126,256),(6,6,63),RACK)
        if FULL:
            panel((241,127,254),X*43,Z*66,BODY,Y)
            label((240,127.6,254),X*37,Z*38,'chevron',TAG)
            with frame((337,133,181),axes=(X*s,Y,Z)):stencil()
            handle((260,132,203),(287,132,203),Y,7.2,1.9,ALLOY,6)
            bolt((259,133,193),Y,2.1,STEEL,6)
            for z in (157,199):
                box((441,131,z),(21,10,9),RACK,1.1)
                cylinder((445,137,z-6),(445,137,z+6),3.3,DARKMET,7)
            bar((275,132,149),(415,132,149),4.4,4.7,LOWER)
            box((409,133,178),(41,5,29),PAINT,.77)
            label((409,136,178),X*37,Z*23,'tag',TAG*.8)
            handle((218,124,164),(218,124,252),Y,12,2.6,STEEL,7)
            for z in (188,222):box((218,129,z),(11,6,5),RACK)
            # Fold-out dual mirrors.
            pipe([(442,123,220),(447,139,220),(447,165,237),(440,170,274),(421,159,285),(406,122,285)],3.1,ALLOY,6)
            with frame((423,162,251),Z,23):
                box(O,(15,27,48),RACK,4)
                panel((-7.8,0,5),Y*21,Z*28,GLAZE,-X)
                panel((-7.8,0,-15),Y*21,Z*9,TINT,-X)
                box((8,0,0),(5,8,43),LOWER,1)
            bar((445,125,232),(424,159,251),4,5,ALLOY)
            box((303,125,300),(137,14,6),RACK,.8)
        else:
            bar((440,118,223),(428,161,271),4,5,ALLOY)
            box((423,162,251),(12,27,48),RACK)
    else:
        bar((255,126,215),(257,126,295),8,8,CHAR)
        if FULL:
            for z in (165,206):bolt((445,123,z),Y,3,DARKMET,6)
            if s==1:
                # A partially blown-out door hangs off one hinge.
                with frame((436,125,208),Z,-9):
                    with frame(O,Y,-10):
                        box((-85,0,-29),(173,11,69),HOT,4)
                        panel((-86,6,-29),X*163,Z*57,RAW.uv('armor'),Y)
                        handle((-147,6,-14),(-120,6,-14),Y,7,2,SOOT,5)
                        bar((-173,0,-4),(-161,5,56),6,9,CHAR)
                        bar((-161,5,56),(-103,8,47),8,8,HOT)
                        bar((-2,0,-5),(-15,0,49),8,9,CHAR)
                        pipe([(-122,-2,-51),(-135,11,-77),(-128,13,-95),(-139,17,-92)],2,SOOT,6)
                pipe([(426,122,232),(459,137,224),(447,147,198),(433,142,169)],3,CHAR,6)
            else:
                box((346,123,176),(185,7,61),HOT,4.2)
                panel((346,127,176),X*171,Z*54,CHAR.uv('armor'),Y)
                for x in (272,421):
                    for z in (158,193):bolt((x,128,z),Y,2.1,STEEL,5)
                for z in (159,168,177):bar((316,129,z),(397,129,z),3,3,CHAR)
                handle((274,128,196),(304,128,196),Y,7,1.8,ALLOY)
                bar((226,126,158),(224,139,232),5,8,ALLOY)
                box((428,124,256),(11,13,57),RACK,2)
                for z in (233,262):
                    pipe([(437,121,z),(417,133,z+10),(416,144,z-12),(382,141,z-13)],1.66,CHAR,5)
def cabin():
    if BURN:cabinterior()
    else:
        box((209,0,251),(44,233,86),LOWER,bevel(4))
        box((325,0,249),(198,231,77),DEEP)
    windscreen();cab_roof()
    for s in S:
        with frame(axes=(X,Y*s,Z)):cabside(s)

def bed():
    box((-165,0,143),(600,258,23),LOWER,bevel(3))
    box((128,0,190),(15,249,85),PAINT,bevel(3))
    box((-459,0,182),(13,250,77),MOTOR,bevel(2))
    box((-453,0,105),(19,244,28),FRAME,bevel(3))
    # Tailgate reinforcements, steps, latch boxes and convoy lights.
    for y in (-107,-41,41,107):
        box((-469,y,184),(8,12,72),RACK,bevel(1.6))
        if FULL:
            cylinder((-469,y-12,149),(-469,y+12,149),5,ALLOY,7)
            for z in (169,204):bolt((-474,y,z),-X,2.1,STEEL,6)
    if FULL:
        for i in range(10):
            y=(i-4.5)*24
            box((-166,y,155.7),(572,23.5,4),BODY*rnd(.81,1.04),.56)
        for z in (174,203):
            bar((-465,-122,z),(-465,122,z),4,5,LOWER)
        handle((-465,-32,185),(-465,32,185),-X,14,2.3,STEEL,7)
        box((-459,0,77),(24,17,31),RACK,2)
        torus((-475,0,72),Z,9,3,ALLOY,12,5)
        if not BURN:
            label((-466.1,66,189),Y*36,Z*37,'chevron',TAG)
            label((-466.1,-73,188),Y*48,Z*26,'tag',TAG*.91)
            label((-463.1,0,104),Y*73,Z*18,'license',TAG)
            for s in S:label((-466.1,74*s,159),Y*51,Z*10,'beam',TAG)
        else:
            for i in range(7):
                box((rnd(-413,49),rnd(-83,83),160),(rnd(22,79),rnd(13,88),rnd(4,17)),CHAR,1.1)
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            p=V(-468,89,105)
            box(p,(13,59,25),RACK,bevel(2))
            if FULL:
                for y,c in ((-16,LAMP),(0,STOP),(16,FOG)):
                    round_light(p+V(-6,y,0),-X,6.6,c,RUBBER,9)
                for z in (-8,8):bar(p+V(-11,-27,z),p+V(-11,27,z),2,2,ALLOY)
                box((-437,89,83),(15,53,9),LOWER,1.4)
                bar((-437,108,66),(-437,108,111),8,7,FRAME)
            else:panel(p-X*7,Y*47,Z*12,STOP,-X)
            for j in range(3):
                x=-365+200*j
                with frame((x,125,189)):
                    if BURN and s<0 and j==1:
                        # Gap exposes warped interior of the bed.
                        box((0,0,-12),(195,9,48),CHAR,bevel(2))
                        for k in range(5):
                            a=-93+k*39
                            b=V(a+18,7,9+rnd(2,29))
                            face([V(a,4,8),V(a+37,4,8),b],HOT,Y)
                            face([V(a,-4,8),V(a+37,-4,8),b],CHAR,-Y)
                    else:
                        box((0,0,0),(196,11,77),MOTOR*rnd(.92,1.06),bevel(1.45))
                        if FULL:
                            for z in (-23,0,23):
                                box((0,6,z),(178,5,9),LOWER,1.3)
                            for dx in S:
                                box((61*dx,7,0),(8,5,64),PAINT,1.4)
                                for z in (-27,27):bolt((61*dx,10,z),Y,1.72,STEEL,5)
                                box((36*dx,9,-29),(13,6,9),RACK,1)
                                cylinder((36*dx-9,11,-36),(36*dx+9,11,-36),3.7,ALLOY,7)
                            if not BURN:
                                if j==1:label((0,10.2,0),X*85,Z*19,'code',TAG)
                                if j!=1:label((0,10.3,0),X*49,Z*24,'tag',TAG*.84)
            for x in (-461,-265,-65,132):
                box((x,132,185),(12,13,91),RACK,bevel(2))
                if FULL:
                    for z in (151,214):bolt((x,139,z),Y,2.2,STEEL,6)
                    box((x,137,231),(21,11,9),LOWER,1.1)
                    if not BURN:
                        disk((x,140,151),Y,4.7,FOG,8)
            box((-162,133,141),(592,13,17),LOWER,bevel(2))
            if FULL:
                for x in (-428,-290,-136,-28,98):
                    bar((x,68,99),(x,121,139),11.1,9,RACK)
                    box((x,124,134),(27,12,12),DARKMET)
                for x in (-411,-235,-123,91):
                    box((x,141,140),(22,4,9),DARKMET)
                    panel((x,143.5,140),X*17,Z*6,STOP if x< -121 else FOG,Y)
                if not BURN:
                    # Runs of shocks and tie rails along the bed.
                    pipe([(-452,136,135),(-443,147,127),(-436,148,121),(-290,148,121),(-283,144,131)],2.2,RACK,6)
                    bar((-272,144,123),(111,144,123),5,4.5,RACK)
                    for x in (-250,-128,-25,92):
                        bar((x,139,145),(x,145,123),5.2,4.7,RACK)
def canvas():
    # The sides sag between individual bows. Short-wave creases radiate from ties.
    profile=[(-124,208),(-128,227),(-126,272),(-127,302),(-124,316),(-117,329),
             (-101,338),(-78,343),(-42,346),(0,347),(42,346),(78,343),(101,338),
             (117,329),(124,316),(127,302),(126,272),(128,227),(124,208)]
    if not FULL:profile=[profile[i]for i in (0,3,5,7,9,11,13,15,18)]
    bows=7;steps=6 if FULL else 1
    rows=[]
    for i in range(bows*steps+1):
        frac=i/(bows*steps);x=-455+582*frac
        envelope=sin(pi*(i%steps)/steps)
        pts=[]
        for j,(y,z) in enumerate(profile):
            fold=sin(i*2.7+j*.94)*1.48+sin(j*3.1-i*.71)*1.1
            q=-6.1*envelope+fold
            yy=y+q*sat((abs(y)-64)/64)*(1 if y>0 else -1)
            zz=z+q*sat((z-291)/47)
            zz+=2.9*envelope*sat((245-z)/37)
            pts.append(V(x,yy,zz))
        rows.append(pts)
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        for j in range(len(profile)-1):
            p,q,r,t=a[j],b[j],b[j+1],a[j+1]
            n=(q-p).cross(t-p).unit()
            toward=(p+q+r+t)*.25 - V(p.x,0,253)
            if n.dot(toward)<0:n=-n
            col=TARP*(.965+.033*sin(.45*i+1.4*j))
            u=(i%steps)/steps;v=u+1/steps
            h=j/(len(profile)-1);k=(j+1)/(len(profile)-1)
            uv=((u,1-h),(v,1-h),(v,1-k),(u,1-k))
            quad(p,q,r,t,col,n,uv,tone=[.86,.89,1.,1.] if j%3==0 else None)
            if FULL and i<8:quad(p,q,r,t,TARP*.55,-n,uv)
    face(rows[-1],TARP,X)
    if not FULL:
        face(rows[0],TARP,-X)
        return
    for i in range(bows+1):
        row=rows[i*steps]
        x=row[0].x
        pipe([p-Y*(p.y*.042)-Z*5 for p in row],3.7,RACK,7)
        for p,q in zip(row,row[1:]):
            n=V(0,p.y*.78,p.z-280).unit()
            offset=n*3.
            quad(p-X*3+offset,p+X*3+offset,q+X*3+offset,q-X*3+offset,WEB*.91,n)
        for s in S:
            with frame(axes=(X,Y*s,Z)):
                box((x,131,229),(7,5,33),WEB,1.1)
                box((x,135,212),(11,4,13),CAST,.71)
                handle((x-8,134,188),(x+8,134,188),Y,4.5,1.61,STEEL,5)
                bar((x,134,216),(x,139,189),5.5,2.4,CORD)
                if i<7:
                    pipe([(x,135,211),(x+12,138,196),(x+38,139,179),(x+62,138,193),(x+82,136,211)],1.74,CORD,5)
                    box((x+38,132,179),(11,11,9),DARKMET,1)
        if i not in (0,bows):
            for s in S:
                a=row[2 if s<0 else -3]
                b=row[3 if s<0 else -4]
                bar(a+Y*s*3,b+Y*s*3,3.8,5.1,CORD,up=Y)
    # Partially rolled rear flaps and bundles of general stores.
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            a=V(-457,43,216);b=V(-457,123,216);c=V(-458,123,311);d=V(-458,14,311)
            quad(a,b,c,d,TARP,-X)
            quad(a,b,c,d,TARP*.67,X)
            pipe([a,d],2.7,CORD,6)
            panel((-460,81,257),Y*48,Z*27,WHITE.uv('stripebox')*.87,-X)
            bar((-460,102,212),(-462,99,302),7,3,WEB,up=X)
            box((-461,92,217),(7,14,18),RACK,1.5)
            bar((-454,120,207),(-470,120,181),8,6,WEB)
    row=rows[0]
    face(row[3:-3],TARP,-X)
    cylinder((-459,-119,305),(-459,119,305),13,TARP,11)
    for y in (-104,-49,48,105):
        cylinder((-459,y-4,305),(-459,y+4,305),14.7,CORD,11,cap=False)
    for x,y,z,d,t in ((-354,32,211,(156,149,104),BODY),(-321,-78,212,(164,79,107),RACK),
                      (-334,36,278,(120,124,33),BODY),(-121,0,212,(201,220,102),FRAME)):
        box((x,y,z),d,t,5)
    label((-432.3,27,249),Y*45,Z*21,'stripebox',TAG*.85)
    for s in S:
        bar((-436,27+36*s,198),(-436,27+36*s,265),7,3.8,WEB,up=X)
def wreck():
    # Fire removes the fabric but leaves the frame, torn edges and scattered scrap.
    for k in range(8):
        x=-449+82.5*k
        shape=[V(x,-113,214),V(x+4,-116,301),V(x+5,-99,332),V(x+8,-21,344),V(x+12,93,331),V(x+3,115,288),V(x,115,213)]
        for j,q in enumerate(shape):
            t=sat((q.z-215)/90)
            sway=V(13*sin(x*.023+j*.35),10*cos(k*1.1-j*.4),-12+9*sin(j+k))
            if k in (3,4):sway+=V(-24,17,-53)
            shape[j]+=sway*t
        if k not in (1,5,6):
            pipe(shape,3.6,HOT,7 if FULL else 4)
        else:
            shape[2]+=V(32,29,-27)
            shape[4]+=V(-33,15,-51)
            pipe(shape[:3],3.8,HOT,7 if FULL else 4,caps=True)
            pipe(shape[4:],3.9,HOT,7 if FULL else 4,caps=True)
        if FULL:
            for s in S:
                box((x,116*s,213),(13,12,39),HOT,1.7)
                for z in (202,221):bolt((x,122*s,z),Y*s,2.4,STEEL,5)
            if k in (0,2,4,7):
                for i in (1,2,4):
                    p=shape[i];q=shape[i+1]
                    b=mix(p,q,rnd(.21,.91))+X*rnd(17,52)+V(0,rnd(-9,6),-rnd(12,39))
                    if k==7:b-=X*56
                    n=(q-p).cross(b-p).unit()
                    points=[p]
                    for j in range(1,7):
                        f=j/7
                        span=(.24+.56*sin(pi*f))*rnd(.54,1.08)
                        points.append(mix(mix(p,q,f),b,span)+V(0,rnd(-3,4),rnd(-5,5)))
                    points.append(q)
                    center=mix(p,q,.5)
                    for a,c in zip(points,points[1:]):
                        face([center,a,c],CHAR,n)
                        face([center,a,c],SOOT,-n)
    if not FULL:return
    pipe([(-454,-113,304),(-298,-88,294),(-174,-103,235),(-145,-96,252)],2.84,HOT,6)
    pipe([(124,97,301),(58,67,256),(-115,33,212),(-169,24,206)],2.5,CHAR,5)
    for i in range(33):
        x=rnd(-425,82)
        y=rnd(-93,93)
        with frame((x,y,164+rnd(0,8)),Z,rnd(-72,72)):
            box(O,(rnd(22,72),rnd(5,32),rnd(3,10)),CHAR,1.4)
            if i%6==0:
                bar((0,0,0),(49,20,47),7,6,SOOT)
                bar((49,20,47),(90,13,51),7,6,HOT)
    # Torn steel hatch and short charred lengths of wiring.
    with frame((-232,-61,175),Y,-11):
        box(O,(151,77,12),CHAR,2)
        panel((0,0,6.4),X*145,Y*69,RAW.uv('perforate'),Z)
    for s in S:
        for x in (-367,-98,45):
            pipe([(x,129*s,212),(x+12,151*s,183),(x+28,145*s,164),(x+46,146*s,178)],1.9,SOOT,5)
        for x in AXLES:
            for k in range(6):
                with frame((x+rnd(-61,55),(115+rnd(-28,28))*s,27.4),Z,rnd(-30,30)):
                    box(O,(rnd(8,21),rnd(5,19),rnd(2.6,6)),CHAR,1)
def make(detail=True,burned=False):
    global FULL,BURN
    FULL=detail;BURN=burned
    name='Truck'+('Burn' if burned else '')+('' if detail else 'Low')
    m=begin(name,325 if burned else 669)
    if burned:oxidized(m)
    with frame(Z*(-26 if burned else 0)):
        for f in (running,cabin,front,cabinets,bed,wreck if burned else canvas):
            k=len(m.i)//3
            f();print(f'{f.__name__:18}{len(m.i)//3-k:6d}')
    save(27 if detail else 16,37,.45)
def previews():
    for burnt in (False,True):
        name='TruckBurn' if burnt else 'Truck'
        root=name.lower()
        props=dict(size=(1230,731),fov=47,dir=(.71,.89,.77),samples=2)
        view(root,[name],(996,914,428),(64,0,166),**props)
        view(root+'low',[name+'Low'],(996,914,428),(64,0,166),**props)
        props['dir']=(-.51,-.89,.71)
        view(root+'tail',[name],(-951,-832,420),(-93,0,156),**props)
        props['dir']=(.6,-.93,.77)
        view(root+'cab',[name],(788,-347,151),(345,-14,172),**props)
        view(root+'side',[name],(121,-1054,161),(-9,0,162),fov=57,size=(1360,665),samples=2)
if __name__=='__main__':
    if 'look' not in sys.argv:
        for b in (False,True):
            for d in (False,True):make(d,b)
    if 'save' not in sys.argv:previews()
