"""Original pressure-sealed energy displays, in millimetres.

The high contrast numbers share ten small instanced meshes. Main digits
are 17.4 mm tall, the secondary register is 7.3 mm. The panel axes and
coordinates are shared with SuitPoses::Detail::FReadout.
"""
import numpy as np
from model import Mesh,Surface,rect,orbit,replace
from markings import face,stroke,text
from gear import GLOW,NAMES

SCREEN=(-149.,0.,49.)
SCREEN_NORMAL=(-.53,0.,.848)
GAUGE=(-165.4554,-21.6,44.3286)
SIZES=(30,8,6,4)
DIGIT=Surface('ddfafe',.26,.09,1.27,5)
WARN=Surface('ff511e',.31,.04,2.4,5)
GLASS=Surface('091424',.22,.19,.075,5)
EMPTY=Surface('30191d',.25,.12,.19,5)
SUBDUED=Surface('486c79',.37,.09,.59,5)
RECESS=Surface('192832',.31,.13,.14,5)
DUSK=Surface('0b141a',.42,.09,.12,5)


# The small line of numbers needs solid strokes at console resolution.
# The large forms use clipped shoulders and a shallow forward slant shared
# with the grade badge. Paths are inset by half the optical stroke width.
NUMERALS=(
    (((-4.45,-5.7),(-4.45,5.7),(-2.66,7.44),(2.66,7.44),(4.45,5.7),
      (4.45,-5.7),(2.66,-7.44),(-2.66,-7.44),(-4.45,-5.7)),),
    (((-3.65,4.62),(-1.32,7.44),(.92,7.44),(.92,-7.44)),((-3.41,-7.44),(3.74,-7.44))),
    (((-4.25,4.71),(-4.25,5.83),(-2.65,7.44),(2.84,7.44),(4.4,5.84),(4.4,2.52),
      (3.4,1.21),(-3.48,-2.14),(-4.39,-3.66),(-4.39,-7.44),(4.44,-7.44)),),
    (((-4.32,7.44),(2.62,7.44),(4.28,5.78),(4.28,1.78),(2.49,.07),(-.8,.07)),
     ((2.49,.07),(4.46,-1.78),(4.46,-5.66),(2.73,-7.44),(-4.36,-7.44))),
    (((-.96,7.44),(-4.42,-.07),(-4.42,-1.92),(4.56,-1.92)),((2.26,3.8),(2.26,-7.44))),
    (((4.17,7.44),(-4.18,7.44),(-4.18,1.1),(2.64,1.1),(4.4,-.64),(4.4,-5.58),
      (2.59,-7.44),(-4.31,-7.44)),),
    (((3.9,7.44),(-2.59,7.44),(-4.42,5.65),(-4.42,-5.67),(-2.65,-7.44),(2.58,-7.44),
      (4.42,-5.62),(4.42,-1.28),(2.65,.43),(-4.24,.43)),),
    (((-4.35,7.44),(4.35,7.44),(4.35,5.44),(-1.59,-7.06)),),
    (((-2.36,0.),(-4.19,1.76),(-4.19,5.73),(-2.56,7.44),(2.56,7.44),(4.19,5.73),
      (4.19,1.76),(2.36,0.),(4.44,-1.84),(4.44,-5.71),(2.59,-7.44),(-2.59,-7.44),
      (-4.44,-5.71),(-4.44,-1.84),(-2.36,0.)),((-2.36,0.),(2.36,0.))),
    (((-3.9,-7.44),(2.59,-7.44),(4.42,-5.65),(4.42,5.67),(2.65,7.44),(-2.58,7.44),
      (-4.42,5.62),(-4.42,1.28),(-2.65,-.43),(4.24,-.43)),)
)


def figure(m,n,ink=DIGIT):
    with face(m,(0,0,0)):
        for path in NUMERALS[n]:
            p=np.asarray(path,float).copy()
            p[:,0]=.927*p[:,0]+.063*p[:,1]
            stroke(m,p,2.26,ink)


def animated():
    for value in range(10):
        m=Mesh()
        figure(m,value)
        m.write('value'+str(value))
    m=Mesh()
    figure(m,0,WARN)
    m.write('value_low')


