"""Offline first-person pose, socket and camera clearance checks."""
import itertools
from functools import lru_cache
from scipy.spatial import ConvexHull
from fit_trial import *
import hands,launcher,lmg,dmr,smg,pistol,shotgun,bolt

@lru_cache(maxsize=8)
def ends(k):
    """Identify the open ring just past each modelled forearm. It must remain off camera."""
    right=(hands.RIGHT_W,hands.RIGHT_E)
    w=hands.LEFT_W
    t=[((hands.LEFT_W,hands.LEFT_E),right),
       ((add(w,(3.945,0,0)),(-.886,-29.527,-19.581)),right),
       ((add(w,(smg.SUPPORT_DX,0,0)),(-10.339,-27.339,-17.851)),right),
       ((pistol.P_LEFT,(-31.511,-22.82,-16.951)),(pistol.P_RIGHT,(-31.471,17.114,-17.451))),
       ((add(w,launcher.L_SHIFT),(-4.583,-31.44,-24.877)),(add(hands.RIGHT_W,launcher.R_SHIFT),(-25.873,17.997,-32.543))),
       ((add(w,lmg.L_SHIFT),(-3.177,-33.738,-20.024)),(add(hands.RIGHT_W,lmg.R_SHIFT),(-24.236,18.921,-30.615))),
       ((add(w,shotgun.L_SHIFT),shotgun.L_ELBOW),right),
       ((add(w,bolt.L_SHIFT),bolt.L_ELBOW),right)]
    out=[]
    for suffix,(a,b) in zip(('L','R'),t[k]):
        p=object_mesh('Arm'+keys[k]+suffix)[0]['p']
        axis=unit(sub(a,b));d=(p-a)@axis
        out.append(p[d<d.min()+.83])
    return out
def visible(v,fov,aspect=4./3.):
    return np.min(np.maximum(abs(v[:,2])*aspect,abs(v[:,1]))/(math.tan(math.radians(fov/2))*np.maximum(v[:,0],1.e-6)))

def strike(k):
    out=np.empty(6)
    anim.sample_strike(k,ptr(out.ctypes.data))
    return out.reshape(2,3)

def relative(m,s):
    t=m[0]
    v=m.copy()
    v[:,0]-=t[0]
    return v@t[1:].T,(s-t[0])@t[1:].T

def compare(key,options,pose_options):
    a=fit_pose(key,**options)
    b=fit_pose(key,**options,**pose_options)
    m,s,parts,fov,r=b
    m0,s0,_,_,_=a
    matrix_check(b)
    am,ap=relative(m0,s0)
    bm,bp=relative(m,s)
    assert np.max(np.abs(am-bm))<1.e-5 and np.max(np.abs(ap-bp))<1.e-5,(key,options,pose_options)
    if options.get('aim')==1. and not pose_options.get('bash',0.):
        # A partial MX flip has its own deliberate sight adjustment.
        assert np.max(np.abs(s[1]-s0[1]))<.024,(key,s[1],s0[1],options,pose_options)
    angle=mix(77.,fov,options.get('aim',0.))
    for j,d in enumerate(ends(keys.index(key))):
        tr=m[3+j]
        v=d@tr[1:]+tr[0]
        if options.get('reload',0.) or options.get('inspect',0.):continue
        assert visible(v,angle)>1.001,(key,options,pose_options,visible(v,angle))
    return m,s

