"""Planters, shade-tolerant agaves and a pair of tall entrance yuccas."""
from albabase import *
Soil=orig('soil',.91,.01,.77)
Stem=orig('bark',.78,.02,.67)
Olive=paint('849253',.67,.04,.48,'leaf')
Leaf=paint('7c9856',.69,.06,.48,'leaf')
Blue=paint('78998d',.63,.03,.43,'leaf')
Gold=paint('b9a966',.63,.03,.47,'leaf')
Dry=paint('a58d63',.76,.03,.46,'leaf')
def shoot(L,p,length,width,count,c,curved=True):
    # Tapered, folded blades and a hand-selected shadow tint on the underside.
    n=L.pick(count,max(5,count//2),4)
    t=np.linspace(0,1,L.pick(7 if curved else 4,3,2))[:,None]
    for j in range(n):
        k=j/n
        q=j*2.39996+L.r.uniform(-.1,.1)+p[1]
        a=az(q);b=az(q+pi*.5)
        reach=length*L.r.uniform(.76,1.14)
        tip=width*L.r.uniform(.88,1.16)
        f=.27+.73*(k**.64)
        u=reach*a*f
        fall=(.08+.94*k)*reach if curved else (.07+.33*k)*reach
        spine=v(p)+u*(.01+.97*t*t**.38)+Z*((.99-.41*k)*t*reach-fall*t*t*t)
        spine+=b*t*t*L.r.uniform(-.13,.14)*reach
        span=tip*(.04+np.sin((.15+t*.85)*pi)**.77)
        side=span*(b+Z*t*L.r.uniform(-.62,.62))
        mid=spine-Z*span*(.41 if L.hi else 0)
        style=fade(c if k<.85 or not curved else Dry,L.r.uniform(.81,1.18))
        strip=[spine-side,mid,spine+side] if L.hi else [spine-side,spine+side]
        L.panel(strip,style,unit(Z-a*.46),fade(style,.79) if L.mid else None,shift=.37)
def pot(L,p,w=44,tall=False):
    with L.at(p):
        L.collider((0,0,29.),(w*1.93,w*1.93,58.))
        L.lathe(O,[(1.,w*.69),(8.,w*.79),(51.,w),(59.,w),(59.,w*.89),(51.,w*.88)],CAST,L.pick(11,7,5),caps=False)
        L.disc(Z*53.,w*.893,Soil,Z,L.pick(11,7,5))
        if L.hi:L.latheRing(Z*47.,w*.99,1.4,STEEL,11)
        shoot(L,Z*54.,73. if tall else 54.,6.1,17,Blue,False)
        if L.hi and tall:shoot(L,Z*58.+Y*13.,41.,4.7,11,Olive,False)

def tub(L,p):
    with L.at(p):
        L.collider((0.,0.,34.),(97.,289.,68.))
        L.box(Z*31.,(97.,289.,61.),CAST,L.pick(4.41,0,0))
        L.box(Z*60.,(101.,293.,11.),WHITE,L.pick(2.34,0,0))
        L.skin(Z*66.,267.,79.,Soil,Z,X)
        if L.mid:
            L.box(Z*7.,(101.,297.,14.),LEAD,L.pick(1.71,0,0))
            L.box(Z*49.,(99.,291.,11.),TEAL)
        fork=137.+L.r.uniform(-11.,14.)
        L.loft([(62.,13.,12.4,0.,0.),(74.,9.2,9.1,.4,1.3),(110.,7.4,7.1,2.1,-.74),
                (fork,7.5,7.2,5.7,1.6),(fork+16.,6.,5.6,4.7,.3)],
                Stem,n=L.pick(9,6,4),shape=.92)
        if L.mid:
            for s in (-1,1):
                tip=v((s*L.r.uniform(3.,16.),L.r.uniform(24.,41.)*s,193.+35.*s))
                inner=blend(tip,X*5.+Z*fork,.5)
                L.pipe([X*5.+Z*fork,inner+Y*s*8.-Z*6.,tip],5.17,Stem,L.pick(7,4,3),samples=5)
                shoot(L,tip,67.-3.*s,4.36,22,Leaf)
                for j in (-1,1):shoot(L,(11.*j,87.*s+23.*j,59.),41.,3.61,11,Olive if j>0 else Blue,False)
            if L.hi:
                for j in range(17):
                    x=L.r.uniform(-33.,33.);y=L.r.uniform(-126.,126.)
                    L.oval((x,y,66.),(L.r.uniform(2.,5.),L.r.uniform(2.,4.),L.r.uniform(1.,3.)),
                           fade(CAST,L.r.uniform(.41,.84)),n=5,k=3)
                shoot(L,(27.,9.,61.),41.,4.3,11,Olive,False)
                shoot(L,(-16.,-21.,63.),51.,4.41,15,Blue,False)
        else:
            shoot(L,(6.,0.,157.),74.,16.,12,Leaf,False)
            for s in (-1.,1.):shoot(L,(0.,86.*s,66.),53.,13.,12,Olive,False)

def planters(g):
    L=g.piece('Planters','Fittings','Concrete')
    tub(L,(-1956.,-121.,0.))
    tub(L,(-1956.,781.,0.))
    L=g.piece('PotsNorth','Fittings','Concrete','WalkNorth')
    pot(L,(1785.,196.,DECK),47.,True)
    pot(L,(1606.,1326.,DECK),36.,True)
    L=g.piece('PotsSouth','Fittings','Concrete','WalkSouth')
    pot(L,(1366.,-199.,DECK),44.,False)
    pot(L,(1131.,-753.,DECK),47.,True)
    L=g.piece('HallPalm','Fittings','Concrete')
    pot(L,(-556.,-591.,0.),56.,True)
    pot(L,(-528.,841.,0.),43.,True)
    pot(L,(735.,279.,0.),51.,True)
    L=g.piece('QuayPot','Fittings','Concrete')
    pot(L,(1373.,-92.,0.),54.,True)
    pot(L,(1387.,614.,0.),54.,True)
