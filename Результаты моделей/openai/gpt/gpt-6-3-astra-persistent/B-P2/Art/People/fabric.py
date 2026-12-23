"""Generate original textile, hardware, lens and insignia atlases for Breakwater.
UVs are authored in top-left image space. Every tile is padded for mip filtering.
"""
from pathlib import Path
import numpy as np
from skin import complexion,iris
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'Content'/'Models'
RES=2048
# x,y,width,height. Texture coordinates sample inside the border by 6px.
TILES={
    'camo':(0,0,1024,1024),
    'gear':(1024,0,512,512), 'jersey':(1536,0,512,512),
    'mold':(1024,512,512,512), 'boot':(1536,512,512,512),
    'metal':(0,1024,512,512),'mesh':(512,1024,512,512),
    'molle':(1024,1024,1024,128),'band':(1024,1152,1024,128),
    'velcro':(1024,1280,512,256),'pad':(1536,1280,512,256),
    'optic':(0,1536,768,256),'unit':(768,1536,256,256),'flag':(1024,1536,384,256),
    'medic':(1408,1536,256,256),'radio':(1664,1536,256,256),'white':(1920,1536,128,128),'iris':(1920,1664,128,128),
    'name':(0,1792,512,128),'id':(512,1792,256,128),'caution':(768,1792,384,128),
    'serial':(1152,1792,384,128),'skinHigh':(1536,1792,256,128),'skinLow':(1792,1792,256,128),
    'buckle':(0,1920,256,128),'zipper':(256,1920,512,128),
    'sole':(768,1920,512,128),'web':(1280,1920,512,128),'pull':(1792,1920,256,128),
}
COLORS=[
    dict(camo=['818061','77775a','988766','4f5c46','a69e81','696d4c','474336','cbc19d'],
         gear='81765b',band='786c50',mold='635d49',jersey='605941',boot='726555',patch='34332b',stencil='b1ad8c',pad='4d4a3f',lens='496769',dash='cda349',name='RAVEN',num='07'),
    dict(camo=['a79570','7f735b','bda57b','918462','bfae8a','74744f','6b5541','d3c09d'],
         gear='9c8562',band='907959',mold='746149',jersey='847256',boot='826e54',patch='4f4432',stencil='cab490',pad='61503d',lens='735333',dash='e49a42',name='NOMAD',num='21'),
    dict(camo=['5c6563','4f595b','63645f','394044','737975','444c4b','302f31','8e9592'],
         gear='4b5150',band='565c59',mold='393c3b',jersey='373b3d',boot='383939',patch='272b2c',stencil='a3a89f',pad='333435',lens='445d69',dash='bb784a',name='BREACH',num='36'),
]

def uv_rect(name):
    x,y,w,h=TILES[name]
    return np.array([x+6,y+6])/RES, np.array([w-12,h-12])/RES

def c(s):
    if isinstance(s,str): return np.array(tuple(bytes.fromhex(s)),np.float32)
    return np.array(s,np.float32)
def col(v):
    return tuple(np.clip(c(v),0,255).astype(np.uint8))
def norm(x): return (x-np.mean(x))/max(.001,np.std(x))
def rgb(arr): return Image.fromarray(np.clip(arr,0,255).astype(np.uint8))
def mix(a,b,x): return c(a)+(c(b)-c(a))*np.expand_dims(x,-1)
def sat(x): return np.maximum(0,np.minimum(1,x))
def font(h,heavy=False):
    file='Arial Black.ttf' if heavy else 'DIN Condensed Bold.ttf'
    return ImageFont.truetype('/System/Library/Fonts/Supplemental/'+file,h)
def lines(d,points,color,w):
    d.line(points,col(color),width=w,joint='curve')
def label(d,xy,string,color,h,heavy=False,anchor='mm'):
    d.text(xy,string,font=font(h,heavy),fill=col(color),anchor=anchor)
