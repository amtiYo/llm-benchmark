"""FPP leg panels use the same material sheet and stitching as the other drivers.
The local X axis of each segment points towards the knee pivot. The boot is
rotated back to a nominal level footboard in the resting, seated pose.
"""
import sys
sys.dont_write_bytecode=True
from occupant import *
def writepart(name,g):
    v,i=g.data()
    v['n']/=np.linalg.norm(v['n'],axis=1)[:,None]
    p=v['p'][i].astype('d')
    fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    reverse=np.einsum('ij,ij->i',fn,v['n'][i].mean(axis=1))>.0
    i[reverse]=i[reverse,::-1]
    bake([(v,i)],samples=61,radius=6.3,strength=.51)
    dest=WORK if '--temp'in sys.argv else ROOT.parent.parent/'Content'/'Models'
    stage=WORK/(name+'.stage')
    with stage.open('wb')as f:
        f.write(struct.pack('<4sII',b'BWM1',len(v),i.size))
        f.write(v.tobytes());f.write(i.tobytes())
    stage.replace(dest/(name+'.bwm'))
    print(name,len(v),'vertices',len(i),'triangles')
def pants(g,s):
    thigh=[(-8.1,7.61,8.56),(-4.3,9.16,9.79),(-.91,9.39,10.17),
           (4.11,9.57,10.73),(6.1,9.15,10.23),(8.7,9.38,10.37),
           (12.27,8.89,9.91),(16.7,8.76,9.83),(19.4,8.39,9.23),
           (21.61,8.47,9.4),(22.91,7.72,8.69),(24.38,8.26,9.21),
           (25.93,7.81,8.73),(28.81,8.03,8.84),(30.61,7.67,8.64),
           (33.4,7.77,8.31),(35.2,7.64,8.03),(37.9,7.11,7.61),
           (40.2,6.97,7.43),(42.7,6.71,7.21),(45.,6.4,6.3),
           (47.13,5.16,5.61),(48.81,2.1,2.11)]
    ellipse(g,thigh,SLEEVE,n=19,wrinkle=.057,seed=8+s*2,warp=.49,bias=-23.1,caps=True,uf=.91)
    for t in (1,-1):
        seam=[(x,t*y,.05)for x,y,z in thigh[2:17]]
        hose(g,seam,.117,TAPE,n=4)
        thread(g,[(x,y,z+.13)for x,y,z in seam],STITCH,r=.033,step=.83)
    ellipse(g,[(25.1,7.6,8.1),(25.5,8.38,9.24),(26.04,8.49,9.39),
               (28.61,8.51,9.44),(29.15,8.38,9.34),(29.4,7.43,7.9)],
            CORD,n=17,wrinkle=.029,seed=9,warp=.17,uf=.74,bias=-29.)
    with g.group(at=(27.2,-4.2*s,8.06),rot=(0,0,-s*28)):
        box(g,O,(4.1,4.23,1.04),PLATE,b=.42)
        box(g,(0,0,.54),(2.61,5.81,.49),TAPE,b=.19)
        for x in (-1.71,1.71):
            box(g,(x,0,.62),(.53,3.96,.6),PAD,b=.21)
    # Pouch and webbing are staggered so the inner edge doesn't contact
    # the tank cover while the rider is standing.
    with g.group(at=(14.35,4.7*s,8.41),rot=(-2.1,-2.4*s,s*31)):
        box(g,(0,0,-.52),(16.5,11.38,3.13),TAPE,b=1.12,r=1.37,steps=2)
        box(g,O,(15.9,10.78,2.97),SLEEVE,b=.91,r=1.21,steps=2)
        box(g,(-5.35,0,1.37),(5.67,11.61,1.49),SLEEVE,b=.53)
        for y in (-3.81,3.81):
            box(g,(-3.11,y,1.61),(3.91,1.46,1.09),TAPE,b=.17)
        thread(g,[(-2.87,-5.11,2.16),(-2.87,5.11,2.16)],STITCH,r=.043,step=.68)
        if s<0:
            box(g,(1.13,-2.11,1.46),(3.11,5.16,.47),CORD,b=.17)
            mark(g,'tab',(1.13,-2.11,1.73),4.3,1.97,'top')
        else:
            for y in (1.13,3.68):
                box(g,(3.49,y,1.37),(7.1,1.68,.64),TAPE,b=.21)
    with g.group(at=(44.61,.0,5.23),rot=(-37.,-s*13.,-s*9.)):
        knee(g)
