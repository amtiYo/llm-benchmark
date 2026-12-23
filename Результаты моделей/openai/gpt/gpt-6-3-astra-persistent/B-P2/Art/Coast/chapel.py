"""Stella Maris, a fishermen's chapel with an open campanile and side door."""
from masonry import *

REAR=-574.
FRONT=816.
W=342.
N0=-522.
N1=760.
IN=292.
CROWN=805.
PITCH=.64
SPAN=394.
TC=v([656.,-502.,0])
TH=160.
DECK=848.
DomeBlue=paint('455b5b',.67,.17,.57)
RoseGlass=paint('ffffff',.24,.14,.19,'rose',glow=.36)
Frieze=orig('border',.78,.11,.46)
RoofClay=paint('b45d3c',.84,0,.62,'tile',crop=(.18,.37,.31,.16))
EdgeClay=paint('d37645',.79,.02,.57,'metal')
Tarnish=paint('8c7a4f',.58,.59,.56)
Timber=fade(Wood,.82)

def roof(z):return CROWN-PITCH*abs(z)

def cross(L,p,h,w,t,m,flared=False):
    p=v(p)
    L.box(p+Z*h*.5,(t,t,h),m,L.pick(t*.13,0,0))
    L.box(p+Z*h*.71,(t*1.03,w,t*.97),m,L.pick(t*.12,0,0))
    if L.hi and flared:
        for dy,dz in [(-w*.5,h*.71),(w*.5,h*.71),(0,h)]:
            L.box(p+Y*dy+Z*dz,(t*1.33,t*1.79,t*1.79),m,t*.19)

def surround(L,p,r,wide,m):
    """Splayed carved ovolo and bead facing local +X."""
    n=L.pick(31,18,12)
    points=[(-2,r+wide),(10,r+wide),(14,r+wide*.83),(14,r+wide*.56),
            (20,r+wide*.51),(20,r+wide*.33),(12,r+wide*.24),(8,r),(-4,r)]
    if not L.hi:points=[points[j] for j in [0,1,6,7,8]]
    L.lathe(p,points,m,n,axis=X,flat=True,caps=False)
    if L.hi:L.latheRing(v(p)+X*15.3,r+wide*.74,2.1,fade(m,.84),34,X)

def capDetails(L,y,z1,width=51,depth=16,base=True,step=47):
    """Raised alternating corner stones at a reveal or a buttress."""
    n=max(1,round(z1/step))
    if L.hi:
        for j in range(n):
            h=z1/n
            w=width*(1 if j%2==0 else .756)
            pos=(depth*.5-2.1,y,(j+.5)*h)
            L.box(pos,(depth,w,h-.71),hewn(j+int(431*y)),0)
    elif L.mid:L.box((depth*.5-2.1,y,z1*.5),(depth,width*.88,z1),Cut)
    if base:
        L.box((depth*.5-1.11,y,31.61),(depth+12.91,width*1.17,63.22),Buff,L.pick(1.11,0,0))
        L.box((depth*.5-1.11,y,z1-17.41),(depth+10.71,width*1.13,32.13),Cut,L.pick(.97,0,0))

def pilaster(L,y,z,seed=1):
    L.box((16,y,z*.5),(37.4,48.6,z),Ashlar)
    L.box((24,y,13.67),(59.17,66.97,127.34),Buff,L.pick(1.81,0,0))
    L.box((24,y,z-15.67),(57.96,63.61,31.34),Buff,L.pick(1.67,0,0))
    if L.mid:
        for zz,hh in [(83.6,14.31),(z-35.67,9.21)]:
            L.box((22.17,y,zz),(52.47,56.71,hh),hewn(seed+int(zz)))
        if L.hi:
            for j in range(7):
                L.box((18.41,y,116.1+56.73*j),(35.14,48.79,54.76),hewn(seed+j,.95))
    L.hit(0,39,y-24,y+24,0,z)

def lightWindow(L,rad,sill,spring,d=48,gem=True,skin=Cut):
    panel=Panel(L,1,0,582,d)
    panel.gap=rad
    if L.mid:
        panel.molding(rad,spring,rad,16.3,12.41,skin,seg=L.pick(11,7,5),sill=sill)
        if L.hi:
            L.box((6.41,0,sill-14.41),(20.41,rad*2+32.67,8.7),Buff,1.31)
    # The upper fanlight has retained its stained glass. The rest is open.
    fan(L,-d*.61,rad,spring,gem)
    if L.mid:
        x=-d*.61
        for y in (-rad+1.6,rad-1.6):
            L.box((x,y,(sill+spring)*.5),(7.11,5.17,spring-sill),Wrought)
        L.box((x,0,(sill+spring)*.5),(6.67,5.71,spring-sill),Wrought)
        L.box((x,0,sill+(spring-sill)*.39),(7.41,rad*2,4.7),Wrought)
        if L.hi:
            for s in (-1,1):
                y=s*rad*.84
                L.box((x,y,(sill+spring)*.5),(5.14,2.41,spring-sill),Wrought)
                L.box((x,s*rad*.927,(sill+spring)*.5),(2.21,rad*.109,spring-sill),
                      paint('497c85',.19,.13,.08,'white',glow=.24))
            L.box((x-.1,0,sill+2.7),(7.61,rad*2,5.4),Wrought)
