"""Portable litters, ward cots, privacy screens, monitors and folding kit."""
from gear import *
from math import *

Sheet=cloth('dedccc')
Cover=cloth('779390')
Cuff=cloth('687863')
OliveFrame=paint('69715c',.66,.25)
Strap=cloth('514e40')
Coyote=cloth('b2a380')
Stainless=paint('afb7b0',.32,.68,.29)
Ice=molded('bdd1cb',.32,.16,.28)
LampGlass=molded('c9d8d6',.21,.17,.13)
Vital=replace(orig('monitor',.22,.05,.11),glow=1.28)
Paper=molded('eeebd9',.82,.01,.17)

def sling(L,length,width,z,fabric='litter',gap=0,amount=3):
    half=length*.5;w=width*.5
    x,y=grid(seq(L.pick(11,5,2)),seq(L.pick(8,4,2)))
    t=2*x-1;u=2*y-1
    s=(1-u*u)
    sag=amount*s*(1-.64*t*t)
    bulge=s*(.39*np.cos(17*t+u*5)+.47*np.sin(23*t-u*6))+.29*np.sin(t*8)
    q=coords(t*half,u*w,z+bulge-sag+gap)
    L.canvas(q,fabric,SlateCloth,Z,uv=vv(1-y,x))
    if L.mid:
        for i in [0,-1]:
            edge=q[i]
            L.canvas([edge+Z*.38+Y*1.63,edge+Z*.38-Y*1.63],Belt,None,Z)
            edge=q[:,i]
            L.canvas([edge+Z*.38+X*1.43,edge+Z*.38-X*1.43],Corner,None,Z)
    return q

def straps(L,z,material=Belt):
    if L.mid:
        for x in (-19,56):
            p=v([(x,-33,z-1),(x,-31,z+1),(x,-23,z+2),(x,11,z+.7),(x-1,18,z+.8),(x,31,z+1.6),(x,33,z-2)])
            L.canvas([p-X*2.7,p+X*2.7],material,material,Z)
            L.box((x,9,z+1.4),(7.81,10.1,2.4),Gasket,L.pick(.49,0,0))
            if L.hi:
                L.box((x,9,z+2.7),(5.4,6.8,.66),Steel)
                L.box((x,9,z+3.1),(3.1,6.9,.26),Reef)

def handrail(L,x0,x1,y,z):
    a=x0;b=x1
    p=v([(a,y,z),(a,y,z+22.5),(a+3,y,z+26),(b-3,y,z+26),(b,y,z+22.5),(b,y,z)])
    L.pipe(p,1.71,Stainless,6 if L.hi else 4,caps=False)
    if L.hi:
        for xx in np.linspace(a+16,b-16,3):L.tubeRail((xx,y,z),(xx,y,z+26),1.03,Stainless)
        for xx in [a,b]:
            L.box((xx,y,z),(6,5.1,8.2),Iron,.56)
            L.pin((xx,y,z),1.57,3.83,Brass,Y*np.sign(y),6)

def litter(L,z=67,station=False):
    sling(L,185,63,z,amount=1.56)
    for s in (-1,1):
        m=Stainless if station else OliveFrame
        y=s*31.61
        L.tubeRail((-111,y,z),(111,y,z),2.02,m)
        L.tubeRail((s*91,-33,z-.83),(s*91,33,z-.83),1.73,m)
        if L.mid:
            for t in (-1,1):
                a=v((t*111,y,z))
                L.rod(a-14.2*X*t,a+2.1*X*t,2.43,Gasket,L.pick(8,4,4))
                L.rod(a-14.2*X*t,a-12.1*X*t,2.68,Iron,L.pick(7,4,4))
            L.box((0,y,z),(9.83,5.11,4.91),Steel,L.pick(.7,0,0))
            if station:handrail(L,-66,18,y+3*s,z+2.7)
            if L.hi:
                L.pin((0,y,z),1.62,3.25,Brass,s*Y,7)
                for kk in [-63,63]:
                    L.rod((kk-3,y,z),(kk+3,y,z),2.26,Cuff,7)
    if station:
        # A raised head section, stitched pillow and vinyl transfer surface.
        L.box((20,0,z+4),(144,63,7.91),Cover,L.pick(2.61,1.42,0))
        L.box((-72,0,z+10.4),(44,63.4,8.1),Cover,L.pick(2.38,1.43,0),angles=(0,16.91,0))
        cushion(L,(-69,-1,z+18.74),(33,46.6,8.76),Sheet,angles=(1,18.3,-1.7),detail=.81)
        straps(L,z+7.82)
        if L.hi:
            L.rect((82,-18,z+8.08),12,8,'tag',Z,X)
            L.box((92.47,11,z+2.7),(1.16,22.17,5.47),Slate,.31)
            L.rect((93.19,11,z+2.7),21,4.3,Pack.crop(.01,.014,.97,.221),X)
            for y in [-16,16]:L.tubeRail((-87,y,z-1),(-87,y,z+14),1.1,Iron)
    else:straps(L,z+1.1)
    return z

