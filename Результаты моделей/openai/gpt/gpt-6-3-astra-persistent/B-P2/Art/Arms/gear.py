"""Original field gear and loot. Project local axes, cm. The supply case rests on z=0."""
from hands import *
from dmr import glass_face
from launcher import launcher_pod
from previews import bake,product
import argparse

CASE=M((71,77,59),.647,.182,'paint',.793,.211)
RIB=M((82,88,68),.618,.217,'paint',.719,.224)
TRIM=M((57,61,51),.586,.314,'cast',.721,.233)
BOTTOM=M((42,45,41),.737,.082,'grip',.748,.157)
ORANGE=M((198,114,52),.588,.243,'paint',.792,.175)
GOLD=M((194,159,92),.589,.364,'paint',.736,.185)
DRAB=M((93,97,74),.694,.154,'paint',.766,.164)
SEAL=M((49,53,49),.715,.057,'poly',.768,.141)
BLOOD=M((151,52,39),.824,.016,'nylon',.848,.11)
MILK=M((209,205,186),.861,.021,'cord',.81,.12)
MOSS=M((94,97,72),.828,.017,'cord',.739,.104)
SEA=M((56,87,86),.789,.036,'nylon',.813,.094)
FOAM=M((53,54,50),.871,.009,'grip',.826,.177)
CERAMIC=M((46,47,45),.682,.059,'nylon',.762,.172)
BRAKE=M((128,103,71),.565,.399,'steel',.682,.22)
COVER=M((76,76,63),.799,.041,'nylon',.817,.13)

def cross_mark(g,p,span,normal=Z,col=MILK):
    # White dressing icon, colored field.
    a,b,c=orient(normal)
    with g.group(at=p,axes=(b,c,a)):
        box(g,(0,0,.019),(span,span*.312,.047),col)
        box(g,(0,0,.036),(span*.312,span,.052),col)

def crate_handle(g,mid,width=20.,depth=1.6):
    with g.group(at=mid):
        for s in (-1,1):
            box(g,(s*(width*.5+1.23),-.528,1.273),(3.921,2.526,5.873),TRIM,b=.368,r=.778,axis='y',steps=2)
            cyl(g,'x',(s*(width*.5+.624),-1.773,1.482),1.187,4.234,BLACK,b=.173,n=14)
            screw(g,NY,(s*(width*.5+1.189),-1.806,3.349),r=.494,m=IRON,kind='hex',out=.209)
        w=width*.5
        hose(g,[(-w+1.397,-1.929,1.552),(-w+1.397,-2.416,-1.66),(-w+2.464,-2.552,-3.471),(w-2.464,-2.552,-3.471),(w-1.397,-2.416,-1.66),(w-1.397,-1.929,1.552)],.849,GUN,n=8,steps=1)
        cyl(g,'x',(0,-2.571,-3.47),1.177,width-5.984,RUBBER,b=.188,n=14)
        if not g.low:
            for j in range(5):cyl(g,'x',((j-2)*(width-7.562)/5.,-2.571,-3.471),1.224,1.381,DULL,b=.135,n=10)

