"""Original paint, glass, running gear, lamps and local service liveries."""
from sheet import rect,REGIONS
from atlas import Page,FONT,FONTS
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import random,math,numpy as np
from math import pi,tau,sin,cos
rect('lacquer',0,0,512,512)
rect('defrost',512,0,512,512)
rect('shatter',1024,0,512,512)
rect('scorch',1536,0,384,512)
rect('rubstrip',1920,0,64,512)
rect('beltline',1984,64,64,448)
rect('sidewall',0,512,384,384)
rect('radial',384,512,256,384)
rect('hub',640,512,256,256)
rect('park',640,768,256,128)
rect('projector',896,512,384,192)
rect('tailamp',896,704,384,192)
rect('halogen',1280,512,384,192)
rect('rearcomb',1280,704,384,192)
rect('matrix',1664,512,384,384)
for i in range(16):rect('local'+str(i),256*(i%8),896+64*(i//8),256,64)
rect('passenger',0,1024,512,384)
rect('locker',512,1024,384,384)
rect('pump',896,1024,256,384)
rect('oblique',1152,1024,384,384)
rect('cloth',1536,1024,384,384)
for i,name in enumerate(('ambercap','tailcap','clearcap','impact')):
    rect(name,1920,1024+128*i,128,128)
for i in range(3):rect('terminus'+str(i),384*i,1408,384,128)
rect('local16',1152,1408,256,64)
rect('local17',1152,1472,256,64)
rect('permit',1408,1408,128,128)
rect('rescue',1536,1408,384,128)
rect('roadgrime',0,1536,512,512)
rect('courier',512,1536,384,256)
rect('utility',512,1792,384,256)
rect('squad',896,1536,256,256)
rect('corroded',896,1792,256,256)
rect('transit',1152,1536,384,256)
rect('responder',1152,1792,384,256)
rect('shuttered',1536,1536,384,256)
rect('reflect',1536,1792,384,256)
rect('step',1920,1536,128,256)
rect('sticker',1920,1792,128,256)

def clip(a):return np.clip(a,0.,1.)
def blend(a,b,t):return a+(b-a)*t
def field(x):return np.asarray(x)[...,None]
def rgb(v):return np.array(v,dtype='f')
def layers(p):
    for key in ('lacquer','roadgrime'):
        p.new(key,'#f1f0ee')
        x,y=p.grid();w=p.w;h=p.h
        a=clip((y/h-.55)*2.1)*(.92 if key=='roadgrime' else .51)
        cloud=p.noise(34)*.53+p.noise(8)*.21+p.noise(3)*.22
        speck=clip((p.noise()+p.noise(2)*.49+p.noise(5)*.11-1.6)*2.)
        wash=np.abs(p.noise(4,91)+p.noise(13,144)*.94)
        t=clip(a*(.83+cloud+wash*.39)+speck*(a*1.35+.011))
        c=blend(p.array(),rgb((163,146,124)),field(t))
        c-=field(speck*t*27+wash*1.4)
        c+=field(cloud*7)
        p.pixels(c)
        p.mottle(.56,.35 if key=='roadgrime' else .13,0,1.04,.024)
    p.new('scorch','#514038')
    x,y=p.grid();impact=p.noise(101)*.49+p.noise(34)*.43+p.noise(8)*.27+p.noise(3)*.16+p.noise()*.12
    rust=clip((impact+.62)*1.8)
    bare=clip((impact-.45)*2.17)
    metal=blend(rgb((57,61,65)),rgb((112,84,66)),field(rust))
    metal=blend(metal,rgb((155,144,131)),field(bare))
    highlights=clip(1.-np.abs(impact-.42)*18.)
    ash=clip(.31+p.noise(59)*.37+p.noise(9)*.14+p.noise(2)*.073)
    p.pixels(blend(metal,rgb((46,45,43)),field(ash))+field(highlights)*19)
    p.mottle(1.43,2.1,.16,1.27,.64)
    p.new('rubstrip','#c9cbc9')
    x,y=p.grid()
    p.pixels(p.array()+field((np.cos(.235*x)*18+np.sin(.57*x)*8+p.noise(3,72)*7)))
    p.mottle(.59,.43,.33)
    p.new('beltline','#dbdcd0')
    x,y=p.grid()
    p.pixels(p.array()+field(31*np.cos(.44*x)+7*np.cos(1.82*x)+p.noise(2,106)*5))
    p.mottle(.42,.27,.12)
def dirty_glass(p):
    x,y=p.grid();u=x/p.w;v=y/p.h
    line=.34+.14*u+.046*np.sin(6*u)+.021*np.sin(13*u)
    locus=line+p.noise(16,123)*.012+p.noise(3,69)*.006
    horizon=clip((v-locus)*12+.5)
    air=blend(rgb((29,44,55)),rgb((116,143,158)),field(clip(v*2.9)))
    base=blend(rgb((43,52,55)),rgb((20,30,35)),field(clip((v-.41)*2)))
    sky=blend(air,base,field(horizon))
    ridge=clip((v-locus-.06)*14)*clip((.48+p.noise(53,106)*.05-v)*8)
    sky+=field(12*ridge)
    # Thin interior silhouettes under the reflected sky.
    shade=clip(1.-((x-p.w*.27)/(p.w*.21))**4)*clip((v-.46)*16)
    shade+=clip(1.-((x-p.w*.76)/(p.w*.19))**6)*clip((v-.51)*21)
    sky-=field(9*shade)
    glint=clip(p.noise(3,74)+p.noise(13,116)-.72)
    rain=clip((p.noise()+p.noise(2)*.44-1.99)*3.2)
    value=sky+field(p.noise(111)*5+p.noise(29)*2+rain*20+glint*3)
    p.pixels(value)
def cracks(p,c,scale):
    x,y=c
    def path(a,span,count,bright,weight=1):
        ps=[c]
        for j in range(1,count+1):
            t=a+random.uniform(-.082,.082)*(1.-.6*j/count)
            dx=span*j/count
            ps.append((x+dx*cos(t),y+dx*sin(t)))
        for u,v in zip(ps,ps[1:]):
            p.line((u,v),bright,weight)
            if random.random()>.63:
                ta=a+random.uniform(-.86,.89);d=span*random.uniform(.04,.18)
                p.line((u,(u[0]+d*cos(ta),u[1]+d*sin(ta))),'#738484',1)
        return ps
    strands=[]
    for i in range(18):
        t=tau*(i+random.uniform(-.23,.23))/18
        m=scale*random.uniform(.39,1.26)
        strands.append(path(t,m,13,random.choice(('#617277','#9bafad','#9fabad','#465554'))))
    for j in range(8):
        r=scale*.017*pow(1.54,j)
        pts=[]
        for i in range(18):
            a=tau*i/18;t=r*random.uniform(.78,1.21)
            pts.append((x+t*cos(a),y+t*sin(a)))
        for i in range(18):
            if random.random()>.12+j*.077:p.line((pts[i],pts[i-1]),random.choice(('#a8b7b3','#829392','#64777c')))
    for i in range(93):
        t=scale*random.random()**3*.139;a=random.random()*tau
        px=x+t*cos(a);py=y+t*sin(a)
        p.line((px,py,px+random.randint(-4,4),py+random.randint(-3,3)),'#95a9a9',2)
    r=scale*.025
    p.d.ellipse((x-r,y-r,x+r,y+r),fill='#192225')
def glazing(p):
    for key in ('defrost','shatter','passenger'):
        p.new(key)
        dirty_glass(p)
        if key=='shatter':
            cracks(p,(156,257),224);cracks(p,(319,204),166)
            cracks(p,(368,396),119)
        if key=='passenger':
            for j in range(3):
                x=j*181+31
                p.d.rounded_rectangle((x,179,x+128,411),23,fill='#1c272d')
                p.d.rounded_rectangle((x+2,181,x+124,208),14,fill='#26323a')
                p.d.rounded_rectangle((x+25,188,x+91,201),5,fill='#161d22')
            p.d.rectangle((299,0,304,285),fill='#4c5751')
            p.d.line((302,0,302,291),fill='#746e54',width=2)
            p.line((0,229,504,229),'#605f4a',6)
        p.mottle(.44,.16,.47,1.01,.12)
    p.new('impact','#eee8de')
    x,y=p.grid()
    r=np.hypot(x-60,y-59)+p.noise(8)*3+p.noise(2)*1.8
    a=1.-clip((r-35)/22)
    v=blend(p.array(),rgb((40,41,38)),field(a))
    b=clip((41-r)/4)*clip((r-26)/7)
    v=blend(v,rgb((170,158,126)),field(b))
    v[r<21]=[15,18,18]
    p.pixels(v);p.mottle(.84,2,.07)
def tires(p):
    p.new('radial','#bab6ac')
    w,h=p.w,p.h
    for i in range(-1,15):
        for j in range(-1,7):
            x=j*49;y=i*29+(j%2)*14
            bend=11 if j<2 else -8
            pts=[(x,y),(x+31,y+bend*.71),(x+43,y+bend),(x+44,y+22+bend),(x,y+22)]
            p.d.polygon(pts,fill='#969489')
            p.line((x,y+22,x+45,y+22+bend),'#d0cdc1',3)
            p.line((x,y+3,x+45,y+3+bend),'#555751',5)
            p.line((x,y+17,x+21,y+12+bend*.32,x+31,y+16+bend*.48),'#626660',2)
    for x in range(-2,w,49):p.line((x,0,x,h),'#4e4f4a',5)
    p.mottle(1.18,.83,.31,1.17,.54)
    p.new('sidewall','#c6c2b9')
    c=p.w*.5;d=p.d
    def ring(r,col,w):d.ellipse((c-r,c-r,c+r,c+r),outline=col,width=w)
    for r in (113,121,127,137,168,173,181):
        ring(r,'#82837b',2);ring(r-2,'#d9d4c7',1)
    for i in range(118):
        a=tau*i/118
        p.line((c+171*cos(a),c+171*sin(a),c+184*cos(a),c+184*sin(a)),'#74736c',2)
    face=ImageFont.truetype(str(FONT/FONTS[1]),18)
    for text,angle in (('T R A M O N T A',-90),('R A D I A L',90),('M + S',180),('A / T',0)):
        for i,ch in enumerate(text):
            u=angle+(i-(len(text)-1)*.5)*5.7
            t=math.radians(u)
            x=round(c+152*cos(t))-13;y=round(c+152*sin(t))-13
            mask=Image.new('L',(26,26));ImageDraw.Draw(mask).text((13,13),ch,font=face,fill=255,anchor='mm')
            mask=mask.rotate(-u-90,Image.Resampling.BICUBIC)
            for dy,col in ((2,'#66655f'),(0,'#e1ddcf')):
                p.image.paste(col,(x,y+dy,x+26,y+26+dy),mask)
    p.mottle(1.04,.61,.41,1.21,.43)
    for key in ('hub','corroded'):
        p.new(key)
        d=p.d;c=p.w*.5;x,y=p.grid()
        r=np.hypot(x-c,y-c);t=np.arctan2(y-c,x-c)
        q=186+28*np.sin(t+.3)+27*np.sin(t*2.3)*np.cos(r*.03)+14*np.sin(r*.11)
        p.pixels(rgb((.985,1.,1.02))*field(q))
        d=p.d
        for radius in (118,102,76,58,27):
            ring(radius,'#77796e',4);ring(radius-4,'#dbdbd1',2)
        for i in range(12):
            u=i*tau/12
            x=c+83*cos(u);y=c+83*sin(u)
            d.ellipse((x-14,y-14,x+14,y+14),fill='#4c504e',outline='#e3e1d7',width=2)
            d.ellipse((x-10,y-9,x+9,y+10),fill='#212628')
        for i in range(6):
            u=i*tau/6
            p.screw(c+44*cos(u),c+44*sin(u),7,True)
        if key=='corroded':
            a=clip(.55+p.noise(32)*.37+p.noise(8)*.29+p.noise(2)*.18)
            p.pixels(blend(p.array()*.56,rgb((103,68,46)),field(a*.65)))
            p.mottle(1.71,2,.68,1.47,1.2)
        else:p.mottle(.86,.67,.67)
def lenses(p):
    for key,col,bevel in (('tailcap',(155,30,24),'#7e2120'),('ambercap',(197,95,21),'#a34d12'),('clearcap',(168,181,183),'#686f72')):
        p.new(key)
        x,y=p.grid();v=np.hypot(x-61,y-61)
        value=1.+.22*np.sin(v*1.49)+.13*np.cos(y*2.1)*np.sin(x*1.7)
        value+=.24*np.exp(-((y-28)/8)**2)
        p.pixels(rgb(col)*field(value));p.d.ellipse((3,3,118,118),outline=bevel,width=6)
        p.mottle(.49,.13,.5)
    for key in ('projector','halogen','tailamp','rearcomb'):
        p.new(key)
        w,h=p.w,p.h;x,y=p.grid()
        t=y/h;u=x/w
        white=np.ones((h,w,3))*rgb((176,182,179))
        q=.48+.34*np.cos(t*10)+.14*np.sin(t*31)+.17*np.sin(127*t)+.06*np.cos(149*u)
        if key in ('tailamp','rearcomb'):
            q=.74+.11*np.sin(189*u)*np.cos(92*t)+.14*np.cos(51*t)+.16*np.sin(t*7)
            c=rgb((177,37,29))*field(q)
            p.pixels(c)
            for j in range(3):
                y=23+j*41
                p.d.rounded_rectangle((25,y,289,y+21),7,fill='#bb241e',outline='#741010',width=2)
                p.line((34,y+4,267,y+4),'#f25938',4)
            if key=='tailamp':
                p.line((21,156,297,156,340,36),'#ef452b',11)
                p.line((19,141,288,141,327,36),'#902318',6)
            else:
                p.d.rectangle((271,22,360,144),fill='#afc4ce')
                for i in range(7):p.line((278,26+i*19,355,26+i*19),'#707877',5)
                for j in range(4):p.line((281+j*22,23,281+j*22,144),'#f1dfd3',2)
        else:
            c=white*field(q)
            p.pixels(c)
            for i,cx in enumerate((99,242)):
                cy=88
                for r,col in ((69,'#21292e'),(65,'#d4d7d1'),(59,'#727a7e'),(51,'#293948'),(39,'#9aa5a3'),(35,'#253039')):
                    p.d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=col)
                for j in range(8):
                    p.d.arc((cx-60+j,cy-59+j,cx+60-j,cy+60-j),14,159,fill='#e8dfd1',width=2)
                    p.d.arc((cx-33+j,cy-34+j,cx+33-j,cy+35-j),213,291,fill='#677a86',width=2)
                p.d.ellipse((cx-25,cy-24,cx-3,cy-13),fill='#eaf4f5')
                p.d.ellipse((cx+8,cy-19,cx+11,cy-15),fill='#d3e2e4')
            if key=='projector':
                for i in range(6):p.d.rounded_rectangle((19+i*46,157,58+i*46,164),3,fill='#d5ecf1')
                p.line((83,13,304,13,325,107),'#cfedf3',8)
            else:
                for i in range(23):p.line((13+i*14,19,13+i*14,151),'#a8b7b7',1)
            p.d.polygon(((327,17),(367,21),(363,153),(318,144),(334,81)),fill='#b46d32')
            for i in range(8):p.line((336,21+i*15,362,26+i*15),'#e69549',3)
        p.mottle(.51,.29,.62,.94,.13)
def fittings(p):
    p.new('matrix','#353b3c');d=p.d
    for j in range(35):
        for i in range(25):
            x=i*16+(j%2)*8;y=j*11
            pts=[(x+7*cos(k*tau/6),y+5.9*sin(k*tau/6)) for k in range(6)]
            d.polygon(pts,fill='#151a1c')
            p.line(pts[:4],'#5d6363',2)
    p.mottle(.61,.49,.64)
    p.new('locker','#c8cfcd')
    for j in range(27):
        y=j*15
        p.line((0,y,p.w-1,y),'#555c60',2);p.line((0,y+3,p.w-1,y+3),'#9fa9aa',2)
        p.line((0,y+5,p.w-1,y+5),'#faf9f2',3)
    p.mottle(.87,.75,.73,1.08,.54)
    p.new('shuttered','#d2d7d1')
    for i in range(10):
        x=i*38+6
        p.d.rounded_rectangle((x,4,x+21,p.h-5),8,outline='#acb6b2',width=4)
        p.line((x+4,11,x+4,p.h-14),'#f8f6ec',4)
    p.mottle(.81,.8,.29,1.28,.39)
    p.new('pump','#46535b');d=p.d
    d.rectangle((4,4,p.w-6,p.h-6),outline='#a7afad',width=3)
    p.txt((24,16,201,23),'PUMP   •   48','#e7e8d9',2,tracking=15)
    for i in (-1,1):
        cx=p.w//2+59*i;cy=113
        for r,col in ((53,'#24292c'),(50,'#c2cac9'),(46,'#121719'),(41,'#eeeeea')):
            d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=col)
        for k in range(24):
            u=(k-2)*tau/30
            p.line((cx+32*cos(u),cy+32*sin(u),cx+39*cos(u),cy+39*sin(u)),'#343c3d',2)
        p.line((cx-21,cy-26,cx+3,cy+4),'#aa3017',3)
        p.txt((cx-21,cy+12,42,12),'BAR','#333b3d',1)
        for k in range(3):
            y=188+31*k
            d.rectangle((cx-29,y,cx+30,y+22),fill='#242d2b')
            p.txt((cx-21,y+5,43,12),('FLOW','FILL','OIL')[k],'#eeeac2',2)
            d.ellipse((cx+32,y+4,cx+46,y+18),fill='#4c9e74' if k else '#bf4031')
        d.ellipse((cx-37,287,cx+37,359),fill='#1d2626',outline='#929da1',width=5)
        d.ellipse((cx-23,300,cx+23,346),fill='#414b4a',outline='#aeb5b0',width=3)
    p.mottle(.78,.32,.72,.92,.35)
    p.new('cloth','#cecdc4')
    x,y=p.grid()
    p.pixels(p.array()+field(np.cos(x*2.35)*11+np.sin(y*1.76)*12+8*np.sin(x*.17)))
    for i in range(5):
        cx=21+84*i
        p.line((cx,0,cx,p.h),'#8f928c',7)
        p.line((cx+3,0,cx+3,p.h),'#e2e4d7',2)
        for j in range(40):
            y=j*10
            p.line((cx-5,y,cx-5,y+5),'#f7f5e5',2)
    p.mottle(.81,.26,.7,1.67,.67)
    p.new('oblique','#c3c4bc')
    x,y=p.grid();w,h=p.w,p.h
    r=.39*np.sin(x*.078)+.29*np.cos(y*.169+x*.017)+p.noise(58)*.6
    p.pixels(p.array()+field(36*r+p.noise(6)*7))
    p.mottle(1.38,1.4,.74,1.16,.83)
    p.new('step','#5c6568')
    for i in range(11):
        for j in range(17):
            x=i*13+2;y=j*16
            p.d.ellipse((x-4,y-8,x+4,y+3),fill='#131719',outline='#c0cbc7')
    p.mottle(.88,.96,.53)
    p.new('park','#b7b9ac')
    p.d.rectangle((9,6,p.w-9,p.h-8),fill='#253337',outline='#dbd5b9',width=3)
    p.txt((26,23,197,58),'P - 16','#e6e9d8',1)
    p.txt((24,89,201,12),'TALOS  RESIDENT','#aab8a7',4)
    p.mottle(.74,.49,.51)
    p.new('permit','#e1e3d5')
    p.d.ellipse((8,8,113,113),fill='#548985',outline='#162a2c',width=3)
    p.d.ellipse((19,19,102,102),outline='#e3e1ce',width=4)
    p.txt((31,34,59,39),'26','#f4f3d9',3)
    p.txt((43,76,34,12),'TS','#f4f3d9',4)
    p.mottle(.51,.43,.27)
    p.new('sticker','#cbcac0')
    p.d.rectangle((3,4,117,244),outline='#1c272d',width=4)
    p.d.rectangle((9,9,112,64),fill='#c39a44')
    p.txt((16,21,92,27),'CHECK','#1d2b30',2)
    p.rows(12,75,92,10,7,'#374041')
    p.code(16,190,88,37,'#1b2122')
    p.mottle(.68,.21,.6)
