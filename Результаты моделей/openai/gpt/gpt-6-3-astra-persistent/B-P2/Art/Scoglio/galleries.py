"""Playable stairs and open casemates, with load-bearing gallery cross walls."""
from battery import *

def stair(L,run,rise,width,tower=False):
    slope=rise/run
    L.collider((run*.5,0,0),(run,width,rise),rise=slope)
    n=round(rise/18)
    step=run/n;h=rise/n
    w=width*.5
    # Full spandrel, plinth and step returns. The remaining elevation per tread
    # is half a riser either side of the continuous play surface.
    for s in (-1,1):
        for u in range(2 if L.mid else 1):
            t=run/(2 if L.mid else 1)
            a=t*u;b=a+t
            side=[(a,s*w,0),(b,s*w,0),(b,s*w,b*slope)]
            if a>0:side+=[(a,s*w,a*slope)]
            L.face(side,Joint,s*Y,[(x/t-u,1-z/rise) for x,y,z in side])
        # Treads reveal a salt-darkened leading edge.
        a=v((0,s*(w+8),12));b=v((run,s*(w+8),rise+12))
        if L.mid:
            L.beam(a,b,24,33,Rock)
            L.beam(a+Z*19,b+Z*19,31,9,Salt)
        else:
            L.beam(a,b,25,34,Rock)
        # Low stone curbs topped by patinated handrails.
        e=a+Z*77;f=b+Z*77
        if L.mid:L.rod(e,f,4.2,Oxide,L.pick(7,4,3))
        if L.hi:
            L.rod(e-Z*34,f-Z*34,2,Bar,6)
            for q in (e,f):
                L.pin(q-Z*5.1,7.6,11,Bronze,Z,8)
                L.oval(q+Z*10,(7,7,9),Oxide,9,5)
        for t in np.linspace(0,1,L.pick(7,4,2)):
            p=blend(a,b,t)
            if L.mid:
                L.rod(p+Z*16,p+Z*77,4.6,Bow,L.pick(7,4,3))
                if L.hi:L.pin(p+Z*16,9.3,17,Bronze,Z,8)
            if t==0 or t==1:
                L.box(p+Z*21,(33,37,67),blockmat(L))
                if L.hi:
                    L.box(p+Z*54,(42,43,9),Salt,2)
                    L.box(p+Z*45,(39,39,7),Damp)
        L.collider((run*.5,s*(w+7),rise*.5+49),(run,18,98),rise=slope)
    L.face([(0,-w,0),(run,-w,0),(run,w,0),(0,w,0)],Damp,-Z)
    L.face([(run,-w,0),(run,-w,rise),(run,w,rise),(run,w,0)],Joint,X)
    if L.far:
        L.face([(0,-w,0),(run,-w,rise),(run,w,rise),(0,w,0)],Pave,unit(Z-X*slope))
        return
    for i in range(n):
        a,b=i*step,(i+1)*step
        z=(i+.95)*h
        L.face([(a,-w,z),(a,w,z),(b,w,z),(b,-w,z)],blockmat(L,1.02),Z)
        L.face([(a,-w,z),(a,w,z),(a,w,z-h),(a,-w,z-h)],blockmat(L,.86),-X)
        if L.hi:
            L.box((a+.5,0,z-1.6),(5.5,width+3,4),blockmat(L),skip=[1])
            for s in (-1,1):
                L.face([(a,s*w,z-h),(a,s*w,z),(b,s*w,z)],Salt,s*Y)
    if tower:
        for i in range(1,n,4):
            L.rect((step*i-.19,0,i*h+.39*h),103,h*.61,'strip',-X)

def balustrade(L,a,b,height=87,stone=False):
    c,length,yaw=edge(a,b)
    with L.at(c,angles=(0,0,yaw)):
        w=length*.5
        L.hit(-32,0,-w,w,0,height)
        if stone:
            L.box((-23,0,height*.46),(46,length,height*.92),Joint)
            L.box((-23,0,height-5),(53,length,12),Salt)
            if L.hi:
                for y in np.linspace(-w+11,w-11,max(2,round(length/304)+1)):
                    L.box((-22,y,height*.5+4),(55,37,height+9),Warm)
                    L.box((-22,y,height+14),(61,48,13),Salt)
            return
        L.box((-17,0,11),(34,length,22),Warm)
        if L.far:return
        for z,r,m in [(height,4.4,Oxide),(54,2.1,Bar)]:
            if z!=height and not L.hi:continue
            L.rod((-17,-w,z),(-17,w,z),r,m,L.pick(7,4,3))
        n=max(1,round(length/188))
        for i in range(n+1):
            y=(i/n-.5)*length
            L.rod((-17,y,20),(-17,y,height),4.6,Bow,L.pick(7,4,3))
            if L.hi:
                L.pin((-17,y,21),8,12,Oxide,Z,7)
                L.pin((-17,y,height-6),6.4,11,Bronze,Z,7)

