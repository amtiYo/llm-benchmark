"""Cairn 74 turret exterior, applique armor, sight housings and stowage."""
from tank_core import *

def core(full):
    n=27 if full else 15
    cylinder((0.,.0,-1.),(0.,.0,13.),115.,FIELD,n)
    cylinder((0.,.0,8.),(0.,.0,17.),121.,HEAD,n)
    lathe(O,Z,[(6.,118.),(8.7,126.),(16.,133.),(22.,136.)],RIB,n,False)
    if full:
        ring((.0,.0,8.),Z,119.,111.,4.7,RIB,25)
        for i in range(20):
            a=tau*i/20.
            p=V(cos(a)*129.8,sin(a)*129.8,12.)
            hexnut(p,p.unit(),1.72,BOLT,False)
            with frame(O,Z,360.*i/20.):
                bar((122.,.0,8.),(139.,.0,23.),5.31,4.14,HEAD)
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            facet([(-207.,106.,25.),(-167.,106.,19.),(-109.,106.,16.8),
                   (-72.,106.,25.),(-78.,106.,39.),(-198.,106.,39.)],Y,20.,HEAD,1.34 if full else .0)
            if full:
                bar((-232.,89.,35.),(-164.,91.,19.),8.7,7.3,RIB)
                bar((-199.,131.,24.),(-77.,139.,17.),3.8,4.6,SPRING)
                for x in (-183.,-142.,-94.):
                    box((x,119.,24.),(6.3,30.,8.4),FIELD)
    loft=[]
    for x,w,base,top in ((-188.,93.,21.,85.),(-157.,109.,18.,93.),(-87.,118.,12.,94.),
                        (13.,126.,12.,94.),(67.,113.,14.,93.),(112.,69.,19.,87.),(122.,49.,28.,79.)):
        loft.append([(x,-w+13,base),(x,w-13,base),(x,w,base+16.),(x,w,top-12.),
                     (x,w-14.,top),(x,-w+14.,top),(x,-w,top-12.),(x,-w,base+16.)])
    skin(loft,HEAD,False)
    # The breech stays concealed. The black recess is only an exterior shadow.
    box((116.,.0,57.),(13.,89.,62.),CHAR,2.1 if full else .0)
    box((117.,.0,88.),(21.,92.,7.),MAP,1.31 if full else .0)
    for s in S:
        box((120.,s*42.,48.),(23.,8.,61.),FIELD)
        if full:
            p=V(108.,s*32.,90.)
            box(p,(23.,17.,5.),RIB,1.41)
            handle(p+Y*6.,p-Y*6.,Z,4.4,1.11,SPRING,5)

