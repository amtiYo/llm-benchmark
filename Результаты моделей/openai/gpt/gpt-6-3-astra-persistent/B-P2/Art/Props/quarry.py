"""Tracked backhoe and loaded rigid quarry tipper."""
from coachwork import *

def crawler(L,p,s):
    with L.at(p):
        width=68.51
        h=47.36;r=40.21
        x=178.46
        # A continuous loop of track shoes around the return and drive sprockets.
        def loop(dist):
            t=dist%(x*4+tau*r)
            if t<x*2:a=0;q=v((-x+t,0,h-r))
            elif t<x*2+pi*r:
                a=(t-2*x)/r
                q=v((x+r*sin(a),0,h-r*cos(a)))
            elif t<x*4+pi*r:a=pi;q=v((3*x+pi*r-t,0,h+r))
            else:
                a=pi+(t-4*x-pi*r)/r
                q=v((-x+r*sin(a),0,h-r*cos(a)))
            return q,unit((sin(a),0,-cos(a))),degrees(a)
        # Extruded continuous belt hull cut to true tread radii.
        dis=x*4+tau*r
        n=L.pick(58,34,18)
        p0=[];p1=[]
        for i in range(n+1):
            q,d,a=loop(i*dis/n)
            p0.append(q+d*3.71)
            p1.append(q-d*7.61)
        a,b=v(p0),v(p1)
        sy=Y*width*.5
        L.grid([a-sy,a+sy],fade(Iron,.73),wrap=True,flip=True)
        for t in [-1,1]:
            L.grid([b+t*sy,a+t*sy],fade(Burn,.67),wrap=True,flip=t<0)
        if L.hi:
            L.grid([b+sy,b-sy],Gasket,wrap=True,flip=True)
            for i in range(n):
                q,d,angle=loop((i+.5)*dis/n)
                L.box(q,(dis/n-.61,width+1.17,8.17),Iron,angles=(0,-angle,0),jitter=.13)
                L.box(q+d*4.74,(3.61,width+1.29,4.01),fade(Pewter,.73),angles=(0,-angle,0),jitter=.08)
                a=q+s*Y*(width*.5+.71)-d*4.26
                L.disc(a,2.44,fade(Bolt,.59),s*Y,6)
        L.box((0,0,45.71),(338.31,46.21,41.31),Reinforced,L.pick(3.41,0,0))
        for t in (-1,1):
            q=v((x*t,0,h))
            L.rod(q-Y*29.31,q+Y*29.31,32.31,Iron,L.pick(16,10,7))
            if L.mid:
                L.pin(q+Y*s*29.11,26.61,3.83,Pewter,Y*s,L.pick(16,9,6))
                L.pin(q+Y*s*32.91,18.43,3.61,Iron,Y*s,L.pick(14,8,6))
                L.pin(q+Y*s*36.46,8.79,4.41,fade(AutoYellow,.74),Y*s,9)
            if L.hi:
                for k in range(8):
                    a=tau*k/8
                    o=q+Y*(33.27*s)+21.07*(cos(a)*X+sin(a)*Z)
                    L.pin(o,1.63,1.71,Steel,Y*s,6)
        if L.mid:
            for i in range(7):
                x0=-132.41+i*44.13
                q=v((x0,0,31.61))
                L.rod(q-Y*26.61,q+Y*26.61,19.41,Steel,L.pick(11,7,5))
                if L.hi:
                    L.pin(q+s*Y*26.46,13.43,3.73,Iron,Y*s,9)
                    L.pin(q+s*Y*30.01,6.17,2.31,Zinc,Y*s,7)
            L.box((0,22*s,56.31),(262.81,10.43,24.21),fade(AutoYellow,.78),L.pick(1.71,0,0))
            for x0 in (-91.41,0,91.41):
                L.rod((x0,-24,67.13),(x0,24,67.13),13.11,Iron,L.pick(9,6,4))

