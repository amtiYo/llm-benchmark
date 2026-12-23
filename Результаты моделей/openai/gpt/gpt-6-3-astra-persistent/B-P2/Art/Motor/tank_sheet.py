"""Original paint, markings, glass and instrument art of the Cairn 74."""
import math,random
import numpy as np
from math import cos,sin,pi,tau
from PIL import Image,ImageDraw,ImageFont
from sheet import rect
from atlas import Page,FONT,FONTS

# Material regions for the exterior.
rect('field',0,0,1024,1024)
rect('grit',1024,0,512,512)
rect('rusted',1536,0,448,512)
rect('weave',1984,64,64,448)
rect('apron',1024,512,512,256)
rect('mesh',1536,512,512,256)
rect('shoe',1024,768,256,256)
rect('milled',1280,768,256,256)
rect('louver',1536,768,256,256)
rect('fabric',1792,768,256,256)
rect('road',0,1024,384,384)
rect('sprocket',384,1024,384,384)
rect('pack',768,1024,256,384)
rect('gasket',1024,1024,512,384)
rect('lamp',1536,1024,256,256)
rect('optic',1792,1024,256,256)
rect('platoon',1536,1280,256,128)
rect('unit',1792,1280,256,128)
rect('hull',0,1408,384,128)
rect('chev',384,1408,128,128)
rect('weight',512,1408,128,128)
rect('watch',640,1408,256,128)
rect('plate',896,1408,256,128)
rect('slit',1152,1408,256,128)
rect('hood',1408,1408,256,128)
rect('reflector',1664,1408,128,128)
rect('stop',1792,1408,128,128)
rect('pin',1920,1408,128,128)
# Dedicated optics and button banks.
rect('heading',0,1536,512,512)
rect('motion',512,1536,512,512)
rect('ready',1024,1536,512,256)
rect('status',1536,1536,512,256)
rect('trim',1024,1792,512,256)
rect('bank',1536,1792,512,256)

def clamp(x):return np.clip(x,0.,1.)
def color(v):return np.array(v,dtype='f')
def mix(a,b,x):return a+(b-a)*x
def grey(a):return np.asarray(a)[...,None]
def fade(a,b,t):return mix(a,b,grey(t))
def rgb(c1,c2,t):return fade(color(c1),color(c2),t)
def fbm(p):return .5*p.noise(47)+.32*p.noise(18)+.21*p.noise(7)+.13*p.noise(3)+.076*p.noise()
def weather(p,level=1.,scrape=1.,edges=True):
    x,y=p.grid()
    flecks=.38*p.noise()+.43*p.noise(2)+.32*p.noise(4)+.18*p.noise(9)
    blobs=fbm(p)
    run=.43*p.noise(4,77)+.31*p.noise(2,34)+.18*p.noise(10,106)
    rust=clamp((flecks+blobs*.61-1.6)*2.1)*min(1,scrape)
    wet=clamp((run-.59)*1.31+clamp(blobs-.35)*.48+clamp(flecks-1.1)*.12)
    edge=0.
    if edges:
        dist=np.minimum.reduce((x,p.w-1-x,y,p.h-1-y))
        edge=np.exp(-dist/7.)+.31*np.exp(-dist/26.)
        rust=clamp(rust+clamp((flecks+.68*edge-.91)*1.86)*edge)
    v=p.array()
    v=fade(v,color((58,44,32)),rust*.76)
    v=fade(v,color((183,171,140)),clamp((flecks-.98)*1.72)*rust*.74)
    q=blobs*12+flecks*4.5-38*wet-27*edge
    p.pixels(v+grey(level*q))
    p.mottle(.61*level,.97*scrape,.052,1.14,.067)

