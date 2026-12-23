"""Armored hull, modular side skirts, deck fittings, lights and field stowage."""
from tank_core import *
import tank_tracks as tracks

def lower(full):
    loft=[]
    for x,w,z0,z1 in ((-378,98,61,136),(-343,105,42,134),(209,105,42,128),
                       (291,104,46,107),(371,99,75,91),(384,95,82,93.7)):
        loft.append([(x,-w+13,z0),(x,w-13,z0),(x,w,z0+11),(x,w,z1),(x,-w,z1),(x,-w,z0+11)])
    skin(loft,PLATE*.68,False)
    loft=[]
    for x,w,base,z in ((-381,109,91,144),(-359,110,97,155),(-196,109,105,157),
                         (98,108,119,157),(189,107,111,143.5),(318,106,88,111),
                         (377,105,77,97),(387,93,82,93)):
        loft.append([(x,-w+5,base),(x,w-5,base),(x,w,base+4),(x,w,z-4),
                     (x,w-8,z),(x,-w+8,z),(x,-w,z-4),(x,-w,base+4)])
    skin(loft,PLATE,False)
    # Ring race and flange. The turret and gun belong to separate meshes.
    cylinder((-9.,0.,151.),(-9.,0.,161.),118.,FIELD,32 if full else 16)
    if full:
        cylinder((-9.,0.,152.),(-9.,0.,156.6),124.,PLATE,29)
        for i in range(16):
            p=V(-9.,0.,156.72)+V(cosd(i*22.5),sind(i*22.5),0.)*120.7
            hexnut(p,Z,2.1,SPRING,False)
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            # Flared sponson and bevel along the flight of the armor panels.
            chunks=[]
            for x,w,d,h in ((-366.,145.,111.,143.),(-336.,168.,120.,151.),
                             (-205.,171.,121.,151.),(119.,171.,121.,150.),
                             (273.,169.,121.,142.),(330.,162.,115.,134.),(359.,152.,101.,119.)):
                chunks.append([(x,98.,d),(x,w-7.,d),(x,w,d+3.1),(x,w,h-6.),
                               (x,w-7.,h),(x,98.,h)])
            skin(chunks,PLATE,False)
            box((.0,170.,117.),(622.,7.,24.),FIELD,1.8 if full else 0)
            if full:
                bar((-344.,104.,118.),(-375.,103.,69.),9.,16.,FIELD)
                for x in (-282.,-198.,-115.,-34.,49.,132.,215.,291.):
                    p=V(x,144.,134.)
                    box(p,(4.41,58.,17.3),FIELD,.81)
                    box(p+Y*27.,(16.,6.,14.),SPRING)
                for y in (129.,151.):
                    box((-325.,y,125.),(50.,12.,16.),CHAR)
            # Flexible, mud-stained flaps. The forward apron is folded upward.
            with frame((356.,139.,104.),Y,-12.):
                box(O,(6.,60.,24.),PLATE,1.2 if full else 0)
                box((5.,0.,-27.),(3.41,61.,38.),SOFT,.87 if full else 0)
                if full:
                    panel((6.82,0.,-27.),-Y*57.,Z*35.,SIDE*.51,X)
                    box((6.8,0.,-12.),(3.26,62.,4.),FIELD)
                    for y in (-22.,-9.,9.,22.):hexnut((8.54,y,-12.),X,1.5,BOLT,False)
            with frame((-354.,139.,78.),Y,5.):
                box(O,(4.8,62.,83.),SOFT,1.1 if full else 0)
                if full:
                    panel((-2.54,.0,.0),Y*59.,Z*81.,SIDE*.51,-X)
                    for y in (-24.,-9.,9.,24.):
                        box((-3.44,y,-2.61),(2.3,1.9,71.),SOFT)
                    box((-5.,.0,26.),(3.,62.,7.3),SPRING)
    if full:tracks.fixed()
    else:tracks.simple()

