"""Linked casemates, stone stair flights, arched vestibules and deck edges."""
from ramparts import *
def wing(side):
    y=834*side
    x=804+302*(834-620)/660
    return [(540,y),(x,y),(1106,1280*side),(618,1660*side),(540,1540*side)]
def cheek(side):
    x=804+302*(834-620)/660
    return [(804,620*side),(x,834*side),(804,834*side)]
def ground(g):
    L=g.piece('Grade','Deck')
    L.tiled((-1020,540,-1540,1540),0,74,Flags,Rock,Rock)
    L.tiled((540,804,-834,834),0,74,Flags,Rock,Rock)
    for s in (-1,1):
        for poly in [wing(s),cheek(s)]:L.plate(poly,0,74,Flags,Rock,Rock)
        L.hit(540,817,*sorted([s*834,s*1540]),-74,0)
        L.hit(817,979,*sorted([s*951,s*1410]),-74,0)

def archskin(L,length,r,z0,h,mat=Brick,reverse=False):
    # Barrel ceiling and the return to each end spandrel.
    n=L.pick(15,9,5)
    a=np.linspace(0,pi,n+1)
    y=r*np.cos(a)
    z=z0+h*np.sin(a)
    count=max(1,int(round(length/338.))) if not L.far else 1
    for j in range(count):
        x=v([j/count,(j+1)/count])[:,None]*length
        p=xyz(x,y,z)
        uv=np.stack(np.meshgrid(np.linspace(0,1,n+1),[0,1]),axis=-1)
        N=-unit(xyz(0,np.cos(a)/r,np.sin(a)/h))
        shade=.81+.16*np.sin(a)
        L.grid(p,mat,N=np.broadcast_to(N,p.shape),uv=uv,shade=np.tile(shade,2))
    for value,normal in [(0,-X),(length,X)]:
        upper=xyz(value,y,SOFFIT)
        lower=xyz(value,y,z)
        L.grid([upper,lower],Joint,N=np.tile(normal,(2,len(y),1)))
    # Curved transverse bands spring from the stone piers at regular bays.
    if L.mid:
        num=max(1,int(round(length/358.)))
        for i in range(num):
            x0=(.5+i)*length/num
            a=np.linspace(0,pi,L.lod(14,8))
            y=(r-9.2)*np.cos(a)
            z=z0+(h-9.2)*np.sin(a)
            x=v([x0-14,x0+14])[:,None]
            p=xyz(x,y,z)
            N=-unit(xyz(0,np.cos(a)/r,np.sin(a)/h))
            L.grid(p,blockmat(L),N=np.broadcast_to(N,p.shape))
            for s in (-1,1):
                u=x0+14*s
                q=xyz(u,(r+1)*np.cos(a),z0+(h+1)*np.sin(a))
                L.grid([xyz(u,y,z),q],Warm,N=np.tile(X*s,(2,len(y),1)))
                L.box((x0,s*(r-5.3),z0-10.),(37.,22.,24.),blockmat(L),L.pick(1.47,0,0))
    if not L.far:
        # Flat spring lines transition into the dark dado.
        for s in (-1,1):
            L.box((length*.5,s*(r-2),z0+2),(length+1,19,21),Warm,L.pick(2.1,0,0))

def decks(g):
    # End halls use transverse vaults. Long galleries on both sides have
    # their own vaults, spring courses and individual destructible bays.
    for front in (True,False):
        name='GateDeck' if front else 'PostDeck'
        a,b=((380,804) if front else (-1020,-560))
        L=g.piece(name,'Deck',parent='GateInner' if front else 'RearInner')
        L.tiled((a,b,-834,834),DECK,35,Pave)
        center=581 if front else -779
        radius=141 if front else 158
        for side in (-1,1):
            with L.at((center,207*side,0),angles=(0,0,90*side)):
                archskin(L,627,radius,257,128)
        with L.at((center-radius,0,0)):
            archskin(L,2*radius,207,249,136)
        L.hit(center-radius,center+radius,-834,834,345,SOFFIT)
        if front:
            for s in (-1,1):L.plate(cheek(s),DECK,35,Pave)
    for s in (-1,1):
        label=signletter(s)
        y0,y1=sorted([s*834,s*1540])
        for a,b,key in [(-1020,-240,'RearWalk'),(-240,540,'SideWalk')]:
            L=g.piece(key+label,'Deck',parent=('Aft' if a==-1020 else 'Fore')+label)
            L.tiled((a,b,y0,y1),DECK,35,Pave)
            with L.at((a,1175*s,0)):
                archskin(L,b-a,281,246,139)
            L.hit(a,b,y0,y1,351,SOFFIT)
        L=g.piece('Bastion'+label,'Deck',parent='Face'+label)
        L.plate(wing(s),DECK,35,Pave)
        with L.at((540,1175*s,0)):
            archskin(L,287,281,246,139)
        # Tight steps of coverage under the angled gun platform and garita.
        L.hit(540,805,*sorted([s*834,s*1560]),343,DECK)
        for j in range(3):
            x0=805+j*83
            a=834+max(0,(x0-862)*1.84)
            b=1548-(x0-805)*.76
            L.hit(x0,x0+85,*sorted([s*a,s*b]),SOFFIT,DECK)
        L.hit(626,839,*sorted([s*1560,s*1626]),SOFFIT,DECK)

