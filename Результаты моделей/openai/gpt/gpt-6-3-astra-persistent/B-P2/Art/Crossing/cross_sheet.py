"""Materials and service markings for Ponte Alto, an Adriatic coastal crossing."""
from workshop import atlas,CACHE,OUTPUT
from sheet import rect
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
from math import *
import random
from scipy.ndimage import gaussian_filter

rect('cRoad',0,0,1536,896)
rect('cPier',1536,0,512,768)
rect('cStone',1536,768,512,768)
rect('cSteel',0,896,1024,320)
rect('cRib',0,1216,1024,192)
rect('cPipe',0,1408,1024,128)
rect('cGrit',1024,896,512,320)
rect('cGrid',1024,1216,512,160)
rect('cLugs',1024,1376,512,160)
rect('cWall',0,1536,1024,256)
rect('cRail',0,1792,1024,128)
rect('cJoint',0,1920,1024,128)
rect('cName',1024,1536,512,192)
rect('cRoute',1536,1536,512,160)
rect('cFlash',1536,1696,256,160)
rect('cMarker',1792,1696,256,160)
rect('cChevron',1024,1728,256,128)
rect('cStripe',1280,1728,256,128)
rect('cWarning',1024,1856,256,192)
rect('cGauge',1280,1856,176,192)
rect('cLever',1456,1856,256,192)
rect('cPanel',1712,1856,256,192)
rect('cLens',1968,1856,80,112)
rect('white',1984,1984,64,64,22)

def rgb(c):return np.array(c,dtype='f')
def grey(v):return np.asarray(v)[...,None]
def sat(v):return np.asarray(np.clip(v,0.,1.),dtype='f')
def interp(a,b,t):return a+(b-a)*t
def shade(a,b,v):return interp(rgb(a),rgb(b),grey(v))
def hills(p):return .62*p.noise(41)+.28*p.noise(18)+.21*p.noise(7)+.09*p.noise(3)
def scratch(p,cv=.63,drip=.73):
    x,y=p.grid()
    f=p.noise(123,14)*3.9+p.noise(28,59)*7.3
    d=np.minimum.reduce((x,p.w-1-x,y,p.h-1-y))
    c=p.array()
    rust=sat((2.54-d*.093+1.23*hills(p)+.68*p.noise(3)-3.36)*2.1)*cv
    c=shade(c,(133.,77.,47.),rust)
    leak=np.maximum(0.,-p.noise(4,39)-1.4)*drip
    p.pixels(c+grey(f-21.*leak-12.*np.exp(-d/11.)))
    p.mottle(.61,.91,.19,1.14,.33)

