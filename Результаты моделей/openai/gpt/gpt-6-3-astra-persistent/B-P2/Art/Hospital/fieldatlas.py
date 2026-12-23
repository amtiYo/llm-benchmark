"""One shared material sheet for the Breakwater mobile field hospital.
All cloth, markings, maps, paperwork and screens are drawn here. Grain sources
come from the project's CC0 surface library.
"""
from pathlib import Path
import sys
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART.parent/'Props'))
from atlas import *
import atlas

LAYOUT={
    'fly':(0,0,1024,1024),'stamp':(1024,0,1024,1024),
    'duck':(2048,0,1024,1024),'liner':(3072,0,1024,1024),
    'floor':(0,1024,1024,1024),'cloth':(1024,1024,1024,1024),
    'map':(2048,1024,1024,1024),'metal':(3072,1024,1024,1024),
    'banner':(0,2048,1024,256),'triage':(0,2304,1024,256),
    'seam':(0,2560,1024,128),'tape':(0,2688,1024,128),'trim':(0,2816,1024,128),'zip':(0,2944,1024,128),
    'mark':(1024,2048,512,512),'screen':(1536,2048,512,512),
    'board':(1024,2560,1024,512),
    'pharmacy':(2048,2048,512,256),'station':(2560,2048,512,256),
    'monitor':(2048,2304,512,256),'radio':(2560,2304,512,256),
    'crate':(2048,2560,512,512),'carton':(2560,2560,512,512),
    'litter':(3072,2048,512,1024),'curtain':(3584,2048,512,1024),
    'notice':(0,3072,512,512),'log':(512,3072,512,512),
    'route':(0,3584,512,512),'pack':(512,3584,512,512),
    'planks':(1024,3072,1024,512),'shade':(1024,3584,1024,512),
    'cool':(2048,3072,512,256),'dial':(2560,3072,512,256),
    'entry':(2048,3328,512,256),'dispatch':(2560,3328,512,256),
    'seal':(2048,3584,512,512),'tag':(2560,3584,512,512),
    'grille':(3072,3072,512,320),'vinyl':(3072,3392,512,192),'supply':(3584,3072,512,512),
    'control':(3072,3584,512,256),'relay':(3072,3840,512,256),
    'trauma':(3584,3584,512,512),
}

def activate():
    atlas.TILES.clear();atlas.TILES.update(LAYOUT)
    atlas.RES=4096
    if 'fabric' in sys.modules:atlas.install()

Ivory='e1e3d5'
Parchment='d3c9b0'
Ink='292e2d'
Pale='bdc6b8'
Blue='2c6076'
Dark='253e47'
Amber='d19e4f'
Sage='5a6956'
Yellow='cfc073'
Slate='596768'
Teal='47686a'
Scarlet='ab5940'
Chalk='e9e9dc'

def star(d,x,y,r,tint=Blue):
    p=[(x+r*(1 if i%2==0 else .44)*sin(i*pi/5),y-r*(1 if i%2==0 else .44)*cos(i*pi/5)) for i in range(10)]
    poly(d,p,tint)
def crest(d,x,y,r,base=Chalk):
    # Fictional field-unit five-point star and paired chevrons.
    b=lambda p:[(x+a*r,y+c*r) for a,c in p]
    poly(d,b([(-.84,-.74),(0,-1),(.84,-.74),(.74,.11),(0,.48),(-.74,.11)]),base)
    star(d,x,y-r*.31,r*.66)
    for off in (.29,.63):
        poly(d,b([(-.74,off),(0,off+.35),(.74,off),(.72,off+.21),(0,off+.58),(-.72,off+.21)]),base)

def script(d,p,s,tint,h,anc='lm'):
    f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Chalkboard.ttc',int(h))
    d.text(p,s,font=f,anchor=anc,fill=col(tint))
def barcode(d,x,y,w,h,seed=1):
    r=np.random.default_rng(seed)
    xx=x
    while xx<x+w-4:
        bw=int(r.integers(1,5))
        box(d,(xx,y,xx+bw,y+h),Ink)
        xx+=bw+r.integers(2,7)
def micro(d,x,y,w,cols,seed=1,dy=11,tint=Ink):
    r=np.random.default_rng(seed)
    for j in range(cols):
        xx=x
        last=x+w*r.uniform(.57,1.0)
        while xx<last-15:
            bw=r.uniform(8,min(61,last-xx))
            box(d,(xx,y+j*dy,xx+bw,y+j*dy+max(1,dy*.28)),tint)
            xx+=bw+r.uniform(4,11)

