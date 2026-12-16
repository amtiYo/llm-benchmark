"""Build the macOS catalog from the game's three-blade insignia."""
import json
from pathlib import Path
import numpy as np
from PIL import Image

root=Path(__file__).resolve().parents[2]
catalog=root/'Build/Mac/Resources/Assets.xcassets'
icons=catalog/'AppIcon.appiconset'
icons.mkdir(exist_ok=True,parents=True)
about=dict(author='riptide',version=1)
(catalog/'Contents.json').write_text(json.dumps(dict(info=about),indent=2)+'\n')

def color(code):
    return np.array([code>>16,(code>>8)&255,code&255],np.float32)
def fade(value):
    return np.clip(value,0,1)
def mix(a,b,u):
    return a+(b-a)*fade(u)[...,None]
def render(w):
    # Square-rooted corner curve and inset border preserve the Dock silhouette.
    y,x=(np.indices((w,w),dtype=np.float32)+.5)/w
    u,v=x-.5,y-.484
    def box(a,b):
        return .406-((np.maximum(abs(a)-.157,0)**3.04+
                      np.maximum(abs(b)-.157,0)**3.04)**(1/3.04)+.157)
    d=box(u,v)
    bright=np.exp(-((u+.27)**2+(v+.48)**2)*6.)
    plate=mix(color(0x052133),color(0x086976),bright)
    plate=mix(plate,color(0x021626),y)
    plate=mix(plate,color(0x0c5d81),np.exp(-((u-.39)**2+(v-.41)**2)*15.))
    # Concentric arcs are bearings on the tactical map.
    dist=np.hypot(u,v)
    for r in (.277,.314,.35):
        plate=mix(plate,color(0x8beada),.14*fade(1.-abs(dist-r)*870.))
    angle=(np.arctan2(v,u)/np.pi)*48
    plate=mix(plate,color(0x89fbe1),.31*(np.abs(angle-np.round(angle))<.037)*(dist>.337)*(dist<.35))
    # A low sun and the arc of the waterline cut through the three blades.
    sun=np.hypot(u+.063,v+.049)
    beam=mix(color(0xffcb70),color(0xff672f),(.23+v)*3.1)
    plate=mix(plate,color(0xfe974a),.27*np.exp(-sun**2*13.8))
    plate=mix(plate,beam,(sun<=.236)*(v<.05))
    for k in range(3):
        q=u+.033+v*.44-(k-1)*.177
        mask=(abs(q)<.059)&(abs(v)<.232)
        shine=mix(color(0xf4fff6),color(0x80f6de),(.26+v)*1.78)
        shine=mix(shine,color(0x009db3),.82*fade((v-.018)*4.7))
        shine=mix(shine,color(0xffffff),.78*fade((abs(q)-.053)/.009))
        plate=mix(plate,color(0x032235),.92*(abs(q)<.082)*(v>-.223)*(v<.251))
        plate=mix(plate,shine,mask)
    plate=mix(plate,color(0x062237),fade((v-.007)*14.4)*fade((-u-.214)*9.1))
    sea=.083+.058*np.cos((u-.13)*7.1)
    wave=v-sea
    plate=mix(plate,color(0x082436),fade(wave*95.)*fade((.39-abs(u))*8.))
    plate=mix(plate,color(0x12d8ca),fade((wave-.019)*96.)*fade((.17-(v+.28*u))*10.)*fade((.37-abs(u))*18.))
    crest=.14-.074*np.sin((u-.086)*6.)
    plate=mix(plate,color(0x40b8d7),fade((v-crest)*110.)*fade((.24-v)*9.)*fade((.37-abs(u))*18.))
    plate=mix(plate,color(0x031d30),fade((v-crest-.038)*24.)*fade((.408-abs(u))*10.))
    plate=mix(plate,color(0x96fff1),fade(1.-np.abs(wave-.008)*105.)*fade((.31-abs(u))*12.))
    plate=mix(plate,color(0x042234),fade((dist-.329)*31.)*fade((v+.042)*11.))
    plate=mix(plate,color(0xd5ffff),(.11+.33*bright)*np.exp(-np.abs(d-.005)*178.))
    plate=mix(plate,color(0x001320),fade((.004-d)*180.))
    shadow=box(u,v-.02)
    alpha=np.maximum(fade(.5+d*w),.32*np.exp(-np.minimum(14.,np.minimum(0.,shadow)**2*2180.)))
    plate=np.where((d>-.001)[...,None],plate,color(0x031120))
    return Image.fromarray(np.uint8(np.dstack((plate,255.*alpha))+.5))

master=render(1536)
entries=[]
for size in (16,32,128,256,512):
    for scale in (1,2):
        pixels=size*scale
        name=f'Riptide-{size}' + ('@2x' if scale>1 else '') + '.png'
        master.resize((pixels,pixels),Image.Resampling.LANCZOS).save(icons/name)
        entries.append(dict(filename=name,idiom='mac',scale=f'{scale}x',size=f'{size}x{size}'))
(icons/'Contents.json').write_text(json.dumps(dict(images=entries, info=about), indent=2)+'\n')
