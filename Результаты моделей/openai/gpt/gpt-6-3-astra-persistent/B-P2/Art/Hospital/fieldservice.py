"""Generator, water storage, wash point and approach furniture."""
from store import *
from canvas import guy

def radiator(L,x,y,z,width,height,normal):
    L.rect((x,y,z),width,height,'grille',normal)
    if L.hi:
        side=unit(np.cross(normal,Z))
        p=v([x,y,z])
        for s in (-1,1):
            t=p+s*width*.5*side
            L.beam(t-Z*height*.5,t+Z*height*.5,3.8,2.1,Steel,normal=side)
            t=p+s*height*.5*Z
            L.beam(t-side*width*.5,t+side*width*.5,3.8,2.1,Steel)

def genset(L,p,angle):
    with L.at(p,angles=(0,0,angle)):
        L.collider((0,0,83),(306,151,166))
        L.box((0,0,23),(306,151,28),Reef,L.pick(2.07,0,0))
        L.box((0,0,101),(290,141,127),Pine,L.pick(3.71,0,0))
        L.box((0,0,164),(298,148,5.6),Moss,L.pick(1.71,0,0))
        for t in (-1,1):
            L.box((0,t*56,8),(306,17,15.78),Iron)
            radiator(L,145.31*t,0,101,103,92,X*t)
            if L.mid:
                for x in (-102,102):
                    L.box((x,t*71,101),(67,2.79,106),Moss)
                    radiator(L,x,72.61*t,101,56,78,Y*t)
                L.box((0,t*71,101),(125,2.81,104),Pine)
                L.rect((-23*t,t*72.61,101),55,26,'relay',Y*t)
                L.rect((37*t,t*72.61,118),41,27,'control',Y*t)
                L.rect((39*t,t*72.61,81),24,21,'tag',Y*t)
                for x in (-126,-49,48,128):L.box((x,t*76.2,28),(13.1,3.91,8.4),Honey)
                if L.hi:
                    L.box((0,73.31*t,101),(2.87,2.34,105),Iron)
                    for x in (-59,59):
                        for z in (71,131):
                            L.box((x,73.67*t,z),(5.4,2.7,12),Bar)
                            L.pin((x,74.71*t,z),1.81,2.34,Bolt,t*Y,6)
                    L.pin((24*t,72.54*t,85),2.87,2.71,Red,t*Y,8)
                    L.pin((54*t,72.54*t,105),1.27,1.34,OrangeLED,t*Y,7)
                    for x in [-139,139]:
                        L.box((x,t*71.8,102),(7.2,5.41,126),OliveFrame)
                        L.pin((x,75*t,64),1.78,1.21,Steel,t*Y,6)
            if L.mid:
                L.tubeRail((-80,45*t,166),(80,45*t,166),3.16,Iron)
                L.pipe([(-28,53*t,164),(-28,53*t,177),(-23,53*t,182),(4,53*t,182),(9,53*t,177),(9,53*t,164)],2.3,Iron,6)
        L.rod((93,-26,163),(93,-26,185),14,Iron,L.pick(11,7,5))
        L.pipe([(93,-26,177),(93,-26,206),(98,-26,211),(116,-26,211)],7.64,Steel,L.pick(9,6,4))
        L.disc((116.17,-26,211),6.79,Black,X,9)
        if L.hi:
            L.rod((1,0,166),(1,0,173),11,Steel,10)
            L.rod((1,0,173),(1,0,175),10,Iron,10)
            L.rect((-53,0,166.91),51,52,'grille',Z,X)
            for x in (4,8):
                seg=v([(0,79,103),(0,84,66),(2,91,37),(6,108,5),(21,123,1),(80,130,1),(119,138,1),(146,173,1),(152,228,1),(142,314,1),(150,491,1),(178,616,1),(163,716,1),(171,759,6),(176,789,8)])
                seg[:,0]+=x-31
                L.pipe(seg,1.96,Reef if x==4 else Gasket,6,samples=27)
    # A lightweight trailer-style cable spool on a support skid.
    with L.at(v(p)+v([234,-48,0]),angles=(0,0,18)):
        L.collider((0,0,49),(96,78,98))
        L.rod((0,-31,47),(0,31,47),39,Gasket,L.pick(15,9,6))
        for t in (-1,1):
            L.rod((0,27*t,47),(0,32*t,47),46,Steel,L.pick(16,10,6))
            if L.mid:
                L.rod((0,32*t,47),(0,35*t,47),9,Iron,8)
                for j in range(5):
                    a=tau*j/5
                    q=v([cos(a)*29,32.2*t,sin(a)*29+47])
                    L.disc(q,8.41,Gasket,Y*t,7)
            L.box((0,t*37,2.31),(94,5.77,4.62),Moss)
            for s in (-1,1):
                L.tubeRail((0,t*37,47),(s*42,t*37,4.1),2.17,Bar)
        if L.hi:
            for y in range(-23,24,7):
                L.rod((0,y-1.11,47),(0,y+1.11,47),40.93,Iron,13)

