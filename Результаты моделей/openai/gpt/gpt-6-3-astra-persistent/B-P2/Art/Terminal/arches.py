"""Maritime terminal roof. Three cantilevered concrete shells with cypress soffits."""
from albabase import *
SPRING=802.
def vault(y,a,b,lift):
    q=(v(y)-.5*(a+b))/(.5*(b-a))
    return SPRING+lift*np.maximum(0.,1.-q*q)**.866
def bounds(y,a,b,lift):
    y=v(y)
    q=(y-.5*(a+b))/(.5*(b-a))
    k=np.maximum(0,1.-q*q)
    return (-1790.-k*(257. if lift>180 else 123.),1420.+k*(181. if lift>180 else 56.))
def height(x,y,a,b,lift):
    return vault(y,a,b,lift)+.013*(v(x)+1460.)
def plankpath(L,p,thick,inset,m,n=Z):
    L.stripbox(p,n*thick,v(inset),m)

def roof(g):
    for i,(a,b,lift) in enumerate(WINGS):
        label=['South','Centre','North'][i]
        L=g.piece('Roof'+label,'Roof','Concrete',['SpineLand','SpineSea','Mosaic'][i])
        n=L.pick(30 if i==1 else 18,16 if i==1 else 10,10 if i==1 else 6)
        y=bay(a,b,n)
        lo,hi=bounds(y,a,b,lift)
        z=height(lo,y,a,b,lift)
        # A thin copper drip edge sits inside the white perimeter lip.
        left=xyz(lo,y,z)
        right=xyz(hi,y,height(hi,y,a,b,lift))
        m=L.pick(8,5,1)
        for j in range(m):
            x0=blend(lo,hi,j/m);x1=blend(lo,hi,(j+1)/m)
            x=v([x0,x1])
            z=height(x,y,a,b,lift)
            roll=(y-a)/(b-a)
            uv=np.stack(np.meshgrid(roll,v([1.,0.])),axis=-1)
            p=xyz(x,y,z)
            L.grid(p+Z*56,ROOF,flip=True,uv=uv)
            # Keep the timber grain along the long axis.
            if L.hi:
                for k in range(3 if i==1 else 2):
                    q=3 if i==1 else 2
                    p0,p1=k*n//q,(k+1)*n//q+1
                    uv0=np.stack(np.meshgrid([0.,1.],np.linspace(0,1,p1-p0)),axis=-1).transpose(1,0,2)
                    L.grid(p[:,p0:p1],fade(CYPRESS,L.r.uniform(.92,1.08)),uv=uv0)
            else:L.grid(p,CYPRESS,uv=uv[...,::-1])
        for edge,s in [(left,1),(right,-1)]:
            if L.far:L.stripbox(edge-Z*7.,Z*65,X*s*39,WHITE)
            else:
                L.stripbox(edge-Z*12.,Z*71,X*s*56,[WHITE,WHITE,WHITE,WHITE])
                L.stripbox(edge-X*s*4.2+Z*46.,Z*7.,X*s*9,LEAD)
                L.stripbox(edge+X*s*62.-Z*18.,Z*16,X*s*11.,NAVY)
                if L.hi:
                    L.stripbox(edge+X*s*49.-Z*13.,Z*6.,X*s*8.,COPPER)
                    L.stripbox(edge+X*s*92.-Z*5.,Z*5.1,X*s*4.,CANDLE)
        if i!=1:
            j=0 if i==0 else -1
            L.stripbox(v([left[j],right[j]])-Z*4.,Z*61,Y*(22. if i==0 else -22.),WHITE)
        # Eight small tangent planes follow the crown walkable by parachutists.
        for m0,m1 in zip(bay(a,b,8)[:-1],bay(a,b,8)[1:]):
            y0=.5*(m0+m1)
            x0,x1=bounds(y0,a,b,lift)
            z0,z1=[height((x1+x0)*.5,j,a,b,lift) for j in (m0,m1)]
            L.collider(((x0+x1)*.5,y0,(z1+z0)*.5+21.),(m1-m0,x1-x0,75.),90,(z1-z0)/(m1-m0))
        if not L.far:
            for j in bay(a+19,b-19,L.pick(22 if i==1 else 9,9 if i==1 else 3,2)):
                x0,x1=bounds(j,a,b,lift)
                zz=height(x0,j,a,b,lift)
                # Raised seams occasionally interrupt the worn painted roof.
                L.beam((x0+35,j,zz+58),(x1-35,j,height(x1,j,a,b,lift)+58),4.8,7.3,fade(STEEL,1.12))
            if L.hi:
                for y0 in bay(a+27.,b-27.,L.pick(13 if i==1 else 6,5,3)):
                    x0,x1=bounds(y0,a,b,lift)
                    z0=height(x0,y0,a,b,lift)
                    L.beam((x0+74,y0,z0-2),(x1-74,y0,height(x1,y0,a,b,lift)-2),7.4,8.7,timber(L))
    # A silver scupper covers each valley and drains into a round downpipe.
    for i,y in enumerate([-477.,1137.]):
        L=g.get('RoofCentre')
        a=(-1790.,y,height(-1790,y,*WINGS[1])+56.)
        b=(1420.,y,height(1420,y,*WINGS[1])+56.)
        if L.mid:
            L.beam(a,b,31,9.,MID)
            for s in (-1,1):
                L.beam(v(a)+Y*18*s+Z*10,v(b)+Y*18*s+Z*10,3.8,11.,ALLOY)
            L.box((-.5*(1790-1420),y,814.),(3203.,56.6,38.),WHITE,angles=(0,-.74,0))

