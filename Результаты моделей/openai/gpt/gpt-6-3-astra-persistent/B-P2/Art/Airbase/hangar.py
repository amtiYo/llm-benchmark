"""Vega flight line maintenance bay. Each wall bay is independently removable."""
from shared import *
FULL=True
PORTAL=paint('536465',.65,.21,0,.92,'rolling')
GUNN=paint('374246',.56,.31,0,.93)
SEA=paint('315056',.64,.18,0,.98)
SKY=paint('a4b7b9',.47,.07,.29,.26,'towerglass')
GLASS=paint('a0b7be',.18,.43,.037,.13,'towerglass')
DOOR=paint('617477',.7,.19,0,.92,'zinc')
OLIVE=paint('8e8d6a',.74,.07,0,.93,'atarp')
CASE=paint('616650',.69,.13,0,.91)
TAPE=paint('aa9168',.82,.02,0,.99,'asleeve')
BAY=paint('78827f',.78,.09,0,1,'cement')
def b(x):return x if FULL else 0
def stripes(c,length,width,axis=X,n=Z):
    count=max(1,round(length/(width*3)))
    other=axis.cross(n).unit()
    for i in range(count):
        pos=V(c)+axis*length*((i+.5)/count-.5)
        panel(pos,axis*(length/count),other*width,WHITE.uv('alines')*.91,n)
def slab():
    box((0,0,-30),(2836,3640,60),STONE,omit=(3,))
    count=9 if FULL else 4
    for i in range(count):
        for j in range(count+2):
            w=2836/count;h=3640/(count+2)
            x=-1418+(i+.5)*w;y=-1820+(j+.5)*h
            tex='oil' if FULL and (i+3*j)%7==1 and abs(y)>410 else 'cement'
            base=SLAB if abs(y)<1070 else BAY
            if FULL and i%3==2:
                u,v=-Y*h,X*w
            else:
                u,v=X*w,Y*h
            panel((x,y,0),u,v,base.uv(tex)*rnd(.9,1.04),Z)
    # Tow lane and paired walking zones, with worn paint near the mouth.
    mark((-1140,0),(1411,0),15,YELLOW,z=.3)
    for s in S:
        mark((-1191,1175*s),(1410,1175*s),13,YELLOW,z=.46)
        mark((-1191,1175*s),(-1191,157*s),13,YELLOW,z=.47)
        mark((-1224,133*s),(1260,133*s),4.3,PAINT,z=.33)
        mark((-521,133*s),(-521,489*s),12,YELLOW,z=.48)
        mark((-1144,72*s),(-999,0),9,PAINT,z=.61)
        mark((-805,431*s),(-395,431*s),8,YELLOW,z=.49)
        mark((-233,908*s),(-233,1161*s),6.5,PAINT,z=.38)
        if FULL:
            for x in range(-887,1147,315):
                mark((x,1126*s),(x+110,1126*s),7.4,PAINT,z=.52)
            for x in ((-902,-348,326,911) if s==1 else ()):
                for k in (-1,0,1):
                    mark((x+k*24,-68),(x+k*24,68),10,PAINT,z=.56)
            # Drainage runs and recessed shutter rails.
            for x in range(-1087,1166,281):
                panel((x,1572*s,.24),X*277,Y*34,GRATE*.68,Z)
                for k in S:
                    box((x,1572*s+18*k,.25),(278,3.8,1.3),DULL,omit=(-3,))
        for u in (-1272,1272):
            mark((u,1274*s),(u,1630*s),7,YELLOW,z=.39)
    for x in (1327,1356,1385):
        panel((x,0,.57),X*8,Y*3602,WELD,Z)
        panel((x,0,.73),X*3,Y*3594,BRIGHT,Z)
    if FULL:
        for i in range(-4,5):
            panel((1260,i*278,.48),Y*269,X*28,GRATE*.71,Z)
        for k in S:
            stripes((1024,1447*k,.45),327,42,Y)
            stripes((-1255,217*k,.46),226,32,Y)
            for x in (-1148,-738,400,1117):
                for y in (385,808,1022):
                    p=V(x,y*k,.52)
                    disk(p,Z,11,TRIM,9)
                    disk(p+Z*.18,Z,7,DEEP,8)
                    bar(p+Y*6+Z*.34,p-Y*6+Z*.34,2,1.2,STEEL)
