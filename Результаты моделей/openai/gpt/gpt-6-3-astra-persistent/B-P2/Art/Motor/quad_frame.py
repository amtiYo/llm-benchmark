"""Underbody, footboards, parallel twin, transmission, exhaust and recovery gear."""
from quad_core import *
def undercarriage(f):
    for s in S:
        with frame(axes=sym(s)):
            # Bent longitudinal cradle, sill gussets and two shock towers.
            pipe0([(-97.,15.,54.),(-84.,15.,33.),(-67.,16.,26.),(-43.,16.,24.),
                   (-28.,19.,23.),(31.,19.,23.),(54.,16.,24.),(77.,16.,27.),
                   (93.,16.,34.),(105.,17.,57.)],2.41,CAGE,8 if f else 5)
            pipe0([(-95.,18.,69.),(-60.,17.,65.),(-30.,17.,63.),(.0,16.,53.),
                   (36.,17.,61.),(58.,17.,69.),(94.,17.,71.)],2.27,IRON,8 if f else 5)
            for t in S:
                with frame(axes=(X*t,Y,Z)):
                    bar((29.,16.,26.),(57.,16.,67.),4.23,4.23,CAGE,.57 if f else .0)
                    bar((57.,16.,32.),(57.,16.,68.),4.1,4.1,CAGE)
                    bar((79.,16.,31.),(79.,16.,68.),4.1,4.1,CAGE)
                    bar((53.,16.,73.),(89.,16.,73.),4.31,5.83,ARMOR)
                    bar((69.,14.,74.),(69.,23.,74.),5.3,5.3,CASE)
                    if f:
                        # Tapered cheeks flank the top eye of the spring.
                        for j in S:
                            x=69.+j*3.86
                            path=[V(x,y,z)for y,z in ((15.,68.),(22.,69.),(26.,72.),
                                (26.,78.),(21.,80.),(15.,78.))]
                            shell(path,X*j,1.31,IRON,.41)
                            cap((x,23.,74.),X*j,1.29,ALU)
                        cylinder((62.,23.,74.),(76.,23.,74.),1.33,STEEL,9)
                        for x in (58.7,79.3):
                            for z in (27.7,40.3):
                                box((x,15.1,z),(7.1,4.1,6.1),IRON,.59)
                                for j in S:bar((x+3.1*j,14.,z),(x+3.1*j,19.1,z),1.41,4.1,HARDWARE)
                        bar((48.,17.,68.),(58.,17.,34.),2.81,2.81,CRANK)
                        pipe0([(69.,12.,44.),(72.,17.,46.),(67.,18.,53.),
                               (57.,17.,57.),(49.,16.,63.),(44.,13.,69.)],.91,HOSE)
                    else:
                        bar((69.,16.,34.),(69.,48.,34.),5.1,6.,IRON)
                        cylinder((69.,23.,74.),(69.,38.,30.),3.71,SHOCK,6)
    box((.0,.0,23.),(105.,41.,6.81),IRON,1.43 if f else .0)
    for t in S:
        with frame(axes=(X*t,Y,Z)):
            # Final drives and rigid mounting crossmembers.
            box((69.,.0,33.),(36.,28.,21.),CASE,3.8 if f else .0)
            cylinder((69.,-15.,34.),(69.,15.,34.),10.7,CRANK,14 if f else 6)
            cylinder((52.,.0,32.),(19.,.0,32.),4.41,STEEL,10 if f else 6)
            bar((69.,-26.,76.),(69.,26.,76.),10.,7.,IRON)
            box((69.,.0,53.),(29.,26.,17.),DARK,3.1 if f else .0)
            if f:
                for x in (23.,28.,47.,52.):cylinder((x,-.0,32.),(x+2.6,.0,32.),5.6,IRON,9)
                for x in (59.,77.):
                    cylinder((x,-18.,31.),(x,18.,31.),3.31,CAGE,8)
                for z in (54.,65.):
                    bar((65.,-15.,z),(65.,15.,z),6.1,3.61,CAGE)
                pipe0([(61.,.0,61.),(66.,8.,65.),(78.,11.1,66.),(84.,7.,63.)],2.11,TRIM)
                for s in S:
                    bar((46.,17.3*s,19.4),(84.,17.3*s,25.9),4.13,3.1,CRANK,.67)
                    cap((59.,16.*s,20.),-Z,.87,HARDWARE)
    if f:
        # Replaceable aluminium belly shield with stamped stiffeners.
        path=[V(x,y,19.51)for x,y in ((-31.,-19.),(39.,-19.),(44.,-14.),(44.,14.),
              (39.,19.),(-31.,19.),(-39.,14.),(-39.,-14.))]
        shell(path,-Z,1.41,ARMOR,.41)
        for y in (-14.,-7.,.0,7.,14.):
            bar((-31.,y,19.53),(38.,y,19.53),3.1,2.1,CRANK,.61)
        for x,y in corners:cap((33.*x,16.3*y,19.39),-Z,.73,STEEL)