def fan(L,x,r,z,pane=True):
    n=L.pick(11,7,5)
    a=np.linspace(0,pi,n+1)
    if pane:
        points=xyz(x,r*np.cos(a),z+r*np.sin(a))
        uv=np.stack([.5-.48*np.cos(a),.5-.48*np.sin(a)],axis=-1)
        L.face(points,RoseGlass,X,uv)
        L.face(points-X*.89,RoseGlass,-X,uv)
    if not L.mid:return
    L.box((x,0,z),(9.71,2*r+4.41,8.6),Wrought,L.pick(.87,0,0))
    L.pipe(xyz(x,(r-1.61)*np.cos(a),z+(r-1.61)*np.sin(a)),3.41,Wrought,L.pick(4,3,3),caps=False)
    if L.hi:
        for j in range(1,6):
            angle=pi*j/6
            d=v([0,cos(angle),sin(angle)])
            p=v([x,0,z])
            L.beam(p+d*4,p+d*r,4.71,4.71,Wrought,normal=X)

def door(L,edge,height,angle,hinge=0,tone=Teak):
    """Open, iron-strapped oak door leaf in its current angle."""
    for s in (-1,1):
        a=angle if np.isscalar(angle) else angle[s>0]
        with L.at((hinge,s*edge,0),angles=(0,0,a*s)):
            h=height-4.1
            L.solid(-2.41,edge-1.11,-5.7,5.7,2.31,height,tone,1.31)
            if L.far:continue
            for z in [13.67,.47*h,h-9.17]:
                L.box((edge*.47,0,z),(edge*1.02,14.41,14.31),fade(tone,.69),L.pick(1.4,0,0))
                L.box((edge*.47,.11,z+1.1),(edge*.85,16.1,7.17),Wrought)
            if L.hi:
                for x in [9.71,edge-11.91]:
                    L.box((x,0,h*.5+2.31),(11.81,14.11,h),fade(tone,.86),.91)
                for j in range(6):
                    x=edge*.5+(j-2.5)*edge*.127
                    L.box((x,0,height*.5+1),(edge*.121,12.37,h),beamwood(j*3),0)
                for z in [13.67,.47*h,h-9.17]:
                    L.pin((.84,0,z-11.1),4.61,24.21,Wrought,Z,6)
                    for x in [12.1,edge*.57,edge*.84]:
                        L.pin((x,-7.83*s,z+.91),1.71,1.14,Aged,-Y*s,5)
                for d in (-1,1):
                    L.pin((edge-15.41,7.41*d,121.31),7.61,2.91,Bronze,Y*d,7)
                    L.latheRing((edge-15.41,10.81*d,114.41),8.43,1.61,Aged,9,Y)

def foundation(G):
    L=G.piece('Slab','Foundation')
    L.square(REAR-9,FRONT+11,-354,354,-76,0,Pavers,Stone,291)
    L.square(481,829,-676,-354,-76,0,Flags,Stone,283)
    a=np.linspace(pi/2,1.5*pi,L.pick(26,16,10))
    poly=rim(a,293,0)+X*(REAR-9)
    pad(L,poly,0,76,Pavers,Stone,Buff,291)
    L.hit(-843,-583,-148,148,-76,0)
    L.hit(-737,-583,-262,262,-76,0)
    if L.mid:
        for s in (-1,1):
            L.box((REAR+610,302*s,.47),(1211.67,81.41,2.14),fade(Flags,.74))
        # A low engraved threshold and a pair of flanking weathered blocks.
        L.box((797,0,1.6),(77.31,224.61,5.11),Cut,L.pick(.84,0,0))
        L.box((787,-502,1.33),(81.61,151.61,4.17),Buff,L.pick(.77,0,0))

def front(G):
    L=G.piece('Portal')
    with L.at((FRONT,0,0)):
        p=Panel(L,W*2,0,414,FRONT-N1,Ashlar,Plaster,seed=197)
        p.build(106,0,242,106)
        p.molding(106,242,106,25.6,23.41,Cut,seg=L.pick(15,9,6),sill=0,foot=True)
        for s in (-1,1):
            capDetails(L,s*314,553,51.61,16.41,True,55.1)
            L.box((6.41,s*241,44.31),(22.91,186.41,88.62),Buff,L.pick(1.21,0,0))
            if L.mid:
                L.box((8.11,s*240.41,91.74),(33.14,185.71,9.84),Cut,L.pick(1.1,0,0))
                # Pilasters framing the architrave.
                L.box((15.74,s*161,187.31),(39.51,37.41,374.62),Ashlar,L.pick(2.31,0,0))
                L.box((21.1,s*161,345.16),(57.61,55.31,28.31),Cut,L.pick(2.11,0,0))
                L.box((21.1,s*161,39.14),(59.61,55.71,78.28),Buff,L.pick(2.11,0,0))
                if L.hi:
                    L.pin((32.41,s*161,79),15.31,255.7,hewn(651+s),Z,14)
                    for z in [87.14,321.13]:L.latheRing((32.41,s*161,z),16.41,3.41,Buff,13)
        L.box((21.17,0,379.47),(55,418.71,18.41),Buff,L.pick(2.41,0,0))
        L.box((21.17,0,413.1),(53.71,402,53.41),Cut,L.pick(1.7,0,0))
        L.box((21.17,0,445.87),(64.14,439.51,16.61),Buff,L.pick(1.84,0,0))
        if L.mid:L.rect((48.46,0,411.7),191.41,47.84,'dedication',X)
        fan(L,-22,105.4,242.6,False)
        door(L,106,238,(35.41,46.13),16.61)
    gable(G)
    L=G.piece('Rose','Pane','Glass')
    center=v([788,0,592])
    L.hit(780,795,-84,84,508,676)
    for s in (-1,1):
        L.disc(center+X*s,85.41,RoseGlass,X*s,L.pick(41,25,14))
    if L.mid:
        for t in np.linspace(0,pi,4,endpoint=False):
            d=v([0,cos(t),sin(t)])
            L.beam(center-d*84.61,center+d*84.61,3.14,5.31,Wrought,normal=X)
        for s in (-1,1):
            L.latheRing(center+X*3*s,28.3,3.41,Aged,L.pick(16,9,6),X)
        if L.hi:
            for t in np.linspace(0,tau,8,endpoint=False):
                p=center+v([3.11,43.84*cos(t),43.84*sin(t)])
                L.latheRing(p,22.17,1.87,Wrought,8,X)

