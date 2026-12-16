"""Generate and validate the field uniform variants.

Default output is isolated in Saved/Tests/Suits/check/Field/art. Only
--publish promotes verified results to Content/Forge.
"""
import argparse
from dataclasses import dataclass
import shutil
import numpy as np

from model import (Mesh, Surface, CACHE, OUT, BLACK, C19, STEEL, NICKEL, ANOD,
                   ICE, INK, FLARE, HONEY, LCD, LAGOON, CARBON, orbit, rect, rotate)
from pressure import (stack, NEOPRENE, WEAVE, HARD, BELT, RIB,
                      REFLECT, AQUA, ORANGE, CLAY, TRIM, OAT,
                      CERAMIC, ARMOR, TIDE, RUBBER)
from markings import face, slash, tickrow, text, wear, stroke, code
import pressure
import helmets
from verify import inspect, read

STAGE = CACHE / 'check' / 'Field' / 'art'


def weather(mesh,k):
    """Sun-faded woven patches, rough salt on downward-facing surfaces,
    and soft polish across raised edges. Visors keep their own reflection.
    """
    p,t=mesh.arrays()
    masks=(p[:,11]!=5.)&(p[:,10]<.2)
    q=p[masks]
    x,y,z=q[:,:3].T
    nx,ny,nz=q[:,3:6].T
    streak=np.sin(38.*x+51.*y-31.*z+.94*k)
    grain=np.cos(237.*x-94.*y+122.*z+2.68*k)*np.cos(82.*x-63.*y-142.*z)
    edge=np.clip(.53+.54*nz+.21*nx,0.,1.)
    bleach=np.clip(.25+.23*edge+.37*streak+.27*grain,0.,1.)[:,None]
    pigment=q[:,12:]
    pigment*= (.918+.072*edge+.075*grain+.039*streak)[:,None]
    pigment+=bleach*np.array([6.7,6.3,4.4])[None,:]
    q[:,8]=np.clip(q[:,8]+.048*grain-.024*edge+.018*streak,.21,.81)
    q[:,6:8]*=np.where(q[:,11:12]==3.,1.43,1.18)
    p[masks]=q
    mesh.v=[p]
    mesh.t=[t]



@dataclass(frozen=True)
class Kit:
    shell: Surface
    strap: Surface
    hot: Surface
    canvas: Surface
    tag: Surface
    tool: str
    pack: str
    mark: str


GEAR = (
    Kit(Surface('dd5028',.43,.17),CERAMIC,AQUA,Surface('4d5d63',.58,.11,tex=3),HONEY,'line','roll','R'),
    Kit(Surface('247d87',.42,.21),Surface('abcac1',.46,.14),ORANGE,Surface('1d4346',.59,.08,tex=3),FLARE,'gauge','charts','N'),
    Kit(Surface('d29327',.43,.18),HARD,AQUA,Surface('60452f',.55,.09,tex=3),ICE,'rings','air','D'),
    Kit(Surface('4c5671',.46,.19),Surface('d1d2c8',.46,.17),ORANGE,Surface('393645',.62,.08,tex=3),LAGOON,'chart','harness','A'),
    Kit(Surface('a53928',.48,.13),Surface('d6c6a9',.44,.15),ORANGE,Surface('7a4137',.56,.12,tex=3),ICE,'patch','roll','M'),
    Kit(Surface('48776d',.48,.13),Surface('a49b76',.49,.18),AQUA,Surface('50503e',.65,.05,tex=3),HONEY,'radio','relay','F'),
    Kit(Surface('ddb639',.42,.15),Surface('9c432b',.42,.15),AQUA,Surface('966126',.57,.14,tex=3),ICE,'beacon','hood','S'),
    Kit(Surface('754c65',.47,.14),Surface('becac4',.43,.19),AQUA,Surface('463344',.59,.08,tex=3),REFLECT,'scanner','drum','V'),
)


def dye(m,rules):
    """Match material IDs before AO and preserve the original bevel contrast."""
    a,t=m.arrays()
    initial=a[:,8:].copy()
    for old,new in rules:
        for ratio in (1.,1.11,1.12):
            matches=np.all(np.abs(initial-np.asarray(old.tint(ratio).vertex))<.0001,axis=1)
            a[matches,8:]=new.tint(ratio).vertex
    m.v=[a]
    m.t=[t]


