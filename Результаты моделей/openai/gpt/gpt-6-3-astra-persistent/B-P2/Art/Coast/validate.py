"""Offline geometry, atlas and movement checks for the two landmarks."""
from masonry import *
from check import measure
from PIL import Image
import lucia

def line(a,b,step=12):
    return np.linspace(a,b,max(2,1+ceil(np.linalg.norm(v(a)-v(b))/step)))

def testBody(g,points,radius,height):
    # Test the player envelope against every oriented block in building space.
    # A supporting deck exactly touching the feet is expected.
    for name,p in g.parts.items():
        for center,half,yaw,rise in p.boxes:
            q=(v(points)-center)@rot(0,0,yaw)
            dz=np.clip(q[:,0],-half[0],half[0])*rise
            z=q[:,2]-dz
            dr=np.linalg.norm(np.maximum(0,np.abs(q[:,:2])-half[:2]),axis=1)
            overlap=(dr<radius)&(z<half[2]-.01)&(z+height>-half[2]+.01)
            assert not overlap.any(),(name,np.array(points)[overlap][:6],dr[overlap][:6],center,half,yaw)

def clearance(g):
    b,t,e,r=g.ladder
    assert np.linalg.norm(v(b)[:2]-v(t)[:2])<.001 and t[2]==e[2] and t[2]>820
    assert 60<r<130
    travel=[line(b,t),line(t,e)]
    if g.name=='Lighthouse':
        travel.extend([line((697,0,0),(0,0,0)),line((0,0,0),b)])
        a=np.linspace(0,tau,98)
        travel.append(rim(a,382,2140))
    else:
        travel.extend([line((1000,0,0),(-442,0,0)),line((-361.75,0,0),(-361.75,514,0)),
                       line((906,-502,0),b)])
    testBody(g,np.concatenate(travel),36,182)
    testBody(g,g.loot,24,71)

def verify(groups):
    with Image.open(OUT/'CoastTown.png') as im:
        assert im.size==(4096,4096)
        im.verify()
    rows=['Mesh,Group,Section,Material,Boxes,LOD0,LOD1,LOD2,Xmin,Ymin,Zmin,Xmax,Ymax,Zmax']
    actual=set(p.stem for p in OUT.glob('Coast*.bwm'))
    expected=set(key for g in groups for key in g.parts)
    assert actual==expected,(actual-expected,expected-actual)
    for g in groups:
        clearance(g)
        lo=[];hi=[];triangles=[];count=0
        for key,p in g.parts.items():
            assert len(p.boxes)<=10
            count+=len(p.boxes)
            a,x0,x1=measure(OUT/(key+'.bwm'))
            b,y0,y1=measure(LOD/(key+'_1.bwm'))
            c,z0,z1=measure(LOD/(key+'_2.bwm'))
            assert a>=b>=c,(key,a,b,c)
            lo.append(x0);hi.append(x1);triangles.append((a,b,c))
            values=np.r_[x0,x1]
            rows.append(','.join([key,g.name,p.section,p.material,str(len(p.boxes)),str(a),str(b),str(c),*('%.2f'%e for e in values)]))
        low=np.min(lo,axis=0);high=np.max(hi,axis=0)
        size=high-low
        assert size[0]<(1400 if g.name=='Lighthouse' else 2000) and size[1]<1400
        assert np.min(low[2])>=-149
        print(g.name,len(g.parts),'pieces',count,'boxes',np.sum(triangles,axis=0),'triangles')
        print('  bounds',low.round(2),high.round(2),'dimensions',size.round(2))
        print('  ladder',g.ladder)
    (ART/'CoastBounds.csv').write_text('\n'.join(rows)+'\n')

if __name__=='__main__':
    groups=[lucia.build(2)]
    if (ART/'chapel.py').is_file():
        import chapel
        groups.append(chapel.build(2))
    verify(groups)