def caster(L,p,r=6,s=1):
    p=v(p)
    L.rod(p-Y*1.77,p+Y*1.77,r,Gasket,L.pick(10,6,4))
    if L.hi:
        L.rod(p-Y*2.21,p+Y*2.21,r*.56,Aluminium,8)
        L.box(p+Y*2.72*s+Z*4,(4.1,1.8,10.72),Iron)
        L.pin(p,1.24,4,Bolt,Y*s,7)
        L.box(p+Z*9.39,(6.8,7.2,2.01),Steel)

def trestles(L,z=67,station=False):
    if station:
        for t in [-1,1]:
            L.tubeRail((-73,29*t,19),(73,29*t,19),2.77,Stainless)
            L.tubeRail((73*t,-29,19),(73*t,29,19),2.41,Stainless)
            for s in [-1,1]:
                y=27*s
                p=v([70*t,y,6.91])
                if L.mid:
                    caster(L,p,6.88,s)
                    L.tubeRail(p+7*Z,p+14*Z,2.71,Iron)
                    L.box((65*t,y,19),(13,8,7),Ocean)
                    L.box((65*t,y,z-5),(13,7.4,8.1),Steel)
                if L.far:L.box((69*t,y,10),(9,9,20),Gasket)
                L.tubeRail((65*t,y+2*t,20),(-65*t,y+2*t,z-2),2.71,DarkBlue)
            L.tubeRail((65*t,-32,z-5),(65*t,32,z-5),2.87,Aluminium)
        if L.hi:
            L.rod((0,-32,(z+18)*.5),(0,32,(z+18)*.5),3.39,Stainless,7)
            for s in [-1,1]:L.pin((0,31*s,(z+18)*.5),2.07,2.62,Bolt,s*Y,7)
            L.rod((-43,0,19),(6,0,z-26),4.37,DarkBlue,8)
            L.rod((2,0,z-27),(50,0,z-3),2.71,Stainless,7)
    else:
        for t in (-1,1):
            x=56*t
            for s in (-1,1):
                L.tubeRail((x+1.71*s,-35*s,1.2),(x+1.71*s,32*s,z),1.83,OliveFrame)
                if L.mid:
                    L.box((x+1.71*s,-35*s,2.31),(5.7,6.7,4.62),Gasket)
                    L.box((x,32*s,z-1),(11,6.7,6.4),Iron)
            if L.hi:
                L.rod((x-5,-1.2,z*.5),(x+5,-1.2,z*.5),2.53,Steel,7)
                L.pin((x+5*t,-1.2,z*.5),1.7,1,Bolt,X*t,6)
                L.rod((x,-21.2,z*.83),(x,21.2,z*.83),1.17,Bar,6)
                L.tubeRail((-56,28*t,7),(56,28*t,7),1.34,OliveFrame)