def skirt_panel(index,full=True,hit=False):
    """Origin on the centre of one hanging side plate. +Y faces out."""
    fore=index>=4
    top=41. if index<=6 else 31.
    bottom=(-19.,-33.,-37.,-35.,-39.,-39.,-38.,-27.)[index]
    r=40.35
    outline=[(-r+5.,bottom),(r-6.,bottom),(r,bottom+5.4),(r,top-5.),(r-5.,top),
             (-r+5.,top),(-r,top-5.),(-r,bottom+5.4)]
    p=[V(x,4.3,z) for x,z in outline]
    # Outer face is cast around a darker suspension backing.
    facet(p,Y,9.43,PLATE*(.92+.081*sin(index*3.1)),1.6 if full else 0.)
    h=(top-bottom)*.56
    center=top-h*.5-6.
    if fore:
        q=[(-r+5.,center-h*.5),(r-8.,center-h*.5),(r-2.,center-h*.5+4.),(r-2.,top-6.),
             (-r+4.,top-6.),(-r+2.,top-11.)]
        facet([V(x,6.12+(top-z)*.073,z) for x,z in q],V(.0,1.,.073).unit(),6.2,
              PLATE*(1.02 if index!=5 else .91),1.06 if full else 0.)
    if not full:return
    # Extra composite layer, tie rails and rubberized apron with fasteners.
    lower=bottom-7.5
    h=23. if index>0 else 17.
    row=[V(x,6.,z) for x,z in ((-r+6,lower),(r-6,lower),(r-2,lower+4),(r-2,lower+h),(-r+2,lower+h),(-r+2,lower+4))]
    facet(row,Y,4.11,SIDE*(.613 if fore else .74),.78)
    box((0.,6.6,lower+h-2.7),(76.,2.8,4.7),FIELD,omit=(-2,))
    for x in (-31.,.0,31.):hexnut((x,8.11,lower+h-2.7),Y,1.57,IRON,False)
    for s in S:
        with frame((s*24.,.0,top)):
            box(O,(17.,11.,10.),FIELD,1.04)
            cylinder((-10.,4.,.0),(10.,4.,.0),2.88,SPRING,7)
            hexnut((0.,6.9,-1.),Y,1.67,BOLT)
        y=8.09 if fore else 4.45
        for z in (top-12.,top-31.):
            hexnut((s*30.,y+(top-z)*.05 if fore else y,z),Y,1.94,BOLT,False)
    y=8.61 if fore else 4.43
    if index in (0,1,6):handle((-11.,y,top-18.),(11.,y,top-18.),Y,3.8,1.13,BOLT,5)
    if index==2:label((.0,y,5.),X*18.,Z*18.,'chev',MARK,n=Y)
    if index==5:label((.0,y,6.),X*25.,Z*13.,'hood',MARK,n=Y)
    if hit:
        for i in range(1+index%4):
            loc=V(rnd(-28.,27.),y+.64,rnd(-1.,top-13.))
            hit_plate(loc,Y,rnd(2.31,5.89))
        if index%6==0:
            bar((-19.,y+1.4,-5.),(15.,y+1.4,13.),.94,.76,CHIP*.73)
            bar((-9.,y+1.28,-8.),(8.,y+1.28,7.),.61,.71,GRIME)
        if index==4:bar((-29.,y+1.4,17.),(-11.,y+1.4,9.),1.56,1.3,IRON)

