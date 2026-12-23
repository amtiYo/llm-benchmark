"""Small inspection/contact-sheet utility for the linear-to-sRGB render output."""
from pathlib import Path
import math,sys
from PIL import Image,ImageDraw,ImageFont
import numpy as np
ROOT=Path(__file__).resolve().parent
WORK=ROOT/'work'
CONTENT=ROOT.parents[1]/'Content'/'Models'

def read(path):
    if path.suffix=='.png':return Image.open(path).convert('RGBA')
    raw=path.read_bytes();s=math.isqrt(len(raw)//4)
    return Image.frombytes('RGBA',(s,s),raw)
def load(key,j):
    return read(WORK/key/('%03d.rgba'%j))
def over(im,color):
    if isinstance(color,str) and color=='world':
        y=np.arange(im.height)/im.height
        env=np.array([[107,141,161],[171,188,192],[164,164,151],[118,116,94],[91,89,70],[77,78,62]],float)
        c=np.stack([np.interp(y,[0.,.44,.584,.619,.71,1.],col) for col in env.T],axis=-1)[:,None,:]/255.
        b=np.power(c,2.2)
    else:
        b=np.array(color,float)/255.
        b=b**2.2
    v=np.asarray(im).astype(np.float32)/255.
    a=v[:,:,3:4]
    out=((v[:,:,:3]**2.2)*a+b*(1-a))**(1/2.2)
    return Image.fromarray(np.minimum(255,out*255+.5).astype(np.uint8))
def select(key,idx=None):
    if idx is not None:return [WORK/key/('%03d.rgba'%j) for j in idx]
    return sorted((WORK/key).glob('*.rgba'))
def strip(key,idx=None,cols=6,side=200,color='world',name=None):
    paths=select(key,idx)
    w=side;h=side
    im=Image.new('RGB',(w*cols,h*math.ceil(len(paths)/cols)),(31,32,33))
    d=ImageDraw.Draw(im)
    f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Andale Mono.ttf',min(18,side//12))
    for j,path in enumerate(paths):
        v=over(read(path),color)
        if v.width!=w:v=v.resize((w,h),Image.Resampling.LANCZOS)
        p=((j%cols)*w,(j//cols)*h)
        im.paste(v,p)
        d.text((p[0]+7,p[1]+4),str(int(path.stem)),font=f,fill='white',stroke_width=1,stroke_fill='black')
    im.save(WORK/((name or key)+'.jpg'),quality=96)
    return im

def report(key):
    for p in select(key):
        v=np.asarray(read(p),float)
        a=v[:,:,3]/255
        mask=a>.1
        if not mask.any():continue
        y,x=np.where(mask)
        frac=(a*(v[:,:,0]>200)).mean()
        print(p.stem,'cover %.3f, heat %.3f, opaque %.3f'%(a.mean(),frac,(a>.95).mean()),'box',(x.min(),y.min(),x.max(),y.max()))
if __name__=='__main__':
    strip(sys.argv[1],cols=int(sys.argv[2]) if len(sys.argv)>2 else 6)
