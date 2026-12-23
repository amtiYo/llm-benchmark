"""Synthetic sky luminance and starlight for the island's night profile.
Angles are those seen by the renderer. The low resolution irradiance field
omits the Moon, which is treated as an area light in the game.
"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import math
R=np.random.default_rng(411277)
p=Path(__file__).absolute().parent/'Ready'
h=1024
w=4096
def fnoise(k):
    base=R.standard_normal((h//k,w//k)).astype('f')
    return ndimage.zoom(base,k,order=2,mode='grid-wrap',grid_mode=True)
def billow(s):
    v=sum(q*fnoise(k) for k,q in s)
    return (v-v.mean())/v.std()
b=billow([(256,.69),(128,.5),(64,.44),(16,.22),(8,.18),(4,.13),(2,.09),(1,.083)])
a=billow([(64,.21),(16,.17),(4,.14),(1,.131)])
# Use an orthogonal projection of the direction to keep the great circle
# of faint starlight continuous through the azimuth seam.
heights=(1-np.arange(h,dtype='f')/h)[:,None]*(np.pi/2)
az=np.arange(w,dtype='f')[None,:]*(np.pi*2/w)
x,y,z=np.cos(az)*np.cos(heights),np.sin(az)*np.cos(heights),np.sin(heights)
proj=.637*x+.638*y+.432*z
along=.619*x-.759*y+.134*z
streak=np.exp(-np.power(abs(proj-.019*b+.009*a)/.192,1.81))
core=np.exp(-np.power(abs(proj-.015*b+.004*a)/.057,1.62))
glob=np.maximum(0,(along+1)*.5)**3
branches=np.clip(.54+.29*b+.112*a,0.,1.4)
silver=np.clip(streak*.56+core*.43,0,1.5)*(.35+glob*1.14)*branches*(.84+.3*np.clip(a,-1.,2.55))
haze=np.exp(-z*6.4) * np.clip(.94+.128*b+.034*a,.43,1.44)
spread=np.exp(-z*2.88)
city=np.exp(-z*9.1)*np.maximum(0,.82*x+.573*y)**14
def c3(f,color):
    return f[...,None]*np.asarray(color,'f')
base=c3(haze,[.085,.137,.174])+c3(spread,[.042,.062,.1])+c3(city,[.154,.083,.061])
base+=np.array([.012,.025,.057],'f')
veil=(1-np.exp(-z*6.7))
base+=c3(silver*veil,[.065,.077,.108])
base+=c3(np.clip(silver-a*.103-.55,0,None)*veil,[.085,.043,.005])
# Synthetic stellar population. Integrated energy of each unresolved
# point is spread in sky coordinates to withstand TAA at 1440 across.
for n,scale,count,rad in [(0,.12,45700,.45),(1,.74,5409,.51),(2,2.4,765,.53),(3,7.8,159,.682)]:
    u=R.uniform(0,w,count)
    v=(1-np.arcsin(R.uniform(size=count))*2/np.pi)*h
    tint=R.choice(np.arange(4),size=count,p=[.31,.43,.19,.07])
    col=np.array([[.57,.711,1.],[.793,.931,1.],[1.,.876,.676],[1.,.659,.445]],np.float32)[tint]
    c=R.uniform(.39,1.38,count)**1.56*scale*veil[v.astype(int),0]
    c*=1+(3.-n)*.74*silver[v.astype(int),u.astype(int)]
    col*=c[:,None]
    iu=np.floor(u).astype(int);iv=np.floor(v).astype(int)
    stretch=1/np.maximum(np.sin(np.pi*v/(2*h)),.3)
    for i in range(-4,6):
        for j in range(-2,4):
            q=np.minimum(iv+j,h-1)
            dist2=(((iu+i-u)/stretch)**2+(iv+j-v)**2)
            coef=np.exp(-.5*dist2/(rad*rad))
            if n==3:coef+=.032*np.exp(-dist2*.175)
            np.add.at(base,(q,(iu+i)%w),col*coef[:,None])
def save(filename,l):
    v=np.clip(l/12.3,0.,1.)
    s=np.where(v<.0031308,12.92*v,1.055*(v**(1/2.4))-.055)
    # Dither the low blue tones before quantization.
    s=s*255+R.uniform(-.42,.42,s.shape[:2])[...,None]+.5
    Image.fromarray(np.uint8(np.clip(s,0,255))).save(p/(filename+'.png'),compress_level=3)
save('Sky5',base)
mini=base.reshape(128,8,512,8,3).mean(axis=(1,3))
save('Sky5Small',mini)
cube=np.ones((512,1024,4),dtype='<f2')
cube[:256,:,:3]=base.reshape(256,4,1024,4,3).mean(axis=(1,3))*1.6+[.222,.32,.475]
cube[256:,:,:3]=[.077,.091,.119]
cube.tofile(p/'Light5.cube')
print('Baked',base.shape,'mean',base.mean(axis=(0,1)))

