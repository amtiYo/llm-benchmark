"""Coastal air station panels, safety signs and traffic control instruments."""
from pathlib import Path
import math,random,sys,os
ROOT=Path(__file__).parent.resolve()
sys.path.insert(0,str(ROOT.parent/'Motor'))
(ROOT/'.cache').mkdir(exist_ok=True)
os.environ['TMPDIR']=str(ROOT/'.cache')
import atlas,naval_sheet
atlas.HERE=ROOT
from atlas import Page
from sheet import rect,REGIONS
from PIL import Image,ImageDraw
import numpy as np
rect('cement',0,0,512,512)
rect('zinc',512,0,512,512)
rect('liner',1024,0,512,512)
rect('roof',1536,0,384,384)
rect('alines',1536,384,384,128)
rect('astripes',1920,0,64,512)
rect('asleeve',1984,64,64,448)
rect('stone',0,512,512,512)
rect('towerglass',512,512,384,256)
rect('avents',512,768,384,256)
rect('hangarid',896,512,384,256)
rect('towerid',896,768,384,256)
rect('agrid',1280,512,384,384)
rect('aexit',1280,896,192,64)
rect('awork',1472,896,192,64)
rect('aserial',1280,960,192,64)
rect('apower',1472,960,192,64)
rect('atarp',1664,512,384,384)
rect('amaint',1664,896,384,128)
rect('rolling',0,1024,384,384)
rect('abase',0,1408,384,128)
rect('oil',384,1024,384,384)
rect('agantry',384,1408,384,128)
rect('afuse',768,1024,384,384)
rect('adanger',768,1408,384,128)
rect('hangar03',1152,1024,384,192)
rect('hangar05',1152,1216,384,192)
rect('aship',1152,1408,384,128)
rect('afire',1536,1024,256,384)
rect('aoutlet',1536,1408,256,128)
rect('atele',1792,1024,256,384)
rect('astop',1792,1408,256,128)
rect('ascop',0,1536,512,384)
rect('aradio',0,1920,512,128)
rect('aflights',512,1536,512,384)
rect('abezel',512,1920,512,128)
rect('akeypad',1024,1536,384,256)
rect('astrip',1024,1792,384,256)
rect('ascanner',1408,1536,384,256)
rect('amesh',1408,1792,384,256)
rect('aseat',1792,1536,256,256)
rect('abadge',1792,1792,256,256)
def own_tiles(p):
    # Reuse common Breakwater supply labels and fittings across the fleet.
    for source,pairs in {'MotFleet':[
        ('astripes','strips'),('asleeve','lashing'),('avents','shutter'),('towerglass','windows'),
        ('agrid','grate'),('atarp','tarpaulin'),('afuse','plenum'),('aship','stow'),
        ('afire','fire'),('aoutlet','outlet'),('amesh','mesh'),('abadge','badge')],
        'Mot':[('aseat','sill'),('aserial','serial'),('akeypad','electronics')]}.items():
        im=Image.open(atlas.DEST/(source+'.png')).convert('RGB')
        for k,key in pairs:
            l,t,r,b=REGIONS[key]
            p.new(k)
            tile=im.crop((int(l),int(t),int(r)+1,int(b)+1))
            p.image=tile.resize((p.w,p.h),Image.Resampling.LANCZOS)
            p.reset()
