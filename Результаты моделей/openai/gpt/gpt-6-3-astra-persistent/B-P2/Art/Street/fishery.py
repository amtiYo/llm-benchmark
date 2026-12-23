"""Pescheria Cala. Silver bream, shaved ice, zinc counters and lobster pots."""
from carpentry import *
from market import scale,lemon
BREAM=orig('silver',.29,.23,.09)
TROUT=orig('salmon',.39,.11,.14)
ICE=orig('ice',.27,.13,.11)
NET=orig('net',.74,.01,.46)
FIN=paint('506a71',.27,.16,.13)
def bream(L,p,yaw=0,sc=1.,rose=False):
    # A fish resting on its flank. +X points towards the head.
    if L.far:return
    with L.at(p,angles=(0,0,yaw)):
        tint=paint('f1b3a4',.31,.11,.17,'silver') if rose else BREAM
        rows=[(-16.,1.1,.81),(-12.,2.2,1.3),(-7.,4.7,2.4),(0.,6.1,3.8),
              (6.,5.7,3.7),(10.,4.4,2.81),(14.,2.4,1.46),(16.,.7,.67)]
        if L.low:rows=rows[::2]+rows[-1:]
        x,y,z=v(rows).T
        a=np.linspace(0,tau,L.pick(10,6,4)+1)
        spine=.81*np.cos(.21*x)
        Q=xyz(x[:,None],y[:,None]*np.cos(a)+spine[:,None],z[:,None]*np.sin(a))
        uv=np.stack(np.meshgrid(.5+.5*np.cos(a),.499+.029*x),axis=-1)[...,::-1]
        normal=unit(xyz(-np.gradient(y)[:,None],np.cos(a)*1.3,np.sin(a)*1.6))
        L.grid(Q*sc,tint,N=normal,wrap=True,uv=uv)
        L.disk(Q[0]*sc,-X,tint)
        L.disk(Q[-1]*sc,X,tint)
        for s in (-1,1):
            t=v([[-14.,-.46,0],[-21.,s*4.61,.3],[-19.47,.24,.9],[-14.,-.8,.29]])
            L.face(t*sc,FIN,Z)
        if L.hi:
            t=v([[-10.,1.4,.4],[-7.,6.1,.6],[2.,8.17,.54],[4.,6.,.6],[5.,.5,.9]])
            L.face(t*sc,FIN,Z)
            L.face(v([[6.,1.61,3.7],[-2.,4.31,3.1],[-1.,2.61,3.5]])*sc,ALLOY,Z)
            eye=v((10.6,1.1,2.82))*sc
            L.disc(eye,1.53*sc,BRASS,Z,8)
            L.disc(eye+Z*.09,.86*sc,BLACK,Z,7)
            L.disc(eye+Z*.14+X*.31,.31*sc,IVORY,Z,5)
            L.pipe(v([(8.,-3.,2.),(7.,-1.,3.71),(7.41,2.,3.61),(8.,3.17,2.01)])*sc,.14,FIN,4,caps=False)
def bed(L,p,w,d,qty,rose=False,style=0):
    with L.at(p,angles=(0,8.,0)):
        L.box(Z*4.,(d,w,8.),STEEL,L.pick(1.41,0,0))
        L.box(Z*7.,(d-4.,w-4.,5.),ICE,L.pick(1.79,0,0))
        if L.far:return
        for sign in (-1,1):
            L.box((0.,sign*w*.5,4.),(d,2.,12.),ALLOY)
            L.box((sign*d*.5,0.,4.),(2.,w,11.),MID)
        if L.hi:
            for j in range(42 if w>69 else 24):
                x=L.r.uniform(-d*.47,d*.47);y=L.r.uniform(-w*.47,w*.47)
                L.box((x,y,9.1),(L.r.uniform(2,5.6),4.,2.77),ICE,angles=(j*31,12*j,17*j))
        for i,y in enumerate(spread(-w*.5+11,w*.5-11,qty)):
            if style==0:
                bream(L,(-3.,y,12.),178.+L.r.uniform(-12.,12.),1.19,rose)
            elif style==1:
                bream(L,(0.,y,12.),27.+L.r.uniform(-11.,12.),1.37,rose)
            else:
                for x in [-15.,11.]:
                    L.oval((x,y,11.),(11.,8.,3.11),TROUT,9,4,.79)
                    if L.hi:L.oval((x,y,13.21),(3.8,1.41,.84),BREAM,5,3)
        if L.hi:
            card(L,(d*.42,0.,9.),style+rose)
            for s in [-1,1]:lemon(L,(d*.4,s*(w*.5-9.),12.),L.r.uniform(-30.,30.),4.41,0)