def hull(p):
    p.new('field')
    x,y=p.grid()
    # Broad field-painted camouflage bands with small feathered edges and
    # a layer of islands rubbed into the high spots of the cast finish.
    a=.93*p.noise(176,117)+.57*p.noise(98,66)+.22*p.noise(51,46)
    b=.89*p.noise(139,91)+.42*p.noise(86,50)+.26*p.noise(39,44)
    c=.092*p.noise(11)+.046*p.noise(4)+.019*p.noise()
    v=rgb((111,112,86),(154,145,111),clamp((a+c-.269)*8.))
    v=fade(v,color((78,87,68)),clamp((b+c-.361)*9.1))
    v=fade(v,color((58,64,52)),clamp((.69*b+.33*a+c-1.02)*6.))
    v+=grey(6.7*np.sin(x*.006+y*.0086)+5.2*p.noise(24))
    p.pixels(v)
    for i in range(89):
        x=random.randrange(p.w);y=random.randrange(p.h)
        r=random.uniform(4.,79.)
        e=random.uniform(-.45,1.21)
        col=random.choice(('#736959','#968c73','#534e43','#929172'))
        p.line((x,y,x+r*cos(e),y+r*sin(e)),col,1)
    weather(p,.78,.86,False)
    p.new('grit','#e3dfd8')
    x,y=p.grid()
    smoke=p.noise(47)*.33+p.noise(18)*.163
    abrasion=(p.noise(1,21)*.48+p.noise(4,37)*.31)+p.noise()*.12
    paths=clamp(smoke+abrasion-.67)
    p.pixels(p.array()-grey(paths*41.)+grey(clamp(smoke+abrasion-1.16)*41.))
    weather(p,.72,1.23)
    p.new('rusted')
    x,y=p.grid()
    oxide=.41*p.noise(54)+.29*p.noise(21)+.214*p.noise(7)+.12*p.noise(3)+.1*p.noise()
    dust=clamp(.24+.57*p.noise(39)+.22*p.noise(7)+.24*p.noise(3))
    v=rgb((58,57,55),(131,84,54),clamp((oxide+.54)*1.67))
    v=fade(v,color((144,136,119)),clamp((oxide-.37)*1.89))
    v=fade(v,color((37,35,34)),dust)
    v+=grey(22*clamp(1.-np.abs(oxide-.39)*19))
    p.pixels(v)
    weather(p,.93,1.1,False)
    p.new('apron','#66634e')
    x,y=p.grid()
    t=y/p.h
    r=p.noise(7,51)*.47+p.noise(2,39)*.37+p.noise()*0.16
    tone=fbm(p)
    grime=clamp(t**3*(1.64+.65*tone)+.341*r+.237*tone-.21)
    chips=clamp((p.noise(3)*.51+p.noise()*.57+.38*r-.94)*2.9)
    v=rgb((106,111,85),(71,72,58),clamp(.61+.36*fbm(p)))
    v=fade(v,color((100,84,60)),grime*.72)
    v=fade(v,color((59,53,43)),chips*grime)
    v=fade(v,color((191,168,122)),chips*clamp(r-.083)*grime)
    p.pixels(v)
    p.line((0,21,p.w-1,21),'#5a5544',4)
    p.line((0,23,p.w-1,23),'#908a6d',2)
    weather(p,.84,1.56,True)
    p.new('mesh','#45483c')
    x,y=p.grid();w=p.w
    u=x%14;v=y%14
    r=np.hypot(u-7,v-7)
    a=clamp((r-5.7)*1.6)
    b=clamp((r-4.1)*1.3)*(1.-a)
    p.pixels(rgb((20,23,20),(82,84,70),a)+grey((41+19*np.sin(u*.32+v*.49))*b))
    p.mottle(.74,.37,.31)
    p.new('louver','#363d36')
    for y in range(0,p.h+5,18):
        p.line((1,y,p.w-1,y),'#1a201e',11)
        p.line((1,y+7,p.w-1,y+7),'#747468',7)
        p.line((1,y+11,p.w-1,y+11),'#949281',2)
    for x in (43,199):
        p.line((x,0,x,p.h),'#545449',7)
        p.line((x-3,0,x-3,p.h),'#8c8a7a',2)
    weather(p,.49,.56)
    p.new('milled','#cfcfcb')
    x,y=p.grid()
    lines=p.noise(83,1)*.32+p.noise(12,1)*.3+p.noise(33)*.27+p.noise()*.16
    p.pixels(p.array()+grey(26.4*lines))
    weather(p,.67,1.46,True)

