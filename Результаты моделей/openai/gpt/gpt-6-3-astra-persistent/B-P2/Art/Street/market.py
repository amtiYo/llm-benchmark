"""La Cesta. Itemised produce, brass scales, shop shelving and oil bottles."""
from carpentry import *
LEMON=orig('citrus',.61,0,.37)
PEPPER=orig('vegetable',.48,.01,.37)
GREEN=paint('87ad64',.57,.01,.36,'leaf')
ORANGE=paint('f08c31',.57,.01,.28,'cloth')
POTATO=paint('b38a65',.67,.02,.47,'flour')
BOTTLE=paint('384623',.24,.19,.076)
CARTON=paint('79583a',.72,0,.48,'cloth')
def scale(L,p,yaw=0):
    with L.at(p,angles=(0,0,yaw)):
        L.collider((0.,0.,24.),(37.,48.,48.))
        L.box(Z*4.,(41.,51.,8.),STEEL,L.pick(1.7,0,0))
        L.box(Z*11.,(34.,38.,13.),L.primary,L.pick(2.1,0,0))
        L.box(Z*19.,(39.,53.,6.71),ALLOY,L.pick(1.13,0,0))
        if not L.far:
            L.box((-11.,0.,25.),(5.,6.,47.),LEAD)
            L.box((-11.,0.,47.),(13.,42.,16.),MID,L.pick(1.7,0,0))
            for s in (-1,1):
                L.skin((-11.+6.71*s,0.,47.),37.,11.,cut(printed('register',.37),9,7,231,69),X*s)
            if L.hi:
                for s in (-1,1):L.box((0.,s*24.,23.),(39.,3.,5.),ALLOY)
                L.bar((19.,-24.,23.),(19.,24.,23.),1.81,ALLOY)
def bottle(L,p,h=33.,r=5.,n=0):
    if L.far:return
    with L.at(p):
        profile=[(.1,.76*r),(1.,r),(h*.63,r),(h*.72,.87*r),(h*.79,.42*r),(h,.39*r)]
        if L.hi:
            L.lathe(O,profile,BOTTLE,9)
            L.cap(Z*h*.93,r*.47,h*.13,L.trim if n%2==0 else RED)
            bottlelabel(L,r,h*.34,h*.49,label(L,1),1.01)
        else:
            L.lathe(O,profile[1::2],BOTTLE,5)
def lemon(L,p,a,w,style=0):
    if L.far:return
    radius=w if style!=1 else w*1.17
    mat=fade([LEMON,PEPPER,GREEN,ORANGE,POTATO][style],L.r.uniform(.76,1.14))
    d=radius*(1.34 if style in (0,4) else 1.)
    with L.at(p,angles=(0,L.r.uniform(-11.,11.),a)):
        L.oval(O,(d,radius,radius*.98),mat,n=6 if L.hi else 4,k=4 if L.hi else 3,shape=.86 if style==1 else 1)
        if L.hi and L.r.random()<.54:
            if style==0:L.cap(X*(d-.41),.83,1.64,fade(mat,.86),X)
            else:
                for u in [-1,1]:
                    t=v([[0,0,radius],[2.7*u,1.4,radius-.86],[4.*u,0.,radius-1.11],[-1.,-1.,radius]])
                    L.face(t,GREEN,Z)
def produce(L,p,w=54,d=39,style=0,tilt=0,block=False,name=True,qty=5):
    with L.at(p):
        if block:L.collider(Z*14.,(d,w,28.))
        with L.at(O,angles=(0,tilt,0)):
            token=cut('crates',5.,4.+128*(style==3),241.,118.) if style in (0,3) and name else None
            crate(L,O,w,d,17.,style=wood(L,1.19) if style!=1 else L.primary,name=token)
            x0=d*.5-7.
            y0=w*.5-7.
            if L.mid:
                L.oval((0.,0.,15.),(d*.47,w*.47,6.1),[LEMON,PEPPER,GREEN,ORANGE,POTATO][style],n=7,k=3)
                for j,y in enumerate(spread(-y0,y0,qty if L.hi else 3)):
                    for k,x in enumerate(spread(-x0,x0,3 if L.hi else 1)):
                        z=17.+4.7*np.exp(-((x/x0)**2+(y/y0)**2))
                        lemon(L,(x+L.r.uniform(-1.6,1.),y+L.r.uniform(-.91,1.41),z),L.r.uniform(0.,181.),4.73,style)
            if L.hi:card(L,(d*.5,-w*.23,18.),style)

