"""Alternative packs, headgear, relaxed hands and closed climbing grips.
Every item takes the place of one existing segment of the fifteen-part rig."""
from tailor import *
from head import face,goggles,helmet,ears
from vest import pocket,carrier,magazines,radio
from arms import finger,glove

def fieldhand(side,closed,low=False):
    L=Loom(('ManGrip' if closed else 'ManRest')+('L' if side<0 else 'R'),low)
    hi=L.detailed
    # Wrist origin, fingertips toward X, knuckle backs toward Z.
    levels=[(-2.31,2.52,2.41),(-1.28,3.01,3.21),(.31,3.11,3.42),(.91,2.66,3.3),
            (2.31,2.27,3.71,.19,-side*.11),(4.13,2.04,4.11,.1,-side*.31),
            (6.14,1.98,4.31,-.08,-side*.17),(7.81,1.86,4.14,-.24),
            (8.91,1.61,3.61,-.31),(9.42,.84,3.17,-.22)]
    with L.at(angles=(0,90,0)):
        L.loft(levels if hi else levels[::2],'jersey',n=L.lod(13,7),shape=.77)
        L.belt(-.17,3.31,3.66,1.87,'band',n=L.lod(12,6))
    if hi:
        L.oval((4.63,.18*side,1.67),(3.74,3.37,.91),mat('boot',.81),n=11,k=5,shape=.69)
        L.block((3.57,.14*side,2.49),(3.14,3.87,.49),'pad',.17)
        L.patch((3.57,.14*side,2.81),(2.81,2.41),'unit',normal=(0,0,1),up=(1,0,0))
        L.oval((4.41,1.46*side,-1.7),(3.51,2.51,.79),rubber,n=10,k=5,shape=.67)
    for j in range(4):
        y=side*(-3.12+j*2.08)
        x=[8.42,8.94,8.53,7.77][j]
        length=[7.41,8.21,7.44,6.21][j]
        if closed:
            path=[(x-.87,y,.33),(x+1.31,y,.01),(x+3.09,y,-1.17),
                  (x+3.61,y,-3.84+j*.17),(x+2.71,y,-6.11+j*.31),(x+.79,y,-6.41+j*.33)]
        else:
            t=length
            curl=1.87+j*1.04
            path=[(x-.76,y,.31),(x+1.34,y,.01),(x+t*.44,y*1.02,-.51),
                  (x+t*.69,y*1.05,-.42*curl),(x+t*.91-j*.11,y*1.07,-.76*curl),
                  (x+t-j*.21,y*1.06,-curl)]
        finger(L,path,[.97,1.01,.96,.89][j])
        if hi:
            L.oval((x-.94,y,1.44),(1.57,.96,.58),mat('pad',.84),n=6,k=4,shape=.68)
            L.rod((x-1.11,y,1.93),(x-.29,y,1.93),.11,'mold',4)
            L.tube([(x-2.84,y*.87,1.96),(x-1.71,y,2.04),(x-.74,y,2.04),
                    (x+.86,y,1.29),(x+1.61,y,1.02)],.075,mat('band',.67),4)
    if closed:
        thumb=[(1.91,-2.14*side,-.41),(3.81,-3.31*side,-1.61),(4.71,-3.81*side,-3.67),
               (6.21,-3.24*side,-5.37),(7.84,-2.13*side,-6.22)]
    else:
        thumb=[(1.74,-2.41*side,-.47),(3.06,-3.24*side,-1.21),
               (5.61,-4.71*side,-2.14),(7.67,-5.91*side,-3.71),(9.01,-6.36*side,-4.61)]
    finger(L,thumb,1.19,False)
    if hi:
        L.oval((3.51,-3.18*side,-.73),(3.36,1.81,1.93),'mesh',n=9,k=6,shape=.74,
               R=rot(13*side,23,-25*side))
    return L

