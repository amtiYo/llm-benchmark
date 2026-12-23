"""Salt-stained surfaces and paintwork of C-74 KESTREL."""
from sheet import rect
from atlas import Page
import math,random
import numpy as np
from PIL import Image,ImageDraw
rect('tide',0,0,768,512)
rect('nonskid',768,0,512,512)
rect('plate',1280,0,384,384)
rect('weld',1280,384,384,128)
rect('hatch',1664,0,256,512)
rect('strips',1920,0,64,512)
rect('lashing',1984,64,64,448)
rect('number',0,512,384,256)
rect('name',0,768,384,128)
rect('catwalk',0,896,384,128)
rect('windows',384,512,384,256)
rect('shutter',384,768,384,256)
rect('fire',768,512,256,384)
rect('outlet',768,896,256,128)
rect('badge',1024,512,256,256)
rect('pennant',1024,768,384,256)
rect('caut',1280,512,128,256)
rect('corr',1408,512,256,512)
rect('mesh',1664,512,384,256)
rect('scan',1664,768,384,256)
rect('tarpaulin',0,1024,384,384)
rect('stow',0,1408,384,128)
rect('rib',384,1024,384,512)
rect('plenum',768,1024,384,384)
rect('depth',768,1408,384,128)
rect('hangar',1152,1024,384,128)
rect('zone',1152,1152,384,128)
rect('board',1152,1280,384,128)
rect('gun',1152,1408,384,128)
rect('grate',1536,1024,512,512)
rect('weather',0,1536,768,512)
rect('dome',768,1536,384,384)
rect('arrowship',768,1920,384,128)
rect('lock',1152,1536,384,384)
rect('warningnav',1152,1920,384,128)
rect('skid',1536,1536,512,512)

def grime(p,strength=1,fade=False):
    x,y=p.grid()
    w,h=p.w,p.h
    r=p.noise(4,93)+p.noise(11,99)+p.noise(45,180)*.9
    rust=np.clip(.53*r-.76,0,1)*strength
    run=p.noise(2,32)*6+p.noise(8,70)*7+p.noise(39,87)*6
    v=p.array()+run[:,:,None]
    if fade:
        f=np.maximum(0,(y/h-.68))*148
        v-=f[:,:,None]
    p.pixels(v-rust[:,:,None]*np.array([24,56,74]))
    p.mottle(.61,.32,.11,.73,.68)