def cheek(full,damaged):
    # The panels are specified by stations from the gun well to the shoulder.
    # Rings run from the back bottom corner to the lower edge, nose and crown.
    def row(u):
        y=43.+u*101.
        xy=[(-32.,23.+u*7.),(140.-119.*u,18.+u*11.),(180.-108.*u,42.+u*1.6),
            (188.-108.*u,54.-u*1.67),(156.-115.*u,81.4-u*3.1),
            (111.-98.*u,94.1-u*5.31),(-35.,92.-u*5.25)]
        return [V(x,y,z) for x,z in xy]
    skin([row(u) for u in ((.0,.34,.67,1.) if full else (.0,1.))],HEAD,False)
    for k,j in enumerate((2,3,4)):
        # Applique plates backed by narrow strips of darker welded metal.
        left=row(.0);right=row(1.)
        f=(left[j+1]-left[j]).unit();t=(right[j]-left[j]).unit()
        n=t.cross(f).unit()
        if n.x<0:n=-n
        def pos(u,v,d):
            lo=row(u)
            return mix(lo[j],lo[j+1],v)+n*d
        if not full:
            if j==3:
                panel_pts=[pos(u,v,1.38) for u,v in ((.036,.0),(.971,.0),(.971,1.),(.036,1.))]
                facet(panel_pts,n,2.18,HEAD*.84)
            continue
        for i in range(3):
            a=(i+.02)/3.;b=(i+.98)/3.
            tone=(1.03,.96,1.11)[i]
            h=(2.91,6.51,3.8)[k]
            if damaged and j==3 and i==2:
                h=1.84;tone=.59
            corners=[pos(u,v,h) for u,v in ((a+.02,.046),(b-.02,.046),(b,.12),(b,.91),
                       (b-.022,.979),(a+.022,.979),(a,.92),(a,.112))]
            facet(corners,n,h+.41,HEAD*tone,1.17 if j!=2 else .81,False)
            for u in (a+.051,b-.051):
                for v in ((.21,.779) if j==3 else (.43,)):
                    hexnut(pos(u,v,h+.47),n,1.58,BOLT,False)
            if j==4:
                p=pos(a+.081,.773,h+.4);q=pos(b-.081,.773,h+.4)
                handle(p,q,n,4.6,1.07,IRON,5)
            if damaged and j==3 and i in (0,2):
                for q in range(3):
                    p=pos(a+.073+q*.068,.446+.067*sin(i*3+q),h+1.23)
                    hit_plate(p,n,rnd(2.94,5.91))
        if j==3:
            bar(pos(.017,.027,3.31),pos(.99,.026,3.31),2.73,2.8,FIELD,up=n)
    if full:
        pts=[(x,144.1,z) for x,z in ((-26.,35.),(24.,36.),(71.,51.),(32.,74.),(4.,81.),(-26.,80.))]
        facet(pts,Y,8.,HEAD*.89,1.83)
        for x,z in ((-15.,47.),(27.,48.),(48.,54.),(5.,68.)):
            hexnut((x,144.38,z),Y,1.77,BOLT)
        label((38.,144.41,58.),X*21.,Z*10.,'plate',MARK,n=Y)

def banks(full,damage):
    # Tubular launch covers on a fixed, angled mounting rail.
    with frame((-1.,137.,75.),Z,-6.):
        box((.0,.0,-3.3),(78.,20.,16.),FIELD,1.61 if full else 0.)
        for i in range(5 if full else 4):
            q=V(30.-(15. if full else 20.)*i,5.,.0)
            a=V(.491-i*.059,.84,.511+.084*(i%2)).unit()
            if damage and i==0:a=V(.43,.88,-.43).unit()
            if full:
                cylinder(q-a*5.,q+a*13.,6.41,CHAR,8)
                cylinder(q+a*5.,q+a*11.,7.14,MAP,8)
                cylinder(q+a*11.,q+a*21.,5.73,RIB,8)
                cylinder(q+a*21.,q+a*23.,6.26,SPRING,8)
                disk(q+a*23.17,a,4.87,ASH,8)
            else:cylinder(q,q+a*21.,6.47,CHAR,6)
        if full:
            p=V(.0,13.2,-9.41)
            bar(p-X*36.,p+X*38.,3.71,4.18,LUG)
            for x in (-32.,17.,32.):hexnut(p+V(x,2.26,.0),Y,1.41,BOLT,False)

def bundle(p,d,col,full,rolled=False):
    x,y,z=d
    with frame(p):
        if rolled:
            r=.5*min(y,z)
            cylinder((-x*.5,.0,.0),(x*.5,.0,.0),r,col,11 if full else 7)
            if full:
                for t in S:
                    a=V(t*x*.32,.0,.0)
                    cylinder(a-X*2.,a+X*2.,r+.62,TIE,11,cap=False)
                    disk((t*(x*.5+.13),.0,.0),X*t,r*.81,col*.81,10,ref=Y)
                    box((t*x*.32,.0,r+.01),(6.1,7.3,2.3),SPRING)
            return
        box(O,d,col,min(d)*.198 if full else 0.)
        panel((.0,y*.5+.12,.0),X*x*.756,Z*z*.74,col.uv('pack'),Y)
        if not full:return
        for s in S:
            xp=s*x*.217
            box((xp,y*.44,-z*.11),(x*.41,y*.31,z*.494),col*.84,2.43)
            box((xp,y*.53,z*.073),(x*.416,y*.23,z*.156),col,1.76)
            box((xp,y*.66,-z*.04),(x*.084,1.43,z*.47),WRAP)
            box((xp,y*.69,-z*.052),(x*.123,1.76,z*.112),CHAR)
        handle((-x*.13,.0,z*.43),(x*.13,.0,z*.43),Z,z*.16,.773,WRAP,5)