def boonie(L):
    n=L.lod(38,13)
    # Back-swept jungle brim with a bent right edge above the ear cups.
    levels=[(17.37,10.77,9.21,-.51),(18.71,11.44,9.61,-.61),(19.91,11.36,9.41,-.67),
            (22.41,11.11,9.14,-.71),(25.41,9.91,8.74,-.71),(26.87,9.46,8.21,-.71),
            (27.91,8.34,7.61,-.74),(28.13,6.11,5.91,-.77),(27.98,3.61,3.71,-.81)]
    def shape(x,y,z,a):
        q=.18*np.cos(5*a+.37*z)+.27*np.cos(7*a+.61*z)
        return x+q*np.cos(a),y+q*np.sin(a),z+.34*np.sin(3*a+z*.24)+.17*np.sin(7*a)
    L.loft(levels if L.detailed else levels[::2],mat('camo',.89),n=n,shape=.84,deform=shape)
    a,u=np.meshgrid(np.linspace(-pi,pi,n+1),np.linspace(0,1,L.lod(6,3)))
    w0=np.sin(a);w1=np.cos(a)
    x=-.61+w1*(10.61+u*9.67)
    y=w0*(8.61+u*9.14)
    z=19.47+u*(1.71*w0-1.11+1.34*w1)-u*u*(1.91+.43*np.sin(5.1*a))+.49*u*np.cos(6*a)
    z+=u**1.56*(3.74*np.sin(a)**8+.42*np.cos(4*a))
    p=np.stack([x,y,z],axis=-1)
    uv=np.stack([.5-y/39,.5-x/43],axis=-1)
    L.grid(p,'camo',flip=True,wrap=True,uv=uv)
    L.grid(p-v([0,0,.39]),mat('camo',.71),wrap=True,uv=uv)
    L.tube(p[-1]-.17*v([0,0,1]),.32,'band',L.lod(5,3),closed=True)
    if L.detailed:
        for i in [1,2,3,4]:L.tube(p[i]+v([0,0,.04]),.063,mat('gear',.86),4,closed=True)
        L.belt(21.22,11.63,9.84,3.27,'band',cx=-.73,shape=.84,n=32)
        for i in range(14):
            angle=tau*i/14
            with L.at((-.73+11.91*curve(cos(angle),.84),10.02*curve(sin(angle),.84),21.22),
                      angles=(0,-6,degrees(angle))):
                L.block((0,0,0),(.51,2.34,3.84),mat('gear',.89),0)
        for s in (-1,1):
            for x0 in (-3.81,2.31):
                L.rod((x0,8.91*s,24.71),(x0,9.34*s,24.71),.91,iron,10)
                L.rod((x0,9.31*s,24.71),(x0,9.41*s,24.71),.52,ebony,9)
            L.tube([(-5.71,s*8.74,19.41),(-7.74,s*8.71,13.11),(-7.14,s*7.77,5.41),
                    (-4.41,s*6.77,-1.31)],.21,'band',5)
        L.block((11.31,0,21.14),(.48,6.37,3.17),'velcro',.11,angles=(0,-5,0))
        L.patch((11.61,0,21.14),(5.4,2.37),'id')

def clipOn(L):
    # Twin sealed optics, stowed above the eyeline on an articulated crossbar.
    hi=L.detailed
    L.block((14.61,0,23.91),(4.71,4.03,4.81),plastic,.29,angles=(0,-23,0))
    L.rod((13.64,-3.16,25.61),(13.64,3.16,25.61),1.31,iron,n=L.lod(11,5))
    L.block((12.41,0,28.17),(4.54,10.73,3.74),plastic,.49)
    for side in (-1,1):
        with L.at((11.41,side*3.86,28.77),angles=(-side*8.3,-27,0)):
            L.rod((0,0,-4.13),(0,0,5.41),2.71,mat('mold',.77),n=L.lod(14,7))
            L.rod((0,0,3.91),(0,0,7.37),3.16,rubber,n=L.lod(15,7))
            L.rod((0,0,7.27),(0,0,7.48),2.73,mat('43545c',rough=.18,metal=.38),L.lod(15,7))
            if hi:
                for z in [4.23,5.19,6.21]:
                    L.belt(z,3.23,3.23,.43,iron,n=13)
                L.rod((0,0,-5.11),(0,0,-3.1),2.96,ebony,n=14)
                L.block((2.61,0,1.64),(.73,2.14,2.71),rubber,.21)
                L.patch((3.01,0,1.6),(1.91,1.91),'caution')
        if hi:
            L.rod((13.67,3.06*side,25.61),(13.67,3.61*side,25.61),.81,bolt,n=8)
    if hi:
        L.tube([(9.11,-4.21,29.74),(7.11,-6.81,28.41),(1.11,-9.41,25.71),(-8.14,-9.46,23.31),(-12.31,-6.13,17.41)],.14,rubber,5,samples=11)

