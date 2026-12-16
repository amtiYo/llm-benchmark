"""Small animated glowing interface pieces built into the diver's suit."""
from markings import *
from salvage import plus, PATCH


def watch_fill():
    for name,color in [('hp','54f8d3'),('shield','539cff'),('low','ff553c')]:
        m=Mesh()
        glow=Surface(color,.29,.12,1.81,5)
        m.box((0.,14.06,0.),(5.2,28.12,.54),glow,.23)
        m.box((1.63,14.06,.31),(.84,28.12,.17),glow.tint(1.25))
        m.box((0.,27.72,.34),(4.78,.74,.24),replace(glow,glow=2.91))
        m.write('watch_'+name)


def overlays():
    watch_fill()
    m=Mesh()
    with face(m,(0,0,0),(0,0,1),(1,0,0)):
        m.box((-1,0,0),(2.3,48,42),LCD,1.)
        m.plate(.29,rect(46,39,2.4),Surface('0a332b',.21,.21,.49,5))
        plus(m,(0,3.8),22,PATCH,.42)
        plus(m,(0,3.8),16,Surface('bef0d1',.3,.17,1.76,5),.53)
        m.plate(.38,rect(35.3,4.2,.53,center=(0,-12.1)),WIPE)
        for i in range(7):
            m.plate(1.38,rect(.57,3.5,center=(4.25*(i+1)-17,-12.1)),LCD)
        for s in (-1,1):
            stroke(m,[(s*14,15),(s*20,15),(s*20,9)],1.2,PATCH,.56)
            m.plate(.51,rect(3.5,1.8,center=(s*16,3)),PATCH)
    m.write('aid')
    m=Mesh()
    m.box((0,17,0),(3.1,34,.5),PATCH)
    m.write('aidbar')
    m=Mesh()
    with face(m,(0.,0.,0.),(0.,0.,1.),(1.,0.,0.)):
        for side in (-1.,1.):
            for corner in (-1.,1.):
                with m.at(scale=(1.,side,corner)):
                    stroke(m,[(9.45,12.11),(11.3,11.44),(12.97,9.81),(13.74,7.44)],1.43,PATCH,.18)
                    m.plate(.29,rect(1.13,4.28,.37,center=(16.88,3.54)),TRACE)
    m.write('confirmation')
    m=Mesh()
    with m.at(rot=face_axes('xy')):
        for i in range(3):
            with m.at(rot=(120*i,0,0)):
                m.arc((.4,0,0),22,1.9,ION,-53,51,13,6)
                m.arc((.6,0,0),19,1.1,LIGHT,-33,41,12,5)
                m.arc((1,0,0),27,.84,TRACE,-15,28,8,5)
                for k in range(5):
                    with m.at(rot=(11*k-31,0,0)):
                        m.box((1.1,31,0),(1.2,5.3,1.9),ION)
        m.lathe([(-1.5,12),(1.1,13),(2.7,11)],ION,14)
        m.plate(2.85,orbit(7.5,7.5,12),LIGHT)
    m.write('pulse')


if __name__=='__main__':
    overlays()
