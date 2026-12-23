"""One 2K equipment page. Limestone, washed lime, malachite and harbour signs.
The crest is a shell bursting into the negative space of two sea eagles.
"""
from pathlib import Path
import sys
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART.parent/'Fort'))
from irisatlas import *
import atlas
ART=Path(__file__).resolve().parent
TOWN={
    'stone':(0,0,1024,1024),'ashlar':(1024,0,512,512),'concrete':(1536,0,512,512),
    'vault':(1024,512,512,512),'plaster':(1536,512,512,512),
    'pave':(0,1024,512,512),'floor':(512,1024,512,512),
    'metal':(0,1536,512,512),'planks':(512,1536,512,512),
    'chart':(1024,1024,512,512),'crest':(1536,1024,256,256),'range':(1792,1024,256,256),
    'screen':(1536,1280,256,256),'oxide':(1792,1280,256,256),
    'flag':(1024,1536,512,256),'name':(1536,1536,512,128),'post':(1536,1664,512,128),
    'station':(1024,1792,256,256),'path':(1280,1792,256,128),'gear':(1280,1920,256,128),
    'rack':(1536,1792,256,128),'panel':(1536,1920,256,128),
    'cloth':(1792,1792,128,128),'white':(1920,1792,128,128),
    'strip':(1792,1920,256,128),
}
def activate():
    atlas.TILES.clear();atlas.TILES.update(TOWN);atlas.RES=2048
    for a,b in [('tile','plaster'),('camo','cloth'),('rope','cloth')]:atlas.TILES[a]=atlas.TILES[b]
    if 'fabric' in sys.modules:atlas.install()
Patina='476b6d';Sky='6e9892';Lime='e2dac6';Navy='203943';Lagoon='295360'
OldGold='deb260';Buoy='d05738';Snow='f3e7d4';GoldLeaf='ebb85d';Carbon='233136'
Soot='121c20';Iron='465358';Haze='9ba6a2';Pine='536053';Beryl='4b9181'

def eagles(d,x,y,r,shell=Lime,copper=OldGold,lead=Navy):
    # The motif works as a worn brass relief or a two-colour pennant.
    def coords(pts):return [(x+r*a/100,y+r*b/100) for a,b in pts]
    for s in (-1,1):
        for j in range(3):
            p=[(7,1+j*11),(87-9*j,-32+j*19),(75-9*j,-16+j*18),(15,10+j*10)]
            poly(d,coords([(s*a,b) for a,b in p]),copper)
        head=[(5,-9),(13,-25),(26,-31),(34,-30),(46,-21),(29,-21),(23,-11)]
        poly(d,coords([(s*a,b) for a,b in head]),shell)
        cir(d,*coords([(s*28,-27)])[0],r*.016,lead)
    poly(d,coords([(-5,-16),(0,-51),(5,-16),(9,20),(0,36),(-9,20)]),shell)
    cir(d,*coords([(0,-51)])[0],r*.076,copper)
    for a in range(-65,76,23):
        t=radians(a)
        line(d,coords([(sin(t)*13,-51-cos(t)*13),(sin(t)*25,-51-cos(t)*25)]),copper,max(1,r*.029))
    for j in range(2):
        pts=[(a,45+j*10+3.1*cos(a*.164)) for a in np.linspace(-51+j*7,51-j*7,42)]
        line(d,coords(pts),shell,max(1,r*.034))

