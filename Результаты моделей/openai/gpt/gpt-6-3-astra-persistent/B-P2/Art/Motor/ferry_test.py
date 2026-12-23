"""Verify deck tread heights, clearance rays and breakable glazing in the shipping meshes."""
import re
import sys
import collections
import sight_test as query
from ferry import WORK,DEST,HERE,STAIRS,LOOT,half
import numpy as np

temp='--temp' in sys.argv
query.DEST=WORK if temp else DEST
header=((WORK if temp else HERE)/'Ferry.inl').read_text()
names=re.findall(r'\{TEXT\("Mot(Ferry\w+)"\), BWAero::',header)
assert names and len(names)==len(set(names))
boxes=np.array([query.mesh(n)[-2:]for n in names])
stats=collections.Counter()
errors=collections.Counter()
up=np.array((0.,0.,1.))
def first(p,d,reach=np.inf):
    o=np.asarray(p,dtype=float);u=np.asarray(d,dtype=float)
    inv=1/np.where(np.abs(u)<1.e-14,1.e-14,u)
    a,b=(boxes[:,0]-o)*inv,(boxes[:,1]-o)*inv
    enter=np.minimum(a,b).max(axis=1)
    exit=np.maximum(a,b).min(axis=1)
    cand=np.flatnonzero((enter<reach)&(exit>=0.)&(exit>=enter))
    hit=min([(query.hit(names[i],o,u,near=.007),names[i])for i in cand],default=(np.inf,''))
    return hit
def check(tag,condition,*args):
    stats[tag]+=1
    if not condition:
        errors[tag]+=1
        if errors[tag]<7:print('FAILED',tag,*args)
def tread(tag,x,y,z,tol=2.,clearance=185.):
    p=np.asarray((x,y,z))
    floor,model=first(p+up*57.,-up,57.+tol)
    check(tag+' tread',abs(floor-57.)<=tol,p,model,round(57.-floor,1))
    top,model=first(p+up*6.,up,clearance)
    check(tag+' overhead',top+6.>=clearance,p,model,round(top+6.,1))

# Distinguish the individual step surfaces from the sloped physical support.
for start,end,y,z0,z1 in STAIRS:
    n=28 if z1-z0>400 else 20
    for i in range(n):
        for dy in (-65,0,65):
            tread('stairs',start+(i+.5)*(end-start)/n,y+dy,z0+(i+1)*(z1-z0)/n)
for x,y,z in LOOT:tread('loot',x,y,z)
for x in np.linspace(1.,843.,30):
    for y in (-401.,.1,401.):
        tread('ramp',x,y,280.+60.*x/850.,tol=3.1,clearance=412.)
for x in np.linspace(880.,7460.,37):
    for y in (-407.,-289.,-.1,289.,407.):
        tread('garage',x,y,340.,clearance=412.)
for h in (372.,571.,752.):
    for y in np.linspace(-423.,423.,45):
        length,n=first((-11.,y,h),(1.,0.,0.))
        check('vehicle lane',length>=7660.,y,h,n,length)
for x in np.linspace(7799.,8907.,21):
    for s in (-1.,1.):
        # Stay a metre from the sloping deck edge, outside the deck bitts.
        y=half(x)-97.*np.hypot(1.,half(x+.5)-half(x-.5))
        if abs(x-8611.)<69 and abs(y-323.)<59:continue
        if abs(x-7791.)<69 and abs(y-733.)<59:continue
        tread('bow',x,s*y,820.)
for x in np.linspace(3180.,5890.,31):
    for s in (-1.,1.):tread('sides',x,s*679.,820.)
for x in np.linspace(2850.,5990.,50):
    tread('sun',x,-.73,1160.,tol=3.3)

# Each bridge and saloon glazing section must be visible from outside.
# The same triangle must also let the player see out of the undamaged pane.
for name in names:
    if 'Glass' not in name and 'Window' not in name:continue
    tris=query.mesh(name)[0].reshape(-1,3,3)
    normals=np.cross(tris[:,2]-tris[:,0],tris[:,1]-tris[:,0])
    area=np.linalg.norm(normals,axis=1)
    i=np.argmax(area)
    p=tris[i].mean(axis=0)
    n=normals[i]/area[i]
    outward=np.asarray((1.,0.,0.)) if 'Front' in name else np.asarray((0.,np.sign(p[1]),0.))
    check('glass orientation',n@outward>.57,name,p,n)
    # Aim well clear of thin wipers and mullions.
    for a,b in ((.33,.33),(.21,.56),(.15,.16)):
        spot=tris[i,0]*(1.-a-b)+tris[i,1]*a+tris[i,2]*b
        inner=query.hit(name,spot-31.*n,n,near=.02)
        outer=query.hit(name,spot+31.*n,-n,near=.02)
        if inner>62. and abs(outer-31.)<.1:break
    check('glass visibility',inner>62. and abs(outer-31.)<.1,name,p,outer,inner)
for tag,count in sorted(stats.items()):print(tag,count)
if errors:raise SystemExit(str(errors))
print('Passed',sum(stats.values()),'triangle checks')
