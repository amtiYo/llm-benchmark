"""Offline placement, support graph and path checks for Porto Alba."""
from station import *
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
    assert len(g.doors)==5 and len(g.stairs)==2
    for j,(a,b,w) in enumerate(g.stairs):
        assert w>145 and b[2]==DECK and a[2]==0
        axis=Y if j==0 else X
        side=X if j==0 else Y
        for offset in (-34.,0.,34.):
            centers=line(a,b,5)+side*offset
            blocked(g,centers,36,182,True,21)
            assert supported(g,centers).all()
        blocked(g,line(v(a)-axis*131,a),36,182,True)
        blocked(g,line(b,v(b)+axis*131),36,182,True)
    paths=[]
    def route(z,*seq):
        for a,b in zip(seq[:-1],seq[1:]):paths.append(line(local(a,z),local(b,z)))
    for y in [303,330,358]:route(0.,(-2171.,y),(539.,y))
    route(0.,(-1060.,330),(-1060.,418))
    route(0.,(-700.,330),(-700.,1953))
    route(0.,(-175.,330),(-175.,-1910))
    route(0.,(516.,-400),(516.,940.))
    for y in (-400.,940.):
        for d in (-26.,0.,26.):route(0.,(516.,y+d),(2141.,y+d))
    route(0.,(-700.,1742),(144.,1742))
    route(DECK,(-1060.,1200),(-1060.,1356.),(-304.,1356.),(-83.,1003.),(-58.,301.),(909.,310.))
    route(DECK,(926.,1742.),(1100.,1742.),(1100.,1235.),(732.,1235.),(736.,310.))
    blocked(g,np.concatenate(paths),36,182,True)
    assert supported(g,np.concatenate(paths)).all()
    # Full covered vehicle through-lane, in both directions. The visual
    # clearance bar is at 460 cm above the centre of the asphalt.
    p=np.concatenate([line((-2182.,y,0),(2169.,y,0),17) for y in np.linspace(-1820.,-1140.,35)])
    blocked(g,p,.1,455,True)
    assert supported(g,p).all()
    if g.loot:
        blocked(g,g.loot,43,122,True)
        assert supported(g,v(g.loot)).all()
    # Flood-fill the walkable slabs on each floor and test each supplied site.
    x,y=np.meshgrid(np.arange(-2190,2191,15),np.arange(-1995,1996,15))
    for z in [0.,DECK]:
        p=xyz(x,y,z).reshape(-1,3)
        walk=supported(g,p)&~blocked(g,p,36,182,False,4.1)
        region,count=nd.label(walk.reshape(x.shape))
        def zone(p):return region[round((p[1]+1995)/15),round((p[0]+2190)/15)]
        main=zone((516,330,0) if z==0 else (507,310,DECK))
        assert main>0
        for p0 in g.loot:
            if p0[2]==z:assert zone(p0)==main,(p0,zone(p0),main)
        for j,(a,b,w) in enumerate(g.stairs):
            axis=Y if j==0 else X
            q=v(a)-axis*69 if z==0 else v(b)+axis*92
            assert zone(q)==main,(q,zone(q),main)
        print('Connected floor z=%d area %.1f sq m'%(z,np.count_nonzero(region==main)*.0225))
    print('Five doors, two sloped staircases, a 680 cm vehicle lane and %d crate positions clear.'%len(g.loot))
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
    for k,p in g.parts.items():
        if p.material=='Glass':
            assert p.section=='Pane' and any(child==k for parent,child in g.links),k
    assert len(set(g.loot))==14
def verify(g):
    with Image.open(OUT/'Terminal.png') as im:
        assert im.size==(4096,4096)
        for key,(x,y,w,h) in alba_atlas.PORT.items():
            arr=np.array(im.crop((x,y,x+w,y+h)))
            if key=='white':assert np.min(arr)==255
            else:assert arr.std((0,1)).max()>7,key
    actual=set(p.stem for p in OUT.glob('Terminal*.bwm'))
    expected=set(g.parts)|{'TerminalLow'}
    assert actual==expected,(actual-expected,expected-actual)
    graph(g)
    clearance(g)
    print('Links',len(g.links),'glass groups',sum(x.material=='Glass' for x in g.parts.values()),'lights',len(g.lights))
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
    assert low[0]>=-2250 and high[0]<=2250 and low[1]>=-2050 and high[1]<=2050,(low,high)
    assert low[2]>=-90 and high[2]<=1250
    print(g.name,len(g.parts),'pieces',count,'boxes',np.sum(tris,axis=0),'triangles')
    print('Bounds',low.round(2),high.round(2),'dimensions',(high-low).round(2))
    t,a,b=measure(OUT/'TerminalLow.bwm')
    assert 500<t<9500
    print('Proxy',t,'triangles')
    (ART/'TerminalBounds.csv').write_text('\n'.join(rows)+'\n')

if __name__=='__main__':verify(build(2))
