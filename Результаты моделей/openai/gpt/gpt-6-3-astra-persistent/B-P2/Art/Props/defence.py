"""Field fortifications, checkpoint signs, woven wire cells and roadblocks."""
from workshop import *

def bastion(L):
    L.radius=24;L.strength=.32
    # Slightly bowed, fabric-lined cell. The perimeter is deliberately
    # shared at corners to permit consecutive sections with no open seams.
    nu,nv=L.pick(9,5,3),L.pick(10,5,3)
    for i,n in enumerate([X,Y,-X,-Y]):
        h,_=basis(n)
        def panel(u,vv):
            t=2*u-1
            q=2*vv-1
            b=(1-t**2)*(1-q**2)
            width=51.26+b*(2.15+.72*np.sin(7.43*t+q*3.1+i)+.29*np.cos(20*vv+t*7))
            z=vv*137+(1-t**2)*vv**4*(1.12*np.sin(6*u+i)-1.04)
            return width[...,None]*n+t[...,None]*h*51.26+z[...,None]*Z
        u,w=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv))
        P=panel(u,w)
        uv=np.stack([u,1-w],axis=-1)
        L.grid(P,orig('cage',rough=.79),uv=uv,flip=True,shade=.86+.14*soft(w*3))
        if L.mid:
            L.pipe(P[0]+n*.41,.59,Pewter,5,caps=False)
            L.pipe(P[-1]+n*.31,.53,Galv,5,caps=False)
            corner=n*51.26+h*51.26
            L.rod(corner,corner+Z*137,.69,Steel,5)
            if L.hi:
                # Helical wire ties at each corner.
                a=np.linspace(0,2*pi*15,76)
                q=corner+np.cos(a[:,None])*n*1.36+np.sin(a[:,None])*h*1.36+np.linspace(.48,137.51,len(a))[:,None]*Z
                L.pipe(q,.263,Galv,sides=3,caps=False)
                # Finer wires live in the atlas. Large perimeter wire hoops
                # get actual relief, so silhouettes catch light at glancing angles.
                for u0 in (2/11,5/11,8/11):
                    q=panel(np.full(6,u0),np.linspace(0,1,6))
                    L.pipe(q+n*.39,.27,Galv,sides=3,caps=False)
                L.pipe(panel(np.linspace(0,1,7),np.full(7,7/14))+n*.34,.29,Steel,sides=3,caps=False)
                for k in (0,1):
                    pos=n*51.6+h*(31-62*k)+Z*(128.5-2*k)
                    L.rect(pos,6.6,4.7,'tag',n)
    # Broken compacted top, small irregular stones and lifted fabric edges.
    a,b=np.meshgrid(np.linspace(-51.27,51.27,nu),np.linspace(-51.27,51.27,nu))
    rise=(1-(a/52)**2)*(1-(b/52)**2)
    fill=135.33+rise*(.42+.92*np.cos(.17*a)+1.08*np.sin(.29*b+.13*a))
    L.grid(np.stack([a,b,fill],axis=-1),'soil',shade=.79+.23*rise)
    L.rect((0,0,.03),102.5,102.5,'soil',-Z)
    if L.hi:
        for i in range(10):
            x=L.r.uniform(-44,44);y=L.r.uniform(-43,43);s=L.r.uniform(.91,2.38)
            L.oval((x,y,135.41+s*.48),(s*1.46,s*.96,s*.61),paint(L.r.choice(['7c6d57','635540','88806d'])),
                    n=5,k=3,shape=.83,R=rot(16,26,L.r.randrange(180)))