def gable(G):
    L=G.piece('Gable')
    base=414
    rad=84
    center=592
    def top(y):return CROWN-24-PITCH*np.abs(y)
    def cover(y,bot,cap):
        y=np.broadcast_to(y,(2,len(y)))
        z=np.stack(np.broadcast_arrays(bot,cap,y[0])[:2],axis=0)
        uv=np.stack([.5-y/(2*W),1-(z-base)/387],axis=-1)
        L.grid(xyz(FRONT,y,z),Ashlar,uv=uv)
        L.grid(xyz(N1,y,z),Plaster,uv=uv,flip=True)
    for s in (-1,1):
        y0,y1=sorted([W*s,rad*s])
        ys=np.linspace(y0,y1,L.pick(5,3,2))
        cover(ys,base,top(ys))
        y=v(sorted([0,s*W]))
        L.grid([xyz(N1,y,top(y)),xyz(FRONT,y,top(y))],Buff,flip=True)
        L.grid([xyz(N1,y,base),xyz(FRONT,y,base)],Buff)
        yz=v([(s*W,base),(s*W,top(W))])
        L.grid([xyz(x,yz[:,0],yz[:,1]) for x in [N1,FRONT]],Buff,flip=s<0)
        L.hit(N1,FRONT,s*84,s*342,base,578)
        L.hit(N1,FRONT,s*84,s*211,578,677)
    a=np.linspace(0,pi,L.pick(21,13,9))
    y=-rad*np.cos(a);t=rad*np.sin(a)
    cover(y,base,center-t)
    cover(y,center+t,top(y))
    L.grid([xyz(x,y,center-t) for x in [N1,FRONT]],Buff,flip=True)
    L.grid([xyz(x,y,center+t) for x in [N1,FRONT]],Buff)
    L.hit(N1,FRONT,-84,84,base,center-rad)
    L.hit(N1,FRONT,-119,119,center+rad,752)
    surround(L,(FRONT,0,center),rad,38.7,Cut)
    if L.mid:
        with L.at((N1,0,center),angles=(0,0,180)):
            surround(L,(0,0,0),rad,24.31,Buff)
        if L.hi:
            for j,t in enumerate(np.linspace(0,tau,16,endpoint=False)):
                p=v([832,105*cos(t),center+105*sin(t)])
                L.pin(p,4.61,5.41,Buff,X,7)
    L.box((806,0,813),(66.41,59.81,36.1),Cut,L.pick(2.27,0,0))
    cross(L,(807,0,823),89.44,62.41,13.41,Cut,True)
    L.hit(777,839,-29,29,788,835)

def back(G):
    L=G.piece('Rear')
    with L.at((N0,0,0)):
        p=Panel(L,2*W,0,561,N0-REAR,Plaster,Ashlar,seed=179)
        p.build(209,0,231,184)
        p.molding(209,231,184,30,17.41,Cut,seg=L.pick(21,12,7),sill=0,foot=True)
        top=v([[-W,560],[0,781],[W,560]])
        for x,m,n in [(0,Plaster,X),(REAR-N0,Ashlar,-X)]:
            L.face(xyz(x,top[:,0],top[:,1]),m,n)
        for s in (-1,1):
            L.face([(0,0,781),(0,s*W,560),(REAR-N0,s*W,560),(REAR-N0,0,781)],Cut,unit(Y*s*PITCH+Z))
            L.box((-52,s*317,292),(19.17,49.41,584),Cut,L.pick(2.1,0,0))
            if L.mid:L.box((3.17,s*241,229.71),(36.41,63.31,21.37),Buff,L.pick(1.87,0,0))
        L.hit(REAR-N0,0,-227,227,561,680)
        L.hit(REAR-N0,0,-77,77,680,763)
        if L.mid:
            L.box((11.31,0,533.61),(15.73,441.7,76.74),Ashlar,L.pick(1.1,0,0))
            L.rect((19.37,0,531.41),217.71,54.47,'dedication',X)
            cross(L,(17.13,0,574.1),138,89.41,12.67,Teak,True)