def bootleg(g,s):
    shin=[(.0,4.1,4.3),(4.1,4.37,4.41),(7.1,4.81,5.11),(9.71,5.31,5.61),
          (11.2,5.91,6.1),(13.71,6.61,6.87),(16.1,6.57,6.4),(18.1,6.71,6.93),
          (20.41,6.27,6.81),(22.1,6.71,7.13),(26.3,6.74,7.11),(30.1,6.86,7.17),
          (34.2,7.21,7.41),(37.37,6.89,7.31),(40.1,6.71,7.04),(43.61,6.13,6.3),
          (45.71,3.9,3.77),(47.3,1.54,1.33)]
    ellipse(g,shin,SLEEVE,n=16,wrinkle=.061,warp=.38,seed=11+s,bias=5,caps=True)
    ellipse(g,[(30.23,6.87,7.31),(30.67,7.14,7.63),(33.16,7.54,7.73),
               (33.61,6.76,7.31)],TAPE,n=16,wrinkle=.03,warp=.24,bias=-11)
    r=np.asarray([(.31003661366441,-.09482077695128*s,.9459843119449),
                  (.29246499020957*s,.95627623075224,.0),(-.90462231217742,.27666729253137*s,.32421240191291)])
    with g.group(at=tuple(np.array([0.,0.,-10.])@r.T),axes=tuple(map(tuple,r.T))):
        # A slight toe rise keeps the sole within one tread depth of the
        # pegs throughout landing compression, including full steering lock.
        with g.group(rot=(2.61,s*9.,0)):
            boot(g)
            for x in (-3.11,.21,4.16,8.16,12.41,16.3):
                box(g,(x,.0,.73),(2.11,8.41,1.37),RUBBER,b=.41)
            for t in (-1,1):
                thread(g,[(-3.37,t*4.29,3.43),(4.31,t*4.61,3.31),(14.3,t*5.2,3.4),
                          (18.2,t*4.21,3.41)],STITCH,r=.051,step=.91)
def shoulder(g,s):
    # Local +X follows the elbow. Bias the cloth weave away from the pole
    # at the shoulder and join each upper sleeve to a webbing keeper.
    profile=[(-6.3,1.3,1.6),(-5.41,4.11,4.21),(-3.21,6.17,6.61),
             (-.13,7.37,7.86),(2.6,8.22,8.67),(4.6,8.06,8.83),
             (7.2,7.84,8.6),(10,7.63,8.22),(14.4,7.26,7.91),
             (18.9,7.24,7.83),(23.1,6.99,7.12),(25.1,7.1,7.7),
             (27.2,6.51,6.95),(29.2,7.18,7.55),(31.1,6.51,6.89),
             (33,5.11,5.87),(35.8,3.98,3.59),(37.9,.92,1.11)]
    rings=[];charts=[];shades=[]
    for i,(x,w,h)in enumerate(profile):
        row=[];tex=[];tone=[]
        for j in range(25):
            t=math.pi*(2*j/24.-1.)
            sx=math.sin(t);sy=-math.cos(t)*s
            crease=.38*math.sin(5.1*t+x*.89)+.37*math.cos(3.*t-x*.51)+.26*math.sin(9.*t-x*.33)
            fold=.43*math.cos(x*1.6+2.7*sy)*min(1.,x/16.) if x>1. else 0.
            d=.41*crease+fold
            if j<24:
                row.append((x+.41*math.cos(t*3.1+x*.437),sy*(w+d),sx*(h+d)))
                tone.append(1.+d*.17)
            tex.append(uv(SLEEVE,x-15.+s*1.41,t*7.76))
        rings.append(row);charts.append(tex);shades.append(tone)
    capchart=[[uv(SLEEVE,p[1],p[2])for p in row+[row[0]]]for row in rings[:4]]
    ribbon(g,rings[:4],SLEEVE,closed=True,tex=capchart,shade=shades[:4],flip=s>0)
    ribbon(g,rings[3:],SLEEVE,closed=True,tex=charts[3:],shade=shades[3:],flip=s>0)
    g.face(rings[0],(-1.,.0,.0),SLEEVE)
    g.face(rings[-1],(1.,.0,.0),SLEEVE)
    for k in (3,10):
        hose(g,rings[k]+[rings[k][0]],.139,TAPE,n=5)
        thread(g,[(x+.19,y*1.009,z*1.009)for x,y,z in rings[k]+[rings[k][0]]],STITCH,r=.033,step=.91)
    for j in (7,17):
        hose(g,[q[j]for q in rings[3:11]],.093,SEAM,n=5)
        thread(g,[q[j]for q in rings[3:11]],STITCH,r=.041,step=.89)
    ellipse(g,[(20.43,6.62,6.89),(20.68,7.61,8.07),(21.03,7.68,8.19),
               (22.77,7.63,8.12),(23.16,7.59,8.06),(23.26,6.58,6.77)],
            TAPE,n=22,wrinkle=.031,warp=.12,bias=-20,uf=.26)
    with g.group(at=(10.,7.14*s,.0),rot=(0.,.0,s*90.)):
        box(g,(.0,.0,-.37),(11.41,10.1,2.77),SLEEVE,b=.83)
        box(g,O,(10.6,8.97,2.63),CORD,b=.74)
        box(g,(.0,.0,1.26),(8.11,6.1,.64),TAPE,b=.26)
        for t in (-1,1):
            box(g,(.0,t*3.21,1.47),(8.71,.41,.13),STITCH,b=.046)
        mark(g,'tab',(.0,.0,1.63),4.97,2.43,'top')