def hull(p):
    for name in ('tide','weather'):
        p.new(name,'#eaeceb')
        w,h=p.w,p.h
        for y in (0,167,339,504):
            p.line((0,y,w,y),'#c0c3c4',2)
            p.line((0,y+2,w,y+2),'#fbfbf7',2)
        for i,x in enumerate((495,275,382)):
            t=i*168
            p.line((x,t,x,t+167),'#bcc2c4',2)
            p.line((x+1,t,x+1,t+167),'#fffbf6')
            for k in range(t+3,t+160,9):
                p.line((x-2,k,x+3,k),'#c4c6c3',2)
        for i in range(10):
            x=random.randrange(w-27)+7;y=random.choice((6,168,341))
            if random.random()>.57:
                p.d.ellipse((x-4,y-4,x+4,y+4),fill='#676663')
            for j in range(7):
                ln=random.randrange(18,144)
                a=x+random.randrange(-5,5)
                for k in range(ln):
                    st=1-k/ln
                    p.line((a,y+k,a+1,y+k),(round(234-35*st),round(235-84*st),round(232-93*st)))
        grime(p,.73,name=='tide')
    for key in ('nonskid','skid'):
        p.new(key,'#dadcdb')
        w,h=p.w,p.h;x,y=p.grid()
        # Coarse rolled grit, broad rubber scuffs and pressure-washed stripes.
        v=p.noise()*12+p.noise(3)*5+p.noise(61)*9+p.noise(8,104)*8
        u=np.abs(p.noise(53,66)+p.noise(17)*.52)-1.4
        v-=np.clip(1.7*u,0,1)*22
        for i in range(9):
            xc=random.uniform(-80,580);yc=random.uniform(-180,620)
            d=np.sqrt((x-xc)**2+(y-yc)**2)
            v-=np.maximum(0,1-np.abs(d-random.uniform(118,401))*.11)*random.uniform(9,43)
        p.pixels(p.array()+v[:,:,None])
        if key=='skid':
            for j in range(16):
                for i in range(17):
                    x,y=31*i+5,31*j+8
                    s=1 if (i+j)%2==0 else -1
                    for a,col in ((0,'#939493'),(2,'#fdfcf8')):
                        p.line((x-9,y+a-9*s,x+9,y+a+9*s),col,4)
        p.mottle(.75,2,.07,1.12,.21)
    p.new('plate','#e5e8e9')
    w,h=p.w,p.h
    for i,c in ((1,'#bcc0bf'),(3,'#f3f4f4')):
        p.d.rectangle((i,i,w-2-i,h-2-i),outline=c,width=2)
    for x in range(22,w,43):
        for y in (9,h-10):
            p.d.ellipse((x-2,y-2,x+2,y+2),fill='#b5b8b8')
            p.d.ellipse((x-2,y-2,x+1,y+1),fill='#fafaf6')
    grime(p,.5)
    p.new('weld','#bec2c3')
    for y in (3,12,108,116):p.seam(0,y,p.w,y)
    for x in range(19,p.w,34):
        for y in (26,94):p.screw(x,y,5,True)
    p.mottle(.77,.42,.26,.7,.62)
    p.new('hatch','#838f96')
    d=p.d;w,h=p.w,p.h
    for i,r,c in ((2,30,'#a8b2b4'),(7,28,'#515d62'),(12,21,'#242a2d'),(17,18,'#b4bebe'),(20,18,'#838f95')):
        d.rounded_rectangle((i,i,w-i-1,h-i-1),radius=r,fill=c)
    for j in range(5):
        y=33+j*90
        for i,c in ((1,'#576369'),(5,'#b7c1c2'),(6,'#889399'),(12,'#727f87')):
            d.rounded_rectangle((34+i,y+i,w-36-i,y+80-i),12,fill=c)
    d.rectangle((43,42,204,106),fill='#323a3e',outline='#ced4cf',width=2)
    p.txt((54,52,138,20),'KEEP SHUT','#e8e6d9',2)
    p.txt((65,79,113,16),'AT SEA','#dec387',2)
    d.ellipse((87,390,161,464),outline='#afb5b1',width=8)
    p.txt((105,410,40,34),'Z','#d4d7c8',3)
    for x in (10,w-10):
        for y in range(40,481,54):p.screw(x,y,5)
    grime(p,.57)
    p.new('strips','#1d2529')
    for y in range(-90,p.h,75):
        p.d.polygon([(0,y),(p.w,y+43),(p.w,y+80),(0,y+37)],fill='#efb83d')
    p.mottle(1.1,1.88,.41,1.2,.72)
    p.new('lashing','#dfd8bf')
    for x in range(1,59,3):
        p.line((x,0,x,p.h),random.choice(['#958d72','#b2ab9a','#efe8d3']),2)
    for y in range(0,p.h,10):
        for x in (6,p.w-7):p.line((x,y,x,y+5),'#766e5b',2)
    p.mottle(.83,.13,.48,1.4,.61)
