"""Generate reusable lower and upper arm segments matching our first-person kit.
Run in a separate Python process so Art/Arms and Art/Motor can use their own atlases.
"""
import os,sys,struct,math
from pathlib import Path
import numpy as np
ROOT=Path(__file__).parent.resolve()
WORK=ROOT/'.cache'
WORK.mkdir(exist_ok=True)
os.environ['TMPDIR']=str(WORK)
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT.parent/'Arms'))
from action_hands import (Mesh,REFLECT,I,O,clenched,sleeve,ellipse,thread,bake,
                          box,beam,hose,mark,profile,cyl,ribbon,uv,SLEEVE,TAPE,STITCH,TWILL,
                          RUBBER,CORD,PLATE,PAD,SEAM,NYLON,DULL,LEATHER,STEEL)

def output(tag,g):
    v,i=g.data()
    # Our scene inspector culls outward normals with UE triangle order.
    v['n']/=np.linalg.norm(v['n'],axis=1)[:,None]
    p=v['p'][i].astype('d')
    fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    flipped=(fn*v['n'][i].mean(axis=1)).sum(axis=1)>0
    i[flipped]=i[flipped,::-1]
    bake([(v,i)],samples=43,radius=4.2,strength=.44)
    tmp=WORK/('Mot'+tag+'.bwm')
    with open(tmp,'wb')as f:
        f.write(struct.pack('<4sII',b'BWM1',len(v),i.size))
        f.write(v.tobytes());f.write(i.tobytes())
    tmp.replace(ROOT.parent.parent/'Content'/'Models'/tmp.name)
    print(tag,len(v),'vertices',len(i),'triangles')
def arm(left):
    side='L' if left else 'R'
    g=Mesh('grip')
    with g.group(axes=REFLECT if left else I):clenched(g,tight=True)
    output('Grip'+side,g)
    g=Mesh('sleeve')
    sleeve(g,O,(-30.3,0,0),left,left,8 if left else 14)
    # A rounded elbow overlaps the upper arm at acute and extended bends.
    ellipse(g,[(-38.3,1.9,1.6),(-37.1,4.7,4.6),(-35.6,6.1,6.2),(-33,6.9,6.6),
               (-31,6.8,6.4),(-29,6,6.1)],SLEEVE,n=19,wrinkle=.035,warp=.121,bias=30,caps=True)
    output('Sleeve'+side,g)
def upper():
    g=Mesh('upper')
    # +X points from shoulder towards elbow. Origin is the shoulder socket.
    profile=[(-6.3,2.1,2.3),(-4.3,5.51,5.91),(-.13,7.37,7.86),(2.6,8.22,8.67),
             (4.6,8.06,8.83),(7.2,7.84,8.6),(10,7.63,8.22),(14.4,7.26,7.91),
             (18.9,7.24,7.83),(23.1,6.99,7.12),(25.1,7.1,7.7),
             (27.2,6.51,6.95),(29.2,7.18,7.55),(31.1,6.51,6.89),(33,5.11,5.87),
             (35.8,3.98,3.59),(37.9,.92,1.11)]
    ellipse(g,profile,SLEEVE,n=22,wrinkle=.073,warp=.371,bias=-14,caps=True)
    ellipse(g,[(20.43,6.62,6.89),(20.68,7.61,8.07),(21.03,7.68,8.19),
               (22.77,7.63,8.12),(23.16,7.59,8.06),(23.26,6.58,6.77)],
            TAPE,n=22,wrinkle=.031,warp=.12,bias=-20,uf=.58)
    for v in (-1,1):
        thread(g,[(x,v*r,0)for x,r,h in profile[2:10]],STITCH,r=.033,step=.83)
    output('UpperArm',g)

