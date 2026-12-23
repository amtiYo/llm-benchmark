"""Generate and pack the original Breakwater effects. Offline only."""
from dataclasses import dataclass
from pathlib import Path
import argparse, os, subprocess
from PIL import Image
import numpy as np
from scipy import ndimage
from display import ROOT, WORK, CONTENT, read, strip

@dataclass(frozen=True)
class Recipe:
    output:str
    event:str
    cols:int
    rows:int
    size:int
    grid:int
    samples:int
    quality:float
    seed:int=28191
    preroll:int=0
    extra:int=0

    @property
    def count(self):return self.rows*self.cols
    @property
    def folder(self):return WORK/self.event
    @property
    def files(self):return [self.folder/('%03d.rgba'%i) for i in range(self.count+self.extra)]

recipes={
    'blast':Recipe('FxBlast','blast',8,8,512,136,2,1.09),
    'dust':Recipe('FxDust','dust',8,4,256,108,3,1.12,seed=28191),
    'flame':Recipe('FxFlame','flame',8,4,256,108,3,1.13,seed=28191,preroll=26,extra=27),
    'muzzle':Recipe('FxMuzzle','muzzle',4,4,256,0,3,1.),
    'jet':Recipe('FxJet','jet',4,4,256,0,3,1.),
    'smoke':Recipe('FxSmoke','smoke',8,4,192,90,2,1.04,seed=42177,preroll=39,extra=27),
    'signal':Recipe('FxSignal','signal',8,4,192,90,2,1.04,seed=49268,preroll=39,extra=27),
    'splash':Recipe('FxSplash','splash',8,4,192,148,4,1.),
    'wake':Recipe('FxWake','wake',8,4,128,0,3,1.),
}

def compiler(src='pyro'):
    WORK.mkdir(exist_ok=True)
    env={**os.environ,'TMPDIR':str(WORK)}
    target=WORK/('sim-'+src)
    cmd=['clang++','-std=c++17','-O3','-ffast-math','-mcpu=apple-m1','-Wall','-Wextra',src+'.cpp','-o',str(target)]
    subprocess.run(cmd,cwd=ROOT,env=env,check=True)
    return target

def execute(recipe,workers=2):
    muzzle=recipe.event in ('muzzle','jet')
    target=compiler('muzzle' if muzzle else recipe.event if recipe.event in ('splash','wake') else 'pyro')
    recipe.folder.mkdir(exist_ok=True)
    cmd=['nice','-n','8',str(target),'--event',recipe.event,'--grid',str(recipe.grid),'--size',str(recipe.size),
         '--aa',str(recipe.samples),'--quality',str(recipe.quality),'--seed',str(recipe.seed),
         '--end',str(recipe.count+recipe.extra),'--pre',str(recipe.preroll),
         '--workers',str(workers),'--folder',str(recipe.folder)]
    if muzzle:cmd=['nice','-n','8',str(target),recipe.event,str(recipe.folder),str(recipe.size),str(recipe.samples),str(workers)]
    if recipe.event=='splash':cmd=['nice','-n','8',str(target),str(recipe.folder),str(recipe.size),str(recipe.samples),str(workers),str(recipe.grid)]
    if recipe.event=='wake':cmd=['nice','-n','8',str(target),str(recipe.folder),str(recipe.size),str(recipe.samples),str(workers)]
    log=WORK/(recipe.event+'.log')
    with log.open('w') as f:subprocess.run(cmd,cwd=ROOT,stdout=f,check=True)
    print(log.read_text().splitlines()[-1],flush=True)

def validate(recipe):
    for path in recipe.files:
        if path.stat().st_size!=4*recipe.size**2:raise ValueError('frame has wrong size '+str(path))

def clarity(im,strength):
    # Subtle, alpha-aware local contrast recovers volume detail softened by the
    # finite integration aperture. The clamp limits halos around bright points.
    if strength==0:return im
    v=np.asarray(im,dtype=np.float32)/255.
    a=v[:,:,3:4]
    correction=np.zeros_like(v[:,:,:3])
    premult=v[:,:,:3]*a
    scale=max(.60,im.width/512.)
    for radius,weight in [(1.27,.725),(3.38,.263),(9.63,.127)]:
        sigma=radius*scale
        blur=ndimage.gaussian_filter(premult,(sigma,sigma,0.),mode='nearest')
        al=ndimage.gaussian_filter(a,(sigma,sigma,0.),mode='nearest')
        avg=blur/np.maximum(al,1.e-6)
        correction+=strength*weight*(v[:,:,:3]-avg)
    v[:,:,:3]+=np.clip(correction,-.079,.079)*np.minimum(1.,a*1.6)
    return Image.fromarray(np.clip(v*255+.5,0,255).astype('uint8'))

def dilate(im,radius):
    # Straight alpha with a few pixels of color bleed guards against dark sampling fringes.
    from scipy.ndimage import distance_transform_edt
    v=np.asarray(im).copy()
    a=v[:,:,3]
    if not (a>0).any():return im
    if radius:
        dist,near=distance_transform_edt(a==0,return_indices=True)
        fill=(a==0)&(dist<=radius)
        v[fill,:3]=v[near[0,fill],near[1,fill],:3]
    return Image.fromarray(v)