def side_boxes(full,damage):
    # Deeper bustle boxes sit behind a three-piece array of side panels.
    for i,(x,w,h,z) in enumerate(((-177.,47.,54.,54.),(-126.,50.,63.,53.),
                                (-72.,54.,62.,54.),(-18.,51.,47.,51.))):
        y=118. if i==0 else 126.
        skin_box((x,y,z),(w,18.,h),HEAD*(.86+.06*i),full,2.6)
        if i in (1,2):
            box((x,y+8.8,z),(w-2.4,4.,h-6.),RIB,1.31 if full else .0)
            if full:
                for s in S:
                    for q in S:hexnut((x+s*(w*.5-6.),y+11.,z+q*(h*.5-8)),Y,1.68,BOLT,False)
        if full:
            p=V(x,y,h*.5+z)
            box(p,(w-5.,17.4,4.4),HEAD,1.21)
            for j in S:
                q=p+V(j*w*.31,9.3,-4.41)
                box(q,(5.,4.4,9.39),FIELD,.81)
            if i==0:
                panel((x,y+9.3,z),X*(w*.69),Z*(h*.58),SCREEN,Y)
                for j in range(5):
                    box((x,y+10.3,z-13.+j*6.),(37.,2.74,2.31),RIB)
    # Tactical identifier on its own standoff clear of the storage rails.
    box((-98.,139.,58.),(86.,3.3,44.),FIELD,1.91 if full else 0.)
    label((-98.,140.84,58.),X*78.,Z*38.,'platoon',MARK,n=Y)
    if full:
        for x in (-136.,-59.):
            for z in (39.,76.):hexnut((x,140.86,z),Y,1.11,IRON,False)
        label((-23.,135.34,48.),X*29.,Z*15.,'chev',MARK,n=Y)
        bar((-194.,125.,27.),(-149.,135.,27.),3.8,4.1,FIELD)
        bar((-149.,135.,27.),(-17.,138.,27.),3.8,4.1,FIELD)
        for x in (-173.,-83.,-32.):
            p=V(x,122.,22.)
            torus(p,Y,4.01,1.37,STEADY,9,4,ref=X)
        if damage:
            hit_plate((-61.,141.6,56.),Y,8.7)
            hit_plate((-41.,136.2,62.),Y,4.67)
            bar((-131.,142.31,68.),(-115.,142.13,61.),1.84,.92,IRON)

