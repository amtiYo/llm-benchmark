"""Small CPU-only lookdev and AO driver. No runtime dependency."""
from mesh import *
from atlas import CACHE,HERE
import subprocess,ctypes,os
from PIL import Image

ray=HERE/'ray.cpp';lib=CACHE/'ray.dylib'
if not lib.exists() or ray.stat().st_mtime>lib.stat().st_mtime:
    subprocess.run(['clang++','-std=c++17','-O3','-ffast-math','-dynamiclib','-fPIC',str(ray),'-o',str(lib)],check=True,env={**os.environ,'TMPDIR':str(CACHE)})
cpp=ctypes.CDLL(str(lib))
ptr=ctypes.c_void_p
threads=3
def bake(datas,samples=24,radius=4.2,strength=.44):
    v,i=merge(datas)
    out=np.empty(len(v),np.float32)
    cpp.bake(ptr(v.ctypes.data),len(v),ptr(i.ctypes.data),len(i),samples,ctypes.c_float(radius),ptr(out.ctypes.data),threads)
    start=0
    for v,_ in datas:
        occ=out[start:start+len(v)];start+=len(v)
        tint=(1.-np.minimum(.75,occ)*strength)
        v['c'][:,:3]=np.clip(v['c'][:,:3]*tint[:,None]+.5,0,255).astype(np.uint8)

def render(data,path,at=O,rot=O,fov=77.,sun=(-.6,-.62,.92),size=(1280,720),aa=1,exposure=1.,alpha=False):
    v,i=data
    img=np.empty((size[1],size[0],4),np.uint8)
    frame=struct.pack('<17f3i',*at,*sum(rotation(rot),()),*sun,fov,exposure,*size,aa)
    rgb=CACHE/'atlas.rgb'
    src=CONTENT/'Arm.png'
    if not rgb.exists() or rgb.stat().st_mtime<src.stat().st_mtime:rgb.write_bytes(Image.open(src).convert('RGB').tobytes())
    tex=np.memmap(rgb,dtype=np.uint8,mode='r')
    cpp.render(ptr(v.ctypes.data),len(v),ptr(i.ctypes.data),len(i),ptr(tex.ctypes.data),frame,ptr(img.ctypes.data),threads)
    res=Image.fromarray(img)
    if not alpha:res=res.convert('RGB')
    res.save(CACHE/(path+'.png'),compress_level=2)
    return res

def product(data,path='hero',target=(12,0,-5),distance=165,rot=(-9,77,0),fov=34.,**kw):
    center=mad(target,rotation(rot)[0],-distance)
    return render(data,path,at=center,rot=rot,fov=fov,**kw)
def view(key,parts=('', 'Mag','Bolt','L','R')):
    return merge([read('Arm'+key+s) for s in parts if (CONTENT/('Arm'+key+s+'.bwm')).exists()])
def default(key):
    parts=view(key,('', 'Mag','Bolt'))
    data=view(key)
    product(parts,'side')
    render(transform(data,(27,11,-11),(2,-7,-3)),'hip')
    render(transform(data,(21,0,-8)),'ads',fov=64)
if __name__=='__main__':
    import sys
    default(sys.argv[1] if len(sys.argv)>1 else 'Carbine')