def fishcase(L):
    with L.at((-192.,229.,0.),angles=(0,0,180)):
        cabinet(L,O,360.,89.,77.,0,L.secondary,STEEL,'tile')
        L.collider((0.,0.,102.),(89.,356.,51.))
        for i,y in enumerate(spread(-133.,133.,4)):
            bed(L,(0.,y,78.),84.,78.,4 if i<3 else 3,i==2,[0,1,0,2][i])
        for s in (-1,1):
            L.box((0.,s*179.,88.),(89.,6.,23.),L.primary)
        L.box((-44.,0.,115.),(5.,358.,72.),L.secondary)
        L.box((-44.,0.,149.),(15.,362.,14.),IVORY)
        if L.mid:
            L.box((-37.,0.,143.),(9.,343.,7.),ICELED)
            for j in range(8):
                y=-149.+j*44.
                L.box((44.,y,81.),(6.,41.,9.),NAVY)
                L.skin((47.1,y,81.),23.,9.,price(L,j))
        if L.hi:
            L.bar((44.,-181.,59.),(44.,181.,59.),2.77,ALLOY,True)
            for s in [-1,1]:
                L.box((-17.,s*169.,111.),(11.,7.,37.),MID)
                L.beam((-35.,s*169.,147.),(9.,s*169.,102.),4.41,5.27,MID)
def cooler(L,p,w,h,yaw=0):
    with L.at(p,angles=(0,0,yaw)):
        L.fixed(Z*h*.5,(66.,w,h),STEEL,2.27)
        L.box((31.,0,h*.5),(11.,w-4.,h-6.),L.primary,L.pick(1.37,0,0))
        if L.mid:
            for i,y in enumerate(spread(-w*.25,w*.25,2)):
                L.box((36.,y,h*.49),(8.,w*.47,h-46.),IVORY,L.pick(1.14,0,0))
                L.box((44.,(-1)**(1-i)*11.,h*.46),(8.,6.,53.),fade(ALLOY,.83),L.pick(1.7,0,0))
            L.skin((37.,0.,h-12.),w-12.,19.,'grate')
            L.skin((37.,0.,11.),w-14.,14.,'grate')
            if L.hi:
                L.sign((42.,-w*.236,h*.71),33.,42.,'Poster',edge=2.)
                L.leaflet((40.21,w*.23,h*.66),29.,29.,'mail',1)
                L.pin((41.,w*.35,22.),1.61,.51,LED,X,5)
def pot(L,p,yaw=0):
    with L.at(p,angles=(0,0,yaw)):
        h=47.;r=31.
        L.collider(Z*h*.5,(r*2.,r*2.,h))
        L.lathe(O,[(1.,r),(14.,r),(42.,r*.86),(47.,r*.71),(47.,r*.33),(26.,r*.21)],NET,L.pick(13,9,6),caps=False)
        if L.mid:
            for z,k in [(2.,1.),(41.,.87),(47.,.72),(47.,.316)]:
                L.latheRing(Z*z,k*r,1.74,ROPE,14)
            if L.hi:
                for a in range(6):
                    d=az(a*pi/3)
                    L.bar(d*r+Z*2.,d*r*.82+Z*42.,1.77,MID)
                L.pipe([(22.,-18.,2.),(25.,-23.,27.),(23.,-19.,43.),(12.,-7.,53.),(-11.,7.,53.)],1.27,ROPE,6,samples=6)
