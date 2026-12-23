"""Outdoor café and working waterfront details."""
from workshop import *

def awning(L):
    L.strength=.32;L.radius=9
    shell=paint('d6d1bc',.48,.37)
    fabric=orig('awning',.87,.02,.72)
    # Continuous fabric with stripes that follow the sloping cover and
    # scalloped valance. A sewn shop name crosses the vertical stripes.
    k=L.pick(57,33,17)
    y=np.linspace(160,-160,k)
    t=np.linspace(0,1,L.pick(4,3,2))
    down,q=np.meshgrid(t,y,indexing='ij')
    u=.5-q/320
    x=-66.5+136.7*down
    z=72.29-36.1*down-3.86*np.sin(pi*down)
    z+=np.sin(q*.182)*(.73+.58*down)+.43*np.sin(.39*q)
    z-=1.46*np.cos(pi*q/307)
    P=np.stack((x,q,z),-1)
    uv=np.stack((u,down*.17),-1)
    L.grid(P,fabric,uv=uv)
    L.grid(P-.27*Z,fade(fabric,.81),uv=uv,flip=True)
    f,q=np.meshgrid([0,.81,1],y,indexing='ij')
    u=.5-q/320
    xx=70.23+.81*f*np.cos(q*.33+.14)+.27*np.sin(q*.12)
    z0=P[-1,:,2]
    h=z0*(1-f)+f*(1.09+2.13*np.cos(.314159*q)+1.88+.34*np.sin(.46*q))
    P1=np.stack([xx,q,h],-1)
    uv=np.stack((u,.17*f),-1)
    L.grid(P1,fabric,uv=uv)
    L.grid(P1-.25*X,fade(fabric,.77),uv=uv,flip=True)
    L.rect((71.36,0,18.42),85.42,24.26,fabric.crop(.279,.219,.443,.585))
    if L.hi:
        L.pipe(P1[-1],.38,fade(Khaki,.98),4,caps=False)
        L.pipe(P1[0],.64,Khaki,4,caps=False)
    L.box((-69.89,0,65.72),(8.21,319.72,12.41),shell,L.pick(.92,0,0))
    L.box((66.72,0,30.42),(5.34,319.81,5.23),shell,L.pick(.61,0,0))
    if L.far:return
    L.rod((-63.57,-160,63.41),(-63.57,160,63.41),4.09,Steel,L.pick(10,6,4))
    for sign in (-1,1):
        y=sign*141.42
        L.box((-71.71,y,54.32),(4.51,12.01,31.43),Galv,L.pick(.31,0,0))
        L.beam((-65.71,y,58.67),(7.41,y*.78,39.12),4.81,5.39,shell,L.pick(.53,0,0))
        L.beam((7.41,y*.78,39.12),(67.12,y,31.19),4.33,4.92,Steel,L.pick(.44,0,0))
        L.pin((7.41,y*.78,35.27),4.21,7.23,Iron,Z,7)
        L.beam((-64.23,y,50.7),(-6.19,y*.815,42.84),2.71,2.65,Galv)
        L.box((65.71,y,29.24),(6.36,8.43,6.21),Iron)
        if L.hi:
            L.pin((7.41,y*.78,34.94),1.36,.63,Bolt,-Z,7)
            L.rod((-67.71,y,52.31),(-65.51,y,65.34),2.69,Pewter,7)
            L.pin((-71.11,y,42.74),1.13,2.11,Steel,X,7)
    if L.hi:
        L.pipe([(-62,-155.44,65.07),(-60,-155.44,35.71),(-55.44,-151.4,29.52),(-55.44,-151.4,14.31)],.91,Galv,6)
        L.rod((-55.44,-151.4,25.24),(-55.44,-151.4,14.31),1.7,Gasket,6)