def tubing(m,h,side):
    if not m.detail:return
    with m.at(scale=(1,side,1)):
        line=[(-91,126,526),(-53,147,578),(46,156,593),(138,163,553),
              (175,165,470),(181,159,394),(169,143,356)]
        m.pipe(line,8.5,CARBON,6,samples=12)
        m.pipe([(62,156,592),(94,160,579),(113,162,568)],10.7,h.tag,6,samples=4)
        m.pipe([(115,162,567),(122,162,563),(139,164,554)],9.4,REFLECT,6)
        m.box((175,146,365),(28,31,43),BELT,5)
        m.box((190,146,365),(8,19,21),ANOD,2)


def ring(m,y,z,h,depth=195,r=23):
    with face(m,(depth,y,z),(1,0,0)):
        m.arc((.0,0,0),r,4.7,NICKEL,-27,236,10,5)
        m.rod((0,-.824*r,-.458*r),(0,.944*r,-.458*r),4.8,STEEL,6)
        m.box((-8,0,-.54*r),(29,r*.93,26),h.canvas,4)
        m.plate(6.6,rect(r*.62,8),h.shell)


def tools(m,h):
    """Chest packs occupy the left outer rail, keeping both digit pads clear."""
    d=m.detail
    y=-114
    # A textile placket behind the visible kit. Four sizes of field pouch.
    large=h.tool in ('radio','chart','patch')
    z=350 if large else 357
    m.box((177,y,z),(35,88 if large else 76,133 if large else 94),h.canvas,9 if d else 0)
    if h.tool=='line':
        if d:
            for i in range(3):
                with face(m,(194+8*i,y,z+1),(1,0,0)):
                    m.arc((0,0,0),32-i*1.3,5.6,h.tag,n=13,w=5)
            m.box((203,y,z+24),(35,19,38),BELT,4)
            m.box((216,y,z+24),(13,22,18),STEEL,3)
            m.pipe([(203,y-15,z-8),(211,y+15,z-30),(198,y+32,z-55),
                    (181,y+23,z-89),(168,y,z-81)],5.4,h.tag,6,samples=9)
            ring(m,y,z-84,h,175,21)
        else:
            m.rod((189,y,z),(211,y,z),33,h.tag,8)
            m.rod((211,y,z),(213,y,z),22,BLACK,8)
    elif h.tool in ('gauge','scanner'):
        square=h.tool=='scanner'
        m.rod((187,y,z),(209,y,z),39,HARD,16 if d else 7,35)
        if d:
            with face(m,(209,y,z),(1,0,0)):
                m.rod((-3.,0,0),(7,0,0),32,STEEL,14,30,bevel=2)
                m.plate(7.23,orbit(26,26,17),LCD)
                if square:
                    m.plate(7.44,orbit(17,17,13),h.hot)
                    m.plate(7.6,orbit(13,13,13),TRIM)
                    m.plate(7.81,rect(11,11,2),h.tag)
                else:
                    for j in range(12):
                        m.plate(7.51,rotate(rect(3.2 if j%3==0 else 1.8,5.3,center=(0,21)),30*j),
                                h.tag if j%3==0 else NICKEL)
                    m.plate(7.77,rotate([(-3,-8),(3,-8),(1.2,21),(-1.2,21)],-32),h.hot)
                    m.plate(7.91,orbit(4,4,8),STEEL)
            m.rod((181,y+16,z-46),(186,y+16,z-69),11,C19,9)
            m.pipe([(181,y+16,z-63),(170,y+22,258),(146,y+7,213)],6.2,BELT,6,samples=7)
            m.box((146,y+7,211),(25,28,47),ANOD,5)
        else: m.label(orbit(24,24,7,(y,z)),210,LCD,face='yz')
    elif h.tool=='rings':
        m.box((193,y,z),(19,56,89),TRIM,5 if d else 0)
        if d:
            for j in range(2):
                ring(m,y,z+27-62*j,h,211,22)
            m.box((182,y,284),(23,57,15),h.tag,3)
        else: m.box((205,y,z),(11,43,76),STEEL)
    elif h.tool in ('chart','patch'):
        m.box((196,y,z),(28,86,111),h.tag if h.tool=='patch' else HARD,9 if d else 0)
        with face(m,(210.3,y,z),(1,0,0)):
            if h.tool=='patch':
                m.plate(.2,rect(68,62,7),h.shell)
                stroke(m,[(-27,1),(-14,1),(-8,14),(0,-14),(9,9),(16,1),(29,1)],
                       5.3,REFLECT,.5)
                if d: text(m,'AID',0,-39,9,h.canvas,.2)
            else:
                m.plate(.22,rect(69,91,5),h.strap)
                if d:
                    for i in range(-2,3):
                        m.plate(.47,rect(1.7,79,center=(i*12.,0.)),ANOD)
                        m.plate(.47,rect(61,1.7,center=(0.,i*17.)),ANOD)
                    stroke(m,[(-13,-37),(-4,-21),(-11,-1),(17,11),(22,18),(11,37)],4.2,h.shell,.84)
                    m.plate(.96,orbit(5,5,7,(18,11)),h.hot)
                    m.box((1,0,41),(7,56,9),C19,2)
                    m.box((1,0,-41),(7,56,9),C19,2)
    elif h.tool=='radio':
        m.box((195,y,z+6),(32,76,108),TRIM,7 if d else 0)
        m.rod((196,y-22,z+50),(197,y-26,z+151),5.4,BLACK,6 if d else 4,3.8)
        m.rod((197,y-26,z+143),(197,y-26,z+156),4.6,h.tag,6 if d else 4)
        with face(m,(211.4,y,z),(1,0,0)):
            m.plate(.22,rect(56,24,3,center=(0,34)),LCD)
            if d:
                text(m,'84',-12,34,14,h.hot,.7,w=.69)
                tickrow(m,13,34,16,6.,4,h.strap,.65)
                for i in range(5): m.plate(.4,rect(45,4.5,center=(0,5-i*8)),RIB)
                m.box((1,0,-37),(7,65,21),h.canvas,3)
                for k in (-1,1):
                    m.rod((-7,k*19,51),(-7,k*19,70),9.2,ANOD,7)
                wear(m,rect(62,92,8,center=(0,6)),808,n=7,width=1.75)
    elif h.tool=='beacon':
        with face(m,(184,y,z),(1,0,0)):
            shape=[(-42,-17),(-21,32),(0,49),(21,32),(42,-17),(38,-38),(0,-50),(-38,-38)]
            m.slab(shape,29,h.canvas,6 if d else 0)
            m.plate(15.,[(-33,-23),(0,37),(33,-23)],h.tag)
            m.plate(15.3,[(-23,-17),(0,24),(23,-17)],h.shell)
            if d:
                stroke(m,[(-13,-10),(0,12),(13,-10)],4,h.hot,15.7)
                m.rod((-7,-16,27),(-14,-16,65),7.4,HARD,6)
                m.rod((-7,16,27),(-14,16,65),7.4,HARD,6)
    if not d:return
    # Small inspection tag, bar code and bound edge below the bib.
    with face(m,(178.4,0,317),(1,0,0)):
        m.plate(.28,rect(92,30,3),TRIM)
        m.plate(.49,rect(27,22,2,center=(-28,0)),h.tag)
        text(m,h.mark,-28,0,14,INK,.77,w=.74)
        code(m,12,0,11,36,195,REFLECT,.82)
        m.plate(.91,rect(6,14,center=(37,0)),h.shell)
        wear(m,rect(84,26,3),128,n=5,width=1.8,x=.56)
    with face(m,(178.4,0,472),(1,0,0)):
        m.plate(.49,rect(92,13,2),h.strap)
        m.plate(.69,rect(33,14,center=(22,0)),h.shell)
        tickrow(m,-11,0,21,5,5,HARD,.92)
    # Opposite waist seam and weatherproof retention loop.
    m.box((145,75,210),(33,75,48),h.canvas,8)
    m.box((161,75,210),(14,63,29),TRIM,5)
    m.box((168,74,210),(8,42,12),NICKEL,2)
    if h.tool in ('patch','scanner','line','radio'):
        ring(m,104,300,h,180,18)
    if h.tool in ('chart','radio','scanner','rings'):
        tubing(m,h,-1)
    else:
        tubing(m,h,1)