def diggerbody(L):
    L.box((0,0,56.44),(237.51,214.41,42.73),Iron,L.pick(4.41,0,0))
    for s in (-1,1):crawler(L,(0,116.41*s,0),s)
    L.lathe(O,[(76,103),(83,116),(94,113),(103,106),(115,113)],Iron,L.pick(23,14,8),flat=True)
    L.lathe(O,[(92,117),(99,117)],Steel,L.pick(23,14,8),caps=False)
    L.box((-22.41,0,120.86),(350.41,288.16,28.21),Mustard,L.pick(5.41,0,0))
    # A rounded, cast counterweight gives the rear body its characteristic arc.
    L.loft([(115,57,132,-159,0),(128,67,144,-159,0),(177,67,143,-159,0),
            (205,63,140,-159,0),(214,58,136,-159,0)],AutoYellow,L.pick(24,16,8),shape=.43)
    L.box((-83.11,0,175.71),(127.27,281.21,90.13),AutoYellow,L.pick(5.77,2.33,0))
    L.box((48.21,92.71,164.81),(174.91,99.61,68.41),AutoYellow,L.pick(5,1.61,0))
    L.box((33.81,92.71,201.21),(140.86,99.14,10.21),Reinforced,L.pick(1.14,0,0))
    L.rect((-226.51,0,171.51),151.11,41.31,'quarry',-X)
    grille(L,(-74.41,141.43,172.77),83.76,47.41,Y,Reinforced,'grill')
    workcab(L,(64.21,-84.71,134),159.66,110.11,171.31,AutoYellow)
    if L.mid:
        L.rect((115.31,143.11,161.61),30.51,30.41,'hazard',Y)
        L.box((-88.41,0,226.41),(127.11,177.43,14.61),Mustard,L.pick(3.42,0,0))
        L.rect((-89.23,0,234.06),138.71,86.51,'grate',Z,X)
        L.lathe((-143,99,215),[(0,14.91),(10,15.41),(17,11.74),(44,11.74)],Iron,L.pick(10,6,4))
        L.pipe([(-143,99,253),(-143,99,271),(-153,99,281),(-168,99,281)],7.41,Gasket,L.pick(9,6,4))
        L.box((-87.61,-140.41,173.21),(116.31,2.21,74.77),AutoYellow)
        grille(L,(-87.41,-142.17,184),91,39,-Y,Reinforced,'grill')
        L.rect((-85.41,-142.23,148),63.21,16.79,'stripe',-Y)
        L.rect((38.41,142.97,166.21),108.41,36.16,'grate',Y)
        for s in [-1,1]:
            L.box((-211.61,91*s,140.21),(24.14,38.91,18.31),Reinforced,L.pick(1.76,0,0))
            L.rect((-224.01,91*s,140.21),32.21,14.71,Tail,-X)
        L.box((51.33,-145.11,122.41),(157.22,18.61,10.11),Iron,top=DeckSteel)
        if L.hi:
            L.pipe([(119,148,135),(106,148,194),(79,148,226),(33,148,230),(33,141,205)],2.41,Iron,6)
            L.pipe([(87,-147,137),(88,-147,188),(114,-147,212),(125,-143,217)],2.11,Zinc,6)
            for j in range(6):
                L.box((38.41,143.11,151.41+j*5.87),(108,2.1,2.61),Iron)
            for j in range(8):
                L.box((-127.49+11*j,0,234.47),(4.31,138.01,2.37),Iron)
            for j in range(5):
                x0=-2.11+j*32.12
                L.box((x0,-84.6,313.11),(4.33,109.41,4.91),Reinforced)
            lamp(L,(-37,97.31,232),6.74,GoldGlow)
            for x0 in [-113,-73,-36]:
                L.box((x0,136,224.51),(18.71,13.13,4.67),Steel,top=DeckSteel)

def scoop(L,p):
    with L.at(p):
        # Curled side plates and the curved heel of an open digging bucket.
        shape=[(8,0),(72,1.13),(100,19.41),(112,56.84),(110,86.61),
               (79,112.16),(26,121.31),(5,112.61),(-14,62.43),(-67,15.73)]
        for s in [-1,1]:
            slab(L,shape,s*68.19,7.77,fade(Iron,.91),edge=Rusty)
            if L.mid:
                slab(L,[(2,112),(63,97),(52,143),(39,159),(5,155),(-9,138)],s*26.94,12.41,Mustard)
        # Inner and outer plate follows actual rolling profile, open to the lip.
        path=[(-71,12.41),(-38,6.11),(8,0),(72,1.13),(100,19.41),(112,56.84),(110,86.61),(79,112.16),(26,121.31),(5,112.61)]
        for j,(a,b) in enumerate(zip(path[:-1],path[1:])):
            q0=v((a[0],0,a[1]+3.11));q1=v((b[0],0,b[1]+3.11))
            L.beam(q0,q1,133.41,7.13,Burn if j>1 else fade(Iron,.76),normal=unit(np.cross(q1-q0,Y)))
        for j in range(6):
            pos=(j-2.5)*23.91
            slab(L,[(-96.71,1.61),(-73.36,3.11),(-51.27,6.71),(-48.21,19.46),(-79,13.71)],pos,14.31,Pewter)
            if L.hi:L.pin((-64.11,pos,19.17),2.11,2.71,Iron,Z,7)
        if L.hi:
            for j in range(4):
                y=(j-1.5)*35.21
                L.pipe([(45.41,y,4.13),(76.61,y,5.61),(101.37,y,21.14),(116.31,y,57.77),(111.81,y,84.63)],4.81,Pewter,6,caps=False)
            hinge(L,(16.71,0,137.61),87.41,12.81,Mustard)
            hinge(L,(47.31,0,135.41),82.91,10.41,Iron)

