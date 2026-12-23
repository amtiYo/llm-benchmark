"""One 4K equipment sheet for the public maritime station at Porto Alba."""
from pathlib import Path
import sys
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART.parent/'Props'))
from atlas import *
import atlas
PORT={}
def cells(x,y,w,h,keys):
    for i,k in enumerate(keys.split()):
        PORT[k]=(x+i*w,y,w,h)
cells(0,0,1024,1024,'concrete ivory floor quay')
cells(0,1024,1024,1024,'planks metal roof ceramic')
cells(0,2048,2048,512,'mural glass')
cells(0,2560,1024,512,'board road deck')
cells(3072,2560,512,512,'cloth')
cells(3584,2560,512,256,'bark')
cells(3584,2816,256,256,'leaf soil')
cells(0,3072,1024,256,'title departures tickets gate1')
cells(0,3328,1024,256,'hall arrivals bar gate2')
cells(0,3584,256,512,'lucia vero')
cells(512,3584,512,512,'ticket sail menu')
cells(2048,3584,256,256,'grate keys clock qr')
cells(2048,3840,256,256,'beans receipt cycle arrows')
cells(3072,3584,512,256,'vehicles clearance')
cells(3072,3840,512,256,'stripes')
cells(3584,3840,256,256,'lane')
cells(3840,3840,128,256,'sleeve')
cells(3968,3840,128,128,'white')
cells(3968,3968,128,128,'rubber')

def activate():
    atlas.TILES.clear();atlas.TILES.update(PORT);atlas.RES=4096
    if 'fabric' in sys.modules:atlas.install()
activate()

Navy='112e3d';Ocean='144657';Lagoon='217482';Aqua='5aa7a4';Ice='a2d4d0'
Clay='b25338';Red='c35437';Orange='e68c38';Sun='f2b94c';Sand='e3cdab'
White='f5f2e7';Bone='d9d4c6';Carbon='17252e';Black='0e1e21';Blue='31799a'
Jade='627a53';Pumpkin='c46835';Rose='df8a63'
def fade(a,b,t):return col(color(a)*(1-t)+color(b)*t)
def square(d,x,y,w,h,c):box(d,(x,y,x+w,y+h),c)
def txt(d,p,s,c,h,style='d',anchor='mm',spacing=0):
    if spacing==0:text(d,p,s,c,h,style,anchor)
    else:
        f=clothfont(h,style)
        x,y=p
        x-=sum(f.getlength(ch)+spacing for ch in s)*.5
        for ch in s:
            d.text((x,y),ch,font=f,anchor='lm',fill=col(c))
            x+=f.getlength(ch)+spacing
def sweep(d,x,y,w,h,c,t,n=85,phase=0):
    line(d,[(x+i*w/n,y+h*sin(i/n*tau+phase)) for i in range(n+1)],c,t)
def gull(d,x,y,w,t,c=White):
    def seg(i):return (x+i*w,y-.161*w*sin(pi*.901*abs(i)))
    line(d,[seg(i) for i in np.linspace(-1,1,25)],c,t)
def arrow(d,x,y,r,c,a=0):
    q=[(-1,-.17),(.21,-.17),(-.28,-.67),(0,-.96),(.97,0),(0,.96),(-.28,.67),(.21,.17),(-1,.17)]
    poly(d,[(x+r*(px*cos(a)-py*sin(a)),y+r*(py*cos(a)+px*sin(a))) for px,py in q],c)
def brand(d,x,y,r,bg=Navy,fg=White):
    # A sail picks up the rising sun above two broken waves.
    def p(i,j):return (x+r*i/100,y+r*j/100)
    cir(d,*p(27,-14),r*.46,Sun)
    poly(d,[p(6,-94),p(-89,32),p(-8,22)],fg)
    poly(d,[p(14,-83),p(-2,20),p(72,34)],fg)
    poly(d,[p(-92,41),p(-27,31),p(77,44),p(62,64),p(-39,56),p(-78,61)],fg)
    sweep(d,x-r*.87,y+r*.76,r*1.72,r*.06,Ice,max(1,int(r*.082)),phase=pi*.62)
