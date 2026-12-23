"""Small-room furniture and fittings for apartments and field offices."""
from workshop import *
from softgoods import cushion
from quay import cup

Enamel=paint('d5d0c3',.48,.21,.53)
Laminate=paint('a39b85',.61,.08,.56)
Brass=paint('a18a62',.44,.63,.64)
Porcelain=paint('d8d2c2',.26,.08,.22)
Veneer=paint('ccbda3',.68,.04,.5,tex='planks')
Paper=paint('ddd6be',.87,.01,.17)

def handle(L,p,wide,vertical=False,m=Iron):
    u=Z if vertical else Y
    a=v(p)-u*wide*.5;b=v(p)+u*wide*.5
    L.pipe([a,a+X*3.06,b+X*3.06,b],.92,m,L.pick(7,4,3),caps=False)
    if L.hi:
        for center in (a,b):L.pin(center,1.31,.53,m,X,7)

def knobs(L,p,m):
    L.pin(p,1.71,.96,m,X,L.pick(9,5,4))
    L.pin(v(p)+X*.62,.89,1.07,Iron,X,L.pick(6,4,4))
    L.pin(v(p)+X*1.61,1.89,1.26,m,X,L.pick(10,6,4))

def tidytin(L,p,h,r,tint):
    with L.at(p):
        L.lathe(O,[(0,r),(.69,r),(h-.69,r),(h,r)],Steel,L.pick(9,6,4),cols=[Steel,tint,Steel])
        if L.hi:
            L.disc((0,0,h+.062),r*.74,Pewter,Z,8)
            L.rect((r+.06,0,h*.53),r*.91,h*.39,'tag')

def carton(L,p,size,yaw):
    with L.at(p,angles=(0,0,yaw)):
        x,y,h=size
        L.box((0,0,h*.5),size,paint('a58d69',.78,.01,.59))
        L.rect((x*.5+.11,0,h*.5),y*.996,h*.994,'box')
        if L.hi:
            L.rect((0,0,h+.12),x,y*.133,Khaki,Z,-Y)
            L.rect((0,y*.5+.14,h*.5),x*.76,h*.53,'freight',Y)

def shelf(L):
    L.radius=12;L.strength=.4
    frame=paint('4d6066',.59,.37)
    tray=paint('9a9b91',.61,.4)
    for s in (-1,1):
        for t in (-1,1):
            x=s*19.71;y=t*59.11
            L.box((x,y,90.34),(2.43,4.76,180.68),frame)
            if L.mid:
                L.box((x-1.11*s,y+1.93*t,90.37),(4.86,.86,180.74),frame)
                L.box((x,y,1.21),(4.01,5.04,2.42),Gasket)
            if L.hi and s==1:
                for z in np.arange(6.41,179,8.33):L.disc((x+1.28,y,z),.42,Obsidian,X,5,ry=.88)
        if L.mid:
            L.beam((-19.33,58.4*s,12.41),(-19.33,-58.4*s,167.68),2.21,1.11,Pewter,normal=X)
    for j,z in enumerate([8.41,47.26,88.36,131.18,173.12]):
        L.box((0,0,z),(38.33,117.44,2.8),tray,L.pick(.41,0,0))
        if L.hi:
            for t in (-1,1):
                L.pin((20.88,t*59.1,z),1.11,.49,Bolt,X,6)
            L.box((19.18,0,z-.84),(1.11,115.33,3.54),fade(frame,1.28))
    for x,y,z,dx,dy,h,a in [(1.13,-31.49,9.84,33.11,50.13,32.24,2.11),(-.78,22.64,9.84,31.26,47.11,30.77,-4.71),
         (.11,31.33,48.71,29.61,44.84,26.86,-2.61),(-1.41,-33.11,89.81,31.26,33.41,29.47,6.37),
         (1.36,27.34,132.61,25.39,46.19,21.13,-2.56)]:
        carton(L,(x,y,z),(dx,dy,h),a)
    if L.mid:
        for j in range(4):
            tidytin(L,(7.46,-47.33+12.05*j,48.73),16.47,5.41,[Olive,Oxide,Slate,Oxide][j])
            if j<2 and L.hi:tidytin(L,(7.43,-47.74+12.05*j,65.21),11.29,5.11,Khaki)
        # One set of archived records and a folded cloth on the upper tray.
        for j in range(5):
            tint=[Navy,Slate,Oxide,Olive,Iron][j]
            y=5.61+6.78*j
            with L.at((1.87,y,89.83),angles=(-4 if j==4 else .61,0,j*.57)):
                L.box((0,0,15.36),(24.14,6.41,30.72),tint,L.pick(.33,0,0))
                L.rect((0,0,30.82),22.79,4.99,fade(Paper,.82),Z,-Y)
                L.rect((12.16,0,22.42),4.13,7.31,'tag')
                if L.hi:L.disc((12.19,0,5.74),1.4,Black,X,8)
        L.box((0,-27.1,136.47),(30.61,41.31,7.66),cloth('686b61'),L.pick(2.84,0,0),angles=(0,0,5.66))
        L.box((-.38,-27.1,143.94),(29.28,41.12,7.56),cloth('878064'),L.pick(2.76,0,0),angles=(0,0,-5.24))

