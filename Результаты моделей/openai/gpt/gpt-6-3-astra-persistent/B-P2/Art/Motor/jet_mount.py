"""Remote marine autocannon and coaxial station. Exterior render surfaces only."""
from jet_core import *

def bearing(f):
    n=27 if f else 12
    lathe(O,Z,[(-1.3,68.3),(2.3,69.),(6.7,69.),(7.,64.),(11.,64.),(14.,69.),
               (16.,69.),(19.,61.),(23.,59.)]if f else[(-1.,69.),(8.,69.),(24.,57.)],LOW,n)
    cylinder(Z*6.,Z*11.,66.7,RUB,n,cap=False)
    if f:
        cylinder(Z*15.3,Z*16.1,69.9,METAL,n,cap=False)
        for i in range(21):
            p=V(cosd(i*360./21.),sind(i*360./21.),0.)
            cap(p*65.+Z*17.66,Z,2.1,SPRING,False)
        for s in S:
            edge([(-51.,s*42.,4.),(-62.,s*51.,12.),(-78.,s*47.,19.),
                (-92.,s*38.,28.),(-94.,s*35.,42.),(-91.,s*35.,49.),(-77.,s*35.,49.)],3.64,TAR,7)
            cylinder((-85.,s*35.,49.),(-76.,s*35.,49.),5.73,BURNISH,7,flat=True)
            cylinder((-89.,s*35.,49.),(-85.,s*35.,49.),4.23,SPRING,7)
    plate0=[V(x,y,24.)for x,y in
            ((-71.,-38.),(-54.,-57.),(32.,-61.),(58.,-42.),(58.,42.),(32.,61.),(-54.,57.),(-71.,38.))]
    facet(plate0,Z,7.,MOUNT,1.67 if f else .0)
    # Flared azimuth drive behind the yoke with separate service covers.
    box((-61.,.0,41.),(28.,94.,37.),MOUNT,4.2 if f else .0)
    box((-75.,.0,42.),(11.,73.,28.),TRIM,2.3 if f else .0)
    if f:
        vent((-81.,.0,43.),-X,52.,14.)
        plate((-61.,.0,60.),Z,19.,14.,'jtech')
        for s in S:
            cap((-73.,s*31.,54.),-X,1.8,ALU,False)
            box((-55.,s*38.,59.),(29.,16.,7.),GLOOM,1.35)
            handle((-51.,s*39.,62.),(-65.,s*39.,62.),Z,4.7,1.29,NUT)
def cheek(f,s):
    with frame(axes=(X,Y*s,Z)):
        pts=[(-64.,23.),(-61.,43.),(-43.,77.),(-8.,107.),(27.,116.),
             (44.,109.),(52.,82.),(57.,32.),(46.,23.)]
        poly=[V(x,56.,z)for x,z in pts]
        facet(poly,Y,17.4,MOUNT,2.13 if f else .0)
        if f:
            q=[V(x,58.4,z)for x,z in ((-49.,32.),(-27.,69.),(10.,92.),
                                      (43.,84.),(46.,35.),(24.,30.))]
            facet(q,Y,4.1,GLOOM,.92)
            p=V(18.,58.,95.)
            cylinder(p,p+Y*6.7,19.1,DIE,17,bv=1.13)
            cylinder(p+Y*6.41,p+Y*8.46,15.2,HELM,14)
            disk(p+Y*8.81,Y,8.2,TRIM,11)
            for i in range(8):
                pt=p+Y*8.7+V(cosd(45*i),0.,sind(45*i))*11.
                cap(pt,Y,1.32,NUT,False)
            for a in q:cap(a+Y*.4,Y,1.58,ALU,False)
            bar((-41.,31.,26.),(-23.,38.,66.),8.3,7.44,IRON,1.2)
            cap((-11.,57.,98.),Y,3.8,IRON)
            torus((-8.,48.,109.),Y,6.11,2.19,SPRING,11,5)
            bar((18.,41.,61.),(18.,36.,25.),5.,5.,DARK)
            for x in (-31.,35.):cap((x,46.,109. if x>0. else 85.),Z,2.,SPRING,False)
        else:
            cylinder((18.,54.,95.),(18.,66.,95.),18.,DIE,8)
        # Starboard box and port optics have deliberately different silhouettes.
        if s>0:
            with frame((-16.,61.,62.),Y,-7.):
                box(O,(63.,21.,46.),HELM,3.91 if f else .0)
                box(Z*22.,(67.,25.,6.),MOUNT,1.73 if f else .0)
                decal((.0,10.6,.0),Y,34.,21.,'jbarrel')
                if f:
                    for i in S:
                        box((i*24.,11.,13.),(5.3,3.3,16.),IRON,1.)
                        cylinder((24.*i-4.,12.,16.),(24.*i+4.,12.,16.),1.58,NUT,6)
                        bar((i*19.,-8.,26.),(i*19.,8.,26.),4.,3.,NUT)
                    handle((-12.,.0,24.),(12.,.0,24.),Z,5.4,1.71,METAL,6)
        elif f:
            plate((-17.,58.5,53.),Y,28.,17.,'jtech')
            for i in range(3):
                x=-46.+i*12.
                box((x,62.8,40.),(9.7,13.,13.),DIE,1.4)
                lamp((x,69.4,40.),Y,3.72,GLASS)
            edge([(-58.,55.,27.),(-56.,67.,42.),(-51.,66.,65.),(-37.,57.,84.)],2.,RUB)
