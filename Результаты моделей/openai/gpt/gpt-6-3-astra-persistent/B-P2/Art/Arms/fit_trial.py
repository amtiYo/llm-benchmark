"""Offline inspection for attachment sockets, transitions and all contact poses."""
import argparse
from pathlib import Path
import mesh
import previews
from pose import *
from fit_hardware import CAN
from fit_lights import LAMP

motion_fields=('bash','wall','slide','prone','crawl','stride','lean','contact')
models={}
stage=None
anim.fit_model.restype=ctypes.c_char_p
anim.sample_fit.restype=None
variants=[keys[k] for k in CAN]

def object_mesh(name):
    if name not in models:
        actual=mesh.CONTENT
        try:
            if stage and (stage/(name+'.bwm')).exists():mesh.CONTENT=stage
            models[name]=read(name)
        finally:mesh.CONTENT=actual
    return models[name]

def fit_pose(key,mask=7,flip=0.,light=False,kit=0,phase=0.,**kw):
    state=np.array([keys.index(key)]+[kw.get(k,10. if k=='shot' else 0.) for k in params]+[mask,flip,light,kit,phase]+[kw.get(k,0.) for k in motion_fields],dtype=np.float32)
    out=np.empty(134,dtype=np.float64)
    parts=(ctypes.c_char_p*6)()
    anim.sample_fit(ptr(state.ctypes.data),ptr(out.ctypes.data),parts)
    names=['Arm'+key+s for s in ('','Mag','Bolt','L','R')]+[s.decode() if s else None for s in parts[:5]]
    if parts[5]:names[3]=parts[5].decode()
    return out[:120].reshape(10,4,3),out[120:132].reshape(4,3),names,out[132],out[133]

def fitted(key,**kw):
    tr,sockets,names,fov,r=fit_pose(key,**kw)
    transformed=[]
    for j,k in enumerate(names):
        if not k:continue
        v,ind=object_mesh(k)
        v=v.copy()
        p=tr[j,0];m=tr[j,1:]
        v['p']=v['p']@m+p;v['n']=v['n']@m
        transformed.append((v,ind))
    # The first-person lens has its own projection. Glass sights switch to a HUD.
    if names[7]:
        t=clamp((kw.get('flip',0.)-.41)/.476)
        fov=mix(ads[keys.index(key)],17.,t*t*(3.-2.*t))
    elif key in ('DMR','Tube','Bolt'):fov=34.
    return merge(transformed),mix(77.,fov,kw.get('aim',0.))

def fit_frame(key,size=(640,360),aa=1,**kw):
    d,fov=fitted(key,**kw)
    return render(d,'assembly',size=size,aa=aa,fov=fov)