def pack(m,h,k):
    d=m.detail
    if h.pack=='roll':
        # Transversely lashed waterproof bedroll. Spiral stitching on the cut ends.
        x,z=-204,573 if k==0 else 559
        m.rod((x,-182,z),(x,182,z),49,h.strap if k==4 else h.canvas,12 if d else 7,52,
              bevel=7 if d else 0)
        for side in (-1,1):
            m.rod((x,side*97,z),(x,side*124,z),54,BELT,10 if d else 6)
            if d:
                with face(m,(x,side*182,z),(0,side,0)):
                    for r in (38,27,15): m.plate(.21+(38-r)*.017,orbit(r,r,12),h.canvas if r!=27 else h.strap)
                    m.arc((1,0,0),35,2.1,TRIM,14,308,10,4)
                m.box((-259,side*111,z),(14,36,31),ANOD,5)
                m.box((-267,side*111,z),(6,21,17),TRIM,2)
    elif h.pack=='charts':
        m.box((-240,0,536),(67,278,98),h.canvas,13 if d else 0)
        if d:
            m.box((-272,0,543),(21,248,53),h.strap,6)
            for s in (-1,1):
                m.box((-281,97*s,538),(13,27,73),TRIM,4)
                m.box((-289,97*s,525),(7,19,17),NICKEL,2)
            with face(m,(-283,0,542)):
                text(m,'N',0,0,29,HARD,.4)
                stroke(m,[(-62,0),(-29,0),(-21,7)],3.3,TRIM,.38)
                stroke(m,[(26,7),(33,0),(62,0)],3.3,TRIM,.38)
    elif h.pack=='air':
        for s in (-1,1):
            m.rod((-210,145*s,274),(-210,145*s,552),41,h.strap,12 if d else 6,37)
            m.rod((-210,145*s,550),(-208,145*s,583),37,h.shell,10 if d else 6,21)
            if d:
                for z in (323,505):
                    m.rod((-210,145*s,z-11),(-210,145*s,z+11),43,BELT,9)
                m.rod((-210,145*s,574),(-210,145*s,603),16,STEEL,8)
                m.pipe([(-210,145*s,586),(-202,129*s,616),(-163,118*s,595),(-113,134*s,549)],
                       7.3,BLACK,6,samples=7)
    elif h.pack=='harness':
        m.box((-213,0,542),(92,295,75),h.strap,14 if d else 0)
        if d:
            for side in (-1,1):
                m.pipe([(-169,side*119,577),(-249,side*113,572),(-265,side*82,516),
                        (-274,side*71,468)],15,BELT,6,flat=.38)
                m.box((-270,side*89,532),(24,38,28),ANOD,5)
                m.box((-277,side*89,532),(16,27,16),C19,3)
            m.box((-259,0,547),(17,89,29),h.canvas,6)
            with face(m,(-268,0,547)): slash(m,0,0,19,h.hot,.32)
    elif h.pack=='relay':
        m.box((-213,-107,527),(91,88,157),h.canvas,9 if d else 0)
        m.rod((-208,-125,579),(-224,-131,687),13,TRIM,8 if d else 5,8)
        m.rod((-223,-131,681),(-229,-133,791),5,HARD,7 if d else 4,4)
        m.rod((-229,-133,774),(-229,-133,791),6,h.tag,7 if d else 4)
        if d:
            m.box((-261,-109,557),(13,62,52),C19,5)
            with face(m,(-268,-109,557)):
                tickrow(m,0,0,44,21,5,h.strap,.5)
                m.plate(.59,rect(7,7,center=(-14,-15)),h.hot)
            m.pipe([(-234,-105,598),(-205,-54,626),(-163,-44,590),
                    (-164,-20,569)],8,HARD,7,samples=9)
    elif h.pack=='hood':
        # Compressed folded cowl. Soft irregular cross sections break
        # the hard line between collar and pack.
        path=[(79,-138,551),(-23,-161,553),(-122,-154,574),
              (-166,-82,591),(-165,44,594),(-132,138,566),
              (-52,155,552),(54,156,562)]
        m.pipe(path,[19,36,44,55,49,44,36,21],h.canvas,8 if d else 5,
               samples=15 if d else 0,power=.76,flat=.82)
        if d:
            p=np.asarray(path)+(-6,0,19)
            m.pipe(p,[11,21,32,36,37,29,21,10],h.shell,7,samples=14)
            m.pipe(p+(10,0,24),6.1,h.strap,5,samples=18)
    elif h.pack=='drum':
        m.rod((-220,-126,536),(-220,126,536),58,h.canvas,12 if d else 7)
        for s in (-1,1):
            m.rod((-220,113*s,536),(-220,134*s,536),60,h.strap,12 if d else 7)
            if d:
                with face(m,(-220,134*s,536),(0,s,0)):
                    m.plate(.3,orbit(48,48,13),HARD)
                    m.plate(.6,orbit(25,25,11),TRIM)
                    slash(m,0,0,24,h.tag,.93)
            if d:
                for j in range(2):
                    y=s*(41+27*j)
                    m.rod((-220,y-9,536),(-220,y+9,536),59,BELT,10)
    if not d: return
    with face(m,(-281.5,0,326)):
        m.plate(.28,rect(77,8),h.tag)