def terraceChair(L,tint):
    hardware=paint('46555b',.58,.29)
    for s in (-1,1):
        y=18.45*s
        # Bent steel frame with a folding scissor pivot.
        L.pipe([(-22.16,y,.67),(-13.11,y,22.31),(13.17,y,43.56)],1.46,hardware,L.pick(6,4,3))
        L.pipe([(22.16,y,.67),(11.11,y,22.31),(-14.63,y,43.56),(-23.21,y,86.79)],1.47,hardware,L.pick(6,4,3))
        if L.hi:
            L.pin((0,18.98*s,31.39),1.26,1.31,Galv,Y*s,7)
            for x in (-22.16,22.16):L.pin((x,y,.04),1.79,2.3,Gasket,Z,6)
    if L.far:
        L.box((0,0,44.78),(36.11,41.61,2.08),tint)
        L.box((-20.18,0,76.62),(2.07,42.71,19.37),tint,angles=(0,-11,0))
        return
    for j in range(5):
        x=-14.29+j*7.29
        L.box((x,0,44.92+.0011*x*x),(6.63,41.69,1.66),tint,0,jitter=.06)
    for j in range(3):
        L.box((-18.26-1.42*j,0,69.93+7.13*j),(1.72,41.61,6.52),tint,0,angles=(0,-11,0),jitter=.07)
        if L.hi:
            for s in (-1,1):L.disc((-17.34-1.42*j,18.47*s,69.93+7.13*j),.49,Bolt,unit(X+Z*.19),5)
    L.rod((-17.16,-18.54,12.86),(-17.16,18.54,12.86),1.14,hardware,5,caps=False)
    L.rod((17.16,-18.54,11.86),(17.16,18.54,11.86),1.14,hardware,5,caps=False)

def cup(L,p,m):
    with L.at(p):
        L.lathe(O,[(0,2.92),(1,3.54),(7.67,4.06),(8.14,4.07),(8.15,3.62),(6.88,3.42)],m,
                L.pick(10,7,5))
        L.disc((0,0,6.99),3.49,paint('503220',.23,.04),Z,10)
        L.pipe([(0,3.61,6.69),(0,6.81,6.47),(0,6.71,3.57),(0,3.2,2.19)],.63,m,5,caps=False)
def cafe(L):
    L.radius=12;L.strength=.4
    metal=paint('395054',.51,.39)
    top=paint('c8c0a3',.53,.1,.76,tex='concrete')
    for s,tint in [(-1,paint('884936',.66,.25)),(1,paint('496760',.64,.26))]:
        with L.at((s*26.61,s*49.31,.13),angles=(0,0,-s*90+4*s-24)):
            terraceChair(L,tint)
    L.lathe(O,[(0,19.87),(1.56,20.13),(4.3,17.41),(8.33,6.84),(9.73,3.56),(69.07,3.56),(71.43,12.11)],metal,
            n=L.pick(15,9,6))
    L.lathe(O,[(71.06,31.01),(72.59,32.46),(75.31,32.46),(75.96,31.74)],metal,L.pick(24,16,8))
    L.disc((0,0,76.11),31.66,top,Z,L.pick(24,16,8))
    if L.mid:
        with L.at((-9.31,-5.61,76.2),angles=(0,0,24)):
            L.box((0,0,.33),(17.61,22.89,.63),paint('29575b'))
            L.rect((0,0,.72),16.01,4.16,orig('awning').crop(.277,.216,.446,.575),Z,X)
    if L.hi:
        L.lathe((9.11,12.36,76.09),[(0,6.91),(.58,7.66),(1.16,7.61),(1.17,4.41)],Cream,13)
        cup(L,(9.11,12.36,77.24),Ivory)
        L.lathe((-5.33,17.12,76.07),[(0,2.43),(1.31,2.87),(8.96,2.83),(11.13,1.42),(14.59,1.41)],fade(Wet,.79),9)
        L.pin((-5.33,17.12,90.13),1.49,.91,Steel,Z,8)