def sandbag(L,x,y,z,length,width,height,angle,seed,top):
    r=random.Random(seed)
    color=r.choice(['ded6bd','fff7ea','e7dec9','e9e9d8','d6d5bd','f2ebd8'])
    burlap=paint(color,.91,0,.86,tex='burlap')
    n=L.pick(7,5,4)
    t=v([-1,-.79,-.23,.33,.79,1] if L.hi else [-1,-.7,.67,1] if L.mid else [-1,0,1])[:,None]
    aa=np.linspace(-pi/2,1.5*pi,n+1)[None,:]
    edge=.22+.78*soft((1.1-np.abs(t))*3.35)
    u=curve(np.cos(aa),.68)
    d=-curve(np.sin(aa),.58)
    y0=t*length*.5
    k=r.uniform(0,tau)
    p1=width*.5*u*(.88+.12*edge) +.44*np.sin(4*aa+t*7+k)+.41*np.cos(3*t+k)
    p2=y0+np.sign(t)*np.abs(t)**3*(1.26*np.cos(aa*2+k)+.86*np.sin(3*aa+2*k))
    p3=d*height*.51*(.29+.71*edge)+.69*np.sin(t*3.1+k*.82)+.61*np.cos(3*aa+9*t+k)
    p3+=.66*soft(np.abs(t)*4-2)*np.cos(aa*4+k)
    P=np.stack([p1,p2,p3],axis=-1)
    uv=np.stack([.5+np.broadcast_to(t,P.shape[:2])*.5,np.broadcast_to((aa+.5*pi)/(2*pi),P.shape[:2])],axis=-1)
    with L.at((x,y,z),angles=(r.uniform(-1.6,1.6),r.uniform(-2.2,2.2),angle)):
        shade=(.73+.27*soft(.54+p3/height*1.15))*(.91+.09*edge)
        L.grid(P,burlap,wrap=True,uv=uv,shade=shade)
        L.disk(P[0],-Y,burlap,.8)
        L.disk(P[-1],Y,burlap,.8)
        if top and L.hi:
            for j in (0,-1):
                q=P[j][[2,1,0,-2,-3],:]
                L.pipe(q,.27,cloth('928367'),sides=3,caps=False)
            L.pipe(P[:,2],.239,cloth('8f826b'),sides=3,caps=False)

