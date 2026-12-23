"""Steerable jet outlets, reverse buckets, aft machinery and rescue deck."""
from jet_core import *

def nozzle(full):
    n=16 if full else 7
    # Fixed inlet flange sits on the transom. The nozzle itself swings out
    # about the waterline mount, bringing the bucket pivot along with it.
    lathe(O,-X,[(.0,31.),(6.,33.),(13.,31.),(15.,29.),(29.,26.),
                (35.,25.),(42.,22.),(53.,21.)]if full else[(0.,31.),(21.,29.),(53.,21.)],BURNISH,n)
    cylinder((-41.,.0,.0),(-54.,.0,.0),21.3,TRIM,n,21.)
    disk((-54.2,.0,.0),-X,18.3,INK,n)
    if full:
        ring((-52.,.0,.0),-X,21.64,18.7,7.1,SPRING,n)
        ring((-54.3,.0,.0),-X,19.1,17.1,4.2,TRIM,n)
        disk((-54.54,.0,.0),-X,14.4,RUB,n)
        cylinder((-18.,.0,.0),(-24.,.0,.0),29.,DIE,16)
        for t in (0.,90.,180.,270.):
            with frame(O,X,t):
                bar((-11.,.0,29.),(-39.,.0,22.),5.8,5.3,NUT)
                cap((-21.,.0,30.),Z,1.9,ALU,False)
        for s in S:
            c=V(-27.,.0,14.)
            box(c+Y*(23.*s),(15.,13.,13.),GLOOM,1.8)
            cylinder(c+Y*(25.*s),c+Y*(35.9*s),7.1,DIE,10)
            cap(c+Y*(36.2*s),Y*s,4.67,METAL)
            edge([(-9.,s*24.,19.),(-18.,s*32.,28.),(-22.,s*29.,32.),(-28.,s*24.,19.)],2.42,RUB)
            cylinder((-42.,s*18.,.0),(-24.,s*26.,.0),3.7,NUT,8)
            cap((-45.,s*18.,.0),-X,2.1,TRIM,False)

def bucket():
    # Coordinates in the deployed position. Model the arc back to open so
    # engine reverse can rotate it continuously about its two hinge pins.
    with frame(O,Y,68.):
        for s in S:
            with frame(axes=(X,Y*s,Z)):
                side=[V(x,33.,z)for x,z in ((6.,2.),(3.,7.),(-31.,9.),(-39.,.0),(-39.,-25.),
                                 (-29.,-36.),(-19.,-29.),(-6.,-7.))]
                facet(side,Y,4.7,HELM,1.18)
                for x,z in ((-9.,2.),(-33.,4.),(-33.,-24.)):
                    cap((x,33.1,z),Y,2.,NUT,False)
                plate((-24.,33.,-8.),Y,17.,10.,'jstern',full=False)
                bar((.0,31.,.0),(-31.,31.,-23.),6.3,5.6,DIE)
                bar((-39.,31.,-19.),(-34.,31.,.0),4.,7.,NUT)
        for j in range(9):
            def at(t,y):
                a=t*7.8-26.
                return V(-12.-31.*cosd(a),y,-9.-44.*sind(a))
            u=at(j,-31.);v=at(j+1,-31.)
            q=at(j+1,31.);r=at(j,31.)
            n=(v-u).cross(r-u).unit()
            if n.x>0:n=-n
            quad(u,v,q,r,DIE,n)
            quad(u-X*1.41,v-X*1.41,q-X*1.41,r-X*1.41,IRON,-n)
        for y in (-21.,.0,21.):
            path=[at(t,y)-X*2.7 for t in (.0,2.,4.,6.,8.99)]
            edge(path,2.3,GLOOM,6)
        for i in (.0,9.):bar(at(i,-32.),at(i,32.),4.34,4.11,SPRING)