def surface(p):
    p.new('cRoad')
    w=p.w;h=p.h
    x,y=(a.astype('f')for a in p.grid())
    distance=x*1200./(w-1)
    side=350.-y*700./(h-1.)
    end=np.minimum(x,w-x)
    fade=sat(end/63.)
    gr=p.noise()
    coarse=.42*p.noise(104)+.43*p.noise(45)+.31*p.noise(14)
    wear=.69*p.noise(5)+.46*p.noise(2)
    bands=.47*p.noise(256,11)+.24*p.noise(27,8)+.39*p.noise(106,4)
    t=sat(.49+coarse*.18*fade+.097*wear+.074*bands)
    c=shade((61.,65.,67.),(119.,116.,108.),t)
    gravel=sat((gr+.19*wear-1.21)*1.31)
    cavities=sat((-gr+.21*wear-1.23)*1.74)
    c=shade(c,(159.,153.,141.),gravel*.74)
    c=shade(c,(44.,44.,43.),cavities*.79)
    c+=grey(6.7*gr+2.6*wear+2.3*bands)
    # Opposite flows leave a pair of dry tyre tracks per lane. Tire paths
    # drift slightly, with a shallower third line for heavier vehicles.
    strip=np.zeros_like(x)
    for k in (-1,1):
        for j in (-1,1):
            offset=k*164.+j*(74.+4.8*np.sin(x*tau/w+1.8*k))+.96*bands
            dx=side-offset
            t=np.exp(-(dx/18.)**2)
            v=np.exp(-((dx-13.*j)/24.)**2)
            strip+=t*(.82+.08*bands)+.42*v
    c=shade(c,(39.,43.,46.),sat(.23*strip+.054*bands))
    # Iron salts wash from beam seats and collect in the outside shoulder.
    gutter=350.-np.abs(side)
    c=shade(c,(138.,117.,84.),sat((56.-gutter)/61.+.043*wear)*.47)
    c*=grey(1.-.33*np.exp(-gutter/13.))
    # Thin branching cracks and old repaired seams, randomly distributed
    # across a twelve metre tile. The end rows match the expansion cover.
    fractures=Image.new('L',(w,h))
    dr=ImageDraw.Draw(fractures)
    def path(x,y,a,s,d=0):
        points=[(x,y)]
        for k in range(s):
            a+=random.gauss(.0,.39)
            x+=cos(a)*random.uniform(2.7,9.3)
            y+=sin(a)*random.uniform(2.7,9.3)
            points.append((x,y))
            if d<2 and k>2 and random.random()<.094:
                path(x,y,a+random.choice((-1,1))*random.uniform(.39,1.3),random.randrange(5,17),d+1)
        dr.line(points,random.randrange(45,99)if d else random.randrange(87,151),1 if d else random.choice((1,1,1,2)))
    for i in range(34):
        path(random.randrange(39,w-39),random.randrange(h),random.random()*tau,random.randrange(13,44))
    seams=np.asarray(fractures,dtype='f')/255.*fade
    c=shade(c,(25.,28.,30.),sat(seams*1.14+gaussian_filter(seams,1.17)*.37))
    # Small tar-filled repairs with a broken, recurring contour.
    q=Image.new('L',(w,h));dr=ImageDraw.Draw(q)
    for i in range(4):
        px=random.uniform(.07,.93)*w;py=random.uniform(.09,.91)*h
        length=random.randint(55,123);height=random.randint(13,44)
        dr.rounded_rectangle((px,py,px+length,py+height),radius=3,fill=random.randrange(41,81),outline=115,width=2)
    rough=sat(np.asarray(q)/255.+wear*.056)*fade
    c=shade(c,(47.,52.,54.),rough*.81)
    # Broken white centreline, retroreflective shoulders and winter salt.
    dash=np.abs(((distance-300.)+300.)%600.-300.)-153.
    core=np.maximum(np.abs(side)-5.9,dash)
    outer=np.abs(np.abs(side)-314.)-5.7
    mask=sat(.72-1.57*np.minimum(core,outer)+wear*.73+.47*gr)
    erode=sat(.77-.31*wear-.21*gr-.17*coarse*fade-.28*seams)
    c=shade(c,(219.,219.,205.),mask*erode)
    sand=sat(.73-(np.abs(np.abs(side)-338.)-1.71)*1.33+.63*gr)
    c=shade(c,(213.,181.,108.),sand*erode*.83)
    c+=grey(.91*gr)
    p.pixels(c)

def concrete(p,marine=False):
    p.new('cPier' if marine else 'cStone')
    x,y=p.grid()
    a=hills(p)
    q=.49*p.noise(26,79)+.42*p.noise(4,61)+.31*p.noise(8,19)
    c=shade((125.,125.,117.),(195.,190.,172.),sat(.56+.29*a+.16*q))
    s=p.noise(1)
    c+=grey(7.*s+4.*p.noise(3)-21.*sat(-s-1.71))
    for k in range(4):
        p0=round(p.h*k/4.)
        d=np.abs(y-p0)
        c+=grey(12.*(d<3)-37.*(d<1.6)+2.1*sat((p0-y)/11.))
    c=shade(c,(96.,66.,48.),sat(-q-.82)*.34)
    if marine:
        v=y/p.h+.041*a+.021*p.noise(4)
        wet=sat((v-.59)*6.)
        c=shade(c,(95.,101.,81.),wet*.71)
        c=shade(c,(54.,62.,54.),sat((v-.716)*14.)*sat(.89+.21*q+.11*s))
        c=shade(c,(151.,154.,124.),sat((v-.769)*18.)*sat(-.33-s-.23*a)*.71)
    p.pixels(c)
    for j in range(4):
        for i in range(3):
            u=84+i*172;v=83+j*191
            for b,d,color in ((8,2,'#b1aa94'),(7,0,'#625f55'),(5,1,'#858374'),(3,-1,'#6e6c63')):
                p.d.ellipse((u-b,v+d-b,u+b,v+d+b),fill=color)
    p.mottle(.51,.21,.23,1.14,.71)
