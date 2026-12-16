"""DART's gloved hand poses, cuff pieces and distant seated silhouettes.

The bar is a 44 mm cylinder whose center, axis and twist pivot in the
hand's local space match those of the close first-person pressure gloves.
"""
from pressure import (Mesh, PALETTES, CERAMIC, ARMOR, RUBBER, BELT, HARD, WHITE, NEOPRENE,
                      TRIM, C19, BLACK, STEEL, WEAVE, TIDE, VISOR, arm, stack)
from gloves import PLATE, PIPING, FLEX, PAD, PACIFIC
import numpy as np
from math import cos, sin


def hand(m):
    if not m.detail:
        m.body([(-20,25,30),(25,33,45,7,-1),(73,27,46,9,-2),
                (109,36,39,42,0),(117,24,28,52,1)], WEAVE, 6, power=.75)
        m.body([(5,5,21,-24,0),(27,9,38,-21,0),(74,8,36,-11,0)],PLATE,5)
        m.pipe([(19,17,28),(42,41,59),(58,81,47)],14,PAD,5)
        return
    m.body([(-18,24,31),(-4,28,35),(22,28,41,6,-1),(46,27,46,9,-2),
            (68,24,46,10,-1),(84,18,40,9,0),(94,7,28,11,0)],WEAVE,10,power=.73)
    m.body([(1,4,24,-24,0),(22,8,37,-22,-1),
            (53,9,39,-17,-1),(79,6,26,-11,1)],FLEX,8,power=.68)
    m.body([(12,5,20,-28,-1),(26,7,34,-26,-1),(50,7,30,-21,-1),
            (67,5,23,-15,2)],PLATE,8,power=.64)
    with m.at((35,-30,-1),(0,0,10)):
        m.box((0,0,0),(28,6,31),TRIM)
        m.box((1,-3,1),(23,3,26),PACIFIC)
        m.box((0,-5,2),(11,1,7),WHITE)
        m.box((0,-5,-7),(18,1,2),PIPING)
    for i,(x,z) in enumerate(((77,32),(82,10),(77,-11),(70,-31))):
        with m.at((x,-8,z),(0,0,19)):
            m.ball((0,0,0),(19,12,11),PAD,7,4,.72)
            m.box((2,-10,0),(18,7,12),PLATE)
            m.box((2,-14,0),(13,2,4),PIPING if i==0 else FLEX)
        angle=(-1.42,-1.31,-1.47,-1.81)[i]
        path=[(x-10,7,z)]
        for t in np.linspace(angle,angle+(2.34 if i==3 else 2.98),7):
            path.append((80+31*cos(t),61+31*sin(t),z*(.975-.013*t)-1))
        m.pipe(path,[12.6,11.4,11.3,11,10.8,10.5,9.3,6.6],WEAVE if i&1 else PAD,
               7,up=(0,0,1),power=.83)
    m.pipe([(10,13,16),(22,18,36),(34,31,53),(43,46,61),
            (48,66,61),(54,82,52),(63,88,36)],
           [17,16.3,14,13.7,13,12.5,8],WEAVE,8,up=(0,-1,0))
    m.pipe([(32,27,62),(42,43,72),(47,68,71)],6,HARD,6)


def seated(m,k):
    """Single instance beyond the distance at which finger motion reads."""
    shell,plate,light,palette=PALETTES[k]
    with m.at((-308,0,1013),(0,23,0)):
        stack(m,[(-88,78,105),(-44,113,160),(25,116,163),(243,117,166),
                 (428,126,185),(570,107,134)],BELT,8,power=.76)
        stack(m,[(48,122,168),(83,137,177),(106,127,171)],ARMOR,7,ends=False)
        stack(m,[(199,104,161),(309,134,193),(482,151,192),(572,122,138)],shell,8)
        stack(m,[(465,142,201),(536,129,196),(571,116,143)],plate,7)
        m.box((130,0,397),(79,212,198),shell)
        m.box((171,0,397),(29,106,108),C19)
        m.box((184,0,397),(12,61,72),WHITE)
        m.box((-163,0,371),(178,285,381),TRIM)
        m.box((-245,0,387),(47,258,314),shell)
        m.box((-264,0,399),(22,146,143),BLACK)
        m.box((-275,0,406),(13,81,89),WHITE)
        for side in (-1,1):
            m.ball((-159,143*side,396),(56,48,181),STEEL,6,4)
            m.ball((8,221*side,499),(94,93,99),CERAMIC,6,4)
    stack(m,[(1541,75,79,-62,0),(1590,124,110,-63,0),(1717,139,125,-61,0),
             (1792,103,105,-58,0),(1835,49,54,-58,0)],C19,8)
    stack(m,[(1628,122,111,-39,0),(1680,139,128,-32,0),
             (1750,128,112,-30,0)],VISOR.hue(palette[1]),8)
    stack(m,[(1742,136,121,-56,0),(1797,106,109,-58,0),
             (1839,51,55,-56,0)],plate,8)
    m.box((67,0,1607),(44,84,67),ARMOR)
    m.box((90,0,1610),(9,52,15),light)
    for side in (-1,1):
        m.pipe([(-311,123*side,1013),(-168,205*side,922),(54,269*side,811),
                (-68,239*side,625),(-157,216*side,462)],[99,90,72,81,57],WEAVE,7,up=(1,0,0))
        m.box((93,271*side,815),(81,134,119),ARMOR)
        with m.at((-154,216*side,464),(0,5,6*side)):
            m.box((53,0,-12),(278,132,126),RUBBER)
            m.box((-8,0,36),(123,134,83),HARD)
        elbow=(-94,440*side,1297)
        palm=(187,404*side,1191)
        m.pipe([(-107,213*side,1470),elbow,palm],[76,66,47],WEAVE,6,up=(0,1,0))
        m.rod(elbow,(59,421*side,1240),68,TIDE,6,r2=53)
        m.box(palm,(102,93,106),NEOPRENE)


def build(samples=48):
    for detail,suffix in ((1,''),(0,'_mid')):
        m=Mesh(detail)
        arm(m,fist=False)
        m.write('runner_wrist'+suffix,ao=min(samples,48),reach=.087,weight=.46)
        for side,letter in [(1,'l'),(-1,'r')]:
            m=Mesh(detail)
            with m.at(scale=(1,side,1)):
                hand(m)
            m.write('runner_palm_'+letter+suffix,ao=min(samples,48),reach=.044,weight=.57)
    for k in range(4):
        m=Mesh(0)
        seated(m,k)
        m.write('far_rider'+str(k),ao=min(samples,36),reach=.22,weight=.42)
