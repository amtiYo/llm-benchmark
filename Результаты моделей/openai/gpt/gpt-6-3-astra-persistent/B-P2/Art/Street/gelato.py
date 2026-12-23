"""Gelateria Sole. Fluted steel, bentwood stools and hand-folded sorbet."""
from carpentry import *
CHOC=orig('fudge',.48,.01,.28)
FRAGOLA=orig('fruit',.54,.02,.28)
MILKY=orig('scoop',.47,.01,.27)
PISTACCHIO=paint('aecb91',.57,.02,.31,'scoop')
AMARENA=paint('c85d60',.59,.01,.31,'scoop')
MANGO=paint('f9bd56',.54,.02,.29,'scoop')
AQUA=paint('84bfb6',.4,.21,.23)
POPPY=paint('ca654d',.5,.18,.27)
WAFER=orig('wafer',.77,.01,.36)
FLAVOURS=[MILKY,PISTACCHIO,CHOC,FRAGOLA,MANGO,AMARENA]
def pot(L,p,i,r=6.7,h=12.,filled=False):
    if L.far:return
    with L.at(p):
        L.lathe(O,[(0.,r*.68),(h*.89,r),(h,r*.94)],AQUA if i%2 else IVORY,L.pick(11,7,5))
        if L.hi:
            L.latheRing(Z*h,r,.74,IVORY,11)
            bottlelabel(L,r*.93,h*.45,h*.63,'SoleIcon',.69)
            if filled:
                L.oval(Z*h,(r*.86,r*.92,r*.77),FLAVOURS[i%6],9,5)
                L.bar((0.,-r*.41,h),(0.,-r*.91,h+13.41),.87,POPPY)
def cones(L,p,count=3,r=5.1,h=21.):
    if L.far:return
    with L.at(p):
        L.lathe(O,[(0.,r*.07),(h,r),(h,r*.89),(h*.39,r*.32)],WAFER,L.pick(9,5,4),caps=False)
        if L.hi:
            for j in range(count):
                with L.at(Z*(h+j*2.7)):
                    L.lathe(O,[(-3,r*.73),(0.,r),(0.,r*.8),(-1.,r*.69)],WAFER,9,caps=False)
                    L.disc(-Z*1.1,r*.77,fade(WAFER,.61),Z,8)
def holder(L,p):
    with L.at(p):
        L.box(Z*4.,(21.,47.,8.),AQUA,L.pick(1.34,0,0))
        L.box(Z*12.,(21.,47.,3.),STEEL)
        for y in [-21.,21.]:L.box((0,y,9.),(13.,4.,6.),MID)
        if L.mid:
            for i,y in enumerate(spread(-15.,15.,3)):cones(L,(0.,y,5.),4+i%2)
def tray(L,p,w,d,flavor):
    style=FLAVOURS[flavor%len(FLAVOURS)]
    with L.at(p):
        L.box(Z*4.,(d,w,8.),ALLOY,L.pick(1.74,0,0))
        if L.far:return
        u,t=np.meshgrid(np.linspace(-.9,.9,L.pick(11,4,3)),np.linspace(-.9,.9,L.pick(13,5,3)))
        ripple=(.24+.76*np.sin(4*pi*u+2.41*t+flavor)**2)*1.61
        top=7.8+3.1*(1.-t*t)*(1.-u*u)+ripple+L.r.uniform(-.31,.11)
        L.panel(xyz(u*d*.49,t*w*.49,top),style,Z)
        for side in (-1,1):
            L.box((0.,w*.47*side,7.),(d,1.14,4.14),ALLOY)
            L.box((d*.47*side,0.,7.),(1.14,w,4.14),ALLOY)
        if L.hi and flavor%3!=0:
            for j in range(7):
                x=L.r.uniform(-.28,.28)*d;y=L.r.uniform(-.34,.34)*w
                L.box((x,y,11.67),(1.4,2.1,1.33),CHOC if flavor%2==0 else PISTACCHIO,angles=(21*j,j,64*j))
