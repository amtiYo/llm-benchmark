"""Upgrade trims for the operator's active instrument."""
from instruments import SCREEN, SCREEN_NORMAL
from markings import *
import patina


def plating(m,level):
    ion = level == 1
    metal = Surface('586eca' if ion else 'dd972d',.25,.67)
    edge = Surface('abbefe' if ion else 'ffdb8d',.22,.72)
    track = Surface('162448' if ion else '693619',.31,.53)
    hot = Surface('87a9ff' if ion else 'ffbe5c',.23,.26,2.4,5)
    pale = Surface('cedbff' if ion else 'ffe2a6',.22,.22,1.68,5)
    legend = 'ION' if ion else 'SOLAR'
    with face(m,SCREEN,SCREEN_NORMAL):
        # Keep the live cell gauge and item name visible inside both surrounds.
        m.box((3.,0,29.5),(4.9,48,11),metal,1.24,edge)
        m.plate(5.57,rect(44,8.7,2.,center=(0,29.5)),track)
        text(m,legend,0.,29.5,5.58,pale,6.03,bold=.217,w=.641,slant=.11)
        for s in (-1,1):
            slash(m,18.05*s,29.5,3.98,hot,6.01,w=.31,count=level+1)
            m.box((2.7,33.6*s,.1),(5.5,7.8,53),metal,1.3,edge)
            m.plate(5.63,rect(4.5,47,1.4,center=(33.5*s,0)),track)
            for i in range(6):
                m.plate(5.84,rect(3.2,5.59,.49,center=(33.5*s,18.3-7.34*i)),hot if i in (0,5) else edge)
            m.plate(5.84,rect(.82,39,center=(36.1*s,0)),pale)
            wear(m,[(37.*s,-18),(37.*s,20)],422+s,n=7,x=5.86,width=.41)
            for t in (-1,1):
                m.box((3.2,26.8*s,29.3*t),(3.8,6.6,8.1),metal,1.2,edge)
                screw(m,26.8*s,29.3*t,2.1,STEEL,5.17,8,False)
        m.plate(2.84,rect(47,.95,.18,center=(0,-32.4)),edge)
    # Braided contact bars below the dial and a crowned induction ring.
    for s in (-1,1):
        with m.at(scale=(1,s,1)):
            for x,x2 in [(-93,-87),(-72,-55),(-49,-45)]:
                m.rod((x,22,52),(x2,22,52),5.6,metal,9,bevel=.72)
            m.rod((-86,22,52),(-73,22,52),5.04,track,9)
            m.rod((-84,22,52),(-76,22,52),5.14,hot,9)
            m.panel([(-141,38),(-114,54),(-82,41),(-75,29),(-113,42),(-145,26)],
                    -39.8,8,metal,1.69,edge=edge)
            m.label([(-126,41),(-113,49),(-85,38),(-84,35),(-113,45)],-44.1,hot)
            with face(m,(23,-44,-6),(0,-1,0)):
                m.tube([(-2.,36.),(1.,38.),(4.,38.),(6.,36.),(6.,33.),(3.,33.),(-2.,34.)],metal,28)
                m.tube([(5.6,36.),(6.26,36.),(6.26,34.9),(5.6,34.9)],edge,28)
                for i in range(6):
                    a=i*60
                    m.arc((6.3,0,0),35.6,.81,hot,a-10,a+10,4,5)
    with face(m,(-62,0,56),(0,0,1),(1,0,0)):
        m.box((-.7,0,0),(2.6,32,41),metal,.89,edge)
        m.plate(.75,rect(26.,34.,2.8),track)
        slash(m,0.,-7,12.,pale,.88,count=level+1)
        text(m,legend,0.,6,5.3,edge,.96,w=.58,bold=.18)


def build(samples=48):
    for k,name in enumerate(('ion','solar'),1):
        m=Mesh()
        plating(m,k)
        patina.finish(m,173+k,41)
        m.write(name,ao=min(40,samples),reach=.022,weight=.45,close=True)


if __name__ == '__main__':
    build()
