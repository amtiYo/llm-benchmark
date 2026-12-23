"""Inspect the head and camera NVG transforms, optics, and hand contacts offline."""
import argparse
from pathlib import Path
import mesh
import previews
from pose import *
from night import HINGE,HANDLE,EYE_Y,GLASS_X,EYE_Z
from fit_trial import object_mesh
import fit_trial

stage=None
anim.night_pickup.restype=ctypes.c_char_p
anim.sample_night.restype=None

def sample_night(t,mode=0):
    out=np.empty(66,dtype=np.float64)
    parts=(ctypes.c_char_p*5)()
    anim.sample_night(mode,ctypes.c_float(t),ptr(out.ctypes.data),parts)
    names=[s.decode() if s else None for s in parts]
    return out[:60].reshape(5,4,3),names,out[60:63],out[63],out[64],out[65]

def assemble(t,mode=0):
    tr,names,eye,r,lens,fov=sample_night(t,mode)
    parts=[]
    for j,k in enumerate(names):
        if not k:continue
        v,ind=object_mesh(k)
        v=v.copy()
        p=tr[j,0];m=tr[j,1:]
        v['p']=v['p']@m+p;v['n']=v['n']@m
        parts.append((v,ind))
    return merge(parts),fov,lens

def frames(values=None,size=(448,252),cols=3,aa=2):
    if values is None:
        values=(0.,.108,.163,.193,.231,.273,.321,.369,.406,.442,.479,.505,.537,.559,.594,.628,.67,.709,.749,.782,.806)
    w,h=size
    im=Image.new('RGB',(cols*w,math.ceil(len(values)/cols)*h),(31,35,36))
    dr=ImageDraw.Draw(im);f=font(14)
    for i,t in enumerate(values):
        d,fov,lens=assemble(t)
        x,y=(i%cols)*w,(i//cols)*h
        im.paste(render(d,'nvsample',size=size,aa=aa,fov=fov),(x,y))
        dr.text((x+7,y+6),f'{t:.3f}   {lens:.2f}   {fov:.0f}°',font=f,fill='white',stroke_width=1,stroke_fill='black')
    im.save((stage or CACHE)/'nvg.jpg',quality=95)

def grip():
    w,h=640,400
    im=Image.new('RGB',(w*2,h*4))
    for j,t in enumerate([.263,.421,.53,.653]):
        tr,names,eye,r,lens,fov=sample_night(t)
        center=tr[1,0]+np.array(HANDLE)@tr[1,1:]+[0.,2.,-3.53]
        d=assemble(t)[0]
        for i,angle in enumerate([(-6.,56.,0),(7.,-34.,0)]):
            im.paste(product(d,'nvsample',target=center,distance=53.,rot=angle,fov=44.,size=(w,h),aa=2),(w*i,h*j))
    im.save((stage or CACHE)/'grip.jpg',quality=95)

def helmet():
    before=mesh.CONTENT
    u,v=read('ManHead')
    tex=Image.open(before/'Man.png').convert('RGB')
    pu,pv=tex.size
    x=np.mod(np.floor(u['uv'][:,0]*pu).astype(int),pu)
    y=np.mod(np.floor(u['uv'][:,1]*pv).astype(int),pv)
    colors=np.asarray(tex)[y,x].astype(np.float32)/255
    u['c'][:,:3]=np.clip(u['c'][:,:3]*colors,0,255)
    u['uv'][:]=.011
    head=(u,v)
    im=Image.new('RGB',(1260,1360))
    for j,t in enumerate((0.,.411,.531,1.)):
        d=merge([head,assemble(t,1)[0]])
        for i,angle in enumerate([(-9.,104.,0),(-17.,-161.,0)]):
            model=product(d,'nvsample',target=(8.,0,16.),distance=83.,rot=angle,fov=54.,size=(630,340),aa=2)
            im.paste(model,(630*i,j*340))
    im.save((stage or CACHE)/'nighthelmets.jpg',quality=95)

def hero():
    d=merge([object_mesh('ArmNVView'),object_mesh('ArmNVRail')])
    pickup=object_mesh(anim.night_pickup().decode())
    im=Image.new('RGB',(1440,800))
    for j,(model,target,rot,far,fov) in enumerate([(d,(20,0,16),(-16,29,0),33,49),(d,(21,0,16),(-16,-139,0),34,49),
             (d,(20,0,14.7),(1,0,0),33,32),(pickup,(0,0,0),(-29,27,0),54,49)]):
        image=product(model,'nvsample',target=target,distance=far,rot=rot,fov=fov,size=(720,400),aa=2)
        im.paste(image,(720*(j%2),400*(j//2)))
    im.save((stage or CACHE)/'nightgear.jpg',quality=95)

def validate():
    minimum=1.e6
    grasp=0.
    count=0
    before=1.
    optical=0.
    for t in np.linspace(.0,1.,241):
        for mode in (0,1,2):
            tr,names,eye,r,lens,fov=sample_night(t,mode)
            count+=1
            assert np.isfinite(tr).all() and np.isfinite(eye).all()
            assert np.max(np.abs(tr[:,1:]@tr[:,1:].transpose(0,2,1)-np.eye(3)))<1.e-6
            assert np.min(np.linalg.det(tr[:,1:]))>.999999
            assert np.linalg.norm(np.array([GLASS_X,EYE_Y,EYE_Z])@tr[1,1:]+tr[1,0]-eye)<1.e-5
            assert abs(r-1.617)<1.e-6
            if mode:
                assert np.max(np.abs(np.array(HINGE)@tr[1,1:]+tr[1,0]-HINGE))<1.e-5
                assert len(object_mesh(names[0])[1])+len(object_mesh(names[1])[1])<(1300 if mode==2 else 3700)
                if t>.79:assert np.max(np.abs(eye-[GLASS_X,EYE_Y,EYE_Z]))<1.e-5
                continue
            assert 0.<=lens<=1. and 35.99<=fov<=77.01 and lens>=optical
            optical=lens
            if t>.81:
                assert np.max(np.abs(eye-[9.221,0.,0.]))<1.e-5
                assert lens==1.
            for k,key in enumerate(names):
                if not key:continue
                xx=object_mesh(key)[0]['p']@tr[k,1:]+tr[k,0]
                x,y,z=xx.T
                w=x*np.tan(np.deg2rad(fov*.5))
                visible=(np.abs(y)<=w)&(np.abs(z)<=w*.75)
                if np.any(visible):
                    before=min(before,t)
                    minimum=min(minimum,x[visible].min())
                if k in (2,3) and .23<=t<=.716:
                    # Check the swept volumes of the two optical shells and
                    # the bridge. Allow a small squeeze in the glove pads.
                    x,y,z=((xx-tr[1,0])@tr[1,1:].T).T
                    rad=np.interp(x,(14.83,15.77,15.89,17.1,18.,22.84,23.5,26.5),(2.63,2.63,2.31,2.41,2.34,2.37,2.57,2.53))
                    d=np.maximum(np.maximum(14.83-x,x-26.48),np.sqrt((np.abs(y)-EYE_Y)**2+(z-EYE_Z)**2)-rad)
                    bridge=np.max(np.stack([18.-x,x-22.72,16.9-z,z-18.85,-5.43-y]),axis=0)
                    penetration=-min(np.min(d),np.min(bridge))
                    grasp=max(grasp,penetration)
                    assert penetration<.19,(k,t,penetration)
                    if k==3:assert penetration>-.23,(k,t,penetration)
    assert minimum*.39>3.19 and before>.085
    prop=object_mesh(anim.night_pickup().decode())[0]['p']
    assert np.max(np.abs(np.min(prop,axis=0)+np.max(prop,axis=0)))<.001
    assert 7.51<prop[:,2].max()<7.54
    mask=np.array(Image.open((stage or mesh.CONTENT)/'FxNV.png'))
    assert mask.shape==(1152,2048,4)
    assert mask[0,0,3]==255 and mask[-1,-1,3]==255 and mask[362:791,627:1421,3].max()==0
    print(f'{count} camera and helmet poses. First visible phase {before:.3f}. '
          f'Nearest visible vertex {minimum*.39:.3f} cm. Max pad compression {grasp:.3f} cm.')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--stage',type=Path)
    parser.add_argument('tasks',nargs='*')
    args=parser.parse_args()
    if args.stage:
        stage=fit_trial.stage=previews.CONTENT=args.stage
    for task in args.tasks or ['validate','frames','helmet','hero']:globals()[task]()
