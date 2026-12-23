"""The packed supply pallet and the stripped post-loot state."""
from rigging import *

def skid(L):
    # Recessed fork pockets and layered impact pads sit inside a low rim.
    if L.low:
        L.box((0,0,9),(160,140,18),Moss)
        L.box((0,0,20.5),(153,132,5),Pads)
        for t in (-1,1):
            L.rect((80.1*t,0,9),119,10,'reflect',X*t)
            for s in (-1,1):
                L.rect((80.3*t,s*28,9),31,7,Obsidian,X*t)
        return
    for j in [-1,0,1]:
        y=j*56
        L.box((0,y,2.1),(156,21,4.2),woodcut(j+3),.52)
        L.box((0,y,8.4),(155.9,17.4,8.54),woodcut(j+11),.57)
        for x in [-68,0,68]:
            L.box((x,y,1.3),(14.6,21.8,2.6),Gasket,.44)
    for j in range(10):
        x=(j-4.5)*15.9
        L.box((x,0,14.61),(15.1,137,4.61),woodcut(16+j),.39)
        for y in [-57,57]:L.fastener((x,y,16.91),Z,.76)
    # Plywood and honeycomb load spreader, scuffed steel threshold and guards.
    L.box((0,0,18.64),(155.4,131.8,3.54),Pads,.41)
    L.box((0,0,21.71),(154.3,129.4,2.58),Wood,.23)
    for t in [-1,1]:
        L.box((0,t*67.3,12.67),(160,4.63,13.61),Slate,.67)
        L.rect((0,t*69.71,12.46),63.4,9.42,'reflect',Y*t)
        L.box((t*77.1,0,14.91),(5.61,138,4.97),Steel,.46)
        for j in [-1,0,1]:
            y=j*55.83
            L.box((t*77.98,y,8.4),(3.8,22.64,14.56),Moss,.63)
            for b in (-1,1):L.fastener((79.91*t,y+6.9*b,8.3),t*X,1.31)
        for u in (-1,1):
            L.box((t*75.97,u*50,11.44),(6.64,5.9,18.71),Iron,.67)
            L.box((u*59.4,t*67.21,12.43),(16.91,5.1,14.41),Iron,.71)
            L.pin((58.9*u,69.53*t,12.71),1.81,.49,Alloy,Y*t,6)
            L.rect((80.07*t,28*u,15.17),28.3,3.86,'reflect',X*t)
        L.rect((t*80.01,0,9.43),11.14,6.51,'seal',X*t)
    for y in [-31,31]:
        for x in (-71,71):
            L.box((x,y,2.13),(14,34,2.49),Slate,.56)

def chest(L):
    # Stackable hard transport cases form the lower, visible course.
    L.box((0,0,41),(70.7,119,36),Panel,L.lod(2.42,0))
    L.box((0,0,54.3),(72.3,121.3,9.3),Moss,L.lod(1.37,0))
    L.box((0,0,49.34),(71.64,120.4,1.98),Jet)
    L.rect((35.57,0,37.74),38.1,20.4,'hatch',X)
    for t in (-1,1):
        L.rect((0,59.67*t,36.4),29.3,15.6,'placard',Y*t)
        if L.hi:
            L.box((35.34,t*27,46.14),(3.21,10.6,14.67),Iron,1.12)
            L.box((37.2,t*27,46.11),(2.21,7.23,11),Alloy,.77)
            L.box((38.54,t*27,46.43),(1.4,3.47,6.3),Bronze)
            L.box((37.4,t*26.8,40.87),(1.61,6.47,2.7),Jet)
            L.pin((38.63,t*27,47.73),.93,.84,Bolt,X,6)
            for y in [19.9,32.7,54.81]:
                L.box((35.51,t*y,34.87),(2.97,3.17,20.1),Moss,.71)
            L.box((35.41,t*46.1,36.7),(1.71,15.61,11.1),Jet,.77)
            L.pipe([(36.37,52*t,39),(38,52*t,37),(38.7,52*t,33.1),(38.7,40*t,33.1),(38,40*t,37),(36.37,40*t,39)],1.26,Steel,5)
            for x in (-1,1):
                L.box((x*26.8,t*59.5,35.81),(3.61,3.1,19.41),Moss)
                L.box((x*32,t*56.1,25.3),(8.2,8.2,4.34),Iron,.62)
    if L.hi:L.rod((-29,0,58),(29,0,58),1.3,Reef,5)

def buckle(L,p,rotation=0,w=8.21):
    with L.at(p,angles=(0,0,rotation)):
        if L.low:
            L.box((0,0,0),(2.79,w+1.6,12.1),Iron)
            return
        L.box((0,0,0),(1.84,w+2.47,14.3),Iron,.47)
        for y in (-w*.57,w*.57):
            L.box((1.31,y,.74),(2.89,1.41,12.57),Bronze,.39)
        L.rod((1.91,-w*.71,-4.44),(1.91,w*.71,-4.44),1.74,Steel,7)
        L.box((2.44,0,2.3),(1.13,w-.41,7.39),Alloy,.31,angles=(0,7,0))
        L.box((3.11,0,2.79),(.47,w-2.37,4.7),Jet)
        L.pin((3.31,0,3.3),1.08,.43,Bolt,X,6)
        L.box((2.47,0,6.37),(2.23,w+.4,1.64),Steel,.23)

