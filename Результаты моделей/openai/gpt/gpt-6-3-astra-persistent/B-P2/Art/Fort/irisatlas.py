"""Lime mortar, rain-streaked pigments, field equipment and a fictional garrison crest."""
from pathlib import Path
import sys
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART.parent/'Coast'))
from coastatlas import *
import atlas
TOWN={
    'stone':(0,0,1024,1024), 'ashlar':(1024,0,1024,1024),
    'plaster':(2048,0,1024,1024), 'vault':(3072,0,1024,1024),
    'concrete':(0,1024,1024,1024), 'floor':(1024,1024,1024,1024),
    'pave':(2048,1024,1024,1024), 'tile':(3072,1024,1024,1024),
    'metal':(0,2048,1024,1024), 'planks':(1024,2048,1024,1024),
    'oxide':(2048,2048,512,512), 'camo':(2560,2048,512,512),
    'cloth':(2048,2560,512,512), 'grate':(2560,2560,512,512),
    'flag':(3072,2048,1024,512), 'name':(3072,2560,1024,256),
    'motto':(3072,2816,1024,256),
    'map':(0,3072,1024,1024), 'crest':(1024,3072,512,512),
    'sector':(1536,3072,512,512), 'radio':(1024,3584,512,256),
    'arrow':(1536,3584,512,256), 'box':(1024,3840,512,256),
    'serial':(1536,3840,512,256), 'scope':(2048,3072,512,512),
    'door':(2560,3072,512,512), 'gym':(2048,3584,512,256),
    'switch':(2560,3584,512,256), 'rope':(2048,3840,256,256),
    'white':(2304,3840,256,256),'log':(2560,3840,256,256),
    'fan':(2816,3840,256,256),'notice':(3072,3072,512,512),
    'ticket':(3584,3072,512,512),'keys':(3072,3584,512,256),
    'kit':(3584,3584,512,256),'sign':(3072,3840,512,256),
    'ribbon':(3584,3840,512,256),
}
def activate():
    atlas.TILES.clear();atlas.TILES.update(TOWN);atlas.RES=4096
    if 'fabric' in sys.modules:atlas.install()
Ivory='e5dbc6';Cream='e6e2d4';Blue='2a484d';Cobalt='355961';Gold='c8a05f'
Saffron='c2934b';Ochre='b07845';Russet='a34c34';Scarlet='b94834'
Clay='a98061';Charcoal='222a26';Steel='545d5a';Olive='616751';OliveDark='424c3f'
Burgundy='6f332a';Paper='d2cab7';Night='1e2728';Ink='2e3634';White='f4f3e7'

def tiny(d,x,y,w,n,c=Ink,dy=11,seed=1):
    r=np.random.default_rng(seed)
    for k in range(n):
        xx=x
        last=x+w*r.uniform(.67,1.)
        while xx<last-15:
            bw=r.uniform(8,min(67,last-xx))
            box(d,(xx,y+k*dy,xx+bw,y+k*dy+.27*dy),c)
            xx+=bw+r.uniform(3,9)
def code(d,x,y,w,h,seed=1):
    r=np.random.default_rng(seed)
    pos=x
    while pos<x+w-5:
        ww=r.integers(1,5)
        box(d,(pos,y,pos+ww,y+h),Ink)
        pos+=ww+r.integers(1,7)
def pinions(d,cx,cy,r):
    # Three-petalled iris above a coastal watch tower, on a maritime shield.
    def route(pts):return [(cx+r*x/100,cy+r*y/100) for x,y in pts]
    def mark(pts,c):poly(d,route(pts),c)
    path=[(-75,-79),(-36,-73),(0,-87),(36,-73),(75,-79),(72,20),(59,53),(41,69),(0,92),
          (-41,69),(-59,53),(-72,20)]
    for k,c in [(1.07,Charcoal),(1.,Gold),(.937,Blue)]:
        mark([(x*k,y*k) for x,y in path],c)
    mark([(-61,-66),(0,-72),(61,-66),(60,-43),(-60,-43)],Burgundy)
    for x in [-35,0,35]:
        star(d,*route([(x,-55)])[0],r*.094,5,Cream,-pi/2)
    for s in (-1,1):
        mark([(s*x,y) for x,y in [(2,8),(21,-24),(44,-29),(52,-8),(41,4),(30,-5),(17,6),(15,12),(2,12)]],Gold)
        mark([(s*x,y) for x,y in [(6,13),(37,5),(48,16),(40,32),(22,18),(6,21)]],Ivory)
    mark([(0,-41),(11,-19),(6,9),(0,27),(-6,9),(-11,-19)],Ivory)
    mark([(-11,9),(11,9),(11,25),(18,43),(-18,43),(-11,25)],Gold)
    for j in range(2):
        line(d,route([(x,47+11*j+2.7*cos(x*.21)) for x in range(-39+8*j,40-8*j)]),Ivory,max(2,int(r*.022)))
    for s in (-1,1):
        pts=[(s*(86.-.008*(y+16)**2),y) for y in range(-63,96,7)]
        line(d,route(pts),Gold,max(2,int(r*.012)))
        for x,y in pts[::2]:
            if y>76:continue
            mark([(x,y),(x+s*8,y+1),(x+s*15,y-13),(x+s*5,y-7)],Gold)