def rollers(p):
    p.new('shoe','#4e4c47')
    x,y=p.grid()
    stripe=clamp((fbm(p)+.59)*1.8)
    mud=clamp((.5*p.noise(12)+.39*p.noise(4)+p.noise()*.21+.21)*1.48)
    v=rgb((57,58,56),(105,90,68),mud)
    loc=clamp((np.sin(x*.321+y*.026)-.4)*1.8)
    p.pixels(v-grey(stripe*loc*16))
    for k in range(4):
        x=6+k*69
        p.line((x,9,x+27,62,x+27,159,x+1,231),'#282d2c',5)
        p.line((x+4,11,x+31,62,x+31,159,x+6,231),'#8b8068',2)
    weather(p,.71,1.46,True)
    for key in ('road','sprocket'):
        p.new(key)
        cx=p.w*.5;cy=p.h*.5
        x,y=p.grid()
        r=np.hypot(x-cx,y-cy)
        t=np.arctan2(y-cy,x-cx)
        d=np.cos(t*2.7)*np.sin(.16*r)*.09
        dust=clamp(.47+p.noise(47)*.32+p.noise(13)*.23+p.noise(3)*.2+p.noise()*.11)
        v=rgb((92,96,75),(110,95,71),dust)
        v+=grey(10*np.sin(t)+8*np.cos(t*2.)*np.sin(.11*r))
        v=fade(v,color((45,46,43)),clamp((r-149)*1.4))
        v=fade(v,color((117,104,75)),dust*.47)
        p.pixels(v)
        def ring(r,col,w):p.d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=col,width=w)
        for radius in (181,171,156,147,127,83,66,33):
            ring(radius,'#413e34',3)
            ring(radius-3,'#9b9577',2)
        for i in range(12 if key=='road' else 16):
            u=i*tau/(12 if key=='road' else 16)
            x=cx+cos(u)*109;y=cy+sin(u)*109
            r=14 if key=='road' else 16
            p.d.ellipse((x-r,y-r,x+r,y+r),fill='#34382f',outline='#9d9a83',width=3)
            p.d.ellipse((x-r+3,y-r+3,x+r-4,y+r-4),fill='#191e1a')
            p.d.arc((x-r+1,y-r+1,x+r-2,y+r-2),-12,112,fill='#a7a38f',width=2)
            v=u+tau/27.
            x=cx+cos(v)*71;y=cy+sin(v)*71
            p.screw(x,y,7)
        for i in range(8):
            x=cx+cos(tau*i/8)*45;y=cy+sin(tau*i/8)*45
            p.screw(x,y,4)
        wear=clamp(.73*dust+p.noise(5)*.23+p.noise()*.19-.31)
        p.pixels(fade(p.array(),color((130,112,84)),wear*.68))
        weather(p,.78,1.21,False)
        if key=='road':
            x,y=p.grid()
            radius=np.hypot(x-cx,y-cy)
            p.pixels(fade(p.array(),color((41,42,38)),clamp((radius-154.)/9.)*.72))
    p.new('pin','#655f50')
    d=p.d
    for radius,tint in ((58,'#242622'),(55,'#8d8a76'),(48,'#585747'),(34,'#343731'),(29,'#969478'),(23,'#7c7a69')):
        d.ellipse((60-radius,60-radius,60+radius,60+radius),fill=tint)
    d.regular_polygon((60,60,21),6,rotation=17,fill='#999b87')
    weather(p,.61,1.3,False)

