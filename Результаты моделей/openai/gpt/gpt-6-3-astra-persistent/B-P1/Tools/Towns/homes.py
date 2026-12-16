"""Coastal hamlet architecture. Doorways and verandas face local -X."""
from roofs import *

def breezeway(g,x,ys,ceiling,m=TEAK,bracket=LINEN):
    for y in ys:
        h=ceiling-FLOOR
        g.box((x,y,FLOOR+h*.5),(.203,.203,h),m,.014,solid=True)
        if g.mid:
            g.box((x,y,FLOOR+.249),(.287,.287,.514),bracket,.019)
            g.box((x,y,ceiling-.176),(.298,.298,.176),bracket,.014)
            for s in BOTH:
                if min(ys)-.01<y+.516*s<max(ys)+.01:
                    g.beam((x,y,ceiling-.809),(x,y+.698*s,ceiling-.119),.103,.106,m,.006)
            if g.near:
                for z in (FLOOR+.498,ceiling-.262):
                    g.box((x,y,z),(.32,.32,.068),m,.007)
                g.beam((x,y,ceiling-.809),(x+.681,y,ceiling-.12),.101,.106,m,.006)
    g.box((x,(max(ys)+min(ys))*.5,ceiling-.084),(.24,max(ys)-min(ys)+.246,.185),m,.011)

def bunting(g,x,y,w,z,drop=.341,colors=(MARINE,WHITE,ORANGE,YELLOW),length=1.):
    if not g.mid:
        return
    def point(t):
        return (x-.087*sin(t*pi),y+(t-.5)*w,z-4*t*(1-t)*drop)
    g.cable([point(i/10) for i in range(11)],.014,ASH,5 if g.near else 3)
    count=max(4,round(w/.388))
    for i in range(count):
        a,b=point((i+.074)/count),point((i+.839)/count)
        c=add(lerp(a,b,.483),(-.149-.153*noise(i),.036,-length*(.289+.165*noise(i,5))))
        m=colors[i%len(colors)]
        g.poly((a,b,c),m,NX)
        g.poly([add(q,(.002,0,0)) for q in (a,b,c)],m.tint(.837),X)

def sofa(g,p,w=3.176,wood=TEAK,m=fabric('b4afa1')):
    with g.frame(p):
        g.solid((0,0,.49),(1.004,w,.944))
        if not g.mid:
            return
        g.box((0,0,.212),(.997,w,.247),wood,.039)
        g.box((.396,0,.573),(.203,w-.034,.745),wood,.026)
        for s in BOTH:
            g.box((0,s*(w*.5-.092),.401),(.94,.178,.472),wood,.032)
        if g.near:
            for i in range(3):
                y=(i-1)*(w-.421)/3
                g.box((-.101,y,.39),(.822,(w-.455)/3,.217),m.vary(i,.033),.057)
                with g.frame((.183,y,.701),pitch=-12):
                    g.box(ZERO,(.216,(w-.459)/3,.558),m,.071)
            for s in BOTH:
                with g.frame((-.013,s*(w*.5-.485),.683),yaw=s*13,pitch=-21,roll=s*19):
                    g.box(ZERO,(.208,.502,.463),fabric('b77347' if s>0 else '367c7e'),.081)
        else:
            g.box((.0,0,.501),(.874,w-.351,.373),m)

def table(g,p,w=1.688,d=.783,h=.562,m=TEAK):
    with g.frame(p):
        g.solid((0,0,h*.5),(d,w,h))
        if g.mid:
            g.box((0,0,h-.039),(d,w,.079),m,.019)
            for dx in BOTH:
                if g.near:
                    for side in BOTH:
                        g.box((dx*(d*.5-.08),side*(w*.5-.08),h*.5),(.081,.081,h-.052),m.tint(.724),.008)
                else:
                    g.box((dx*(d*.5-.08),0,h*.5),(.08,w-.12,h-.061),m.tint(.724))
            if g.near:
                for i in range(1,5):
                    g.face((d*(i/5-.5),0,h+.002),(.007,0,0),(0,w-.048,0),ASH,Z)

