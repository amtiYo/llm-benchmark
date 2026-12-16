"""Pack tileable surface response maps for Riptide's Unreal materials."""
from review import hdr
from library import *
from PIL import Image,ImageDraw
from scipy import ndimage as ndi
import numpy as np
import struct
import math
np.seterr(over='raise',invalid='raise')
rng=np.random.default_rng(744)
ROOT=Path(__file__).parent
OUTPUT=ROOT/'Generated'
OUTPUT.mkdir(exist_ok=True)
def save(name,im):
    if im.ndim==2:im=np.stack([im,im,im],2)
    if im.shape[2]==3:im=np.dstack((im,np.ones_like(im[:,:,0])))
    h,w,_=im.shape
    with (OUTPUT/(name+'.bin')).open('wb') as f:
        f.write(struct.pack('<II',w,h)); f.write((np.clip(im[:,:,[2,1,0,3]],0,1)*255+.5).astype(np.uint8).tobytes())
    print(name,w,h,flush=True)
def read(k,sz=1024):
    p=maps(k)
    def img(c):return np.array(Image.open(p[c]).convert('RGB').resize((sz,sz),Image.Resampling.LANCZOS),dtype=np.float32)/255
    return img('Diffuse'),img('nor_dx')[:,:,:2]
def standard(a):
    return (a-a.mean())/max(1e-5,a.std())
def field(n,sx,sy=None):
    a=rng.standard_normal(size=(n,n)).astype(np.float32)
    return standard(ndi.gaussian_filter(a,(sy or sx,sx),mode='wrap'))
def octaves(n,freqs,weight=.65,sy=1.):
    return standard(sum(field(n,s,s*sy)*weight**i for i,s in enumerate(freqs)))
def grad(x,s):
    return np.stack([.5+(np.roll(x,-1,axis=i)-np.roll(x,1,axis=i))*s for i in (1,0)],axis=2)
def caustic(n):
    """Sunlight concentration from a periodic height field at a fixed depth."""
    random=np.random.default_rng(907)
    def wave(r):
        q=random.standard_normal((n,n),dtype=np.float32)
        return standard(ndi.gaussian_filter(q,(r,r*.76),mode='wrap'))
    surface=wave(24)+.34*wave(14)+.063*wave(8)
    def derivative(i):
        return (np.roll(surface,-1,i)-np.roll(surface,1,i))*.5
    v=derivative(0)*217;u=derivative(1)*217
    y,x=np.mgrid[:n,:n].astype(np.float32)
    energy=np.zeros((n,n),dtype=np.float32)
    for dx in (.06,.35,.62,.9):
        for dy in (.06,.35,.62,.9):
            def offset(f):
                a=f*(1-dy)+np.roll(f,-1,0)*dy
                return a*(1-dx)+np.roll(a,-1,1)*dx
            i=(x+dx+offset(u)+n).astype(np.int32)%n
            j=(y+dy+offset(v)+n).astype(np.int32)%n
            energy+=np.bincount((j*n+i).ravel(),minlength=n*n).reshape(n,n)
    energy=ndi.gaussian_filter(energy/16,.95,mode='wrap')
    return np.clip(.44*np.log1p(energy),0,1)
def terrain():
    for name,key,means,sat,contrast,normal in [
        ('Meadow','leafy_grass',[108,121,63],1.22,.84,1.05),
        ('Sand','sand_03',[213,195,156],.6,1.35,1.25),
        ('Trail','brown_mud_dry',[137,107,81],.77,.85,1.),
        ('Stone','rock_face_03',[109,107,97],.85,1.1,1.3)]:
        c,n=read(key)
        diff=(c-np.mean(c,axis=(0,1))); lum=diff.mean(2)
        rgb=(diff*sat+(1-sat)*lum[:,:,None])*contrast+np.float32(means)/255
        if name=='Sand':
            rgb+=field(1024,1)[:,:,None]*.026
            n=n+grad(field(1024,1),.033)-.5
        if name=='Meadow':
            light=np.clip(standard(c[:,:,1]-c[:,:,0])*.65,-1,1)
            rgb[:,:,0]-=light*.07
            rgb[:,:,1]+=light*.036
        save('T_'+name,rgb)
        save('T_'+name+'N',np.dstack(((n-.5)*normal+.5,.5+standard(lum)*.142)))
    a,_=read('aerial_grass_rock')
    save('T_Region',np.stack([standard(a.mean(2))*.17+.5,.5+standard(a[:,:,1]-a[:,:,2])*.17,octaves(1024,[40,20,10,5,2],.79)*.175+.5,caustic(1024)],axis=2))
