"""Overhanging watch box, tiled command room, flag and signal mast."""
from ramparts import *

WATCH=v([1043,1263,0])
CENTRE=v([-666,1090,0])
RedLead=paint('99513e',.69,.2,.61)
Lead=paint('59645a',.61,.39,.61)
Clay=paint('b06b4d',.79,.02,.69,'concrete')
Teal=paint('446260',.62,.21,.56)
Whitewash=paint('dbd4ba',.8,.11,.41)
Power=paint('af4d38',.63,.19,.53)
Signal=paint('ef683b',.27,.09,.07,'white',glow=1.94)
def lookout(g):
    L=g.piece('TowerBase','Deck','Concrete','BastionR')
    with L.at(WATCH):
        n=L.pick(23,14,9)
        profile=[(224,24),(238,31),(279,59),(311,66),(312,77),(326,82),(329,74),
                 (364,91),(388,115),(393,129),(401,132),(409,137),(418,137),(424,131),(435,131)]
        if not L.hi:profile=[(224,24),(311,79),(328,79),(387,114),(394,132),(435,132)]
        L.lathe(O,profile,Cut,n,flat=True)
        if L.hi:
            for a in np.linspace(0,tau,13,endpoint=False):
                p=az(a)
                L.beam(p*73+Z*346,p*119+Z*398,18,24,blockmat(L),2.27)
        L.collider((0,0,414),(211,214,42))
    # Three loopholes and an inward-facing doorway. Each wall pair has its
    # own destructible collision, leaving room for a player in the center.
    n=121.;inner=90.;h=radians(45.)
    rim0=n*sin(h)*2
    for side in [0,1]:
        name='WatchSea' if not side else 'WatchLand'
        L=g.piece(name,'Wall','Concrete','TowerBase')
        for q in (0,1) if side==0 else (2,3):
            door=q==2
            with L.at(WATCH,angles=(0,0,14.+90*q)):
                pair=(lambda z:n+np.zeros_like(z),lambda z:inner+np.zeros_like(z),h)
                pane=Panel(L,rim0,435,696,n-inner,Joint,Ochre,pair,seed=q*23+1)
                if door:
                    pane.build(57,435,616,52)
                    if L.mid:pane.molding(57,616,52,10,5.4,Cut,seg=L.pick(9,5,3),sill=435)
                else:
                    pane.build(18.9,548,615,12.41)
                    if L.mid:
                        pane.molding(18.9,615,12.41,12,4.14,Cut,seg=L.pick(7,4,3),sill=548)
                        L.box((120,0,545),(24,63,8),Warm,L.pick(1.11,0,0))
    L=g.piece('WatchDome','Roof','Concrete','WatchSea')
    with L.at(WATCH):
        n=L.pick(24,14,8)
        L.lathe(O,[(678,121),(683,128),(689,128),(693,135),(702,135),(707,128),(712,127)],
                Warm,n,flat=True)
        theta=np.linspace(0,pi*.49,L.pick(9,5,4))
        profile=[(710+88*sin(t),127*cos(t)) for t in theta]
        L.lathe(O,profile,Oxide,n,flat=not L.hi)
        if L.mid:
            L.lathe(O,[(791,11),(799,16),(806,16),(813,11),(824,8),(832,3)],Bronze,L.pick(12,6,4))
        if L.hi:
            for a in np.linspace(0,tau,12,endpoint=False):
                p=az(a)
                path=[p*(r+1.)+Z*(z+1.) for z,r in profile]
                L.pipe(path,1.31,Patina,4,caps=False)
            bandring(L,132,695,4.4,11.4,Bronze,24)
            bandring(L,125,666,6.7,7.61,Warm,24)
        L.collider((0,0,696),(217,217,36))
        L.collider((0,0,742),(175,175,88))

def shutters(L,x,w,z,h,orient=1):
    for s in (-1,1):
        center=s*(w+36.2)
        with L.at((x,center,z),angles=(0,0,7.7*s*orient)):
            L.box((0,0,0),(6,60,h),Teal,1.1 if L.hi else 0)
            if L.hi:
                for i in range(10):
                    L.box((4.41,0,(i-4.5)*(h-23)/10),(6.1,46,(h-23)/10-.64),fade(Teal,L.r.uniform(.78,1.14)),angles=(0,24,0))
                for d in (-1,1):
                    L.box((3.41,25*d,0),(6,7.63,h),Teal,.64)
                    L.box((6.41,0,d*(h*.5-5)),(4.21,57,9),Marine,.71)
                    L.pin((9.3,d*25,1),2.4,.74,Bolt,sides=5)