def inward(g):
    # Each opening at courtyard level links the arcade to an exterior door
    # or the opposite casemate. The gallery springers remain above players.
    for name,p,yaw,w in [('GateInner',(380,0,0),180,1668),('RearInner',(-560,0,0),0,1668),
                         ('SideInnerR',(-90,834,0),-90,940),('SideInnerL',(-90,-834,0),90,940)]:
        L=g.piece(name)
        mid=w<1000
        with L.at(p,angles=(0,0,yaw)):
            W=w if mid else 734
            r=162 if mid else 175
            c=Panel(L,W,0,SOFFIT,66,Rock,Joint,seed=len(name)*21)
            c.build(r,0,211,114)
            if L.mid:c.molding(r,211,114,24,10.6,Cut,L.pick(13,7,5),foot=True)
            L.box((3.41,0,382),(17,W,27),Cut,L.pick(2.3,0,0))
            if not mid:
                for s in [-1,1]:
                    with L.at(Y*s*(w+W)*.25):
                        width=(w-W)*.5
                        a=Panel(L,width,0,SOFFIT,66,Ochre,Joint,seed=s*11+23)
                        a.build()
                        if L.mid:
                            L.box((4,0,56),(13,width,112),Joint)
                            L.box((7.3,0,114),(18,width,13),blockmat(L),L.pick(1.7,0,0))
                            L.box((4,0,382),(17,width,27),Cut,L.pick(1.7,0,0))
                            L.box((6,-s*(width*.5-21),183),(18,43,366),Cut,L.pick(2.2,0,0))
                        if L.hi:
                            L.box((-68,0,27),(8,width-7,54),Brick)
            elif L.mid:
                for s in (-1,1):
                    L.box((3.7,s*358,47),(8,217,94),Damp)
                    L.box((5.9,s*358,97),(14,219,11),blockmat(L),L.pick(1.4,0,0))
        if mid:
            # At the back of the gallery these piers transfer each thrust
            # into the cross passage instead of leaving a thin edge open.
            s=1 if name.endswith('R') else -1
            for x in (-520,340):
                L.solid(x-27,x+27,*sorted([s*894,s*957]),0,258,Joint,1.53 if L.hi else 0)

def stair(L):
    n=24;rh=DECK/n;run=719.;t=run/n
    w=92.
    # Close the triangular underside to ground. Top facets use individual
    # worn treads nearby, with a continuous sloped collider at every detail.
    slope=DECK/run
    if not L.far:
        for i in range(n):
            x=i*t
            z=(i+1)*rh
            c=blockmat(L)
            L.box((x+t*.5-1.11,0,z-9.6),(t+2.38,w*2,19.2),c,L.pick(1.46,0,0))
            if L.hi:
                L.box((x-2.27,0,z-3.1),(3.86,w*2+1,5.8),blockmat(L),.86)
        for s in (-1,1):
            p=[]
            for j in range(n):
                p.extend([[t*j,s*(w-.24),j*rh],[t*(j+1),s*(w-.24),j*rh]])
            p=v(p[1:]);q=p.copy();q[:,2]=0
            uv=np.stack([p[:,[0,2]],q[:,[0,2]]])/run
            L.grid([p,q],Rock,N=np.tile(Y*s,(2,len(p),1)),uv=uv)
        L.face([[run,-w,0],[run,w,0],[run,w,DECK],[run,-w,DECK]],Rock,X)
    else:
        p=v([[0,-w,0],[run,-w,DECK],[run,w,DECK],[0,w,0]])
        L.face(p,Cut,unit(Z-X*slope))
        for s in (-1,1):L.face([[0,w*s,0],[run,w*s,0],[run,w*s,DECK]],Rock,s*Y)
    L.collider((run*.5,0,0),(run,w*2,DECK),rise=slope)
    # A stone cheek on the open side carries a handrail with square iron posts.
    L.beam((0,w,13),(run,w,DECK+13),25,42,Joint,L.pick(1.92,0,0))
    L.beam((0,w,31),(run,w,DECK+31),31,11,Cut,L.pick(1.24,0,0))
    L.collider((run*.5,w,DECK*.5+39),(run,24,134),rise=slope)
    if L.mid:
        L.rod((0,w,99),(run,w,DECK+99),3.7,Coal,L.pick(7,4,3))
        for i in range(8):
            x=i*run/7.
            z=x*slope
            L.box((x,w,z+66),(6.1,6.1,69.),Coal,L.pick(.43,0,0))
            if L.hi:
                L.box((x,w,z+35),(15.1,14.4,7.2),Iron,1.1)
                L.pin((x,w,z+98),4.6,6.34,Aged,Z,5)
        if L.hi:
            L.rod((0,w,67),(run,w,DECK+67),1.68,Iron,6)
            L.rod((12,-w+1,102),(run-12,-w+1,DECK+85),3.21,Coal,7)
            for x in np.linspace(13,run-198,5):
                L.rod((x,-w+1,94+x*slope),(x,-w-37,94+x*slope),2.21,Iron,5)
            L.rod((run-12,-w+1,DECK-3),(run-12,-w+1,DECK+85),3.37,Coal,6)