def crate_base(g):
    # Hollow rotomolded shell and dark interior tray.
    box(g,(0,0,2.046),(96.235,44.678,4.092),TRIM,b=.782,r=3.482,axis='z',steps=2)
    box(g,(0,0,10.784),(94.477,41.117,17.796),BOTTOM,b=.464,r=2.893,steps=2)
    frame(g,'z',(0,0,15.419),96.804,43.667,25.979,3.891,2.446,CASE,TRIM,b=.394,steps=3)
    frame(g,'z',(0,0,27.133),98.179,44.978,3.657,3.514,3.129,RIB,TRIM,b=.476,steps=3)
    frame(g,'z',(0,0,28.867),98.193,44.981,.504,3.519,2.998,RUBBER,RUBBER,b=.091,steps=3)
    box(g,(0,0,19.443),(92.138,39.113,2.182),FOAM,b=.273,r=1.894,steps=2)
    for s in (-1,1):
        for sy in (-1,1):
            box(g,(43.738*s,18.112*sy,3.212),(12.439,10.419,6.422),BOTTOM,b=.618,r=1.817,steps=2)
            box(g,(45.493*s,18.949*sy,15.399),(7.973,8.231,22.017),TRIM,b=.571,r=1.903,steps=2)
        box(g,(49.118*s,0,15.855),(1.142,28.574,16.527),TRIM,b=.321,r=2.172,axis='x',steps=2)
        with g.group(at=(s*47.911,0,14.379),rot=(0,s*90,0)):crate_handle(g,O,19.479)
        box(g,(44.171*s,0,22.089),(3.181,36.474,6.649),FOAM,b=.209,r=.633,steps=2)
        box(g,(0,17.873*s,21.967),(84.677,2.899,6.161),FOAM,b=.211,r=.523,steps=2)
        for xx in (18.113,39.721):
            for sy in (-1,1):
                xr=xx*s
                p=[(xr-2.846,3.799),(xr+2.846,3.799),(xr+1.709,19.266),(xr+2.559,26.111),(xr-2.559,26.111),(xr-1.709,19.266)]
                profile(g,'y',p,min(21.508*sy,23.023*sy),max(21.508*sy,23.023*sy),RIB,b=.224)
        # Recessed catch under the moving front latch
        box(g,(29.535*s,-22.157,18.112),(10.733,1.583,13.114),TRIM,b=.287,r=.884,axis='y',steps=2)
        box(g,(29.535*s,-23.002,18.247),(7.593,.828,9.117),BLACK,b=.218,r=.68,axis='y',steps=2)
        box(g,(29.535*s,-23.522,17.439),(5.722,.927,2.677),GUN,b=.162)
        if not g.low:
            for sy in (-1,1):screw(g,NY,(s*29.535+sy*4.371,-22.987,13.233),r=.501,m=STEEL,kind='hex',out=.133)
            for x1 in (18.262,39.736):
                for sy in (-1,1):
                    box(g,(s*x1,sy*23.033,16.734),(1.317,.197,13.31),TRIM,b=.067,r=.594,axis='y',steps=2)
                    screw(g,mul(Y,sy),(s*x1,sy*23.054,6.547),r=.552,m=STEEL,kind='hex',out=.177)
        for xj in (-1,1):cyl(g,'x',(s*29.474+xj*6.034,23.295,28.807),1.492,4.177,GUN,b=.183,n=14)
        box(g,(29.474*s,21.818,26.638),(16.996,2.549,3.541),TRIM,b=.271)
        if not g.low:
            for q in range(7):
                box(g,(43.152*s,(q-3)*4.227,24.279),(4.209,2.683,2.877),FOAM,b=.243,r=.312,axis='z',steps=1)
            for q in range(9):box(g,((q-4)*9.336,s*17.273,23.117),(4.351,3.863,5.218),FOAM,b=.241,r=.263,axis='z',steps=1)
    box(g,(0,-21.919,15.788),(30.588,.842,17.648),CASE,b=.289,r=1.292,axis='y',steps=2)
    box(g,(0,-22.394,13.066),(26.173,.392,10.871),TRIM,b=.134,r=.864,axis='y',steps=2)
    crate_handle(g,(0,-21.732,13.211),19.333)
    mark(g,'cache',(0,-22.363,21.489),16.757,4.116)
    mark(g,'supplyID',(-29.957,-21.869,7.335),12.744,4.074)
    mark(g,'secure',(30.22,-21.868,7.428),14.399,2.311)
    mark(g,'resupply',(0,21.886,16.222),29.147,4.274,'r')
    if not g.low:
        for j in range(5):
            box(g,((j-2)*15.112,0,20.402),(13.987,31.814,.623),FOAM.tint(.964),b=.174,r=.637,steps=2)
        for s in (-1,1):
            for sy in (-1,1):
                box(g,(s*43.91,23.372*sy,7.177),(6.444,.478,3.049),ORANGE,b=.136,r=.593,axis='y',steps=2)
                box(g,(s*43.921,23.368*sy,22.173),(5.973,.593,1.497),BOTTOM,b=.172)