class Salt(CoastTile):
    def rock(self):
        n=self.n;v=self.v;k=self.key
        if k=='stone':
            p=self.layer('Stone','cec8b6',1.17)+self.layer('Wall','000000',.44)
            contrast=np.clip((p.mean(2)-144)*.44,-24,8)
            p+=contrast[...,None]
            scour=sat(.64*self.stain()+.41*n(8,167)+.36*n(1)-1.04)
            p=mix(p,'888161',.62*scour)
            p*=1+(.029*self.fbm(127)+.014*n(1)-.059*n(74,38))[...,None]
            # Salt blooms are concentrated under the cordon, above the algae.
            sea=sat((v-.78)*5.7+.31*self.fbm(101)+.16*n(1)-.11)
            salt=sat((v-.61)*5.8+.51*self.fbm(46)+.21*n(1)-.51)-sea*.93
            p=mix(p,'eee9d9',.23*salt)
            p=mix(p,'62664b',sea*.48)
            return rgb(p)
        if k=='plaster':
            base=self.layer('Render','ddd1b1',.79)
            chip=self.layer('Wall','a08260',1)
            peel=self.fbm(119)+.38*self.stain()+.18*n(2)+.18*n(1)
            p=mix(base,chip,sat(4*(peel-1.11)))
            trim=sat((v-.68)*54+n(1)+.57*n(9))
            p=mix(p,self.layer('Render','497675',.81),trim*(1-sat(3*(peel-.72))))
            p=mix(p,'846142',.27*sat(.41*n(3,62)+.47*self.stain()+.18*n(1)-.44))
            return rgb(p)
        if k=='concrete':
            p=self.layer('Slab','e2d7be',.98)+self.layer('Wall','000000',.44)
            p*=1+(.043*self.fbm(39)+.016*n(1)-.042*self.stain())[...,None]
            return rgb(p)
        brick=k=='vault';floor=k=='floor';court=k=='pave'
        rows=18 if brick else 8 if court else 10
        base='af8467' if brick else 'beb7a3' if court else 'aa9e8a' if floor else 'cec5ad'
        p=self.layer('Floor' if court or floor else 'Slab',base,.88)+self.layer('Wall','000000',.47)
        x=self.x+.66*self.fbm(23)+n(1)*.29
        y=self.y+.72*self.fbm(31)+n(1)*.31
        iy=np.floor(y*rows/self.h).astype(int)%rows
        dy=y%(self.h/rows)
        dy=np.minimum(dy,self.h/rows-dy)
        dx=x*0;tint=x*0
        for j in range(rows):
            nx=9 if brick else 4 if court else 5 if floor else 3+j%3
            width=self.w/nx
            sel=iy==j
            breaks=(np.arange(nx)+.5*(j%2)+self.r.uniform(-.16,.16,nx)*(.16 if court else 1))*width
            dist=x[sel][:,None]-breaks
            dx[sel]=np.minimum((dist%self.w).min(1),((-dist)%self.w).min(1))
            tint[sel]=self.r.normal(0,.067,nx)[(dist%self.w).argmin(1)]
        d=np.minimum(dx,dy)
        fault=.57*self.fbm(4)+.47*n(1)
        seam=sat(1.59+fault-d)
        worn=sat(.61+(2.6+fault-d)*.61)
        shade=.14*np.roll(worn,2,axis=0)+.057*np.roll(worn,2,axis=1)-.27*worn
        runs=sat(.57*n(5,79)+.38*self.stain()+.31*n(1)-.32)
        p*=1+(tint+.052*self.fbm(57)+.029*n(1)+shade-.164*runs)[...,None]
        return rgb(mix(p,self.layer('Stains','887660' if brick else '736c5c',.66),seam*.92))
    def chart(self):
        x,y=self.x,self.y;v=self.v;u=self.u
        # Fictitious naval plot of a current channel and obstacle contours.
        coast=.53+.13*np.sin(7*v)-.47*u+.21*self.fbm(107)
        land=(coast-.16)*3
        p=mix('527c87','b4d2bf',sat(1.+land*1.12))
        p=mix(p,'d6c392',sat(land*88))
        p=mix(p,Patina,sat((land-.038)*4.2)*.49)
        p=mix(p,Lime,.91*sat((.056-abs(land))*25))
        p=mix(p,Navy,((land*7)%1<.21)*.41)
        p=mix(p,Lime,(((x%64)<1.9)|((y%64)<1.9))*.74)
        im=rgb(p);d=ImageDraw.Draw(im)
        for x,y in self.r.integers(30,475,(39,2)):
            text(d,(x,y),str(self.r.integers(6,87)),Iron,10,'m')
        for x,y in [(246,110),(151,323),(329,234),(221,412)]:
            ring(d,x,y,9,Buoy,2);line(d,[(x-13,y-13),(x+13,y+13)],Buoy,2)
        line(d,[(434,501),(307,301),(322,239),(248,107),(245,6)],Buoy,2)
        for r in (38,81,153):ring(d,329,234,r,Buoy,2)
        for t in range(20):
            a=t*pi/10
            line(d,[(329+139*cos(a),234+139*sin(a)),(329+150*cos(a),234+150*sin(a))],Buoy,3)
        box(d,(17,18,202,76),Lime)
        text(d,(109,41),'CANALE DI ALBA',Navy,29)
        text(d,(105,66),'IDR 09   1 : 50 000',Navy,14,'m')
        return self.grime(im,.52,.11)
    def marks(self):
        k=self.key;w=self.w;h=self.h
        im=Image.new('RGB',(w,h),col(Navy))
        d=ImageDraw.Draw(im)
        if k=='crest':
            for r,c in [(124,Carbon),(119,GoldLeaf),(112,Navy),(108,Patina),(104,Navy)]:cir(d,128,128,r,c)
            eagles(d,128,126,108)
            text(d,(128,208),'A A   X V I I',Lime,19)
        elif k=='range':
            cir(d,128,128,126,Carbon);ring(d,128,128,118,Snow,2)
            for i in range(72):
                a=(i-18)*pi/36.
                t=(cos(a),sin(a))
                line(d,[(128+t[0]*r,128+t[1]*r) for r in [101 if i%6==0 else 109,118]],OldGold if i%6==0 else Lime,2)
                if i%6==0:text(d,(128+87*t[0],128+87*t[1]),'%03d'%(5*i),Lime,17)
            for a,c in [(0,Buoy),(pi,Lime)]:star(d,128+51*sin(a),128-51*cos(a),10,4,c)
            text(d,(128,128),'17',GoldLeaf,39)
        elif k=='flag':
            poly(d,[(3,0),(152,0),(373,256),(223,256)],Buoy)
            poly(d,[(180,0),(212,0),(433,256),(401,256)],Lime)
            eagles(d,374,130,135)
            box(d,(0,0,12,255),Lime)
            p=array(im)
            p*=1+(.087*self.fbm(47)+.043*self.n(1)+.074*np.cos(self.u*21.43)*self.v)[...,None]
            return rgb(p)
        elif k in ('name','post'):
            box(d,(6,6,w-7,h-7),OldGold)
            box(d,(10,10,w-11,h-11),Navy if k=='name' else Patina)
            if k=='name':
                text(d,(258,58),'SCOGLIO ALTO',Lime,79,'d')
                text(d,(256,101),'BATTERIA   LITORANEA   •   1894',OldGold,19,'n')
            else:
                text(d,(257,57),'OSSERVATORIO MARITTIMO',Lime,52)
                text(d,(258,95),'COMANDO     •     17     •     SEGNALE',OldGold,18,'n')
        elif k=='screen':
            box(d,(0,0,256,256),'142522')
            for r in [24,48,72,97,103]:ring(d,128,131,r,Beryl,1)
            for j in range(36):
                a=j*pi/18
                line(d,[(128+cos(a)*r,131+sin(a)*r) for r in [0 if j%6==0 else 91,101]],Beryl,1)
            line(d,[(128,131),(94,38)],'b3f2a6',2)
            for i in range(10):
                a,r=self.r.uniform(0,tau),self.r.uniform(12,86)
                x=128+r*cos(a);y=131+r*sin(a)
                cir(d,x,y,2,GoldLeaf);text(d,(x+4,y-5),'V %d'%i,Lime,8,'m','lm')
            text(d,(9,16),'PPI 17   •   12 NM',Lime,14,'m','lm')
            text(d,(247,241),'NAV / 24',Lime,12,'m','rm')
            return self.grime(im,.28,0)
        elif k=='station':
            box(d,(7,7,248,248),Ivory);box(d,(12,12,243,243),Navy)
            box(d,(13,13,242,82),Buoy)
            text(d,(128,53),'BATTERIA  AA',Snow,43)
            text(d,(129,174),'17',Lime,153)
        elif k=='path':
            box(d,(8,8,247,119),Lime);box(d,(11,11,244,116),Patina)
            text(d,(82,58),'TORRE',Snow,53)
            text(d,(82,92),'OSSERVAZIONE',Lime,20)
            poly(d,[(148,60),(192,60),(192,32),(231,65),(192,98),(192,72),(148,72)],Snow)
        elif k=='gear':
            box(d,(0,0,w,h),Pine)
            text(d,(114,41),'STAZ.  17  /  LOG',Lime,31)
            code(d,20,73,137,29)
            text(d,(201,84),'4F',OldGold,37)
        elif k=='rack':
            box(d,(0,0,w,h),Iron)
            box(d,(12,13,117,51),Soot)
            text(d,(66,33),'041.95',GoldLeaf,22,'m')
            for i in range(6):
                cir(d,139+18*i,32,5,Beryl if i%3 else Buoy)
            for j in range(3):
                for i in range(16):
                    box(d,(13+15*i,68+15*j,23+15*i,77+15*j),Carbon)
        elif k=='panel':
            box(d,(0,0,w,h),Iron)
            text(d,(127,18),'TRASMISSIONE   /   AA  17',Lime,13,'m')
            for i in range(5):
                x=29+i*49
                cir(d,x,61,17,Soot);ring(d,x,61,16,Lime,1)
                line(d,[(x,61),(x-5+i*2,47)],Buoy,1)
                box(d,(x-8,86,x+8,108),Carbon)
        elif k=='strip':
            box(d,(0,0,w,h),OldGold)
            for i in range(-1,5):
                x=i*64
                poly(d,[(x,0),(x+32,0),(x+96,128),(x+64,128)],Carbon)
        else:raise KeyError(k)
        return self.grime(im,.82,.59)
    def build(self):
        k=self.key
        if k in ('stone','ashlar','plaster','vault','pave','floor','concrete'):return self.rock()
        if k=='metal':return self.painted()
        if k=='oxide':return self.oxide()
        if k=='planks':return rgb(load('Planks',512,512).transpose(1,0,2)*.84+color('895c42')*.16)
        if k=='chart':return self.chart()
        if k=='white':return Image.new('RGB',(self.w,self.h),'#ffffff')
        if k=='cloth':
            f=.045*self.fbm(18)+.039*np.sin(self.x*pi/1.53)+.07*self.n(1)
            return rgb(color('e9e9de')*(1+f)[...,None])
        return self.marks()

def generate():
    activate()
    page=Image.new('RGB',(2048,2048),'#817563')
    cover=np.zeros((2048,2048),dtype=bool)
    for k,(x,y,w,h) in TOWN.items():
        tile=Salt(k).build()
        assert tile.size==(w,h)
        assert not cover[y:y+h,x:x+w].any()
        cover[y:y+h,x:x+w]=True
        page.paste(tile,(x,y));print(k,flush=True)
    assert cover.all()
    src=ART/'salt.tmp.png'
    page.save(src,compress_level=4)
    os.replace(src,OUT/'Scoglio.png')
    page.resize((1450,1450),Image.Resampling.LANCZOS).save(ART/'materials.jpg',quality=95)
if __name__=='__main__':generate()