def armor_sides(full,damaged):
    for s in S:
        for i in range(8):
            x=-290.5+i*83.
            if damaged and ((s==1 and i==1) or (s<0 and i==5)):continue
            wounded=damaged and i in (0,2,4,6,7)
            with frame((x,174.*s,103.),axes=(X,Y*s,Z)):
                angle=(-7. if i%2 else 4.) if wounded else 0.
                with frame(O,X,angle):
                    skirt_panel(i,full,wounded)
        with frame(axes=(X,Y*s,Z)):
            # Slanted front returns and the rear fender cap.
            for pts,sh in (([(327,76),(344,73),(359,94),(354,117),(337,131),(327,131)],1.),
                           ([(-349,89),(-333,88),(-333,142),(-355,133),(-361,104)],.87)):
                facet([V(x,173.,z) for x,z in pts],Y,12.,PLATE*sh,1.72 if full else 0.)
            if full:
                for x in (-349.,341.):
                    for z in (102.,118.):hexnut((x,173.21,z),Y,2.,SPRING)
                if damaged:
                    p=V(-211.,173.,105.) if s>0 else V(127.,173.,105.)
                    bar(p+V(-42.,0.,12.),p+V(31.,3.,-9.),4.73,6.9,IRON)
                    cylinder(p+V(-21.,3.,-13.),p+V(19.,3.,-13.),3.71,SPRING,8)
                    for q in (-25.,16.):
                        bar(p+V(q,-4.,11.),p+V(q+5.,4.,-29.),4.2,2.8,LUG)

def nose(full,damaged):
    # Shallow glacis with removable wedge panels and centre splash rail.
    facepts=[(153,-103,151),(153,103,151),(344,103,106),(385,87,96.5),(385,-87,96.5),(344,-103,106)]
    facet(facepts,V(.235,.0,1.).unit(),6.,PLATE,1.76 if full else 0.)
    skin_box((381.,0.,87.),(11.,203.,17.),PLATE,full,2.26)
    skin_box((377.,0.,76.),(9.3,174.,8.4),WELD,full,1.21)
    with frame((266.,0.,125.63),Y,13.21):
        for s in S:
            outline=[(-43.,4.),(52.,4.),(57.,9.),(57.,91.),(52.,96.),(-43.,96.)]
            facet([V(x,y*s,2.61) for x,y in outline],Z,3.14,PLATE,1.03 if full else 0.)
        if full:
            for x in (-38.,48.):
                for y in (-86.,-16.,16.,86.):hexnut((x,y,2.81),Z,1.87,BOLT)
            box((13.,0.,4.7),(4.1,199.,7.4),RIB,1.21)
            for s in S:
                box((9.,s*74.,3.71),(13.,8.3,4.),FIELD,.79)
                handle((-33.,s*63.,3.),(-33.,s*29.,3.),Z,4.72,1.24,SPRING)
            label((32.,-36.,2.95),-Y*52.,-X*17.,'hull',MARK,n=Z)
            disk((33.,41.,2.87),Z,11.38,WHITE.uv('weight'),15,ref=-Y)
            if damaged:
                for i in range(4):hit_plate((-8.+i*5.7,32.+i*8.,3.46),Z,3.2+i*.73)
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            # Headlamp pods are protected by a wraparound guard and metal cheeks.
            skin_box((325.,134.,133.8),(44.,48.,23.),PLATE,full,3.61)
            with frame((345.,134.,134.),Y,-8.):
                skin_box((1.,.0,.0),(7.,46.,21.9),CHAR,full,1.39)
                if full:
                    if damaged and s<0:
                        box((5.,.0,0.),(4.,38.,13.),ASH,1.37)
                        cylinder((7.,-4.,.0),(11.,-4.,.0),3.7,SPRING,8)
                    else:
                        for y,r,m in ((-10.,7.9,BULB),(4.,6.,BULB),(15.,3.38,ORANGE)):
                            bar_light((5.,y,.0),X,r,m)
                    for y in (-22.,-1.,22.):handle((6.,y,-9.),(6.,y,9.),X,8.6,1.06,SPRING,5)
                    for z in (-3.81,3.81):bar((14.31,-22.,z),(14.31,22.,z),1.37,1.4,SPRING)
                else:
                    panel((4.91,-8.,0.),-Y*21.,Z*15.,BULB,X)
                    panel((4.91,12.,0.),-Y*12.,Z*12.,ORANGE,X)
            with frame((376.,78.,85.),Y,6.2):
                skin_box(O,(24.,24.,27.),PLATE,full,2.7)
                if full:
                    torus((14.,.0,-2.),Y,8.,2.54,IRON,11,5,ref=X)
                    cylinder((12.,-12.,4.),(12.,12.,4.),3.71,STEEL2,7)
            if full:
                # Forward deflector seam and shackle-point base.
                bar((332.,101.,109.),(381.,100.,95.),3.1,3.7,FIELD)
                pipe([(356.,113.,96.),(370.,107.,84.),(381.,106.,81.),(382.,99.,82.)],2.3,SPRING,7)
                for y in (21.,43.,62.):hexnut((386.71,y,89.),X,1.74,IRON,False)
                pipe([(356.,113.,96.),(346.,119.,126.),(326.,116.,147.),(298.,110.,141.)],1.53,FIELD,6)
    if full:
        pipe([(389.,-72.,89.),(395.,-63.,78.),(394.,-33.,72.),(394.,14.,74.),
              (395.,53.,76.),(391.,74.,89.)],2.08,IRON,7)
        for y in (-34.,32.):box((391.,y,76.),(8.,6.1,10.),LUG,1.43)

