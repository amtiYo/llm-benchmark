"""Cape Lucia and Stella Maris share one atlas of freshly authored materials.

Wall and floor grains come from the project's CC0 surface library.
The limestone joints, weathering, mosaic, signwriting, stained glass and
nautical ephemera are composed here in the project's atlas coordinates.
"""
import sys
from pathlib import Path
FOLDER=Path(__file__).resolve().parent
sys.path.insert(0,str(FOLDER.parent/'Props'))
import atlas
from atlas import *

TOWN={
    'wash':(0,0,1024,1024), 'redwash':(1024,0,1024,1024),
    'stone':(2048,0,1024,1024), 'ashlar':(3072,0,1024,1024),
    'plaster':(0,1024,1024,1024), 'tile':(1024,1024,1024,1024),
    'pave':(2048,1024,1024,1024), 'floor':(3072,1024,1024,1024),
    'metal':(0,2048,1024,1024), 'planks':(1024,2048,1024,1024),
    'concrete':(2048,2048,1024,1024), 'rose':(3072,2048,1024,1024),
    'sail':(0,3072,1024,512), 'lucija':(0,3584,1024,256),
    'dedication':(0,3840,1024,256), 'oxide':(1024,3072,1024,1024),
    'clock':(2048,3072,512,512), 'chart':(2560,3072,512,512),
    'lens':(2048,3584,512,512), 'danger':(2560,3584,512,256),
    'rope':(2560,3840,256,256), 'white':(2816,3840,256,256),
    'border':(3072,3072,1024,256), 'pew':(3072,3328,1024,256),
    'controls':(3072,3584,512,512), 'grate':(3584,3584,512,512),
}
def activate():
    atlas.TILES.clear();atlas.TILES.update(TOWN)
    if 'fabric' in sys.modules:atlas.install()

def italic(d,xy,string,c,size,style='Georgia',anc='mm'):
    path='/System/Library/Fonts/Supplemental/'+style+'.ttf'
    d.text(xy,string,font=ImageFont.truetype(path,int(size)),anchor=anc,fill=col(c))
def radial(cx,cy,a):
    return lambda x,y=0:(cx+cos(a)*x-sin(a)*y,cy+sin(a)*x+cos(a)*y)
def star(d,x,y,r,n,tint,angle=0,k=.37):
    poly(d,[radial(x,y,angle+j*pi/n)(r*(k if j%2 else 1)) for j in range(2*n)],tint)
def polyband(d,x,y,r1,r2,a1,a2,c,steps=6):
    aa=np.linspace(a1,a2,steps)
    poly(d,[radial(x,y,a)(r1) for a in aa]+[radial(x,y,a)(r2) for a in aa[::-1]],c)
def triple(d,xy,c):
    for k in (-6,0,6):
        x,y=xy
        cir(d,x+k,y,2,c)

