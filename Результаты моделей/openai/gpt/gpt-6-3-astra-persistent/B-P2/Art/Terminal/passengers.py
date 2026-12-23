"""Public passenger area. Formed steel seats, ticket machines and interrupted queues."""
from albabase import *
SeatBlue=paint('347283',.52,.07,.29,'cloth')
Pale=paint('ccd5ca',.58,.11,.44,'cloth')
Amber=paint('df9e42',.58,.11,.44,'cloth')
Weave=paint('585848',.83,.07,.53,'cloth')
Shell=paint('4e6d79',.39,.27,.39)
Coal=paint('333737',.46,.21,.33)
Leather=paint('8e6145',.57,.11,.44,'cloth')
Wine=paint('a55742',.44,.24)
Gauge=paint('41605e',.31,.14,.24)
def sweepchair(L,y,width,style):
    # Curved pan, seat back and bright rolled front lip all share a spine.
    if L.hi:
        path=[(26.,38.),(27.,42.),(23.,46.),(16.,47.),(5.,45.),(-9.,43.),(-15.,43.),
              (-19.,46.),(-21.,53.),(-24.,76.),(-27.,84.),(-29.,87.)]
    else:path=[(25.,39.),(24.,45.),(-18.,45.),(-27.,86.)]
    x,z=v(path).T
    u=bay(-1,1,L.pick(4,2,1))[:,None]
    radius=.5*width
    t=np.linspace(0,1,len(x))
    x=x+3.1*u*u
    z=z+1.91*u*u
    p=xyz(x,radius*u*(.99-.11*np.cos(t*6.28)),z)
    n=unit(np.cross(deriv(p,0),deriv(p,1)))
    if np.mean(n[...,2])<0:n=-n
    p+=Y*y
    L.grid(p,style,N=n)
    L.grid(p-n*3.1,fade(style,.61),N=-n)
    if L.hi:
        for i,s in [(0,-1),(-1,1)]:
            L.grid([p[i],p[i]-n[i]*3.1],fade(style,.93),N=np.tile(Y*s,(2,len(path),1)))
            L.grid([p[:,i],p[:,i]-n[:,i]*3.1],LEAD,N=np.tile((-X if i==0 else Z),(2,len(u),1)))
        for j in [0,1]:
            q=v([[-21.,y-17.+34*j,39.],[-24.,y-17.+34*j,57.],[-29.,y-17.+34*j,76.]])
            L.pipe(q,1.66,STEEL,4,caps=False)
            L.pin(q[-1],1.61,4.71,STEEL,X,5)
        for z0 in [69.,72.,75.]:
            L.box((-23.+(75.-z0)*.11,y,z0),(2.21,width*.63,1.12),fade(style,.67))

def bench(L,p,count,yaw,colors=None):
    if colors is None:colors=[SeatBlue,Pale,SeatBlue,SeatBlue,Amber]
    with L.at(p,angles=(0,0,yaw)):
        length=56.*count
        L.collider((1,0,43.),(61.,length,86.))
        if L.far:
            L.box((0.,0.,42.),(51.,length,7.),colors[0])
            L.box((-22.,0.,64.),(5.,length,41.),colors[0],angles=(0,-8.,0))
            return
        L.box((0.,0.,31.),(21.,length,11.),MID)
        for s in (-1,1):
            y=(length*.5-34.)*s
            L.box((0.,y,19.),(11.,8.,33.),STEEL)
            L.box((0.,y,5.),(62.,9.,8.),STEEL,L.pick(1.37,0,0))
            if L.hi:
                for t in [-24.,24.]:L.pin((t,y,0.),6.,4.7,RUBBER,Z,5)
        for i in range(count):
            y=(i-.5*(count-1))*56.
            sweepchair(L,y,48.,colors[i%len(colors)])
        if L.hi:
            for i in range(count+1):
                y=(i-.5*count)*56.
                L.pipe([(2,y,30.),(16,y,38.),(18,y,57.),(-17,y,58.),(-22,y,43.),(-4,y,31.)],2.17,ALLOY,5)
                L.box((2,y,58.),(34.,7.,4.13),LEAD,1.44)