def cooler(p,w,l,count,col,full):
    with frame(p):
        box(O,(w+4.,l+3.1,4.),SPRING,1.26 if full else 0.)
        panel((0.,0.,2.11),Y*l,-X*w,VENT,Z)
        if full:
            for i in range(count):
                x=w*((i+.5)/count-.5)
                with frame((x,0.,2.84),Y,-21.):
                    box(O,(w/count*.63,l*.988,1.13),col*rnd(.81,1.12),omit=(-3,-2,2))
            for s in S:
                box((0.,s*l*.49,4.4),(w+3.,4.7,4.4),col,.78,omit=(-3,))
                for t in S:hexnut((w*t*.401,l*s*.49,6.73),Z,1.51,BOLT,False)
            box((.0,.0,4.6),(w,2.1,2.71),col,omit=(-3,))

def deck(full,damaged):
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            cooler((-292.,47.,156.1),121.,79.,13,FIELD,full)
            cooler((-180.,47.,157.6),62.,78.,8,RIB,full)
            if full:
                bar((-365.,100.,156.),(-132.,100.,158.3),2.73,3.,WELD)
                bar((-364.,5.,154.),(-133.,5.,158.),2.21,2.34,FIELD)
                for x in (-350.,-219.,-133.):
                    box((x,75.,158.3),(14.,26.,5.6),STEADY,1.57)
                    handle((x,68.,162.),(x,82.,162.),Z,4.38,1.33,BOLT,5)
                # Fitted sponson covers with different latches fore and aft.
                for i,x in enumerate((-282.,-187.,-92.,3.,98.,193.,267.)):
                    length=91. if i<6 else 50.
                    z=151. if x<122. else 151.-.055*(x-122.)
                    with frame((x,140.,z),Y,0. if x<122. else 3.25):
                        box(O,(length,50.,7.),PLATE,1.42,omit=(-3,))
                        panel((0.,0.,3.66),X*(length-5.),Y*43.,PLATE*rnd(.87,1.08),Z)
                        if i==3 or i==6:
                            label((.0,1.41,3.83),X*24.,Y*12.,'hood',MARK,n=Z)
                        box((length*.27,-21.,4.7),(10.,5.11,4.22),BOLT,omit=(-3,))
                        for j in S:
                            x0=j*length*.354
                            cylinder((x0-5.,21.,3.8),(x0+5.,21.,3.8),2.04,FIELD,6)
                        if i in (0,2,4):handle((-11.,3.,3.72),(11.,3.,3.72),Z,3.1,1.08,IRON,5)
                # Tow cable with a forked loop and sheath, secured either side.
                points=[(-312.,127.,155.),(-307.,121.,158.),(-285.,119.,159.),(-248.,123.,158.),
                        (-112.,125.,159.),(79.,123.,158.),(196.,124.,153.),
                        (252.,126.,149.),(273.,133.,145.),(270.,142.,147.),(251.,143.,148.),
                        (214.,132.,151.),(108.,130.,158.),(-58.,132.,159.),
                        (-202.,131.,157.),(-261.,129.,157.),(-296.,135.,157.),(-312.,127.,155.)]
                pipe(points,2.56,SPRING,7)
                pipe([(x,y-1.11,z+1.93) for x,y,z in points],.71,IRON,5)
                for i,x in enumerate((-254.,-118.,46.,192.)):
                    z=158. if x<100. else 153.
                    box((x,128.,z+2.55),(6.1,19.,6.),WRAP if i%2 else LUG,1.13)
                    for t in S:hexnut((x,128.+t*7.,z+5.73),Z,1.1,BOLT,False)
                for x in (-310.,-187.,196.):
                    p=V(x,158.,154.1 if x<100. else 149.4)
                    box(p,(14.1,9.3,4.),FIELD,1.27)
                    torus(p+Z*5.7,Y,4.38,1.17,STEADY,9,4,ref=X)
            else:
                bar((-314.,133.,151.3),(243.,133.,149.),14.,6.,RIB)
    # Off-centre driver's station and the covered observation prisms.
    with frame((177.,-49.,149.1),Y,8.4):
        box(O,(85.,83.,10.),PLATE,3.9 if full else 0.)
        cylinder((0.,0.,4.),(0.,0.,10.),35.7,FIELD,18 if full else 9)
        cylinder((0.,0.,10.),(0.,0.,12.71),31.4,PLATE,16 if full else 8)
        if full:
            for i in (-1,0,1):
                with frame((33.-i*i*8.,i*22.,14.),Z,i*33.):
                    glass_block(O,(15.,22.1,11.43),MAP,VIEW)
            handle((-19.,-8.,12.8),(-19.,8.,12.8),Z,4.7,1.36,FIELD,5)
            for s in S:
                cylinder((-31.,15.*s,9.),(-31.,24.*s,9.),4.23,BOLT,7)
                hexnut((-8.,s*22.,12.93),Z,1.73,BOLT)
        else:
            box((29.,0.,14.1),(19.,49.,11.),FIELD)
            panel((38.7,0.,14.1),-Y*45.,Z*7.,VIEW,X)
    with frame((177.,50.,149.),Y,8.4):
        box(O,(81.,76.,7.14),RIB,1.93 if full else 0.)
        panel((.0,.0,3.77),X*75.,Y*71.,SCREEN,Z)
        if full:
            for y in (-25.,0.,25.):box((0.,y,5.),(79.,3.3,3.2),FIELD)
            for x in (-23.,21.):
                bar((x,-32.,8.),(x,32.,8.),4.1,5.3,MAP)
            if damaged:
                bar((-11.,-31.,10.),(14.,21.,14.),2.1,4.6,IRON)