def crate_lid(g):
    box(g,(0,0,30.681),(98.968,45.643,3.521),TRIM,b=.524,r=3.714)
    box(g,(0,0,32.611),(97.232,44.363,3.879),CASE,b=.657,r=3.216)
    frame(g,'z',(0,0,29.073),96.223,43.974,1.044,3.713,2.348,BLACK,b=.193,steps=3)
    box(g,(0,0,29.076),(90.589,38.419,1.869),FOAM,b=.311,r=2.744,steps=2)
    if not g.low:
        for j in range(7):
            box(g,((j-3)*12.739,0,28.328),(11.837,35.248,1.854),FOAM.tint(.876 if j%2 else 1.),b=.551,r=1.337,steps=1)
    for s in (-1,1):
        for xx in (17.864,39.398):
            box(g,(s*xx,0,34.438),(5.637,43.777,1.657),RIB,b=.379,r=.888)
            box(g,(s*xx,0,35.202),(2.916,39.223,.547),TRIM,b=.196,r=.889)
        box(g,(s*29.476,22.632,30.469),(8.362,2.961,3.278),TRIM,b=.244)
        cyl(g,'x',(s*29.476,23.295,28.807),1.613,7.524,BLACK,b=.163,n=14)
        # Orange latches hang down over the front catch in the closed pose.
        box(g,(s*29.535,-22.672,30.147),(11.147,2.743,5.272),TRIM,b=.342,r=.834,axis='y',steps=2)
        cyl(g,'x',(s*29.535,-24.213,28.937),1.359,9.661,BLACK,b=.163,n=14)
        box(g,(s*29.535,-24.164,24.133),(7.862,1.83,10.697),ORANGE,b=.334,r=1.116,axis='y',steps=2)
        box(g,(s*29.535,-25.15,20.327),(8.174,1.117,2.743),ORANGE,b=.276,r=.448,axis='y')
        mark(g,'pull',(s*29.535,-25.111,24.963),5.511,2.014)
        if not g.low:
            for sx in (-1,1):
                screw(g,NY,(s*29.535+sx*3.764,-24.128,31.194),r=.496,m=STEEL,kind='torx')
                box(g,(s*29.535+sx*3.375,-25.144,24.503),(.724,.374,6.533),GOLD,b=.131)
            for j in range(3):box(g,(s*29.535,-25.711,19.626+j*.61),(6.153,.36,.288),TRIM,b=.087)
        for sy in (-1,1):
            box(g,(s*44.357,sy*18.432,32.793),(9.728,9.347,5.673),BOTTOM,b=.547,r=1.648,steps=2)
            box(g,(s*46.037,sy*13.692,34.729),(4.628,8.223,1.397),TRIM,b=.198,r=.691,steps=2)
    box(g,(0,0,34.394),(30.712,34.313,.664),CASE,b=.245,r=1.987)
    mark(g,'resupply',(0,0,34.773),27.669,4.113,'top',rot=-90)
    mark(g,'badge',(0,8.697,34.768),11.686,8.121,'top',rot=-90)
    mark(g,'supplyID',(0,-8.843,34.776),15.532,4.917,'top',rot=-90)
    for s in (-1,1):
        box(g,(29.261*s,0,34.652),(13.672,29.127,.613),TRIM,b=.197,r=1.269)
        box(g,(29.261*s,0,34.972),(9.637,25.436,.384),CASE,b=.113,r=.931,steps=2)
        mark(g,'dir',(29.261*s,0,35.184),17.933,5.419,'top',rot=180,m=WHITE.tint(.769))
        box(g,(0,19.274*s,34.761),(27.696,1.816,.864),ORANGE,b=.186,r=.441,steps=2)
        if not g.low:
            for sy in (-1,1):
                screw(g,Z,(s*44.232,sy*18.354,35.659),r=.586,m=STEEL,kind='hex',out=.171)