def belt(g):
    # Overlap the two moving thigh tops and the vest hem.
    with g.group(at=(-1.,.0,.0),rot=(90.,.0,.0)):
        ellipse(g,[(-7.3,12.41,7.31),(-5.,15.6,9.3),(-1.1,16.3,11.1),
                   (3.1,16.41,11.7),(7.,15.97,11.3),(12.,15.31,10.63),
                   (16.,14.1,9.3)],SLEEVE,n=19,wrinkle=.044,warp=.31,bias=-5.,uf=.51,caps=True)
        ellipse(g,[(7.01,15.77,11.31),(7.73,16.43,11.87),(12.47,16.1,11.87),
                   (13.13,15.03,10.93)],CORD,n=19,wrinkle=.029,bias=-9.,uf=.137,caps=True)
    box(g,(10.9,.0,10.11),(2.13,7.41,5.3),TAPE,b=.54)
    box(g,(12.01,.0,10.11),(1.54,6.14,4.71),PLATE,b=.47)
    for s in (-1,1):
        box(g,(12.61,s*2.31,10.1),(.89,.71,3.77),TAPE,b=.27)
        with g.group(at=(5.31,s*13.41,9.1),rot=(.0,s*54.,.0)):
            box(g,O,(6.31,8.6,10.31),TWILL,b=1.03)
            box(g,(.41,.0,2.91),(7.03,9.11,4.11),TAPE,b=.71)
            box(g,(3.91,.0,.37),(1.17,2.31,6.71),CORD,b=.43)
            box(g,(4.71,.0,1.1),(.89,3.37,2.41),PAD,b=.31)
def padstrap(g,line):
    rings=[];marks=[]
    for j,p in enumerate(line):
        x,y,z=p
        tangent=np.subtract(line[min(j+1,len(line)-1)],line[max(0,j-1)])
        n=np.cross(tangent,[.0,1.,.0]);n/=np.linalg.norm(n)
        row=[]
        for w,h in ((2.67,.76),(-2.67,.76),(-3.11,.36),(-3.11,-.36),(-2.67,-.76),(2.67,-.76),(3.11,-.36),(3.11,.36)):
            row.append(tuple(p+h*n+np.asarray([.0,w,.0])))
        marks.append(tuple(p+.81*n));rings.append(row)
    ribbon(g,rings,TAPE,caps=True)
    for sign in (-1,1):
        hose(g,[(x,y+sign*2.1,z)for x,y,z in marks],.12,TWILL,n=5)
        thread(g,[(x,y+sign*2.51,z)for x,y,z in marks[1:]],STITCH,r=.067,step=.71)
    with g.group(at=marks[4],rot=(-4.,.0,.0)):
        box(g,(.0,.0,.07),(5.76,6.03,.54),TWILL,b=.19)
        for t in (1,-1):box(g,(2.21*t,.0,.34),(.56,5.83,.21),CORD,b=.09)
def vest(g):
    with g.group(at=(-4.73,.0,-3.11)):
        vest_fit(g)