def rear(full,damaged):
    # Stepped aft armor, angled deflector doors and marker light guards.
    box((-379.,0.,100.),(9.2,202.,74.),PLATE,2.4 if full else 0.)
    box((-384.,0.,112.),(7.,149.,58.),FIELD,2.02 if full else 0.)
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            panel((-387.69,38.,119.),Y*65.,Z*37.1,VENT,-X)
            skin_box((-365.,121.,134.),(29.,53.,39.),PLATE,full,2.6)
            skin_box((-379.,128.,132.),(11.,52.,23.),CHAR,full,1.7)
            if full:
                for i in range(7):
                    z=101.2+i*5.44
                    bar((-388.,5.,z),(-388.,71.,z),1.87,2.13,SPRING)
                for i,(y,lens) in enumerate(((112.,STOP),(127.,ORANGE),(142.,STOP))):
                    bar_light((-385.,y,132.),-X,5.9,lens)
                for y in (101.,121.,145.,153.):
                    handle((-382.,y,122.),(-382.,y,142.),-X,11.71,1.29,IRON,5)
                for z in (125.,139.):box((-393.,126.,z),(1.6,54.,1.43),FIELD)
                label((-390.1,39.,89.),Y*42.,Z*14.,'hull' if s>0 else 'platoon',MARK,n=-X)
                # Tow eyes on the reinforced rear plate.
                box((-386.,89.,78.),(17.2,22.,27.),PLATE,2.13)
                torus((-398.,89.,76.),Y,8.74,2.51,IRON,12,5,ref=X)
                cylinder((-397.,71.,81.),(-397.,107.,81.),3.71,BOLT,8)
                for x in (74.,103.):
                    box((-385.,x,109.),(9.8,7.6,39.),RIB,1.1)
                for y in (77.,102.):hexnut((-391.,y,120.),-X,1.83,IRON)
                for y in (19.,58.):hexnut((-388.1,y,65.),-X,2.04,BOLT)
                bar((-347.,163.,137.),(-379.,131.,143.),7.,7.,MAP)
                if damaged and s>0:
                    for i in range(4):hit_plate((-388.,71.+i*8.,98.+sin(i)*16.),-X,4.74+i*.62)
            else:panel((-384.91,126.,132.),Y*39.,Z*9.4,STOP,-X)
    if full:
        # Compact row of hinged recovery cases below the louvres.
        for j in range(5):
            y=(j-2.)*25.
            box((-387.,y,70.),(10.,23.4,17.),RIB,1.14)
            box((-392.1,y,70.),(2.7,21.3,13.8),FIELD)
            box((-394.,y,70.),(2.1,14.4,3.9),BOLT)
        for z in (114.,139.):
            box((-389.,.0,z),(4.2,8.,9.2),BOLT)
            hexnut((-391.27,.0,z),-X,1.43,IRON)
        handle((-391.,-39.,87.),(-391.,-11.,87.),-X,7.1,1.64,IRON)

