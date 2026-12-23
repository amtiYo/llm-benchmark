"""Muted, editor-free validation and camera renders for the two support props."""
import argparse
from pathlib import Path
import mesh
import previews
from pose import *
import fit_trial
from fit_trial import object_mesh
import support_hands

stage=None
anim.sample_support.restype=None
actions=('smoke','plant','toss','remote')
timings=((.906,.62),(1.14,.63),(.87,.57),(.69,.46))

def sample(action,t,blend=1.,lookx=0.,looky=0.,fw=0.,side=0.,time=None,hold=0.,short=False):
    k=actions.index(action); state=np.array([time if time is not None else t*timings[k][0],t,blend,lookx,looky,fw,side,hold,short],np.float32)
    out=np.empty(68,dtype=np.float64)
    parts=(ctypes.c_char_p*7)()
    anim.sample_support(k,ptr(state.ctypes.data),ptr(out.ctypes.data),parts)
    names=[s.decode() if s else None for s in parts]
    return out[:60].reshape(5,4,3),names[:5],out[60:63],out[63],out[64:],names[5:]

def assemble(action,t,world=False,**kw):
    tr,names,release,press,meta,props=sample(action,t,**kw)
    pieces=[]
    for j,k in enumerate(names):
        if not k:continue
        v,ind=object_mesh(k)
        v=v.copy()
        p=tr[j,0];m=tr[j,1:]
        v['p']=v['p']@m+p;v['n']=v['n']@m
        pieces.append((v,ind))
    if world and action=='plant' and t>=meta[1]:
        v,ind=object_mesh(props[1]);v=v.copy();v['p']+=sample(action,meta[1])[2]
        pieces.append((v,ind))
    return merge(pieces),press