def mount(f):
    bearing(f)
    for s in S:cheek(f,s)
    cylinder((18.,-43.,95.),(18.,42.,95.),14.,TRIM,15 if f else 8)
    if f:
        box((31.,0.,29.),(42.,75.,12.),GLOOM,2.31)
        panel((52.2,0.,30.),-Y*53.,Z*8.,MARK.uv('jtape'),X)
        for t in S:bar((36.,t*31.,30.),(43.,t*34.,53.),9.,7.,IRON)
def armament(f):
    # The housing and coaxial move together in elevation. The main tube has a
    # separate sliding mesh so the scope stays registered with the turret.
    box((-8.,.0,.0),(91.,32.,32.),LOW,4.61 if f else .0)
    chamfer=[(-53.,-14.),(-53.,8.),(-37.,17.),(19.,19.),(35.,12.),(53.,9.),(53.,-14.),(25.,-18.),(-41.,-18.)]
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            facet([(x,17.3,z)for x,z in chamfer],Y,3.36,HELM,.83 if f else .0)
            cylinder((0.,17.,.0),(0.,39.,.0),13.,IRON,12 if f else 7)
            if f:
                for x in (-43.,-29.,27.,43.):
                    for z in (-8.,5.):cap((x,17.3,z),Y,1.36,NUT,False)
                box((.0,26.,-3.),(35.,17.,25.),TRIM,3.7)
                bar((18.,18.,11.),(18.,27.,8.),7.,7.,CABLE)
    box((-14.,.0,18.),(57.,31.,5.),GLOOM,1.46 if f else .0)
    cylinder((27.,.0,.0),(68.,.0,.0),15.,DARK,16 if f else 8,12.)
    if f:
        ring((66.,.0,.0),X,13.,8.5,9.,DIE,17)
        ring((71.,.0,.0),X,11.,8.8,1.83,NUT,17)
        plate((-22.,.0,21.),Z,14.,8.,'jcaution')
        for i in range(4):box((28.+i*6.,.0,14.),(3.21,29.,5.),SPRING,1.)
        for t in S:bar((-44.,t*15.,13.),(5.,t*15.,18.),3.71,4.21,DIE)
        # Visible protective guard around the coaxial support.
        box((34.,23.,-2.),(47.,13.,17.),DIE,2.8)
        cylinder((25.,23.,-2.),(66.,23.,-2.),5.12,TRIM,9,4.7)
        for x in (45.,63.):ring((x,23.,-2.),X,6.3,3.9,3.73,BURNISH,9)
        box((62.,17.,-2.),(7.,12.,4.7),IRON,.99)
    cylinder((42.,23.,-2.),(105.,23.,-2.),2.46,IRON,10 if f else 6)
    cylinder((98.,23.,-2.),(109.,23.,-2.),3.6,TAR,11 if f else 6,3.41)
    disk((109.14,23.,-2.),X,2.8,INK,10 if f else 6)
    if f:
        # A replaceable sealed breech cover faces the operator.
        box((-54.,.0,.0),(5.,27.,21.),HELM,1.27)
        box((-57.,.0,-1.),(3.,21.,13.),DIE,.84)
        decal((-58.62,.0,-1.),-X,17.,10.,'jtape')
        for i,j in corners:cap((-56.61,i*11.,j*8.),-X,.97,ALU,False)
        handle((-47.,-7.,11.),(-47.,7.,11.),Z,4.1,1.27,SPRING,6)
    with frame((23.,-25.,13.)):
        box((-14.,.0,-9.),(23.,14.,23.),TRIM,2.76 if f else .0)
        box((1.,.0,.0),(46.,23.,25.),HELM,3.9 if f else .0)
        box((1.,.0,11.),(52.,26.,5.72),MOUNT,1.67 if f else .0)
        cylinder((21.,.0,-1.),(34.,.0,-1.),11.,IRON,14 if f else 8,9.6)
        disk((34.14,.0,-1.),X,8.3,LENS,14 if f else 7)
        if f:
            ring((33.,.0,-1.),X,11.3,8.81,5.2,TAR,15)
            for s in S:
                bar((25.,7.5*s,9.),(34.,8.6*s,9.),4.,5.,NUT)
            edge([(-19.,-8.,4.),(-26.,-9.,3.),(-34.,-6.,-9.),(-32.,-1.,-13.)],1.61,RUB)
            box((-22.,.0,-1.),(5.,17.,16.),GLOOM,1.14)
            decal((-24.63,.0,-2.),-X,13.,8.,'jcaution')
            decal((-4.,-11.81,1.),-Y,17.,10.,'jtech')
            for x in (-18.,18.):cap((x,-11.91,-8.),-Y,1.1,METAL,False)
            box((-2.,14.,3.),(24.,13.,18.),DARK,2.)
            lamp((10.,14.,3.),X,4.3,LENS)
    if not f:barrel(False)