def surface(m,damaged=False):
    a=np.frombuffer(b''.join(m.v),dtype=DTYPE).copy()
    p=a['p'].astype(float);x,y,z=p.T
    grit=.43*np.sin(.037*x-.061*z)+.27*np.cos(.069*y+.013*x-.093*z)+.24*np.cos(.143*x+.112*y-.019*z)
    low=np.clip((116.-z)/107.,0.,1.)
    exhaust=np.exp(-((x+353.)/45.)**2-((z-133.)/31.)**2)
    dust=np.clip(.39*low+.25*grit-.18,.0,.68)
    tint=np.clip(.996+.047*grit-.134*low-.16*exhaust,.63,1.17)
    if damaged:
        soot=np.exp(-((x+166.)/136.)**2-((y-162.)/78.)**2)
        soot+=np.exp(-((x-86.)/78.)**2-((y+163.)/90.)**2)
        tint*=1.-.44*soot
    clr=a['c'][:,:3].astype(float)
    clr=clr*(1.-dust[:,None])+dust[:,None]*np.column_stack((clr[:,0]*1.18,clr[:,1],clr[:,2]*.74))
    a['c'][:,:3]=np.clip(clr*tint[:,None],5.,255.).astype('u1')
    m.v=[v.tobytes()for v in a]

def build(full=True,damaged=False):
    tag='Hit' if damaged else ('' if full else 'Low')
    m=open_mesh(tag)
    lower(full);armor_sides(full,damaged);deck(full,damaged);nose(full,damaged);rear(full,damaged)
    surface(m,damaged)
    finish(m,22 if full else 12,39.,.46)
def fragment():
    m=open_mesh('Apron')
    with frame((0.,-2.,2.1)):
        skirt_panel(1,True,True)
    finish(m,16,19.,.41)
if __name__=='__main__':
    build();build(True,True);build(False);fragment()