def sideWalls(G):
    bays=np.linspace(N0,N1,5)
    for s in (-1,1):
        for j,(x0,x1) in enumerate(zip(bays,bays[1:])):
            L=G.piece(('North' if s>0 else 'South')+str(j))
            w=x1-x0
            with L.at(((x0+x1)*.5,s*W,0),angles=(0,0,s*90)):
                p=Panel(L,w,0,563,W-IN,Ashlar,Plaster,seed=j+s*131)
                opening=j==0 and s==1
                busy=j==3 and s<0
                if opening:
                    p.build(84,0,201,84)
                    p.molding(84,201,84,20,16.72,Cut,seg=L.pick(13,7,5),sill=0,foot=True)
                    fan(L,-18,83.8,201,True)
                    door(L,84,197,(41.41,48.71),16.41)
                elif busy:p.build()
                else:
                    p.build(63,132,324,63)
                    lightWindow(L,63,132,324,W-IN,gem=not(s==1 and j==2))
                if not opening and not busy:
                    L.box((1.41,0,44.41),(17.31,w-.21,88.82),Stone)
                    if L.mid:L.box((6.41,0,91.81),(18.71,w-.49,11.86),Buff)
                if j<3:
                    y=-s*w*.5
                    pilaster(L,y,526,j*9+s)
                if not busy:
                    L.box((3.73,0,526.11),(38.71,w-.41,28.42),Buff)
                    if L.mid:L.box((9.77,0,546.13),(53.11,w-.31,16.1),Cut)
                # The nave's painted dado is visible from every entrance.
                if L.mid and not opening:
                    L.box((-51.11,0,36.71),(4.31,w-.61,73.42),fade(Plaster,.73))
                    L.rect((-53.51,0,83.16),w-.71,21.41,Frieze,-X)
                    if L.hi:
                        L.box((-53.61,0,96.41),(9.14,w-.51,6.14),Buff,.97)
                        L.box((-53.61,0,7.17),(12.47,w-.51,14.34),Buff,1.14)

def tileCorrugation(u):
    return 7.41*np.maximum(np.cos(u*tau),0)**.68+1.57*(1-np.cos(u*tau))

def roofsheet(L,x0,x1,side,span,endA=False,endB=False):
    """Run of pantiles laid along the fall of the roof. Each eave is open
    between the downturned caps and the timber fascia behind it."""
    count=max(1,round((x1-x0)/244.61))
    divisions=np.linspace(x0,x1,count+1)
    for xa,xb in zip(divisions,divisions[1:]):
        n=max(1,round((xb-xa)/20.44))
        f=np.linspace(0,n,L.pick(n*5,n*2,1)+1)
        x=xa+f/n*(xb-xa)
        dz=tileCorrugation(f) if not L.far else np.full(len(f),3.7)
        streaks=L.r.uniform(.943,1)
        for j in range(2 if L.hi else 1):
            t=np.array([0.,1.]) if not L.hi else v([j,j+1])*.5
            z=roof(t[:,None]*span)+dz
            p=xyz(x[None,:],side*t[:,None]*span,z)
            if L.hi and j==1:
                p[-1,:,1]+=side*(.83*np.sin(x*.45)+1.2*np.sin(x*.09))
                p[-1,:,2]+=.97*np.cos(x*.041)
            uv=np.stack(np.meshgrid(f/n,[0,1]),axis=-1)
            L.grid(p,Cotta,flip=side<0,uv=uv,shade=streaks)
        under=xyz(x,side*span,roof(span)-9.33)
        uv=np.stack(np.meshgrid(f/n,[.81,.94]),axis=-1)
        L.grid([p[-1],under],fade(Cotta,.72),flip=side<0,uv=uv)
        # Exposed boards continue to the ridge behind the rafters.
        a=v([xa,xb])
        yy=np.array([0.,span])[:,None]
        L.grid(xyz(a,side*yy,roof(yy)-27.4),Wood,flip=side>0)
    if span>380:
        L.box(((x0+x1)*.5,side*(span-6.1),roof(span)-17.41),(x1-x0,17.41,24.73),Timber)
        if L.hi:
            for j,x in enumerate(np.linspace(x0+21,x1-21,max(1,round((x1-x0)/64)))):
                p=v([x,side*(span-69),roof(span-69)-29])
                q=v([x,side*(span-11),roof(span-11)-29])
                L.beam(p,q,12.41,14.61,beamwood(j,.9))
    for x,s,finish in [(x0,-1,endA),(x1,1,endB)]:
        a=v([x,0,CROWN-18]);b=v([x,side*span,roof(span)-18])
        if finish:
            L.beam(a,b,25.41,42.71,hewn(int(x)),L.pick(1.41,0,0))
            if L.mid:
                L.beam(a+Z*19.41,b+Z*19.41,31.61,10.41,EdgeClay,L.pick(.97,0,0))
                L.beam(a-Z*22.16,b-Z*22.16,28.14,12.31,Buff,L.pick(1.06,0,0))
                if L.hi:
                    for q in np.linspace(a,b,14):
                        L.box(q+X*s*14.61,(6.47,23.41,13.74),Cut,angles=(degrees(atan(-PITCH*side)),0,0))
    L.collider(((x0+x1)*.5,side*span*.5,roof(span*.5)-11),(span,x1-x0,31),90*side,-PITCH)

def ridge(L,x0,x1):
    a=np.linspace(0,pi*1.04,L.pick(6,4,3))
    n=max(1,round((x1-x0)/47.31)) if L.hi else 1
    cells=np.linspace(x0,x1,n+1)
    for j,(p,q) in enumerate(zip(cells,cells[1:])):
        x=v([p,q-4.1,q-2.7,q+.64]) if L.hi else v([p,q])
        r=v([17.1,17.14,19.16,19.11]) if L.hi else v([18,18])
        pos=xyz(x[:,None],r[:,None]*np.cos(a),796.7+r[:,None]*np.sin(a))
        L.grid(pos,fade(EdgeClay,L.r.uniform(.83,1)),flip=True)
        if j==0:L.face(pos[0],RoofClay,-X)
        if j==n-1:L.face(pos[-1],RoofClay,X)