def footing(x0,x1,detail=True):
    # All wall routines have local +Y outside, with height in Z.
    x=(x0+x1)*.5;w=x1-x0
    box((x,0,80),(w,41,160),STONE,omit=(2,-2))
    n=max(1,round(w/332))if detail else 1
    for i in range(n):
        xx=x0+(i+.5)*w/n
        panel((xx,20.5,80),X*(w/n),Z*160,STONE,Y)
        panel((xx,-20.5,80),-X*(w/n),Z*160,STONE*.79,-Y)
    box((x,0,156),(w,48,13),TRIM)
    box((x,0,12),(w,47,24),FRAME)
    if detail:
        panel((x,20.9,88),X*w,Z*28,SEA.uv('stone'),Y)
        panel((x,-20.9,118),X*w,Z*18,HAZARD.uv('stone'),-Y)
def skin_wall(x0,x1,z0,z1,count=2,col=CLAD):
    x=.5*(x0+x1);w=x1-x0;z=.5*(z0+z1);h=z1-z0
    box((x,0,z),(w,25,h),DULL,omit=(-2,2))
    n=count if FULL else 1
    for j in range(n):
        xx=x0+w*(j+.5)/n
        panel((xx,12.5,z),X*(w/n),Z*h,col*rnd(.963,1.031),Y)
        panel((xx,-12.5,z),-X*(w/n),Z*h,INNER*rnd(.943,1.),-Y)
        if FULL:
            box((xx-w*.494/n,13.2,z),(5,5,h),DULL)
            box((xx-w*.494/n,-13.7,z),(6,5,h),FRAME)
def wall_column(x,h,inside=True):
    if not FULL:
        box((x,0,h*.5),(33,73,h),FRAME)
        return
    beam((x,-28,3),(x,-28,h),35,38,TRIM,6,up=Y)
    box((x,17,h*.5),(22,18,h),ASH,1.3)
    box((x,-22,35),(66,88,69),STONE,3.3)
    box((x,-25,71),(64,78,8),DULL,1.8)
    for side in S:
        for v in S:bolt((x+side*22,-25+v*25,75),Z,3,STEEL,6)
    for z in (286,658,h-146):
        box((x,-29,z),(46,50,24),DULL)
        for s in S:bolt((x+s*14,-55,z),-Y,3,STEEL,6)
    if inside:
        label((x,-48.3,164),-X*29,Z*174,'astripes',BANNER)
        label((x,26.6,167),X*19,Z*186,'astripes',BANNER)
def strip_windows(x0,x1,z0,z1,n=7):
    x=.5*(x0+x1);w=x1-x0;z=.5*(z0+z1);h=z1-z0
    for s in S:box((x,0,z+s*h*.49),(w,37,14),FRAME)
    if not FULL:
        panel((x,0,z),X*w,Z*h,TINT,Y)
        panel((x,0,z),-X*w,Z*h,SKY,-Y)
        return
    for j in range(n):
        xx=x0+w*(j+.5)/n
        panel((xx,0,z),X*(w/n),Z*h,GLASS*rnd(.73,1.18),Y)
        # One-sided upper lights leave a clear view of the daylight from inside.
        box((xx-w*.5/n,0,z),(9,31,h),TRIM)
        box((xx-w*.5/n,16,z),(6,5,h),DULL)
        if j%2==1:
            bar((xx-w*.45/n,-16,z-h*.45),(xx+w*.45/n,-16,z+h*.45),4.5,6,FRAME)
    box((x,0,z),(w,21,6),FRAME)
    box((x1,0,z),(11,32,h),TRIM)
    box((x,22,z1+5),(w,54,10),DULL)
    box((x,44,z1-2),(w,9,16),FRAME)
def cables(x0,x1,heights):
    for i,z in enumerate(heights):
        c=(DULL,REDLO,WELD)[i%3]
        cylinder((x0,-54,z),(x1,-54,z),4.6 if i==0 else 3.2,c,6,cap=False)
    for x in (x0+48,(x0+x1)*.5,x1-48):
        z=.5*(heights[0]+heights[-1])
        box((x,-42,z),(9,54,heights[-1]-heights[0]+13),TRIM)
