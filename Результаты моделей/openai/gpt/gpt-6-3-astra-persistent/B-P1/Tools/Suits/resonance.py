"""Instrument trim and its moving parts, in the operator's field of view.

The horizontal travelling mark under an open field has one meaning across
three models. It fills when energy can be released again. PRISM repeats its
count on the optic, where the normal display lies below the zoomed view.
"""
from markings import *
from gear import BRASS, OCEAN, VIOLET, GLOW, DIAL, SUNSET
from panels import figure

CERAMIC=Surface('ccd6d1',.33,.16)
SHADOW=Surface('131b20',.51,.05,tex=3,scale=.84)
BRONZE=Surface('af7954',.43,.68,tex=4)
LAPIS=Surface('2c4962',.32,.46)
ALLOY=Surface('718792',.28,.71,tex=4)
RUBBER=Surface('263236',.61,.14,tex=3,scale=1.05)
SLIT=Surface('11191d',.29,.23,tex=5)
GATE=Surface('e57a37',.39,.42)
QUARTZ=Surface('643d76',.23,.38)
AZURE=Surface('0b858e',.31,.24)
PIVOTS=((-12.7,0.,89.8),(-12.2,52.3,78.5),None,(-11.,0.,117.))


def trim(m,k):
    with m.at((0.,0.,DIAL[k])):
        (struts,reservoirs,crystal,field)[k](m)
    if k==2: return
    with face(m,(-18.5,0.,75. if k==3 else 67.)):
        m.box((.16,0.,0.),(.64,40.5,8.64),SLIT,.3,STEEL)
        m.plate(.64,rect(37.8,6.51,.93),BLACK)
        # Occluding ribs keep their spacing as the indicator moves.
        for i in range(-2,3):
            m.plate(2.31,rect(1.13,4.92,center=(5.74*i,0.)),SHADOW)
        for side in (-1,1):
            m.plate(.86,rect(1.,3.45,center=(side*17.96,0.)),NICKEL)
            wear(m,[(-23.,5.17*side),(23.,5.17*side)],509+side,n=5,x=.31,width=.57)


def lamp(m):
    """Flat leading edge, subtle bevel and broad diffuse white underside."""
    m.box((0.,16.8,0.),(.59,33.6,3.54),Surface('90ebe6',.18,.36,1.52,5),.23)
    with face(m,(0.,0.,0.)):
        m.plate(.34,rect(33.32,.87,center=(16.8,.89)),Surface('e6fff6',.19,.25,1.67,5))
        m.plate(.42,rect(1.54,4.41,center=(32.76,0.)),LIGHT)


def struts(m):
    """SURGE. A pair of narrow, sealed induction runners."""
    for side in (-1.,1.):
        with m.at(scale=(1.,side,1.)):
            m.box((.2,47.1,-.28),(12.,11.4,39.6),AZURE,1.87,LAGOON)
            m.box((-6.18,49.34,0.),(7.7,12.6,40.23),ANOD,1.83,ALLOY)
            with face(m,(-10.04,49.34,0.)):
                m.plate(.26,rect(10.43,36.14,1.7),SLIT)
                m.plate(.42,rect(5.2,29.,1.14),RUBBER)
                m.plate(.64,rect(2.89,24.54,.7),GLOW[0])
                for i in range(7):
                    m.plate(.82,rect(3.21,1.14,center=(0.,i*3.48-10.44)),LAPIS)
            for s in (-1,1):
                m.rod((-11.13,49.34+4.1*s,-14.),(-11.13,49.34+4.1*s,14.),1.08,NICKEL,9)
                m.box((-10.1,49.34,16.79*s),(6.1,10.94,4.93),LAPIS,.96,STEEL)
                with face(m,(-13.12,49.34,16.79*s)):
                    m.plate(.2,rect(6.52,2.1,.47),SLIT)
                    m.plate(.41,rect(3.31,1.35,.27),CERAMIC)
            for z in (-12.7,12.7):
                m.box((2.3,51.9,z),(8.2,6.11,4.4),C19,.78)
                with face(m,(2.3,55.01,z),(0,1,0)):
                    screw(m,0.,0.,1.72,ALLOY,.12,8,False)


