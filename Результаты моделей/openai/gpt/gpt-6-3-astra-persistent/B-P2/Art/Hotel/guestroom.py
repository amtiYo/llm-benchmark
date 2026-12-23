"""Private balcony bays and room interiors. The hotel opens onto a broad spine.
Each guest room keeps a clear route between the corridor and its private terrace.
"""
from resort import *

PAPAYA=paint('e79a50',.73,.11,.58)
JUNIPER=paint('46695d',.73,.12,.58)
WINE=paint('733548',.63,.19,.56)
MOSS=paint('636b53',.76,.04,.68)
COAST=paint('398487',.59,.18,.62)
RUST=paint('a35835',.71,.19,.72)
LINEN=cloth('e7dbba')
PEARL=cloth('ebe2cd')
PEACOCK=cloth('4f7d7a',tex='upholstery')
CLARET=cloth('a95646',tex='upholstery')
COBALT=cloth('48617b',tex='upholstery')
OLIVEF=cloth('7e825c',tex='upholstery')
TABAC=cloth('b09259',tex='upholstery')
CURTAIN=cloth('decd9f')
VENETIAN=paint('b9a572',.46,.36,.53)
TOWEL=paint('ebdebd',.94,.01,.43,'cloth')
REG=orig('register',.73,.02,.22)
TRAVEL=paint('755344',.62,.19,.61)
SIGN=paint('ea9b4e',.27,.09,.04,'white',glow=1.48)

def number(k,side,slot):
    i=slot+(0 if side==-1 else 5)
    return orig('numbers',.44,.26,.23).crop((102*i+3)/1024,((k-1)*128+4)/512,96/1024,120/512)
def pose(k,s,i):
    center=(-1520+760*i)*s
    return (0,center,ZONES[k]),0 if s>0 else 180
def timberedge(L,x,y,z0,z1):
    L.box((x,y,(z0+z1)*.5),(10,13,z1-z0),VENEER)
    if L.hi:L.box((x+4,y,(z0+z1)*.5),(6,12,z1-z0),GOLDMETAL)
def accent(k,s,i):
    return [CLAY,TERRA,WHEAT,CYAN,PLUM][(3*i+2*k+(1 if s>0 else 4))%5]