def side(p,side,k):
    lo=-1380+920*k;hi=lo+920;x=lo+460
    p.begin('H'+('North'if side>0 else 'South')+'ABC'[k])
    with frame((x,1780*side,0),axes=(X,Y*side,Z)):
        footing(-460,460,FULL)
        skin_wall(-460,460,161,693,3)
        skin_wall(-460,460,865,1016,3,DOOR)
        strip_windows(-460,460,692,867,9)
        wall_column(-436,1018)
        if k==2:wall_column(436,1018)
        for z in (319,657,929):
            box((0,0,z),(920,39,11),TRIM)
        if FULL:
            # Alternate dark paint stripe, recessed power boxes and utility labels.
            panel((0,13.9,250),X*916,Z*156,SEA.uv('zinc'),Y)
            box((0,17,332),(919,13,16),ORANGE)
            box((0,25,337),(919,4,4),ACCENT)
            for dx in (-291,8,312):
                box((dx,22,418),(12,23,522),DULL)
                box((dx,-21,418),(13,26,522),FRAME)
                for z in (178,334,640):bolt((dx,34,z),Y,2.4,STEEL,6)
            # Rainwater leader and foot shoe.
            pipe([(-391,53,1027),(-391,49,973),(-391,37,951),(-391,37,48),(-391,52,21),(-391,77,13)],10.7,ASH,9)
            for z in (66,323,624,951):
                cylinder((-391,37,z),(-391,37,z+13),12.8,TRIM,10,cap=False)
                box((-391,21,z+6),(16,25,18),FRAME)
            cables(-460,460,(433,458,477))
            # Interior cross bracing terminates at the portal columns.
            a=V(-415,-36,177);c=V(418,-36,657)
            d=V(-415,-30,657);f=V(418,-30,177)
            for l,r in ((a,c),(d,f)):
                bar(l,r,11,7,FRAME,up=Y)
                for t in (l,r):box(t,(56,17,41),TRIM)
            box((0,-42,416),(55,18,47),DULL,2)
            for j in corners:bolt((17*j[0],-52,418+13*j[1]),-Y,3,STEEL,6)
            # Lamp and service station along the perimeter.
            lamp((160,-76,368),142,12,OFFWHITE,True)
            bar((135,-15,410),(135,-88,368),8,7,DULL)
            if k!=1:
                with frame((276,-21,126),Z,180):fire_reel(O)
            else:
                cylinder((276,-13,147),(276,-47,147),47,FRAME,13)
                for j in range(5):
                    torus((276,-50,147),Y,17+j*6.2,3.8,BLACKMAT,19,5)
                cylinder((276,-47,147),(276,-59,147),14,HAZARD,9)
                bolt((276,-60,147),-Y,6.6,STEEL)
                pipe([(312,-51,169),(319,-51,123),(314,-51,79),(296,-50,47),(276,-49,48),(269,-47,65)],3.5,CABLE,6)
                cylinder((269,-47,58),(265,-46,79),5.2,BRASS,8)
            with frame((346,-23,196),Z,180):warning(O,82,27,'amaint')
            if k==1:
                box((0,21,492),(392,21,241),FRAME,4)
                label((0,31.8,492),X*379,Z*230,'hangarid',BANNER)
                with frame((-168,-24,172),Z,180):
                    box((0,17,0),(126,38,163),TRIM,4)
                    label((0,36.4,14),X*115,Z*119,'afuse',BANNER)
                    label((0,36.5,-59),X*82,Z*23,'apower',BANNER)
                    for dx in (-41,20,45):
                        pipe([(dx,31,-81),(dx,31,-111),(dx+8,20,-133),(dx+8,0,-151)],3.3,DULL,6)
            else:
                boxvent((-144,16,513),228,134)
                boxvent((167,16,513),201,134)
        elif k==1:
            label((0,21,492),X*379,Z*230,'hangarid',BANNER)
        else:
            boxvent((-144,16,513),228,134,False)
            boxvent((167,16,513),201,134,False)
OFFWHITE=paint('ffeec6',.35,.03,2.3,.14)
def gable(lo,hi,base):
    xs=[lo]+([0]if lo<0<hi else [])+[hi]
    for a,c in zip(xs,xs[1:]):
        n=max(1,round((c-a)/(303 if FULL else 789)))
        for j in range(n):
            x=mix(a,c,j/n);y=mix(a,c,(j+1)/n)
            h=1216-abs(x)/9;k=1216-abs(y)/9
            for s in S:
                q=s*13
                col=CLAD if s>0 else INNER
                quad((x,q,base),(y,q,base),(y,q,k),(x,q,h),col,Y*s)
            quad((x,-13,h),(y,-13,k),(y,13,k),(x,13,h),TRIM,Z)
            if FULL:
                bar((x,18,h-4),(y,18,k-4),17,14,TRIM,up=Y)
                box((x,13,(h+base)*.5),(7,8,h-base),DULL)
    for u,s in ((lo,-1),(hi,1)):
        z=1216-abs(u)/9
        panel((u,0,(z+base)*.5),Y*26,Z*(z-base),TRIM,X*s)
    panel(((lo+hi)*.5,0,base),X*(hi-lo),Y*26,FRAME,-Z)