def verify():
    total=0
    for k,key in enumerate(keys):
        center,loc=strike(k)
        for mask in (0,7):
            tr,s=compare(key,dict(mask=mask),dict(bash=.34))
            assert np.max(np.abs(center@tr[0,1:]+tr[0,0]-loc))<.0001
            base,bare=pose(key)
            for tag in ('slide','bash'):
                tr,s=compare(key,dict(mask=mask),{tag:1.})
                assert np.max(np.abs(tr[:5]-base))<.000001
            for t in np.linspace(0.,1.,101):
                for props in [dict(bash=t,contact=True),dict(bash=t),dict(slide=t),dict(wall=t),
                              dict(wall=1.,slide=t),dict(wall=1.,prone=1.,crawl=1.,stride=t*math.tau),
                              dict(prone=1.,crawl=1.,stride=t*math.tau)]:
                    tr,s=compare(key,dict(mask=mask),props)
                    total+=1
                for flip in (0.,1.) if k in (0,2) and mask else (0.,):
                    for opts in [dict(aim=t,slide=t),dict(aim=1.,slide=t),dict(aim=1.,wall=t),
                                 dict(aim=1.,slide=t,shot=t*.11),dict(aim=1.,prone=1.,crawl=.89,stride=t*math.tau),
                                 dict(lean=.7,slide=t,shot=t*.18),dict(wall=t,inspect=t),dict(reload=t,prone=1.)]:
                        req={a:b for a,b in opts.items() if a not in motion_fields}
                        mode={a:b for a,b in opts.items() if a in motion_fields}
                        compare(key,dict(mask=mask,flip=flip,**req),mode)
                        total+=1
    print(total,'movement states checked for contact, transitions, eye relief and rigid transformation.')

class Boundary:
    def __init__(self,name):
        v=object_mesh(name)[0]['p']
        self.v=v[ConvexHull(v).vertices]
    def margin(self,tr):
        v=self.v@tr[1:]+tr[0]
        hit=v[(v[:,0]>0.)&(v[:,0]<6.)]
        return visible(hit,77.) if len(hit) else 1.e9

def stress():
    n=0
    for k,key in enumerate(keys):
        tips=ends(k)
        part=fit_pose(key)[2]
        bounds=[Boundary(s) if s else None for s in part]
        minimum=1.e6
        plane=1.e6
        for t in np.linspace(.0,1.,51):
            cases=[dict(bash=t),dict(bash=t,contact=True),dict(bash=t,sprint=max(0.,1.-t*1.873)),
                   dict(slide=t),dict(wall=t),dict(prone=1.,stride=t*math.tau,crawl=1.)]
            for sx,sy,air,walk in itertools.product((-1.,1.),(-1.,1.),(0.,1.),(-1.,1.)):
                state=dict(side=walk,lookx=sx,looky=sy,walk=1.,step=t*4.44,air=air,impact=.737*(1.-air))
                for kw in cases:
                    tr,s,part,fov,r=fit_pose(key,**state,**kw)
                    for j,d in enumerate(tips):
                        m=tr[j+3]
                        minimum=min(minimum,visible(d@m[1:]+m[0],77.))
                    for j,c in enumerate(bounds):
                        if c:plane=min(plane,c.margin(tr[j]))
                    n+=1
        print('%s 4:3 sleeve boundary %.3f, model vertices by near plane %.3f'%(key,minimum,plane),flush=True)
        assert minimum>1.01 and plane>1.01
    print(n,'high-motion camera samples verified.')

def gallery():
    def card(actions,name,size,cols=4):
        rows=[(k,'',opts) for k,opts in actions]
        contact_fit(rows,name,size=size,cols=cols,aa=2,labels=False)
    card([(key,dict(bash=t,contact=True)) for key in keys for t in (.139,.246,.34,.437)],
        'bash',(400,225))
    card([(key,dict(wall=t)) for key in keys for t in (0.,.426,.717,1.)],'brace',(400,225))
    def skid(t):
        return dict(slide=t,sprint=max(0.,1.-t*6.37),time=t*.78,walk=max(.0,1.-t*2.9))
    actions=[(key,skid(t)) for key in ('Carbine','Pistol','DMR','Tube') for t in (.0,.132,.307,.776)]
    actions += [(key,dict(slide=t,aim=min(1.,t*2.3),flip=1. if key=='Carbine' else 0.)) for key in ('Carbine','SMG','Shotgun') for t in (.093,.287,.431,.74)]
    card(actions,'slides',(432,243))
    actions=[(key,dict(prone=1.,stride=t*math.tau,crawl=1.,time=t)) for key in ('Carbine','SMG','Pistol','LMG','Bolt') for t in (.0,.21,.53,.76)]
    card(actions,'ground',(400,225))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--stress',action='store_true')
    parser.add_argument('--gallery',action='store_true')
    args=parser.parse_args()
    verify()
    if args.stress:stress()
    if args.gallery:gallery()
