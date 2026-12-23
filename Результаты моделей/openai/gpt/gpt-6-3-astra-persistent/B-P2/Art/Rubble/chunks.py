"""Small debris for short-lived airborne fragments. Each pair is centered
around the volume centroid of its close geometry so smaller facets rotate
around the same point when switching LOD.
"""
from fracture import *

def spall(L):
    p=[(-17,-9),(-7,-12),(13,-14),(19,-3),(12,4),(16,7),(9,14),(-3,12),(-7,8),(-17,5)]
    hull(L,p,9,Cast,Core,71,bevel=.13)

def bar(L):
    cracked(L,(22,16,10),73,Cast,Core,.22,n=9)
    L.pipe([(-18,1,1),(-8,1,1),(10,1,1),(26,4,0),(33,4,7)],1.03,Rib,5 if L.hi else 3,caps=L.hi)
    if L.hi:L.rod((-3,-4,-1),(16,-5,-1.7),.76,Rib,4)

def plaster(L):
    p=[(-15,-4),(-4,-9),(6,-13),(16,-5),(15,5),(9,4),(-2,8),(-7,6),(-16,4)]
    hull(L,p,3.8,Wash,Stone,46,bevel=.21)

def oak(L):
    wood(L,(22,5.1,3.41),53,tone=.89,m=Heart,split=.27)
    if L.hi:
        with L.at((8,-1.6,.47),angles=(0,-6,9)):
            wood(L,(16,1.76,1.44),41,m=Timber,split=.24)

def lath(L):
    wood(L,(43,11.3,5.3),313,m=Timber,split=.14)
    if L.hi:
        L.pipe([(7.1,3.4,1.7),(7.7,3.4,5.3),(8.8,3.6,6.7),(12.3,3.6,7.6)],.31,Iron,4)
        L.pin((12.3,3.6,7.6),.84,.41,Zinc,unit(X+.27*Z),6)

CHUNKS=[
    ('Pebble','Concrete',lambda L:cracked(L,(11.4,8.1,6.2),11,Core,Core,.44,n=7)),
    ('Block','Concrete',lambda L:cracked(L,(24,18.7,15),59,fade(Cast,.9),Core,.23,n=9)),
    ('Spall','Concrete',spall),
    ('Rod','Concrete',bar),
    ('HalfBrick','Plaster',lambda L:brick(L,(19,14.4,11.2),seed=43,holes=True)),
    ('Stucco','Plaster',plaster),
    ('Ashlar','Stone',lambda L:cracked(L,(34.7,25,17.4),94,Stone,Chalk,.23,n=11)),
    ('Sherd','Roof',lambda L:pane(L,(13,10,3.9),seed=67,old=.81)),
    ('Pantile','Roof',lambda L:pane(L,(35,21,8.9),seed=71)),
    ('Splinter','Timber',oak),
    ('Lath','Timber',lath),
    ('Channel','Metal',lambda L:girder(L,(43,7.4,12.4),seed=15,style=fade(Steel,.79),sag=4.4)),
    ('Tin','Metal',lambda L:tin(L,(23,14,9),seed=36,style=Steel,ribs=1)),
    ('Clad','Metal',lambda L:tin(L,(44,26,12),seed=159,style=Sheet,ribs=2)),
]

def centroid(r,f):
    """Signed volume integration, with an area fallback for an open shell."""
    p=r['pos'][f].astype(float)
    a,b,c=p.transpose(1,0,2)
    vol=np.sum(a*np.cross(b,c),axis=1)
    if abs(vol.sum())>.0001:
        center=np.sum((a+b+c)*vol[:,None],axis=0)/(4*vol.sum())
        if np.all(center>=p.min((0,1))) and np.all(center<=p.max((0,1))):return center
    area=np.linalg.norm(np.cross(b-a,c-a),axis=1)
    return np.sum((a+b+c)*area[:,None],axis=0)/(3*area.sum())

def models(name,fn):
    levels=[]
    for level in [0,1]:
        L=Broken(name,level)
        fn(L)
        L.radius=6.7;L.strength=.32
        if not level:center=centroid(*L.finish())
        for r in L.records:r['pos']-=center
        levels.append(L)
    return levels
