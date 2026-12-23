"""Breakwater unit insignia and Mac asset catalog. All paths project-local."""
from pathlib import Path
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter,distance_transform_edt
import numpy as np
import json
root=Path(__file__).resolve().parents[2]
rng=np.random.default_rng(591)
n=1024
Y,X=np.mgrid[:n,:n].astype(np.float32)
def edge(a):
    t=np.clip(a*.5+.5,0,1)
    return t*t*(3-2*t)
def field(r,w,y=512):
    a,b=abs(X-512)-w+r,abs(Y-y)-w+r
    return r-np.hypot(np.maximum(a,0),np.maximum(b,0))-np.minimum(np.maximum(a,b),0)
def shape(points):
    im=Image.new("L",(n,n))
    ImageDraw.Draw(im).polygon([(round(512+5.25*(x-64)),round(509+5.25*(y-62))) for x,y in points],255)
    return np.array(im).astype(np.float32)/255
def blend(a,b,t):
    return a+(b-a)*t[:,:,None]
def norm(a):return (a-a.mean())/a.std()
def metal(mask):
    return (distance_transform_edt(mask)-distance_transform_edt(1-mask)).astype(np.float32)
outer=shape([(4,17),(124,17),(109,75),(64,114),(19,75)])
inner=shape([(16,26),(112,26),(102,67),(64,100),(26,67)])
wave=shape([(25,57),(51,48),(78,35),(94,36),(80,42),(72,51),(81,60),(106,54),(105,64),(83,73),(66,72),(53,66),(44,65),(29,71)])
base=shape([(36,79),(54,74),(67,80),(86,81),(64,99)])
badge=np.maximum(outer-inner,np.maximum(wave,base))
mask=metal(badge)
die=field(197,411)
alpha=np.maximum(edge(die),gaussian_filter(edge(field(196,405,529)),12)*.49)
fall=np.hypot((X-242)*.92,Y+41)/1120
grain=rng.normal(size=die.shape).astype(np.float32)
wrap=norm(gaussian_filter(grain,65))+.35*norm(gaussian_filter(grain,26))+.35*np.sin(Y*.005+X*.003)
sea=np.maximum(0,(1.-np.cos(21.3*wrap))*.5)**14
etch=.035*sea+.07*grain
pattern=np.sin((X+Y)*1.3)*np.cos((X-Y)*1.3)
mapColor=blend(np.array([50,76,80]),np.array([8,19,23]),np.clip(fall,.0,1.))
bg=mapColor+(pattern*1.6+sea*8+grain*3.1)[:,:,None]
bevel=np.exp(-((die-4)/2.8)**2)
bg+=((19+16*np.sin(X*.0123+Y*.004))*bevel+np.exp(-abs(die)*.039)*8)[:,:,None]
shade=gaussian_filter(np.roll(badge,(16,0),axis=(0,1)),10)
bg*=1-.8*shade[:,:,None]
bg=blend(bg,np.array([12,21,24]),edge(1-die))
bg=blend(bg,np.array([71,45,19]),np.roll(edge(mask),(8,0),axis=(0,1)))
Yt=np.clip((Y-190)/650,0,1)
copper=blend(np.array([255,221,143]),np.array([198,118,35]),Yt)
brass=blend(np.array([252,238,200]),np.array([221,187,115]),Yt)
gold=blend(copper,brass,wave)
# Raised edges catch a narrow streak of polished light.
height=gaussian_filter(np.clip(mask/6,0,1),1.26)
v,u=np.gradient(height)
highlight=np.exp(-((.88*X-.56*Y-244)/201)**2)*.62+np.exp(-((Y+.42*X-869)/78)**2)*.47
light=257*v+121*u+highlight*40+grain*3.5+norm(gaussian_filter(grain,(.7,15)))*2
gold+=(light[:,:,None]*np.array([.92,.88,.86]))
color=blend(bg,gold,gaussian_filter(badge,.63))
image=Image.fromarray(np.uint8(np.clip(np.dstack((color,255*alpha))+.5,0,255)))
catalog=root/'Build'/'Mac'/'Resources'/'Assets.xcassets'
dest=catalog/'AppIcon.appiconset'
dest.mkdir(exist_ok=True,parents=True)
meta=dict(info=dict(author="xcode",version=1))
(catalog/'Contents.json').write_text(json.dumps(meta,indent=2)+'\n')
files=[]
for k in (16,32,128,256,512):
    for scale in (1,2):
        size=f"{k}x{k}"
        suffix="@2x" if scale==2 else ""
        name=f"icon_{size}{suffix}.png"
        files.append(dict(filename=name,idiom="mac",scale=f"{scale}x",size=size))
        image.resize((k*scale,k*scale),Image.Resampling.LANCZOS).save(dest/name)
meta.update(images=files)
(dest/'Contents.json').write_text(json.dumps(meta,indent=2)+'\n')