def exhaust(f):
    for s in S:
        with frame((STERN,150.*s,37.)):
            n=15 if f else 7
            cylinder((.81,.0,.0),(-6.43,.0,.0),20.31,TRIM,n)
            cylinder((-5.,.0,.0),(-9.,.0,.0),17.81,BURNISH,n)
            disk((-9.31,.0,.0),-X,14.8,INK,n)
            if f:
                ring((-9.,.0,.0),-X,17.9,14.3,5.3,DIE,17)
                for i in range(7):
                    c=V(-6.7,cosd(360.*i/7.)*18.67,sind(360.*i/7.)*18.67)
                    cap(c,-X,1.43,NUT,False)
                for z in (-8.,.0,8.):
                    bar((-10.2,-12.,z),(-10.2,12.,z),1.85,1.96,IRON)
                for y in (-19.,19.):
                    bar((-2.,y,23.),(-9.,y,15.),2.41,2.91,HELM)
                box((-7.,.0,22.),(18.,51.,3.2),GLOOM,1.21)
        with frame(jet(s)):
            cylinder((13.,.0,.0),(-3.,.0,.0),37.6,IRON,17 if f else 7)
            if not f:
                nozzle(False)
                bar((-44.,-24.,29.),(-44.,24.,29.),31.,22.,DIE)
            else:
                for i in range(12):
                    p=V(-3.23,cosd(i*30.)*34.,sind(i*30.)*34.)
                    cap(p,-X,2.15,SPRING,False)
    box((-595.,.0,95.),(13.,329.,16.),LOW,2.1 if f else .0)
    if f:
        for s in S:
            y=s*91.
            plate((-600.,y,65.),-X,57.,31.,'jstern')
            for z in (29.,41.):
                bar((-601.,s*19.,z),(-601.,s*36.,z),6.,7.,NUT)
            for x in (-629.,-606.):
                bar((x,s*19.,74.),(-598.,s*19.,27.),7.,7.,GLOOM)
            # A compact chain gate, boarding step and waterline handhold.
            edge([(-588.,s*22.,98.),(-588.,s*22.,123.),(-606.,s*22.,132.),
                  (-635.,s*22.,127.),(-644.,s*19.,109.),(-644.,s*19.,19.)],3.1,ALU,8)
            cylinder((-644.,s*19.,82.),(-644.,s*19.,109.),4.4,RUB,8)
            c=V(-605.,s*141.,84.)
            torus(c,Y,8.7,2.76,METAL,12,6)
            box(c+X*5.,(11.,9.,23.),GLOOM,2.)
            lamp((-603.,s*169.,82.),-X,6.42,LAMP)
        for z in (24.,49.):
            bar((-644.,-20.,z),(-644.,20.,z),12.,4.7,SPRING,1.11)
            panel((-644.,.0,z+2.53),Y*29.,X*10.,GRIP,Z)
        for s in S:
            for i in (0,1):
                y=s*(69.+64.*i)
                box((-607.,y,105.),(28.,71.,7.),DIE,1.61)
                panel((-607.,y,108.7),Y*67.,X*23.,GRIP,Z)
    box((-620.,.0,77.),(59.,72.,11.),IRON,2.4 if f else 0.)
    panel((-620.,.0,82.71),Y*62.,X*46.,GRIP,Z)
    panel((-649.77,.0,76.),Y*64.,Z*9.,MARK.uv('jtape'),-X)
def hatch(f):
    for s in S:
        with frame((-469.,s*81.,106.),axes=(X,Y*s,Z)):
            box((.0,.0,7.),(188.,126.,22.),GLOOM,5.91 if f else .0)
            box((.0,.0,18.),(183.,121.,7.),HELM,2.3 if f else .0)
            panel((6.,.0,21.68),Y*112.,X*152.,DECK0,Z)
            vent((-37.,.0,21.7),Z,82.,51.,f)
            if not f:continue
            for t in S:
                for y in (-43.,38.):
                    cylinder((t*91.,y,22.),(t*91.,y+17.,22.),3.71,SPRING,8)
                    box((t*86.,y+8.,21.),(17.,8.,3.4),METAL,.78)
                cap((76.,t*52.,21.7),Z,2.4,METAL,False)
                cap((-76.,t*52.,21.7),Z,2.4,METAL,False)
                handle((24.,45.*t,21.8),(53.,45.*t,21.8),Z,5.67,1.97,NUT)
            panel((61.,.0,21.87),Y*64.,X*8.,MARK.uv('jtape'),Z)
            plate((22.,.0,22.17),Z,34.,21.,'jair')
            box((-98.,.0,5.),(13.,114.,12.),LOW,1.8)
            for i in range(6):
                u=V(-102.,i*17.-42.,11.)
                bar(u-Y*5.,u+Y*5.,4.11,4.2,SPRING)
    if f:
        for i in range(10):
            x=-565.+i*19.
            panel((x,.0,107.41),Y*16.,X*16.,GRIP,Z)
            if i%2==0:
                for s in S:cap((x,s*12.,107.71),Z,1.37,ALU,False)