def rear(p,k):
    lo=-1800+1200*k;hi=lo+1200;x=(lo+hi)*.5
    p.begin('HRear'+'ABC'[k])
    with frame((-1380,0,0),axes=(Y,-X,Z)):
        if k==1:
            for a,c in ((lo,-88),(88,hi)):
                footing(a,c,FULL)
                skin_wall(a,c,161,315,2,DOOR)
            skin_wall(-88,88,230,315,1,DOOR)
            door_frame(O,176,230,FULL)
            if FULL:
                for s in S:
                    with frame((207*s,-23,135),Z,180):fire_reel(O)
                    with frame((276*s,-26,203),Z,180):warning(O,91,27,'aexit')
                    warning((275*s,23,201),89,30,'astop')
                    safety_post((155*s,55,0),112,10,True)
        else:
            footing(lo,hi,FULL);skin_wall(lo,hi,161,315,3,DOOR)
        skin_wall(lo,hi,315,698,4)
        strip_windows(lo,hi,698,857,11)
        gable(lo,hi,857)
        for s in S:wall_column(x+s*566,1193-abs(x+s*566)/9)
        box((x,0,317),(1200,43,12),TRIM)
        box((x,17,330),(1200,11,16),ORANGE)
        if k==1:
            for s in S:
                box((0,27*s,526),(459,24,275),FRAME,b(4))
                label((0,40*s,526),X*446*s,Z*263,'hangarid',BANNER)
            if FULL:
                for j in S:
                    boxvent((414*j,13,537),178,119)
                    with frame((415*j,-19,485),Z,180):boxvent(O,186,117)
                    lamp((112*j,-95,656),175,12)
                    bar((126*j,-18,692),(126*j,-103,657),7,8,FRAME)
        elif FULL:
            boxvent((x,18,541),360,157)
            with frame((x,-32,443),Z,180):warning(O,272,81,'amaint')
        if FULL:
            cables(lo,hi,(392,410))
            for u in (x-298,x+298):
                box((u,0,428),(17,47,531),TRIM)
                for s in S:bolt((u,25*s,473),Y*s,3.1,STEEL,6)