def vest_fit(g):
    # Coordinates relative to the player's eye. Keep the collar below
    # z -11 cm so that a look backwards does not cut into the cloth.
    with g.group(at=(-3.11,.0,-31.),rot=(90.,.0,.0)):
        ellipse(g,[(-17.7,13.3,7.3),(-16.,15.13,9.31),(-12.4,16.,10.1),
                   (-8.1,15.97,10.7),(-1.43,16.3,10.87),(4.11,16.31,10.76),
                   (7.3,17.1,10.13),(9.71,18.,9.67),(12.3,17.71,9.11),
                   (15.1,16.41,8.31),(17.,11.1,6.71)],SLEEVE,
                n=24,wrinkle=.043,warp=.34,bias=.0,uf=.46,caps=True)
    box(g,(-1.41,.0,-16.),(14.1,19.71,5.77),SLEEVE,b=2.21,r=4.13,steps=3)
    box(g,(4.43,.0,-16.3),(2.61,18.71,6.41),TWILL,b=1.03)
    box(g,(3.61,.0,-17.01),(3.31,13.3,6.61),CORD,b=1.13)
    box(g,(5.77,.0,-17.3),(2.11,8.31,5.41),TAPE,b=.81)
    for s in (-1,1):cyl(g,'z',(5.6,s*2.37,-14.53),.53,.39,PLATE,n=9)
    box(g,(-5.1,.0,-32.),(18.14,33.51,27.1),TWILL,b=2.14,r=3.1,steps=2)
    box(g,(4.31,.0,-32.1),(8.69,28.31,26.91),CORD,b=2.91)
    box(g,(7.41,.0,-32.3),(4.17,27.,26.11),TWILL,b=1.49)
    for z in (-22.,-26.,-30.,-34.,-38.,-42.):
        box(g,(9.61,.0,z),(1.31,25.9,2.43),TAPE,b=.47)
        for y in (-10.,-5.,.0,5.,10.):
            box(g,(10.31,y,z),(.39,1.41,2.77),TWILL,b=.17)
    for y in (-8.41,.0,8.41):
        box(g,(11.43,y,-36.41),(5.31,7.61,15.11),CORD,b=1.23)
        box(g,(11.61,y,-31.37),(6.13,8.17,6.1),TWILL,b=1.16)
        box(g,(14.79,y,-33.31),(.97,2.1,8.7),TAPE,b=.39)
        box(g,(15.37,y,-36.11),(.93,3.1,3.1),PAD,b=.34)
    for s in (-1,1):
        shoulder_path=[(-12.1,s*11.41,-33.),(-11.74,s*10.67,-22.),
                       (-9.63,s*10.81,-18.31),(-6.13,s*11.37,-15.31),
                       (-1.71,s*11.41,-14.11),(2.71,s*10.66,-15.31),
                       (6.1,s*10.41,-18.61),(8.91,s*10.13,-23.41)]
        padstrap(g,shoulder_path)
        box(g,(5.77,s*10.41,-19.1),(5.11,6.77,4.41),CORD,b=1.21)
        with g.group(at=(7.11,s*10.41,-19.1),rot=(-47.,.0,.0)):
            box(g,O,(5.41,7.3,1.51),PAD,b=.47)
            box(g,(.0,.0,.69),(5.87,4.97,.91),TAPE,b=.39)
            for x in (-1.61,1.61):
                box(g,(x,.0,1.11),(.91,6.73,.91),PLATE,b=.31)
        with g.group(at=(4.51,s*16.41,-19.),rot=(13.,s*7.,s*90.)):
            box(g,O,(17.33,10.71,6.9),SLEEVE,b=2.77,r=2.3,steps=2)
            box(g,(-1.,.0,2.77),(14.1,5.21,1.91),TWILL,b=.76)
        box(g,(-1.,s*15.51,-34.),(17.31,5.31,15.71),TAPE,b=1.47)
        for z in (-29.,-34.,-39.):
            box(g,(-1.,s*18.,z),(17.3,1.41,2.66),TWILL,b=.56)
    with g.group(at=(8.11,-11.,-27.31),rot=(.0,-11.,-3.1)):
        box(g,O,(6.11,5.41,9.31),TAPE,b=.73)
        box(g,(.37,.0,3.71),(5.61,5.01,5.77),PAD,b=.71)
        for y in (-1.41,1.41):
            cyl(g,'z',(.37,y,6.74),.81,1.19,PLATE,n=9)
        hose(g,[(.41,.0,6.76),(.11,.0,8.11),(-1.73,1.31,9.31),
                (-4.41,1.01,10.37),(-8.11,.71,12.1),(-11.,.11,14.1),(-13.1,.0,12.31)],.31,RUBBER,n=6)
def build():
    for tag,fn in (('Vest',vest),('Belt',belt)):
        g=Mesh(tag);fn(g);writepart('MotQuad'+tag,g)
    for s,k in ((-1,'L'),(1,'R')):
        for name,model in (('Thigh',pants),('Boot',bootleg),('Arm',shoulder)):
            g=Mesh(name+k)
            model(g,s)
            writepart('MotQuad'+name+k,g)
if __name__=='__main__':build()

