"""Forno Riva. Scarred oak bread trays, a tiled oven and a flour-streaked bench."""
from carpentry import *
CRUST=orig('crust',.78,.01,.46)
DOUGH=orig('dough',.81,0,.49)
FLOUR=orig('flour',.82,.01,.41)
CHAR=paint('403934',.91,.04,.68,'metal')
FIRE=printed('ember',.84)
def bread(L,p,wide=9,long=19,h=11,turn=0,style=0,tilt=0):
    # Profiled base and ears cut into the top of a hand-shaped loaf.
    if L.far:return
    with L.at(p,angles=(tilt,0,turn)):
        n=L.pick(11,5,4)
        height=np.array([.04,.18,.61,.88,1.]) if L.hi else np.array([.06,.47,.97])
        size=np.array([.81,1.,.92,.68,.19]) if L.hi else np.array([.87,1.,.48])
        color=fade([CRUST,DOUGH,CRUST][style],L.r.uniform(.89,1.13))
        a=np.linspace(0,tau,n+1)
        x=size[:,None]*wide*np.cos(a)
        y=size[:,None]*long*np.sin(a)
        z=height[:,None]*h+.26*np.sin(1.7+x*.56)+.237*np.cos(y*.57+.3*np.sin(x))
        P=xyz(x,y,z)
        L.grid(P,color,wrap=True,shade=.77+height[:,None]*.32+np.zeros_like(z))
        L.disk(P[-1],Z,color)
        if L.hi:
            for j in spread(-long*.5,long*.5,4 if long>17. else 3):
                t=np.linspace(-1.,1.,5)
                for side in (-1,1):
                    edge=t*wide*.62
                    mid=xyz(edge,t*wide*.23+j,h*(1.025-.08*(j/(long*.55))**2-.128*t*t))
                    cut=mid+xyz(t*.11,side*(1.-t*t*.91)*long*.061,-.51+side*.21)
                    L.panel([mid,cut],DOUGH if side>0 else FLOUR,Z)
def basket(L,p,r=27,h=23,filled=True):
    with L.at(p):
        L.lathe(O,[(1.,r*.68),(h*.21,r*.74),(h,r),(h,r*.91),(h*.37,r*.76)],RATTAN,L.pick(13,8,5),caps=False)
        L.disc(Z*(h*.22),r*.81,fade(RATTAN,.66),Z,L.pick(12,7,5))
        if L.mid:
            L.latheRing(Z*h,r,1.33,RATTAN,L.pick(13,8,6))
            if L.hi:
                for z in spread(h*.21,h*.84,4):L.latheRing(Z*z,(.69+.302*z/h)*r,.81,RATTAN,10)
            if filled:
                for j in range(5 if L.hi else 3):
                    a=tau*j/5
                    bread(L,az(a)*r*.41+Z*(h*.51+20.),4.73,21.,6.1,90+degrees(a),1 if j%3 else 0,64.+j*3.)
        elif filled:L.oval(Z*h,(r*.86,r*.81,h*.81),CRUST,6,3)