def portal(p,k):
    lo,hi=((-1800,-1260),(-1260,1260),(1260,1800))[k]
    x=.5*(lo+hi)
    p.begin('HFront'+'ABC'[k])
    with frame((1380,0,0),axes=(Y,X,Z)):
        gable(lo,hi,880)
        box((x,-8,901),(hi-lo,84,42),FRAME,b(2))
        box((x,24,922),(hi-lo,47,19),SEA)
        if k==1:
            box((0,18,1049),(716,25,209),GUNN,b(4))
            label((0,31,1049),X*698,Z*191,'abase',BANNER)
            label((0,-14,1052),-X*514,Z*156,'adanger',BANNER)
            for s in S:
                label((820*s,14,1000),X*226,Z*74,'amaint',BANNER)
                if FULL:
                    for j in range(3):
                        box((s*(628+138*j),27,953),(122,38,10),DULL)
                    for u in (439,674,1103):
                        h=min(1105,1188-u/9)
                        bar((u*s,10,h-45),(u*s,86,h+8),8,9,TRIM)
                        with frame((u*s,85,h),X,18):lamp(O,144,14)
            if FULL:
                stripes((0,35,902),2480,32,X,Y)
                stripes((0,-51,902),2480,31,-X,-Y)
                for y in (-37,-9,19):bar((lo,y,883),(hi,y,883),10,7,STEEL)
            return
        sign=-1 if k==0 else 1
        with frame(axes=(X*sign,Y,Z)):
            # Telescoping three-panel shutter, tracks and concrete impact corner.
            for j in range(3):
                u=1350+180*j;v=15-j*17
                box((u,v,440),(183,15,876),TRIM,omit=(2,-2))
                for s in S:
                    y=v+s*7.5
                    for a,c,m in ((6,263,PORTAL),(264,625,DOOR),(625,874,PORTAL)):
                        panel((u,y,(a+c)*.5),X*183,Z*(c-a),m,Y*s)
                    for z in (19,259,618,864):
                        box((u,y,z),(183,6,14),TRIM)
                    if FULL:
                        box((u-81,y,440),(13,9,864),FRAME)
                        for z in (94,180,411,574,811):bolt((u-81,y+s*5,z),Y*s,3.5,STEEL,6)
                        # Upper observation window, wheels and guide bar.
                        box((u,y+s*4,695),(143,12,92),GUNN,3.5)
                        panel((u,y+s*11,695),X*129,Z*78,GLASS,Y*s)
                        box((u,y+s*14,695),(6,6,81),ASH)
                        box((u,y+s*4,47),(146,11,22),FRAME)
                    if j==0:
                        label((u+20,y+10*s,190),X*119*s,Z*43,'adanger',BANNER)
            wall_column(1780,1017)
            box((1276,9,438),(35,50,876),RACK,b(2))
            for s in S:
                label((1276,9+25.8*s,442),X*28*s,Z*851,'astripes',BANNER)
                if FULL:
                    handle((1302,17*s,84),(1302,17*s,207),Y*s,17,4.4,STEEL,7)
                    box((1780,38*s,172),(62,38,151),FRAME,4)
                    label((1780,57.4*s,168),X*51*s,Z*111,'atele',BANNER)
            if FULL:
                box((1534,27,483),(284,23,177),FRAME,2)
                label((1534,39,483),X*269,Z*167,'hangarid',BANNER)
                with frame((1570,-31,442),Z,180):warning(O,226,76,'amaint')
                for j in (1380,1621):
                    cylinder((j,-31,840),(j,31,840),26,FRAME,10)
                    cylinder((j,-29,41),(j,32,41),18,WELD,9)
                    for t in S:
                        cylinder((j,30*t,840),(j,34*t,840),18,DULL,10)
                        bolt((j,34*t,840),Y*t,8,STEEL,6)
                        cylinder((j,28*t,41),(j,35*t,41),12,DULL,10)
                        bolt((j,35*t,41),Y*t,5,STEEL,6)
                bar((1772,31,793),(1772,85,881),12,11,TRIM)
                box((1772,78,881),(46,42,17),TRIM)
                cylinder((1772,78,886),(1772,78,908),13,REDLED,10)

