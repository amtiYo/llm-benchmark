"""Rechargeable flux pods, their induction cradle and visible energy path.

The pod is a single rigid piece around the X axis. The cage surrounds a
separate luminous reservoir whose length follows the charge animation.
"""
from markings import *
from gear import GLOW, BRASS

GOLD = Surface('f2b848',.31,.53)
CERAMIC = Surface('e1dfce',.35,.17)
SLEEVE = Surface('19262b',.26,.53)
ELECTRODE = Surface('cf8642',.27,.64)
ENERGY = Surface('fcdf87',.19,.25,3.8,5)
CORONA = Surface('fff3c8',.22,.21,6.8,5)
STREAM = Surface('64eaff',.17,.23,5.6,5)
PLASMA = Surface('affffb',.19,.18,12.,5)
FROST = Surface('3b6771',.23,.57,.27,5)


def socket(m,k):
    """Fixed socket inside the spring collar. Origin on the mounting plate."""
    m.lathe([(-1,32),(.6,30),(1.6,28.5)],BLACK,24)
    m.tube([(.2,29.3),(2,29.3),(2.6,28.7),(2.6,25.9),(1.2,25.4)],STEEL,28)
    m.tube([(1,23.6),(2.3,24.3),(2.3,21.7),(1,20.8)],GLOW[k],28)
    m.lathe([(1.2,18.3),(2.3,16),(2.4,11.8)],SLEEVE,22)
    m.tube([(1.5,15),(3,15),(3.8,13),(3.8,8.2),(1.2,7.6)],ELECTRODE,18)
    m.plate(2.51,orbit(8.7,8.7,16),ION)
    m.plate(2.59,orbit(4.5,4.5,12),LIGHT)
    for i in range(6):
        with m.at(rot=(60*i,0,0)):
            m.plate(2.79,rect(5,3.5,.7,center=(24.5,0)),CARBON)
            m.plate(2.93,rect(3.9,1.35,center=(24.6,0)),ELECTRODE)
            m.plate(2.94,[(16.7,0),(20.8,-2.5),(20.8,2.5)],CERAMIC)
            m.plate(3.92,rect(1.7,3.5,center=(10.9,0)),CORONA)


def pod(m,k,bearing):
    """A ribbed insulating collar and open electrode cage behind the fan."""
    with m.at((5,0,0)):
        bearing(m,k)
    m.lathe([(-15,23),(-11,27.3),(-7,28.2),(-2.6,30.1),
             (1.3,30.1),(3.7,28)],SLEEVE,24)
    m.tube([(-9,27),(-6.3,28.7),(-5.1,28.7),(-4.2,26.8)],GOLD,24)
    m.tube([(-3,28.7),(-1.4,30.7),(1.2,30.7),(2,29.8)],ANOD,24)
    m.tube([(-15.8,19.),(-15.5,23.1),(-12.4,25.),(-10.4,23.6)],STEEL,20)
    m.tube([(-16.9,20.4),(-15.7,21.5),(-15.1,21.6),(-14.,19.)],ENERGY,20)
    for i in range(18):
        with m.at(rot=(20*i,0,0)):
            m.plate(5.15,[(26.6,-2.),(29.3,-1.7),(29.3,1.7),(26.6,2.)],STEEL)
            m.box((-1.4,30.3,0),(6,2.4,4.6),CARBON,.71)
            if i%3==0:
                m.box((-2.2,31.5,0),(3.5,.9,2.35),CERAMIC)
    m.lathe([(-78,15.8),(-69,18.5),(-18,18.5),(-13,15.6)],FROST,20)
    m.tube([(-70,18),(-68,21),(-65,21.7),(-62,20),(-62,18)],ELECTRODE,20)
    m.lathe([(-81,13.8),(-77,20.7),(-71,22.4),(-66,22.4),(-66,18.8)],ANOD,20)
    m.tube([(-78.4,16),(-77.5,20.8),(-74.7,21.8),(-73.6,20.2)],BLACK,20)
    m.tube([(-74.5,21.),(-73.7,22.6),(-71.7,22.6),(-70.7,21.)],ENERGY,20)
    m.lathe([(-83,8.4),(-81.8,10.7),(-79,13.6)],CERAMIC,16)
    m.plate(-83.3,orbit(6.7,6.7,16),SLEEVE,-1)
    m.plate(-83.5,orbit(3.8,3.8,12),CORONA,-1)
    for i in range(4):
        with m.at(rot=(90*i+19.,0,0)):
            m.box((-39,20.6,0),(52,5.2,6.7),C19,1.2)
            m.box((-42.4,23.,0),(34.5,1.6,5),GOLD if i%2==0 else CERAMIC,.57)
            m.box((-59.3,21.,0),(8.2,6.1,8.3),STEEL,1.12)
            m.box((-21.3,21.,0),(9.3,5.8,9.1),STEEL,1.22)
            m.box((-49.,23.9,0),(7.1,1.25,2.4),INK)
            m.box((-71.2,20.9,0),(9.4,4.3,5.9),CARBON,1.1)
            with face(m,(-39,24.,0),(0,1,0),(1,0,0)):
                slash(m,0,5.5,4.5,INK,.08,w=.18)
        with m.at(rot=(90*i+64.,0,0)):
            m.pipe([(-62,17.9,-8),(-53,20.6,-4),(-40,21.1,0),(-25,20.7,5),(-15,18,8)],
                   .93,ELECTRODE,5,samples=6)


def capacity(m):
    """X at zero sits just under the collar. The glow flows toward the tip."""
    m.lathe([(-47.5,19.65),(-46,20.4),(-41,20.4),(-37,19.8),(-3,19.8),(0,18.)],
            ENERGY,20)
    m.tube([(-48,19.4),(-47.4,20.6),(-44.1,20.6),(-43.,20.)],CORONA,20)
    for i in range(6):
        with m.at(rot=(60*i,0,0)):
            m.box((-24,19.8,0),(43,1.2,3.3),CORONA)
            m.box((-15,19.3,0),(19,1.4,7.7),LIGHT)


def arc(m):
    """Two tapered, broken-pitch filaments with contacts exactly 100 mm apart."""
    for k in range(2):
        t=np.linspace(0,1,27)
        u=t*2*pi*(1.71 if k==0 else 1.24)+k*3.14
        r=(.5+.49*np.cos((t-.5)*2*pi))**.45*(8.1+2.7*np.sin(t*18.+k*3.))
        x=t*100
        y=np.cos(u)*r
        z=np.sin(u)*r
        p=np.stack((x,y,z),axis=-1)
        p[[0,-1],1:]=0.
        m.pipe(p,(1.18 if k==0 else .86)*(.8+.41*np.cos(t*11.)),PLASMA if k==0 else STREAM,5)
    for x in (0.,100.):
        m.ball((x,0,0),(5,4.8,4.6),PLASMA,8,4)
        m.arc((x,0,0),8.7,1.2,STREAM,0,360,14,4)


def energy():
    for name,build in [('capacity',capacity),('flux',arc)]:
        m=Mesh()
        build(m)
        m.write(name)
