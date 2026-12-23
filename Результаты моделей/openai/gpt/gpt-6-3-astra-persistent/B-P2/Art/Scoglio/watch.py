"""Maritime post. Old observation hut, mast, binocular rangefinder and ensign."""
from galleries import *
HUT=[(1400,-1406),(1494,-1500),(2076,-1500),(2170,-1406),
     (2170,-742),(2076,-648),(1494,-648),(1400,-742)]

def lantern(L,p,n=X,industrial=False):
    """Caged salt-resistant deck light, in the local frame of its wall."""
    with L.at(p,R=np.stack((n,unit(np.cross(Z,n)),Z),axis=-1)):
        L.box((3,0,0),(13,19,44),Bow)
        if L.far:return
        L.pin((13,0,-13),9.2,28,Tube if industrial else Honey,Z,L.pick(12,6,4))
        for z in (-17,15):L.pin((13,0,z),13,5,Oxide,Z,L.pick(12,6,4))
        if L.hi:
            for a in range(-2,3):
                q=az(a*pi/5)*11+X*13
                L.rod(q-Z*13,q+Z*15,1.3,Iron,5,False)
            for z in [-6,6]:L.latheRing((13,0,z),11,1.2,Bronze,12)
            L.lathe((13,0,17),[(0,15),(6,11),(8,7)],Oxide,12,flat=True)
            L.pin((13,0,25),4.4,6,Bronze,Z,8)