def cot(L,p,angle,choice=0):
    with L.at(p,angles=(0,0,angle)):
        z=43
        L.collider((0,0,27),(194,79,54))
        for s in [-1,1]:
            L.tubeRail((-95,38.3*s,z),(95,38.3*s,z),2.23,OliveFrame)
            L.tubeRail((95*s,-39,z),(95*s,39,z),2.11,OliveFrame)
        trestles(L,z-1)
        L.box((.13,0,z),(189,74.9,8.43),Sail,L.pick(2.79,0,0))
        if not L.far:
            cushion(L,(-67.4,-1,z+11.37),(41.1,59.3,14.4),Sheet,angles=(2,6,choice*3.1-6),border=L.hi,seed=choice+1.73,detail=.89)
        style=[Cover,SlateCloth,cloth('92876c'),cloth('79847f')][choice%4]
        if L.hi:
            blanket(L,-37+choice*7.7,94,83,z+4.34,style,fade(style,1.27),1.36*choice+.7)
            # Foot-end assignment cards in clipped weatherproof sleeves.
            L.box((97.6,-14,38.1),(2.3,19.41,23.2),Reef,.51)
            L.rect((98.91,-14,38.7),17.4,20.8,'log',X)
            L.box((99.41,-14,48.3),(1.63,9.43,3.83),Steel,.42)
            for x in (-19,-8):
                L.pipe([(95,x,45),(97,x,51),(99,x,47)],.49,Bar,4,caps=False)
        else:L.box((27,0,z+6.6),(134,78,6.41),style)
        if choice%2 and L.mid:
            for i in range(2):
                L.box((61,-12,56.82+i*4.6),(26,37,5.74),fade(Textile,.97+.03*i),L.pick(2.19,0,0),angles=(1,-1,6+i*2))

def ivpole(L,x,y,z=196,arm=1,mobile=True):
    p=v((x,y,0))
    if L.far:return
    L.tubeRail(p+3*Z,p+Z*z,1.31,Stainless)
    L.tubeRail(p+7*Z,p+Z*(z*.57),1.87,Aluminium)
    if mobile:
        for a in range(L.pick(4,3,3)):
            theta=tau*a/L.pick(4,3,3)
            q=p+20*az(theta)
            L.tubeRail(p+6*Z,q+3*Z,1.71,Steel)
            L.box(q+1.9*Z,(3.97,5,4.1),Rubber)
    L.pipe([p+v((-16,0,z-3)),p+v((-14,0,z-6)),p+v((-11,0,z)),p+v((11,0,z)),p+v((14,0,z-6)),p+v((16,0,z-3))],.93,Stainless,5)
    L.rod(p+Z*(z*.57-4),p+Z*(z*.57+4),2.84,DarkBlue,7)
    with L.at(p+X*13*arm+Z*(z-19),angles=(0,0,66 if y<0 else -66)):
        L.box((0,0,0),(6,13,22),Ice,L.pick(2.35,0,0))
        if L.hi:
            L.pipe([(0,-3,9),(0,0,15),(0,3,9)],.81,Ice,5)
            L.rect((3.11,0,0),8.4,11,'seal')
            L.rect((-3.11,0,0),8.4,11,'seal',-X)
            L.rod((0,0,-10),(0,0,-17),1.19,Blue,6)
            L.rod((0,0,-17),(0,0,-21),1.27,Ice,6)
            L.pipe([(0,0,-19),(1.3,0,-47),(2.4,-3,-77),(1.7,0,-103),(-6,7,-112),(-4,1,-101),(-13,0,-94)],.42,Ice,4,samples=13)
    if L.hi:
        L.pin(p+Z*(z*.57),1.31,4.31,Iron,X,6)

