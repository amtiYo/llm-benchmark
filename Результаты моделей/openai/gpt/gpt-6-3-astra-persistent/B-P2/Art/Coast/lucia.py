"""Sv. Lucija, a limewashed signal tower on a sea-worn limestone plinth."""
from masonry import *

def outside(z):return 460-.048*z
def inside(z):return 376-.022*z
HEIGHT=2140.
OPEN=(-310,-155,-111,72)
SOCKET=(-233,-7)

def course(L,z0,profile,style):
    # Stepped horizontal courses terminate at the edge of each quadrant.
    a=np.linspace(-pi/4,pi/4,L.pick(16,9,5))
    if not L.hi and len(profile)>5:
        profile=[profile[0],profile[1],profile[-2],profile[-1]]
    p=[(outside(z0+h)+r,z0+h) for r,h in profile]
    wedge(L,a,p,style,closed=True)

def platform(G):
    L=G.piece('Slab','Foundation')
    ts=np.linspace(0,tau,13)[:-1]+pi/12
    poly=rim(ts,604/cos(pi/12),0)
    pad(L,poly,0,86,Flags,Damp,Buff,364)
    L.hit(-604,604,-347,347,-86,0)
    L.hit(-356,356,347,604,-86,0)
    L.hit(-356,356,-604,-347,-86,0)
    for i in range(4):
        with L.at(angles=(0,0,90*i)):
            L.collider((396.8,396.8,-43),(114,225,86),45)
    if L.mid:
        for i in range(12):
            with L.at(angles=(0,0,30*i)):
                L.box((599.1,0,-13.7),(13.9,322.34,30.1),hewn(i,.86),L.pick(1.37,0,0))
                if i not in (0,1,11) and L.hi:
                    for side in (-1,1):
                        L.box((595,side*134,3.8),(19,18.3,9.1),Tin)
                        L.pin((595,side*134,6.2),5.41,6.93,Iron,Z,5)

def portico(G):
    L=G.piece('Portico')
    for s in (-1,1):
        # A pair of salt-streaked square piers flank the weathered doors.
        y=s*132
        L.solid(538,597,y-20,y+20,0,263,Ashlar,2.1,blocking=False)
        L.hit(534,602,y-24,y+24,0,263)
        for z,h,w,d,m in [(17.41,34.82,57.31,73.41,Buff),(42.7,15.87,51.47,69.61,Cut),
                             (233.24,21,48.17,64.14,Cut),(252,20.72,61.47,79.7,Buff)]:
            if L.far and z>30:continue
            L.box((568.61,y,z),(d,w,h),m,L.pick(1.67,0,0))
        if L.hi:
            for z in [79,118,157,196]:
                L.box((568.11,y,z),(61,42,1.21),Buff,.33)
        # One plank door has swung farther out on its hinge.
        angle=s*(17.61 if s<0 else 7.4)
        with L.at((446,88.9*s,0),angles=(0,0,angle)):
            wood=paint('446665',.71,.16,.71)
            L.solid(-3.41,85.31,-4.31,4.31,1.84,214.73,wood,1.14)
            if L.mid:
                for j in range(5):
                    L.box((5.71+j*17.53,s*4.24,107.67),(17.16,1.49,211.21),fade(wood,.96+j*.018),L.pick(.51,0,0))
                for z in (23.17,174.8,200.3):
                    L.box((40.61,0,z),(86.14,12.41,9.17),Wrought,L.pick(.47,0,0))
                    if L.hi:
                        for x in (4.11,19.41,71.67):L.pin((x,6.01*s,z),1.27,1.36,Tin,Y*s,7)
                L.beam((1.1,-s*5.11,25),(79.81,-s*5.11,174),5.14,8.71,fade(wood,.79))
                L.pin((74.61,s*4.91,111.74),5.4,1.91,Bronze,Y*s,12)
                L.latheRing((74.61,s*8.01,106.24),6.31,1.27,Bronze,12,Y)
        if L.mid:
            # Hooded, caged porch lamps with oxidized copper caps.
            x=627.41
            L.box((597.71,y,186.41),(6.13,18.66,37.31),Iron,L.pick(1.27,0,0))
            L.pipe([(598,y,195),(614,y,195),(x,y,193),(x,y,184)],2.71,Iron,L.pick(7,4,3))
            L.lathe((x,y,181),[(-4,14.31),(0,14.11),(7,6.47),(11,4.13)],Copper,L.pick(16,8,6))
            L.lathe((x,y,154),[(0,6.1),(5,8.67),(24,8.67)],WarmBulb,L.pick(14,7,5))
            if L.hi:
                for j in range(6):
                    a=tau*j/6
                    L.rod(v((x,y,153.4))+az(a)*8.91,v((x,y,178.71))+az(a)*10.13,1.01,Iron,4,False)
                L.lathe((x,y,153),[(-3,6.01),(0,10.36),(2.81,10.36)],Iron,12)
    L.solid(411,607,-164,164,261.72,315.31,Ashlar,2.43)
    L.box((511.74,0,261),(211.84,345.1,12.73),Buff,L.pick(2.31,0,0))
    L.box((514.1,0,317.47),(220.71,354.7,13.43),Cut,L.pick(2.14,0,0))
    if L.mid:
        frontPanel(L,(612.71,0,289.41),174.46,43.61,'lucija',Bronze,2.41)
    # Low pitched copper roof under the raised white terrace.
    for s in (-1,1):
        normal=unit(Y*s*.27+Z)
        p0=v([409.41,0,371.47]);p1=v([627.91,0,371.47])
        dz=Y*184.41*s-Z*49.81
        L.face([p0,p1,p1+dz,p0+dz],Copper,normal)
        L.beam(p0+dz,p1+dz,8.71,12.17,Patina)
        L.beam(p1,p1+dz,8.73,12.41,Patina)
        if L.hi:
            for x in [459,496,533,570,607]:
                q=p0+(x-p0[0])*X
                L.rod(q,q+dz,1.89,Patina,6,False)
        L.face([(623.41,0,369.81),(623.41,0,319),(623.41,s*179.41,319)],Wash,X)
        L.beam((424,132*s,213),(522,132*s,261),10.31,10.41,Iron)
    L.rod((432,0,372),(631,0,372),6.2,Copper,L.pick(12,6,4))