def make_crate(samples=36):
    for low in (False,True):
        suffix='Low' if low else ''
        base=Mesh('ArmCrate'+suffix,low);lid=Mesh('ArmCrateLid'+suffix,low)
        crate_base(base);crate_lid(lid)
        for g in (base,lid):
            d=g.data()
            if samples:bake([d],samples=12 if low else samples,radius=10.4,strength=.38)
            if not low:d=distress(d,seed=13,density=.087)
            write(g.name,d)
            print(g.name,len(d[0]),len(d[1]),flush=True)
def crate_preview():
    pivot=(0,23.5,29.)
    d=read('ArmCrate');lid=read('ArmCrateLid')
    product(merge([d,lid]),'crate',target=(0,0,16),distance=215.,rot=(-28,68,0),size=(1200,733),aa=2)
    product(merge([d,transform(lid,rot=(0,0,104),pivot=pivot)]),'open',target=(0,0,28),distance=220.,rot=(-23,65,0),size=(1120,778),aa=2)



def ammo_case(g,kind):
    w,d,h,field,accent,key={
        '9':(16.429,8.739,5.494,SEA,SEA.tint(1.335),'cal9'),
        '556':(21.79,11.337,8.681,DRAB,GOLD,'cal556'),
        '762':(24.863,13.416,10.227,BROWN,ORANGE,'cal762'),
        '12':(20.913,12.784,9.151,M((126,57,44),.68,.23,'paint'),GOLD,'cal12'),
        '338':(26.921,12.426,8.514,M((72,85,68),.66,.23,'paint'),KHAKI,'cal338')
    }[kind]
    box(g,(0,0,-.377),(w-.617,d-.632,h-.754),field,b=.298,r=.573,steps=2)
    box(g,(0,0,h*.5-1.176),(w-.246,d-.236,.549),TRIM,b=.122)
    box(g,(0,0,h*.5-.544),(w,d,1.087),field.tint(1.084),b=.207,r=.676,steps=2)
    for s in (-1,1):
        box(g,(w*.359*s,0,.033),(w*.073,d+.086,h+.111),TRIM,b=.147,r=.363,axis='x',steps=2)
        box(g,(w*.359*s,0,h*.5+.064),(w*.088,d-.659,.179),accent,b=.067)
        box(g,(w*.355*s,-d*.494,-.073),(w*.108,.483,h*.55),GUN,b=.119)
        box(g,(w*.355*s,-d*.505-.235,-.268),(w*.078,.289,h*.321),accent,b=.077)
        cyl(g,'x',(w*.355*s,-d*.5-.392,h*.101),.174,w*.092,IRON,n=8)
        box(g,(w*.355*s,-d*.5-.436,-h*.147),(w*.071,.175,h*.087),TRIM,b=.039)
        box(g,(w*.468*s,0,h*.5+.047),(w*.038,d*.811,.197),field.tint(.917),b=.063)
        if kind!='9':
            box(g,(w*.483*s,0,-.17),(.591,d*.58,h*.527),TRIM,b=.122)
            cyl(g,'y',(s*w*.49,.017,.217),.425,d*.426,GUN,b=.071,n=12)
    mark(g,key,(0,0,h*.5+.045),w*.524,h*.412,'top',rot=-90)
    mark(g,key,(-w*.058,-d*.5+.276,-.578),w*.376,h*.29)
    mark(g,'load',(w*.019,d*.5-.277,-.562),w*.477,h*.416,'r')
    if kind!='9':
        mark(g,'supplyID',(-.069,d*.297,h*.5+.043),w*.34,h*.196,'top',rot=-90)
        box(g,(-.031,-d*.318,h*.5+.099),(w*.387,.872,.25),TRIM,b=.081)
        for s in (-1,1):box(g,(s*w*.195,-d*.317,h*.5+.143),(.761,1.007,.267),GUN,b=.076)