def structural(p):
    for key in ('cSteel','cRib','cPipe','cGrit'):
        p.new(key)
        x,y=p.grid();w=p.w;h=p.h
        t=hills(p)
        d=np.minimum.reduce((x,w-1-x,y,h-1-y))
        v=.44*p.noise(51,11)+.32*p.noise(8,25)+.29*t
        c=shade((205.,202.,195.),(246.,245.,242.),sat(.58+.37*v))
        oxide=sat((16.+8.*t+7.*p.noise(2)-d)/14.)*sat(-.19-.53*p.noise(8)-.19*t)
        paint=sat((7.+2.*p.noise(2)+4.*p.noise(6)-d)*.5)
        c=shade(c,(181.,172.,153.),paint*.68)
        c=shade(c,(144.,84.,46.),oxide)
        c+=grey(8.*v-13.*np.exp(-d/14.))
        p.pixels(c)
        scratch(p,.94,.71)
    p.new('cWall')
    x,y=p.grid()
    t=hills(p)
    v=y/p.h
    c=shade((154.,153.,141.),(218.,213.,193.),sat(.62+.28*t))
    fade=sat((v-.42)*2.+.24*p.noise(19,41))
    c=shade(c,(99.,94.,81.),fade*.59)
    for i in range(4):
        u=63.+i*247.
        r=(x-u+v*5.)/(1.+v)
        rust=np.exp(-(r/8.71)**2)*sat(1.02-v+.18*t)
        c=shade(c,(138.,84.,51.),.78*rust)
        q=np.hypot((x-u)*1.41,y-37.)
        c=shade(c,(89.,82.,68.),sat(6.-q))
    p.pixels(c)
    p.mottle(.76,.43,.41,1.32,.82)
    p.new('cRail','#dad8ce')
    x,y=p.grid()
    c=p.array()
    for i in (27.,81.):
        d=(y-i)/18.
        c+=grey(37.*d*np.exp(-.5*d*d))
    p.pixels(c)
    scratch(p,1.1,.69)
    p.new('cJoint','#4a5353')
    for i in range(2,1022,21):
        v=88 if i%2 else 105
        p.d.polygon([(i,0),(i+12,0),(i+12,v-3),(i+9,v),(i+3,v),(i,v-3)],fill='#a5a69c',outline='#686b62')
        p.line((i+1,11,i+1,v-7),'#cccbbf',2)
        p.line((i+14,122,i+14,28),'#323736',6)
        if i%3==2:p.screw(i+6,19,3)
    p.line((0,117,1023,117),'#949890',7)
    scratch(p,.7,.53)
    p.new('cGrid','#363d3e')
    for x in range(1,510,8):
        p.line((x,0,x,p.h),'#8f9998',3)
        p.line((x,0,x,p.h),'#afb0a4',1)
    for y in range(1,160,29):
        p.line((0,y,512,y),'#818b88',4)
        p.line((0,y-1,512,y-1),'#c3c4b8',1)
    p.mottle(.7,.23,.33,.79,.53)
    p.new('cLugs','#a6aaa6')
    for i in range(26):
        for j in range(8):
            x=i*20+7;y=j*20+4
            a=6-12*((i+j)%2)
            p.line((x-5,y-a+1,x+6,y+a+1),'#5f6b6b',6)
            p.line((x-5,y-a-1,x+6,y+a-1),'#d0d5c9',3)
    p.mottle(.8,.71,.64,.92,.6)