def boot(g):
    # Heel centre at the origin. Sole down, laces rising into the shin.
    low=[(-5.3,-4.4),(2.2,-4.68),(9.4,-5.27),(16.4,-5.09),(19.8,-3.87),
         (20.6,-1.97),(20.6,2.1),(19.8,3.98),(16.4,5.04),(8.2,5.19),
         (2.1,4.62),(-5.2,4.37),(-6.19,3.36),(-6.53,0),(-6.21,-3.36)]
    profile(g,'z',low,0,2.79,RUBBER,b=.52,smooth=True)
    profile(g,'z',low,2.51,3.59,PAD,b=.34,smooth=True)
    box(g,(6.4,0,4.86),(24.4,9.43,5.69),LEATHER,b=1.41,r=2.61,steps=2)
    box(g,(15.8,0,4.83),(8.9,10.05,5.26),CORD,b=1.32,r=2.8,steps=2)
    with g.group(at=(.2,0,4.2),rot=(83,183,0)):
        ellipse(g,[(0,4.31,5.48),(4.5,4.86,5.96),(7.7,5.21,6.03),
                   (10.3,5.01,5.54),(14,5.23,5.92),(16.9,5.66,6.17),
                   (18.2,5.17,5.82)],TWILL,n=13,wrinkle=.041,warp=.16)
        ellipse(g,[(14.2,5.24,5.79),(14.77,5.73,6.28),(15.9,5.77,6.43),
                   (16.27,5.39,5.96)],PAD,n=13)
    with g.group(at=(8.26,0,8.89),rot=(-32,0,0)):
        box(g,O,(12.21,6.56,3.77),LEATHER,b=1.13)
        box(g,(0,0,1.77),(10.89,5.04,.89),SEAM,b=.37)
        for i in range(4):
            x=(i-1.5)*2.21
            for s in (-1,1):
                beam(g,(x-1.19,2.46*s,2.26),(x+1.23,-2.61*s,2.33),.18,TAPE,n=5)

def knee(g):
    # Sewn pocket and injection moulded pad over a bent knee.
    def crown(x,y,extra=0.):
        return 2.98-.046*x*x-.079*y*y-.019*max(0.,x)**2+extra
    def shell(m,span,width,lift,rim):
        rows=[];tex=[]
        for i,k in enumerate((-1.,-.93,-.77,-.51,-.24,0,.24,.51,.77,.93,1.)):
            edge=(1.,.26,.05,0,0,0,0,0,.05,.26,1.)[i]
            x=k*span
            w=width*(.63 if i in (0,10) else .83 if i in (1,9) else .978 if i in (2,8) else 1.)
            row=[];coords=[]
            for j in range(13):
                y=w*(6-j)/6
                bevel=rim*max(edge,1 if j in (0,12) else .19 if j in (1,11) else 0)
                row.append((x,y,crown(x,y,lift-bevel)))
                coords.append(uv(m,x*.67,y*.67))
            rows.append(row);tex.append(coords)
        ribbon(g,rows,m,closed=False,tex=tex)
        outline=rows[0]+[r[-1] for r in rows[1:]]+list(reversed(rows[-1][:-1]))+[r[0] for r in rows[-2:0:-1]]
        bottom=[(x,y,z-1.42)for x,y,z in outline]
        ribbon(g,[bottom,outline],m,closed=True)
    shell(TWILL,8.65,7.23,.09,.39)
    shell(CORD,7.71,6.78,.41,.42)
    shell(PLATE,6.73,6.09,.91,.49)
    shell(PAD,5.51,5.17,1.23,.42)
    for x in (-3.81,-1.34,1.34,3.81):
        hose(g,[(x,y,crown(x,y,1.27)) for y in range(-4,5)],.32,PLATE,n=5)
    for s in (-1,1):
        for t in (-1,1):
            x=4.46*t;y=s*4.31;z=crown(x,y,1.25)
            cyl(g,'z',(x,y,z),.31,.27,DULL,n=7)
            cyl(g,'z',(x,y,z+.16),.14,.063,STEEL,n=6)
        hose(g,[(x,6.39*s,crown(x,6.39,.36)) for x in range(-5,6)],.083,STITCH,n=4)
    for x in (-7.92,7.96):
        hose(g,[(x,y,crown(x,y,.19))for y in range(-5,6)],.083,STITCH,n=4)