def bedside(L,p,angle):
    with L.at(p,angles=(0,0,angle)):
        L.collider((0,0,44),(40,49,88))
        L.box((0,0,48),(38,48,70),Mist,L.pick(1.46,0,0))
        L.box((.2,0,84),(41.3,52.4,3.61),Stainless,L.pick(.94,0,0))
        L.box((0,0,9),(34,42,18),Reef)
        if L.far:return
        for z,h in [(69.6,19),(47,21.6),(24.8,19.7)]:
            L.box((19.2,0,z),(2.01,44,h),Pearl,L.pick(.39,0,0))
            L.box((21,0,z+5),(1.91,18,2.71),Slate)
            if L.hi:L.tubeRail((22,-7.41,z+5),(22,7.41,z+5),.67,Aluminium)
        # Portable display with top grab handle, tilt mount and sorted leads.
        L.box((0,0,87),(19.1,21.4,3.1),Reef,.69)
        L.box((0,0,94),(7.47,11.38,11.32),Aluminium,.73)
        with L.at((.43,0,105),angles=(0,-8,-3)):
            L.box((0,0,0),(12.47,39.6,25.9),Pearl,L.pick(1.79,0,0))
            L.box((6.3,-1.17,.23),(1.57,33.2,21.27),Obsidian)
            L.rect((7.13,-1.17,.23),31.4,19.84,Vital)
            if L.hi:
                L.pipe([(-1,-9,12),(-1,-9,16),(-1,-7,18),(-1,7,18),(-1,9,16),(-1,9,12)],1.43,DarkBlue,6)
                L.pin((6.1,17.2,-6.7),2.11,1.61,DarkBlue,X,7)
                L.pin((6.1,17.2,7.4),.84,.77,GreenLED,X,6)
                L.box((-6.18,0,.37),(3.11,24.7,17.61),Blue,1.12)
                L.rect((-7.81,0,.43),12.47,10,'tag',-X)
        if L.hi:
            for i in (-1,1):
                L.pipe([(-3,19*i,104),(-6,23*i,102),(-14,28*i,89),(-13,31*i,70),(-4,30*i,58),(8,28*i,68),(11,27*i,84)],.61,Blue if i<0 else Gasket,4,samples=14)

def stretcher(L,p,angle=0,station=False,pole=True):
    with L.at(p,angles=(0,0,angle)):
        z=78 if station else 62
        L.collider((0,0,(z+4)*.5),(190,70,z+4))
        trestles(L,z,station)
        litter(L,z,station)
        if pole:ivpole(L,-81,-54,203 if station else 188)
        if L.mid and not station:
            for s in [-1,1]:
                L.tubeRail((-41,s*32,z-9),(41,s*32,z-9),.61,OliveFrame)

def screen(L,p,angle,width=220,high=187,openSide=1,shade=False):
    # Freestanding concertina ward curtain. The draw varies continuously
    # across the loops and deepens near the hem as the fabric hangs.
    with L.at(p,angles=(0,0,angle)):
        a=width*.5
        L.collider((0,0,high*.5),(11,width,high))
        for s in (-1,1):
            t=v([0,a*s,0])
            L.tubeRail(t+2*Z,t+high*Z,1.93,Stainless)
            if L.mid:
                L.tubeRail(t+3*Z-X*22,t+3*Z+X*22,2.1,Steel)
                for q in (-1,1):
                    L.box(t+2*Z+q*19.5*X,(5.83,6.1,4.2),Gasket)
                L.rod(t+Z*(high-6),t+Z*(high+1),2.88,Blue,7)
        L.tubeRail((0,-a,high),(0,a,high),2.31,Bar)
        u,t=grid(seq(L.pick(44,17,5)),seq(L.pick(7,4,2)))
        q=openSide*(u-.5)*width
        gather=soft(u/.29)
        y=q+openSide*(1-gather)*(3.48+4.8*t)+1.2*np.sin(t*5+u*12)
        x=(4.34+2.6*t)*np.sin(u*19*pi+t*1.14)+2.23*np.sin(u*31*pi+t*.42)+2.1*np.cos(t*7+u*4.4)
        z=high-6.1-(high-29)*t+.69*np.cos(u*26)+2.8*t*np.sin(21*u+.79*t)
        p=coords(x,y,z)
        material=orig('curtain',.63,.02,.47) if not shade else Lining
        L.canvas(p,material,material,X,uv=vv(1-u,t),inside=.97)
        if L.mid:
            edge=p[-1]
            L.canvas([edge+Z*2+X*.75,edge-Z*.8+X*.75],Belt,SlateCloth,X)
            for i in np.linspace(0,len(x[0])-1,L.pick(11,7,3)).round().astype(int):
                a=p[0,i]
                L.pipe([a,a+v([.44,0,6.5]),a+v([-a[0],0,9]),a+v([-a[0]-2,0,6])],.87,Steel,4,caps=False)
                if L.hi:L.pin(a,1.9,.85,Brass,X,6)