def truss(L,x,s):
    t=roof(293)-53.61
    if not L.mid:return
    L.beam((x,0,739),(x,s*303,t),18.74,23.47,Timber)
    L.beam((x,0,532.61),(x,301*s,532.61),22.61,26.67,beamwood(int(x),.83))
    if s==1:L.box((x,0,641.7),(27.41,29.61,218.14),Timber)
    L.beam((x,0,563.74),(x,s*151,647.17),13.67,16.41,Timber)
    if L.hi:
        L.box((x,265*s,531.31),(24.17,10.16,29.67),Wrought)
        L.box((x,283*s,502.34),(42.61,53.61,33.71),Cut,1.14)
        L.beam((x,286*s,467.11),(x,232*s,524.7),19.17,23.61,Timber)
        if s==1:
            L.box((x,0,542.17),(29.51,33.61,47.41),Wrought)
            L.pin((x+14,0,541),4.61,4.31,Aged,X,6)

def roofStructure(G):
    for s in (-1,1):
        for j,(x0,x1) in enumerate([(-614,122),(122,858)]):
            L=G.piece(('RN' if s>0 else 'RS')+str(j),'Roof')
            if s==-1 and j==1:
                roofsheet(L,x0,496,s,SPAN)
                roofsheet(L,496,x1,s,W,endB=True)
            else:roofsheet(L,x0,x1,s,SPAN,endA=j==0,endB=j==1)
            if s==1:ridge(L,x0,x1)
            for x in ([-419,-74] if j==0 else [239,559]):truss(L,x,s)
            if L.mid:
                for y in (91,191,269):
                    L.box(((x0+x1)*.5,y*s,roof(y)-38.1),(x1-x0,19.4,25.6),Timber,angles=(degrees(atan(-s*PITCH)),0,0))
                if s==1:L.box(((x0+x1)*.5,0,758.7),(x1-x0,27.41,30.14),Timber)

def towerClock(L,z):
    L.pin((0,0,z),92,11.31,Buff,X,L.pick(32,18,11))
    if L.mid:surround(L,(11,0,z),83,18.61,Cut)
    L.disc((11.67,0,z),83.8,'clock',X,L.pick(37,23,13))
    # Both dial faces stopped at the same time.
    for j,(theta,r) in enumerate([(pi*.31,48.17),(-pi*.43,65.71)]):
        p=v([14+j*3,0,z]);d=Y*sin(theta)+Z*cos(theta)
        L.beam(p-d*9.41,p+d*r,4.31,7.14-j*2.7,Wrought,normal=X)
    if L.mid:
        L.pin((19,0,z),6.31,5.21,Bronze,X,11)
        if L.hi:
            for a in np.linspace(0,tau,12,endpoint=False):
                L.pin((27.7,95.3*sin(a),z+95.3*cos(a)),3.64,4.21,Tarnish,X,7)

def towerFace(L,j):
    width=2*TH if j%2==0 else 2*(TH-41)
    if j==0:
        front=Panel(L,width,0,354,41,Ashlar,Plaster,seed=617)
        front.build(76,0,197,76)
        front.molding(76,197,76,15.61,14.61,Cut,seg=L.pick(11,7,5),sill=0,foot=True)
        fan(L,-12,75.61,197,False)
        p=Panel(L,width,354,794,41,Stone,Plaster,seed=681)
        p.build(24,408,481,24)
        if L.hi:p.molding(24,481,24,7.51,8.7,Cut,seg=7,sill=408)
        towerClock(L,650)
        L.box((4,0,339.71),(24.11,311,19.61),Cut)
    elif j in (2,3):
        p=Panel(L,width,0,554,41,Stone,Plaster,seed=47*j)
        p.build(32,187,372,32)
        if L.mid:p.molding(32,372,32,12.6,13,Cut,seg=L.pick(9,5,3),sill=187)
        p=Panel(L,width,554,794,41,Ashlar,Plaster,seed=659*j)
        if j==2:
            p.build(27,602,707,27)
            if L.hi:p.molding(27,707,27,11.7,9.7,Cut,seg=7,sill=602)
        else:
            p.build()
            towerClock(L,655)
    else:
        Panel(L,width,0,794,41,Ashlar,Plaster,seed=347).build()
    if j!=1:
        L.box((4.41,0,548.11),(17.61,width,17.17),Buff)
        if j:
            L.box((8.67,0,57.41),(31.21,width,114.82),Buff)
            L.box((8.61,0,121.31),(36.11,width,16.41),Cut)
        else:
            for s in (-1,1):L.box((7.41,126*s,59.41),(23.14,57.71,118.82),Buff)
        if j%2==0:
            for s in (-1,1):capDetails(L,139*s,794,53.61,16.41,step=47)
        elif L.mid:
            for s in (-1,1):
                L.box((3.41,s*132,395),(16.67,51.61,790),Ashlar)
    L.box((-11.21,0,795.71),(65.74,width,33.67),Buff)