NAVY='#133444';MILK='#eceadf';CYAN='#96c1c3';INK='#20272a';ALLOY='#939b96'
BLUE='#216182';SUN='#ebb74b';FIRE='#c74832';PALE='#cdc9b5';GOLD='#e4b359'
def signs(p):
    p.new('cName',NAVY)
    d=p.d
    d.rounded_rectangle((3,3,p.w-3,p.h-3),radius=16,outline=MILK,width=6)
    d.rectangle((19,15,104,168),fill='#21596b')
    d.polygon([(61,26),(48,57),(74,57)],fill=SUN)
    for k in (0,1):d.rectangle((42+k*31,68,51+k*31,123),fill=MILK)
    d.line([(27,88),(47,58),(78,58),(96,88)],fill=MILK,width=7)
    for j in (0,1):d.arc((32,115+15*j,67,133+15*j),0,180,fill=CYAN,width=4);d.arc((64,115+15*j,96,133+15*j),180,360,fill=CYAN,width=4)
    p.txt((128,29,351,65),'PONTE ALTO',MILK,1,tracking=15)
    p.line((131,112,478,112),CYAN,2)
    p.txt((130,128,233,27),'SCOGLIO ALTO',CYAN,1,tracking=16)
    p.txt((406,128,58,27),'19',SUN,1)
    p.mottle(.48,.47,.3,.81,.39)
    p.new('cRoute',BLUE)
    p.d.rounded_rectangle((3,4,500,151),radius=10,outline=MILK,width=6)
    p.txt((24,23,344,49),'Scoglio Alto',MILK,1)
    p.txt((24,91,270,37),'Porto Alba',MILK,1)
    for j in (0,1):
        c=460-j*21;t=46+j*62
        p.line((414,t,465,t),MILK,10)
        p.d.polygon([(476,t),(447,t-18),(447,t+18)] if not j else [(401,t),(430,t-18),(430,t+18)],fill=MILK)
    p.mottle(.5,.41,.38,.84,.42)
    p.new('cFlash','#22292b')
    for x in range(9,248,14):
        for y in range(9,149,14):
            p.d.ellipse((x-6,y-6,x+6,y+6),fill='#a6afa8',outline='#576462',width=2)
            p.d.ellipse((x-3,y-3,x+3,y+3),fill='#fffffa')
    p.mottle(.12)
    p.new('cMarker',MILK)
    p.d.rectangle((12,8,p.w-12,p.h-8),outline=INK,width=4)
    p.txt((45,39,164,72),'8.0 m',INK,1)
    for y,t in ((15,1),(137,-1)):
        p.d.polygon([(102,y),(146,y),(124,y+t*19)],fill=FIRE)
    p.mottle(.56,.36,.33,.91,.51)
    p.new('cChevron',INK)
    for x in (.0,81.,162.):
        p.d.polygon([(x+3,0),(x+37,0),(x+80,61),(x+37,122),(x+3,122),(x+47,61)],fill=SUN)
    p.mottle(.71,.81,.44,1.,.51)
    p.new('cStripe')
    p.stripe(p.w,p.h,ground='#292c2c',color='#dca743',pitch=73)
    p.mottle(.78,.97,.56,1.,.6)
    p.new('cWarning',MILK)
    p.d.rounded_rectangle((4,4,p.w-5,p.h-5),radius=8,outline=FIRE,width=7)
    p.d.rectangle((15,18,235,77),fill=FIRE)
    p.txt((58,28,133,39),'STOP',MILK,3)
    p.txt((24,95,203,31),'PONTE MOBILE',INK,1)
    p.txt((31,139,189,19),'ACCESSO RISERVATO',INK,1)
    p.mottle(.49,.53,.42)
    p.new('cGauge','#d1d1bc')
    p.d.ellipse((8,13,157,162),fill='#e8e4d1',outline=INK,width=5)
    for i in range(33):
        a=radians(-122.+244.*i/32.)
        q=47. if not i%4 else 54.
        p.line((82.+sin(a)*q,87.-cos(a)*q,82.+sin(a)*62.,87.-cos(a)*62.),FIRE if i>=26 else INK,3 if not i%4 else 1)
    for i in range(5):
        a=radians(-122.+244.*i/4.)
        p.txt((round(78+39*sin(a)),round(82-39*cos(a)),8,10),str(i*2),INK,1)
    p.txt((63,112,39,10),'PRESS',INK,1)
    p.line((78,93,105,49),FIRE,4);p.d.ellipse((76,81,88,93),fill=INK)
    p.txt((36,164,94,12),'IDR  04   A',INK,1)
    p.mottle(.37,.13,.21)
    p.new('cLever','#304146')
    p.d.rectangle((4,3,p.w-4,p.h-4),outline=PALE,width=2)
    p.txt((19,13,207,23),'PONTE ALTO',MILK,1,tracking=6)
    for j,(s,c)in enumerate((('ALZA',SUN),('ABBASSA',CYAN))):
        y=51+j*78
        p.txt((20,y,91+76*j,28),s,c,1)
        p.d.polygon([(205,y+1),(193,y+24),(217,y+24)] if not j else [(205,y+24),(193,y+2),(217,y+2)],fill=c)
    p.line((17,102,233,102),ALLOY,2)
    p.mottle(.59,.43,.57,.7,.49)
    p.new('cPanel','#4c5654')
    p.d.rectangle((4,3,p.w-4,p.h-4),outline=PALE,width=3)
    p.txt((13,14,221,24),'S. ALTO  P19',MILK,1,tracking=10)
    for i in range(3):
        y=52+i*28
        p.rows(18,y,204,21,4,PALE)
    p.code(42,142,171,24,MILK)
    p.mottle(.71,.87,.63,.94,.66)
    p.new('cLens','#8a938c')
    for i in range(0,79,6):p.line((i,3,i,104),'#e8e6d9',2)
    for j in range(2,104,9):p.line((2,j,72,j),'#b2b6ab',3)
    p.mottle(.47)
def build():
    p=atlas.Page()
    surface(p)
    concrete(p,True);concrete(p)
    structural(p)
    signs(p)
    p.new('white','white');p.paste()
    p.sheet.resize((1440,1440),Image.Resampling.LANCZOS).save(CACHE/'materials.png')
    path=CACHE/'Cross.tmp.png'
    p.sheet.save(path,compress_level=4)
    path.replace(OUTPUT/'Cross.png')
if __name__=='__main__':build()