def bags(L):
    L.radius=18;L.strength=.39
    if L.far:
        # Keep the uneven upper silhouette at distance.
        L.loft([(0,33,117),(10,36,120),(65,32,118),(78,29,115)],'burlap',n=10,shape=.28)
        for j in range(4):
            L.oval((0,-90+j*60,78.4),(32,30.9,12.6),'burlap',n=6,k=3,shape=.61)
        return
    for row in range(5):
        for lane in (-1,1):
            lengths=[60]*4 if (row+lane//2)%2==0 else [30,60,60,60,30]
            cursor=-120
            for j,length in enumerate(lengths):
                x=lane*(18.74-.41*row)+L.r.uniform(-1.09,1.06)
                y=cursor+length*.5+L.r.uniform(-.42,.42)
                z=9.14+row*16.81+L.r.uniform(-.72,.72)
                if row==4:z+=L.r.uniform(-.8,1.29)
                sandbag(L,x,y,z,length+4.7,39.46,20.72,L.r.uniform(-3.2,3.2),row*176+lane*19+j+32,row==4)
                cursor+=length

def barrier(L):
    L.radius=16
    # Cast traffic barrier. Ends expose the complete section, with a steep
    # upper face and slanted shoulder. Worn warning bands use a separate UV.
    profile=v([(-33,0),(33,0),(33,12),(30.61,17),(14.6,39),(10.58,91),
               (8.2,95),(-8.2,95),(-10.58,91),(-14.6,39),(-30.61,17),(-33,12)])
    if L.far:profile=v([(-33,0),(33,0),(33,14),(14.6,39),(9,95),(-9,95),(-14.6,39),(-33,14)])
    a=np.c_[profile[:,0],np.full(len(profile),-125),profile[:,1]]
    b=a+Y*250
    for i in range(len(profile)):
        j=(i+1)%len(profile)
        k=profile[j]-profile[i];n=unit([k[1],0,-k[0]])
        p=[a[i],b[i],b[j],a[j]]
        y0,y1=profile[i,1],profile[j,1]
        if abs(y0-y1)>39:
            m=orig('jerseyFace',.89,.02,.72)
            uv=[(0,1),(1,1),(1,0),(0,0)] if y1>y0 else [(1,0),(0,0),(0,1),(1,1)]
        else:
            m=fade(Concrete,.82 if i==0 else 1)
            offset=min(.93,min(y0,y1)/102)
            uv=[(.02,offset),(.98,offset),(.98,min(1,offset+.2)),(.02,min(1,offset+.2))]
        L.face(p,m,n,uv)
    for s,path in [(-1,a),(1,b)]:
        # Each horizontal segment closes as a true trapezoid.
        q=path[path[:,0]>0]
        for j in range(len(q)-1):
            strip=[q[j],q[j+1],q[j+1]*v([-1,1,1]),q[j]*v([-1,1,1])]
            uv=[(.5+p[0]/67,1-p[2]/95) for p in strip]
            L.face(strip,Concrete,Y*s,uv)
        if L.mid:
            L.rect((0,s*125.11,65),10.46,27.82,'reflect',Y*s)
            L.pipe([(0,s*79-6,94.1),(0,s*79-6,97.54),(0,s*79-3,100.16),
                    (0,s*79+3,100.16),(0,s*79+6,97.54),(0,s*79+6,94.1)],1.03,Iron,sides=6 if L.hi else 4)
            for y in (-83,85):
                L.disc((s*12.23,y,71.19),2.28,Obsidian,unit((s,0,.079)),sides=8)
        if L.hi:
            for j in range(11):
                y=L.r.uniform(-116,116)
                z=L.r.choice([L.r.uniform(2,11),L.r.uniform(41,88)])
                x=33 if z<12 else 14.6-(z-39)*4.02/52
                n=unit((s,0,.079 if z>12 else 0))
                r=L.r.uniform(.68,2.35)
                L.disc((s*(x+.11),y,z),r,fade(Concrete,.73),n,6,ry=r*.71)
                L.disc((s*(x+.151),y,z),r*.57,fade(Concrete,.36),n,6,ry=r*.43)
            for j in range(3):
                y=14+s*41+j*7.89
                z=87.33-j*1.89+L.r.uniform(-2.3,1.09)
                x=14.6-(z-39)*4.02/52
                n=unit((s,0,.078))
                L.disc((s*(x+.07),y,z),3.49,Concrete,n,8,ry=2.24)
                L.disc((s*(x+.11),y,z),1.71,fade(Concrete,.37),n,7,ry=1.22)
                L.disc((s*(x+.13),y,z),.75,Obsidian,n,6)

def wire(L):
    L.radius=6.9;L.strength=.24
    for i,y in enumerate((-139,0,139)):
        x=6 if i==0 else -8 if i==1 else 3.2
        a=v((0,y,-.92));b=v((x,y+(i-1)*6.11,96.15+4*sin(2*i)))
        L.beam(a,b,4.27,4.41,Primer)
        L.beam(b,b+v((7.31,0,9.21)),4.27,4.41,Iron)
        if L.hi:
            for z in range(15,86,17):
                p=blend(a,b,z/102)
                L.pin(p+X*1.9,.61,1.23,Bolt)
            L.box((0,y,1.61),(12.47,11.67,3.27),Iron)
    # Unspooled coil, compressed by impact at one end.
    segments=L.pick(208,122,60)
    t=np.linspace(0,1,segments)
    a=t*2*pi*13
    radius=36.81+1.94*np.sin(t*26.7)
    sag=np.exp(-((t-.72)/.11)**2)
    y=(t-.5)*291.04+4.37*np.sin(t*29.12)
    z=43.77+np.sin(a)*radius*(1-.38*sag)-10.8*sag+2.03*np.cos(26.47*t)
    q=np.stack([np.cos(a)*radius+3.1*np.sin(t*24),y,z],axis=-1)
    L.pipe(q,L.pick(.46,.61,.89),Steel,sides=3,caps=False)
    if L.mid:
        for z in (35,78):
            q0=[[3.2,-149,z],[1.81,-57,z-6.82],[-6.72,-1,z],[1.54,87,z-13.11],[4.42,150,z-2.27]]
            L.pipe(q0,.53,Pewter,sides=4,caps=False)
        if L.hi:
            for j in range(2,len(q)-2,2):
                ori=q[j]
                u=unit(q[j+1]-q[j-1])
                n=unit(np.cross(u,Y));b=unit(np.cross(u,n))
                for s in (-1,1):
                    p=[ori-u*1.54,ori+u*1.61,ori+u*(1.7*s)+n*(3.46*s)]
                    L.face(p,Galv,b)
                    L.face(p,Steel,-b)
            loose=[(-6.19,-1,96),(-14,28,92),(-19,67,61),(-21,74,41),(-26,91,36)]
            L.pipe(loose,.74,Steel,sides=4)
            # Torn warning pennant.
            flag=[[5.1,-74,75],[4.9,-51,72],[5.3,-53,51.1],[5.71,-61,54],[5.22,-74,49.19]]
            L.face(flag,'hazard',X,[(0,0),(1,0),(.93,.89),(.6,.81),(0,1)])
            L.face(flag,Saffron,-X)

def gate(L):
    L.radius=10;L.strength=.26
    for s in (-1,1):
        p=v((-4.33,30*s,91.49))
        L.box(p,(6.4,6.41,183.17),Steel,L.pick(.58,0,0))
        if L.mid:
            L.box((-4.33,30*s,3.27),(13.81,14.61,6.64),Iron)
            if L.hi:
                for z in range(21,77,11):
                    L.disc((-1.02,30*s,z),.89,Obsidian,X,7)
                for z in (94,177):
                    L.box((-8.27,30*s,z),(3.4,11.91,4.91),Galv,.42)
                    for y in (-4.2,4.2):L.pin((-9.92,30*s+y,z),.88,.96,Iron,-X)
    L.box((.49,0,131.21),(3.81,95,125.58),Pewter,L.pick(.96,.61,0))
    L.rect((2.44,0,131.23),93.8,124.29,'gate')
    if L.mid:
        for z in (94,177):L.box((-3.44,0,z),(4.62,88.39,5.91),Galv)
        L.rect((-1.51,-3.18,89.07),16,7.7,'serial',-X)

def cross(L):
    L.radius=23
    for i,(a,b) in enumerate([((0,-70,6.29),(0,70,152.61)),((0,70,6.29),(0,-70,152.61)),((-77.5,0,79.48),(77.5,0,79.48))]):
        a=v(a);b=v(b)
        along=unit(b-a)
        if i<2:side=X
        else:side=unit((0,1,.39))
        up=np.cross(along,side)
        if L.far:L.beam(a,b,15,16,Primer,normal=up);continue
        L.beam(a,b,2.19,16.3,Iron,normal=up)
        for sign in (-1,1):
            q=up*sign*7.66
            L.beam(a+q,b+q,16.91,2.14,Primer,L.lod(.39,0),normal=up)
            if L.hi:
                for f in (.036,.96):
                    pos=blend(a,b,f)+q+up*sign*1.16
                    L.disc(pos,1.51,Obsidian,up*sign,sides=6)
    if L.mid:
        for sign in (-1,1):
            L.box((sign*11.09,0,79.17),(3.64,42.57,42.57),Iron,L.lod(.88,0),angles=(41,0,0))
            if L.hi:
                for i in range(8):
                    a=i*pi/4
                    pos=(sign*12.51,17.69*cos(a),79.17+17.69*sin(a))
                    L.pin(pos,2.74,2.27,Pewter,sign*X,6)
                    L.pin(pos,1.22,3.15,Steel,sign*X,6)

def rebar(L):
    """Broken concrete median with twisted reinforcement and a warning board."""
    L.radius=14;L.strength=.48
    r=random.Random(316)
    for k in [-1,1]:
        # Two uneven masses of concrete with a gap at the fracture.
        with L.at((k*1.41,k*64.67,0),angles=(0,0,k*2.1)):
            L.loft([(0,38.69,62.24),(12.71,38.94,62.63),(22.91,31.61,61.64),
                    (35.61,28.27,60.89)],Concrete.crop(0,.27,.99,.16),L.pick(20,12,8),shape=.29)
            if L.hi:
                # Faceted tops and missing corners expose a darker aggregate.
                a=np.linspace(-pi,pi,21)
                u=curve(np.cos(a),.31)
                w=curve(np.sin(a),.31)
                p0=np.c_[28.17*u,60.71*w,np.full_like(a,35.27)]
                z=45.76+4.41*np.sin(7.21*a)+3.71*np.cos(5*a)+2.71*k*w
                p1=np.c_[(26.64+2.81*np.sin(3*a))*u,(58.11+1.91*np.cos(4*a))*w,z]
                p1[-1]=p1[0]
                L.grid([p0,p1],fade(Concrete.crop(0,.32,.99,.11),.87),wrap=True)
                L.disk(p1,Z,fade(Concrete,.79))
            else:L.box((0,0,38.72),(50.84,117.11,9.37),Concrete)
    # The exposed cage leans and bends at the sheared ends.
    for j in range(13):
        y=-116.21+19.36*j
        h=r.uniform(103.71,127.71)
        if j in (3,10):h=131.61
        x=10.63+5.73*sin(2.4*j)
        end=v((x+r.uniform(-11.1,17.41),y+r.uniform(-7.74,7.44),h))
        p0=v((x*.61,y,31.41))
        p1=v((x,y,73.81))
        p2=v((11.73,y+r.uniform(-.91,.73),101.26))
        L.pipe([p0,p1,p2,end],1.61,fade(Primer,r.uniform(.79,1.12)),L.pick(7,4,3))
        if L.hi:
            for u in [.31,.71]:
                a=blend(p0,p1,u)
                L.rod(a,a+Z*1.41,1.97,Iron,6,caps=False)
            L.rod(end,end+unit(end-p2)*.79,1.69,Pewter,6)
            if j%2==0:
                L.pipe([(-9.51,y,34.67),(-13.31,y+4.14,76.11),(-24.31,y+9.34,88.43),
                        (-29.17,y+14.57,87.36)],1.26,Primer,5)
        if L.mid and j%2:
            L.rod((-7.93,y,38.61),(10.61,y+3.33,91.74),1.25,Iron,5)
    for k,z in enumerate([58.44,81.79,98.61]):
        L.pipe([(14.72,-125.44,z-6.73),(13.19,-47.47,z),(14.31,46.21,z-1.11),(14.73,123.22,z-4.1)],
              1.64,Iron if k else Rust,L.pick(7,4,3))
    L.box((17.41,-3.81,91.14),(3.79,142.13,29.61),Steel,L.pick(.53,0,0),angles=(-1.5,0,0))
    with L.at((19.41,-3.81,91.14),angles=(-1.5,0,0)):
        L.rect(O,140.27,27.54,'chevron')
        if L.hi:
            for sign in (-1,1):
                for z in (-8.41,8.41):L.pin((0,sign*62.81,z),1.4,.74,Bolt,X,6)
    if L.hi:
        for j in range(9):
            L.oval((r.uniform(-32.71,32.14),r.uniform(-126.43,125.74),r.uniform(1.43,3.56)),
                   (r.uniform(3.41,6.83),r.uniform(3.41,7.31),r.uniform(2.41,4.11)),Concrete,n=6,k=3)

MODELS=dict(Bastion=bastion,Bags=bags,Barrier=barrier,Wire=wire,Gate=gate,Cross=cross,Rebar=rebar)
if __name__=='__main__':run(MODELS)