def campanile(G):
    for j in range(4):
        L=G.piece('B'+str(j))
        with L.at(TC,angles=(0,0,j*90)):
            with L.at(X*TH):towerFace(L,j)
    L=G.piece('Deck','Deck')
    with L.at(TC):
        L.square(-186,186,-186,186,798,848,Flags,Buff,364,(-121,7,-82,82))
        if L.mid:
            for j in range(4):
                with L.at(angles=(0,0,90*j)):
                    L.box((170,0,799),(29.41,367,21.41),Cut)
                    L.box((187,0,834),(12.41,388,14.14),Buff)
                    if L.hi:
                        for k in range(6):
                            L.box((166,k*57.41-144,778.61),(23.44,23.51,31.41),hewn(j*9+k))
    L=G.piece('Ladder','Ladder','Steel')
    with L.at((611,-502,0)):
        ladder(L,DECK,42,(Wrought,Aged),climb=59)
        if L.mid:
            for z in [97,307,512,749]:
                for s in (-1,1):
                    L.box((-68,42*s,z),(24.61,11.16,12.41),Pewter)
            if L.hi:
                L.rod((-67,-73,0),(-67,-73,806),2.71,Iron,7)
                for z in [173,474,731]:
                    L.box((-62,-73,z),(22.61,29.47,39.17),Wrought,2.1)
                    L.oval((-49,-73,z),(10.61,9.14,13.17),WarmBulb,8,5)
    G.socket((611,-502,0),(611,-502,DECK),(710,-502,DECK),91)
    for group in range(2):
        L=G.piece('Gallery'+str(group))
        for j in [group,group+2]:
            width=320 if j%2==0 else 238
            with L.at(TC,angles=(0,0,j*90)):
                with L.at(X*160):
                    p=Panel(L,width,DECK,1238,41,Ashlar,Plaster,seed=891+j)
                    p.build(91,903,1084,91)
                    if L.mid:
                        p.molding(91,1084,91,16.14,12.7,Cut,seg=L.pick(11,7,4),sill=903,foot=True)
                    L.box((5.41,0,877.31),(36.71,width,30.14),Buff)
                    L.box((-13,0,941.6),(10.14,183.17,7.41),Wrought)
                    L.hit(-21,-7,-91,91,903,944)
                    if L.mid:
                        for y in [-71,-41,-21,0,21,41,71]:
                            L.rod((-13,y,901),(-13,y,941),2.31,Wrought,L.pick(6,4,3),False)
                        if j%2==0:
                            for s in (-1,1):capDetailsShort(L,s*139)
    bell(G)
    hip(G)
def capDetailsShort(L,y):
    L.box((6.41,y,1051),(16.61,46.1,313.31),Cut)
    L.box((8.81,y,1102),(25.71,52.61,21.67),Buff,L.pick(1.23,0,0))

def bell(G):
    L=G.piece('Bell','Fittings','Steel')
    with L.at(TC):
        L.hit(-53,53,-55,55,1072,1219)
        L.hit(-21,21,-141,141,1181,1213)
        L.box((0,0,1192.71),(37.41,274.61,38.67),Wrought,L.pick(2.17,0,0))
        L.box((0,0,1166.11),(35.41,159.71,31.64),Teak,L.pick(2.13,0,0))
        n=L.pick(20,11,8)
        profile=[(1074,57.61),(1079,57.61),(1086,49.41),(1094,44.1),
                 (1117,35.81),(1143,29.61),(1151,26.61),(1157,16.91),
                 (1158,6.41),(1137,9.41),(1133,21.31),(1119,25.61),(1083,44.71),(1074,47.61),(1074,57.61)]
        if not L.hi:profile=[profile[j] for j in [0,2,5,7,10,13,14]]
        L.lathe(O,profile,Aged,n,caps=False)
        L.rod((0,0,1064),(0,0,1151),5.41,Wrought,L.pick(9,6,4))
        L.oval((0,0,1081),(12.41,12.41,14.17),Wrought,L.pick(12,7,4),L.pick(7,4,3))
        if L.mid:
            for z,r in [(1081.21,56.11),(1144,30.41)]:
                L.latheRing((0,0,z),r,1.91,Bronze,L.pick(16,8,5))
            for s in (-1,1):
                L.box((0,51.81*s,1179.74),(39.84,8.31,69.14),Wrought,L.pick(1.01,0,0))
            L.latheRing((0,77.84,1173.41),37.61,3.14,Tarnish,L.pick(22,12,6),Y)
            L.pipe([(36,78,1176),(43,81,1141),(61,95,1071),(89,108,968),(99,113,858)],1.87,Cord,L.pick(6,4,3))

def hip(G):
    L=G.piece('Crown','Roof')
    with L.at(TC):
        L.solid(-184,184,-184,184,1218,1264,Buff,1.61)
        L.box((0,0,1255),(388,388,19.61),Cut,L.pick(1.31,0,0))
        L.box((0,0,1221),(356,356,28.41),Cut)
        L.hit(-105,105,-105,105,1264,1367)
        L.hit(-38,38,-38,38,1367,1428)
        for j in range(4):
            with L.at(angles=(0,0,j*90)):
                if L.hi:
                    for k in range(8):
                        L.box((168,k*43-149,1200),(25.41,21.61,28.41),hewn(j*8+k))
                for s in [-1,1]:
                    n=L.pick(36,7,1)
                    u,t=np.meshgrid(np.linspace(0,1,n+1),np.linspace(0,1,L.pick(3,2,2)))
                    width=189*(1-t)+7*t
                    offset=tileCorrugation(u*9)*(1-t) if L.hi else 0
                    points=xyz(width,s*u*width,1262+162*t+offset)
                    L.grid(points,Cotta,uv=np.stack([u,1-t],axis=-1),flip=s<0)
                p=v([187,187,1263]);q=v([5,5,1426])
                L.rod(p,q,10.64,EdgeClay,L.pick(10,6,4))
                if L.hi:
                    for t in np.arange(.06,.98,.14):
                        L.rod(blend(p,q,t),blend(p,q,t)+unit(p-q)*4.11,12.71,EdgeClay,6,False)
                L.beam((188,-191,1263),(188,191,1263),14.51,11.21,EdgeClay)
        L.lathe((0,0,1423),[(-11,21),(1,23),(14,9.61),(21,8.41)],Patina,L.pick(17,10,6))
        L.oval((0,0,1446.51),(16.71,16.71,15.24),Bronze,L.pick(16,10,6),L.pick(8,5,4))
        cross(L,(0,0,1456),60.81,43.74,7.17,Wrought,True)