def pallet(L,p,length=122,width=105,angle=0):
    a=length*.5;b=width*.5
    with L.at(p,angles=(0,0,angle)):
        if L.far:L.box((0,0,7),(length,width,14),Wood);return
        for y in (-b+8,0,b-8):
            L.box((0,y,5.31),(length-1,15.87,10.61),woodcut(18+int(y)))
            if L.hi:L.box((0,y,1.47),(length,16.91,2.94),woodcut(120+int(y)))
        for j in range(L.pick(8,4,3)):
            dist=length/L.pick(8,4,3)
            x=-a+(j+.5)*dist
            L.box((x,0,12.27),(dist-2.27,width,3.46),woodcut(j+128))
            if L.hi:
                for sign in (-1,1):L.pin((x,(b-6)*sign,13.9),.77,.27,Iron,Z,5)

def cistern(L,p,angle):
    # Palleted translucent-looking water bladders inside tubular cages.
    with L.at(p,angles=(0,0,angle)):
        L.collider((0,0,61),(122,109,122))
        pallet(L,O)
        L.box((0,0,65.72),(117.1,104.1,103.41),Mist,L.pick(7.41,4.1,0))
        if L.mid:
            for x in (-21,17):
                L.box((x,0,118.6),(14.6,81.7,2.87),Ice,L.pick(1.17,0,0))
            for z in [19.7,64,110.4]:
                L.pipe([(60,-47,z),(60,47,z),(55,53.1,z),(-55,53.1,z),(-60,47,z),(-60,-47,z),(-55,-53.1,z),(55,-53.1,z)],1.26,Steel,L.pick(6,4,4),closed=True)
            L.rod((0,0,117),(0,0,124),14.7,Blue,9)
            L.rect((0,52.51,78),38,29,'tag',Y)
            L.rect((0,-52.51,78),38,29,'tag',-Y)
            for s in (-1,1):
                for x in np.linspace(-52,52,L.pick(7,4,3)):
                    L.tubeRail((x,53*s,12),(x,53*s,116),1.16,Steel)
                for y in np.linspace(-43,43,L.pick(6,3,2)):
                    L.tubeRail((60*s,y,12),(60*s,y,116),1.16,Steel)
        if L.hi:
            L.pipe([(58,0,32),(67,0,32),(70,0,29),(70,0,23)],3.81,Steel,8)
            L.rod((67,0,34),(67,0,42),2.4,Iron,7)
            L.box((67,0,42),(4.5,23,2.67),Blue,.84)
            L.rod((0,0,124),(0,0,125.3),10.57,DarkBlue,10)
            for x in (-51,52):
                L.box((x,0,118.7),(3.4,107,2.7),Steel)
        L.rect((58.73,-17,84),31.14,25,'seal',X)

def washstand(L,p,angle):
    with L.at(p,angles=(0,0,angle)):
        L.collider((0,0,47),(71,178,94))
        L.box((0,0,19),(66,171,4.41),Steel)
        L.box((0,0,82),(69,174,11),Mist,L.pick(2.31,0,0))
        L.box((-31,0,109),(5.4,175,53),Steel,L.pick(1.33,0,0))
        for s in (-1,1):
            for t in (-1,1):
                L.tubeRail((30*t,82*s,1),(30*t,82*s,84),2.71,Aluminium)
                if L.mid:L.box((30*t,82*s,3),(6.1,6.1,6.11),Gasket)
            q=v([4,41*s,87.6])
            L.box(q,(49,59,3.1),Stainless,L.pick(1.36,0,0))
            L.box(q+Z*1.41,(42,51,1.71),Slate)
            if L.mid:
                L.box(q+Z*1.81,(34,44,1.46),Aluminium)
                L.disc(q+Z*2.7,3.7,Iron,Z,8)
                L.pipe([(-22,41*s,87),(-22,41*s,111),(-19,41*s,115),(-4,41*s,115),(0,41*s,111),(0,41*s,106)],1.91,Stainless,6)
                for t in (-1,1):
                    L.rod((-22,41*s+13*t,87),(-22,41*s+13*t,93),2.17,Steel,7)
                    L.rod((-22,41*s+13*t,93),(-22,41*s+13*t,95),3.7,Red if t<0 else Blue,7)
                L.box((0,46*s,43),(48,41,43),Pine,L.pick(2.17,0,0))
                L.rect((24.17,46*s,42),21,25,'tag',X)
            if L.hi:
                L.pipe([(0,41*s,75),(0,41*s,72),(-8,41*s,66)],2.81,Steel,6)
        if L.hi:
            bottle(L,(-11,0,87.61),21,4.33,Ice,Blue,'seal',True)
            bottle(L,(9,0,87.61),18,4.11,Ice,Pearl,'seal',True)
            for s in (-1,1):
                L.rect((-28.11,41*s,115),23,32,'notice',X)
            for i in range(2):
                L.box((11,78,90+i*4.4),(34,14,4.91),Textile,1.41)
    with L.at(v(p)+Y*101,angles=(0,0,-13)):
        L.collider((0,0,32),(47,47,64))
        L.lathe(O,[(1,19),(2,21),(56,22),(61,24),(63,21)],DarkBlue,L.pick(14,8,5))
        L.rod(Z*63,Z*66,24,Steel,L.pick(13,7,5))
        if L.hi:
            L.rod((0,0,66),(0,0,68),6.4,Iron,8)
            L.rect((21.83,0,32),16,21,'tag',X)

