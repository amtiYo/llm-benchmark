"""Original coated steel, laminated polymer, utility labels and instruments for Q7."""
from pathlib import Path
from math import *
import os,random,sys
import numpy as np
from PIL import Image,ImageFont,ImageDraw,ImageFilter
from atlas import FONT,FONTS,Page,HERE,DEST
from sheet import rect
from scipy.ndimage import gaussian_filter
rect('qplate',0,0,768,384)
rect('qpaint',768,0,512,384)
rect('qpoly',1280,0,512,384)
rect('qpipe',1792,64,256,320)
for i,n in enumerate(('qtire','qtach','qrose')):rect(n,i*512,384,512,512)
rect('qseat',1536,384,512,256)
rect('qcloth',1536,640,512,256)
rect('qlcd',0,896,448,384)
for i in range(10):rect('q%d'%i,448+160*(i%5),896+192*(i//5),160,192)
for i,n in enumerate(('qgrip','qstep')):rect(n,1248,896+192*i,320,192)
for i,n in enumerate(('qgrill','qheat')):rect(n,1568,896+192*i,480,192)
for i,n in enumerate(('qfront','qrear')):rect(n,0,1280+192*i,512,192)
for i,n in enumerate(('qbrake','qscorch','qdirt')):rect(n,512+384*i,1280,384,384)
for i,n in enumerate(('qpatch','qangle')):rect(n,1664,1280+192*i,384,192)
for i,n in enumerate(('qtype','qserial','qwarn','qrange','qleft','qright','qrack','qfuel',
                      'qdelta','qwarn2','qhelm','qside','qflash','qtow','qpressure','qboot')):
    rect(n,256*(i%8),1664+192*(i//8),256,192)

BLACK='#0d1010';CARB='#141917';DUSK='#1a201e';GREY='#39413d';ALLOY='#777e75'
CREAM='#dfdfcc';CHALK='#c7c9b8';GOLD='#ecae49';FIRE='#ee6e3c';RED='#cc4736'
AQUA='#86d6bc';LCD='#bfdecb';GREEN='#79d393';BLUE='#9dc5c7';SUN='#ffc96e'
PINE='#343c2d';OLIVE='#565d45';FAWN='#c4b38d'
def grey(a):return np.asarray(a,dtype='f')[...,None]
def v(a):return np.asarray(a,dtype='f')
def sat(a):return np.clip(a,0.,1.)
def blend(a,b,t):return v(a)+(v(b)-v(a))*grey(sat(t))
def relief(p):return .62*p.noise(61)+.36*p.noise(14)+.24*p.noise(4)+.12*p.noise()
def soil(p,material):
    x,y=p.grid()
    w=p.w;h=p.h
    r=relief(p);fine=p.noise();chip=p.noise(2)
    if material=='qplate':
        # Faded tactical green, a few low-contrast sprayed patches under the mud.
        q=blend((91.,98.,72.),(126.,130.,94.),.53+.21*r+.12*p.noise(127))
        blobs=p.noise(137,73)+.21*p.noise(41)+.018*fine
        q=blend(q,(61.,69.,55.),sat((blobs-.69)*7.)*.48)
        q=blend(q,(144.,135.,107.),sat((-blobs-.89)*9.)*.33)
        flake=sat(.62*chip+.38*fine+.21*r-1.6)
        q=blend(q,(187.,178.,151.),flake*.61)
        strength=1.
    elif material=='qpaint':
        q=p.array()+grey(6.7*r+3.*p.noise(5,63))
        strength=.56
    elif material=='qpoly':
        q=p.array()+grey(6.7*r+2.7*np.sin(y*.57+x*.13))
        strength=.74
    elif material=='qpipe':
        q=p.array()+grey(3.1*chip+4.1*r+8.*p.noise(91,3))
        strength=.36
    else:
        q=p.array()+grey(8.*chip+13.*r+6.*fine)
        strength=1.3
    spots=sat(.36*p.noise(4)+.17*chip+.32*p.noise(8,21)+.16*fine-.92)
    dust=sat(r*.43+.48*y/h+.13*x/w-.2+.23*p.noise(6))
    # Mud strikes are elongated behind the wheels with smaller satellite droplets.
    splash=Image.new('L',(w,h))
    dr=ImageDraw.Draw(splash)
    for i in range(round(w*h*.00074*strength)):
        a,b=random.randrange(w),random.randrange(h)
        radius=random.random()**3*6.+.61
        color=random.randint(102,229)
        dr.ellipse((a-radius,b-radius,a+radius,b+radius),fill=color)
        for _ in range(random.randint(4,17)):
            k=random.randrange(8,47)
            x0=a+random.gauss(-k*.33,k*.51)
            y0=b+random.gauss(k*.51,k*.41)
            rad=radius*random.uniform(.13,.41)
            dr.ellipse((x0-rad,y0-rad,x0+rad,y0+rad),fill=color)
    mask=np.asarray(splash.filter(ImageFilter.GaussianBlur(.42)),dtype='f')/255.
    q=blend(q,(168.,136.,99.),sat((.31*dust+.41*spots+.71*mask)*strength))
    q=blend(q,(71.,53.,37.),sat((spots*.45+mask*.46)*strength))
    q+=grey(fine*4.9+chip*2.7+r*5.7)
    p.pixels(q)
    p.mottle(.56,.78,.28,.96,.46)
def weave(p,key):
    p.new(key,'#dad9d1')
    x,y=p.grid()
    if key=='qseat':
        pebble=np.abs(np.sin(.78*x+.46*y)+.73*np.cos(.49*x-.62*y)+p.noise(3)*.65)-.86
        t=np.tanh(pebble*1.41)*12.+np.maximum(0.,-pebble-.44)*-10.
    else:
        t=13.*np.cos(x*2.17)*np.sin(y*1.78)+7.*np.sin(x*1.76+y*.41)+2.7*np.sin(x*.31-y*.21)
    p.pixels(p.array()+grey(t+7.3*relief(p)+5.*p.noise()))
    p.mottle(.68,.37,.31,.81,.39)
def grips(p):
    p.new('qgrip','#8a8b7f')
    for x in range(-120,p.w+80,14):
        for s in (-1,1):
            t=x+s*.61*p.h
            p.line((x,0,t,p.h),'#363a35',5)
            p.line((x+1,0,t+1,p.h),'#55594f',3)
            p.line((x+2,0,t+2,p.h),'#b2b5a7')
    p.mottle(.83,.43,.26,1.3,.19)
    p.new('qstep','#73796e')
    for k in range(10):
        for j in range(10):
            x=k*34+(j%2)*17-13
            y=j*22-4
            p.d.rounded_rectangle((x,y,x+28,y+15),4,fill='#222620',outline='#adb09e',width=2)
            p.line((x+2,y+2,x+26,y+2),'#393d36',2)
            p.line((x+6,y+11,x+22,y+11),'#4d524b',2)
    p.mottle(1.13,.91,.46,1.27,.61)
    p.new('qgrill','#222523')
    for i in range(0,p.w,7):
        p.line((i,0,i,p.h),'#353a37',3)
        p.line((i+1,0,i+1,p.h),'#646959')
    for y in range(0,p.h,18):
        p.line((0,y,p.w,y),'#111916',4)
        p.line((0,y+1,p.w,y+1),'#878778')
    p.mottle(.57,.71,.67,.91,.41)
    p.new('qheat','#91938b')
    for j in range(-1,15):
        for i in range(-1,29):
            x=i*18+(j%2)*9;y=j*15
            p.d.ellipse((x-6,y-5,x+6,y+7),fill='#b5b5a8')
            p.d.ellipse((x-6,y-6,x+6,y+5),fill='#30322e')
            p.d.ellipse((x-6,y-5,x+6,y+3),fill='#141612')
    p.mottle(.71,.63,.36,1.21,.69)
def polar(p,r,t):
    t=radians(t)
    return (p.w*.5+r*sin(t),p.h*.5-r*cos(t))
def disc(p,x,y,r,bg,outline=None,width=1):p.d.ellipse((x-r,y-r,x+r,y+r),fill=bg,outline=outline,width=width)
def tire(p):
    p.new('qtire','#303230')
    w=p.w;c=w*.5
    x,y=p.grid()
    rad=np.sqrt((x-c)**2+(y-c)**2)
    t=np.arctan2(x-c,c-y)
    embossed=4.21*np.cos(rad*1.41)+3.71*np.sin(t*143.)
    grime=sat(.63*relief(p)+.41*p.noise(2)+.16*p.noise()+rad/291.-1.21)
    rgb=blend(p.array()+grey(embossed),(129,111,85),grime*.72)
    p.pixels(rgb)
    for r in (114,122,127,134,141,177,201,211,217,225,230):
        p.d.ellipse((c-r,c-r,c+r,c+r),outline='#212320',width=3)
        p.d.ellipse((c-r+1,c-r,c+r-1,c+r-1),outline='#484941')
    for k in range(96):
        t=k*3.75
        p.line((*polar(p,213,t),*polar(p,231,t+.6)),'#212623',3)
        p.line((*polar(p,213,t+.31),*polar(p,231,t+.86)),'#696a5b',2)
    def arc(word,theta,step,size):
        font=ImageFont.truetype(str(FONT/FONTS[1]),size)
        for i,ch in enumerate(word):
            t=theta+(i-.5*(len(word)-1))*step
            im=Image.new('L',(64,64))
            d=ImageDraw.Draw(im)
            d.text((32,32),ch,font=font,fill=255,anchor='mm')
            im=im.rotate(-t,resample=Image.Resampling.BICUBIC)
            u,v0=polar(p,161,t)
            pos=int(u-32),int(v0-32)
            p.image.paste('#191c19',(pos[0]+1,pos[1]+2,pos[0]+65,pos[1]+66),im)
            p.image.paste('#797a6d',(pos[0],pos[1],pos[0]+64,pos[1]+64),im)
            p.image.paste('#454942',(pos[0]+1,pos[1]+1,pos[0]+65,pos[1]+65),im)
    arc('SERRA   A/T',0.,9.2,38)
    arc('ALL TERRAIN',180.,8.6,29)
    arc('27  11 R14',90.,5.9,19)
    arc('LOW PRESSURE',270.,5.9,18)
    p.mottle(.61,.71,.29,1.12,.34)
    p.new('qbrake','#9ea09b')
    c=p.w*.5
    for r in range(43,192):
        p.d.ellipse((c-r,c-r,c+r,c+r),outline=(t:=random.randrange(118,178),t,t-7))
    for k in range(20):
        for j in range(3):
            u,v0=polar(p,113.+23.*j,k*18.+3.*j)
            disc(p,u,v0,6,'#282823','#d0d1bf')
    p.mottle(.51,.21,.56,.67,.33)
def lamps(p):
    for k,n in enumerate(('qfront','qrear')):
        p.new(n,'#161c1d')
        for s in range(4):
            x=63.+s*126.;y=p.h*.5
            for j in range(5):
                c=('#aabaac','#83969c','#444e50','#b3c2b9','#d3cbbb')if not k else ('#993322','#7f1518','#851f1e','#c53221','#e5733d')
                p.d.rounded_rectangle((x-57+j*5,y-76+j*4,x+57-j*5,y+76-j*4),18-j*2,fill=c[j])
            for i in range(7):
                disc(p,x,y,34.-i*4.1,('#c8caba'if i%2 else '#fff8db') if not k else ('#dc4a31'if i%2 else '#fd8a4b'))
            for j in (-1,1):
                p.line((x-34,y+j*44,x+34,y+j*44),'#b7b9ac' if not k else '#902820',2)
        x,y=p.grid()
        stripes=7.*np.cos(x*.68)+4.*np.sin(y*.46)+4.*p.noise()
        p.pixels(p.array()+grey(stripes+42.*np.exp(-(y-21.)**2/46.)))
def instruments(p):
    p.new('qtach',BLACK)
    c=p.w*.5
    disc(p,c,c,248,DUSK,ALLOY,4)
    disc(p,c,c,239,BLACK,GREY,3)
    for k in range(86):
        angle=-133.+266.*k/85.
        major=k%10==0;med=k%5==0
        bright=RED if k>=71 else GOLD if k>=64 else CREAM
        p.line((*polar(p,225.,angle),*polar(p,191. if major else 197. if med else 209.,angle)),bright,6 if major else 3)
        if major:
            a,b=polar(p,155.,angle)
            p.txt((a-14,b-19,28,38),str(k//10),bright,1)
    p.txt((165,308,175,25),'RPM × 1000',CHALK,2)
    p.txt((190,349,125,32),'Q 7',GOLD,3)
    p.line((173,339,331,339),GREY,3)
    for i,t in enumerate(('TEMP','CVT')):
        a,b=polar(p,181.,157.-i*26.)
        p.txt((a-24,b-9,48,18),t,GREY,1)
    p.mottle(.22,.23,.49,.43)
    p.new('qrose',BLACK)
    c=p.w*.5
    disc(p,c,c,246,DUSK,GREY,4)
    for k in range(72):
        t=k*5;large=k%9==0
        col=GOLD if k==0 else CREAM if large else BLUE
        p.line((*polar(p,232,t),*polar(p,194 if large else 211,t)),col,5 if large else 3)
        if large:
            label=('N','NE','E','SE','S','SW','W','NW')[k//9]
            w=31 if len(label)==1 else 47
            h=38 if len(label)==1 else 23
            x,y=polar(p,158,t)
            p.txt((x-w*.5,y-h*.5,w,h),label,col,1)
    for i in range(4):
        t=i*90.
        a,b=polar(p,41.,t-90.),polar(p,41.,t+90.)
        u=polar(p,123.,t)
        p.d.polygon([a,u,(c,c)],fill=GOLD if not i else CHALK)
        p.d.polygon([b,u,(c,c)],fill='#a74a25'if not i else GREY)
    disc(p,c,c,27,BLACK,ALLOY,3)
    p.mottle(.28,.2,.39,.61)
    p.new('qlcd',DUSK)
    w=p.w;h=p.h
    def coord(y,z):return ((y+5.54)*w/11.08,(6.14-z)*h/12.28)
    p.d.rounded_rectangle((4,4,w-4,h-4),9,fill='#12251e',outline='#486156',width=3)
    p.d.rounded_rectangle((*coord(-5.1,3.8),*coord(5.1,-2.14)),7,fill=BLACK)
    p.txt((24,23,126,31),'KM/H',CREAM,1)
    p.txt((175,21,92,32),'4×4',AQUA,3)
    p.txt((298,23,111,28),'DIFF',GREEN,2)
    for n in range(5):
        x=24+n*14
        p.d.rectangle((x,263,x+11,280),fill=GOLD if not n else LCD)
    p.txt((25,290,67,15),'FUEL',BLUE,2)
    p.txt((307,262,94,32),'14.2 V',LCD,1)
    for i,ch in enumerate('RND'):
        a,b=coord((i-1)*1.41,-3.39)
        p.txt((a-13,b-19,26,38),ch,CHALK,1)
    p.line((22,336,417,336),GREY,2)
    p.txt((61,346,107,14),'TRIP  A',BLUE,2)
    p.txt((194,346,177,14),'0 1 4 2 . 6',CHALK,2)
    p.mottle(.16,.3,.11,.41)
    # Amber-backlit seven-segment blocks with dark inactive strokes.
    patterns=('abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg')
    for i,on in enumerate(patterns):
        p.new('q%d'%i,'#0e1816')
        w=p.w;h=p.h
        def seg(t,a,b,c,d):
            dx=c-a;dy=d-b;l=hypot(dx,dy)
            u=dx/l;v=dy/l
            pts=[(a+u*x-v*y,b+v*x+u*y) for x,y in ((0.,.0),(7.,-8.),(l-7.,-8.),(l,.0),(l-7.,8.),(7.,8.))]
            p.d.polygon(pts,fill=SUN if t in on else '#24332b')
        seg('a',29,17,w-25,17);seg('g',24,h*.5,w-29,h*.5);seg('d',19,h-17,w-34,h-17)
        seg('f',24,22,20,h*.5-5);seg('e',19,h*.5+4,15,h-22)
        seg('b',w-19,22,w-24,h*.5-5);seg('c',w-25,h*.5+4,w-29,h-22)
        x,y=p.grid();p.pixels(p.array()+grey(2.*np.sin(y*.78)+p.noise()))
def details(p):
    p.new('qscorch','#61584e')
    r=relief(p)
    p.pixels(blend((35,35,33),(143,93,55),.47+.61*r+.22*p.noise(2)))
    p.mottle(1.11,1.16,.33,1.71,.66)
    p.new('qpatch','#585d45')
    p.d.rounded_rectangle((5,5,p.w-5,p.h-5),8,fill=PINE,outline=CHALK,width=3)
    p.txt((20,34,120,104),'QA',CREAM,3,True)
    p.txt((155,27,189,49),'K 3    0 7',CHALK,1)
    p.txt((155,98,195,49),'B 1    1 3',GOLD,1)
    p.line((146,13,146,170),ALLOY,3)
    p.mottle(.61,.83,.76,1.23,.49)
    p.new('qangle','#3d4132')
    for i in range(6):
        x=14+i*64
        p.d.polygon([(x-26,p.h),(x+4,p.h),(x+51,0),(x+21,0)],fill='#d5bc71')
    p.mottle(.83,1.81,.61,.89,.54)
    cards=[
        ('qtype','TRAMONTANA','Q7','TWIN   /   4WD',OLIVE,CREAM),
        ('qserial','SERIE   MT 14','071','UM   084  223  PN',BLACK,CHALK),
        ('qwarn','ATTENZIONE','CVT','MOTORE   CALDO',BLACK,GOLD),
        ('qrange','TRASMISSIONE','L H N R','4 × 4   AUTO',CARB,CHALK),
        ('qleft','LIGHTS','HI   LO','HAZ   •   PASS',BLACK,CREAM),
        ('qright','ENGINE','RUN','START    STOP',BLACK,CREAM),
        ('qrack','PORTATA','45 kg','FISSARE  CARICO',CARB,FAWN),
        ('qfuel','CARBURANTE','E5','SENZA PIOMBO',BLACK,GOLD),
        ('qdelta','SQUADRA','12','REPARTO   COSTA',PINE,CHALK),
        ('qwarn2','COOLANT','H • C','DO NOT OPEN HOT',BLACK,GOLD),
        ('qhelm','DOTAZIONE','Q7','USO   MILITARE',DUSK,CHALK),
        ('qside','TRAMONTANA','Q7','4 × 4     CVT',PINE,FAWN),
        ('qflash','LIFT','UP  DN','WINCH',BLACK,CHALK),
        ('qtow','RECUPERO','07','VERRICELLO',CARB,GOLD),
        ('qpressure','PNEUMATICI','A/T','27  11   R14',PINE,CHALK),
        ('qboot','TRAZIONE','4WD','LOCK   DIFF',BLACK,CHALK)]
    for key,head,title,small,bg,ink in cards:
        p.new(key,bg);w=p.w;h=p.h
        p.d.rounded_rectangle((4,4,w-5,h-5),6,outline=ink,width=2)
        p.txt((21,16,w-42,21),head,ink,1)
        p.line((17,47,w-17,47),ink,2)
        ww=min(w-36,len(title)*62)
        p.txt(((w-ww)//2,59,ww,71),title,ink,1 if len(title)>3 else 3,key in ('qtype','qdelta','qside'))
        if key=='qserial':p.code(21,134,w-42,9,CHALK)
        else:p.line((17,141,w-17,141),ink,2)
        p.txt((22,151,w-44,17),small,ink,2)
        p.mottle(.49,.54,.41,.83,.26)

class QuadPage(Page):
    def txt(self,rectangle,*args,**kwargs):
        return super().txt(tuple(map(round,rectangle)),*args,**kwargs)
def build():
    p=QuadPage()
    for name,color in [('qplate','#677157'),('qpaint','#dedfd5'),('qpoly','#838682'),('qpipe','#d4d8d1'),('qdirt','#4d473b')]:
        p.new(name,color);soil(p,name)
    weave(p,'qseat');weave(p,'qcloth')
    grips(p);tire(p);lamps(p);instruments(p);details(p)
    p.paste()
    cache=HERE/'.cache'
    path=cache/'MotQuad.png'
    p.sheet.save(path,compress_level=4)
    p.sheet.resize((1024,1024),Image.Resampling.LANCZOS).save(cache/'quadmaterials.png')
    if '--temp'not in sys.argv and 'QUAD_STAGE' not in os.environ:path.replace(DEST/path.name)
if __name__=='__main__':build()