def ammo_pod(g):
    g.low=True
    with g.group(at=(-42.843,0,.873)):launcher_pod(g)
    g.low=False
    box(g,(2.671,-5.368,1.077),(8.929,.546,3.664),TRIM,b=.121,r=.254,axis='y')
    mark(g,'calAT',(2.671,-5.667,1.072),7.796,2.526)

def frag(g):
    # Sealed training shell with a matte lever and exposed pull loop, visual details only.
    with g.group(at=(0,0,-.924)):
        profile1=[(-3.376,0),(-3.376,.866),(-3.213,1.442),(-2.844,2.155),(-2.289,2.681),(-1.543,3.061),(-.727,3.239),(.014,3.253),(.913,3.131),(1.664,2.86),(2.347,2.387),(2.915,1.697),(3.114,1.12),(3.114,0)]
        path=spline(profile1[1:-1],steps=2)
        n=27
        rings=[[(r*cos(j*tau/n),r*sin(j*tau/n),z) for j in range(n)] for z,r in path]
        tex=[[uv(DRAB,(j/n-.5)*20.4,z) for j in range(n+1)] for z,r in path]
        ribbon(g,rings,DRAB,tex=tex,caps=True)
        def radius(z):
            j=next((k for k in range(len(path)-1) if path[k][0]<=z<path[k+1][0]),0)
            return mix(path[j][1],path[j+1][1],(z-path[j][0])/max(.001,path[j+1][0]-path[j][0]))
        tube(g,'z',(0,0,-.258),3.291,3.104,.124,CASE,b=.04,n=26)
        lathe(g,'z',O,[(.751,3.212),(.896,3.182),(1.233,3.052)],GOLD,n=24)
        cyl(g,'z',(0,0,3.206),1.312,.586,TRIM,b=.101,n=10,smooth=False)
        box(g,(0,0,3.972),(2.73,1.879,1.382),PANEL_LEVER,b=.146,r=.278,axis='y')
        p=[(-1.341,4.479),(-1.181,4.911),(1.476,4.894),(3.394,2.419),(3.856,-1.521),(3.361,-1.924),(2.981,2.325),(1.054,4.448)]
        profile(g,'y',p,-.686,.686,STEEL,b=.076,r=.115,steps=2)
        cyl(g,'y',(-.763,0,4.061),.297,2.327,IRON,b=.067,n=12)
        with g.group(at=(-1.879,-1.953,3.59),rot=(0,12,16)):
            tube(g,'y',O,1.388,1.227,.195,IRON,b=.053,n=26)
        beam(g,(-.763,-1.13,4.061),(-.768,-1.873,4.322),.099,IRON,n=9)
        u0,v0,u1,v1=MARK['frag']
        for j in range(8):
            a,b=j/8,(j+1)/8
            pts=[];ns=[];uvs=[]
            for t,z,q in ((a,-1.226,v1),(b,-1.226,v1),(b,-.521,v0),(a,-.521,v0)):
                angle=-pi*.5-(t-.5)*.937;r=radius(z)+.055
                pts.append((r*cos(angle),r*sin(angle),z))
                ns.append(unit((cos(angle),sin(angle),z*.241)))
                uvs.append((mix(u0,u1,t),q))
            g.face(pts,ns,WHITE,uvs)
        box(g,(.014,0,4.913),(1.924,.377,.071),GOLD,b=.021)
PANEL_LEVER=M((54,58,54),.524,.438,'cast',.736,.19)