def office(g):
    # The ridge runs along X. Two gable walls overlook the coastal approaches.
    for front in (True,False):
        label='ObserverDoor' if front else 'ObserverRear'
        L=g.piece(label,'Wall','Concrete','RearWalkR')
        sign=1 if front else -1
        with L.at(CENTRE+sign*288*X,angles=(0,0,0 if front else 180)):
            pane=Panel(L,452,DECK,711,44,Ochre,Joint,seed=10+sign)
            if front:
                pane.build(91,DECK,624,48)
                if L.mid:pane.molding(91,624,48,17.4,9.74,Cut,seg=L.pick(11,7,5),sill=DECK)
            else:
                pane.build(117,526,649,0)
                if L.mid:
                    for s in (-1,1):L.box((2.36,s*124,587),(12,17,144),Cut,L.pick(.76,0,0))
                    L.box((2.38,0,654),(13.1,274,17.43),Cut,L.pick(.76,0,0))
                    L.box((3.48,0,526),(20.13,281,13.43),Cut,L.pick(1.6,0,0))
                    shutters(L,11,134,588,139)
            L.box((3,0,701),(21,469,18.3),Warm,L.pick(1.97,0,0))
            tri=v([[-226,710],[226,710],[0,797]])
            for x,n in [(0,X),(-44,-X)]:
                L.face(np.c_[np.full(3,x),tri],Ochre,n,[(0,.49),(1,.49),(.5,.31)])
            L.hit(-44,0,-117,117,709,756)
            if L.mid:
                for s in (-1,1):
                    L.box((2,s*218,560),(9,17,255),Cut,L.pick(1.23,0,0))
                if front:
                    wallboard(L,(6,163,581),(67,69),'door',X)
                    L.pin((1,0,745),24.,5,Iron,X,L.pick(19,9,6))
                    L.disc((6.3,0,745),19.8,'grate',X,19)
                    L.latheRing((6.21,0,745),22,3,Bronze,L.pick(16,9,6),axis=X)
    for s in (-1,1):
        label='ObserverN' if s>0 else 'ObserverS'
        L=g.piece(label,'Wall','Concrete','RearWalkR')
        with L.at(CENTRE+Y*s*226,angles=(0,0,s*90)):
            for j in (-1,1):
                with L.at(Y*122*j):
                    pane=Panel(L,244,DECK,711,38,Ochre,Joint,seed=13*j+s)
                    r=73 if s>0 else 56
                    pane.build(r,536,657,0)
                    if L.mid:
                        for k in (-1,1):L.box((4,k*(r+6),597),(14.,14.,126.),Cut,L.pick(.93,0,0))
                        L.box((4,0,657),(15,2*r+47,14.),Warm,L.pick(1.,0,0))
                        L.box((6,0,536),(21,2*r+51,11.3),Warm,L.pick(1.,0,0))
                    if L.hi:
                        L.box((2,0,463),(9,244,62),Damp)
                        L.box((7,0,496),(18,244,9),Warm,1.1)
            L.box((3,0,701),(21,499,18),Warm,L.pick(1.67,0,0))
    L=g.piece('ObserverRoof','Roof','Concrete','ObserverDoor')
    with L.at(CENTRE):
        for s in (-1,1):
            # Corrugated rolls, overlapping eaves and timber purlins.
            n=31
            phases=np.linspace(0,n,L.pick(n*5,n*2,2)+1)
            x=(phases/n-.5)*644
            wave=6.8*np.maximum(0,np.cos(tau*phases))**.61 if not L.far else x*0.
            width=254
            z0=816
            z1=z0-.385*width
            p=xyz(x,s*v([0,width])[:,None],v([z0,z1])[:,None]+wave)
            L.grid(p,Cotta,flip=s<0)
            if not L.far:
                L.grid([p[-1],p[-1]-Z*(12.67+wave)[:,None]],fade(Cotta,.84),flip=s<0)
                L.box((0,s*246,z1-14),(644,11.3,21.64),plank(L),L.pick(1.41,0,0))
            e=v([-322,322])
            under=xyz(e,s*v([0,width])[:,None],v([z0-21,z1-21])[:,None])
            L.grid(under,Slats,flip=s>0)
            for x0 in (-316,316):
                L.beam((x0,0,z0-9),(x0,width*s,z1-9),22,37,Cut,L.pick(1.71,0,0))
            if L.hi:
                for x0 in np.linspace(-281,281,9):
                    L.beam((x0,0,z0-34),(x0,width*s,z1-34),13.1,19.41,plank(L))
                for q in (-1,1):
                    L.beam((q*104,0,741),(q*104,178*s,711),9.7,16.75,plank(L))
            L.collider((0,s*127,(z0+z1)*.5-9),(254,644,28),yaw=90*s,rise=-.385)
        L.rod((-334,0,819),(334,0,819),15.3,Clay,L.pick(9,5,3))
        if L.mid:
            L.box((0,0,771),(583,23.1,29.3),plank(L),L.pick(1.23,0,0))
            for x in (-104,104):
                L.box((x,0,704),(14,425,22.64),plank(L),L.pick(1.27,0,0))
                L.box((x,0,731),(16,17,61),plank(L))
        if L.hi:
            for x in np.linspace(-313,313,14):
                L.rod((x,0,819),(x+6,0,819),17.6,Clay,9)
            # A weathered masonry chimney and a narrow patch of flashing.
            L.box((-168,106,800),(89,73,137),Brick,1.6)
            L.box((-168,106,864),(109,93,13),Cut,1.7)
            L.box((-168,106,872),(74,56,6),Coal)
        else:
            L.box((-168,106,800),(89,73,137),Brick)