def oven(L):
    with L.at((-137.,581.,0.),angles=(0,0,-90)):
        L.fixed(Z*49.,(128.,214.,98.),BRICK,3.8)
        L.box((7.,0.,99.),(162.,224.,9.),BLOCK,L.pick(2.4,0,0))
        L.collider((0.,0.,152.),(128.,208.,104.))
        L.collider((0.,0.,244.),(73.,87.,101.))
        L.loft([(97.,67.,111.),(138.,64.,104.),(180.,61.,93.),(206.,53.,71.),(224.,31.,41.)],
               BRICK,n=L.pick(16,10,6),shape=.54)
        L.box((0.,0.,256.),(68.,73.,77.),fade(BRICK,.83))
        front=71.
        with L.at((front,0.,0)):
            reveal=Panel(L,164.,104.,186.,43.,CHAR,STONE)
            if L.mid:
                reveal.skin(v([-79,-52]),104.,178.,2)
                reveal.skin(v([52,79]),104.,178.,2)
            a=np.linspace(0,pi,L.pick(14,9,6))
            p=xyz(1.,52.*np.cos(a),131.+34.*np.sin(a))
            L.face([v([1.,52.,104.]),*p,v([1.,-52.,104.])],BLACK,X)
            L.skin((1.41,0,112.),96.,14.,FIRE)
            if L.mid:
                reveal.molding(52.,131.,34.,17.,6.,BRICK,sill=104.,keystone=True,seg=L.pick(13,7,5))
                for s in (-1,1):
                    L.box((-4.,s*79,140.),(19.,21.,82.),BRICK)
                L.box((-7.,0.,99.),(31.,206.,7.),fade(BLOCK,.93))
                L.box((-7.,0.,179.),(28.,183.,14.),BRICK)
                L.sign((4.,0,202.),147.,17.,motto(L),fill=L.primary,edge=3.)
                for s in (-1,1):L.box((-9.,s*54.,194.),(22.,7.,37.),BRASS)
            if L.hi:
                L.pipe([(5.,-61.,104.),(8.,-61.,94.),(8.,61.,94.),(5.,61.,104.)],1.7,Iron,7)
                for j in range(13):
                    x=L.r.uniform(2.,6.);y=L.r.uniform(-43,44)
                    L.oval((x,y,107.),(5.,8.,4.),CHAR,6,3)
        if L.mid:
            L.box((64.,0,44.),(7.,132.,61.),CHAR,L.pick(1.54,0,0))
            for s in [-1,1]:
                L.box((69.,s*31.,44.),(6.,59.,54.),DARK)
                L.box((71.,s*11.,47.),(7.,4.,17.),ALLOY)
                if L.hi:L.skin((72.11,s*37.,39.),32.,21.,'grate')
        if L.hi:
            L.pipe([(44.,-79.,199.),(43.,-61.,219.),(27.,-51.,226.),(24.,-48.,254.)],3.71,LEAD,7)
            L.box((61.,-83.,136.),(17.,23.,31.),MID,2.)
            L.pin((70.,-83.,139.),6.17,4.2,BRASS,X,8)

def pastry(L):
    with L.at((-209.,175.,0.),angles=(0.,0.,180)):
        cabinet(L,O,304.,67.,79.,0.,L.primary,STONE,'slats')
        L.collider(Z*110.,(66.,304.,64.))
        L.box((0,0,149.),(67.,304.,7.),wood(L,.71),L.pick(1.19,0,0))
        for y in spread(-149.,149.,4):
            for x in [-28,28]:L.box((x,y,113.),(5.4,6.,68.),L.primary)
        L.box(Z*112.,(63.,302.,4.),STEEL)
        if L.mid:
            L.bar((24.,-150.,144.),(24.,150.,144.),1.81,LIGHT)
            for i,y in enumerate(spread(-98.,98.,3)):
                for j,z in enumerate([84.,117.]):
                    L.box((0.,y,z),(59.,91.,3.41),fade(TIMBER,.61))
                    L.box((31.,y,z+3.1),(5.,96.,7.),wood(L))
                    if L.hi:L.skin((33.71,y,z+3.),20.,6.,price(L,i+j))
                    count=5 if i==0 else 4
                    if L.hi:
                        for k,yy in enumerate(spread(-33.,33.,count)):
                            bread(L,(1.,y+yy,z+2.),7.14 if i!=1 else 8.67,20. if i==0 else 14.3,8.41,82.+L.r.uniform(-6.,9.),(i+j)%3)
                    else:L.oval((0.,y,z+7.),(21.,41.,7.),CRUST if i!=1 else DOUGH,7,3)
            for j in (0,1):L.box((32.,0,83.+j*32.),(5.,298.,4.7),BRASS)
            L.box((-28.,0.,110.),(2.,296.,67.),fade(L.primary,.6))
            L.sign((0.,0.,174.),129.,32.,'Title',X,L.primary,7.,2.7,.09,True)
            for y in (-49.,49.):L.box((0.,y,162.),(5.,5.,21.),MID)
        if L.hi:
            for y in [-127.,111.]:basket(L,(0.,y,153.),19.,13.,True)
            for y in [-83.,77.]:jar(L,(1.,y,153.),21.,9.,L.secondary,1)
        if L.far:
            for z in [97.,129.]:L.box((0,0,z),(56.,291.,17.),DOUGH if z>100 else CRUST)