def coldcase(L):
    with L.at((-192.,198.,0.),angles=(0,0,180)):
        w=301.
        L.collider(Z*61.,(96.,w,121.))
        L.box(Z*37.,(94.,w,74.),AQUA,L.pick(5.41,0,0))
        L.box(Z*73.,(99.,w+5.,8.),ALLOY,L.pick(2.17,0,0))
        if L.mid:
            L.box(Z*6.,(96.,w+2.,12.),MID)
            for i in [0,1]:
                L.box((48.,0.,14.+i*47.),(5.,w+3.,7.),IVORY)
                L.box((51.,0.,14.+i*47.),(1.6,w+3.,2.),BRASS)
            L.sign((52.,0.,38.),246.,29.,'Title',X,IVORY,7.,2.4,.17)
            if L.hi:
                for s in [-1,1]:
                    L.box((0.,s*151.,46.),(86.,4.,42.),POPPY,L.pick(1.41,0,0))
                    L.disc((8.,s*153.31,46.),18.7,printed('SoleIcon'),Y*s,18)
        for j,y in enumerate(spread(-126.,126.,8)):
            for s in [-1,1]:
                tray(L,(21.*s,y,77.),34.,39.,j+2*s)
            if L.hi:card(L,(42.,y,82.),j,0.)
        # Curled chrome hoops support a clear, open viewing area.
        for y in spread(-148.,148.,4):
            path=[(47.,y,76.),(46.,y,94.),(34.,y,115.),(14.,y,126.),(-33.,y,127.),(-39.,y,119.),(-38.,y,76.)]
            L.pipe(path,2.71,ALLOY,L.pick(8,5,4),samples=L.pick(15,8,7))
        L.box((-7.,0.,126.),(51.,w+3.,6.),STONE,L.pick(1.1,0,0))
        if L.mid:
            L.bar((47.,-151.,98.),(47.,151.,98.),2.46,ALLOY)
            L.box((14.,0.,119.),(7.,w,6.),ICELED)
            for s in [-1,1]:
                holder(L,(-5.,119.*s,129.))
                for j in range(3):pot(L,(-4.,(54.+18*j)*s,129.),j,7.,12.,j!=0)
            L.sign((0.,0.,151.),78.,38.,'Menu',X,L.primary,7.,1.61,.14,True)
def bistro(L,p,yaw=0):
    with L.at(p,angles=(0,0,yaw)):
        L.collider(Z*38.,(69.,69.,76.))
        L.pin(O,24.,5.,MID,Z,L.pick(11,7,5))
        L.pin(Z*3.,4.7,67.,STEEL,Z,L.pick(11,7,5))
        L.pin(Z*72.,35.,6.1,STONE,Z,L.pick(17,9,6))
        if L.mid:
            L.latheRing(Z*73.,35.,1.26,BRASS,16)
            pot(L,(8.,12.,78.),1,7.,13.,True)
            L.plate((11.,-12.,78.24),16.,23.,'receipt',19.)
            L.box((-14.,0.,86.),(7.,23.,16.),LEAD,L.pick(2.,0,0))
            L.box((-14.,0.,91.),(8.17,19.,14.),IVORY,L.pick(1.1,0,0))
def stool(L,p,yaw=0,back=True):
    with L.at(p,angles=(0,0,yaw)):
        L.collider(Z*23.,(38.,38.,46.))
        L.pin(Z*43.,21.,6.,POPPY,Z,L.pick(13,7,5))
        if L.mid:
            for sign in (-1,1):
                for i in (-1,1):L.bar((i*16.,sign*14.,0.),(i*9.,sign*11.,43.),1.81,ALLOY,True)
            L.latheRing(Z*14.,18.,1.46,ALLOY,12)
        else:L.pin(Z*1.,7.,43.,MID,Z,5)
        if back:
            L.pipe([(-18.,-14.,6.),(-17.,-17.,49.),(-24.,-16.,77.),
                    (-23.,12.,77.),(-17.,17.,49.),(-17.,14.,6.)],2.14,MID,L.pick(8,5,4),samples=L.pick(17,9,7))
            L.box((-24.,0.,71.),(8.,39.,16.),POPPY,L.pick(3.71,0,0))
def machine(L,p):
    with L.at(p):
        L.fixed(Z*46.,(47.,97.,91.),STEEL,2.)
        L.box((23.,0.,47.),(7.,95.,87.),IVORY,L.pick(1.41,0,0))
        L.box((24.,0.,31.),(8.,94.,49.),L.secondary)
        L.box((32.,0.,9.),(24.,94.,6.),ALLOY)
        if L.mid:
            for i,y in enumerate(spread(-28.,28.,3)):
                L.pin((24.,y,61.),12.,4.21,MID,X,L.pick(11,7,5))
                L.pin((25.,y,61.),9.7,4.71,FLAVOURS[i*2],X,L.pick(11,7,5))
                L.pin((34.,y,49.),5.,9.,LEAD,-Z,7)
                L.pipe([(24.,y,46.),(34.,y,46.),(43.,y,67.)],1.74,DARK,5)
                L.oval((43.,y,67.),(2.61,2.61,5.),BLACK,8,4)
                pot(L,(31.,y,13.),i,6.,11.)
            L.skin((27.81,0.,82.),62.,11.,motto(L))
        if L.hi:
            L.skin((31.,0.,12.19),78.,17.,'grate',Z,X)
            for y in [-36.,36.]:L.pin((29.,y,82.),2.74,.61,SCREEN,X,9)