def display(L):
    with L.at((-194.,227.,0.),angles=(0,0,180)):
        L.collider(Z*56.,(86.,346.,112.))
        L.box(Z*34.,(79.,346.,68.),wood(L),L.pick(1.31,0,0))
        L.box((0.,0.,63.),(86.,347.,4.),fade(TIMBER,.89),angles=(0,8.,0.))
        L.box((-24.,0.,89.),(56.,347.,4.),TIMBER,angles=(0,13.,0.))
        if L.mid:
            for y in spread(-145.,145.,6):
                L.box((41.,y,34.),(6.7,5.6,67.),L.primary)
            for x,z in [(41.,18.),(43.,49.),(12.,73.)]:
                L.box((x,0.,z),(5.,348.,13.),wood(L,.68))
            for s in [-1,1]:
                L.box((-38.,s*158.,113.),(7.,9.,134.),L.primary)
                L.beam((-38.,s*158.,146.),(11.,s*158.,101.),5.,6.,L.primary)
            L.sign((-37.,0.,159.),307.,31.,motto(L),fill=L.primary,edge=3.,dual=True)
        for j,y in enumerate(spread(-141.,141.,5)):
            for k,(x,z) in enumerate([(23.,64.),(-21.,95.)]):
                produce(L,(x,y,z),62.,39.,(j+k*2)%5,12 if k==1 else 8,qty=4)

def market(g):
    L=g.piece('Fruit')
    display(L)
    L=g.piece('Groceries')
    rack(L,(-401.,68.,0.),321.,52.,184.,0.,5)
    L=g.piece('Scales')
    with L.at((-207.,-411.,0.),angles=(0,0,180)):
        cabinet(L,O,207.,73.,91.,0,L.primary,STONE,'planks')
        scale(L,(4.,-55.,91.))
        terminal(L,(0.,39.,91.))
        if L.hi:
            for i in range(3):lemon(L,(8.,-57.+10*i,118.),13.*i,4.7,0)
            L.plate((22.,78.,92.),14.,21.,'receipt',-8.)
    L=g.piece('Dry',parent='BayA')
    cabinet(L,(-53.,-475.,0.),258.,56.,63.,180.,TIMBER,TIMBER,'rails')
    for j in range(3):
        with L.at((-51.,-564.+84*j,64.),angles=(0.,0.,180)):
            crate(L,O,72.,45.,21.,style=L.primary,block=True)
            for x in [9.,-9.]:
                for k in range(4):bottle(L,(x,(k-1.5)*15,14.),31.+k*1.1,6.,k+j)
    L=g.piece('Crates')
    for j in range(3):
        with L.at((-394.,-157.,45.*j),angles=(0.,0.,j*2 if j!=1 else -3)):
            L.collider(Z*22.,(54.,92.,44.))
            parcel(L,O,(54.,92.,44.),j)
            if L.hi:
                L.skin((27.1,28,21),23.,27.,'receipt')
                L.skin((27.12,-29,16),16.,23.,label(L,j))
    L=g.piece('Shelves',parent='BayD')
    rack(L,(-48.,278.,0.),286.,51.,183.,180.,5)
    L.sign((-78.,278.,205.),204.,31.,'Title',-X,L.primary)
    L.collider((-75.,278.,205.),(11.,211.,36.))
    L=g.piece('Mural')
    with L.at((-128.,606.,0.),angles=(0,0,-90)):
        cabinet(L,O,183.,76.,82.,0,L.primary,STONE,'tile')
        L.fixed((-37.,0.,154.),(11.,177.,151.),L.primary,2.1)
        L.sign((-29.,0.,163.),171.,107.,'Mural',fill=L.trim)
        if L.mid:
            for k in range(4):
                stockline(L,(14.,-65.+k*39.,82.),3,36.,21.,18.,k)
                jar(L,(-13.,-68.+k*44,82.),38.,12.,GREEN,k)
    L=g.piece('Stoop')
    with L.at((66.,-504.,-13.),angles=(0,0,-3.)):
        L.collider(Z*42.,(56.,203.,87.))
        L.box(Z*19.,(51.,206.,38.),L.primary,L.pick(1.31,0,0))
        L.box(Z*43.,(57.,207.,12.),wood(L),angles=(0,9.,0.))
        for j,y in enumerate(spread(-66.,66.,3)):produce(L,(0.,y,49.),63.,49.,[0,1,3][j],14)
        if L.mid:
            L.sign((29.,0.,22.),157.,21.,motto(L),edge=1.)
            for y in (-83.,83.):L.box((28.,y,21.),(7.,6.,41.),L.primary)
    g.lootAt(-382.,-369.,1.)
    g.lootAt(-95.,33.,1.)
    g.lootAt(-397.,357.,1.)
