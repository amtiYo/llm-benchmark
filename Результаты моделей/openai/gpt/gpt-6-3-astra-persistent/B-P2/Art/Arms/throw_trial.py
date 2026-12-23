"""Camera, handedness, timing and contact checks for both grenade poses."""
from gear_anim import *
from support_trial import sample,object_mesh,assemble
from motion_trial import visible
from scipy.spatial import cKDTree
from functools import lru_cache

@lru_cache(maxsize=5)
def points(name):
    v=np.ascontiguousarray(object_mesh(name)[0]['p'],dtype=np.float64)
    if name in ('ArmFrag','ArmSmoke'):return v,v
    if name=='ArmThrowL':a,b=O,(-34.684,-3.768,-4.681)
    else:a,b=(-6.83,3.54,-1.23),(-32.321,19.437,-14.421)
    d=(v-a)@unit(sub(a,b))
    return v,v[d<d.min()+.83]

def right(t):
    return 4 if t<.62 else 1

def checks():
    cases=0
    near=1.e6
    roots=1.e6
    critical=None
    vis=math.tan(math.radians(38.5))
    lag=[(-1.,1.,.251),(1.,-1.,1.161),(1.,1.,1.872),(-1.,-1.,2.953),(.0,.0,1.317)]
    for short in (False,True):
        for h in (.0,.139,.327,1.936,3.377):
            for t in np.linspace(.0,1.,201):
                if h and not .301<=t<.476:continue
                for x,y,tm in lag:
                    kw=dict(lookx=x,looky=y,time=tm,short=short,hold=h)
                    tr,s=gear_pose('throw',phase=t,**kw)
                    m,names,release,press,meta,props=sample('smoke',t,**kw)
                    assert np.max(np.abs(tr[right(t)]-m[right(t)]))<1.e-6
                    assert np.max(np.abs(tr[3]-m[3]))<1.e-6
                    assert np.max(np.abs(tr[right(t),0]-s[0]))<1.e-6
                    assert np.max(np.abs(s[0]-release))<1.e-6
                    assert names[3]=='ArmThrowL' and names[right(t)]
                    assert bool(names[0])==(t<.62)
                    if t<.62:assert np.max(np.abs(m[4]-m[0]))<1.e-6
                    assert np.min(np.linalg.det(tr[:,1:]))>.9999999
                    if t<=.34:
                        v,_=gear_pose('throw',phase=t,**dict(kw,short=not short))
                        assert np.max(np.abs(v-tr))<1.e-6
                    for j in (3,right(t)):
                        v,end=points(names[j])
                        margin=visible(end@tr[j,1:]+tr[j,0],77.)
                        if margin<roots:roots=margin;critical=(short,h,t,x,y,tm,j)
                        p=v[::8]@tr[j,1:]+tr[j,0]
                        f=np.maximum(abs(p[:,1]),abs(p[:,2])*4./3.)<p[:,0]*vis
                        if f.any():near=min(near,.39*np.min(p[f,0]))
                    cases+=1
        for sign in (-1,1):
            t=.62+sign*.000001
            m,s=gear_pose('throw',phase=t,short=short,time=t*.906)
            if sign<0:previous=m[right(t)]
            else:assert np.max(np.abs(previous-m[right(t)]))<.001
        print('Underhand' if short else 'Overhand','release (cm)',s[0].round(2))
    print(cases,'sampled states. Minimum near depth',round(near,3),'4:3 sleeve margin',round(roots,3),critical)
    assert near>3.18 and roots>1.003

def contact():
    # Project the forward half of the support glove into the held equipment.
    v=points('ArmThrowL')[0]
    v=v[v[:,0]>3.][::7]
    top=np.flatnonzero(v[:,0]>17.76)
    for name in ('ArmFrag','ArmSmoke','ArmThrowR'):
        cloud=points(name)[0]
        tree=cKDTree(cloud)
        closest=np.inf
        area=0
        bad=None
        for sh in (False,True):
            for h in (.0,.089,.124,.184,.314,.606,3.34):
                for t in np.linspace(.17,.419,112):
                    if h and t<.301:continue
                    a,_=gear_pose('throw',phase=t,short=sh,hold=h,time=h+t*.906)
                    p=(v@a[3,1:]+a[3,0]-a[0,0])@a[0,1:].T
                    if np.any((p.min(axis=0)>cloud.max(axis=0)+1.2)|(p.max(axis=0)<cloud.min(axis=0)-1.2)):continue
                    d=tree.query(p,distance_upper_bound=1.2)[0]
                    if np.sum(d<.216)>area:area=int(np.sum(d<.216));bad=(sh,h,round(t,4))
                    closest=min(closest,np.min(d))
        print(name,'contact area',area,'nearest',round(float(closest),3),'cm',bad)

def hold():
    minimum=1.e6
    for dwell in np.linspace(.261,7.,851):
        for sign in (-1.,1.):
            a,names,*_=sample('smoke',.301+.037*(.5+.5*sign),hold=dwell,time=dwell,lookx=sign,looky=-1.)
            for j in (0,3,4):
                v=points(names[j])[0]
                z=v[::7]@a[j,1:]+a[j,0]
                edge=np.min(np.hypot(z[:,1],z[:,2])/np.maximum(z[:,0],1.e-6))
                minimum=min(minimum,edge)
    print('Minimum clear radius at full hold',round(np.rad2deg(np.arctan(minimum)),2),'degrees')
    assert minimum>.054

def overview():
    w,h=448,252
    im=Image.new('RGB',(3*w,4*h))
    frames=((.301,.0),(.316,.123),(.329,.627),(.385,.631),(.5,.631),(.611,.631),
            (.57,.0),(.619,.0),(.621,.0),(.661,.0),(.731,.0),(.84,.0))
    for j,(t,dwell) in enumerate(frames):
        d,_=assemble('smoke',t,short=j>=6,hold=dwell,time=dwell+t*.906)
        im.paste(render(d,'supportsample',size=(w,h),aa=2,fov=77.),((j%3)*w,(j//3)*h))
    im.save(CACHE/'lineup.jpg',quality=96)

if __name__=='__main__':
    import sys
    for action in sys.argv[1:] or ('checks','hold','contact','overview'):globals()[action]()
