"""Surface atlas for Breakwater first person assets. Original procedural paint, woven fabric and stencils."""
from pathlib import Path
import math, random, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
from scipy import ndimage

HERE = Path(__file__).resolve().parent
CONTENT = HERE.parents[1] / 'Content' / 'Models'
CACHE = HERE/'work'
CACHE.mkdir(exist_ok=True)
ATLAS = CONTENT/'Arm.png'
SIZE = 4096

# top left, pixels, physical span (cm)
TILES = {
    'paint': (0,0,1024,23.5), 'steel': (1024,0,1024,13.2), 'cast':(2048,0,1024,13.0), 'poly':(3072,0,1024,16.9),
    'camo':(0,1024,2048,52.4), 'suede': (2048,1024,1024,14.4), 'nylon': (3072,1024,1024,15.2),
    'grip':(2048,2048,1024,11.0), 'cord':(3072,2048,1024,14.5),
}
MAP={k:((x+.5*n)/SIZE,(y+.5*n)/SIZE,(n-14)/SIZE/cm,cm) for k,(x,y,n,cm) in TILES.items()}

class Surface:
    def __init__(self,n,seed):
        self.n=n
        self.rng=np.random.default_rng(seed)
        self.y,self.x=np.mgrid[:n,:n].astype(np.float32)
    def noise(self,scale,xscale=None):
        n = self.n
        h=max(2,int(round(n/scale)))
        w=max(2,int(round(n/(xscale or scale))))
        a=self.rng.standard_normal((h,w),dtype=np.float32)
        if h==n and w==n:return a
        return ndimage.zoom(a,(n/h,n/w),order=1 if scale<=3 else 3,mode='grid-wrap',prefilter=scale>3)
    def paint(self,kind):
        n,r=self.n,self.rng
        grain = self.noise(1)
        pock = self.noise(2.4)
        dusk = self.noise(39)+self.noise(11)*.4
        grime= np.clip(self.noise(8)+self.noise(48)*1.6+self.noise(3)*.65+self.noise(138)*1.2-3.6,0,2.4)
        dust = self.noise(31)+.75*pock+grain+.35*self.noise(7)
        layer = 220+5.0*dusk+grain*5+pock*2.7
        if kind=='paint':
            layer += self.noise(108)*8.0-grime*25+grain*1.1 + (dust>3.1)*12
        if kind=='steel':
            layer+=self.noise(1,63)*6.8 + self.noise(27,224)*8.6-grime*13+grain*1.8
        if kind=='cast':
            layer+=pock*7.4+grain*5.4 - grime*16.5+self.noise(83)*6.8
        if kind=='poly':
            layer+=pock*4+grain*1.4-grime*14+self.noise(32)*2.8
        damage=Image.new('L',(n,n),128)
        d=ImageDraw.Draw(damage)
        for i in range(260 if kind!='poly' else 88):
            cx,cy=r.uniform(-20,n+20,2)
            ang=r.uniform(0,math.tau)
            dx,dy=math.cos(ang),math.sin(ang)
            bright=int(r.integers(30,108))
            length=np.clip(r.exponential(13),2,141)
            for _ in range(1+int(r.exponential(.36))):
                width=int(r.choice([1,1,1,1,2]))
                off=r.uniform(-3,3)
                sx=cx+off*dx
                sy=cy+off*dy
                ex=sx+length*dx;ey=sy+length*dy
                d.line([(sx,sy),(ex,ey)],fill=128-bright,width=width)
                d.line([(sx+dy,sy-dx),(ex+dy,ey-dx)],fill=128+bright,width=1)
        layer+=(np.array(damage.filter(ImageFilter.GaussianBlur(.42)),dtype=np.float32)-128)*np.clip(.76+grain*.32,.12,1.3)
        layer+=(self.noise(1.75)+self.noise(6)*.5>2.65)*14
        return np.stack((layer+grime*6,layer+grime*2,layer-grime*3),axis=-1)
    def textile(self,kind):
        n,r,x,y=self.n,self.rng,self.x,self.y
        grain=self.noise(1);dust=self.noise(17);dark=self.noise(73)
        wr,xr=self.noise(83),self.noise(71)
        def weave(period,angle=.32):
            a=math.cos(angle)*math.tau/period;b=math.sin(angle)*math.tau/period
            u=(x+xr*1.4)*a+(y+wr*1.1)*b
            v=-(x+xr*1.4)*b+(y+wr*1.1)*a
            return np.cos(u)*.6+np.sin(v)*.75 + np.cos(.5*u)*np.cos(.5*v)*1.3
        if kind=='camo':
            # Printed twill. Patches at several scales with printed flecks and a small ripstop check.
            layer = np.full((n,n,3),(124,119,90),dtype=np.float32)
            def patch(w,h,color,density,shred=.4):
                sh = self.noise(h,w)+shred*self.noise(h*.45,w*.5)+shred*.35*self.noise(h*.18,w*.13)
                sh += self.noise(4)*.06+grain*.03
                cov = np.clip((sh-density)*15.0,0,1)
                layer[:] += (np.array(color,dtype=np.float32)-layer)*cov[:,:,None]
            patch(188,109,(155,140,110),.01,.26)
            patch(140,72,(91,94,64),.25,.45)
            patch(152,55,(76,73,55),.71,.31)
            patch(107,64,(119,102,77),.77,.49)
            patch(90,45,(143,132,97),1.0,.33)
            patch(46,27,(167,151,121),1.31,.45)
            patch(42,19,(56,58,44),1.63,.43)
            patch(34,21,(189,176,139),1.61,.53)
            patch(22,11,(67,66,54),1.88,.5)
            patch(20,9,(196,191,158),1.96,.28)
            ru = np.minimum(np.mod(x+xr*1.8,23),np.mod(y+wr*1.8,23))
            stitch = np.where(ru<1,1,np.where(ru<2,-.77,0))
            value=weave(3.35,.04)*9+grain*7 + dust*4 + dark*5 + stitch*14
            return layer+value[:,:,None]
        grime=np.maximum(self.noise(44)+dust*.52+grain*.18-1.6,0)
        if kind=='suede':
            layer=219.0+grain*8.1+self.noise(2.6)*11 + dust*6 + dark*8 - grime*32 + self.noise(5)*6.0
            pits=ndimage.maximum_filter(grain,size=3)
            layer-=np.where((pits==grain)&(grain>2.12),31,0)
        elif kind=='grip':
            u=(x+xr*.9)*.81;v=(y+wr*.7)*.81
            tread=np.maximum(np.cos(u+v),np.cos(u-v))
            h=ndimage.gaussian_filter(np.clip(tread*4.5-2.2,-1.,.9),.48)
            layer=211 + np.gradient(h,axis=0)*31 + h*17 + grain*6+dust*5+dark*5-grime*29
        elif kind=='nylon':
            layer=213+weave(3.54,.21)*10+grain*6.4 + dust*6 + dark*9-grime*22
        else:
            layer=210+weave(5.2,.03)*15.8+grain*8+dust*5 + dark*5-grime*20
        return np.stack((layer+grime*5,layer+grime*2,layer-grime*2),axis=-1)

