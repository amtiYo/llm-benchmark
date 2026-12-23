"""Street fixtures, utilities, curbs and paving."""
from civic import *
def sidewalk(m,width=590):
    m.box((0,0,-12),(width,260,32),(158,156,147),mat(12),tiling=273)
    m.box((0,-133,-4),(width,18,22),slate,grit)
    for i in range(5 if m.mid else 1):
        w=width/(5 if m.mid else 1)
        p=V(-width/2+(i+.5)*w,-124,2)
        m.bevel(p,V(w-.72,23,10),1.2,tint(limestone,.97+.03*sin(i*31)),mat(4))
    if m.close:
        m.box((0,-80,4.23),(48,42,1),iron,metal)
        m.box((0,-80,4.92),(44,38,1),seam,metal)
        for i in range(10):m.box((i*4.4-19.8,-80,5.6),(1.6,38,1),steel,metal)

def culvert(m):
    m.box((0,0,72),(340,39,155),limestone,rock,tiling=274)
    m.box((0,0,146),(340,47,10),sand,slab)
    if m.close:
        for i in range(4):m.bevel((-127.5+85*i,0,154),(84.6,52,10),1.5,limestone,slab)
    m.contact(zmin=-6,k=.52)
def curb(m):
    m.box((0,0,31),(340,28,106),sand,concrete)
    if m.mid:
        m.bevel((0,0,85),(340,34,8),1.5,limestone,slab)
    m.contact(zmin=-5)
def power(m):
    m.rod((0,0,-98),(0,0,912),18,gray,concrete,12 if m.close else 6,rt=11)
    m.rod((0,0,-55),(0,0,83),26,(123,126,122),slab,10)
    for h in [789,880]:
        m.box((0,0,h),(17,231,12),steel,metal)
        if m.mid:
            for y in [-106,-76,76,106]:
                m.disc((0,y,h+16),6,24,(115,98,86),metal,n=7)
                if m.close:
                    for z in [12,16,20,24]:
                        m.disc((0,y,h+z),9,2.4,(159,167,155),plastic,n=8)
            for s in [-1,1]:
                m.beam((0,s*78,h),(0,0,h-51),5,7,steel,metal)
    if m.mid:
        m.box((0,0,530),(37,38,101),slate,metal)
        m.box((0,23,531),(31,8,90),gray,metal)
        m.box((0,28,537),(19,2,16),(195,162,69),paint)
        m.pipe([V(12,9,23),V(16,12,408),V(20,18,461),V(11,26,480),V(11,26,501)],3.3,iron,metal,6)
    if m.close:
        for z in range(107,847,36):
            k=(z//36)%2*2-1
            m.box((k*18,0,z),(20,4,4),steel,metal)
        for z in [147,289,450,485,540,580,774,821]:
            m.disc((0,0,z),18.6,3,steel,metal)
        for i in [-1,1]:
            m.pipe([V(9*i,20,552),V(14*i,19,651),V(16*i,6,667),V(10*i,0,686),V(10*i,0,781),V(0,i*38,849),V(0,76*i,893)],1.8,black,metal,5)
    m.contact(h=126)
def lines(m):
    # Span by scaling local X. The towers themselves need not coincide with terrain normals.
    for y,h in [(-106,905),(106,905),(76,815)]:
        n=[18,9,5][m.lod]
        w=[V(2700*t,y,h-106*(1-(2*t-1)**2)) for t in np.linspace(0,1,n)]
        m.pipe(w,1.45 if m.mid else 2.4,black,metal,4)
def subdivision(m):
    for x in [-165,0,165]:
        m.box((x,0,168),(9,9,389),iron,metal)
        m.beam((x,0,350),(x,-22,405),7,8,steel,metal)
        if m.mid:
            m.beam((x,0,103),(x-25,0,-36),6,8,iron,metal)
    for z in [18,314,343,374,401]:m.box((0,-max(0,(z-345)*.36),z),(340,3.8,3.2),steel,metal)
    m.contact()
def fence(m):
    for x in [-155,0,155]:
        m.box((x,0,103),(9,9,257),steel,metal)
    for z in [19,184,218]:
        m.box((0,0,z),(340,5,5),iron,metal)
    if m.mid:
        for x in range(-168,168,12 if m.close else 21):
            m.box((x,0,104),(1.55,1.55,172),steel,metal)
        for z in range(18,187,27):m.box((0,0,z),(340,2,2),steel,metal)
    m.contact()
def guardrail(m):
    for x in (-142,142):
        m.box((x,0,25),(14,9,122),steel,metal)
        if m.close:
            m.box((x,0,74),(20,17,26),gray,metal)
            m.box((x,9,74),(10,2,13),(207,152,69),paint)
    for z in [42,68]:
        m.box((0,9,z),(340,8,16),alloy,mat(6,.4,.6))
        if m.mid:
            m.box((0,12,z+8),(340,9,5),alloy,metal)
            m.box((0,12,z-8),(340,9,5),alloy,metal)
            m.box((0,5,z-13),(340,4,9),steel,metal)
def benchwall(m):
    m.box((0,0,35),(340,68,109),sand,rock)
    m.box((0,0,90),(340,78,10),limestone,slab)
    if m.mid:
        m.box((-144,0,123),(47,64,71),sand,rock)
        m.box((-144,0,161),(55,68,8),limestone,slab)
        for z in [101,151]: m.box((23,0,z),(294,6,6),iron,metal)
        for x in range(-113,176,17):m.box((x,0,124),(2.6,2.6,62),iron,metal)
    m.contact()
for name,func in [('Walk',sidewalk),('Wall',culvert),('Curb',curb),('Pole',power),('Wire',lines),('Fence',fence),('Rail',guardrail),('Garden',benchwall)]:
    for k in range(3):
        part=Builder(k);func(part);part.save('Road'+name,k)
