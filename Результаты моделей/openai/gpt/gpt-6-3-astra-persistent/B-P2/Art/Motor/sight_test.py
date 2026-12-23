"""Occlusion tests for local sight lines against imported, moving triangles."""
import math,functools,sys,struct
import numpy as np
from cockpit import rig, DEST

def dot(a,b):
    return np.einsum('...j,...j->...',a,b)
@functools.cache
def mesh(name):
    data=(DEST/('Mot'+name+'.bwm')).read_bytes()
    sig,n,ni=struct.unpack_from('<4sII',data)
    assert sig==b'BWM1'
    v=np.ndarray((n,13),'<f4',data,offset=12)
    indices=np.ndarray((ni//3,3),'<u4',data,offset=12+n*52)
    tri=v[indices,:3].astype('d')
    # Coarsely sort into locality blocks for a two-level ray/box rejection pass.
    m=tri.mean(axis=1)
    xyz=((m-m.min(axis=0))*1023/np.maximum(np.ptp(m,axis=0),.001)).astype('u4')
    morton=sum(((xyz[:,j]>>i)&1)<<(i*3+j) for i in range(10) for j in range(3))
    tri=tri[np.argsort(morton)]
    tri=np.pad(tri,((0,-len(tri)%48),(0,0),(0,0)),mode='edge').reshape(-1,48,3,3)
    return tri,tri.min(axis=(1,2)),tri.max(axis=(1,2)),tri.min(axis=(0,1,2)),tri.max(axis=(0,1,2))

def hit(name,p,d,near=2.):
    tri,low,high,lo,hi=mesh(name)
    inv=1/np.where(np.abs(d)<1.e-14,1.e-14,d)
    u=(lo-p)*inv;v=(hi-p)*inv
    if np.minimum(u,v).max()>np.maximum(u,v).min() or np.maximum(u,v).min()<near:return np.inf
    u=(low-p)*inv;v=(high-p)*inv
    a=np.minimum(u,v).max(axis=1)
    b=np.maximum(u,v).min(axis=1)
    cand=(b>=near)&(a<=b)
    if not cand.any():return np.inf
    t=tri[cand].reshape(-1,3,3)
    e=t[:,1]-t[:,0]
    f=t[:,2]-t[:,0]
    x=p-t[:,0]
    h=np.cross(d,f)
    det=dot(e,h)
    u=dot(x,h)
    q=np.cross(x,e)
    v=dot(q,d)
    keep=(det<-1.e-10)&(u<=0)&(v<=0)&(u+v>=det)
    distance=dot(q[keep],f[keep])/det[keep]
    return np.min(distance[distance>=near],initial=np.inf)

def ray(pose,optical=False,y=0,z=0):
    eye,opt,muz,axes,parts=pose
    d=np.array(axes[0])+np.array(axes[1])*math.tan(math.radians(y))+np.array(axes[2])*math.tan(math.radians(z))
    p=np.asarray(opt if optical else eye)
    best=(np.inf,'')
    for name,q,basis,atlas in parts:
        r=np.asarray(basis)
        t=hit(name,r@(p-q),r@d)
        if t<best[0]:best=t,name
    return best

def check(k,gun,yaws,pitches):
    tested=0;bad=0;vignette=0
    for yaw in yaws:
        for i,pitch in enumerate(pitches):
            pose=rig(k,yaw,pitch,turn=math.sin(i),fire=0 if i%2 else 1,
                     gun=gun,throttle=math.cos(i),bank=35,lift=.9)
            # Deep depression may require an external optic below the helm or flight deck.
            modes=[True,False] if k in (0,3) else [True]
            for optical in modes:
                for y,z in ((0,0),(-2,0),(2,0),(0,-2),(0,2)):
                    t,name=ray(pose,optical,y,z);tested+=1
                    if name:
                        if y or z:vignette+=1
                        else:bad+=1
                        if bad+vignette<=18:
                            print('OBSCURED',k,yaw,pitch,'optical' if optical else 'eye',y,z,name,round(t,1))
    print(k,'tested',tested,'rays with',bad,'centre and',vignette,'peripheral obstructions')
    return bad+vignette

def clearance(k,yaws):
    for yaw in yaws:
        result=[]
        for pitch in range(7,-44,-1):
            t,name=ray(rig(k,yaw,pitch))
            if name:
                result.append((pitch,name));break
        print('Cabin',k,'yaw',yaw,'first centre obstruction',result or 'none')
if __name__=='__main__':
    errors=0
    for k in (list(map(int,sys.argv[1:])) or range(4)):
        if k==0:errors+=check(0,False,[-143,0,85],range(-12,41,2))
        if k==1:
            errors+=check(1,False,[-80,-25,0,37,80],range(-16,51,3))
            clearance(1,[-80,-53,-31,-15,0,8,15,31,53,80])
        if k==2:
            errors+=check(2,False,[-49,-24,0,19,49],range(-42,18,3))
            clearance(2,[-49,-35,-16,0,16,35,49])
        if k==3:errors+=check(3,True,[-158,0,49],range(-14,65,2))
    if errors:sys.exit(1)
