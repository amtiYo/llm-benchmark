"""Printed and laser-etched fictional identification plates."""
from atlas import *

OFF=(197,192,171); LITE=(225,223,208); DUST=(161,152,125); BLK=(28,29,30)
CHAR=(44,45,43); KHAKI=(116,101,74); SILVER=(154,153,142); RED=(184,49,32)
SAND=(185,161,116)

def eagle(w,h,bg=CHAR,fg=OFF):
    im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im)
    for k in (0,1):
        for j in range(3):
            pts=[(.03+j*.12,.07+j*.205),(.445,.18+j*.24),(.48,.37+j*.265),(.18+j*.12,.29+j*.205)]
            d.polygon([((1-x if k else x)*w,y*h) for x,y in pts],fill=fg)
    return im

def pwr(w,h,k):
    im=Image.new('RGB',(w,h),BLK);d=ImageDraw.Draw(im)
    if k==0:
        lettering(d,(.14*w,.23*h,.86*w,.74*h),'NV',SILVER)
    elif k==1 or k==2:
        d.line((.21*w,.5*h,.79*w,.5*h),SILVER,width=5)
        if k==1:d.line((.5*w,.21*h,.5*w,.79*h),SILVER,width=5)
    elif k==3:
        d.arc((.16*w,.16*h,.84*w,.84*h),-65,245,fill=SILVER,width=6)
        d.line((.5*w,.03*h,.5*w,.48*h),SILVER,width=6)
    return im

def danger(w,h):
    im=Image.new('RGB',(w,h),(212,172,78));d=ImageDraw.Draw(im)
    d.rectangle((4,4,w-5,h-5),outline=BLK,width=3)
    d.polygon(((13,h-17),(h-6,h-17),(h*.53,12)),fill=BLK)
    d.polygon(((21,h-22),(h-14,h-22),(h*.53,23)),fill=(212,172,78))
    for j in range(10):
        a=j*math.tau/10;v=(math.cos(a),math.sin(a))
        d.line((h*.51,h*.6,h*(.51+v[0]*.115),h*(.6+v[1]*.135)),BLK,width=2)
    d.line((h*.18,h*.6,h*.5,h*.6),BLK,width=3)
    lettering(d,(h+4,12,w-14,h*.43),'LASER   /   IR',BLK,tracking=4)
    d.line((h+4,h*.53,w-14,h*.53),BLK,width=3)
    lettering(d,(h+4,h*.62,w-14,h-13),'OPTICS    UNIT    03',BLK)
    return im