def roomshell(L,G,k,s,i):
    no=localnum(k,s,i)
    shade=accent(k,s,i)
    z=HEIGHT
    # Corridors remain wide enough to fight past an open room door.
    L.solid(243,275,-380,-1,0,z,IVORY)
    L.solid(243,275,200,380,0,z,IVORY)
    L.solid(243,275,-1,200,243,z,IVORY)
    L.solid(275,1282,-380,-350,0,z,CAST)
    L.solid(1048,ROOMX,-350,-238,0,z,BRICK if no%4==0 else IVORY)
    L.solid(1048,ROOMX,242,380,0,z,IVORY)
    L.solid(1048,ROOMX,-238,242,264,z,CAST)
    terracewall(L,k,i,82 if i%2 else 77)
    shutter_width=91 if (k+i)%2 else 171
    if no%4==2:shutter_width=232
    xshade=1176 if no%3 else 1266
    L.hit(xshade-18,xshade+18,-350,-350+shutter_width,0,z)
    if L.hi:
        # Framed teak doors have been left ajar or removed during evacuation.
        for y in [-7,207]:
            L.box((260,y,123),(47,14,246),VENEER)
            if L.hi:L.box((235,y,123),(6,8,246),COFFEE)
        L.box((260,100,245),(47,228,16),VENEER)
        if no%6!=1:
            turn=-4 if no%3 else -8
            with L.at((282,196,3),angles=(0,0,turn)):
                L.box((71,0,116),(151,10,231),VENEER)
                if L.hi:
                    L.box((71,-6,121),(126,3,179),timber(L))
                    L.box((71,6,121),(126,3,179),VENEER)
                    L.pin((128,-13,102),5.2,25,GOLDMETAL,Y,7)
                    L.box((118,-12,102),(23,4,4),COPPER)
                    L.box((72,-6,19),(133,3,19),ALLOY)
                if no%5==1:L.skin((71,-8.1,155),53,57,REG,-Y)
        L.box((236,-184,103),(13,362,14),timber(L))
        L.box((236,287,103),(13,159,14),timber(L))
        framepanel(L,(230,-45,162),36,44,number(k,s,i),-X,base=GOLDMETAL,depth=14)
        # A geometric web of coloured brise-soleil panels belongs to the bay.
        L.box((1300,-365,z*.5),(66,47,z+8),IVORY)
        L.box((1334,-365,z*.5),(12,44,z+2),CLAY)
        L.box((1148,303,260),(158,39,24),IVORY)
        L.box((1102,0,z-22),(53,750,36),VENEER)
        L.box((1079,0,264),(19,497,12),DARK)
        L.box((1050,0,5),(51,490,8),MID)
        if L.hi:
            L.box((240,-184,19),(9,362,28),VENEER)
            L.box((240,287,19),(9,159,28),VENEER)
            L.box((229,-184,103),(3,342,4),GOLDMETAL)
            L.box((229,287,103),(3,150,4),GOLDMETAL)
            L.box((231,-45,208),(24,31,9),PLUM)
            if no%4:L.box((225,-45,201),(14,24,7),CANDLE)
            for y in (-235,236):timberedge(L,1066,y,0,268)
            L.box((1076,0,291),(12,476,21),CYAN)
            L.box((1073,292,229),(49,42,23),MICA)
            L.box((1097,292,224),(14,36,23),CANDLE if no%3==2 else CREAM)
            if no%3!=1:
                a=-89 if no%4==0 else -38
                curtain(L,1041,-229,a,17,257,CURTAIN if no%2 else LINEN)
            if no%4==3:
                curtain(L,1037,162,243,9,258,TOWEL)
            # Deep contrasting strip under the balcony ceiling.
            L.box((1205,0,z-8),(224,706,19),BOARD,skip=[3])
            L.skin((1080,-273,168),58,104,'ad' if no%3==1 else 'bather',X)
            for dz in [17,302]:
                L.box((xshade,-350+.5*shutter_width,dz),(26,shutter_width+19,13),VENEER)
        if L.hi:
            for yy in np.linspace(-342,-350+shutter_width,round(shutter_width/19)+1):
                L.box((xshade,yy,160),(37,10,306),shade,angles=(0,0,-38),skip=[3,-3])
                L.box((xshade+12,yy-9,160),(9,5,303),TERRA,angles=(0,0,-38),skip=[3,-3])
        else:
            L.box((xshade,-350+shutter_width*.5,160),(32,shutter_width,313),shade)
    else:
        L.box((xshade,-350+shutter_width*.5,160),(30,shutter_width,313),shade)
    with L.at((1060,0,0)),G.at((1060,0,0)):
        glass(L,G,-238,3,9,262,n=2,broken=no%7==3)
    if L.level==1:
        L.box((1078,0,274),(27,504,39),DARK)
        L.box((1300,-365,z*.5),(66,47,z+8),IVORY)
        L.skin((231,-45,162),36,44,number(k,s,i),-X)
    if no in (102,205,208,302,307,404) and L.hi:
        # Tape and paper left by a search party in front of selected doors.
        L.skin((237,265,151),53,63,'register',-X)
        for t in (9,-17):
            with L.at((231,261,175+2*t),angles=(t,0,0)):
                L.skin((0,0,0),69,11,'rope',-X)
def rooms(g):
    for k in range(1,5):
        h=ZONES[k]
        for s in (-1,1):
            if k==4 and s==1:continue
            bank=str(k)+('F' if s>0 else 'P')
            for i in range(5):
                p,yaw=pose(k,s,i);no=localnum(k,s,i)
                parent=floorname(k,p[1])
                L=g.piece('Room'+str(no),parent=parent)
                if i in (0,3):G=g.piece('Glass'+bank+str(i),'Pane','Glass',parent)
                with L.at(p,angles=(0,0,yaw)),G.at(p,angles=(0,0,yaw)):
                    roomshell(L,G,k,s,i)
                g.rooms.append((no,(s*626,p[1]+s*103,h),(s*260,p[1]+s*103,h),(s*1214,p[1]+s*103,h)))
            A=g.piece('End'+bank,parent=floorname(k,1520*s))
            with A.at((0,0,h),angles=(0,0,0 if s==1 else 180)):
                A.solid(263,ROOMX,1869,1900,0,328,CAST)
                A.solid(ROOMX,1291,1869,1900,0,328,IVORY)
                if A.mid:
                    A.box((906,1909,154),(311,27,249),BRICK)
                    for x in np.linspace(809,1017,A.pick(6,3,2)):
                        A.box((x,1934,164),(23,53,328),CLAY)
    # Coloured strips on both balconies tell evacuees where to meet. Their
    # edges drape over the rail, independently of the adjacent glass panels.
    for k,s,i,key in [(2,1,1,'rescue'),(3,-1,3,'rescue'),(1,1,3,'title')]:
        p,yaw=pose(k,s,i)
        L=g.get('Room'+str(localnum(k,s,i)))
        n=L.pick(22,9,4)
        with L.at(p,angles=(0,0,yaw)):
            u,t=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,L.pick(9,4,2)))
            y=303-606*u
            x=balcony(y,k,i)+21+18*t**3+8*np.sin(23*u+.86*t)+3.8*np.cos(14*u+1.3*t)
            z=93-158*t+8*np.sin(5.3*u)-15*np.sin(pi*u)+4*np.cos(17*u+3*t)*t
            L.panel(xyz(x,y,z),orig(key,.86,.01,.29),X,BLIND,np.stack((u,t),axis=-1),.6)
            if L.hi:
                for j in (0,n-1):
                    L.pipe(xyz(x[:,j],y[:,j],z[:,j]),2,BLIND,5)
                    L.rod((x[0,j],y[0,j],z[0,j]),(x[0,j]-73,y[0,j],z[0,j]+11),2.3,BLIND,6)
    for k in range(2,6):
        for j in range(5):
            cy=j*760-1520
            name=floorname(k,cy)
            L=g.get(name)
            with L.at((0,cy,ZONES[k]-48)):
                if not L.mid:continue
                L.box((0,0,8),(158,49,15),DARK)
                L.box((0,0,-3),(146,34,8),GLOW if (k+j)%4 else PALE)
                if L.hi:
                    for side in (-1,1):
                        L.box((side*181,0,4),(63,763,17),IVORY)
                        L.box((side*152,0,-1),(8,760,13),VENEER)
                    L.box((0,0,12),(397,173,9),PLUM)
        g.light(floorname(k,0),(0,56,ZONES[k]-114),477,False)