def grid(h,w): return np.mgrid[0:h,0:w].astype(np.float32)
class Paint:
    def __init__(self,j):
        self.j=j
        self.r=np.random.default_rng(1520+j*396)
        self.p=COLORS[j]
        self.image=Image.new('RGB',(RES,RES),(127,127,127))

    def tex(self,h,w,sx,sy=None):
        """Band limited tileable speckle."""
        if sy is None: sy=sx
        if sx==sy==1: return self.r.standard_normal((h,w),np.float32)
        h2=max(3,round(h/sy))
        w2=max(3,round(w/sx))
        field=self.r.standard_normal((h2,w2),np.float32)
        return norm(nd.zoom(field,(h/h2,w/w2),order=2,mode='grid-wrap',grid_mode=True))

    def camo(self):
        h=w=1024
        palette=self.p['camo']
        n=lambda a,b=None:self.tex(h,w,a,b)
        y,x=grid(h,w)
        dx=n(54)*28+n(29,13)*7+n(7)*1.6
        dy=n(67,35)*17+n(30,13)*4+n(7)*1.3
        def m(a,b,f,rough=.25):
            field=n(a,b)+rough*n(14,7)
            yy=y+dy
            xx=x+dx
            v=nd.map_coordinates(field,(yy,xx),mode='grid-wrap',order=1)+.09*n(5)+.055*n(2)
            return v-f
        img=mix(palette[0],palette[1],sat(.5+.47*n(130)))
        for j,(sx,sy,th) in enumerate([(193,109,.42),(143,71,.52),(86,44,.88),(68,43,.85),(60,26,1.22),(35,15,1.57)]):
            base=m(sx,sy,th)
            # Vary hue within each patch and feather at about thread width.
            strength=sat(.5+6*base)*(1-.18*sat(n(90)))
            img=img+(c(palette[j+2])-img)*strength[...,None]
        # grid of reinforcing thread, dust and soft old wash marks.
        thread=.055*((x%18)==0)+.051*((y%18)==0)-.039*((y%18)==1)-.044*((x%18)==1)
        grain=.035*n(180)+.042*n(37)+.016*n(6)+.046*n(1)+.034*n(2,7)
        weave=.018*np.sin(y*2.7+x*.3)+.021*np.sin(x*3+y*.17)
        img*=1+(thread+grain+weave)[...,None]
        # Keep pale sand below clipping in full sun. A stronger pattern
        # and a measured lift on slate retain detail under diffuse fill.
        gain=(1.073,1.023,1.169)[self.j]
        img=(img-112)*1.064+112
        return rgb(img*gain)

    def generic(self,name,h,w):
        p=self.p
        base=dict(gear=p['gear'],jersey=p['jersey'],mold=p['mold'],boot=p['boot'],
                  metal='dededc',mesh=('635f52','756054','565b60')[self.j],molle=p['band'],band=p['band'],velcro=p['patch'],
                  pad=p['pad'],sole='333332',web=p['gear'],zipper=p['band'])[name]
        boost=(1.096,1.074,1.221)[self.j]
        if name in ('band','web','molle','zipper'):boost*=1.067
        elif name in ('metal','mesh'):boost=1.
        base=c(base)*boost
        n=lambda a,b=None:self.tex(h,w,a,b)
        y,x=grid(h,w)
        grain=.037*n(52)+.03*n(10)+.041*n(2)+.052*n(1)
        if name in ('jersey','mesh'):
            grain+=.038*np.cos(x*2.0)+.059*np.cos(x*2+y*2.1)+.055*n(2,9)
            if name=='mesh': grain-=.24*sat(np.sin((x+y)*.8)*np.cos((x-y)*.8)*2)
        elif name in ('metal','mold','pad','boot','sole'):
            grain+=.014*n(25,2)
            # paint chips, fine creases and scuffing
            damage=sat((n(31,13)+.6*n(3)+.55*n(1)-1.9)*.95)
            grain+=damage*(.19 if name!='metal' else .04)
            if name=='boot': grain+=.07*n(3,1)
            im=rgb(c(base)*(1+grain[...,None]))
            d=ImageDraw.Draw(im)
            for i in range(120):
                xx,yy=self.r.uniform(0,w),self.r.uniform(0,h)
                dx,dy=self.r.normal(0,9),self.r.normal(0,2)
                lines(d,[(xx,yy),(xx+dx,yy+dy)],c(base)*(1.12+self.r.normal(0,.09)),1)
            return im
        elif name in ('band','molle','web','zipper'):
            grain+=.055*np.sin(x*1.65)+.042*np.sin(x*.77+y*2.68)+.057*n(1,16)
            grain+=.08*np.cos((y/h-.5)*np.pi*1.7)
            im=rgb(c(base)*(1+grain[...,None]))
            d=ImageDraw.Draw(im)
            for yy in (11,18,h-20,h-13):
                lines(d,[(0,yy),(w,yy)],c(base)*.68,2)
                for xx in range(0,w,10):
                    lines(d,[(xx,yy+1),(xx+7,yy+1)],c(base)*(1+self.r.uniform(.15,.55)),2)
            if name=='molle':
                for xx in range(13,w,166):
                    for k in (-5,0,5):
                        lines(d,[(xx+k,5),(xx+k,h-6)],c(base)*.63,3)
                        for yy in range(6,h-6,9):
                            lines(d,[(xx+k,yy),(xx+k,yy+5)],c(base)*1.3,2)
            if name=='zipper':
                lines(d,[(0,h*.5),(w,h*.5)],'2e2e28',48)
                for xx in range(-10,w,26):
                    for k in (0,1):
                        s=1 if k else -1
                        dx=xx+13*k
                        lines(d,[(dx,h*.5+s*23),(dx,h*.5-s*1)],'777163',10)
                        lines(d,[(dx-4,h*.5+s*22),(dx-4,h*.5-s*1)],'aca38f',2)
            return im
        elif name=='velcro':
            grain+=.11*n(1)+.091*n(1,4)
        elif name=='gear':
            grain+=.037*np.cos(x*1.9+y*2.15)+.04*n(1,3)
        return rgb(c(base)*(1+grain[...,None]))

    def goggles(self):
        y,x=grid(256,768)
        u=x/768;v=y/256
        # Coated ballistic lens with a breakup in the reflected skyline.
        hue=c(self.p['lens'])
        h=.44-.15*(u-.5)**2+.036*np.sin(u*6)
        top=mix(hue*.47,hue*1.69,sat((v/h)**2))
        bottom=mix(hue*.29,hue*.61,sat((v-h)*2))
        horizon=np.maximum(0,self.tex(3,768,20,1)[1]*.03+self.tex(3,768,4,1)[1]*.017)
        q=sat((v-(h-horizon)) * 116)
        img=top+(bottom-top)*q[...,None]
        gleam=sat(.55+self.tex(256,768,73,11)*.4)*sat((h-v)*6)*sat((v-.05)*6)
        img+=gleam[...,None]*np.array([41,39,34])
        img+=np.exp(-((v-h)/.04)**2)[...,None]*hue*.12
        img+=np.exp(-((u-.2)**2+(v-.26)**2*.21)/.0005)[...,None]*np.array([72,67,61])
        img*=1+.19*(np.cos(u*6.283)+.4)[...,None]
        # Twin pale glints across the curved lens at the sky break.
        v0=v-h+.052
        light=np.exp(-(v0/.021)**2)
        img+=light[...,None]*np.array([52.,56.,63.])
        for x0,a in [(.181,.044),(.832,.029)]:
            flare=np.exp(-((u-x0)/a)**2-((v0+.073)/.031)**2)
            img+=flare[...,None]*np.array([114.,119.,124.])
        return rgb(img)

    def patches(self,n,h,w):
        p=self.p
        ink=c(p['stencil'])
        base=c(p['patch'])
        accent=c(p['dash'])
        im=Image.new('RGB',(w,h),col(base));d=ImageDraw.Draw(im)
        if n=='white': return Image.new('RGB',(w,h),(255,255,255))
        if n=='radio':
            d.rounded_rectangle((12,10,w-12,h-11),9,fill='#252724',outline='#3a3b37',width=4)
            d.rounded_rectangle((28,32,w-28,98),5,fill='#848664')
            label(d,(41,66),'116.04',base,56,anchor='lm')
            label(d,(189,66),'V2',base,31)
            for k in range(6):
                d.rounded_rectangle((29,126+k*17,w-31,136+k*17),3,fill='#0e100f')
                d.line((32,136+k*17,w-36,136+k*17),fill='#454844',width=1)
            return im
        if n=='buckle':
            d.rounded_rectangle((10,7,w-10,h-7),19,fill='#373737',outline='#74726b',width=4)
            for k in range(2):
                d.rounded_rectangle((24+147*k,23,85+147*k,h-23),9,fill='#232423',outline='#4c4a46',width=3)
            lines(d,[(112,36),(133,57),(112,78)],'a29983',7)
            return im
        d.rounded_rectangle((9,9,w-9,h-9),radius=11,outline=col(ink*.55),width=4)
        d.rounded_rectangle((16,16,w-16,h-16),radius=7,outline=col(ink*.46),width=2)
        if n=='unit':
            d.polygon([(34,45),(222,45),(202,181),(128,220),(54,181)],fill=col(ink*.82))
            d.polygon([(50,58),(207,58),(188,172),(128,201),(68,172)],fill=col(base))
            # stylized breaker and wings
            lines(d,[(70,104),(130,145),(185,83)],ink,13)
            lines(d,[(79,137),(130,171),(170,124)],accent,9)
            lines(d,[(75,77),(128,110),(164,78)],ink,4)
        if n=='flag':
            for j in (0,1,2):
                y=32+j*66
                d.rectangle((36,y,348,y+48),fill=col([ink*.82,accent*.79,ink*.82][j]))
            d.rectangle((128,29,239,222),fill=col(base))
            lines(d,[(138,90),(184,64),(230,90)],ink,9)
            lines(d,[(138,127),(184,101),(230,127)],ink,9)
            lines(d,[(138,164),(184,138),(230,164)],ink,9)
            lines(d,[(143,186),(224,186)],accent,6)
        if n=='medic':
            lines(d,[(47,128),(209,128)],ink,45)
            lines(d,[(128,47),(128,209)],ink,45)
            label(d,(182,59),'A+',accent,30,True)
        if n=='name':
            label(d,(36,69),p['name'],ink,76,True,'lm')
            lines(d,[(432,38),(470,64),(432,90)],accent,10)
        if n=='id':
            label(d,(128,69),'K / '+p['num'],ink,78)
        if n=='serial':
            label(d,(28,40),'FPA  92-17B / '+p['num'],ink,29,True,'lm')
            label(d,(29,93),'BALLISTIC  •  JUNE',ink*.9,21,True,'lm')
            for j in range(26):
                x=266+3*j
                lines(d,[(x,75),(x,101)],ink,self.r.integers(1,3).item())
        if n=='pull':
            lines(d,[(36,84),(64,44),(92,84)],accent,13)
            label(d,(107,68),'PULL',ink,55,anchor='lm')
        if n=='caution':
            d.polygon([(33,95),(65,36),(97,95)],fill=col(accent))
            label(d,(65,74),'!',base,40,True)
            label(d,(110,69),'RELEASE',ink,68,anchor='lm')
        # Edge thread.
        for x in range(22,w-22,10):
            for y in [12,h-12]:
                lines(d,[(x,y),(x+6,y)],ink*.76,2)
        for y in range(22,h-22,10):
            for x in [12,w-12]:
                lines(d,[(x,y),(x,y+6)],ink*.76,2)
        img=np.asarray(im).astype(np.float32)
        yy,xx=grid(h,w)
        gr=.065*self.tex(h,w,1)+.067*np.sin(xx*2+yy*.3)+.044*self.tex(h,w,6)
        return rgb(img*(1+gr[...,None]))

    def write(self,stage=False):
        face=complexion(self.j)
        face['iris']=iris(self.j)
        for n,(x,y,w,h) in TILES.items():
            if n in face: im=face[n]
            elif n=='camo': im=self.camo()
            elif n=='optic': im=self.goggles()
            elif n in ('gear','jersey','mold','boot','metal','mesh','molle','band','velcro','pad','sole','web','zipper'):
                im=self.generic(n,h,w)
            else: im=self.patches(n,h,w)
            self.image.paste(im,(x,y))
        dest=Path(__file__).resolve().parent/'tmp' if stage else OUT
        dest.mkdir(exist_ok=True)
        path=dest/('Man%s.png'%(self.j if self.j else ''))
        temp=path.with_suffix('.next.png')
        self.image.save(temp,compress_level=3)
        temp.replace(path)
        print(path.name)
if __name__=='__main__':
    import sys
    args=[x for x in sys.argv[1:] if x.isnumeric()]
    for j in (map(int,args) if args else range(len(COLORS))):
        Paint(j).write('--study' in sys.argv)
