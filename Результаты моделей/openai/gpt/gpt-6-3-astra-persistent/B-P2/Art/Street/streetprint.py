"""Paint, hand lettering, product illustration and original ticket graphics.
All six family shops share a single sheet. UV origin is at the top left.
"""
from pathlib import Path
from dataclasses import dataclass
import sys
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART.parent/'Terminal'))
sys.path.insert(0,str(ART.parent/'Props'))
from atlas import *
import atlas,alba_atlas as ink
PAPER='f5eede';DARK='202627';TAN='dbaa62';SALT='e7d5bb';SKY='7cbed3'
SEA='3c7c97';MINT='a8cec2';CORAL='de6e52';BLUE='274867';SUN='ecaf43'
MOSS='557244';OAK='7d4d2b';WHITE='f8f6df';GOLD='cf9b52';SAND='efcb84'
TOMATO='c24229';COLD='96aeba';NOTTE='172d3a';COAL='242b29'
@dataclass(frozen=True)
class Trade:
    key:str
    name:str
    motto:str
    specialty:str
    board:str
    menu:str
    dates:str
    primary:str
    secondary:str
    trim:str
    back:str
    title:str
    font:str
    prices:tuple
SHOPS=[
    Trade('Forno','FORNO RIVA','LIEVITO MADRE   •   DAL 1936','PANE E DOLCI','OGGI','AL FORNO','1936',
          '85322b','c58340','e4c188','d9b786','FORNO RIVA','G',
          (('Focaccia al sale','2,30'),('Pane casereccio','3,10'),('Filone rustico','2,80'),('Ciambella','1,50'),('Cornetto','1,30'))),
    Trade('Cesta','LA CESTA','ALIMENTARI   •   FRUTTA E VERDURA','ORTOFRUTTA','IL MERCATO','DI STAGIONE','1971',
          '2b584c','819845','e4ba48','c3c4a0','ALIMENTARI  LA CESTA','a',
          (('Limoni','1,80'),('Pomodori','2,35'),('Mele rosse','1,90'),('Peperoni','2,40'),('Arance','1,70'))),
    Trade('Cala','PESCHERIA CALA','PESCE FRESCO   •   DAL PORTO','LE RETI','PESCATO','DAL MARE','1953',
          '184462','358896','69b8bf','acc0bd','PESCHERIA  CALA','N',
          (('Orata','16,50'),('Alici','6,00'),('Sardine','5,50'),('Triglia','12,40'),('Cozze','4,90'))),
    Trade('Berto','FERRAMENTA BERTO','UTENSILI   •   RICAMBI   •   NAUTICA','OFFICINA','SERVIZI','AL BANCO','1964',
          '27343a','d59a2c','d8a13f','b1aa8d','FERRAMENTA BERTO','D',
          (('Bulloni inox','M8'),('Rondelle','A2'),('Vernici','RAL'),('Cime','8 mm'),('Tasselli','6 mm'))),
    Trade('Levante','LIBRERIA LEVANTE','GIORNALI   •   LIBRI   •   CARTOLERIA','EDICOLA','OGGI','NOVITÀ','1927',
          '29473f','9a373a','c8ac75','cdbba6','L I B R E R I A    L E V A N T E','G',
          (('Il faro e la rosa','12,00'),('Sale e vento','9,50'),('Porto di notte','15,90'),('La conchiglia','8,50'),('Luci sul mare','11,00'))),
    Trade('Sole','GELATERIA SOLE','GELATO ARTIGIANALE   •   DAL 1958','SORBETTI','GELATI','I GUSTI','1958',
          '995041','4f9286','f0bb6b','e9c8a9','Gelateria   Sole','S',
          (('Limone','2,00'),('Pistacchio','2,50'),('Cioccolato','2,30'),('Fiordilatte','2,00'),('Fragola','2,50')))]
CELLS={}
def cells(x,y,w,h,keys):
    for i,k in enumerate(keys.split()):
        assert k not in CELLS
        CELLS[k]=(x+i*w,y,w,h)
cells(0,0,1024,512,'plaster planks glass stone')
cells(0,512,512,512,'metal cloth ceramic terrazzo roller')
cells(2560,512,256,512,'brick grate')
cells(3072,512,256,256,'power register mail hours')
cells(3072,768,256,256,'receipt cork flyers')
cells(3840,768,128,128,'white rubber')
cells(3840,896,128,128,'cane leaf')
LABELS={'Forno':'crust flour dough ember','Cesta':'citrus vegetable pasta crates','Cala':'silver salmon ice net',
        'Berto':'iron rust wrench paint','Levante':'paper news daily spine','Sole':'scoop wafer fruit fudge'}
