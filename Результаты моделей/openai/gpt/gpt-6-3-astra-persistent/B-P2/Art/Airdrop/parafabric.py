"""One 2K sheet for the delivery bundle. Synthetic ripstop, tarpaulin,
webbing, inventory forms and markings drawn specifically for these assets."""
from pathlib import Path
import sys
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART.parent/'Props'))
from atlas import *
import atlas

LAYOUT={
    'ripstop': (0,0,768,1024), 'tarp': (768,0,768,1024),
    'stripe': (1536,0,512,512), 'freight': (1536,512,512,512),
    'planks':(0,1024,1024,512), 'metal':(0,1536,512,512),
    'web':(512,1536,512,128), 'tie':(512,1664,512,128),
    'placard':(512,1792,512,128), 'reflect':(512,1920,512,128),
    'manifest':(1024,1024,512,512), 'orange':(1536,1024,512,512),
    'hatch':(1024,1536,512,256), 'stencil':(1536,1536,512,256),
    'ticket':(1024,1792,512,256), 'seal':(1536,1792,512,256),
}
def activate():
    atlas.TILES.clear();atlas.TILES.update(LAYOUT)
    atlas.RES=2048
    if 'fabric' in sys.modules:atlas.install()

Ivory='e1e3d5'
Parchment='d3c9b0'
Ink='292e2d'
Pale='bdc6b8'
Blue='2c6076'
Dark='253e47'
Amber='d19e4f'
Sage='5a6956'
Yellow='cfc073'
Slate='596768'
Teal='47686a'
Scarlet='ab5940'
Chalk='e9e9dc'
Rust='b04d2c'
Citrus='d47a39'

def barcode(d,x,y,w,h,seed=1):
    r=np.random.default_rng(seed)
    xx=x
    while xx<x+w-4:
        bw=int(r.integers(1,5))
        box(d,(xx,y,xx+bw,y+h),Ink)
        xx+=bw+r.integers(2,7)
def micro(d,x,y,w,cols,seed=1,dy=11,tint=Ink):
    r=np.random.default_rng(seed)
    for j in range(cols):
        xx=x
        last=x+w*r.uniform(.57,1.0)
        while xx<last-15:
            bw=r.uniform(8,min(61,last-xx))
            box(d,(xx,y+j*dy,xx+bw,y+j*dy+max(1,dy*.28)),tint)
            xx+=bw+r.uniform(4,11)
def badge(d,p,span,c):
    x,y=p
    def mark(pts):
        poly(d,[(x+dx*span*.01,y+dy*span*.01) for dx,dy in pts],c)
    for s in (-1,1):
        for j in range(3):
            a=5+1*j;b=48-8*j;y0=-8+7.7*j
            mark([(s*a,y0),(s*b,y0-7),(s*(b-6.1),y0-.23),(s*a,y0+5.49)])
    mark([(-4,-17),(4,-17),(4,7),(14,7),(0,21),(-14,7),(-4,7)])