def premul(im):
    x=np.asarray(im,dtype=np.float32)/255.
    c=x[:,:,:3]
    linear=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
    x[:,:,:3]=linear*x[:,:,3:4]
    return x

def straight(x):
    a=x[:,:,3:4]
    c=x[:,:,:3]/np.maximum(.00001,a)
    x[:,:,:3]=np.where(c<.0031308,12.92*c,1.055*np.maximum(c,0.)**(1/2.4)-.055)
    return Image.fromarray(np.clip(x*255+.5,0,255).astype('uint8'))

def loop(recipe):
    # Choose the closest overlap by comparing appearance and upward motion.
    # Feather from the base upwards so the seam travels with the rising gas.
    n=recipe.count
    band=11
    small=np.stack([premul(read(p).resize((48,48),Image.Resampling.BOX)) for p in recipe.files])
    luminance=small[:,:,:,:3].sum(axis=-1)
    scales=[]
    for i in range(recipe.extra-band+1):
        a,b=small[i:i+band],small[i+n:i+n+band]
        cost=np.mean(np.abs(a-b),axis=(1,2,3))
        rate=np.mean(np.abs(np.diff(a-b,axis=0)))
        amount=np.mean(luminance[i:i+n])
        hold=np.std(luminance[i:i+n].mean(axis=(1,2)))
        score=(cost*np.hanning(band)).mean()+.19*rate+.073*hold-.041*amount
        scales.append(float(score))
    i=int(np.argmin(scales))
    print(recipe.event,'loop starts at',i,'with',band,'overlap frames',flush=True)
    size=recipe.size
    x,y=np.meshgrid(np.linspace(0,1,size,dtype=np.float32),np.linspace(0,1,size,dtype=np.float32))
    shift=.237*(y-.52)+.026*np.cos(18*x+1.3*y)
    for k in range(n):
        im=read(recipe.files[i+k])
        if k<band:
            a=premul(read(recipe.files[i+n+k]));b=premul(im)
            w=np.clip(((k+.5)/band+shift-.15)/.70,0,1)[:,:,None]
            w=w*w*(3.-2*w)
            im=straight(a*(1.-w)+b*w)
        yield im

def check_padding(im):
    alpha=np.asarray(im)[:,:,3]
    border=max(2,int(im.width*.02))
    highest=max(alpha[:border].max(),alpha[-border:].max(),alpha[:,:border].max(),alpha[:,-border:].max())
    if highest!=0:raise ValueError('effect touched tile boundary')

def pack(recipe,install=False):
    validate(recipe)
    atlas=Image.new('RGBA',(recipe.cols*recipe.size,recipe.rows*recipe.size))
    frames=loop(recipe) if recipe.extra>0 else (read(p) for p in recipe.files)
    out=WORK/(recipe.output+'.png')
    qa=WORK/(recipe.event+'Tiles')
    qa.mkdir(exist_ok=True)
    for j,im in enumerate(frames):
        check_padding(im)
        im=clarity(im,{'blast':.853,'dust':.582,'flame':.473,'smoke':.679,'signal':.536,'splash':.481,'wake':.739}.get(recipe.event,0.))
        im=dilate(im,max(2,recipe.size//85))
        x=(j%recipe.cols)*recipe.size
        y=(j//recipe.cols)*recipe.size
        atlas.paste(im,(x,y))
        # Optional individual tiles are kept inside the source workspace for inspection.
        (qa/('%03d.rgba'%j)).write_bytes(im.tobytes())
    atlas.save(out,compress_level=7)
    print(recipe.output,*atlas.size,'%.2f MiB'%(out.stat().st_size/(1024**2)),flush=True)
    if install:out.replace(CONTENT/(recipe.output+'.png'))
    return qa.name

def contact(recipe):
    pages={
        'blast':[0,1,2,3,4,6,8,10,12,14,16,19,22,25,28,32,36,39,42,45,48,51,55,59],
        'dust':list(range(0,32,2)),
        'flame':list(range(32)),
    }
    strip(recipe.event+'Tiles',pages.get(recipe.event),cols=6 if recipe.event=='blast' else 8 if recipe.rows==4 and recipe.cols==8 and recipe.event!='dust' else 4,
          side=min(recipe.size,224),name=recipe.output,color=(31,62,81) if recipe.event in ('splash','wake') else 'world')

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('events',nargs='*')
    parser.add_argument('--pack-only',action='store_true')
    parser.add_argument('--render-only',action='store_true')
    parser.add_argument('--install',action='store_true')
    parser.add_argument('--workers',type=int,default=2)
    args=parser.parse_args()
    for key in args.events or recipes:
        recipe=recipes[key]
        if not args.pack_only:execute(recipe,args.workers)
        if not args.render_only:
            pack(recipe,args.install)
            contact(recipe)
if __name__=='__main__':main()
