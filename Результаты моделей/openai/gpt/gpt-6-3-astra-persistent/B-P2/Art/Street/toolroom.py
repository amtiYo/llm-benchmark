"""Ferramenta Berto. A salt-weathered workshop and nautical chandlery."""
from carpentry import *
FILM=orig('iron',.4,.69,.34)
RUST=orig('rust',.77,.33,.68)
WIRE=paint('313439',.73,.11,.44,'rubber')
def saw(L,p):
    with L.at(p):
        L.box((2.3,0.,0.),(4.4,8.,14.1),wood(L),L.pick(1.41,0,0))
        L.box((2.,0.,1.4),(5.,4.7,7.),DARK)
        L.face([(3.,-4.,-5.),(3.,4.,-5.),(3.,8.,-41.),(3.,-4.,-43.)],STEEL,X)
        for z in range(-39,-6,3):
            L.face([(3.,-3.,z-2.),(3.,-3.,z+.6),(3.,-5.7,z)],ALLOY,X)
def mallet(L,p,c):
    with L.at(p):
        L.bar((2.,0.,-33.),(2.,0.,3.1),1.81,c,True)
        L.box((2.,0.,0),(6.1,14.71,5.91),FILM,1.3)
        L.bar((2.,5.,0.),(2.,9.,0.),3.71,MID,True)
        L.bar((2.,0.,-33.),(2.,0.,-21.),2.11,BLACK,True)
def spanner(L,p,span):
    with L.at(p):
        L.bar((2.,0.,-3.),(2.,0.,-span),1.71,MID)
        L.box((2.6,0.,-span*.53),(1.54,3.8,span*.88),ALLOY,.59)
        L.latheRing((2.,0.,0.),4.57,1.54,ALLOY,10,X)
        L.latheRing((2.,0.,-span),3.7,1.29,ALLOY,9,X)
        L.pin((1.,0.,1.77),1.21,6.,MID,X,5)
def tools(L,p,w,h):
    with L.at(p):
        L.fixed(O,(9.,w,h),STEEL,1.16)
        L.skin((4.77,0.,0.),w-7,h-8,'wrench')
        if L.mid:
            L.box((7.,0.,h*.5-5),(21.,w+5.,8.),L.secondary)
            L.box((13.,0.,h*.5-9.),(4.47,w-9.,2.71),ICELED)
            for y in spread(-w*.5+22,w*.5-22,9):
                L.pin((5.,y,28.),1.81,6.,MID,X,5)
            if L.hi:
                for i,y in enumerate(spread(-w*.5+24,w*.5-21.,11)):
                    with L.at((5.,y,27.)):
                        if i==0:saw(L,O)
                        elif i<3:mallet(L,O,wood(L,.71))
                        elif i<8:spanner(L,O,42.-i*3.)
                        else:
                            L.pin(O,2.,4.,ALLOY,X,5)
                            L.bar((1.7,0.,0.),(1.7,0.,-38.),1.18,ALLOY)
                            L.bar((1.7,0.,-38.),(1.7,0.,-26.),2.41,L.secondary if i%2 else RED,True)
                for j,y in enumerate(spread(-w*.5+19.,w*.5-19.,7)):
                    L.box((11.,y,-34.),(18.,21.,13.),RED if j%2 else NAVY,1.33)
                    L.box((11.,y,-27.),(11.,16.,1.),BLACK)
                    L.skin((20.31,y,-34.),14.,5.46,price(L,j))
def tin(L,p,i,r=12.,tall=27.):
    if L.far:return
    with L.at(p):
        L.pin(O,r,tall,ALLOY,Z,L.pick(11,6,5))
        if L.hi:
            L.pin(Z*tall,r+1.,1.47,STEEL,Z,10)
            bottlelabel(L,r,tall*.51,tall*.83,cut('paint',i%4*128+1,3,121,247),1.16)
            L.pipe([(0.,r,tall*.71),(r*.87,r,tall*.41),(r*1.13,0,tall*.29),
                    (r*.87,-r,tall*.41),(0.,-r,tall*.71)],.46,MID,4,samples=6)

