"""The abandoned Miralba. Aged concrete, terrazzo, vintage wayfinding,
a hand-composed mosaic and the marks left by a recent evacuation."""
from pathlib import Path
import sys
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART.parent/'Terminal'))
from alba_atlas import *
import atlas
ART=Path(__file__).resolve().parent
BLOCKS={}
def row(x,y,w,h,keys):
    for i,k in enumerate(keys.split()):
        BLOCKS[k]=(x+i*w,y,w,h)
row(0,0,1024,1024,'concrete ivory floor planks')
row(0,1024,1024,1024,'quay ceramic pad carpet')
row(0,2048,2048,512,'mural')
row(2048,2048,1024,512,'glass')
row(3072,2048,512,512,'cloth metal')
row(0,2560,1024,512,'numbers')
row(1024,2560,512,512,'upholstery stripe patina brick roof deck')
row(0,3072,1024,256,'title lobby terrace rescue')
row(0,3328,512,256,'welcome buffet water way clear rope sticker crate')
row(0,3584,256,512,'ad bather bell')
row(768,3584,512,512,'menu emerald map screen keys')
row(3328,3584,256,256,'tv register fan')
row(3328,3840,256,256,'room leaf')
row(3840,3840,128,128,'white rubber')
row(3840,3968,128,128,'soil paper')

def activate():
    atlas.TILES.clear();atlas.TILES.update(BLOCKS);atlas.RES=4096
    if 'fabric' in sys.modules:atlas.install()
activate()

Turquoise='2b8886';Deep='1c5054';Marsh='315051';Violet='413547';Coral='cb6043'
Gold='f2b34e';Butter='eec77a';Papaya='e3904b';Char='252932';Ash='9f9b86'
Shell='f6e1ba';Mint='7eb9b0';Foam='f2efe3';Rope='d8bf8c';Sand='e4c396';Sky='6aacb8'
Linen='f1d5ac';Creme='d8d3c4';Plum='683947';Fig='4d6550';Tea='844334';Cabin='442e23'

def roundel(d,x,y,r,bg=Deep,c=Foam):
    # Nine white ridges and a gold sunset hovering above the M-shaped coast.
    def p(i,j):return (x+r*i/100,y+r*j/100)
    cir(d,*p(0,-26),r*.69,Gold)
    for i in range(-5,6):
        w=11-i*1.1
        square(d,*p(-84,i*10-8),r*1.68,r*w/117,bg)
    def mark(path,col):poly(d,[p(a,b) for a,b in path],col)
    mark([(-96,65),(-53,-12),(0,36),(53,-12),(96,65),(63,65),(44,27),(0,71),(-44,27),(-63,65)],c)
    line(d,[p(i,84+4*cos(i*.067)) for i in range(-84,85)],c,int(max(2,r*.079)))
def detail(d,x,y,w,n,spacing=15,c=Char,seed=30):
    r=np.random.default_rng(seed)
    for j in range(n):
        k=x
        end=x+w*r.uniform(.76,1)
        while k<end-9:
            a=min(end-k,r.uniform(7,51))
            square(d,k,y+j*spacing,a,max(1.7,spacing*.29),c)
            k+=a+r.uniform(4,9)
def starlet(d,x,y,r,c=Gold):
    poly(d,[(x+cos(t*pi/5-pi*.5)*r*(.46 if t%2 else 1),y+sin(t*pi/5-pi*.5)*r*(.46 if t%2 else 1)) for t in range(10)],c)
def panel(d,p,w,h,fg=Shell,bg=Deep,r=5):
    x,y=p
    rect(d,(x,y,x+w,y+h),r,fg)
    rect(d,(x+4,y+4,x+w-4,y+h-4),r-2,bg)