def ceiling(y):return 1216-abs(y)/9
def roof_bay(p,k):
    p.begin('HRoof'+'ABC'[k])
    x=952*(k-1)
    lo=x-476;hi=x+476
    # Corrugated sheets, inner liner and continuous eaves.
    for s in S:
        ny=4 if FULL else 1;nx=3 if FULL else 1
        for i in range(ny):
            u=s*1836*i/ny;v=s*1836*(i+1)/ny
            for j in range(nx):
                a=mix(lo,hi,j/nx);b=mix(lo,hi,(j+1)/nx)
                z1=ceiling(u);z2=ceiling(v)
                for side in S:
                    h=24 if side>0 else 0
                    m=ROOF if side>0 else INNER*.91
                    n=V(0,s/9,1).unit()*side
                    quad((a,u,z1+h),(b,u,z1+h),(b,v,z2+h),(a,v,z2+h),m*rnd(.963,1.04),n)
        for q,a in ((-1,lo),(1,hi)):
            n=X*q
            quad((a,0,1216),(a,1836*s,1012),(a,1836*s,1036),(a,0,1240),TRIM,n)
            if FULL:
                bar((a,0,1216),(a,1836*s,1012),17,19,ASH)
                if (q<0 and k==0)or(q>0 and k==2):
                    bar((a+q*4,0,1203),(a+q*4,1836*s,999),21,36,SEA)
                    bar((a+q*3,0,1242),(a+q*3,1836*s,1038),17,14,FRESH)
        box((x,1835*s,1024),(952,16,36),TRIM)
        if FULL:
            box((x,1844*s,1001),(952,28,21),DULL)
            for y in range(133,1805,228):
                z=ceiling(y)
                box((x,y*s,z-11),(952,15,23),TRIM)
                box((x,y*s,z-19),(952,24,7),FRAME)
            for z,m in ((1042,ASH),(1089,TRIM)):
                pipe([(lo,s*783,z),(x,s*799,z-61),(hi,s*783,z)],3.3,m,6)
                for q in (lo+8,hi-8):
                    bar((q,s*783,z-3),(q,s*783,ceiling(783)),5,6,FRAME)
            # Suspended high-bay lighting.
            for u in (-214,212):
                for v in (537,1398):
                    ceiling_z=ceiling(v)
                    for w in (-92,92):
                        cylinder((x+u+w,v*s,ceiling_z-3),(x+u+w,v*s,966),2.4,FRAME,5)
                    lamp((x+u,s*v,965),226,19,HDR)
        else:
            lamp((x,743*s,968),229,19,HDR,False)
    box((x,0,1241),(952,88,19),TRIM)
    box((x,0,1221),(952,115,31),ASH)
    # Deep triangular cross-bracing beneath each portal line.
    locs=[-1309] if k==0 else [lo+19] if k==1 else [lo+19,1309]
    for u in locs:
        if FULL:
            beam((u,-1760,977),(u,1760,977),39,33,FRAME,4.5)
            for s in S:
                beam((u,0,1185),(u,s*1767,986),39,32,TRIM,5)
                for j in range(7):
                    y=249*j
                    a=V(u,y*s,995);b=V(u,(y+249)*s,995)
                    c=V(u,(y+124)*s,1168-(y+124)/9)
                    bar(a,c,15,16,ASH)
                    bar(c,b,15,16,ASH)
                    pane=V(u,y*s,983)
                    box(pane,(56,47,38),FRAME)
                    for t in S:bolt(pane+X*t*28,X*t,5,STEEL,6)
                bar((u,s*1746,702),(u,s*1486,975),28,24,TRIM)
                box((u,s*1744,731),(59,48,70),FRAME)
            beam((u,0,972),(u,0,1210),35,26,ASH,5,up=Y)
        else:
            bar((u,-1765,974),(u,1765,974),29,36,TRIM)
            for s in S:bar((u,s*1746,731),(u,s*1450,975),21,21,TRIM)
    if FULL:
        # Crane rails remain with each roof module.
        for s in S:
            beam((lo,s*1640,852),(hi,s*1640,852),51,45,TRIM,6)
            bar((lo,s*1640,883),(hi,s*1640,883),13,18,STEEL)
            for u in (-314,310):
                bar((x+u,s*1640,840),(x+u,s*1756,756),26,29,FRAME)
                bar((x+u,s*1629,844),(x+u,s*1755,844),22,17,TRIM)
            for u in (-321,34):
                # Roof vent boxes and attached service shrouds.
                z=ceiling(364)+28
                box((x+u,s*364,z),(196,168,41),TRIM,3.8)
                box((x+u,s*364,z+34),(169,141,42),ASH,4)
                panel((x+u,s*364,z+55.4),X*151,Y*120,WHITE.uv('avents')*.86,Z)
                for t in S:bar((x+u+t*62,s*311,z+58),(x+u+t*62,s*419,z+58),6,9,FRAME)
def overhead(p):
    p.begin('HCrane')
    for s in S:
        x=-120+64*s
        if FULL:
            beam((x,-1655,904),(x,1655,904),44,69,HAZARD*.85,10,trim=HAZARD)
            box((x,0,945),(13,3280,14),STEEL)
            for j in range(-7,8):
                box((x,214*j,905),(44,9,66),HAZARD)
                for u in S:bolt((x+23*s,214*j,905+18*u),X*s,3.5,STEEL,6)
            label((x+8*s,0,904),-Y*187*s,Z*54,'agantry',BANNER)
            bar((x+24*s,-1590,874),(x+24*s,1590,874),6,7,FRAME)
            for y in (-1638,1638):
                cylinder((x-26,y,900),(x+29,y,900),24,WELD,10)
                cylinder((x-28,y,900),(x+31,y,900),17,ASH,10)
        else:box((x,0,897),(46,3322,71),HAZARD)
        box((-120,1640*s,915),(264,73,55),DULL,b(6))
    # Motor trolley and hanging hook, biased off-centre to maintain aircraft clearance.
    with frame((-120,-795,0)):
        box((0,0,900),(222,219,57),FRAME,b(7))
        box((0,0,842),(211,193,111),HAZARD,b(7))
        if FULL:
            for s in S:
                box((106*s,0,845),(13,173,88),HAZARD*.92,3)
                label((113*s,0,849),-Y*146*s,Z*55,'agantry',BANNER)
                with frame((0,s*92,845),axes=(X,Y*s,Z)):boxvent(O,126,56)
                bar((0,91*s,928),(0,91*s,983),16,21,TRIM)
                for y in S:bolt((112*s,69*y,877),X*s,4.4,STEEL,5)
            cylinder((-91,0,782),(91,0,782),29,FRAME,12)
            for u in range(-72,76,15):
                cylinder((u,0,782),(u+6,0,782),30.6,STEEL,12,cap=False)
        for s in S:
            cylinder((s*28,0,783),(s*18,0,649),3.7,WELD,6)
        box((0,0,635),(68,36,51),HAZARD,b(6))
        label((35,0,635),-Y*28,Z*36,'astripes',BANNER)
        pipe([(0,0,612),(0,0,591),(0,16,572),(0,11,549),(0,-14,545),(0,-27,569)],8.3,HAZARD,8,caps=True)
        if FULL:
            cylinder((-37,0,635),(38,0,635),14,FRAME,9)
            disk((39,0,635),X,11,STEEL,9)
    if FULL:
        # Looped festoon cable along the moving beam.
        for j in range(13):
            y=100+j*109
            pipe([(-36,y,877),(-35,y+21,822),(-38,y+58,802),(-42,y+96,825),(-36,y+109,877)],3.9,CABLE,6)
        box((-40,-1391,868),(38,113,102),HAZARD,5)
        label((-20,-1391,870),-Y*89,Z*81,'afuse',BANNER)