def textiles(p):
    for key,base in (('fabric','#c3beb0'),('weave','#ccc7b7'),('pack','#d1cabb'),('gasket','#aaa9a1')):
        p.new(key,base)
        x,y=p.grid();w,h=p.w,p.h
        if key=='gasket':
            grain=p.noise(4)*.26+p.noise(2)*.49+p.noise()*.22
            p.pixels(p.array()+grey(14*grain+1.6*np.sin(x*.63)*np.sin(y*.68)))
            for n in (10,15):p.d.rounded_rectangle((n,n,p.w-n-1,p.h-n-1),18,outline='#72756f',width=2)
            for x in range(27,w-20,14):
                for v in (9,h-9):p.line((x,v,x+6,v),'#d0cdc0',1)
        elif key=='weave':
            p.pixels(p.array()+grey(13*np.sin(1.43*y)+9*np.cos(x*.57)+8*p.noise(3,119)))
            for u in (3,7,w-7,w-4):p.line((u,1,u,h-1),'#979584',1)
        else:
            warp=p.noise(7,33)*4.74+p.noise(19)*4.11
            folds=21*np.cos(x*.079+y*.041+warp*.13)+9*np.sin(x*.14-y*.19+warp*.1)
            p.pixels(p.array()+grey(folds+7.13*np.cos(y*1.83)*np.sin(x*1.97)))
            for a in (9,w-9):
                p.line((a,0,a,p.h),'#8e8879',5)
                for b in range(9,h,11):p.line((a,b,a,b+6),'#ebe4cf',1)
            if key=='pack':
                p.line((0,87,w,87),'#655e53',4)
                p.line((0,83,w,83),'#f1ebe2',3)
                for s in (-1,1):
                    q=.5*w+s*.237*w
                    p.line((q,0,q,h),'#827f6a',18)
                    p.line((q,0,q,h),'#9d9681',11)
                    p.d.rounded_rectangle((q-14,84,q+14,113),3,fill='#555347',outline='#342f28',width=3)
                    p.line((q-6,97,q+8,97),'#c4c0ac',3)
        p.mottle(.47 if key=='gasket' else .83,.27,.11,1.31,.1)

def glass(p):
    for key in ('lamp','reflector','stop','optic'):
        p.new(key)
        x,y=p.grid();w=p.w
        x=(x-w*.5)/(w*.5);y=(y-w*.5)/(w*.5)
        r=np.hypot(x,y);t=np.arctan2(y,x)
        if key=='optic':
            main=clamp(.19+.46*np.cos(t*2.7+.3)*np.sin(r*2.4)-y*.44)
            v=rgb((22,35,40),(68,106,108),main)
            v=fade(v,color((154,83,49)),clamp((x-y*.66-.26)*2.)*clamp(2.-r*1.72))
            v+=grey(18*np.sin(r*21.+t)*r+55*clamp(1.-np.abs(np.sin(r*9.1))*10.))
            v=fade(v,color((219,222,193)),clamp(1.-((x+.411)**2+(y+.16)**2)*44.)*.73)
            v=fade(v,color((23,26,25)),clamp((r-.812)*12.))
        else:
            c={'lamp':(169,171,162),'stop':(163,44,28),'reflector':(202,108,32)}[key]
            v=color(c)*grey(.82+.21*np.sin(t*21.)*np.cos(r*13.4)+.09*np.cos(x*63.)+.06*np.sin(y*121.))
            v+=grey(63.*clamp(1.-np.abs(x+y*.41-.5)*8)+24.*np.cos(r*89.))
            v=fade(v,color((36,39,39)),clamp((r-.877)*10.))
            v=fade(v,color((225,220,192)),clamp(1.-np.abs(r-.87)*32.))
        p.pixels(v)
        p.mottle(.61,.39,.5,.89,.06)
    p.new('slit')
    x,y=p.grid();u=x/p.w;t=y/p.h
    r=clamp(.43-.38*t+.22*np.sin(u*3.1)+.26*np.cos(t*5.2))
    sky=rgb((26,41,46),(90,146,153),r)
    v=fade(sky,color((179,99,66)),clamp(1.71*u-.661)*clamp(1.-t*.87))
    v+=grey(clamp(1.-np.abs(u+t*.17-.376)*29)*32.)
    v=fade(v,color((13,25,31)),clamp((t-.34-u*.05-p.noise(4,51)*.013)*10.))
    p.pixels(v)
    p.mottle(.59,.43,.69,.91,.11)