def arrow(w,h,bg,fg):
    im=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(im)
    d.line((.08*w,.48*h,.74*w,.48*h),fg,width=max(2,h//8))
    d.polygon(((w-5,.48*h),(.64*w,.04*h),(.64*w,.94*h)),fill=fg)
    return im

def gauge(w,h,n=12):
    im=Image.new('RGB',(w,h),CHAR);d=ImageDraw.Draw(im)
    for i in range(n*2):
        x=i*w/(n*2);k=(i%2==0)
        if k:lettering(d,(x+6,3,x+w/(n*2)-6,h*.43),str(i//2),LITE)
        d.line((x+w/(n*4),h*(.47 if k else .71),x+w/(n*4),h-3),OFF,width=2)
    return im

def timepiece(n=456):
    # Original fictional field watch printed dial
    im=Image.new('RGB',(n,n),(17,22,22));d=ImageDraw.Draw(im)
    r=n/2
    dark=(39,42,38);soft=(126,142,128);pale=(193,219,196);amber=(205,116,48)
    def ring(k,col,w):
        d.ellipse((r-r*k,r-r*k,r+r*k,r+r*k),outline=col,width=w)
    def point(a,k):
        return r+math.sin(a)*r*k,r-math.cos(a)*r*k
    ring(.998,dark,5);ring(.811,(49,54,51),2);ring(.793,(50,55,50),1)
    for i in range(60):
        a=i*math.tau/60
        d.line((point(a,.79 if i%5==0 else .898),point(a,.956)),fill=pale if i%5==0 else soft,width=8 if i%5==0 else 3)
    for i in range(12):
        a=i*math.tau/12
        if not i:
            d.polygon((point(-.123,.737),point(.123,.737),point(0,.544)),fill=amber)
        else:
            x,y=point(a,.651)
            w=.107 if i>9 else .077
            lettering(d,(x-w*r,y-.088*r,x+w*r,y+.088*r),str(i),pale,tracking=1)
    for x,y in ((.33,0),(-.33,0),(0,.33)):
        cx=r*(1+x);cy=r*(1+y)
        for k in (.172,.152):
            d.ellipse((cx-r*k,cy-r*k,cx+r*k,cy+r*k),outline=soft,width=1)
        for i in range(16):
            a=math.tau*i/16
            d.line((cx+r*.151*math.sin(a),cy-r*.151*math.cos(a),cx+r*.119*math.sin(a),cy-r*.119*math.cos(a)),fill=soft,width=3)
        a=math.tau*(x+.127+y*.51)
        d.line((cx,cy,cx+r*.136*math.sin(a),cy-r*.136*math.cos(a)),fill=amber,width=4)
    lettering(d,(r*.823,r*.59,r*1.177,r*.709),'K-03',soft,tracking=9)
    for a,l in ((-1.11,.501),(1.389,.706)):
        d.line((point(a,-.08),point(a,l)),fill=dark,width=21)
        d.line((point(a,-.08),point(a,l)),fill=pale,width=13)
    d.line((point(4.203,-.19),point(4.203,.779)),fill=amber,width=5)
    d.ellipse((r-12,r-12,r+12,r+12),fill=soft)
    d.ellipse((r-5,r-5,r+5,r+5),fill=dark)
    return im

def lens(n=392):
    y,x=(np.mgrid[:n,:n].astype(np.float32)/(n-1)-.5)*2.
    r=np.sqrt(x*x+y*y)
    sky=np.clip((-y-.22*x+.13)*1.61,0,1)
    roll=np.clip(1.-(x*.626+.544)**2,0.,1.)
    flare=np.exp(-((y+.342*x+.47)/.047)**2-((x+.48)/.54)**2)
    haze=np.exp(-((y-.244*x+.44)/.432)**2-((x+.41)/.536)**2)
    inner=np.exp(-((r-.947)/.034)**2)
    out=np.full((n,n,3),(11,19,23),np.float32)
    out+=(sky*roll)[:,:,None]*(11,19,23)
    out+=haze[:,:,None]*(8,18,24)+flare[:,:,None]*(11,17,15)
    out+=inner[:,:,None]*(25,14,22)
    out*=np.clip((1-r)*19.,.36,1.)[:,:,None]
    return Image.fromarray(np.uint8(out))

def specialist(a):
    """Additional airdrop markings packed around the lens and watch without moving the original UVs."""
    def tag(key,at,sz,text,bg=CHAR,fg=OFF,**kw):
        a.px,a.py,a.line=*at,0
        a.add(key,make_label(*sz,bg,fg,text,**kw))
    for key,at,label in (('shotgun',3446,'G12 - B'),('bolt',3558,'P / M93')):
        a.px,a.py,a.line=3808,at,0
        a.add(key,serial_patch(272,96,label,DUST,BLK,seed=sum(map(ord,key))))
    tag('cal12',(3808,3670),(272,87),'12  GA',(121,55,43),LITE,track=3)
    tag('cal338',(3808,3773),(272,87),'.338',(69,79,63),LITE,track=3)
    tag('azimuth',(3808,3876),(272,88),'ARC   /   1X',CHAR,OFF,track=4)
    tag('gauge',(3808,3980),(272,84),'12  /  08',(56,53,48),DUST,track=2)
    tag('gannet',(3399,3854),(392,68),'GANNET    12',(112,89,67),(41,38,34),track=6)
    tag('peregrine',(3399,3938),(392,67),'PEREGRINE   M93',(48,53,47),OFF,track=4)
    tag('highzoom',(3399,4021),(392,62),'4   6   8   12   16',CHAR,LITE,track=2)
    tag('mrad',(2678,3572),(232,88),'0.1  MRAD',CHAR,OFF,track=2)
    tag('shell',(2738,3822),(172,101),'12',(172,53,31),(49,38,30),face='Arial Black.ttf')
    tag('mag08',(3904,3080),(180,112),'08',(80,78,61),(189,179,128),face='Arial Black.ttf')
    tag('mag05',(3887,3334),(182,88),'05',(149,136,104),(43,43,38),face='Arial Black.ttf')

def fitting_marks(a):
    """Narrow ID strips in the unoccupied seams of the first atlas."""
    def stamp(key,x,y,w,h,title,plate=CHAR,ink=OFF,tracking=2):
        a.px,a.py,a.line=x,y,0
        a.add(key,make_label(w,h,plate,ink,title,track=tracking),wear=.016,grain=2.)
    stamp('fit3x',8,3518,246,36,'AER    MX / 3  X',CHAR,LITE,4)
    stamp('fitCan',270,3518,241,36,'COVE   /   07',CHAR,DUST,4)
    stamp('fitLamp',527,3518,219,36,'BEAM   L-4',CHAR,LITE,4)
    stamp('fitLock',762,3518,204,36,'LOCK    >',(48,49,46),(194,146,69),3)
    stamp('fitCanID',3136,3185,373,27,'R - 5318      /      COASTAL   FORCE',BLK,DUST,4)
    stamp('fitEye',3525,3185,253,27,'–      0      +',CHAR,OFF,7)
    stamp('fitQD',3794,3185,93,27,'QD',(81,84,66),OFF,1)
    stamp('fitIndex',8,4055,219,27,'1    2    3    4',CHAR,DUST,3)
    stamp('fitArc',243,4055,239,27,'3 X   /   24',CHAR,OFF,5)
    stamp('fitSwitch',498,4055,229,27,'O    /    I    /    II',CHAR,OFF,4)
    stamp('fitCoast',1165,4055,411,27,'S P E C T R A      ///      05 - D',CHAR,DUST,3)

def night_marks(a):
    # Existing UV islands remain fixed. Short marks fit in the unoccupied
    # channels above the watch, keeping a full gutter at each edge.
    for key,x,y,w,h,title in [
        ('nvMain',2850,3402,247,28,'TERN     N-2'),
        ('nvID',3552,3148,334,21,'NIGHT   OPTICS     /     197-04'),
        ('nvEye',1648,3406,292,24,'-  2     1     0     1     2  +'),
        ('nvUnit',1958,3408,277,22,'VIS     /      DUAL    TUBE'),
        ('nvIR',1132,3412,138,18,'IR    -    04'),
        ('nvLamp',984,3528,261,27,'GAIN     -     +')]:
        a.px,a.py,a.line=x,y,0
        a.add(key,make_label(w,h,BLK if key!='nvMain' else CHAR,DUST,title,track=4),wear=.007,grain=1.6)
    a.px,a.py,a.line=2825,3676,0
    a.add('nvPart',serial_patch(126,84,'N2',DUST,CHAR,seed=8).transpose(Image.Transpose.ROTATE_90),wear=.014,grain=1.7)

def support_marks(a):
    # Narrow unused bands in the shared atlas, preserving existing UV islands.
    olive=(83,86,68)
    lime=(173,190,126)
    tape=(221,218,191)
    amber=(190,116,43)
    rust=(108,59,32)
    for key,x,y,w,h,body,ink,title,n in [
        ('fsSmoke',1593,4060,318,27,tape,(49,54,49),'S M O K E   /   W H I T E',1),
        ('fsLark',1928,4065,154,22,CHAR,OFF,'LARK   S-4',4),
        ('fsPack',2099,4065,246,22,(40,40,37),OFF,'C A R R I C K',1),
        ('fsPackTag',2362,4068,267,19,amber,BLK,'C O A S T A L      /      04',3),
        ('fsUnit',2646,4068,190,19,CHAR,DUST,'FIELD   GROUP   104',3),
        ('fsLot',2927,3918,289,19,olive,tape,'LOT   31    -    489    /    0271',3),
        ('fsRim',3232,3918,141,19,olive,tape,'W H I T E',4),
        ('fsShell',1833,3192,207,21,CHAR,LITE,'CARRICK     P-2',4),
        ('fsLink',2057,3192,112,21,BLK,lime,'LINK',3),
        ('fsModel',2186,3192,129,21,CHAR,DUST,'K   /   4',3),
        ('fsCoast',2332,3196,257,17,(76,77,64),DUST,'COASTAL   FORCE    /    401 - B',3),
        ('fsCaution',1777,3298,239,19,BLK,amber,'FIELD     PACK    /   9417',4),
        ('fsDeploy',1451,3661,189,19,CHAR,tape,'BLAST   PACK',4),
        ('fsScreen',749,4070,205,17,(42,55,47),(202,187,136),'P 2     /      C A R R I C K',1),
        ('fsAct',971,4070,154,17,rust,LITE,'C A R R I C K',2),
        ('fsRead',1287,3413,245,16,BLK,LITE,'UNIT   18    /   W - 63',3),
    ]:
        a.px,a.py,a.line=x,y,0
        a.add(key,make_label(w,h,body,ink,title,track=n),wear=.014,grain=2.3)
    # Large ID patch with a stylized shorebird. Printed on the cap.
    a.px,a.py,a.line=3970,3208,0
    im=Image.new('RGB',(354,327),tape)
    d=ImageDraw.Draw(im)
    d.ellipse((26,13,327,314),outline=CHAR,width=7)
    d.ellipse((42,29,311,298),outline=CHAR,width=2)
    d.polygon([(76,103),(152,125),(176,154),(211,117),(278,106),(238,143),(193,159),
               (184,182),(164,178),(149,151),(113,140)],fill=CHAR)
    d.line([(97,182),(146,182)],fill=CHAR,width=5)
    d.line([(203,182),(252,182)],fill=CHAR,width=5)
    lettering(d,(107,195,245,231),'L A R K',CHAR,tracking=4)
    d.line([(135,242),(216,242)],fill=CHAR,width=4)
    for x in (132,164,196):d.rectangle((x,79,x+23,89),fill=(83,95,95))
    a.add('fsBird',im.resize((118,109),Image.Resampling.LANCZOS),wear=.017,grain=2.1)

def atlas():
    a=Atlas()
    def tag(key,sz,text,bg=CHAR,fg=OFF,**kw):
        a.add(key,make_label(*sz,bg,fg,text,**kw))
    def code(key,sz,text,bg=BLK,fg=DUST):
        a.add(key,serial_patch(*sz,text,fg,bg,seed=sum(map(ord,key))))
    code('carbine',(288,102),'KR - 04')
    code('dmr',(288,102),'M / D82')
    code('smg',(288,102),'VELA 9')
    code('pistol',(288,102),'P 45')
    code('tube',(288,102),'AT - 02',KHAKI,BLK)
    code('lmg',(288,102),'A  /  L6')
    code('glass',(240,96),'RX / 1')
    code('ir',(240,96),'A4 - IR',DUST,BLK)
    a.add('danger',danger(248,100),.018)
    a.add('head',eagle(160,134))
    a.add('blackhead',eagle(160,134,(66,61,51),(35,33,30)))
    a.add('tanhead',eagle(160,134,KHAKI,BLK))
    for j in range(4):a.add('btn'+str(j),pwr(88,88,j),.048)
    a.add('dir',arrow(160,53,CHAR,OFF))
    a.add('dirRed',arrow(160,53,CHAR,RED))
    a.add('dial',gauge(780,62))
    tag('IR',(245,64),'IR   /   LUX   04',KHAKI,BLK)
    tag('optic',(373,74),'AER    RX / 1',CHAR,LITE,track=7)
    tag('optic2',(306,58),'AER    RX / 1',(109,93,68),(52,46,39),track=6)
    tag('noStep',(243,52),'DO NOT PAINT',CHAR,DUST,track=5)
    tag('uid',(260,64),'AG - 037428',BLK,LITE)
    tag('kestrel',(460,84),'KESTREL   R4',(55,54,49),DUST,track=5)
    tag('marlin',(445,74),'MARLIN    D82',(95,91,67),(40,38,33),track=3)
    tag('vela',(320,88),'VELA / 9',(41,43,43),OFF,track=3)
    tag('side',(370,72),'P - 45   /  TAC',CHAR,DUST)
    tag('sable',(490,86),'SABLE     AT',(81,84,66),OFF,track=6)
    tag('atlas',(330,81),'ATLAS    L6',CHAR,DUST,track=3)
    tag('charge',(256,67),'CHG. / 3B',DUST,BLK)
    tag('fire',(142,63),'FIRE',CHAR,RED)
    tag('safe',(154,63),'SAFE',CHAR,DUST)
    tag('auto',(171,63),'AUTO',CHAR,OFF)
    tag('caution',(294,56),'CAUTION',RED,LITE,track=7)
    tag('range',(280,58),'4 x   /   32',CHAR,LITE)
    tag('glove',(384,96),'RIDGE     //  03',(71,67,56),(149,137,108),track=4)
    tag('tab',(180,68),'H 3',(100,81,58),BLK,track=8)
    tag('hold',(250,52),'HOLD    >',(58,57,51),LITE)
    tag('zoom',(324,67),'1   2   3   4    6',(40,40,40),OFF)
    tag('mag01',(128,88),'01',(132,116,85),(49,47,38),face='Arial Black.ttf')
    tag('mag02',(128,88),'02',(132,116,85),(49,47,38),face='Arial Black.ttf')
    tag('mag03',(128,88),'03',(132,116,85),(49,47,38),face='Arial Black.ttf')
    tag('serial2',(385,53),'BATCH  /  2114 - K4    L',BLK,OFF,track=5)
    tag('scopeID',(278,51),'M / E    8.2',CHAR,LITE)
    tag('top',(265,54),'THIS SIDE UP',(68,67,51),DUST)
    tag('clip',(263,66),'04  /  LIFT',DUST,BLK)
    tag('pressure',(426,108),['OPTICAL   CONTROL','D-041      -    SEC.2'],(164,150,106),BLK)
    tag('stripes',(617,96),'////    ////    ////    ////',(64,62,54),(178,152,98))
    tag('long',(573,102),['T A C T I C A L    S Y S T E M S','     COASTAL FORCE      03   '],(36,37,35),(140,134,115))
    a.add('watch',timepiece(),wear=0.,grain=1.5)
    a.add('lens',lens(),wear=0.,grain=.32)
    # Fill the reserved patch area to the left of the dial and lens.
    green=(63,70,53);orange=(192,105,47);olive=(86,89,66);sand=(199,182,132)
    a.px,a.py,a.line=8,3572,0
    tag('resupply',(698,97),'RAPID   RESUPPLY',green,LITE,track=6)
    tag('cache',(338,95),'DROP   /   04',green,sand,track=3)
    tag('tac',(358,106),['FIELD   KIT','P/N     A-203'],CHAR,OFF)
    tag('pull',(192,73),'PULL',orange,BLK,track=6)
    tag('secure',(512,82),'LIFT   FROM    HERE',green,sand,track=4)
    code('supplyID',(311,98),'EX / 4112',OFF,CHAR)
    a.add('badge',eagle(149,103,green,sand))
    assert a.px<2912
    a.px,a.py,a.line=8,3697,0
    tag('cal9',(320,103),'9  x  19',(56,80,83),LITE,track=2)
    tag('cal556',(320,103),'5.56',(80,84,63),LITE,track=3)
    tag('cal762',(320,103),'7.62',(115,91,64),LITE,track=3)
    tag('calAT',(338,103),'AT  /  04',olive,sand,track=2)
    tag('frag',(344,93),'FRAG    03',olive,sand,track=4)
    tag('load',(291,96),'R-50  /  K4',CHAR,OFF)
    tag('revive',(416,102),'REVIVE',(47,72,74),LITE,track=7)
    tag('kit',(339,101),'TRAUMA',(134,46,34),OFF,track=6)
    assert a.px<2912
    a.px,a.py,a.line=8,3822,0
    tag('armor',(654,113),'STRIKE   FACE',(38,38,38),(217,207,166),track=10)
    tag('armor2',(475,113),['CERAMIC  |  LEVEL  IV','SR    -    041913'],BLK,SILVER,track=4)
    tag('med',(434,92),'FIELD    KIT',(140,54,39),OFF,track=3)
    tag('radio',(312,106),'CH   04',(48,78,65),(189,221,157),face='Andale Mono.ttf')
    tag('dual',(332,91),'8 x  36',CHAR,OFF,track=2)
    tag('plate',(427,98),'S T R I K E',CHAR,SAND,track=4)
    assert a.px<2912
    a.px,a.py,a.line=8,3953,0
    tag('tow',(352,86),'HOOK    /    L',CHAR,OFF)
    tag('towR',(352,86),'HOOK    /    R',CHAR,OFF)
    tag('pulltab',(405,101),'L I F T',(160,95,36),OFF,track=5)
    tag('beacon',(412,85),'B E A C O N',CHAR,OFF)
    tag('freq',(353,91),'V H F    2',CHAR,OFF)
    tag('jump',(414,96),'A I R    0 3',CHAR,SAND)
    tag('warning',(459,99),'T E N S I O N',orange,BLK)
    tag('retention',(494,104),'S T A T I C   /   4',olive,BLK)
    specialist(a)
    fitting_marks(a)
    night_marks(a)
    support_marks(a)
    a.save()
    return a.patches

def load():
    if not (CACHE/'atlas.json').exists():return atlas()
    return json.loads((CACHE/'atlas.json').read_text())
if __name__=='__main__':atlas()
