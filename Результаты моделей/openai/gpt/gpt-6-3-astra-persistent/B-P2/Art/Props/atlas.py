"""One shared material atlas for all of the original environmental kit.
Uses the project's prepared Poly Haven surfaces plus drawn markings, fabric,
paint, grime, corrosion and wear. No separate decal materials at runtime.
"""
from pathlib import Path
from math import *
import numpy as np
from PIL import Image,ImageFont,ImageDraw,ImageFilter
from scipy import ndimage as nd
import os

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=ROOT/'Content'/'Models'
READY=ROOT/'Art'/'Surfaces'/'Ready'
RES=4096
TILES={
    'cargo':(0,0,2048,1024),'metal':(2048,0,1024,1024),'planks':(3072,0,1024,1024),
    'cage':(0,1024,1024,1024),'cloth':(1024,1024,1024,1024),
    'concrete':(2048,1024,1024,1024),'net':(3072,1024,1024,1024),
    'jerseyFace':(0,2048,2048,512),'drum':(0,2560,1024,512),'burlap':(1024,2560,1024,512),
    'windscreen':(2048,2048,1024,512),'wheel':(2048,2560,512,512),'grate':(2560,2560,512,512),
    'soil':(3072,2048,512,512),'box':(3584,2048,512,512),
    'burn':(3072,2560,512,512),'fan':(3584,2560,512,512),
    'gate':(0,3072,768,1024),'kiosk':(768,3072,512,1024),
    'brand':(1280,3072,768,256),'serial':(1280,3328,768,256),
    'hazard':(1280,3584,384,512),'diesel':(1664,3584,384,512),
    'controls':(2048,3072,512,512),'crate':(2560,3072,512,512),
    'stripe':(3072,3072,1024,256),'awning':(3072,3328,1024,256),
    'grille':(2048,3584,512,256),'headlight':(2560,3584,512,256),
    'taillight':(3072,3584,512,256),'license':(3584,3584,512,256),
    'warning':(2048,3840,512,256),'chevron':(2560,3840,512,256),'recycle':(3072,3840,256,256),
    'freight':(3328,3840,256,256),'tag':(3584,3840,256,256),'reflect':(3840,3840,128,256),
    'white':(3968,3840,128,128),'grip':(3968,3968,128,128),
}
def array(im):return np.asarray(im.convert('RGB'),np.float32)
def color(value):
    if isinstance(value,str):return np.array(tuple(bytes.fromhex(value.strip('#'))),np.float32)
    return np.asarray(value,np.float32)
def col(value):return tuple(np.clip(color(value),0,255).astype(np.uint8))
def rgb(arr):return Image.fromarray(np.clip(arr,0,255).astype(np.uint8))
def sat(x):return np.clip(x,0,1)
def norm(x):return (x-np.mean(x))/max(1e-4,float(np.std(x)))
def mix(a,b,x):return color(a)+(color(b)-color(a))*np.expand_dims(x,-1)
def angle(a):return cos(a),sin(a)
def load(name,w,h):
    im=Image.open(READY/(name+'.png')).convert('RGB')
    return array(im.resize((w,h),Image.Resampling.LANCZOS))
def clothfont(h,style='d'):
    f=dict(d='DIN Condensed Bold',b='Arial Black',n='Arial Narrow Bold',i='Arial Bold Italic',a='Arial Bold',m='Andale Mono')[style]
    return ImageFont.truetype('/System/Library/Fonts/Supplemental/'+f+'.ttf',int(h))
def text(d,xy,string,c,h,s='d',anchor='mm',stroke=0):
    d.text(xy,string,font=clothfont(h,s),fill=col(c),anchor=anchor,stroke_width=stroke,stroke_fill=col(c))
def line(d,pts,c,w):d.line(pts,fill=col(c),width=int(w),joint='curve')
def poly(d,pts,c):d.polygon(pts,fill=col(c))
def box(d,p,c):d.rectangle(p,fill=col(c))
def cir(d,x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),fill=col(c))
def ring(d,x,y,r,c,b=3):d.ellipse((x-r,y-r,x+r,y+r),outline=col(c),width=b)
def rect(d,p,r,c):d.rounded_rectangle(p,r,fill=col(c))
def screw(d,x,y,r=8):
    cir(d,x+1,y+2,r+1,'242825')
    cir(d,x,y,r,'8a857a')
    ring(d,x,y,r,'c4c0af',2)
    line(d,[(x-r*.6,y-r*.25),(x+r*.6,y+r*.25)],'3a3835',2)