def crests(p):
    p.new('number','#929da2')
    p.txt((37,11,308,216),'74','#25313b',1,False,tracking=29)
    p.txt((27,22,308,216),'74','#f2f1e7',1,False,tracking=29)
    grime(p,.75)
    p.new('name','#859096')
    p.txt((14,17,349,77),'KESTREL','#e1e3d8',1,tracking=44)
    p.line((14,106,362,106),'#dfd5ba',3)
    grime(p,.83)
    p.new('catwalk','#484f52')
    p.txt((11,13,351,92),'KEEP   CLEAR','#cec8a3',0,True,tracking=20)
    p.mottle(1.73,2,.11,1.5,.51)
    p.new('windows','#31475a')
    x,y=p.grid();w,h=p.w,p.h
    t=y/h+x/w*.14
    r=41+np.maximum(0,.61-t)*82+np.tanh((.69-t)*33)*12+p.noise(84,26)*3+p.noise(23,7)
    r+=np.cos(t*7.1)*12
    a=np.stack((r*.72,r*.95,r*1.12),axis=2)
    p.pixels(a)
    for xx in (32,85,195,282,353):
        yy=random.randrange(157,207)
        p.line((xx,yy,xx+9,yy),'#988365',3)
    p.mottle(.44,.16,.41,.61,.53)
    p.new('shutter','#323738')
    w,h=p.w,p.h
    for y in range(0,h,17):
        for k in range(11):
            a=157-k*9
            p.line((0,y+k,w,y+k),(a-4,a+1,a+3))
        p.line((0,y,w,y),'#c8d1d1',2)
    for x in (10,126,249,366):
        p.line((x,0,x,h),'#262c2e',12);p.line((x+2,0,x+2,h),'#737e82',8)
        for y in (9,h-9):p.screw(x,y,4)
    grime(p,.87)
    p.new('fire','#964035')
    p.d.rectangle((5,5,p.w-5,p.h-5),outline='#d7cfb9',width=4)
    p.txt((29,27,p.w-58,48),'FIRE','#ecdcc5',3)
    p.txt((32,280,p.w-64,28),'HOSE  REEL','#f1e4ce',2)
    for t in range(6):
        a=43+t*12;b=98+t*12
        p.d.arc((a,b,206-t*12,260-t*12),24,360,fill='#e8dfc7',width=7)
    p.line((128,179,187,209,211,213),'#e8dfc7',10)
    p.line((208,214,220,217),'#e8dfc7',20)
    p.rows(32,329,182,27,5,'#d7c8a9')
    p.mottle(.93,.72,.44,.74,.46)
    p.new('outlet','#303839')
    p.txt((15,10,218,49),'HYD • 14','#d9d9c9',0)
    p.rows(16,71,109,31,5,'#d1d2c2')
    p.code(134,69,101,36,'#c7c7b9')
    p.mottle(.83,.48,.34,.81,.21)
    for key in ('badge','pennant'):
        p.new(key,'#1b2b38')
        w,h=p.w,p.h;c=w//2
        if key=='pennant':
            p.d.polygon([(0,0),(w,h-31),(w,h),(0,31)],fill='#e9e9d9')
            p.d.polygon([(w,0),(0,h-31),(0,h),(w,31)],fill='#e9e9d9')
            p.d.rectangle((0,105,w,145),fill='#b04a35')
        for r,col in ((117,'#dfdac4'),(110,'#233342'),(99,'#dfd6b3'),(96,'#162736')):
            p.d.ellipse((c-r,125-r,c+r,125+r),fill=col)
        p.d.polygon([(c-75,97),(c-29,66),(c+72,66),(c-6,99),(c+46,117),(c-27,117)],fill='#dbdece')
        p.d.polygon([(c+61,113),(c-15,176),(c-13,134)],fill='#d8a24a')
        for j in range(2):
            pts=[(x,183+j*12+4*math.cos(x*.17))for x in range(c-54+j*12,c+54-j*12)]
            p.line(pts,'#e0deca',4)
        p.mottle(.72,.1,.15,1.14,.28)
    p.new('caut','#edb13c')
    p.d.rectangle((3,3,p.w-4,p.h-4),outline='#312e26',width=3)
    p.d.polygon([(60,14),(11,98),(109,98)],outline='#34352f',width=6)
    p.txt((50,39,20,45),'!','#332f26',3)
    p.txt((11,115,100,23),'CAUTION','#312f2c',2)
    p.rows(16,152,90,44,7,'#37362e')
    p.code(15,209,89,24,'#312f2a')
    p.mottle(.82,.53,.42)