def apse(G):
    for j in range(3):
        L=G.piece('Apse'+str(j))
        with L.at((REAR,0,0),angles=(0,0,120+60*j)):
            p=Panel(L,279,0,386,44,Stone,Plaster,(lambda z:282,lambda z:238,pi/6),seed=43+j*111)
            if j==1:p.build()
            else:
                p.build(33,153,276,33)
                if L.mid:
                    p.molding(33,276,33,12.41,12,Cut,seg=L.pick(9,5,4),sill=153)
                    L.box((259.71,0,230.1),(8.41,4.14,155.47),Wrought)
                    L.box((259.71,0,263.47),(8.41,68.41,5.31),Wrought)
            a=np.linspace(-pi/6,pi/6,L.pick(10,6,3))
            wedge(L,a,[(278,0),(291,0),(291,54),(281,68)],Buff,closed=True)
            wedge(L,a,[(278,341),(289,352),(294,354),(294,372),(278,372)],Cut,closed=True)
            if L.mid:
                t=np.linspace(pi/6,-pi/6,L.pick(11,7,3))
                L.grid([rim(t,236,319),rim(t,236,343)],Frieze,flip=False)
                wedge(L,a,[(240,66),(240,92),(231,92),(231,81)],Buff,closed=True)
                if j==1:
                    # Maritime votive mosaic in a curved, lime-plaster recess.
                    alpha=np.linspace(-.492,.492,L.pick(20,12,6))
                    L.grid([rim(alpha,233.41,286.81),rim(alpha,233.41,172.01)],orig('sail',.73,.14,.41))
                    if L.hi:
                        for z in [169.71,288.74]:
                            L.pipe(rim(alpha,232,z),3.41,Tarnish,6)
                        for s in (-1,1):
                            v1=az(s*.492)*232.1
                            L.rod(v1+Z*169.71,v1+Z*288.74,3.41,Tarnish,6)
    L=G.piece('Conch','Roof')
    with L.at((REAR,0,0)):
        for j in range(4):
            start=pi*.5+j*pi*.25
            end=start+pi*.25
            u,t=np.meshgrid(np.linspace(0,1,L.pick(57,12,4)),np.linspace(0,1,L.pick(3,2,2)))
            angle=start+(end-start)*u
            d=306.41-(306.41-7)*t
            z=383.61+t*219.61
            offset=tileCorrugation(u*11)*(1-.59*t) if L.hi else 2.71
            L.grid(rim(angle,d,z+offset),Cotta,uv=np.stack([u,1-t],axis=-1))
            L.grid(rim(angle,d,z-26.74),Plaster,flip=True)
            u0=az((start+end)*.5)
            L.collider(u0*154.11+Z*481,(307,142,36),degrees((start+end)*.5),-.734)
            if L.mid:L.rod(az(start)*302+Z*389,az(start)*7+Z*609,7.41,EdgeClay,L.pick(9,6,4))
        a=np.linspace(pi/2,1.5*pi,L.pick(41,23,11))
        wedge(L,a,[(291,357),(306,357),(306,388),(291,388)],Buff,closed=True)
        if L.hi:
            for t in np.linspace(pi/2,1.5*pi,13):
                d=az(t)
                L.beam(d*258+Z*388,d*9+Z*570,11.31,13.16,Timber,normal=Z)

def pew(L):
    L.hit(-25,29,-78,78,0,91)
    L.box((0,0,45.61),(52.17,156.71,6.41),Teak,L.pick(.97,0,0))
    L.box((22.11,0,66.81),(6.13,158.11,46.21),beamwood(171),0,angles=(0,8.91,0))
    for s in (-1,1):
        L.box((0,s*75.17,35.41),(47.41,7.61,70.82),beamwood(12+s))
        if L.mid:L.box((0,s*75.37,71.61),(56.81,10.31,6.14),fade(Teak,1.16))
        if L.hi:
            L.box((0,s*75.17,5.61),(56.47,11.31,11.22),Teak)
            L.box((14,s*75.17,78.67),(21.64,8.61,17.74),Teak)
            L.pin((14,s*70.37,87.31),10.81,9.61,Teak,Y*s,6)
            L.pin((14,s*80.3,87.31),4.61,.91,Tarnish,Y*s,5)
    if L.mid:
        L.box((25.31,0,89.41),(9.41,161.14,7.61),fade(Teak,1.1))
        L.box((34.14,0,63.41),(19.17,144.1,3.41),Teak)
        L.box((21.11,0,14.61),(7.41,154,14.41),fade(Wood,.74))
    if L.hi:
        L.box((42.7,0,67.67),(2.81,147.81,8.61),fade(Teak,.94))
        for y in (-37,31):
            L.box((20.73,y,69.81),(6.81,6.81,41.71),fade(Teak,.86),angles=(0,8.91,0))
        for j in range(L.r.randint(0,3)):
            # Well-used hymnals with cloth board bindings and brass spines.
            with L.at((-3,j*38-39,49.41),angles=(0,0,L.r.uniform(-11,11))):
                L.box((0,0,1.67),(23.43,16.91,3.34),fade(Cream,.83))
                L.box((0,0,3.84),(24.61,17.71,1.01),[Ruddy,DomeBlue,SlateBlue][j])
                L.box((0,-8.4,1.94),(24.61,1.37,4.31),[Ruddy,DomeBlue,SlateBlue][j])
                L.box((0,0,4.5),(7.17,.73,.41),Bronze)