def wrap(L):
    # Analytic square sections with rounded corners, loaded straps and a
    # scalloped overhang. Neighboring panels share every edge point.
    halfx=72.7;halfy=61.1
    def shell(x,y,t):
        x,y,t=np.broadcast_arrays(x,y,t)
        k=1./np.maximum(1.,np.abs(x)**13+np.abs(y)**13)**(1/13)
        a=np.arctan2(y,x)
        w=np.maximum(np.abs(x),np.abs(y))
        height=117.4-62.8*t
        skirt=t**7
        wave=np.cos(a*11+t*4)+.47*np.sin(a*19-3*t)
        corner=np.abs(x*y)
        d=(.37*np.sin(23*a+7*t)+.31*np.sin(37*a-9.7*t))*(1+corner)
        d*=np.maximum(0,np.sin(pi*t))**.81
        d+=skirt*(2.43+(.79+.67*corner)*np.cos(21*a))
        d-=2.14*(1-t)**9
        tension=np.exp(-((np.abs(x)*halfx-53.)/5.11)**2)+np.exp(-((np.abs(y)*halfy-43.)/4.7)**2)
        d-=.59*tension
        qx=x*k*(halfx+d);qy=y*k*(halfy+d)
        qz=height+skirt*(2.68*wave+1.91*corner)+w**8*(.39*wave-.18*tension)
        qz+=4.71*(1-w**2)*(.91+.14*np.cos(7*x+1.1*y))
        return coords(qx,qy,qz)
    N=L.lod(21,6)
    u,t=grid(seq(N),seq(L.lod(11,3)))
    faces=[]
    for i in range(4):
        a,b=((1,1-2*u),(2*u-1,1),(-1,2*u-1),(1-2*u,-1))[i]
        normal=[X,Y,-X,-Y][i]
        p=shell(a,b,t)
        faces.append(p)
        L.sheet(p,Tarp,normal,uv=vv(u,t))
        if L.hi:
            edge=p[-1]
            L.sheet([edge,edge-normal*5+Z*2.7],fade(Tarp,.69),-Z,back=Tarp)
            L.sheet([edge+normal*.97+Z*2.92,edge+normal*.97],Lashing,normal,back=Lashing)
    a,b=grid(np.linspace(-1,1,N),np.linspace(-1,1,N))
    p=shell(a,b,0)
    L.sheet(p,Tarp,Z,uv=vv(.5+.5*a,.5+.5*b))
    # A hi-vis rain strip crosses the top and drops over both short ends.
    for sign in (-1,1):
        t0=seq(L.lod(11,4))
        s,u=grid(t0,np.linspace(-.50,.50,L.lod(11,4)))
        q=shell(s*sign,u,0)
        q[:,:,2]+=.51
        L.sheet(q,Signal,Z,uv=vv(.5+u,.5+.5*s*sign))
        # Use the same triangle boundaries as the cloth behind each patch.
        # Re-evaluating the surface on a different grid would make thin
        # stamped markings clip into the fabric between sample points.
        label='stencil' if sign>0 else 'manifest'
        if L.hi:
            q0=faces[0 if sign>0 else 2][:9,5:16].copy()+sign*X*.57
            q0[0,:,2]+=.51
            L.sheet(q0,Signal,sign*X)
            L.sheet([q0[0],q[:,-1][::-1 if sign>0 else 1]],Signal,Z+X*sign)
            stamp=q0[1:8,2:9]+sign*X*.29
            base=faces[1 if sign>0 else 3]
            q1=(base[2:8,6:-6] if sign>0 else base[1:8,7:-7])+sign*Y*.35
        else:
            x,t=grid(np.linspace(-.50,.50,4),seq(3))
            q0=shell(sign,x,t*.81)+sign*X*1.41+(1-t[:,:,None])**7*.51*Z
            L.sheet(q0,Signal,sign*X,uv=vv(.5+x,t))
            L.sheet([q0[0],q[:,-1]],Signal,Z+X*sign)
            u0,v0=grid(seq(3),seq(3))
            yy=(.5-u0)*sign*38./halfy
            stamp=shell(sign,yy,.10+v0*.60)+sign*X*2.64
            xx=(u0-.5)*sign*(54.21 if sign>0 else 41.7)/halfx
            tt=(.191+.466*v0) if sign>0 else (.147+.577*v0)
            q1=shell(xx,sign,tt)+sign*Y*1.46
        L.sheet(stamp,'stripe',X*sign)
        L.sheet(q1,label,sign*Y)
        if L.hi:
            for a0 in (0,-1):
                for b0 in (0,-1):
                    L.fastener(stamp[a0,b0]+X*.06*sign,X*sign,.88)
    # Main load straps run around the wooden platform. Steel buckles sit
    # above the fork pockets and the four bridle ends meet brass D-rings.
    for s in (-1,1):
        path=v([[-77,0,15],[-76.4,0,26],[-76.4,0,53],[-74.6,0,70],[-74,0,112],
                [-70.1,0,118.6],[-57,0,119.26],[0,0,120.14],[57,0,119.26],
                [70.1,0,118.6],[74,0,112],[74.6,0,70],[76.4,0,53],[76.4,0,26],[77,0,15]])+Y*43*s
        L.tape(path,7.21,Tie,Y,Z,back=True,rim=L.hi)
        other=v([[0,-66,12],[0,-64,28],[0,-65.1,54],[0,-63,78],[0,-63.4,110],
                 [0,-57.3,118],[0,-42,120.76],[0,0,120.85],[0,42,120.76],
                 [0,57.3,118],[0,63.4,110],[0,63,78],[0,65.1,54],[0,64,28],[0,66,12]])+53*s*X
        L.tape(other,7.74,Web,X,Z,back=True,rim=L.hi)
        buckle(L,(76.3*s,43,76),0 if s==1 else 180)
        buckle(L,(76.3*s,-43,74),0 if s==1 else 180)
        buckle(L,(53*s,64.7,79),90)
        buckle(L,(53*s,-64.7,79),-90)
        for t0 in [-1,1]:
            q=v([64*t0,53*s,121])
            if L.hi:
                L.box(q-Z*3,(12.4,10.6,3.9),Bronze,.73)
                L.ring(q+Z*.73,5.7,3.43,1.29,axis=Y,along=X,m=Alloy,count=11)
                L.rod(q-4*X-Z*1.29,q+4*X-Z*1.29,1.7,Iron,7)
                L.tape([q-Z*.14,q+Y*5.7*s-Z*2,q+Y*9.31*s-Z*11.3],5.81,Lashing,X,Y*s,back=True)
        if L.hi:
            for t0 in [-1,1]:
                path=v([[74.71*t0,43*s,105],[74.41*t0,53.8*s,91],[70.7*t0,61.5*s,78],
                        [63*t0,65.81*s,64],[53*t0,67.1*s,51],[42*t0,65.3*s,39],[29*t0,66.67*s,18]])
                belt=v([[0,s,0],[-.31*t0,.91*s,0],[-.81*t0,.53*s,0],[-t0,.07*s,0],[-t0,0,0],[-t0,0,0],[-t0,0,0]])
                L.tape(path,4.71,Lashing,cross=belt,aim=t0*X+s*Y,back=True)
    # Side restraints pass just behind the buckles. The paper seals lie
    # above all webbing and are cut open in the emptied state.
    if L.hi:
        path=v([[76,-46,60],[75.33,-59,60],[66,-64.46,59],[-66,-64.46,59],[-75.33,-59,61],
                [-76,-46,60],[-76,46,60],[-75.33,59,61],[-66,64.46,58],[66,64.46,58],[75.33,59,59],[76,46,60],[76,-46,60]])
        L.tape(path,5.41,Tie,cross=Z,back=True)
        for y in (-65.95,65.95):
            L.rect((0,y,60.1),18.3,7.62,'seal',Y*np.sign(y))