def logo(m,k,y,z,mat,x):
    """A signature waveform for each power system."""
    if k==0:
        m.plate(x,np.array([[-3.6,-.6],[-.55,3.94],[3.28,3.94],[.85,.88],
                            [3.76,.88],[-2.25,-4.37],[-.5,-.6]])+(y,z),mat)
    elif k==1:
        for i in [-1,0,1]:
            stroke(m,np.array([[-3.55,-.58],[0.,.54],[3.55,-.58]])+(y,z+2.55*i),1.25,mat,x)
    elif k==2:
        stroke(m,np.array([[-4.,-3.1],[0.,3.86],[4.,-3.1],[-4.,-3.1]])+(y,z),1.14,mat,x)
        m.plate(x,rect(11.,1.15,center=(y,z-1.06)),mat)
    else:
        for i in range(3):
            phi=(i*120+np.linspace(16.,119.,8))*np.pi/180.
            path=np.column_stack((np.cos(phi),np.sin(phi)))*np.linspace(4.03,1.97,len(phi))[:,None]
            stroke(m,path+(y,z),1.42,mat,x)
        m.plate(x,orbit(.97,.97,9,(y,z)),mat)


def reserve_mark(m,x,y,z,material,size=1.):
    for i in (-1.,0.,1.):
        q=((-3.9,-1.82),(-1.3,-1.82),(.05,1.82),(-2.55,1.82))
        m.plate(x,(np.array(q)+(1.93+i*3.54,0.))*size+(y,z),material)


def display(m,k):
    """Draw in the LCD plane. Leave the live register and power strip free."""
    hue=replace(GLOW[k],glow=1.27)
    ink=replace(GLOW[k],glow=.67)
    m.box((3.36,0,0),(1.2,52,47),GLASS,.5)
    # A thin keyline over a dark sealing compound. No small prose or tick
    # labels in the camera view. The side columns take the grade bezels.
    m.plate(4.09,rect(48.4,1.08,.24,center=(0.,9.85)),RECESS)
    m.plate(4.18,rect(10.43,1.08,.27,center=(-17.59,9.85)),hue)
    logo(m,k,-18.68,16.02,hue,4.49)
    text(m,NAMES[k],5.03,16.04,5.53 if k==1 else 6.03,hue,4.45,w=.625,bold=.188,
         tracking=.286 if k!=1 else .27,slant=.12)
    m.plate(4.18,rect(.82,17.29,.21,center=(5.31,-.92)),SUBDUED)
    reserve_mark(m,4.44,14.31,5.31,ink)
    # Separate all discrete capacities. SURGE uses a stripe per three units.
    n=10 if k==0 else SIZES[k]
    m.plate(4.13,rect(45.87,8.61,.91,center=(0,-16.43)),RECESS)
    m.plate(4.21,rect(44.,6.38,.54,center=(0,-16.43)),DUSK)
    for i in range(1,n):
        m.plate(5.43,rect(.78,5.64,center=(43.2*i/n-21.6,-16.43)),DUSK)


def still(m,k):
    """The assembled pickup has a full cell and an inactive reserve display."""
    with face(m,SCREEN,SCREEN_NORMAL):
        values=[3,0] if k==0 else [SIZES[k]]
        for j,n in enumerate(values):
            y=-9.36+(j-(len(values)-1)*.5)*13.74
            with m.at((4.73,y,-1.02),scale=(-1.,1.,1.)):
                figure(m,n)
        for y in (10.4,18.3):
            m.plate(4.71,rect(6.,1.2,center=(y,-3.6)),SUBDUED)


def bar(m,k):
    with face(m,(0,0,0),SCREEN_NORMAL):
        lamp=GLOW[k] if k>=0 else WARN
        m.box((0.,21.6,0.),(.64,43.2,5.22),replace(lamp,glow=1.74))
        m.box((.31,21.6,1.69),(.18,43.2,.89),DIGIT if k>=0 else replace(WARN,glow=3.4))


def alerts():
    animated()
    m=Mesh()
    bar(m,-1)
    m.write('cell_low')
    m=Mesh()
    with face(m,SCREEN,SCREEN_NORMAL):
        m.box((5.52,0.,-16.43),(.36,44.,7.14),EMPTY)
        # Diagonal warning and opposing horns stay visible off-axis.
        text(m,'EMPTY',0,-16.43,4.71,WARN,5.94,w=.691,bold=.208,slant=.12)
        for s in (-1.,1.):
            for y in (15.66,19.65):
                stroke(m,np.array([(1.17*s,1.87),(-.8*s,0.),(1.17*s,-1.87)])+(s*y,-16.43),1.26,WARN,5.93)
    m.write('cell_empty')
