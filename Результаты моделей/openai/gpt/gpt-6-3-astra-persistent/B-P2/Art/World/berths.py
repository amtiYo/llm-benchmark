"""Inscribed cast quay, steel bridging ramps, floating dock and utility lights."""
from civic import *
import random
safety=(227,159,47)
saffron=(248,181,64)
red=(182,72,48)
rubber=(45,44,41)
ochre=(115,71,48)
frame=(89,108,115)
deck=mat(11,.68,0,.62)
boiler=mat(9,.51,.37,.67)
def quay(m):
    # Finished surface is at zero, front edge at X 0. 5.2m deep, 6m wide.
    m.box((-260,0,-328),(516,600,577),gray,mat(5,.83,0,.91),tiling=433)
    m.box((-258,0,-225),(517,600,79),(94,98,86),mat(5,.64,0,.96))
    m.box((-257,0,-301),(516,600,84),(66,75,63),mat(3,.67,0,.95))
    m.bevel((-256,0,-25),(529,599.5,50),3.7,(187,183,166),concrete,426)
    if m.mid:
        m.box((-19,0,-2.5),(19,598,6),black,paint)
        for k in range(10):
            m.box((-19,k*60-284,.42),(19,29,1.3),safety,paint)
            m.box((8.8,k*60-284,-12.1),(2,29,19),safety,paint)
            m.box((8.8,k*60-254,-12.1),(2,29,19),iron,paint)
        m.box((9,0,-26),(4,598,6),steel,rust)
        m.box((-41,-3,.43),(4,592,.92),warm,paint)
        for y in (-186,186):
            m.bevel((15,y,-132),(28,54,252),4,iron,rust)
            m.bevel((31,y,-156),(22,49,185),6,rubber,plastic)
            if m.close:
                m.box((44,y,-156),(7,31,168),(36,37,35),plastic)
                for z in (-35,-58,-77,-147,-209):
                    for y1 in (-21,21):m.rod(V(29,y+y1,z),V(37,y+y1,z),3.3,slate,metal,6)
        for y in (135,-135):
            m.bevel((-180,y,.5),(18,212,1.9),.91,(114,115,111),metal)
            if m.close:
                for k in range(14):m.box((-180,y-98+k*15,1.6),(14,3,.54),iron,metal)
    m.contact(zmin=-267,h=150,k=.38)
def ladder(m):
    for s in (-1,1):
        m.pipe([V(-31,44*s,0),V(-31,44*s,59),V(-25,44*s,75),V(-11,44*s,81),V(17,44*s,81),V(31,44*s,77),V(37,44*s,63),V(37,44*s,-437)],4.7,safety,boiler,9 if m.close else 5)
        for z in (-330,-176,-31):
            m.box((15,44*s,z),(48,11,7),frame,metal)
            m.box((2,44*s,z),(15,12,25),frame,metal)
        m.box((-30,s*44,6),(26,16,12),steel,rust)
    for k in range(15 if m.mid else 9):
        z=-k*30.5
        m.box((37,0,z),(7.5,92,4.7),saffron if k<3 or k>10 else alloy,boiler)
        if m.close:m.box((37,0,z+2.51),(6,68,.98),gray,metal)
def pontoon(m):
    # 650 x 315. At water +64.
    m.box((0,0,-31),(649,308,46),frame,rust,tiling=293)
    for y in (-140,140):
        m.rod((-323,y*.72,-75),(323,y*.72,-75),47,iron,boiler,11 if m.mid else 6)
        m.box((0,y,-5),(649,21,12),slate,metal)
        m.box((0,y*1.11,-19),(649,12,21),rubber,plastic)
        for x in (-281,281):
            m.bevel((x,y,-3),(84,38,21),3,steel,metal)
            m.disc((x,y,15),11,18,iron,rust,10)
            m.disc((x,y,25),16,6,tint(iron,1.28),metal,10)
            if m.close:
                for a in (-1,1):m.disc((x+a*30,y,6),4,6,iron,metal,6)
    if m.mid:
        for k in range(24):
            x=-325+(k+.5)*650/24
            m.bevel((x,0,-5),(26.42,259,10),1,tint((155,132,110),.94+.08*cos(4.6834*k)),wood,353)
            if m.close:
                for a in (-117,117):
                    for b in (-8,8):m.disc((x+b,a,0),1.2,.5,(79,75,72),metal,5)
    else:m.box((0,0,-5),(649,260,10),(151,137,123),wood)
    m.contact(zmin=-55,h=44,k=.42)