def bustle(full,damaged):
    box((-169.,.0,56.),(89.,217.,64.),HEAD,5.6 if full else 0.)
    box((-211.,.0,62.),(15.,205.,64.),HEAD*.84,3.1 if full else .0)
    box((-225.,.0,36.),(43.,225.,8.),FIELD)
    if full:
        for s in S:
            with frame((-164.,s*49.,91.4)):
                box(O,(83.,91.,5.),HEAD,1.3)
                panel((.0,.0,2.64),X*77.,Y*81.,MAP,Z)
                for x in (-31.,31.):
                    box((x,.0,3.7),(3.,82.,3.7),BOLT)
                    for y in (-37.,37.):hexnut((x,y,5.6),Z,1.24,SPRING,False)
                label((.0,.0,3.02),X*25.,-Y*13.,'hood',MARK,n=Z)
        box((-216.,.0,88.),(8.,207.,6.),RIB,1.34)
        for s in S:
            for x in (-206.,-113.):
                bar((x,s*96.,80.),(x-18.,s*126.,86.),4.73,3.,RIB)
        # Slotted rear rack and field packs.
        for i,size in enumerate((33.,42.,31.,39.,44.)):
            p=V(-229.,-87.+i*42.,58.+sin(i)*3.)
            if damaged and i==1:continue
            with frame(p,Z,90.+rnd(-4.,4.)),frame(O,Y,rnd(-9.,9.)):
                bundle(O,(size,29.,39.+i%3*3.),SACK if i%2 else KIT,True,i in (0,4))
    else:
        for i in range(3):box((-227.,(i-1)*65.,58.),(24.,61.,41.),KIT if i%2 else SACK)
    for i in range(6 if full else 3):
        y=-106.+i*(42.4 if full else 106.)
        bar((-244.,y,37.),(-244.,y,83.),2.6,2.7,RIB)
    for z in ((39.,52.,64.,81.) if full else (39.,81.)):
        box((-245.,.0,z),(2.81,223.,2.61),BOLT)
    if full:
        for s in S:
            bar((-247.,s*109.,79.),(-212.,s*109.,79.),2.3,3.4,SPRING)
            bar((-243.,s*108.,43.),(-217.,s*109.,80.),2.4,3.1,FIELD)
        box((-247.,.0,59.),(3.1,54.,29.),FIELD,1.09)
        label((-248.68,.0,59.),Y*51.,Z*26.,'unit',MARK,n=-X)
        # Canvas rolls on top, held by two strips of webbing.
        for i in range(2):
            p=V(-157.-i*24.,49.,106.)
            with frame(p,Z,90.):bundle(O,(76.,24.,25.),KIT if i else SACK,True,True)
        for y in (22.,74.):
            bar((-198.,y,117.),(-143.,y,117.),5.8,2.4,TIE)
            for x in (-198.,-142.):bar((x,y,93.),(x,y,117.),5.8,2.4,TIE)
            box((-171.,y,118.6),(9.,8.2,3.8),IRON,.83)
        bundle((-150.,-63.,108.),(51.,36.,31.),SACK,True)
        if not damaged:bundle((-189.,-63.,111.),(31.,32.,29.),KIT,True)
    else:
        box((-168.,53.,102.),(53.,74.,22.),KIT)
        box((-161.,-59.,103.),(76.,31.,26.),SACK)

def hatch(p,r,full,observation):
    n=21 if full else 10
    with frame(p):
        cylinder((0.,.0,-5.),Z*5.6,r,FIELD,n)
        cylinder(Z*5.4,Z*10.1,r*.909,HEAD,n)
        if observation:
            for i in range(-2,3):
                with frame(O,Z,36.*i):
                    if full:glass_block((r*.841,.0,9.3),(14.3,18.3,12.41),RIB,VIEW,True)
                    else:box((r*.841,.0,9.3),(14.,18.,12.),FIELD)
        cylinder(Z*9.,Z*13.8,r*.728,HEAD if not observation else RIB,n)
        if not full:return
        ring(Z*12.7,Z,r*.761,r*.708,1.31,SPRING,n)
        cylinder(Z*13.7,Z*14.61,r*.664,HEAD,n)
        for s in S:
            handle((2.,s*r*.43,15.),(-11.,s*r*.43,15.),Z,4.2,1.33,FIELD,5)
            with frame((-r*.791,s*r*.33,13.3)):
                box(O,(15.,9.,8.),STEADY,1.17)
                cylinder((.0,-5.7,1.),(.0,5.7,1.),3.81,IRON,7)
        for i in range(10):
            a=2*pi*i/10.
            p=V(cos(a)*r*.87,sin(a)*r*.87,10.18)
            hexnut(p,Z,1.23,BOLT,False)
        if not observation:label((.0,.0,14.87),X*17.,Y*9.,'plate',MARK,n=Z)