def paving(p):
    for name in ('cement','stone','oil'):
        p.new(name,'#e4e3df' if name!='oil' else '#d3d5d3')
        x,y=p.grid();w,h=p.w,p.h
        t=p.noise(97)*8+p.noise(38)*8+p.noise(17)*6+p.noise(5)*6+p.noise(2)*3+p.noise()*12
        if name=='stone':
            rust=np.maximum(0,p.noise(6,130)+p.noise(3,87)*.63-.77)
            dirt=np.maximum(0,p.noise(36,169)-.4)
            t-=dirt*11+np.cos(y*.14)*2.1
            q=np.minimum.reduce((x*.97,y*.87,(w-x)*.91,h-y))
            t-=np.maximum(0,32-q)*.63
            p.pixels(p.array()+t[:,:,None]-rust[:,:,None]*np.array([17,27,32]))
            for yy in (0,252,504):
                p.line((0,yy,w,yy),'#899091',2)
                p.line((0,yy+2,w,yy+2),'#f8f6ea',2)
            for xx in (0,504):
                p.line((xx,0,xx,h),'#898f8d',2)
                p.line((xx+2,0,xx+2,h),'#f3f1e7',2)
            for xx in (35,257,467):
                for yy in (34,204,296,465):
                    for dy,c in ((1,'#fafbf7'),(0,'#7f807b')):
                        p.d.ellipse((xx-4,yy-4+dy,xx+4,yy+4+dy),fill=c)
                    p.d.ellipse((xx-2,yy-2,xx+2,yy+2),fill='#555757')
        else:
            for k in range(13):
                a=random.uniform(-450,730);b=random.uniform(-330,850)
                d=np.sqrt((x-a)**2+(y-b)**2)+p.noise(3)*.51
                t-=np.clip(1.-np.abs(d-random.uniform(170,710))/random.uniform(2,19),0,1)*random.uniform(9,53)
            t-=np.maximum(0,p.noise(11,121)+p.noise(2,88)*.53-1.6)*29
            if name=='oil':
                for i in range(11):
                    a=random.uniform(4,w-2);b=random.uniform(4,h-1);size=random.uniform(7,47)
                    d=np.sqrt((x-a)**2+1.6*(y-b)**2)+p.noise(8)*3+p.noise(1)*.84
                    t-=np.clip((size-d)/5,0,1)*random.uniform(23,105)
            p.pixels(p.array()+t[:,:,None])
            if name=='cement':
                for i,c in ((1,'#f9f8f1'),(0,'#777770')):
                    p.d.rectangle((i,i,w-1-i,h-1-i),outline=c)
            for k in range(5):
                x=random.choice((0,w-1));y=random.uniform(0,h)
                for j in range(random.randrange(6,29)):
                    s=1 if x<w*.5 else -1
                    xx=x+s*random.uniform(1,7);yy=y+random.uniform(-7,6)
                    p.line((x,y,xx,yy),'#888985',1)
                    p.line((x+1,y+1,xx+1,yy+1),'#f6f7ed',1)
                    x,y=xx,yy
        p.mottle(.61,1.14,.18,.81,.33)