def railing(L,start,end):
    a=planar(start)+Z*DECK;b=planar(end)+Z*DECK
    length=np.linalg.norm(a-b)
    yaw=degrees(atan2((b-a)[1],(b-a)[0]))
    L.beam(a+Z*11.,b+Z*11.,24,22,Joint,L.pick(1.7,0,0))
    L.collider((a+b)*.5+Z*48,(length,16.3,96),yaw)
    for h in ([51.,94.] if L.mid else [94.]):
        L.rod(a+Z*h,b+Z*h,2.4 if h<90 else 3.2,Coal,L.pick(6,4,3),False)
    count=max(2,round(length/L.pick(107,157,301)))
    for i in range(count+1):
        p=a+(b-a)*i/count
        L.box(p+Z*58,(5.1,5.1,73.),Coal)
        if L.hi:
            L.box(p+Z*23,(12.7,12.7,5.1),Oxide,.83)
            L.pin(p+Z*94,4.71,5,Aged,Z,6)

def flights(g):
    for (a,b,w),label in zip(g.stairs,['R','L']):
        L=g.piece('Steps'+label,'Deck',parent='SideInner'+label)
        with L.at(a,angles=(0,0,90. if label=='R' else -90.)):stair(L)
    for name,edge,side,parent in [
            ('EastRail',((398,-848),(398,846)),((-308,-848),(393,-848)),'GateDeck'),
            ('WestRail',((-580,848),(-580,-846)),((130,848),(-580,848)),'PostDeck')]:
        L=g.piece(name,'Fittings','Steel',parent)
        railing(L,*edge);railing(L,*side)
    L=g.piece('EastPost','Fittings','Steel','GateInner')
    wallboard(L,(363,-483,193),(96,49),'arrow',-X)
    L.hit(351,380,-536,-431,163,223)
    L=g.piece('WestPost','Fittings','Steel','RearInner')
    wallboard(L,(-543,493,187),(79,83),'sector',X)
    L.hit(-560,-538,448,538,143,232)
def portal(g):
    # Steel-strapped oak leaves have been pushed into the deep stone entry.
    for s in (-1,1):
        L=g.piece('Leaf'+signletter(s),'Fittings','Steel','Gate')
        with L.at((704,s*153,0),angles=(0,0,180.+s*4.8)):
            L.hit(-6,150,-11,11,0,245)
            L.box((73,0,115),(149,11.74,227),Slats)
            if L.mid:
                n=L.lod(9,4)
                for j in range(n):
                    dx=148/n
                    x=(j+.5)*dx
                    height=207.+108.*sin(acos((149.-x)*.00641))
                    L.box((x,0,height*.5+2),(dx-.27,14.14,height),plank(L),L.pick(.97,0,0))
                for z in [29,116,203]:
                    L.box((70,0,z),(154,18.3,13.4),Coal,1.33 if L.hi else 0)
                    if L.hi:
                        for x in range(5,148,19):L.pin((x,9.3*s,z),2.27,2.43,Aged,s*Y,6)
                L.latheRing((124,11*s,132),8.43,1.77,Bronze,L.pick(13,7,5),axis=Y)
    L=g.piece('Arms','Wall','Concrete','CapGate')
    L.solid(795,837,-175,175,385,465,Cut,2.11)
    L.rect((837.3,0,425),324.,73.,'name')
    L.solid(699,828,-76,76,465,586,Joint,2.67)
    L.rect((828.4,0,524),121,116,'crest')
    if L.mid:
        L.box((765,0,588),(149,168,17),Cut,1.84)
        L.box((819,0,468),(44,363,9.13),blockmat(L),1.27)
        L.box((823,0,381),(46,364,11.21),blockmat(L),1.27)
        for x,s in [(824,1),(769,-1)]:
            L.face([(x,-94,592),(x,94,592),(x,0,622)],Warm,X*s)
        for s in (-1,1):
            L.box((806,s*76,522),(55,16.2,109),Warm,1.66)
            L.beam((797,s*97,586),(797,0,624),74,15,Cut,1.77)
            if L.hi:
                for z in [479,561]:L.box((811,s*76,z),(51,25,11.),blockmat(L),1.05)
    L=g.piece('Dedication','Wall','Concrete','Postern')
    L.solid(-1052,-1016,-152,152,348,412,Cut,1.8)
    L.rect((-1052.37,0,381),276,59,'motto',-X)
    if L.mid:
        L.box((-1038,0,413),(44,321,11.1),Warm,1.36)
        for s in (-1,1):L.box((-1043,s*145,378),(21,16,69),Warm,.97)

def shell(g):
    ground(g)
    exterior(g)
    decks(g)
    inward(g)
    flights(g)
    portal(g)
