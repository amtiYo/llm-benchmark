"""Large structural remnants after the upper floors have landed.
Uses the same contact raster, fractured aggregate and twisted steel as the loose rubble.
"""
from pathlib import Path
import math,sys,subprocess
root=Path(__file__).absolute().parents[2]
sys.path.insert(0,str(root/'Art/Rubble'))
from piles import *

def enlarged(draw,scale=1.65):
    def gn(L):
        draw(L)
        for r in L.records:r['pos']*=scale
    return gn
def joist(L):
    cracked(L,(244,52,32),561,Core,Cast,n=19)
    for k in range(3 if L.hi else 2):
        y=-16+16*k
        L.pipe([(75,y,-11),(117,y,-11),(139,y+7,-7),(144+14*k,y-2,14),(161,y+12,21+9*k)],1.9,Rib,6 if L.hi else 3,caps=L.hi)
    if L.hi:
        L.pipe([(131,-16,-11),(131,14,-11),(133,18,8),(131,-15,11)],1.14,Rib,4,closed=True)
        for i in [1,-1]:L.pipe([(-65,i*18,-8),(-122,i*18,-4),(-146,i*19,i*7),(-160,i*21,i*12)],1.44,Rib,6)
def slabwall(L):
    pts=[(-91,-61),(-72,-77),(-22,-81),(19,-74),(83,-84),(94,-28),(66,4),(86,17),(76,39),(85,70),(21,85),(-58,61),(-84,65)]
    hull(L,pts,28,Wash,Mortar,41,bevel=.16)
    if L.hi:
        for i in range(-2,3):
            y=i*16
            L.pipe([(41,y,2),(72,y,2),(94,y+1,3),(121-i*15,y+15,6+i*7)],.97,Iron,5,caps=True)
def segment(k):
    palette=[Char,Core,Brick,Mortar,Cotta,Dust,Stone,Stone]
    p=Pile(str(k),278+k,(182,146,[69,61,72,48][k]),Core if k!=3 else Cinder)
    r=p.r
    for i,angle in enumerate([20,99,190,252,302]):
        x,y=np.cos(angle*math.pi/180)*83,np.sin((angle+k*21)*math.pi/180)*74
        scale=1 if i%2 else .8
        dims=(r.uniform(92,183)*scale,r.uniform(65,99),r.uniform(21,46))
        mat=r.choice((Cast,Wash,Stone,Mortar))
        p.place(lambda L:cracked(L,dims,111+34*k+i,mat,Core,n=13),(x,y),(r.uniform(-27,27),r.uniform(-21,21),angle+91),
                cap=109,load=2,sink=11)
    layouts=[
        [(slabwall,(-16,3),(-18,10,26),114),(joist,(-1,46),(-16,20,6),151),
        (enlarged(brickwall,1.14),(-41,-71),(19,5,-11),124)],
        [(enlarged(brickwall,1.79),(-49,-6),(-16,-28,-28),141),(enlarged(steelpad,1.45),(34,21),(-16,11,45),151),
        (enlarged(beam,1.25),(18,-31),(-12,-19,7),166)],
        [(enlarged(beam,1.65),(-7,1),(-7,-15,15),152),(slabwall,(17,53),(-37,14,-27),156),
        (enlarged(brickwall,1.17),(21,-61),(18,14,25),139)],
        [(enlarged(shutter,1.51),(-23,-46),(-21,11,-41),129),(enlarged(beam,1.47),(8,-21),(22,-12,8),155),
        (enlarged(steelpad,1.21),(-59,0),(46,2,7),141)],
    ]
    for fn,xy,a,h in layouts[k]:
        p.place(fn,xy,a,sink=11,cap=h)
    for n in range(7):
        a,b=p.locate(.25,.74)
        dims=(r.uniform(66,153),r.uniform(10,21),r.uniform(8,21))
        f=lambda L:wood(L,dims,3+k*31+n)
        p.place(f,(a,b),(r.uniform(-21,32),r.uniform(-29,27),r.uniform(-180,180)),cap=157,sink=7,low=n<5)
    for n in range(78):
        a,b=p.locate(.21,1)
        size=r.uniform(12,48)
        ms=r.choice(palette)
        p.place(lambda L:gravel(L,(size,size*.65,size*.51),2260+n+k*386,ms),
            (a,b),(r.uniform(-31,31),r.uniform(-28,28),r.uniform(-180,180)),cap=177,sink=4,low=n<29)
    p.scatter(palette,(27,48,100),1.2,5)
    return p.done()
if __name__=='__main__':
    hdr='#pragma once\nnamespace BWRemains\n{\ninline const BWRubble::FDebris Ruins[]={\n'
    for k in range(4):
        meshes=segment(k)
        for j,L in enumerate(meshes):
            name='Ruin'+str(k)
            out=root/('Art/World/LOD' if j else 'Content/Models')/(name+('_1' if j else '')+'.bwm')
            raw=root/'.local/tmp'/('rough'+str(k)+'.bwm')
            L.write(raw)
            subprocess.run([str(root/'Art/People/bake'),str(raw),str(out),str(48),str(.61 if j==0 else .54),str(112 if j==0 else 51)],check=True)
            a,b,size=L.extent()
            print(out.name,L.nt,np.round(size,1),flush=True)
            if j==0:
                x,y,h=[float(v) for v in size]
                hdr+='    {TEXT("%s"),FVector(%.2f,%.2f,%.2f),EStuff::Concrete,%.2ff},\n'%(name,x,y,h,max(x,y)*.55)
    (Path(__file__).parent/'Remains.inl').write_text(hdr+'};\n}\n')
