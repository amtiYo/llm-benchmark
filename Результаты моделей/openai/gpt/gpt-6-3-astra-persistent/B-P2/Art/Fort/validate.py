"""Offline placement, support graph and path checks for Fort Iris."""
from iris import *
from check import measure
from PIL import Image
from scipy import ndimage as nd

def line(a,b,step=12):
    return np.linspace(a,b,max(2,1+ceil(np.linalg.norm(v(a)-v(b))/step)))
def blocked(g,points,radius,height,strict=False,step=.01):
    points=v(points)
    result=np.zeros(len(points),bool)
    for name,p in g.parts.items():
        for center,half,yaw,rise in p.boxes:
            q=(points-center)@rot(0,0,yaw)
            z=q[:,2]-np.clip(q[:,0],-half[0],half[0])*rise
            gap=np.linalg.norm(np.maximum(0,np.abs(q[:,:2])-half[:2]),axis=1)
            overlap=(gap<radius)&(z<half[2]-step)&(z+height>-half[2]+.01)
            if strict and overlap.any():
                raise AssertionError((name,points[overlap][:6],gap[overlap][:6],center,half,yaw,rise))
            result|=overlap
    return result
def supported(g,points):
    result=np.zeros(len(points),bool)
    for p in g.parts.values():
        if p.section!='Deck':continue
        for center,half,yaw,rise in p.boxes:
            q=(points-center)@rot(0,0,yaw)
            z=q[:,2]-np.clip(q[:,0],-half[0],half[0])*rise
            inside=np.all(np.abs(q[:,:2])<=half[:2]+.1,axis=1)
            result|=inside&(np.abs(z-half[2])<5.1)
    return result
def clearance(g):
    assert len(g.doors)==3 and len(g.stairs)==2
    for a,b,w in g.stairs:
        assert w>145 and b[2]==DECK and a[2]==0
        # The 36 cm capsule touches the next slab roughly 22 cm below the
        # landing. Keep the allowed step below the gameplay step threshold.
        for offset in (-21.,0.,21.):
            centers=line(a,b,5)+X*offset
            blocked(g,centers,36,182,True,23)
            assert supported(g,centers).all()
        sign=1 if a[1]>0 else -1
        blocked(g,line((a[0],0,0),a),36,182,True)
        blocked(g,line(b,v(b)+Y*sign*169),36,182,True)
    paths=[]
    for y in [-49,0,49]:
        paths.append(line((-1196,y,0),(1101,y,0)))
    for x in [-180,-143,-100]:
        paths.append(line((x,1730,0),(x,681,0)))
    paths.extend([line((-898,1134,0),(711,1134,0)),line((-876,-1131,0),(752,-1131,0))])
    paths.append(line((105,1090,DECK),(-552,1090,DECK)))
    paths.append(line((769,1195,435),(1043,1263,435)))
    blocked(g,np.concatenate(paths),36,182,True)
    blocked(g,g.loot,42,110,True)
    assert supported(g,v(g.loot)).all()
    # Test the connected interior on a 15 cm grid. Exclude unsupported
    # exterior points so the test cannot find a route outside the fort.
    x,y=np.meshgrid(np.arange(-1080,1216,15),np.arange(-1710,1711,15))
    for z in [0.,DECK]:
        p=xyz(x,y,z).reshape(-1,3)
        walk=supported(g,p)&~blocked(g,p,36,182,False,4.1)
        region,count=nd.label(walk.reshape(x.shape))
        def zone(p):return region[round((p[1]+1710)/15),round((p[0]+1080)/15)]
        main=zone((0,0,0) if z==0 else (105,1090,DECK))
        assert main>0
        for p0 in g.loot:
            if p0[2]==z:assert zone(p0)==main,(p0,zone(p0),main)
        for a,b,w in g.stairs:
            s=1 if a[1]>0 else -1
            q=v(a)-s*Y*68 if z==0 else v(b)+s*Y*92
            assert zone(q)==main,(q,zone(q),main)
        print('Connected floor z=%d area %.1f sq m'%(z,np.count_nonzero(region==main)*.0225))
    print('Three gate approaches, two sloped staircases, two galleries and %d crate positions clear.'%len(g.loot))
def graph(g):
    # Every linked piece belongs to a directed acyclic support graph.
    assert len(g.links)==len(set(g.links))
    for parent,child in g.links:assert parent in g.parts and child in g.parts
    for k in g.parts:
        pending=[j for i,j in g.links if i==k]
        while pending:
            q=pending.pop()
            assert q!=k
            pending.extend(j for i,j in g.links if i==q)
    for name,p,r,warm in g.lights:assert name in g.parts and r>0
    assert all(1<=len(p.boxes)<=10 for p in g.parts.values())
def verify(g):
    with Image.open(OUT/'Fort.png') as im:
        assert im.size==(4096,4096)
        im.verify()
    actual=set(p.stem for p in OUT.glob('Fort*.bwm'))
    expected=set(g.parts)|{'FortLow'}
    assert actual==expected,(actual-expected,expected-actual)
    graph(g)
    clearance(g)
    rows=['Mesh,Section,Material,Boxes,LOD0,LOD1,LOD2,Xmin,Ymin,Zmin,Xmax,Ymax,Zmax']
    mins=[];maxs=[];tris=[];count=0
    for key,p in g.parts.items():
        count+=len(p.boxes)
        a,x0,x1=measure(OUT/(key+'.bwm'))
        b,y0,y1=measure(LOD/(key+'_1.bwm'))
        c,z0,z1=measure(LOD/(key+'_2.bwm'))
        assert a>=b>=c,(key,a,b,c)
        mins.append(x0);maxs.append(x1);tris.append((a,b,c))
        values=np.r_[x0,x1]
        rows.append(','.join([key,p.section,p.material,str(len(p.boxes)),str(a),str(b),str(c),*('%.2f'%e for e in values)]))
    low=np.min(mins,axis=0);high=np.max(maxs,axis=0)
    assert low[0]>=-1200 and high[0]<=1200 and low[1]>=-1750 and high[1]<=1750,(low,high)
    assert low[2]>=-90 and high[2]<1600
    print(g.name,len(g.parts),'pieces',count,'boxes',np.sum(tris,axis=0),'triangles')
    print('Bounds',low.round(2),high.round(2),'dimensions',(high-low).round(2))
    t,a,b=measure(OUT/'FortLow.bwm')
    assert 500<t<7000
    print('Proxy',t,'triangles')
    (ART/'FortBounds.csv').write_text('\n'.join(rows)+'\n')

if __name__=='__main__':verify(build(2))
