"""Dock machinery atlas. Dedicated tire, industrial paint, fiberglass and
rolled steel plate islands plus original graphic marks for service fleets.
"""
import atlas
from atlas import *

DOCK={
    'tank':(0,0,2048,1024),'metal':(2048,0,1024,1024),'beam':(3072,0,1024,1024),
    'clad':(0,1024,1024,1024),'tread':(1024,1024,1024,1024),
    'concrete':(2048,1024,1024,1024),'planks':(3072,1024,1024,1024),
    'truck':(0,2048,1024,1024),'windscreen':(1024,2048,1024,512),
    'wheel':(1024,2560,512,512),'grate':(1536,2560,512,512),
    'cable':(2048,2048,512,512),'steel':(2560,2048,512,512),
    'radome':(2048,2560,512,512),'dirt':(2560,2560,512,512),
    'burn':(3072,2048,512,512),'rope':(3584,2048,512,512),
    'net':(3072,2560,512,512),'service':(3584,2560,512,512),
    'fire':(0,3072,1024,256),'quarry':(0,3328,1024,256),
    'stripe':(0,3584,1024,256),'chevron':(0,3840,1024,256),
    'rescue':(1024,3072,1024,256),'pelago':(1024,3328,1024,256),
    'van':(1024,3584,1024,256),'skiff':(1024,3840,1024,256),
    'grille':(2048,3072,512,256),'license':(2048,3328,512,256),
    'headlight':(2048,3584,512,256),'taillight':(2048,3840,512,256),
    'hazard':(2560,3072,512,512),'numeral':(2560,3584,512,512),
    'controls':(3072,3072,512,512),'grill':(3072,3584,512,512),
    'fuel':(3584,3072,512,512),'warning':(3584,3584,512,256),
    'tag':(3584,3840,256,256),'reflect':(3840,3840,128,256),
    'white':(3968,3840,128,128),'grip':(3968,3968,128,128),
}
def activate():
    atlas.TILES.clear();atlas.TILES.update(DOCK)
    # Atlas-only builds also work without importing the mesh library.
    import sys
    if 'fabric' in sys.modules:atlas.install()