def luggage(L,p,yaw,style=Shell,tall=True,up=True,tag=False,block=True):
    with L.at(p,angles=(0,0,yaw)):
        h,w,d=((72.,47.,31.) if tall else (54.,39.,26.))
        if block:L.collider((0.,0.,h*.5+2.),(d+1.6,w+1.,h+4.))
        z=h*.5+5
        L.box((0.,0.,z),(d,w,h),style,L.pick(4.6,0,0))
        if L.far:return
        L.box((-2.,0.,z),(4.1,w+.83,h+.41),DARK,L.pick(.74,0,0))
        L.box((-d*.36,0.,h+6.),(4.4,18.,3.31),DARK)
        if up:
            for y in [-7,7]:
                L.rod((-d*.36,y,h+4),(-d*.36,y,103.),.94,ALLOY,L.pick(5,3,3),False)
            L.box((-d*.36,0.,102.),(4.4,18.,4.87),RUBBER,L.pick(.94,0,0))
        if L.hi:
            for s in [-1,1]:
                for t in [-1,1]:
                    p=v([s*(d*.5-6.),t*(w*.5-6.),3.8])
                    L.rod(p-Y*1.7,p+Y*1.7,3.8,RUBBER,7)
                L.box((2.1,s*w*.5,z),(4.71,4.,17.),DARK,.81)
            for y0 in np.linspace(-w*.5+8.,w*.5-8.,5):
                L.box((d*.5-.9,y0,z),(4.41,3.41,h-16.),fade(style,1.17),1.01)
            if tag:
                L.box((d*.5+2.1,4.,z+12.),(1.1,11.31,13.),WHITE,.31,angles=(8,0,0))
                L.skin((d*.5+2.87,4.,z+12.),10.,10.,'receipt')
                L.pipe([(d*.5+3,4,z+17),(d*.5,-4,h+1.),(4.,-4.,h+7.),(-9.,0.,h+7.)],.43,PAINT,4)
def cart(L,p,yaw=0):
    with L.at(p,angles=(0,0,yaw)):
        L.collider((0,0,39.),(109.,71.,78.))
        L.box((4.,0.,17.),(98.,63.,8.42),LEAD,L.pick(1.41,0,0))
        luggage(L,(20,-4,21),3.,Shell,False,False,True,False)
        luggage(L,(-15,3,21),-9.,Wine,True,False,False,False)
        if not L.far:
            for s in (-1,1):
                y=s*29.
                L.pipe([(-46,y,13.),(-44,y,64.),(-52,y,89.),(-62,y,94.)],2.44,STEEL,L.pick(6,4,3))
                L.rod((-46,y,17.),(53,y,17.),2.77,ALLOY,L.pick(6,4,3))
                L.rod((49,y,18.),(49,y,39.),2.31,STEEL,5)
                for x in [-37,39]:
                    L.rod((x,y-2.7,8.),(x,y+2.7,8.),8.,RUBBER,L.pick(9,5,4))
                if L.hi:L.rod((-45,y,61.),(3,y,17.),2.17,STEEL,6)
            L.box((-45.,0.,67.),(5.,61.,29.),TEAL)
            L.rod((49.,-29.,39.),(49.,29.,39.),2.,STEEL,6)
            L.rod((-62.,-31.,94.),(-62.,31.,94.),3.41,RUBBER,7)
            L.skin((-48.,0.,67.),26.,26.,'sail',-X)

def binunit(L,p,yaw=0,style=LEAD):
    with L.at(p,angles=(0,0,yaw)):
        L.collider(Z*42,(51.,49.,84.))
        L.box(Z*42.,(51.,48.,84.),style,L.pick(4.01,0,0))
        if L.mid:
            L.box(Z*84,(55.,51.,11.),MILK,L.pick(2.06,0,0))
            L.box(Z*6,(53.,49.,12.),RUBBER)
            L.skin((26.,0.,45),31.,31.,'cycle')
            L.box((4.,0.,89.51),(29.,31.,1.41),RUBBER,L.pick(.57,0,0))
            if L.hi:
                L.box((-19.,0.,96.),(5.41,49.,19.),MILK,1.3)
                for y in [-21.,21.]:L.box((2.,y,96.),(41.,4.7,18.),MILK,.84)
                L.box((2.,0.,106.),(47.,49.,7.41),MILK,2.14)