def lintel(L,panel,sill,spring,rad,ground):
    punch=rad if ground else rad*.92
    panel.build(rad,sill,spring,punch)
    if L.hi or ground and L.mid:
        panel.molding(rad,spring,punch,wide=15.1 if ground else 11.6,extrude=10.4 if ground else 8.6,
                      mat=Cut if ground else Wash,seg=L.pick(9,6,4),sill=sill)
    if L.mid:
        x=-17
        z1=spring+punch
        # The old steel casements have lost their glazing.
        for s in (-1,1):
            a=panel.pos(x,s*(rad-2.1),sill)
            b=panel.pos(x,s*(rad-2.1),spring)
            L.beam(a,b,4.31,6.71,DoorBlue)
        a=panel.pos(x,0,sill);b=panel.pos(x,0,z1)
        L.beam(a,b,4.61,5.63,DoorBlue)
        for z in [spring,sill+(spring-sill)*.42] if ground else [spring]:
            L.beam(panel.pos(x,-rad,z),panel.pos(x,rad,z),5.14,6.31,DoorBlue)
        if L.hi:
            t=np.linspace(0,pi,13)
            L.pipe(panel.pos(x,(rad-2)*np.cos(t),spring+(punch-2)*np.sin(t)),2.73,DoorBlue,6)
            if ground:
                for s in (-1,1):
                    L.rod(panel.pos(x,s*rad*.49,sill),panel.pos(x,s*rad*.49,spring+punch*.86),1.61,Iron,5,False)
                    L.rod(panel.pos(6,s*(rad+9.4),sill+26.31),panel.pos(6,s*(rad+9.4),sill+39.31),2.71,Iron,6)

