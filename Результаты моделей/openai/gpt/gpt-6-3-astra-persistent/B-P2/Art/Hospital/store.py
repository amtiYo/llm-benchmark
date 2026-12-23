"""Medical inventory, folding tables and the dispatch station."""
from gear import *
from ward import *

Card=paint('c9a774',.8,.0,.49)
CardPale=paint('c9b894',.81,.0,.47)
Auburn=cloth('9a5a43')
Bottle=molded('a1c6c7',.36,.1,.23)
Jar=molded('916442',.31,.21,.25)
Pencil=paint('a78849',.58,.09)
Foil=molded('bac8c1',.31,.52,.17)

def carton(L,p,dims=(37,44,31),angle=0,key='carton',collide=False):
    a,b,c=v(dims)*.5
    with L.at(p,angles=(0,0,angle)):
        if collide:L.collider((0,0,c),dims)
        mat=CardPale if key=='supply' else Card
        L.box((0,0,c),dims,mat,L.pick(.53,0,0),skip=[] if L.hi else [1])
        L.rect((a+.15,0,c),2*b-.7,2*c-.79,key,X)
        if L.mid:
            L.rect((-a-.15,0,c),2*b-.7,2*c-.79,key,-X)
            L.rect((0,0,c*2+.09),min(6,b*.27),2*a-.9,fade(mat,.76),Z,X)
            if L.hi:
                for s in (-1,1):
                    L.rect((0,(b+.12)*s,c),a*.79,c*1.14,'tag',Y*s)
                    L.rect(((a+.31)*s,0,c*1.83),min(6,b*.27),c*.41,fade(mat,.76),X*s)
                L.rect((0,0,c*2+.14),.37,2*a-.9,Reef,Z,X)

def case(L,p,dims=(47,79,41),angle=0,cold=False,collide=False):
    a,b,c=v(dims)*.5;body=Blue if cold else Pine
    top=Pearl if cold else Moss
    with L.at(p,angles=(0,0,angle)):
        if collide:L.collider((0,0,c),dims)
        L.box((0,0,c),(a*2,b*2,c*2),body,L.pick(1.73,0,0))
        if L.mid:
            L.box((0,0,c*1.78),(2*a+.91,2*b+1.23,c*.42),top,L.pick(1.26,0,0))
            L.box((0,0,c*1.55),(2*a+.64,2*b+.77,1.63),Reef)
        for s in (-1,1):
            L.rect(((a+.11)*s,0,c*.83),min(1.14*b,1.87*c if not cold else 2.67*c),1.24*c,'cool' if cold else 'crate',X*s)
            if L.hi:
                for t in (-1,1):
                    y=.77*b*t
                    L.box(((a+.71)*s,y,c*1.53),(2.47,6.41,10.64),Iron,.32)
                    L.box(((a+2.2)*s,y,c*1.44),(1.38,4.14,6.72),Brass)
                    L.box(((a+2.79)*s,y,c*1.32),(1.41,3.54,2.1),Steel)
                    L.box(((a-.84)*s,(b-.53)*t,c*.8),(3.93,4.37,c*1.39),fade(body,.91))
                L.box((0,(b+.4)*s,c*1.14),(21,2.1,10.7),Iron)
                L.pipe([(-8,b*s,c*1.21),(-8,(b+2.9)*s,c*1.21),(-8,(b+3.3)*s,c*.91),(8,(b+3.3)*s,c*.91),(8,(b+2.9)*s,c*1.21),(8,b*s,c*1.21)],1.26,Galv,5)
                for x in (-a*.71,a*.71):L.box((x,s*(b+.9),c*.73),(3.67,1.96,c*1.4),top)
        if L.hi:
            for t in [-.79,-.56,.56,.79]:
                L.box((0,b*t,c*2+.11),(a*1.73,3.37,1.73),top)
            L.rect((0,0,c*2+.14),16,14,'seal',Z,X)

