"""Generate the shared motor pool markings, panels, fabrics and weathering."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
from scipy.ndimage import gaussian_filter
import math,random,os
from pathlib import Path
from sheet import REGIONS,SIZE
HERE=Path(__file__).parent.resolve()
DEST=HERE.parent.parent/'Content'/'Models'
FONT=Path('/System/Library/Fonts/Supplemental')
FONTS=['DIN Condensed Bold.ttf','DIN Alternate Bold.ttf','Arial Narrow Bold.ttf','Arial Black.ttf','Courier New Bold.ttf']
class Page:
    def __init__(self):
        self.sheet=Image.new('RGB',(SIZE,SIZE),'white')
        self.image=None
    def new(self,key,bg=(235,235,235),seed=None):
        self.paste()
        self.key=key
        if seed is None:seed=sum(ord(c)*(i+1) for i,c in enumerate(key))
        random.seed(seed)
        self.rng=np.random.default_rng(seed)
        l,t,r,b=REGIONS[key]
        self.origin=(int(l),int(t));self.w=int(r)-int(l)+1;self.h=int(b)-int(t)+1
        self.image=Image.new('RGB',(self.w,self.h),bg)
        self.reset()
        return self
    def reset(self):
        self.d=ImageDraw.Draw(self.image)
    def paste(self):
        if self.image is None:return
        x,y=self.origin
        pad=3
        v=np.pad(np.asarray(self.image),((pad,pad),(pad,pad),(0,0)),mode='edge')
        self.sheet.paste(Image.fromarray(v),(x-pad,y-pad))
        self.image=None
    def export(self,name='Mot'):
        self.paste()
        (HERE/'.cache').mkdir(exist_ok=True)
        path=HERE/'.cache'/(name+'.png')
        self.sheet.save(path,compress_level=4)
        path.replace(DEST/(name+'.png'))
    def array(self):
        return np.asarray(self.image).astype(np.float32)
    def pixels(self,a):
        self.image=Image.fromarray(np.uint8(np.clip(a,0,255)))
        self.reset()
    def grid(self):
        y,x=np.mgrid[0:self.h,0:self.w]
        return x,y
    def noise(self,scale=1,sy=None):
        if sy is None:sy=scale
        q=self.rng.normal(size=(max(2,round(self.h/sy)),max(2,round(self.w/scale)))).astype('f')
        if q.shape!=(self.h,self.w):q=np.asarray(Image.fromarray(q).resize((self.w,self.h),Image.Resampling.BICUBIC))
        return q
    def mottle(self,level=1.,scratch=0.,edge=0.,grain=1.,soot=.0):
        v=self.array()
        x,y=self.grid();W,H=self.w,self.h
        fine=self.noise()+self.noise(2)*.7
        coarse=self.noise(6)*.6+self.noise(16)*.8+self.noise(41)*.9
        q=level*(grain*5*fine+6*coarse)
        if edge:
            d=np.minimum.reduce((x,W-1-x,y,H-1-y))
            q-=edge*(np.exp(-d/8)*45+np.exp(-d/23)*18)
        if scratch:
            marks=np.zeros_like(q)
            for i in range(round(W*H*scratch/740)):
                u=random.randrange(W);t=random.randrange(H)
                a=random.uniform(0,math.tau)
                n=random.randrange(2,29)
                idx=np.arange(n)
                xx=(u+np.cos(a)*idx).astype(int).clip(0,W-1)
                yy=(t+np.sin(a)*idx).astype(int).clip(0,H-1)
                marks[yy,xx]+=random.randrange(-56,75)*self.rng.uniform(.25,1.3,n)
            q+=marks
        if soot:
            q-=soot*np.maximum(0,-self.noise(7,55)-.45)*24
        v+=q[:,:,None]
        self.pixels(v)
    def txt(self,rect,text,color,font=0,stencil=False,align='center',tracking=0):
        x,y,w,h=rect
        face=ImageFont.truetype(str(FONT/FONTS[font]),min(400,max(h*3,84)))
        bb=face.getbbox(text)
        width=bb[2]-bb[0];height=bb[3]-bb[1]
        if tracking:
            width+=tracking*(len(text)-1)
        tmp=Image.new('L',(width,height))
        q=ImageDraw.Draw(tmp)
        if tracking:
            px=-bb[0]
            for ch in text:
                q.text((px,-bb[1]),ch,font=face,fill=255)
                px+=face.getlength(ch)+tracking
        else:q.text((-bb[0],-bb[1]),text,font=face,fill=255)
        if stencil:
            for k in range(1,2):
                yy=int(height*.56)
                q.rectangle((0,yy,width,yy+max(2,round(height*.06))),fill=0)
        tmp=tmp.resize((w,h),Image.Resampling.LANCZOS)
        val=Image.new('RGB',(w,h),color)
        self.image.paste(val,(x,y),tmp)
    def screw(self,x,y,r=5,bright=False):
        for dx,dy,rad,color in [(0,1,r+2,'#262b2c'),(-1,-1,r+1,'#e1ddc6'),(0,0,r,'#747976'),(-1,0,r-2,'#4e5353')]:
            if rad>=0:self.d.ellipse((x+dx-rad,y+dy-rad,x+dx+rad,y+dy+rad),fill=color)
        if bright:
            self.d.ellipse((x-r+1,y-r+1,x+r-1,y+r-1),fill='#babbb0')
        p=random.uniform(0,math.pi)
        a,b=round(r*.78*math.cos(p)),round(r*.78*math.sin(p))
        self.d.line((x-a,y-b,x+a,y+b),fill='#272b2c',width=2)
    def line(self,seq,c,w=1):
        self.d.line(seq,fill=c,width=w)
    def stripe(self,W,H,ground='#292c2a',color='#e8a82d',pitch=78,yoff=0):
        self.d.rectangle((0,yoff,W,H+yoff),fill=ground)
        for i in range(-H-pitch,W+pitch,pitch):
            self.d.polygon([(i,yoff),(i+pitch//2,yoff),(i+H+pitch//2,yoff+H),(i+H,yoff+H)],fill=color)
    def code(self,x,y,w,h,c):
        cur=x
        while cur<x+w:
            r=random.choice([1,1,1,2,2,3])
            self.d.rectangle((cur,y,cur+r-1,y+h),fill=c)
            cur+=r+random.choice([1,1,2])
    def seam(self,x1,y1,x2,y2):
        for a,b,col in [(1,1,'#f3efe0'),(0,0,'#555859')]:self.line((x1+a,y1+b,x2+a,y2+b),col,1)
    def rows(self,x,y,w,h,n,col):
        for j in range(n):
            py=y+int(h*j/n)
            xx=x
            while xx<x+w-5:
                ln=random.randrange(3,14)
                self.line((xx,py,min(xx+ln,x+w),py),col,max(1,h//(n*3)))
                xx+=ln+random.randrange(2,6)

def interior(p):
    p.new('floor',(218,219,218))
    d=p.d;w,h=p.w,p.h
    for i in range(7):
        x=16+i*69
        d.rounded_rectangle((x,14,x+63,h-14),radius=6,fill='#a6aaa9',outline='#e3e3de',width=2)
        d.rounded_rectangle((x,13,x+63,h-16),radius=6,outline='#606462',width=2)
        for y in range(22,h-18,9):
            c=random.randrange(156,183)
            d.line((x+7,y,x+56,y),fill=(c,c+1,c),width=1)
    for x in range(4,w,67):
        for y in (5,h-6):p.screw(x,y,3)
    for x in (8,w-9):
        for y in (64,161,256,348,442):p.screw(x,y,4,True)
    p.screw(253,253,5,True)
    x,y=p.grid()
    scuffs=(p.noise(6,29)+p.noise(2,13)*.38+p.noise(1)*.39)
    dirt=np.clip((-scuffs-1.6)*35,0,90)
    p.pixels(p.array()-dirt[:,:,None])
    p.mottle(1.3,1.7,.45,1.7,.32)
    p.new('quilt',(204,203,200))
    x,y=p.grid()
    wr=p.noise(7)*.7+p.noise(16)*2
    q=np.pi/62
    u=(x+y+wr)*q;v=(x-y-wr)*q
    a=np.abs(np.sin(u)*np.sin(v))
    edge=np.clip(np.minimum.reduce((x,y,p.w-1-x,p.h-1-y))/23,0,1)
    t=175+np.power(a,.22)*53-(1-edge)*49+12*np.cos(u)*np.sin(u*2)+6*np.sin(v*3)
    t+=p.noise(9,24)*4
    t-=39*(np.minimum(abs(np.sin(u)),abs(np.sin(v)))<.094)
    t-=50*(a<.01)
    p.pixels(np.repeat(t[:,:,None],3,axis=2))
    p.mottle(.63,.05,.4)
    p.new('rail','#c6c7c1')
    d=p.d;w,h=p.w,p.h
    for y in (4,8,h-8,h-4):p.seam(0,y,w,y)
    d.rectangle((0,20,w,35),fill='#252a2c')
    d.line((0,36,w,36),fill='#fdfcf3',width=2)
    for x in range(14,w,25):
        d.ellipse((x-10,15,x+10,40),fill='#252b2a')
        d.arc((x-11,15,x+11,41),start=4,end=160,fill='#f8f8f0',width=2)
    for x in (8,187,w-8):
        for y in (12,h-11):p.screw(x,y,3,True)
    p.mottle(.92,.9,.28,1,.28)
    p.new('roller','#656768')
    d=p.d;w,h=p.w,p.h
    for y in (2,7,h-8,h-3):p.seam(0,y,w,y)
    for x in range(9,w-16,40):
        d.rounded_rectangle((x,6,x+33,h-6),radius=5,fill='#222628',outline='#d5d4cb')
        for xx in range(26):
            g=round(120+99*math.cos((xx-14)*.106))
            d.line((x+4+xx,10,x+4+xx,h-11),fill=(g,g,g))
    p.mottle(1.1,.55,.42)
    p.new('electronics','#4b5355')
    d=p.d;w,h=p.w,p.h
    for i,z in enumerate([8,92,181]):
        d.rounded_rectangle((5,z,w-6,z+64),radius=6,fill=['#313b3d','#424948','#222b2e'][i],outline='#181d21',width=3)
        p.line((10,z+65,w-10,z+65),'#909483')
        p.txt((28,z+8,78,11),['BATTERY BUS','PWR SYSTEM','AUX SUPPLY'][i],'#e1e2d9',2)
        p.rows(29,z+30,70,23,5,'#c7cbb0')
        for j in range(10):
            xx=126+22*j
            col=random.choice(['#bebcaa','#305240','#b48d61','#9f402f'])
            d.ellipse((xx,z+12,xx+9,z+21),fill=col,outline='#111920',width=1)
            d.rounded_rectangle((xx,z+32,xx+13,z+56),radius=3,fill='#161d21',outline='#858d87',width=1)
            yy=random.choice([z+36,z+48])
            d.rectangle((xx+2,yy,xx+11,yy+5),fill='#dcd7bc')
        for x in (15,w-16):
            for y in (z+9,z+55):p.screw(x,y,4,True)
    p.mottle(.55,.21,.33)
    p.new('dials','#2a3336')
    d=p.d;w,h=p.w,p.h
    for i,x in enumerate((42,125,208)):
        d.ellipse((x-37,10,x+37,84),fill='#171b1f',outline='#0a0f10',width=4)
        d.ellipse((x-33,14,x+33,80),outline='#a0a795',width=1)
        for j in range(27):
            a=math.radians(130+j*10)
            r=20 if j%5==0 else 24
            p.line((x+r*math.cos(a),47+r*math.sin(a),x+29*math.cos(a),47+29*math.sin(a)),'#d9deca' if j<22 else '#cf472c',2)
        a=random.uniform(2.6,5.3)
        p.line((x-6*math.cos(a),47-6*math.sin(a),x+22*math.cos(a),47+22*math.sin(a)),'#faf1d2',3)
        d.ellipse((x-4,43,x+4,51),fill='#a3a99a')
        p.txt((x-28,96,56,10),['PRESS','TEMP','GEN'][i],'#efebd8',2)
    p.mottle(.38,.09,.16)
    p.new('web','#e4ddd4')
    d=p.d;w,h=p.w,p.h
    for y in range(0,h,4):
        for x in range(0,w,3):
            c=random.randrange(133,232)
            d.line((x+(y%8)//4,y,x+1+(y%8)//4,y+2),fill=(c,c,c))
    for y in (6,10,h-10,h-6):
        for x in range(0,w,10):
            p.line((x,y,x+5,y),'#73736b',2)
    p.mottle(.72,.04,.48)
    p.new('caution','#f7c43c')
    d=p.d;w,h=p.w,p.h
    d.rectangle((4,4,w-5,h-5),outline='#33342b',width=3)
    d.polygon([(60,14),(12,98),(108,98)],fill='#32332d')
    d.polygon([(60,24),(21,92),(99,92)],fill='#f5cb4e')
    p.txt((52,44,16,40),'!','#222822',3)
    p.txt((12,107,w-24,24),'DANGER','#202321',3)
    p.txt((13,141,w-26,13),'KEEP CLEAR','#292b26',2)
    p.rows(15,166,w-30,39,7,'#3a3824')
    p.code(14,214,w-28,20,'#252621')
    p.mottle(1.2,.7,.42)
    p.new('ramp','#b9b8ae')
    d=p.d;w,h=p.w,p.h
    for x in range(6,w,24):
        for y in range(5,h,24):
            for dx,dy,sign in ((0,0,1),(12,12,-1)):
                xx,yy=x+dx,y+dy
                p.line((xx-5,yy+4*sign+1,xx+5,yy-4*sign+1),'#5e615e',3)
                p.line((xx-5,yy+4*sign-1,xx+5,yy-4*sign-1),'#f8f7ed',2)
    for x in (7,w//2,w-8):
        for y in (7,h//2,h-8):p.screw(x,y,5,True)
    p.mottle(1.25,2.1,.37,1.3,.51)
    p.new('stripe')
    p.stripe(p.w,p.h,pitch=74)
    p.mottle(1.5,1.5,.4)
    p.new('warning','#d2aa4c')
    p.txt((13,12,p.w-26,34),'STAND   CLEAR   OF   RAMP','#282b29',2)
    p.d.rectangle((2,2,p.w-3,p.h-3),outline='#37372f',width=2)
    p.mottle(1.,.52,.4)
    p.new('cargo','#c3c1b2')
    x,y=p.grid()
    b=p.noise(32,58)
    folds=np.sin(.21*x+.4*b)*np.exp(-np.minimum(y,p.h-y)/60)*27+np.cos(.19*y+.7*b)*np.exp(-np.minimum(x,p.w-x)/50)*24
    p.pixels(p.array()+folds[:,:,None]+b[:,:,None]*8)
    d=p.d
    for y in (7,10,p.h-10,p.h-7):
        for x in range(0,p.w,7):p.line((x,y,x+4,y),'#8f8d7e',1)
    p.mottle(1.5,.24,.8,1.5,.58)
    p.new('tape','#c4c0af')
    d=p.d
    for y in range(0,p.h,12):
        for x in (6,12,p.w-12,p.w-6):p.line((x,y,x,y+7),'#807f73',2)
    p.line((3,0,3,p.h),'#e1ddcf',2);p.line((p.w-3,0,p.w-3,p.h),'#e1ddcf',2)
    p.mottle(.83,.18,.41,1.6)
    p.new('white','white')
    p.new('arrow','#363a3a')
    p.d.polygon([(29,5),(54,46),(39,46),(39,116),(19,116),(19,46),(4,46)],fill='#edb145')
    p.mottle(.76,.6,.4)
    p.new('flag','#323b3a')
    p.d.polygon([(26,4),(53,18),(43,47),(22,54),(6,40),(7,17)],outline='#d5d3b9',width=2)
    p.d.polygon([(11,24),(22,16),(42,17),(25,23),(33,29),(19,29)],fill='#d3c7a6')
    p.d.polygon([(40,29),(26,47),(25,34)],fill='#db9c41')
    p.mottle(.7,.19,.25)
    p.new('stencil','#3c4647')
    d=p.d
    p.txt((9,10,89,101),'17','#e7e1ca',0,True)
    p.txt((106,14,131,19),'LIFT COMMAND','#e1dfc8',2)
    p.txt((109,45,130,17),'28  |  AIR GROUP','#c4c7b5',1)
    p.rows(109,76,125,31,6,'#a1a896')
    p.mottle(.8,.24,.3)
    p.new('stripebox','#dcd5bd')
    d=p.d
    d.rectangle((5,5,p.w-5,p.h-5),outline='#313634',width=2)
    p.txt((12,12,95,35),'B-267','#292e2d',0)
    p.code(122,13,112,37,'#292d2d')
    p.rows(14,57,110,50,8,'#393c35')
    p.txt((138,62,94,12),'AIR CARGO','#303834',2)
    p.txt((141,87,93,13),'06 - 17808','#333935',4)
    p.mottle(.84,.79,.34)
    p.new('jump','#333b3d')
    p.txt((10,7,103,23),'PARA','#dbd9c4',2)
    p.txt((11,39,99,67),'02','#d6d3bf',0,True)
    p.mottle(.61,.39,.39)
    p.new('exit','#9f2d1f')
    p.txt((9,7,p.w-18,p.h-14),'EXIT','#fff4d8',3)
    p.d.rectangle((1,1,p.w-2,p.h-2),outline='#e8e3c9',width=2)
    p.mottle(.43,.2,.39)
    p.new('serial','#222728')
    p.txt((6,6,p.w-12,11),'BW-76 / 0192','#e1ddc3',4)
    p.code(6,23,61,24,'#c7c4b5')
    p.rows(74,25,42,19,4,'#aaa996')
    p.mottle(.58,.42,.3)
def build():
    p=Page()
    interior(p)
    from air_sheet import build_air
    build_air(p)
    from land_sheet import build_land
    build_land(p)
    from flight_sheet import display
    display(p)
    from marine_sheet import build_marine
    build_marine(p)
    from road_sheet import build_road
    build_road(p)
    p.export()
if __name__=='__main__':build()