class Tile:
    def __init__(self,key):
        x,y,w,h=TILES[key]
        self.key=key;self.w=w;self.h=h
        self.r=np.random.default_rng(3112+13*x+y)
        self.y,self.x=np.mgrid[0:h,0:w].astype(np.float32)
        self.u=self.x/(w-1);self.v=self.y/(h-1)
        self.edge=np.minimum(np.minimum(self.u,1-self.u)*w,np.minimum(self.v,1-self.v)*h)
    def n(self,sx=1,sy=None):
        if sy is None:sy=sx
        if sx==sy==1:return self.r.standard_normal((self.h,self.w),np.float32)
        h=max(3,round(self.h/sy));w=max(3,round(self.w/sx))
        field=self.r.standard_normal((h,w),np.float32)
        return norm(nd.zoom(field,(self.h/h,self.w/w),order=2,mode='grid-wrap',grid_mode=True))
    def fbm(self,s):return .5*self.n(s)+.35*self.n(s*.36)+.24*self.n(max(1,s*.12))+.17*self.n(max(1,s*.035))
    def stain(self,name='Stains'):return norm(np.mean(load(name,self.w,self.h),axis=-1))
    def chip(self,edge=1):
        field=self.fbm(33)+.45*self.n(2)+.55*self.n(1)+.21*self.n(6,69)
        bias=np.exp(-self.edge/18)*edge*1.41
        return sat((field+bias-2.24)*2.1)
    def scuff(self,im,num=89,light='b5b3a5',dark='393934'):
        d=ImageDraw.Draw(im);w,h=im.size
        for j in range(num):
            x=self.r.uniform(0,w);y=self.r.uniform(0,h);a=self.r.uniform(0,tau)
            length=self.r.gamma(1.43,8)
            dx=cos(a)*length;dy=sin(a)*length
            pts=[(x,y),(x+dx*.6+self.r.normal(0,.84),y+dy*.6),(x+dx,y+dy)]
            line(d,pts,light if j%3 else dark,1)
        return im
    def grime(self,im,amount=1,chips=.9):
        x=self.x;y=self.y
        panel=array(im)
        freq=self.fbm(78)*.075+self.n(1)*.067+self.n(5,84)*.031
        dust=sat(self.stain()*.69+.34*self.n(8)+.24*self.n(1))
        panel*=1+(amount*(freq-.15*dust))[...,None]
        panel=mix(panel,'715340',self.chip()*chips)
        panel=mix(panel,'494333',sat(.5*self.n(6,85)+.32*self.n(1)-1.12)*.48)
        return self.scuff(rgb(panel),round(self.w*self.h/7700))
    def painted(self):
        cargo=self.key=='cargo';w,h=self.w,self.h
        n=self.n;x,y,u,v=self.x,self.y,self.u,self.v
        # Paint flakes, darkened creases and long rain runs highlight the edges.
        wear=.72*self.fbm(133)+.34*self.fbm(27)+.14*n(2,54)+.13*n(2)+.12*n(1)
        corrosion=.39*self.stain()+.41*n(33,81)+.23*n(6,26)+.26*n(2)+.21*n(1)
        corrosion+=.84*np.exp(-self.edge/29)
        if cargo:
            seam=abs(np.sin(u*pi*19))**45
            corrosion+=.43*seam
            corrosion+=(.65+.25*n(94))*v**6
            wear-=.35*seam
        run=sat(n(7,118)*.91+n(2,54)*.27-.82)
        run*=sat(.84+.25*n(135,22))*np.maximum(1-v,v**2)
        cloud=209+19*wear+9*n(1)-14*run-13*sat(corrosion)
        paint=color('fffdf6')*(cloud/255)[...,None]
        # Neutral middle tint multiplies vertex paint. Warm chips introduce
        # reddish oxidation under desaturated industrial blues and greens.
        undercoat=mix('755344','b98557',sat(.5+.29*n(14)+.13*n(1)))
        undercoat*=1+.21*self.fbm(22)[...,None]
        if cargo:
            mask=sat((corrosion-1.42)*2.87)
            paint=mix(paint,undercoat,mask*.94)
            paint*=1-(.24*sat((corrosion-1)*1.13))[...,None]
            paint*=1-(.24*v**9)[...,None]
        else:
            paint=mix(paint,undercoat,sat((corrosion-1.4)*1.6)*.52)
        return self.scuff(rgb(paint),540 if cargo else 311,'f8ece0','787167')
    def planks(self):
        # Align the grain along U. Cross-grain UVs sample a subrange of this
        # sheet, avoiding repeated widths on adjacent boards.
        raw=load('Planks',1024,1024).transpose(1,0,2)
        grain=self.fbm(23)+.37*self.n(74,1)
        base=raw*.83+color('c6ab7f')*.17
        base*=1+(.063*grain)[...,None]
        return rgb(base)
    def concrete(self):
        base=load('Cement',self.w,self.h)
        stain=self.stain('Stains')
        return rgb(base*(1+.082*stain[...,None]+.12*self.fbm(70)[...,None]+.059*self.n(1)[...,None]))
    def barrier(self):
        u,v=self.u,self.v
        base=load('Cement',self.w,self.h)*.92
        stripe=mix('383831','d4a638',((u*11+v*.94)%1>.48).astype(np.float32))
        band=(v>.12)&(v<.74)
        cracks=self.fbm(77)+.25*self.n(2)+.44*self.stain()+.16*self.n(1)
        mask=sat(1.16-cracks*.57)*band.astype(float)
        base=mix(base,stripe,mask)
        base*=1+(.125*self.stain('Stains')+.095*self.n(1)+.065*self.n(3,49)-.22*v**3)[...,None]
        im=rgb(base)
        d=ImageDraw.Draw(im)
        for a,b in [(171,61),(1533,313),(1724,94),(731,432)]:
            p=[(a,b)]
            for j in range(7):
                x,y=p[-1];p.append((x+self.r.normal(-3,12),y+self.r.uniform(6,17)))
            line(d,p,'545149',2)
        return self.scuff(im,230,'ccc0b4','64594f')
    def weave(self,name):
        x,y,u,v=self.x,self.y,self.u,self.v
        base={'burlap':'ada082','cloth':'d9d5c9','cage':'978c73'}[name]
        broad=self.fbm(72)*.084
        if name=='cage':
            broad-=.21*v**4+.06*sat(self.stain())
        if name=='burlap':
            broad-=.18*np.exp(-self.edge/45)
            broad-=.11*sat(self.stain())+.069*sat(self.n(8,42))
        phase=x*.93+.27*self.n(9,113)
        weave=np.sin(y*2.7+.17*np.sin(phase*1.6))*.048+np.sin(phase*2+y*.146)*.054
        rib=.025*self.n(3,84)+.043*self.n(1,6)
        c=color(base)*(1+(broad+weave+rib+.071*self.n(1))[...,None])
        return rgb(c)
    def cage(self):
        im=self.weave('cage');w,h=im.size
        mask=Image.new('L',(w,h));d=ImageDraw.Draw(mask)
        for i in np.linspace(13,w-13,12):d.line([(i+4,0),(i+4,h)],fill=221,width=5)
        for j in np.linspace(13,h-13,15):d.line([(0,j+6),(w,j+6)],fill=221,width=5)
        shadow=np.array(mask.filter(ImageFilter.GaussianBlur(radius=6)),np.float32)/255
        im=rgb(array(im)*(1-.66*shadow[...,None]))
        d=ImageDraw.Draw(im)
        for i in np.linspace(13,w-13,12):
            line(d,[(i,0),(i,h)],'464741',6)
            line(d,[(i-1,0),(i-1,h)],'9a9a8d',3)
            line(d,[(i-2,0),(i-2,h)],'dbd8cb',1)
        for j in np.linspace(13,h-13,15):
            line(d,[(0,j),(w,j)],'50504b',6)
            line(d,[(0,j-1),(w,j-1)],'adafa3',3)
            line(d,[(0,j-2),(w,j-2)],'dbd9cd',1)
            for i in np.linspace(13,w-13,12):
                cir(d,i,j,3.8,'696761')
                line(d,[(i-3,j+2),(i+3,j-2)],'bbbaae',2)
        return im
    def net(self):
        # Ragged layered woodland leaves printed onto an open-web shade.
        # Large holes are authored directly in the mesh.
        w,h=self.w,self.h
        n=self.n
        img=mix('54543d','707253',sat(n(135)+.55*n(34)+.5))
        for i,key in enumerate(['4b533d','8c805a','a49978','353b2a']):
            p=n(74,51)+.38*n(27)+.11*n(6)
            img=mix(img,key,sat((p-.43-i*.29)*7))
        im=rgb(img)
        d=ImageDraw.Draw(im)
        for y in range(-1,34):
            for x in range(-1,34):
                ox=32*x+sin(y)*4+self.r.normal(0,2)
                oy=32*y+cos(x)*4+self.r.normal(0,2)
                a=self.r.uniform(0,tau)
                pts=[]
                for px,py in [(-13,10),(-13,-7),(-7,-12),(6,-13),(13,-9),(13,9)]:
                    pts.append((ox+px*cos(a)-py*sin(a),oy+px*sin(a)+py*cos(a)))
                line(d,[(xx+2,yy+1) for xx,yy in pts],'201f17',4)
                line(d,pts,'43432b',2)
        return rgb(array(im)*(1+.082*self.n(1)[...,None]+.071*self.n(5,8)[...,None]))
    def drum(self):
        base=array(self.painted())
        shape=np.abs(self.v-.5)*2
        coat=sat((shape-.86)*7)*.51
        rust=sat((self.fbm(42)+.47*self.n(4,84)+.36*self.n(1)+.91*coat-1.32)*1.67)
        ret=mix(base,'8f6048',rust)
        return rgb(ret*(1-.33*coat[...,None]))
    def glass(self):
        u,v=self.u,self.v
        # Reflected sky on a dark tinted pane, kept subdued to leave room
        # for the engine's specular highlight and surroundings.
        top=mix('30383a','515e5f',sat(v*1.39))
        horizon=.72+.044*np.sin(u*4.8)-.026*self.n(42,267)-.007*self.n(6,106)
        pane=mix(top,'313535',sat((v-horizon)*9))
        pane+=color('aaa8a0')*(sat(self.n(112,17)+.2)*.046)[...,None]
        wipe1=np.sqrt(((u-.31)*1.5)**2+((v-1.13)*.88)**2)
        wipe2=np.sqrt(((u-.68)*1.5)**2+((v-1.13)*.88)**2)
        wiper=1-sat((np.minimum(wipe1,wipe2)-.82)*94)
        dust=sat(.47+.25*self.n(9)+.25*self.n(1))*(1-.72*wiper)
        pane=mix(pane,'b5a68e',dust*.17)
        return self.scuff(rgb(pane),61,'8a8d83','323f3e')
    def wheel(self):
        w,h=self.w,self.h
        im=Image.new('RGB',(w,h),'#242522');d=ImageDraw.Draw(im)
        for r,c in [(245,'383a36'),(223,'2c2d2b'),(174,'181a1b'),(158,'7f807b'),(149,'a6a7a4'),(141,'353634'),
                    (130,'131514'),(109,'5d5c58'),(101,'454541'),(82,'78776b'),(66,'252624')]:
            cir(d,256,256,r,c)
        for j in range(56):
            a=tau*j/56
            x,y=angle(a)
            cir(d,256+121*x,256+121*y,4,'181818')
            line(d,[(256+219*x,256+219*y),(256+244*cos(a+.016),256+244*sin(a+.016))],'151817',6)
        for j in range(10):
            a=tau*j/10
            pts=[(256+r*cos(a+o),256+r*sin(a+o)) for r,o in [(141,-.151),(142,.16),(121,.11),(36,.236),(31,-.224),(121,-.086)]]
            poly(d,pts,'8a8c88');line(d,pts[:4],'cbcbc4',4);line(d,pts[4:],'646662',4)
        cir(d,256,256,51,'949591')
        cir(d,256,256,28,'4b4d48')
        ring(d,256,256,21,'b3b4ad',3)
        for j in range(5):
            x,y=angle(tau*j/5)
            screw(d,256+x*38,256+y*38,9)
        for r in [169,180,185,217,225]:ring(d,256,256,r,'4d4e4b',2)
        return self.grime(im,.59,.13)
    def fan(self):
        im=Image.new('RGB',(512,512),'#3c3d38')
        d=ImageDraw.Draw(im)
        cir(d,256,256,245,'171916')
        for s in range(5):
            a=tau*s/5
            q=[(256+r*cos(a+t),256+r*sin(a+t)) for r,t in [(41,.22),(88,.19),(163,.33),(214,.47),
                 (222,.91),(210,1.08),(135,.91),(81,.56),(40,.81)]]
            poly(d,q,'636761')
            line(d,q[:4],'afb0aa',4)
        for r in range(54,246,14):ring(d,256,256,r,'a6a9a0',3)
        for j in range(16):
            x,y=angle(tau*j/16)
            line(d,[(256+51*x,256+51*y),(256+244*x,256+244*y)],'92948d',5)
        cir(d,256,256,54,'94988f')
        ring(d,256,256,41,'545650',3)
        cir(d,256,256,19,'737870')
        ring(d,256,256,235,'aeafa6',5)
        return self.grime(im,.61,.16)
    def carton(self):
        im=rgb(color('b09775')*(1+(.033*self.n(1,21)+.051*self.n(1)+.061*self.fbm(73))[...,None]))
        d=ImageDraw.Draw(im)
        box(d,(213,0,292,512),'bea588')
        line(d,[(253,0),(253,512)],'907454',4)
        for x in (22,488):line(d,[(x,0),(x,512)],'746450',2)
        for y in (16,488):line(d,[(0,y),(512,y)],'9a7f62',4)
        for x in (51,122):
            poly(d,[(x,111),(x,62),(x-12,63),(x+6,31),(x+24,63),(x+12,63),(x+12,111)],'453d33')
        line(d,[(34,122),(151,122)],'453d33',6)
        text(d,(35,429),'B / 137','4f4538',46,anchor='lm')
        text(d,(35,466),'STOW DRY','4f4538',22,'n',anchor='lm')
        rect(d,(308,337,461,461),4,'e0dfd4')
        text(d,(322,368),'NF 1217','36332b',34,anchor='lm')
        for j in range(41):
            x=321+3*j
            line(d,[(x,399),(x,447)],'33302a',self.r.integers(1,4))
        return self.grime(im,.72,.44)
    def build(self):
        k=self.key
        if k in ('cargo','metal'):return self.painted()
        if k=='planks':return self.planks()
        if k=='cage':return self.cage()
        if k in ('cloth','burlap'):return self.weave(k)
        if k=='concrete':return self.concrete()
        if k=='net':return self.net()
        if k=='jerseyFace':return self.barrier()
        if k=='drum':return self.drum()
        if k=='windscreen':return self.glass()
        if k=='wheel':return self.wheel()
        if k=='grate':
            lum=np.where(self.y%12<=3,183.,np.where(self.y%12<=6,79.,43.))
            lum=np.where(self.x%36<5,111.,lum)
            return rgb(color('fffdfb')*(lum/255)[...,None]*(1+.076*self.n(1)[...,None]))
        if k=='soil':return rgb(load('Earth',self.w,self.h))
        if k=='box':return self.carton()
        if k=='burn':
            q=self.fbm(74)+.35*self.stain()+.29*self.n(3)
            out=mix('2b2b29','79513c',sat((q-.28)*1.07))
            out=mix(out,'989182',sat((self.n(91,74)+.33*q-1.09)*1.1)*.52)
            out=mix(out,'b6b5aa',sat((self.n(8)+self.n(1)*.73-1.66)*1.16)*.36)
            return rgb(out*(1+.073*self.n(1)[...,None]))
        if k=='fan':return self.fan()
        if k=='white':return Image.new('RGB',(self.w,self.h),'#ffffff')
        if k=='grip':
            x,y=self.x,self.y
            tread=np.abs(np.sin((x+y)*pi/17)*np.sin((x-y)*pi/17))
            return rgb(mix('5b5c55','a4a39c',sat((tread-.16)*9)))
        return decals(self)