def basket(g,p,scale=1.,fruit=True):
    if not g.near:
        return
    with g.frame(p):
        s=scale
        g.cyl((0,0,0),(0,0,.133*s),.173*s,OAK,10,.23*s)
        g.cyl((0,0,.13*s),(0,0,.163*s),.242*s,ASH,10)
        g.face((0,0,.165*s),(.269*s,0,0),(0,.269*s,0),ASH,Z)
        if fruit:
            for i in range(7):
                t=i*tau/6
                r=.132*s if i<6 else 0
                x,y=r*cos(t),r*sin(t)
                z=(.14 if i<6 else .161)*s
                col=(YELLOW,paint('7c9f39'),ORANGE)[i%3]
                g.revolved((x,y,z),(x,y,z+.112*s),[(0,.044*s),(.504,.069*s),(.927,.047*s),(1,.013*s)],col,6)

def kitchen(g,p,w):
    counter(g,p,w=w,d=.721,m=MARINE,top=PLASTER)
    if not g.near:
        return
    with g.frame(p):
        g.box((0,w*.155,.977),(.459,.639,.018),STEEL,.007)
        g.box((-.006,w*.155,.984),(.406,.579,.014),IRON,.006)
        g.cable([(.27,w*.155,.97),(.27,w*.155,1.259),(.226,w*.155,1.328),
                 (.107,w*.155,1.322),(.072,w*.155,1.26)],.026,STEEL,8)
        basket(g,(-.041,-w*.282,.98))
        for i in range(3):
            g.cyl((.012,w*.356,.983+.032*i),(.012,w*.356,1.021+.032*i),.111,IVORY,12,.138)

def porch_number(g,y,z,number='24'):
    if g.mid:
        g.box((-.064,y,z),(.074,.583,.349),MARINE,.012)
        text(g,-.105,y,z,number,.235,WHITE,1.592)
        g.bolts(-.106,y,z,.489,.259,.012)