def panels(p):
    p.new('corr','#e1e4e6')
    x,y=p.grid()
    q=2*np.pi*x/42
    p.pixels(p.array()+(np.tanh(np.cos(q)*5)*21+np.sin(q)*25-21)[:,:,None])
    grime(p,.67)
    p.new('mesh','#454d52')
    w,h=p.w,p.h
    for x in range(-h,w+h,13):
        for s in (-1,1):p.line((x,0,x+h*s,h),'#a2afae',3)
    for x in range(12,w,88):p.line((x,0,x,h),'#76828a',8)
    p.mottle(.72,.44,.51)
    p.new('scan','#55636b')
    for y in range(6,p.h-5,11):
        for x in range(6,p.w-5,11):
            c=random.randrange(78,116)
            p.d.rectangle((x,y,x+8,y+8),fill=(c-4,c,c+2),outline='#444f53')
    for x in (5,127,253,372):p.line((x,0,x,p.h),'#363f46',5)
    for y in (5,123,246):p.line((0,y,p.w,y),'#374148',5)
    p.mottle(.63,.09,.26)
    p.new('tarpaulin','#c9c8b9')
    x,y=p.grid()
    q=p.noise(23,45)
    v=18*np.sin(x*.17+q*.5)*np.exp(-np.minimum(y,p.h-y)/68)
    v+=19*np.sin(y*.19+q*.6)*np.exp(-np.minimum(x,p.w-x)/65)
    v+=q*6
    p.pixels(p.array()+v[:,:,None])
    for y in (11,16,p.h-11,p.h-16):
        for x in range(2,p.w,12):p.line((x,y,x+7,y),'#8f8e7d',2)
    p.mottle(1.2,.31,.52,1.54,.48)
    p.new('stow','#cbc9b3')
    p.d.rectangle((3,3,p.w-4,p.h-4),outline='#363c37',width=3)
    p.txt((13,13,163,36),'STA 062','#393c36',0)
    p.txt((19,63,151,15),'AUXILIARY SUPPLY','#464a42',2)
    p.txt((19,89,132,14),'BW / 90-0308','#323732',4)
    p.code(199,13,157,48,'#292e28')
    p.rows(204,73,154,31,6,'#292d2a')
    p.mottle(.81,.39,.39)
    p.new('rib','#ced2d3')
    w,h=p.w,p.h
    for x in (17,184,w-18):
        p.line((x,0,x,h),'#737d80',20);p.line((x-4,0,x-4,h),'#ebedec',14)
        for y in range(22,h,47):p.screw(x-5,y,3)
    for y in (56,446):
        p.line((23,y,w-30,y),'#91999b',14);p.line((24,y-5,w-29,y-5),'#f2f2ef',10)
    grime(p,.34)
    p.new('plenum','#a6adb0')
    w,h=p.w,p.h
    for i,c in ((5,'#2c3639'),(14,'#858d90'),(19,'#52595b')):
        p.d.rounded_rectangle((i,i,w-i-1,h-i-1),12,outline=c,width=4)
    for x in range(29,w,46):
        for y in (12,h-13):p.screw(x,y,4)
    for y in range(29,h,46):
        for x in (12,w-13):p.screw(x,y,4)
    p.d.rounded_rectangle((33,31,w-34,219),8,fill='#394245')
    for y in range(42,210,11):
        for x in (47,200):
            p.line((x,y,x+128,y),'#90999e',4)
            p.line((x,y-2,x+128,y-2),'#b2babe',2)
    p.d.rectangle((40,258,198,339),fill='#505b5e',outline='#bebfb2',width=3)
    p.txt((51,267,130,23),'AC • 04','#e3dfc5',2)
    p.rows(52,302,129,24,5,'#ceccbc')
    p.code(242,271,89,49,'#343c3e')
    grime(p,.72)
    p.new('depth','#343e43')
    for j in range(6):
        p.line((63*j,5,63*j,p.h-6),'#ece9d2',4)
        p.txt((15+63*j,46,34,41),str(8-j),'#dfdfcd',2)
    p.mottle(.83,.21,.23)
    for key,ground,ink,txt,sub in (
        ('hangar','#3c464a','#ebe6cf','FLIGHT DECK','AIR DIVISION    /    01'),
        ('zone','#953d2b','#f4e3bf','DANGER','ROTOR   HAZARD'),
        ('board','#2d4d4d','#e2e4d7','RECOVERY','BOARDING    STATION'),
        ('gun','#ae472e','#efdec2','DANGER','GUN   TRAIN   AREA'),
        ('warningnav','#e4b23d','#272d2e','CAUTION','AUTOMATIC    HATCH')):
        p.new(key,ground)
        p.d.rectangle((4,4,p.w-5,p.h-5),outline=ink,width=3)
        p.txt((24,16,p.w-48,48),txt,ink,2)
        p.txt((51,78,p.w-102,23),sub,ink,2,tracking=9)
        p.mottle(.91,.42,.28)
    p.new('grate','#3d4748')
    for y in range(5,p.h,13):
        p.line((0,y,p.w,y),'#828a8d',5)
        p.line((0,y-1,p.w,y-1),'#d0d5d4',2)
    for x in range(5,p.w,71):
        p.line((x,0,x,p.h),'#a7b0b0',9)
        p.line((x+4,0,x+4,p.h),'#dde1df',2)
        for y in (9,250,496):p.screw(x,y,4)
    grime(p,.91)
    p.new('dome','#edf1f1')
    w,h=p.w,p.h
    for x in (6,20,w-19,w-5):
        p.line((x,0,x,h),'#c9cecd',2)
        p.line((x+2,0,x+2,h),'#fbfbf9')
        for y in range(18,h,29):
            p.d.ellipse((x-2,y-2,x+2,y+2),fill='#8f9796')
    for y in (6,h-7):p.seam(0,y,w,y)
    grime(p,.28)
    p.new('arrowship','#555d60')
    p.d.polygon([(11,39),(256,39),(256,8),(369,62),(256,117),(256,86),(11,86)],fill='#e6e1ca')
    p.mottle(1.2,1.22,.19)
    p.new('lock','#a3acaf')
    w,h=p.w,p.h
    for i,c in ((3,'#252e32'),(12,'#cad0d1'),(20,'#596064'),(29,'#7a878c'),(35,'#9aa3a6')):
        p.d.rounded_rectangle((i,i,w-1-i,h-1-i),24,fill=c)
    for x in (29,w-30):
        for y in range(49,h-40,55):p.screw(x,y,6,True)
    for x in (73,303):
        for y in (83,293):
            p.d.ellipse((x-21,y-21,x+21,y+21),fill='#71797d',outline='#c7cbcc',width=4)
            p.screw(x,y,9)
    p.d.rectangle((120,146,265,233),fill='#384143')
    p.txt((138,157,113,28),'7402','#d9dacb',0,True)
    p.rows(136,194,113,27,5,'#d6d8c8')
    grime(p,.47)
def build():
    p=Page();hull(p);crests(p);panels(p);p.export('MotFleet')
if __name__=='__main__':build()
