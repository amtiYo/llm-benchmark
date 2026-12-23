from previews import *
import os
from PIL import ImageDraw
from atlas import font
src=HERE/'pose_trial.cpp'
inl=HERE/'ArmPose.inl'
gear=HERE/'GearPose.inl'
lib=CACHE/'pose.dylib'
if not lib.exists() or max(p.stat().st_mtime for p in (src,*HERE.glob('*.inl')))>lib.stat().st_mtime:
    subprocess.run(['clang++','-std=c++17','-O3','-Wall','-Wextra','-dynamiclib','-fPIC',str(src),'-o',str(lib)],check=True,env={**os.environ,'TMPDIR':str(CACHE)})
anim=ctypes.CDLL(str(lib))
keys=['Carbine','DMR','SMG','Pistol','Tube','LMG','Shotgun','Bolt']
ads=[64.,26.,67.,70.,50.,62.,66.,14.]
params=['time','aim','sprint','lower','reload','shot','kick','walk','step','side','lookx','looky','impact','air','inspect','empty']
def pose(key,**kw):
    state=np.array([keys.index(key)]+[kw.get(k,10. if k=='shot' else 0.) for k in params],dtype=np.float32)
    out=np.empty(69,dtype=np.float64)
    anim.sample_pose(ptr(state.ctypes.data),ptr(out.ctypes.data))
    return out[:60].reshape(5,4,3),out[60:].reshape(3,3)
assets={}
def render_pose(key,name='sample',size=(800,450),aa=1,**kw):
    if key not in assets:
        assets[key]=[read('Arm'+key+s) for s in ('','Mag','Bolt','L','R')]
    matrices,sockets=pose(key,**kw)
    transformed=[]
    for j,(vertices,indices) in enumerate(assets[key]):
        v=vertices.copy();p=matrices[j,0];m=matrices[j,1:]
        v['p']=v['p']@m+p;v['n']=v['n']@m;transformed.append((v,indices))
    d=merge(transformed)
    fov=mix(77.,ads[keys.index(key)],kw.get('aim',0.))
    return render(d,name,size=size,aa=aa,fov=fov)
def contact(key,param,values,name=None,size=(448,252),cols=3,aa=1,**kw):
    im=Image.new('RGB',(size[0]*cols,size[1]*math.ceil(len(values)/cols)),(31,35,36))
    dr=ImageDraw.Draw(im)
    f=font(18)
    for j,a in enumerate(values):
        frame=render_pose(key,size=size,aa=aa,**{**kw,param:a})
        x,y=(j%cols)*size[0],(j//cols)*size[1]
        im.paste(frame,(x,y));dr.text((x+9,y+8),f'{param}  {a:.3f}',font=f,fill='white',stroke_width=1,stroke_fill='black')
    path=CACHE/((name or key+param)+'.jpg')
    im.save(path,quality=94)
    return im
if __name__=='__main__':
    import sys
    for key in sys.argv[1:] or ['Carbine']:
        contact(key,'reload',[0,.12,.19,.239,.303,.374,.47,.552,.624,.679,.72,.765,.813,.878,.944])
        contact(key,'inspect',[.0,.13,.255,.4,.518,.62,.702,.8,.898])
        contact(key,'sprint',[.0,.5,1.],walk=1.,step=2.24)