def bag(L,p,angle,compact=False):
    with L.at(p,angles=(0,0,angle)):
        tint=SlateCloth if compact else Auburn
        a,b,c=(10.61,18.3,9.21) if compact else (15.2,25.17,13.43)
        cushion(L,(0,0,c),(2*a,2*b,2*c),tint,shape=.32,roundness=.37,detail=.74,border=L.hi)
        if L.mid:
            for s in (-1,1):
                y=s*b*.63
                L.box((.13,y,c),(a*1.93,3.65,c*2.06),Corner)
                L.box((a,y,c),(1.57,4.23,7.23),Iron)
                L.box((a+1,y,c+.43),(.91,2.7,4.2),SlateCloth)
            L.rect((a+.63,0,c),b*.81,c*1.35,'trauma' if not compact else 'tag',X)
            L.rect((0,0,2*c+.7),b*.79,c*1.53,'trauma' if not compact else 'seal',Z,X)
            L.pipe([(0,-b*.61,c*1.82),(-1,-b*.39,c*2.43),(0,b*.37,c*2.46),(0,b*.64,c*1.81)],1.52,Corner,5,caps=False)
        if L.hi:
            for s in (-1,1):
                L.box((0,b*s,c),(a*1.56,6.14,c*1.39),fade(tint,.94),1.61)
                L.rect((0,(b+3.2)*s,c*1.32),a*1.44,2.84,Zip,Y*s)
                L.rect((a+.44,s*b*.31,c*1.73),b*.55,1.21,Zip,X)

def bottle(L,p,h=22,r=4,base=Bottle,cap=Blue,label='seal',roundCap=False):
    with L.at(p):
        if L.far:return
        if not L.hi:
            L.box((0,0,h*.5),(r*1.91,r*1.91,h),base)
            return
        n=8 if h>14 else 6
        L.lathe(O,[(0,r*.88),(h*.06,r),(h*.73,r),(h*.82,r*.88),(h*.86,r*.56),(h*.94,r*.56)],base,n)
        L.rod(Z*h*.89,Z*h,r*.63,cap,n)
        a,t=grid(np.linspace(-2.87,2.87,n+1),[.68,.21])
        q=coords((r+.11)*np.cos(a),(r+.11)*np.sin(a),t*h)
        L.grid(q,orig(label,.58,.02,.23),uv=vv(1-(a+2.87)/5.74,(.68-t)/.47))
        if roundCap:
            L.rod(Z*h,Z*(h+2.86),r*.27,cap,6)
            L.box((1.13,0,h+3.1),(5.4,1.81,1.1),cap)

def table(L,width=184,depth=73,h=78,face=Slate,skirt=False,m=Iron):
    a=depth*.5;b=width*.5
    L.collider((0,0,h*.5),(depth,width,h))
    L.box((0,0,h-2.37),(depth,width,4.74),face,L.pick(1.41,0,0))
    if L.mid:L.box((0,0,h-5.73),(depth-3.13,width-4.1,4.15),m)
    for t in (-1,1):
        for s in (-1,1):
            p=v([s*(a-6),t*(b-14),2]);q=v([s*(a-7),t*(b-21),h-4])
            L.tubeRail(p,q,2.13,Stainless)
            if L.mid:
                L.tubeRail(blend(p,q,.33),q-Y*29*t,1.33,m)
                L.box(p,(4.61,5,4.23),Rubber)
                if L.hi:
                    L.box(q-Z*1.3,(7.61,9.4,8.94),m)
                    L.pin(q,2.44,4.27,Brass,X*s,6)
        if L.mid:L.tubeRail((a-5.5,t*(b-16),21),(-a+5.5,t*(b-16),21),1.46,Iron)
    if skirt:
        u,t=grid(seq(L.pick(19,8,2)),seq(L.pick(6,3,2)))
        q=coords(a+1.17+.34*t+t*(.57*np.sin(71*u)+1.14*np.sin(26*u+t)),(.5-u)*width*.96,h-2.8-(h-12)*t+.71*t*np.sin(31*u))
        L.canvas(q,orig('curtain',.78,.01,.46),Sail,X,uv=vv(u,t))

def chair(L,p,angle,style=SlateCloth,stool=False):
    with L.at(p,angles=(0,0,angle)):
        L.collider((0,0,22),(42,45,44))
        for s in (-1,1):
            for t in (-1,1):
                y=(20.6+s*1.12)*t
                p0=(20.13*s,y,1.3);q0=(-19.5*s,y,43.72)
                L.tubeRail(p0,q0,1.54,Aluminium)
                if L.hi:L.box(p0,(4.8,4.8,2.6),Gasket)
            if L.mid:L.tubeRail((18.43*s,-21,4.1),(18.43*s,21,4.1),1.44,Stainless)
            if not stool:
                L.tubeRail((-17.2,21.14*s,40.31),(-21.7,21.14*s,84.2),1.59,Aluminium)
        L.box((0,0,44.1),(41,43,3.9),style,L.pick(.9,0,0))
        if not stool:
            L.box((-20.67,0,72.11),(3.3,43.1,19.61),style,L.pick(1.29,0,0),angles=(0,-6.57,0))
            if L.hi:
                L.rect((-22.51,0,72.17),31,5.4,Belt,-X)
                for t in (-1,1):L.pin((0,21*t,24),2.3,3.1,Iron,Y*t,7)