def signs(p):
    chalk='#d5d3b5'
    p.new('platoon','#575946')
    p.txt((13,9,221,102),'291',chalk,0,stencil=True,tracking=19)
    weather(p,.77,1.27)
    p.new('unit','#474c3f')
    d=p.d
    d.polygon(((21,16),(111,16),(111,75),(66,110),(21,75)),fill='#bfc0a4',outline='#393e35',width=4)
    d.polygon(((28,24),(103,24),(103,71),(65,102),(28,71)),fill='#505744')
    d.polygon(((32,74),(53,44),(58,53),(71,31),(97,76),(74,65),(65,80),(56,67)),fill='#d5d0ae')
    p.txt((118,33,116,41),'C 74',chalk,1,tracking=8)
    p.txt((127,84,96,11),'4   FIELD',chalk,2)
    weather(p,.73,1.6)
    p.new('hull','#292d29')
    p.d.rectangle((3,4,p.w-4,p.h-5),outline='#a3a18a',width=3)
    p.txt((32,23,313,78),'41  BK  72','#dfdcc8',1,tracking=9)
    for s in (-1,1):
        p.screw(188+165*s,17,5);p.screw(188+165*s,105,5)
    weather(p,.67,.91)
    p.new('chev','#5d604c')
    for offset in (-9,21):
        p.line((11,76+offset,59,39+offset,106,76+offset),'#c9c3a9',12)
    weather(p,.88,2.1,False)
    p.new('weight','#c3ab5c')
    p.d.ellipse((4,4,p.w-4,p.h-4),outline='#373a2e',width=5)
    p.txt((24,36,73,53),'68','#38372f',1)
    weather(p,.74,1.11,False)
    p.new('plate','#a8aba0')
    p.d.rectangle((2,2,p.w-3,p.h-4),outline='#2b2e2a',width=4)
    p.txt((22,13,203,21),'CAIRN  /  R4','#1a221e',1,tracking=18)
    p.txt((31,42,189,11),'INSPECTION     48   0110','#243024',4)
    p.code(42,64,158,29,'#30342d')
    for x in (11,p.w-11):
        for y in (11,p.h-11):p.screw(x,y,3)
    weather(p,.51,.34)
    p.new('watch','#dad3bd')
    p.d.rectangle((0,0,p.w-1,31),fill='#a75b2e')
    p.txt((17,7,213,18),'CAUTION','#faf3cb',3,tracking=21)
    p.txt((12,45,226,21),'KEEP  CLEAR','#292f30',1)
    p.txt((12,76,220,21),'MOVING  ASSEMBLY','#292f30',2)
    weather(p,.57,.53)
    p.new('hood','#4b4d40')
    p.txt((13,23,221,32),'DO NOT STEP','#d1c7a8',2,stencil=True,tracking=8)
    p.line((21,68,227,68),'#ac9d80',2)
    p.txt((32,81,182,14),'SERVICE UNIT ONLY','#d6d3bb',4)
    weather(p,.73,1.4)