def sidewalk(L):
    # Hand-made painted advertising sculpture on a concrete pedestal.
    with L.at((63.,357.,-13.)):
        L.collider(Z*71.,(73.,73.,142.))
        L.cap(O,36.,8.,STEEL)
        L.cap(Z*7.,24.,16.,AQUA)
        L.lathe(Z*17.,[(0.,6.),(57.,26.),(64.,27.)],WAFER,L.pick(15,9,6))
        for i,(x,y,z) in enumerate([(0.,-12.,91.),(0.,13.,89.),(0.,1.,118.)]):
            L.oval((x,y,z),(25.,24.,23.),(PISTACCHIO,FRAGOLA,MILKY)[i],L.pick(14,9,5),L.pick(9,5,3))
        if L.mid:
            L.latheRing(Z*79.,26.5,2.11,SAND,14)
            L.pin((13.,0.,44.),12.,7.,POPPY,X,12)
            L.disc((20.24,0.,44.),11.71,printed('SoleIcon'),X,13)
            L.oval((0.,0.,139.),(7.41,7.41,7.4),RED,9,5)
            if L.hi:
                L.pipe([(0.,0.,141.),(0.,-1.,150.),(0.,-9.,154.)],1.17,Green,5)
                for j in range(4):L.latheRing(Z*(21.+j*14.),8.+j*5.,1.11,SAND,12)
def gelato(g):
    L=g.piece('Gelati',material='Steel')
    coldcase(L)
    L=g.piece('Cassa')
    cabinet(L,(-166.,-14.,0.),134.,84.,98.,90.,AQUA,STONE,'tile')
    terminal(L,(-179.,-9.,98.),-90.)
    if L.mid:
        holder(L,(-126.,-19.,98.))
        L.plate((-136.,14.,98.47),14.,14.,'receipt',117.)
    L=g.piece('Tables')
    bistro(L,(-176.,-441.,0.),171.)
    stool(L,(-181.,-515.,0.),83.)
    stool(L,(-199.,-367.,0.),-77.)
    L=g.piece('Service',parent='BayD')
    cabinet(L,(-53.,493.,0.),243.,53.,83.,0.,L.secondary,STONE)
    if L.mid:
        holder(L,(11.,469.,91.))
        holder(L,(11.,543.,91.))
        L.sign((45.,510.,51.),221.,31.,'Title',X,IVORY,5.,1.91,.094)
        for i in range(3):pot(L,(12.,411.+i*13.,91.),i,4.7,11.,True)
        L.box((1.,510.,187.),(36.,240.,9.),POPPY)
        L.box((8.,510.,181.),(22.,227.,4.7),LIGHT)
    L=g.piece('Dairy',material='Steel')
    with L.at((-154.,593.,0.),angles=(0,0,-90)):
        cabinet(L,O,126.,89.,91.,0.,AQUA,STONE,'tile')
        machine(L,(-9.,0.,91.))
    L=g.piece('Menu',parent='BayC')
    with L.at((-39.,183.,0.),angles=(0,0,180)):
        cabinet(L,O,207.,41.,79.,0.,AQUA,STONE)
        L.fixed((-12.,0.,144.),(13.,199.,149.),L.secondary,1.41)
        L.sign((-2.,0.,151.),189.,111.,'Menu',X,IVORY,7.,2.)
        if L.mid:
            for j in range(8):jar(L,(9.,20.*(j-3.5),79.),21.+4.*(j%3),6.7,FLAVOURS[j%6],j)
    L=g.piece('Tiles')
    with L.at((-406.,-41.,0.)):
        cabinet(L,O,263.,44.,81.,0.,POPPY,STONE,'tile')
        L.fixed((-14.,0.,145.),(17.,259.,135.),AQUA,1.71)
        L.sign((-1.,0.,146.),238.,121.,'Mural',X,IVORY,11.,2.)
        if L.mid:
            for j in [-1,1]:holder(L,(14.,83.*j,81.))
            L.sign((0.,0.,217.),231.,22.,motto(L),fill=L.primary)
    L=g.piece('Pavement')
    sidewalk(L)
    L=g.piece('Bench',front=True)
    with L.at((54.,-484.,-13.)):
        L.fixed(Z*22.,(61.,206.,43.),AQUA,3.7)
        L.box(Z*45.,(64.,207.,12.),POPPY,L.pick(3.74,0,0))
        L.box((-26.,0.,71.),(13.,207.,44.),POPPY,L.pick(3.71,0,0),angles=(0,-6,0))
        if L.mid:
            for s in [-1,1]:
                L.box((0.,s*103.,62.),(63.,7.,20.),IVORY,L.pick(1.8,0,0))
                L.box((0.,s*83.,45.),(71.,2.61,10.),L.secondary)
            L.plate((4.,27.,51.14),22.,29.,'SolePoster',-12.)
    g.lootAt(-382.,-352.,1.)
    g.lootAt(-173.,443.,1.)
    g.lootAt(-397.,333.,1.)