def vest(m,k):
    h=GEAR[k]
    pressure.harness(m,k,kit=(h.shell,h.strap,h.hot,None))
    dye(m,[(RIB,h.canvas),(pressure.MESH,h.canvas.tint(.87))])
    tools(m,h)
    pack(m,h,k)



def shoulder(m,k):
    """Three additional shell profiles. Sleeve and elbow match the common
    308 mm upper segment. Both sides carry the same rank insignia.
    """
    d=m.detail
    h=GEAR[k]
    shell=h.shell if k!=3 else Surface('697783',.46,.21)
    ring=h.tag if k!=1 else h.strap
    n=14 if d else 8
    stack(m,[(-347,38,38),(-322,61,57),(-298,62,58),(-265,62,54),(-229,71,63),
             (-181,75,66,8,0),(-129,80,73,3,0),(-81,87,76),(-27,83,85),(33,69,71),(68,47,45)],
          WEAVE,n)
    stack(m,[(-253,64,61),(-243,72,65),(-215,76,68),(-209,72,62)],
          BELT,12 if d else 8,power=.73,ends=False)
    stack(m,[(-129,79,73),(-110,92,84),(-64,96,98),(-6,91,92),(48,71,77),(72,32,31)],
          TRIM,n,power=.77,ends=False)
    if k==1:
        stack(m,[(-94,92,93),(-87,99,96),(-5,99,101),(49,89,91),(79,55,47),(84,29,25)],
              shell,n,power=.72)
        stack(m,[(-87,97,96),(-78,101,99),(-66,99,98)],ring,n,ends=False,power=.72)
    elif k==2:
        stack(m,[(-111,83,85),(-90,98,96),(-19,104,104),(45,91,95),(68,72,65),(77,45,43)],
              shell,n,power=.69)
        stack(m,[(-79,95,96),(-75,101,101),(-45,103,103),(-42,98,96)],
              TRIM,n,power=.68,ends=False)
    elif k==3:
        stack(m,[(-83,88,87),(-72,98,99),(-16,99,103),(31,88,92),(65,66,62),(77,32,31)],
              shell,n,power=.79)
        stack(m,[(-118,85,78),(-97,98,93),(-86,95,93)],h.shell,n,power=.74,ends=False)
    if not d:return
    for i in range(3):
        z=-294+i*16
        stack(m,[(z,62,58),(z+6,66,61),(z+12,63,59)],NEOPRENE,10,ends=False)
    stack(m,[(-187,73,69),(-181,78,73),(-160,79,72),(-152,75,70)],h.canvas,12,power=.75,ends=False)
    stack(m,[(-154,81,73),(-147,81,74),(-142,74,68)],h.strap,12,ends=False)
    # A broad webbing path wraps around the anterior shell lip.
    m.box((87,0,-103),(24,75,53),h.canvas,7)
    m.box((98,0,-101),(11,49,32),TRIM,5)
    m.box((103,0,-105),(7,31,11),STEEL,2)
    m.box((-52,0,-292),(41,86,80),TRIM,12)
    for side in (-1,1):
        with m.at(scale=(1,side,1)):
            if k==1:
                shape=rect(103,78,13,center=(3,0))
                m.panel(shape,-97,25,HARD,5)
                with face(m,(0,-109.9,0),(0,-1,0)):
                    m.plate(.33,rect(81,58,8),TRIM)
                    # Painted survey wave, with a compass pip above it.
                    stroke(m,[(-31,-4),(-16,1),(-1,-5),(15,0),(27,-3)],6,ICE,.6)
                    stroke(m,[(-31,-15),(-16,-10),(-1,-16),(15,-11),(27,-14)],4,h.shell,.6)
                    m.plate(.71,orbit(8,8,9,center=(11,14)),h.tag)
                    wear(m,rect(87,61,8),615+side,width=2.)
            elif k==2:
                m.panel([(-52,-17),(-54,28),(-15,46),(31,41),(62,14),(55,-29),
                         (12,-57),(-12,-54)],-100,29,TRIM,6)
                with face(m,(0,-114.9,0),(0,-1,0)):
                    m.plate(.25,orbit(34,34,8),HARD)
                    m.plate(.52,orbit(26,26,8),TRIM)
                    for i in range(3):
                        center=(0,12.-i*12)
                        m.plate(.81,rotate(rect(28+i*3,6,center=center),-16),h.shell if i!=0 else ICE)
                    for sign in (-1,1):
                        m.plate(.6,orbit(4,4,6,(39*sign,0)),STEEL)
            else:
                outline=[(-73,-20),(-54,23),(-31,45),(21,33),(54,8),(67,-39),(29,-57),(-26,-55)]
                m.panel(outline,-95,30,h.shell,6)
                with face(m,(0,-110.3,0),(0,-1,0)):
                    stroke(m,[(-44,2),(-9,-16),(35,5)],8,ring,.37)
                    stroke(m,[(-38,17),(-9,2),(31,19)],5,ring,.46)
                    m.plate(.6,rect(28,6,center=(-6,-34)),h.strap)
                    wear(m,rect(87,50,9),415+side,width=2.,x=.4)
            m.box((9,-68,-171),(72,24,51),h.canvas,5)
            m.box((8,-76,-172),(61,15,34),TRIM,4)
            m.box((5,-85,-171),(37,4,10),ring)
            m.rod((-14,-51,-232),(-12,-74,-234),15,ANOD,9)