def clipboard(L,p,angle=0,key='log'):
    if not L.mid:return
    with L.at(p,angles=(0,0,angle)):
        L.box((0,0,.54),(33,23,1.08),Bar)
        L.rect((0,0,1.17),21,30,key,Z,X)
        if L.hi:
            L.box((-14.4,0,1.71),(3.87,11.31,1.34),Steel,.34)
            L.tubeRail((-8,-7,1.73),(5.8,-8,1.73),.52,Pencil)
            L.rod((4.8,-8,1.73),(6.1,-8.1,1.73),.61,Blue,5)

def radio(L,p,angle):
    with L.at(p,angles=(0,0,angle)):
        L.box((0,0,10.4),(36.14,44.1,20.8),Pine,L.pick(1.34,0,0))
        L.box((17.92,0,10.71),(2.42,42.6,19.71),Iron)
        L.rect((19.21,0,10.83),39.4,18.62,orig('radio',.52,.11,.26),X)
        if L.far:return
        L.rod((-12,-14,19),(-14,-16,88),.51,Reef,5)
        for s in (-1,1):
            L.pipe([(18,21*s,18),(22.7,21*s,18),(22.7,21*s,4),(18,21*s,4)],1.03,Stainless,5)
            L.rect((0,22.17*s,10.1),23.17,13.21,'grille',Y*s)
        L.rect((.14,0,20.91),12,16,'tag',Z,X)
        if L.hi:
            for i in range(4):
                t=v([19.1,14.89-i*5.33,7.13])
                L.pin(t,1.47,1.31,Gasket,X,8)
                L.pin(t+X*1.31,.61,.21,Steel,X,6)
            for i in range(3):L.pin((19.11,-9-i*2.2,16.9),.61,.71,GreenLED if i!=1 else OrangeLED,X,6)
            L.rod((-12,-14,19),(-12,-14,27),1.41,Iron,7)
            L.box((-5,0,23),(14.6,26.8,4.1),Reef,.41)
            # Hanging field handset with a coiled lead and desk clip.
            with L.at((1,-25,13),angles=(-9,4,0)):
                L.box((0,0,0),(6.6,4.6,19.1),Gasket,1)
                for t in (-1,1):
                    L.box((0,-1.7,t*8),(8.2,7.9,5.5),Obsidian,1.2)
                    L.disc((0,-5.7,t*8),2.35,Iron,-Y,8)
            t=np.linspace(0,1,71)
            coil=coords(1+18.1*t+.74*np.cos(16*pi*t),-26+9*t+.74*np.sin(16*pi*t),5.41+4*t-5.1*np.sin(t*pi))
            L.pipe(coil,.39,Gasket,4,caps=False)

def foldedChair(L,p,angle,count=3):
    with L.at(p,angles=(0,0,angle)):
        L.collider((0,0,44),(23+count*9,46,89))
        for i in range(count):
            x=(i-(count-1)*.5)*9
            with L.at((x,0,0),angles=(0,-6,0)):
                L.box((0,0,41),(5.4,44,41.2),SlateCloth)
                L.box((0,0,80),(4.5,44,19.1),Cuff)
                if L.mid:
                    for s in (-1,1):
                        L.tubeRail((0,21*s,0),(0,21*s,90),1.71,Aluminium)

def packet(L,p,tag,dims=(15.4,28.6,8.4),angle=0):
    a,b,c=v(dims)*.5
    with L.at(p,angles=(0,0,angle)):
        L.box((0,0,c),dims,Paper,skip=[1])
        tile=Pack.crop(0,.25*(tag%4)+.007,1,.236)
        L.rect((a,0,c),2*b,2*c,tile,X)
        if L.hi:
            L.rect((0,0,c*2+.11),b*.81,a*1.14,'seal',Z,X)
            for s in (-1,1):L.rect((0,b*s+.1*s,c),a*1.89,c*1.81,tile,Y*s)