def flights(g):
    parents=('LoggiaL','LoggiaR','RoofL','RoofR','WatchRoof')
    for j,(a,b,width) in enumerate(g.stairs):
        L=g.piece('Stair'+str(j+1),'Deck',parent=parents[j])
        e=v(b)-v(a)
        with L.at(a,angles=(0,0,degrees(atan2(e[1],e[0])))):
            stair(L,np.linalg.norm(e[:2]),e[2],width,j==4)
    for s in (-1,1):
        k=signletter(s)
        L=g.parts['ScoglioLanding'+k]
        with L.at((0,0,DECK)):
            if s==1:balustrade(L,(-1840,619),(-1840,1820),83,True)
            else:balustrade(L,(-1840,-1820),(-1840,-619),83,True)
        L=g.parts['ScoglioLoggia'+k]
        with L.at((0,0,DECK)):
            for a,b in [(-1840,-1357),(-1083,-338)]:
                if s<0:a,b=b,a
                balustrade(L,(a,1820*s),(b,1820*s))
        L=g.parts['ScoglioTerrace'+k]
        with L.at((0,0,DECK)):
            a,b=-338,860
            if s<0:a,b=b,a
            balustrade(L,(a,1820*s),(b,1820*s),79,True)
        L=g.parts['ScoglioFlank'+k]
        with L.at((0,0,DECK)):
            a,b=s*1820,s*760
            if s<0:a,b=b,a
            balustrade(L,(860,a),(860,b))
        L=g.parts['ScoglioRoof'+k]
        with L.at((0,0,ROOF)):
            a,b=s*1890,s*760
            if s<0:a,b=b,a
            balustrade(L,(1140,a),(1140,b),77,True)
    with g.parts['ScoglioCauseway'].at((0,0,DECK)):
        balustrade(g.parts['ScoglioCauseway'],(-1840,-620),(-1840,620),83,False)
    with g.parts['ScoglioDrum'].at((0,0,DECK)):
        balustrade(g.parts['ScoglioDrum'],(860,760),(860,-760))
    with g.parts['ScoglioRoof'].at((0,0,ROOF)):
        balustrade(g.parts['ScoglioRoof'],(1140,760),(1140,-760),77,True)

def plots(g):
    for j,point in enumerate(g.trees):
        L=g.piece('Planter'+str(j+1),'Fittings',parent='Court')
        with L.at(point):
            for a in [0,45]:L.collider((0,0,20),(175,175,40),yaw=a)
            octagon=np.linspace(pi/8,2*pi+pi/8,9)
            # Faceted pools of soil. The 210 cm inside allows separate trees.
            if L.mid:
                wedge(L,octagon,[(121,0),(121,33),(106,33),(106,14)],Joint,closed=False,wrap=True)
                wedge(L,octagon,[(128,30),(128,44),(101,44),(101,30)],Warm,closed=True,wrap=True)
                if L.hi:
                    for i in range(8):
                        a0=octagon[i]+.004;a1=octagon[i+1]-.004
                        wedge(L,np.array([a0,a1]),[(129,42),(129,48),(100,48),(100,42)],blockmat(L),closed=True)
                    for i in range(19):
                        p=az(L.r.uniform(0,tau))*L.r.uniform(48,92)
                        L.oval(p+Z*29,(L.r.uniform(2,8),L.r.uniform(2,7),L.r.uniform(2,6)),blockmat(L,.63),5,3)
                L.pin((0,0,0),106,28,Dust,Z,9)
            else:
                L.pin((0,0,0),124,44,Warm,Z,8)
        g.light('Planter'+str(j+1),v(point)+v([0,105 if point[1]<0 else -105,65]),185,True)
        if L.mid:
            s=1 if point[1]<0 else -1
            q=v(point)+Y*(103*s)+Z*48
            L.pin(q,14,4,Bow,Z,10);L.pin(q+Z*3,11,2,Honey,Z,9)