def standard(L,p):
    # Field beacon on a staked mast, with wind-aligned unit colors.
    with L.at(p):
        L.collider((0,0,295),(23,23,590))
        n=L.pick(9,6,4)
        for z,r,h in [(0,13,103),(93,8,212),(297,6,186),(474,4.4,116)]:
            if L.hi:
                L.rod(z*Z,(z+12)*Z,r+1.6,Iron,n)
            L.rod(z*Z,(z+h)*Z,r,Aluminium,n)
        if L.mid:
            L.rod(586*Z,599*Z,7.1,Steel,8)
            L.rod(599*Z,617*Z,6.7,OrangeLED,8)
            L.rod(617*Z,621*Z,7.1,Steel,8)
            for s in (-1,1):
                L.tubeRail((0,0,401),(0,s*81,401),3.1,Steel)
                L.tubeRail((0,0,355),(0,s*63,401),2.1,Pewter)
                with L.at((0,s*67,403),angles=(0,32+74*(1-s),0)):
                    L.box(O,(15.8,43.1,32.1),Iron,L.pick(1.47,0,0))
                    L.rect((8.09,0,0),37,26,CreamLamp)
                    if L.hi:
                        for i in range(-2,3):L.box((8.39,7.4*i,0),(1.2,.72,27.1),Steel)
                        for i in range(-2,3):L.box((-8.81,0,i*5.61),(2.72,31.71,2.1),Reef)
            for j in range(3):
                a=tau*j/3+.09
                d=az(a)
                q=d*79
                L.tubeRail(83*Z,q+Z*2,3.54,Moss)
                L.box(q+Z*2.7,(26,23,5.4),Steel)
                if L.hi:
                    L.rod(q-4*Z,q+13*Z,1.79,Iron,6)
                    L.rod(q+13*Z,q+14*Z,2.88,Steel,7)
                guy(L,385*Z,d*155)
        with L.at((0,-7,587),angles=(0,0,-12)):
            u,t=grid(seq(L.pick(18,9,4)),seq(L.pick(11,5,3)))
            x=-22*u+u*(21.1*np.sin(11*u+1.1*t)+8.7*np.sin(20*u-.87*t))
            y=-192*u+u*5.7*np.sin(19*u+2.7*t)
            z=-142*t-u*13-6.1*u*np.sin(9*u+t)
            q=coords(x,y,z)
            L.canvas(q,Mark,Mark,X,uv=vv(u,t),inside=.97)
            if L.mid:
                L.canvas([q[:,-1]+X*.68,q[:,-1]+Y*3+X*.68],Trim,Trim,X)
                L.rod((0,0,-147),(0,0,4),2.3,Twine,5)
                for k in (0,-1):
                    L.tubeRail(q[k,0],q[k,0]+9*Y,1.3,Bar)
        if L.hi:
            L.rope((5.7,0,586),(15,0,132),.73,Twine,4.1,between=X*.81)
            L.rope((-5.7,0,586),(-16,0,132),.73,Twine,3.3,between=-X*1.1)
            L.box((0,0,123),(29.3,21.7,38.3),Pine,1.17)
            L.rect((14.74,0,123),16,22,'seal',X)
    with L.at(v(p)+v([79,136,0]),angles=(0,0,-11)):
        for y in (-37,37):
            L.box((0,y,93),(7,7,186),Moss)
            if L.mid:
                L.box((0,y,3),(86,10,6),Steel)
                L.tubeRail((0,y,79),(-36,y,4),2.4,Bar)
        L.flatSign((4.8,0,133),117,117,'route',X,both=True)
        L.collider((0,0,96),(12,119,192))

