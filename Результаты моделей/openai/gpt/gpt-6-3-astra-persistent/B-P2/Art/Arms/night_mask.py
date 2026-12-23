"""Original 16:9 ocular vignette for the Tern N-2. The center stays transparent."""
from pathlib import Path
import argparse
import numpy as np
from PIL import Image

HERE=Path(__file__).parent
OUTPUT=HERE.parent.parent/'Content'/'Models'
SIZE=(2048,1152)

def smooth(x,a,b):
    v=np.clip((x-a)/(b-a),0.,1.)
    return v*v*(3.-2.*v)

def shape(x,y):
    # The two pupils overlap considerably when the bridge is fitted.
    # Roll off their intersection instead of cutting a sharp seam into it.
    radial=np.sqrt(x*x+y*y)
    x=x*(1.+.013*radial*radial)
    y=(y-.0056)*(1.+.011*radial*radial)
    u=np.sqrt(.000717+x*x)-.211
    z=np.sqrt((u/.537)**2+(y/.513)**2)
    return z,u,y

def exp(x):return np.exp(-x*x)
def srgb(a):
    y=np.clip(a,0.,1.)
    return np.where(y<.0031308,12.92*y,1.055*y**(1/2.4)-.055)

def glass(width,height):
    rng=np.random.default_rng(74471)
    mote=np.zeros((height,width),np.float32)
    dust=np.zeros((height,width),np.float32)
    for k in range(620):
        x0=rng.uniform(-.806,.806)
        y0=rng.uniform(-.51,.51)
        r=shape(x0,y0)[0]
        if not .67<r<1.035:continue
        pos=width*.5+x0*height,height*.5+y0*height
        a=rng.uniform(-np.pi,np.pi)
        s,c=np.sin(a),np.cos(a)
        fibre=rng.random()<.028
        rad=rng.uniform(6.,19.) if fibre else min(5.4,max(.37,rng.lognormal(-.038,.71)))
        minor=rng.uniform(.31,.91) if fibre else rad*rng.uniform(.52,1.08)
        span=2.3*rad+2
        x1=max(int(pos[0]-span),0)
        x2=min(int(pos[0]+span),width)
        y1=max(int(pos[1]-span),0)
        y2=min(int(pos[1]+span),height)
        if x1>=x2 or y1>=y2:continue
        x=np.arange(x1,x2,dtype=np.float32)[None,:]-pos[0]
        y=np.arange(y1,y2,dtype=np.float32)[:,None]-pos[1]
        q=x*c+y*s
        p=y*c-x*s+(.014*q*q if fibre else 0.)
        dot=exp(q/rad)*exp(p/minor)
        shield=smooth(r,.67,.835)
        if rng.random()<.33:
            mote[y1:y2,x1:x2]+=dot*rng.uniform(.003,.051)*shield
        else:dust[y1:y2,x1:x2]+=dot*rng.uniform(.027,.234)*shield
    return mote,dust