def courses(G):
    # Each breakable quadrant contains three 30-degree bays. Stone returns close
    # the reveals when a neighboring quadrant is destroyed.
    bands=[
        [(0,410,Ashlar)],
        [(410,778,Wash),(778,1094,Signal)],
        [(1094,1466,Wash),(1466,1766,Signal)],
        [(1766,2013,Wash)]
    ]
    for j,story in enumerate(bands):
        for i in range(4):
            L=G.piece('S'+str(j)+str(i))
            with L.at(angles=(0,0,i*90)):
                for k,(bottom,top,style) in enumerate(story):
                    d=outside((bottom+top)*.5)-inside((bottom+top)*.5)
                    for f in (-1,0,1):
                        with L.at(angles=(0,0,30*f)):
                            p=Panel(L,227,bottom,top,d,style,Plaster if j==0 else Lime,
                                    (outside,inside,pi/12),seed=i+j*73+f*131+k*31)
                            if f!=0:p.build()
                            elif j==0 and i==0:
                                p.build(89,0,219,89)
                                p.molding(89,219,89,22,16,Cut,sill=0,foot=True)
                            elif j==0 and i in (1,3):lintel(L,p,108,214,51,True)
                            elif j in (1,2) and k==i%2:lintel(L,p,bottom+78,bottom+192,34,False)
                            elif j==3 and i in (0,2):lintel(L,p,bottom+49,bottom+166,32,False)
                            else:p.build()
                if j==0:
                    if i:
                        course(L,0,[(-4,0),(24,0),(24,36),(17,48),(10,56),(10,108),(-4,120)],Damp)
                        if L.mid:course(L,111,[(-2,0),(16,0),(16,10),(7,19),(-3,21)],Buff)
                    else:
                        for s in (-1,1):
                            a=np.linspace(.204,pi/4,L.pick(8,5,3))*s
                            wedge(L,np.sort(a),[(456,0),(485,0),(481,39),(466,55),(465,102),(450,120),(449,0)],Damp,closed=True)
                            if L.mid:
                                wedge(L,np.sort(a),[(451,111),(471,111),(470,121),(460,130),(451,132)],Buff,closed=True)
                    course(L,373,[(-4,0),(10,0),(17,13),(17,22),(22,24),(22,38),(11,46),(-4,46)],Buff)
                if j==3:
                    course(L,1972,[(-7,0),(11,2),(11,15),(24,19),(24,44),(-7,44)],Buff)
                if L.hi and j>0:
                    z=story[0][0]+5.1
                    r=inside(z)
                    a=np.linspace(-pi/4,pi/4,13)
                    wedge(L,a,[(r+2,z-16),(r+2,z+17),(r-21,z+17),(r-21,z+7)],Buff,closed=True)

def ascent(G):
    L=G.piece('Ladder','Ladder','Steel')
    with L.at((*SOCKET,0),angles=(0,0,90)):
        ladder(L,HEIGHT,39.6,(SlateBlue,Saffron),climb=62)
    for k,z in enumerate(np.linspace(38,2087,L.pick(10,8,4))):
        x=-sqrt(inside(z)**2-69**2)
        L.beam((x-3.1,-69,z),(-273.11,-69,z),9.47,9.41,Iron)
        if L.mid:
            L.beam((x,-69,z+52.1),(-288,-69,z),5.76,6.31,Iron)
            L.box((x+1.71,-69,z+18.47),(11.74,30.47,79.7),Pewter)
            if L.hi:
                for dy in (-9.41,9.41):
                    L.pin((x+7.61,-69+dy,z+46.31),2.91,4.81,Iron,X,6)
    if L.mid:
        # A safety cage begins above head height. The side facing the climber
        # remains open below the deck, and the two grab rails lead onto it.
        center=v([SOCKET[0],SOCKET[1],0])
        a=np.linspace(0,pi,L.pick(13,8,5))
        arc=rim(a,69,0)+center
        start=v([-193.4,-69,0]);end=v([-272.6,-69,0])
        path=np.concatenate([[start],arc,[end]],axis=0)
        for z in np.linspace(266,2063,L.pick(8,5,3)):
            L.pipe(path+Z*z,2.1,Saffron if z<300 or z>1876 else Iron,L.pick(5,3,3),caps=False)
        for ang in np.linspace(0,pi,L.pick(5,3,2)):
            p=center+az(ang)*69
            L.rod(p+Z*266,p+Z*2063,2.1,Iron,L.pick(5,4,3),False)
        # Protected conduit and warm opal service lights.
        for a in (-101.71,159.1):
            with L.at(angles=(0,0,a)):
                L.rod((inside(0)-15,0,0),(inside(2101)-15,0,2101),3.64,Iron,L.pick(9,5,3))
                for j,z in enumerate([219,868,1511,1904] if L.hi else [219,1904]):
                    x=inside(z)
                    L.box((x-16.1,0,z),(32,34.61,53.71),SlateBlue)
                    L.lathe((x-38,0,z),[(-19,8.3),(-16,10.4),(16,10.4),(19,8.3)],WarmBulb,L.pick(8,5,4))
                    if L.hi:
                        for s in (-1,1):
                            L.box((x-38,0,z+s*19.47),(27.1,28.14,5.11),Wrought)
                            L.rod((x-46,s*8.7,z-17),(x-46,s*8.7,z+17),1.37,Iron,4,False)
    G.socket((*SOCKET,0),(*SOCKET,HEIGHT),(-233,194,HEIGHT),103)

