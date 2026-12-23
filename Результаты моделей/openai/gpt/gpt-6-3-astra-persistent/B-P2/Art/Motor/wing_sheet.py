"""Surface finish, insignia, glazing and instruments of the Skua T.9."""
from math import sin,cos,pi,tau,radians
import random
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from atlas import Page,FONT,FONTS
from sheet import rect

# The keel unwraps from the middle of the belly around the crown and back.
rect('keel',0,0,1536,512)
rect('fin',1536,0,448,512)
rect('weave',1984,64,64,448)
rect('wing',0,512,1024,512)
rect('under',1024,512,768,384)
rect('glass',1792,512,256,384)
rect('seal',1024,896,256,128)
rect('vent',1280,896,256,128)
rect('brake',1536,896,256,128)
rect('lens',1792,896,128,128)
rect('lamp',1920,896,128,128)
rect('turbine',0,1024,384,512)
rect('rose',384,1024,512,512)
rect('globe',896,1024,896,448)
rect('stripe',896,1472,192,64)
rect('master',1088,1472,256,64)
rect('servo',1344,1472,256,64)
rect('nostep',1600,1472,192,64)
rect('tyre',1792,1024,256,256)
rect('rim',1792,1280,256,256)
rect('nav',0,1536,384,384)
rect('warn',0,1920,384,128)
rect('adi',384,1536,256,256)
rect('speed',384,1792,256,256)
rect('alt',640,1536,256,256)
rect('sd',640,1792,256,256)
rect('touch',896,1536,256,256)
rect('aux',896,1792,256,256)
rect('rotor',1152,1536,128,512)
rect('grit',1280,1536,256,256)
rect('char',1280,1792,256,256)
rect('emblem',1536,1536,256,256)
rect('rescue',1536,1792,256,128)
rect('warning',1536,1920,256,128)
rect('serial',1792,1536,256,128)
rect('site',1792,1664,256,128)
rect('power',1792,1792,256,128)
rect('tape',1792,1920,256,128)

def clamp(v):return np.clip(v,0.,1.)
def color(v):return np.asarray(v,dtype='f')
def mix(a,b,x):return a+(b-a)*x
def grey(a):return np.asarray(a)[...,None]
def blend(a,b,t):return mix(color(a),color(b),grey(t))
def relief(p):
    return .44*p.noise(61)+.33*p.noise(24)+.21*p.noise(6)+.09*p.noise(2)
def paint(p,stains=.65,scuffs=.58,grit=.52):
    x,y=p.grid()
    spots=clamp(.65*p.noise(58,12)+.26*p.noise(26,3)+.26*p.noise(7,2)-.58)
    scabs=clamp(.41*p.noise(4)+.43*p.noise(2)+.18*p.noise()-1.07)
    v=p.array()
    v+=grey(6.7*relief(p)-stains*41.*spots)
    v=blend(v,(37,44,48),scabs*scuffs)
    v+=grey(49.*scuffs*clamp(.27*p.noise()+.47*p.noise(2)-1.04))
    p.pixels(v)
    p.mottle(.58*grit,.93*scuffs,0.,1.,.04)
def seam(p,x0,y0,x1,y1,rivet=True,edge='#98a6a6',shade='#485658'):
    p.line((x0+1,y0+1,x1+1,y1+1),edge)
    p.line((x0,y0,x1,y1),shade)
    if not rivet:return
    n=max(1,int(np.hypot(x1-x0,y1-y0)/13))
    dx=0 if x0!=x1 else -4
    dy=0 if y0!=y1 else -4
    for i in range(n):
        t=(i+.5)/n
        x=round(mix(x0,x1,t))+dx;y=round(mix(y0,y1,t))+dy
        p.line((x,y+1,x+1,y+1),edge)
        p.line((x,y,x+1,y),shade)