def footrests(f):
    for s in S:
        with frame(axes=sym(s)):
            # The board runs between the swept tire envelopes. An undertray,
            # metal clamp and toothed outer bar carry the rider's weight.
            poly=[V(x,y,32.1)for x,y in ((-30.,20.),(29.,20.),(29.,49.),(22.,55.),
                  (-17.,55.),(-30.,49.))]
            shell(poly,Z,5.31,FENDER,1.13 if f else .0)
            bar((-28.,21.,28.),(-22.,49.,28.),4.3,3.66,IRON)
            bar((21.,20.,28.),(18.,52.,28.),4.3,3.66,IRON)
            if not f:
                box((.0,37.,32.),(45.,26.,3.1),DARK)
                continue
            pipe0([(-29.,23.,26.),(-28.,44.,26.),(-18.,54.,26.),
                  (19.,54.,26.),(27.,48.,26.),(28.,24.,26.)],1.61,IRON)
            for j in (-1,1):
                x=j*22.3
                box((x,35.,32.9),(5.41,27.7,2.3),TRIM,.69)
                for y in (26.,45.):cap((x,y,34.07),Z,.69,HARDWARE)
            box((.0,37.,32.61),(38.,30.,2.31),DARK,.84)
            panel((.0,37.,33.83),X*37.1,Y*28.7,MARK.uv('qstep'),Z)
            for x in range(-18,20,6):bar((x,24.,33.97),(x,51.,33.97),.97,.77,CRANK)
            for y in (25.,50.):
                bar((-19.,y,33.1),(19.,y,33.1),1.63,2.13,IRON)
                for j in range(7):
                    c=V(-16.1+j*5.31,y,34.11)
                    prism([c-X*1.22,c+X*1.31,c+Z*1.11],Y*.87,STEEL)
            # Reinforced outer rub strip and recessed drainage slots.
            bar((-19.,54.7,29.3),(21.,54.7,29.3),2.37,5.21,TRIM,.71)
            for x in (-13.,.0,13.):
                panel((x,55.94,29.6),X*8.6,Z*2.7,TAR,Y)
                for dx in S:cap((x+dx*4.79,55.99,29.41),Y,.44,IRON,False)
            if s==1:
                bar((18.,22.,37.),(14.,33.,36.),2.43,2.41,STEEL)
                box((14.,34.,36.4),(6.,7.,1.61),CRANK,.43)
                for i in range(3):bar((12.+i*2.,31.,37.3),(12.+i*2.,37.,37.3),.71,.74,DARK)