def boxes(L,p,n=3):
    with L.at(p):
        L.collider(Z*(13.*n),(55.,79.,26.*n))
        for j in range(n):
            with L.at(Z*(26.*j),angles=(0,0,(j*7)%11-5)):
                L.box(Z*13.,(53.,77.,25.),fade(IVORY,.83+.14*(j%2)),L.pick(1.67,0,0))
                L.box(Z*23.,(57.,81.,4.),fade(CYAN,.93))
                if L.mid:
                    for m in (-1,1):L.box((m*26.,0.,15.),(3.41,21.,6.4),LEAD)
                if L.hi:
                    L.leaflet((27.,-23.,11.),19.,13.,'receipt',-3)
                    L.box((0.,19.,13.),(57.,7.,26.),L.primary)
def monger(g):
    L=g.piece('Ice',material='Steel')
    fishcase(L)
    L=g.piece('Locker',material='Steel')
    cooler(L,(-182.,-421.,0.),162.,206.,180.)
    L=g.piece('Scales')
    with L.at((-184.,-12.,0.),angles=(0,0,-90)):
        cabinet(L,O,113.,87.,92.,0.,L.secondary,STONE,'tile')
        scale(L,(-6.,-26.,92.));terminal(L,(2.,28.,92.))
        if L.hi:L.plate((22.,-32.,93.),12.,21.,'receipt',4)
    L=g.piece('Street',parent='BayC')
    cabinet(L,(-43.,170.,0.),267.,41.,76.,0,L.primary,STONE)
    for i,y in enumerate(spread(86.,254.,3)):
        with L.at((13.,y,79.)):
            bed(L,O,77.,51.,3,i==2,i)
    L.collider((13.,170.,91.),(52.,260.,27.))
    if L.mid:
        L.sign((42.,170.,56.),217.,32.,motto(L),fill=L.primary,edge=3.)
        L.box((14.,37.,117.),(11.,8.,89.),L.secondary)
        L.box((14.,306.,117.),(11.,8.,89.),L.secondary)
        L.box((19.,171.,160.),(28.,274.,14.),L.primary)
        L.box((19.,171.,152.),(17.,246.,4.),ICELED)
    L=g.piece('Tiles')
    L.fixed((-405.,0.,89.),(37.,324.,178.),L.secondary,2.)
    L.sign((-382.,-77.,112.),157.,99.,'Menu',depth=6.,edge=3.)
    L.sign((-382.,77.,112.),147.,99.,'Mural',depth=6.,edge=3.)
    if L.hi:
        L.skin((-385.8,0.,37.),316.,61.,'ceramic')
        L.box((-382.,0.,18.),(16.,336.,8.),STEEL)
        for s in [-1,1]:L.box((-381.,s*159.,87.),(11.,6.,174.),ALLOY)
    L=g.piece('Wash',material='Steel')
    tap(L,(-153.,612.,0.),189.,71.,91.,-90)
    L=g.piece('Stores')
    boxes(L,(-399.,227.,0.),4)
    boxes(L,(-399.,-218.,0.),3)
    boxes(L,(-65.,482.,0.),3)
    boxes(L,(-76.,-528.,0.),2)
    L=g.piece('Pots')
    for i,y in enumerate([-568.,-497.,-421.]):
        pot(L,(64.,y,-13.),3*i)
    pot(L,(61.,-525.,34.),14)
    if L.hi:
        for i,y in enumerate([-528.,-451.,-395.]):
            L.oval((89.,y,32.),(6.41,6.41,12.),RED,8,5)
            L.bar((89.,y,42.),(94.,y-17.,23.),1.17,ROPE)
    L.sign((89.,-531.,59.),86.,19.,motto(L),fill=L.primary,edge=2.)
    g.lootAt(-381.,-376.,1.)
    g.lootAt(-104.,-306.,1.)
    g.lootAt(-407.,361.,1.)
