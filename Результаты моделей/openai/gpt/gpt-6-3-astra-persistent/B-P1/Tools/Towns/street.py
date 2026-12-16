"""Street furniture and coastal planting with shore-facing wear."""
from forge import *
from stencil import text, plate
from common import rail
from greenery import greenery, pebble, blade

def wires(g):
    g.part()
    for i in (-1,0,1):
        a=(0,i*1.117,0)
        b=(12,i*1.117,0)
        g.sag(a,b,.021 if g.near else .026,INK,.554+.089*i,
              14 if g.near else 8 if g.mid else 5,6 if g.near else 4 if g.mid else 3)
    if g.near:
        for i in range(2):
            x=3.817+i*4.631
            for j in (-1,0,1):
                y=j*1.117
                z=-4*(.554+.089*j)*(x/12)*(1-x/12)
                g.cyl((x-.069,y,z),(x+.069,y,z),.029,IRON,6)

def pole(g):
    g.part()
    count=13 if g.near else 8 if g.mid else 5
    wood=timber('72533d')
    g.cyl((0,0,-.827),(0,0,9.004),.204,wood,count,.127,smooth=False)
    g.solid((0,0,4.19),(.393,.393,9.427))
    g.box((0,0,7.987),(.181,3.126,.196),TEAK,.014)
    if not g.mid:
        return
    g.cyl((0,0,-.468),(0,0,1.043),.236,CONCRETE,count,.214)
    g.cyl((0,0,.987),(0,0,1.131),.221,IRON,count)
    for k in (-1,0,1):
        y=k*1.117
        g.cyl((0,y,8.059),(0,y,8.371),.051,STEEL,8)
        for i in range(3 if g.near else 1):
            z=8.129+i*.078
            g.cyl((0,y,z),(0,y,z+.059),.122,IVORY,8,.096)
    for s in BOTH:
        g.beam((0,s*.128,7.123),(0,s*1.082,7.974),.077,.091,IRON)
        g.box((0,s*.344,5.562),(.798,.087,.113),DARK)
    g.cyl((.344,-.202,5.267),(.344,-.202,6.211),.271,IRON,12)
    g.cyl((.344,-.202,6.209),(.344,-.202,6.274),.297,ZINC,12)
    g.cyl((.344,-.202,6.268),(.344,-.202,6.526),.079,DARK,8)
    g.cyl((0,0,8.946),(0,0,9.079),.151,IRON,count)
    if g.near:
        for z in (1.491,2.185,3.462,5.271,7.244,8.916):
            r=.214-z*.007
            g.cyl((0,0,z),(0,0,z+.059),r,DARK,count)
        # Wrapped service drop, enamel asset-number plate and transformer leads.
        g.cable([(.344,-.201,6.5),(.328,-.319,6.734),(.255,-.527,6.876),
                 (.161,-.89,7.231),(.137,-1.099,7.714),(.125,-1.113,8.229),(.011,-1.117,8.352)],.024,RUBBER,6)
        g.cable([(.373,-.203,5.328),(.408,-.34,5.038),(.351,-.473,4.926),
                 (.127,-.416,4.769),(.051,-.209,4.619),(.036,-.207,.061)],.025,INK,6)
        for i in range(3):
            g.loop((-.079,.081+i*.046,4.443),Y,.407,.026,INK,20,5)
        g.box((-.184,0,2.161),(.067,.324,.564),YELLOW,.007)
        g.sign(-.222,0,2.181,.259,.453,BLACKTOP)
        text(g,-.225,0,2.238,'N7',.103,WHITE)
        g.brand(-.225,0,2.087,.097,YELLOW)
        for k in range(5):
            g.cyl((.344,-.202,5.523+.111*k),(.344,-.202,5.557+.111*k),.285,DARK,11)
        for sign in BOTH:
            for z in (.317,.776):
                g.cyl((-.214,sign*.066,z),(-.24,sign*.066,z),.027,IRON,6)