def sacks(L,p,h,w,key):
    with L.at(p):
        L.loft([(0,w*.71,w*.71),(h*.19,w*.93,w),(h*.58,w,w*.95),
                (h*.8,w*.74,w*.82),(h*.91,w*.19,w*.2),(h,w*.29,w*.34)],
               FLOUR,L.pick(11,7,4),shape=.64)
        if L.mid:
            bottlelabel(L,v([.93,1.,.98,.93])*w,h*.446,h*.471,label(L,key),.61,.64)
            L.cap(Z*h*.89,w*.31,h*.041,ROPE)
def knead(L):
    with L.at((-163.,-410.,0.),angles=(0,0,180)):
        cabinet(L,O,219.,112.,84.,0,wood(L,.79),TIMBER,'drawers',False)
        if L.mid:
            L.box((0.,46.,85.),(93.,74.,2.17),FLOUR)
            L.bar((0.,14.,94.),(0.,75.,94.),3.71,wood(L),True)
            L.bar((0.,24.,94.),(0.,65.,94.),7.6,wood(L,1.24),True)
            bread(L,(27.,47.,86.),9.,17.,6.7,12.,1)
            bread(L,(24.,-1.,85.),8.,17.,7.,14.,1)
            for i in [0,1]:sacks(L,(-31.,-77.+51*i,85.),61.-13*i,21.,i)
            card(L,(51.,49.,84.),2)
        if L.hi:
            L.lathe((26.,-67.,85.),[(0,11.),(3.,16.),(8.,18.),(19.,21.),(18.,19.),(11.,16.)],ALLOY,15,caps=False)
            L.oval((26.,-67.,100.),(18.,18.,4.71),FLOUR,9,4)
            L.bar((29.,-72.,99.),(17.,-81.,124.),3.7,wood(L),True)

def bakery(g):
    L=g.piece('Hearth',material='Concrete')
    oven(L);g.light('Hearth',(-139.,435.,133.),236.,True)
    L=g.piece('Pastry')
    pastry(L)
    L=g.piece('Work')
    knead(L)
    L=g.piece('Till')
    cabinet(L,(-168.,-51.,0.),137.,76.,94.,90.,L.primary,STONE,'slats')
    terminal(L,(-166.,-53.,94.),-90.)
    if L.hi:
        L.plate((-123.,-61.,94.71),12.,21.,'receipt',19.)
        jar(L,(-209.,-41.,94.),19.,9.,L.secondary,2)
    L=g.piece('Racks')
    rack(L,(-405.,-37.,0.),203.,42.,183.,0,4)
    L=g.piece('Mural')
    L.fixed((-406.,178.,96.),(41.,191.,192.),wood(L,.69),1.71)
    L.sign((-381.,178.,133.),182.,111.,'Mural',fill=L.trim,depth=7.)
    if L.mid:
        for i in [-1,1]:L.box((-381.,178.+i*91.,67.),(11.,14.,126.),L.primary)
        L.sign((-382.,178.,39.),139.,23.,motto(L),fill=L.primary)
    L=g.piece('Loaves',parent='BayC')
    shelf(L,(-43.,204.,0.),261.,48.,178.,180.,4,wood(L),wood(L),False,False,False)
    with L.at((-43.,204.,0.),angles=(0,0,180)):
        if L.mid:
            for j,z in enumerate(spread(9.,174.,5)[:-1]):
                for i,y in enumerate(spread(-98.,98.,4)):
                    if i==1 and j==2:continue
                    if L.hi:
                        crate(L,(1.,y,z+2),58.,41.,14.)
                        for k in (-1,0,1):bread(L,(0.,y+k*16.,z+12.),7.91,17.,9.1,87.,(j+i)%2)
                    else:L.box((0.,y,z+14.),(36.,53.,21.),DOUGH)
                    if i%2==0:L.skin((24.41,y,z),16.,6.,price(L,i+j))
    L=g.piece('Stoop')
    with L.at((55.,-521.,-13.),angles=(0,0,-3.)):
        L.collider((0.,0.,62.),(72.,172.,124.))
        cabinet(L,O,163.,59.,64.,0,TIMBER,wood(L),'planks',False)
        for i,y in enumerate(spread(-51.,51.,3)):basket(L,(0.,y,65.),23.,27.,True)
        card(L,(26.,21.,64.),1)
    g.lootAt(-382.,-353.,1.)
    g.lootAt(-104.,418.,1.)
    g.lootAt(-402.,385.,1.)