def cargo(low):
    L=Relief('Cargo',low)
    skid(L)
    for s in (-1,1):
        with L.at((35.8*s,0,0),angles=(0,0,180 if s<0 else 0)):chest(L)
    L.box((0,0,63),(138.1,115.9,14),Jet)
    wrap(L)
    return L

def opened(low):
    L=Relief('Open',low)
    skid(L)
    L.box((0,0,22.97),(133,104,1.17),fade(Pads,.83))
    for j in [-1,1]:
        # Fallen ends of the severed tie down, buckle and torn tags.
        path=v([(82,40,1.2),(91,34,3),(95,43,11),(87,45,24),(76,43,25),(54,41,23.91),(18,34,24.21),(5,30,27),(-14,35,25)])
        path[:,:2]*=j
        L.tape(path,7.49,Tie,Y,Z,back=True,rim=True)
        if L.hi:
            L.box((76*j,43*j,25.8),(11.3,8.76,3.61),Iron,.57)
            L.box((76*j,43*j,27.7),(7.7,6.21,1.57),Bronze,.41)
            L.tape([(58*j,-67*j,14),(52*j,-79*j,11),(41*j,-87*j,2.1),(19*j,-89*j,1.6),(10*j,-82*j,2.33)],
                   7.7,Web,X,Z,back=True)
    if L.hi:
        with L.at((23,-6,23.81),angles=(0,0,18)):
            L.rect(O,27.71,21,'manifest',Z,X)
            L.rect((3,8,.27),17,8.61,'ticket',Z,X)
        L.tape([(-55,52,24.31),(-38,22,25.23),(-23,-21,25.3),(-17,-28,28)],5.1,Lashing,X,Z,back=True)
        L.box((-47,1,25.1),(9.71,14.3,1.81),Slate,.33,angles=(0,0,-12))
        L.rect((-47,1,26.2),11.1,6.42,'seal',Z,X)
    return L