def leg(L,p,q,w,d,mat=WHITE,col=True):
    # A fan section broadens around the roof spring.
    p=v(p);q=v(q);dd=q-p
    side=unit(np.cross(dd,X));along=X
    rings=[]
    for t,b in [(0,1.),(.13,.91),(.63,.68),(.84,.9),(1.,1.58)]:
        c=blend(p,q,t)
        h=.5*w*b
        k=.5*d*(.93+.13*t)
        r=min(w,d)*.13*b
        corners=[(k,h-r),(k-r,h),(-k+r,h),(-k,h-r),(-k,-h+r),(-k+r,-h),(k-r,-h),(k,-h+r)]
        if L.far:corners=[(k,h),(-k,h),(-k,-h),(k,-h)]
        if not L.hi and t not in (0,.63,1.):continue
        rings.append([c+side*y+along*x for x,y in corners])
    r=v(rings)
    for i in range(len(r[0])):
        a,b=r[:,i],r[:,(i+1)%len(r[0])]
        pts=np.stack([a,b],axis=1)
        n=unit(np.cross(deriv(pts,1),deriv(pts,0)))
        arm=pts-np.mean(r,axis=1)[:,None,:]
        if np.mean(np.sum(n*arm,axis=2))<0:n=-n
        L.grid(pts,mat,N=n)
    L.face(r[0],mat,-Z);L.face(r[-1],mat,Z)
    if col:
        for i in [0,1,2]:
            a,b=blend(p,q,i/3),blend(p,q,(i+1)/3.)
            L.collider((a+b)*.5,(d+abs(b[0]-a[0])*.65,w+abs(b[1]-a[1])*.77,abs(b[2]-a[2])))
    if L.mid:
        with L.at(p):
            L.box(Z*18.,(d+13,w+19,36),CAST,L.pick(4.31,0,0))
            L.box(Z*41.,(d+9,w+8,11),STEEL,L.pick(1.71,0,0))
            if L.hi:
                for s in (-1,1):L.pin((s*d*.41,-w*.51,24),2.71,3.47,LEAD,-Y,6)

def arch(L,x,a,b,lift,d=73.,depth=81.,dark=False):
    y=bay(a,b,L.pick(28 if lift>180 else 15,16 if lift>180 else 9,8 if lift>180 else 5))
    p=xyz(x-d*.5,y,height(x,y,a,b,lift)+1.4)
    finish=CYPRESS if dark else WHITE
    L.stripbox(p,-Z*depth,X*d,[finish,finish,finish,finish])
    if L.mid:
        for i in [0,1]:
            e=p+X*(d*i+(1. if i else -1.)*3)
            L.stripbox(e-Z*(depth*.81),Z*10.,X*(9.-18.*i),LEAD if dark else fade(CAST,1.04))
        if L.hi:
            L.stripbox(p+X*11-Z*(depth+3.26),Z*6.43,X*6.87,STEEL)
            L.stripbox(p+X*(d-24)-Z*(depth+4.1),Z*8.14,X*6.31,CANDLE)

def structure(g):
    # Piers nearest the quay carry the arched terrace and sea-facing visor.
    # Their exposed feet stay clear of both boarding routes.
    for s,k in [(-1,'S'),(1,'N')]:
        for front,x,name in [(True,1320.,'ArchEast'),(False,-1667.,'ArchWest')]:
            side='East' if front else 'West'
            y0=CENTRE+838*s
            y1=CENTRE+807*s
            t=height(x,y1,*WINGS[1])
            base=(1386 if front else -1722,CENTRE+(1027 if front else 927)*s,-4)
            L=g.piece(name+k)
            leg(L,base,(x,y1,t-17.),82.,116.)
            # A second curved arm picks up the narrow edge vault.
            if L.mid:
                p=blend(base,v([x,y1,t-17]),.61)
                q=v([x,CENTRE+1120*s,height(x,CENTRE+1120*s,*WINGS[2 if s>0 else 0])-22])
                L.beam(p,q,58.,48.,CAST,L.pick(3.41,0,0))
    for label,x in [('SpineLand',-531.),('SpineSea',846.)]:
        L=g.piece(label)
        for s in (-1,1):
            y=(CENTRE+(986 if x>0 else 824)*s)
            # Rectangular concrete columns transition into short flying braces.
            baypole(L,(x,y,0),405.,53.)
            if x<0:
                baypole(L,(x,y,DECK),365.,39.)
                if L.mid:L.beam((x,y,611.),(x,CENTRE+s*1116,873.),36.,38.,CAST,L.pick(1.06,0,0))
            else:
                L.box((x,y,392.),(343.,83.,41.),WHITE)
    for label,x,parent in [('West',-1667.,'ArchWestN'),('Atrium',-531.,'SpineLand'),
                            ('Bar',652.,'SpineSea'),('East',1320.,'ArchEastN')]:
        L=g.piece('Rib'+label,'Roof','Concrete',parent)
        for i,(a,b,lift) in enumerate(WINGS):
            arch(L,x,a,b,lift,d=84 if label in ('West','East') else 57,
                 depth=82. if label in ('West','East') else 59.,dark=label in ('Atrium','Bar'))
            ys=bay(a,b,4 if i==1 else 2)
            for lo,hi in zip(ys[:-1],ys[1:]):
                z0,z1=height(x,v([lo,hi]),a,b,lift)
                L.collider((x,.5*(lo+hi),(z0+z1)*.5-32.),(hi-lo,84.,71.),90,(z1-z0)/(hi-lo))
    roof(g)