def vault(L,start,end,center,rad,cap,depth,flatten=.16,ribs=2):
    if L.far:return
    angles=np.linspace(pi,0,L.pick(13,7,5))[None,:]
    ys=center+rad*np.cos(angles)
    zh=cap-depth+depth*np.sin(angles)**(1-flatten)
    end=end(ys) if callable(end) else end
    n=max(1,ceil(np.max(v(end)-start)/624))
    for j in range(n):
        xa=blend(start,end,j/n);xb=blend(start,end,(j+1)/n)
        p0=xyz(xa,ys,zh);p1=xyz(xb,ys,zh)
        N=unit(xyz(0,np.cos(angles)*-depth/rad,-np.sin(angles)))
        uv=np.stack(np.meshgrid(np.linspace(0,1,len(angles[0])),[0.,1.]),axis=-1)
        L.grid(np.concatenate([p0,p1]),Brick,N=np.concatenate([N,N]),uv=uv,shade=.79)
        for s in [0,-1]:
            pts=v([p0[0,s],p1[0,s]])
            L.grid([pts,pts+Z*(depth+6)],Joint,N=np.tile((-1 if s==0 else 1)*Y,(2,2,1)))
    for s in [-1,1]:
        P=xyz(start if s<0 else end,ys,zh)[0]
        Q=P.copy();Q[...,2]=cap+6
        L.grid([P,Q],Damp,N=np.broadcast_to(s*X,(2,len(P),3)))
    if not L.hi:return
    for i in range(ribs):
        x=blend(start,end,(i+.5)/ribs)
        a=xyz(x-19,ys,zh-17)[0]
        b=a+X*38
        L.grid([a,b],Salt,N=np.concatenate([N,N]))
        for side in (-1,1):
            p=a if side<0 else b
            L.grid([p,p+Z*23],Warm,N=np.broadcast_to(side*X,(2,len(a),3)))
            for j in [0,-1]:
                y=ys[0,j];k=-1 if j==0 else 1
                L.box((p[j,0]+19*side,y-k*9,cap-depth-14),(47,32,28),Warm)
                L.box((p[j,0]+19*side,y-k*9,cap-depth-31),(39,25,18),Damp)

def doors(g):
    def inner(name,fromX,toX,y,z,cap,rad,anchor,parent=None):
        L=g.piece(name,parent=parent)
        s=1 if y>0 else -1
        wall=(toX-fromX)
        with L.at((anchor,y+35*s,z),angles=(0,0,90*s)):
            yaw=s*pi*.5
            width=min(anchor-fromX,toX-anchor)*2
            S=Escarp(L,width,0,0,0,cap-z,70,0,Tide,Tide)
            S.bay(rad,0,232,99,1)
            if L.mid:
                for a in (-1,1):
                    L.box((-74,a*(rad+12),119),(13,29,235),Warm)
                if L.hi:
                    with L.at((-70,0,0),angles=(0,0,180)):
                        S.molding(rad,232,99,wide=12,extrude=8,mat=Warm,seg=9)
        for a,b in [(fromX,anchor-width*.5),(anchor+width*.5,toX)]:
            if b-a>1:L.solid(a,b,y-35,y+35,z,cap,Tide)
        return L
    for s in (-1,1):
        k=signletter(s)
        for i,(y,end,anchor) in enumerate([(390,2689,1700),(1100,2500,1860)]):
            L=inner('Pierces'+k+str(i),920,end,y*s,0,498,159,anchor)
            if i==0 and L.mid:
                for x in [1250,2205]:
                    wallboard(L,(x,(y-39)*s,185),(135,67),'path',n=-Y*s,base=Marine,height=8)
        for i,(y,end,anchor) in enumerate([(330,2730,1750),(1270,2497,1860)]):
            inner('Capsule'+k+str(i),1210,end,y*s,DECK,907,137,anchor,'Drum' if i==0 else 'Flank'+k)
        # A transverse arch under the vehicle deck on either side of the gate.
        L=inner('Cross'+k,-2573,-1903,511*s,0,498,158,-2237)
        if L.mid:
            wallboard(L,(-2455,474*s,267),(92,92),'station',n=-s*Y,base=Bronze,height=12)
        # One return arch per wing divides the side corridor into rooms.
        L=g.piece('Divide'+k)
        with L.at((1390,2395*s,0)):
            S=Escarp(L,941,0,0,0,498,65,0,Tide,Tide)
            S.bay(173,0,245,101,1)
    # Implied weight of the masonry is visible through the true curved vaults.
    def coast(y):
        return np.interp(abs(y),[0,320,760,1530,2250],[2800,2800,2740,2510,2140])-32
    for k in ('L','R'):
        s=-1 if k=='L' else 1
        A=g.parts['ScoglioLanding'+k]
        for a,b in [(495,1158),(1158,1820)]:
            vault(A,-2599,-1899,s*.5*(a+b),.5*(b-a),494,121,ribs=1)
        A=g.parts['ScoglioLoggia'+k]
        vault(A,-1880,-338,s*2383,510,494,123,ribs=3)
        A=g.parts['ScoglioTerrace'+k]
        vault(A,-338,1441,s*2383,510,494,123,ribs=3)
        A=g.parts['ScoglioFlank'+k]
        for a,b in [(390,1100),(1100,1820)]:
            vault(A,922,coast,s*.5*(a+b),.5*(b-a),494,115,ribs=3)
        A=g.parts['ScoglioRoof'+k]
        for a,b in [(330,1270),(1270,2190)]:
            vault(A,1209,coast,s*.5*(a+b),.5*(b-a),902,84,ribs=2)
    vault(g.parts['ScoglioCauseway'],-2575,-1899,0,495,495,52,ribs=2)
    vault(g.parts['ScoglioDrum'],921,coast,0,390,494,115,ribs=3)
    vault(g.parts['ScoglioRoof'],1207,coast,0,330,902,76,ribs=2)
