"""Check mesh buffers, winding and assembly-local dimensions."""
from shared import *
from validate import check
import numpy as np
def check_family(name):
    tally=[]
    names=pieces(name[0])
    low='Aero'+name+'Low'
    def bounds(path):
        data=path.read_bytes()
        n=struct.unpack_from('<I',data,4)[0]
        a=np.ndarray(shape=(n,13),dtype='<f4',buffer=data,offset=12)
        v=a[:,:3]
        return v.min(axis=0),v.max(axis=0)
    allbounds=[]
    for mesh in names+[low]:
        path=DEST/(mesh+'.bwm')
        q=check(path)
        tally.append(q)
        if max(q[2:]):print(mesh,q)
        allbounds.append(bounds(path))
    box=np.array(allbounds)
    total=np.array(tally)
    print(name,len(names),'pieces, triangles near/low',int(total[:-1,0].sum()),total[-1,0])
    print('Bounds',box[:-1,0].min(axis=0),box[:-1,1].max(axis=0))
    assert np.abs(box).max()<2200
    assert np.all(total[:,0]>0)and np.all(total[:,2:]==0)
    if name=='Hangar':
        import versions
        versions.make(check=True)
if __name__=='__main__':
    for name in ('Hangar','Tower'):
        if not sys.argv[1:] or name.lower() in sys.argv:check_family(name)