class FieldTile(Tile):
    def coat(self,name,weight=1):
        field=load(name,self.w,self.h)
        return weight*(field-field.mean((0,1)))
    def stitch(self,im,edge,step=12,weight=(.26,.15)):
        p=array(im)
        u,v=self.x,self.y
        t=np.minimum(np.minimum(u,self.w-u),np.minimum(v,self.h-v))
        shadow=np.exp(-((t-edge)/2.4)**2)*weight[0]+np.exp(-((t-edge-3)/1.8)**2)*weight[1]
        pattern=np.logical_xor((t==u)|(t==(self.w-u)),False)
        axis=np.where(pattern,v,u)
        thread=(axis%step>step*.27)*np.exp(-((t-edge+.7)/.74)**2)
        return rgb(p*(1-shadow+thread*.31)[...,None])
    def textile(self):
        k=self.key
        n=self.n;u=self.u;v=self.v;x=self.x;y=self.y
        palette={'fly':'777862','stamp':'777862','duck':'656957','liner':'bab29a',
                 'cloth':'e0dfd5','litter':'526454','curtain':'d4d7c8','shade':'9d9c82'}
        # Long angular tension marks taper towards the ties and eyelets.
        weave=.021*np.sin(y*2.7+np.sin(x*1.57))+.018*np.sin(x*2.47+.43*np.sin(y*2.71))
        ripple=.014*np.sin(y*.28+x*.019+n(97)*.26)
        field=self.fbm(146)*.087+.021*n(1,31)+.044*n(1)+weave+ripple
        field+=.017*(x%21<1)+.017*(y%21<1)-.014*(x%21==1)-.015*(y%21==1)
        if k not in ('cloth','litter'):
            for j in range(42):
                a=self.r.uniform(0,tau)
                length=self.r.uniform(.046,.27);width=self.r.uniform(.0021,.008)
                side=j%4
                x0=0 if side==0 else (1 if side==1 else self.r.random())
                y0=0 if side==2 else (1 if side==3 else self.r.random())
                t=(u-x0)*cos(a)+(v-y0)*sin(a)
                z=(u-x0)*sin(a)-(v-y0)*cos(a)
                field+=.13*np.exp(-(t/length)**2)*(np.exp(-(z/width)**2)-np.exp(-((z-width*1.31)/width)**2))
        if k=='duck':
            field-=.19*v**4+.074*sat(self.stain())
            field+=.052*n(6,127)
        if k=='liner':
            field-=.12*v**5+.05*sat(self.stain())
        p=color(palette[k])*(1+field[...,None])
        if k=='stamp':
            badge=Image.new('RGB',(1024,1024),'#000000')
            crest(ImageDraw.Draw(badge),512,469,385)
            ink=array(badge)
            wear=sat(.87-self.fbm(122)*.13-n(1)*.056-self.chip(.4)*.77)
            p=mix(p,ink*(1+field[...,None]),wear*(ink[:,:,0]>0))
        elif k in ('fly','duck','shade'):
            p+=color([-2,-2,-1])
        if k in ('fly','stamp','shade'):
            seam=np.abs(np.sin(u*pi*(2 if k=='shade' else 3)))
            p*=1-(.18*np.exp(-(seam/.034)**2)-.12*np.exp(-((seam-.054)/.021)**2))[...,None]
            rain=sat(n(8,157)*.64+n(3,57)*.31+.23*n(1)-1.04)
            p*=1-(.121*rain)[...,None]
        elif k=='duck':
            mud=sat((v-.82)*6+self.fbm(31)*.39+.34*n(1))
            p=mix(p,'625849',mud*.48)
        elif k=='liner':
            p=mix(p,color('63706a')*(1+field[...,None]),(((v>.76)&(v<.79))*.71+(v>.8)*.89))
        elif k=='curtain':
            p=mix(p,color('567a77')*(1+field[...,None]),((v>.69)*.72+(v>.83)*.22))
            p=mix(p,'475861',((v>.65)&(v<.681)).astype(float))
        im=rgb(p)
        if k=='litter':
            d=ImageDraw.Draw(im)
            for x0 in [21,491]:
                line(d,[(x0,17),(x0,1007)],'383f37',23)
                line(d,[(x0,17),(x0,1007)],'7d7e63',11)
                for y0 in range(24,991,19):
                    line(d,[(x0,y0),(x0,y0+11)],'baaa89',2)
            text(d,(62,876),'LITTER  /  05',Pale,32,'d','lm')
            barcode(d,62,915,191,41)
            micro(d,63,966,227,3,14,9,Pale)
            crest(d,393,901,51,base=Pale)
            im=self.grime(im,.48,.12)
        if k!='cloth':
            im=self.stitch(im,14);im=self.stitch(im,24,16)
        return im
    def band(self):
        n=self.n;k=self.key
        x=self.x;y=self.y;u=self.u;v=self.v
        weave=.04*np.sin(x*1.57+.27*np.cos(y*.68))+.026*np.cos(y*.87+np.sin(x*.45))
        weave+=.031*np.cos(x*.31+1.6*np.cos(y*.17))
        broad=.067*self.fbm(84)+.051*n(1)-.176*(2*v-1)**6
        tint=dict(seam='5b5e4d',tape='b3ae97',trim='6d715f',zip='393b35')[k]
        p=color(tint)*(1+(weave+broad)[...,None])
        if k=='zip':
            tooth=np.exp(-((v-.5)/.19)**8)*(x%11<8)
            p=mix(p,'8d8875',tooth*.74)
        im=rgb(p)
        for t in (12,21):im=self.stitch(im,t,16)
        d=ImageDraw.Draw(im)
        if k=='seam':
            for j in range(4):
                xx=128+256*j
                cir(d,xx+2,65,21,'42433b')
                cir(d,xx,63,19,'777366')
                ring(d,xx,63,18,'a6966d',3)
                cir(d,xx,64,11,'21211f')
        return im
    def underfoot(self):
        u,v=self.u,self.v;n=self.n
        base=self.coat('Cement',.61)+color('676961')
        grime=sat(.54*self.fbm(77)+.12*n(1)+.21*self.stain()+.41)
        base=mix(base,'73624d',grime*.72)
        a=np.abs(np.sin((self.x+self.y)*pi/12))
        b=np.abs(np.sin((self.x-self.y)*pi/12))
        base*=1+(.081*a*b-.074*(1-b)-.05*(1-a)+.049*n(1))[...,None]
        joint=np.abs(np.sin(u*pi*4))**.61
        joint=np.minimum(joint,np.abs(np.sin(v*pi*4))**.61)
        base*=1-(.31*np.exp(-(joint/.07)**2)-.1*np.exp(-((joint-.11)/.064)**2))[...,None]
        # Faint heel, forefoot and lateral lug transfers around the walkways.
        im=self.scuff(rgb(base),1926,'8b8470','434237')
        tracks=Image.new('L',im.size)
        sole=Image.new('L',(66,31))
        dd=ImageDraw.Draw(sole)
        dd.rounded_rectangle((2,6,20,25),4,202)
        dd.polygon([(22,6),(34,5),(47,2),(58,5),(64,13),(61,22),(49,28),(29,24),(24,17)],212)
        for i in range(2,63,7):
            dd.line([(i,0),(i+5,16),(i,31)],0,3)
        dd.line([(1,14),(61,14)],0,2)
        for j,(x,y) in enumerate([(83,915),(191,957),(310,899),(648,922),(747,956),(877,903),
                                  (59,156),(408,125),(529,76),(652,132),(780,90),(909,139)]):
            t=sole.rotate((180 if j>=6 else 0)+self.r.uniform(-18,18),resample=Image.Resampling.BICUBIC)
            tracks.paste(t,(x,y))
        mud=np.asarray(tracks.filter(ImageFilter.GaussianBlur(radius=.69)),np.float32)/255
        worn=sat(.51+self.fbm(41)*.38+.39*n(1))
        im=rgb(mix(array(im),'ad8f65',mud*worn*.37))
        return im
    def vinyl(self):
        # Semi-matte polymer and powder-coated metal. These pieces are
        # maintained, in deliberate contrast to distressed exterior paint.
        n=self.n
        a=self.fbm(83)*.019+.013*n(1)+.011*n(4,51)
        a-=.13*sat(self.fbm(36)*.38+n(1)*.15-.43)
        a-=.064*np.exp(-self.edge/9)
        p=color('f1f0e9')*(1+a[...,None])
        return self.scuff(rgb(p),19,'f7f5ea','b1aa8d')
    def mesh(self):
        n=self.n;x=self.x;y=self.y;v=self.v
        p=color('5c6e6b')*(1+(.14*self.fbm(117)-.24*v+.06*n(1)+.05*n(6,78))[...,None])
        web=.26*(x%7<=1)+.27*(y%7<=1)-.084*(y%7==2)-.071*(x%7==2)
        p*=1-web[...,None]
        stripe=sat(1.11-np.abs(self.u+.13*v-.41)*2.91)
        return rgb(mix(p,'a4b9ae',stripe*.22))
    def chart(self):
        # A fictional survey sheet: custom coast profile, isohypses, scattered
        # settlements, handwritten dispatch edits and thumbtacks.
        n=self.n;x=self.x;y=self.y;u=self.u;v=self.v
        d0=.68-v+.41*(u-.36)+.047*n(202)+.039*np.sin(19*u)+.033*np.sin(23*v)
        field=self.fbm(220)
        z=d0+.24*field-.09*np.sin(10*v)+.069*n(410)+.064*n(221)
        z=nd.gaussian_filter(z,3.8)
        sy,sx=np.gradient(nd.gaussian_filter(z,7.))
        illum=np.clip(.92+71*(sy-sx),.61,1.05)
        p=mix('e5d6b9','c3c39f',sat(.9*z))
        p=mix(p,'899575',sat((n(137)+.32*n(33)-.47)*3.2)*.48)
        p*=illum[...,None]
        trace=np.mod(z,.071)
        p*=1-(.24*np.exp(-((trace-.038)/.0049)**2))[...,None]
        p=mix(p,'89b3be',sat(-z*122))
        p=mix(p,'a0bcc0',sat(-z*19)*sat((z+.39)*11))
        p=mix(p,'4b6e74',np.exp(-(z/.0067)**2)*.84)
        im=rgb(p);d=ImageDraw.Draw(im)
        for t in range(49,1024,84):
            for p in ([(t,20),(t,1004)],[(20,t),(1004,t)]):line(d,p,'778575',1)
        for a,b,tag in [(179,388,'VELA'),(525,537,'S. PETAR'),(632,190,'ZATON'),(741,731,'LUKA')]:
            for j in range(84):
                cx,cy=self.r.normal(a,33),self.r.normal(b,19)
                if z[int(cy),int(cx)]>.02:
                    w,h=self.r.uniform(2,7,2)
                    box(d,(cx,cy,cx+w,cy+h),'6e6556')
            text(d,(a-27,b-42),tag,'383a30',18,'n')
        roads=[[(0,328),(105,411),(169,392),(265,410),(304,441),(311,474),(442,556),(530,541),(608,608),(699,621),(742,711),(805,743),(868,817),(1077,830)],
               [(60,-1),(147,67),(232,111),(240,168),(180,274),(161,396)],
               [(514,-1),(546,114),(609,160),(615,199),(645,259),(571,358),(590,430),(528,487),(541,549)],
               [(1015,168),(913,191),(763,141),(627,182)],
               [(811,751),(820,539),(879,457),(875,280),(911,196)]]
        for road in roads:
            line(d,road,'6a5a45',5);line(d,road,'f0d7a2',3)
        line(d,[(913,99),(795,321)],Ink,13)
        line(d,[(913,99),(795,321)],'a3a097',6)
        text(d,(831,342),'STRIP 3',Ink,21,'d')
        text(d,(212,723),'KANAL  VELI',Blue,22,'i')
        text(d,(644,835),'RT. LUCIJA',Dark,17,'n')
        rect(d,(34,41,376,118),2,'d7d1b4')
        box(d,(41,48,114,111),Dark)
        crest(d,78,79,22)
        text(d,(134,67),'SEKTOR  05   /   K-4',Ink,27,'n','lm')
        text(d,(134,94),'LUCIJA     1   /   25 000',Ink,16,'m','lm')
        for q in range(6):box(d,(69+q*43,939,112+q*43,945),Dark if q%2 else Ivory)
        text(d,(66,917),'0                   1                   2 km',Ink,17,'a','lm')
        for q in range(11):
            text(d,(133+q*84,1000),str(q+21),Ink,13,'m')
            text(d,(23,133+q*84),str(87-q),Ink,13,'m')
        for a,b in [(171,408),(547,546),(887,200),(754,682)]:
            p=[(a+cos(t)*(50+7*sin(2*t)),b+sin(t)*53) for t in np.linspace(-1.3,6.1,36)]
            line(d,p,Scarlet,5)
            cir(d,a+5,b+7,10,'5b4b38');cir(d,a,b,10,'963624');cir(d,a-3,b-3,3,'d8a170')
        script(d,(212,306),'A-3',Dark,42)
        line(d,[(198,340),(281,342)],Dark,4)
        script(d,(453,627),'05',Scarlet,49)
        line(d,[(537,600),(499,612),(476,622)],Scarlet,4)
        for q in range(4):
            line(d,[(453+q*25,243),(470+q*25,256),(456+q*25,268)],Blue,4)
        notes=[(397,772,153,81,-11),(281,176,120,112,4)]
        for idx,(a,b,w,h,yaw) in enumerate(notes):
            tile=Image.new('RGBA',(w,h),(215,194,128,255));td=ImageDraw.Draw(tile)
            script(td,(9,15),'LZ / '+str(idx+1),Dark,21)
            micro(td,9,38,w-18,3+idx*3,idx,11,Blue)
            tile=tile.rotate(yaw,resample=Image.Resampling.BICUBIC,expand=True)
            im.paste(tile,(a,b),tile);cir(d,a+w*.5,b+14,6,'425e75')
        for q in range(20):line(d,[(940+q*.5,935-q*2),(943+q*.5,949-q*2)],Dark,2)
        text(d,(955,872),'N',Ink,19,'a')
        arr=array(im)
        fold=np.minimum(abs(np.sin(u*4*pi)),abs(np.sin(v*4*pi)))
        arr*=1+(-.116*np.exp(-(fold/.022)**2)+.066*np.exp(-((fold-.042)/.016)**2)+.04*n(1))[...,None]
        return self.grime(rgb(arr),.29,.04)
    def paper(self):
        w,h,k=self.w,self.h,self.key
        board=k=='board'
        im=Image.new('RGB',(w,h),col('bcc5b8' if board else 'ddd6bc'))
        d=ImageDraw.Draw(im)
        if board:
            text(d,(56,62),'DISPATCH     /    05',Dark,53,'d','lm')
            script(d,(622,48),'SHIFT  A      06-14',Blue,39)
            for x in [36,139,407,549,688,874,988]:line(d,[(x,102),(x,482)],Slate,2)
            for y in range(102,483,54):line(d,[(36,y),(988,y)],Slate,2)
            for x,label in zip([54,154,420,561,701,887],['UNIT','DESTINATION','TIME','LOAD','STATUS','ACK']):
                text(d,(x,131),label,Dark,23,'n','lm')
            rows=[('04','Vela','06.40','12','Luka','OK'),('31','Strip 3','07.15','04','B / 3','OK'),('23','S. Petar','08.00','07','HOLD','-'),('42','Zaton','08.15','10','A / 3','...'),('09','Luka','09.45','03','HOLD','-')]
            for j,tags in enumerate(rows):
                for i,(x,tag) in enumerate(zip([54,154,420,561,701,887],tags)):
                    y=182+54*j+self.r.uniform(-3,4)
                    script(d,(x+self.r.uniform(0,20),y),tag,Scarlet if tag=='HOLD' else Blue if i in (0,3) else Ink,32)
                if j==2:
                    line(d,[(720,312),(801,307),(838,310)],Scarlet,3)
            for j in range(3):
                x=67+81*j;y=450
                cir(d,x+4,y+4,18,Slate);cir(d,x,y,17,[Blue,Scarlet,Amber][j]);cir(d,x-4,y-5,4,Ivory)
            for j in range(2):
                line(d,[(61,183+j*53),(318,184+j*53),(617,177+j*53)],Ink,3)
        else:
            report=k=='log'
            box(d,(29,27,483,93),Dark)
            crest(d,69,57,23)
            text(d,(115,52),'TRANSFER    /    05' if report else 'UNIT  05     /    NOTICE',Chalk,33,'d','lm')
            text(d,(115,77),'OVERLAND     •     FIELD   SERVICE',Pale,13,'n','lm')
            for j in range(2 if report else 4):
                y=121+(67 if report else 85)*j
                text(d,(32,y),(['01   TIME','02   REGISTRY'] if report else ['01   ARRIVALS','02   SUPPLY','03   DISPATCH','04   TRANSPORT'])[j],Ink,19,'n','lm')
                line(d,[(32,y+13),(478,y+13)],Slate,2)
                if report:
                    script(d,(220,y-1),['08.20','K.030-2'][j],Blue,28)
                    micro(d,32,y+23,430,2,j,9,Slate)
                else:
                    micro(d,32,y+24,389,4,j,10,Slate)
                    box(d,(432,y+21,466,y+53),Blue)
                    text(d,(449,y+39),str(j+1),Chalk,21,'d')
            if report:
                for x in (31,86,320,388,478):line(d,[(x,235),(x,413)],Slate,1)
                for j in range(6):
                    y=235+35*j
                    line(d,[(31,y),(478,y)],Slate,1)
                    if j<5:
                        script(d,(47,y+17),str(j+1),Dark,18)
                        script(d,(118,y+15),['linen','wraps','X-610','P 111','3B'][j],Blue,19)
                        script(d,(344,y+15),str(7*j+4),Blue,18)
                line(d,[(31,416),(478,416)],Slate,2)
                script(d,(50,448),'TLK / 81',Blue,29)
            barcode(d,334,454,127,25,11)
        return self.grime(im,.36,.076)
    def sign(self):
        k,w,h=self.key,self.w,self.h
        textile=k in ('banner','triage','mark')
        base=Dark if k in ('banner','pharmacy','route','dispatch') else 'f0e9ce'
        light=base!=Dark
        if k=='mark':base='50635c'
        ink=Blue if light else Chalk
        im=Image.new('RGB',(w,h),col(base));d=ImageDraw.Draw(im)
        if k in ('banner','triage'):
            crest(d,144,117,91,ink)
            if k=='triage':
                star(d,144,89,61,Chalk)
                box(d,(0,227,1024,256),Blue)
            line(d,[(258,42),(258,205)],ink,4)
            text(d,(300,111),'TRIAGE' if light else 'MEDICAL AID',ink,119,'d','lm')
            text(d,(301,190),'PRIJEM     /     TRIJAŽA' if light else 'TERENSKA   BOLNICA',ink,34,'n','lm')
            if light:
                poly(d,[(804,101),(903,101),(903,55),(982,126),(903,197),(903,150),(804,150)],Blue)
            else:
                text(d,(880,119),'05',Amber,151,'d')
        elif k=='mark':
            crest(d,256,236,191)
        elif k=='route':
            crest(d,258,144,111)
            text(d,(256,333),'FIELD UNIT  05',Chalk,77)
            poly(d,[(117,397),(336,397),(336,363),(412,419),(336,473),(336,440),(117,440)],Amber)
        else:
            a,b,c={'pharmacy':('PHARMACY','LJEKARNA','B'), 'entry':('RECEPTION','PRIJEM','A'), 'station':('TREATMENT','OBRADA','C'), 'dispatch':('DISPATCH','PRIJEVOZ','D')}[k]
            box(d,(0,0,131,256),ink)
            text(d,(68,122),c,base,118,'d')
            text(d,(158,93),a,ink,67,'d','lm')
            text(d,(158,165),b,ink,35,'n','lm')
            for j in range(4):box(d,(160+80*j,203,220+80*j,211),Amber)
        if textile:
            grain=self.fbm(124)*.078+self.n(1)*.063+.03*np.sin(self.x*2.7+.3*np.sin(self.y*.93))
            im=self.stitch(rgb(array(im)*(1+grain[...,None])),16)
        else:
            for a in [24,w-24]:
                for b in [24,h-24]:screw(d,a,b,7)
        return self.grime(im,.54 if textile else .8,.39 if textile else .74)
    def panel(self):
        w,h,k=self.w,self.h,self.key
        case=dict(monitor='101e20',radio='414945',dial='35434b',control='435759',relay='3c4343',grille='747d74')[k]
        im=Image.new('RGB',(w,h),col(case));d=ImageDraw.Draw(im)
        def green(x,y,w,h,tag,c='8bb99c',back='182b2a'):
            rect(d,(x-7,y-7,x+w+7,y+h+7),6,'1e2625')
            rect(d,(x,y,x+w,y+h),3,back)
            text(d,(x+13,y+.44*h),tag,c,int(h*.62),'m','lm')
            line(d,[(x+6,y+h-7),(x+w-6,y+h-7)],c,2)
        def analog(x,y,r):
            cir(d,x,y,r+3,'191e1e');cir(d,x,y,r,'b5b39f');ring(d,x,y,r,'68695d',5)
            for i,a in enumerate(np.linspace(-4.06,.92,25)):
                point=lambda f:(x+r*cos(a)*f,y+r*sin(a)*f)
                line(d,[point(.57 if i%4==0 else .7),point(.8)],Scarlet if i>17 else Ink,2)
            line(d,[(x,y),(x-r*.41,y-r*.35)],Ink,3);cir(d,x,y,5,Ink)
        def knob(x,y,r=22):
            cir(d,x+3,y+4,r+2,'252823');cir(d,x,y,r,'242828')
            ring(d,x,y,r,'85857a',2)
            a=self.r.uniform(-3.9,.75)
            line(d,[(x,y),(x+r*.94*cos(a),y+r*.94*sin(a))],Amber,4)
        def vent(x,y,w,h):
            for j in range(0,h-8,11):
                rect(d,(x+1,y+j+2,x+w,y+j+9),2,'909084')
                rect(d,(x,y+j,x+w-2,y+j+7),2,'1b2322')
        if k=='grille':
            for j in range(11):
                y=36+j*22
                box(d,(34,y,478,y+20),'202726')
                box(d,(34,y+10,478,y+20),'777d71')
                line(d,[(34,y+11),(478,y+11)],'a6a592',3)
                for x in (94,251,417):line(d,[(x,y),(x,y+20)],'3f4742',6)
        elif k=='monitor':
            green1='85dec1';cyan='82d5e0'
            for i in range(21):line(d,[(28+i*16,38),(28+i*16,211)],'244140',1)
            for i in range(12):line(d,[(28,38+i*16),(348,38+i*16)],'244140',1)
            for j,c in enumerate([green1,cyan,'d5b45e']):
                y=70+j*61
                line(d,[(26,y),(151,y),(163,y-5),(172,y),(269,y),(276,y+2),(282,y),(346,y)],c,2)
                text(d,(376,y-13),['A','B','C'][j],c,17,'m')
                text(d,(430,y),'--',c,53,'m')
            text(d,(31,20),'05  /  C.03','aecfc0',16,'m','lm')
            text(d,(461,21),'08.13',Pale,16,'m','rm')
            box(d,(18,215,493,243),'254343')
            text(d,(41,230),'STANDBY    /    NO INPUT',Amber,18,'m','lm')
        elif k=='radio':
            green(48,52,219,64,'CH 05  A')
            vent(307,55,147,72)
            text(d,(53,27),'TR-120    /    CONTROL',Ivory,20,'d','lm')
            for j in range(4):
                x=62+j*70
                knob(x,173)
                text(d,(x,213),['MIC','AUX','RX','TX'][j],Ivory,16,'d')
            for i in range(2):
                for j in range(4):
                    x,y=318+j*36,157+i*36
                    rect(d,(x-13,y-13,x+13,y+13),4,'717972')
                    text(d,(x,y),str(i*4+j+1),Chalk,14,'a')
        elif k=='control':
            analog(106,103,63)
            green(201,52,230,51,'A 02   50')
            for j in range(6):
                x=223+j*41
                cir(d,x,146,11,Ink);cir(d,x,146,7,'90bb96' if j in (0,1,3) else '67493a')
            for j in range(9):box(d,(62+j*46,188,95+j*46,212),Sage if j>1 else Scarlet)
        elif k=='relay':
            for j in range(3):
                x=86+166*j
                text(d,(x,43),'OUT 0'+str(j+1),Pale,21,'d')
                cir(d,x,123,59,'878679')
                cir(d,x,123,45,'242b27')
                for i in (-1,1):cir(d,x+17*i,123,7,'090f0e')
                micro(d,x-45,203,100,3,j,6,Pale)
        else:
            analog(99,99,68);analog(258,99,68)
            text(d,(99,206),'INPUT',Ivory,23,'d')
            text(d,(258,206),'OUTPUT',Ivory,23,'d')
            knob(409,99,48)
            text(d,(409,206),'LEVEL',Ivory,23,'d')
        if k!='monitor':
            for x in [23,w-23]:
                for y in [23,h-23]:screw(d,x,y,7)
        return self.grime(im,.17 if k=='monitor' else .67,.04 if k=='monitor' else .29)
    def logistics(self):
        w,h,k=self.w,self.h,self.key
        base=dict(crate='616b56',carton='af8d63',supply='c1aa83',cool='c9d2c8',seal='cacbb8',tag='b8b8a2',pack='d6d3bf',trauma='7a493a')[k]
        im=Image.new('RGB',(w,h),col(base));d=ImageDraw.Draw(im)
        if k=='pack':
            for i,(tag,c) in enumerate(zip(['LINEN','DRESSING','GAUZE','SPLINTS'],[Teal,Blue,Scarlet,'737457'])):
                y=128*i
                box(d,(0,y,95,y+127),c)
                text(d,(47,y+58),'0'+str(i+1),Chalk,48,'d')
                box(d,(111,y+17,483,y+23),c)
                text(d,(113,y+55),tag,Dark,44,'d','lm')
                micro(d,113,y+83,204,3,i,8)
                barcode(d,367,y+39,109,66,34+i)
        elif k=='crate':
            box(d,(0,109,511,148),'c1b893')
            crest(d,91,238,49,Ivory)
            text(d,(178,232),'MED - 05',Ivory,69,'d','lm')
            text(d,(178,280),'FIELD UNIT  05',Pale,21,'m','lm')
            box(d,(52,325,191,397),Ivory);barcode(d,59,337,125,45,2)
            micro(d,213,330,181,5,2,11,Pale)
        elif k=='cool':
            box(d,(0,0,512,65),Blue)
            text(d,(41,34),'CONTROLLED TRANSPORT',Chalk,32,'d','lm')
            for a in range(3):
                s=pi*a/3
                p,q=sin(s)*47,cos(s)*47
                line(d,[(85+p,155+q),(85-p,155-q)],Blue,6)
                for t in (1,-1):
                    for j in (1,-1):
                        line(d,[(85+p*t*.65,155+q*t*.65),(85+p*t*.92+q*j*.24,155+q*t*.92-p*j*.24)],Blue,5)
            text(d,(170,126),'KEEP COOL',Ink,53,'d','lm')
            text(d,(170,181),'CASE 03   /   SERVICE',Blue,21,'n','lm')
            barcode(d,407,88,69,105,4)
        elif k in ('seal','tag'):
            cap='INVENTORY' if k=='tag' else 'FIELD  /  05'
            box(d,(11,13,501,113),Teal if k=='tag' else Blue)
            crest(d,65,58,33)
            text(d,(125,60),cap,Chalk,54,'d','lm')
            micro(d,40,142,395,6,12,16,Ink)
            text(d,(40,263),'W-1732-05',Dark,38,'m','lm')
            line(d,[(40,301),(472,301)],Dark,4)
            barcode(d,40,325,424,105,5)
            text(d,(41,460),'T 3  6  4  3  0  4  4',Ink,24,'m','lm')
        elif k=='trauma':
            crest(d,256,154,89)
            text(d,(256,313),'AID   KIT',Chalk,72,'d')
            line(d,[(62,371),(451,371)],Chalk,5)
            text(d,(256,414),'05   /   SERVICE',Pale,32,'m')
            im=self.stitch(im,17)
        else:
            line(d,[(0,33),(512,33)],'826241',9)
            for i in range(2):
                x=58+i*47
                poly(d,[(x,89),(x-22,123),(x-7,123),(x-7,167),(x+7,167),(x+7,123),(x+22,123)],Ink)
            line(d,[(34,179),(132,179)],Ink,5)
            text(d,(174,115),'SUPPLIES' if k=='supply' else 'FIELD  05',Ink,67,'d','lm')
            text(d,(174,168),'OP 010-53.6-C1',Ink,22,'m','lm')
            box(d,(34,222,286,419),'d6d3bf')
            barcode(d,57,246,191,91,6)
            micro(d,57,362,193,4,43,9)
            text(d,(324,293),'S 3',Ink,78,'d','lm')
            micro(d,324,359,129,4,1,11)
            line(d,[(0,471),(512,471)],'826241',9)
            fibre=self.n(1)*.067+.023*np.sin(self.x*1.1)+.041*self.n(12,86)
            im=rgb(array(im)*(1+fibre[...,None]))
        return self.grime(im,.38,.16) if k in ('cool','tag','seal','pack') else self.grime(im,.69,.32)
    def build(self):
        k=self.key
        if k in ('fly','stamp','duck','liner','cloth','litter','curtain','shade'):return self.textile()
        if k in ('seam','tape','trim','zip'):return self.band()
        if k in ('banner','triage','mark','route','pharmacy','entry','station','dispatch'):return self.sign()
        if k in ('monitor','radio','control','relay','dial','grille'):return self.panel()
        if k in ('crate','carton','supply','cool','seal','tag','pack','trauma'):return self.logistics()
        if k in ('board','notice','log'):return self.paper()
        if k=='map':return self.chart()
        if k=='screen':return self.mesh()
        if k=='floor':return self.underfoot()
        if k=='vinyl':return self.vinyl()
        if k=='metal':return self.painted()
        if k=='planks':return rgb((load('Planks',512,1024).transpose(1,0,2)*.82+color('c6ab7f')*.18)*(1+.064*self.fbm(33))[...,None])
        raise ValueError(k)
def generate():
    activate()
    page=Image.new('RGB',(4096,4096),'#928977')
    for key,(x,y,w,h) in LAYOUT.items():
        tile=FieldTile(key).build()
        assert tile.size==(w,h)
        page.paste(tile,(x,y))
        print(key,flush=True)
    file=ART/'Hospital.stage.png'
    page.save(file,compress_level=4)
    os.replace(file,OUT/'Hospital.png')
    page.resize((1500,1500),Image.Resampling.LANCZOS).save(ART/'materials.jpg',quality=96)
if __name__=='__main__':generate()
