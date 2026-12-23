"""Verify the world mesh mounting frames against the arm and helmet assets."""
from grounded import *
import re
def parse_rows(src,start,count):
    tail=src.read_text().split(start)[1]
    rows=[line.strip() for line in tail.splitlines() if line.strip().startswith('{{')]
    parse=lambda t:np.asarray([float(x) for x in re.findall(r'[-+]?(?:\d+(?:\.\d*)?|\.\d+)',t)])
    assert len(rows)>=count
    return [parse(line) for line in rows[:count]]

def compare():
    body=parse_rows(HERE/'ManGround.inl','static const ShoveSocket table[]=',8)
    arm=parse_rows(HERE.parent/'Arms'/'ArmMotion.inl','static const FStrike Frames[]=',8)
    np.testing.assert_array_equal(body,arm)
    print('Melee contact frames match across all eight weapons.')
    specs=(HERE.parent/'Arms'/'ArmPose.inl').read_text().split('static const FArmSpec Specs[] = {')[1].split('};')[0]
    for k,line in enumerate(line for line in specs.splitlines() if 'TEXT(' in line):
        parse=lambda t:np.asarray([float(x) for x in t.split(',')])
        muzzle,eject,sight=[parse(v) for v in re.findall(r'\{([\d.,-]+)\}',line)]
        name='Arm'+line.split('"')[1]+'Low'
        geo=cloud(name)
        assert abs(geo[:,0].max()-muzzle[0])<.01
        for prone in (0,1):
            rig={n:(p,Q) for n,p,Q in pose(state(weapon=k,prone=prone,aim=1)[:37])}
            p,Q=rig[name]
            gun=rig['Muzzle'][0]
            np.testing.assert_allclose(p+Q@muzzle,gun,atol=2e-6)
            eye=rig['Eye'][0]
            head,rot=rig['ManHead']
            np.testing.assert_allclose(head+rot@[10,3.3,14],eye,atol=2e-6)
            error=((p+Q@sight-eye)@Q)[1:]
            assert np.linalg.norm(error)<.01 and ((p+Q@sight-eye)@Q)[0]>7
            print(' %-16s %s  line error %.2f   eye relief %.1f'%(name,'prone' if prone else 'stand',np.linalg.norm(error),((p+Q@sight-eye)@Q)[0]))

def clearance(k,**kw):
    dct={n:(p,Q) for n,p,Q in pose(state(weapon=k,night=1,**kw)[:37])}
    head,R=dct['ManHead']
    item=next(n for n in dct if n.startswith('Arm'))
    gun,Q=dct[item]
    pts=cloud(item).copy()
    if k in (0,2):
        pts=np.vstack((pts,cloud('ArmFitMX')+[0,0,8-k*.5]))
    pts=(pts@Q.T+gun-head)@R
    # Clearance from the cylindrical binocular housings at full extension.
    dx=np.maximum(14.83-pts[:,0],np.maximum(pts[:,0]-26.46,0))
    dr=np.hypot(abs(pts[:,1])-3.334,pts[:,2]-14)-2.64
    return np.where(dx>0,np.hypot(dx,np.maximum(dr,0)),dr).min()
def night():
    for style in range(16):
        for mode in [0,1,4,5,7]:
            for n,p,R in pose(state(mode=mode,seed=style,night=0)[:37]):
                if n.startswith('ManHead'):assert n=='ManHead'
    print('Night mount remains standard across all kit, mode and glove sets.')
    for prone in [0,1]:
        print('prone',prone)
        for k in range(8):
            seq=[]
            for pitch in [-68,-45,-15,0,15,45,58,74]:
                vals=[clearance(k,aim=aim,prone=prone,pitch=pitch) for aim in [0,.5,1]]
                seq+=vals
            print(k,*['%5.1f'%x for x in seq])
            assert min(seq)>0,(prone,k,min(seq))
if __name__=='__main__':compare();night()