def bin_case(pos,d,mc=CASE):
    x,y,z=d
    with frame(pos):
        box(O,d,mc,b(min(d)*.066))
        if not FULL:return
        box((0,0,z*.43),(x+3,y+3,z*.16),mc*1.14,1.76)
        for s in S:
            for t in S:
                box((x*.375*s,y*.5*t,0),(6,3,z*.87),RACK)
                box((x*.375*s,y*.51*t,z*.31),(9,6,z*.27),WELD,1)
            label((0,s*(y*.5+.4),0),X*x*.46*s,Z*z*.31,'aship',BANNER)
            handle((x*.49*s,-y*.15,0),(x*.49*s,y*.15,0),X*s,6,2.1,STEEL,5)
            box((x*.38*s,0,z*.509),(6,y*.96,3),RACK)
def canvas_pack(pos,d):
    x,y,z=d
    with frame(pos):
        box(O,d,OLIVE,b(11))
        if FULL:
            for s in S:
                a=x*.273*s
                box((a,0,z*.51),(9,y-13,2.7),TAPE)
                for t in S:
                    box((a,y*.5*t,0),(9,3,z-18),TAPE)
                    box((a,y*.51*t,-8),(12,4,17),WELD)
                    bar((a,y*.5*t,z*.5-11),(a,(y*.5-11)*t,z*.5),9,2.4,TAPE)
                label((0,s*(y*.5+.5),9),X*46*s,Z*17,'aship',BANNER)
def freight(p):
    p.begin('HFreight')
    for s in S:
        with frame((-1052+s*99,-1356,0)):
            box((0,0,6),(188,323,14),RACK,b(2))
            if FULL:
                for j in (-1,0,1):
                    box((61*j,0,5),(21,330,11),FRAME)
            canvas_pack((0,-75,80),(175,156,132))
            canvas_pack((0,79,79),(172,138,129))
            if s<0:canvas_pack((0,-36,184),(175,217,81))
            else:
                bin_case((0,77,183),(168,137,80))
                bin_case((0,-74,173),(156,129,64),PINE)
    if FULL:
        for i in range(3):
            y=-1438+91*i
            box((-854,y,92),(21,9,151),FRAME,2)
            label((-843,y,85),-Y*8,Z*126,'astripes',BANNER)