def chair(L):
    upholstery=cloth('4b5c61')
    if L.far:
        L.box((0,0,43.89),(49.74,46.31,9.87),upholstery)
        L.box((-22.74,0,68.91),(7.81,47.16,46.44),upholstery,angles=(0,-6,0))
        L.rod((0,0,1.41),(0,0,42.71),6.31,Iron,5)
        return
    L.pin((0,0,6.41),6.16,15.46,Gasket,Z,9)
    L.pin((0,0,20.23),3.12,18.21,Steel,Z,8)
    for i in range(5):
        d=az(i*tau/5);u=az(i*tau/5+pi/2)
        L.beam(Z*11.83,d*27.33+Z*6.38,4.14,3.77,Gasket)
        L.rod(d*26.43-u*1.61+Z*3.83,d*26.43+u*1.61+Z*3.83,3.86,Rubber,L.pick(7,5,4))
        if L.hi:L.disc(d*26.43+u*1.81+Z*3.83,1.57,Steel,u,6)
    L.box((0,0,39.21),(43.61,42.21,5.67),Gasket,L.pick(1.74,0,0))
    L.pipe([(-2.31,0,36.73),(-23.76,0,36.61),(-26.48,0,42.19),(-28.13,0,72.11)],2.03,Gasket,6)
    cushion(L,(1.13,0,44.36),(48.21,47.61,10.94),upholstery,shape=.41,detail=.72)
    cushion(L,(-23.84,0,72.57),(41.71,45.47,9.11),upholstery,angles=(0,84,0),detail=.72)
    if L.hi:
        L.rod((1.21,6.21,38.19),(2.41,25.42,35.9),.61,Steel,5)
        L.box((2.61,27.71,35.72),(3.04,6.77,1.51),Gasket,.36)

def desk(L):
    L.radius=10;L.strength=.41
    body=paint('656e67',.52,.36)
    face=paint('768175',.53,.39)
    L.box((-31.71,0,74.11),(69.61,133.61,4.47),Veneer,L.pick(.79,0,0))
    L.box((-61.34,0,51.61),(3.46,121.41,42.11),body,L.pick(.69,0,0))
    L.box((-32.71,-42.71,38.31),(58.11,39.06,68.73),body,L.pick(.74,0,0))
    L.box((-32.71,-42.71,3.61),(52.31,34.36,7.22),Iron)
    for x in (-58.11,-6.11):
        L.box((x,59.31,36.51),(5.07,5.21,73.02),body,L.pick(.64,0,0))
        if L.hi:L.box((x,59.31,1.64),(5.51,5.51,3.27),Iron)
    L.box((-30.31,59.51,15.61),(54.78,3.86,3.31),body)
    L.box((-31.71,17.26,68.41),(58.41,77.13,7.47),face,L.pick(.33,0,0))
    if L.mid:
        for j in range(3):
            z=15.69+22.17*j
            extended=4.31 if j==2 else 0
            L.box((-3.44+extended*.5,-42.74,z),(2.77+extended,37.44,21.23),face,L.pick(.46,0,0))
            handle(L,(-2.16+extended,-42.71,z+4.41),14.84,False,Steel)
            if L.hi:L.rect((-1.93+extended,-42.71,z-3.74),8.43,3.41,'tag')
        handle(L,(-2.54,17.33,68.41),13.11,False,Iron)
    with L.at((33.71,18.47,.21),angles=(0,0,167.81)):chair(L)
    if L.mid:
        for j in range(3):
            with L.at((-40.31,-40.12,76.37+3.06*j),angles=(0,0,-8+j*4.11)):
                L.box((0,0,1.54),(30.61,22.17,3.08),[Green,Ruddy,Navy][j])
                L.box((.49,0,1.54),(30.11,21.73,2.46),Paper)
                if L.hi:L.rect((-.86,0,3.13),9.74,3.49,'serial',Z,X)
        for j in range(3):
            with L.at((-21.13,9.14,76.41+j*.117),angles=(0,0,j*6.47-5)):
                L.rect((0,0,0),20.31,28.17,Paper,Z,-X)
                if j==2:
                    L.rect((8.13,0,.071),16.41,3.43,'serial',Z,-X)
                    for i in range(7):L.rect((4.83-1.61*i,0,.081),14.37,.31,fade(Pewter,.91),Z,X)
        cup(L,(-36.71,47.91,76.39),Cream)
        if L.hi:
            L.pin((-14.71,-9.41,76.84),.41,14.61,Iron,unit((-1,.19,0)),6)
            L.pin((-53.84,23.41,76.36),4.17,9.64,Steel,Z,10)
            for i in range(4):
                p=v((-53.84,23.41,84.61))+az(i*pi/2)*1.27
                L.rod(p,p+az(i*pi/2)*2.71+Z*(7.53+sin(i)),.44,[Olive,Ruddy,Iron,Khaki][i],5)