def bollard(L):
    L.radius=8;L.strength=.3
    coat=paint('324344',.58,.44)
    n=L.pick(16,10,7)
    profile=[(0,11.79),(3.62,11.79),(4.99,10.06),(6.37,8.41),(12.81,8.16),(17.31,6.87),(67.04,6.87),
             (68.77,7.36),(70.63,7.36),(72.24,6.94),(78.14,7.14),(80.54,8.36),(82.07,8.36),(83.72,7.61),
             (88.71,7.39),(91.24,6.71),(94.21,4.67),(95.44,1.39)]
    if not L.hi:profile=[(0,11.51),(4.61,11.48),(8.61,8.03),(17.67,6.81),(79.11,6.89),(83.11,8.34),(91.05,7.14),(95.03,3.11)]
    if L.far:profile=[(0,11.86),(8.21,8.04),(79.92,7.08),(95,7.61)]
    L.lathe(O,profile,coat,n)
    L.lathe(O,[(71.37,7.29),(77.16,7.42)],fade(Cream,.85),n,caps=False)
    if L.hi:
        for i in range(4):L.pin(az(pi/2*i)*9.67+3.46*Z,1.06,1.42,Galv,Z,6)
        L.pin((0,0,20.42),7.11,.94,Iron,Z,n)

def lamp(L):
    L.radius=10;L.strength=.36
    steel=paint('626d6e',.51,.48)
    hood=paint('717779',.5,.51)
    L.box((0,0,1.66),(30.64,31.92,3.31),Iron,L.pick(.71,0,0))
    L.lathe(O,[(2.91,13.43),(8.67,13.21),(18.93,11.04),(94.14,10.28),(109.32,7.12),(444.32,5.15)],steel,L.pick(14,9,6))
    L.pipe([(0,0,435.47),(0,0,458.16),(1.31,0,471.52),(8.46,0,487.79),(17.24,0,498.49),
            (30.51,0,505.88),(49.74,0,509.91)],5.04,steel,L.pick(11,7,4),caps=False)
    with L.at((53.64,0,511.52),angles=(0,-8,0)):
        L.loft([(-3.13,26.86,14.43),(-.21,29.16,15.31),(3.31,28.92,14.89),(8.38,24.53,12.54),(10.31,17.11,9.33)],
               hood,L.pick(16,10,6),.61)
        L.loft([(-11.44,17.46,8.96),(-9.46,22.21,11.31),(-3.09,23.89,12.41)],Glass,L.pick(16,10,6),.66)
        if L.mid:
            L.lathe((0,0,-3.1),[(-.41,12.04),(0,12.29)],Gasket,n=10)
        if L.hi:
            L.pin((4.19,0,10.16),2.84,1.79,Gasket,Z,9)
            L.pin((4.19,0,11.92),2.79,1.44,Wet,Z,8)
            for sign in (-1,1):
                for x in (-16.41,16.41):L.box((x,sign*13.39,-1.19),(3.36,1.81,5.61),Steel,.53)
    if L.mid:
        L.box((10.42,0,54.82),(2.49,13.42,44.46),Pewter,L.pick(.74,0,0))
        L.rect((11.79,0,62.76),10.99,5.71,'warning')
        L.rect((11.79,0,44.76),8.43,7.94,'tag')
        if L.hi:
            for i in (-1,1):
                L.pin((11.68,0,54.82+18.74*i),.79,.65,Bolt,X,6)
                for j in (-1,1):
                    p=v((12.16*i,12.75*j,3.21))
                    L.pin(p,2.01,.71,Steel,Z,8)
                    L.pin(p,1.46,2.14,Bolt,Z,6)
            for z in [111.44,114.21]:L.pin((0,0,z),7.31,1.53,Iron,Z,14)