def rescue(f):
    # A packed inflatable raft on a starboard cradle.
    with frame((-473.,98.,128.)):
        for t in S:
            box((55.*t,.0,11.),(13.,106.,23.),DIE,2.2 if f else .0)
            bar((55.*t,-43.,13.),(55.*t,-31.,36.),9.,6.,HELM)
            bar((55.*t,43.,13.),(55.*t,31.,36.),9.,6.,HELM)
        lathe(Z*48.,X,[(-79.,22.),(-73.,31.),(-61.,36.),(61.,36.),(73.,31.),(79.,22.)]
              if f else [(-76.,28.),(-53.,37.),(53.,37.),(76.,28.)],LIP,15 if f else 7)
        for x in (-49.,49.):
            cylinder((x-3.1,.0,48.),(x+3.1,.0,48.),37.3,RESCUE,16 if f else 7,cap=False)
        if f:
            for x in (-61.,61.):
                cylinder((x-1.6,.0,48.),(x+1.6,.0,48.),37.1,TAR,16,cap=False)
                for t in S:bar((x,t*37.,48.),(x,t*41.,18.),4.,3.,WEB)
            for t in S:
                cylinder((t*78.,.0,48.),(t*80.,.0,48.),17.,HELM,12)
                handle((t*81.,-7.,48.),(t*81.,7.,48.),X*t,5.,1.62,ALU)
            edge([(-79.,-11.,41.),(-88.,-25.,36.),(-86.,-36.,21.),(-81.,-42.,0.)],1.6,ROPE,6)
        plate((.0,35.,48.),Y,43.,25.,'jrescue',full=f)
    with frame((-474.,-99.,129.)):
        box((23.,.0,22.),(108.,68.,44.),TWILL,6.1 if f else .0)
        box((23.,.0,43.),(112.,71.,8.),CANVAS,2.4 if f else .0)
        if f:
            for x in (-13.,59.):
                box((x,.0,47.),(9.11,71.,2.71),WEB,.74)
                for t in S:
                    bar((x,35.*t,2.),(x,35.*t,47.),9.,3.,WEB)
                    box((x,37.*t,21.),(12.,3.,11.),IRON,1.2)
            panel((23.,.0,47.41),Y*27.,X*18.,MARK.uv('jtech'),Z)
            with frame((.0,-29.,46.),X,7.):
                cylinder((37.,-18.,.0),(37.,22.,.0),14.,CANVAS,11)
                for y in (-8.,11.):
                    cylinder((37.,y-2.,.0),(37.,y+2.,.0),14.7,WEB,11,cap=False)
            with frame((-56.,.0,4.)):
                for j in range(8):
                    torus((.0,.0,3.8+j*4.1),Z,17.2+.67*sin(j*1.6),2.71,ROPE,12,5)
                edge([(-16.,.0,33.),(-27.,-5.,25.),(-34.,-16.,5.),(-49.,-21.,-12.)],2.3,ROPE,6)
            for t in S:bar((-55.,t*25.,-1.),(-55.,t*25.,18.),6.,6.,DIE)
def radar(f):
    cylinder(Z*-18.,Z*-3.,13.,NUT,11 if f else 6)
    box(O,(29.,176.,21.),CROWN,3.6 if f else .0)
    box((14.,.0,-1.),(4.,166.,15.),DIE,.7 if f else .0)
    if f:
        for t in S:
            box((.0,t*86.,.0),(31.,5.,21.),HELM,1.)
            bar((-14.,t*64.,.0),(-14.,t*12.,.0),8.,6.,IRON)
            for z in S:cap((16.3,t*79.,z*5.),X,.78,ALU,False)
        decal((-14.71,.0,1.3),-X,37.,13.,'jship')
def fixed(f):
    exhaust(f)
    hatch(f)
    rescue(f)
    if not f:
        with frame(RADAR,Z,-9.):radar(False)
def build():
    for name,fn in (('Drive',lambda:nozzle(True)),('Hood',bucket),('Radar',lambda:radar(True))):
        m=start(name)
        fn()
        finish(m,19,21.)
if __name__=='__main__':build()