def make_base():
    im=Image.new('RGB',(SIZE,SIZE),(255,255,255))
    for j,(k,(x,y,n,_)) in enumerate(TILES.items()):
        s=Surface(n,780+j*73)
        tex=s.paint(k) if j<4 else s.textile(k)
        im.paste(Image.fromarray(np.uint8(np.clip(tex,0,255))),(x,y))
        print('tile',k,flush=True)
        del s,tex
    im.paste((255,255,255),(0,0,110,110))
    im.save(CACHE/'base.png',compress_level=2)
    return im

def font(size,f='DIN Condensed Bold.ttf'):
    return ImageFont.truetype('/System/Library/Fonts/Supplemental/'+f,size=size)

def lettering(d,rect,string,color,face='DIN Condensed Bold.ttf',tracking=0):
    x,y,x2,y2=rect
    w,h=round(x2-x),round(y2-y)
    f=font(min(152,h*3),face)
    if not tracking:
        b=f.getbbox(string)
        mask=Image.new('L',(b[2]-b[0]+2,b[3]-b[1]+2))
        dc=ImageDraw.Draw(mask)
        dc.text((1-b[0],1-b[1]),string,fill=255,font=f)
    else:
        mask=Image.new('L',(len(string)*180,220))
        dc=ImageDraw.Draw(mask)
        sx=4
        for c in string:
            dc.text((sx,10),c,fill=255,font=f)
            sx+=f.getlength(c)+tracking
        mask=mask.crop(mask.getbbox())
    mask=mask.resize((w,h),Image.Resampling.LANCZOS)
    d.bitmap((round(x),round(y)),mask,fill=color)