def decals(t):
    k=t.key;w,h=t.w,t.h
    black='272927';ink='313631';pale='e1ded1';red='a63628';gold='ddaa41';slate='374649';white='f0eee3'
    im=Image.new('RGB',(w,h),col(pale))
    d=ImageDraw.Draw(im)
    dirt=.85;chips=.61
    if k=='gate':
        box(d,(0,0,w,h),ink)
        rect(d,(12,12,755,1011),22,pale)
        d.rounded_rectangle((24,23,743,998),15,outline=col(black),width=10)
        cir(d,384,324,259,'ac3026')
        rect(d,(186,265,580,382),8,white)
        box(d,(30,616,738,823),red)
        text(d,(384,723),'NO ENTRY',white,112,'b')
        text(d,(384,871),'ZABRANJEN PRISTUP',ink,88)
        text(d,(384,955),'DEFENCE AREA     /     SECTOR   C',ink,37,'n')
        for x in [57,711]:
            for y in [58,966]:screw(d,x,y,12)
        # Sparse clustered impacts at the corner.
        for x,y,r in [(121,211,12),(154,197,8),(166,259,7),(601,836,9)]:
            cir(d,x,y,r*1.6,'736957')
            cir(d,x+1,y+1,r*1.14,'a49c88')
            cir(d,x,y,r,'242522')
            line(d,[(x-r,y+r*.3),(x,y+r),(x+r*.7,y+r*.6)],white,2)
        dirt=.54;chips=.71
    elif k=='kiosk':
        box(d,(0,0,w,h),'163a45')
        box(d,(13,10,496,1009),'295e61')
        rect(d,(22,20,488,1002),18,'236c75')
        for i in range(10):
            pts=[(x,126+i*23+26*sin(x*.016+i*.32)) for x in range(15,501,10)]
            line(d,pts,'42898a' if i%2 else '4b8c90',12)
        text(d,(250,95),'VALNA','f1f0dc',101,'i')
        text(d,(247,169),'IZVORSKA  VODA','dfe8df',38,'a')
        rect(d,(39,221,469,786),18,'b3b9b1')
        rect(d,(50,231,457,775),11,'1d2729')
        for y in [355,484,613,742]:
            box(d,(61,y,448,y+19),'596060')
            box(d,(61,y,448,y+4),'8a999b')
            for j in range(7):
                x=86+55*j
                rect(d,(x-17,y-80,x+17,y),6,'728c8e')
                rect(d,(x-9,y-94,x+9,y-73),5,'8babb0')
                rect(d,(x-9,y-97,x+9,y-89),2,'285764')
                box(d,(x-17,y-63,x+17,y-23),'457977')
                text(d,(x,y-45),'V','e8eeed',23,'i')
                line(d,[(x-12,y-76),(x-12,y-22)],'a6bec0',2)
        rect(d,(75,843,445,950),12,ink)
        rect(d,(84,852,436,936),5,'171b1c')
        text(d,(255,977),'HLADNO    /    CHILLED','abc2bf',31)
        dirt=.58;chips=.39
    elif k=='brand':
        box(d,(0,0,w,h),'e4dfcd')
        box(d,(10,10,w-10,h-10),'293e48')
        for j in range(3):
            y=44+35*j
            line(d,[(39,y+8),(108,y+51),(179,y)],'c7ab63' if j==2 else pale,18)
        text(d,(219,103),'PELAGO',white,97,'b','lm')
        text(d,(221,197),'A D R I A T I C     F R E I G H T',pale,41,'n','lm')
    elif k=='serial':
        box(d,(0,0,w,h),'353b38')
        d.rectangle((12,12,w-12,h-12),outline=col('a6a59a'),width=6)
        text(d,(35,61),'PGZU   543218  4',white,64,'m','lm')
        text(d,(33,128),'22G1    /    MAX  GROSS    30 480  KG',pale,41,'n','lm')
        text(d,(35,185),'TARE    2 160  KG     •     CU. CAP.   33,2  M³',pale,39,'n','lm')
    elif k=='hazard':
        box(d,(0,0,w,h),gold)
        d.rectangle((15,15,w-15,h-15),outline=col(ink),width=11)
        poly(d,[(192,45),(354,318),(30,318)],ink)
        poly(d,[(192,89),(316,297),(69,297)],gold)
        text(d,(192,226),'!',black,149,'b')
        text(d,(192,369),'WARNING',black,55,'b')
        text(d,(192,443),'KEEP   CLEAR',ink,60)
    elif k=='diesel':
        box(d,(0,0,w,h),'ece9dd')
        poly(d,[(191,24),(359,191),(191,358),(24,191)],red)
        poly(d,[(191,49),(334,191),(191,336),(48,191)],white)
        poly(d,[(191,59),(323,191),(191,324),(59,191)],red)
        poly(d,[(189,91),(226,163),(243,134),(268,202),(251,243),(218,263),(151,257),(114,219),(124,159),
                (148,181),(149,144),(167,115),(168,163),(189,151)],white)
        poly(d,[(194,175),(215,205),(222,231),(208,253),(174,251),(160,229)],red)
        text(d,(191,289),'3',white,37,'b')
        text(d,(196,403),'DIESEL',ink,78,'b')
        text(d,(193,466),'D2   /   200 L',ink,39,'n')
    elif k=='controls':
        box(d,(0,0,w,h),'454c49')
        rect(d,(17,17,w-17,h-17),11,'333937')
        text(d,(43,47),'POWER  UNIT    42 kVA',pale,38,'n',anchor='lm')
        for j in range(3):
            x=98+153*j
            cir(d,x,158,68,'191b1a')
            cir(d,x,158,59,'b6b9ab')
            for i in range(17):
                a=(215-i*16)*pi/180
                dx=cos(a);dy=-sin(a)
                line(d,[(x+dx*54,158+dy*54),(x+dx*44,158+dy*44)],red if i>13 else ink,3)
            line(d,[(x,158),(x-28+j*24,112)],red,4)
            cir(d,x,158,7,ink)
            text(d,(x,188),['V','A','HZ'][j],ink,22,'b')
        for i in range(4):
            x=62+i*71
            cir(d,x,277,25,'191f1e');cir(d,x,277,19,['467463','97632c','994239','48655e'][i])
            text(d,(x,317),['ON','LOAD','ERR','TEST'][i],pale,17,'n')
            rect(d,(x-27,348,x+27,456),5,'1c2120')
            rect(d,(x-18,354+i%2*37,x+18,401+i%2*37),6,'858d8a')
        cir(d,401,380,67,gold);cir(d,401,380,48,red);cir(d,400,374,41,'b84b3e')
        text(d,(397,273),'STOP',pale,29,'b')
        for x in (29,483):
            for y in (29,483):screw(d,x,y,7)
    elif k=='crate':
        box(d,(0,0,w,h),'9f8c66')
        d.rectangle((15,14,w-15,h-14),outline=col('494332'),width=7)
        text(d,(51,84),'SUPPLY',ink,83,'b','lm')
        text(d,(49,179),'43 / 0075',ink,59,'m','lm')
        line(d,[(51,236),(464,236)],ink,6)
        text(d,(51,286),'HANDLE   WITH   CARE',ink,48,'n','lm')
        for i in (0,1):
            x=80+74*i
            line(d,[(x,361),(x,450)],ink,13)
            poly(d,[(x-28,380),(x,341),(x+28,380)],ink)
        line(d,[(50,464),(192,464)],ink,10)
        text(d,(225,383),'92 kg',ink,54,'b','lm')
        text(d,(225,443),'DRY   STORE',ink,38,'n','lm')
    elif k in ('stripe','chevron'):
        tint='cc9832' if k=='stripe' else red
        other='2c302e' if k=='stripe' else pale
        mask=((t.u*5+t.v*.745)%1>.53).astype(float)
        im=rgb(mix(tint,other,mask))
        d=ImageDraw.Draw(im)
        for x in (29,991):
            for y in (29,225):screw(d,x,y,8)
    elif k=='awning':
        im=rgb(mix('b7976b','763d30',((t.u*8)%1>.5).astype(float))*(.91+.072*np.sin(t.u*32*pi)+.077*t.n(2,7))[...,None])
        d=ImageDraw.Draw(im)
        box(d,(284,56,740,206),'193f46')
        text(d,(511,121),'MAREA',white,93,'b')
        text(d,(512,184),'K A V A    •    C A F F È',pale,27,'n')
    elif k=='grille':
        box(d,(0,0,w,h),black)
        for y in range(9,256,17):
            line(d,[(0,y),(512,y)],'616866',6)
            line(d,[(0,y-3),(512,y-3)],'8f9796',2)
        for x in range(4,512,41):line(d,[(x,0),(x,256)],'303532',4)
        ring(d,256,127,81,'b1b2aa',9)
        poly(d,[(217,128),(254,75),(296,128),(255,179)],'a7ada9')
        poly(d,[(233,126),(254,99),(279,127),(255,155)],'333735')
    elif k=='headlight':
        box(d,(0,0,w,h),'686e6c')
        for x,r in [(124,99),(316,86)]:
            for j in range(r,7,-1):
                q=.79+.17*cos(j*.24)+.07*cos(j*1.61)
                cir(d,x,128,j,color('deded6')*q)
            ring(d,x,128,r-1,'454b4b',6)
            ring(d,x,128,r-13,'bdbfb9',4)
            cir(d,x,128,28,'7c8583')
            cir(d,x,128,18,'c9cabe')
            line(d,[(x-r*.61,119),(x+r*.63,119)],'e4ebe4',7)
        rect(d,(420,23,493,235),27,'db923f')
        for x in range(7,512,13):line(d,[(x,9),(x,247)],'a2a5a1',2)
        dirt=.46;chips=.23
    elif k=='taillight':
        box(d,(0,0,w,h),'81302a')
        rect(d,(18,18,494,234),25,'b03d2e')
        rect(d,(42,40,208,116),12,'db8442')
        rect(d,(227,40,456,116),12,'b8bdb8')
        for x in range(26,496,14):line(d,[(x,17),(x,241)],'77302a',3)
        for y in range(22,236,16):line(d,[(21,y),(490,y)],'c9634b',3)
        dirt=.42;chips=.24
    elif k=='license':
        box(d,(0,0,w,h),'dfdfc9')
        d.rounded_rectangle((9,10,w-9,h-10),radius=15,outline=col(ink),width=7)
        box(d,(16,16,75,h-15),'364e68')
        text(d,(44,163),'AV',pale,31,'n')
        text(d,(288,121),'PK  8274  J',black,93,'n')
        text(d,(286,207),'L U K A    /    2 9',ink,26,'n')
        dirt=.39
    elif k=='warning':
        box(d,(0,0,w,h),gold)
        box(d,(14,14,498,242),black)
        poly(d,[(86,42),(149,170),(24,170)],gold)
        text(d,(86,131),'!',ink,73,'b')
        text(d,(168,84),'DANGER',gold,68,'b','lm')
        text(d,(168,154),'HIGH  VOLTAGE',pale,44,'n','lm')
        text(d,(254,211),'KEEP CLEAR    /    AUTHORIZED CREW',pale,29,'n')
    elif k=='recycle':
        box(d,(0,0,w,h),'324e47')
        for j in range(3):
            a=tau*j/3
            pts=[(128+x*cos(a)-y*sin(a),125+x*sin(a)+y*cos(a)) for x,y in [(73,42),(48,-5),(32,5),(39,-51),(88,-32),(73,-22),(105,42)]]
            poly(d,pts,pale)
        text(d,(127,221),'OTPAD',white,31,'n')
    elif k in ('tag','freight'):
        box(d,(0,0,w,h),'d3ccba')
        d.rectangle((11,11,245,245),outline=col(black),width=5)
        text(d,(29,61),'KR-20',ink,58,'b','lm')
        text(d,(31,116),'0213-149',ink,39,'m','lm')
        for j in range(45):
            x=31+j*4.29
            line(d,[(x,151),(x,217)],ink,t.r.integers(1,5))
    elif k=='reflect':
        im=rgb(mix('dcdbce','9a3225',((t.v*3+.4)%1>.46).astype(float)))
    return t.grime(im,dirt,chips)

def install():
    # The mesh library accepts named UV islands. This generator and the
    # character generator run separately and have distinct atlas layouts.
    import fabric
    fabric.TILES.clear();fabric.TILES.update(TILES)
    fabric.RES=RES

def build():
    atlas=Image.new('RGB',(RES,RES),(134,130,117))
    for k,(x,y,w,h) in TILES.items():
        im=Tile(k).build()
        assert im.size==(w,h),k
        atlas.paste(im,(x,y))
        print(k,flush=True)
    file=HERE/'Kit.temp.png'
    atlas.save(file,compress_level=3)
    os.replace(file,OUT/'Kit.png')
    atlas.resize((1280,1280),Image.Resampling.LANCZOS).save(HERE/'texture.jpg',quality=94)
if __name__=='__main__':build()