def lamp(g):
    g.part()
    shell=aged('54635d')
    n=14 if g.near else 8 if g.mid else 5
    g.solid((0,0,2.396),(.395,.395,5.697))
    g.cyl((0,0,-.347),(0,0,.286),.327,CONCRETE,n,.273)
    g.cyl((0,0,.258),(0,0,1.421),.201,DARK,n,.166)
    g.cyl((0,0,1.364),(0,0,4.751),.139,shell,n,.089)
    g.cable([(0,0,4.619),(-.017,0,4.892),(-.114,0,5.148),(-.327,0,5.327),
             (-.667,0,5.458),(-1.207,0,5.531),(-1.692,0,5.581)],.087,shell,n)
    g.box((-1.693,0,5.539),(.949,.542,.186),INK,.064)
    g.box((-1.736,0,5.469),(.811,.44,.121),IVORY,.041)
    g.box((-1.754,0,5.398),(.677,.355,.072),GLOW.glow(3.716),.022)
    if g.mid:
        for z in (.577,1.129,1.389):
            r=.222 if z<1 else .199
            g.cyl((0,0,z),(0,0,z+.097),r,YELLOW,n)
        g.cyl((0,0,3.881),(-1.098,0,5.517),.04,STEEL,8)
        # A tapered, slightly curled pennant hangs above the footpath.
        for z in (2.653,4.246):
            g.cyl((-.068,-.101,z),(-.068,.546,z),.031,DARK,6)
        for x,s in ((-.112,1),(-.038,-1)):
            with g.frame((x,.327,2.672),yaw=0 if s>0 else 180):
                g.sign(0,0,.782,.393,1.553,fabric('276668'))
                g.sign(-.004,0,.273,.388,.429,ORANGE)
                g.brand(-.007,0,1.233,.215,WHITE)
                if g.near:
                    with g.frame((-.007,0,.781),roll=90):
                        text(g,0,0,0,'SEA',.129,WHITE,1.623)
        if g.near:
            for x in (-1.542,-1.772,-2.015):
                g.box((x,0,5.364),(.025,.356,.023),IRON,.006)
            plate(g,-.186,0,.903,'041',.196,.24)
            for i in range(6):
                a=tau*i/6
                x,y=cos(a)*.241,sin(a)*.241
                g.cyl((x,y,.279),(x,y,.314),.024,STEEL,6)

def bollard(g):
    g.part()
    n=18 if g.near else 11 if g.mid else 6
    g.solid((0,0,.41),(.49,.487,.896))
    g.box((0,0,.042),(.681,.677,.125),DARK,.043)
    g.revolved((0,0,.061),(0,0,.931),[(0,.281),(.157,.275),(.284,.184),(.764,.149),
               (.844,.26),(.918,.286),(1,.263)],[INK,IRON,DARK,YELLOW,YELLOW,YELLOW],n)
    if g.mid:
        g.cyl((0,0,.562),(0,0,.679),.181,IVORY,n,.169)
        for x,y in product(BOTH,repeat=2):
            g.cyl((x*.238,y*.238,.102),(x*.238,y*.238,.146),.037,ZINC,6)
    if g.near:
        rope=timber('85765b')
        for i in range(4):
            g.loop((0,0,.338+i*.058),Z,.21-.008*i,.034,rope,18,6)
        g.cable([(.139,.134,.486),(.123,.202,.43),(.062,.253,.336),
                 (-.033,.283,.236),(-.189,.278,.154),(-.239,.336,.021)],.033,rope,7)
        with g.frame((0,0,.933),pitch=-90):
            g.brand(0,0,0,.223,INK)

