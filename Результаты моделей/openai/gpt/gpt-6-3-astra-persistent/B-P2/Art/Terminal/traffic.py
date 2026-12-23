"""Covered car lane with open barrier, height limit and small ticket booth."""
from albabase import *
def awning(g):
    L=g.piece('Drive','Roof','Steel','LanePiers')
    a=-1670.;b=1120.
    y=bay(-1958.,-994.,L.pick(18,9,5))
    def cap(z):
        f=(z+1476.)/482.
        return 511.+137.*np.maximum(0.,1.-f*f)**.84
    z=cap(y)
    for i in range(L.pick(6,3,1)):
        x=bay(a,b,L.pick(6,3,1))[i:i+2,None]
        p=xyz(x,y,z)
        L.grid(p+Z*37,ROOF,flip=True)
        L.grid(p,CYPRESS)
    for x,s in [(a,1),(b,-1)]:
        L.stripbox(xyz(x,y,z-15.),Z*55.,X*27.*s,WHITE)
        if L.mid:
            L.stripbox(xyz(x-s*2.7,y,z-5.),Z*8.,X*7.31*s,NAVY)
            L.stripbox(xyz(x+s*54.,y,z-17.),Z*23.,X*18.*s,STEEL)
    for s in (-1,1):
        L.stripbox(xyz([a,b],-1476.+482*s,491),Z*58.,-Y*s*23.,WHITE)
    for lo,hi in zip(bay(-1958.,-994.,5)[:-1],bay(-1958.,-994.,5)[1:]):
        z0,z1=cap(v([lo,hi]))
        L.collider(((a+b)*.5,.5*(lo+hi),(z0+z1)*.5+17.),(hi-lo,b-a,46),90,(z1-z0)/(hi-lo))
    if L.mid:
        for i in range(10):
            yy=-1893.+92.61*i
            L.rod((a,yy,cap(yy)+39.),(b,yy,cap(yy)+39.),3.71,STEEL,L.pick(5,3,3),False)
        for x in [-1478.,-626.,168.,836.]:
            L.stripbox(xyz(x-21.,y,z-36.),Z*42.,X*42.,CAST)
        for yy in (-1731.,-1250.):
            for x in (-1133.,-338.,577.):
                L.box((x,yy,cap(yy)-21.),(311.,14.,43.),LEAD,L.pick(1.11,0,0))
                L.box((x,yy,cap(yy)-44.),(306.,9.,6.41),GLOW)
    L=g.piece('LanePiers')
    for x in [-1478.,-626.,168.,836.]:
        for y in [-1908.,-1044.]:
            baypole(L,(x,y,0),509.,42.)
            if L.mid:
                d=1. if y<-1480 else -1.
                L.beam((x,y,321.),(x,y+151.*d,571.),34.,36.,WHITE,L.pick(2.07,0,0))
                L.box((x,y,54.),(54.,56.,101.),SAFFRON,L.pick(2.97,0,0))
                if L.hi:
                    for z in [24.,57.,88.]:L.box((x,y,z),(56.,58.,11.1),DARK)
    L=g.piece('Clearance','Fittings','Steel','Drive')
    with L.at((-1585.,LANE,523.),angles=(0,0,180)):
        L.collider((6.,0.,0.),(19.,774.,121.))
        L.box((0.,0.,-37.),(14.,783.,52),WHITE)
        L.skin((7.41,0.,-37.),777.,47.,'stripes')
        sign(L,(0.,0.,28.),249.,116.,'clearance',0,LEAD,18.,2.,.06,dual='vehicles')
        if L.mid:
            for yy in [-375.,-112.,112.,375.]:
                L.rod((0,yy,-37.),(0,yy,89. if abs(yy)>200 else 131.),3.44,LEAD,5)
            if L.hi:
                for s in [-1,1]:
                    L.box((0.,s*331.,-33.),(21.,49.,23.),LEAD,1.66)
                    L.pin((11.,s*331.,-33.),9.61,4.87,CANDLE,X,9)
    L=g.piece('Queue','Fittings','Steel','Drive')
    with L.at((1011.,LANE,518.)):
        L.collider((0.,0.,0.),(31.,318.,116.))
        sign(L,O,279.,116.,'vehicles',0,NAVY,18,3,.14,dual='vehicles')
        if L.mid:
            for yy in (-119.,119.):L.rod((0,yy,37.),(0,yy,128.),3.61,MID,6,False)