def frames(action,values=None,size=(448,252),cols=3,aa=2,world=False,**kw):
    if values is None:
        values={'smoke':(.05,.13,.184,.236,.297,.359,.401,.458,.516,.566,.614,.626,.677,.743,.821),
                'plant':(.085,.113,.154,.203,.264,.321,.417,.497,.58,.624,.665,.715,.761,.829,.891),
                'toss':(.077,.136,.185,.236,.31,.376,.441,.516,.563,.579,.613,.667,.748,.81,.876),
                'remote':(.109,.146,.204,.279,.338,.379,.404,.431,.461,.529,.589,.679,.744,.802,.863)}[action]
    w,h=size
    im=Image.new('RGB',(cols*w,math.ceil(len(values)/cols)*h),(31,35,36))
    dr=ImageDraw.Draw(im);f=font(14)
    for i,t in enumerate(values):
        d,press=assemble(action,t,world=world,**kw)
        x,y=(i%cols)*w,(i//cols)*h
        im.paste(render(d,'supportsample',size=size,aa=aa,fov=77.),(x,y))
        dr.text((x+7,y+6),f'{t:.3f}   {press:.2f}',font=f,fill='white',stroke_width=1,stroke_fill='black')
    im.save((stage or CACHE)/('support'+action+'.jpg'),quality=95)

def hero():
    w,h=832,468
    im=Image.new('RGB',(2*w,2*h))
    for j,(act,t) in enumerate((('smoke',.206),('plant',.329),('toss',.461),('remote',.312))):
        d,_=assemble(act,t)
        im.paste(render(d,'supportsample',size=(w,h),aa=2,fov=77.),((j%2)*w,(j//2)*h))
    im.save((stage or CACHE)/'support.jpg',quality=97)

def validate():
    def inside(p,r=.76):
        x,y,z=p.T
        w=x*np.tan(np.deg2rad(77.*.5))
        return (np.abs(y)<=w)&(np.abs(z)<=w*r)

    def geometry(name):
        if name not in pts:
            v,i=object_mesh(name)
            assert np.isfinite(v['p']).all()
            assert np.min(np.linalg.norm(v['n'],axis=1))>.998
            assert np.max(i)<len(v)
            pts[name]=np.ascontiguousarray(v['p'])
        return pts[name]

    pts={}
    for no,act in enumerate(actions):
        dur,trig=timings[no]
        _,_,_,_,(seconds,at,floor,seat),props=sample(act,0.)
        assert abs(dur-seconds)<1.e-6 and abs(trig-at)<1.e-6
        pickup=geometry(props[0])
        assert np.max(np.abs(pickup.max(axis=0)+pickup.min(axis=0)))<.001
        assert abs(np.min(pickup[:,2])+floor)<.001
        if act in ('plant','toss'):
            assert abs(geometry(props[1])[:,0].max()-seat)<.001
        if act=='smoke':
            assert abs(geometry(props[1])[:,2].min()+7.733)<.001
        if act!='remote':
            assert sample(act,trig-.0001)[1][0] and sample(act,trig)[1][0] is None
        else:
            assert props[1] is None
            assert abs(sample(act,trig)[3]-1.)<1.e-6
        count=0;minfront=1.e6;mint=1.;maxt=0.;peak=0.;worst=None
        issue=0.
        event=sample(act,trig)[2]
        for t in np.linspace(0.,1.,201):
            tr,names,release,press,meta,props=sample(act,t)
            assert np.isfinite(tr).all() and np.isfinite(release).all()
            assert np.max(np.abs(tr[:,1:]@tr[:,1:].transpose(0,2,1)-np.eye(3)))<1.e-6
            assert np.min(np.linalg.det(tr[:,1:]))>.999999
            assert 0.<=press<=1.
            peak=max(peak,sum(len(object_mesh(k)[1]) for k in names if k))
            if act!='remote' and t<trig:
                assert np.max(np.abs(release-tr[0,0]))<1.e-5
            if act in ('plant','toss'):
                for j,side in enumerate((-1,1)):
                    pivot=support_hands.PACK_PIVOT
                    x=np.array([pivot[0],pivot[1]*side,pivot[2]])
                    d=x@tr[j+1,1:]+tr[j+1,0]-x@tr[j+3,1:]-tr[j+3,0]
                    assert np.linalg.norm(d)<.245
                    if t<at-.222:assert np.linalg.norm(d)<.098
                if act=='plant' and .6<=t<=.731:
                    for j in (1,2,3,4):
                        x=geometry(names[j])@tr[j,1:,0]+tr[j,0,0]
                        issue=max(issue,x.max()-event[0]-seat)
            if act=='remote':
                assert np.max(np.abs(release-[-2.324,-.119,-.128]@tr[1,1:]-tr[1,0]))<3.e-5
                pivot=np.array(support_hands.CLICK_PIVOT)
                delta=pivot@tr[2,1:]+tr[2,0]-pivot@tr[4,1:]-tr[4,0]
                assert np.linalg.norm(delta)<.203
                q=((geometry(names[2])@tr[2,1:]+tr[2,0])-tr[1,0])@tr[1,1:].T
                x,y,z=q.T
                sdf=np.maximum(np.hypot(y+.119,z+.128)-1.075,-2.324-x)
                squeeze=-sdf.min()
                if .42<=t<=.571:issue=max(issue,squeeze)
                if .456<t<.52:assert squeeze>-.184,squeeze
            # Camera lag is additive. Reuse the vertex transforms for four limit cases.
            for j,name in enumerate(names):
                if not name:continue
                xx=geometry(name)@tr[j,1:]+tr[j,0]
                limits=np.array([sample(act,t,1.,u,w,w,u,tm)[0][j,0]-tr[j,0]
                         for u,w,tm in ((-1,-1,.662),(1,-1,.662),(-1,1,1.98),(1,1,1.98))])
                for offset in (np.zeros(3),*limits):
                    p=xx+offset
                    visible=inside(p)
                    if np.any(visible):
                        mint=min(mint,t);maxt=max(maxt,t)
                        depth=p[visible,0].min()*.39
                        if depth<minfront:minfront=depth;worst=(name,t)
            count+=5
        print(f'{act}: {count} poses / {peak} triangles, visible {mint:.3f}–{maxt:.3f}. '
              f'Nearest visible vertex {minfront:.3f} cm at {worst}. Pad overlap {issue:.3f} cm.',flush=True)
        assert minfront>3.18 and mint>.022 and maxt<.993
        assert issue<.271

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--stage',type=Path)
    parser.add_argument('tasks',nargs='*')
    args=parser.parse_args()
    if args.stage:
        stage=fit_trial.stage=previews.CONTENT=args.stage
    for task in args.tasks or ['validate','hero','plant','toss','remote','smoke']:
        if task in actions:frames(task,world=True)
        else:globals()[task]()