def medical(g,revive=False):
    w,h,d=(17.616,10.243,4.522) if revive else (14.634,8.521,5.746)
    main=SEA if revive else BLOOD;edge=MOSS if revive else BLOOD.tint(.763)
    box(g,O,(w,h,d),main,b=.556,r=1.592,axis='x',steps=4)
    for s in (-1,1):
        box(g,(s*w*.417,0,.051),(1.487,h+.247,d+.199),edge,b=.147,r=1.448,axis='x')
        box(g,(0,s*(h*.5-.104),.473),(w*.869,.491,1.128),edge,b=.126,r=.294,axis='y')
        box(g,(0,s*(h*.5+.103),.518),(w*.788,.236,.317),TRIM,b=.067)
        for j in range(13):
            box(g,((j-6)*w*.057,s*(h*.5+.242),.526),(.356,.176,.413),DULL,b=.047)
    box(g,(0,0,d*.5),(w*.778,h*.784,.293),main.tint(.946),b=.106,r=.591,steps=2)
    if revive:
        for s in (-1,1):
            box(g,(s*w*.337,0,.122),(1.451,h+.443,d+.533),SEA.tint(1.42),b=.117,r=1.692,axis='x')
            box(g,(s*w*.337,-h*.5-.274,.184),(1.818,.576,1.397),BLACK,b=.173)
        mark(g,'revive',(.116,1.427,d*.5+.187),9.489,2.29,'top',rot=-90)
        mark(g,'supplyID',(.059,-1.717,d*.5+.187),6.283,1.956,'top',rot=-90)
        box(g,(7.783,-2.671,.265),(4.793,1.914,.638),ORANGE,b=.196)
        for j in range(2):
            cyl(g,'x',(-8.191,1.784+j*1.438,0),.658,2.219,IRON,b=.091,n=10)
            cyl(g,'x',(-9.127,1.784+j*1.438,0),.681,.627,SEA,b=.117,n=12)
    else:
        box(g,(3.874,0,.013),(1.279,h+.328,d+.387),MILK,b=.151,r=1.711,axis='x')
        cross_mark(g,(-2.861,.854,d*.5+.203),3.804,col=MILK)
        mark(g,'kit',(.069,-1.997,d*.5+.181),5.642,1.291,'top',rot=-90)
        mark(g,'med',(.044,-h*.5-.171,-.767),6.66,1.236)
        box(g,(-w*.499,-1.547,.167),(1.211,3.173,1.264),MILK,b=.186,r=.491,axis='x')
    for s in (-1,1):
        box(g,(s*w*.274,h*.5+.12,.167),(1.272,.541,1.668),GUN,b=.107)
        box(g,(s*w*.326,h*.5+.454,-.343),(2.412,.306,.757),edge,b=.128)
    thread(g,[(-w*.344,h*.312,d*.5+.179),(w*.344,h*.312,d*.5+.179)],STITCH,r=.042,step=.451)