def slider(m):
    for side in (-1.,1.):
        with m.at(scale=(1.,side,1.)):
            with face(m,(0.,49.34,0.)):
                m.box((0.,0.,0.),(5.2,11.35,14.81),SHADOW,1.34,STEEL)
                m.box((2.35,.45,.2),(2.18,8.48,12.08),AZURE,.81,CERAMIC)
                m.plate(3.69,rect(5.22,8.79,.74,center=(.52,.47)),RUBBER)
                m.plate(3.97,rect(2.92,6.87,.51,center=(.52,.47)),GLOW[0])
                m.plate(4.17,rect(.82,4.9,center=(.52,.47)),LIGHT)
                wear(m,[(-4.,-5.),(-4.,4.),(.0,5.)],315,n=3,x=3.65,width=.52)


def reservoirs(m):
    """BREAKER. Wing roots cast into the split pressure housing."""
    for s in (-1.,1.):
        with m.at(scale=(1.,s,1.)):
            m.box((1.3,48.,-15.5),(19.8,18.3,22.47),SUNSET,3.15,GATE)
            m.box((-5.7,52.3,-15.5),(9.5,15.87,18.1),ANOD,1.49)
            m.rod((-5.4,52.3,-15.5),(-12.99,52.3,-15.5),7.8,BRASS,16,bevel=.57)
            m.box((2.32,54.,6.),(14.8,8.57,24.19),RUBBER,2.16)
            m.box((1.17,56.9,7.19),(15.1,5.67,21.5),CERAMIC,1.73,NICKEL)
            with face(m,(1.17,59.78,7.19),(0.,1.,0.)):
                m.plate(.15,rect(8.35,14.86,1.1),SLIT)
                for j in range(3): m.plate(.31,rect(5.49,2.74,.5,center=(0.,(j-1)*4.11)),GLOW[1])


def wave(m,side):
    with m.at(scale=(1.,side,1.)):
        with face(m,(0.,0.,0.)):
            path=[(-5.,-.2),(-2.,-4.1),(2.1,-4.1),(5.5,-1.),(8.61,23.4),(7.7,31.2),
                  (4.11,35.35),(-1.41,35.35),(-4.33,30.9)]
            m.slab(path,6.1,ANOD,1.1,NICKEL)
            m.plate(3.24,[(-3.43,7.),(4.64,7.),(7.11,23.73),(6.33,29.3),
                            (3.15,33.5),(-.8,33.5),(-2.87,30.1)],SUNSET)
            m.plate(3.41,[(-2.79,11.),(3.72,11.),(5.67,24.3),(4.57,29.5),
                            (-.28,30.8),(-2.12,28.)],SLIT)
            for i in range(3):
                y=1.14+.27*i
                p=np.array([[-2.72,-.83],[-1.28,-1.98],[2.12,-.92],[2.71,1.42],
                            [-1.12,.76],[-2.57,1.18]])+(y,14.9+i*5.42)
                m.plate(3.62,p,GLOW[1])
                m.plate(3.74,rect(2.6,.68,center=(y-.1,14.57+i*5.42)),LIGHT)
            screw(m,1.04,31.79,1.65,STEEL,3.35,8,False)
            m.lathe([(2.17,7.21),(4.33,7.59),(5.94,6.66)],LAPIS,16)
            m.tube([(5.71,6.51),(6.35,6.3),(6.35,5.33),(5.44,5.12)],GATE,18)
            screw(m,0.,0.,4.51,ALLOY,6.14,12)
            wear(m,[(-3.6,6.),(-3.1,29.),(-.97,33.)],57,n=4,x=3.64,width=.59)