def shelfpaint(L):
    with L.at((-398.,-14.,0.)):
        shelf(L,O,283.,62.,192.,0,4,MID,ALLOY,True,True)
        if L.mid:
            for j,z in enumerate([11.,56.,101.,146.]):
                for i,y in enumerate(spread(-116.,116.,8)):
                    if (i+j)%5==4:continue
                    tin(L,(12.,y,z),j+i//4,13.47 if j<2 else 11.31,29.+3.81*(j%2))
        if L.hi:
            for y in (-83.,119.):L.leaflet((32.,y,163.),23.,27.,'receipt',6)
def reel(L,p,r=32.,w=47.,m=WIRE,k=1):
    with L.at(p):
        L.collider(Z*r,(w+4.,2*r,2*r))
        c=Z*r
        L.bar(c-X*w*.5,c+X*w*.5,.77*r,m,True)
        for s in (-1,1):
            L.pin(c+s*X*(w*.5-2),r,4.1,wood(L,.76),X*s,L.pick(15,9,6))
            L.pin(c+s*X*(w*.5+2.),r*.26,1.67,MID,X*s,L.pick(9,6,5))
            L.disc(c+s*X*(w*.5+3.99),r*.13,BLACK,X*s,L.pick(8,6,4))
            if L.hi:
                for ang in np.linspace(0,tau,6,endpoint=False):
                    L.pin(c+X*(w*.5+2.17)*s+(Z*cos(ang)+Y*sin(ang))*.77*r,1.67,1.71,MID,X*s,5)
                L.leaflet(c+X*(w*.5+2.23)*s+Z*r*.51,16.,8.,price(L,k),7*s,X*s)
        if L.hi:
            for x in spread(-w*.5+4,w*.5-4,9):L.latheRing(c+X*x,.77*r,2.4,m,12,X)
            L.pipe([(0,r*.77,r*1.41),(-7.,r,r),(-11.,r*1.1,r*.37),(1.,r*1.27,4.),(12.,r*1.17,3.)],2.17,m,6,samples=9)
def vise(L,p):
    with L.at(p):
        L.pin(O,14.,7.,FILM,Z,13)
        L.box((2.,0.,9.),(29.,16.,10.),CYAN,2.3)
        L.box((5.,0.,15.),(49.,13.,8.1),FILM,1.07)
        for x in [-4.,21.]:
            L.box((x,0.,21.),(11.,24.,19.),NAVY,1.63)
            L.box((x,0.,29.),(13.,29.,6.7),STEEL,.91)
        L.pin((29.,0.,13.),4.,3.,MID,X,8)
        L.bar((33.,-8.,0.),(33.,8.,25.),1.47,ALLOY,True)
        L.oval((33.,8.,25.),(2.31,2.31,2.31),FILM,7,3)
def compressor(L,p):
    with L.at(p,angles=(0,0,178)):
        L.collider(Z*34.,(46.,111.,68.))
        L.bar((0,-42.,31.),(0,42.,31.),21.,RED,True)
        L.box((0.,-4.,55.),(36.,74.,6.),DARK,L.pick(.89,0,0))
        L.box((0.,-14.,71.),(31.,44.,29.),STEEL,L.pick(2.7,0,0))
        if L.mid:
            L.pin((0.,7.,71.),14.,13.,LEAD,Y,L.pick(12,7,4))
            L.skin((15.71,-14.,71.),37.,24.,'grate')
            L.leaflet((21.1,0.,31.),39.,12.,motto(L))
            for s in [-1,1]:
                L.oval((0.,s*42.,31.),(21.,8.,21.),RED,L.pick(13,7,5),L.pick(7,4,3))
                L.pin((15.*s,-27.,10.),10.,7.1,BLACK,X*s,9)
                L.box((0.,34.,7.),(31.,7.,14.),DARK)
            if L.hi:
                L.pipe([(0.,41.,51.),(1.,54.,92.),(-9.,54.,96.),(-17.,54.,96.),(-19.,54.,74.),(-13.,42.,34.)],
                       2.71,DARK,7)
                L.pipe([(11.,-41.,31.),(21.,-61.,47.),(14.,-41.,92.),(17.,12.,101.),(13.,23.,63.)],
                       1.53,WIRE,6,samples=16)
                L.pin((15.,11.,71.),7.1,8.,LEAD,X,9)
                L.disc((23.1,11.,71.),6.17,IVORY,X,9)
                L.beam((23.3,11.,71.),(23.3,14.,74.),.7,.7,RED)
def ladder(L,p,w,h):
    with L.at(p):
        L.collider((27.,0.,h*.5),(52.,w,h))
        for s in (-1,1):
            L.beam((51.,s*w*.5,0.),(0.,s*w*.5,h),6.1,7.1,ALLOY)
            if L.mid:
                L.box((51.,s*w*.5,5.),(11.,8.,9.),RED)
                L.box((1.,s*w*.5,h-3.),(11.,8.,8.),DARK)
        for z in np.arange(19.,h,34.):
            x=51.*(1.-z/h)
            L.bar((x,-w*.5,z),(x,w*.5,z),3.51,MID)
def hardware(g):
    L=g.piece('Bench',material='Steel')
    with L.at((-88.,475.,0.),angles=(0,0,180)):
        cabinet(L,O,257.,109.,93.,0.,RED,TIMBER,'drawers')
        if L.mid:
            tools(L,(-45.,0.,158.),258.,107.)
            L.box((-42.,0.,212.),(28.,266.,9.),ALLOY)
            if L.hi:
                vise(L,(31.,-77.,93.))
                tin(L,(9.,63.,93.),1)
                malletSpot=(27.,17.,98.5)
                with L.at(malletSpot,angles=(0,90.,13.)):mallet(L,O,wood(L))
                L.plate((11.,97.,94.),31.,22.,'receipt',8.)
        else:L.fixed((-45.,0.,158.),(9.,258.,107.),L.primary)
    L=g.piece('Paint',material='Steel')
    shelfpaint(L)
    L=g.piece('Cash')
    cabinet(L,(-184.,81.,0.),308.,84.,91.,180.,L.primary,wood(L,.79),'rails')
    terminal(L,(-195.,18.,91.),180.)
    L.sign((-229.,102.,46.),164.,36.,'Title',-X,L.secondary)
    if L.hi:
        L.plate((-169.,-34.,91.61),14.,26.,'receipt',-41)
        for j in range(3):
            with L.at((-192.,107.+j*33.,91.),angles=(0,0,180.+j*14.)):tin(L,O,j+2)
        card(L,(-213.,75.,91.),1,180.)
    L=g.piece('Tools')
    with L.at((-193.,-408.,0.),angles=(0,0,180)):
        cabinet(L,O,192.,71.,89.,0.,LEAD,STEEL,'drawers')
        tools(L,(-33.,0.,148.),184.,106.)
        if L.mid:
            L.sign((-26.,0.,214.),187.,24.,motto(L),fill=L.secondary,edge=2.)
            for j in [0,1]:tin(L,(0.,-71.+144*j,89.),j)
            if L.hi:vise(L,(11.,0.,89.))
    L=g.piece('Tins',parent='BayC')
    rack(L,(-46.,170.,0.),212.,44.,132.,180.,3)
    if L.mid:
        with L.at((-46.,170.,133.),angles=(0,0,180)):
            for j,y in enumerate(spread(-81.,81.,5)):tin(L,(0.,y,0),j,13.,31.)
    L=g.piece('Air',material='Steel')
    compressor(L,(-408.,229.,0.))
    L=g.piece('Hose')
    reel(L,(-402.,-208.,0.),36.,43.,ROPE,2)
    reel(L,(-73.,-446.,0.),42.,49.,WIRE,3)
    L=g.piece('Pavement',material='Steel')
    ladder(L,(25.,592.,-13.),47.,183.)
    for j in range(2):reel(L,(61.,389.+77.*j,-13.),34.,43.,WIRE if j else ROPE,j)
    if L.hi:
        with L.at((66.4,599.,29.),angles=(0,-15.58,0)):
            L.box(O,(1.2,21.,24.),CARDBOARD)
            L.leaflet((.74,0,0),18.,21.,'BertoPoster',-4)
    L=g.piece('Cage',parent='BayD')
    L.sign((-24.,508.,238.),241.,47.,'Title',-X,L.secondary,11.,3.)
    L.collider((-24.,508.,238.),(16.,243.,49.))
    if L.mid:
        L.sign((-26.,322.,161.),84.,92.,'Mural',-X,L.primary,7.,4.)
        L.box((-22.,325.,107.),(9.,61.,201.),TARNISH)
    g.lootAt(-382.,-352.,1.)
    g.lootAt(-211.,302.,1.)
    g.lootAt(-398.,397.,1.)