def plate(L,p,size=11.4):
    L.lathe(p,[(0,size*.68),(.73,size*.71),(2.31,size),(2.91,size),(1.41,size*.71)],
            Porcelain,n=L.pick(11,7,5))
def sink(L):
    L.radius=10;L.strength=.32
    cabinet=paint('819185',.57,.14,.56)
    doors=paint('9ca597',.54,.12,.58)
    top=paint('bab3a1',.47,.05,.68,tex='concrete')
    steel=paint('aeb4ac',.37,.71,.39)
    L.box((-1.36,0,5.14),(51.14,122.63,10.28),fade(cabinet,.74))
    # Recessed workspace. The sink basin is enclosed, with an actual cutout.
    L.box((-2.13,0,38.14),(55.13,126.41,58.43),cabinet,L.pick(.71,0,0))
    L.box((-28.13,0,76.43),(3.13,126.41,23.77),cabinet)
    for s in [-1,1]:
        L.box((-2.13,61.64*s,76.43),(54.91,3.11,23.77),cabinet)
        p=v((26.63,31.47*s,48.62))
        L.box(p,(2.86,61.97,77.71),doors,L.pick(.53,0,0))
        if L.mid:
            handle(L,(27.94,6.53*s,70.31),15.71,True,Pewter)
            L.box((28.12,31.47*s,48.17),(.67,45.63,60.89),fade(doors,.89),L.pick(.21,0,0))
    L.box((-28.91,0,96.43),(3.08,128.51,13.07),top,L.pick(.67,0,0))
    # Basin X = -17..21, Y = -49..5.5.
    for x0,x1,y0,y1 in [(-30.11,-17,-64.31,64.31),(21,30.71,-64.31,64.31),(-17,21,-64.31,-49),(-17,21,5.5,64.31)]:
        L.box(((x0+x1)*.5,(y0+y1)*.5,89.69),(x1-x0,y1-y0,4.51),top)
    pos=v((2,-21.75,0))
    L.box(pos+Z*71.36,(34.41,50.61,1.41),steel,L.pick(.61,0,0))
    for s in (-1,1):
        L.box((2+18.74*s,-21.74,81.29),(1.27,54.44,21.37),steel)
        L.box((2,-21.74+s*26.71,81.29),(37.73,1.31,21.28),steel)
        L.box((2+19.57*s,-21.74,92.03),(3.06,57.84,1.46),steel,L.pick(.37,0,0))
        L.box((2,-21.74+s*27.34,92.03),(37.31,2.91,1.46),steel,L.pick(.37,0,0))
    L.box((1.31,32.96,92.21),(42.17,51.41,.84),steel,L.pick(.33,0,0))
    L.pipe([(-22.8,-22.41,91.74),(-22.8,-22.41,104.31),(-20.3,-22.41,108.44),(-16.41,-22.41,110.14),
            (-8.39,-22.41,110.14),(-5.71,-22.41,106.24)],1.26,Bolt,L.pick(9,6,4))
    if L.mid:
        L.pin((-22.81,-22.41,92.03),2.54,5.11,Steel,Z,9)
        for s in (-1,1):
            p=v((-22.8,-22.41+s*8.46,91.91))
            L.pin(p,2.71,3.76,Pewter,Z,8)
            L.pin(p+Z*3.54,3.11,1.51,Galv,Z,9)
            L.disc(p+Z*5.13,1.09,Red if s>0 else Navy,Z,7)
        for j in range(8):
            L.box((1.51,13.41+5.51*j,92.94),(36.58,1.24,.99),Steel,L.pick(.37,0,0))
        L.disc(pos+Z*72.13,3.61,Iron,Z,11)
        L.disc(pos+Z*72.21,2.66,Pewter,Z,11)
        if L.hi:
            for i in range(5):L.disc(pos+Z*72.27+az(i*tau/5)*1.81,.51,Obsidian,Z,6)
            plate(L,(4.71,36.41,93.44))
            plate(L,(4.31,36.11,95.07))
            cup(L,(-9.13,18.71,93.44),Porcelain)
            L.box((-21.54,13.73,94.11),(7.14,11.86,4.21),cloth('c8ab60'),.73,angles=(0,0,-4.19))