def arm(L):
    y=12.71
    with L.at((0,y,0)):
        # Main swan-neck boom, connecting rod and the box section dipper.
        shape=[(46.91,159.13),(185.31,353.11),(219.81,392.43),(251.16,405.61),
               (465.11,454.81),(487.31,451.47),(497.76,432.91),(483.64,414.41),
               (267.61,342.13),(243.71,318.26),(100.41,134.31)]
        slab(L,shape,0,51.61,AutoYellow,edge=Mustard)
        stick=[(464.31,465.73),(489.91,476.43),(513.16,467.14),(536.71,445.31),
               (632.61,141.87),(610.17,126.41),(567.71,224.14),(450.91,422.61)]
        slab(L,stick,0,44.61,AutoYellow,edge=Mustard)
        L.box((77,0,157),(74.61,74.31,58.17),Mustard,L.pick(2.84,0,0))
        for s in (-1,1):
            slab(L,[(41,119),(176,117),(178,171),(92,198),(41,176)],s*34.77,13.61,Iron)
            ram(L,(151,42*s,147),(252,42*s,351),12.71,AutoYellow,True)
            if L.mid:
                # Chord stiffeners and paired external lines.
                for path in [shape[:8],shape[7:]+shape[:1],stick+stick[:1]]:
                    L.pipe([(x,s*(25.77 if path[0][0]!=464.31 else 22.31),z) for x,z in path],2.11,Mustard,L.pick(5,3,3),caps=False)
                a=v((350,26.19*s,402))
                tangent=unit((1,0,.263))
                L.rect(a,122,29.61,'quarry',s*Y,up=np.cross(tangent,Y))
                L.rect((527,22.64*s,373),32.41,32.41,'hazard',s*Y)
            if L.hi:
                path=[(51,s*23,174),(162,s*24,367),(204,s*22,401),(267,s*23,418),
                      (421,s*22,453),(476,s*21,472),(518,s*21,457),(548,s*21,371)]
                L.pipe(path,2.71,Iron,5,samples=15,caps=False)
                L.pipe(v(path)-Y*5.61*s,2.36,Gasket,5,samples=15,caps=False)
                for x0,z0 in [(211,400),(309,425),(437,456)]:L.box((x0,s*21,z0),(6.21,15.23,13.1),Pewter)
        ram(L,(205,0,392),(501,0,469),12.13,AutoYellow,True)
        ram(L,(520,2.31,426),(653,2.31,185),10.71,Mustard,True)
        hinge(L,(77,0,163),93,24.41)
        hinge(L,(152,0,147),104,14.91,Iron)
        hinge(L,(250,0,352),109,17.41)
        hinge(L,(473,0,433),65,23.21)
        hinge(L,(503,0,464),59,13.81)
        hinge(L,(651,0,186),71.41,10.76,Iron)
        for s in [-1,1]:
            L.beam((600,s*26,204),(653,s*26,186),11.31,17.61,Iron)
            L.beam((653,s*26,186),(647,s*26,135.41),11.31,16.44,Mustard,normal=X)
        scoop(L,(600,0,0))

def digger(L):
    L.radius=33;L.strength=.37
    diggerbody(L)
    arm(L)