class DockTile(Tile):
    def vessel(self):
        # Butt-welded rings of rolled steel, staggered shell seams, white
        # paint eroding from the foundation and under the crown of the tank.
        v,u=self.v,self.u
        base=array(self.painted())
        rows=np.floor(v*7)
        x=(u*9+.5*(rows%2))%1
        y=(v*7)%1
        seam=np.abs(np.sin(y*pi))**.61
        wear=self.fbm(109)*.77+.22*self.n(3,81)+.21*self.stain()+.13*self.n(1)+.27*self.n(15)
        oxidation=.47*(1-seam)+.69*np.exp(-15*v)+.73*v**14
        streak=sat(.67*self.n(5,87)+.39*self.n(17,223)+.27*self.n(2)-.76)*sat(2.31*np.exp(-3.13*v)+.46)
        patch=sat((wear+oxidation+streak*.4-1.11)*2.19)
        c=mix(base,'8d664c',patch*.91)
        c*=1-(.11*streak+.004*rows+.17*sat((v-.93)*18))[...,None]
        bead=(np.where(x<.007,1.26,np.where(x<.016,.71,1))*np.where(y<.012,1.31,np.where(y<.028,.76,1)))
        return rgb(c*bead[...,None])
    def beam(self):
        # Strong grain along U. Good for girders, treads, booms and decking.
        base=array(self.painted())
        v,u=self.v,self.u
        p=self.fbm(87)+.33*self.n(9,43)+.21*self.n(1)+.47*self.stain()
        dark=sat((p+1.23*np.exp(-self.edge/27)-1.21)*2.16)
        edge=sat((np.abs(v-.5)-.465)*26)
        c=mix(base,'845944',dark*.76)
        c*=1+(.022*self.n(14,61)-.12*edge+.026*self.n(32))[...,None]
        # A few welded panel seams and riveted ends. Preserve a clear
        # painted middle area so long beams read as fabricated steel.
        im=rgb(c)
        d=ImageDraw.Draw(im)
        for x in [24,1000]:
            line(d,[(x,0),(x,1024)],'736a61',4)
            line(d,[(x+3,0),(x+3,1024)],'e0d9c6',2)
            for y in range(63,992,112):screw(d,x+14*(1 if x<512 else -1),y,6)
        return self.scuff(im,97)
    def clad(self):
        # Rain streaks develop on the fastener rows and pressed rib faces.
        im=self.painted()
        d=ImageDraw.Draw(im)
        for i in [31,512,988]:
            line(d,[(i,0),(i,1024)],'88877b',5)
            line(d,[(i+3,0),(i+3,1024)],'faf7ea',2)
            for y in range(34,991,68):screw(d,i+17 if i<980 else i-17,y,6)
        for y in (17,1003):
            line(d,[(0,y),(1024,y)],'938a76',5)
            line(d,[(0,y-3),(1024,y-3)],'dbcdb7',3)
        return self.grime(im,.59,.63)
    def tread(self):
        u,v=self.u,self.v
        dx=u*22+.74*np.abs(v-.5)
        ridge=sat((np.sin(dx*tau)+.19)*7.4)
        tread=ridge*sat((np.abs(v-.5)-.037)*147)
        # Molded shoulders and wear across the contact patch.
        groove=sat((np.abs(v-.5)-.394)*81)
        shoulder=sat((np.abs(v-.5)-.42)*51)
        height=tread*(1-groove)+ridge*.7*shoulder
        rub=mix('1c1c1a','50514c',height)
        edge=np.maximum(0,np.roll(height,2,axis=1)-height)
        rub+=edge[...,None]*25
        rub+=self.fbm(91)[...,None]*12+self.n(1)[...,None]*4
        return rgb(mix(rub,'705a41',.57*sat(self.fbm(46)*.84+self.n(1)*.52-.57)))
    def truck(self):
        # Heavy hub, spoke bolts, vents, brake dust and a recessed tread edge.
        im=Image.new('RGB',(1024,1024),'#262626')
        d=ImageDraw.Draw(im)
        for r,c in [(508,'373735'),(467,'282929'),(435,'3d3f3d'),(411,'353632'),(306,'292a28'),
                    (294,'191918'),(277,'666862'),(264,'9b9d91'),(257,'6d6f69'),(238,'434540'),(231,'191a19'),
                    (199,'3c3d3b'),(189,'61635c'),(161,'7b7c73'),(123,'505149'),(105,'6c6d63'),
                    (83,'444540'),(68,'787969'),(52,'494a46')]:
            cir(d,512,512,r,c)
        for r in [448,427,417,388,382,343,333,317,299]:ring(d,512,512,r,'4d4d47',3)
        for j in range(40):
            a=tau*j/40
            line(d,[(512+457*cos(a),512+457*sin(a)),(512+506*cos(a+.027),512+506*sin(a+.027))],'171817',9)
            line(d,[(512+446*cos(a+.017),512+446*sin(a+.017)),(512+503*cos(a+.041),512+503*sin(a+.041))],'484944',6)
        for j in range(10):
            a=tau*j/10
            x,y=angle(a)
            cir(d,512+x*198,512+y*198,29,'818379')
            cir(d,512+x*198,512+y*198,25,'1d1d1c')
            x,y=angle(a+.16)
            x=512+x*139;y=512+y*139
            cir(d,x,y,18,'383936')
            cir(d,x,y,14,'96988a')
            cir(d,x,y,10,'53554e')
            p=[(x+10*cos(tau*i/6),y+10*sin(tau*i/6)) for i in range(6)]
            poly(d,p,'a8a79a');line(d,p[:3],'797974',3)
        text(d,(512,149),'C L A S S     M     /     2 4','63645a',32,'n')
        text(d,(512,875),'R A D I A L     H D','5b5e55',31,'a')
        return self.grime(im,.96,.58)
    def radome(self):
        # Fiberglass panels. Their triangular cuts line up at the UV seams.
        base=color('dedfd6')*(1+(.018*self.n(1)+.036*self.fbm(74)+.031*self.n(7,99))[...,None])
        im=rgb(base)
        d=ImageDraw.Draw(im)
        pts=[(11,496),(256,12),(501,496)]
        for idx in range(3):
            p=np.array(pts[idx]);q=np.array(pts[(idx+1)%3])
            line(d,[tuple(p),tuple(q)],'888f8c',5)
            for t in np.linspace(.08,.92,9):
                x,y=p*(1-t)+q*t
                x=x*.97+256*.03;y=y*.97+346*.03
                cir(d,x,y,2,'8b9393')
        return im
    def cable(self):
        u,v=self.u,self.v
        p=40*v+.17*np.sin(u*11*pi+v*5)
        detail=.73+.18*np.sin(p*tau)+.046*np.sin(6.23*p+173*u)+.04*self.n(1)
        return rgb(color('444846')*detail[...,None])
    def steel(self):
        u,v=self.u,self.v
        tread=np.zeros_like(u)
        for sign in (-1,1):
            x=(u+sign*v)*13
            y=(v-sign*u)*13
            q=np.minimum(np.abs(x%1-.5)*8,np.abs(y%1-.5)*3)
            p=sat((.14-q)*22)*sat((.31-np.abs(y%1-.5))*21)
            tread=np.maximum(tread,p)
        return rgb(color('8c8d82')*(.88+.41*tread-.37*np.maximum(0,np.roll(tread,2,axis=1)-tread)+.076*self.n(1))[...,None])
    def grill(self):
        x,y=self.x,self.y
        q=np.maximum(np.sin((x+y)*pi/17),np.cos((y-x)*pi/17))
        freq=sat((q-.73)*11)
        panel=mix('191b1a','484942',freq)
        panel*=1+(.098*self.fbm(73)+.071*self.n(1))[...,None]
        return rgb(panel)
    def service(self):
        im=Image.new('RGB',(512,512),'#bdbaab');d=ImageDraw.Draw(im)
        for i in [8,19]:
            d.rectangle((i,i,512-i,512-i),outline=col('333533'),width=4)
        box(d,(28,28,484,114),'343b3c')
        text(d,(256,72),'AUTHORIZED   CREW','eee9d9',48,'n')
        poly(d,[(249,145),(378,342),(120,342)],'b47e2d')
        poly(d,[(249,158),(365,335),(133,335)],'d8aa4b')
        text(d,(250,274),'!','323737',118,'b')
        text(d,(256,387),'NO ACCESS','333733',54,'b')
        text(d,(256,448),'ZABRANJEN   PRISTUP','333733',41,'n')
        return self.grime(im)
    def fleet(self):
        k=self.key
        white='eee8cf';black='252c2c';gold='ddad53';dark='2e494d';red='a33c30'
        bg={'fire':red,'rescue':'d8de58','pelago':'253842','quarry':'302e28','skiff':'243e49','numeral':'302f29','van':'e9e3ce','fuel':'dedbc8'}[k]
        im=Image.new('RGB',(self.w,self.h),col(bg));d=ImageDraw.Draw(im)
        if k=='fire':
            text(d,(514,103),'VATROGASCI',white,119,'b')
            text(d,(514,203),'AIRPORT   FIRE   &   RESCUE     /     05',white,53,'a')
        elif k=='rescue':
            text(d,(433,132),'FIRE  •  05',black,126,'b')
            for i in [0,1,2]:line(d,[(828+52*i,230),(882+52*i,28)],black,19)
        elif k=='pelago':
            for j in range(3):
                y=27+39*j
                line(d,[(54,y),(143,y+55),(232,y)],white if j<2 else gold,21)
            text(d,(604,91),'PELAGO',white,123,'b')
            text(d,(515,206),'P O R T     •     A D R I A T I C    T E R M I N A L',white,41,'n')
        elif k=='quarry':
            poly(d,[(33,211),(141,34),(193,121),(218,83),(303,211)],gold)
            poly(d,[(139,65),(120,141),(153,122),(181,147)],black)
            text(d,(651,99),'KAMEN',white,123,'b')
            text(d,(664,201),'Q U A R R Y     /     H E A V Y    F L E E T',gold,34,'a')
        elif k=='skiff':
            text(d,(489,121),'ORADA',white,141,'i')
            text(d,(514,211),'P K   •   3 7 9 2',white,43,'a')
            for s in (-1,1):
                line(d,[(512+s*329,104),(512+s*449,104)],gold,9)
                line(d,[(512+s*329,131),(512+s*434,131)],white,6)
        elif k=='numeral':
            d.rectangle((19,19,493,493),outline=col(gold),width=10)
            text(d,(255,223),'03',white,284,'b')
            text(d,(256,417),'A D R I A T I C',gold,44,'n')
        elif k=='van':
            poly(d,[(89,47),(172,47),(111,203),(28,203)],'376c73')
            poly(d,[(207,47),(262,47),(202,203),(146,203)],'c48b37')
            text(d,(612,93),'ARBO',dark,149,'i')
            text(d,(608,210),'L O K A L N A   D O S T A V A',dark,38,'a')
        elif k=='fuel':
            poly(d,[(256,16),(408,169),(256,320),(104,169)],red)
            poly(d,[(256,42),(379,169),(256,293),(133,169)],white)
            poly(d,[(256,56),(367,169),(256,280),(145,169)],red)
            poly(d,[(252,83),(293,149),(302,123),(324,177),(305,214),(263,236),(208,219),(192,176),
                    (221,123),(223,164),(245,151)],white)
            poly(d,[(250,162),(278,194),(260,218),(238,205)],red)
            text(d,(256,376),'JET A–1',black,84,'b')
            text(d,(257,463),'T A N K   /   0 7',black,46,'n')
        for x in [17,self.w-17]:
            for y in [17,self.h-17]:screw(d,x,y,7)
        return self.grime(im,.69,.66)
    def build(self):
        k=self.key
        if k=='tank':return self.vessel()
        if k=='beam':return self.beam()
        if k=='clad':return self.clad()
        if k=='tread':return self.tread()
        if k=='truck':return self.truck()
        if k=='radome':return self.radome()
        if k=='cable':return self.cable()
        if k=='steel':return self.steel()
        if k=='grill':return self.grill()
        if k=='service':return self.service()
        if k=='license':
            im=Image.new('RGB',(512,256),'#e1ddc2')
            d=ImageDraw.Draw(im)
            d.rounded_rectangle((12,10,501,244),radius=14,outline=col('313735'),width=8)
            box(d,(17,14,76,239),'3a5872')
            text(d,(46,162),'AV','e0dece',31,'n')
            text(d,(284,121),'LS  4697  P','252a26',96,'n')
            text(d,(279,207),'S T R A D A   /   1 4','35372f',26,'n')
            return self.grime(im,.58,.41)
        if k=='dirt':return rgb(load('Earth',self.w,self.h))
        if k=='rope':return self.weave('burlap')
        if k=='net':return self.weave('cage')
        if k in ['fire','rescue','van','pelago','numeral','quarry','skiff','fuel']:return self.fleet()
        if k=='hazard':
            # Use a wide safety triangle for the square sign.
            im=Image.new('RGB',(512,512),'#d0a246');d=ImageDraw.Draw(im)
            d.rectangle((16,16,496,496),outline=col('292a28'),width=12)
            poly(d,[(256,56),(423,325),(89,325)],'292a28')
            poly(d,[(256,104),(389,303),(123,303)],'d0a246')
            text(d,(256,229),'!','292a28',138,'b')
            text(d,(256,392),'KEEP CLEAR','292a28',59,'b')
            return self.grime(im)
        return super().build()
def build():
    activate()
    image=Image.new('RGB',(RES,RES),(128,126,122))
    occupied=np.zeros((RES,RES),np.uint8)
    for k,(x,y,w,h) in DOCK.items():
        tile=DockTile(k).build()
        assert tile.size==(w,h),k
        image.paste(tile,(x,y));occupied[y:y+h,x:x+w]+=1
        print(k,flush=True)
    assert np.all(occupied==1)
    tmp=HERE/'Dock.temp.png'
    image.save(tmp,compress_level=3)
    os.replace(tmp,OUT/'Dock.png')
    image.resize((1450,1450),Image.Resampling.LANCZOS).save(HERE/'dock-texture.jpg',quality=94)
if __name__=='__main__':build()