def forearm(m,k):
    pressure.arm(m)
    h=GEAR[k]
    if m.detail:
        # Keep the sleeve below a continuous raised cuff at the elbow.
        stack(m,[(-78,66,61,-4,0),(-68,71,65,-4,0),(-43,72,64,-5,0),(-27,63,59,-5,0)],
              TRIM,12,power=.71,ends=False)
        stack(m,[(-67,71,65,-5,0),(-62,73,66,-5,0),(-58,72,65,-5,0)],
              ANOD,12,power=.74,ends=False)
        m.box((-64,0,-127),(27,75,64),TRIM,7)
        m.box((-77,0,-122),(12,57,31),HARD,4)
        with face(m,(-83.4,0,-122)):
            tickrow(m,0,0,33,9,4,h.strap,.33)
    if k==1:
        dye(m,[(TIDE,Surface('28656e',.39,.24)),(ARMOR,h.strap)])
    elif k==2:
        dye(m,[(TIDE,h.shell.tint(.82)),(CLAY,ICE),(HARD,Surface('625449',.39,.23))])
    else:
        dye(m,[(TIDE,h.shell),(CLAY,h.strap),(ARMOR,h.canvas.tint(1.33))])



def trousers(m,k):
    pressure.thigh(m)
    fabric=Surface('53554a',.67,.08,tex=3,scale=1.5)
    patch=Surface('787461',.51,.18)
    if k:
        dye(m,[(pressure.CLOTH,fabric),(RIB,fabric),(HARD,patch),(ARMOR,patch.tint(.86))])
    if not m.detail:return
    # Protective edging and shallow scuffs on the protruding knee shell.
    with face(m,(106,0,-433),(1.,0.,0.)):
        wear(m,[(-27,22),(-17,28),(23,27),(31,13),(27,-18),(16,-32),(-11,-37)],
             414+k,x=.19,n=13,width=2.1)
        if k:
            m.plate(.75,rect(31,4,center=(0,-28)),ICE)
            m.plate(.86,rect(11,5,center=(22,-28)),HONEY)
    with face(m,(118,0,-173),(1.,0.,0.)):
        wear(m,[(-34,-32),(-29,21),(-12,46),(26,45),(27,19),(11,-35)],
             672+k,x=.22,n=10,width=2.8)
        m.plate(.44,rect(42,8,2,center=(-1,38)),TRIM)
        tickrow(m,0,38,27,3,7,patch if k else RIB,.78)
        m.plate(.52,rotate(rect(25,5,center=(-3,-40)),12,(-3,-40)),HONEY if k else ANOD)
    for s in (-1,1):
        with m.at(scale=(1,s,1)):
            with face(m,(-1,-111,-202),(0,-1,0)):
                m.plate(.27,rect(49,33,4),BELT)
                if k:
                    stroke(m,[(-18,10),(-1,-5),(17,11)],3.7,patch,.54)
                else:
                    slash(m,-2,0,16,ANOD,.67)
            if k:
                m.box((-1,-103,-130),(45,39,12),TRIM,3)
                m.box((-3,-120,-130),(32,7,7),OAT,2)
    if k:
        stack(m,[(-318,79,72),(-307,83,78),(-299,81,76)],BELT,12,ends=False)
        stack(m,[(-313,83,78),(-308,83,79)],patch,12,ends=False)
        m.box((-85,5,-175),(26,109,66),BELT,7)
        m.box((-97,5,-165),(11,83,29),patch,4)