def serial_patch(w,h,code='MK-4',color=(164,158,138),bg=(48,47,45),seed=22):
    im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im)
    r=random.Random(seed)
    sz=(h-14)//16
    for j in range(16):
        for i in range(16):
            if i==0 or j==15 or ((j==0 or i==15) and (i+j)%2==0) or (1<=i<15 and 0<j<15 and r.random()<.54):
                d.rectangle((7+sz*i,7+sz*j,6+sz*(i+1),6+sz*(j+1)),fill=color)
    x=h+8
    lettering(d,(x,8,w-10,h*.38),code,color,tracking=4)
    lettering(d,(x,h*.5,w-10,h*.66),'ID    A'+str(r.randrange(140,993))+'-'+str(r.randrange(1104,9998)),color)
    for i in range(x,w-9,3):
        if r.random()<.44:d.line((i,.76*h,i,.9*h),fill=color,width=r.randrange(1,5))
    return im

def make_label(w,h,bg,fg,lines,seed=1,face='DIN Condensed Bold.ttf',track=0):
    im=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(im)
    if type(lines)==str: lines=[lines]
    for i,s in enumerate(lines):
        t=h/len(lines)
        lettering(d,(w*.035,t*(i+.1),w*.965,t*(i+.90)),s,fg,face,track)
    return im

class Atlas:
    def __init__(self):
        if not (CACHE/'base.png').exists():self.im=make_base()
        else:self.im=Image.open(CACHE/'base.png').convert('RGB')
        self.patches={}
        self.px,self.py=8,3080
        self.line=0
    def add(self,key,patch,wear=.035,grain=3.0):
        if key in self.patches: return self.patches[key]
        w,h=patch.size
        if self.px+w>4088:
            self.px=8;self.py+=self.line+16;self.line=0
        if self.py+h>4088: raise ValueError(f'No room left for {key} {w} {h} (at {self.px}, {self.py})')
        x,y=self.px,self.py
        self.line=max(self.line,h);self.px+=w+16
        rng=np.random.default_rng(sum((i+1)*ord(c) for i,c in enumerate(key)))
        pixels=np.array(patch,dtype=np.float32)
        if wear>0:
            pm=rng.standard_normal((h,w),dtype=np.float32)
            damage=pm+ndimage.gaussian_filter(pm,1.1)*3.1
            base=pixels[1,1]
            dusty=np.clip((damage-(2.9-wear*16))*1.3,0,1)
            pixels+=(base-pixels)*dusty[:,:,None]
        if grain>0:
            pixels+=rng.standard_normal((h,w,1),dtype=np.float32)*grain
        padded=np.pad(np.uint8(np.clip(pixels,0,255)),((7,7),(7,7),(0,0)),'edge')
        self.im.paste(Image.fromarray(padded),(x-7,y-7))
        self.patches[key]=((x+.5)/SIZE,(y+.5)/SIZE,(x+w-.5)/SIZE,(y+h-.5)/SIZE)
        return self.patches[key]
    def save(self):
        CONTENT.mkdir(parents=True,exist_ok=True)
        self.im.save(ATLAS,compress_level=2)
        (CACHE/'atlas.rgb').write_bytes(self.im.tobytes())
        (CACHE/'atlas.json').write_text(json.dumps(self.patches,indent=2))
        print(f'{len(self.patches)} stencils. Used {self.py+self.line-3072}/1024 atlas rows.')
if __name__=='__main__':make_base()