def bridge(m):
    # 1160 cm long. Scale and pitch in world to fit each span.
    m.box((0,0,-9),(1160,244,18),frame,mat(6,.59,.63,.95),tiling=249)
    if m.mid:
        for x in range(-575,579,29):
            m.box((x,0,1.5),(3,231,3),alloy,mat(6,.53,.46,.74))
    for s in (-1,1):
        y=s*121
        m.box((0,y,-3),(1160,18,37),slate,rust)
        m.box((0,y,16),(1159,18,2),safety,paint)
        m.box((0,y,103),(1150,5,6),safety,boiler)
        m.box((0,y,61),(1150,4,4),alloy,metal)
        for j in range(8):
            x=-574+j*164
            m.box((x,y,49),(6,6,111),steel,rust)
            if m.close:
                m.box((x,y,101),(6.3,6.3,9),safety,metal)
                m.box((x,y,21),(11,11,18),iron,metal)
            if j<7 and m.mid:
                m.beam((x,y,22),(x+164,y,96),3.5,3.5,steel,metal)
        if m.mid:
            for x in range(-553,580,93):
                m.box((x,y,17.4),(46,18,1.4),black,paint)
def lamp(m,rgb):
    # Equipment atlas white card. UV2.x emissive brightness in daylight exposure.
    glint=(.29,.17,5.6,.01)
    cover=(.52,.42,0,.42)
    m.disc((0,0,-1),17,8,iron,cover,10)
    m.disc((0,0,5),11,6,steel,cover,9)
    m.disc((0,0,10),7,8,rgb,glint,10)
    m.disc((0,0,15),8,2,slate,cover,10)
    if m.close:
        for s in (-1,1):
            m.disc((s*14,0,4),1.7,2.1,alloy,cover,6)
            m.box((7.5*s,0,10),(1.2,1.2,8),slate,cover)
    for i,(p,n,uv,c,f) in enumerate(m.v):
        m.v[i]=(p,n,[.5,.5],c,f)
def perimeter(m):
    m.box((0,0,31),(200,230,98),slate,concrete)
    m.bevel((0,0,62),(176,205,136),6,gray,concrete)
    m.box((0,0,134),(185,210,11),alloy,metal)
    m.rod(V(0,0,139),V(0,0,1550),18,steel,metal,10,rt=11)
    for h in (1440,1540):
        m.box((0,0,h),(14,406,11),steel,metal)
        for k in range(6):
            y=(k-2.5)*64
            m.bevel((0,y,h+32),(33,58,50),3,iron,metal)
            m.box((18,y,h+32),(6,47,38),warm,plastic)
            if m.close:
                for x in range(6):
                    for z in range(3):m.disc((22,y-18+x*7,h+19+z*13),3,5,chalk,plastic,5)
                for z in range(-15,23,9):m.box((-18,y,h+32+z),(6,48,3),steel,metal)
    if m.mid:
        for s in (-1,1):
            m.beam((0,s*195,1438),(0,0,1310),6,8,steel,metal)
            m.beam((0,s*164,1542),(0,s*164,1438),6,8,steel,metal)
        m.box((-23,0,223),(57,104,144),iron,metal)
        m.box((-54,0,223),(11,91,120),slate,metal)
        m.box((-61,0,255),(3,23,23),safety,paint,rotx(.785))
        m.box((-64,0,255),(4,6,18),black,paint)
        for z in range(250,1260,32):
            m.box((0,0,z),(6,70,6),alloy,metal)
    m.contact(h=203)
for name,fn in [('Bulkhead',quay),('Steps',ladder),('Pier',pontoon),('Span',bridge),('Flood',perimeter)]:
    for k in range(3):
        part=Builder(k);fn(part);part.save('Port'+name,k)
for name,c in [('Light',(244,232,193)),('Push',(67,231,215)),('Red',(255,62,18))]:
    for k in range(2):
        part=Builder(k);lamp(part,c);part.save('Port'+name,k)
