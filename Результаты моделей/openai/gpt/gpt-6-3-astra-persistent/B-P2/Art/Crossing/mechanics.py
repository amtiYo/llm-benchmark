"""Sweep the emitted crossing and vessel geometry through the C++ placement rig."""
from review import *

@functools.cache
def points(tag):
    return load(tag)[0]['p'].astype('d')

def posed(item):
    tag,c,axes=item
    return points(tag)@np.asarray(axes)+np.asarray(c)

def inspect():
    paths=sorted(OUTPUT.glob('Cross*.bwm'))
    rows=[]
    for p in paths:
        c=check(p)
        assert not max(c[2:]),(p,c)
        rows.append(c)
    total=np.sum(rows,axis=0)
    print(f'{len(paths)} BWM files, {total[0]} triangles, {total[1]} vertices. All faces, normals, indices and UVs valid.')

def snapshot():
    for o,g,tag in ((.0,1.,'ClosedLow'),(1.,.0,'OpenLow')):
        v=np.vstack([posed(item) for item in pose(o,g,True)])
        stored=points(tag)
        assert stored.shape==v.shape and np.allclose(v,stored,atol=.0002),tag
        print(f'{tag} has {len(load(tag)[1])} triangles matching the moving parts.')

def limits(low):
    # Every dynamic face is contained in the extrema of its transformed
    # vertices. Find the exact X maxima analytically over the full arc,
    # including the first few degrees of rotation of the bottom flanges.
    tag='LeafLow' if low else 'Leaf'
    v=points(tag)
    x,y,z=v.T
    tmax=np.radians(65.)
    q=np.clip(np.arctan2(-z,x),.0,tmax)
    hinge=np.minimum(x,x*np.cos(tmax)-z*np.sin(tmax)).min()
    tip=2.*(1200.-(x*np.cos(q)-z*np.sin(q)).max())
    pivot=490.-np.abs(y).max()
    assert hinge>.1 and tip>1. and pivot>4.,(hinge,tip,pivot)
    print(f'{tag} clearance to approach {hinge:.3f} cm, opposed leaf {tip:.3f} cm, pivot cheek {pivot:.2f} cm.')
    # The control unit and signal face the approaching lane.
    red=pose(.0,.0,low)
    yellow=pose(.0,.45,low)
    green=pose(.0,1.,low)
    for k,item in enumerate((red,yellow,green)):
        for end in (0,1):
            tag,c,r=item[8+end]
            assert tag==('Stop','Caution','Go')[k]
            assert np.allclose(r[0],(1.-2.*end,.0,.0))
    assert pose(.001,1.,low)[8][0]=='Stop'
    for end in (0,1):
        p=posed(green[2+end])
        assert (p[p[:,2]<425.,1]*(1.-2.*end)).max()<-335.
        g=posed(red[2+end])
        assert g[:,1].min()<-341. and g[:,1].max()>341.
        assert g[:,2].min()>96. and g[:,2].max()<127.

def sweep(low,steps=260):
    rows=subprocess.check_output([controls(),'--sweep',str(steps),str(int(low))],text=True).splitlines()
    assert len(rows)==10*(steps+1)
    margin=np.full(7,np.inf)
    count=0
    for i in range(steps+1):
        parts=parse_pose(rows[i*10:i*10+10])
        leaf,gate,ram,rod,sig=map(posed,parts[::2])
        for j,near in enumerate((leaf,gate,ram,rod,sig)):
            # Opposed leaf, gate, paired rams and traffic lights must be
            # rigidly mirrored in X and Y across the centre of the passage.
            far=posed(parts[j*2+1])
            err=np.abs(far-near*np.array((-1.,-1.,1.))-np.array((2400.,.0,.0))).max()
            assert err<1.e-6,(i,j,err)
            count+=len(near)*2
        assert leaf[:,0].min()>0. and leaf[:,0].max()<1200.
        assert np.min(np.abs(leaf[:,0]-gate[:,0].max()))>271.
        # The cap and the pivot side plates remain clear when the deck rises.
        # In leaf space the pin sits between two cheek plates. Check both the
        # polished rod and the cylinder against the lowest main flange.
        r=np.asarray(parts[0][2]).T
        a=ram@r;b=rod@r
        under=lambda pts:np.maximum(pts[:,0]-77.,pts[:,2]+136.).min()
        front=lambda pts:np.maximum.reduce((pts[:,0]-77.,pts[:,2]+136.,-267.-pts[:,2])).min()
        p0=np.asarray(parts[4][1]);p1=np.asarray(parts[6][1])
        axial=np.linalg.norm(p1-p0)
        sleeve=(ram-p0)@np.asarray(parts[4][2]).T
        shaft=(rod-p0)@np.asarray(parts[4][2]).T
        insertion=sleeve[:,0].max()-shaft[:,0].min()
        # The cap sees the two outer lugs and the skin at its top face only.
        gap=[under(leaf),front(ram),front(rod),-110.5-a[:,2].max(),
             -110.5-b[:,2].max(),insertion,axial-538.-27.]
        margin=np.minimum(margin,gap)
        assert min(gap)>0.,(i,gap)
        assert insertion>=55.,(i,insertion)
    print(f'{"Low" if low else "Near"} | {steps+1} poses, {count:,} vertex placements. Minimum clearances in cm')
    for tag,n in zip(('deck/cap','ram/cap','rod/cap','ram/beam','eye/beam','sleeve overlap','rear pin'),margin):
        print(f'    {tag:15s} {n:7.3f}')

def boat():
    # Bound a moving Lucerna by a conservative corridor. The central 1060 cm
    # remains free below -170 at all leaf poses. The piers and pistons never
    # enter the corridor. Sweep heading, roll and pitch in that space.
    for low in (False,True):
        for tag in ('Pivot','Pier'):
            for item in rig(tag,low=low):
                assert posed(item)[:,0].max()<250.
        for op in np.linspace(.0,1.,21):
            p=pose(op,.0,low)
            assert posed(p[0])[:,2].min()>=-170.001
            for j in (4,6):assert posed(p[j])[:,0].max()<670.
        v=np.vstack([posed(item)for item in lucerna(low,at=O)])
        stats=np.full(2,np.inf)
        count=0
        for roll,pitch,yaw in itertools.product((-7.,.0,7.),(-7.,.0,7.),(-17.,-11.,.0,11.,17.)):
            u=np.asarray([rot(rot(rot(q,-Y,roll),X,pitch),Z,yaw)for q in AX])
            shape=v@u
            # Lateral drift of one metre and an additional vertical metre
            # of wave action are folded into the envelope.
            stats=np.minimum(stats,[530.-np.abs(shape[:,0]).max()-100.,810.-shape[:,2].max()-100.])
            count+=len(shape)
        assert stats.min()>0.,stats
        print(f'Lucerna {"Low" if low else "Near"} | {count:,} vertex placements with drift and swell. '
              f'Corridor side clearance {stats[0]:.1f} cm, overhead {stats[1]:.1f} cm.')

def main():
    subprocess.run([controls(),OUTPUT],check=True)
    inspect()
    snapshot()
    for low in (False,True):
        limits(low)
        sweep(low)
    boat()
if __name__=='__main__':main()