def villa(g):
    d,w,t,cx=8.08,12.053,.242,.796
    eave=3.919
    high=eave-.124
    foundation(g,10.21,12.88,(-.12,0),rock('726657'),plaster('c7ac87'),'tile')
    g.spot((-4.196,-4.795,.183))
    g.spot((-1.869,-3.071,.183))
    g.spot((3.064,-1.876,.183))
    g.spot((3.321,2.669,.183))
    g.spot((-.291,1.524,.183))
    mat(g,(-1.694,0,FLOOR),(1.748,2.128),fabric('466967'))
    mat(g,(.742,3.955,FLOOR),(3.778,2.251),fabric('b17a52'))
    for side,p,yaw,width in elevations(d,w,t,cx):
        g.part(side,'wall')
        with g.frame(p,yaw):
            if side=='front':
                holes=[(0,2.256,FLOOR,2.931),(-3.944,2.075,1.114,2.824),(3.944,2.075,1.114,2.824)]
            elif side=='back':
                holes=[(0,1.938,FLOOR,2.865),(-3.66,1.884,1.332,2.756),(3.66,1.884,1.332,2.756)]
            elif side=='west':
                holes=[(0,1.884,FLOOR,2.812),(-2.506,1.361,1.221,2.749),(2.506,1.361,1.221,2.749)]
            else:
                holes=[(-1.925,2.183,1.379,2.858),(1.925,2.183,1.379,2.858)]
            wall(g,width,high,holes,PLASTER,t,plaster('ded8bc'),base=(.767,plaster('aa6949')))
            for hole in holes:
                trim(g,hole,t,MARINE,LINEN)
                if hole[2]>FLOOR:
                    shutters(g,hole,span=.576 if side!='west' else .392)
            if side=='front':
                breezeway(g,-1.809,[-5.893,-1.649,1.649,5.893],high,MARINE,LINEN)
                for s in BOTH:
                    wall_lamp(g,s*1.417,2.462)
                    rail(g,(-1.82,s*3.771,FLOOR),4.082,.854,MARINE,LINEN)
                    planter(g,(-1.893,s*3.781,.99),2.079,plaster('b65b34'),int(s*3))
                    with g.frame((-1.006,s*5.887,FLOOR),yaw=90):
                        rail(g,ZERO,1.58,.85,MARINE,LINEN)
                porch_number(g,1.918,1.911,'28')
                if g.near:
                    with g.frame((t,1.977,0),yaw=180):
                        wall_art(g,0,1.926,1.175,1.199,style='botanical')
            if side=='back':
                for s in BOTH:
                    downpipe(g,s*5.711,eave-.135)
                fanbox(g,(0,1.861,2.407))
                meter(g,-1.764,1.673)
                with g.frame((t,0,0),yaw=180):
                    kitchen(g,(-.381,-3.644,FLOOR),3.577)
                    wall_art(g,1.864,1.943,1.174,1.061)
            if side=='west':
                wall_lamp(g,1.297,2.149)
                counter(g,(3.207,0,FLOOR),w=1.936,d=.728,h=.986,m=SAGE,top=OAK)
                if g.near:
                    basket(g,(3.16,.52,1.16),.792)
            if side=='east':
                with g.frame((t,0,FLOOR),yaw=180):
                    sofa(g,(-.565,0,0),3.254)
                    table(g,(-1.815,0,.029),w=1.936,d=.739,h=.526)
                    if g.near:
                        basket(g,(-1.811,.499,.56),.732)
                planter(g,(-.221,-1.928,.742),1.864,plaster('b07544'),13)
                if g.mid:
                    for s in BOTH:
                        g.box((-.121,-1.928+s*.626,.721),(.331,.099,.085),ASH)
    hip(g,10.638,13.553,eave,2.536,TERRACOTTA)
    ceiling_fan(g,(.809,3.512,high-.108))
    ceiling_fan(g,(.819,-3.47,high-.11))
    pendant(g,(-4.071,0,high-.108),.663)
    pendant(g,(1.774,0,high-.108),.654)

def wall_board(g,y,z,m):
    """Painted, paddle-shaped decoration with a solid recessed fixing bracket."""
    if not g.near:
        return
    with g.frame((-.104,y,z),roll=-11):
        g.cyl((0,0,-.753),(0,0,.796),.027,TEAK,7)
        g.box((0,0,.766),(.057,.161,.044),ASH,.013)
        for side in BOTH:
            with g.frame(yaw=180 if side>0 else 0):
                g.ink(-.025,[(-.039,-.319),(.039,-.319),(.155,-.643),(.17,-1.038),(-.168,-1.048),(-.149,-.697)],m)
                g.ink(-.028,[(-.141,-.799),(.141,-.799),(.141,-.932),(-.141,-.932)],WHITE)
        for k in BOTH:
            g.box((.047,0,.246*k),(.142,.153,.047),IRON,.006)