for i,s in enumerate(SHOPS):
    k=s.key
    x=(i%2)*2048;y=1024+1024*(i//2)
    cells(x,y,1536,192,k+'Title')
    cells(x+1536,y,256,256,k+'Icon '+k+'Seal')
    cells(x,y+192,256,320,k+'Board')
    cells(x+256,y+192,512,320,k+'Menu')
    cells(x+768,y+192,256,320,k+'Poster')
    cells(x+1024,y+192,512,320,k+'Mural')
    cells(x+1536,y+256,512,256,k+'Stock')
    cells(x,y+512,1024,512,k+'Goods')
    # One square material swatch per trade and two product patches.
    m0,m1,m2,m3=LABELS[k].split()
    cells(x+1024,y+512,512,512,m0)
    cells(x+1536,y+512,256,256,m1+' '+m2)
    cells(x+1536,y+768,512,256,m3)
def activate():
    atlas.TILES.clear();atlas.TILES.update(CELLS);atlas.RES=4096
    if 'fabric' in sys.modules:atlas.install()
activate()

FONTS={'G':'Georgia Bold.ttf','g':'Georgia.ttf','I':'Georgia Bold Italic.ttf',
       'S':'SignPainter.ttc','B':'Brush Script.ttf','A':'Arial Black.ttf',
       'a':'Arial Bold.ttf','N':'Arial Narrow Bold.ttf','m':'Andale Mono.ttf',
       'D':'DIN Condensed Bold.ttf','M':'Courier New Bold.ttf','i':'Arial Bold Italic.ttf',
       'R':'Arial Rounded Bold.ttf','t':'Times New Roman Bold.ttf','H':'Impact.ttf'}
def font(size,f='a'):
    return ImageFont.truetype('/System/Library/Fonts/Supplemental/'+FONTS[f],int(size))
def write(d,x,y,s,c,h,f='a',width=None,anchor='mm',stroke=0):
    ft=font(h,f)
    if width and ft.getlength(s)>width:ft=font(max(4,h*width/ft.getlength(s)),f)
    d.text((x,y),s,font=ft,anchor=anchor,fill=col(c),stroke_width=stroke,stroke_fill=col(c))
def tile(d,x,y,w,h,c):box(d,(x,y,x+w,y+h),c)
def oval(d,x,y,w,h,c):d.ellipse((x-w,y-h,x+w,y+h),fill=col(c))
def aroll(d,x,y,w,h,j,f,c,t=2):d.arc((x-w,y-h,x+w,y+h),j,f,fill=col(c),width=int(t))
def grad(a,b,k):return col(color(a)*(1-k)+color(b)*k)
def polygon(d,x,y,n,r,z,c):
    poly(d,[(x+r*cos(a+z),y+r*sin(a+z)) for a in np.linspace(0,tau,n,endpoint=False)],c)
def flare(d,x,y,r,n,c,t=2):
    for a in np.linspace(0,tau,n,endpoint=False):
        dx=r*cos(a);dy=r*sin(a)
        line(d,[(x+dx*.74,y+dy*.74),(x+dx,y+dy)],c,t)
def crystal(d,x,y,r,c):
    poly(d,[(x+r*dx,y+r*dy) for dx,dy in [(0,-1),(.26,-.23),(1,0),(.26,.22),(0,1),(-.26,.22),(-1,0),(-.26,-.23)]],c)
def leaf(d,x,y,r,a,c,w=.36):
    pts=[]
    for i in np.linspace(0,tau,28):
        dx=r*cos(i);dy=r*w*sin(i)*abs(sin(i))**.67
        pts.append((x+dx*cos(a)-dy*sin(a),y+dx*sin(a)+dy*cos(a)))
    poly(d,pts,c)
def fish(d,x,y,r,fg,bg):
    p=lambda a,b:(x+a*r,y+b*r)
    poly(d,[p(-1,-.4),p(-.62,0),p(-1,.4),p(-.85,0)],fg)
    poly(d,[p(-.1,-.26),p(.07,-.54),p(.47,-.27)],fg)
    leaf(d,x+r*.12,y,r*.84,0,fg,.48)
    cir(d,*p(.64,-.09),.068*r,bg)
    line(d,[p(.88,.02),p(.7,.12)],bg,max(1,r*.029))
    aroll(d,*p(.63,-.04),r*.24,r*.32,105,240,bg,r*.038)
    for j in range(3):aroll(d,*p(.12-j*.196,0),r*.13,r*.18,107,253,bg,r*.044)
def loaf(d,x,y,r,c,bg):
    oval(d,x,y+r*.063,.91*r,.45*r,c)
    for j in (-1,0,1):
        a,b=x+j*r*.37,y-r*.28+(j*j)*.049*r
        leaf(d,a,b+.13*r,r*.216,-.89,bg,.22)
    aroll(d,x,y+r*.067,.79*r,.36*r,19,161,bg,r*.022)
def cone(d,x,y,r,c,bg,flavor=None):
    def p(i,j):return (x+r*i,y+r*j)
    poly(d,[p(-.43,-.11),p(.43,-.11),p(0,1)],c)
    for s in (-1,1):
        for i in range(4):
            q=.19*i
            line(d,[p(-.36*s*(1-q),.06+q),p(.21*s*(1-q),.37+q*.69)],bg,max(1,.034*r))
    for j in [-1,1,0]:
        a,b=p(.27*j,-.21 if j else -.56)
        cir(d,a,b,r*.334,bg)
        cir(d,a,b,r*.296,flavor[j+1] if flavor else c)
        aroll(d,a,b,.239*r,.239*r,194,249,bg,.064*r)
def basket(d,x,y,r,c,bg):
    for i in range(3):
        q=x+(i-1)*r*.33;b=y-r*.14 if i!=1 else y-r*.31
        cir(d,q,b,r*.31,bg);cir(d,q,b,r*.28,c)
        leaf(d,q+.092*r,b-.32*r,.16*r,-.51,c,.48)
    for a in (.01,.27,.54):
        line(d,[(x-.89*r*(1-a*.47),y+r*a),(x+.89*r*(1-a*.47),y+r*a)],c,max(2,r*.153))
    for i in (-1,1):
        line(d,[(x+r*i*.74,y),(x+r*i*.5,y+r*.61)],c,max(1,r*.09))
def spanner(d,x,y,r,c,bg):
    for s in (-1,1):
        a=-.77*s;dx=r*cos(a);dy=r*sin(a)
        line(d,[(x-dx*.81,y-dy*.81),(x+dx*.81,y+dy*.81)],c,r*.19)
        cir(d,x-dx*.78,y-dy*.78,r*.17,c);cir(d,x-dx*.78,y-dy*.78,r*.08,bg)
        cir(d,x+dx*.71,y+dy*.71,r*.231,c)
        line(d,[(x+dx*.72,y+dy*.72),(x+dx*1.04,y+dy*1.04)],bg,r*.24)
    polygon(d,x,y,6,.25*r,.12,c)
    cir(d,x,y,r*.114,bg)
def book(d,x,y,r,c,bg):
    for s in (-1,1):
        def p(i,j):return (x+s*r*i,y+r*j)
        poly(d,[p(.09,-.18),p(.78,-.57),p(.78,.21),p(.09,.56)],c)
        line(d,[p(0,.61),p(.9,.32),p(.9,-.41)],c,max(1,.077*r))
    crystal(d,x,y-.57*r,.25*r,c)
def icon(d,x,y,r,s,fg,bg):
    [loaf,basket,fish,spanner,book,cone][SHOPS.index(s)](d,x,y,r,fg,bg)
def lineart(d,s,x,y,r,c,bg):
    icon(d,x,y,r,s,c,bg)
    for sign in (-1,1):
        for j in range(3):
            a=sign*(1.18+.31*j)*r
            line(d,[(x+a,y+(.29-j*.35)*r),(x+a+sign*r*.26,y+(.29-j*.35)*r)],c,r*.058)

def price(d,x,y,item,n,c,h,w,hand=False):
    write(d,x,y,item,c,h,'S' if hand else 'N',w*.701,'lm')
    write(d,x+w,y,n,c,h*.96,'I' if hand else 'M',w*.255,'rm')

def mural(d,s):
    # Drawn poster scenes reappear as glazed ceramic panels or branded decals.
    i=SHOPS.index(s)
    x=256
    base=s.primary;accent=s.secondary
    if i==0:
        tile(d,0,0,512,320,'dcc69e')
        cir(d,276,162,94,'edab44')
        for n in range(3):
            c=[MOSS,'af6232',base][n]
            poly(d,[(0,320),(0,140+n*40)]+[(j,150+n*39+35*sin(.017*j+n*2.7)) for j in range(0,521,5)]+[(520,320)],c)
        for j in range(7):
            a=46+j*27
            oval(d,a,127+13*sin(3*j),8,42,base)
        for i in range(3):
            a=323+i*39;b=156+9*sin(i*3)
            tile(d,a,b,40,41,PAPER)
            poly(d,[(a-3,b),(a+19,b-28),(a+45,b)],base)
            tile(d,a+9,b+9,9,10,base)
        for s0 in range(21):
            a=16+23*s0
            line(d,[(a,320),(a+17,205+(s0%3)*15)],SAND,2)
            for j in range(4):
                b=271-15*j+(s0%3)*5
                leaf(d,a+12,b,10,-1.96,SAND)
                leaf(d,a+22,b-4,9,-.87,SAND)
    elif i==1:
        tile(d,0,0,512,320,'c2cd9e')
        r=np.random.default_rng(16)
        for j in range(92):
            x,y=r.uniform(0,512),r.uniform(0,320)
            leaf(d,x,y,r.uniform(21,83),r.uniform(0,tau),r.choice([MOSS,base,accent]))
        for j in range(13):
            x,y=r.uniform(0,512),r.uniform(0,320);a=r.uniform(-1,1)
            cir(d,x+1,y+5,41,'705329')
            leaf(d,x,y,56,a,r.choice(['f2c838','f2af27','db7024']),.78)
            leaf(d,x+33,y-30,37,-.43,base)
            leaf(d,x-17,y-13,13,-1.31,WHITE,.19)
    elif i==2:
        tile(d,0,0,512,320,'e0dcba')
        for j in range(12):
            ink.sweep(d,-60,17+j*26,690,11,accent,5,47,j*.63)
        for j in range(5):fish(d,77+76*j,86+144*(j%2),68 if j%2==0 else 89,base,PAPER)
        for j in range(5):
            ring(d,195+j*27,71+13*sin(j),8,base,3)
    elif i==3:
        tile(d,0,0,512,320,base)
        for j in range(0,516,19):tile(d,j,0,1,320,'50686b')
        for j in range(0,321,19):tile(d,0,j,512,1,'4c6066')
        for x,y,r,n in [(164,167,66,21),(296,96,55,18),(375,221,61,19)]:
            for a in np.linspace(0,tau,n,endpoint=False):
                dx,dy=r*cos(a),r*sin(a)
                line(d,[(x+dx*.85,y+dy*.85),(x+dx*1.11,y+dy*1.11)],SALT,8)
            for rr in (r*.94,r*.72,r*.29):ring(d,x,y,rr,SALT,3)
            for a in np.linspace(0,tau,6,endpoint=False):
                line(d,[(x+r*cos(a)*.26,y+r*sin(a)*.26),(x+r*cos(a)*.72,y+r*sin(a)*.72)],SALT,4)
        write(d,77,32,'TAV. 31',SUN,29,'M')
        write(d,124,288,'OFFICINA   /   01',SALT,18,'M')
    elif i==4:
        tile(d,0,0,512,320,'1a3444')
        cir(d,341,113,74,SALT)
        for j in range(41):crystal(d,9+(j*239)%494,5+(j*113)%196,3+(j%4),GOLD)
        poly(d,[(0,102),(46,73),(115,171),(181,119),(303,224),(0,264)],accent)
        poly(d,[(0,174),(93,151),(172,191),(224,157),(461,261),(0,269)],base)
        for j in range(6):ink.sweep(d,-14,222+j*17,614,17,SEA,13,70,j*.75)
        ink.brand(d,281,188,71,base)
    else:
        tile(d,0,0,512,320,MINT)
        for j in range(15):
            poly(d,[(j*41-64,0),(j*41-47,0),(j*41-120,320),(j*41-137,320)],accent)
        for i in range(3):
            x=115+i*141
            oval(d,x,155,66,129,SALT);oval(d,x,155,60,122,PAPER)
            cone(d,x,159,89,OAK,PAPER,[CORAL,MOSS,TAN][i:]+[CORAL,MOSS,TAN][:i])
    for y in range(10,321,48):
        line(d,[(0,y),(512,y)],'bdb6a4',2)
    for x in range(0,513,48):
        line(d,[(x,0),(x,320)],'bdb6a4',2)

def package(d,s,x,y,w,h,n):
    # Sidewall labels, packets and small posters. Graphics change per stock type.
    i=SHOPS.index(s)
    colors=[(s.primary,SALT),(SAND,s.primary),(s.secondary,PAPER),('a94f2f',WHITE),
            ('4c6f82',WHITE),('86aaa2',NOTTE),('473929',SAND),('e6b448',DARK)]
    bg,fg=colors[n%len(colors)]
    names=[['GRANO','RIVA','SEGALA','AVENA','DOLCE','ALBA','MIELE','SEMOLA'],
           ['SALE','OLIO','PASTA','RISO','POLPA','MELE','CAFFÈ','UOVA'],
           ['TONNO','MARE','SUGO','ALICI','MAREA','OLIO','SOGLIOLA','SALE'],
           ['ZINCO','SMALTO','LEGNO','STUCCO','MARE','OLIO','GRASSO','SILICE'],
           ['SALE','IL FARO','LUCE','ONDE','ALBA','CAPRI','LA NOTTE','TERRE'],
           ['CREMA','CACAO','CREMA','AMARENA','FRUTTA','LATTE','MENTA','CAFFÈ']][i][n%8]
    rect(d,(x,y,x+w,y+h),h*.057,bg)
    tile(d,x+1,y+h*.056,w-2,h*.021,fg)
    tile(d,x+1,y+h*.91,w-2,h*.017,fg)
    write(d,x+w*.5,y+h*.175,s.key.upper(),fg,h*.116,'N',w*.83)
    icon(d,x+w*.5,y+h*.435,min(w*.27,h*.148),s,fg,bg)
    write(d,x+w*.5,y+h*.695,names,fg,h*.209,'H',w*.89)
    line(d,[(x+w*.21,y+h*.843),(x+w*.79,y+h*.843)],fg,h*.021)
def bookcover(d,x,y,w,h,n):
    fg,bg,acc=[(SALT,BLUE,TAN),(NOTTE,SALT,CORAL),(PAPER,'41362e',SUN),
               (BLUE,MINT,SEA),(WHITE,'22818b',SAND),(WHITE,'83452e',CORAL),
               (DARK,'e9b55b',SEA),(SALT,'6a2227',GOLD)][n%8]
    title=('Diario','Il faro','Sale e vento','La conchiglia','Porto','Tramonto','Isole','Le notti')[n%8]
    author=('T. Vanni','L. Bianco','F. Lorenzi','C. Rossi','M. Mola','L. Lava','V. De Luca','D. Liari')[n%8]
    tile(d,x,y,w,h,bg)
    if n%4==0:
        poly(d,[(x+w*.13,y+h*.69),(x+w*.49,y+h*.37),(x+w*.43,y+h*.66)],acc)
        poly(d,[(x+w*.52,y+h*.35),(x+w*.76,y+h*.69),(x+w*.51,y+h*.66)],fg)
        line(d,[(x+w*.14,y+h*.74),(x+w*.79,y+h*.74)],fg,h*.038)
    elif n%4==1:
        cir(d,x+w*.5,y+h*.58,h*.17,acc)
        poly(d,[(x+w*.38,y+h*.77),(x+w*.46,y+h*.43),(x+w*.57,y+h*.43),(x+w*.62,y+h*.77)],fg)
        tile(d,x+w*.42,y+h*.39,w*.19,h*.034,fg)
    elif n%4==2:
        cir(d,x+w*.61,y+h*.6,h*.13,acc)
        for k in range(5):ink.sweep(d,x,y+h*(.63+k*.044),w,h*.032,fg,max(1,h*.017),45,k*.47)
    else:
        for i in range(7):
            a=pi*.14*i+.18
            leaf(d,x+w*.5+h*cos(a)*.098,y+h*.73-h*sin(a)*.098,h*.133,-a,acc if i%2 else fg,.15)
    write(d,x+w*.5,y+h*.14,author,fg,h*.063,'N',w*.8)
    write(d,x+w*.5,y+h*.256,title,fg,h*.137,'I' if n%2 else 'G',w*.89)
    write(d,x+w*.5,y+h*.903,'EDIZIONI  L.',fg,h*.047,'G',w*.81)
    tile(d,x+w*.061,y,1,h,grad(fg,bg,.66))
def paper(d,x,y,w,h,tab=0):
    c=BLUE if not tab else '742a26'
    tile(d,x,y,w,h,'dcd5c6')
    line(d,[(x+3,y+3),(x+w-3,y+3)],DARK,3)
    write(d,x+w*.5,y+h*.104,'La Riva' if not tab else 'IL PORTO',c,h*.164,'G' if not tab else 'H',w*.96)
    tile(d,x+w*.03,y+h*.177,w*.94,h*.051,c)
    write(d,x+w*.49,y+h*.2,'CRONACA   /   TERRITORIO   /   SPORT',PAPER,h*.036,'N',w*.91)
    write(d,x+w*.5,y+h*.287,'TRA DUE MARI' if not tab else 'NUOVA LINEA',DARK,h*.103,'t',w*.95)
    tile(d,x+w*.03,y+h*.37,w*.64,h*.31,SKY)
    for i in range(5):
        a,b=x+w*.03+w*i*.114,y+h*(.43+.021*(i*7%5))
        tile(d,a,b,w*.13,h*.11,('a69378','e6d6c1')[i%2])
        poly(d,[(a,b),(a+w*.048,b-h*.041),(a+w*.13,b)],c)
    tile(d,x+w*.03,y+h*.59,w*.64,h*.09,SEA)
    for i in range(3):
        q=x+w*(.026+i*.325)
        for j in range(13 if i==2 else 5):
            z=y+h*(.721+j*.039) if j<5 else y+h*(.36+(j-5)*.043)
            for k in range(2):
                line(d,[(q,z+k*h*.018),(q+w*.269,z+k*h*.018)],DARK,max(1,h*.0061))
    write(d,x+w*.51,y+h*.961,'NOTIZIE  •  CULTURA  •  EVENTI',c,h*.041,'N',w*.89)
def products(d,s,r):
    # Recessed stock at the back of a rack, detailed enough to fill gaps at
    # arm's length. In front of it are individually modelled objects.
    i=SHOPS.index(s)
    tile(d,0,0,1024,512,'302d28')
    for j in range(3):
        y1=166+j*171
        if i==4:
            x=4
            while x<1011:
                w=int(r.integers(13,36));h=int(r.integers(88,156))
                color=r.choice(['72745c','4d606a','e5c595','955336','a99073','23363a','85342e','e6b142'])
                tile(d,x,y1-h,w,h,color)
                tile(d,x+2,y1-h+8,w-3,3,SAND)
                write(d,x+w*.5,y1-h+24,chr(int(r.integers(65,91))),WHITE,w*.61,'G')
                for k in range(5):
                    tile(d,x+w*.35,y1-h+38+k*5,w*.31,2,COAL if h>114 else WHITE)
                tile(d,x+1,y1-23,w-2,3,SALT)
                cir(d,x+w*.51,y1-13,w*.2,WHITE)
                tile(d,x+1,y1-h,w*.13,h,grad(color,NOTTE,.28))
                x+=w+2
        else:
            x=3
            while x<1006:
                h=int(r.integers(85,148));w=int(r.integers(51,97))
                n=int(r.integers(0,8))
                for k in range(int(r.integers(2,7))):
                    base=r.choice(['594c3b','baa382','d0cfc7','f1debf','3c5044'])
                    rect(d,(x,y1-h+1,x+w,y1),min(w*.13,11),base)
                    package(d,s,x+3,y1-h+11,w-6,h-15,n)
                    tile(d,x+w*.86,y1-h+5,w*.09,h-6,grad(base,COAL,.33))
                    x+=w+4
                    if x>=1010:break
                x+=int(r.integers(0,30))
        tile(d,0,y1,1024,6,'b49371')
        for q in range(4):tile(d,81+q*247,y1-8,43,12,PAPER)
def placard(d,s,role,r):
    bg=s.primary;ac=s.secondary;trim=s.trim
    index=SHOPS.index(s)
    if role=='Title':
        tile(d,0,0,1536,192,bg)
        lettering=PAPER
        if index==3:
            tile(d,0,0,1536,192,ac)
            lettering=bg
        if index==5:
            tile(d,0,0,1536,192,'e7c1a8')
            lettering=bg
        if index in (0,4):
            for j in (14,21,169,176):line(d,[(29,j),(1506,j)],trim,2)
            for x in (29,1506):line(d,[(x,17),(x,174)],trim,3)
        if index==2:
            for j in (24,169):
                ink.sweep(d,11,j,1515,7,trim,5,106);ink.sweep(d,11,j-6,1515,7,trim,2,106)
        if index==1:
            for j in (19,173):line(d,[(27,j),(1508,j)],trim,7)
        if index==3:
            for x0 in (-16,1446):
                for i in range(4):
                    x=x0+i*42
                    poly(d,[(x-24,0),(x,0),(x-89,192),(x-113,192)],bg)
        if index!=3:
            for x in (115,1419):
                if index==5:
                    cone(d,x,94,83,bg,'e7c1a8',[ac,s.trim,CORAL])
                else:icon(d,x,94,74,s,trim,bg)
        h=156 if index==3 else (178 if index==5 else 137)
        w=1329 if index==3 else 1114
        if index==3:write(d,772,104,s.title,'eab85c',h,s.font,w)
        if index in (0,1,2,4):write(d,770,99,s.title,grad(bg,DARK,.5),h,s.font,w,stroke=3)
        write(d,768,94,s.title,lettering,h,s.font,w,stroke=1 if index==5 else 0)
    elif role=='Icon':
        tile(d,0,0,256,256,bg)
        ring(d,128,128,118,trim,6);ring(d,128,128,108,PAPER,2)
        icon(d,128,126,91,s,PAPER,bg)
    elif role=='Seal':
        tile(d,0,0,256,256,PAPER)
        ring(d,128,128,119,bg,4);ring(d,128,128,111,bg,2)
        icon(d,128,108,58,s,bg,PAPER)
        write(d,128,178,s.key.upper(),bg,36,'G',181)
        write(d,128,207,'DAL '+s.dates,bg,17,'N')
        for x in (54,202):crystal(d,x,111,12,ac)
    elif role=='Board':
        tile(d,0,0,256,320,COAL)
        write(d,128,43,s.board,trim,51,'D',203)
        line(d,[(29,67),(223,65)],PAPER,2)
        for j,item in enumerate(s.prices[:3]):price(d,21,103+42*j,*item,PAPER,31,211,True)
        icon(d,128,255,41,s,trim,COAL)
        for x in (37,215):crystal(d,x,254,15,PAPER)
        for x in (13,242):tile(d,x,14,2,286,trim)
    elif role=='Menu':
        tile(d,0,0,512,320,bg)
        for x in (12,496):tile(d,x,13,3,294,trim)
        for y in (13,305):tile(d,12,y,485,3,trim)
        write(d,246,51,s.menu,PAPER,47,'G',387)
        for n in range(5):
            if n%2==0:tile(d,21,84+41*n,465,41,grad(bg,WHITE,.072))
            price(d,38,103+n*41,*s.prices[n],PAPER,32,432)
        tile(d,54,76,405,3,trim)
    elif role=='Poster':
        tile(d,0,0,256,320,s.back)
        cir(d,128,160,103,trim)
        if index==2:
            for j in range(3):ink.sweep(d,-61,195+j*24,390,12,ac,7,45,j*.56)
            fish(d,114,142,95,bg,PAPER)
        elif index==1:
            for j in range(4):
                x=79+(j*41)%97;y=105+26*j
                cir(d,x,y,39,'cd5731' if j%2==0 else 'df7925')
                leaf(d,x+21,y-37,26,-.34,bg)
        elif index==4:bookcover(d,65,57,125,198,1)
        elif index==5:cone(d,128,148,101,bg,trim,[ac,PAPER,CORAL])
        else:icon(d,128,155,84,s,bg,trim)
        write(d,128,38,s.specialty,bg,45,'D',214)
        write(d,128,278,s.key,bg,44,'I',212)
        write(d,128,303,'•    '+s.dates+'    •',bg,13,'m')
    elif role=='Mural':mural(d,s)
    elif role=='Stock':
        for j in range(4):
            x=j*128
            tile(d,x,0,128,143,SALT)
            if index==4:bookcover(d,x,0,128,144,j)
            else:package(d,s,x+3,4,123,136,j)
            tile(d,x,143,128,64,PAPER)
            p=s.prices[j]
            write(d,x+64,161,p[0],bg,21,'N',113)
            write(d,x+64,187,p[1],bg,25,'M',105)
        tile(d,0,207,512,49,trim)
        write(d,256,231,s.motto,bg,29,'a',485)
    elif role=='Goods':products(d,s,r)
    else:raise KeyError(role)

class Street(ink.Alba):
    def paintedGrain(self):
        x,y,u,v=self.x,self.y,self.u,self.v;n=self.n;r=self.r;k=self.key
        if k in ('plaster','stone','terrazzo'):
            p=color('dfd5ba' if k=='stone' else 'ece4d6')+(13*n(1)+4*n(3)+self.fbm(119)*13)[...,None]
            p=mix(p,'71583e',self.dust()*.36)
            if k=='plaster':
                flake=sat(n(19,54)*.27+n(12)*.38+n(5)*.11+n(1)*.08+.91*v-1.42)
                p=mix(p,'ae9b7e',flake)
                p*=1-(.24*sat(2.3*v-1.77)+.31*sat(n(1)*.71+n(5)*.31-1.1))[...,None]
            if k=='stone':
                q=x+((y//96)%2)*88
                seam=np.minimum(np.abs(q%201-100),np.abs(y%96-48))
                d=sat(2.46-seam+n(1)*.6)
                p*=1+r.normal(0,.067,(8,9))[((y+48)//96).astype(int),((q+100)//201).astype(int)][...,None]
                p=mix(p,'967e65',d*.81)
                p+=22*sat(1.-np.abs(seam-4))[...,None]
            if k=='terrazzo':
                im=rgb(p);d=ImageDraw.Draw(im)
                for i in range(2701):
                    a,b=r.uniform(0,512,2);length=r.uniform(1,5)
                    polygon(d,a,b,5,length,r.uniform(-1,1),r.choice(['dfddd7','46626b','8e654d','a2a094','9a9587','655548']))
                p=.36*p+.64*array(im)
                dist=np.minimum(abs(x%128-64),abs(y%128-64))
                p=mix(p,'867360',sat(1.7-dist))
            return rgb(p)
        if k=='ceramic':
            p=color('e4e6df')*(1+.064*self.fbm(96)+.018*n(1))[...,None]
            variation=r.uniform(.9,1.08,(12,12))
            p*=variation[((x+32)//64).astype(int),((y+32)//64).astype(int)][...,None]
            d=np.minimum(abs(x%64-32),abs(y%64-32))
            p=mix(p,'7c8175',sat(1.5-d))
            p+=11*sat(1.34-np.abs(d-2.37))[...,None]
            return rgb(p)
        if k=='brick':
            X=x+56*((y//48)%2)
            dist=np.minimum(np.minimum(x*0+abs(X%112-56),99),np.minimum(y%48,48-y%48))
            p=color('b76b48')*(1+r.uniform(-.26,.14,(11,4))[(y//48).astype(int),((X+56)//112).astype(int)][...,None])
            p+=(n(1)*13+n(3)*8+self.fbm(63)*15)[...,None]
            p=mix(p,'c1a380',sat(3.-dist+n(1)*.53))
            return rgb(p)
        if k=='roller':
            q=y%23
            p=color('b4b8ac')*(.85+.17*sat(q/16)+.061*n(1)+.041*n(4,194))[...,None]
            p+=(-93*sat(1.6-q)+49*sat(2.5-np.abs(q-4))-.14*np.maximum(29,q))[...,None]
            mask=sat(self.stain()*.77+n(1)*.44+(.63+v*v)-2.15)
            return rgb(mix(p,'7c5235',mask))
        if k=='grate':
            p=color('747872')+(n(1)*13+n(3)*5)[...,None]
            q=x+((y//15)%2)*6
            d=np.hypot(abs(q%12-6),abs(y%15-8))
            p=mix(p,'1e2827',sat(4.5-d))
            p+=22*sat(1.-np.abs(d-4.9))[...,None]
            return rgb(p)
        if k=='cane':
            q=x+np.sin(.41*y)*2
            p=color('a77747')+(n(1)*8+n(1,19)*13+np.sin(q*.67)*21)[...,None]
            return rgb(p)
        if k=='leaf':
            q=y-64+np.sin(x*.085)
            grain=np.sin(q*.64+np.sin(.11*x)*1.32)
            p=color('e4d7a4')+(grain*14+n(1)*9+n(12,1)*18)[...,None]
            p*=1.+(.2*sat(1.97-np.abs(q))-.23*sat(q-1))[...,None]
            return rgb(p)
        if k=='white':return Image.new('RGB',(self.w,self.h),'#ffffff')
        if k in ['planks','cloth','metal','rubber']:return self.rough()
        if k=='glass':
            # Faded reflection of roofs, shutters and high cloud in shop doors.
            U=u+n(46,318)*.002+n(31,21)*.002
            V=v+n(64,18)*.004+n(149,29)*.002
            sky=mix('455968','95a7a5',sat(V*1.3))
            sky+=color([33,31,23])*sat(n(99,28)*.43+V*.58-.41)[...,None]
            H=r.uniform(.07,.38,16)[np.clip((U*8).astype(int),0,15)]
            rim=H+.06*abs((U*8)%1-.5)
            shade=sat((V-rim)*164.)
            face=mix('4a5b5f','51666c',sat((V-rim)*2.8))
            face+=color([14,12,9])*np.sin(53*U)[...,None]
            slot=sat((.166-abs((U*24)%1.-.52))*17)*sat((.25-abs(((V-H)*5)%1.-.51))*16)
            face=mix(face,'34424a',slot*.61)
            p=mix(sky,face,shade*.76)
            p=mix(p,'222f34',sat((V-.64)*6.7)*.61)
            p+=26*sat(np.sin(U*29+V*3)*7.-5.83)[...,None]*sat((.87-V)*1.7)[...,None]
            p*=1-(.18*np.exp(-self.edge/9)+.041*n(2,84)+.028*n(1))[...,None]
            return rgb(p)
        raise KeyError(k)
    def marks(self):
        k=self.key
        im=Image.new('RGB',(self.w,self.h),col(PAPER))
        d=ImageDraw.Draw(im);r=self.r
        if k=='hours':
            tile(d,5,5,246,246,'1e4942');tile(d,11,11,234,234,PAPER)
            write(d,129,57,'APERTO',TOMATO,57,'D')
            tile(d,30,87,198,3,DARK)
            write(d,129,113,'LUN   –   SAB',DARK,22,'a')
            write(d,129,157,'07.00 – 13.00',DARK,38,'D')
            write(d,129,203,'16.00 – 19.30',DARK,38,'D')
        elif k=='flyers':
            for j in (0,1):
                x=j*128
                tile(d,x,0,128,256,[CORAL,BLUE][j])
                cir(d,x+64,84,47,[BLUE,MINT][j])
                if j:ink.ferry(d,x+64,76,39,BLUE)
                else:fish(d,x+64,91,41,PAPER,BLUE)
                write(d,x+64,156,'REGATA' if j else 'SAGRA',PAPER,41,'D',112)
                write(d,x+64,184,'PORTO ALBA' if j else 'DEL MARE',PAPER,17,'a',108)
                write(d,x+64,217,'24 GIU' if j else '07 LUG',SAND,23,'N')
        elif k=='power':
            tile(d,0,0,256,256,'adb5ad')
            rect(d,(33,27,224,132),8,DARK)
            tile(d,51,39,156,62,'899c84')
            write(d,126,69,'027946',DARK,32,'M')
            write(d,182,117,'kWh',WHITE,13,'m')
            for n in range(4):screw(d,50+n*23,115,7)
            tile(d,26,159,80,74,PAPER)
            poly(d,[(69,168),(99,219),(35,219)],DARK)
            poly(d,[(69,173),(94,216),(41,216)],SUN)
            poly(d,[(68,182),(55,201),(68,201),(65,214),(83,194),(69,195),(74,182)],DARK)
            for x in range(124,220,4):tile(d,x,184,r.integers(1,4),32,DARK)
            write(d,172,226,'014-35066',DARK,13,'M')
        elif k=='register':
            tile(d,0,0,256,256,'292b28')
            tile(d,16,14,224,62,'52675e')
            write(d,122,46,'TOT   7,35','c2f6d2',30,'M')
            for x in range(6):
                for y in range(4):
                    c=r.choice([SALT,PAPER,PAPER]) if x<4 else [CORAL,MINT][x-4]
                    a,b=15+x*38,90+y*38
                    rect(d,(a,b,a+32,b+31),3,c)
                    write(d,a+16,b+15,'1234*C5678-D90X,+SABF.T='[x+y*6],DARK,17,'M')
        elif k=='mail':
            tile(d,0,0,256,256,SALT)
            for j,v in enumerate(['VARIAZIONE','Gli orari del','servizio cambiano','dal 10 giugno.','Grazie.']):
                write(d,128,38+j*38,v,TOMATO if j==0 else DARK,33 if j==0 else 21,'N',222)
            line(d,[(44,60),(218,60)],DARK,3)
        elif k=='receipt':
            for j,name in enumerate(['RICEVUTA','CASSA   01','................','2 X 1,70   3,40','1 X 3,95   3,95','................','TOTALE     7,35','CONTANTI  10,00','RESTO      2,65','GRAZIE']):
                write(d,128,17+j*24,name,DARK,18,'M')
        elif k=='cork':
            for j in range(8613):
                x,y=r.uniform(0,256,2)
                poly(d,[(x,y),(x+8,y-2),(x+3,y+5)],r.choice(['bd865a','a06e44','8a5a35','b29159']))
        elif k=='news':paper(d,0,0,256,256)
        elif k=='daily':paper(d,0,0,256,256,1)
        elif k=='spine':
            for j in range(4):bookcover(d,128*j,0,128,256,j+4)
        elif k=='pasta':
            for j in range(2):
                for i in range(2):package(d,SHOPS[1],i*128,j*128,128,128,4+i+j*2)
        elif k=='paint':
            for i in range(4):package(d,SHOPS[3],i*128,0,127,256,4+i)
        elif k=='crates':
            tile(d,0,0,512,256,'bd8a55')
            for j in (0,128):
                for i in (0,256):
                    c=[NOTTE,TOMATO][(i+j)//128%2]
                    write(d,i+128,j+62,['LIMONI','ARANCE'][j//128],c,54,'D',212)
                    ring(d,i+128,j+58,51,c,2)
                    write(d,i+128,j+107,'AZIENDA  DEL  SOLE',c,15,'N')
        elif k=='wrench':
            tile(d,0,0,256,256,'b59a79')
            for x in range(2,256,16):
                for y in range(2,256,16):
                    cir(d,x,y,3,'765337');cir(d,x,y+1,2,DARK)
        else:
            s=next(e for e in SHOPS if k.startswith(e.key))
            placard(d,s,k[len(s.key):],r)
        return self.grime(im,.67 if k.endswith(('Icon','Title','Mural')) else .29,.15)
    def food(self):
        x,y,u,v=self.x,self.y,self.u,self.v;n=self.n;r=self.r;k=self.key
        grain=n(1)*8.74+n(3)*5.7+self.fbm(48)*9.4
        if k in ('crust','flour','dough'):
            fine=sat(n(1)*.63+n(2)*.31+n(3)*.43-1.14)
            bubbles=sat(n(4)*.43+n(21)*.51+n(6)*.18-.88)
            warm='b4632a' if k=='crust' else 'edca88' if k=='dough' else 'e6d4b8'
            p=color(warm)+(grain+n(2)*11+n(1)*6.17)[...,None]
            p=mix(p,'fff6db',sat(self.fbm(122)*.28+n(1)*.51+n(3)*.4-.54)*.83)
            p=mix(p,'643522',sat(fine*.6+bubbles)*(.87 if k!='flour' else .23))
            return rgb(p)
        if k=='ember':
            f=.7*n(8,3)+.41*n(1)+.34*n(39,7)
            p=mix('251e19','ce5221',sat(f*.83+.44))
            return rgb(mix(p,'fedb70',sat(f*2-1.08)))
        if k in ('citrus','vegetable','fruit'):
            p=color('efbc33' if k=='citrus' else 'da3f28' if k=='vegetable' else 'e78e8e')+(grain+n(1)*9.1)[...,None]
            p=mix(p,'ffeca1',sat(n(77)*.42+n(1)*.28+n(5)*.32-.46)*.59)
            return rgb(mix(p,'8b5921',sat(n(1)*.7+n(2)*.42-1.12)*.67))
        if k=='silver':
            a=(x+7*((y//10)%2))%14-7
            b=(y%10)-3
            scale=np.hypot(a*.91,b)
            p=mix('5c797d','c4c7b9',sat(v*1.8))
            p+=(-51*sat(1.4-np.abs(scale-6.1))+35*sat(1.7-np.abs(scale-4.8))+grain)[...,None]
            p+=18*sat(n(11)*.8+n(3)*.46-.49)[...,None]
            p=mix(p,'6c7d72',sat(n(2)*.63+n(1)*.47-.95)*.71)
            return rgb(p)
        if k=='salmon':
            q=x*.47+y*.29+np.sin(y*.071)*1.8
            return rgb(color('e18364')+(grain+76*sat(6*np.cos(q)-4.17))[...,None])
        if k=='ice':
            f=n(7)*.6+n(3)*.23+n(1)*.24
            q=sat((np.abs(f)-.36)*3.1)
            p=mix('b5cfdb','f7f5e8',q)
            return rgb(p+(grain+n(1)*10)[...,None])
        if k=='net':
            l=np.minimum(abs((x+y)%23-12),abs((x-y)%23-12))
            return rgb(mix('294949','918567',sat(2.46-l))+grain[...,None])
        if k in ('iron','rust','paper'):
            p=color(dict(iron='7a8281',rust='b56038',paper='ddd1b9')[k])+grain[...,None]
            if k=='iron':p+=n(37,1)[...,None]*14
            if k=='paper':p+=n(113,1)[...,None]*21
            if k=='rust':p=mix(p,'493928',sat(n(17)*.71+n(6)*.51+n(1)*.32-.36))
            return rgb(p)
        if k in ('scoop','fudge'):
            q=(self.fbm(17)*.39+n(3)*.51+n(1)*.36)
            p=color('edddc5' if k=='scoop' else '99573a')+(grain+12*n(2,13))[...,None]
            return rgb(mix(p,'764634',sat(q-1.1)*.73))
        if k=='wafer':
            q=np.minimum(abs((x-y)%25-12),abs((x+y)%25-12))
            p=color('c68242')+(grain+53*sat(3.41-q)-33*sat(1.91-np.abs(q-4.7)))[...,None]
            return rgb(p)
        raise KeyError(k)
    def build(self):
        if self.key in list(CELLS)[:11]+['white','rubber','cane','leaf']:return self.paintedGrain()
        if any(self.key in names.split() for names in LABELS.values()) and self.key not in 'news daily spine pasta paint crates wrench'.split():return self.food()
        return self.marks()
def generate():
    activate()
    page=Image.new('RGB',(4096,4096),'#817563')
    cover=np.zeros((4096,4096),dtype=bool)
    for k,(x,y,w,h) in CELLS.items():
        tile=Street(k).build()
        assert tile.size==(w,h)
        assert not cover[y:y+h,x:x+w].any(),k
        assert k=='white' or array(tile).std(axis=(0,1)).max()>5.7,k
        cover[y:y+h,x:x+w]=True
        if k in ('plaster','planks','stone','metal','cloth','ceramic','terrazzo','roller','brick','grate'):
            inner=tile.resize((w-12,h-12),Image.Resampling.LANCZOS)
            tile=Image.fromarray(np.pad(np.array(inner),((6,6),(6,6),(0,0)),mode='wrap'))
        page.paste(tile,(x,y));print(k,flush=True)
    assert cover.all()
    src=ART/'proof.png'
    page.save(src,compress_level=4)
    if '--publish' in sys.argv:os.replace(src,OUT/'Street.png')
    page.resize((1952,1952),Image.Resampling.LANCZOS).save(ART/'materials.jpg',quality=95)
if __name__=='__main__':generate()