def bench(p):
    p.begin('HBench')
    with frame((383,1509,0)):
        # Steel benches, tool chests, drawers and a vise.
        box((0,0,84),(598,139,15),DULL,b(3))
        box((0,58,125),(595,13,91),FRAME,b(3))
        box((-207,-23,54),(156,127,108),REDLO,b(5))
        box((213,-11,52),(138,151,104),PINE,b(4))
        for x in (-274,-82,71,255):
            box((x,0,41),(17,108,79),TRIM)
        if not FULL:return
        for j in range(4):
            x=-221+146*j
            panel((x,50.7,126),-X*143,Z*73,WHITE.uv('amesh')*.61,-Y)
            for y in (-1,1):
                box((x+61*y,51,149),(11,19,8),ASH)
                bar((x+61*y,42,149),(x+63*y,41,108),4,7,STEEL)
        for j in range(5):
            z=13+19*j
            box((-208,-88,z),(143,9,16),REDLO*.89,.92)
            bar((-254,-94,z),(-163,-94,z),4,6,ASH)
        label((212,-87,56),-X*116,Z*91,'afuse',BANNER)
        box((28,-42,104),(69,49,26),FRAME,2)
        for t in S:
            box((28+t*19,-42,121),(14,54,24),RACK,2)
            box((28+t*19,-42,134),(14,54,6),STEEL,1)
        cylinder((3,-43,111),(-33,-43,111),5.2,STEEL,9)
        bar((-35,-42,94),(-35,-43,137),3,3,ASH)
        bin_case((-82,-9,109),(81,77,34))
        for u in (-248,-196,-135):
            cylinder((u,41,93),(u,41,122),10.3,ASH,10)
            cylinder((u,41,110),(u,41,118),10.6,REDLO,10,cap=False)
        # Work lamps at either end.
        lamp((195,26,179),166,9,OFFWHITE)
        bar((289,54,129),(289,22,179),7,8,ASH)
        lamp((-184,27,178),161,9,OFFWHITE)
        bar((-277,54,128),(-277,22,179),7,8,ASH)
        bin_case((139,-77,23),(121,89,46),PAINT)
        bin_case((158,-78,58),(112,86,26),CASE)
        for s in S:
            with frame((282*s,-97,0)):safety_post(O,81,8)
def generator(p):
    p.begin('HPower')
    with frame((-1047,1319,0)):
        box((0,0,12),(292,244,25),FRAME,b(4))
        box((0,0,112),(273,227,184),PINE,b(9))
        box((0,0,204),(279,233,13),DULL,b(4))
        if FULL:
            for s in S:
                with frame(axes=(X,Y*s,Z)):
                    boxvent((-47,113,122),142,111)
                    box((89,114,118),(81,12,132),TRIM,3)
                    label((89,120.4,137),X*63,Z*71,'afuse',BANNER)
                    label((89,120.4,78),X*62,Z*22,'apower',BANNER)
                    handle((121,119,92),(121,119,161),Y,7,2.5,STEEL,6)
                    pipe([(-125,114,182),(-125,121,222),(-119,119,234),(112,119,234),(123,119,221),(124,113,182)],4.2,TRIM,7)
                    box((0,119,31),(269,14,12),DULL)
                    stripes((0,127,31),246,10,X,Y)
                with frame((135*s,0,117),Z,-90*s):
                    boxvent((0,0,22),172,89)
                    warning((0,0,-49),131,39,'apower')
            box((0,0,211),(196,171,8),FRAME,2)
            panel((0,0,215.4),X*181,Y*153,GRATE*.74,Z)
            for t in S:bolt((89*t,72*t,216),Z,4,STEEL,6)
            for t in S:
                safety_post((135*t,108*t,0),117,8)
def make(detail):
    global FULL
    FULL=detail
    p=Assembly('Hangar',detail)
    p.begin('HSlab');slab()
    for s in S:
        for k in range(3):side(p,s,k)
    for k in range(3):rear(p,k);portal(p,k);roof_bay(p,k)
    overhead(p);freight(p);bench(p);generator(p)
    p.save()
def preview():
    see('hangar','Hangar',(4130,-3207,1329),(174,0,461),56,dim=(1390,780))
    see('hangarlow','Hangar',(4130,-3207,1329),(174,0,461),56,detail=False)
    see('front','Hangar',(2684,338,204),(71,0,514),79,dir=(.79,.66,.68))
    see('apron','Hangar',(-1161,807,172),(1047,-237,312),86,dir=(.92,-.37,.7))
    see('aisle','Hangar',(997,-941,164),(-1136,-1169,242),86,dir=(.63,.66,.76))
    see('rear','Hangar',(-3418,2993,1197),(82,84,504),64,dir=(-.66,.86,.61))
    see('door','Hangar',(2028,1654,177),(1230,1365,217),69,dir=(.88,.5,.56))
    see('workshop','Hangar',(788,962,178),(288,1536,166),77,dir=(.9,-.35,.8))
    see('breach','Hangar',(-532,47,144),(245,-1601,570),81,skip=('AeroHSouthB','AeroHRoofB','AeroHCrane'))
if __name__=='__main__':
    import versions
    if 'look' not in sys.argv:make(False);make(True);versions.make()
    if 'save' not in sys.argv:preview()