def calf(m,k):
    pressure.shin(m)
    if k:
        dye(m,[(pressure.CLOTH,Surface('56574c',.66,.08,tex=3,scale=1.5)),
               (HARD,Surface('535644',.45,.29)),(ARMOR,Surface('757363',.43,.2)),(OAT,BELT)])
    if not m.detail:return
    with face(m,(81.1,0,-188),(1,0,0)):
        wear(m,[(-21,32),(-9,69),(21,66),(16,28),(14,-40),(2,-66)],
             237+13*k,x=.24,n=8,width=2.3)
        if k:
            m.plate(.3,rect(24,7,center=(0,-55)),HONEY)
    m.box((-79,0,-153),(28,57,79),TRIM,8)
    m.box((-94,0,-147),(8,46,22),ANOD,3)
    with face(m,(-98.4,0,-147)):
        m.plate(.24,rect(34,8),OAT if k else RIB)


def travel(m,k):
    """Single upper silhouette for the 105 to 180 metre band."""
    h=GEAR[k]
    shell=h.shell
    cap=[CERAMIC,shell,shell,Surface('697783',.45,.19)][k]
    stack(m,[(-76,98,134),(39,113,168),(219,118,148),(427,157,200),
             (524,128,201),(590,91,119)],WEAVE,7,power=.72)
    stack(m,[(219,119,157),(322,165,191),(513,162,200),(561,116,132)],
          shell,7,power=.73,ends=False)
    m.box((137,0,397),(73,225,199),shell)
    m.box((178,0,399),(18,129,117),TRIM)
    m.box((188,0,407),(8,73,53),ICE)
    m.box((-161,0,364),(159,288,401),C19)
    m.box((-232,0,371),(43,248,303),shell)
    m.box((-259,0,403),(18,137,123),TRIM)
    m.box((-272,0,407),(8,74,60),ICE)
    m.box((0,0,69),(227,333,122),BELT)
    with m.at((10,0,594),(0,-10,-6)):
        stack(m,[(-40,86,86),(32,118,107),(163,111,113),(240,101,93),(281,47,45)],
              TRIM,7)
        visor=Surface(('be894d','5eafc9','cba059','996d88')[k],.23,.54,.04,5)
        stack(m,[(77,109,115,31,0),(108,142,132,18,0),(191,135,128,22,0),(211,122,118,19,0)],
              visor,8,ends=False)
        stack(m,[(197,124,119),(252,101,93),(289,47,45)],h.strap,7,ends=True)
    for side in (-1,1):
        shoulder=(9,206*side,490)
        elbow=(168,-184,273) if side<0 else (118,266,244)
        hand=(434,-36,509) if side<0 else (239,115,461)
        m.pipe([shoulder,elbow,hand],[84,69,55],WEAVE,6,up=(1,0,0))
        m.box(hand,(109,84,108),RUBBER)
        with m.at(shoulder):
            stack(m,[(-83,74,73),(3,103,103),(73,84,77),(93,49,44)],cap,6)
    # A compact emitter silhouette merges into the bracing forearms.
    with m.at((325,51,552),(0,-12,-8)):
        m.box((1,0,0),(461,121,99),TRIM)
        m.box((102,0,9),(190,126,112),OAT)
        m.rod((179,0,13),(347,0,13),43,HARD,6,32)