class CoastTile(Tile):
    def layer(self,name,col,weight=1):
        p=load(name,self.w,self.h)
        return color(col)+weight*(p-p.mean((0,1)))
    def rock(self):
        n=self.n;v=self.v
        if self.key=='stone':
            # Narrow quarried limestone courses, dark mortar filling voids.
            p=self.layer('Stone','c9b99c',.97)
            l=p.mean(2)
            dust=sat(self.fbm(93)+n(1)*.34+l*.00073)*.19
            p=mix(p,'cec2a8',dust)
            p+=np.clip((l-149)/24,-1,0)[...,None]*7
        else:
            p=self.layer('Brick','d1c4aa',1.33)
            p+=self.layer('Wall','000000',.41)
            p+=self.fbm(187)[...,None]*12
        run=sat(n(4,148)*.63+n(1,63)*.23+self.stain()*.28-.83)
        stain=.22*sat(self.fbm(96)+.25*n(1)-1.04)+.21*run
        return rgb(mix(p,'796854',stain))
    def wash(self):
        # Rain has vertically streaked pigment over the former white coat.
        # Dark patches show old rubble beneath missing plaster.
        v=self.v;n=self.n
        t=self.key
        base=self.layer('Render','dfddd2',.64)
        exposed=self.layer('Brick','bda987',1.2)
        wall=self.layer('Wall','c5b398',.92)
        damp=self.stain()
        flakes=self.fbm(124)*.6+n(31,59)*.16+n(7,22)*.16+n(3)*.10+n(1)*.09+damp*.27
        freshwater=sat(n(8,94)*.41+n(2,89)*.37+n(1)*.27+damp*.23-.61)
        troughs=np.maximum(.22,v*v)
        if t=='redwash':
            paint=(base-base.mean((0,1)))*.82+color('b64f35')
            undercoat=sat((flakes+.34*freshwater-.75)*5.1)
            p=mix(paint,base,undercoat*.78)
            p=mix(p,wall,sat((flakes-.91)*7))
            p+=.26*self.layer('Wall','000000',1)
        elif t=='plaster':
            p=base*.71+wall*.29
            p+=color([-3,-6,-12])
            p=mix(p,wall,sat((flakes-.75)*5)*.81)
        else:
            p=base*.91+wall*.09
            p=mix(p,wall,sat((flakes-.63)*5)*.74)
        cracks=sat((flakes+.27*freshwater+.11*troughs-1.08)*11)
        p=mix(p,exposed*(1+.061*n(1)[...,None]),cracks)
        edge=sat((np.roll(cracks,2,axis=0)-cracks)*.84)
        p*=1+(.029*damp+.026*n(1)+.027*self.fbm(94)-.15*freshwater+.096*edge)[...,None]
        return rgb(p)
    def paving(self):
        # Worn stone flags, or checker pavers with dark inlaid corner lozenges.
        church=self.key=='pave'
        n=self.n;x=self.x;y=self.y
        p=self.layer('Floor','b3a78f' if church else '9c9585',1.1)
        p+=self.layer('Wall','000000',.57)
        w,h=(128,128) if church else (256,128)
        b=np.floor(y/h)
        X=x+(.0 if church else (.5*w)*(b%2))
        a=np.floor(X/w)
        dx=X%w;dy=y%h
        dx=np.minimum(dx,w-dx)
        dy=np.minimum(dy,h-dy)
        if church:
            p=mix(p,p*color([.64,.63,.61]),((a+b)%2)*.49)
            corner=sat((27.2-dx-dy)*4.65)
            p=mix(p,p*color([.38,.42,.43]),corner)
            mask=np.minimum(np.abs(dx+dy-27.2),np.minimum(dx+corner*60,dy+corner*60))
        else:
            mask=np.minimum(dx,dy)
            t=self.r.random((9,6))
            p*=1+(.22*(t[b.astype(int),a.astype(int)]-.5))[...,None]
        seam=sat((1.69-mask+.91*self.fbm(7)+.33*n(1))*1.41)
        edge=np.roll(seam,3,axis=0)+np.roll(seam,2,axis=1)-2*seam
        p*=1+(.13*edge+.09*self.fbm(79)+.03*n(1)-.16*seam)[...,None]
        return rgb(p)
    def tile(self):
        p=self.layer('Tile','ae6542',1.05)
        p+=self.fbm(41)[...,None]*9
        return rgb(p)
    def oxide(self):
        # Verdigris accumulates on the broad faces of the copper cap.
        x=self.fbm(126)+.24*self.n(9,53)+.17*self.n(1)+.29*self.stain()
        hue=sat(.5+x*.43)
        p=mix('514a36','779184',hue)
        p=mix(p,'91a995',sat((x-.59)*1.84))
        p=mix(p,'776347',self.chip(.6)*.52)
        p*=1+(.08*self.fbm(37)+.047*self.n(1)+.042*self.n(4,68))[...,None]
        return rgb(p)
    def rose(self):
        # Eight fleurons, leaded roundels and splayed star panes.
        ink='241e1b';gold='ddad53';blue='265983';red='a94d32'
        im=Image.new('RGB',(1024,1024),'#312f2d')
        d=ImageDraw.Draw(im)
        for radius,fill in [(505,ink),(484,'98734e'),(462,ink),(446,'496e82'),(419,ink),(393,'934331'),(357,ink),(331,'25445e')]:
            cir(d,512,512,radius,fill)
        for i in range(24):
            a=tau*i/24
            p=radial(512,512,a)
            c=[blue,'41818c','26667a'][i%3]
            polyband(d,512,512,424,464,a+.009,a+tau/24-.009,c)
            polyband(d,512,512,363,394,a+.012,a+tau/24-.012,red)
            for x,r,col0 in [(451,12,gold),(406,13,'915136'),(343,11,'c69652')]:
                cx,cy=p(x)
                cir(d,cx,cy,r+6,ink);cir(d,cx,cy,r,col0)
            q=[p(x,y) for x,y in [(139,7),(185,-11),(291,16),(330,0)]]
            line(d,q,ink,8)
        for i in range(8):
            a=tau*i/8
            p=radial(512,512,a)
            for radius,fill in [(139,ink),(127,'dbc99a'),(119,'9b4c37'),(103,ink),(95,'266a88')]:
                cir(d,*p(256),radius,fill)
            for j in range(6):
                q=radial(*p(256),a+tau*j/6)
                poly(d,[q(x,y) for x,y in [(0,0),(46,-21),(89,0),(46,21)]],ink)
                poly(d,[q(x,y) for x,y in [(11,0),(46,-14),(78,0),(46,14)]],gold)
            for radius,fill in [(25,ink),(16,red)]:cir(d,*p(256),radius,fill)
            p=radial(512,512,a+pi/8)
            poly(d,[p(x,y) for x,y in [(157,0),(223,-12),(296,0),(223,12)]],ink)
            poly(d,[p(x,y) for x,y in [(184,0),(224,-6),(275,0),(224,6)]],'b3c393')
        for radius,fill in [(176,ink),(164,gold),(153,ink),(143,blue),(119,ink),(105,red)]:
            cir(d,512,512,radius,fill)
        star(d,512,512,128,8,ink,k=.53);star(d,512,512,110,8,'e8c474',k=.51)
        cir(d,512,512,31,ink);cir(d,512,512,23,'ffe4a8')
        for i in range(32):
            a=tau*i/32
            cir(d,*radial(512,512,a)(132),7,gold)
        p=array(im)
        p*=1+(.26*self.fbm(65)+.076*self.n(1)+.14*self.n(8))[...,None]
        return rgb(p)
    def mosaic(self):
        # An original maritime ex-voto in a hand-laid tile border. The vessel
        # and star repeat in the aisle inlay and on the fixed bell inscription.
        im=Image.new('RGB',(1024,512),'#a37d45')
        d=ImageDraw.Draw(im)
        ink='383429';sand='edd2a0';blue='334b5c';gold='dba053';beige='b88b50';red='a55038'
        for j in range(32):
            x0=512+(j-16)*52
            poly(d,[(512,112),(x0,512),(x0+23,512)],'bc914a')
        for radius,col0 in [(101,'d3ab64'),(93,'e8c879'),(85,'c49049'),(76,blue)]:
            cir(d,518,130,radius,col0)
        star(d,518,130,67,8,'e0b15f',k=.38);star(d,518,130,49,8,sand,k=.32)
        cir(d,518,130,12,gold)
        for i,x in enumerate([99,252,381,670,792,893]):
            yy=[129,182,85,110,162,94][i]
            star(d,x,yy,24 if i%2 else 16,4,sand,k=.21)
        # Coastline in four ochre layers.
        for j in range(4):
            path=[(x,247+12*j+45*sin(x*.016+j*.71)+12*sin(x*.037-j*.33)+8*cos(x*.068)) for x in range(0,1027,11)]
            poly(d,path+[(1024,460),(0,460)],['b0864a','9a7043','826043','735039'][j])
        for x,y in [(135,259),(165,248),(195,255),(103,271),(201,271),(842,252),(879,243),(909,248)]:
            box(d,(x,y,x+29,y+43),sand);box(d,(x+6,y+11,x+11,y+20),ink)
            poly(d,[(x-4,y),(x+18,y-12),(x+33,y)],red)
        poly(d,[(87,283),(94,178),(118,178),(128,283)],sand)
        box(d,(85,171,126,180),blue);box(d,(96,150,115,171),sand)
        poly(d,[(90,150),(105,135),(122,150)],blue)
        for j in range(12):
            p=[(x,304+j*14+7*cos(x*.047+j*.96)+3*sin(x*.094-j*1.77)) for x in range(0,1029,7)]
            poly(d,p+[(1024,512),(0,512)],['3b6275','47646b','4a7c7c','305463'][j%4])
            line(d,p,sand if j in [0,5,11] else blue,5)
        # Two lateen sails and clinker-built hull against the water.
        line(d,[(510,391),(484,201)],ink,10)
        line(d,[(322,149),(612,327)],ink,9)
        line(d,[(322,149),(290,354)],ink,4)
        line(d,[(620,391),(630,174)],ink,7)
        line(d,[(588,161),(755,326)],ink,8)
        poly(d,[(327,154),(611,328),(366,297)],sand)
        poly(d,[(591,165),(751,323),(606,297)],'d8b576')
        for t in range(4):
            line(d,[(367+17*t,184+11*t),(413+41*t,297+5*t)],'bf995c',3)
        poly(d,[(258,323),(374,352),(682,354),(790,306),(737,396),(423,412),(308,387)],ink)
        poly(d,[(276,339),(378,365),(679,367),(767,332),(729,379),(403,394),(318,377)],red)
        line(d,[(294,361),(411,382),(723,376),(762,342)],sand,5)
        for x in range(345,715,48):cir(d,x,363,6,gold)
        for j,c in [(14,ink),(26,gold),(36,blue),(45,sand)]:
            d.rectangle((j,j,1023-j,511-j),outline=col(c),width=12)
        for x in range(48,1001,36):
            for y in [32,478]:cir(d,x,y,6,'e3b15b')
        # Break edges into irregular tesserae with rough mortar.
        x=self.x+1.23*self.n(21);y=self.y+1.23*self.n(17)
        t=(x//6).astype(int);u=(y//6).astype(int)
        col0=array(im)[np.clip(u*6+3,0,511),np.clip(t*6+3,0,1023)]
        mask=((x%6)<1.17)|((y%6)<1.17)
        p=mix(col0,'736247',mask*.33)
        p*=1+(.089*self.fbm(89)+.068*self.n(6)+.041*self.n(1))[...,None]
        return rgb(mix(p,'afa284',self.chip()*sat(.38+self.stain()*.41)))
    def plate(self):
        name=self.key
        if name=='lucija':
            im=Image.new('RGB',(1024,256),'#244758')
            d=ImageDraw.Draw(im)
            d.rounded_rectangle((11,11,1012,244),radius=18,outline=col('f0d7a4'),width=7)
            for x in [36,988]:
                for y in [36,220]:screw(d,x,y,11)
            text(d,(510,56),'S  V  J  E  T  I  O  N  I  K','d8c99e',42,'n')
            italic(d,(511,141),'SV. LUCIJA','ebe4cf',96,'Georgia Bold')
            for x in [116,906]:star(d,x,130,44,8,'d5af70')
            text(d,(512,211),'P  O  M  O  R  S  K  A      S  L  U  Ž  B  A','ecdcb8',23,'n')
            return self.grime(im,.8,.67)
        p=self.layer('Slab','e5d6b7',1.52)
        im=rgb(p);d=ImageDraw.Draw(im)
        for x in [74,946]:star(d,x,125,35,8,'826a44')
        for t,c in [(3,'f5e1bc'),(-3,'514536'),(0,'6b5b40')]:
            italic(d,(511+t,96+t),'STELLA   MARIS',c,82,'Times New Roman Bold')
            italic(d,(511+t,180+t),'A N N O    •    M D C C L I I',c,41,'Times New Roman')
        return self.grime(im,.59,.22)
    def clock(self):
        im=Image.new('RGB',(512,512),'#39352a')
        d=ImageDraw.Draw(im)
        for r,c in [(251,'514c3c'),(241,'ad8e5a'),(237,'28261f'),(227,'d8cfb4'),(166,'343027'),(162,'cbbd99')]:
            cir(d,256,256,r,c)
        for j in range(60):
            a=tau*j/60
            p=radial(256,256,a)
            line(d,[p(207 if j%5==0 else 214),p(226)],'4e4130',5 if j%5==0 else 3)
        for j,n in enumerate('XII I II III IV V VI VII VIII IX X XI'.split()):
            x,y=radial(256,256,j*pi/6-pi/2)(187)
            italic(d,(x,y),n,'312d24',39,'Times New Roman Bold')
        star(d,256,256,134,12,'ad9367',k=.25)
        for radius,c in [(56,'c0b38b'),(51,'ad945d'),(46,'d5c7ac')]:
            cir(d,256,256,radius,c)
        return self.grime(im,.68,.39)
    def chart(self):
        im=Image.new('RGB',(512,512),'#c3d6c6');d=ImageDraw.Draw(im)
        for j in range(14):
            pts=[(x,119+47*sin(x*.013)+28*cos(x*.028)-7*cos(x*.06)+j*8) for x in range(0,523,6)]
            line(d,pts,'78a0a6',2)
        for j in [2,1,0]:
            pts=[(x,118+47*sin(x*.013)+28*cos(x*.028)-7*cos(x*.06)+j*11) for x in range(0,523,6)]
            poly(d,pts+[(512,0),(0,0)],['cebb8f','f5e8ca','b8ccc2'][j])
        for j in range(12,512,47):
            line(d,[(j,0),(j,512)],'989b84',1);line(d,[(0,j),(512,j)],'989b84',1)
        for x,y,a in [(139,269,.13),(238,321,.17),(331,163,.08),(451,266,.26)]:
            pts=[(x+r*cos(tau*j/24),y+r*sin(tau*j/24)) for j,r in enumerate((190+78*np.sin(np.arange(24)*.4)+42*self.r.random(24))*a)]
            poly(d,pts,'dacc9a');line(d,pts+[pts[0]],'6a705b',2)
        for i in range(135):
            x,y=self.r.integers(16,499,2)
            if y>212:text(d,(x,y),str(self.r.integers(32,183)),'688386',9,'n')
        line(d,[(3,488),(267,382),(343,276),(256,87)],'a14c3d',3)
        for j in range(5):ring(d,249,88,17+j*26,'b2674f',1)
        for xy,label in [((261,63),'SV. LUCIJA'),((402,63),'RT LUKA'),((171,241),'ORADA')]:
            italic(d,xy,label,'424b42',18,'Georgia')
        box(d,(340,441,500,509),'ebe4c8')
        text(d,(420,457),'K  1 4    /    2 7','665c47',18,'n')
        for j in range(7):
            x=356+j*18
            box(d,(x,472,x+18,481),'34322d' if j%2 else 'bcb293')
        star(d,54,395,39,8,'414e54')
        return self.grime(im,.37,.11)
    def lens(self):
        # Concentric Fresnel prisms with convex glints.
        r=np.sqrt((self.u-.5)**2+(self.v-.5)**2)
        q=(r*24)%1
        g=(.5+.5*np.cos(q*tau-.77))**.35
        p=mix('cc8c40','fff6cf',sat(.61*g+.8*np.exp(-r*r*14)))
        p*=1+(.06*self.n(1)+.1*np.cos(q*tau))[...,None]
        return rgb(p)
    def border(self):
        im=Image.new('RGB',(1024,256),'#a15838');d=ImageDraw.Draw(im)
        for y,h,c in [(0,18,'3d4d4e'),(27,8,'c9ab7a'),(44,4,'49585b'),(57,5,'cfb17a')]:
            for y0 in (y,256-y-h):box(d,(0,y0,1024,y0+h),c)
        for j in range(8):
            x=64+128*j
            poly(d,[(x-71,128),(x,52),(x+71,128),(x,204)],'d3b88a')
            poly(d,[(x-52,128),(x,74),(x+52,128),(x,182)],'485f63')
            star(d,x,128,49,8,'dfbc72')
            cir(d,x,128,10,'9b523a')
        return self.grime(im,.87,.61)
    def build(self):
        k=self.key
        if k in ('wash','redwash','plaster'):return self.wash()
        if k in ('stone','ashlar'):return self.rock()
        if k=='tile':return self.tile()
        if k in ('pave','floor'):return self.paving()
        if k=='oxide':return self.oxide()
        if k=='concrete':
            # Single hewn stone for the raised cornice and dressed surrounds.
            return rgb(self.layer('Slab','d9cdb4',1.34)+self.layer('Wall','000000',.57)+self.n(2)[...,None]*4)
        if k=='rose':return self.rose()
        if k=='sail':return self.mosaic()
        if k in ('lucija','dedication'):return self.plate()
        if k=='clock':return self.clock()
        if k=='chart':return self.chart()
        if k=='lens':return self.lens()
        if k=='border':return self.border()
        if k=='pew':
            p=load('Planks',1024,1024).transpose(1,0,2)[25:281]
            p=p*.78+color('8a5c35')*.26
            p*=1+(.07*self.n(97,1)+.04*self.fbm(27))[...,None]
            return rgb(p)
        if k=='rope':return self.weave('burlap')
        if k=='danger':
            im=Image.new('RGB',(512,256),'#dfae42');d=ImageDraw.Draw(im)
            d.rectangle((14,14,498,242),outline=col('35332a'),width=9)
            poly(d,[(117,49),(39,199),(196,199)],'252526')
            text(d,(119,151),'!','deb65b',93,'b')
            text(d,(339,109),'OPREZ','352f27',62,'b')
            text(d,(342,172),'VISOKI  NAPON','39342a',33,'n')
            return self.grime(im,.91,.89)
        return super().build()
def build():
    activate()
    image=Image.new('RGB',(RES,RES),(128,126,122))
    occupied=np.zeros((RES,RES),np.uint8)
    for k,(x,y,w,h) in TOWN.items():
        tile=CoastTile(k).build()
        assert tile.size==(w,h),k
        image.paste(tile,(x,y));occupied[y:y+h,x:x+w]+=1
        print(k,flush=True)
    assert np.all(occupied==1)
    tmp=FOLDER/'CoastTown.temp.png'
    image.save(tmp,compress_level=3)
    os.replace(tmp,OUT/'CoastTown.png')
    image.resize((1560,1560),Image.Resampling.LANCZOS).save(FOLDER/'CoastTown.jpg',quality=94)
if __name__=='__main__':build()
