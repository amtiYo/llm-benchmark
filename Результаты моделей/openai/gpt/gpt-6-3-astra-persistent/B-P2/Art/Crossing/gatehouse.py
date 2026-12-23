"""Lifting road arm, signal lantern and independent operator cabinet."""
from foundry import *

def gatepost(f):
    with frame(GATE):
        # The lower anchor is embedded in the concrete road barrier.
        box((.0,-16.,-27.),(61.,37.,15.),IRON,2.1 if f else .0)
        box((.0,-19.,.0),(52.,29.,53.),SUN,4.7 if f else .0)
        box((.0,-19.,28.),(57.,33.,8.),TRIM,2.1 if f else .0)
        for t in S:
            box((23.*t,-6.,-1.),(9.,24.,37.),BLUE0,1.67 if f else .0)
            cylinder((26.*t,.0,.0),(31.*t,.0,.0),12.8,TRIM,13 if f else 7)
            disk((31.3*t,.0,.0),X*t,8.43,SUN,12 if f else 7)
            if f:
                cap((31.51*t,.0,.0),X*t,4.77,NUT,True)
                for i in S:cap((26.*t,-16.+i*8.,30.),Z,1.78,NUT,True)
        cylinder((-26.,.0,.0),(26.,.0,.0),7.4,NUT,10 if f else 6)
        image((.0,-33.81,.0),-Y,47.,24.,'cStripe')
        if not f:return
        box((.0,-34.,-13.),(41.,4.,11.),DARK,1.17)
        image((.0,-36.17,-13.),-Y,31.,9.,'cPanel')
        for s in S:
            handle((19.*s,-27.,8.),(19.*s,-27.,-9.),-Y,9.,1.16,NUT,6)
            cover((16.*s,-24.,32.),Z,3.8,REF_YEL,True)
            cap((26.*s,-18.,-19.),X*s,1.67,NUT)
        edge([(-21.,-26.,-14.),(-26.,-23.,-21.),(-53.,-19.,-27.),(-87.,-16.,-27.)],1.61,CABLE)
def signalpost(f):
    with frame(SIGNAL):
        box((.0,.0,-192.),(37.,36.,14.),IRON,2.1 if f else .0)
        cylinder((.0,.0,-191.),(.0,.0,-44.),8.81,PLATE,12 if f else 6,6.83)
        for z in (-187.,-151.,-87.,-52.):
            cylinder((.0,.0,z-4.),(.0,.0,z+4.),10.7,BLUE0,9 if f else 5)
        sign((-11.,.0,-113.),-X,57.,47.,'cWarning',f,IRON)
        if f:
            for z in (-129.,-96.):
                bar((-7.,-23.,z),(-7.,23.,z),5.,6.,IRON)
                for s in S:cap((-7.,s*18.,z),X,1.48,NUT,True)
            edge([(8.,.0,-181.),(11.,.0,-104.),(9.,.0,-77.),(14.,.0,-59.),(9.,.0,-46.)],1.38,CABLE,5)
            for x,y in corners:cap((x*13.,y*12.,-184.61),Z,2.,NUT,True)
def lantern(color):
    # Three forward lamps, one rear repeater. Swap the head when the gate
    # state changes. Overhanging brows keep the dark lenses legible at noon.
    box((5.,.0,.0),(23.,39.,109.),TAR,4.1)
    box((-5.,.0,.0),(5.,42.,111.),INK,1.31)
    box((-7.,.0,.0),(2.21,39.,107.),IRON,.73)
    for k in range(3):
        z=34.-34.*k
        p=V(-9.,.0,z)
        lens=(LAMP_R,LAMP_A,LAMP_G)[k] if color==k else (PLUM,STAIN,NAVY)[k]*.49
        cylinder(p+X*2.,p-X*4.11,15.46,INK,17)
        cylinder(p-X*3.71,p-X*5.41,13.3,TRIM,16)
        disk(p-X*5.54,-X,12.41,lens,17,ref=Y)
        for j in range(8):
            u,v=(V(.0,15.88*cosd(t*22.5),15.88*sind(t*22.5))for t in (j,j+1))
            a=p+u;b=p+v
            c=b-X*(9.+v.z*.43);d=a-X*(9.+u.z*.43)
            quad(a,b,c,d,TRIM,(u+v).unit())
            quad(a,b,c,d,RUB,-(u+v).unit())
        for s in S:cap((-.0,19.61*s,z),Y*s,1.47,NUT)
    cylinder((16.,.0,.0),(21.,.0,.0),8.7,RUB,11)
    disk((21.16,.0,.0),X,6.98,(LAMP_R,LAMP_A,LAMP_G)[color],11)
    image((16.67,.0,31.),X,29.,17.,'cPanel')
    for s in S:bar((18.,13.*s,-41.),(18.,13.*s,41.),4.,3.,TRIM)
