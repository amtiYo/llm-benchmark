"""Offline screen-space measurements for the assembled rigs at 1440 × 810."""
from motion_trial import *
from scipy.spatial import cKDTree


def clearance(key,mx=False,**options):
    tr,s,model,_,r=fit_pose(key,aim=1,mask=(2 if mx else 0),flip=float(mx),**options)
    fov=17. if mx else ads[keys.index(key)]
    scale=720./math.tan(.5*math.radians(fov))
    center=s[1,1:]*scale/s[1,0]
    radius=r*scale/s[1,0]
    available=1.e6
    for k in (0,7) if mx else (0,):
        v,idx=object_mesh(model[k])
        p=v['p']@tr[k,1:]+tr[k,0]
        u=p[:,1:]*(scale/np.maximum(p[:,0:1],1.e-5))
        triangles=u[idx[np.all(p[:,0][idx]>7.692,axis=1)]]
        # Check both complete coverage and the closest projected edge.
        e=triangles[:,:,0]*triangles[:,[1,2,0],1]-triangles[:,:,1]*triangles[:,[1,2,0],0]
        assert not np.any(np.all(e>1.e-6,axis=1)|np.all(e< -1.e-6,axis=1)),(key,mx,options)
        for i in range(3):
            a=triangles[:,i]
            d=triangles[:,(i+1)%3]-a
            t=np.clip(-np.sum(a*d,1)/np.clip(np.sum(d*d,1),1.e-12,None),0.,1.)
            available=min(available,float(np.sqrt(np.min(np.sum((a+d*t[:,None])**2,1)))))
    return np.linalg.norm(center),radius,available


def exchange(key):
    # Include the broad surfaces between bevels in the contact test.
    mag,idx=object_mesh('Arm'+key+'Mag')
    a,b,c=np.moveaxis(mag['p'][idx].astype(float),1,0)
    pts=[mag['p']]
    for j in range(1,9):
        for k in range(9-j):
            pts.append(a+(b-a)*j/8.+(c-a)*k/8.)
    tree=cKDTree(np.concatenate(pts))
    tr,_=pose(key,reload=.5)
    hand=object_mesh('Arm'+key+'L')[0]['p']
    palm=(hand@tr[3,1:]+tr[3,0]-tr[1,0])@tr[1,1:].T
    dist,_=tree.query(palm)
    assert np.min(dist)<.15 and np.sum(dist<.17)>4,key
    return np.min(dist)


def cuffs(key):
    margin=1.e6
    for attr in ('inspect','reload'):
        for t in np.linspace(0.,1.,201):
            tr,_=pose(key,**{attr:t})
            for j,vertices in enumerate(ends(keys.index(key))):
                v=vertices@tr[3+j,1:]+tr[3+j,0]
                margin=min(margin,visible(v,77.))
    assert margin>1.001,key
    return margin


def overview():
    for k,key in enumerate(keys):
        print(f'{key}: carry gap {exchange(key):.3f} cm, 4:3 sleeve margin {cuffs(key):.3f}')
        if k not in (0,2,5,6):continue
        for mx in (False,True) if k in (0,2) else (False,):
            center,nominal,clear=clearance(key,mx)
            assert center<.01 and clear>43.,(key,mx,clear)
            if mx:assert abs(nominal-clear)<1. and clear>211.
            samples=[clearance(key,mx,time=t+7,shot=t) for t in (.0,.016,.031,.048,.067,.083)]
            worst=min(p[2] for p in samples)
            assert worst>(182. if mx else 36.),(key,mx,worst)
            label='MX' if mx else 'open'
            print(f'  {label} sight diameter {2*clear:.1f} px, minimum sampled under recoil {2*worst:.1f} px')


if __name__=='__main__':overview()