def optics(full):
    # Main sight. Cameras are just above the roof and ahead of the armored lip.
    with frame((68.,-58.,106.)):
        box((.0,.0,-3.),(71.,57.,26.),HEAD,3.54 if full else 0.)
        box((3.,.0,7.),(54.,46.,26.),FIELD,2.4 if full else 0.)
        box((31.,.0,7.),(11.,45.,24.),CHAR,2.3 if full else 0.)
        panel((36.62,.0,7.),-Y*41.,Z*19.7,VIEW,X)
        if full:
            for s in S:
                box((16.,s*24.,7.),(56.,5.3,27.),RIB,1.14)
                for x in (4.,32.):
                    hexnut((x,s*26.87,8.),Y*s,1.54,BOLT,False)
            box((14.,.0,20.),(61.,52.,4.),HEAD,1.41)
            box((37.,-6.,7.),(1.7,2.4,22.),SPRING)
            disk((37.,6.,7.),X,8.69,EYE,15,ref=Y)
            ring((37.4,6.,7.),X,9.14,8.4,.74,BOLT,15)
            for s in S:hexnut((37.21,s*21.,-4.),X,1.31,BOLT,False)
            label((8.,.0,22.26),X*27.,-Y*14.,'watch',MARK,n=Z)
            # Protective cowl extends past the glass at the top only.
            box((36.,.0,15.),(4.4,47.,3.),FIELD,.61)
    # Independent observation head on the second hatch.
    with frame((1.,64.,111.),Z,21.):
        cylinder(O,Z*13.,14.6,SPRING,16 if full else 8)
        cylinder(Z*12.,Z*16.6,17.4,HEAD,15 if full else 8)
        skin_box((1.,.0,28.),(34.,38.,28.),HEAD,full,3.6)
        if full:
            box((16.7,.0,28.),(8.,30.,22.),SPRING,1.74)
            panel((20.8,.0,28.),-Y*27.,Z*18.,VIEW,X)
            disk((21.1,4.,28.),X,6.65,EYE,13,ref=Y)
            for y in (-17.,17.):
                bar((9.,y,14.),(9.,y,43.),4.,3.8,FIELD)
                hexnut((14.,y,29.),X,1.36,BOLT)
            box((8.,.0,42.),(36.,39.,4.7),RIB,1.21)
            handle((-13.,-11.,41.),(-13.,11.,41.),Z,4.11,1.36,FIELD,6)
            pipe([(-13.,-11.,22.),(-23.,-12.,18.),(-26.,-14.,7.),(-31.,-23.,-14.)],1.3,CABLE,6)
        else:panel((18.12,.0,28.),-Y*27.,Z*19.,VIEW,X)

def canvas(full,damaged):
    # Tied rain fly with folds and sag over the outer shoulder.
    if damaged:return
    loc=V(-93.,118.,102.)
    with frame(loc):
        def p(f,u):
            q=abs(f)
            x=f*57.5
            ripple=sin(u*1.83+f*16.)*.94+cos(f*26.-u*1.31)*.81
            y=(20.4-2.1*q+.76*ripple)*cos(u)
            z=(12.7-2.31*q+ripple)*sin(u)-4.2*q*q+1.6*cos(f*6.4)
            return V(x,y,z)
        rows=[[p(i/8.,j*tau/10.) for j in range(10)] for i in range(-8,9)] if full else [
             [p(i,j*tau/7.) for j in range(7)] for i in (-1.,-.01,1.)]
        skin(rows,KIT)
        if full:
            for f in (-.81,-.19,.54,.91):
                pts=[p(f,j*tau/11.) for j in range(11)]
                for a,b in run(pts):
                    a=a+V(.0,a.y*.093,a.z*.071)
                    b=b+V(.0,b.y*.093,b.z*.071)
                    quad(a-X*2.7,b-X*2.7,b+X*2.7,a+X*2.7,TIE)
                box(p(f,.0)+Y*2.,(7.,3.4,5.41),BOLT,.83)
            handle((-33.,19.,2.),(-13.,19.,2.),Y,4.41,1.33,WRAP,6)
            for s in S:
                q=V(57.7*s,0.,-4.)
                disk(q,X*s,8.92,KIT*.74,10,ref=Y)
                torus(q+X*s*.18,X,7.34,.83,TIE,10,4,ref=Y)