def tower(g):
    for i,(p,w,yaw),a,b in boundaries(HUT):
        label='Watch'+str(i//2)
        if i%2==0:
            L=g.piece(label,parent='RoofL')
        with L.at(p+Z*ROOF,angles=(0,0,yaw)):
            S=Escarp(L,w,a,b,0,353,46,0,Joint,Tide)
            if i%2==0:
                S.bay(0,0,0,0)
                if L.mid:
                    for z,h in [(0,48),(272,39),(317,23)]:
                        S.sillband(z,h,9,Warm if z!=272 else Bow)
                    if L.hi:
                        pipe=12
                        L.pin((19,0,4),9,320,Oxide,Z,9)
                        for z in (14,102,228,319):L.pin((19,0,z),12,8,Bronze,Z,8)
            elif i in (1,3):
                S.bay(96,0,234,37,2)
                if L.mid:
                    S.sillband(7,29,9,Warm,True)
                    S.sillband(320,25,11,Warm)
                    for side in (-1,1):
                        L.box((5,side*186,183),(13,78,109),Rock)
                        if i==3 or side==1:
                            with L.at((13,side*186,189)):
                                wallboard(L,(3,0,0),(65,65),'crest' if side>0 else 'station',base=Oxide,margin=3,height=5)
                        else:
                            L.rect((12,side*186,181),69,92,'panel')
                    wallboard(L,(14,0,302),(202,51),'post',base=Bar,margin=5,height=15)
                if i==3:
                    lantern(L,(14,132,227))
                    if L.hi:
                        L.pipe([(9,132,227),(9,132,317),(9,222,317),(9,222,346)],2.3,Cable,5)
                else:
                    # Recessed olive door folded hard back to the jamb.
                    L.box((-58,177,114),(13,165,217),Bow)
                    if L.hi:
                        for z in [24,138,209]:L.box((-65,177,z),(4,159,9),Marine)
                        L.box((-71,229,109),(9,34,4),Helm,1)
                        for y in range(108,255,15):L.box((-66,y,168),(3,2,68),Marine)
            else:
                r=213 if i==7 else 185
                S.bay(r,108,243,0)
                if L.mid:
                    for z,h,d,m in [(17,39,9,Warm),(93,21,19,Salt),(245,33,12,Bow),(322,24,11,Salt)]:
                        S.sillband(z,h,d,m)
                    for y in (-r,-r*.36,r*.36,r):
                        L.box((-19,y,177),(25,9,147),Marine)
                        if L.hi:L.box((-5,y,177),(6,14,146),Oxide)
                    L.box((-16,0,249),(52,r*2+8,13),Marine)
                    L.box((-16,0,109),(52,r*2+8,14),Marine)
                    if i==7:
                        # Enameled hinged storm shutters, upper half raised.
                        for j in range(3):
                            y=(j-1)*142
                            with L.at((9,y,245),angles=(0,19,0)):
                                L.box((54,0,1),(107,139,7),Bar)
                                for x in [9,101]:L.box((x,0,6),(12,132,6),Oxide)
                                if L.hi:
                                    for a0 in range(-58,59,15):
                                        L.box((54,a0,7),(84,5,4),Marine)
                        for side in (-1,1):L.rod((-3,side*216,129),(101,side*203,213),3,Bronze,6)
            if L.mid:
                S.sillband(342,11,26,Oxide)
                if i in (1,3,7):
                    for y in (-w*.42,w*.42):
                        L.box((11,y,163),(25,24,327),blockmat(L))
                        L.box((13,y,31),(33,33,64),Warm)
    A=g.piece('WatchRoof','Deck',parent='RoofL')
    A.plate(HUT,TOWER,31,Pave,tile=374)
    A.hit(1400,2170,-1406,-742,TOWER-31,TOWER)
    A.hit(1494,2076,-1500,-648,TOWER-31,TOWER)
    for i in [0,2,4,6]:A.segment(HUT[i],HUT[i+1],71,TOWER-31,TOWER)
    for i,(p,w,yaw),a,b in boundaries(HUT):
        label='WatchTop'+str(i//4)
        if i%4==0:L=g.piece(label,parent='WatchRoof')
        with L.at(p+Z*TOWER,angles=(0,0,yaw)):
            if i==5:
                # The northern stair lands between the two solid returns.
                for ya,yb in [(-w*.5,-35),(211,w*.5)]:
                    L.solid(-48,0,ya,yb,0,85,Joint)
                    if L.mid:L.box((-24,(ya+yb)*.5,84),(56,yb-ya+5,16),Salt)
            else:
                S=Escarp(L,w,a,b,0,78,45,0,Joint,Joint)
                S.bay(0,0,0,0)
                if L.mid:
                    S.sillband(68,17,9,Salt)
                    if i%2:
                        L.rod((-19,-w*.5,107),(-19,w*.5,107),3.7,Oxide,L.pick(8,4,3))
                        for y in [-w*.48,0,w*.48]:L.pin((-19,y,80),4.5,32,Bronze,Z,6)
                    else:
                        L.box((-21,0,92),(45,64,42),Warm,2)
                        if L.hi:L.pin((-21,0,109),17,9,Bronze,Z,11)

def aerial(g):
    L=g.piece('Aerial','Fittings','Steel','WatchRoof')
    with L.at((1556,-1341,TOWER)):
        L.solid(-78,78,-78,78,0,37,Rock)
        L.collider((0,0,405),(112,112,765))
        L.collider((0,0,884),(36,36,232))
        if L.far:
            feet=[az(i*tau/3+pi*.37)*76+Z*34 for i in range(3)]
            tips=[az(i*tau/3+pi*.37)*39+Z*727 for i in range(3)]
            for i in range(3):
                L.rod(feet[i],tips[i],9,Bar,4,False)
                for j in range(4):
                    L.rod(blend(feet[i],tips[i],j*.25),blend(feet[i-1],tips[i-1],(j+1)*.25),4.3,
                          Flare if j%2==1 else PaintedWhite,3,False)
            L.pin((0,0,711),33,95,Bow,Z,5)
            L.pin((0,0,799),9,227,Oxide,Z,4)
            L.box((0,0,815),(371,52,43),PaintedWhite,angles=(0,0,31))
            L.box((-39,0,478),(181,95,58),Marine)
            L.box((118,76,237),(35,52,148),PaintedWhite)
            return
        if L.hi:
            L.box((0,0,41),(149,151,13),Bow,4)
            for x in (-62,62):
                for y in (-62,62):L.pin((x,y,46),7,8,Bolt,Z,7)
        # Three tapering corner rails, horizontal ties and Warren diagonals.
        def node(i,j):
            a=i*tau/3+pi*.37
            return az(a)*(72-3.1*j)+Z*(43+j*68)
        for i in range(3):
            for j in range(10):
                a=node(i,j);b=node(i+1,j);c=node(i,j+1);d=node(i+1,j+1)
                m=PaintedWhite if j in (0,1,4,5,8,9) else Flare
                L.rod(a,c,6.1,m,L.pick(7,4,3),False)
                L.rod(a,b,3.8,m,L.pick(6,3,3),False)
                L.rod(a if (j+i)%2 else b,d if (j+i)%2 else c,3.6,m,L.pick(6,3,3),False)
                if L.hi:
                    L.rod(b if (j+i)%2 else a,c if (j+i)%2 else d,2.4,Iron,5,False)
                    L.pin(a-Z*4,8.4,9,Bow,Z,6)
        for r,z,m in [(76,47,Bow),(59,336,Oxide),(55,517,Marine),(56,723,PaintedWhite)]:
            L.pin((0,0,z),r,11,m,Z,L.pick(12,6,4))
        L.pin((0,0,45),12,688,Bow,Z,8)
        L.lathe((0,0,708),[(0,36),(32,34),(68,28),(83,23)],Marine,10,flat=True)
        with L.at((0,0,794),angles=(0,0,31)):
            L.pin((0,0,-16),25,41,Iron,Z,11)
            L.box((0,0,19),(378,51,32),PaintedWhite,L.pick(6,0,0))
            L.box((0,0,36),(357,46,8),Oxide)
            for s in (-1,1):
                L.box((186*s,0,20),(11,58,43),Flare)
                if L.hi:L.rect((127*s,-25.5,19),66,22,'rack',-Y)
        L.pin((0,0,836),8,178,Oxide,Z,8)
        for z,r,h,m in [(855,17,54,PaintedWhite),(987,13,22,Marine),(1008,9,22,Sig)]:
            L.pin((0,0,z),r,h,m,Z,9)
        for i,z in enumerate([236,434,621]):
            with L.at((0,0,z),angles=(0,-6,37+i*143)):
                L.box((75,0,0),(131,14,14),Bow)
                L.rod((36,0,-66),(121,0,-6),5.5,Iron,5)
                if i!=1:
                    L.box((143,0,0),(21,39,146),PaintedWhite,L.pick(4,0,0))
                    L.box((132,0,0),(21,17,136),Marine)
                    if L.hi:
                        for z0 in (-49,49):L.box((125,0,z0),(11,41,9),Oxide)
                else:
                    # Directional microwave reflector with a small central feed.
                    L.lathe((113,0,0),[(0,18),(14,37),(31,67),(41,69),(34,46),(24,17)],PaintedWhite,L.pick(18,9,5),axis=X,flat=True)
                    L.pin((135,0,0),8,46,Iron,X,8)
                    L.pin((169,0,0),13,15,Oxide,X,8)
                    if L.hi:
                        for a in range(3):
                            t=tau*a/3
                            L.rod((153,68*sin(t),68*cos(t)),(175,0,0),1.7,Bow,4)
            if L.hi:
                for s in (-1,1):L.pin((s*28,0,z-51),4,121,Galv,Z,6)
        for x,y,z in [(36,216,382),(339,-21,541),(205,512,708)]:
            L.pin((x,y,2),8,25,Bow,Z,7)
            L.rod((x,y,21),(0,0,z),2,Iron,4,False)
        if L.hi:
            for s in (-1,1):
                L.rod((s*19,-34,41),(s*19,-28,712),3.4,Iron,6,False)
            for j in range(21):
                p=-34+j*.27;z=60+j*31
                L.rod((-19,p,z),(19,p,z),2.6,Bolt,5,False)
            L.pipe([(17,35,735),(17,35,402),(31,47,218),(59,78,49),(61,85,13),(89,121,8),(131,128,8)],4,Cable,7)
            L.box((116,119,31),(71,46,62),Bow,3)
            L.rect((152,119,33),39,24,'panel')

def rangefinder(g):
    L=g.piece('Range','Fittings','Steel','WatchRoof')
    with L.at((2011,-1003,TOWER),angles=(0,0,12)):
        L.collider((0,0,58),(71,71,116))
        L.collider((0,0,147),(47,193,39))
        n=L.pick(23,11,5)
        if L.far:
            L.pin(O,22,148,Bow,Z,6)
            L.box((0,0,149),(44,191,42),Iron)
            return
        L.lathe(O,[(0,45),(8,45),(11,31),(32,22),(97,14),(109,27)],Bow,n,flat=True)
        for z,r,h,m in [(8,34,5,Oxide),(72,19,11,Marine),(105,27,9,Bronze),(116,21,24,Bar)]:
            L.pin((0,0,z),r,h,m,Z,n)
        if L.hi:
            for a in np.linspace(0,tau,13)[:-1]:L.pin(az(a)*39+Z*7,2.7,4,Bolt,Z,6)
            L.box((-21,0,92),(19,34,23),Marine,2.2)
            L.rect((-31,0,93),29,18,'panel',-X)
            L.latheRing((0,0,113),28,2.4,Iron,21,Z)
        with L.at((0,0,149),angles=(0,-7,0)):
            L.box((0,0,0),(38,54,38),Kelp,L.pick(4,0,0))
            L.pin((0,-97,0),11,194,Bow,Y,n)
            L.rect((-19.4,0,0),39,18,'rack',-X)
            for s in (-1,1):
                for y,r,t,m in [(26,17,9,Oxide),(65,13,7,Olive),(83,18,19,Kelp)]:
                    L.pin((0,y*s,0),r,t,m,Y*s,L.pick(15,8,4))
                p=Y*(93*s)
                L.pin(p,16,24,Bow,X,n)
                L.pin(p+X*23,14,8,Iron,X,n)
                L.disc(p+X*31.2,11,Wet,X,n)
                L.pin((-14,s*7,7),5.2,16,Obsidian,-X,9)
                if L.hi:
                    for y in (31,74,89):
                        L.pin((0,y*s,0),16,2,Helm,Y*s,13)
                    L.pin((-31,s*7,7),6.2,5,Gasket,-X,9)
                    L.disc((-36.3,s*7,7),4,Wet,-X,9)
                    L.pipe([(-4,s*31,-1),(-9,s*34,-12),(-16,s*36,-25),(-31,s*36,-25)],2.5,Bronze,6)
                    L.pin((-19,s*36,-25),4,16,Rubber,-X,8)
            if L.hi:
                L.rect((20,0,-2),31,24,'station')
                L.pipe([(-18,-16,-7),(-32,-22,-9),(-32,-27,-29),(-22,-29,-48),(-7,-12,-81)],2.6,Cable,6)
        if L.hi:
            L.disc((0,0,.49),93,'range',Z,35,up=-X)
            L.latheRing((0,0,1),94,3.4,Bronze,35)
        # Arc markings align with measured azimuths on the two observation decks.
        if L.mid:
            for j in range(24):
                a=j*pi/12
                L.box(az(a)*108+Z*.61,(19 if j%3==0 else 9,3,1),Saffron if j%3==0 else Bow,angles=(0,0,degrees(a)))

def ensign(L,p,h,w,yaw):
    with L.at(p,angles=(0,0,yaw)):
        L.collider((0,0,h*.5),(26,26,h))
        L.pin((0,0,-2),9,h+11,Oxide,Z,L.pick(11,6,5))
        if L.mid:
            L.lathe(O,[(0,31),(18,31),(32,19),(107,14)],Bow,L.pick(13,7,5),flat=True)
            L.oval((0,0,h+18),(12,12,16),Bronze,L.pick(11,6,4),L.pick(6,4,3))
            L.rod((17,0,h-4),(17,0,78),1.8,Hemp,5)
        u,vv=np.meshgrid(np.linspace(0,1,L.pick(22,12,5)),np.linspace(0,1,L.pick(9,5,3)))
        x=14+w*(u*.917+.012*np.sin(10*u+vv)+.009*np.sin(19*u+2*vv))
        y=(.11*np.sin(6*u+vv*.86)+.053*np.sin(17*u+vv*1.72)+.009*np.sin(29*u-vv*6))*w*np.sqrt(u)
        z=h-19-w*(vv*.486+u*.161+.019*np.sin(12*u+4*vv)+.023*np.cos(17*u-3*vv)*u)
        L.panel(xyz(x,y,z),Silk,-Y,Silk,np.stack([u,vv],axis=-1),.34)
        if L.hi:
            for i in [0,-1]:L.pipe(xyz(x[i],y[i],z[i]),1.2,PaintedWhite,5)
            for z0 in (h-17,h-17-.486*w):L.pin((0,0,z0),12,7,Bronze,Z,10)
def flags(g):
    L=g.piece('Flag','Fittings','Steel','Causeway')
    ensign(L,(-2424,468,DECK),505,354,73)
    L=g.piece('Pennant','Fittings','Steel','RoofR')
    ensign(L,(1229,1547,ROOF),436,279,79)