INK='#162121'
LIGHT='#c7ebbd'
PUMPKIN='#eca55c'
WHITE='#dddcc3'
def instruments(p):
    for key in ('heading','motion'):
        p.new(key,INK)
        d=p.d;w=p.w;c=w*.5
        for radius,col,line in ((248,'#48605a',3),(243,'#84aa98',2),(231,'#557064',2),(124,'#4c6357',3)):
            d.ellipse((c-radius,c-radius,c+radius,c+radius),outline=col,width=line)
        def x(r,a):return c+sin(a)*r
        def y(r,a):return c-cos(a)*r
        if key=='heading':
            for j in range(72):
                a=tau*j/72;major=j%6==0
                col=PUMPKIN if j==0 else LIGHT
                lo=194 if major else (210 if j%2==0 else 218)
                p.line((x(lo,a),y(lo,a),x(228,a),y(228,a)),col,6 if major else 3)
                if major:
                    v=round(j*.5)
                    text={0:'N',9:'E',18:'S',27:'W'}.get(v,str(v))
                    f=ImageFont.truetype(str(FONT/FONTS[1]),44 if v%9==0 else 36)
                    mask=Image.new('L',(88,64))
                    ImageDraw.Draw(mask).text((44,32),text,font=f,anchor='mm',fill=255)
                    mask=mask.rotate(-360*j/72,Image.Resampling.BICUBIC)
                    left=round(x(165,a))-44;top=round(y(165,a))-32
                    p.image.paste(col,(left,top,left+88,top+64),mask)
            for i in range(4):
                a=i*pi*.5
                d.ellipse((x(102,a)-4,y(102,a)-4,x(102,a)+4,y(102,a)+4),fill='#638475')
        else:
            d.arc((c-234,c-234,c+234,c+234),-3,26,fill=PUMPKIN,width=12)
            for j in range(41):
                a=math.radians(-115.+230.*j/40.);major=j%5==0
                col=PUMPKIN if j>=35 else LIGHT
                p.line((x(196 if major else 214,a),y(196 if major else 214,a),x(228,a),y(228,a)),col,6 if major else 3)
                if major:
                    f=ImageFont.truetype(str(FONT/FONTS[1]),45)
                    d.text((x(164,a),y(164,a)),str(2*j),font=f,anchor='mm',fill=col)
            p.txt((178,303,145,41),'km/h',LIGHT,1)
            p.txt((152,381,194,23),'TRACK  SPEED','#879f8c',2)
            p.line((161,362,343,362),'#638375',2)
        p.mottle(.27,.16,.41,.83)
    p.new('ready',INK)
    p.d.rectangle((7,8,p.w-8,p.h-9),outline='#527868',width=4)
    p.txt((34,26,244,36),'STABILIZER',LIGHT,0,tracking=9)
    p.line((31,79,475,79),'#709078',3)
    p.txt((32,101,179,93),'ON',LIGHT,1)
    p.txt((324,31,141,29),'SYS   3',PUMPKIN,4)
    p.txt((261,102,194,41),'DAY',PUMPKIN,1)
    p.txt((264,173,191,28),'PRIMARY',LIGHT,2)
    p.line((248,96,248,207),'#5f9474',4)
    for i in range(7):p.d.rectangle((28+i*29,212,51+i*29,223),fill=LIGHT)
    p.mottle(.34,.21,.76,.9)
    p.new('status','#1b2425')
    p.txt((29,27,201,38),'FIRE CTRL',LIGHT,2)
    p.line((29,83,461,83),'#495e58',3)
    p.txt((23,109,282,76),'READY',LIGHT,0,tracking=12)
    p.txt((336,119,124,57),'A1',PUMPKIN,1)
    p.txt((312,26,149,43),'BUS  4',PUMPKIN,2)
    p.txt((34,212,381,17),'REMOTE   /   DRIVE  LINK','#91b594',4)
    p.mottle(.35,.17,.69,.94)
    p.new('trim','#3d4546')
    d=p.d
    d.rounded_rectangle((4,4,p.w-5,p.h-4),18,outline='#acb2a1',width=3)
    for x0 in (19,p.w-19):
        for y0 in (19,p.h-19):p.screw(x0,y0,7)
    p.txt((68,22,360,38),'PERISCOPE  /  M17',WHITE,1,tracking=11)
    p.line((28,76,468,76),'#a2aea3',3)
    for i,t in enumerate(('BRIGHT','SCALE','MODE')):
        x0=38+152*i
        p.txt((x0,103,114,26),t,WHITE,2,tracking=5)
        for j in range(8):
            x=x0+3+j*15
            p.line((x,151,x,165 if j%3 else 174),'#b2beaf',3)
    p.txt((149,204,205,16),'VAR    01-8A-46','#b7beaf',4)
    p.mottle(.74,.61,.41)
    p.new('bank','#343d3a')
    p.d.rounded_rectangle((4,4,p.w-5,p.h-5),11,outline='#7e8d81',width=4)
    for row,text in enumerate(('RETICLE   /   WHITE','GAIN','MODE   /   DAY')):
        y=25+row*71
        p.txt((26,y,278 if row!=1 else 112,28),text,WHITE,2)
        p.line((27,y+37,463,y+37),'#768779',2)
        for i in range(6):
            x=321+i*24
            p.line((x,y+11,x,y+22),'#9ead9d',4)
        p.d.ellipse((463,y+4,481,y+21),fill=LIGHT if row!=1 else PUMPKIN)
    p.mottle(.65,.49,.59)

def build():
    p=Page()
    hull(p);rollers(p);textiles(p);glass(p);signs(p);instruments(p)
    p.export('MotTank')
if __name__=='__main__':build()