def generate(size=SIZE,preview=False):
    width,height=size
    rng=np.random.default_rng(10423)
    mote,dust=glass(width,height)
    full=np.zeros((height,width,4),np.uint8)
    swatch=np.zeros((height,width,3),np.uint8) if preview else None
    x=(np.arange(width,dtype=np.float32)[None,:]+.5-width*.5)/height
    for j in range(0,height,96):
        i=min(j+96,height)
        y=(np.arange(j,i,dtype=np.float32)[:,None]+.5-height*.5)/height
        r,u,h=shape(x,y)
        ring=np.arctan2(h,u)
        fade=smooth(r,.629,.996)
        wall=smooth(r,.962,1.027)
        dark=.107*fade+.166*smooth(r,.871,.997)+.721*wall+.34*smooth(r,1.01,1.027)
        # Rays catch the clipped rim near the lower right and upper left.
        stamp=.462+.433*np.cos(2.94*ring+.151+x*.33)+.089*np.sin(4.99*ring+.71)
        arc=exp((h-.245-.033*x)/.157)*smooth(u,.18,.441)
        arc+=.64*exp((h+.174+.081*x)/.153)*smooth(u,.18,.477)
        arc+=.313*exp((h+.457-.013*x)/.091)*exp((u-.021)/.118)
        fine=rng.standard_normal(r.shape,dtype=np.float32)
        stain=.36+.211*np.sin(31.*x+41.*y+.17)+.18*np.cos(51.3*x-94.1*y+1.57)+.123*np.sin(73.*x+84.*y-1.)
        width=.000361*(stain+.061*fine)
        angle=r+width
        # Soft front coating, bright thin reflections, and serrated dark lip.
        front=(.45+stamp*.4+arc*.55)*(.026*exp((angle-.945)/.0239)+.055*exp((angle-.9791)/.00471))
        back=(.28+arc*.73)*(.043*exp((angle-.9887)/.0027)+.027*exp((angle-.964)/.007))
        rear=(.14+arc*.41+.14*stamp)*(.027*exp((angle-1.024)/.0071)+.059*exp((angle-1.041)/.00361))
        flare=.0067*exp((angle-.91)/.106)*arc*(.711+.267*stain)
        flare+=.00533*exp((angle-.923-.023*h)/.0033)*arc*(.57+.56*stain)
        rib=(.53+.47*np.sin(242.*ring+7.13*h))*(.073+.25*stamp+.58*arc)
        rear+=rib*.013*exp((angle-1.067)/.011)
        ringlight=front+back+rear+flare
        alpha=np.clip(dark+.54*ringlight+1.29*mote[j:i]+dust[j:i]+.0021*fade*fine,0.,1.)
        alpha=np.where(r>=1.029,1.,alpha)
        # Driver gets a straight-alpha sRGB texture. The peripheral steel
        # should stay very dim even when the intensifier is at full gain.
        darkmetal=.00067+.00059*stain+.000204*fine
        sheen=.000131*fade*(1.+.61*stain+.182*fine)
        base=darkmetal*wall+sheen+.000063*fade
        for chan,(cold,warm,dull,d) in enumerate(((.542,1.,.441,.621),(.894,.812,.626,.794),(.936,.674,.674,.851))):
            rad=base*d+front*cold+back*warm+rear*dull+flare*cold+mote[j:i]*.533
            rad=np.clip(rad,0.,alpha*.812)
            col=rad/np.maximum(alpha,1e-6)
            full[j:i,:,chan]=np.rint(srgb(col)*255).astype(np.uint8)
            if preview:
                # A generated tonal wedge and registration lines only.
                lum=.107+.067*np.sin(6*x+2*y)+.034*np.sin(3*x-37*y)+.009*fine
                lum+=.041*(np.mod(x,.0694)<.00113)+.041*(np.mod(y,.0694)<.00113)
                lu=lum*(.57,.958,.93)[chan]
                lu=np.where(y>.113,lum*(.96,.826,.42)[chan],lu)
                swatch[j:i,:,chan]=np.rint(srgb(lu*(1.-alpha)+rad)*255).astype(np.uint8)
        full[j:i,:,3]=np.rint(alpha*255).astype(np.uint8)
    return full,swatch

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--stage',type=Path,default=OUTPUT)
    parser.add_argument('--preview',action='store_true')
    args=parser.parse_args()
    data,proof=generate(preview=args.preview)
    edge=data[:,:,3]
    assert edge[0,0]==255 and edge[-1,-1]==255
    assert np.max(edge[362:791,627:1421])==0
    Image.fromarray(data).save(args.stage/'FxNV.png',compress_level=8)
    if args.preview:
        Image.fromarray(proof).resize((1360,765),Image.Resampling.LANCZOS).save(HERE/'work'/'nightmask.jpg',quality=97)
    print('alpha zero',round(np.mean(edge==0),4),'opaque',round(np.mean(edge==255),4),'size',SIZE)