def surfaces():
    size=512
    atlas=np.empty((1024,2048,4),np.float32)
    for k,key in enumerate(['worn_asphalt','rough_concrete','fine_grained_wood','denim_fabric','rusty_painted_metal','rough_concrete','dark_rock_02','worn_asphalt']):
        n=size-24
        c,xy=read(key,n)
        gray=standard(c.mean(2))
        if k==2:gray=gray.T.copy();xy=xy.transpose(1,0,2)[:,:,[1,0]]
        if k==0:
            # Fine brushed striations with chipped scratches and fingerprints.
            cuts=Image.new('L',(n,n));dr=ImageDraw.Draw(cuts)
            for _ in range(270):
                cx,cy=rng.integers(0,n,2)
                dx,dy=rng.normal(size=2)*rng.uniform(1,28)
                dr.line([cx,cy,cx+dx,cy+dy],fill=int(rng.uniform(30,240)),width=1)
            scratches=np.array(cuts,np.float32)/255.
            gray=standard(.52*field(n,3,.4)+.47*field(n,7)+.4*field(n,.36)+.33*field(n,24)+1.85*scratches)
            xy=grad(gray,.034)
        if k==4:
            wear=octaves(n,[20,10,5,2,.75],.84,.85)
            fleck=np.maximum(.0,field(n,.58)*.7+wear*.51-1.1)
            gray=standard(standard(gray-ndi.gaussian_filter(gray,9,mode='wrap'))*.26-fleck*.74+wear*.45+field(n,1.3)*.22)
            xy=grad(gray,.048)
        if k==3:
            y,x=np.mgrid[:n,:n]
            weave=np.cos(2*np.pi*(x*110+y*44)/n)*np.cos(2*np.pi*(y*88-x*48)/n)
            gray=standard(weave*1.2+field(n,5)*.25+gray*.39)
            xy=grad(gray,.061)
        if k==5:gray=0*gray;xy[:]=.5
        strength=[.050,.116,.118,.074,.081,.0,.163,.095][k]
        src=np.dstack([.5+(xy-.5)*[.68,.78,1.,1.,.87,0.,1.4,.74][k],.5+gray*strength,.5+gray*min(.17,strength*1.7)])
        x=k%4*size;y=k//4*size
        atlas[y:y+size,x:x+size]=np.pad(src,((12,12),(12,12),(0,0)),mode='wrap')
    save('T_Detail',atlas)
    c,xy=read('bark_brown_02')
    save('T_Bark',np.dstack([xy,.5+standard(c.mean(2))*.16]))
def sky():
    # Keep sun coordinates in sync with FMatch::CreateScene.
    presets=[('sunflowers_puresky','4k','T_Clouds',1.32,(.89,1.025,1.18)),
             ('table_mountain_1_puresky','4k','T_CloudsAmber',1.12,(2.75,1.94,1.46)),
             ('kloofendal_48d_partly_cloudy_puresky','4k','T_CloudsBright',1.15,(.84,.93,.91)),
             ('kloppenheim_03_puresky','2k','T_CloudsFront',1.14,(.51,.59,.63))]
    for key,res,name,sat,tint in presets:
        a=hdr(maps(key,['hdri'],res)['hdri'])
        a=a[:len(a)//2].copy()
        h,w,_=a.shape
        y,x=np.unravel_index(a.max(2).argmax(),a.shape[:2])
        print('solar disc at',x/w,1.-y/h,flush=True)
        lum=a.mean(2)
        a=np.maximum(a*sat-lum[:,:,None]*(sat-1.),.004)
        a*=np.array(tint)
        if name=='T_CloudsAmber':
            t=np.arange(h)[:,None,None]/h
            light=np.exp(-((t-.856)/.186)**2)
            a*=1.+light*np.array((.56,.02,-.26))
        elif name=='T_CloudsFront':
            a=np.minimum(a,1.6)
            a=np.maximum(.013,(a-.27)*1.24+.215)
        # Compand radiance to preserve clouds around the solar disc.
        a=np.log2(1+np.minimum(a,15.9)*4)/6.
        save(name,a)
def waves():
    n=1024
    h=octaves(n,[14,7,3,1.6,.65],.62,.45)
    d=grad(h,.28)
    # Cellular stretched foam filaments using a periodic Worley field.
    y,x=np.mgrid[:n,:n].astype(np.float32)
    y+=18*octaves(n,[25,11,5,2],.57)
    x+=19*octaves(n,[25,11,5,2],.57)
    from scipy.spatial import cKDTree
    points=rng.uniform(0,n,(2250,2))
    t=cKDTree(points,boxsize=n)
    r=t.query(np.stack([x,y],2),k=2)[0]
    foam=np.exp(-(r[:,:,1]-r[:,:,0])*.42)*.83+field(n,1.2)*.08
    save('T_Ripple',np.dstack([d,.5+.16*h,foam]))
    # Streaming cloud noise for the eye wall, foam and pooled particle effects.
    save('T_Veil',np.stack([np.clip(.46+octaves(512,[26,13,6,3,1.4,.55],.76)*.18,0,1),.5+field(512,3.8)*.16,.5+field(512,.65)*.22],axis=2))
if __name__=='__main__':
    terrain();surfaces();sky();waves()