def cornice(G):
    L=G.piece('Corbel','Wall')
    a=np.linspace(0,tau,L.pick(62,32,20)+1)
    p=[(359,2013),(379,2013),(381,2031),(432,2062),(459,2071),(460,2084),
       (474,2086),(474,2106),(322,2106),(326,2013)]
    if not L.hi:p=[p[j] for j in (0,1,3,7,8,9)]
    wedge(L,a,p,Buff,closed=True,wrap=True)
    for j in range(8):
        d=az(j*pi/4)
        L.collider(d*380+Z*2060,(104,309,94),45*j)
    if L.mid:
        for j in range(24):
            with L.at(angles=(0,0,j*15+7.5)):
                p=v([(358,1950),(385,1950),(390,1987),(411,2025),(433,2042),(451,2044),
                     (451,2083),(356,2083)])
                if not L.hi:p=p[[0,1,5,6,7]]
                a=v([np.r_[x,-15.7,z] for x,z in p]);b=a+Y*31.4
                L.face(a,hewn(j),-Y);L.face(b,hewn(j),Y)
                for k in range(len(p)):
                    n=(k+1)%len(p)
                    L.grid([[a[k],b[k]],[a[n],b[n]]],hewn(j+31))
                if L.hi:
                    L.box((397,0,2007),(41.61,35.86,8.4),Buff)
                    L.pin((425,-17.41,2054),11.31,35.1,Cut,Y,7)

def gallery(G):
    L=G.piece('Deck','Deck')
    a=np.linspace(0,tau,L.pick(60,40,28),endpoint=False)
    pad(L,rim(a,488,0),HEIGHT,39,Flags,Buff,Lime,324,OPEN)
    b,d,c,e=OPEN
    L.hit(-334,b,-334,334,2101,2140)
    L.hit(d,334,-334,334,2101,2140)
    L.hit(b,d,-334,c,2101,2140)
    L.hit(b,d,e,334,2101,2140)
    for s in (-1,1):
        L.hit(-263,263,334*s,480*s,2101,2140)
        L.hit(334*s,480*s,-263,263,2101,2140)
    if L.mid:
        for x in (b-5,d+5):
            L.box((x,(c+e)*.5,2141.71),(10.1,e-c+8.91,4.13),Saffron,L.pick(.83,0,0))
        L.box(((b+d)*.5,c-5,2141.71),(d-b,10,4.13),Saffron,L.pick(.83,0,0))
        for x in (b-5.41,d+5.41):
            wallrail(L,[(x,c,0),(x,-22,0),(x,e,0)],2140,93,Iron)
        wallrail(L,[(b,c,0),(-233,c,0),(d,c,0)],2140,93,Iron)
    for half in range(2):
        L=G.piece('Rail'+str(half),'Fittings','Steel')
        a=np.linspace(half*pi,(half+1)*pi,L.pick(37,25,17))
        wedge(L,a,[(471,2138),(471,2156),(456,2156),(456,2138)],Wrought,closed=True)
        for side in range(4):
            angle=half*pi+(side+.5)*pi/4
            L.collider(az(angle)*440.2+Z*2190,(12,358,100),degrees(angle))
        for z,r,m in [(2242,4.31,Chipped),(2193,2.73,Tin)]:
            if z<2200 and L.far:continue
            L.pipe(rim(a,463,z),r,m,L.pick(6,4,3),caps=False)
        for j,t in enumerate(np.linspace(half*pi,(half+1)*pi,L.pick(18,12,8),endpoint=False)):
            d=az(t)
            p=d*463+Z*2153
            L.rod(p,p+Z*89.41,3.64,Iron,L.pick(6,4,3),False)
            if L.hi:
                L.pin(p,7.17,8.91,Wrought,Z,6)
                if j%3==0:
                    L.beam(p+Z*46,p-d*25.71-Z*13.11,4.14,4.21,Iron)
                    L.pin(p+Z*85.61,6.21,7.73,Iron,Z,6)