def arm(f):
    cylinder((-13.,.0,.0),(13.,.0,.0),12.,TRIM,13 if f else 6)
    box((.0,48.,.0),(16.,84.,19.),SUN,1.87 if f else .0)
    box((.0,383.,.0),(11.3,625.,14.1),IVORY,1.63 if f else .0)
    box((.0,691.,.0),(13.,9.,16.),TAR,1.31 if f else .0)
    for j in range(8):
        y=105.+j*77.
        for t in S:
            p=V(5.77*t,y,.0)
            q=[p+V(.0,dy,dz)for dy,dz in ((-21.,-6.1),(12.,-6.1),(21.,6.1),(-12.,6.1))]
            quad(*q,RED,X*t)
            if f:
                panel(p+X*(t*.089),Y*19.,Z*4.21,REF_RED,X*t)
                panel(p+V(t*.11,41.,.0),Y*26.,Z*5.16,REF_WHT,X*t)
        if f and j%2==1:
            bar((.0,y+38.,5.81),(.0,y+38.,8.21),12.,11.,TRIM)
            cover((.0,y+38.,8.6),Z,3.41,LAMP_R,True)
    if f:
        for t in S:
            image((8.16*t,44.,.0),X*t,49.,11.,'cStripe')
            for k in (14.,77.):cap((8.1*t,k,.0),X*t,2.13,NUT,True)
        for y in (82.,374.,679.):
            box((.0,y,.0),(14.,7.,16.),TRIM,.71)
            for t in S:cap((7.13*t,y,.0),X*t,1.67,ALUM)
        bar((.0,84.,-7.),(.0,692.,-7.),8.11,3.43,TAR)
def operator(f):
    # The terminal also fits atop the curb, with the concrete concealing its
    # lower stem. The control handle projects toward the approaching player.
    box((.0,.0,5.),(36.,39.,10.),IRON,1.77 if f else .0)
    box((.0,.0,48.),(21.,23.,84.),TRIM,2.43 if f else .0)
    box((.0,.0,83.),(34.,38.,13.),BLUE0,1.71 if f else .0)
    box((.0,.0,117.),(36.,49.,63.),SUN,3.11 if f else .0)
    box((.0,.0,149.),(42.,54.,6.),TRIM,1.56 if f else .0)
    box((-18.,.0,117.),(7.,45.,58.),BLUE0,1.47 if f else .0)
    image((-21.67,-8.1,119.),-X,22.8,23.,'cLever')
    image((18.13,.0,121.),X,38.,31.,'cWarning')
    for s in S:
        image((.0,s*24.61,118.),Y*s,31.,19.,'cStripe')
        cover((-22.,16.*s,139.),-X,3.84,REF_YEL if s>0 else SIGNAL_G,f)
    if f:
        for x,y in corners:cap((x*14.,y*15.,10.1),Z,2.,NUT,True)
        for s in S:
            bar((-12.,s*21.,43.),(-12.,s*21.,89.),4.,4.,IRON)
            gate=V(-23.,s*17.,88.)
            cylinder(gate-Z*3.,gate+Z*5.,2.71,TRIM,7)
            for z in (96.,136.):
                box((-19.,s*23.,z),(9.,5.3,12.),TRIM,.76)
                cylinder((-21.,s*24.,z-6.),(-21.,s*24.,z+6.),2.,NUT,8)
            box((11.,s*24.,130.),(8.7,4.61,24.),IRON,.81)
            for j in S:cap((11.,26.41*s,130.+j*7.),Y*s,1.31,ALUM)
            panel((-21.73,s*13.,99.),Y*11.,Z*5.3,TAPE,-X)
        edge([(15.,21.,102.),(21.,24.,83.),(14.,19.,69.),(12.,17.,21.),(11.,18.,11.)],1.63,CABLE,6)
        c=V(-22.,.0,138.)
        cylinder(c+X*.91,c-X*2.37,7.17,INK,15)
        disk(c-X*2.51,-X,6.31,SIGNS.uv('cGauge'),18,ref=Y)
        for t in S:handle((-21.,t*20.61,109.),(-21.,t*20.61,131.),-X,6.44,1.26,NUT)
        box((-22.,.0,96.),(4.21,33.,7.14),NAVY,.71)
        image((-24.31,.0,96.),-X,31.,6.,'cPanel')
        for j in (-1,1):
            p=V(-10.,j*16.,152.)
            cylinder(p,p+Z*5.,5.31,TRIM,10)
            cylinder(p+Z*5.,p+Z*15.,4.7,REF_YEL if j==1 else SIGNAL_G,10,3.91)
            cylinder(p+Z*14.,p+Z*16.,4.61,IRON,9)
            cap(p+Z*16.1,Z,1.11,ALUM)
    pin=V(-22.,11.,117.1)
    cylinder(pin+X*.54,pin-X*3.71,8.1,TAR,14 if f else 7)
    cylinder(pin-X*3.1,pin-X*5.31,6.77,ZINC,14 if f else 7)
    p=pin-X*5.
    q=pin+V(-8.,-10.3,1.3)
    bar(p,q,3.21,3.71,IRON,.61 if f else .0)
    cylinder(q-Y*4.,q+Y*6.,3.43,RED,13 if f else 6,bv=.61 if f else .0)
    for t in S:cap(q+Y*(1.+t*5.11),Y*t,1.61,TRIM)
def switch(f):
    m=Module('Switch',f)
    m.part('Operator')
    operator(f)
    m.save()
if __name__=='__main__':
    for f in (True,False):switch(f)
    for j,tag in enumerate(('Stop','Caution','Go')):
        m=create(tag)
        lantern(j)
        bake([m],tag,False,19,24.)
    for f in (True,False):
        tag='Gate' if f else 'GateLow'
        m=create(tag)
        arm(f)
        bake([m],tag,False,16,24.)