def crystal(m):
    """PRISM. A repeated register set over the moving gold annulus."""
    with face(m,(-80.45,47.41,-15.27)):
        m.box((-.15,.0,0.),(7.43,14.71,16.7),VIOLET,1.71,ALLOY)
        m.box((2.87,.0,.0),(3.68,12.7,14.81),ANOD,1.18,NICKEL)
        m.plate(4.99,rect(10.83,12.97,1.75),SLIT)
        m.plate(5.32,rect(6.81,.82,.22,center=(0.,-5.01)),replace(GLOW[2],glow=1.54))
    # Spun, engraved outer lip. The 39 mm inner rim remains clear.
    m.tube([(-77.42,52.02),(-76.31,52.46),(-75.48,53.35),(-73.16,55.31),
            (-74.11,55.44),(-75.99,53.96),(-77.52,53.06)][::-1],LAPIS,64)
    with face(m,(-77.97,0.,0.)):
        for base in (38.,126.,216.):
            a=np.radians(np.linspace(base,base+29.,22))
            stroke(m,np.column_stack((np.cos(a),np.sin(a)))*52.88,.5,ANOD,.28)
        for j in (-1,0,1):
            with m.at(rot=(j*3.6,0,0)):
                m.plate(.33,rect(1.27,1.84,.22,center=(-52.9,0.)),CERAMIC if j==0 else NICKEL)


def field(m):
    """VORTEX. A restrained three-lobe copper bearing around the field."""
    m.tube([(-5.12,45.45),(-6.48,46.6),(-6.48,49.27),(-4.92,50.43),
            (-3.38,49.99),(-3.38,45.56)],SHADOW,62)
    for j in (0,120,240):
        with m.at(rot=(j,0.,0.)):
            m.box((-2.22,0.,52.65),(10.1,16.2,9.89),OCEAN,1.97,ALLOY)
            m.box((-5.3,0.,54.71),(9.43,12.9,6.31),BRONZE,1.29,BRASS)
            with face(m,(-9.85,0.,54.73)):
                m.plate(.34,rect(8.48,3.07,.6),BLACK)
                m.plate(.57,rect(4.32,1.73,.27),GLOW[3])


def tide(m):
    m.tube([(3.55,45.69),(2.8,45.34),(.25,45.29),(-.41,46.22),(-.5,48.91),
            (.14,49.73),(2.56,49.73),(3.55,49.)],BRONZE,64)
    for j in (0,120,240):
        with m.at(rot=(j,0.,0.)):
            with face(m,(-.63,0.,0.)):
                p=np.radians(np.linspace(6.,96.,25))
                stroke(m,np.column_stack((np.cos(p),np.sin(p)))*47.74,1.66,SLIT,.18)
                t=np.radians(np.linspace(13.,89.,18))
                stroke(m,np.column_stack((np.cos(t),np.sin(t)))*47.74,1.1,GLOW[3],.38)
                for i in range(3):
                    with m.at(rot=(102.+i*5.5,0,0)):
                        m.plate(.25,rect(2.6,2.,.26,center=(47.67,0.)),CERAMIC if i==0 else ANOD)
            # A raised node crosses each bearing in its own protected track.
            m.box((-1.28,47.17,.0),(3.4,6.1,9.48),OCEAN,.94,ALLOY)
            with face(m,(-2.9,47.17,0.)):
                m.plate(.34,rect(4.17,6.5,.9),SLIT)
                m.plate(.56,rect(2.19,4.9,.63),GLOW[3])


def build(samples):
    for name,make in (('indicator',lamp),('surge_runner',slider),('breaker_wing_l',lambda m:wave(m,-1)),
                      ('breaker_wing_r',lambda m:wave(m,1)),('vortex_tide',tide)):
        m=Mesh()
        make(m)
        m.write(name,ao=0 if name=='indicator' else min(48,samples),reach=.022,weight=.43,close=True)


def still(m,k):
    if k==2:
        with m.at((-86.12,47.41,95.34),scale=(.445,)*3):
            figure(m,6)
        return
    x,y,z=PIVOTS[k]
    if k==1:
        for side in (-1,1):
            with m.at((x,y*side,z)):
                wave(m,side)
    else:
        with m.at((x,y,z)):
            (slider if k==0 else tide)(m)
    with m.at((-19.96,-16.8,75. if k==3 else 67.)):
        lamp(m)