def machine(L,p,yaw=0):
    with L.at(p,angles=(0,0,yaw)):
        L.collider((0,0,99.),(76.,98.,198.))
        L.box((0.,0.,93.),(62.,96.,186.),TEAL,L.pick(4.41,0,0))
        L.box((0.,0.,190.),(73.,101.,16.),WHITE,L.pick(3.21,0,0))
        L.box((0.,0.,11.),(73.,101.,21.),LEAD,L.pick(2.21,0,0))
        L.box((33.,0.,119.),(12.,87.,111.),NAVY,L.pick(2.64,0,0))
        L.skin((39.41,-11.,133.),54.,54.,ink('ticket',.51))
        if L.mid:
            L.box((35.,0.,55.),(21.,67.,29.),ALLOY,L.pick(1.91,0,0))
            L.box((46.,0.,58.),(1.61,49.,13.),RUBBER)
            L.box((43.,0.,44.),(23.,62.,4.43),DARK)
            L.box((39.,27.,113.),(12.,21.,46.),STEEL,L.pick(.94,0,0))
            L.skin((45.41,27.,121.),15.,19.,'keys')
            L.box((37.,-18.,91.),(9.4,27.,4.41),RUBBER)
            L.box((35.,0.,184.),(11.,71.,5.11),GLOW)
            L.skin((31.51,0.,30.),38.,14.,'grate')
            if L.hi:
                for s in (-1,1):
                    L.skin((0.,s*48.3,136.),47.,47.,'sail',s*Y)
                    L.box((4.,47.*s,49.),(41.,4.,17.),MID)
                    L.skin((4.,49.33*s,49.),39.,15.,'grate',Y*s)
                L.pin((45.3,27.,98.),5.64,3.31,DARK,X,9)
                L.pin((48.37,27.,98.),3.33,.81,LED,X,8)
                L.box((46.,26.,139.),(7.,19.,6.),RUBBER,.84)
                L.pin((39.5,26.,161.),4.41,1.41,MID,X,8)
                L.skin((39.57,27.,79.),15.4,15.4,'qr')
                L.skin((46.81,-7.,91.),11.31,13.71,'receipt',Z,X)
                L.pin((39.8,-19.,99.),1.41,.84,LED,X,8)

def turnstile(g,center,name):
    L=g.piece(name,'Fittings','Steel')
    with L.at((697,center,0)):
        for s in [-1,1]:
            y=112*s
            L.collider((0,y,54.),(147.,31.,108.))
            L.box((0,y,54.),(143.,27.,96.),STEEL,L.pick(6.41,0,0))
            L.box((0,y,103.),(148.,30.,11.),TEAL,L.pick(3.81,0,0))
            if L.mid:
                L.box((0,y,8.),(147.,31.,15.),DARK,L.pick(1.63,0,0))
                L.box((-39.,y,111.),(46.,26.,8.),NAVY,L.pick(2.47,0,0))
                L.skin((-41.,y,115.34),21.,21.,'qr',Z,X)
                L.box((-71.,y,86.),(7.41,26.,22.74),LEAD,L.pick(1.3,0,0))
                L.skin((-75.,y,86.),16.,16.,ink('arrows',1.21),-X,-Y)
                L.box((2.,y-s*16.,54.),(96.,6.,71.),DARK)
                if L.hi:
                    L.box((3.,y-s*21.,53.),(94.,6.,64.),Gauge,2.71)
                    for x in [-19.,22.]:L.box((x,y-s*22,52),(7.,7.,59.),fade(Gauge,1.24))
                    L.rod((-9.,y,109.),(55.,y,109.),2.11,LED,6)
                    L.skin((41.,y+15.*s,73.),24.,24.,'sail',s*Y)
                    L.pin((74.,y,84.),8.11,2.41,WARN,X,7)
        if L.mid:
            for d in (-1,1):
                L.box((17.,d*151.,56.),(8.7,51.,87.),STEEL)
                L.box((11.,d*151.,68.),(11.41,51.,32.),TEAL)

def gatequeues(L):
    p=[(-394.,1061.),(-16.,1061.),(-17.,862.),(342.,859.)]
    for x,y in p:
        L.collider((x,y,49.),(12.,12.,98.))
        L.rod((x,y,0),(x,y,97.),2.74,STEEL,L.pick(8,5,3))
        if L.mid:
            L.rod((x,y,0.),(x,y,7.1),16.7,LEAD,L.pick(11,7,3))
            L.rod((x,y,81.),(x,y,98.),4.8,NAVY,L.pick(7,4,3))
    for a,b in zip(p,p[1:]):
        p0=local(a,91.);p1=local(b,91.)
        mid=(p0+p1)*.5
        L.beam(p0,p1,2.14,7.77,TEAL)
        L.collider(mid,(np.linalg.norm(p1-p0),2.71,8.1),degrees(atan2((p1-p0)[1],(p1-p0)[0])))

def till(L,p,yaw=0):
    with L.at(p,angles=(0,0,yaw)):
        L.box((0,0,3.),(23.,31.,5.41),LEAD)
        L.box((-7,0,19.),(6.11,7.,34.),STEEL)
        L.box((-5,0,31.),(8.,51.,33.),DARK,L.pick(1.44,0,0),angles=(0,-5,0))
        if L.hi:
            L.box((19.,0.,2.7),(14.,37.,4.1),DARK,.69)
            L.skin((19.,0.,4.93),32.,11.1,'keys',Z,X)
            with L.at((-5.,0.,31.),angles=(0,-5.,0)):
                L.skin((4.11,0.,0.),47.,29.,ink('ticket',.31))
                L.skin((-4.23,0.,0.),19.,19.,'sail',-X)
            L.pipe([(-7.,0.,17.),(-14.,3.,5.),(-15.,17.,1.),(-16.,29.,3.),(5.,34.,9.)],.67,RUBBER,4,samples=9)
            L.box((5.,34.,9.),(22.,15.,17.),ALLOY,1.61)
            L.box((7.,34.,18.),(14.,11.,3.61),LEAD,.41)
            L.skin((7.,34.,20.),10.,9.,'receipt',Z,X)