def quay(L):
    L.radius=9;L.strength=.4
    enamel=paint('ba8739',.61,.3,.86)
    rope=cloth('897659',tex='burlap')
    n=L.pick(18,11,7)
    L.box((0,0,4.26),(58.12 if L.mid else 62.11,73.64,8.52),Iron,L.pick(1.81,.96,0))
    L.lathe(O,[(7.77,22.62),(10.76,21.81),(15.46,16.01),(37.17,15.36),(45.31,18.34),(49.46,21.92)],
            enamel,n=n)
    L.loft([(43.22,18.14,23.21,0,0), (46.41,22.21,30.77,1.24,0), (52.19,23.06,31.41,1.72,0),
            (55.77,21.14,27.34,1.41,0)],enamel,n=n,shape=.68)
    if L.mid:
        for x in (-21,21):
            for y in (-28.1,28.1):
                L.pin((x,y,8.16),3.22,1.51,Pewter,Z,8)
                L.pin((x,y,9.43),2.36,2.44,Steel,Z,6)
        a=np.linspace(0,4.375*pi,L.pick(41,25,11))
        r=19.78+.68*np.cos(5.3*a)
        points=np.stack((r*np.cos(a),r*np.sin(a),20.01+a*1.16),axis=-1)
        p0=[(33.66,-19.46,3.42),(32.11,-17.61,11.92),(23.31,-13.21,14.59)]
        p1=[(-13.78,21.61,32.11),(-23.46,23.47,18.76),(-29.66,24.79,8.61),(-31.71,27.26,2.81)]
        L.pipe(p0+list(points)+p1,3.16,rope,L.pick(7,4,3))
        if L.hi:
            # Thin strand turned around the hawser.
            theta=np.linspace(0,4.375*pi,131)
            z=20.01+theta*1.16
            r=19.78+.68*np.cos(5.3*theta)+2.96*np.sin(theta*8)
            q=np.stack((r*np.cos(theta),r*np.sin(theta),z+2.96*np.cos(theta*8)),axis=-1)
            L.pipe(q,.48,fade(rope,.76),3,caps=False)
            L.rect((-.69,0,55.91),12.54,8.61,'tag',Z,X)

def tote(L,p,yaw,tint,top):
    with L.at(p,angles=(0,0,yaw)):
        if L.far:
            L.box((0,0,11.17),(42.61,60.67,22.34),tint)
            return
        L.box((0,0,1.39),(41.73,59.71,2.78),fade(tint,.81))
        for s in (-1,1):
            # Real open slots on the visible faces, reinforced corner ribs.
            if L.hi and top:
                for i in range(3):
                    z=5.61+i*5.47
                    L.box((s*20.41,0,z),(2.06,58.43,4.04),tint)
                    L.box((0,s*29.31,z),(40.71,1.99,4.04),tint)
                for j in (-1,0,1):
                    L.box((s*20.84,27.61*j,11.32),(2.33,3.11,19.77),tint)
                    if j!=0:L.box((18.28*j,s*29.32,11.77),(3.07,2.32,18.93),tint)
            else:
                L.box((s*20.21,0,11.41),(2.46,58.41,19.21),tint)
                L.box((0,s*29.31,11.41),(39.84,1.99,19.21),tint)
            L.box((s*20.91,0,20.83),(3.51,62.09,2.91),tint)
            L.box((0,s*29.36,20.84),(39.49,3.71,2.91),tint)
        if L.hi:
            L.rect((21.57,12.26,10.98),12.03,3.86,'serial')
            for s in (-1,1):
                L.rect((0,s*30.48,16.19),14.18,3.22,Gasket,s*Y)
        if top:L.oval((0,0,13.16),(18.74,27.69,7.93),fade('net',.61),n=L.pick(9,7,5),k=L.pick(4,3,2),shape=.58)

def fishing(L):
    L.radius=12;L.strength=.38
    cool=paint('548090',.64,.07)
    ice=paint('b9bdab',.66,.07)
    for j,(x,y,count,col) in enumerate([(23.61,-33.16,2,cool),(-24.13,-33.69,3,ice),(-24.08,32.43,2,cool),(23.61,32.09,1,ice)]):
        for i in range(count):
            angle=1.69*sin(i*10+j)
            tote(L,(x+.51*i,y+.43*i,22.22*i),angle,fade(col,.94+.051*sin(i)),i==count-1 and count<3)
    if L.mid:
        for j,(x,y,z,material) in enumerate([(20.21,45.46,25.23,Red),(27.13,23.37,27.23,Saffron),(-26.87,43.24,47.41,Red),(22.91,-30.13,47.68,Oxide)]):
            with L.at((x,y,z),angles=(13*j,16,-24)):
                L.oval(O,(8.11,8.11,11.72),material,L.pick(9,6,4),L.pick(5,3,2),shape=.9)
                if L.hi:L.lathe(O,[(-1.36,8.47),(1.36,8.47)],Cream,n=12,caps=False)
    if L.hi:
        L.pipe([(-27.51,43.14,49.12),(-7.71,52.27,47.26),(5.26,54.46,41.37),(18.71,47.34,29.43),(27.31,24.41,30.66),(28.54,2.69,47.01),(21.64,-28.61,55.33)],.91,cloth('b39468'),5,samples=13)