def standard(g):
    L=g.piece('Flag','Fittings','Steel','PostDeck')
    with L.at((-772,-343,DECK)):
        L.box((0,0,16),(63,63,32),Joint,L.pick(2.4,0,0))
        L.rod((0,0,0),(0,0,697),5.41,Iron,L.pick(11,7,4))
        L.collider((0,0,345),(14,14,690))
        if L.mid:
            L.oval((0,0,699),(11,11,13),Bronze,n=L.pick(11,6,4),k=L.pick(6,4,3))
            L.box((0,0,35),(36.,36.,8.7),Iron,L.pick(.93,0,0))
            L.rod((-9,0,117),(-9,0,674),1.3,Hemp,4,False)
            L.rod((-9,0,117),(10,0,667),1.3,Hemp,4,False)
        u,t=np.meshgrid(np.linspace(0,1,L.pick(24,13,6)),np.linspace(0,1,L.pick(12,6,3)))
        # Crosswind pulls the cloth toward the left rampart. Ragged ends
        # and a tapered trough catch the low morning light.
        w=u*(11.2*np.sin(t*4.3+u*12)+19.71*np.sin(u*9.41-2.37*t))
        x=-10-69.54*u+w
        y=-239.*u+12.9*np.sin(t*23+2)*u**11
        z=671.-123.1*t-24.*u+u*(8.7*np.sin(u*5.7+t)+3.36*np.sin(7.43*t+5*u))
        p=xyz(x,y,z)
        uv=np.stack([u,t],axis=-1)
        L.panel(p,'flag',X,'flag',uv)
        if L.hi:
            L.pipe(p[-1],.71,RedLead,4,caps=False)
            for r in [p[-1,0],p[0,0]]:
                L.rod(r,r+X*14,2.1,Bronze,6)

def mast(g):
    L=g.piece('Aerial','Fittings','Steel','RearWalkL')
    with L.at((-774,-1233,DECK)):
        L.box((0,0,24),(124,123,48),Joint,L.pick(2.67,0,0))
        L.collider((0,0,24),(124,123,48))
        L.collider((0,0,439),(66,66,806))
        verts=[az(tau*k/3)*40 for k in range(3)]
        for i,p in enumerate(verts):
            q=verts[(i+1)%3]
            for j in range(8):
                z0=48+j*95
                a=p+Z*z0;b=q+Z*z0
                paint0=RedLead if (j//2)%2 else Whitewash
                L.rod(a,a+Z*95,4.41,paint0,L.pick(7,4,3),False)
                if L.mid or j%2==0:
                    L.rod(a,b,2.7,paint0,L.pick(5,3,3),False)
                    L.rod(a if j%2 else b,(b if j%2 else a)+Z*95.,2.46,paint0,L.pick(5,4,3),False)
            if L.hi:
                L.box(p+Z*52,(24,24,8),Coal,.73)
                L.pin(p+Z*54,6.1,6.4,Iron,Z,7)
        L.rod(Z*696,Z*1064,5.41,Iron,L.pick(7,5,3))
        L.box(Z*809,(79,76,7.3),Coal)
        for j,h in enumerate([861,973]):
            theta=36+83*j
            with L.at(Z*h,angles=(0,0,theta)):
                L.rod(X*-63,X*113,3.,Iron,L.pick(6,4,3))
                for y0,x0 in enumerate(np.linspace(-57,107,9 if L.mid else 4)):
                    w=46-y0*2.7
                    L.rod((x0,-w,0),(x0,w,0),1.94,Whitewash,L.pick(5,3,3),False)
        if L.mid:
            L.rod(Z*1064,Z*1081,5.61,Signal,8)
            L.box((5,-35,461),(26,16,272),Pale,L.pick(1.1,0,0))
            L.rod((-23,0,119),(-23,0,808),2.47,Cable,5)
            if L.hi:
                for x,h in [(-43,681),(39,717)]:
                    L.rod((x,0,h),(x,0,h+125),4.61,Pale,7)
                    L.box((x,0,h),(19,24,7),Iron)
                for k in range(15):
                    L.rod((-19,-32,65+41*k),(-19,32,65+41*k),1.74,Iron,5,False)
                L.pipe([(-23,0,122),(-43,0,66),(-44,17,44),(-74,22,6),(-137,141,7)],2.2,Cable,5,samples=12)
        # Wall saddles tie the guy wires off above the firing walk.
        if L.mid:
            for p,n in [((-186,-157,47),X),((-186,297,53),X),((359,-247,54),Y)]:
                root=v(p)
                tip=Z*705+min(verts,key=lambda q:np.linalg.norm(q-root))
                along=unit(tip-root)
                L.rod(root,tip,1.17,Iron,4,False)
                L.box(root-n*2,(18.,18.,24.),Coal)
                if L.hi:
                    L.rod(root+along*16,root+along*43,2.77,Pewter,7)
                    L.pin(root+n*5,4.11,4.67,Bronze,n,7)
def buildCrown(g):
    lookout(g)
    office(g)
    standard(g)
    mast(g)