def reconVest(L):
    # Lightweight plate carrier, two shallow front pockets and a flat
    # hydration bladder tensioned by crossing shock cord.
    with L.at((15.04,0,13.71)):
        pocket(L,22.17,18.14,5.11,mat('gear',.96),'web')
        L.block((5.31,0,2.31),(1.37,14.61,8.61),mat('velcro',.94),.41)
        L.patch((6.01,0,3.61),(12.47,3.84),'name')
        L.patch((6.01,1.47,-.61),(8.63,2.17),'serial')
    for s in (-1,1):
        with L.at((12.47,s*12.61,12.41),angles=(0,0,s*36)):
            pocket(L,7.16,17.71,5.04,'gear','flat')
    with L.at((-13.71,0,24.87),angles=(0,0,180)):
        pocket(L,23.14,36.21,7.71,mat('camo',.86),'none')
        with L.at((6.27,0,-1.37)):pocket(L,19.71,26.67,3.74,'gear','none')
        if L.detailed:
            for j in (-1,1):
                q=[(8.13,9.51*j,11.41),(10.73,0,7.74),(9.74,-9.81*j,3.31),
                   (10.91,0,.71),(10.11,9.51*j,-2.73),(10.64,0,-6.14),
                   (9.67,-8.77*j,-10.71)]
                L.tube(q,.31,rubber,5)
                for k in (0,2,4,6):L.block(q[k],(1.01,1.87,3.31),'band',.21)
            L.rod((4.01,-7.41,14.41),(4.01,7.41,14.41),3.77,'mold',10)
            L.block((6.81,0,14.41),(3.41,9.71,4.31),plastic,.41)
            L.patch((8.57,0,14.41),(7.1,2.31),'id')

def signalVest(L):
    magazines(L)
    with L.at((-12.71,0,24.17),angles=(0,0,180)):
        pocket(L,27.17,39.17,11.91,mat('gear',.86),'web')
        with L.at((10.61,0,-6.61)):pocket(L,22.14,19.71,5.71,mat('camo',.94),'medic')
        # Manpack radio in an insulated flap with a second flexible antenna.
        L.block((5.14,0,17.17),(9.71,21.1,11.7),plastic,.63)
        L.block((7.06,0,21.71),(7.91,17.11,3.47),'mold',.71)
        L.rod((5.73,-8.17,21.41),(5.73,-8.17,26.37),1.46,iron,n=L.lod(11,5))
        L.tube([(5.73,-8.17,25.91),(6.1,-8.21,37.41),(9.14,-9.21,49.3),(14.61,-11.67,57.4)],
               [.52,.47,.41,.26],rubber,n=L.lod(6,4))
        if L.detailed:
            for y in (-7.21,7.21):
                L.block((11.71,y,10.91),(4.17,3.51,12.41),'band',.31)
                L.block((13.81,y,11.41),(2.14,4.31,5.21),iron,.27)
                L.patch((14.94,y,11.41),(3.81,4.34),'buckle')
            L.patch((10.41,0,15.41),(5.4,4.71),'radio')
            for j in range(4):
                L.rod((7.21,-4.17+j*3,22.71),(7.21,-4.17+j*3,24.71),1.07,rubber,n=8)
            L.rod((14.1,-13.37,-14.18),(14.1,-13.37,8.41),3.13,mat('jersey',.71),11)
            for z in [-10.91,4.31]:
                L.belt(z,3.51,3.57,2.77,'band',cx=14.1,cy=-13.37,n=11)
            L.tube([(7.71,7.91,18.61),(14.24,10.61,15.37),(15.11,11.74,7.14),(13.11,11.46,.67)],
                   .33,rubber,n=5,samples=11)

def fieldGear(prefix,low=False):
    L=Loom('ManVest'+prefix,low)
    carrier(L);radio(L)
    if prefix=='Scout':reconVest(L)
    else:signalVest(L)
    return L

def fieldHead(prefix,low=False):
    L=Loom('ManHead'+prefix,low)
    face(L);goggles(L)
    if prefix=='Scout':boonie(L)
    else:helmet(L);clipOn(L)
    ears(L)
    return L

def actionHands(low):
    yield glove(1,low,True)
    # Rotate mesh data once so swapping a grasp for the opening hand does
    # not jump the wrist orientation or require extra runtime components.
    L=fieldhand(1,False,low)
    L.name='ManFlickR'
    for record in L.records:
        for key in ('pos','normal'):record[key]=record[key]@rot(-90,0,0).T
    yield L

def variants(low):
    yield from actionHands(low)
    for prefix in ['Scout','Signal']:
        yield fieldGear(prefix,low)
        yield fieldHead(prefix,low)
    for side in (-1,1):
        for closed in [False,True]:yield fieldhand(side,closed,low)