class Iris(CoastTile):
    def rockface(self):
        # Rough limestone blocks, flaked lime mortar and thin ochre runoff.
        n=self.n;x=self.x;y=self.y
        if self.key=='stone':
            p=self.layer('Stone','c3b292',1.14)+self.layer('Wall','000000',.34)
            luma=p.mean(2)
            p+=np.clip((luma-149)/19,-1,1)[...,None]*10
            damp=sat(.94*self.stain()+n(19,81)*.34+n(1)*.27-.62)
            p=mix(p,'62583d',.29*damp)
            p*=1+(.043*self.fbm(69)+.019*n(1))[...,None]
            return rgb(p)
        if self.key=='plaster':
            wash=self.layer('Render','d1a26d',.75)
            rock=self.layer('Brick','b59d79',.97)
            cement=self.layer('Wall','a59782',.93)
            lost=.69*self.fbm(148)+.31*n(19,61)+.31*self.stain()+.17*n(1)+.14*n(5,6)
            lost+=.49*sat((self.v-.59)*3.1)
            bare=sat((lost-.84)*5.41)
            p=mix(wash,cement,bare)
            p=mix(p,rock,sat((lost-1.11)*4.71))
            run=sat(.51*n(6,123)+.16*n(1,99)+.23*n(2)+.17*lost-.32)
            p*=1+(.056*self.fbm(113)+.018*n(1)-.31*run+.037*bare)[...,None]
            return rgb(p)
        if self.key=='concrete':
            p=self.layer('Slab','c4b397',.94)+self.layer('Wall','000000',.53)
            p*=1+(.057*self.fbm(47)+.023*n(1))[...,None]
            return rgb(p)
        # Discrete courses and quoin blocks over the grain of cut stone.
        brick=self.key=='vault'
        court=self.key in ('floor','pave')
        rows=16 if brick else 8
        step=self.h/rows
        base='b88b70' if brick else 'b2a68e' if court else 'c9b99b'
        if self.key=='pave':base='cbc0a9'
        p=self.layer('Floor' if court else 'Slab',base,.91)+self.layer('Wall','000000',.57)
        ux=x+self.fbm(21)*1.48+n(1)*.47
        uy=y+self.fbm(17)*1.34+n(1)*.39
        i=np.floor(uy/step).astype(int)
        idx=i%rows
        dy=uy%step
        dx=x*0+1.e5
        tint=x*0.
        for j in range(rows):
            select=idx==j
            n0=6 if brick else 4 if court else 3+j%3
            length=1024/n0
            stagger=length*(j%2)*.5
            breaks=np.arange(n0)*length+stagger+self.r.uniform(-.18,.18,n0)*length*(.23 if court else .93)
            samples=ux[select][:,None]-breaks
            right=samples%1024
            left=(-samples)%1024
            dx[select]=np.minimum(left.min(1),right.min(1))
            tint[select]=self.r.normal(0,.076,n0)[right.argmin(1)]
        dy=np.minimum(dy,step-dy)
        d=np.minimum(dx,dy)
        fault=n(1)*.51+self.fbm(6)*1.51+n(4,11)*.67
        seam=sat((2.41+fault-d)*1.21)
        wear=sat(.71+(6.91+fault-d)*.27)
        shade=.14*np.roll(wear,4,0)+.064*np.roll(wear,4,1)-.247*wear
        base=p*(1+(tint+.052*self.fbm(98)+.029*n(1)+shade)[...,None])
        mortar=self.layer('Stains','8b7b68' if brick else '766e5a',.67)
        p=mix(base,mortar,seam*.93)
        runs=sat(.71*n(9,113)+.27*n(1,71)+.24*n(1)+.36*self.stain()-.41)
        if court:runs=sat(.47*n(77)+.31*self.stain())
        p*=1+(.021*n(1)-.19*runs)[...,None]
        return rgb(p)
    def map(self):
        x=self.x;v=self.v;y=self.y;u=self.u
        # A fictional hydrographic survey, annotated on a second grid.
        angle=np.arctan2(v-.53,u-.46)
        radius=np.hypot((u-.46)*2.71,(v-.53)*2.43)
        shore=radius+.17*np.sin(angle*5.2)+.11*np.sin(angle*7)+.39*self.fbm(112)
        land=2.3-2.54*shore+self.fbm(53)*.39
        sea=mix('52737b','9bb8ae',sat(1.+.84*land))
        ground=mix('d1c995','8a946a',sat(.48*land))
        p=mix(sea,ground,sat(land*67))
        coast=sat((.084-abs(land))*19)
        p=mix(p,'e7dab3',coast*.86)
        contour=((land*5.7)%1.<.18)
        p=mix(p,'6c624e',contour*sat(land*2.7)*.47)
        p=mix(p,Blue,sat((land*4.9)%1-.8)*sat(.44-land)*.74)
        p=mix(p,'e6ddc9',(((x%64)<2)|((y%64)<2))*.67)
        im=rgb(p);d=ImageDraw.Draw(im)
        for k in range(9):
            xp=self.r.uniform(148,847);yp=self.r.uniform(162,813)
            ring(d,xp,yp,15,Russet,4)
            line(d,[(xp-17,yp-17),(xp+17,yp+17)],Russet,4)
            text(d,(xp+18,yp-17),'F%d'%k,Charcoal,22,'m','lm')
        pts=[(209,391),(296,469),(403,450),(496,579),(571,638),(654,604),(796,686)]
        line(d,pts,Ink,6);line(d,pts,Gold,3)
        for x,y in pts:
            cir(d,x,y,10,Ink);cir(d,x,y,6,Paper)
        for i,k in enumerate('ABCDEFGHIJKLMN'):
            x=96+64*i
            text(d,(x,39),k,Ink,25,'m')
            text(d,(39,96+64*i),str(i+1),Ink,21,'m')
        d.rectangle((15,15,1009,1009),outline=col(Blue),width=8)
        box(d,(719,841,984,985),Paper)
        text(d,(746,879),'IRIS',Blue,59,'d','lm')
        text(d,(746,919),'SECTOR  04',Ink,24,'m','lm')
        for k in range(6):box(d,(744+32*k,946,776+32*k,959),Ink if k%2 else Gold)
        ring(d,915,131,54,Blue)
        star(d,915,131,57,4,Blue,0,.24)
        star(d,915,131,32,4,Gold,pi/4,.34)
        for i in [256,512,768]:
            line(d,[(i,25),(i,998)],Paper,3)
            line(d,[(25,i),(998,i)],Paper,3)
        return self.grime(im,.59,.22)
    def cloth(self):
        u,v=self.u,self.v;n=self.n
        if self.key=='flag':
            im=Image.new('RGB',(1024,512),'#274852')
            d=ImageDraw.Draw(im)
            for x0,y0,x1,y1 in [(0,44,1024,60),(0,453,1024,469)]:box(d,(x0,y0,x1,y1),Ivory)
            box(d,(0,0,42,512),'c2b9a2');box(d,(42,0,133,512),Russet)
            pinions(d,341,264,188)
            line(d,[(568,188),(950,188)],Gold,5)
            line(d,[(568,329),(950,329)],Gold,5)
            italic(d,(755,255),'IRIS',Ivory,103,'Georgia Bold')
            p=array(im)
        elif self.key=='cloth':
            p=self.layer('Render','a49475',.43)
        elif self.key=='rope':
            p=mix('695944','b5a685',.5+.32*np.cos(self.x*1.14+self.y*.67))
        else:
            p=mix('76785d','b9aa81',sat((self.fbm(99)+.13*n(2))*18))
            p=mix(p,'4b5845',sat((self.fbm(44)-.33)*31))
            p=mix(p,'7d7154',sat((self.fbm(65)-.73)*17))
        weave=.026*np.cos(self.x*2.7)+.023*np.cos(self.y*2.16)+.031*n(1)
        p*=1+(weave+.084*self.fbm(87)+.049*n(4,74))[...,None]
        return rgb(p)
    def decal(self):
        k=self.key;w=self.w;h=self.h
        base=dict(name='a8a082',motto=Paper,crest='c8b699',sector=Blue,radio=Charcoal,arrow=Blue,
                  box=OliveDark,serial='9c936f',scope='122826',door='68766a',gym=Olive,switch=Steel,
                  log=Paper,fan=Charcoal,notice='6b5240',ticket=Paper,keys=Night,kit='68664d',sign=Gold,ribbon=Russet)
        im=Image.new('RGB',(w,h),col(base[k]))
        d=ImageDraw.Draw(im)
        if k in ('name','motto'):
            for margin,width in [(17,7),(27,3)]:
                d.rectangle((margin,margin,1024-margin,256-margin),outline=col(Blue),width=width)
            for x in [57,967]:
                for y in [55,200]:screw(d,x,y,10)
            if k=='name':
                for offset,tint in [(3,'d9d3bb'),(0,Ink)]:
                    italic(d,(512+offset,105+offset),'F O R T E   I R I S',tint,84,'Georgia Bold')
                line(d,[(272,166),(752,166)],Blue,4)
                italic(d,(512,197),'M D C C L X X X V I I I',Blue,32,'Georgia Bold')
            else:
                italic(d,(512,93),'PORTA  DI  LEVANTE',Blue,63,'Georgia Bold')
                line(d,[(151,142),(873,142)],Blue,3)
                italic(d,(512,185),'BATTERIA     •     II',Blue,41)
        elif k=='crest':
            pinions(d,256,247,217)
        elif k=='sector':
            pinions(d,256,165,144)
            line(d,[(61,335),(451,335)],Ivory,4)
            text(d,(256,392),'IRIS  04',Ivory,88,'d')
            text(d,(256,456),'OPERATIONS',Paper,28,'m')
        elif k in ('radio','switch'):
            display=k=='radio'
            d.rounded_rectangle((38,34,321,152),radius=8,fill=col(Night if display else OliveDark),outline=col('8f9781'),width=4)
            text(d,(51,66),'RX   CH 04' if display else 'PWR  OUT',Ivory,27,'m','lm')
            text(d,(54,114),'144.350' if display else '230 V',Gold if display else Ivory,52,'m','lm')
            for j in range(5):
                x=55+j*55
                cir(d,x,195,17,Steel)
                line(d,[(x,195),(x+9,182)],Ivory,3)
                text(d,(x,223),str(j),Ivory,16,'m')
            for j in range(7):
                box(d,(363,33+12*j,457,41+12*j),Night)
            for j in range(2):
                for i in range(3):
                    x=361+47*i;y=149+42*j
                    box(d,(x-16,y-14,x+16,y+14),Steel)
                    text(d,(x,y),str(i+3*j+1),Paper,18,'m')
        elif k in ('sign','arrow','ribbon'):
            if k=='sign':
                d.rectangle((19,19,493,237),outline=col(Ink),width=7)
                poly(d,[(108,53),(41,167),(175,167)],Ink)
                text(d,(109,122),'!',Gold,79,'b')
                text(d,(327,102),'DANGER',Ink,76)
                text(d,(327,163),'HIGH VOLTAGE',Ink,27,'n')
                line(d,[(55,198),(449,198)],Ink,4)
            elif k=='arrow':
                line(d,[(37,40),(475,40)],Cream,6)
                text(d,(52,124),'04',Cream,127,'d','lm')
                poly(d,[(226,96),(354,96),(354,66),(455,129),(354,193),(354,161),(226,161)],Cream)
                line(d,[(37,216),(475,216)],Cream,6)
            else:
                for j in range(-1,5):
                    x=j*139
                    poly(d,[(x,0),(x+69,0),(x-34,256),(x-103,256)],Ivory)
        elif k in ('box','gym','kit','serial'):
            ink=Ink if k=='serial' else Ivory
            item={'serial':'93  2176','box':'IR / 074','gym':'FIELD  04','kit':'STOW  3'}[k]
            d.rectangle((21,21,491,235),outline=col(ink),width=3)
            text(d,(51,88),item,ink,79,'d','lm')
            line(d,[(48,141),(464,141)],ink,4)
            tiny(d,50,161,274,4,ink,12,39)
            if k=='serial':code(d,318,165,137,45)
            else:text(d,(393,187),'24',ink,55)
        elif k=='scope':
            cx=254;cy=254
            for i in range(5):ring(d,cx,cy,45+40*i,'45786d',3)
            for i in range(36):
                a=tau*i/36
                t=radial(cx,cy,a)
                line(d,[t(162 if i%3==0 else 191),t(216)],'8fa374',3)
            for a in range(4):line(d,[(cx,cy),radial(cx,cy,pi*a/2)(216)],'739679',2)
            line(d,[(cx,cy),radial(cx,cy,-.76)(203)],'c7d69e',5)
            for i in range(12):
                x,y=radial(cx,cy,self.r.uniform(0,tau))(self.r.uniform(13,197))
                ring(d,x,y,6,'d1d9a1',3)
            text(d,(35,40),'IR-04',Ivory,23,'m','lm')
            text(d,(456,466),'STBY',Ivory,19,'m','rm')
        elif k=='door':
            d.rectangle((25,25,487,487),outline=col(Blue),width=9)
            text(d,(256,115),'RADIO',Ivory,89)
            text(d,(256,273),'04',Ivory,194)
            line(d,[(84,390),(426,390)],Paper,5)
            text(d,(256,431),'ACCESS',Ivory,41,'m')
        elif k=='fan':
            for j in range(10):
                a=tau*j/10
                polyband(d,128,128,21,107,a,a+.47,Steel)
            for r in range(26,118,16):ring(d,128,128,r,'737b6d',3)
            cir(d,128,128,28,'828173')
            for i in range(6):line(d,[(128,128),radial(128,128,tau*i/6)(113)],Ink,5)
        elif k in ('log','ticket','notice'):
            if k=='notice':
                for i,j in [(0,0),(1,0),(0,1),(1,1)]:
                    x=48+231*i;y=43+212*j
                    box(d,(x,y,x+182,y+178),Cream if i else 'cabda0')
                    box(d,(x+7,y+11,x+169,y+44),Blue if i else Russet)
                    text(d,(x+12,y+27),['NOTICE','IRIS','DUTY','SUPPLY'][i+j*2],Ivory,19,'m','lm')
                    tiny(d,x+14,y+63,148,8,Ink,12,17+i+j*5)
                    cir(d,x+76,y+6,7,Burgundy)
            else:
                box(d,(18,18,w-19,61),Blue)
                text(d,(29,39),'LOG 04' if k=='log' else 'DUTY ROSTER',Ivory,27,'m','lm')
                for i in range(5 if k=='log' else 12):
                    y=78+round(h*.068)*i
                    line(d,[(22,y),(w-26,y)],Ink,1)
                    tiny(d,33,y+6,w-120,1,Blue,11,i)
                    if i%3:line(d,[(w-76,y+7),(w-69,y+11),(w-52,y+3)],Russet,3)
                ring(d,w-71,h-63,38,Russet,4)
                text(d,(w-71,h-65),'04',Russet,29)
        elif k=='keys':
            for j in range(6):
                for i in range(15):
                    x=21+32*i;y=24+35*j
                    box(d,(x,y,x+27,y+30),Steel)
                    text(d,(x+14,y+16),str(i) if j==0 else chr(65+(j*15+i)%26),Ivory,12,'m')
        return self.grime(im,.59 if k in ('radio','keys','scope') else 1.06,.27 if k in ('scope','map') else .68)
    def build(self):
        k=self.key
        if k in ('stone','ashlar','plaster','vault','concrete','floor','pave'):return self.rockface()
        if k=='tile':return self.tile()
        if k=='metal':return self.painted()
        if k=='oxide':return self.oxide()
        if k=='planks':
            src=load('Planks',1024,1024).transpose(1,0,2)
            return rgb(src*.81+color('946443')*.19)
        if k=='map':return self.map()
        if k in ('flag','cloth','camo','rope'):return self.cloth()
        if k=='grate':
            u=self.x;v=self.y
            cut=(np.abs(np.cos((v-u)*.27))>.86)|(np.abs(np.cos((u+v)*.27))>.85)
            return rgb(mix('202825','58615e',cut))
        if k=='white':return Image.new('RGB',(self.w,self.h),'#ffffff')
        return self.decal()
def generate():
    activate()
    page=Image.new('RGB',(4096,4096),'#817563')
    cover=np.zeros((4096,4096),dtype=bool)
    for k,(x,y,w,h) in TOWN.items():
        tile=Iris(k).build()
        assert tile.size==(w,h)
        assert not cover[y:y+h,x:x+w].any()
        cover[y:y+h,x:x+w]=True
        page.paste(tile,(x,y));print(k,flush=True)
    assert cover.all()
    src=ART/'fort.tmp.png'
    page.save(src,compress_level=4)
    os.replace(src,OUT/'Fort.png')
    page.resize((1500,1500),Image.Resampling.LANCZOS).save(ART/'materials.jpg',quality=95)
if __name__=='__main__':generate()