def stock(L,p,angle):
    with L.at(p,angles=(0,0,angle)):
        pallet(L,(0,0,0),158,117)
        L.collider((0,0,56),(158,117,112))
        for i in range(2):
            for j in range(2):
                xy=v([(-.5+i)*74,(-.5+j)*55,14])
                if i==0:case(L,xy,(65,51,48),-1)
                else:carton(L,xy,(71,51,48),1.3,'supply' if j else 'carton')
                for k in range(2):
                    carton(L,xy+v([35*(k-.5),0,48]),(33,50,45),-1.6+i+2*j,'carton' if k%2 else 'supply')
        if L.hi:
            for y in [-31,31]:
                p=v([[-81,y,6],[-80,y,53],[-73,y,108],[72,y,109],[80,y,61],[81,y,6]])
                L.canvas([p-Y*2.8,p+Y*2.8],Saffron,Saffron)
                L.box((81,y,41),(2.1,8.17,11.41),Iron)
        with L.at((147,-52,0),angles=(0,0,7)):
            pallet(L,O)
            L.collider((0,0,55),(123,116,110))
            # Third stack is secured within a creased tarpaulin. Its irregular
            # skirt and two tied belts keep it readable from the compound.
            def warp(x,y,z,a):
                f=.89*np.cos(31*a+.044*z)+.71*np.sin(21*a-.031*z)
                return x+f*np.cos(a),y+f*np.sin(a),z+.61*np.sin(25*a)
            L.loft([(12,59,48),(19,61,51),(33,58,50),(87,55,49),(103,53,44),(107,48,40)],Flap,L.pick(36,16,8),shape=.27,deform=warp)
            for y in (-27,27):
                p=v([[-62,y,4],[-62,y,24],[-58,y,90],[-52,y,107],[-44,y,110],[44,y,110],[52,y,107],[58,y,90],[62,y,24],[62,y,4]])
                L.canvas([p-Y*3.1,p+Y*3.1],Tape,Tape)
                if L.hi:
                    L.box((61,y,55),(3.1,7.4,11.7),Iron)
                    L.box((62,y,55),(2.2,5.1,6.8),Brass)
        carton(L,(120,61,0),(53,54,49),12,'supply',True)
        case(L,(-66,129,0),(53,93,43),-12,False,True)
        if L.mid:bag(L,(-64,128,43),-14)

def barrier(L,p,angle):
    # Portable traffic gates, striped rails and rubber footed delineators.
    with L.at(p,angles=(0,0,angle)):
        L.collider((0,0,63),(35,277,125))
        for t in (-1,1):
            y=99*t
            for s in (-1,1):
                L.beam((32*s,y,1),(3*s,y,117),8.1,5.91,Iron)
                if L.hi:L.box((32*s,y,2.3),(14.6,14.7,4.6),Rubber)
            L.box((0,y,119),(12.71,16.91,13.3),Moss)
            if L.mid:
                L.pin((0,y,119),4.8,8.12,Steel,X,6)
                L.box((0,y,127),(11.3,13.11,4.3),DarkBlue)
                L.rod((0,y,128),(0,y,138),5.31,OrangeLED,7)
        for z in [55,98]:
            x=22-(z-55)*.28
            L.box((x,0,z),(5.4,273,21),Pearl)
            if L.mid:
                for s in (-1,1):
                    for y in np.arange(-127,117,36):
                        p=v([[0,17,9],[0,2,9],[0,13,-9],[0,28,-9]])+v([x+2.79*s,y,z])
                        L.face(p,Blue if z<80 else Honey,X*s)
        with L.at((6,203,0)):
            L.collider((0,0,37),(31,31,74))
            L.box((0,0,3.6),(47,47,7.21),Rubber)
            L.lathe(O,[(5.7,19),(31,13),(47,9.3),(56,7.3),(67,5.21),(73,4.1)],Honey,L.pick(10,6,4),cols=[Honey,Pearl,Honey,Pearl,Honey])
            L.disc((0,0,73.17),3.21,Gasket,Z,7)

def grounds(g):
    L=g.piece('Power','Fittings','Steel')
    genset(L,(464,-1325,0),-4.1)
    L=g.piece('Tank','Fittings','Steel')
    cistern(L,(-1211,-1317,0),2)
    cistern(L,(-1065,-1311,0),-2)
    case(L,(-863,-1384,0),(59,93,47),-17,False,True)
    L=g.piece('Water')
    washstand(L,(-811,-948,0),-91)
    L=g.piece('Flag','Fittings','Steel')
    standard(L,(1503,681,0))
    L=g.piece('Stores')
    stock(L,(1483,-973,0),-8.6)
    L=g.piece('Barrier','Fittings','Steel')
    barrier(L,(1657,-448,0),-18)