def pharmacy(L,p,angle):
    with L.at(p,angles=(0,0,angle)):
        L.collider((0,0,95),(53,192,190))
        L.collider((-18,0,208),(6,126,56))
        if L.far:
            L.box((0,0,90),(51,188,171),Mist)
            L.rect((25.71,0,157),122,56,'pharmacy')
            return
        for s in (-1,1):
            for t in (-1,1):
                q=((24*s,93*t,91))
                L.box(q,(4.8,4.8,182),Iron)
                if L.hi:
                    L.box((24*s,93*t,4.1),(6.1,7.3,8.2),Rubber)
                    for z in [8,54,93,128,165]:L.pin((26*s,93*t,z),1.31,1.43,Steel,X*s,6)
            L.beam((-24,91*s,6),(-24,-91*s,169),2.6,2.77,Steel)
        for i,z in enumerate([8,54,93,128,165]):
            L.box((0,0,z),(51,188,3.8),Mist)
            if L.hi:L.box((25.71,0,z),(1.54,187,4.3),Aluminium)
        for s in (-1,1):
            L.box((-22,53*s,178),(3.8,4.1,57.3),Iron)
        L.flatSign((-18,0,205),126,55,'pharmacy')
        for j in range(3):
            y=(j-1)*59
            carton(L,(0,y,10),(41,52,36),-1.6+j,'carton' if j!=1 else 'supply')
        if not L.hi:
            for i,z in enumerate([56,95,130]):
                for j in range(5):
                    y=-72+j*36
                    packet(L,(2,y,z),i+j,(33,34,23.1))
            return
        for j in range(3):
            y=58*(j-1)
            if j==1:
                case(L,(2,y,56),(33,46,31),1,True)
            else:
                carton(L,(0,y,56),(33,47,30),1.37-j,'supply')
        for i,z in enumerate([95,130]):
            for j in range(6):
                y=-74.3+j*29.84
                if (i,j) in ((0,3),(1,1),(1,5)):
                    for k in range(3):
                        bottle(L,(9 if k!=1 else 4,y+(k-1)*8.71,z),17.81+1.4*k,3.77,Ice if j!=1 else Jar,Blue if k!=1 else Pearl,'tag' if k%2 else 'seal')
                else:
                    for step in range(2 if i or j%3==0 else 3):
                        packet(L,(6+.41*step,y,z+step*8.46),i*2+j%3,(23,27.1,8.46),-2+step*1.7)
            if i:
                for s in (-1,1):
                    for dy in [0,11.4]:
                        bottle(L,(-11,s*(64.7+dy),z),26.1,4.11,Ice,Blue,'seal')
        for s in (-1,1):
            bag(L,(4,61*s,167),4.4*s,True)
        clipboard(L,(1,0,167),-8,'notice')

def boards(L,p,angle):
    # Two distinct panel faces and several loose sheets pinned to a trestle.
    with L.at(p,angles=(0,0,angle)):
        L.collider((0,0,105),(17,366,210))
        for y in (-163,24,164):
            L.tubeRail((0,y,0),(0,y,198),3.1,Aluminium)
            if L.mid:
                L.tubeRail((-21,y,2),(27,y,2),2.97,Steel)
                L.tubeRail((21,y,2),(0,y,72),1.74,Iron)
                L.tubeRail((-19,y,2),(0,y,62),1.74,Iron)
        L.box((-1,0,130),(4.57,366,145),Reef,L.pick(.72,0,0))
        L.flatSign((3.11,109,132),131,131,'map',frame=Steel)
        L.flatSign((3.11,-71,143),211,105.5,'board',frame=Steel)
        if L.mid:
            L.box((4.74,0,58),(14,366,3.91),Slate)
            L.rect((1.91,-142,74),39,24,'log')
            L.rect((2.21,-84,74),48,24.1,'notice')
            L.rect((1.91,-38,74),34,24,'seal')
            L.rect((3.41,12,74),43,26,'dispatch')
            if L.hi:
                for y in [-173,33,164]:
                    L.pin((4.16,y,192),1.63,.93,Brass,X,6)
                for j,tint in enumerate([Blue,Reef,Ruddy]):
                    L.rod((6+1.63*j,-47,61),(6+1.63*j,-32,61),.83,tint,6)
                    L.rod((6+1.63*j,-32,61),(6+1.63*j,-28,61),.91,Pearl,6)
                for y in [-120,93]:
                    L.box((8.1,y,202),(14,61,4.3),Slate,.91)
                    L.box((12.1,y,199.4),(7,54,1.41),CreamLamp)
                for y in [-150,119]:
                    L.box((-5,y,128),(6.1,1.89,128),Iron)