def contact_fit(rows,output,size=(384,216),cols=3,aa=1,labels=True):
    w,h=size
    im=Image.new('RGB',(cols*w,math.ceil(len(rows)/cols)*h),(31,35,36))
    dr=ImageDraw.Draw(im);f=font(14)
    for j,(key,label,settings) in enumerate(rows):
        frame=fit_frame(key,size=size,aa=aa,**settings)
        x,y=(j%cols)*w,(j//cols)*h
        im.paste(frame,(x,y))
        if labels:dr.text((x+8,y+7),label,font=f,fill='white',stroke_width=1,stroke_fill='black')
    path=(stage or CACHE)/(output+'.jpg')
    im.save(path,quality=95)
    print(path,flush=True)
    return im

def progress(key,kit,values=None,**kw):
    if values is None:values=[0.,.131,.27,.343,.383,.427,.474,.546,.604,.652,.706,.748,.78,.886,.961]
    return contact_fit([(key,f'{key}  {kit}  {t:.3f}',{'kit':kit,'phase':t,'time':t*1.55,**kw}) for t in values],key+'install'+str(kit))

def kit_views():
    im=Image.new('RGB',(1536,894),(31,35,36))
    for j,key in enumerate(('Cove','AER','Beam')):
        d=object_mesh('ArmFit'+key)
        for i,angle in enumerate([(-38.,104,0),(-57,60,0)]):
            model=product(d,'assembly',target=(0,0,0.),distance=56.2 if j==0 else 52.,rot=angle,fov=42,size=(768,298),aa=2)
            im.paste(model,(768*i,j*298))
    im.save((stage or CACHE)/'kits.jpg',quality=95)

def matrix_check(f):
    m,s,parts,fov,r=f
    assert np.isfinite(m).all() and np.isfinite(s).all()
    assert np.max(np.abs(m[:,1:]@m[:,1:].transpose(0,2,1)-np.eye(3)))<1.e-5
    assert 13.9<=fov<=70.1 and .39<=r<=3.01
    for p in parts:
        if p:object_mesh(p)

def validate_fittings():
    n=0
    for k,key in enumerate(keys):
        for mask in range(8):
            for lit in (False,True):
                for flip in (0.,1.):
                    tr,s,parts,fov,r=fit_pose(key,mask,flip,lit,aim=1.)
                    matrix_check((tr,s,parts,fov,r))
                    b,bare=pose(key,aim=1.)
                    can=bool(k in CAN and mask&1)
                    mx=bool(k in (0,2) and mask&2)
                    light=bool(k in LAMP and mask&4)
                    assert bool(parts[5])==can
                    assert bool(parts[6])==bool(parts[7])==mx
                    assert bool(parts[8])==light and bool(parts[9])==(light and lit)
                    relief=np.array([8. if mx and flip else 0.,0.,0.])
                    assert np.max(np.abs(tr[:5,0]-b[:,0]-relief))<1.e-5
                    assert np.max(np.abs(tr[:5,1:]-b[:,1:]))<1.e-6
                    assert np.max(np.abs(s[1,1:]))<.0001
                    if can:
                        assert np.max(np.abs(s[0]-tr[0,0]-tr[0,1]*CAN[k][1]))<1.e-4
                        assert np.max(np.abs(tr[5,0]-tr[0,0]-tr[0,1]*CAN[k][0]))<1.e-4
                    else:assert np.max(np.abs(s[0]-bare[0]-relief))<1.e-5
                    if mx and flip:
                        assert abs(fov-(24 if k==0 else 26))<.001 and abs(r-1.314)<.001
                        assert np.max(np.abs(tr[6]-tr[7]))<1.e-6
                    else:assert abs(fov-ads[k])<.001 and np.max(np.abs(s[1]-bare[1]))<1.e-6
                    if light:
                        assert np.max(np.abs(tr[8,0]-tr[0,0]-LAMP[k]@tr[0,1:]))<1.e-4
                        assert np.max(np.abs(s[3]-tr[8,0]-tr[8,1]*(5.146 if k==3 else 6.34)))<1.e-4
                        if lit:assert np.max(np.abs(tr[8]-tr[9]))<1.e-6
                    n+=1
        for kit in (1,2,4):
            pick=anim.fit_model(k,kit,-2)
            object_mesh(pick.decode())
            if k not in CAN or (kit==2 and k not in (0,2)):continue
            if kit==1:object_mesh(anim.fit_model(k,kit,-1).decode())
            # Neither the item at entry nor the switching glove should ever
            # reach the visible raster, even in a taller 4:3 window.
            tan_half=math.tan(math.radians(77./2))
            for t in (0.,.1869,.1871,.8189,.8191):
                m,s,parts,fov,r=fit_pose(key,kit=kit,phase=t)
                slots=[3] if t>0. else []
                if t<.8:slots+=[5] if kit==1 else [6,7] if kit==2 else [8]
                for h in slots:
                    v=object_mesh(parts[h])[0]['p']@m[h,1:]+m[h,0]
                    ratio=np.maximum(np.abs(v[:,2])*4./3.,np.abs(v[:,1]))/(tan_half*np.maximum(v[:,0],1.e-6))
                    assert np.min(ratio)>1.01,(parts[h],t)
            for t in np.linspace(0,1,161):
                m,s,parts,fov,r=fit_pose(key,kit=kit,phase=t,time=t*1.7)
                matrix_check((m,s,parts,fov,r))
                if .19<=t<=.81:assert parts[3].startswith('ArmFitGrip')
                if t>=.82 or t<.187:assert parts[3]=='Arm'+key+'L'
                if kit==2:
                    u=fit_pose(key,flip=t,aim=t)
                    matrix_check(u)
                    pivot=np.array([0.,2.08,-2.731]);a=u[0]
                    assert np.max(np.abs(a[6,0]+pivot@a[6,1:]-a[7,0]-pivot@a[7,1:]))<1.e-5
                n+=1
    print(n,'attachment states checked for orthonormality, contacts and valid model names.',flush=True)

def gallery():
    kit_views()
    contact_fit([(key,key,kw) for key in variants for kw in ({},{'inspect':.38},{'aim':1.,'flip':1. if key in ('SMG','Carbine') else 0.})],
                'fittings',size=(512,288),cols=3,aa=2,labels=False)
    contact_fit([(key,key,{'kit':kit,'phase':t}) for key,kit in [('Carbine',1),('Carbine',2),('Carbine',4),('Pistol',1),('Pistol',4),('Bolt',1)]
               for t in (.378,.473,.571,.716)],'fitmotion',size=(416,234),cols=4,aa=2,labels=False)
    contact_fit([(key,key,{'aim':1.,'flip':t}) for key in ('Carbine','SMG') for t in (.0,.237,.419,.526,.624,.739,.871,1.)],
                'fitflip',size=(416,234),cols=4,aa=2,labels=False)

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--stage',type=Path)
    args.add_argument('--validate',action='store_true')
    args.add_argument('--gallery',action='store_true')
    args.add_argument('--test',nargs='*')
    opts=args.parse_args()
    if opts.stage:
        stage=opts.stage
        previews.CONTENT=stage
    if opts.validate:validate_fittings()
    if opts.gallery:gallery()
    for test in opts.test or []:progress(test[:-1],int(test[-1]))
