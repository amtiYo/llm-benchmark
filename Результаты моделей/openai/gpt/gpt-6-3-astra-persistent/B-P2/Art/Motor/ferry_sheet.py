"""Vela Bianca. Salt-streaked marine enamel, route markings, tile mural,
deck equipment, safety labels and public wayfinding for Porto Alba."""
from math import *
import random
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
from atlas import Page,FONT,FONTS
from sheet import rect

# One 2K sheet. The long panels repeat within each yard section, with the
# exterior livery and operating-company emblems laid over the steel.
rect('fhull',0,0,1024,384)
rect('ftread',1024,0,512,384)
rect('fplank',1536,0,448,384)
rect('fweb',1984,64,64,320)
for i,n in enumerate(('froad','fenamel','fglass','fwood')):rect(n,i*512,384,512,384)
rect('fname',0,768,1024,256)
rect('fport',1024,768,512,256)
rect('fsail',1536,768,256,256)
rect('fup',1792,768,256,256)
rect('ftile',0,1024,1024,256)
rect('fmap',1024,1024,512,256)
rect('fradar',1536,1024,256,256)
rect('fhelm',1792,1024,256,256)
rect('fstripe',0,1280,512,256)
rect('fvent',512,1280,512,256)
for i,n in enumerate(('fseal','fgrit','ffire','fvest')):rect(n,1024+i*256,1280,256,256)
rect('fco',0,1536,512,256)
rect('froute',512,1536,512,256)
for i,n in enumerate(('flow','fdrain','fmenu','fchair')):rect(n,1024+i*256,1536,256,256)
for i,n in enumerate(('fcar','fsalon','fbridge','fexit','fheight','ffwd','fcafe')):
    rect(n,i%4*512,1792+i//4*128,512,128)
rect('fkeys',1536,1920,256,128)
rect('fraft',1792,1920,256,128)
ARIAL=len(FONTS)
FONTS.append('Arial Bold.ttf')

NAVY='#112e3d';OCEAN='#144657';LAGOON='#217482';AQUA='#5aa7a4';ICE='#a2d4d0'
SUN='#f2b94c';GOLD='#d7a251';WHITE='#f5f2e7';SAND='#e3cdab';SALT='#d5d4cb'
CLAY='#b25338';ALERT='#c35437';ORANGE='#e68c38';STEEL='#737a74';CHAR='#18262e'
BLACK='#101820';TEA='#287368';EMBER='#ca5d35';DARK='#1f3a43';LEMON='#ffde81'
def rgb(v):return np.array(v,dtype='f')
def mix(a,b,q):return a+(b-a)*q
def sat(a):return np.clip(a,0.,1.)
def grey(v):return np.asarray(v)[...,None]
def shade(a,b,t):return mix(rgb(a),rgb(b),grey(t))
def fbm(p):return .51*p.noise(41)+.29*p.noise(21)+.21*p.noise(8)+.09*p.noise(3)
def plate(p,base=(217.,219.,208.),scratch=.63,stain=.64,rust=.42):
    x,y=p.grid()
    u=x/p.w;v=y/p.h
    grain=8.*p.noise()+7.*p.noise(3)+12.*fbm(p)
    drips=.68*p.noise(2,61)+.47*p.noise(7,91)+.26*p.noise(3,8)
    shade0=sat(.87*drips-.91)*stain
    scab=sat(.93*p.noise(3,5)+.52*p.noise(1)-1.81)*scratch
    lines=.45*p.noise(3,67)+.38*p.noise(6,84)+.38*p.noise(13,147)
    alum=np.minimum(u,1.-u)
    fall=np.maximum(np.exp(-v*5.),np.exp(-(1.-v)*8.))
    oxide=rust*sat(.79*lines+.43*drips+fall+np.exp(-alum*73.)*.39-.97)
    raw=rgb(base)+grey(grain-26.*shade0)
    raw=shade(raw,(98.,79.,63.),oxide*.77)
    raw=shade(raw,(58.,50.,43.),scab*.72)
    p.pixels(raw)
def salt(p):
    p.new('fhull')
    plate(p,(225.,226.,219.),.43,.93,.87)
    for i in range(13):
        x=random.randrange(16,p.w-12);y=random.randrange(2,p.h//2)
        for t in range(11):
            a=random.randrange(-5,5)
            b=random.randrange(14,79)
            c=random.choice(('#c5a587','#c49b71','#b2957c','#998a7e'))
            p.line((x+a,y+abs(a),x+a-1,y+b-int(3*abs(a))),c)
    for h in (6,p.h-13):
        p.line((0,h+1,p.w,h+1),'#f0ede1')
        p.line((0,h,p.w,h),'#b2b4ad')
    for x in (11,501,p.w-23):
        p.line((x+1,0,x+1,p.h),'#e9ecdf')
        p.line((x,0,x,p.h),'#b2b8ae')
    p.mottle(.42,.54,.31,.73,.11)
    p.new('fenamel')
    plate(p,(235.,233.,221.),.37,.54,.48)
    for i in (0,p.w-1):
        p.line((i,1,i,p.h),'#b2b6b5',2)
    for i in range(17,p.h-9,43):
        for x in (7,p.w-8):
            p.d.ellipse((x-2,i-2,x+2,i+3),'#979b95')
            p.d.ellipse((x-2,i-1,x+1,i+1),'#e1e2d9')
    p.mottle(.37,.32,.16,.68,.12)
    p.new('fgrit')
    plate(p,(222.,221.,214.),.71,.66,.42)
    p.mottle(.54,.91,.01,.88)
    p.new('fseal')
    x,y=p.grid()
    a=193.+7.*p.noise()+5.*p.noise(2)+11.*p.noise(11,2)+9.*fbm(p)
    a-=29.*sat(.62*p.noise(2,5)+.41*p.noise(6,14)-.8)
    p.pixels(rgb((11.,12.,13.))+grey(a))
    p.mottle(.81,.64,.31,.88)
    p.new('fweb')
    x,y=p.grid()
    v=196.-21.*np.cos(x*3.1)*np.sin(y*2.7)-11.*np.cos((x-y)*2.65)
    a=(x%22)<2
    v+=4.*p.noise(3,61)+4.2*p.noise()+13.*a
    p.pixels(np.repeat(grey(v),3,axis=-1));p.mottle(.43,.11,.11)
    p.new('fglass')
    x,y=p.grid();u=x/p.w;v=y/p.h
    wobble=.0019*p.noise(4,77)+.0023*fbm(p)
    sky=v+.119*u+.018*np.sin(3*u)+wobble
    a=shade((94.,144.,164.),(26.,55.,62.),sat(sky*1.14))
    a=shade(a,(29.,48.,53.),sat((sky-.65)*91.))
    a=shade(a,(63.,99.,109.),sat((sky-.66)*5.))
    a+=grey(1.7*p.noise()+3.6*p.noise(41,7)+26.*np.exp(-((sky-.62)/.032)**2))
    beam=(u-.24*v+.042*sky)
    a-=grey(18.*sat((.028-np.abs(beam-.21))*116.)+13.*sat((.019-np.abs(beam-.78))*123.))
    a+=grey(8.*np.exp(-((beam-.20)/.007)**2)+.9*p.noise(4,81))
    p.pixels(a);p.mottle(.12,.03,.35,.27,.12)
    p.new('fvent','#222e31')
    for y in range(8,p.h-5,17):
        p.line((0,y+1,p.w,y+1),'#435055',11)
        p.line((0,y-3,p.w,y-3),'#acbbb8',2)
        p.line((0,y+6,p.w,y+6),'#293034',2)
    for x in (6,179,339,p.w-5):
        p.line((x,0,x,p.h),'#7a8483',8)
        p.line((x-3,0,x-3,p.h),SALT,2)
    p.mottle(.76,.38,.54,.86,.27)

def decks(p):
    p.new('ftread')
    x,y=p.grid()
    u=(x+y)%33;v=(x-y)%33
    d=np.minimum(np.hypot((u-8)*.7,(v-8)*2.4),np.hypot((u-24)*2.4,(v-24)*.7))
    rough=10.*fbm(p)+7.*p.noise()
    v=214.+rough-57.*sat((5.9-d)*1.3)+73.*sat((4.3-d)*1.7)
    v+=29.*(np.roll(d,1,axis=0)<4.)
    p.pixels(rgb((.0,2.,4.))+grey(v))
    p.mottle(.64,1.52,.23,1.23,.56)
    p.new('froad')
    x,y=p.grid()
    g=.65*p.noise(7,41)+.29*p.noise(14,59)+.22*p.noise(2,11)+.34*fbm(p)
    lanes=.31*np.sin(x*.027)+.63*np.cos(x*.054)+.21*p.noise(2,57)
    v=211.+9.*p.noise()+8.*p.noise(4)+16.*fbm(p)-32.*sat(g-.41)-29.*sat(lanes*.68-.19)
    v-=45.*sat(.56*p.noise(9)+.55*p.noise(3)+.21*p.noise()-.95)
    p.pixels(rgb((4.,7.,6.))+grey(v))
    for k in range(4):
        a=random.randrange(16,p.w-57)
        h=random.randrange(68,p.h-32)
        for j in range(6):
            b=a+random.randrange(-5,7)
            p.line((b,h//3,b+j*.16,h),random.choice(('#a3aba7','#b2b8b2','#9da299')))
    p.mottle(.76,1.83,.24,1.6,.19)
    p.new('fplank')
    x,y=p.grid()
    u=x+1.1*p.noise(27,121)
    a=np.sin(u*.32+.68*p.noise(9,53))
    v=16.*fbm(p)+8.*p.noise(3,61)+6.*p.noise()+a*5.
    col=rgb((187.,157.,114.))+grey(v)
    for i in range(9):
        x0=round(p.w*i/9.);x1=round(p.w*(i+1)/9.)
        col[:,x0:x1,:]+=p.rng.normal() * 8.
    p.pixels(col)
    for i in range(10):
        x=round(p.w*i/9.)
        p.line((x+2,0,x+2,p.h),'#e2cb9e')
        p.line((x,0,x,p.h),'#5a5144',2)
        for y in (16,p.h-17):
            for d in (-8,8):
                p.d.ellipse((x+d-1,y-1,x+d+1,y+1),'#725f4c')
        if i%2==1:
            y=random.randrange(18,p.h-16)
            p.line((x,y,x+49,y),'#846e56')
    p.mottle(.41,.44,.28,.96,.06)
    p.new('fwood')
    x,y=p.grid()
    g=y+4.*p.noise(91,37)+1.4*p.noise(66,13)+3.*np.sin(x*.014+.5*np.cos(y*.039))
    v=4.*p.noise()+6.*p.noise(83,3)+10.*p.noise(78,9)+7.*np.sin(.84*g)+6.*np.cos(g*.24)
    p.pixels(rgb((187.,139.,96.))+grey(v));p.mottle(.32,.23,.26,.71)
    p.new('fchair')
    x,y=p.grid()
    t=np.cos(.71*(x+y))*.2+.53*np.cos(1.47*(x-y))+.15*np.sin(y*.91)
    v=189.+18.*t+7.*fbm(p)+6.*p.noise(2)+7.*p.noise()
    p.pixels(rgb((3.,3.,1.))+grey(v));p.mottle(.32,.1,.76)
    p.new('fdrain')
    x,y=p.grid();u=x%17.-8.;v=y%23.-11.
    d=np.hypot(u,np.maximum(0.,np.abs(v)-4.5))
    a=shade((25.,32.,34.),(147.,152.,148.),sat((d-4.9)*4.))
    a+=grey(37.*np.roll(sat((4.9-d)*4.),1,axis=0))
    p.pixels(a);p.mottle(.62,.54,.43,1.1)

def sail(p,x,y,r):
    # Same paired sails and sun as the terminal's brand artwork.
    def c(u,v):return x+r*u/100.,y+r*v/100.
    q=c(27,-14);s=r*.46
    p.d.ellipse((q[0]-s,q[1]-s,q[0]+s,q[1]+s),SUN)
    for a in (((6,-94),(-89,32),(-8,22)),((14,-83),(-2,20),(72,34)),
              ((-92,41),(-27,31),(77,44),(62,64),(-39,56),(-78,61))):
        p.d.polygon([c(*q)for q in a],WHITE)
    p.line([(x-r*.87+i*r*1.72/63.,y+r*(.76+.06*sin(i*tau/63.+pi*.62)))for i in range(64)],ICE,max(1,int(r*.082)))

def badges(p):
    p.new('fname',NAVY)
    p.txt((84,33,849,124),'VELA BIANCA',WHITE,ARIAL,tracking=13)
    p.line((42,176,974,176),AQUA,4)
    p.txt((282,194,449,35),'P O R T O   A L B A',WHITE,ARIAL)
    p.mottle(.38,.47,.07,.63,.11)
    p.new('fport',WHITE)
    p.txt((29,54,452,66),'VELA BIANCA',NAVY,ARIAL,tracking=10)
    p.txt((132,145,244,36),'PORTO  ALBA',LAGOON,1,tracking=14)
    p.line((38,209,466,209),GOLD,5)
    p.mottle(.51,.42,.3,.71,.12)
    p.new('fsail',NAVY)
    sail(p,130,128,116)
    p.mottle(.27,.26,.12,.58,.14)
    p.new('fco',WHITE)
    sail(p,93,125,83)
    p.d.rectangle((0,0,191,250),NAVY)
    sail(p,99,128,96)
    p.txt((217,54,228,59),'ALBA',NAVY,ARIAL,tracking=13)
    p.txt((217,134,258,58),'MARE',LAGOON,ARIAL,tracking=12)
    p.mottle(.36,.39,.09,.63,.18)
    p.new('froute',NAVY)
    p.d.rounded_rectangle((14,17,141,228),16,LAGOON)
    p.txt((29,41,98,27),'LINEA',WHITE,1,tracking=10)
    p.txt((30,84,96,123),'01',WHITE,0)
    p.txt((167,39,299,45),'PORTO ALBA',WHITE,ARIAL,tracking=8)
    p.line((177,122,463,122),AQUA,7)
    for x,c in ((177,SUN),(463,WHITE)):
        p.d.ellipse((x-12,110,x+12,134),c)
    p.txt((167,165,271,45),'SAN VERO',ICE,ARIAL,tracking=10)
    p.mottle(.34,.23,.11,.64,.07)
    p.new('fstripe')
    p.stripe(p.w,p.h,'#2d3230','#eab642',91)
    p.mottle(.81,2.1,.38,1.2,.19)
    p.new('fup',OCEAN)
    q=[(43,187),(84,187),(84,148),(125,148),(125,109),(166,109),(166,70),(207,70)]
    p.line(q,WHITE,17)
    p.line((30,125,113,42),SUN,13)
    p.line((54,42,113,42,113,101),SUN,13)
    p.line((37,216,218,216),AQUA,8);p.mottle(.38,.54,.32)
    p.new('flow',LAGOON)
    p.d.polygon([(121,24),(222,120),(193,150),(150,106),(148,215),(98,215),(98,106),(55,150),(25,120)],WHITE)
    p.mottle(.63,1.31,.49)

def mosaic(p):
    # A companion terrazzo mural to the Porto Alba waiting room. The outer
    # islands flank a narrow sunlit channel with an approaching local ferry.
    p.new('ftile','#80ced2')
    x,y=p.grid();u=x/p.w;v=y/p.h
    a=shade((85.,157.,175.),(240.,200.,137.),sat((v-.14)*1.98))
    sea=shade((29.,99.,116.),(55.,152.,150.),sat(.61+.32*np.sin(v*71.+np.sin(u*19.))+.16*p.noise(51,5)))
    a=shade(a,sea,sat((v-.57)*173.))
    glitter=sat(1.-np.abs(u-.66)*19.+.31*p.noise(21,3))*sat((v-.58)*311.)
    a=shade(a,(241.,189.,84.),glitter)
    p.pixels(a)
    p.d.ellipse((603,31,737,165),SUN)
    p.d.rectangle((592,143,741,158),'#dda54f')
    p.line((592,148,746,148),'#ffdf9a',7)
    p.d.polygon([(0,62),(93,78),(162,51),(227,82),(290,77),(481,140),(74,161),(0,144)],LAGOON)
    p.d.polygon([(0,98),(116,82),(192,105),(283,131),(388,167),(84,189),(0,192)],OCEAN)
    p.d.polygon([(701,144),(765,118),(832,112),(942,66),(1024,72),(1024,154)],OCEAN)
    p.d.polygon([(837,158),(922,125),(983,129),(1024,88),(1024,179)],LAGOON)
    for i in range(19):
        x=random.randrange(6,291);y=random.randrange(105,143)
        w=random.randrange(14,31);h=random.randrange(19,43)
        p.d.rectangle((x,y-h,x+w,y),random.choice((SAND,WHITE,SALT)))
        p.d.polygon([(x-2,y-h),(x+w+2,y-h),(x+.5*w,y-h-11)],CLAY)
        p.d.rectangle((x+6,y-h+5,x+11,y-h+12),NAVY)
    p.d.polygon([(82,146),(91,48),(121,48),(130,146)],WHITE)
    p.d.rectangle((88,63,124,81),CLAY);p.d.rectangle((85,97,128,112),CLAY)
    p.d.rectangle((88,30,123,53),NAVY);p.d.rectangle((99,33,112,47),SUN)
    p.d.polygon([(84,31),(126,31),(105,15)],CLAY)
    p.d.polygon([(453,187),(609,189),(595,208),(468,208)],NAVY)
    p.d.rectangle((474,156,582,190),WHITE);p.d.rectangle((488,140,572,157),WHITE)
    p.line((495,151,563,151),OCEAN,7)
    p.d.rectangle((488,114,506,144),LAGOON)
    for x in range(488,579,14):p.d.rectangle((x,172,x+8,179),LAGOON)
    for x,y,r in ((522,53,24),(556,31,17),(774,84,23),(825,62,18)):
        p.line((x-r,y,x,y+7,x+r,y-3),WHITE,4)
    p.line((688,207,763,199,854,180),WHITE,5)
    p.line((268,202,376,193,428,194),ICE,4)
    p.line((139,225,222,215,377,219),AQUA,7)
    p.line((418,215,565,217,641,215),WHITE,6)
    p.line((715,229,813,218,899,223,971,207),ICE,6)
    a=p.array()
    x,y=p.grid()
    u=x+.33*p.noise(41)+.18*p.noise(7)
    v=y+.49*p.noise(36)+1.87*np.sin(.028*u+.04*y)
    i=np.minimum(((u//5.)*5.+2.).astype(int),p.w-1).clip(0)
    j=np.minimum(((v//5.)*5.+2.).astype(int),p.h-1).clip(0)
    border=np.minimum(np.mod(u,5.),np.mod(v,5.))
    a=.71*a[j,i]+.29*a
    variation=p.rng.normal(size=(p.h//5+2,p.w//5+2))
    a+=grey(13.*variation[j//5,i//5]+3.8*p.noise())
    a=shade(a,(203.,187.,141.),.56*sat((.72-border)*1.7))
    p.pixels(a)
    p.mottle(.24,.09,.16)
    p.new('fmap',NAVY)
    p.txt((21,16,239,24),'ARCIPELAGO',WHITE,ARIAL,tracking=13)
    p.txt((334,18,151,21),'LINEA  01',ICE,1,tracking=12)
    p.line((21,53,486,53),AQUA,3)
    for x,y,w in ((59,168,41),(455,85,32),(241,102,13),(273,187,17),(291,176,12)):
        a=[(x+w*random.uniform(.91,1.23)*cos(i*tau/21.),y+w*random.uniform(.56,1.1)*sin(i*tau/21.))for i in range(21)]
        p.d.polygon(a,LAGOON,ICE)
    line=[(87,158),(146,149),(188,111),(229,134),(277,156),(359,148),(394,102),(432,96)]
    p.line(line,WHITE,3)
    for a,b in zip(line,line[1:]):
        p.d.ellipse((a[0]-2,a[1]-2,a[0]+2,a[1]+2),AQUA)
    for x,y in (line[0],line[-1]):
        p.d.ellipse((x-8,y-8,x+8,y+8),SUN,NAVY)
    p.txt((27,212,159,18),'PORTO ALBA',WHITE,ARIAL,tracking=9)
    p.txt((331,185,131,18),'SAN VERO',WHITE,ARIAL,tracking=9)
    p.mottle(.24,.17,.41)

def aids(p):
    p.new('fradar',BLACK)
    for i in range(4):p.d.ellipse((18+i*24,15+i*24,229-i*24,226-i*24),outline=TEA,width=1)
    for i in range(24):
        t=i*tau/24.
        p.line((124+cos(t)*98,121+sin(t)*98,124+cos(t)*106,121+sin(t)*106),ICE)
    p.line((124,15,124,226),TEA);p.line((18,121,229,121),TEA)
    p.d.polygon([(124,121),(153,25),(182,41)],'#365d50')
    p.line((124,121,183,42),LEMON,2)
    for i in range(37):
        a=random.random()*tau;r=random.uniform(15,86)
        x=124+r*cos(a);y=121+r*sin(a)
        p.line((x,y,x+3,y-2),random.choice((ICE,'#71e8a3',LEMON)),2)
    p.txt((6,7,43,12),'HDG',ICE,1);p.txt((195,7,46,12),'048',LEMON,1)
    p.txt((6,229,105,14),'ALBA  01',ICE,4)
    p.mottle(.13,.01,.27)
    p.new('fhelm',DARK)
    for j in range(3):
        for i in range(3):
            x=44+i*82;y=41+j*80
            p.d.ellipse((x-36,y-36,x+36,y+36),BLACK,STEEL,3)
            for k in range(11):
                a=tau*(.37+k*.076)
                p.line((x+23*cos(a),y+23*sin(a),x+27*cos(a),y+27*sin(a)),SALT,2)
            a=tau*(.37+.076*random.randrange(3,9))
            p.line((x,y,x+21*cos(a),y+21*sin(a)),ORANGE,3)
            p.d.ellipse((x-4,y-4,x+4,y+4),WHITE)
            p.txt((x-10,y+11,21,6),('RPM','V','OIL','PS','A','HZ','ALT','H','KTS')[3*j+i],SALT,1)
    p.mottle(.41,.22,.33)
    p.new('fkeys','#435052')
    for j in range(4):
        for i in range(9):
            x=7+i*27;y=6+28*j
            c=(LAGOON,STEEL,NAVY,TEA,STEEL,BLACK,BLACK,ALERT,SUN)[i]
            p.d.rounded_rectangle((x,y,x+21,y+21),4,c,BLACK,2)
            p.line((x+5,y+7,x+16,y+7),SALT,2)
    p.mottle(.27,.21,.21)
    p.new('ffire',ALERT)
    p.d.rectangle((8,8,241,241),outline=WHITE,width=4)
    p.txt((39,186,172,26),'IDRANTE',WHITE,ARIAL,tracking=13)
    p.d.ellipse((38,32,175,169),outline=WHITE,width=17)
    p.d.ellipse((75,69,138,132),outline=WHITE,width=15)
    p.line((164,86,203,86,203,142),WHITE,15)
    p.d.polygon([(192,154),(215,154),(209,140),(196,140)],WHITE)
    p.mottle(.41,.53,.27)
    p.new('fvest',TEA)
    p.d.rectangle((8,8,241,241),outline=WHITE,width=4)
    p.d.ellipse((99,21,151,73),WHITE)
    for s in (-1,1):
        p.d.polygon([(125+s*x,y)for x,y in ((17,69),(64,78),(72,168),(7,168),(7,107))],WHITE)
        p.line((125+s*11,141,125+s*64,141),TEA,9)
    p.txt((24,193,201,23),'SALVAGENTI',WHITE,ARIAL,tracking=10)
    p.mottle(.36,.41,.19)
    p.new('fmenu',OCEAN)
    p.txt((17,17,160,29),'BISTRO',WHITE,ARIAL,tracking=13)
    p.line((17,62,228,62),AQUA,4)
    for i,word in enumerate(('ESPRESSO','CAPPUCCINO','LIMONATA','FOCACCIA','GELATO')):
        y=82+i*32
        p.txt((18,y,13*len(word),14),word,WHITE if i%2 else ICE,ARIAL,tracking=8)
        p.txt((176,y,45,14),('1.50','2.40','2.50','4.20','3.50')[i],SUN,1)
    p.mottle(.37,.32,.16)
    p.new('fraft',WHITE)
    p.txt((14,12,215,34),'ZATTERA',NAVY,1,tracking=9)
    p.txt((18,58,43,49),'25',NAVY,0)
    p.rows(78,59,157,49,6,LAGOON);p.mottle(.39,.13,.17)
    for key,text,bg,fg in (('fcar','01    GARAGE',OCEAN,WHITE),('fsalon','02    SALONE',LAGOON,WHITE),
                           ('fbridge','03    PONTE SOLE',NAVY,WHITE),('fexit','USCITA    EXIT',TEA,WHITE),
                           ('fheight','4,20 m',WHITE,CHAR),('ffwd','PRUA   FWD',LAGOON,WHITE),
                           ('fcafe','CAFFÈ    ALBA',NAVY,WHITE)):
        p.new(key,bg)
        if key=='fheight':
            for x in (71,433):
                p.line((x,19,x,93),ALERT,11)
                p.line((x-24,72,x,95,x+24,72),ALERT,11)
            p.txt((137,24,235,72),text,fg,ARIAL)
        else:
            p.txt((28,32,450,55),text,fg,ARIAL,tracking=8)
            p.line((31,103,148,103),SUN if key!='fexit' else ICE,5)
        p.mottle(.37,.31,.23)
def build():
    p=Page()
    salt(p);decks(p);badges(p);mosaic(p);aids(p)
    p.export('MotFerry')
if __name__=='__main__':build()