def seated():
    g=Mesh('seated')
    # Seated hip centre. Gentle thigh separation gives the cyclic room to move.
    for side in (-1,1):
        with g.group(at=(0,10.6*side,0),rot=(3.8,side*11.4,0)):
            thigh=[(-8.1,7.61,8.56),(-4.3,9.16,9.79),(-.91,9.39,10.17),
                   (4.11,9.57,10.73),(6.1,9.15,10.23),(8.7,9.38,10.37),
                   (12.27,8.89,9.91),(16.7,8.76,9.83),(19.4,8.39,9.23),
                   (21.61,8.47,9.4),(22.91,7.72,8.69),(24.38,8.26,9.21),
                   (25.93,7.81,8.73),(28.81,8.03,8.84),(30.61,7.67,8.64),
                   (33.4,7.77,8.31),(35.2,7.64,8.03),(37.9,7.11,7.61),
                   (40.2,5.82,5.93),(42.7,3.1,3.74)]
            ellipse(g,thigh,SLEEVE,n=19,wrinkle=.064,seed=8+side*2,
                    warp=.54,bias=-23.1,caps=True,uf=.86)
            for q in (1,-1):
                seam=[(x,q*y,.05)for x,y,z in thigh[2:14]]
                hose(g,seam,.117,TAPE,n=4)
            # Cinch strap and keeper immediately above the pad.
            ellipse(g,[(25.1,7.6,8.1),(25.5,8.38,9.24),(26.04,8.49,9.39),
                       (28.61,8.51,9.44),(29.15,8.38,9.34),(29.4,7.43,7.9)],
                    CORD,n=17,wrinkle=.029,seed=9,warp=.17,uf=.74,bias=-29.)
            with g.group(at=(27.2,-4.2*side,8.06),rot=(0,0,-side*28)):
                box(g,O,(4.1,4.23,1.04),PLATE,b=.42)
                box(g,(0,0,.54),(2.61,5.81,.49),TAPE,b=.19)
                for x in (-1.71,1.71):
                    box(g,(x,0,.62),(.53,3.96,.6),PAD,b=.21)
            # Canted cargo pocket follows the outer thigh.
            with g.group(at=(14.35,5.1*side,8.01),rot=(-2.1,-2.4*side,side*34)):
                box(g,(0,0,-.52),(16.5,11.38,3.13),TAPE,b=1.12,r=1.37,steps=2)
                box(g,O,(15.9,10.78,2.97),SLEEVE,b=.91,r=1.21,steps=2)
                box(g,(-5.35,0,1.37),(5.67,11.61,1.49),SLEEVE,b=.53)
                for y in (-3.81,3.81):
                    box(g,(-3.11,y,1.61),(3.91,1.46,1.09),TAPE,b=.17)
                thread(g,[(-2.87,-5.11,2.16),(-2.87,5.11,2.16)],STITCH,r=.043,step=.68)
                if side<0:
                    box(g,(1.13,-2.11,1.46),(3.11,5.16,.47),CORD,b=.17)
                    mark(g,'tab',(1.13,-2.11,1.73),4.3,1.97,'top')
                else:
                    for y in (1.13,3.68):
                        box(g,(3.49,y,1.37),(7.1,1.68,.64),TAPE,b=.21)
        with g.group(at=(35.9,17.42*side,2.36),rot=(-69.7,-8.7*side,0)):
            shin=[(-4,4.7,5.7),(-1,7.32,7.29),(3.1,7.37,7.61),(5.31,7.04,7.21),
                  (7.66,7.21,7.39),(10.2,6.8,7.36),(13.42,6.71,6.98),
                  (15.96,6.44,6.83),(18.1,6.76,6.81),(20.4,6.01,6.43),
                  (22.3,6.31,6.39),(24.6,5.43,5.32)]
            ellipse(g,shin,SLEEVE,n=16,wrinkle=.067,warp=.38,seed=11+side,bias=5)
        with g.group(at=(39.96,17.55*side,6.08),rot=(-41.6,side*11.34,0)):
            knee(g)
        with g.group(at=(44.1,16.3*side,-30.73),rot=(0,-side*4.74,0)):
            boot(g)
    output('Seated',g)
if __name__=='__main__':
    if 'seated' not in sys.argv:
        arm(True);arm(False);upper()
    seated()
