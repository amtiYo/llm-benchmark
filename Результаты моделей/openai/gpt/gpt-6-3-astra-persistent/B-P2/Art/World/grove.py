"""Wind-shaped trees generated from branching frames, then projected into far LODs."""
from mesh import *
from foliage import out,fill_page
from PIL import Image,ImageFilter
import subprocess
from dataclasses import dataclass

def coords(key):
    if key<4:
        x=key*1024;y=0;px=1024
    elif key<6:
        x=(key-2)*1024;y=1024;px=1024
    else:
        x=(key-6)%4*512;y=1024+(key-6)//4*512;px=512
    a,b,u,v=(x+6)/4096,(y+6)/2048,(x+px-6)/4096,(y+px-6)/2048
    return [(a,v),(u,v),(u,b),(a,b)]
rng=random.Random(3)
rnd=rng.uniform
def bud(m,p,along,width,height,key,k,shade=None,weight=3,bend=.34,cen=None,flip=False):
    uv=coords(key)
    if flip: uv=[uv[1],uv[0],uv[3],uv[2]]
    w=width*.5
    L=unit(along)*height
    tang,bt=basis(L)
    t=rnd(-1.35,1.35)
    span=(tang*cos(t)+bt*sin(t))*w
    start=p-unit(L)*height*.09
    end=start+L
    points=[start-span,start+span,end+span,end-span]
    up=unit(Z+unit(L)*bend)
    if cen is not None:
        normals=[unit(.61*unit(c-cen)+.62*up) for c in points]
    else:normals=[up]*4
    a,b=shade or (.78,1.)
    paint=[tint((245,243,235),k*l) for l in [a,a,b,b]]
    finish=[(1,1,weight*l,.7) for l in [.65,.65,1,1]]
    m.face(points,paint,finish,uv,normals)
def wood(m,points,radii,k,sides=8,shade=1,tile=222):
    cols=[tint((226,226,223),x*k*shade) for x in np.linspace(.72,1,len(points))]
    m.tube(points,radii,cols,f=[(0,0,max(0,q[2])*.0016,1) for q in points],sides=sides,cap=True,tile=tile,rough=.083)
def split(m,p,end,r,sz,level,seed):
    # A bent, tapering branch with fine side shoots
    delta=end-p
    side=unit(np.cross(Z,delta))
    length=np.linalg.norm(delta)
    mid=p+delta*.54-Z*(sz*.15)+side*rnd(-.19,.19)*sz
    points=[p,p+delta*.22+side*rnd(-.13,.13)*sz-Z*sz*.1,mid,mid+delta*.23+Z*.08*sz,end]
    if level:
        wood(m,[p,mid,end],[r,r*.56,r*.25],1,4,1.02)
    else:
        wood(m,points,[r,r*.84,r*.59,r*.42,r*.19],1,7,.98)
    runs=[]
    for j in range(3):
        q=points[2+j]
        v=unit(delta+rnd(-.35,.35)*length*side+Z*.2*length)
        direction=unit((.76-j*.27)*side*((-1)**(j+seed))+.48*v+Z*rnd(.04,.75))
        nextp=q+direction*sz*rnd(.32,.68)
        if not level:
            wood(m,[q,(q+nextp)*.5+Z*sz*.065,nextp],[r*.36,r*.23,r*.08],1.07,5)
        runs.append((q,nextp))
    return runs