def stove(L):
    L.radius=9;L.strength=.36
    steel=paint('bdc1bb',.42,.51)
    glass=fade(Window,.61)
    L.box((-.71,0,5.21),(53.71,55.91,10.42),Iron)
    L.box((-2.14,0,47.61),(54.67,60.09,82.31),Enamel,L.pick(1.14,.91,0))
    L.box((-.54,0,88.71),(58.82,60.67,3.61),steel,L.pick(.77,0,0))
    L.box((-28.63,0,91.24),(2.64,60.17,5.43),Enamel,L.pick(.51,0,0))
    L.box((26.52,0,15.51),(3.56,59.41,13.77),Enamel,L.pick(.41,0,0))
    L.box((26.52,0,49.19),(3.56,59.41,52.61),Gasket,L.pick(.71,0,0))
    L.rect((28.51,0,46.89),51.53,34.37,glass)
    L.box((26.21,0,81.36),(3.56,59.41,10.72),Enamel,L.pick(.53,0,0))
    for s in (-1,1):
        for t in (-1,1):
            p=v((13.26*s,14.23*t,90.57))
            r=11.04 if s==t else 8.67
            L.disc(p,r+1.19,Pewter,Z,L.pick(13,9,6))
            L.pin(p,r,1.63,Gasket,Z,L.pick(11,8,5))
            if L.hi:
                L.disc(p+Z*1.71,r*.88,fade(Iron,.66),Z,12)
                L.disc(p+Z*1.79,r*.76,Gasket,Z,11)
                L.disc(p+Z*1.86,.88,fade(Red,.69),Z,7)
    if L.mid:
        handle(L,(28.26,0,69.96),44.31,False,Steel)
        for j in range(5):
            p=v((27.84,-23.74+j*9.41,81.46))
            L.pin(p,3.41,1.14,Steel,X,10)
            L.pin(p,2.81,3.41,Iron,X,10)
            if L.hi:L.rect(p+X*3.49+Z*1.61, .44,1.63,Cream)
        L.pin((28.11,23.21,81.39),1.21,.93,Red,X,7)
        for s in [-1,1]:
            L.rect((10.69,30.11*s,78.51),22.41,8.13,'grate',Y*s)
        L.rect((-29.51,0,72.41),31.28,13.81,'grate',-X)
        if L.hi:
            for z in (36.21,44.11,52.01):
                L.rect((28.59,0,z),44.38,.58,fade(Steel,.46))
            L.rect((28.61,0,26.17),17.81,3.61,orig('brand').crop(.21,.17,.76,.39))
            L.rect((28.41,0,18.51),38.64,2.14,Gasket)

def closet(L):
    L.radius=13;L.strength=.35
    frame=fade(Veneer,.91)
    doors=paint('d8cfb5',.69,.06,.36,tex='planks')
    L.box((-1.61,0,5.64),(53.77,114.64,11.28),fade(frame,.74))
    L.box((-2.17,0,101.91),(54.81,121.46,184.84),frame,L.pick(1.44,.81,0))
    for z in [10.51,195.16]:
        L.box((-.41,0,z),(59.88,124.21,4.61),woodcut(18+int(z)),L.pick(.51,0,0))
    for s in (-1,1):
        with L.at((26.62,s*59.61,0),angles=(0,0,-2.1 if s==-1 else 0)):
            y=-s*29.31
            L.box((0,y,102.91),(3.28,58.31,179.91),fade(doors,.98+.04*s),L.pick(.69,0,0))
            if L.mid:
                for t in [-1,1]:
                    L.box((1.97,y+25.67*t,102.87),(1.71,6.13,178.79),woodcut(37+s+t),L.pick(.31,0,0))
                for z in (17.17,66.94,188.91):
                    L.box((1.96,y,z),(1.62,46.71,6.87),woodcut(37+s+int(z)),L.pick(.33,0,0))
                if L.hi:
                    for z,h in [(42.14,39.34),(127.84,111.38)]:
                        L.box((1.76,y,z),(.88,41.77,h),fade(doors,1.04),.27)
                    for z in [26.41,98.71,176.33]:
                        L.pin((.89,.24*s,z),1.19,8.74,Brass,Z,7)
                handle(L,(2.21,-s*52.63,101.33),18.74,True,Brass)
                if L.hi:
                    L.disc((3.21,-s*54.64,82.31),1.49,Iron,X,7)
                    L.disc((3.29,-s*54.64,82.31),.87,Brass,X,7)