def examLamp(L,p,angle):
    # Mobile articulated task lamp with a segmented reflector and hoop grip.
    with L.at(p,angles=(0,0,angle)):
        for t in (0,pi*.5,pi,pi*1.5):
            arm=az(t)*22+Z*5
            L.tubeRail(arm,Z*8,2.68,Stainless)
            if L.hi:caster(L,arm-Z*1.62,3.21)
        L.tubeRail(Z*7,Z*141,2.68,Aluminium)
        if L.mid:
            L.tubeRail(Z*9,Z*87,4.1,Mist)
            L.rod(Z*81,Z*91,4.42,Blue,7)
            L.rod(Z*138,Z*144,3.41,Iron,7)
        L.collider((0,0,70),(11,11,140))
        pts=v([(0,0,142),(23,0,218),(86,0,211)])
        for a,b in zip(pts,pts[1:]):
            L.beam(a,b,6.71,7.23,Pearl,L.pick(.97,0,0))
            if L.mid:
                L.tubeRail(a+Z*5,b+Z*5,1.28,Stainless)
                L.rod(a-Y*5,a+Y*5,5.6,Blue,L.pick(10,6,4))
                if L.hi:
                    L.rod(a-Y*5.7,a+Y*5.7,3.1,Iron,8)
        q=v((87,0,192))
        L.pipe([pts[-1],pts[-1]-Z*4,q+Z*9,q],2.47,Pearl,6)
        with L.at(q,angles=(4,-13,0)):
            if L.far:
                L.box(O,(37,37,11),Pearl)
                return
            L.lathe(O,[(-4.3,20.78),(-2.87,21.21),(1,20.7),(6.21,17.1),(8.44,5.7)],Pearl,L.pick(18,9,5))
            L.disc(-4.61*Z,19.51,DarkBlue,-Z,L.pick(19,9,6))
            for j in range(6):
                t=j*pi/3
                q=az(t)*12.48-Z*4.82
                L.disc(q,5.49,WhiteLamp,-Z,L.pick(9,5,4))
                if L.hi:
                    L.disc(q-Z*.15,2.34,LampGlass,-Z,7)
            L.rod(-4.83*Z,-11.43*Z,1.97,DarkBlue,7)
            if L.hi:
                L.pipe([(-19,0,-1),(-23,0,-2),(-24,0,-8),(-22,0,-10),(-15,0,-10)],1.26,Pearl,6)
                L.pipe([(19,0,-1),(23,0,-2),(24,0,-8),(22,0,-10),(15,0,-10)],1.26,Pearl,6)
                L.rod(-11.43*Z,-13.6*Z,2.61,Aluminium,8)

def folded(L,p,angle,count=3):
    with L.at(p,angles=(0,0,angle)):
        L.collider((0,0,95),(34,46*count,190))
        if L.mid:
            for t in (1,-1):
                y=t*count*22
                L.tubeRail((17,y,0),(17,y,171),1.83,Iron)
                L.tubeRail((-24,y,2),(27,y,2),2.1,Steel)
                L.tubeRail((17,y,39),(-13,y,2),1.46,Bar)
            for z in (14,88,157):
                L.tubeRail((17,-count*22,z),(17,count*22,z),1.8,Iron)
            L.box((0,0,1.27),(29,44*count,2.54),Steel)
        for index in range(count):
            y=(index-.5*(count-1))*46
            with L.at((0,y,96.3),angles=(-1+index*.8,6+index*2,3-index*3)):
                L.box(O,(14,33,166),Flap,L.pick(2.42,0,0))
                for s in (-1,1):
                    L.tubeRail((1,15*s,-96),(1,15*s,96),2.31,OliveFrame)
                    if L.mid:
                        for b in (-1,1):
                            L.rod((1,15*s,82*b),(1,15*s,96*b),2.66,Gasket,6)
                if L.mid:
                    for z in (-52,52):
                        L.box((0,0,z),(15,35,7),Corner)
                        L.box((8,-3,z),(2.6,8.71,8.47),Bar)
                        if L.hi:L.box((9.3,-3,z),(2.1,5.31,5.7),Belt)
                    L.rect((7.11,0,24),17.6,22,'tag')
                    L.rect((-7.11,0,24),17.6,22,'tag',-X)