def haulerbase(L):
    # Twin rear tire banks and steering axle below the wide flat nose.
    L.box((-7,0,147),(714,199,71),Reinforced,L.pick(6,0,0))
    for s in [-1,1]:
        L.box((-17,s*84,194),(691,37,44),Mustard,L.pick(3.34,0,0))
        wheel(L,(-255,s*133.71,103.41),102.14,68.31,s,Mustard,True,False,False)
        wheel(L,(-255,s*204.13,103.41),102.14,68.31,s,AutoYellow,True,True)
        wheel(L,(245,s*191.61,103.41),102.14,83.37,s,AutoYellow,True,True)
        if L.mid:
            L.box((-93,s*142,143),(78,73,118),Iron,L.pick(6.11,0,0))
            L.box((43,s*147,127),(142,92,137),AutoYellow,L.pick(9.71,0,0))
            L.box((43,s*151,199),(149,101,12.41),Iron,L.pick(1.8,0,0),top=DeckSteel)
            L.box((44,s*193,117),(86,4.21,37.41),Mustard)
            L.rect((44,s*195.71,117),73,31,'stripe',Y*s)
            for x in [-9.81,93.31]:
                L.box((x,s*194,133),(10.51,5.41,112),Iron)
            L.box((-254,s*187,222),(231,139,14.51),Mustard,L.pick(1.64,0,0))
            L.box((244,s*184,231),(269,142,14.51),AutoYellow,L.pick(1.71,0,0))
            L.box((-363,s*192,143),(13.33,103,127),Rubber,angles=(0,6.31,0))
            L.rect((-376.11,s*192,111),81,9.71,'chevron',-X)
            L.box((126,s*194,159),(11.77,83.31,137.41),Rubber,angles=(0,7.13,0))
            if L.hi:
                L.pin((75,s*172,205),11.4,6.81,Steel,Z,10)
                L.pin((75,s*172,211.76),9.16,2.46,Iron,Z,8)
                for dx in [-36,23]:
                    L.pin((-82+dx,s*178,142),13.17,8.61,Pewter,Y*s,8)
    for x in [-255,245]:
        L.rod((x,-182,103.41),(x,182,103.41),25.41,Iron,L.pick(12,7,5))
        L.oval((x,0,103.41),(51.31,63.41,51.81),Reinforced,L.pick(12,8,5),L.pick(6,4,3))
    L.box((-367,0,144),(59,209,89),Yellow,L.pick(4.63,0,0))
    L.rect((-397,0,146),139.11,34.11,'chevron',-X)
    if L.mid:
        for s in [-1,1]:
            L.box((-394,s*83,166),(13.41,39.31,24.11),Gasket,L.pick(1.73,0,0))
            L.rect((-401,s*83,166),35.81,19.34,Tail,-X)
            ram(L,(-322,s*93,140),(-106,s*91,213),19.71,Pewter)

def tipper(L):
    m=AutoYellow
    inner=paint('95714f',.75,.29,.88,'beam')
    side=[(-476,304),(-369,245),(-277,222),(76,219),(154,234),(229,434),
          (207,456),(-279,427),(-356,403),(-477,334)]
    floor=side[:7]
    for s in [-1,1]:
        slab(L,side,s*241,17.41,m,inner,edge=Mustard)
        L.beam((-477,s*241,333),(-356,s*241,405),27,18,Mustard,L.pick(1.31,0,0))
        L.beam((-355,s*241,405),(-280,s*241,427),27,18,Mustard,L.pick(1.31,0,0))
        L.beam((-280,s*241,427),(210,s*241,456),27,18,Mustard,L.pick(1.31,0,0))
        if L.mid:
            for x0,z0,x1,z1 in [(-332,259,-370,388),(-279,243,-304,414),(-197,233,-212,425),
                    (38,231,53,434),(111,239,142,440),(148,247,205,437)]:
                L.beam((x0,s*252,z0),(x1,s*252,z1),15.43,29.34,m,L.pick(1.51,0,0),normal=Y)
            L.beam((-283,s*251,231),(75,s*251,229),17.81,26.34,m,L.pick(1.37,0,0),normal=Y)
            L.beam((-281,s*251,389),(186,s*251,415),13.67,19.46,Mustard,normal=Y)
            L.rect((-82.61,s*250.23,342.14),201,55,'quarry',Y*s)
            L.rect((-249,s*250.26,337.44),48,48,'hazard',Y*s)
            L.rect((82,s*250.26,339),47,47,'numeral',Y*s)
            if L.hi:
                for x0 in (-164,-34):
                    L.rect((x0,s*250.31,269.31),82.71,16.91,'stripe',Y*s)
    for j,(a,b) in enumerate(zip(floor[:-1],floor[1:])):
        p0=v((a[0],0,a[1]+6));p1=v((b[0],0,b[1]+6))
        normal=unit(np.cross(p1-p0,Y))
        L.beam(p0,p1,478,16.41,inner,normal=normal)
    L.box((291,0,485),(263,504,19),Mustard,L.pick(1.91,0,0),angles=(0,-11,0))
    L.box((418,0,511),(26,507,20),AutoYellow,L.pick(1.84,0,0))
    for s in [-1,1]:
        slab(L,[(185,394),(227,389),(391,493),(208,459)],236*s,18,Mustard)
    L.rect((431.44,0,511),341.81,16.71,'stripe',X)
    # Piled graded aggregate. A low crown and some larger fractured pieces.
    if L.mid:
        nx,ny=L.pick(26,12,6),L.pick(19,9,5)
        u,t=np.meshgrid(np.linspace(-1,1,nx),np.linspace(-1,1,ny))
        w=cl(1-u**4)*cl(1-t**4)
        z=294+31*u+132*w+.21*np.sin(46.41*u)
        z+=24.41*w*np.cos(5.11*u+1.47*t)+7.11*np.sin(13.71*t+4.31*u)
        z+=w*np.random.default_rng(411).normal(0,8.26,size=u.shape)
        L.grid(pts(-112+296*u,231*t,z),Dirt,shade=.87+.13*w)
        if L.hi:
            for i in range(32):
                ix=L.r.randrange(5,nx-5);iy=L.r.randrange(4,ny-4)
                p=v((-112+296*u[iy,ix],231*t[iy,ix],z[iy,ix]-2.71))
                L.oval(p,(L.r.uniform(6,14),L.r.uniform(4.3,17),L.r.uniform(6,14)),fade(Dirt,L.r.uniform(.73,1.11)),
                       6,3,.77,R=rot(16,31,53*i))

