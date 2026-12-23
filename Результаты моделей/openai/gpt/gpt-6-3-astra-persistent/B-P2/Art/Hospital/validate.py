"""Offline geometry, atlas, movement and ground-loot checks for the outpost."""
from gear import *
from check import measure
from layout import build
from PIL import Image
from scipy import ndimage as nd

def line(a,b,step=12):
    return np.linspace(a,b,max(2,1+ceil(np.linalg.norm(v(a)-v(b))/step)))

def testBody(g,points,radius,height,strict=True):
    # Test the player envelope against every oriented block in building space.
    # A supporting deck exactly touching the feet is expected.
    blocked=np.zeros(len(points),bool)
    for name,p in g.parts.items():
        for center,half,yaw,rise in p.boxes:
            q=(v(points)-center)@rot(0,0,yaw)
            dz=np.clip(q[:,0],-half[0],half[0])*rise
            z=q[:,2]-dz
            dr=np.linalg.norm(np.maximum(0,np.abs(q[:,:2])-half[:2]),axis=1)
            overlap=(dr<radius)&(z<half[2]-.01)&(z+height>-half[2]+.01)
            if strict:
                assert not overlap.any(),(name,np.array(points)[overlap][:6],dr[overlap][:6],center,half,yaw)
            blocked|=overlap
    return blocked

def clearance(g):
    assert len(g.doors)==4
    travel=[]
    for q in (-76,0,76):
        travel.extend([
            line((-1950,q,0),(2040,q,0)),
            line((-240+q,-1730,0),(-240+q,1190,0)),
            line((-269,1190+q,0),(1810,1190+q,0)),
            line((1190,-1540,0),(1190,1630,0)),
            line((-1765,-1610,0),(-1765,1650,0))])
    testBody(g,np.concatenate(travel),36,182)
    testBody(g,g.loot,37,96)
    # Verify a traversable surface from every loot point and doorway back to
    # the main aisle. A 15cm grid makes the path test conservative.
    x,y=grid(np.arange(-2100,2101,15),np.arange(-1800,1801,15))
    pts=coords(x,y,0).reshape(-1,3)
    blocked=testBody(g,pts,37,182,False).reshape(x.shape)
    region,n=nd.label(~blocked)
    def zone(p):
        return region[round((p[1]+1800)/15),round((p[0]+2100)/15)]
    main=zone((0,0,0))
    assert main>0
    for p in list(g.loot)+[d[0] for d in g.doors]:
        assert zone(p)==main,(p,zone(p),main)
    print('Clearance OK:',len(g.doors),'doors,',len(g.loot),'loot sites. Connected walkable area %.1f%%.'%(100*np.mean(region==main)))

def verify(group):
    with Image.open(OUT/'Hospital.png') as im:
        assert im.size==(4096,4096)
        im.verify()
    rows=['Mesh,Group,Section,Material,Boxes,LOD0,LOD1,LOD2,Xmin,Ymin,Zmin,Xmax,Ymax,Zmax']
    actual=set(p.stem for p in OUT.glob('Hospital*.bwm'))
    expected=set(group.parts)|{'HospitalLow'}
    assert actual==expected,(actual-expected,expected-actual)
    clearance(group)
    lo=[];hi=[];triangles=[];count=0
    for key,p in group.parts.items():
        assert 1<=len(p.boxes)<=10
        count+=len(p.boxes)
        a,x0,x1=measure(OUT/(key+'.bwm'))
        b,y0,y1=measure(LOD/(key+'_1.bwm'))
        c,z0,z1=measure(LOD/(key+'_2.bwm'))
        assert a>=b>=c,(key,a,b,c)
        lo.append(x0);hi.append(x1);triangles.append((a,b,c))
        values=np.r_[x0,x1]
        rows.append(','.join([key,group.name,p.section,p.material,str(len(p.boxes)),str(a),str(b),str(c),*('%.2f'%e for e in values)]))
    low=np.min(lo,axis=0);high=np.max(hi,axis=0)
    assert low[0]>=-2100 and high[0]<=2100 and low[1]>=-1800 and high[1]<=1800
    assert low[2]>=-36 and high[2]<640
    print(group.name,len(group.parts),'pieces',count,'boxes',np.sum(triangles,axis=0),'triangles')
    print('  bounds',low.round(2),high.round(2),'dimensions',(high-low).round(2))
    t,a,b=measure(OUT/'HospitalLow.bwm')
    assert 500<t<5000
    print('  proxy',t,'triangles')
    (ART/'HospitalBounds.csv').write_text('\n'.join(rows)+'\n')

if __name__=='__main__':verify(build(2))