def roof(full,damaged):
    hatch((-24.,-57.,93.),37.,full,False)
    hatch((-11.,65.,94.),38.2,full,True)
    optics(full)
    canvas(full,damaged)
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            p=V(-119.,104.,93.1)
            box(p,(21.,17.,19.),RIB,2.4 if full else 0.)
            if full:
                antenna(p+Z*8.6,136. if s<0 else (73. if damaged else 166.),-6.-s*3.,FIELD)
                for x in (-89.,-43.,21.,57.):
                    q=V(x,96.,93.)
                    box(q,(11.,18.,5.71),FIELD,1.11)
                    torus(q+Z*6.,Y,4.66,1.36,IRON,9,4,ref=X)
                for x in (-66.,-14.,31.):
                    p=V(x,13.,95.1)
                    box(p,(46.,13.,2.74),HEAD,.83)
                    for dx in S:hexnut(p+V(dx*17.,.0,1.48),Z,1.14,BOLT,False)
                pipe([(-108.,101.,96.),(-84.,87.,101.),(-54.,87.,102.),
                      (-32.,87.,100.),(18.,84.,98.),(38.,79.,96.)],1.31,CABLE,6)
                handle((-105.,66.,93.),(-75.,66.,93.),Z,5.14,1.29,IRON,6)
                if s<0:
                    box((-96.,106.,97.),(64.,25.,27.),RIB,2.76)
                    label((-96.,119.,98.),X*37.,Z*17.,'unit',MARK,n=Y)
                    for x in (-116.,-76.):box((x,106.,111.),(3.1,24.,3.6),TIE)
            else:cylinder(p,p+V(-16.,.0,149.),1.13,CABLE,5)
    if full:
        # Protected field camera and a low grille behind the hatch pair.
        with frame((73.,56.,101.),Z,7.):glass_block(O,(15.,26.,18.),RIB,VIEW,True)
        box((-91.,.0,95.),(45.,61.,7.),HEAD,1.4)
        panel((-91.,.0,98.61),X*37.,Y*51.,VENT,Z)
        for y in (-18.,18.):bar((-111.,y,99.),(-71.,y,99.),2.1,3.1,BOLT)
        for s in S:
            pipe([(-51.,s*9.,98.),(-33.,s*16.,103.),(-2.,s*16.,102.),(17.,s*8.,98.)],1.14,CABLE,6)
        label((67.,.0,94.63),X*24.,Y*13.,'plate',MARK,n=Z)

def surface(m,damaged):
    a=np.frombuffer(b''.join(m.v),dtype=DTYPE).copy()
    p=a['p'].astype(float);x,y,z=p.T
    grit=.64*np.sin(.043*x+.067*y-.023*z)+.26*np.cos(.092*x-.071*y+.041*z)
    low=np.clip((58.-z)/59.,0.,1.)
    tone=np.clip(.99+.067*grit-.149*low,.7,1.17)
    if damaged:
        soot=np.exp(-((x-48.)/116.)**2-((y-112.)/69.)**2)
        soot+=np.exp(-((x+122.)/78.)**2-((y+162.)/96.)**2)
        tone*=1.-.49*soot
    clr=a['c'][:,:3].astype(float)
    a['c'][:,:3]=np.clip(clr*tone[:,None],5.,255.).astype('u1')
    m.v=[v.tobytes()for v in a]
def build(full=True,damaged=False):
    m=open_mesh('Head'+('Hit' if damaged else ('' if full else 'Low')))
    core(full)
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            cheek(full,damaged and s>0)
            banks(full,damaged)
            side_boxes(full,damaged and s<0)
    bustle(full,damaged);roof(full,damaged);surface(m,damaged)
    finish(m,22 if full else 11,34.,.48)
if __name__=='__main__':
    build();build(True,True);build(False)