def identities(p):
    numbers=['713 AH','648 NT','820 LC','426 VL','953 AT','365 KR','841 RM','769 PC','420 TG',
             '394 BR','197 LF','525 MG','806 SK','751 PF','898 BB','03 FR','09 FR','46 FR']
    for i,text in enumerate(numbers):
        p.new('local'+str(i),'#efefdd')
        p.d.rectangle((1,1,p.w-2,p.h-2),outline='#2d3132',width=3)
        p.d.rectangle((4,4,31,p.h-3),fill='#244679')
        p.txt((7,32,21,12),'TS','#e6edee',2)
        p.d.ellipse((11,9,23,22),fill='#e8b65b')
        p.txt((41,9,191,37),('7' if i>14 else 'T')+' '+text,'#191e22',1,tracking=17)
        p.d.ellipse((201,3,206,8),fill='#343839')
        p.d.ellipse((55,3,60,8),fill='#343839')
        p.mottle(.84 if i%3!=2 else 1.53,.39,.39,1,.41 if i%3!=2 else .96)
    for i,(tag,route) in enumerate((('17','VEGA FIELD'),('08','MARINA'),('N4','TERMINAL'))):
        p.new('terminus'+str(i),'#151c1c')
        p.txt((12,14,70,91),tag,'#ffb541',0)
        p.txt((95,22,270,57),route,'#efb148',2,tracking=7)
        p.txt((97,85,257,19),'VIA   CENTRAL   SQUARE','#edaa3e',4)
        for x in range(1,p.w,5):p.line((x,0,x,p.h),'#1d2623',1)
        for y in range(1,p.h,5):p.line((0,y,p.w,y),'#20241f',1)
        p.mottle(.29,.11,.44)
    p.new('courier','#ebebdf');d=p.d
    d.polygon(((0,37),(146,37),(59,147),(0,147)),fill='#295564')
    d.polygon(((156,37),(212,37),(125,147),(69,147)),fill='#d68831')
    p.txt((144,77,211,69),'RIVA','#284451',3,tracking=11)
    p.txt((20,168,329,32),'ISLAND  PARCELS','#344c55',2,tracking=25)
    p.mottle(.58,.47,.29)
    p.new('utility','#ddac3b');d=p.d
    d.polygon(((10,39),(130,39),(89,92),(132,92),(15,206),(51,114),(14,114)),fill='#2b373d')
    p.txt((132,46,224,53),'TALOS','#2a373a',3,tracking=7)
    p.txt((135,111,217,43),'ELECTRIC','#2a373a',1)
    p.txt((145,169,196,26),'FIELD   SERVICES','#2a373a',4)
    p.mottle(.78,.61,.23)
    p.new('squad','#a93221');d=p.d;c=p.w*.5
    for n,r,col in ((13,118,'#e1cc88'),(13,107,'#413530'),(11,95,'#ddc47a'),(9,86,'#8e3023')):
        d.polygon([(c+r*sin(tau*i/n),c-r*cos(tau*i/n))for i in range(n)],fill=col)
    p.txt((72,66,103,23),'TALOS','#e7e3c3',2)
    p.txt((62,102,124,39),'112','#f5e9ba',3)
    p.txt((65,152,119,23),'RESCUE','#ede3b9',2)
    p.mottle(.72,.58,.21)
    p.new('rescue','#e5e6d6')
    p.txt((13,13,351,63),'RESCUE','#a82e23',3,tracking=12)
    p.txt((16,85,344,18),'FIRE   AND   EMERGENCY','#303d3b',4)
    p.mottle(.59,.53,.19)
    p.new('transit','#e3ded0');d=p.d
    d.rounded_rectangle((17,33,133,208),47,fill='#336461')
    for y in (71,105,144):p.line((43,y,108,y),'#e5e6d4',13)
    p.txt((147,56,214,56),'TALOS','#263f4a',2,tracking=16)
    p.txt((148,125,214,43),'TRANSIT','#33535a',2,tracking=9)
    p.mottle(.64,.37,.31)
    p.new('responder','#434933')
    d=p.d
    for radius,half,col in ((105,34,'#ebe9da'),(98,28,'#157887')):
        for i in range(3):
            u=tau*i/6
            d.polygon([(108+sin(u)*radius*s+cos(u)*half*t,121+cos(u)*radius*s-sin(u)*half*t)
                       for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))],fill=col)
    p.line((108,46,108,193),'#e6e5d7',7)
    d.ellipse((101,39,115,53),fill='#e6e5d7')
    for i in range(76):
        q=i*.154+pi*.91;r=(i+1)*.154+pi*.91
        col='#e6e5d7' if cos(q)>-.37 else '#ddddc7'
        if abs(sin(q))<.32 and cos(q)<0:continue
        p.line((108+17*sin(q),64+i*1.52,108+17*sin(r),65.52+i*1.52),col,6)
    d.ellipse((99,57,119,68),fill='#e6e5d7')
    p.txt((214,48,145,35),'MED  07','#e8e4ce',2)
    p.line((213,94,359,94),'#bbbf5f',4)
    p.txt((210,110,153,31),'AMBULANCE','#f5f1d7',1)
    p.txt((220,156,135,18),'F I E L D   U N I T','#d9d9c7',1)
    p.mottle(.67,.44,.27,1.04,.23)
    p.new('reflect','#d0321d')
    w=p.w;h=p.h
    for i in range(-2,9):
        x=i*84
        p.d.polygon(((x,0),(x+40,0),(x-84,h),(x-124,h)),fill='#e2d868')
    p.mottle(.77,.51,.28,1.26,.56)
def build():
    p=Page()
    layers(p);glazing(p);tires(p);lenses(p);fittings(p);identities(p)
    p.export('MotCivil')
if __name__=='__main__':build()