def plate(g):
    # Curved standalone ceramic insert with clipped upper shoulders and printed face.
    w=12.119
    def arc(y):return .759-.00943*y*y
    def limits(y):return (-15.43+max(0,abs(y)-10.232),15.43-max(0,abs(y)-7.224)*1.198)
    edgepath=[]
    for j in range(25):
        y=mix(-w,w,j/24);a,b=limits(y);edgepath.append((b,y))
    for j in range(25):
        y=mix(w,-w,j/24);a,b=limits(y);edgepath.append((a,y))
    sections=[]
    for z,scale,mat in ((-1.23,.971,TRIM),(-.914,1.,BOTTOM),(.856,1.,TRIM),(1.22,.971,None)):
        sections.append((z,[(x*scale,y*scale) for x,y in edgepath],mat))
    # Curved side walls and narrow bevels
    for level in range(3):
        z0,p0,m=sections[level];z1,p1,_=sections[level+1]
        for j in range(len(p0)):
            k=(j+1)%len(p0)
            q=[(x,y,z+arc(y)) for ((x,y),z) in ((p0[j],z0),(p0[k],z0),(p1[k],z1),(p1[j],z1))]
            n=unit(cross(sub(q[1],q[0]),sub(q[3],q[0])))
            g.face(q,n,m)
    for s in (-1,1):
        z=1.22 if s==1 else -1.23
        for j in range(24):
            y0=mix(-w,w,j/24);y1=mix(-w,w,(j+1)/24)
            a,b=limits(y0);c,d=limits(y1)
            p0=[(a,y0),(b,y0),(d,y1),(c,y1)]
            q=[(.971*x,.971*y,z+arc(.971*y)) for x,y in p0]
            normals=[mul(unit((0,.01886*y,1.)),s) for x,y,z in q]
            g.face(q,normals,CERAMIC,uvs=[uv(CERAMIC,x*.431,y*.526) for x,y in p0])
    def sticker(key,x,y,width,height,m=WHITE):
        x0,y0,x1,y1=MARK[key]
        steps=max(3,round(width))
        for j in range(steps):
            a,b=j/steps,(j+1)/steps
            q=[(x+t*height,y+(k-.5)*width,1.254+arc(y+(k-.5)*width)) for t,k in ((-.5,a),(-.5,b),(.5,b),(.5,a))]
            tex=[(mix(x0,x1,a),y1),(mix(x0,x1,b),y1),(mix(x0,x1,b),y0),(mix(x0,x1,a),y0)]
            g.face(q,[unit((0,.01886*y,1.)) for x,y,z in q],m,tex)
    sticker('armor',4.314,0,15.747,2.533)
    sticker('armor2',.611,0,10.069,2.431)
    sticker('supplyID',-8.896,0,10.833,3.436,m=WHITE.tint(.844))
    sticker('badge',9.876,0,5.359,3.714)
    for s in (-1,1):
        a,b=9.551*s,10.713*s
        q=[(x,y,1.248+arc(y)) for x,y in ((-12,a),(-12,b),(9.347,b),(9.347,a))]
        g.face(q,unit((0,.01886*a,1.)),TRIM)

def radio(g):
    # Radio rests flat. Controls and antenna point forward.
    box(g,(-4.419,0,-.091),(16.573,6.574,4.937),DULL,b=.314,r=.753)
    box(g,(-10.479,0,-.014),(4.894,6.737,4.972),RUBBER,b=.311,r=.714,axis='x')
    box(g,(-1.033,0,.168),(10.791,6.842,4.771),BLACK,b=.377,r=.804,axis='x')
    for s in (-1,1):
        for j in range(6):box(g,(-11.63+j*1.079,3.268*s,.111),(.471,.306,3.172),RUBBER,b=.113)
    box(g,(-.171,0,2.532),(3.611,5.804,.417),GUN,b=.149,r=.341)
    mark(g,'radio',(-.211,.023,2.764),4.97,1.696,'top',m=WHITE._replace(glow=.376))
    for j in range(5):box(g,(1.981+j*.474,0,2.514),(.218,4.584,.254),DULL,b=.043)
    for i in range(3):
        for j in range(4):box(g,(-2.742-i*1.381,(j-1.5)*1.398,2.406),(.945,1.022,.484),SEA if i==0 and j==0 else GUN,b=.127)
    mark(g,'freq',(-8.912,0,2.527),4.196,1.014,'top')
    cyl(g,'x',(4.973,1.899,.313),.748,2.143,GUN,b=.135,n=14)
    cyl(g,'x',(8.41,1.899,.313),.451,7.372,RUBBER,b=.162,n=12)
    cyl(g,'x',(12.101,1.899,.313),.493,1.587,RUBBER,b=.233,n=12)
    knurl(g,'x',(4.867,-1.517,.136),1.176,1.661,GUN,n=12)
    box(g,(-3.144,-3.556,.174),(4.923,.813,1.918),TRIM,b=.159)
    box(g,(-.478,-3.482,.111),(1.747,.711,1.695),ORANGE,b=.148)
    loop(g,(-11.428,3.774,.267),rot=(0,0,0),w=2.558,h=1.776)