class Print(Tile):
    def sew(self,im,edge=16,step=12):
        dist=self.edge
        along=np.where(np.abs(self.u-.5)*self.w>np.abs(self.v-.5)*self.h,self.y,self.x)
        thread=(along%step>step*.27)*np.exp(-((dist-edge)/1.07)**2)
        shadow=.25*np.exp(-((dist-edge)/2.46)**2)-.14*np.exp(-((dist-edge-3.1)/1.67)**2)
        return rgb(array(im)*(1-shadow+thread*.37)[...,None])
    def cloth(self):
        k=self.key
        n=self.n;u=self.u;v=self.v;x=self.x;y=self.y
        light=k=='ripstop'
        fabric=self.fbm(138)*(.044 if light else .086)+.039*n(1)+.022*n(1,18)
        t=y*2.7+.17*np.sin(.76*x)
        fabric+=.021*np.sin(t)+.019*np.cos(2.4*x+.39*np.sin(y*2.7))
        fabric+=.014*np.cos(t*.32+x*.12)
        scale=19 if light else 27
        for line0 in (x,y):
            fabric+=.073*(line0%scale<1)-.047*(line0%scale==1)
        for k0 in range(67 if light else 39):
            ax=self.r.uniform(0,tau)
            x0=self.r.uniform(-.13,1.13)
            y0=self.r.uniform(-.14,1.14)
            length=self.r.uniform(.053,.21)
            width=self.r.uniform(.0018,.007)
            if k0%3:
                x0=0 if k0%2 else 1
                ax=self.r.uniform(-.61,.61)
            a=(u-x0)*cos(ax)+(v-y0)*sin(ax)
            b=(v-y0)*cos(ax)-(u-x0)*sin(ax)
            crease=np.exp(-(a/length)**2)*(np.exp(-(b/width)**2)-.76*np.exp(-((b-width*1.3)/width)**2))
            fabric+=(.11 if light else .21)*crease
        base=dict(tarp='777b61',ripstop='e7e5d6',orange='d87835')[k]
        p=color(base)*(1+fabric[...,None])
        if light:
            edge=np.sin(pi*u)**2
            edge=np.maximum(edge,0)
            p*=1-(.088*(1-edge)**5)[...,None]
            p=mix(p,'887f61',sat(.55*self.fbm(44)-.63)*.21)
        else:
            p=mix(p,'5a4737',sat(.52*self.fbm(64)+.21*n(1)+.47*self.stain()+.94*v**5-.55)*.48)
            p*=1+(.043*n(7,84))[...,None]
            if k=='orange':
                p=mix(p,color('e5d7b6')*(1+fabric[...,None]),(((u>.12)&(u<.22))|((u>.78)&(u<.88)))*.91)
                p=mix(p,'5a493a',self.chip(.67)*.54)
        im=rgb(p)
        for t in (13,24):im=self.sew(im,t)
        return im
    def woven(self):
        k=self.key
        u,v=self.u,self.v;x=self.x;y=self.y
        s='c6b89a' if k=='web' else 'b0a579'
        fiber=.056*np.cos(x*1.38+np.cos(y*.55))+.027*np.sin(y*2.33+.31*np.sin(x*.71))
        herring=.051*np.cos(x*.26+np.abs((y%37)-18.5)*.24)
        wave=.072*self.fbm(32)+.036*self.n(1)+.037*self.n(1,12)
        p=color(s)*(1+(fiber+herring+wave-.23*(2*v-1)**6)[...,None])
        if k=='tie':
            stripe=np.abs(v-.5)
            p=mix(p,color('333936')*(1+fiber[...,None]),((stripe>.278)&(stripe<.34))*.88)
            p=mix(p,color('934321')*(1+wave[...,None]),(stripe<.034)*.87)
        return self.sew(self.sew(rgb(p),12,9),21,9)
    def icon(self):
        k,w,h=self.key,self.w,self.h
        base=dict(stripe='38453d',freight='b99566',placard='c9c094',reflect='d08136',
            manifest='d9d4b8',hatch='464e3e',stencil='62674f',ticket='efdfb6',seal='c0994a')[k]
        im=Image.new('RGB',(w,h),col(base));d=ImageDraw.Draw(im)
        if k=='stripe':
            box(d,(0,0,512,122),Citrus)
            badge(d,(254,61),198,Ink)
            text(d,(259,252),'A   03',Ivory,174,'d')
            line(d,[(42,336),(474,336)],Parchment,6)
            text(d,(257,385),'AIR  DELIVERY',Parchment,61,'d')
            text(d,(257,448),'PRIORITY  /  LUKA  05',Pale,24,'n')
            for x in [31,480]:
                for y in [31,480]:screw(d,x,y,8)
        elif k=='freight':
            box(d,(38,40,245,232),Ink)
            box(d,(45,47,238,225),base)
            for x in (100,182):
                poly(d,[(x,66),(x-34,113),(x-13,113),(x-13,187),(x+13,187),(x+13,113),(x+34,113)],Ink)
            line(d,[(63,202),(219,202)],Ink,8)
            box(d,(267,40,474,232),Ink)
            box(d,(274,47,467,225),base)
            poly(d,[(370+68*cos(a),143-57*sin(a)) for a in np.linspace(0,pi,21)],Ink)
            line(d,[(370,123),(370,179),(361,195),(348,193),(343,181)],Ink,8)
            for x in [310,349,390,426]:line(d,[(x,68),(x-4,83)],Ink,6)
            text(d,(256,305),'SUPPLY  03',Ink,83)
            text(d,(256,384),'D E L I V E R Y',Ink,31,'m')
            line(d,[(42,422),(470,422)],Ink,4)
            barcode(d,43,441,193,35,3)
            text(d,(457,459),'M-T 2084',Ink,24,'m','rm')
            im=rgb(array(im)*(1+(.044*self.n(1)+.031*np.sin(self.x*1.67)+.035*self.fbm(57))[...,None]))
        elif k=='placard':
            text(d,(31,63),'A I R   -   0 3',Ink,49,'d','lm')
            line(d,[(286,16),(286,111)],Ink,5)
            barcode(d,311,29,169,74)
        elif k=='reflect':
            mark=((self.u*4-self.v*.61)%1<.48)
            p=mix('e2d7b9','c57938',mark*.99)
            p*=1+(.053*np.sin(self.x*2.1)*np.cos(self.y*1.67)+.041*self.n(1))[...,None]
            im=rgb(p)
        elif k=='manifest':
            box(d,(24,27,487,105),Ink)
            badge(d,(84,66),103,Amber)
            text(d,(146,61),'LOAD   MANIFEST',Chalk,38,'d','lm')
            text(d,(145,88),'LUKA    /    SERVICE  03',Pale,14,'m','lm')
            for j,label in enumerate(['FIELD UNIT  05','PACKED','SUPPLY','TRANSFER','GROUND']):
                y=121+48*j
                text(d,(35,y+19),label,Dark,21,'d','lm')
                line(d,[(28,y+38),(477,y+38)],Slate,2)
                micro(d,211,y+5,220,3,j+11,9)
                box(d,(447,y+6,468,y+25),Dark)
                if j!=3:line(d,[(451,y+14),(455,y+19),(466,y+10)],Pale,3)
            barcode(d,34,385,251,68,31)
            text(d,(148,469),'A 0 - 3 - 1 4 1 C',Ink,17,'m')
            ring(d,392,422,56,Rust,4)
            ring(d,392,422,46,Rust,2)
            text(d,(391,421),'03',Rust,61)
        elif k=='hatch':
            badge(d,(133,84),181,Pale)
            text(d,(345,83),'03',Ivory,103)
            line(d,[(52,144),(461,144)],Parchment,5)
            text(d,(52,185),'AIR  /  05',Pale,42,'d','lm')
            micro(d,259,171,193,5,7,10,Pale)
        elif k=='stencil':
            text(d,(247,106),'AIRDROP',Ivory,111,'d')
            box(d,(51,166,467,179),Parchment)
            text(d,(255,208),'0 3    /    P R I O R I T Y',Pale,21,'m')
        elif k=='ticket':
            text(d,(41,51),'SERVICE RECORD',Ink,37,'d','lm')
            line(d,[(35,81),(477,81)],Dark,4)
            micro(d,42,99,274,6,131,12)
            barcode(d,36,185,246,39,51)
            text(d,(395,134),'A-3',Dark,84)
            text(d,(390,209),'K  1  4',Ink,19,'m')
        elif k=='seal':
            box(d,(24,24,164,232),Ink)
            badge(d,(94,94),121,Ivory)
            text(d,(91,179),'05',Amber,72)
            text(d,(195,66),'S E A L E D',Ink,33,'n','lm')
            text(d,(196,115),'A 03-114',Dark,29,'m','lm')
            barcode(d,193,158,270,53,31)
        hard=k in ('stripe','hatch','stencil','freight')
        im=self.grime(im,.89 if hard else .58,.84 if hard else .22)
        return self.sew(im) if k in ('stencil','stripe') else im
    def build(self):
        k=self.key
        if k=='metal':return self.painted()
        if k=='planks':
            src=load('Planks',512,1024).transpose(1,0,2)
            return rgb((.81*src+.19*color('bea06a'))*(1+.064*self.fbm(31))[...,None])
        if k in ('ripstop','orange','tarp'):return self.cloth()
        if k in ('web','tie'):return self.woven()
        return self.icon()
def generate():
    activate()
    page=Image.new('RGB',(2048,2048),'#74634e')
    for key,(x,y,w,h) in LAYOUT.items():
        tile=Print(key).build()
        assert tile.size==(w,h)
        page.paste(tile,(x,y))
        print(key,flush=True)
    file=ART/'Relief.stage.png'
    page.save(file,compress_level=4)
    os.replace(file,OUT/'Relief.png')
    page.resize((1228,1228),Image.Resampling.LANCZOS).save(ART/'materials.jpg',quality=96)
if __name__=='__main__':generate()