def ticketoffice(g):
    L=g.piece('TicketOffice','Fittings','Equipment')
    # A stone top, timber apron, three terminals and a fourth, low counter.
    with L.at((116,1263.,0),angles=(0,0,-90)):
        L.collider((0,0,54.),(83.,894.,108.))
        L.box((0,0,53.),(69.,884.,91.),CYPRESS)
        L.box((6.,0.,12.),(63.,861.,24.),LEAD)
        L.box((0,0,101.),(93.,899.,13.),WHITE,L.pick(3.14,0,0))
        L.box((43.,0.,88.),(19.,891.,11.71),TEAL)
        if L.mid:
            L.skin((36.,0.,53.),794.,38.,TILE)
            for s in (-1,1):
                L.box((2.,443.*s,48.),(73.,21.,96.),TEAL,L.pick(2.41,0,0))
                L.box((22.,166.*s,121.),(33.,7.,44.),LEAD)
            sign(L,(37.,0.,52.),238.,56.,'tickets',0,NAVY,6,2.,.14)
            if L.hi:
                for s in (-1,1):
                    for y in np.linspace(144.,404.,12):
                        L.box((41.,y*s,52.),(9.,6.41,59.),timber(L))
        for index,y in enumerate([-289.,7.,278.]):
            L.collider((0,y,128), (44.,68.,42.))
            till(L,(0,y,107.),180)
            if L.mid:
                L.box((31.,y+86.,113.),(24.,16.,11.),LEAD,L.pick(.93,0,0))
                L.skin((31.,y+86.,118.71),13.,21.,ink('keys',.11),Z,-X)
                if L.hi:
                    L.skin((27.,y-114.,107.91),12.,21.,'receipt',Z,Y)
                    L.skin((24.,y-81.,107.88),19.,23.,'lucia' if index%2==0 else 'vero',Z,-X)
                    L.rod((14.,y-64.,109.),(35.,y-63.,109.),.57,NAVY,4,False)
        if L.mid:
            for y in [-276.,3.,271.]:
                L.box((-96.,y,49.),(51.,49.,9.),NAVY,L.pick(2.16,0,0))
                L.rod((-96.,y,0),(-96.,y,49.),4.31,LEAD,6,False)
                L.rod((-96.,y,1.),(-96.,y,8.),19.,LEAD,8)
                L.box((-119.,y,77.),(7.,47.,54.),NAVY,L.pick(2.11,0,0),angles=(0,-9,0))
        for y in [-276.,3.,271.]:L.collider((-96.,y,47.),(51.,49.,94.))
    L=g.piece('QueueBelts','Fittings','Steel')
    gatequeues(L)
    L=g.piece('Machines','Fittings','Equipment')
    for y in [-587.,-449.,-311.]:machine(L,(-1359.,y,0.))
    L=g.piece('StationBench','Fittings','Equipment')
    bench(L,(-913.,-327.,0.),5,90)
    bench(L,(-913.,-402.,0.),5,-90,[Pale,Amber,Pale,SeatBlue])
    luggage(L,(-671.,-262.,0),3.,Wine)
    luggage(L,(-628.,-252.,0),-19.,Pale,False,False,True)
    binunit(L,(-1148.,-359.,0),180)
    L=g.piece('WindowBench','Fittings','Equipment')
    bench(L,(201.,-670.,0.),4,90)
    bench(L,(252.,-96.,0.),4,180)
    luggage(L,(259.,58.,0),-7.,SeatBlue,True,True,True)
    L=g.piece('NorthBench','Fittings','Equipment')
    bench(L,(-241.,611.,0.),4,-90)
    luggage(L,(-75.,591.,0),-37.,Amber,False,True,True)
    luggage(L,(-26.,621.,0),39.,Coal,True,False)
    cart(L,(-882.,77.,0.),-36)
    L=g.piece('ApronBench','Fittings','Equipment')
    bench(L,(1150.,178.,0.),5,0)
    cart(L,(1724.,557.,0.),-34.)
    binunit(L,(1164.,445.,0.),0,TEAL)
    turnstile(g,-400.,'ReaderOne')
    turnstile(g,940.,'ReaderTwo')
