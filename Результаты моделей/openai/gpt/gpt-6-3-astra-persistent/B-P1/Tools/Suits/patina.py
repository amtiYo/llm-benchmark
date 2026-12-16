"""Small pressure scuffs concentrated at real convex seams.

Every chip is a pair of tapered strips in barycentric coordinates on
the supporting triangle. The undercoat is wider than the exposed metal.
Use only after an entire foreground part has been assembled.
"""
import numpy as np
from model import Surface,unit

PRIMER=Surface('313e45',.65,.18,tex=4,scale=1.11)
GRAIN=Surface('626767',.47,.47,tex=4,scale=1.45)
TITANIUM=Surface('a5aaab',.36,.71,tex=4,scale=1.25)
OXIDE=Surface('7b6856',.53,.39,tex=4,scale=1.68)
SALT=Surface('d1cbba',.67,.07,tex=5)


def finish(m,seed,count):
    assert np.allclose(m.rot,np.eye(3)) and np.allclose(m.loc,0.)
    rng=np.random.default_rng(seed)
    data,tri=m.arrays()
    pts=data[:,:3]*1.e3
    # Position welding is local to the search for shared edges. Do not
    # destroy normal or UV seams in the delivered mesh.
    _,idx=np.unique(np.rint(pts*1000.).astype(np.int32),axis=0,return_inverse=True)
    idx=idx.ravel()
    a,b,c=np.concatenate([tri,tri[:,[1,2,0]],tri[:,[2,0,1]]]).T
    edges=np.minimum(idx[a],idx[b])*np.int64(len(pts))+np.maximum(idx[a],idx[b])
    order=np.argsort(edges)
    keys=edges[order]
    pair=np.r_[False,keys[:-1]==keys[1:]]
    p=order[pair];q=order[np.roll(pair,-1)]
    sequence=np.r_[p,q];opp=np.r_[q,p]
    i,j,k=a[sequence],b[sequence],c[sequence]
    u,v,w=pts[i],pts[j],pts[k]
    # Local slope and convexity. A flat face split into two triangles
    # cannot grow a scratch along its diagonal.
    edge=v-u
    length=np.linalg.norm(edge,axis=1)
    axis=unit(edge)
    normal=unit(np.cross(edge,w-u))
    inner=np.cross(normal,axis)
    height=np.sum(inner*(w-u),axis=1)
    outside=unit(pts[c[opp]]-u)
    curved=-np.sum(normal*outside,axis=1)
    metal=data[i,9];rough=data[i,8];tex=data[i,11];glow=data[i,10]
    visible=normal@np.array([-.57,-.56,.60])
    brightness=data[i,12:].mean(1)
    keep=((length>4.1)&(height>.65)&(curved>.185)&(visible>-.23)&(rough<.61)&(glow<.07)&
          (metal>.097)&np.isin(tex,(0.,4.))&(brightness>26.))
    # Favour the near corners, places touched by the hands and long ridges.
    weight=(.62+.38*np.clip(visible,0.,1.))*(.36+.64*curved)
    weight*=np.clip(length*.061,.3,1.27)*np.clip(height*.27,.33,1.1)
    weight*=1.+.51*np.exp(-(u[:,0]/210.)**2)
    useful=np.where(keep)[0]
    if not len(useful):return
    prob=weight[useful]
    pick=rng.choice(useful,size=min(count,len(useful)),replace=False,p=prob/prob.sum())
    for z in pick:
        # Keep the scuff perpendicular to the actual edge even at shallow
        # triangle corners. Limit its interval to the face at every station.
        extent=min(rng.uniform(.36,1.32),height[z]*.36)
        along=(axis[z]@(w[z]-u[z]))/length[z]
        span=min(.69,rng.uniform(1.7,8.6)/length[z])
        start=rng.uniform(.06,.94-span)
        n=int(rng.integers(3,6))
        t=np.linspace(start,start+span,n)
        profile=extent*rng.uniform(.57,1.11,n)
        profile[[0,-1]]*=.29
        minimum=extent*.096
        for layer in (0,1):
            if layer and rng.random()<.24:continue
            base=t if layer==0 else .82*t+.18*t.mean()
            lo=np.full(n,minimum) if layer==0 else profile*.33
            hi=profile if layer==0 else profile*rng.uniform(.52,.89,n)
            alpha=np.stack((lo,hi),axis=1)/height[z]
            beta=base[:,None]-along*alpha
            beta=np.clip(beta,.001,1.-alpha-.001)
            # If the triangle is needle-shaped, skip a collapsed edge.
            xyz=(u[z]+edge[z]*beta[:,:,None]+(w[z]-u[z])*alpha[:,:,None]
                 +normal[z]*(.108+.093*layer))
            faces=np.array([(f,f+2,f+1) if g==0 else (f+1,f+2,f+3)
                            for f in range(0,n*2-2,2) for g in (0,1)],int)
            xyz=xyz.reshape(-1,3)
            vertices=xyz[faces]
            area=np.cross(vertices[:,1]-vertices[:,0],vertices[:,2]-vertices[:,0])@normal[z]
            if area.min()<.0009:continue
            mat=(PRIMER if brightness[z]>89. else GRAIN) if layer==0 else (
                TITANIUM if metal[z]>.49 or rng.random()>.35 else OXIDE)
            if layer and rng.random()<.116: mat=SALT
            m.add(xyz,faces,mat,np.tile(normal[z],(n*2,1)),
                  np.column_stack((beta.ravel()*length[z],alpha.ravel()*height[z])),
                  rng.uniform(.86,1.068,n*2))