def hatch(p,x,y,w,h,tone=None):
    a=x-w//2;b=y-h//2
    p.d.rounded_rectangle((a,b,a+w,b+h),min(w,h)//6,fill=tone,outline='#b9c2c1')
    p.d.rounded_rectangle((a-1,b-1,a+w-1,b+h-1),min(w,h)//6,outline='#38454b')
    for s in (-1,1):
        for t in (-1,1):
            u=x+s*(w//2-5);v=y+t*(h//2-5)
            p.d.ellipse((u-1,v-1,u+1,v+1),fill='#38464a')
            p.d.point((u,v+1),'#b2b4a9')
def camouflage(p,key):
    p.new(key)
    w,h=p.w,p.h;x,y=p.grid()
    u=x/w;v=y/h
    b=.63*p.noise(144,74)+.33*p.noise(73,39)+.1*p.noise(19,11)+.039*p.noise(4)
    a=.71*p.noise(139,91)+.46*p.noise(84,58)+.089*p.noise(12)+.033*p.noise(2)
    base=blend((99,113,119),(74,90,100),clamp((a-.34)*12.))
    base=blend(base,(127,137,139),clamp((b-.51)*8.))
    base=blend(base,(63,74,79),clamp((.55*a-.68*b-.83)*9.))
    if key=='keel':
        a=clamp((np.abs(v-.5)-.271+.014*b)*32.)
        base=blend(base,(148,154,151),a)
        # Non-reflective hood and the darker ring behind the spinner.
        a=clamp((u-.779)*250)*clamp((.094-(u-.77)*.283-np.abs(v-.5))*192.)
        base=blend(base,(38,47,51),a)
        a=clamp((u-.98)*220.)
        base=blend(base,(70,81,84),a)
    elif key=='under':
        base=blend((136,145,148),(159,164,162),clamp(.43+.61*a))
    p.pixels(base)
def keel(p):
    camouflage(p,'keel')
    w,h=p.w,p.h
    def u(x):return round((x+624.)/1038.*(w-1.))
    def v(a):return round((a/360.+.5)*(h-1))
    for station in (-553,-514,-465,-392,-316,-296,-203,-157,-117,-21,68,109,153,181,208,248,283,336,382,397):
        seam(p,u(station),1,u(station),h-2,station not in (-465,-316,68,109,208))
    for s in (-1,1):
        for j in (46,65,112,132,161):
            seam(p,u(-488),v(j*s),u(383),v(j*s),j in (46,112))
        for x,a,dx,dy in ((-396,87,27,26),(-345,84,38,51),(-261,126,56,28),
                          (-189,94,34,41),(-104,82,27,23),(-23,144,63,41),
                          (123,128,58,44),(167,73,22,32),(225,51,43,23),
                          (282,63,41,38),(343,89,61,43),(363,129,21,24)):
            hatch(p,u(x),v(a*s),dx,dy)
        # Worn underside maintenance panels and inspection tabs.
        for x in (-219,-179,-91,92,115,131,197,261,356):
            y=v(random.randrange(99,159)*s)
            xx=u(x)
            p.rows(xx,y,22,7,3,'#39444b')
            p.line((xx,y-2,xx+9,y-2),'#343f48',2)
        for x in (-453,-277,-191,164,284):
            a=s*96
            xx=u(x);yy=v(a)
            p.d.ellipse((xx-5,yy-5,xx+5,yy+5),fill='#454c4c',outline='#9fa9aa')
            p.d.ellipse((xx-2,yy-2,xx+2,yy+2),fill='#677075')
    x,y=p.grid();X=1038*x/(w-1)-624;A=np.abs(360*y/(h-1)-180)
    # Both rear-facing stacks leave a hot trail behind them.
    d=clamp((266-X)/312.)
    wet=np.exp(-((A-87.-6*d)/(7.4+22.*d))**2)*clamp((267-X)/14.)*clamp((X+46.)/192.)
    wet*=clamp(.72+.18*p.noise(35,3)+.08*p.noise(15,1))
    a=blend(p.array(),(37,34,33),wet)
    p.pixels(a)
    paint(p,.79,.69,.66)

def wings(p):
    for key in ('wing','under'):
        camouflage(p,key)
        w,h=p.w,p.h
        top=key=='wing'
        x=lambda q:round(q/580.*(w-1.))
        y=lambda q:round(q*(h-1.))
        for t in (.073,.148,.34,.599,.738,.797,.956):
            seam(p,x(42),y(t),w,y(t),t in (.073,.34,.738))
        for q in (56,86,151,214,278,317,342,409,496,548):
            seam(p,x(q),2,x(q),h-2,q not in (214,278,342,409))
        for q,t in ((97,.28),(123,.42),(146,.59),(199,.21),(259,.512),(328,.427),(383,.541),(465,.28),(523,.472)):
            hatch(p,x(q),y(t),random.randrange(21,46),random.randrange(25,49))
        for q in range(10,580,22):
            p.line((x(q),y(.744),x(q+13),y(.744)),'#c1c3ba',2)
        if top:
            # Reinforced root walkway, interrupted dashed border.
            p.d.rectangle((x(34),y(.17),x(94),y(.904)),fill='#465155',outline='#a7acad',width=2)
            for i in range(17):
                v=y(.176+i*.042)
                for q in (38,89):p.line((x(q),v,x(q),v+10),'#8f9999',2)
            for i in range(34):
                v=y(.19+i*.019)
                p.line((x(41),v,x(86),v),'#323e43',2)
        # The lower surface wears the same identification stripe.
        p.d.rectangle((x(551),y(.013),w,y(.99)),fill='#3d4b52')
        p.d.rectangle((x(554),y(.014),x(559),y(.99)),fill='#c18d3f')
        p.d.rectangle((x(560),y(.014),x(561),y(.99)),fill='#d5cdc0')
        paint(p,.63,.77,.71)
    camouflage(p,'fin')
    w,h=p.w,p.h
    for y in (53,141,269,341,422):seam(p,0,y,w,y)
    for x in (61,141,206,348):seam(p,x,0,x,h)
    p.d.polygon([(0,0),(w,0),(w,88),(0,173)],fill='#323f45')
    p.d.polygon([(0,142),(w,57),(w,85),(0,170)],fill='#ba8c48')
    p.d.polygon([(0,172),(w,87),(w,91),(0,176)],fill='#cfd1bf')
    for x,y in ((41,351),(219,411),(301,341),(367,211)):hatch(p,x,y,32,29)
    paint(p,.74,.85,.67)
def metal(p):
    p.new('grit','#e3e3df')
    x,y=p.grid()
    v=p.array()-grey(46*clamp(.57*p.noise(9,53)+.43*p.noise(3,14)+.23*p.noise(2)-.73))
    p.pixels(v);paint(p,.73,1.14,.91)
    p.new('seal','#dedfdc')
    x,y=p.grid()
    p.pixels(p.array()+grey(8.*np.sin(x*1.164)+3.*p.noise()+4.1*p.noise(5)))
    p.mottle(.83,.46,.39)
    p.new('weave')
    x,y=p.grid();q=x+.3*p.noise(2,7)
    v=211.-24.*np.cos(q*2.7)*np.sin(y*2.88)-12.*np.cos(q*2.96)
    v+=4.*p.noise(3,74)+3.6*p.noise()
    p.pixels(np.repeat(grey(v),3,axis=-1))
    p.mottle(.64,.31,.52)
    p.new('char')
    a=relief(p)
    v=blend((33,35,38),(117,83,60),clamp(.67+.89*a+.18*p.noise(6,13)))
    v=blend(v,(154,142,117),clamp(.19+.66*p.noise(9)-.11*p.noise()))
    p.pixels(v);paint(p,.72,1.5,1.3)
    p.new('vent','#242e31')
    for y in range(9,p.h-4,15):
        p.line((0,y,p.w,y),'#566265',10)
        p.line((0,y-4,p.w,y-4),'#9eabaa',2)
        p.line((0,y+3,p.w,y+3),'#3a4548',3)
    for x in (17,113,p.w-19):p.line((x,0,x,p.h),'#4d555b',7)
    p.mottle(.69,.46,.58,.91)
    p.new('brake')
    x,y=p.grid();u=x%13.;v=y%13.
    r=np.hypot(u-6.5,v-6.5)
    p.pixels(blend((27,32,33),(113,120,117),clamp((r-4.1)*.86)))
    p.mottle(.79,.62,.48,1.)
    p.new('rotor','#30383a')
    w,h=p.w,p.h
    p.d.rectangle((0,0,w,18),fill='#eadcb8')
    p.d.rectangle((0,19,w,67),fill='#b78338')
    p.d.rectangle((0,68,w,73),fill='#a59c81')
    p.d.rectangle((0,0,6,h),fill='#93988c')
    p.d.rectangle((14,h-166,w-14,h-124),fill='#393d3b',outline='#857c60',width=2)
    p.txt((20,h-158,w-40,19),'VX  51','#ddd8c9',0)
    p.txt((17,h-111,w-34,13),'CAUTION','#ba9e68',1)
    p.rows(18,h-94,w-36,41,9,'#929789')
    for q in range(4):p.line((0,h-34+7*q,w,h-34+7*q),'#979b90',2)
    paint(p,.42,.71,.83)
    p.new('stripe','#54493b')
    p.stripe(p.w,p.h,'#353d3e','#d1a153',81)
    p.mottle(.93,.73,.68)
    for key,text in (('master','MASTER   /   TEST'),('servo','POWER   /   BUS')):
        p.new(key,'#323d40')
        p.txt((9,9,p.w-18,p.h-18),text,'#c7caba',1,tracking=6)
        p.mottle(.57,.48,.21,.69)
    p.new('nostep','#566269')
    p.txt((12,9,p.w-24,p.h-18),'NO STEP','#c4c6bc',1,tracking=7)
    p.mottle(.82,.89,.41)
    for key in ('tyre','rim'):
        p.new(key,'#323737' if key=='tyre' else '#8d948f')
        d=p.d;c=p.w*.5
        def circle(r,m,w):
            d.ellipse((c-r,c-r,c+r,c+r),outline=m,width=w)
        if key=='tyre':
            for radius,col,line in ((119,'#474b49',3),(108,'#282d2e',2),(98,'#474a48',2),(80,'#202424',4),(71,'#484b49',4)):
                circle(radius,col,line)
            for i in range(56):
                t=i*tau/56
                p.line((c+113.*cos(t),c+113.*sin(t),c+119.*cos(t),c+119.*sin(t)),'#222727',2)
            p.txt((76,26,93,13),'51   /   293','#666761',1)
        else:
            for radius,col,line in ((117,'#4e585a',8),(119,'#c2cac5',3),(109,'#d0d1c7',3),
                                    (99,'#666960',5),(51,'#a5a9a0',7),(42,'#565e5e',4)):
                circle(radius,col,line)
            for i in range(10):
                a=tau*i/10.
                x=c+78*cos(a);y=c+78*sin(a)
                d.ellipse((x-15,y-15,x+15,y+15),fill='#333d41',outline='#545b59',width=4)
                d.ellipse((x-14,y-14,x+12,y+12),outline='#a2aaa8',width=2)
                p.screw(c+41*cos(a),c+41*sin(a),3)
        p.mottle(.8,.71,.38,1.14)

def lenses(p):
    p.new('glass')
    x,y=p.grid();u=x/p.w;q=y/p.h
    h=clamp(.72-.42*q+.12*np.sin(u*3.1)+.052*p.noise(56,64))
    v=blend((22,34,41),(62,86,104),h)
    t=np.abs(q-.38-.11*np.sin(u*3.9))
    v=blend(v,(166,186,184),.39*clamp(1.11-t*13.)*clamp(.54+.23*p.noise(44,18)))
    cloud=np.exp(-((q-.16+.41*(u-.8)**2)/.074)**2)
    v=blend(v,(214,204,182),.18*cloud)
    for i in (.09,.31,.64,.85):
        z=.23+.38*((u-i)*.51)+.022*p.noise(44,77)
        v=blend(v,(144,166,171),.087*clamp(1.-np.abs(q-z)*57.))
    p.pixels(v);p.mottle(.23,.05,.22,.35)
    for name in ('lens','lamp'):
        p.new(name);x,y=p.grid()
        u=x/p.w-.5;q=y/p.h-.5
        r=np.hypot(u,q)
        if name=='lens':
            v=blend((19,29,39),(83,131,146),clamp(.63-.7*q-1.12*r))
            v=blend(v,(153,83,44),clamp(1.03-6.21*np.abs(r-.43))*.7)
        else:
            v=blend((63,62,54),(233,224,193),clamp(.56+.42*np.cos(r*61)+.14*np.sin(u*67)))
            v+=grey(56.*clamp(.67+.43*np.sin(u*73)))
        v=blend(v,(216,224,208),np.exp(-(((u+.19)/.107)**2+((q+.23)/.049)**2)))
        p.pixels(v);p.mottle(.21,.08,.28,.46)

def markings(p):
    p.new('emblem','#32424c')
    d=p.d
    d.ellipse((5,5,p.w-5,p.h-5),outline='#c0cbc3',width=8)
    d.ellipse((19,19,p.w-19,p.h-19),outline='#98a6a5',width=3)
    # A diving skua over a single wave, original squadron badge.
    d.polygon([(28,83),(85,90),(127,105),(163,75),(219,64),(164,96),
               (149,119),(186,147),(128,133),(104,162),(111,119),(76,105)],fill='#d4d7ca')
    d.polygon([(42,157),(90,177),(136,161),(159,169),(193,156),(159,188),
               (136,181),(91,197)],fill='#b79257')
    p.mottle(.64,.9,.22,.93)
    p.new('rescue','#b48947')
    p.d.polygon([(0,0),(195,0),(p.w,59),(195,p.h),(0,p.h)],fill='#dfb664',outline='#2b3639',width=6)
    p.txt((15,18,151,51),'RESCUE','#303738',1)
    p.rows(17,83,160,29,6,'#514c39')
    p.mottle(.77,.65,.32)
    p.new('warning','#b4b8ac')
    p.d.polygon([(14,106),(65,9),(114,106)],fill='#8b3933',outline='#434548',width=4)
    p.txt((52,44,23,48),'!','#d7d4be',3)
    p.txt((126,17,110,24),'DANGER','#3a4344',0)
    p.rows(129,52,102,58,8,'#56594d')
    p.mottle(.72,.79,.34)
    p.new('serial','#596770')
    p.txt((12,8,p.w-25,88),'417','#c8caba',0,True,tracking=14)
    p.txt((15,103,p.w-30,15),'T.9    /    SKUA','#d8ddd1',2,tracking=12)
    p.mottle(.72,1.13,.3)
    p.new('site','#485862')
    p.txt((13,14,p.w-28,47),'VEGA','#d6d8cc',1,True,tracking=9)
    p.line((15,73,p.w-12,73),'#af945d',8)
    p.txt((16,85,p.w-30,24),'09  MARINE','#babfb7',2,tracking=8)
    p.mottle(.62,.85,.31)
    p.new('power','#3b4448')
    p.txt((12,14,140,21),'INTAKE','#d8d1b3',1)
    p.rows(13,44,140,52,11,'#aaafa7')
    p.line((168,9,168,p.h-10),'#d0cfc4',3)
    p.d.polygon([(177,41),(209,41),(208,20),(238,62),(209,104),(209,82),(177,82)],fill='#d2a052')
    p.mottle(.81,.8,.25)
    p.new('tape','#555f62')
    p.txt((13,13,142,24),'T.9   /   R2','#e1e5d5',4)
    p.code(13,45,138,39,'#253035')
    p.txt((12,91,143,13),'VE  04417  02','#c9cabd',4)
    p.rows(174,19,66,79,14,'#263033')
    p.mottle(.61,.74,.37)

INK='#101c22'
PANEL='#273339'
MINT='#a8f4c7'
LIGHT='#d4ecdf'
BLUE='#65d9ee'
AMBER='#ffb549'
DIM='#54847a'
MOSS='#506f6d'
WHITE='#d4d8c8'

def digit(p,x,y,text,height,col=LIGHT,angle=0,style=1):
    f=ImageFont.truetype(str(FONT/FONTS[style]),height)
    m=Image.new('L',(height*4,height*2))
    ImageDraw.Draw(m).text((height*2,height),text,font=f,anchor='mm',fill=255)
    m=m.rotate(angle,Image.Resampling.BICUBIC)
    x0=round(x)-height*2;y0=round(y)-height
    p.image.paste(col,(x0,y0,x0+m.width,y0+m.height),m)

def rotary(p):
    for key in ('rose','adi','speed','alt','sd'):
        p.new(key,INK if key in ('rose','adi') else '#252e30')
        d=p.d;c=p.w*.5;size=c/128.
        def x(r,a):return c+sin(radians(a))*r*size
        def y(r,a):return c-cos(radians(a))*r*size
        def tick(angle,lo,hi,col,w):
            p.line((x(lo,angle),y(lo,angle),x(hi,angle),y(hi,angle)),col,max(1,round(w*size)))
        def circle(r,col,w):
            t=r*size
            d.ellipse((c-t,c-t,c+t,c+t),outline=col,width=max(1,round(w*size)))
        circle(122,'#6a827e',1)
        circle(119,'#46585d',1)
        if key=='rose':
            circle(115,DIM,1);circle(67,DIM,1)
            for i in range(72):
                a=i*5
                t=AMBER if i==0 else MINT if i%18 else BLUE
                tick(a,98 if i%6==0 else (106 if i%2==0 else 110),115,t,2.4 if i%6==0 else 1.4)
                if i%6:continue
                h=int(a/10);s={0:'N',9:'E',18:'S',27:'W'}.get(h,str(h).zfill(2))
                digit(p,x(83,a),y(83,a),s,42 if i%18==0 else 33,t,-a)
            for i in range(8):
                a=i*45;tick(a,63,68,DIM,1.3)
                tick(a,21,24,MOSS,1.1)
            for i in range(2):
                circle(35+i*14,'#33514f',.75)
        elif key=='adi':
            for i in range(36):
                a=i*10
                tick(a,100 if i%3==0 else 106,114,AMBER if i%18==0 else LIGHT,3 if i%3==0 else 2)
                if i<6 or i>30:continue
                if i%3==0:tick(a,98,105,BLUE,3)
            d.polygon([(c-6,9),(c+6,9),(c,26)],fill=AMBER)
        elif key=='speed':
            d.arc((10,10,p.w-10,p.h-10),-205,-144,fill='#649682',width=6)
            d.arc((10,10,p.w-10,p.h-10),20,50,fill='#bd6647',width=6)
            for i in range(37):
                a=-138.+276.*i/36.
                t=AMBER if i>=32 else LIGHT
                tick(a,90 if i%4==0 else 101,113,t,3 if i%4==0 else 2)
                if i%4==0:digit(p,x(76,a),y(76,a),str(i*2),24,t)
            p.txt((91,79,67,13),'AIRSPEED',LIGHT,2,tracking=6)
            p.txt((79,146,91,16),'km/h × 10',BLUE,2)
            p.txt((83,197,81,12),'VE   /   03',LIGHT,4)
        elif key=='alt':
            for i in range(50):
                a=i*7.2
                tick(a,91 if i%5==0 else 101,113,LIGHT,3 if i%5==0 else 2)
                if i%5==0:digit(p,x(75,a),y(75,a),str(i//5),29,LIGHT)
            p.txt((101,74,45,17),'ALT',LIGHT,1)
            p.txt((92,149,67,14),'m × 100',BLUE,2)
            p.d.rectangle((34,109,75,136),outline='#869792',fill='#131c20')
            p.txt((37,116,34,11),'STD',AMBER,1)
        else:
            for i in range(41):
                a=-120.+i*6.
                tick(a,92 if i%5==0 else 106,114,LIGHT,3 if i%5==0 else 2)
                if i%5==0:digit(p,x(77,a),y(77,a),str(10*i//5),21,LIGHT)
            p.txt((84,73,81,14),'RESERVE',WHITE,2,tracking=7)
            p.line((116,128,171,52),'#ddd5c2',5)
            d.ellipse((109,111,139,141),fill='#34464b',outline='#9da99e',width=4)
            p.txt((101,163,42,19),'DC',AMBER,1)
        p.mottle(.22,.14,.18,.49)
    p.new('globe')
    x,y=p.grid();w=p.w;h=p.h;a=y/(h-1.)
    v=blend((34,88,121),(81,136,157),clamp(2.*a))
    v=blend(v,blend((144,99,62),(93,61,44),clamp((a-.51)*2.1)),clamp((a-.5)*422.))
    p.pixels(v)
    def x(deg):return round((deg/360.+.5)*(w-1.))
    def y(deg):return round((.5-deg/180.)*(h-1.))
    p.line((0,y(0),w,y(0)),LIGHT,3)
    for hemisphere in (-1,1):
        for j in range(5,90,5):
            v=hemisphere*j
            col=LIGHT if hemisphere>0 else '#e4d8c0'
            a=5 if j%10 else 14
            for center in (-180,0,180):
                p.line((x(center-a),y(v),x(center+a),y(v)),col,1 if j%10 else 2)
                if j%10 or j>72:continue
                for s in (-1,1):
                    digit(p,x(center+s*20),y(v),str(j),14,col)
                    p.line((x(center+s*14),y(v),x(center+s*14),y(v-hemisphere*2)),col,2)
    p.mottle(.08,.02,0.,.26)

def engines(p):
    p.new('turbine',INK)
    w,h=p.w,p.h
    p.line((7,49,w-7,49),DIM,2)
    for i,name in enumerate(('SYS','PWR','DRAG','BAL','BRT')):
        col=AMBER if i==1 else MINT
        x=14+i*72
        p.txt((x,15,51,17),name,col,2,tracking=6)
        if i==1:p.d.rectangle((x-8,6,x+57,41),outline=AMBER,width=2)
    for i,(name,lo,hi) in enumerate((('TRQ','IDLE','MAX'),('GEAR','UP','DOWN'),('FLAP','0','38'))):
        x=round(w*(.5+(i-1)*5.48/18.5))
        p.txt((x-32,68,64,19),name,LIGHT,1,tracking=3)
        p.line((x-48,97,x+48,97),DIM,2)
        p.txt((x-28,109,56,16),hi,AMBER if i==0 else BLUE,2)
        def y(t):return round(h*(.5-(10.4*t-5.29)/23.))
        for t in range(21):
            color=AMBER if t>=19 and i==0 else MINT
            if i==1 and t not in (0,10,20):color=MOSS
            p.line((x-15,y(t/20.),x-6,y(t/20.)),color,2 if t%5 else 3)
            p.line((x+6,y(t/20.),x+(15 if t%5 else 22),y(t/20.)),color,2 if t%5 else 3)
            if i==0 and t%5==0:digit(p,x-34,y(t/20.),str(t*5),15,MINT)
        p.d.rectangle((x-5,y(1.),x+5,y(0.)),outline=DIM,width=2)
        p.txt((x-29,391,58,14),lo,BLUE,2)
        if i<2:p.line((x+55,58,x+55,417),'#355653',2)
    p.line((7,424,w-7,424),DIM,2)
    p.txt((26,441,92,16),'SYS  1',BLUE,2)
    p.txt((37,470,72,17),'AUTO',MINT,1)
    p.txt((142,442,90,15),'T.9  /  04',LIGHT,4)
    p.txt((158,470,54,17),'ENG',AMBER,1)
    p.txt((251,443,102,16),'DISPLAY',BLUE,2)
    p.txt((265,470,72,17),'DAY',MINT,1)
    p.mottle(.23,.05,.22,.52)
    p.new('nav',INK)
    w,h=p.w,p.h;c=w*.5
    for i,name in enumerate(('NAV','TAC','RNG','AUX','CHK')):
        x=14+i*72
        p.txt((x,11,53,17),name,MINT,1)
        if i==0:p.d.rectangle((x-5,4,x+57,35),outline=AMBER,width=2)
    for i,name in enumerate(('CSEL','TRUE','HDG','MAP','BUG')):
        x=14+i*72
        p.txt((x,h-29,53,16),name,BLUE if i in (0,4) else MINT,2)
    p.d.ellipse((c-148,c-148,c+148,c+148),outline=DIM,width=2)
    p.d.ellipse((c-141,c-141,c+141,c+141),outline=MOSS,width=2)
    p.txt((11,49,47,17),'VHF',BLUE,1)
    p.txt((317,49,46,17),'T  1',AMBER,2)
    p.txt((10,311,51,16),'ON',MINT,1)
    p.txt((305,309,62,18),'FWD',BLUE,1)
    p.mottle(.18,.06,.17,.46)
    p.new('warn',PANEL)
    for i,name in enumerate(('AUX','BUS','PWR','PITOT','PRI','AIR')):
        for j,text in enumerate((name,('TRIM','FUEL','OIL','VHF','RDR','COMM')[i])):
            x=4+i*62;y=3+j*57
            p.d.rounded_rectangle((x,y,x+56,y+49),radius=5,fill=INK,outline='#506063',width=2)
            p.txt((x+5,y+18,45,13),text,BLUE if (i,j)==(4,0) else DIM,1)
    p.mottle(.36,.1,.38,.84)
    p.new('touch',PANEL)
    for i,text in enumerate(('ANTENNA','ENGINE','POWER','BACKUP','RESET','FLOOD')):
        y=14+38*i
        p.txt((18,y,116,17),text,WHITE,1,tracking=8)
        p.line((16,y+25,p.w-18,y+25),'#826e59' if i==1 else '#586063',2)
        for j in range(5):p.line((163+12*j,y+4,163+12*j,y+16),'#a7ac9f',2)
    p.mottle(.62,.67,.59)
    p.new('aux',INK)
    p.txt((18,17,88,16),'COM  1',AMBER,4)
    p.txt((131,17,98,16),'MAIN',BLUE,1,tracking=14)
    p.line((14,49,239,49),MOSS,3)
    p.txt((19,67,207,31),'124.950',MINT,4)
    p.txt((18,127,91,15),'COM  2',AMBER,4)
    p.txt((136,127,90,15),'AUX',BLUE,1,tracking=13)
    p.line((14,158,239,158),MOSS,3)
    p.txt((19,177,207,31),'132.275',MINT,4)
    p.mottle(.23,.14,.21,.56)

def build():
    p=Page()
    keel(p);wings(p);metal(p);lenses(p);markings(p);rotary(p);engines(p)
    p.export('MotWing')
if __name__=='__main__':build()