def luggage(L,p,yaw,c=TRAVEL,tall=False,block=True):
    """Rigid leather valise with piping, clasps, worn paper label and carry bar."""
    with L.at(p,angles=(0,0,yaw)):
        if tall:
            d=v((36,54,76))
            if block:L.collider(Z*38,d)
            with L.at((0,0,38),angles=(0,-90,0)):suitcase(L,c)
        else:
            d=v((76,54,36))
            if block:L.collider(Z*18,d)
            with L.at((0,0,18)):suitcase(L,c)
def suitcase(L,c):
    L.box(O,(76,54,36),c,3.8 if L.hi else 0)
    if L.hi:
        L.box(Z*4,(78,56,4),COFFEE)
        for x in (-24,24):
            L.box((x,0,0),(7,56,38),fade(c,.67))
            L.box((x,-29,4),(9,2,11),GOLDMETAL)
        L.box((0,-34,5),(21,4,5),DARK)
        for x in (-10,10):L.box((x,-31,5),(4,8,4),COPPER)
        with L.at((-6,6,18.3),angles=(0,0,13)):L.skin(O,35,18,'sticker',Z,Y)
def shade_lamp(L,p,m):
    with L.at(p):
        L.pin(O,12,4,GOLDMETAL,Z,7)
        L.pin(Z*3,2.1,29,ALLOY,Z,6)
        L.lathe(Z*25,[(0,18),(22,12)],m,8)
        L.disc(Z*24.8,14,CANDLE,-Z,7,up=X)
def book(L,p,c,yaw):
    with L.at(p,angles=(0,0,yaw)):
        L.box(Z*2,(29,22,4),PAPER)
        L.box(Z*4,(31,23,1.3),c)
        L.skin(Z*4.8,22,14,'room',Z,Y)
def pillow(L,p,w,a):
    with L.at(p,angles=(0,0,a)):
        L.loft([(-8,w*.67,17),(-4,w,23),(3,w*1.04,23.5),(10,w*.77,21),(11,w*.36,14)],LINEN,n=8,shape=.56)
def blanket(L,x,y,z,w,d,throw,seed):
    # A thin falling cotton hem, varying in both fold angle and reach.
    r=random.Random(seed)
    q=r.uniform(-.34,.4)
    t0=r.uniform(0,.27)
    a=np.asarray([-1,-.95,-.88,-.77,-.53,-.19,.23,.59,.78,.88,.95,1])
    u,t=np.meshgrid(a,[0,.15,.41,.69,.91,1])
    warp=np.sin(t*7+u*5+seed)*4.7+np.cos(t*9-u*4.31)*3.2
    hanging=cl((abs(u)-.87)*7.69)
    xx=x+w*.55*np.clip(u/.96,-1,1)+warp*.21
    yy=y+d*(t*.97+.03+u*.091*q)+(np.cos(u*7.9)*5+q*33*u)*(1-t)
    zz=z+7.6+warp*(.43+t0)+(2.41*np.sin(u*19.5+t*1.71+q)-23*hanging**2)
    zz-=3.9*cl((t-.85)*6)
    p=xyz(xx,yy,zz)
    L.panel(p,throw,Z)
    edge=p[0]
    L.grid([edge,edge+Y*6+Z*1.7],LINEN,N=np.tile(Z,(2,len(edge),1)))
    for i in [0,-1]:
        a=p[:,i]
        L.grid([a,a-Z*4],LINEN,N=np.tile((1 if i else -1)*X,(2,len(a),1)))