def stride(m):
    """A common leg with a readable break at the knee, fused to its boot."""
    m.pipe([(0,0,9),(31,0,-202),(74,0,-412),(41,0,-585),(0,0,-824)],
           [102,97,74,83,51],WEAVE,7,up=(1,0,0))
    m.box((116,0,-407),(85,126,122),ANOD)
    m.box((41,0,-846),(264,127,116),RUBBER)
    m.box((18,0,-778),(123,119,82),TRIM)


def piece(name,creator,k,samples,target):
    budget={}
    for d,suffix in ((0,'_mid'),(1,'')):
        m=Mesh(d)
        # Leave space for the adjacent seat during the stand transition.
        width=.947 if name=='upper' and k==2 else 1.
        with m.at(scale=(1,width,1)):
            creator(m,k)
        weather(m,k)
        group='' if k==0 and name in ('arm','thigh','shin') else str(k)
        path=m.write('runner_'+name+group+suffix,ao=samples,reach=.08,weight=.5,target=target)
        nv,nt,errors=inspect(path)
        if errors: raise ValueError(f'{path.stem} {errors}')
        budget[d]=(path,nv,nt)
    if budget[0][2]>=budget[1][2]: raise ValueError(f'{name}{k} high detail is smaller than mid')
    return [entry[0] for entry in budget.values()]