def barrel(f):
    if not f:
        cylinder((57.,0.,0.),(211.,0.,0.),8.82,IRON,7,5.96)
        cylinder((205.,0.,0.),(232.,0.,0.),8.,TRIM,7,7.32)
        disk((232.12,.0,.0),X,5.9,INK,7)
        return
    lathe(O,X,[(44.,7.8),(91.,8.34),(94.,7.8),(98.,7.6),(109.,7.2),(113.,6.37),
               (158.,6.1),(162.,5.11),(187.,4.99),(199.,5.2),(206.,6.1),(213.,5.31)],IRON,16)
    for x,w,r,m in ((77.,5.,8.87,SPRING),(91.,4.,8.47,DIE),(104.,3.8,8.2,TRIM),
                    (134.,14.,7.34,BURNISH),(159.,4.31,7.38,METAL),(198.,5.,6.34,DIE)):
        cylinder((x,0.,0.),(x+w,0.,0.),r,m,15,bv=.57)
    cylinder((207.,0.,0.),(231.1,0.,0.),8.,TRIM,16,7.7)
    for i in range(5):
        with frame(O,X,(i+.5)*72.):
            for x in (213.,220.,227.):
                box((x,.0,7.77),(4.34,6.1,.81),INK)
    ring((230.6,.0,.0),X,8.1,5.5,2.8,BURNISH,17)
    disk((232.04,.0,.0),X,5.71,INK,16)
    disk((232.14,.0,.0),X,3.9,RUB,14)
    disk((232.23,.0,.0),X,2.8,INK,13)

def build():
    for full in (True,False):
        suff='' if full else 'Low'
        for name,fn in (('Mount',mount),('Gun',armament)):
            m=start(name+suff)
            fn(full)
            finish(m,20 if full else 11,24.,.48)
    m=start('Barrel')
    barrel(True)
    finish(m,15,12.,.39)
if __name__=='__main__':build()