def motor(f):
    # Compact parallel twin over a tubular steel cradle.
    box((.0,.0,44.),(55.,37.,38.),CASE,4.31 if f else .0)
    box((-16.,.0,61.),(39.,32.,19.),DARK,3.11 if f else .0)
    cylinder((-14.,-22.,44.),(-14.,22.,44.),14.4,CRANK,15 if f else 7)
    cylinder((12.,-21.,43.),(12.,21.,43.),10.1,CRANK,15 if f else 7)
    if not f:return
    for s in S:
        with frame(axes=sym(s)):
            with frame((12.,8.21,45.),Y,13.):
                box((.0,.0,9.71),(21.,15.2,21.6),CAGE,2.31)
                for z in range(5,24,3):
                    box((.0,.0,z),(22.7,16.6,1.34),CRANK,.31)
                    bar((-5.1,8.4,z),(9.41,8.4,z),.94,.97,IRON)
                box((.0,.0,24.3),(22.8,16.1,5.61),IRON,1.31)
                for q,v in corners:
                    cylinder((q*7.7,v*6.67,4.),(q*7.7,v*6.67,26.),.71,STEEL,6)
                pipe0([(7.,.0,24.),(9.71,.0,28.),(14.31,.0,27.),(19.,.0,22.)],1.24,TRIM)
            for i in range(3):
                pipe0([(-31.+i*4.3,13.,52.),(-24.+i,17.,60.),(-14.,18.+i*1.11,63.),
                     (2.,18.1+i*.61,59.),(9.,17.,54.)],1.03 if i==1 else .66,HOSE)
                cylinder((12.,18.+i*1.41,43.),(12.,19.+i*1.41,43.),10.4-.31*i,IRON,13)
            for x in (-27.,-3.,26.):
                bar((x,18.3,33.),(x,21.,58.),2.1,2.91,CAGE,.41)
                cap((x,22.43,53.),Y,.89,ALU)
            for x,z,r in ((-14.,44.,14.1),(12.,43.,10.1)):
                p=V(x,21.41,z)
                cylinder(p-Y*1.1,p+Y*1.13,r*.96,CRANK,16,bv=.61)
                cylinder(p+Y*.77,p+Y*1.94,r*.77,IRON,16,r*.71)
                disk(p+Y*2.01,Y,r*.57,CASE,13)
                for k in range(7):
                    y=r*.86
                    p0=p+V(y*sind(k*360./7.),1.17,y*cosd(k*360./7.))
                    cap(p0,Y,.57,STEEL,False)
                if x<0.:
                    sticker(p+Y*2.14,Y,9.4,6.1,'qtype'if s==1 else'qwarn')
                else:
                    cap(p+Y*2.11,Y,1.37,IRON)
            # Heat-sleeved manifold begins just above the head casting.
            pipe0([(16.,8.,67.),(24.,8.,68.),(29.,7.,64.),(31.,8.,57.),(29.,9.,51.),
                  (22.,12.,49.),(11.,13.,48.),(-4.,13.,51.),(-17.,12.,55.)],2.31,STEEL,9)
    with frame(axes=sym(-1)):
        path=[V(x,24.1,z)for x,z in ((-28.,43.),(-24.,52.),(-8.,55.),(13.,52.),
              (21.,47.),(20.,40.),(15.,36.),(-17.,32.),(-25.,36.))]
        shell(path,Y,3.13,CASE,.71)
        for z in (39.,43.,47.):
            bar((-18.,24.36,z),(14.,24.36,z),.71,1.,CRANK)
        for x,z in ((-25.,43.),(-19.,50.),(2.,51.),(18.,45.),(-18.,35.)):
            cap((x,24.2,z),Y,.53,ALU)
        badge((-8.,24.6,43.),Y,11.31,7.,'qwarn',MARK,DARK,True)
def exhaust(f):
    # The silencer stays inboard of the rear suspension.
    a=V(-97.,22.,62.);b=V(-49.,8.,52.)
    cylinder(b,a,6.41,CRANK,13 if f else 6,6.71)
    pipe0([(-18.,9.,55.),(-34.,9.,54.),(-44.,13.,54.),b],3.24,IRON,9 if f else 5)
    cylinder(a,EXHAUST,4.4,IRON,10 if f else 6,3.71)
    if f:
        n=(EXHAUST-a).unit()
        disk(EXHAUST+n*.071,n,3.14,INK,12)
        ring(EXHAUST,n,3.86,3.29,.41,ALU,14)
        u=(a-b).unit()
        for t in (.11,.61,.88):
            c=mix(b,a,t)
            cylinder(c,c+u*1.74,6.96,IRON,11)
        with frame((-87.,26.,60.),Z,-14.):
            box(O,(19.3,2.74,13.6),CRANK,1.06)
            panel((.0,1.39,.0),X*17.4,Z*11.7,ALU.uv('qheat'),Y)
            for x in (-7.3,7.3):cap((x,1.43,.0),Y,.91,STEEL)