def haulerdeck(L):
    # Grille housing, service steps, paired air intakes and cab to port.
    L.box((253,0,231),(385,304,67),Mustard,L.pick(4.11,0,0))
    L.box((298,0,264),(304,484,21),AutoYellow,L.pick(2.11,0,0),top=DeckSteel)
    L.box((380,0,180),(131,257,194),AutoYellow,L.pick(3.51,0,0))
    grille(L,(446,0,206),229.31,132.47,X,Iron,'grill')
    L.box((444,0,111),(54,357,71),Mustard,L.pick(3.66,0,0))
    L.rect((471.41,0,114.41),151.41,31.41,'stripe')
    L.box((395,0,281),(91,481,31),Iron,L.pick(1.11,0,0),top=DeckSteel)
    workcab(L,(321,-135.31,276),166.71,164,151.63,AutoYellow,False)
    L.box((287,74,332),(123,251,111),AutoYellow,L.pick(3.1,0,0))
    if L.mid:
        grille(L,(349.11,91,342),116,68,X,Iron)
        grille(L,(274,200.21,344),87,56,Y,Iron,'grill')
        for s in [-1,1]:
            L.box((457,s*124,128),(31,73.41,41.31),Gasket,L.pick(1.33,0,0))
            L.rect((473,s*124,128),68,34.41,Head)
            L.box((446,s*155,88),(59,34.74,39),AutoYellow,L.pick(2.91,0,0))
            L.pin((470,s*155,84),11.41,12.41,Iron,X,10)
            # Guard rails around the side service platforms.
            x=303 if s<0 else 226
            railing(L,[(x,s*234,273),(439,s*234,277),(439,s*174,277)],Safety,91,96)
        L.rect((447,0,265),93.61,21.67,'quarry')
        L.rect((447,0,173),101,24,'chevron')
        for y in (28,161):
            L.lathe((271,y,375),[(0,24.11),(23,29.11),(47,29.11),(53,31.11),(62,29)],Iron,L.pick(13,7,5))
            L.pin((271,y,436),32.41,6.41,Zinc,Z,L.pick(13,7,5))
        L.rod((355,196,282),(355,196,423),14.71,Iron,L.pick(11,7,5))
        L.pin((355,196,417),16.81,34.11,Burn,Z,L.pick(11,7,5))
        L.disc((355,196,451.31),12.43,Obsidian,Z,11)
        # Cab service ladder, biased away from the headlamps.
        ladder(L,(452,-202,21),267,0,False,Safety,41,0,True)
        for z in [91,127,269]:
            tie(L,(452,-225,z),(440,-158,z),6.94,Mustard,True)
        lamp(L,(391,179,289),8.43,GoldGlow)
        if L.hi:
            for j in range(5):
                z=173+17*j
                L.box((447.21,0,z),(4.26,222.36,3.91),Pewter)
            for s in [-1,1]:
                a=v((412,s*155,293))
                L.rod(a,a+Z*73,1.87,Zinc,7)
                L.disc(a+Z*73,7.11,Amb,X,8)
            L.pipe([(418,-177,287),(390,-163,303),(374,-171,391),(399,-186,428)],2.46,Steel,5)
            L.box((401,-187,414),(7.81,21,35.63),Gasket,1.51)
            L.rect((397,-187,414),17,31,Window,-X)
            L.pin((387,168,287),11.46,4.79,Pewter,Z,9)

def hauler(L):
    L.radius=47;L.strength=.36
    haulerbase(L)
    tipper(L)
    haulerdeck(L)

MODELS=dict(Digger=digger,Haul=hauler)
if __name__=='__main__':dockrun(MODELS)