names=['Pine','Coastal','StonePine','Olive','Oak','Cypress','Juniper','Scrub']
def tree(index,level):
    global rng,rnd
    rng=random.Random(523+index)
    rnd=rng.uniform
    m=Mesh()
    rng2=random.Random(4224+index)
    pine=index<3
    tiny=index>=6
    cypress=index==5
    height=[1550,1160,1270,602,817,1340,175,124][index]
    rad=[34,29,39,23,29,17,5,4][index]
    canopy=[381,367,500,304,352,112,112,117][index]
    stem=[.46,.33,.51,.19,.28,.89,.16,.12][index]
    t=height*stem
    lean=horizontal(rnd(0,tau))*[50,179,73,56,94,15,12,16][index]
    hbase=np.array([0.,0.,-72 if not tiny else -25])
    heights=[-.08,0,.12,.33,.5,.75,1,1.12]
    points=[]
    for j,fraction in enumerate(heights):
        offset=rad*rnd(.08,.51)
        pt=Z*t*fraction+lean*max(fraction,0)**1.37+horizontal(.44*j)*offset
        points.append(pt if j else hbase)
    base=points[6]
    radii=[k*rad for k in [1.32,1.39,1.08,.96,.94,.87,.68,.32]]
    if not tiny:
        if not level:
            wood(m,points,radii,1.08,13,tile=218)
            for i in range(7):
                drift=horizontal(i*tau/7+rnd(-.25,.25))
                anchor=points[1]
                width=rad*rnd(.47,.67)
                wood(m,[anchor+Z*rad*1.72,anchor+drift*rad*1.26+Z*rad*.28,anchor+drift*rad*2.35-Z*rad*.4,
                        anchor+drift*rad*2.95-Z*rad*1.34],[width,width*1.15,width*.44,width*.09],.91,6,tile=140)
        else:
            wood(m,points[::2],radii[::2],1.05,6)
    if cypress:
        for i in range(82 if level==0 else 34):
            a=i*2.39996323
            f=(i+.4)/(82 if not level else 34)
            pt=base*f
            radius=canopy*(.52+.49*sin(pi*f)**.71)*(1.12-.45*f)
            end=pt+horizontal(a)*radius*rnd(.57,.98)+Z*rnd(149,211)
            if not level and i%2==0:
                wood(m,[pt,(pt+end)*.5-Z*27,end],[5,4,.9],.77,4)
            bud(m,pt,unit(end-pt),radius*(1.71 if level else 1.22),285 if level else 236,4,.79+.21*f,weight=1+3*f,cen=pt-Z*98)
            if not level:
                bud(m,pt*.3+end*.7,Z+horizontal(a),radius*.91,168,0,.8+.22*f,weight=2+2*f,cen=pt)
        return m
    # Spine junctions are identical at all detail levels.
    count=[18,14,16,11,13,16,10,9][index]
    ends=[]
    for i in range(count):
        u=(i+.6)/count
        layer=(.18+.75*u)
        a=i*2.39996323+rng2.uniform(-.45,.45)
        B=points[rng2.choice([5,6,6,7])] if not tiny else O
        if pine and index!=2:
            B=base+Z*(u-.4)*.36*(height-t)
            if not level and i%6==0:
                wood(m,[base,B],[11,8],.86,5)
        h=height*(1.02 if not tiny else .98)
        r=(1-.84*u**1.64)*rng2.uniform(.72,1.01)
        z=height-t
        dz=(.19+.57*u)*z
        if index==2:dz=(.48+.38*u)*z
        if index==3 or index==4:dz=(.24+.55*u)*z
        if tiny:dz=(.18+.6*u)*z
        trend=Z*(t+dz)+lean+horizontal(a)*r*canopy
        size=canopy*rng2.uniform(.33,.56)
        if pine and index!=2:size*=1.24
        ends.append((i,u,a,B,trend,size))
    if pine and index!=2:
        wood(m,[points[4],base,base+Z*(height-t)*.25],[rad*.87,rad*.58,rad*.13],.86,6)
    for i,u,a,B,E,size in ends:
        f=1 if pine else .81
        if not tiny and (i%2==0 or not level):
            runs=split(m,B,E,rad*rnd(.23,.44),size,level,i)
        else: runs=[(B,E)]
        # Branches beyond the stem are shorter near the crown. Each carries asymmetric branch sprays.
        k=(.95 if pine else .98)*(.76+.32*u)*rnd(.9,1.09)
        if index==7: k=1.04
        if level:
            n=7 if not tiny else 4
            for j in range(n):
                along=unit(E-B)+1.2*horizontal(a+tau/n*j)+Z*(1.28 if j%2 else -.56)
                length=size*1.42
                if tiny:length*=1.37
                pos=E-(E-B)*(.42 if tiny else .2)
                if j==0:pos=B+(E-B)*.46
                key=rng.choice([0,4]) if pine else ([1,5,1][i%3] if index==3 else 3 if index==6 else 2)
                bud(m,pos,along,length*1.13,length,key,k*1.06,weight=3+.31*u,cen=E-Z*size*.61,flip=j%2)
        else:
            if tiny:
                wood(m,[B-Z*10,E*.68-Z*11,E],[rad,rad*.53,.86],1,5,tile=97)
            for h,(q,e) in enumerate(runs):
                n=(6 if not tiny else 7)
                for j in range(n):
                    pole=horizontal(j*2.4+a+h)+Z*rnd(-.7,1.1)
                    along=unit(e-q)*rnd(.55,1.21)+pole
                    length=size*rnd(.46,1.07)*(1.58 if tiny else 1)
                    pos=q+(e-q)*rnd(-.11,1.)
                    key=rng.choice([0,4]) if pine else (rng.choice([1,5]) if index==3 else 3 if index==6 else 2)
                    bud(m,pos,along,length*rnd(.9,1.58),length,key,k*rnd(.87,1.21),weight=2.7+.3*u,cen=e-Z*size*.26,flip=j%2)
    if not level and not tiny:
        for i,j in enumerate([2,4,4,5,6,6,6]):
            p=points[j]
            d=horizontal(i*2.4)
            end=p+d*rnd(64,142)+Z*rnd(-34,55)
            mid=p+(end-p)*.51-Z*18
            wood(m,[p,mid,end],[rad*.24,rad*.15,.9],.89,6)
            wood(m,[mid,mid+d*24+Z*27],[rad*.11,.6],.87,4)
    return m

def ground(index,level):
    rng.seed(410+index)
    m=Mesh()
    groups=[[0,4],[1,7],[2,5],[0,2,4],[3,4],[1,3,7]][index]
    for j in range(5 if level else 10):
        loc=horizontal(j*2.4)*rnd(5.,62.)-Z*rnd(2.,11.)
        direction=Z+horizontal(j*2.4)*rnd(.02,.47)
        size=rnd(28.,67.)*(.75 if index==2 else 1.)
        key=rng.choice(groups)
        bud(m,loc,direction,(1.78 if level else 1.29)*size,size,key+6,rnd(.85,1.02),(.78,1),rnd(1.7,4.1),.31,flip=j%2)
    return m
if __name__=='__main__':
    for i,name in enumerate(names):
        for level in range(2):
            tree(i,level).save('Grove'+name,level)
    for i in range(6):
        for level in range(2):ground(i,level).save('Herb'+str(i),level)