def booth(g):
    L=g.piece('Kiosk','Fittings','Steel')
    with L.at((-1061.,-1009.,0.),angles=(0,0,-90)):
        L.collider((0,0,137.),(157.,291.,274.))
        L.box((0.,0.,52.),(157.,291.,104.),TEAL,L.pick(4.14,0,0))
        L.box((0.,0.,179.),(139.,273.,149.),DARKGLASS)
        L.box((0.,0.,264.),(177.,318.,29.),WHITE,L.pick(3.13,0,0))
        if L.mid:
            for s in (-1,1):
                for b in (-1,1):L.box((72*s,137*b,174.),(16.,21.,157.),MILK)
                L.box((74.*s,0.,174.),(11.,9.,152.),STEEL)
                L.box((0.,139.*s,174.),(8.,11.,152.),STEEL)
                L.skin((0,147.*s,57.),67.,66.,'sail',Y*s)
            L.box((0.,0.,108.),(168.,303.,13.),STEEL)
            L.box((0.,0.,269.),(181.,322.,11.),TEAL)
            L.box((0.,0.,12.),(162.,296.,19.),LEAD)
            L.box((91.,0.,116.),(38.,177.,11.),LEAD)
            L.box((88.,19.,156.),(23.,37.,52.),MID)
            L.skin((99.53,19.,166.),33.,24.,'ticket')
            L.skin((99.71,19.,144.),29.,19.,'keys')
            sign(L,(93.,0.,252.),199.,48.,'vehicles',0,TEAL,8,2,.19)
            if L.hi:
                for i in range(14):L.box((80.,(i-6.5)*18.,61.),(3.41,3.8,79.),fade(TEAL,.81))
                L.box((97.,-87.,157.),(23.,31.,53.),MID,2.1)
                L.skin((109.,-87.,164.),24.,24.,'qr')
                L.pin((109.,-87.,145.),3.87,1.1,LED,X,6)
                for s in (-1,1):
                    L.skin((70.1,66.*s,175.),115.,127.,GLASS)
                    L.skin((74.,115.*s,175.),5.7,126.,STEEL)
    # The arm stands upright for through traffic.
    L=g.piece('Barrier','Fittings','Steel')
    with L.at((-713,-1850.,0.)):
        L.box((0.,-19.,12.),(78.,71.,23.),CAST,L.pick(4.3,0,0))
        L.box((0.,-16.,67.),(49.,54.,117.),SAFFRON,L.pick(3.71,0,0))
        L.box((0.,-16.,131.),(56.,58.,18.),DARK,L.pick(2.14,0,0))
        L.box((23.,0.,296.),(14.,16.,362.),PAINT)
        L.collider((0.,-13.,65.),(72.,62.,131.))
        L.collider((23.,0.,306.),(14.,16.,358.))
        if L.mid:
            L.rod((-28.,0.,115.),(34.,0.,115.),18.7,LEAD,L.pick(12,7,5))
            L.pin((34.,0.,115.),11.21,6.17,STEEL,X,8)
            L.pin((-28.,0.,115.),11.21,6.17,STEEL,-X,8)
            for i in range(8):
                L.box((23.,0.,143.+i*44.),(15.7,17.4,19.1),TERRA)
            L.rod((0.,-32.,124.),(0.,-32.,227.),5.67,STEEL,L.pick(8,5,4))
            L.box((0.,-31.,221.),(27.,29.,62.),LEAD,L.pick(3.17,0,0))
            for z,c in [(207.,LED),(234.,fade(TERRA,.74))]:
                L.pin((-14.,-31.,z),10.11,4.11,c,-X,10)
                if L.hi:
                    L.box((-22.,-31.,z+11.),(22.,25.,3.8),DARK)
                    L.latheRing((-17.,-31.,z),10.71,1.87,MID,12,axis=X)
def traffic(g):
    awning(g)
    booth(g)