def lamp(L,p):
    if not L.hi:return
    with L.at(p):
        L.rod(O,Z*3,9.3,Slate,10)
        L.pipe([(0,0,1),(-7,1,29),(6,3,44),(17,3,46)],1.27,Reef,6)
        with L.at((17,3,44),angles=(0,-19,0)):
            L.lathe(O,[(-7,9),(-6.4,9.3),(0,6),(3,2.4)],Pine,12)
            L.disc(-7.23*Z,8.1,CreamLamp,-Z,12)

def dispatch(L,p,angle):
    with L.at(p,angles=(0,0,angle)):
        table(L,218,87,79,Slate)
        radio(L,(-7,57,79),-9)
        chair(L,(77,-8,0),164,Cuff)
        if L.mid:
            L.box((0,-5,79.18),(69,68,.36),Paper)
            L.rect((0,-5,79.44),67.1,67.1,'map',Z,X)
            clipboard(L,(22,-26,79.56),-9)
            bag(L,(-6,-76,79),11,True)
            case(L,(-5,47,0),(47,61,38),-5,False)
        if L.hi:
            lamp(L,(-22,-45,79))
            bottle(L,(6,-52,79),23,3.91,Ice,Blue,'seal')
            L.box((31,39,80.41),(14.37,21.1,2.82),Gasket,.77,angles=(0,0,-12))
            L.rect((31,39,81.89),16,8,'tag',Z,X)
            for i in range(2):
                tube=Iron if i==0 else Blue
                L.rod((9+i*2,-45,79.72),(24+i*2,-41,79.72),.69,tube,5)

def intake(L,p,angle):
    with L.at(p,angles=(0,0,angle)):
        table(L,211,79,78,Pearl,True)
        chair(L,(-73,14,0),-17,SlateCloth)
        for y in (-91,91):
            L.tubeRail((-31,y,71),(-31,y,182),1.86,Stainless)
        L.tubeRail((-31,-91,183),(-31,91,183),1.87,Steel)
        L.flatSign((-29,0,156),124,57,'entry',both=True)
        L.collider((-31,0,153),(7,127,58))
        if L.mid:
            clipboard(L,(11,-14,78),4)
            clipboard(L,(-9,33,78),-34,'notice')
            bag(L,(-4,73,78),-7,True)
            bottle(L,(2,-81,78),22,4.9,Ice,Pearl,'seal',True)
            bottle(L,(-14,-80,78),19,4.13,Bottle,Blue,'seal')
            L.box((-6,-51,86.51),(28,31,17),Blue,L.pick(1.13,0,0))
            L.rect((8.14,-51,86.51),28,13,'cool')
            L.box((-6,-51,95.3),(29.41,31.9,2.7),Pearl,L.pick(.87,0,0))
        if L.hi:
            lamp(L,(-21,9,78))
            L.box((22,20,78.73),(15.1,12.7,1.47),Saffron)
            L.rect((22,20,79.58),11,14,'log',Z,X)
            for i in range(3):L.rod((6+i,9+i*2,78.84),(20+i,9.7+i*2,78.84),.67,Blue if i%2 else Pencil,6)
        case(L,(137,86,0),(46,63,41),-4,True,True)

def treatment(L,p,angle):
    with L.at(p,angles=(0,0,angle)):
        table(L,161,66,79,Mist,False,Stainless)
        L.collider((-4,-49,96),(48,49,32))
        case(L,(-4,-49,79),(41,47,31),-2,True)
        if L.mid:
            bag(L,(-3,48,79),6,False)
            for i,t in enumerate([Jar,Ice,Bottle]):
                bottle(L,(-11,11.27*i-14,79),16.7+i*2.7,4.6,t,Blue if i else Pearl,'seal',i==1)
            L.box((11,0,80.17),(21,34,2.34),Foil,L.pick(.81,0,0))
            L.box((11,0,81.39),(18,31,.74),Pearl)
            case(L,(-2,20,0),(43,68,33),-3)
            if L.hi:
                for i in range(3):
                    packet(L,(9,i*9-10,81.81),i,(13,7.9,3.11),-7+i*3)
                for t in (-1,1):
                    L.rod((33.1,t*55,66),(33.1,t*57,78),1.41,Slate,5)