def ferry(d,x,y,r,c):
    def a(i,j):return x+i*r/100,y+j*r/100
    poly(d,[a(-96,17),a(-46,-3),a(96,17),a(69,66),a(-77,66)],c)
    line(d,[a(-66,-6),a(-66,-44),a(61,-44),a(61,-6)],c,max(2,int(r*.14)))
    poly(d,[a(-27,-51),a(-27,-71),a(16,-71),a(16,-51)],c)
    sweep(d,x-r*.97,y+r*.8,r*1.9,r*.08,c,max(1,int(r*.08)))
def car(d,x,y,r,c):
    rect(d,(x-.96*r,y-.25*r,x+.96*r,y+.48*r),r*.15,c)
    line(d,[(x-.84*r,y-.07*r),(x-.52*r,y-.75*r),(x+.52*r,y-.75*r),(x+.84*r,y-.07*r)],c,r*.19)
    for s in (-1,1):square(d,x+s*.68*r-r*.13,y+.44*r,r*.26,r*.23,c)
def smooth(x):x=sat(x);return x*x*(3-2*x)
class Alba(Tile):
    """Analytic grain fields, terrazzo chips, tinted glass and hand lettering."""
    def dust(self):
        return sat(.63*self.fbm(176)+.42*self.n(6,87)+.27*self.n(2)+.32*self.n(15)-.61)
    def stain(self,*_):return self.fbm(72)*.75+.41*self.n(9,113)
    def rough(self):
        x,y,u,v=self.x,self.y,self.u,self.v;n=self.n
        if self.key in ('concrete','ivory','metal'):
            raw=self.key=='concrete'
            metal=self.key=='metal'
            c='d2cdbc' if raw else 'e6e3d9' if not metal else 'ecebe6'
            p=color(c)+(n(1)*7.71+n(5)*4.91+self.fbm(121)*9.11)[...,None]
            s=self.stain()
            p+=color([-16,-21,-28])*self.dust()[...,None]
            p*=1-(.163*sat(s*.54+n(1)*.86-1.6)+.13*sat(n(3,117)*.6+n(1)*.4-1.09))[...,None]
            if raw:
                I=x//256;J=y//512
                variation=self.r.normal(0,.033,(3,6))
                p*=1+variation[J.astype(int),I.astype(int)][...,None]
                seam=np.minimum(np.minimum(x%256,256-x%256),np.minimum(y%512,512-y%512))
                p*=1+(.042*n(1,111)-.267*sat(1.37-seam)+.12*sat(1.31-np.abs(seam-2.67)))[...,None]
                radius=np.hypot((x%128)-64,(y%256)-128)
                p+=(-67*sat(5.4-radius)+22*sat(1.7-np.abs(radius-5.31)))[...,None]
            elif metal:
                p+=n(37,1)[...,None]*5.41
                p=mix(p,'71523d',sat(n(2)*.34+n(1)*.36+s*.47-1.47)*.76)
            return rgb(p)
        if self.key=='roof':
            vals=.064*n(4,227)+.046*n(1)+.076*self.fbm(145)
            p=color('b9bdb7')*(1+vals[...,None])
            p=mix(p,'7d7368',self.dust()*.36)
            d=np.abs(x%128-64)
            p+=(-54*sat(4.31-d)+62*sat(1.9-np.abs(d-3)))[...,None]
            d=np.abs(y%512-256)
            p+=(-16*sat(1.57-d))[...,None]
            return rgb(p)
        if self.key=='road':
            p=color('585956')+(n(1)*16+n(3)*7+self.fbm(103)*8.34)[...,None]
            p=mix(p,'312e2c',self.dust()*.55)
            r=np.minimum(np.abs(v-.375),np.abs(v-.613))
            p*=1-(.21*sat(1.21-r*34+.14*n(2)))[...,None]
            p+=sat(n(1)*.81+n(4)*.43-1.63)[...,None]*61
            return rgb(p)
        if self.key in ('planks','deck'):
            period=64 if self.key=='planks' else 32
            b=(y//period).astype(int)
            f=n(53,19)
            wood=n(193,5)*11+10*n(63,1)+n(1)*7.57+n(4)*3.46
            grain=2.84*y+2.67*n(153,36)+1.4*f+.31*n(7)
            wide=np.sin(.36*grain)**5
            small=np.sin(grain)**9
            p=color('ad7750' if self.key=='planks' else 'ab8a68')+(wood+wide*11+small*6+f*7)[...,None]
            p*=self.r.uniform(.78,1.17,21)[b][...,None]
            y0=np.minimum(y%period,period-y%period)
            gaps=np.where(b%2==0,np.abs(x-334),np.abs(x-807))
            sd=np.minimum(y0,gaps)
            p*=1+(.17*sat(1.47-np.abs(sd-2.9))-.55*sat(1.86-sd))[...,None]
            p=mix(p,'706047',self.dust()*.21)
            if self.key=='deck':
                pin=np.hypot(np.abs(x%512-91),np.abs((y%16)-8))
                p=mix(p,'493a2d',sat(2.07-pin)*.87)
            return rgb(p)
        if self.key=='ceramic':
            size=64
            tint=self.r.uniform(.81,1.23,(16,16))
            p=color('277b80')*tint[(x//size).astype(int),(y//size).astype(int)][...,None]
            p+=(self.fbm(86)*8.3+n(1)*4.3+n(7)*3.)[...,None]
            d=np.minimum(np.abs(x%size-31.5),np.abs(y%size-31.5))
            p=mix(p,'bcb399',sat(1.94-d))
            return rgb(p)
        if self.key in ('floor','quay'):
            inside=self.key=='floor'
            p=color('cbc4b1' if inside else 'aeaa9f')+(self.fbm(103)*(4.7 if inside else 14.7)+n(1)*8.7)[...,None]
            stone=n(1)*.46+n(2)*.57+n(4)*.19
            grains=smooth((abs(stone)-.8)*4.)
            p+=np.sign(stone)[...,None]*grains[...,None]*(27.77 if inside else 12.77)
            if inside:
                # Fine fragments of aggregate in the cast terrazzo.
                im=rgb(p);d=ImageDraw.Draw(im)
                for i in range(11948):
                    a,b=self.r.uniform(0,1024,2)
                    r=self.r.uniform(.61,4.14);t=self.r.uniform(0,tau)
                    c=self.r.choice(['faf3e6','989488','b3ada4','c48965','44575b','f7f0df'])
                    poly(d,[(a+r*cos(t+j*1.257),b+.63*r*sin(t+j*1.257)) for j in range(5)],c)
                p=array(im)*.77+p*.23
            else:
                p=mix(p,'7d725b',self.dust()*.46)
            h=256 if inside else 128
            X=x+((y//h)%2)*128*(not inside)
            shade=self.r.normal(0,.027 if inside else .061,(9,7))
            p*=1+shade[(y//h).astype(int),(X//256).astype(int)][...,None]
            d=np.minimum(np.minimum(X%256,256-X%256),np.minimum(y%h,h-y%h))
            edge=sat((2.1 if inside else 2.4)-d+n(1)*.29)
            p=mix(p,'85745e' if inside else '5d5c56',edge*.87)
            p+=sat(1.-np.abs(d-3.17))[...,None]*19.
            return rgb(p)
        if self.key=='cloth':
            weave=np.cos(1.49*y+np.sin(x*1.21))+np.sin(x*1.76+y*.14)
            return rgb(color('e7e2d4')+(self.fbm(43)*7.63+weave*8.46+n(1)*9.)[...,None])
        if self.key=='bark':
            rings=y*1.31+1.14*n(26,41)+1.71*n(7,33)+.67*n(2)
            cuts=sat(n(1,21)*.71+n(3,14)*.37-1.11)
            p=color('90785b')+(n(1)*12+n(3)*11+n(1,23)*14+self.fbm(31)*18)[...,None]
            oldgrowth=np.cos(rings*1.41)
            p+=color([-43,-37,-21])*sat(3.1*oldgrowth-1.31)[...,None]
            p+=color([26,23,19])*sat(3.1*np.cos(rings*1.41+1.4)-1.81)[...,None]
            p*=1.-.53*cuts[...,None]
            return rgb(p)
        if self.key=='leaf':
            axis=y-127.41+.97*n(44,14)+2.31*np.sin(x*.021)
            thread=axis*.49+1.66*np.sin(x*.031)
            veins=np.cos(thread)**7
            p=color('eae3bf')+(n(1)*6.81+n(39,1)*9.1+veins*19.4)[...,None]
            p*=(.71+.27*sat(u*3.1)+.14*sat(5.-np.abs(axis))-.19*sat((v-.51)*91.))[...,None]
            p=mix(p,'99754b',sat(self.fbm(21)*.51+n(1)*.27+u*1.11-1.46))
            return rgb(p)
        if self.key=='soil':
            p=color('534338')+(self.fbm(13)*24+n(3)*18+n(1)*17)[...,None]
            return rgb(mix(p,'aaa082',sat(n(3)*.81+n(2)*.49+n(1)*.41-1.14)))
        if self.key=='rubber':
            return rgb(color('dedfd8')+(self.n(1)*7+np.cos(x*.91+y*.64)*9)[...,None])
    def reflect(self):
        u,v=self.u,self.v
        ripple=.007*self.n(14,183)+.003*self.n(31)
        v=v+ripple
        # The silhouette is drawn for this fictional port. Clouded grey-blue
        # glass reads at distance while retaining a dark interior at the base.
        p=mix('2f535f','81a3ab',sat(v*1.7))
        n=self.fbm(144)*.14+self.n(113,28)*.24
        p+=sat(n+.28-v*.44)[...,None]*25
        skyline=.594+.049*np.sin(u*19+.6)+.043*np.sin(u*44)+self.n(87,1530)*.021+self.n(19,1130)*.009
        p=mix(p,'2c4850',smooth((v-skyline)*103)*.81)
        p=mix(p,'5a7980',sat((v-.73)*45)*.57)
        p=mix(p,'20393b',sat((v-.834)*4))
        panes=self.r.uniform(.84,1.14,9)
        p*=panes[np.minimum(7,(u*8).astype(int))][...,None]
        p+=np.power(np.maximum(0,np.cos(6.6*u-.94*v+1.37)),21.)[...,None]*23.4
        p+=self.n(1)[...,None]*2.64
        p*=1.+(.05*self.n(7,146)+.021*self.fbm(46)-.18*np.exp(-self.edge/9))[...,None]
        return rgb(p)
    def fresco(self):
        im=Image.new('RGB',(self.w,self.h),col(Ice))
        d=ImageDraw.Draw(im);w,h=im.size;r=self.r
        # The tilework progresses from a cliff town to an open shipping lane.
        # Tangential shapes and the horizon line follow the ceramic courses.
        square(d,0,0,w,162,'6ab9bb')
        square(d,0,0,w,69,'4d9dab')
        for j in range(25):
            x=r.integers(30,w-180);y=r.integers(37,178)
            line(d,[(x,y),(x+r.integers(47,196),y)],r.choice([Ice,Aqua,'a4c9bd']),r.integers(3,14))
        cir(d,1298,151,143,Orange)
        cir(d,1298,151,131,Sun)
        for k in range(12):
            y=129+14*k
            line(d,[(1161+r.integers(-31,4),y),(1430+r.integers(-17,31),y)],Orange if k<6 else Rose,4+k//3)
        for a,b,c in [(0,80,'71999a'),(60,169,Lagoon),(20,230,Ocean)]:
            poly(d,[(0,302)]+[(x,round(b+97*sin(.0021*x+a*.014)+64*sin(.004*x+.7)+r.uniform(-13,13))) for x in range(0,800-a,40)]+[(950,318)],c)
        for k in range(4):
            path=[(w-749,312)]
            for j in range(21):
                path.append((w-749+38*j,292+27*k-11*j+39*sin(j*.39+k)+r.uniform(-8,8)))
            path.append((w,389))
            poly(d,path,['77a09f',Lagoon,'22606f',Ocean][k])
        for i in range(17):
            x=8+i*30+r.integers(-10,10)
            y=198+int(37*sin(i*.88))+r.integers(-19,18)
            if i>=13:y+=49
            square(d,x,y,17,161,Jade)
            poly(d,[(x-7,y+6),(x+8,y-r.integers(48,116)),(x+17,y+6)],Navy)
        for i in range(15):
            x=14+i*37;y=228+int(23*sin(i*.84))+r.integers(-28,17)
            if i>=11:y+=36
            wall=r.choice([Sand,White,'e8ac69','db8659']);roof=r.choice([Red,'8c4135','ac5339'])
            square(d,x,y,57,96,wall)
            poly(d,[(x-7,y),(x+16,y-31),(x+48,y-27),(x+64,y)],roof)
            for a in range(2):
                for b in range(2):square(d,x+11+a*21,y+12+b*27,11,16,Ocean)
            if i==7:
                square(d,x,y-94,41,131,Sand)
                square(d,x+13,y-69,12,23,Navy)
                poly(d,[(x-4,y-92),(x+22,y-157),(x+45,y-92)],Clay)
        poly(d,[(0,288),(467,279),(631,307),(880,304),(898,332),(0,362)],Navy)
        # White lighthouse and the beam housing.
        x=669
        poly(d,[(x-43,311),(x-22,107),(x+27,107),(x+48,311)],White)
        poly(d,[(x+14,301),(x+8,119),(x+27,107),(x+48,311)],Sand)
        for j in range(3):square(d,x-7,146+52*j,13,22,Ocean)
        square(d,x-37,94,77,18,Navy)
        square(d,x-22,46,49,48,Orange)
        for u in (-22,0,22):square(d,x+u,38,5,56,Navy)
        poly(d,[(x-32,49),(x+1,19),(x+37,49)],Clay)
        line(d,[(x-38,94),(x-38,78),(x+39,78),(x+39,94)],Ocean,4)
        square(d,0,318,w,194,Lagoon)
        for j,c in enumerate([Aqua,'24818a',Ocean,'1d6272',Navy]):
            path=[(x,334+38*j+14.5*sin(x*.016+j*2)+11*sin(x*.008+j*.36)) for x in range(0,w+8,8)]
            poly(d,path+[(w,516),(0,516)],c)
            line(d,path,Ice if j in (0,3) else Aqua,4)
        for j in range(100):
            x=r.integers(0,w);y=r.integers(328,h-10)
            width=r.integers(11,84)
            line(d,[(x,y),(x+width,y-2)],r.choice([Ice,Lagoon,Ocean,White]),r.integers(2,7))
        for j in range(24):
            y=327+j*7;x=r.integers(1208,1329)
            line(d,[(x,y),(x+r.integers(36,143),y)],r.choice([Sun,Orange,Sand]),r.integers(5,9))
        # Lateen and triangular sails. The near hull carries a scarlet rubbing strake.
        for x,y,z,c in [(458,366,.47,White),(1569,343,.38,Sand),(1732,378,.66,Sun),(1065,374,.48,White),(922,438,1.,White),(1866,466,.89,Rose)]:
            def at(u,v):return (x+u*z,y+v*z)
            poly(d,[at(-127,-20),at(111,-12),at(84,13),at(-97,7)],Navy)
            line(d,[at(-115,-14),at(109,-8)],Red,max(3,int(z*9)))
            line(d,[at(14,-18),at(14,-324)],Navy,max(3,int(z*6)))
            poly(d,[at(12,-315),at(-121,-34),at(4,-58)],c)
            poly(d,[at(20,-276),at(28,-54),at(99,-33)],Sand)
            poly(d,[at(-119,-38),at(-37,-67),at(4,-236),at(4,-57)],fade(c,Clay,.37))
            gull(d,x+32*z,y-218*z,21*z,2,Ocean)
        for x,y,w in [(249,64,43),(400,106,38),(810,84,54),(855,153,39),(974,85,31),(1534,154,56),(1648,79,34),(1502,83,27)]:
            gull(d,x,y,w,max(5,w//6),Navy)
        # Tessera joints and hand-glazed value variation.
        x,y=self.x,self.y
        t=array(im)
        u=x+.46*np.sin(y*.19)+self.n(4)*.26
        v=y+.56*np.sin(x*.16)+self.n(3)*.21
        a=np.floor(u/8).astype(int);b=np.floor(v/8).astype(int)
        c=t[np.minimum(h-1,b*8+4),np.minimum(2047,a*8+4)]
        t=.19*t+.81*c
        t*=r.uniform(.82,1.14,(68,259))[b,a][...,None]
        d=np.minimum(np.minimum(u%8,8-u%8),np.minimum(v%8,8-v%8))
        t=mix(t,'e9d8b8',sat(1.-d)*.65)
        t*=1+(self.n(1)*.064+.059*self.fbm(86)+.14*sat(1.-np.hypot(u%8-2,v%8-2)))[...,None]
        return rgb(t)
    def poster(self):
        im=Image.new('RGB',(256,512),col('6dacb6' if self.key=='lucia' else '68a5ae'))
        d=ImageDraw.Draw(im);r=self.r
        lucia=self.key=='lucia'
        cir(d,179,156,62,Sun)
        cir(d,179,156,46,'f0d283')
        poly(d,[(0,318),(178,243),(256,178),(256,345)],Ocean)
        poly(d,[(0,271),(81,307),(256,278),(256,468),(0,468)],Lagoon)
        for i in range(7):
            sweep(d,0,311+i*19,256,7,[Aqua,Ice,Lagoon][i%3],6,phase=i)
        if lucia:
            poly(d,[(0,216),(117,248),(137,306),(210,318),(0,383)],Navy)
            poly(d,[(48,264),(67,106),(95,106),(112,264)],White)
            square(d,60,101,43,11,Navy)
            square(d,70,89,23,11,Sun)
            poly(d,[(64,88),(80,70),(101,88)],Red)
            for i in range(3):square(d,77,134+i*37,9,16,Ocean)
            for i in range(4):gull(d,119+i*36,199-i*17,17,4,Navy)
        else:
            for i in range(12):
                x=i*23;y=r.integers(188,267)
                square(d,x,y,33,295-y,r.choice([Sand,Orange,Red,White]))
                poly(d,[(x-2,y),(x+13,y-18),(x+39,y)],Clay)
                square(d,x+8,y+7,9,21,Navy)
            poly(d,[(147,316),(112,253),(110,319)],White)
            poly(d,[(87,322),(152,322),(138,333),(97,333)],Navy)
            for i in range(3):gull(d,26+i*59,144-i*16,22,5,Navy)
        square(d,0,385,256,127,White)
        txt(d,(128,426),'LUCIA' if lucia else 'SAN VERO',Navy,51,'d','mm',4)
        txt(d,(128,467),'LINEA 02' if lucia else 'LINEA 01',Ocean,19,'a','mm',2)
        brand(d,37,43,29,Navy)
        return im
    def sign(self):
        k=self.key;w=self.w;h=self.h
        im=Image.new('RGB',(w,h),col(Navy))
        d=ImageDraw.Draw(im);r=self.r
        if k in ('title','hall'):
            brand(d,119,124,99)
            title,detail=(('PORTO ALBA','STAZIONE MARITTIMA') if k=='title' else ('TRAGHETTI','FERRY TERMINAL'))
            txt(d,(616,111),title,White,112,'a','mm',4)
            txt(d,(603,210),detail,Ice,31,'a','mm',6)
        elif k in ('departures','arrivals','tickets'):
            t0,t1,a={'departures':('Partenze','Departures',0),
                     'arrivals':('Arrivi','Arrivals',pi),
                     'tickets':('Biglietteria','Ticket office',-pi*.5)}[k]
            square(d,0,0,13,h,Sun)
            if k=='tickets':
                rect(d,(57,69,199,177),11,Ice)
                for x in [57,199]:cir(d,x,122,16,Navy)
                for y in range(75,182,16):line(d,[(146,y),(146,y+7)],Navy,5)
                for y in [103,119,135]:line(d,[(82,y),(124,y)],Navy,4)
            else:ferry(d,121,127,83,White)
            txt(d,(246,91),t0,White,101,'a','lm')
            txt(d,(251,195),t1,Ice,59,'a','lm')
            arrow(d,903,127,78,Sun,a)
        elif k in ('gate1','gate2'):
            square(d,0,0,245,256,Sun)
            txt(d,(122,131),k[-1],Navy,232)
            ferry(d,350,123,71,Ice)
            txt(d,(457,84),'Imbarco',White,86,'a','lm')
            txt(d,(461,176),'Boarding',Ice,56,'a','lm')
            arrow(d,938,131,56,White,-pi*.5)
        elif k=='bar':
            square(d,0,0,w,h,'124641')
            txt(d,(617,101),'LEVANTE',White,126,'d','mm',14)
            txt(d,(614,202),'CAFFÈ   /   BAR',Sun,33,'a','mm',6)
            for i in range(3):sweep(d,42,128+i*21,174,9,Ice,8,phase=1.6+i*.29)
            cir(d,136,83,29,Sun)
        elif k=='board':
            square(d,5,5,w-10,h-10,Black)
            square(d,7,5,w-14,79,Ocean)
            ferry(d,48,42,32,Ice)
            txt(d,(110,44),'PARTENZE',White,39,'a','lm')
            txt(d,(357,46),'Departures',Ice,31,'a','lm')
            txt(d,(958,44),'06.42',Sun,37,'m','rm')
            for x,t in [(41,'ORA'),(209,'DESTINAZIONE'),(534,'NAVE'),(871,'IMBARCO')]:
                txt(d,(x,112),t,Ice,22,'a','lm')
            rows=[('06.50','SAN VERO','VELA BIANCA','1'),('07.15','CAPO LUCIA','GABBIANO','2'),
                  ('08.20','SAN VERO','SOLE MIO','1'),('09.45','CAPO LUCIA','SIRENA','2'),
                  ('10.30','SAN VERO','TRAMONTANA','2'),('11.00','CAPO LUCIA','VELA BIANCA','1')]
            for j,row in enumerate(rows):
                y=165+58*j
                if j%2==0:square(d,16,y-28,992,55,'203641')
                for i,(x,t) in enumerate(zip([40,204,537,916],row)):
                    txt(d,(x,y),t,Sun if i==0 or i==3 or j==0 else Bone,37,'m','lm')
                line(d,[(21,y+28),(1001,y+28)],'506365',1)
        elif k=='ticket':
            square(d,0,0,w,92,Ocean)
            brand(d,55,47,38)
            txt(d,(115,45),'PORTO ALBA',White,43,'a','lm')
            txt(d,(43,136),'Acquista biglietti',White,38,'a','lm')
            txt(d,(43,178),'Purchase tickets',Ice,28,'a','lm')
            for i,where in enumerate(['San Vero','Capo Lucia']):
                y=210+i*91
                rect(d,(40,y,474,y+78),10,Lagoon)
                ferry(d,91,y+39,27,Ice)
                txt(d,(153,y+40),where,White,32,'a','lm')
                arrow(d,433,y+39,21,Sun)
            for i,t in enumerate(['IT','EN','DE','FR']):
                rect(d,(42+i*111,417,139+i*111,479),7,Sun if i==0 else Ocean)
                txt(d,(91+i*111,449),t,Navy if i==0 else White,26,'a')
        elif k=='sail':
            brand(d,254,233,207)
            txt(d,(256,470),'PORTO ALBA',White,33,'a','mm',7)
        elif k=='menu':
            square(d,0,0,w,h,'19372e')
            for x in (11,18):d.rectangle((x,x,w-x,h-x),outline=col('c5b88c'),width=2)
            txt(d,(258,61),'LEVANTE',Sun,42,'d','mm',9)
            txt(d,(258,103),'CAFFÈ     /     BAR',Ice,21,'a','mm',4)
            for i,t in enumerate(['Espresso','Cappuccino','Macchiato','Spremuta','Limonata','Tè freddo','Cornetto','Panino']):
                y=154+41*i
                txt(d,(50,y),t,White,31,'a','lm')
                txt(d,(459,y),['1.20','1.80','1.40','3.50','2.50','2.70','1.80','4.50'][i],Sand,26,'m','rm')
                line(d,[(55,y+20),(456,y+20)],'587064',1)
        elif k=='vehicles':
            car(d,78,130,54,White)
            txt(d,(173,89),'Veicoli',White,61,'a','lm')
            txt(d,(173,169),'Vehicles',Ice,46,'a','lm')
            arrow(d,441,128,45,Sun)
        elif k=='clearance':
            square(d,0,0,w,h,White)
            for i in range(2):
                for x in range(-44,w+80,92):
                    y=i*208
                    poly(d,[(x,y),(x+34,y),(x+67,y+47),(x+33,y+47)],Red)
            arrow(d,66,143,45,Navy,pi*.5)
            arrow(d,446,143,45,Navy,pi*.5)
            txt(d,(251,127),'4,50 m',Navy,115,'n')
        elif k=='clock':
            cir(d,128,128,127,Bone)
            for j in range(60):
                a=tau*j/60
                def p(r):return (127+r*sin(a),127-r*cos(a))
                line(d,[p(89 if j%5==0 else 104),p(116)],Carbon,6 if j%5==0 else 2)
            line(d,[(126,128),(104,191)],Navy,10)
            line(d,[(126,128),(45,153)],Navy,7)
            line(d,[(126,128),(164,31)],Red,2)
            cir(d,128,128,9,Clay)
        elif k=='grate':
            square(d,0,0,w,h,Black)
            for i in range(18):
                y=i*15
                square(d,0,y,w,6,'536362')
                square(d,0,y,w,2,'8b9895')
            for x in [32,122,210]:square(d,x,0,5,h,'394b4d')
        elif k=='keys':
            for j in range(8):
                for i in range(6):
                    x=13+39*i;y=13+29*j
                    rect(d,(x,y,x+33,y+23),4,Red if (j,i)==(7,5) else Lagoon if j==7 else Bone)
                    txt(d,(x+16,y+11),str((6*j+i)%10) if j>=4 else chr(65+j*6+i),Navy,17,'m')
        elif k=='qr':
            square(d,0,0,w,h,White)
            for i in range(28):
                for j in range(28):
                    if r.random()>.5:square(d,16+i*8,16+j*8,8,8,Navy)
            for x,y in [(15,15),(182,15),(15,182)]:
                for k0,c in enumerate([Navy,White,Navy]):
                    square(d,x+k0*11,y+k0*11,59-k0*22,59-k0*22,c)
        elif k=='receipt':
            square(d,0,0,w,h,White)
            square(d,0,0,w,57,Ocean)
            txt(d,(21,29),'VELA BIANCA',White,25,'a','lm')
            txt(d,(20,83),'SAN VERO',Navy,28,'a','lm')
            txt(d,(21,124),'06.50    /    A01',Navy,21,'m','lm')
            for x in range(22,231,4):
                if r.random()>.3:square(d,x,159,r.integers(1,5),58,Navy)
        elif k=='cycle':
            for j in range(3):
                a=tau*j/3
                pp=lambda x,y:(128+x*cos(a)-y*sin(a),137+x*sin(a)+y*cos(a))
                line(d,[pp(-62,-42),pp(-18,-87),pp(2,-87),pp(41,-52)],Ice,25)
                poly(d,[pp(8,-48),pp(59,-96),pp(64,-34)],White)
        elif k=='arrows':
            square(d,0,0,256,256,Ocean)
            arrow(d,128,128,87,White)
        elif k=='beans':
            square(d,0,0,256,256,'633928')
            for j in range(164):
                x,y=r.integers(0,256,2);a=r.uniform(0,tau)
                cir(d,x,y,15,'432818')
                line(d,[(x-13*cos(a),y-13*sin(a)),(x+13*cos(a),y+13*sin(a))],'805243',4)
        elif k=='sleeve':
            square(d,0,0,w,h,White)
            square(d,0,56,w,154,'205754')
            cir(d,67,103,23,Sun)
            for i in range(2):sweep(d,22,141+i*10,86,4,White,4)
            txt(d,(62,181),'LEVANTE',White,22)
        elif k=='stripes':
            square(d,0,0,w,h,White)
            for x in range(-200,w+160,160):
                poly(d,[(x,0),(x+77,0),(x+153,h),(x+77,h)],Red)
        elif k=='lane':
            square(d,0,0,w,h,Ocean)
            arrow(d,127,129,83,White,-pi*.5)
        return im
    def build(self):
        if self.key in ('concrete','ivory','metal','planks','roof','floor','quay','ceramic','deck','road','cloth','rubber','leaf','bark','soil'):return self.rough()
        if self.key=='white':return Image.new('RGB',(self.w,self.h),'#ffffff')
        if self.key=='mural':return self.fresco()
        if self.key=='glass':return self.reflect()
        im=self.poster() if self.key in ('lucia','vero') else self.sign()
        return self.grime(im,.28 if self.key in ('ticket','board','clock','menu') else .61,.18)
def generate():
    activate()
    page=Image.new('RGB',(4096,4096),'#817563')
    cover=np.zeros((4096,4096),dtype=bool)
    for k,(x,y,w,h) in PORT.items():
        tile=Alba(k).build()
        assert tile.size==(w,h)
        if k in ('floor','quay','ceramic','concrete','deck','planks','road','roof'):
            inner=tile.resize((w-12,h-12),Image.Resampling.LANCZOS)
            tile=Image.fromarray(np.pad(np.array(inner),((6,6),(6,6),(0,0)),mode='wrap'))
        assert not cover[y:y+h,x:x+w].any(),k
        cover[y:y+h,x:x+w]=True
        page.paste(tile,(x,y));print(k,flush=True)
        if k=='mural':tile.save(ART/'mural.jpg',quality=95)
    assert cover.all()
    src=ART/'alba.tmp.png'
    page.save(src,compress_level=4)
    os.replace(src,OUT/'Terminal.png')
    page.resize((1830,1830),Image.Resampling.LANCZOS).save(ART/'materials.jpg',quality=95)
if __name__=='__main__':generate()