class Resort(Alba):
    def age(self,p,s=.7):
        n=self.n;v=self.v
        grease=sat(.51*self.fbm(86)+.41*n(27,147)+.26*n(2)+.18*n(1)-.53)
        q=max(5,int(self.h/13))
        stain=sat(.51*n(7,q)+.33*n(2,q)+.24*n(2)+.25*n(1)-.64)*sat(v+.49)
        p=mix(p,'735e48',s*.46*grease)
        return p*(1-s*stain[...,None]*.37)
    def limestone(self):
        k=self.key
        p=array(self.rough());x,y,u,v=self.x,self.y,self.u,self.v;n=self.n
        if k in ('floor','quay'):
            p=self.age(p,.53)
            if k=='floor':
                p=mix(p,'b5a68d',sat(n(45)*.5+n(9)*.26+n(1)*.19-.24)*.39)
                p+=self.fbm(41)[...,None]*5.47
            return rgb(p)
        if k in ('planks','deck'):
            p*=color([.85,.88,.91])
            return rgb(self.age(p,.3))
        if k in ('ivory','concrete','metal'):
            # Substrate exposed along patches of crazed lime plaster. Recesses
            # retain dark grey water marks against the cream balcony fronts.
            n0=.61*n(31,83)+.39*self.fbm(94)+.21*n(6)+.19*n(1)
            mask=sat((n0-1.36)*3.2)
            chip=color('9e937e')+(.83*self.n(1)*19+19*self.fbm(28))[...,None]
            p=mix(p,chip,mask*.91)
            p+=9.9*sat(1-np.abs(n0-1.31)*8)[...,None]
            if k=='ivory':
                p+=color([-4,-9,-18])
                p+=self.n(2)[...,None]*2.7
            p=self.age(p,.8 if k=='metal' else .94)
            return rgb(p)
        return rgb(p)
    def ceramic(self):
        x,y,n=self.x,self.y,self.n
        dark=self.key=='patina'
        if dark:
            shade=sat(.51*self.fbm(134)+.4*n(7,44)+.28*n(1))
            p=mix('8b5a41','528378',.38+shade*.59)
            p+=n(2)[...,None]*14
            return rgb(self.age(p,.91))
        brick=self.key=='brick'
        size=31 if brick else 39
        w=size*2 if brick else size
        x=x+(y//size%2)*size*brick
        t=self.r.uniform(.78,1.14,(40,40))
        k=t[(x//w).astype(int),(y//size).astype(int)]
        p=color('b96142' if brick else '418b91')*k[...,None]
        p+=(self.fbm(113)*8.6+7*n(2)+4.2*n(1))[...,None]
        d=np.minimum(np.minimum(x%w,w-x%w),np.minimum(y%size,size-y%size))
        p*=1-(.24*sat(2.4-d)-.22*sat(1.6-np.abs(d-2.6)))[...,None]
        p=mix(p,'ac8965' if brick else 'ccc2ac',sat(1.62-d+.31*n(1)))
        p=mix(p,'605345',sat((n(83)*.34+n(1)*.36+n(14,101)*.49-1.48)*3.1)*.82)
        return rgb(self.age(p,.44))
    def fabric(self):
        k=self.key
        if k=='cloth':return self.rough()
        x,y=self.x,self.y;n=self.n
        if k=='carpet':
            # Worn red wool runner picked out in cream and greying turquoise.
            im=Image.new('RGB',(1024,1024),'#844d3b');d=ImageDraw.Draw(im)
            for i in range(-1,10):
                for j in range(-1,10):
                    a=i*128+64*(j%2);b=j*128
                    for r,c in [(62,Tea),(58,'99614c'),(52,Plum),(45,'a96b51'),(36,'664546')]:
                        poly(d,[(a+r,b),(a,b+r),(a-r,b),(a,b-r)],c)
                    ring(d,a,b,28,'ac825d',4)
                    cir(d,a,b,17,'774631')
                    for t in range(4):
                        xr=a+34*cos(t*pi*.5);yr=b+34*sin(t*pi*.5)
                        cir(d,xr,yr,6,'698181')
            base=array(im)
            base=mix(base,'88725f',sat(n(21)*.4+n(3)*.51+n(1)*.32-.34)*.62)
            base+=(self.fbm(82)*7+n(1)*11)[...,None]
            return rgb(self.age(base,.84))
        weave=np.cos(1.39*y+np.sin(x*1.21))+np.sin(x*1.76+y*.14)
        if k=='upholstery':
            u=np.sin(x*pi/32);v=np.sin(y*pi/32)
            mass=np.maximum(abs(u),abs(v))
            p=mix('b6ada2','e9e4ce',sat((mass-.53)*3.8))
            p+=((np.sin(x*4*pi/64)+np.cos(y*4*pi/64))*8.6)[...,None]
        else:
            p=mix('cf684a','e7d4b8',sat((np.cos(x*pi/43)-.08)*37))
            p*=1+(.11*np.sin(x*pi/19)+.047*n(1,111))[...,None]
        p+=(weave*6.86+n(1)*8.4+self.fbm(41)*5.8)[...,None]
        return rgb(self.age(p,.37))
    def pad(self):
        im=Image.new('RGB',(1024,1024),'#576862');d=ImageDraw.Draw(im)
        for r,c,t in [(471,Butter,12),(440,Linen,17),(332,Butter,6)]:ring(d,512,512,r,c,t)
        for j in range(36):
            a=j*pi/18
            line(d,[(512+r*cos(a),512+r*sin(a)) for r in [351,400 if j%3==0 else 373]],Foam,9 if j%3==0 else 5)
        for x in [347,598]:square(d,x,297,79,430,Foam)
        square(d,418,476,199,82,Foam)
        for j in range(4):
            a=j*pi*.5+pi*.25
            x=512+615*cos(a);y=512+615*sin(a);ring(d,x,y,39,Butter,8)
        text(d,(507,952),'M I R A L B A   /   1',Char,23)
        n=self.n
        p=array(im)
        mask=sat(1.63-np.minimum(abs(self.x%128-64),abs(self.y%128-64))+.37*n(1))
        p*=1-(mask*.41-self.fbm(27)*.064-n(1)*.07)[...,None]
        p=mix(p,'574b3e',sat((self.fbm(53)+.43*n(2)-1.21)*3)*.71)
        return rgb(self.age(p,.9))
    def mosaic(self):
        # A tile mural of dolphins in a sunlit bay, set into the reception wall.
        im=Image.new('RGB',(2048,512),'#719ba3');d=ImageDraw.Draw(im)
        for i in range(6):
            r=438-46*i
            cir(d,1398,281,r,[Sky,Mint,Sand,Papaya,Coral,Gold][i])
        for i in range(7):
            x0=1660+i*50
            poly(d,[(x0,305),(x0+27,96+11*i),(x0+61,71+18*i),(x0+99,118+10*i),(x0+136,305)],
                 [Deep,Turquoise,Marsh][i%3])
        poly(d,[(0,233),(178,148),(290,175),(419,98),(692,243),(720,301),(0,298)],Marsh)
        for i in range(8):
            x=24+i*66;y=223-int(28*cos(.6*i))
            square(d,x,y,65,56,Foam if i%2 else Shell)
            poly(d,[(x-3,y+1),(x+31,y-27),(x+68,y+1)],Coral)
            for j in range(2):square(d,x+14+j*27,y+13,11,26,Deep)
        for i in range(3):
            x=549+i*57;y=171-47*(i%2)
            poly(d,[(x-22,279),(x-28,186),(x,y-61),(x+21,176),(x+18,279)],Fig)
        square(d,0,275,2048,246,Turquoise)
        for j in range(11):
            path=[(i,300+24*j+16*cos(i*.019+j*.7)+13*cos(i*.009-j*.24)) for i in range(-4,2062,8)]
            line(d,path,[Sky,Deep,Mint,Turquoise,Foam,Marsh][j%6],5+j%4*3)
        for x,y,s in [(1643,275,1.),(293,363,.82),(1880,439,.71)]:
            poly(d,[(x-63*s,y),(x+31*s,y+4),(x+64*s,y-9),(x+37*s,y+16),(x-41*s,y+16)],Violet)
            poly(d,[(x-3,y-169*s),(x-58*s,y-9),(x-4,y-15)],Foam)
            poly(d,[(x+2,y-119*s),(x+41*s,y-26),(x+2,y-16)],Gold)
        def dolphin(x,y,s,c):
            def scale(pts):return [(x+a*s,y+b*s) for a,b in pts]
            body=[(-278,85),(-213,3),(-139,-48),(-103,-60),(-107,-111),(-37,-86),(-18,-72),
                  (80,-73),(172,-50),(218,-25),(248,7),(250,19),(302,36),(279,44),(230,35),
                  (135,11),(64,22),(-17,88),(-3,25),(-56,15),(-142,36),(-236,92),(-224,125),(-212,169),
                  (-266,139),(-281,109),(-344,92),(-369,57),(-305,64)]
            poly(d,scale(body),c)
            poly(d,scale([(-217,39),(-104,-16),(30,-32),(148,-19),(267,34),(165,13),(72,20),(11,27),(-42,10),(-126,25)]),Foam)
            poly(d,scale([(-199,-3),(-98,-54),(-11,-68),(102,-65),(201,-32),(83,-46),(-4,-47),(-100,-36)]),Mint)
            cir(d,x+200*s,y-10*s,6*s,Gold)
        dolphin(990,170,1.26,Navy)
        dolphin(1263,274,.79,Marsh)
        for x,y,w in [(222,72,48),(631,67,41),(1504,123,42),(1640,65,57),(1720,126,37)]:
            gull(d,x,y,w,7,Char)
        # Warped small tesserae laid in irregular rows, with dark grout.
        x=self.x;y=self.y;n=self.n
        xx=x+1.12*n(16)+2.4*n(51);yy=y+1.14*n(18)+1.6*n(61)
        tile=11
        i=np.floor(xx/tile).astype(int);j=np.floor(yy/tile).astype(int)
        a=np.clip(i*tile+tile//2,0,self.w-1);b=np.clip(j*tile+tile//2,0,self.h-1)
        p=array(im)[b,a]*.77+array(im)*.23
        tint=self.r.uniform(.83,1.12,(60,212))
        p*=tint[j,i][...,None]
        d=np.minimum(np.minimum(xx%tile,tile-xx%tile),np.minimum(yy%tile,tile-yy%tile))
        p=mix(p,'635d48',sat(1.4-d))
        p+=(n(1)*7.4+16*sat(1.14-abs(d-1.47)))[...,None]
        return rgb(self.age(p,.42))
    def signs(self):
        k=self.key;w=self.w;h=self.h
        im=Image.new('RGB',(w,h),col(Deep));d=ImageDraw.Draw(im)
        if k=='numbers':
            for j in range(4):
                for i in range(10):
                    x=i*102+5;y=j*128+6
                    panel(d,(x,y),92,116,Rope,Violet)
                    text(d,(x+46,y+42),'M',Gold,29,'b')
                    text(d,(x+46,y+79),str((j+1)*100+i+1),Foam,40,'n')
            return self.grime(im,.52,.33)
        elif k in ('title','lobby','terrace','rescue'):
            if k=='title':
                roundel(d,131,129,111)
                txt(d,(613,121),'MIRALBA',Foam,141,'n',spacing=26)
                txt(d,(606,211),'H O T E L    •    A D R I A    •    1 9 6 8',Butter,24,'n')
            if k=='lobby':
                square(d,0,0,w,h,Violet)
                roundel(d,127,129,113,Violet)
                txt(d,(613,88),'RICEVIMENTO',Shell,77,'n',spacing=14)
                txt(d,(610,181),'R E C E P T I O N',Gold,43,'a',spacing=9)
                line(d,[(281,137),(946,137)],Coral,4)
            if k=='terrace':
                square(d,0,0,w,h,Coral)
                txt(d,(514,93),'T E R R A Z Z A',Foam,89,'n',spacing=6)
                text(d,(515,197),'P A N O R A M A    •    5',Shell,45,'n')
            if k=='rescue':
                square(d,0,0,w,h,'d79d4c')
                for i in range(17):
                    x=i*65-31
                    for y in (0,223):poly(d,[(x,y),(x+31,y),(x+63,y+33),(x+32,y+33)],Char)
                text(d,(448,113),'EVACUAZIONE',Char,128)
                text(d,(447,188),'R I T R O V O   S U L   T E T T O',Char,32,'n')
                arrow(d,904,122,62,Char,-pi*.5)
        elif k in ('welcome','buffet','water','way','clear','rope','sticker','crate'):
            panel(d,(8,9),496,237,Foam,Deep)
            if k=='welcome':
                roundel(d,85,124,71)
                text(d,(325,92),'BENVENUTI',Foam,65)
                text(d,(327,157),'OPEN  •  24 ORE',Gold,31,'n')
            if k=='buffet':
                text(d,(258,101),'RISTORANTE',Shell,95)
                text(d,(258,184),'P I A N O   T E R R A',Gold,29,'n')
            if k=='water':
                text(d,(259,74),'PISCINA CHIUSA',Foam,75)
                square(d,15,118,483,104,Coral)
                text(d,(256,177),'N O   D I V I N G',Foam,51,'n')
            if k=='way':
                arrow(d,85,124,52,Gold,-pi*.5)
                text(d,(316,107),'TETTO',Foam,104)
                text(d,(315,183),'HELIPAD   •   5',Gold,37,'n')
            if k=='clear':
                square(d,0,0,w,h,'28644e')
                panel(d,(8,9),496,237,Foam,'28644e')
                text(d,(195,119),'USCITA',Foam,122)
                arrow(d,405,126,66,Foam,0)
            if k=='rope':
                square(d,0,0,w,h,Gold)
                for i in range(-4,10):
                    x=i*71
                    poly(d,[(x,0),(x+36,0),(x+164,256),(x+128,256)],Char)
            if k=='sticker':
                square(d,0,0,w,h,Shell)
                panel(d,(8,9),496,237,Char,Shell)
                text(d,(74,74),'H',Plum,107,'b')
                text(d,(301,61),'ALBA > PORTO',Char,48,'n')
                for x in range(15,451,4):
                    if self.r.random()<.54:square(d,x+13,165,self.r.integers(1,4),52,Char)
                text(d,(302,125),'HX  0078    /   61',Char,37,'m')
            if k=='crate':
                square(d,0,0,w,h,Fig)
                text(d,(257,86),'TRASP.  06',Shell,104)
                text(d,(258,177),'LOGISTICA   •   M 8',Foam,46,'n')
        elif k in ('ad','bather','bell'):
            square(d,0,0,w,h,Shell)
            square(d,10,10,w-20,340,Turquoise if k=='ad' else Coral if k=='bather' else Deep)
            if k=='ad':
                cir(d,112,96,63,Gold)
                for j in range(5):sweep(d,11,219+j*29,232,13,Shell,5,phase=j)
                poly(d,[(139,65),(139,258),(58,247)],Foam)
                poly(d,[(151,142),(151,257),(202,252)],Papaya)
                poly(d,[(48,261),(218,267),(186,286),(67,278)],Char)
                title='ALBA'
            if k=='bather':
                cir(d,147,123,72,Gold)
                poly(d,[(18,341),(78,157),(124,102),(169,81),(135,142),(133,201),(109,317),(94,341)],Violet)
                cir(d,124,120,21,Linen)
                for j in range(4):sweep(d,9,233+j*30,238,11,Mint if j%2 else Foam,7)
                title='ADRIA'
            if k=='bell':
                roundel(d,123,152,104)
                for i in range(4):starlet(d,55+i*48,291,17)
                title='MIRALBA'
            text(d,(128,404),title,Violet,67)
            text(d,(129,463),'E S T A T E   6 8',Deep,25,'n')
        elif k=='menu':
            square(d,0,0,w,h,Violet)
            roundel(d,257,64,57,Violet)
            text(d,(258,147),'RISTORANTE',Linen,58)
            for j,item in enumerate(['Brodetto','Risotto di mare','Gnocchi al limone','Insalata','Tiramisù','Gelato']):
                y=218+j*47
                text(d,(49,y),item,Linen,31,'n','lm')
                text(d,(461,y),str([16,18,14,9,7,5][j]),Gold,28,'m','rm')
                line(d,[(48,y+21),(463,y+21)],Marsh,2)
        elif k=='emerald':
            square(d,0,0,w,h,Linen)
            for j in range(8):
                for i in range(8):
                    x=i*64+32;y=j*64+32
                    cir(d,x,y,29,[Turquoise,Deep,Gold,Coral][(i+j)%4])
                    for s in (-1,1):
                        poly(d,[(x,y),(x+31*s,y+13),(x+32*s,y+31),(x+16*s,y+31)],Foam)
        elif k=='map':
            square(d,0,0,w,h,Shell)
            square(d,14,15,w-28,106,Coral)
            text(d,(256,68),'VIE DI FUGA',Foam,67)
            for i in range(5):
                for j in range(2):
                    x=35+i*88;y=168+j*129
                    panel(d,(x,y),80,91,Marsh,Linen)
                    text(d,(x+40,y+45),str(101+i+5*j),Deep,19,'m')
            line(d,[(134,279),(481,279),(481,159)],Turquoise,8)
            arrow(d,480,161,22,Turquoise,-pi/2)
            detail(d,38,423,420,4,14,Char)
        elif k=='screen':
            square(d,0,0,w,h,Char)
            for i in range(8):square(d,64*i,43,64,284,[White,Gold,Turquoise,Fig,Plum,Coral,Navy,Char][i])
            square(d,23,226,467,114,Char)
            text(d,(256,277),'NESSUN SEGNALE',Foam,47,'n')
            text(d,(256,421),'MIRALBA  •  TV  4',Butter,37,'m')
        elif k=='keys':
            square(d,0,0,w,h,Cabin)
            for j in range(5):
                for i in range(7):
                    x=i*70+12;y=11+j*99
                    square(d,x,y,63,88,Violet)
                    square(d,x+8,y+7,49,26,Rope)
                    text(d,(x+32,y+20),str(101+j*7+i),Char,19,'m')
                    cir(d,x+31,y+48,5,Gold)
                    if (i+j*3)%4==0:
                        ring(d,x+32,y+55,8,Foam,2)
                        square(d,x+29,y+63,6,16,Foam)
        elif k=='tv':
            square(d,0,0,w,h,'203032')
            for j in range(5):line(d,[(27+j*40,233),(102+j*40,22)],'3c4a49',27)
        elif k=='register':
            square(d,0,0,w,h,Foam)
            text(d,(127,32),'MIRALBA  •  06',Violet,22,'m')
            for y in range(62,239,17):
                line(d,[(15,y),(239,y)],Ash,1);detail(d,17,y-11,200,1,13,Char,seed=y)
        elif k=='fan':
            square(d,0,0,w,h,Char)
            for j in range(9):
                a=tau*j/9
                poly(d,[(128+cos(t)*r,128+sin(t)*r) for t,r in [(a,30),(a,102),(a+.34,118),(a+.54,99),(a+.68,31)]],Marsh)
            for r in range(14,128,12):ring(d,128,128,r,Ash,3)
            cir(d,128,128,19,Deep)
        elif k=='room':
            square(d,0,0,w,h,Plum)
            roundel(d,128,104,93,Plum)
            text(d,(127,214),'MIRALBA',Linen,41)
        elif k=='paper':
            square(d,0,0,w,h,Shell);detail(d,11,15,105,11,9,Violet)
        else:raise KeyError(k)
        return self.grime(im,.93,.52)
    def build(self):
        k=self.key
        if k in ('concrete','ivory','floor','quay','metal','planks','deck'):return self.limestone()
        if k in ('ceramic','patina','brick'):return self.ceramic()
        if k in ('cloth','carpet','upholstery','stripe'):return self.fabric()
        if k in ('roof','leaf','soil','rubber'):return self.rough()
        if k=='glass':return rgb(self.age(array(self.reflect()),.41))
        if k=='pad':return self.pad()
        if k=='mural':return self.mosaic()
        if k=='white':return Image.new('RGB',(128,128),'white')
        return self.signs()
def generate():
    activate()
    page=Image.new('RGB',(4096,4096),'#817563')
    cover=np.zeros((4096,4096),dtype=bool)
    for k,(x,y,w,h) in BLOCKS.items():
        tile=Resort(k).build()
        assert tile.size==(w,h),k
        assert not cover[y:y+h,x:x+w].any(),k
        cover[y:y+h,x:x+w]=True
        page.paste(tile,(x,y));print(k,flush=True)
    assert cover.all()
    src=ART/'mira.tmp.png'
    page.save(src,compress_level=4)
    os.replace(src,OUT/'Hotel.png')
    page.resize((1640,1640),Image.Resampling.LANCZOS).save(ART/'materials.jpg',quality=95)
if __name__=='__main__':generate()