def wallstone(g,point,size,material,seed):
    """Uneven cut basalt block with offset shoulders and a chipped cap."""
    x,y,z=point
    d,w,h=size
    chamfer=.042
    outline=[(-d*.5,-w*.5+chamfer),(-d*.5+chamfer,-w*.5),(d*.5-chamfer,-w*.5),
             (d*.5,-w*.5+chamfer),(d*.5,w*.5-chamfer),(d*.5-chamfer,w*.5),
             (-d*.5+chamfer,w*.5),(-d*.5,w*.5-chamfer)]
    lower=[]
    upper=[]
    for i,(u,v) in enumerate(outline):
        lower.append((x+u,y+v,z-h*.5+.013*noise(i,seed)))
        upper.append((x+u*(.87+.111*noise(seed,i)),y+v*.965,z+h*.5-.029*noise(i,4,seed)))
    for k in range(8):
        j=(k+1)%8
        g.poly((lower[k],lower[j],upper[j],upper[k]),material.vary(seed+k,.068))
        g.poly((upper[k],upper[j],(x,y,z+h*.5)),material,Z)

def seawall(g):
    g.part()
    g.solid((0,0,.465),(.712,3.964,1.248))
    shell=rock('696760')
    g.box((0,0,.352),(.478,3.939,1.239),shell.tint(.669),grid=.675)
    if g.near:
        for row in range(4):
            widths=[.518+noise(row,k)*.541 for k in range(5+row%2)]
            start=-1.98
            for i,width in enumerate(widths):
                size=width*3.96/sum(widths)
                seed=row*37+i
                y=start+size*.5
                color=[rock('817e71'),rock('57534c'),rock('998571'),rock('9e9a86')][(i+row)%4]
                wallstone(g,(0,y,.048+row*.263),(.618+noise(i,row)*.076,size-.014,.273),color,seed)
                start+=size
        for i in range(7):
            y=(i-3)*.569
            g.box((0,y,1.018),(.733,.563,.186),CEMENT.vary(i,.161),.032)
        for i in range(23):
            p=((-.321 if i%2 else .319),3.744*(noise(i,2)-.5),.016)
            pebble(g,p,.052+.021*noise(i),.062*noise(i,5)+.028,i)
    elif g.mid:
        for i in range(4):
            g.box((0,0,.098+i*.246),(.638,3.971,.232),shell.vary(i,.195))
        g.box((0,0,1.023),(.744,3.968,.174),CEMENT)
    else:
        g.box((0,0,1.007),(.726,3.965,.217),CEMENT)

def garden(g):
    g.part()
    g.solid((0,0,.173),(1.376,4.412,.708))
    g.box((0,0,.146),(1.387,4.439,.671),CONCRETE,.039,grid=.818)
    g.box((0,0,.471),(1.452,4.529,.139),CEMENT,.031,grid=.858)
    g.face((0,0,.544),(1.226,0,0),(0,4.315,0),rock('46382b'),Z)
    if g.mid:
        for side in BOTH:
            with g.frame(yaw=0 if side<0 else 180):
                g.sign(-.699,0,.242,4.17,.094,SEA)
                if g.near:
                    g.brand(-.704,-1.733,.239,.069,WHITE)
                    for i in range(5):
                        g.sign(-.7,(i-2)*.681,.224,.017,.333,IRON)
        for k in range(5):
            y=(k-2)*.779
            point=(.074*cos(k*2),y,.522)
            greenery(g,point,k*1.861+1.493,(1.273,1.481,1.632,1.239,1.014)[k],.566 if k%2==0 else .688,9,k%2==0)
            if g.near:
                for s in BOTH:
                    for j in range(7):
                        n=19*k+j
                        x=s*(.157+.302*noise(n,7))
                        q=(x,y+(j-3)*.092,.538)
                        r=.056+.089*noise(s,n)
                        pebble(g,q,r,.056+.073*noise(n,11),n)
                    for j in range(6):
                        seed=k*13+2*j+s*7
                        q=(s*(.312+.131*noise(seed)),y+.377*(noise(seed,2)-.5),.544)
                        blade(g,q,2.4*seed,.253+.356*noise(seed,6),.193+.105*noise(seed,4),
                              .043+.032*noise(seed,8),paint('758636').vary(seed),3,.815)
    else:
        for i in range(4):
            blade(g,(0,(i-1.5)*.949,.531),i*2.39,1.117,.536,.361,paint('476538'),2,.819)

SEA=paint('265b63')
