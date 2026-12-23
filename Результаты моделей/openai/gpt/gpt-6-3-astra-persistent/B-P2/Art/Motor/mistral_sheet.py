"""Hand-authored surface treatments and relief detachment identity.
Each region receives independent wear at the scale of the actual part.
"""
from pathlib import Path
import math,random,os,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from atlas import Page,HERE,DEST,REGIONS
from sheet import rect
from scipy.ndimage import gaussian_filter
rect('mskin',0,0,768,384)
rect('moxide',768,0,512,384)
rect('mplate',1280,0,512,384)
rect('mglass',1792,64,256,320)
rect('mdeck',0,384,512,512)
rect('mwall',512,384,384,512)
rect('mweb',896,384,384,256)
rect('mcloth',896,640,384,256)
rect('mtail',1280,384,512,512)
rect('mvent',1792,384,256,256)
rect('mflap',1792,640,256,256)
rect('mline',0,896,768,192)
rect('mcall',768,896,512,192)
rect('mexit',1280,896,384,192)
rect('mapron',1664,896,384,192)
for i,n in enumerate(('mrelief','mcase','mserial','mmap','mnotice')):rect(n,384*i,1088,384,256)
rect('mchute',1920,1088,128,256)
rect('mflight',0,1344,512,320)
rect('mnet',512,1344,384,320)
rect('mrail',896,1344,384,320)
rect('malu',1280,1344,384,320)
rect('mgrit',1664,1344,384,320)
for i,n in enumerate(('mnumber','minlet','mrescue','mweight','mfire','mvalve','mdoor','mfloor',
                      'mstripe','mstep','marrow','mdanger','mbox','mchevron','mwarning','mboot')):
    rect(n,256*(i%8),1664+192*(i//8),256,192)
# The relief flight identification stays intact on the fin, wing and side
# stripe. Bright orange serves both a rescue and a landing-zone role.
INK='#111815';ASPHALT='#1b2b30';SLATE='#344d51';CLOUD='#d6d4bf';WHITE='#f0eee3'
LEAF='#576761';SHADE='#4a5c5b';ALLOY='#849090';FOG='#a9b5b0'
RUST='#783c2d';EMBER='#ed6426';DUSK='#8f632e';SUN='#efad54';COPPER='#e9873c'
TEAL='#287c83';BLUE='#285569';GREEN='#79b89d';DARK='#1c2930';PINE='#3b544e'
def f32(x):return np.asarray(x,dtype='f')
def g(x):return f32(x)[...,None]
def sat(x):return np.clip(x,.0,1.)
def blend(a,b,t):return f32(a)+(f32(b)-f32(a))*g(sat(t))
def relief(p):return .49*p.noise(87)+.33*p.noise(43)+.28*p.noise(17)+.18*p.noise(5)+.11*p.noise()
def panel(p,x0,y0,x1,y1):
    p.d.rounded_rectangle((x0,y0,x1,y1),radius=11,outline='#636966',width=2)
    p.d.rounded_rectangle((x0+2,y0+2,x1-1,y1-1),radius=10,outline='#fffdef',width=1)
    for x in range(x0+11,x1-6,16):
        for y in (y0+6,y1-6):p.screw(x,y,1)
    for y in range(y0+17,y1-14,16):
        for x in (x0+6,x1-6):p.screw(x,y,1)
def rivets(p,x0,y0,x1,y1,n=33):
    for i in range(n):
        t=i/(n-1)
        x=round(x0+(x1-x0)*t);y=round(y0+(y1-y0)*t)
        p.d.ellipse((x-1,y,x+1,y+2),fill='#fff5d5')
        p.d.ellipse((x-1,y-1,x+1,y+1),fill='#474f4c')
def paintwork(p):
    p.new('mskin','#d0d4cf');w=p.w;h=p.h
    for y in (4,81,311,h-7):rivets(p,3,y,w-4,y,57)
    for x in (7,17,210,519,529,w-7):rivets(p,x,7,x,h-11,28)
    for y in (76,316):p.seam(0,y,w,y)
    for x in (12,205,524):p.seam(x,0,x,h)
    panel(p,292,169,436,243)
    for x in (306,423):p.screw(x,211,4)
    for x in (109,661):
        p.d.ellipse((x-16,100,x+16,132),outline='#616562',width=2)
        p.d.ellipse((x-14,102,x+14,130),outline='#efefe4')
        for q in range(5):p.screw(x+round(10*math.cos(q*math.tau/5)),116+round(10*math.sin(q*math.tau/5)),2)
    x,y=p.grid();q=p.array()
    stain=p.noise(6,36)+.31*p.noise(2,23)+.27*p.noise()
    dark=sat((stain-.9)*.39)
    edge=np.abs(np.sin(y*math.pi/h))
    q=blend(q,(102,97,76),dark*.48*(.3+.81*edge))
    p.pixels(q+g(3.*p.noise()+7.1*relief(p)))
    p.mottle(.61,.71,.21,1.08,.46)
    p.new('mplate','#c1c3ba')
    for x in range(6,p.w,120):
        p.seam(x,0,x,p.h)
        rivets(p,x+7,2,x+7,p.h-3,13)
    for y in (9,35,289,349):
        rivets(p,3,y,p.w-4,y,19)
    p.pixels(p.array()+g(8.*relief(p)+5.*p.noise(3,43)))
    p.mottle(.93,1.77,.67,1.01,.71)
    p.new('malu','#d6d6cc')
    x,y=p.grid()
    p.pixels(p.array()+g(7.7*p.noise(71,2)+7.*p.noise(8,4)+4.1*p.noise()+11.*relief(p)))
    p.mottle(.47,2.41,.7,1.1,.71)
    p.new('mgrit','#d3cfc5')
    p.pixels(p.array()+g(16.*relief(p)+7.*p.noise()+6.*p.noise(4,16)))
    p.mottle(.73,.88,.13,1.07,.61)
    p.new('moxide')
    x,y=p.grid();dent=relief(p)
    t=.61*dent+.28*p.noise(4,23)+.24*p.noise(2)+.18*p.noise()
    oxide=blend((34,33,32),(118,65,41),.49+.51*t)
    oxide=blend(oxide,(171,143,109),sat((t-.53)*.73))
    ash=sat(.71*p.noise(13)+.17*dent+.18*p.noise(3)-.47)
    p.pixels(blend(oxide,(139,132,119),.78*ash))
    p.mottle(1.41,2.31,.51,1.21,.86)
    p.new('mglass')
    x,y=p.grid()
    shade=sat(y/p.h+.041*relief(p)+.029*p.noise(19,57))
    body=blend((30,55,66),(76,100,98),shade)
    body=blend(body,(166,186,174),.38*np.exp(-((shade-.71)/.063)**2))
    p.pixels(body+g(2.31*p.noise()))
    p.mottle(.38,.47,.54,.41,.13)
def deck(p):
    p.new('mdeck','#9ca19b')
    w=p.w;h=p.h
    for a in range(5):
        x=2+a*101
        p.d.rounded_rectangle((x,4,x+96,h-4),radius=7,fill='#696e69',outline='#e1ddd2',width=1)
        p.d.rounded_rectangle((x+3,7,x+92,h-7),radius=7,fill='#a8a99d')
        for y in range(17,h-16,8):
            c=random.randrange(124,155)
            p.line((x+11,y,x+84,y),(c,c+1,c-2),2)
        for y in range(21,h-16,59):
            p.screw(x+7,y,3)
            p.screw(x+88,y,3)
        for y in (71,429):
            p.d.ellipse((x+28,y-20,x+68,y+20),fill='#353d3c',outline='#d1d1c5',width=2)
            p.d.rounded_rectangle((x+33,y-11,x+64,y+11),radius=6,fill='#626460',outline='#b9bcae',width=2)
            p.line((x+39,y,x+58,y),'#131918',4)
    x,y=p.grid()
    blot=sat((p.noise(27)+.48*p.noise(8)+.39*p.noise(3,16)+.31*p.noise()-.71)*.81)
    p.pixels(blend(p.array(),(71,61,44),blot*.54))
    p.mottle(1.07,2.69,.67,1.2,.73)
    p.new('mrail','#59605d')
    for a in range(6):
        x=5+63*a
        p.d.rectangle((x,0,x+51,p.h),fill='#303632',outline='#bcbcaf',width=2)
        for y in range(2,p.h,29):
            p.d.rounded_rectangle((x+5,y,x+46,y+24),radius=7,fill='#141716')
            p.d.rounded_rectangle((x+8,y+5,x+43,y+20),radius=7,fill='#7c8179')
            p.line((x+13,y+8,x+36,y+8),'#c3c4ba',3)
    p.mottle(1.12,1.3,.51,.91,.7)
    p.new('mvent','#767c76')
    for j in range(12):
        y=j*21
        p.d.rectangle((0,y,p.w,y+13),fill='#161d1b')
        p.line((0,y+14,p.w,y+14),'#b2b3a5',2)
        p.line((0,y+19,p.w,y+19),'#545d59',2)
    for x in (11,122,238):
        p.line((x,0,x,p.h),'#787d76',7)
        p.line((x+2,0,x+2,p.h),'#9d9f92',2)
    p.mottle(.73,1.6,.47,.89,.31)
    p.new('mflap','#c9cbc1')
    for x in (5,64,188,244):
        p.seam(x,0,x,p.h)
        rivets(p,x+3,4,x+3,p.h-4,17)
    panel(p,84,71,166,206)
    p.mottle(.78,1.13,.37,1.11,.41)
def textiles(p):
    p.new('mwall')
    x,y=p.grid()
    k=p.noise(23,51);j=p.noise(37,13)
    d=np.minimum(np.abs(np.sin((x+y+k*1.13)*math.pi/77.)),np.abs(np.sin((x-y+j*.91)*math.pi/77.)))
    air=np.sqrt(d)*57.-np.exp(-d*47.)*42.
    q=air+7.*p.noise(2)+4.31*p.noise()+7.*k+8.*j
    q+=(np.sin(x*2.7)+np.cos(y*2.7))*3.
    p.pixels(f32([158.,164.,154.])+g(q))
    p.mottle(.86,.61,.69,.83,.47)
    for name in ('mweb','mcloth'):
        p.new(name,'#d7d4ca')
        x,y=p.grid();d=relief(p)
        fibres=9.*np.sin(x*1.93+.47*np.sin(y*.38))+8.*np.cos(y*2.47)
        spot=sat((p.noise(16)+.54*p.noise(11)+.36*p.noise(3)+.21*p.noise()-1.31)*.63)
        q=p.array()+g(6.7*d+3.1*p.noise()+fibres)
        if name=='mcloth':
            q-=g(np.exp(-np.power(.71*p.noise(24,89)+.041*p.noise(6),2)*13.)*41.)
        p.pixels(blend(q,(131.,105.,81.),spot*.46))
        if name=='mweb':
            for y in (6,17,p.h-9,p.h-21):
                p.line((0,y,p.w,y),'#444942',3)
                for x in range(3,p.w,8):p.line((x,y,x+4,y),'#e3d6c1',2)
        p.mottle(.59,.31,.52,.67,.43)
    p.new('mnet','#a5aaa0')
    x,y=p.grid();noise=relief(p)
    q=f32([207.,211.,209.])+g(13.*noise)
    t=np.minimum(np.abs(np.sin((x+y+2.*noise)*math.pi/74.)),np.abs(np.sin((x-y+noise)*math.pi/74.)))
    q-=g(57.*np.exp(-t*t*3.1))
    v=sat((.16-t)*18.)
    p.pixels(blend(q,(99.,93.,79.),v)+g(6.*p.noise()))
    p.mottle(.79,.71,.54,.98,.69)
def crest(p,c,r):
    cx,cy=c
    for s,k in ((1.,ASPHALT),(.965,WHITE),(.91,SLATE),(.88,ASPHALT)):
        a=r*s
        p.d.ellipse((cx-a,cy-a,cx+a,cy+a),fill=k)
    def icon(points,color):
        p.d.polygon([(cx+r*x,cy+r*y)for x,y in points],fill=color)
    # A diving gull, beak crossing the sun. Cut feathers curve up on
    # either side of the rescue wing's three-point navigational star.
    p.d.ellipse((cx-r*.37,cy-r*.39,cx+r*.39,cy+r*.37),fill=EMBER)
    for s in (-1,1):
        icon([(s*x,y)for x,y in ((.0,-.17),(.21,-.37),(.84,-.24),(.64,-.09),(.36,-.16),(.0,.13))],WHITE)
        icon([(s*x,y)for x,y in ((.07,.16),(.39,-.07),(.61,-.03),(.39,.11),(.17,.21))],CLOUD)
    icon([(-.11,.17),(.0,.01),(.11,.17),(.08,.31),(.19,.57),(.0,.46),(-.19,.57),(-.08,.31)],WHITE)
    icon([(-.056,-.41),(.0,-.7),(.056,-.41),(.21,-.48),(.0,-.26),(-.21,-.48)],SUN)
def identity(p):
    p.new('mtail',LEAF);w=p.w;h=p.h
    p.d.polygon([(0,71),(w,2),(w,309),(0,379)],fill=EMBER)
    p.d.polygon([(0,303),(w,235),(w,309),(0,379)],fill=WHITE)
    crest(p,(257,176),156)
    p.txt((67,381,109,79),'26',WHITE,3,True)
    p.txt((191,377,236,53),'MISTRAL',WHITE,2,False)
    p.txt((191,441,237,19),'DISTACCAMENTO SAR',CLOUD,1,tracking=5)
    p.seam(8,482,w-8,482)
    rivets(p,6,475,w-6,475,29)
    p.mottle(.54,.91,.34,.86,.71)
    p.new('mline',SLATE)
    w=p.w;h=p.h
    p.d.polygon([(0,h),(0,0),(144,0),(99,h)],fill=EMBER)
    crest(p,(81,92),67)
    p.txt((175,22,w-231,87),'MISTRAL',WHITE,3,True,tracking=7)
    p.txt((177,125,w-233,34),'SERVIZIO    AEREO    DI    SOCCORSO',CLOUD,1,tracking=7)
    for y in (9,h-7):rivets(p,7,y,w-7,y,37)
    p.mottle(.61,.71,.31,1.,.51)
    p.new('mcall',CLOUD)
    p.txt((17,27,287,124),'SAR',ASPHALT,3,True)
    p.txt((311,24,176,129),'26',SLATE,3,True)
    p.mottle(.47,.71,.27,.87,.61)
def documents(p):
    p.new('mflight',DARK)
    for i in range(3):
        for j in range(2):
            ox=11+i*164;oy=7+j*153
            p.d.rounded_rectangle((ox,oy,ox+149,oy+141),radius=7,fill=INK,outline='#515a57',width=3)
            a=ox+75;b=oy+71
            if (i+j)%3:
                for r,col in ((55,'#656d69'),(51,INK),(47,SLATE),(45,'#0b181a')):
                    p.d.ellipse((a-r,b-r,a+r,b+r),fill=col)
                for k in range(31):
                    c=math.cos(k*math.tau/31);d=math.sin(k*math.tau/31)
                    p.line((a+46*c,b+46*d,a+39*c,b+39*d),GREEN if k<25 else SUN,2)
                p.line((a,b,a+33*math.sin(a+b),b+33*math.cos(a+b)),SUN,3)
            else:
                p.d.rectangle((a-58,b-57,a+58,b+57),fill='#142821')
                for k in range(7):
                    y=b-41+13*k
                    p.line((a-51,y,a+51,y),PINE,1)
                p.txt((a-43,b-11,86,27),'STBY',GREEN,2)
    p.mottle(.41,.69,.31,.67,.13)
    p.new('mmap',CLOUD)
    p.txt((18,13,328,24),'MANIFESTO   DI   CARICO',SLATE,1)
    p.line((14,49,p.w-14,49),SLATE,2)
    for y in range(63,196,22):
        for x in (23,133,217,301):
            p.d.rectangle((x-8,y-7,x+68,y+13),outline=FOG)
            p.rows(x,y,52,10,3,ASPHALT)
    p.code(16,202,178,29,ASPHALT)
    p.txt((204,209,127,17),'FL   7 - C  26',SLATE,4)
    p.d.ellipse((267,134,348,215),outline=RUST,width=4)
    p.line((258,171,352,171),RUST,3)
    p.txt((283,175,54,23),'OK',RUST,1)
    p.mottle(.46,.51,.39,.69,.21)
    for name,line,caption,color,code in (
        ('mrelief','SOCCORSO','KIT   DI   EMERGENZA',TEAL,'R 26'),
        ('mcase','FORNITURE','MATERIALE   TECNICO',PINE,'K 03'),
        ('mserial','VETTORE','FISSARE  AL  PIANALE',DARK,'A 47'),
        ('mnotice','ATTENZIONE','CARICO  IN  MOVIMENTO',ASPHALT,'450 kg')):
        p.new(name,color);w=p.w;h=p.h
        p.d.rounded_rectangle((7,7,w-7,h-7),radius=11,outline=CLOUD,width=3)
        p.txt((23,17,w-46,41),line,WHITE,1)
        p.line((17,66,w-17,66),CLOUD,3)
        p.txt((21,82,182,71),code,SUN,3,True)
        p.code(221,81,129,53,CLOUD)
        p.txt((218,138,133,17),'26-45  072  6C',CLOUD,4)
        p.line((21,169,w-21,169),CLOUD,2)
        p.txt((23,182,w-46,31),caption,WHITE,2,tracking=6)
        for x in (19,w-17):
            for y in (16,h-19):p.screw(x,y,3)
        p.mottle(.71,1.,.31,.87,.49)
    p.new('mexit',PINE)
    p.d.rounded_rectangle((4,4,p.w-4,p.h-4),radius=7,outline=WHITE,width=4)
    p.txt((17,29,227,71),'USCITA',WHITE,3)
    p.txt((21,111,214,44),'EXIT',WHITE,1,tracking=9)
    p.d.polygon([(299,23),(359,76),(326,76),(326,156),(277,156),(277,76),(244,76)],fill=WHITE)
    p.mottle(.43,.36,.33,.79,.19)
    p.new('mapron',INK)
    p.stripe(p.w,p.h,ASPHALT,SUN,67)
    p.mottle(.83,1.17,.71,.91,.66)
    p.new('mchute',SLATE)
    p.d.polygon([(61,18),(109,104),(80,104),(80,216),(43,216),(43,104),(13,104)],fill=WHITE)
    p.mottle(.47,.67,.51,.87,.43)
    for key,head,hero,sub,bg,fg in (
        ('mnumber','SOCCORSO','26','D   76  L',SLATE,WHITE),
        ('minlet','PERICOLO','ARIA','ASPIRAZIONE',RUST,WHITE),
        ('mrescue','APERTURA','SAR','EMERGENZA',SUN,INK),
        ('mweight','MASSA','990 kg','MASSIMA',ASPHALT,CLOUD),
        ('mfire','ESTINTORE','12','CO  2',RUST,WHITE),
        ('mvalve','COMANDO','P  03','PRESSIONE',ASPHALT,SUN),
        ('mdoor','EMERGENZA','APRI','USCITA',EMBER,INK),
        ('mfloor','PIANALE','04','BLOCCARE',SLATE,WHITE),
        ('mstep','NON','SALIRE','NO  STEP',DARK,CLOUD),
        ('marrow','VERSO','PRUA','FWD',PINE,WHITE),
        ('mdanger','PERICOLO','400 V','ALTA TENSIONE',INK,SUN),
        ('mbox','NON','APRIRE','IN   VOLO',DARK,CLOUD),
        ('mwarning','CHIUSURA','LOCK','VERIFICARE',PINE,WHITE),
        ('mboot','TRAZIONE','12','BLOCCAGGIO',INK,CLOUD)):
        p.new(key,bg);w=p.w;h=p.h
        p.d.rounded_rectangle((4,4,w-4,h-4),radius=9,outline=fg,width=3)
        p.txt((19,15,w-38,28),head,fg,1)
        p.line((13,51,w-13,51),fg,2)
        q=min(w-37,len(hero)*56)
        p.txt(((w-q)//2,59,q,71),hero,fg,3 if len(hero)<5 else 1,True)
        p.txt((23,141,w-46,25),sub,fg,2,tracking=9)
        p.mottle(.69,1.11,.41,.93,.69)
    for name,bg,fg in (('mstripe',ASPHALT,SUN),('mchevron',WHITE,EMBER)):
        p.new(name,bg)
        p.stripe(p.w,p.h,bg,fg,64)
        p.mottle(.77,1.31,.71,1.11,.41)
def build():
    p=Page()
    paintwork(p)
    deck(p)
    textiles(p)
    identity(p)
    documents(p)
    p.paste()
    w=HERE/'.cache';w.mkdir(exist_ok=True)
    p.sheet.resize((1024,1024),Image.Resampling.LANCZOS).save(w/'mistralmaterials.png')
    if '--temp'in sys.argv:p.sheet.save(w/'MotMistral.png',compress_level=4)
    else:p.export('MotMistral')
if __name__=='__main__':build()