def sea_locker(g,p):
    """Salt-bleached slat locker, rolled mats and a coil of spare line."""
    with g.frame(p):
        g.solid((0,0,.318),(.736,2.117,.636))
        if not g.mid:
            return
        g.box((0,0,.286),(.659,2.076,.571),ASH,.032)
        g.box((0,0,.595),(.736,2.117,.069),TEAK,.019)
        if g.near:
            for i in range(4):
                g.box((-.337,0,.083+.136*i),(.047,2.04,.119),OAK.vary(i,.143),.007)
            for s in BOTH:
                g.box((-.369,s*.872,.305),(.051,.119,.579),MARINE,.006)
                g.box((-.381,s*.872,.539),(.064,.066,.136),STEEL,.008)
            g.box((-.368,0,.339),(.086,.629,.263),MARINE,.013)
            text(g,-.416,0,.345,'TIDE',.12,WHITE,1.574,3.737,1.183,.149)
            for j in range(4):
                g.loop((.036,-.616,.642+j*.029),Z,.194-.012*j,.021,TAN,15,5)
            g.cable([(.044,-.452,.726),(-.102,-.367,.711),(-.321,-.309,.671),
                     (-.398,-.262,.586),(-.405,-.186,.381)],.017,TAN,5)
            for j in range(3):
                y=.286+(j%2)*.233+.113*(j//2)
                z=.737+.176*(j//2)
                m=fabric(('a7533a','ccc8a6','34727a')[j])
                with g.frame((-.072,y,z),yaw=4-j*6):
                    g.cyl((-.319,0,0),(.319,0,0),.108,m,13)
                    for k in BOTH:
                        g.cyl((k*.18-.016,0,0),(k*.18+.016,0,0),.111,STRAP,11)
                    for i in range(2):
                        g.loop((-.322,0,0),X,.038+i*.033,.008,m.tint(.669),13,4)

def cabana(g):
    d,w,t,cx=6.704,8.579,.213,.614
    eave=3.437
    high=eave-.134
    sky=timber('4b9994')
    lime=timber('e6dab2')
    apron=timber('b48d62')
    foundation(g,8.265,9.113,(-.094,0),ASH,apron,'plank')
    g.spot((-1.462,-2.116,.185))
    g.spot((2.689,.478,.185))
    g.spot((-3.574,2.275,.185))
    g.spot((.604,2.437,.185))
    mat(g,(.676,.123,FLOOR),(2.269,1.852),fabric('a7794a'))
    for side,p,yaw,width in elevations(d,w,t,cx):
        g.part(side,'wall')
        with g.frame(p,yaw):
            if side=='front':
                holes=[(-.417,1.967,FLOOR,2.683),(2.131,1.886,1.209,2.605)]
            elif side=='back':
                holes=[(1.283,1.826,FLOOR,2.691),(-1.932,1.835,1.215,2.658)]
            elif side=='west':
                holes=[(-.221,2.16,1.093,2.582)]
            else:
                holes=[(1.036,2.304,1.164,2.691)]
            wall(g,width,high,holes,sky,t,timber('c2ac82'),siding='shiplap')
            for hole in holes:
                trim(g,hole,t,lime,TEAK)
                if hole[2]>.9:
                    shutters(g,hole,(TEAK,timber('a9573b')),.453)
            for s in BOTH:
                if g.mid:
                    g.box((-.029,s*(width*.5-.043),(high+FLOOR)*.5),(.18,.174,high-FLOOR),lime,.009)
            if side=='front':
                breezeway(g,-1.272,[-4.046,-1.848,1.052,4.046],high,ASH,lime)
                bunting(g,-1.293,-.018,8.037,high-.098,.237,(YELLOW,WHITE,ORANGE,TIDE))
                rail(g,(-1.271,-2.949,FLOOR),2.126,.809,TEAK,lime)
                if g.mid:
                    life_ring(g,(-.136,-2.663,1.752),.42)
                wall_lamp(g,.862,2.261)
                porch_number(g,-2.738,2.578,'07')
                if g.near:
                    for sign in BOTH:
                        wall_board(g,-2.043+sign*.197,1.373,RED if sign<0 else YELLOW)
            elif side=='back':
                fanbox(g,(0,3.093,2.187),IVORY,.907)
                meter(g,-.274,1.731)
                with g.frame((t,0,0),yaw=180):
                    wall_art(g,-3.247,1.891,1.138,1.29,style='regatta')
            elif side=='west':
                downpipe(g,2.784,high)
                with g.frame((t,0,FLOOR),yaw=180):
                    table(g,(-.528,0,0),3.229,.881,.964)
                    if g.near:
                        basket(g,(-.564,1.061,.967),1.117)
                        basket(g,(-.343,.571,.968),.856)
                        for i in range(5):
                            g.box((-.577,-.757,.987+i*.049),(.382,.503,.048),fabric('4d8483' if i%2 else 'b69761'),.014)
                        life_ring(g,(-.173,-2.031,1.539),.331)
            else:
                with g.frame((t,0,FLOOR),yaw=180):
                    counter(g,(-.324,1.841,0),1.751,.614,.906,m=MARINE,top=TEAK)
                    wall_art(g,1.733,1.738,1.438,1.022)
                    sea_locker(g,(-.417,-1.078,0))
                    wall_board(g,-2.673,1.413,ORANGE)
                meter(g,-1.703,1.719)
    gable(g,8.632,9.606,eave,1.812,aged('a24e35'),'metal',TEAK,ASH,.523)
    with g.frame((2.253,1.172,3.891),yaw=180):
        solar(g,ZERO,1,3,1.87,1.064,22.72)
    vane(g,(.691,-3.662,4.824),.547)
    pendant(g,(.566,.176,high-.134),.568,YELLOW)
    pendant(g,(.426,-3.524,high-.134),.511,IVORY)

def canopy(g,y,width,z,depth,colors=(RED,WHITE),fall=.57):
    def p(i,t):
        return (-.081-depth*t,y+width*(i/n-.5),z-fall*t-.069*sin(pi*t))
    n=max(6,round(width/.351)) if g.mid else 6
    count=4 if g.near else 1
    for i in range(n):
        col=colors[i%len(colors)]
        for j in range(count):
            t0,t1=j/count,(j+1)/count
            a,b,c,d=p(i,t0),p(i+1,t0),p(i+1,t1),p(i,t1)
            g.poly((a,b,c,d),col,Z)
            g.poly((a,b,c,d),col.tint(.74),NZ)
        x,a,z1=p(i,1)
        b=p(i+1,1)[1]
        shape=[(a,z1),(b,z1),(b,z1-.143),(b-.063,z1-.209),(a+.063,z1-.209),(a,z1-.143)]
        g.ink(x,shape,col)
        if g.near:
            g.poly([(x,q,v) for q,v in shape],col.tint(.754),X)
    if not g.mid:
        return
    g.cyl(p(0,1),p(n,1),.033,STEEL,7)
    for s in BOTH:
        y0=y+s*(width*.5-.077)
        g.beam((-.044,y0,z-fall-.62),(-depth-.078,y0,z-fall),.054,.06,IRON)
        g.beam((-.044,y0,z-.07),(-depth-.078,y0,z-fall),.051,.057,IRON)

def fish_mark(g,x,y,z,s,col,eye):
    with g.frame((x,y,z)):
        def draw(x0,coords,m):
            g.ink(x0,[(a*s,b*s) for a,b in coords],m)
        draw(0,[(-.836,0),(-.766,.164),(-.403,.341),(-.051,.311),(.418,.013),(.11,-.22),(-.389,-.322),(-.671,-.211)],col)
        draw(0,[(.409,.012),(.803,.317),(.733,-.32)],col)
        draw(-.002,[(-.309,.212),(-.115,.557),(.078,.249)],col)
        g.cyl((-.004,-.55*s,.063*s),(-.011,-.55*s,.063*s),.053*s,eye,9)
        for i in range(3):
            a=-.293+i*.129
            draw(-.01,[(a,.139),(a+.05,.139),(a-.047,-.108),(a-.108,-.108)],eye)

def cafe_roof(g):
    eave=3.968
    rise=1.169
    d,w=10.681,14.569
    m=aged('267778')
    g.part('roof','roof')
    g.solid((0,0,eave-.091),(d,w,.242))
    for s in BOTH:
        with g.frame(yaw=0 if s==1 else 180):
            roof_plane(g,d*.5,eave,rise,w,0,m,'metal',s+17,valley=True)
            g.box((d*.5,0,eave+rise-.157),(.093,w+.057,.333),TEAK,.019)
            for i in range(4):
                x=d*.5*((i+.5)/4)
                h=rise*((.5+i)/4)
                g.solid((x,0,eave+h*.5),(d*.125,w,h))
            g.box((d*.5-.161,0,eave+rise*.31),(.307,w-.224,rise*.926),MARINE,.016,grid=1.347)
            if g.mid:
                g.box((d*.5-.119,0,eave-.144),(.314,w-.133,.123),TEAK,.019)
                g.box((d*.5-.076,0,eave+.134),(.293,w-.169,.099),IVORY,.008)
            with g.frame((0,-w*.5+.133,eave),yaw=90):
                g.poly([(0,0,-.209),(0,-d*.5,-.209),(0,-d*.5,rise-.021)],TEAK,NX)
                g.poly([(0,0,-.209),(0,d*.5,-.209),(0,d*.5,rise-.021)],TEAK,NX)
                if g.mid:
                    for sign in BOTH:
                        g.beam((-.091,0,.017),(-.091,sign*d*.5,rise),.137,.181,MARINE,.017)
    g.box((0,0,eave-.021),(.239,w+.079,.136),IRON,.014)
    g.box((0,0,eave-.151),(d-.145,w-.171,.141),LINEN,.015,grid=1.539)
    # Salvaged roadside sign protrudes above the butterfly roof.
    g.box((-5.242,0,5.405),(.319,7.749,1.31),MARINE,.039,solid=True)
    if not g.mid:
        g.sign(-5.413,0,5.405,7.718,1.267,MARINE)
        text(g,-5.431,.974,5.405,'MANTA',.782,WHITE.glow(.388),1.747,3.241,1.287,.118)
        g.ink(-5.429,[(-3.396,5.416),(-2.831,5.743),(-2.164,5.396),(-2.831,5.063)],ORANGE)
    if g.mid:
        for s in BOTH:
            g.box((-5.242,0,5.405+s*.656),(.404,7.851,.094),OAK,.009)
            g.box((-5.279,3.874*s,5.405),(.371,.096,1.312),OAK,.009)
            g.box((-5.083,3.298*s,5.349),(.231,.211,1.498),DARK,.012)
        fish_mark(g,-5.408,-2.636,5.373,1.16,ORANGE.glow(.52),MARINE)
        text(g,-5.406,.974,5.405,'MANTA',.782,WHITE.glow(.388),1.747,3.241,1.287,.118)
        if g.near:
            for i in range(-4,5):
                g.box((-5.39,.833*i,6.11),(.173,.264,.051),GLOW.glow(1.69),.011)
            g.box((2.958,-2.133,4.657),(1.719,2.788,.586),DARK,.021)
            rooftop_hvac(g,(2.958,-2.133,4.945))
            for idx in range(3):
                x,y=3.1,-.078+.559*idx
                g.cyl((x,y,4.627),(x,y,5.665),.17,STEEL,10)
                g.cyl((x,y,5.381),(x,y,5.543),.194,DARK,10)
                g.cyl((x,y,5.661),(x,y,5.767),.259,IVORY,10,.091)
        for s in BOTH:
            ceiling_fan(g,(.624,s*3.967,3.681))
            pendant(g,(-2.251,s*4.242,3.656),.823,RED)
        pendant(g,(2.386,-.537,3.657),.857,MARINE)

def cafe_table(g,p):
    with g.frame(p):
        g.solid((0,0,.398),(1.484,1.415,.77))
        if g.mid:
            g.cyl((0,0,0),(0,0,.736),.108,INK,9)
            g.cyl((0,0,.713),(0,0,.783),.532,TEAK,15)
            for s in BOTH:
                with g.frame((s*.697,0,0)):
                    g.cyl((0,0,0),(0,0,.445),.067,IRON,7)
                    g.cyl((0,0,.407),(0,0,.479),.228,MARINE,11)
                    if g.near:
                        g.cyl((0,0,0),(0,0,.057),.176,INK,9)
            basket(g,(.073,.161,.786),.637)

def cantina(g):
    d,w,t,cx=8.423,13.541,.236,.816
    high=3.849
    foundation(g,10.298,14.053,(0,0),BASALT,plaster('bead89'),'tile')
    g.spot((-4.538,4.817,.19))
    g.spot((-1.626,-2.437,.186))
    g.spot((2.733,-1.931,.186))
    g.spot((2.546,2.027,.186))
    g.spot((.914,5.038,.186))
    for side,p,yaw,width in elevations(d,w,t,cx):
        g.part(side,'wall')
        with g.frame(p,yaw):
            if side=='front':
                holes=[(0,3.157,FLOOR,3.108),(-4.246,3.459,1.153,3.132),(4.246,3.459,1.153,3.132)]
            elif side=='back':
                holes=[(0,2.476,FLOOR,2.931),(-4.408,2.193,1.493,2.828),(4.408,2.193,1.493,2.828)]
            elif side=='west':
                holes=[(0,2.04,FLOOR,2.919),(-2.553,1.627,1.293,2.943),(2.553,1.627,1.293,2.943)]
            else:
                holes=[(-1.721,2.471,1.091,2.851),(1.726,2.471,1.091,2.851)]
            wall(g,width,high,holes,plaster('d89b55'),t,PLASTER,base=(.973,plaster('47757a')),stripe=(3.559,.188,MARINE))
            for hole in holes:
                trim(g,hole,t,ASH,LINEN)
            if side=='front':
                for s in BOTH:
                    y=s*4.246
                    canopy(g,y,4.114,3.501,1.613,(fabric('bf4f39'),fabric('efe2bb')),.463)
                    g.box((-.151,y,1.136),(.911,3.849,.097),TEAK,.017,solid=True)
                    if g.near:
                        for k in range(3):
                            basket(g,(-.371,y+(k-1)*.674,1.191),.854+.171*noise(k))
                    wall_lamp(g,s*2.018,2.397)
                if g.mid:
                    g.box((-.029,0,3.776),(.257,13.615,.207),MARINE,.013)
                    for sign in BOTH:
                        g.box((-1.403,sign*6.166,2.436),(.186,.186,4.523),ASH,.012,solid=True)
                        g.beam((-1.396,sign*6.166,3.909),(.111,sign*6.166,3.746),.154,.154,MARINE)
                    if g.near:
                        for s in BOTH:
                            g.box((-.132,s*2.061,1.44),(.084,.653,.947),TEAK,.014)
                            g.sign(-.178,s*2.061,1.44,.577,.871,INK)
                            fish_mark(g,-.18,s*2.061,1.674,.249,WHITE,INK)
                            text(g,-.183,s*2.061,1.437,'FRESH',.094,WHITE,1.365)
                            g.sign(-.182,s*2.061,1.263,.37,.017,WHITE)
                            g.sign(-.182,s*2.061,1.177,.263,.017,WHITE)
            elif side=='back':
                for s in BOTH:
                    downpipe(g,s*6.296,high)
                    fanbox(g,(0,s*2.269,2.385),IVORY,.83)
                with g.frame((t,0,0),yaw=180):
                    kitchen(g,(-.424,-4.293,FLOOR),3.763)
                    counter(g,(-.411,4.296,FLOOR),3.79,.786,1.011,TEAK,PLASTER)
                    wall_art(g,2.21,1.967,1.421,1.186)
            elif side=='west':
                canopy(g,0,2.954,3.459,.553,(fabric('317878'),fabric('ebdeb9')),.239)
                cafe_table(g,(2.134,2.016,FLOOR))
                cafe_table(g,(2.137,-1.989,FLOOR))
            elif side=='east':
                counter(g,(2.889,0,FLOOR),4.368,.838,1.099,MARINE,TEAK)
                if g.near:
                    for i in range(5):
                        basket(g,(2.736,(i-2)*.808,1.271),.769+.181*noise(i))
                with g.frame((t,0,0),yaw=180):
                    counter(g,(-.352,0,FLOOR),5.664,.671,.881,TEAK,PLASTER)
    cafe_roof(g)