def planter(L):
    L.radius=7;L.strength=.31
    glaze=paint('a86543',.64,.06,.74)
    n=L.pick(19,12,8)
    profile=[(0,14.16),(1.61,15.16),(4.19,15.31),(4.84,14.47),(29.51,21.89),(30.32,23.8),
             (35.61,24.06),(36.27,22.54),(36.04,20.71),(32.41,20.17)]
    if not L.hi:profile=[(0,14.64),(30.11,22.06),(30.67,23.79),(36.1,23.81),(36.12,20.31),(32.47,20.13)]
    L.lathe(O,profile,glaze,n)
    L.disc((0,0,32.66),20.23,'soil',Z,n)
    if L.hi:
        L.lathe(O,[(30.84,23.91),(31.61,23.93)],fade(glaze,.72),n,caps=False)
        L.lathe(O,[(34.11,24.06),(35.04,24.12)],fade(glaze,1.19),n,caps=False)
    rng=random.Random(274)
    leaf=[cloth(h) for h in ('606f39','707f44','819054','546637','6e813f','92a058')]
    bark=woodcut(31)
    for j in range(L.pick(15,11,7)):
        a=2.4*j
        direction=az(a)
        r=rng.uniform(5.11,21.11)
        h=rng.uniform(52,68) if j%3==0 else rng.uniform(27,56)
        p0=direction*8.6+Z*31.7
        p1=direction*r+Z*(h+32)
        m=.5*(p0+p1)+direction*5.11+az(a+.89)*7.56
        if L.hi:L.pipe([p0,.25*p0+.5*m+.25*p1,p1],[.89,.54,.11],bark,4,caps=False)
        elif L.mid:L.rod(p0,p1,.71,bark,3,caps=False)
        for k in range(L.pick(14,7,5)):
            q=.08+.91*k/L.pick(14,7,5)+rng.uniform(-.041,.042)
            p=(1-q)**2*p0+2*q*(1-q)*m+q*q*p1
            azimuth=a+k*2.39
            d=az(azimuth)
            side=az(azimuth+pi/2)
            length=rng.uniform(9.63,15.41)*L.pick(1,1.23,1.61)
            w=rng.uniform(2.84,4.23)*L.pick(1,1.37,1.94)
            pitch=rng.uniform(-.24,.46)+.41*q
            mid=p+d*length*.46+Z*length*(pitch*.53+.21)
            tip=p+length*(d*.87+Z*pitch)
            ridge=mid+Z*w*.31
            tone=leaf[rng.randrange(len(leaf))]
            # Curved paired leaflets, waxy ridges catching the key light.
            points=[p,mid-w*side,tip,mid+w*side]
            if L.hi:
                for u,v0 in [(0,1),(1,2),(2,3),(3,0)]:
                    tri=[points[u],points[v0],ridge]
                    normal=unit(np.cross(tri[1]-tri[0],tri[2]-tri[0]))
                    L.face(tri,tone,normal)
                    L.face(tri,fade(tone,.76),-normal)
            else:
                normal=unit(np.cross(points[1]-p,tip-p))
                L.face(points,tone,normal)
                L.face(points,fade(tone,.78),-normal)
        if L.hi and j%4==0:
            for i in range(3):
                d=az(2.4*i)
                L.oval(p1+d*1.36,(1.98,1.73,2.09),cloth('ae826f'),n=5,k=3)

MODELS=dict(Awning=awning,Cafe=cafe,Bollard=bollard,Lamp=lamp,Quay=quay,Fish=fishing,Pot=planter)
if __name__=='__main__':run(MODELS)