def cladding(p):
    for name in ('zinc','liner','roof','rolling'):
        p.new(name,'#e4e6e3')
        x,y=p.grid();w,h=p.w,p.h
        q=x if name!='rolling' else y
        axis=h if name=='rolling' else w
        n={'zinc':11,'liner':13,'roof':5,'rolling':15}[name]
        t=q*n/axis
        a=np.remainder(t,1.)
        if name=='roof':
            ribs=np.exp(-((a-.08)/.07)**2)*44-np.exp(-((a-.175)/.091)**2)*67
            ribs+=np.where(a<.05,-28,0)
        elif name=='rolling':
            ribs=np.cos(a*math.tau)*17-np.exp(-((a-.68)/.092)**2)*47+np.exp(-((a-.31)/.089)**2)*25
        else:
            ribs=np.clip((.46-a)*16,-1,1)*16+np.clip((a-.92)*15,-1,1)*15
            ribs+=np.exp(-((a-.384)/.052)**2)*27-np.exp(-((a-.834)/.072)**2)*48
        p.pixels(p.array()+ribs[:,:,None])
        if name!='rolling':
            for j in range(n):
                xx=round((j+.17)*w/n)
                for yy in (19,h//2,h-17):
                    p.screw(xx,yy,2,True)
            for yy in (4,h-5):
                p.line((0,yy,w,yy),'#acb0b1',2)
                p.line((0,yy+1,w,yy+1),'#f7f6f3',1)
            if name=='liner':
                for yy in (7,h-8):
                    p.line((0,yy,w,yy),'#7f8686',12)
                    p.line((0,yy-2,w,yy-2),'#d0d2cf',8)
                for xx in (6,w-8):
                    p.line((xx,0,xx,h),'#acb5b4',13)
            rust=np.maximum(0,p.noise(2,64)+p.noise(6,145)*.94-1.03)
            dirt=np.maximum(0,p.noise(15,117)+p.noise(9,71)*.81-.93)
            p.pixels(p.array()-rust[:,:,None]*np.array([16,29,39])-dirt[:,:,None]*16)
        else:
            for j in range(n):
                yy=round((j+.2)*h/n)
                for xx in (9,185,w-10):p.screw(xx,yy,2,True)
        p.mottle(.84,.72,.24,.82,.87)
    p.new('alines','#393835')
    p.stripe(p.w,p.h,pitch=95)
    p.mottle(1.46,2.1,.29,1.45,.64)
def hangar_id(p,number,seed=None):
    p.new('hangarid','#324349',seed)
    p.txt((12,19,202,206),number,'#dedfcd',0,True,tracking=19)
    p.d.rectangle((236,17,364,128),fill='#e8a633')
    p.d.polygon([(249,57),(285,34),(351,34),(291,58),(336,73),(267,73)],fill='#243438')
    p.d.polygon([(338,73),(289,115),(286,85)],fill='#243438')
    p.txt((234,148,133,26),'AIR WING','#eceddb',2)
    p.txt((234,188,133,35),'VEGA','#dadcc9',3,True)
    p.mottle(.93,1.2,.26,.88,.72)
def placards(p):
    hangar_id(p,'04')
    for number in ('03','05'):
        # Compose each plate at the same physical aspect as the original.
        original=Page()
        hangar_id(original,number,3100+int(number))
        p.new('hangar'+number)
        p.image=original.image.resize((p.w,p.h),Image.Resampling.LANCZOS)
        p.reset()
    p.new('towerid','#a8412e')
    p.d.rectangle((8,9,p.w-9,p.h-10),outline='#e9e3ca',width=4)
    p.txt((24,26,330,68),'CONTROL','#ebe7d1',2,tracking=12)
    p.txt((24,113,330,107),'TOWER','#e6e5d4',0,True,tracking=18)
    p.mottle(.76,.72,.29,1,.91)
    for k,bg,fg,title in [('aexit','#1c564d','#dce9d5','EXIT  >'),('apower','#edb749','#312e21','440 V'),('awork','#a53b2d','#efe7ce','HOT  WORK')]:
        p.new(k,bg);p.d.rectangle((3,3,p.w-4,p.h-4),outline=fg,width=2)
        p.txt((13,12,p.w-26,p.h-24),title,fg,2,tracking=7)
        p.mottle(.87,.64,.24)
    for k,bg,fg,title,subtitle in [
        ('amaint','#324855','#e5e5d5','MAINTENANCE','AUTHORIZED   PERSONNEL'),
        ('abase','#263841','#d7dacd','VEGA    FIELD','AIR   OPERATIONS    /    17'),
        ('agantry','#d8a43c','#383a31','15 T  •  MAX','TRAVEL   RESTRICTED'),
        ('adanger','#a53e2b','#e9e1c4','DANGER','KEEP   CLEAR   OF   DOORS')]:
        p.new(k,bg);p.d.rectangle((3,3,p.w-4,p.h-4),outline=fg,width=3)
        p.txt((19,15,p.w-38,52),title,fg,2,tracking=6)
        p.txt((46,81,p.w-92,21),subtitle,fg,2,tracking=8)
        p.mottle(.75,.77,.24,.91,.35)
    p.new('atele','#6f7977');d=p.d
    d.rounded_rectangle((7,8,p.w-9,p.h-9),16,outline='#1b2529',width=6)
    d.rectangle((19,24,p.w-21,102),fill='#26373b',outline='#bfc9be',width=3)
    p.txt((33,35,p.w-66,23),'LINE  09','#e6e7d9',2)
    p.txt((35,73,p.w-70,16),'GROUND CTRL','#d6decf',2)
    for y in range(125,245,8):
        p.line((29,y,p.w-31,y),'#383f3d',5)
        p.line((28,y-2,p.w-32,y-2),'#b6beba',2)
    d.rounded_rectangle((34,259,144,335),9,fill='#384043',outline='#a0a9a8',width=4)
    for i in range(3):
        for j in range(4):
            x=44+j*23;y=268+i*21
            d.rectangle((x,y,x+13,y+13),fill='#a8a796')
    d.ellipse((164,276,215,327),fill='#963827',outline='#161d1d',width=4)
    p.mottle(.71,.51,.31,.89,.64)
    p.new('astop','#ba3d2c')
    p.d.rectangle((4,4,p.w-5,p.h-5),outline='#f4ddbb',width=3)
    p.txt((12,13,p.w-24,55),'STOP','#f5e8ca',3)
    p.txt((14,83,p.w-28,19),'SECURITY  ZONE','#eadac2',2)
    p.mottle(.94,.74,.43,.91,.41)
def avionics(p):
    green='#91e3b4';mint='#6cceb9';amber='#ffb759';off='#b3d1c7';dim='#426c65';ink='#162829'
    p.new('ascop','#0a1a1d')
    d=p.d;w,h=p.w,p.h
    x,y=p.grid()
    r=np.sqrt((x-210)**2+(y-185)**2)
    phi=np.arctan2(y-185,x-210)
    dphi=np.mod(phi+.7,math.tau)
    tint=np.exp(-dphi*2.35)*68*(r<168)
    p.pixels(p.array()+tint[:,:,None]*np.array([.22,.93,.67]))
    d=p.d
    for radius in (36,68,101,135,166):
        d.ellipse((210-radius,185-radius,210+radius,185+radius),outline='#265049',width=1)
    for j in range(24):
        a=j*math.tau/24
        c,s=math.cos(a),math.sin(a)
        near=42 if j%3==0 else 157
        p.line((210+c*near,185+s*near,210+c*166,185+s*166),dim)
    for j in range(8):
        a=j*math.tau/8
        tx=round(210+178*math.sin(a));ty=round(185-178*math.cos(a))
        p.txt((tx-11,ty-5,22,10),'%03d'%(j*45),off,4)
    pts=[(47,240),(89,218),(98,229),(130,207),(156,225),(137,269),(175,281),(218,253),(281,287),(326,219),(379,211)]
    p.line(pts,'#4e766f',2)
    p.line([(68,120),(144,173),(213,177),(272,150),(337,94)],'#375c54',1)
    p.line((210,185,334,79),'#86d898',2)
    for i,(u,v,name) in enumerate([(93,102,'AX117'),(128,255,'BR018'),(297,138,'HY615'),(225,82,'PX320'),(326,236,'HT114'),(214,294,'FL004')]):
        color=amber if i==2 else green
        d.rectangle((u-3,v-3,u+3,v+3),outline=color)
        p.line((u+2,v-3,u+11,v-14,u+39,v-14),color)
        p.txt((u+13,v-25,35,9),name,color,4)
        p.txt((u+13,v-10,32,8),'0%d3 %d'%(i,i+2),color,4)
        for k in range(1,5):d.ellipse((u-k*4,v+k*3,u-k*4+1,v+k*3+1),fill=dim)
    for j in range(3):p.line((193+5*j,181+j*3,221+5*j,163+j*3),amber,2)
    d.rectangle((405,4,500,372),fill=ink,outline=dim,width=2)
    p.txt((414,14,78,15),'TWR  09',amber,4)
    for j,(f,t) in enumerate([('TRACKS','06'),('RANGE','24NM'),('GROUND','READY'),('SECTOR','17L'),('RWY','09'),('WX','NOM')]):
        y=44+50*j
        p.txt((415,y,69,11),f,off,4)
        p.txt((416,y+17,49,12),t,green,4)
        p.line((412,y+36,491,y+36),dim)
    p.txt((12,9,92,12),'APP / VEGA',mint,4)
    p.txt((11,354,105,12),'12:46:53 UTC',off,4)
    p.mottle(.21,.02,.15,.41)
    p.new('aflights','#142127')
    d=p.d;w,h=p.w,p.h
    d.rectangle((4,5,w-5,42),fill='#34515b')
    p.txt((14,15,184,15),'TRAFFIC   /   VEGA',off,4)
    p.txt((378,14,111,16),'ACTIVE 09',amber,4)
    cols=[(21,83),(124,64),(211,63),(305,70),(413,78)]
    for j,txt in enumerate(['CALL ID','CAT','LVL','EST','STATE']):
        u,q=cols[j];p.txt((u,54,q,12),txt,off,4)
    for i,name in enumerate(['AX117','BR018','HY615','PX320','HT114','FL004','HX761']):
        t=76+i*39
        d.rectangle((8,t,w-8,t+34),fill=('#223e41' if i%2==0 else '#213437') if i!=2 else '#4c3624')
        for j,txt in enumerate([name,['F38','D76','A38','U17'][i%4],str(6+i*7),
                            '%02d:%02d'%(13+i//5,(i*7+21)%60),['LINE','HOLD','APP','TWR'][i%4]]):
            u,q=cols[j]
            p.txt((u,t+9,q if len(txt)>3 else 37,15),txt,amber if i==2 else (off if j!=4 else green),4)
    p.txt((14,355,96,11),'SLOT 03',mint,4)
    p.line((123,360,479,360),dim,2)
    p.mottle(.24,.02,.24,.4)
    p.new('aradio','#2a3436')
    d=p.d;w,h=p.w,p.h
    for j,name in enumerate(['APP / A','TWR / B','GROUND']):
        x=j*166+8
        d.rounded_rectangle((x,9,x+148,112),10,fill='#141e23',outline='#617277',width=3)
        p.txt((x+11,19,89,13),name,off,4)
        p.txt((x+12,44,124,27),['A • 19','B • 07','C • 03'][j],amber if j==1 else green,1)
        for k in range(11):d.rectangle((x+13+11*k,87,x+20+11*k,98),fill=green if k<=7-j else dim)
    p.mottle(.28,.11,.25)
    p.new('abezel','#363d3e')
    d=p.d
    for j,s in enumerate(['SRC','FLT','MSG','HOLD','FREQ','TWR','ESC','SET']):
        x=10+j*62
        d.rounded_rectangle((x,20,x+48,79),6,fill='#151d21',outline='#656e6d',width=2)
        p.txt((x+6,43,35,12),s,'#ccd5ca',2)
        d.rectangle((x+6,89,x+41,94),fill=('#b97e35' if j==3 else '#7c887c'))
    p.mottle(.53,.19,.23)
    p.new('astrip','#c1c6b8')
    for j in range(5):
        y=4+j*49
        p.d.rectangle((7,y,p.w-8,y+42),fill=['#e6d9bb','#b4d2d3','#e5c4b8'][j%3],outline='#535d58',width=2)
        for x in (94,134,208,296):p.line((x,y,x,y+42),'#535d58')
        p.txt((17,y+14,63,15),['AX117','BR018','HY615','PX320','HT114'][j],'#323a39',4)
        p.txt((102,y+13,24,16),str(12+4*j),'#364441',4)
        p.rows(144,y+9,52,29,5,'#566765')
        p.rows(215,y+11,74,22,4,'#596866')
        p.txt((305,y+13,49,14),'VG09','#404c49',4)
    p.mottle(.27,.29,.27)
    p.new('ascanner','#283436')
    for j in range(5):
        x=j*74+34
        p.d.ellipse((x-26,34,x+26,86),fill='#191f21',outline='#9b9d8e',width=2)
        p.line((x,60,x-12+j*4,40),'#dfd5ba',3)
        for i in range(4):
            y=119+i*29
            p.d.rounded_rectangle((x-23,y,x+24,y+20),4,fill='#161d1f',outline='#89948e')
            p.d.rectangle((x-16,y+5,x-8,y+15),fill=random.choice(['#c88245','#71ab86','#8f998b']))
            p.line((x-3,y+10,x+17,y+10),'#c3c4b4',2)
    p.mottle(.48,.31,.16)
def build():
    p=Page()
    own_tiles(p);paving(p);cladding(p);placards(p);avionics(p)
    p.export('Aero')
if __name__=='__main__':build()