def lensroom(G):
    L=G.piece('Cage','Wall','Steel')
    n=L.pick(32,18,12)
    L.lathe(O,[(2140,156),(2161,156),(2165,145),(2248,145),(2251,152),(2263,152)],
            Chipped,n,flat=True)
    L.lathe(O,[(2262,72),(2271,72),(2278,56),(2281,46)],Wrought,L.pick(25,16,10),flat=True)
    L.collider((0,0,2201),(253,253,122))
    # Bronze window mullions around an open lantern. Avoid opaque panes.
    for j in range(12):
        t=tau*j/12
        with L.at(angles=(0,0,degrees(t))):
            L.box((140,0,2364.51),(10.74,9.31,206.41),Wrought,L.pick(1.37,0,0))
            if L.mid:
                L.box((144,0,2204.71),(8.64,7.11,86.67),Wrought)
                L.box((141,0,2271.51),(16,16,21.76),Iron)
                if L.hi:
                    L.pin((149.1,0,2274.34),2.73,2.71,Bronze,X,8)
                    L.box((138.61,0,2455.1),(19.9,19.9,21.86),Iron)
                    if j%3==0:
                        L.box((143.14,0,2212.31),(14.31,53.61,31.41),Wrought,1.41)
                        L.rect((150.52,0,2212.31),47.64,25.61,Obsidian,X)
                        for k in range(5):
                            L.box((151,0,2203.41+k*4.74),(4.6,45.21,1.67),Iron,angles=(0,26,0))
            if L.mid and j%2==0:
                a=az(pi/6)
                L.rod((140,0,2260),a*140+Z*2466,1.71,Wrought,L.pick(5,3,3),False)
                L.rod((140,0,2466),a*140+Z*2260,1.71,Wrought,L.pick(5,3,3),False)
    bandring(L,149,2466,26,43,Wrought,n)
    if L.hi:
        L.latheRing((0,0,2268),144,3.61,Bronze,27)
        L.latheRing((0,0,2456),144,3.17,Bronze,27)
    L=G.piece('Dome','Roof','Steel')
    n=L.pick(33,18,12)
    L.lathe(O,[(2479,158),(2498,158),(2507,169),(2515,173),(2525,173)],Chipped,n,flat=True)
    dome=[(2523,178),(2538,168),(2547,147),(2569,125),(2593,109),(2614,96),(2633,76),(2648,44),(2657,27)]
    if not L.hi:dome=[dome[j] for j in (0,2,4,6,8)]
    L.lathe(O,dome,Copper,n)
    if L.hi:
        for j in range(16):
            t=tau*j/16
            p=[az(t)*(r+1.61)+Z*z for z,r in dome]
            L.pipe(p,2.43,Patina,4,caps=False)
        L.latheRing((0,0,2521),174,4.31,Wrought,n)
    L.lathe(O,[(2653,28),(2663,34),(2668,34),(2674,22),(2689,22),(2699,13)],Iron,L.pick(25,18,8),flat=True)
    L.oval((0,0,2712),(22.31,22.31,25.41),Bronze,L.pick(18,12,7),L.pick(10,6,4))
    L.lathe(O,[(2724,5.41),(2796,2.14)],Wrought,L.pick(11,7,4))
    L.oval((0,0,2797),(3.1,3.1,3.1),Bronze,L.pick(10,7,4),5)
    L.hit(-157,157,-157,157,2465,2549)
    L.hit(-100,100,-100,100,2549,2644)
    if L.mid:
        with L.at(angles=(0,0,29)):
            L.beam((-72,0,2750),(97,0,2750),4.1,4.1,Iron)
            for s in (-1,1):
                y=s*1.14
                L.face([(95,y,2750),(68,y,2762),(68,y,2738)],Bronze,Y*s)
                L.face([(-73,y,2766),(-31,y,2757),(-31,y,2743),(-73,y,2734),(-62,y,2750)],Bronze,Y*s)
    # The lens turns around the tower center, forward face at +X.
    L=G.piece('Lamp','Fittings','Equipment')
    warm=paint('ffdf98',.23,.12,.1,'white',glow=1.41)
    bright=paint('fff9da',.16,.09,.04,'white',glow=14.61)
    n=L.pick(22,12,8)
    L.lathe(O,[(2279,39.29),(2294,41.71),(2308,68.41),(2432,68.41),(2441,54.1),(2455,34)],Iron,n,flat=True)
    L.lathe(O,[(2308,69),(2322,72),(2422,72),(2432,69)],warm,n)
    if L.hi:
        for z in np.linspace(2311,2430,13):
            L.lathe(O,[(z-3.9,70.6),(z+2.9,77.4),(z+3.1,70.64)],warm,n,flat=True,caps=False)
        for j in range(6):
            with L.at(angles=(0,0,30+60*j)):
                L.box((76.3,0,2370),(7.16,5.14,139.76),Bronze,L.pick(.83,0,0))
        for z in (2304,2436):bandring(L,78,z,8,24,Bronze,n)
    L.lathe((0,0,2370),[(46,61),(77,66),(85,69),(89,67)],Bronze,n,axis=X)
    L.disc((89.16,0,2370),63.4,paint('fffefa',.14,.11,.08,'lens',glow=8.71),X,n)
    L.oval((91.71,0,2370),(8.8,27.7,27.7),bright,L.pick(16,10,7),L.pick(8,5,4))
    if L.hi:
        for j in range(3):L.latheRing((92,0,2370),35.1+11.67*j,1.71,warm,24,X)
    L.collider((0,0,2370),(135,135,150))

