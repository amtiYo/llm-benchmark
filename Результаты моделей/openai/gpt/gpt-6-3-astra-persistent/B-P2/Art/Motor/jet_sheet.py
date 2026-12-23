"""Lucerna 13. Original marine coatings, hull masks, unit signs and bridge graphics."""
from math import *
from PIL import Image,ImageFont,ImageDraw
from scipy.ndimage import gaussian_filter
import numpy as np
import random
from atlas import FONT,FONTS,Page,HERE
from sheet import rect

# Longest cell is unwrapped continuously from the transom towards the bow.
rect('jhull',0,0,1536,320)
rect('jdecks',1536,0,448,320)
rect('jweb',1984,64,64,256)
rect('jhouse',0,320,896,384)
rect('jarmor',896,320,512,384)
rect('jglass',1408,320,384,384)
rect('jseal',1792,320,256,192)
rect('jpipe',1792,512,256,192)
for i,n in enumerate(('jrose','jchart','jgauge','jscope')):
    rect(n,i*512,704,512,512)
for i,n in enumerate(('jspeed','jrevs','jlens','jscorch')):
    rect(n,i*320,1216,320,320)
rect('jvent',1280,1216,384,160)
rect('jsieve',1280,1376,384,160)
rect('jchair',1664,1216,384,320)
rect('jnum',0,1536,384,192)
rect('jname',384,1536,384,192)
rect('jcrest',768,1536,192,192)
rect('jtape',960,1536,256,192)
rect('jtech',1216,1536,256,192)
rect('jgrip',1472,1536,320,192)
rect('jradio',1792,1536,256,192)
for i,n in enumerate(('jlock','jair','jrescue','jcaution','jpump','jstern','jship','jbarrel',
                       'jfreq','jengine','jkey','jmode','jcircuits','jnet','jlamp','jflare')):
    rect(n,(i%8)*256,1728+(i//8)*160,256,160)

INK='#10171b';FIRE='#ee703c';COAL='#242c32';SEAL='#20272a';FOAM='#d3d5ca'
TEAL='#83cfce';LIME='#95ce99';BLUE='#466671';PALE='#ddebe5';AQUA='#588c99'
GOLD='#f6b750';CLOUD='#8e9b9b';SALMON='#e46441';RED='#ac4833';SLATE='#45545a'
ARMOR='#627177';WHITE='#d4d7ce';RUST='#814835';HEAT='#c17c42'
def V(v):return np.array(v,dtype='f')
def grey(v):return np.asarray(v)[...,None]
def sat(x):return np.clip(x,0.,1.)
def blend(a,b,t):return V(a)+(V(b)-V(a))*grey(sat(t))
def relief(p):return .55*p.noise(59)+.31*p.noise(18)+.21*p.noise(7)+.12*p.noise(2)
def paint(p,stains=.6,scratch=.61,oxide=.41,wear=.64):
    x,y=p.grid()
    w=p.w;h=p.h
    grub=relief(p);wet=.57*p.noise(3,63)+.27*p.noise(8,99)+.26*p.noise(2,27)
    spot=sat(grub*.34+wet*.75+.29*p.noise(1,21)-.77)*stains
    char=sat(.71*p.noise(5)+.46*p.noise(2)+.18*p.noise(1)-1.67)*scratch
    edge=np.exp(-np.minimum.reduce((x,w-x,y,h-y))/16.)
    chips=sat(1.37*edge+.39*p.noise(2)+.43*p.noise(1)-1.37)*wear
    runs=sat(.59*wet+.51*p.noise(2,71)+.31*p.noise(7,46)+.41*edge-1.11)*oxide
    v=p.array()+grey(10.*grub+4.*p.noise()-23.*spot)
    v=blend(v,(103,67,48),runs);v=blend(v,(45,41,37),char)
    v=blend(v,(184,183,165),chips)
    p.pixels(v)
    p.mottle(.58,scratch,wear*.52,.7,stains*.34)
def weld(p,a,b,groove=False):
    x,y=a;u,v=b
    p.line((x,y,u,v),'#3a474c'if groove else '#515b5c',2)
    p.line((x-1,y-1,u-1,v-1),'#abb2ab',1)
    if groove:
        steps=int(hypot(u-x,v-y)/16)
        for i in range(steps):
            t=(i+.5)/steps
            cx=round(x+(u-x)*t)+(3 if x==u else 0)
            cy=round(y+(v-y)*t)+(3 if y==v else 0)
            p.line((cx,cy,cx+1,cy),'#364347')
            p.d.point((cx,cy+1),'#a6aaa2')
def hatch(p,x,y,w,h,tone=None):
    if tone:p.d.rounded_rectangle((x,y,x+w,y+h),5,fill=tone)
    p.d.rounded_rectangle((x-1,y-1,x+w+1,y+h+1),6,outline='#b9bcae')
    p.d.rounded_rectangle((x,y,x+w,y+h),5,outline='#374244',width=2)
    for i in (0,1):
        for j in (0,1):
            u=x+6+(w-12)*i;v=y+6+(h-12)*j
            p.d.ellipse((u-1,v-1,u+1,v+2),'#344044')
            p.d.point((u,v+2),'#9dabad')
def camo(p,key):
    p.new(key,'#5d6e74')
    h,w=p.h,p.w
    def shape(points,color):
        p.d.polygon([(round(x*w),round(y*h))for x,y in points],fill=color)
    if key=='jhull':
        shape(((0,.53),(.172,.53),(.238,.27),(.351,.27),(.297,.0),(.0,.0)),'#778387')
        shape(((.0,.38),(.086,.38),(.142,.22),(.109,.13),(.088,.13),(.061,.0),(.0,.0)),'#45545b')
        shape(((.173,.96),(.342,.51),(.481,.51),(.542,.276),(.721,.276),(.793,.0),
               (.534,.0),(.37,.378),(.28,.378),(.239,.25),(.127,.73)),'#47565f')
        shape(((.477,.71),(.535,.52),(.672,.52),(.771,.172),(.948,.172),(.988,.0),
               (.722,.0),(.676,.164),(.598,.164),(.572,.284),(.543,.284),(.425,.53)),'#84908e')
        shape(((.818,.69),(.906,.43),(1.,.43),(1.,.0),(.953,.0),(.857,.31),(.726,.31),(.746,.42)),'#43545f')
        # A faded quick-recognition stripe above the starboard and port chines.
        for shift,width,col in ((0.,.022,'#bf8550'),(.027,.009,'#d7d9d0')):
            shape(((.156+shift,.0),(.156+width+shift,.0),(.254+width+shift,.77),(.254+shift,.77)),col)
        for y in (63,202):weld(p,(0,y),(w,y))
        for x in (61,332,592,878,1137,1364):weld(p,(x,0),(x,218))
        for x in range(16,w-20,194):
            hatch(p,x,17,51,28)
            for u in (x+61,x+73):p.line((u,28,u+4,28),'#3b444a',3)
        for x in (41,374,1031,1392):
            for i in range(7):
                y=121+i*13
                p.line((x,y,x+(19 if i%2 else 11),y),WHITE,2)
        x,y=p.grid()
        # The lower paint picks up chalk, blemishes and a thin green tide line.
        wave=3.4*p.noise(19,5)+1.4*p.noise(4)+.74*p.noise(2)
        age=p.noise(7,61)*.27+p.noise(3,17)*.21
        v=p.array()
        v=blend(v,(46.,59.,63.),.94*sat((y-218.+wave*.24)/1.9))
        v=blend(v,(197.,189.,156.),.53*np.exp(-((y-254.+wave)/5.8)**2)*sat(.65+age))
        v=blend(v,(77.,71.,57.),sat((y-263.+wave)*.11)*sat(.73+age))
        v+=grey((np.exp(-((y-209.)/42.)**2))*(4.+12.*p.noise(31,2)))
        p.pixels(v)
    elif key=='jhouse':
        shape(((0,.66),(.23,.66),(.391,.19),(.531,.19),(.592,.0),(.0,.0)),'#79867f')
        shape(((0,1.),(.0,.80),(.169,.8),(.379,.46),(.512,.46),(.23,1.)),'#46555c')
        shape(((.46,.0),(.67,.0),(.86,.61),(.98,.61),(1.,.86),(.75,.86),(.63,.31),(.5,.31)),'#76868a')
        shape(((.63,1.),(.778,.71),(.934,.71),(1.,.56),(1.,1.)),'#43535c')
        for x in (31,168,454,568,804):weld(p,(x,0),(x,h),True)
        for y in (44,301):weld(p,(0,y),(w,y),True)
        for x in (65,233,497,671,803):
            p.rows(x,323,45,17,4,'#afb8ad')
            p.line((x,318,x+13,318),'#b2b6ab',3)
    else:
        p.new(key,'#d4d7cf')
        for y in (9,h-10):
            p.line((0,y,w,y),'#acb8b2',2)
            p.line((0,y+2,w,y+2),'#e6e8df')
    paint(p,.89,.82,.77,.71)

def materials(p):
    for k in ('jhull','jhouse','jarmor'):camo(p,k)
    p.new('jdecks','#959f9f')
    x,y=p.grid()
    stagger=((x//14)%2)*7
    rib=np.exp(-((np.mod(y+stagger-1,15)-7)/2.3)**2)*np.minimum(np.mod(x,14)*.3,(14-np.mod(x,14))*.3)
    top=np.exp(-((np.mod(y+stagger+1,15)-7)/2.9)**2)
    p.pixels(p.array()+grey(29.*rib-31.*top+17.*p.noise()+12.*p.noise(2)+12.*relief(p)))
    paint(p,.6,.77,.63,.391)
    p.new('jweb','#c6bd9c')
    x,y=p.grid()
    p.pixels(p.array()+grey(17.*np.sin(x*2.7)+17.*np.sin(y*2.7)+9.*p.noise(7,3)))
    p.mottle(.8,.03,.87)
    p.new('jseal','#d7d5cb')
    p.pixels(p.array()+grey(14.*p.noise()+11.*p.noise(7)))
    p.mottle(.8,.8,.47)
    p.new('jpipe','#c7ccc7')
    p.pixels(p.array()+grey(26.*p.noise(56,1)+13.*p.noise(18,2)))
    p.mottle(.64,.77,.27)
    p.new('jchair','#d2d3cc')
    x,y=p.grid()
    uv=np.sin((x+y)*1.24)*np.sin((x-y)*2.1)
    raw=p.array()+grey(17.*uv+13.*p.noise(2)+10.*p.noise(22))
    raw-=grey(29.*np.exp(-np.abs(x-p.w*.5)/4.))
    p.pixels(raw)
    for j in range(9,p.h-8,11):
        for u in (-8,8):
            x=p.w//2+u
            p.line((x,j,x,j+6),'#ebe8d8',2)
    p.mottle(.6,.21,.53)
    p.new('jvent','#555859')
    for y in range(3,p.h,13):
        for pad,color,width in ((0,'#1d292e',8),(4,'#657277',4),(5,'#949e9d',1)):
            p.line((0,y+pad,p.w,y+pad),color,width)
    for x in (12,p.w//2,p.w-12):p.line((x,0,x,p.h),'#525b5d',7)
    p.mottle(.73,.41,.81)
    p.new('jsieve','#263033')
    x,y=p.grid()
    u=np.minimum(abs((x+y)%17-8.),abs((x-y)%17-8.))
    q=np.where(u<1.6,112.,25.)-33.*np.exp(-((u-2.8)/.73)**2)
    p.pixels(grey(q)+np.array((-.0,6.,7.)))
    p.mottle(.67,.41,.71)
    p.new('jgrip','#a9aeaa')
    for i in range(-9,27):
        for j in range(13):
            x=i*20+(j%2)*10;y=j*15
            a=5-10*((i+j)%2)
            p.line((x-4,y-a,x+6,y+a),'#5f6667',5)
            p.line((x-5,y-a-2,x+5,y+a-2),'#d0cdc1',3)
    p.mottle(.93,.63,.69)
    p.new('jscorch')
    v=relief(p);t=sat(1.23*v+.12)
    high=sat(.61*p.noise(3)+.29*p.noise()-.71)
    a=blend((39,38,34),(92,59,46),t)
    a=blend(a,(153,102,71),high)
    a=blend(a,(33,32,31),sat(.51+.57*p.noise(37)))
    p.pixels(a)
    p.mottle(.77,.89,.63,.81,.76)
    p.new('jglass')
    x,y=p.grid()
    u=x/p.w;v=y/p.h
    t=v+u*.14+.008*p.noise(51,26)
    a=blend((12,22,25),(48,69,76),1.-t)
    a=blend(a,(87,121,125),.43*np.exp(-((t-.36)/.274)**2))
    a=blend(a,(15,26,34),sat((t-.39)*17.)*.79)
    a=blend(a,(101,117,129),sat((u*2.-v-.34)*37.)*.113)
    a=blend(a,(7,18,23),sat((u*2.-v-.71)*37.)*.35)
    a=blend(a,(184,204,205),.37*sat((p.noise(3,4)*.69+p.noise(1,8)*.28)-1.29))
    p.pixels(a)
    p.mottle(.21,.56,.34,.33,.2)
    p.new('jlens')
    x,y=p.grid()
    u=2*x/p.w-1.;v=2*y/p.h-1.
    r=np.hypot(u,v)
    a=blend((15,18,20),(35,75,82),sat(.83+.31*u-.44*v))
    a=blend(a,(211,90,52),sat(.56*u+.54*v))
    a=blend(a,(46,24,16),sat(1.-np.hypot(u-.04,v+.119)*2.1))
    a=blend(a,(245,243,209),.91*np.exp(-((u+.3)**2+(v+.42)**2)*36.))
    a=blend(a,(139,213,232),.61*np.exp(-((u-.39)**2+(v-.41)**2)*32.))
    a=blend(a,(150,163,172),sat(.067*np.sin(r*109.)+np.exp(-((r-.904)/.024)**2)*.71))
    p.pixels(a)
def midpoint(p,x,y,text,w,h,c=WHITE,f=1):
    p.txt((int(round(x-w/2)),int(round(y-h/2)),w,h),text,c,f)
def swirl(p,x,y,text,w,h,color,clock):
    face=ImageFont.truetype(str(FONT/FONTS[1]),128)
    bb=face.getbbox(text)
    im=Image.new('L',(bb[2]-bb[0]+4,bb[3]-bb[1]+4))
    ImageDraw.Draw(im).text((2-bb[0],2-bb[1]),text,font=face,fill=255)
    im=im.resize((w*2,h*2),Image.Resampling.LANCZOS)
    im=im.rotate(-clock,resample=Image.Resampling.BICUBIC,expand=True)
    im=im.resize((im.width//2,im.height//2),Image.Resampling.LANCZOS)
    p.image.paste(color,(round(x-im.width*.5),round(y-im.height*.5),
                    round(x-im.width*.5)+im.width,round(y-im.height*.5)+im.height),im)
def polar(p,a,r):
    return p.w*.5+sin(radians(a))*r,p.h*.5-cos(radians(a))*r
def tick(p,a,r0,r1,color,width):
    p.line((*polar(p,a,r0),*polar(p,a,r1)),color,width)
def circle(p,r,c,w=1):
    x=p.w*.5;y=p.h*.5
    p.d.ellipse((x-r,y-r,x+r,y+r),outline=c,width=w)
def compass(p):
    p.new('jrose','#0c1a20')
    x,y=p.grid()
    r=np.hypot(x-p.w*.5,y-p.h*.5)
    p.pixels(blend((13,29,33),(28,47,51),sat((r-161.)*.27)*sat((235.-r)*.3)))
    for r,c,w in ((38,SLATE,1),(107,'#2d555c',2),(156,AQUA,2),(229,AQUA,1),(238,BLUE,3)):
        circle(p,r,c,w)
    for i in range(72):
        t=i*5
        a=191 if i%6==0 else 207 if i%2==0 else 216
        tick(p,t,a,229,GOLD if i%18==0 else TEAL,5 if i%6==0 else 3)
        if i%6==0:
            s={0:'N',90:'E',180:'S',270:'W'}.get(t,str(t//10).zfill(2))
            x,y=polar(p,t,176)
            swirl(p,x,y,s,17*len(s)+5,25,GOLD if t==0 else PALE,t)
            tick(p,t,64,151,BLUE,1)
        if i%3==0:tick(p,t,144,153,AQUA,2)
    for j in range(8):
        t=j*45.
        a=polar(p,t-7.,46.)
        b=polar(p,t,91. if j%2==0 else 65.)
        c=polar(p,t+7.,46.)
        p.d.polygon([a,b,c],fill=BLUE)
    p.mottle(.093)
def readouts(p):
    for dial in ('jspeed','jrevs'):
        p.new(dial,'#10181b')
        n=6 if dial=='jspeed' else 5
        for r,c,w in ((141,SLATE,2),(137,AQUA,1),(63,SLATE,2)):
            circle(p,r,c,w)
        for i in range(5*n+1):
            t=-134.+268.*i/(5*n)
            c=SALMON if (i>=5*n-2) else GOLD if i>5*n-5 else WHITE
            tick(p,t,103 if i%5==0 else 118,134,c,5 if i%5==0 else 2)
            if i%5==0:
                x,y=polar(p,t,85)
                val=i*2 if dial=='jspeed' else i
                s=str(val)
                midpoint(p,x,y,s,14*len(s)+1,19,c)
        if dial=='jspeed':
            midpoint(p,p.w*.5,205,'KNOTS',73,17,TEAL)
            midpoint(p,p.w*.5,233,'SOG',57,11,CLOUD)
        else:
            midpoint(p,p.w*.5,204,'RPM',61,18,TEAL)
            midpoint(p,p.w*.5,232,'× 100',57,11,CLOUD)
        p.mottle(.16)
def title(p,left,right,footer,sub=''):
    p.new(left[0],'#0c191f')
    p.d.rectangle((0,0,p.w,47),fill='#1d323b')
    p.line((0,47,p.w,47),BLUE,3)
    p.txt((16,12,min(226,len(left[1])*18),23),left[1],TEAL,1)
    p.txt((p.w-16-len(right)*16,13,len(right)*16,20),right,PALE,1)
    p.d.rectangle((0,p.h-45,p.w,p.h-1),fill='#19272e')
    p.line((0,p.h-45,p.w,p.h-45),BLUE,3)
    p.txt((14,p.h-31,len(footer)*13,17),footer,AQUA,1)
    if sub:p.txt((p.w-11-len(sub)*13,p.h-31,len(sub)*13,17),sub,GOLD,1)
def chart(p):
    title(p,('jchart','COASTAL'),'PLAN   02','ADRIATIC     /     042','DEPTH   M')
    h,w=p.h,p.w
    x,y=p.grid()
    # Coast and depth contours are illustrative bridge electronics.
    land=gaussian_filter(p.noise(92)+.24*p.noise(41)+.09*p.noise(14),1.)
    land+=.000017*((x-190.)**2+(y-242.)**2)-.82
    a=blend((15,35,48),(36,72,81),sat((land+.8)*.72))
    for k in (-.68,-.41,-.14,.11,.39):
        a=blend(a,(63,96,98),sat(1.-abs(land-k)*38.))
    a=blend(a,(78,78,56),sat((land-.57)*37.))
    a=blend(a,(179,172,111),sat(1.-abs(land-.57)*21.))
    a=blend(a,(109,105,73),sat((land-.64)*.7))
    p.pixels(np.where(grey((y>49)&(y<h-45)),a,p.array()))
    for i in range(24,498,61):
        p.line((i,50,i,458),'#38606b',1)
        if 52<i<461:p.line((0,i,w,i),'#38606b',1)
    for x,y,d in ((61,113,26),(139,258,37),(198,175,25),(377,136,18),(218,423,34),
                  (266,124,39),(334,371,22),(277,245,39),(91,394,20),(385,282,29)):
        p.txt((x,y,18,11),str(d),'#a6bcb5',1)
    route=[(23,412),(114,373),(207,299),(263,173),(397,139),(430,61)]
    p.line(route,GOLD,3)
    for x,y in route:
        p.d.ellipse((x-6,y-6,x+6,y+6),fill=COAL,outline=GOLD,width=2)
    p.d.polygon([(199,323),(215,295),(210,328),(205,319)],PALE)
    p.d.rectangle((291,394,477,438),fill=INK,outline=AQUA,width=1)
    p.txt((305,405,155,20),'PORTO ALBA',TEAL,1)
    p.txt((26,72,93,15),'N  TRUE',WHITE,1)
    p.mottle(.13)
def systems(p):
    title(p,('jgauge','PROPULSION'),'L13   /   JET','P  PORT','STBD   S')
    for ix,text in ((48,'P'),(430,'S')):
        for j in range(14):
            y=205-j*10
            c=RED if j>=12 else GOLD if j>=10 else TEAL
            p.d.rectangle((ix,y,ix+17,y+5),fill=c if j<9 else SLATE)
        midpoint(p,ix+8,236,text,16,19,FOAM)
    for x,y in ((31,322),(470,322),(251,221)):
        p.d.rectangle((x,y,x+12,y+29),fill=SEAL,outline=BLUE)
    p.mottle(.11)
    title(p,('jscope','SURFACE'),'RDR  1.5 NM','SEA   04    /   FILTER','TX   ON')
    x,y=p.grid()
    u=x-p.w*.5
    v=y-p.h*.5
    a=p.array()
    r=np.hypot(u,v)
    # The moving line is geometry linked to the aerial. The fixed returns
    # show sea clutter alone to avoid suggesting artificial combat contacts.
    a+=grey((r<190.)*sat(p.noise(3)*.51+.28*p.noise(2)-.72))*V((47.,87.,76.))
    p.pixels(a)
    for i in range(1,5):circle(p,i*47,'#416c66',2)
    for t in range(0,360,5):
        tick(p,t,182 if t%15 else 170,189,AQUA,2)
        if not t%30:tick(p,t,29,172,'#274c4c',1)
    tick(p,0.,0.,193.,WHITE,2)
    midpoint(p,32,74,'GAIN',43,15,TEAL)
    midpoint(p,p.w-39,74,'AUTO',53,15,GOLD)
    p.mottle(.17)
def keys(p):
    p.new('jradio','#223037')
    p.d.rectangle((8,8,239,177),outline='#5b6661',width=2)
    p.txt((20,21,65,21),'VHF',LIME,1)
    p.txt((178,22,44,21),'CH',TEAL,1)
    p.txt((22,59,103,54),'16',GOLD,3)
    p.txt((134,75,82,24),'INTL',TEAL,1)
    p.txt((20,137,202,23),'156.800',PALE,4)
    for k,t,text in (('jfreq','NAV',('12     PORT','16      VHF')),('jengine','TRIM',('DIESEL   P','DIESEL   S'))):
        p.new(k,INK)
        p.d.rectangle((3,4,245,148),outline=SLATE,width=2)
        p.txt((14,13,73,19),t,TEAL,1)
        p.txt((155,15,73,15),'01   02',LIME,1)
        for j in range(2):
            y=49+j*46
            p.txt((14,y,126,21),text[j],WHITE,1)
            for i in range(6):
                x=151+i*13
                p.d.rectangle((x,y,x+9,y+20),fill=(TEAL if j else GOLD)if i<=3 else SLATE)
    p.new('jkey','#2a3337')
    for i in range(15):
        x=6+(i%5)*48;y=5+(i//5)*50
        c=SALMON if i in (4,14) else GOLD if i in (9,12) else CLOUD
        p.d.rounded_rectangle((x,y,x+42,y+41),5,fill=SEAL,outline=SLATE,width=2)
        s=('1','2','3','+','DSC','4','5','6','–','FM','7','8','9','0','TX')[i]
        midpoint(p,x+21,y+19,s,len(s)*9+3,14,c)
    p.new('jmode',INK)
    for i,s in enumerate(('AUTO','RWS','SAFE','LINK','MUTE','MAN')):
        x=8+(i%3)*81;y=7+(i//3)*73
        c=RED if i==1 else GOLD if i==2 else SLATE
        p.d.rounded_rectangle((x,y,x+71,y+60),6,fill=COAL,outline=c,width=3)
        midpoint(p,x+36,y+31,s,52,16,TEAL if i in (0,3) else PALE)
    p.new('jcircuits',COAL)
    for i,s in enumerate(('AIS','VHF','FWD','SPOT','GEN','COMM','PUMP','RAD','TEMP','COOL','TRIM','AUX')):
        x=8+(i%4)*61;y=6+(i//4)*49
        p.d.rectangle((x,y,x+52,y+43),outline=SLATE,width=1,fill=INK)
        midpoint(p,x+25,y+27,s,10*len(s),11,FOAM)
        p.line((x+15,y+9,x+36,y+9),GOLD if i==4 else LIME if i in (0,1,7,9) else SLATE,5)
    p.new('jnet',INK)
    for i in range(85):
        x=random.randrange(4,p.w-9);y=random.randrange(8,p.h-11)
        p.line((x,y,x+random.randrange(5,16),y),SLATE,2)
    p.line((8,28,241,28),LIME,2)
    p.txt((11,72,214,44),'55    /    04',TEAL,4)
    for k in ('jlamp','jflare'):
        p.new(k,INK)
        x,y=p.grid()
        r=np.hypot((x-p.w*.5)/(p.w*.5),(y-p.h*.5)/(p.h*.5))
        v=V((206,211,197)if k=='jlamp'else(215,138,72))
        z=.83+.11*np.sin(x*.77)+.12*np.sin(y*.97)+.37*np.exp(-(r*1.67)**2)
        p.pixels(v*grey(z)*grey(sat((1.13-r)*8.)))
def marks(p):
    p.new('jnum','#44535a')
    # Roll stencil with a chipped edge and the hull's pennant number.
    p.txt((14,17,349,112),'P 19',FOAM,1,True)
    p.line((15,145,p.w-15,145),'#b2bdb2',4)
    p.txt((20,155,335,19),'L  U  C  E  R  N  A',WHITE,1)
    paint(p,.89,.93,.58,.73)
    p.new('jname',COAL)
    p.d.rectangle((5,5,p.w-6,p.h-6),outline='#92a2a3',width=3)
    p.txt((25,22,319,66),'LUCERNA',WHITE,1,False,tracking=13)
    p.line((26,101,352,101),'#8f9a91',2)
    p.txt((28,115,78,42),'13',GOLD,3)
    p.txt((123,117,223,13),'C O S T I E R A',CLOUD,1)
    p.txt((123,141,223,17),'04  /  DISTRETTO',FOAM,1)
    p.mottle(.56,.82,.71)
    p.new('jcrest','#3c4d55')
    # Lighthouse, rising sun and white crests in a dark shield.
    p.d.polygon([(9,7),(176,7),(171,116),(151,148),(92,181),(33,148),(13,116)],fill='#24363f',outline=FOAM,width=5)
    p.d.ellipse((41,41,144,141),fill='#b17b42')
    p.d.polygon([(61,129),(77,63),(109,63),(124,129)],fill=FOAM)
    p.d.polygon([(67,61),(92,39),(119,61)],fill=FOAM)
    p.d.rectangle((82,61,103,78),fill=COAL)
    p.line((46,42,76,51),FOAM,5);p.line((110,51,141,42),FOAM,5)
    p.line((35,69,67,61),FOAM,4);p.line((118,61,151,69),FOAM,4)
    p.d.rectangle((44,110,142,146),fill='#24363f')
    for j in range(3):
        y=114+j*13
        p.line([(33+j*14,y),(65,y-4),(119,y+4),(151-j*14,y)],FOAM if j==0 else CLOUD,5)
    p.mottle(.51,.79,.53)
    p.new('jtape')
    p.stripe(p.w,p.h,ground='#292f31',color='#ce9445',pitch=83)
    p.mottle(.74,.97,.56)
    p.new('jtech','#3d4748')
    p.d.rectangle((3,4,245,179),outline='#9da7a3',width=2)
    p.txt((15,13,220,23),'L13  PRM   06',WHITE,1)
    for i in range(3):
        y=48+i*28
        p.rows(18,y,206,21,4,CLOUD)
    p.code(42,136,167,34,'#c7c9bc')
    p.mottle(.45,.84,.63)
    signs=(('jlock','LOCK','BEFORE TRANSIT',SALMON),('jair','INTAKE','KEEP CLEAR',GOLD),
           ('jrescue','LIFE RAFT','PULL TO RELEASE',FIRE),('jcaution','CAUTION','MOVING PARTS',GOLD),
           ('jpump','PUMP','02 HAND',TEAL),('jstern','WATERJET','KEEP CLEAR',SALMON),
           ('jship','LUCERNA 13','OFFSHORE    /    19',FOAM),('jbarrel','RWS','27    /    REMOTE',GOLD))
    for k,t,s,c in signs:
        p.new(k,COAL)
        p.d.rectangle((4,4,p.w-5,p.h-5),outline=c,width=3)
        p.d.rectangle((5,5,p.w-6,86),fill=c)
        w=min(201,36*len(t))
        midpoint(p,125,45,t,w,49,INK)
        midpoint(p,125,118,s,min(208,len(s)*18),22,FOAM)
        p.mottle(.43,.64,.53)
def build():
    p=Page()
    materials(p)
    compass(p)
    readouts(p)
    chart(p)
    systems(p)
    keys(p)
    marks(p)
    p.export('MotJet')
    p.sheet.resize((1440,1440),Image.Resampling.LANCZOS).save(HERE/'.cache'/'jetsheet.png')
if __name__=='__main__':build()