def bed(L,p,w,c,tidy,seed):
    with L.at(p):
        L.collider((0,0,30),(w,212,60))
        if not L.hi:
            L.box((0,0,31),(w,212,58),MATTRESS)
            if L.mid:L.box((0,27,61),(w+5,158,9),c)
            return
        L.box(Z*16,(w-11,203,26),VENEER)
        L.box(Z*30,(w+2,208,16),COFFEE)
        L.box(Z*47,(w,211,22),MATTRESS,4.3)
        if tidy!=2:
            if w>151:
                for s in (-1,1):
                    pillow(L,(s*42,-72,67),34,s*(6+seed%9))
            else:pillow(L,(4,-73,67),35,-7)
            blanket(L,0,(-42 if tidy else -6),57,w,146 if tidy else 111,c,seed)
        else:
            for x in np.linspace(-w*.4,w*.4,5):
                L.box((x,0,58.4),(1.6,197,.8),BLIND)
            L.skin((27,-39,59.7),39,28,REG,Z,X)
        if seed%3==0:
            with L.at((29,33,69),angles=(0,0,8)):
                L.box(O,(56,29,5),TOWEL,2)
                L.box(Z*4,(48,26,5),TOWEL,2)
def roomfill(L,k,s,i):
    a=localnum(k,s,i);style=(a*7+k*19+(1 if s==1 else 0))%11
    c=[PEACOCK,CLARET,COBALT,OLIVEF,TABAC][(3*i+2*k+s)%5]
    twin=style in (2,7)
    bare=style in (5,8,10)
    r=random.Random(a+482)
    desk_y=320
    # Fixed joinery along the entrance and a narrow tiled sink alcove.
    if style%3==1:
        L.solid(283,383,-327,-71,0,85,WHITE)
        L.solid(277,489,-96,-70,0,222,VENEER)
        if L.hi:
            L.skin((277,-207,161),249,307,TILE,X)
            L.box((331,-204,88),(104,225,12),PALE,2)
            L.oval((331,-204,95),(33,46,6),WHITE,11,4)
            L.skin((315,-204,106),53,33,DARKGLASS,Z,Y)
            L.pipe([(293,-214,93),(293,-214,121),(327,-214,121),(327,-214,111)],3,ALLOY,6)
            framepanel(L,(285,-207,183),144,92,GLASS,X,ALLOY,4,11)
            L.box((285,-209,246),(22,149,14),CREAM)
            L.box((296,-209,245),(6,113,9),CANDLE)
            for x in (317,358):L.box((x,-93,141),(23,11,68),TOWEL)
    else:
        L.solid(287,414,-342,-93,0,219,VENEER)
        if L.hi:
            for y in (-279,-155):
                L.box((413,y,113),(17,116,194),timber(L))
                L.box((423,y,113),(6,94,176),VENEER)
                L.box((429,y+(38 if y==-279 else -38),108),(8,6,29),GOLDMETAL)
            L.box((354,-218,221),(139,258,8),COFFEE)
            if style==6:luggage(L,(369,-252,225),18,PLUM,False,False)
            else:
                for p in (327,354):L.box((p,-128,230),(21,51,13),MOSS)
    if bare and style==10:
        L.solid(599,809,-315,-199,0,107,GRASS)
        L.solid(847,946,-337,-183,0,181,COAST)
        if L.mid:
            L.skin((707,-198,55),135,65,'crate',Y)
            L.box((703,-250,111),(221,128,14),MOSS)
            if L.hi:
                for x in range(619,809,33):L.box((x,-249,59),(12,132,119),DARK)
                L.box((891,-179,125),(91,11,78),Iron)
                for z in range(103,161,13):L.box((891,-170,z),(84,7,6),MID)
                for j in (0,1):luggage(L,(649+j*98,-250,117),-3 if j else 19,COAST,False,False)
                L.skin((741,-351,221),141,123,'map',Y)
    else:
        L.hit(581,965,-349,-322,0,112)
        if L.mid:
            L.box((773,-334,69),(387,27,109),VENEER)
            if L.hi:
                for x in [653,755,857]:
                    L.box((x,-317,89),(96,9,62),c,2)
        if twin:
            for j in [0,1]:bed(L,(669+168*j,-212,0),109,c,1,a+j)
        else:
            bed(L,(754,-213,0),187 if style!=8 else 129,c,2 if bare else style%2,a)
        L.solid(903,981,-312,-224,0,63,VENEER)
        if L.hi:
            L.box((942,-269,64),(84,96,7),timber(L))
            for z0 in (19,45):
                L.box((942,-222,z0),(69,6,19),VENEER)
                L.box((942,-217,z0),(23,6,4),GOLDMETAL)
            if not bare:shade_lamp(L,(939,-275,68),CANDLE if a%3==2 else BLIND)
            else:book(L,(942,-261,71),DARK,5)
            if style%2:poster(L,(741,-347,205),244,94,'mural',Y)
            else:
                for j,t in enumerate(['ad','bell','bather']):poster(L,(652+j*91,-347,204),67,124,t,Y)
    # Opposite the bed, a writing counter and a disconnected TV.
    if style not in (7,10):
        L.collider((747,323,39),(289,98,78))
        L.collider((693,236,47),(65,66,95))
        if not L.hi:L.box((747,323,39),(287,98,78),COFFEE)
        else:
            L.box((747,323,73),(288,95,11),VENEER)
            for x in (613,852):L.box((x,324,38),(23 if x==613 else 67,85,75),VENEER)
            L.box((692,235,44),(57,49,11),c)
            L.box((692,214,65),(57,11,53),c)
            if L.hi:
                for x in (671,713):
                    for y in (221,253):L.box((x,y,21),(5,5,43),COFFEE)
                L.box((846,326,128),(121,36,81),DARK,4)
                L.skin((846,307,128),107,67,ink('screen',.33) if a%7==3 else 'tv',-Y)
                L.box((845,325,87),(43,26,21),LEAD)
                L.skin((641,316,79.7),39,31,REG,Z,Y)
                if style==3:
                    for j in range(4):book(L,(727,323,79+j*5),[WINE,COAST,GRASS,WHEAT][j],4+j*5)
                else:L.pin((761,334,79),9.2,21,CREAM,Z,8)
    else:
        L.solid(639,979,259,365,0,86,COAST)
        if L.mid:
            for j in range(3):L.box((704+j*105,305,76),(97,114,36),c)
            L.box((809,348,103),(328,27,68),c)
        if L.hi:
            for x in (651,969):L.box((x,309,81),(31,129,66),VENEER)
            pillow(L,(781,298,113),47,19)
    if style in (1,3,5,6,8):
        luggage(L,(493,-228,0),r.uniform(-23,32),[PLUM,TRAVEL,COAST,CLAY,WHEAT][a%5],style==5)
    if L.hi:
        L.skin((764,9,.64),319,227,WOOL if style%3 else 'emerald',Z,Y)
        if style in (3,7,8,9,10):
            for j in range(5+style%4):
                with L.at((r.uniform(478,887),r.uniform(-16,188),1.1+j*.04),angles=(0,0,r.uniform(-76,165))):
                    L.skin(O,19,28,'register' if j%2 else 'paper',Z,Y)
        # One raised air conditioner and pipes tucked under each end screen.
        if a%3:
            L.box((1029,287,234),(47,107,49),CREAM)
            L.box((1004,286,221),(9,91,9),LEAD)
        if style%2:
            L.pin((739,18,314),39,15,VENEER,Z,10)
            L.pin((739,18,306),34,11,CANDLE if a%5==1 else CREAM,Z,10)
        if style in (1,6,7):
            L.skin((730,347,145),171,69,'rescue',-Y)
    if style in (0,3,5,9):
        L.hit(1147,1250,248,350,0,91)
        L.box((1198,296,49),(67,59,11),COAST)
        if L.mid:
            L.box((1198,324,74),(66,12,49),COAST)
            for sx in (-1,1):
                for sy in (-1,1):L.box((1198+sx*29,296+sy*23,22),(6,6,47),MID)
            if L.hi and style==5:L.box((1198,321,81),(45,17,37),TOWEL)

def furnish(g):
    for k in range(1,5):
        for s in (-1,1):
            if k==4 and s==1:continue
            for i in range(5):
                p,yaw=pose(k,s,i)
                no=localnum(k,s,i)
                L=g.piece('Stay'+str(no),'Fittings','Equipment',floorname(k,p[1]))
                with L.at(p,angles=(0,0,yaw)):roomfill(L,k,s,i)