def dineChair(L,kind):
    oak=woodcut(31+kind)
    dark=fade(oak,.83)
    if kind==1:
        oak=paint('8a9782',.62,.08,.73)
        dark=fade(oak,.88)
    if kind==2:
        oak=fade(woodcut(53),.74)
        dark=fade(oak,.91)
    L.box((1.21,0,45.01),(41.41,41.71,3.21),oak,L.pick(.81,0,0))
    for s in [-1,1]:
        y=17.39*s
        L.beam((-19.31,y,0),(-17.92,y,44.54),4.21,4.11,dark,normal=X)
        L.beam((20.11,y,.01),(17.96,y,44.54),3.91,4.01,dark,normal=X)
        L.beam((-17.89,y,44.31),(-22.97,y,89.84),4.21,3.94,oak,normal=X)
        if L.mid:
            L.box((.01,y,41.32),(36.69,3.11,6.97),dark)
            L.box((.51,y,17.29),(38.12,2.04,2.57),dark)
    if L.mid:
        L.box((-22.71,0,86.51),(3.51,38.33,8.61),oak,L.pick(.43,0,0),angles=(0,-6.4,0))
        L.box((-19.19,0,55.71),(3.14,37.61,4.33),oak,angles=(0,-6.4,0))
        for i in range(-1,2):
            L.box((-20.84,8.14*i,69.46),(2.42,4.09,26.73),oak,angles=(0,-6.4,0))
    else:L.box((-20.11,0,72.14),(3.21,38.11,31.47),oak,angles=(0,-6.4,0))

def dine(L):
    L.radius=14;L.strength=.41
    for s in (-1,1):
        for t in (-1,1):
            L.box((37.61*s,61.84*t,37.27),(7.26,7.16,74.54),woodcut(s*11+t),L.pick(.67,0,0))
        L.box((37.61*s,0,67.17),(3.77,121.81,11.36),woodcut(31+s))
        L.box((0,61.84*s,67.17),(73.23,3.77,11.36),woodcut(81+s))
    L.box((0,0,75.44),(89.11,138.16,4.16),fade(Wood,1.11),L.pick(.93,0,0))
    for x,y,a,i in [(54.71,28.74,184,1),(57.21,-27.41,172,0),(-56.81,-22.71,16,2),
                    (-9.11,78.43,-83,0),(6.13,-76.87,93,2)]:
        with L.at((x,y,.11),angles=(0,0,a)):dineChair(L,i)
    if L.mid:
        # Runner and place settings left as the occupants departed.
        L.box((0,0,77.71),(34.87,136.11,.34),cloth('829083'))
        for s in [-1,1]:
            L.rect((s*14.19,0,77.94),128.71,1.34,cloth('c5b795'),Z,X)
        plate(L,(28.79,-27.77,77.58))
        plate(L,(-26.31,-22.61,77.58))
    if L.hi:
        cup(L,(21.31,-47.73,77.61),Porcelain)
        cup(L,(-31.66,-2.61,77.61),Porcelain)
        L.box((5.64,34.11,78.68),(17.44,22.36,1.49),cloth('d3c7b9'),.43,angles=(0,0,-8.51))
        L.lathe((.81,-1.43,77.89),[(0,4.53),(1.61,5.61),(12.48,4.93),(15.56,2.31),(19.11,2.41)],
                paint('73928e',.31,.14),10)
        L.disc((.81,-1.43,97.09),1.81,Iron,Z,9)
        for s in [-1,1]:L.box((28.84,-27.71+s*13.88,77.91),(17.41,1.21,.51),Galv)

MODELS=dict(Shelf=shelf,Desk=desk,Sink=sink,Stove=stove,Closet=closet,Dine=dine)
if __name__=='__main__':run(MODELS)
