"""Cabin review from the aisle and from each bench."""
import check
from check import *
import numpy as np
from math import *
def hold(i,t,yaw=0,elev=5,span=125,target=(19,0,97)):
    args=dict(mode=1,armed=0,time=t,seed=i,aim=0,yaw=yaw,elev=elev,span=span,target=target)
    if i>=10:
        args['mode']=2
        args['target']=(1,0,127)
        args['signal']=min(1,max(0,(t-3.65)/.83))
    return state(**args)
def line():
    times=[0.,.61,1.27,1.84,2.44,3.01,3.65,4.07,4.64,6.]
    for start in range(0,12,4):
        frames=[hold(i,t,(1 if i%2 else -1)*(68 if i>=8 else 46),12) for i in range(start,start+4) for t in times]
        sheet(f'aisle{start}.png',frames,w=152,h=180,cols=10)
        frames=[hold(i,t,13 if i%2 else -13,5,111) for i in range(start,start+4) for t in times]
        sheet(f'bench{start}.png',frames,w=152,h=180,cols=10)
def close():
    for i,ts in [(2,[.23,.37,.45,.54,.67,.91]),(4,[.51,.66,.82,1.,1.4,1.82]),(6,[1.53,1.71,1.82,1.9,1.94,2.2]),(8,[1.87,2.,2.11,2.22,2.31,2.58]),(9,[.57,.79,.87,1.,1.16,1.28])]:
        frames=[hold(i,t,yaw,5,101) for yaw in [78,0,-59] for t in ts]
        sheet(f'move{i}.png',frames,w=231,h=237,cols=6)
def bench():
    # Project joints into the aircraft. Seat width is 65 cm. X measures
    # position along the hold, Y across the aisle, and floor height is 0.
    poses=[]
    for i in range(10):
        sign=1 if i%2 else -1
        args=[hold(i,t) for t in np.linspace(.0,18.,241)]
        stream=b''.join(struct.pack('44d',*s) for s in args)
        raw=subprocess.check_output([str(check.HERE/'holdframes')],input=stream)
        points=np.frombuffer(raw,'<d').reshape(-1,15,3)
        x=-465+((i//2)*3//2)*65
        world=np.stack([x+sign*points[...,1],182*sign-sign*points[...,0],points[...,2]],axis=-1)
        poses.append(world)
    poses=np.stack(poses)
    # Pairs at a single pitch. Capsule centreline intervals include the elbow.
    for a,b in [(0,2),(1,3),(4,6),(5,7)]:
        sideA=6 if a%2 else 3
        sideB=3 if b%2 else 6
        def arm(i,s):
            q=poses[i,:,s:s+3,:]
            return np.concatenate([np.linspace(q[:,0],q[:,1],8),np.linspace(q[:,1],q[:,2],8)],axis=0).transpose(1,0,2)
        d=np.linalg.norm(arm(a,sideA)[:,:,None]-arm(b,sideB)[:,None],axis=-1)
        t,i,j=np.unravel_index(d.argmin(),d.shape)
        print(a,b,'closest arm centreline %.2f cm at t %.2f'%(d.min(),t*18/240),i,j)
def inspect():
    from motion import cloud
    from scipy.spatial import cKDTree
    from scipy.spatial.transform import Rotation
    from functools import lru_cache
    @lru_cache(maxsize=60)
    def close(name):return cKDTree(cloud(name))
    for i,ts in enumerate([[.1,1.3,2.7],[.3,1.4,2.7],[.1,.73,1.54],[.1,1.6,2.7],[.3,1.4,1.86],[.3,2.3],[.3,1.5,2.51],[.3,1.8,4.7],[.3,1.1,2.7],[.33,1.2,2.1],[1.3,5.],[1.3,5.]]):
        for t in ts:
            data=[]
            for row in subprocess.check_output([str(check.HERE/'pose')]+[str(o) for o in hold(i,t)[:37]]).decode().splitlines()[:15]:
                name,*numbers=row.split()
                v=np.array(numbers,float)
                data.append((name,v[:3],Rotation.from_quat(v[3:7]).as_matrix()))
            def points(key):
                n,p,R=data[key]
                return p+cloud(n)@R.T
            def prox(src,*dst):
                pts=points(src)
                allmin=99;clip=0
                for d in dst:
                    n,p,R=data[d]
                    gaps=close(n).query((pts-p)@R)[0]
                    allmin=min(allmin,gaps.min());clip=max(clip,(gaps<.8).mean())
                return '%.1f/%2.0f'%(allmin,100*clip)
            print('%2d %.2f '%(i,t),'knee L',prox(5,9,10),'R',prox(8,12,13),'gloves',prox(5,8,7),'head',prox(8,2),'vest L',prox(5,1),'R',prox(8,1),'sleeves',prox(4,1),prox(7,1))

if __name__=='__main__':
    for k in sys.argv[1:]:
        {'line':line,'close':close,'bench':bench,'inspect':inspect}[k]()