def sentry(G):
    # A small radio table under the east casement with a hand-marked chart.
    L=G.piece('Chart','Fittings','Equipment')
    with L.at((42,281,0),angles=(0,0,-98.51)):
        L.hit(-39,38,-94,94,0,85)
        L.box((0,0,81.4),(81.43,193.61,7.28),Wood,L.pick(1.11,0,0))
        for s in (-1,1):
            L.box((0,83*s,39.14),(67,7.31,78.28),fade(Wood,.82),L.pick(1.31,0,0))
        L.box((-31,0,54.1),(8.72,171,47.41),fade(Wood,.74))
        L.box((1.41,-52,42.71),(63,52.61,69.46),DoorBlue,L.pick(1.03,0,0))
        L.box((-16,-58,103.41),(33.7,54.61,36.64),SlateBlue,L.pick(2.37,0,0))
        if L.mid:
            L.rect((1,-59,103.67),46.3,29.61,'grate',X)
            L.rect((2,29,85.44),62.11,58.48,'chart',Z,X)
            with L.at((14,49,86),angles=(0,0,-13)):
                L.box((0,0,1.67),(27.4,22.64,3.54),fade(Ivory,.81),L.pick(.61,0,0))
                L.box((0,0,3.91),(28.11,23.41,.84),DoorBlue)
                if L.hi:
                    L.rod((11.3,-1.7,4.62),(-2.31,-8.71,4.62),.47,Bronze,6)
            L.rod((-28,-71,121),(-24.4,-71,167.1),1.01,Iron,L.pick(5,3,3))
            for z in [22,44,66]:
                L.box((33.6,-53,z),(4.31,49.64,19.41),fade(DoorBlue,1.17),L.pick(.84,0,0))
                if L.hi:L.box((36.14,-53,z),(3.86,15.46,4.21),Bronze,.52)
            if L.hi:
                for y in [-75,-65,-43]:
                    L.pin((1,y,107.3),3.14,3.81,Iron,X,10)
                    L.pin((4.8,y,107.3),2.27,1.31,Bolt,X,10)
                L.pipe([(-28,-83,111),(-17,-98,91),(26,-95,74),(48,-77,73),(33,-66,88),(1,-79,92)],
                       1.15,Gasket,6,samples=18)
                L.lathe((15,-18.91,85.31),[(0,5.51),(1,5.81),(14,6.43),(14.21,5.81),(8.36,5.41)],Cream,13,flat=True)
                L.disc((15,-18.91,94.14),5.64,Black,Z,12)
                L.latheRing((21.1,-18.91,92.65),4.3,.91,Ivory,12,Y)
        p=v([79,24,0])
        L.collider(p+Z*24,(47,47,48))
        L.pin(p+Z*43,24.41,5.12,Wood,Z,L.pick(19,10,7))
        for j in range(3):
            a=az(.31+tau*j/3)
            L.rod(p+a*21,p+a*16+Z*44,3.61,fade(Wood,.73),L.pick(7,4,3))
    L=G.piece('Power','Fittings','Equipment')
    with L.at((158,-241,0),angles=(0,0,123.4)):
        L.solid(-36,34,-91,85,0,186,SlateBlue,2.1)
        L.box((0,-1,187.31),(79.81,188.41,6.41),Iron,L.pick(1.01,0,0))
        for y in (-47,42):
            L.box((35.74,y,97.14),(6.14,84.31,165.86),fade(DoorBlue,1.16),L.pick(1.17,0,0))
            if L.mid:
                L.rect((38.96,y,41.41),69.41,28.31,'grate',X)
                L.box((40,y+31,96.81),(5.14,4.76,21.14),Iron,L.pick(.67,0,0))
        frontPanel(L,(45,-47,128),56,55.4,'controls',Iron,4.11)
        frontPanel(L,(43,40,120),45.41,22.71,'danger',Iron,1.71)
        if L.hi:
            for j in range(4):
                L.pin((45.21,-69.4+j*14.43,108.64),2.14,2.64,WarmBulb if j==1 else Wrought,X,9)
            for y in (-71,-41,-11,19):
                L.pipe([(-16,y,187),(-16,y,213),(-31,y,224),(-65,y,224),(-77,y,230)],3.17,Pewter,7,samples=13)
            L.lathe((0,108,0),[(0,14.7),(1.6,16.3),(76.61,16.3),(83.41,10.6),(86.3,5.7)],Chipped,17)
            L.box((0,108,88),(11.7,28.31,5.14),Iron,1.1)
            L.rect((16.51,108,44),20,22.3,'danger',X)
            L.pipe([(8,108,83),(22,108,77),(24,108,63),(20,108,46),(26,108,29)],2.1,Wrought,6,samples=11)
    # A cork life ring on the outside wall with slack looped hand lines.
    L=G.piece('Buoy','Fittings','Equipment')
    with L.at((0,0,52.61),angles=(0,0,34.3)):
        L.solid(444,456,-31,31,104,181,fade(Wood,.83),1.3,blocking=False)
        L.hit(444,477,-39,39,103,182)
        p=v([466.31,0,143])
        r=31.64
        n=L.pick(7,4,2)
        for j in range(4):
            t=tau*j/4
            for style,a,b in [(Ivory,t-.27,t+.27),(Chipped,t+.27,t+pi/2-.27)]:
                t0=np.linspace(a,b,n)
                L.pipe(p+xyz(0,r*np.cos(t0),r*np.sin(t0)),8.31,style,L.pick(9,5,4),caps=False)
            if L.hi:
                t0=np.linspace(t+.14,t+pi/2-.14,9)
                rad=r+2.6+10*np.sin(np.linspace(0,pi,len(t0)))
                L.pipe(p+xyz(1.4,rad*np.cos(t0),rad*np.sin(t0)-np.sin(np.linspace(0,pi,len(t0)))*3),1.26,Cord,6)
        if L.hi:
            L.box((460,0,178),(14.61,7.41,7.98),Iron,1.1)
            L.box((459.61,0,93.61),(6.14,53.61,13.43),Wrought,.81)
            L.rect((462.81,0,93.61),52.41,12.41,'lucija',X)
    G.loot=[(113,-119,0),(-78,137,0),(355,96,2140),(-74,-345,2140),(126,310,2140)]

def build(level):
    g=Group('Lighthouse','L',level)
    for fn in (platform,portico,courses,ascent,cornice,gallery,lensroom,sentry):fn(g)
    g.yaw('Ladder',-42)
    g.yaw('Deck',-42)
    return g
