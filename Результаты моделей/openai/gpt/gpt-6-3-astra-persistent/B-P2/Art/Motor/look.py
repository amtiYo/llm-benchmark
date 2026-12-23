"""Offline material and layout inspection from original BWM assets."""
from forge import HERE,DEST,WORK,O,tracer,SIZE
from PIL import Image,ImageFilter
from pathlib import Path
import subprocess,json
def view(name,items,eye,target,fov=57,size=(1100,680),samples=2,sky=(.56,.66,.82),sun=(2.3,2.1,1.8),dir=(.6,-.85,.85),bg=(.5,.65,.87),exposure=1,lights=(),bloom=.06,atlas='Mot'):
    args=[str(len(items))]
    def add(*a):
        for v in a:
            if isinstance(v,(list,tuple)):add(*v)
            elif isinstance(v,Path):args.append(json.dumps(str(v),ensure_ascii=False))
            else:args.append(str(v))
    alt=None
    for item in items:
        mesh,loc,*options=(item,O) if isinstance(item,str) else item
        other=options[0] if options else None
        if other:
            assert alt in (None,other)
            alt=other
        add(DEST/f'Mot{mesh}.bwm' if isinstance(mesh,str) else mesh,loc,1 if other else 0)
    def page(tag):
        source=DEST/(tag+'.png')
        raw=WORK/(tag+'.tex')
        with Image.open(source)as png:
            if not raw.exists() or raw.stat().st_mtime<source.stat().st_mtime:
                raw.write_bytes(png.convert('RGB').tobytes())
            assert png.width==png.height
            return raw,png.width
    add(*page(atlas),size,samples,fov,exposure,eye,target,sky,sun,dir,bg,len(lights),lights)
    if alt:add(*page(alt))
    image=WORK/(name+'.rgb')
    subprocess.run([tracer(),'render',str(image)],input=' '.join(args),text=True,check=True)
    im=Image.frombytes('RGB',size,image.read_bytes())
    if bloom:
        p=im.filter(ImageFilter.GaussianBlur(radius=size[0]*.007))
        im=Image.blend(im,p,bloom)
    im.save(WORK/(name+'.png'))
    image.unlink()
    return im