def binoculars(g):
    box(g,(.141,0,.432),(8.914,8.692,2.963),TRIM,b=.497,r=1.119)
    cyl(g,'x',(0,0,.712),1.452,10.967,GUN,b=.22,n=20)
    knurl(g,'x',(-2.073,0,1.527),1.948,3.247,BLACK,n=18,b=.164)
    for s in (-1,1):
        with g.group(at=(0,4.157*s,0)):
            lathe(g,'x',O,[(-6.43,0),(-6.43,2.313),(-4.426,2.316),(-3.117,3.039),(1.387,3.194),(2.978,3.457),(5.642,3.457),(5.933,3.223),(5.933,0)],DRAB,n=24)
            tube(g,'x',(-6.387,0,0),2.479,1.739,2.414,RUBBER,b=.138,n=24,inside=DARK)
            glass_face(g,-6.887,1.794,True,n=23)
            tube(g,'x',(6.451,0,0),3.611,2.953,2.321,BLACK,b=.173,n=24,inside=DARK)
            glass_face(g,6.626,2.968,False,n=23)
            for j in range(8):
                with g.group(rot=(0,0,j*45)):
                    box(g,(-.319,0,3.145),(4.017,.557,.311),TRIM,b=.095)
            cyl(g,'x',(-4.931,0,0),2.497,.689,STEEL,b=.087,n=20)
            box(g,(-.111,.083,3.112),(3.332,3.441,.638),DRAB,b=.173)
            mark(g,'dual',(-.118,.083,3.463),2.907,.853,'top')
            loop(g,(-3.212,s*3.283,.122),w=2.193,h=1.388,r=.147)

PICKUPS={
    'Ammo9':lambda g:ammo_case(g,'9'),
    'Ammo556':lambda g:ammo_case(g,'556'),
    'Ammo762':lambda g:ammo_case(g,'762'),
    'AmmoAT':ammo_pod,
    'Frag':frag,
    'Med':medical,
    'Revive':lambda g:medical(g,True),
    'Plate':plate,
    'Radio':radio,
    'Binoculars':binoculars,
}

def make_pickups(samples=36):
    for key,fn in PICKUPS.items():
        g=Mesh('Arm'+key);fn(g);d=g.data()
        if samples:bake([d],samples=samples,radius=3.1,strength=.396)
        if key not in ('Plate','Med','Revive'):d=distress(d,seed=sum(map(ord,key)),density=.093)
        write(g.name,d)
        v=d[0]['p']
        print('%s %d bounds %s to %s'%(g.name,len(d[1]),np.round(v.min(axis=0),2),np.round(v.max(axis=0),2)),flush=True)
def pickups_preview():
    from PIL import Image,ImageDraw
    from atlas import CACHE,font
    sheet=Image.new('RGB',(1400,1750),(37,42,44));drawer=ImageDraw.Draw(sheet);f=font(23)
    for j,key in enumerate(PICKUPS):
        d=read('Arm'+key)
        v=d[0]['p']
        span=np.ptp(v,axis=0)
        rot=(-38,69,0) if key not in ('Plate','Radio','Binoculars','Frag') else (-64,9,0) if key in ('Plate','Radio') else (-21,25,0)
        distance=max(span)*2.87
        if key=='AmmoAT':distance*=.811
        if key=='Plate':distance*=1.631
        if key=='Radio':distance*=1.616
        if key in ('Frag','Binoculars'):distance*=1.44
        out=product(d,'gear_check',target=O,distance=distance,rot=rot,size=(700,350),aa=2)
        x=(j%2)*700;y=(j//2)*350
        sheet.paste(out,(x,y));drawer.text((x+14,y+11),key,font=f,fill='white',stroke_width=1,stroke_fill='black')
    sheet.save(CACHE/'gear.jpg',quality=96)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--ao',type=int,default=48)
    parser.add_argument('--preview',action='store_true')
    parser.add_argument('--pickups',action='store_true')
    parser.add_argument('--crate',action='store_true')
    args=parser.parse_args()
    if args.crate or not args.pickups:
        make_crate(args.ao)
        if args.preview:crate_preview()
    if args.pickups or not args.crate:
        make_pickups(args.ao)
        if args.preview:pickups_preview()