def candle(L,p,height=42,scale=1):
    p=v(p)
    if L.hi:
        profile=[(0,7),(4,7),(8,2.9),(21,2.4),(27,6.4)]
        L.lathe(p,v(profile)*scale,Bronze,6,caps=False)
    else:L.pin(p,3.41*scale,27*scale,Bronze,Z,6)
    L.pin(p+Z*27.4*scale,3.17*scale,(height-27)*scale,Cream,Z,L.pick(7,5,4))
    L.oval(p+Z*(height+3.1)*scale,v([2.31,2.31,4.47])*scale,WarmBulb,L.pick(5,4,3),3)

def furnishings(G):
    for s in (-1,1):
        L=G.piece('Pews'+str(int(s>0)),'Fittings','Equipment')
        for j,x in enumerate((-167,-12,143,298,453)):
            yaw=6.7 if j==0 and s==1 else (-2.67 if s<0 and j==4 else .61*sin(j*3.1))
            with L.at((x,s*177,0),angles=(0,0,yaw)):pew(L)
    L=G.piece('Altar','Fittings')
    L.solid(-788,-501,-178,178,0,14.41,fade(Cut,.91),1.81)
    L.solid(-687,-584,-115,115,14,34.41,Buff,2.1)
    L.solid(-677,-594,-104,104,34,107.61,Ashlar,2.11)
    L.solid(-697,-574,-126,126,107,124,Cut,2.31)
    if L.mid:
        L.box((-635,0,102.74),(99,219,11.31),Buff,L.pick(1.36,0,0))
        L.rect((-593.41,0,51.61),193.41,24.17,Frieze,X)
        L.box((-591.1,0,77.1),(6.61,193.61,6.64),Buff)
        for s in (-1,1):
            L.pin((-593,84*s,33),10.71,74.41,Cut,Z,L.pick(11,7,5))
            candle(L,(-647,s*84,124),61)
            if L.hi:
                candle(L,(-629,s*57,124),49,.78)
                L.pin((-593,84*s,35),13.11,9.71,Buff,Z,9)
                L.pin((-593,84*s,91),13.11,10.71,Buff,Z,9)
        L.box((-662.61,0,130.3),(27.41,39.14,12.61),Teak,L.pick(1.4,0,0))
        cross(L,(-662,0,134.31),56.4,36.71,5.41,Tarnish)
        if L.hi:
            # Open missal on a small oak reading slope.
            with L.at((-601,-4.41,130.7),angles=(0,14.17,-2.61)):
                L.box((0,0,-1.7),(34.11,53.14,5.43),Teak,.81)
                for s in (-1,1):
                    L.box((0,s*11.41,3.17),(28.41,22.64,4.41),Cream,.54,angles=(s*9.41,0,0))
                    for j in range(11):L.box((j*1.93-10,s*11.51,5.51),(.46,14.31,.27),Iron,angles=(s*9.41,0,0))
    L=G.piece('Font','Fittings')
    p=v([624,-192,0])
    L.collider(p+Z*52,(72,72,104))
    shape=[(0,39.11),(13,39.11),(19,29.61),(23,19.41),(61,16.67),
           (71,25.61),(77,27.61),(92,39.4),(100,39.4),(100,32.14),(78.61,21.64),(76,1.1)]
    if not L.hi:shape=[shape[j] for j in [0,2,4,7,9,10]]
    L.lathe(p,shape,Cut,L.pick(16,10,7),flat=True)
    if L.mid:
        L.disc(p+Z*83.21,24.41,paint('405152',.17,.25,.06),Z,L.pick(17,11,7))
        L.latheRing(p+Z*94.71,39.31,2.11,Buff,L.pick(18,9,6))
    L=G.piece('Lights','Fittings','Steel')
    L.hit(9,141,-66,66,317,429)
    p=v([75,0,333.41])
    L.rod(p+Z*58,p+Z*439,3.61,Wrought,L.pick(8,5,3))
    n=L.pick(22,11,7)
    a=np.linspace(0,tau,n+1)
    wedge(L,a,[(69,0),(69,17.11),(63.4,17.11),(63.4,0)],Wrought,center=p,closed=True,wrap=True)
    if L.mid:
        for j in range(8):
            d=az(tau*j/8)
            if j%2==0:L.pipe([p+d*66.4+Z*13,p+d*41.11+Z*53,p+Z*86],2.41,Aged,L.pick(6,4,3))
            q=p+d*66.41+Z*16.41
            if L.hi:candle(L,q,46,.71)
            else:L.pin(q,2.41,32,WarmBulb,Z,5)
        L.latheRing(p+Z*2,68.71,2.31,Tarnish,n)
        L.latheRing(p+Z*17.41,68.71,2.31,Tarnish,n)
        L.oval(p+Z*81,(12.41,12.41,17.41),Bronze,L.pick(11,7,4),L.pick(7,4,3))
    G.loot=[(-407,-154,0),(-281,24,0),(361,0,0),(651,156,0),(698,-450,848)]

def build(level):
    g=Group('Chapel','C',level)
    for fn in (foundation,front,back,sideWalls,roofStructure,apse,campanile,furnishings):fn(g)
    return g