def grille(f):
    box((92.,.0,63.),(14.,42.,31.),TRIM,2.41 if f else .0)
    panel((99.1,.0,64.),Y*39.,Z*26.7,MARK.uv('qgrill'),X)
    for s in S:
        with frame(axes=sym(s)):
            bar((97.,21.,52.),(100.,19.,77.),4.31,4.31,ARMOR,.81 if f else .0)
            bar((101.,2.,53.),(101.,4.,75.),2.21,2.77,CASE)
            if f:
                for y in (9.,15.):bar((100.,y,51.),(100.,y,77.),1.21,.97,IRON)
                for z in (54.,61.,68.,75.):cap((103.,4.,z),X,.46,STEEL,False)
    for z in ((54.,59.,64.,69.,74.) if f else (54.,64.,74.)):
        bar((100.,-21.,z),(100.,21.,z),1.83,2.31,IRON,.39 if f else .0)
    bar((102.,-19.,76.),(102.,19.,76.),4.21,4.41,ARMOR,.71 if f else .0)
    badge((102.97,.0,64.),X,8.7,6.76,'qdelta',MARK,OLIVE,f)
def winch(f):
    box((99.,.0,43.),(18.,38.,17.),IRON,2.21 if f else .0)
    box((107.,.0,43.),(7.,31.,13.4),HARD,1.63 if f else .0)
    box((110.31,.0,43.),(1.13,20.,7.1),TAR)
    for s in S:
        with frame(axes=sym(s)):
            pipe0([(89.,16.,26.),(101.,19.,31.),(109.,19.,41.),(110.,19.,68.),
                   (108.,23.,73.),(106.,34.,74.),(105.,42.,76.)],1.94,CAGE,9 if f else 5)
            bar((102.,16.8,53.),(112.,16.8,61.),3.51,3.61,IRON)
            if f:
                cap((109.,19.,43.),X,.79,ALU)
                cylinder((111.,10.*1.,39.4),(111.,10.,46.6),1.11,STEEL,8)
                box((103.,15.,38.),(8.7,4.7,8.7),PINE,.71)
                bar((107.,12.,39.),(108.,12.,46.),2.1,2.4,IRON)
                for z in (39.,47.):cap((110.47,12.,z),X,.77,ALU)
                # Front lifting lug with a painted keeper.
                p=V(106.,12.,31.)
                ring(p,Y,4.71,2.57,2.37,SUN,12)
                bar((96.,12.,34.),(106.,12.,34.),3.71,3.13,OLIVE)
    pipe0([(109.,-19.,61.),(112.,-16.,61.),(112.,16.,61.),(109.,19.,61.)],1.93,CAGE,10 if f else 5)
    if f:
        for t in S:
            z=43.+t*3.43
            cylinder((111.,-9.1,z),(111.,9.1,z),1.11,STEEL,9)
        for y in range(-7,8):
            cylinder((111.,y,41.7),(111.,y,44.3),.51,BRAID,6)
        pipe0([(111.,.0,43.),(113.7,.0,42.),(114.1,1.,37.),(110.,6.,32.),(108.,11.,31.)],.89,BRAID,8)
        pipe0([(111.,5.,32.),(111.,6.,28.),(110.,9.,26.),(106.,12.,28.),(103.,11.,31.)],1.11,RESCUE,7)
        badge((108.31,.0,52.6),X,8.77,5.66,'qtow',MARK,DARK,True)
        path=[V(x,y,20.)for x,y in ((68.,-14.),(91.,-17.),(98.,-14.),(98.,14.),(91.,17.),(68.,14.))]
        shell(path,-Z,1.91,CRANK,.41)
        for y in (-11.,-5.,.0,5.,11.):
            bar((92.,y,20.),(106.,y,36.),3.31,3.13,STEEL if y!=0 else IRON,.61)
def frame_all(f):
    undercarriage(f)
    footrests(f)
    motor(f)
    exhaust(f)
    grille(f)
    winch(f)
if __name__=='__main__'and STAGE:
    for f in (True,False):
        m=start('Frame'if f else'FrameLow')
        frame_all(f)
        finish(m,24 if f else 11,23.)

