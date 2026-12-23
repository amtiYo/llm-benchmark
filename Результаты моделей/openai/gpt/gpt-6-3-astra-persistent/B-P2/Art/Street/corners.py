"""Small trade-specific pieces at the plain end of each store, clear of the stair."""
from carpentry import *
def peels(L):
    from oven import sacks
    L.collider(Z*81.,(123.,64.,162.))
    L.box(Z*14.,(117.,57.,27.),wood(L,.67),L.pick(1.71,0,0))
    L.box(Z*29.,(122.,63.,6.),wood(L),L.pick(1.,0,0))
    sacks(L,(-23.,0.,32.),68.,25.,1)
    # A shallow oak peel, brass handle collar and a narrower second blade.
    for j in range(2):
        with L.at((27.+34*j,0.,21.),angles=(9.,4.-j*8.,4.)):
            if L.mid:
                L.oval((0.,-7.,104.-j*14.),(22.-j*8.,2.71,27.-j*3.),wood(L,1.14),13,7,.54)
                L.bar((0.,-8.,0.),(0.,-8.,87.-11*j),2.71,wood(L,.76),True)
                L.bar((0.,-8.,74.-11*j),(0.,-8.,86.-11*j),3.74,BRASS,True)
def trolley(L):
    L.collider(Z*57.,(83.,63.,114.))
    for s in (-1,1):
        L.beam((32*s,21.,12.),(s*32,26.,113.),4.6,4.7,L.primary)
        L.pin((s*34,16.,12.),12.,7.,RUBBER,X*s,L.pick(11,7,5))
        if L.hi:L.pin((s*39.,16.,12.),5.,4.,ALLOY,X*s,8)
    L.bar((-34.,26.,111.),(34.,26.,111.),3.71,L.primary,True)
    L.box((0.,-4.,9.),(74.,57.,6.),LEAD)
    for n in range(2):
        with L.at(Z*(12.+35.*n),angles=(0,0,-88.+n*4.)):
            crate(L,O,59.,43.,34.,name=cut('crates',5.,4.+128*n,241.,118.))
    if L.hi:
        L.pipe([(36.,27.,92.),(34.,-29.,47.),(-39.,-29.,48.),(-34.,27.,92.)],.91,ROPE,5)
def buoy(L):
    L.collider(Z*73.,(107.,67.,146.))
    L.box((0.,24.,67.),(98.,7.,134.),wood(L,.74),L.pick(1.71,0,0))
    L.box((0.,0.,23.),(94.,56.,46.),L.primary,L.pick(1.7,0,0))
    if L.mid:
        with L.at((0.,9.,99.),angles=(90,0,0)):
            L.latheRing(O,31.,7.14,POPPY,21,Z)
            L.latheRing(O,42.,1.24,ROPE,19,Z)
            for i in range(4):
                a=tau*i/4+pi/4
                L.bar(az(a-.16)*30.,az(a+.16)*30.,8.31,IVORY,True)
                L.bar(az(a)*35.,az(a)*43.,1.71,ROPE)
        L.sign((0.,-29.,24.),77.,21.,motto(L),-Y,TEAL)
        if L.hi:
            L.pipe([(33.,-14.,47.),(0.,-29.,63.),(-37.,-18.,47.),(-41.,7.,46.)],3.,ROPE,6,samples=11)
def spare(L):
    with L.at(O,angles=(0.,0.,-90)):
        L.collider((0.,0.,103.),(62.,129.,206.))
        L.box((-23.,0.,102.),(11.,127.,203.),TARNISH)
        L.box((0.,0.,29.),(61.,126.,58.),L.secondary,L.pick(1.17,0,0))
        L.box((0.,0.,57.),(67.,132.,7.),DARK)
        for j,y in enumerate(spread(-51.,51.,7)):
            top=176.+24.*sin(j*3.71)
            r=5.1+1.17*(j%3)
            c=[STEEL,ALLOY,COPPER,TEAL][j%4]
            L.bar((13.,y,58.),(-7.,y,top),r,c,True)
            if L.hi:
                L.pin((-7.,y,top-6.),r+1.6,7.7,c,Z,9)
                L.disc((-7.,y,top+1.89),r-.6,BLACK,Z,9)
        if L.mid:
            L.sign((20.,0.,109.),122.,17.,motto(L),fill=L.secondary,edge=2.)
            for s in (-1,1):L.box((0.,s*59.,109.),(47.,6.,11.),MID)
            L.skin((31.,0.,31.),63.,31.,'grate')
def reader(L):
    from bookshop import book,stack
    with L.at((0.,0.,0.),angles=(0.,0.,-94.)):
        L.collider(Z*42.,(66.,76.,84.))
        L.box(Z*22.,(61.,69.,41.),wood(L,.61),L.pick(3.,0,0))
        L.box((-27.,0.,57.),(18.,71.,66.),L.primary,L.pick(5.41,0,0),angles=(0,-6,0))
        L.box((3.,0.,43.),(61.,72.,12.),L.primary,L.pick(5.1,0,0))
        if L.mid:
            for s in (-1,1):L.box((0.,s*32.,54.),(63.,9.,21.),wood(L,.61),L.pick(2.4,0,0))
            stack(L,(9.,3.,49.),7,n=2)
            if L.hi:
                for s in (-1,1):L.pin((-18.,s*16.,71.),1.81,1.81,BRASS,X)
def press(L):
    with L.at((0.,0.,0.),angles=(0.,0.,-90.)):
        cabinet(L,O,137.,58.,81.,0.,L.secondary,STONE,'tile')
        L.box((-9.,0.,131.),(41.,121.,96.),IVORY,L.pick(5.4,0,0))
        L.box((10.,0.,119.),(9.1,114.,56.),L.primary)
        L.sign((12.,0.,162.),96.,14.,'Title',X,L.primary)
        for j,y in enumerate([-39.,0.,39.]):
            L.cap((3.,y,178.),16.,24.,[POPPY,AQUA,SAND][j])
            L.cap((3.,y,201.),17.,4.,STEEL)
            if L.mid:
                L.box((12.,y,127.),(17.,31.,28.),STEEL,L.pick(2.,0,0))
                L.pin((20.,y,129.),9.,6.,ALLOY,X,L.pick(11,7,5))
                L.pin((23.,y,116.),4.6,6.,MID,-Z,7)
                L.pin((22.,y,134.),3.1,8.,BLACK,X,6)

POPPY=paint('ca654d',.5,.18,.27)
AQUA=paint('84bfb6',.4,.21,.23)
def corner(g):
    i=g.index
    L=g.piece(['Peels','Trolley','Buoy','Pipes','Chair','Press'][i])
    x=[-338.,-326.,-335.,-317.,-358.,-319.][i]
    with L.at((x,613.,0.)):
        [peels,trolley,buoy,spare,reader,press][i](L)