def validate(paths):
    limits={'helmet':(6000,1030),'torso':(7800,1250),'upper':(1700,460),
            'arm':(2200,430),'thigh':(1840,260),'shin':(1160,280)}
    for path in paths:
        name=path.stem
        _,nt,errors=inspect(path)
        if errors: raise ValueError(f'{name} {errors}')
        v=read(path)[0]
        if name.startswith('suit_far_'):
            if nt>(110 if name.endswith('_stride') else 625):
                raise ValueError(f'{name} exceeds distant mesh budget')
            continue
        category=name.removeprefix('suit_runner_').removesuffix('_mid').rstrip('0123456789')
        budget=limits[category][int(name.endswith('_mid'))]
        if nt>budget: raise ValueError(f'{name} has {nt} triangles, limit is {budget}')
        if category=='helmet':
            if (v[:,2].max()>.318 or np.abs(v[:,1]).max()>.173 or v[:,0].max()>.191
                    or v[:,2].min()>-.025):
                raise ValueError(f'{name} exceeds the collar or cabin envelope')
        if category=='torso':
            # Leave both digit stencils completely clear of accessories.
            center=(np.abs(v[:,1])<.045)&(np.abs(v[:,2]-.406)<.024)
            if np.any((v[:,0]>.1862)&center) or np.any((v[:,0]<-.2764)&center):
                raise ValueError(f'{name} intersects a number pad')
            if np.abs(v[:,1]).max()>.213 or v[:,0].min()<-.296:
                raise ValueError(f'{name} exceeds the seatback envelope')


def build(samples=48,publish=False,section='all'):
    STAGE.mkdir(exist_ok=True,parents=True)
    made=[]
    if section in ('all','helmets'):
        for k in range(8):
            made+=piece('helmet',helmets.build,k,samples,STAGE)
    if section in ('all','vests'):
        for k in range(8):
            made+=piece('torso',vest,k,samples,STAGE)
    if section in ('all','arms'):
        for k in range(4):
            if k: made+=piece('upper',shoulder,k,samples,STAGE)
            made+=piece('arm',forearm,k,samples,STAGE)
    if section in ('all','legs'):
        for k in range(2):
            made+=piece('thigh',trousers,k,samples,STAGE)
            made+=piece('shin',calf,k,samples,STAGE)
    if section in ('all','travel'):
        m=Mesh(0)
        stride(m)
        made.append(m.write('far_stride',ao=min(36,samples),reach=.18,weight=.4,target=STAGE))
        for k in range(4):
            m=Mesh(0)
            travel(m,k)
            made.append(m.write('far_travel'+str(k),ao=min(36,samples),reach=.18,weight=.4,target=STAGE))
    validate(made)
    total=sum(p.stat().st_size for p in made)
    if publish:
        for p in made:
            destination=OUT/p.name
            if destination.exists() and destination.read_bytes()==p.read_bytes():
                continue
            temp=p.with_suffix('.promote')
            shutil.copyfile(p,temp)
            temp.replace(destination)
    print(f'{"Published" if publish else "Staged"} {len(made)} models, {total/1e6:.2f} MB')
    return made


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--samples',type=int,default=48)
    parser.add_argument('--publish',action='store_true')
    parser.add_argument('--section',choices=['all','helmets','vests','arms','legs','travel'],default='all')
    build(**vars(parser.parse_args()))
