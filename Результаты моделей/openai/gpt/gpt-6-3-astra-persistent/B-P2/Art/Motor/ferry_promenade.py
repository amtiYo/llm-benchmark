"""Promenade fittings, stairs ashore, lifesaving gear and mooring machinery."""
from ferry_core import *

def berth_vest(s,mid,full):
    with frame((mid,s*821.,PROM),axes=(X,Y*s,Z)):
        box((.0,.0,48.),(321.,112.,95.),IVORY,7. if full else .0)
        box((.0,.0,97.),(326.,117.,12.),ORANGE,4. if full else .0)
        logo((.0,-56.4,48.),-Y,66.,63.,'fvest')
        if full:
            for x in (-117.,-36.,36.,117.):
                bar((x,-56.,63.),(x,-56.,99.),6.,7.,CHROME)
                boltcap((x,-60.,71.),-Y,1.9,TRIM,False)
            for x in (-94.,94.):
                handle((x-21.,-56.,53.),(x+21.,-56.,53.),-Y,6.1,2.1,TRIM,6)
            for x in (-76.,76.):bar((x,-55.,105.),(x,55.,105.),2.1,1.41,IRON)

def promenade_rails(ship):
    f=ship.full
    # The terminal-facing parapet carries a large weathered ship's name.
    ship.piece('Transom',[limits(1140.,1173.,-941.,941.,PROM,933.)],'Fittings')
    wall(1140.,1173.,-459.,459.,PROM,935.,NAVY,3.8 if f else .0)
    wall(1138.,1175.,-459.,459.,932.,942.,TIDE)
    logo((1139.31,.0,878.),-X,665.,111.,'fname',full=f)
    if f:
        logo((1173.51,.0,877.),X,257.,77.,'fsalon',base=TRIM)
        for s in S:logo((1139.31,418.*s,876.),-X,82.,83.,'fsail')
    for s in S:
        railing((1158.,s*458.,PROM),(1158.,s*925.,PROM),f,height=108.,wood=True)
        for i,(a,b) in enumerate(((1158.,2650.),(2650.,4700.),(4700.,6750.),(6750.,7870.))):
            points=[(a,b)]
            for x,side in BOARDS:
                if s==side and a<x<b:points=[(a,x-76.),(x+76.,b)]
            if i==1 and s>0:points=[(a,3264.),(3988.,b)]
            q=[]
            for lo,hi in points:
                for u,v in sections(stations(lo,hi)):
                    c=V(u,(half(u)-23.)*s,PROM);d=V(v,(half(v)-23.)*s,PROM)
                    q.append((c,d))
            ship.piece(oriented('Rail'+str(i),s),[axisbox(c+Z*53.,d+Z*53.,14.,106.)for c,d in q],'Fittings')
            for c,d in q:
                railing(c,d,f,height=105.,pitch=147.,wood=True)
                if f:
                    for h in (12.,26.):bar(c+Z*h,d+Z*h,6.,7.1,WHITE0)
            if i in (0,2):
                x=1630. if i==0 else 5970.
                lifering((x,(half(x)-14.)*s,PROM+61.),Y*s,f)
            if i==3:lifering((7560.,(half(7560.)-32.)*s,PROM+59.),-Y*s,f)
        # Solid bow bulwarks protect the mooring station.
        q=[]
        for a,b in sections(stations(7870.,BOW)):
            u=V(a,(half(a)-15.)*s,PROM);v=V(b,(half(b)-15.)*s,PROM)
            q.append((u,v))
        ship.piece(oriented('Bulwark',s),[axisbox(c+Z*57.,d+Z*57.,32.,114.)for c,d in q])
        for a,b in q:
            bar(a+Z*56.,b+Z*56.,29.,112.,HULL)
            if f:
                bar(a+Z*113.,b+Z*113.,36.,8.,MIST)
                bar(a+Z*19.,b+Z*19.,32.,17.,TEAL)
                u=(b-a).unit();n=Z.cross(u)*s
                for pos in (.16,.52,.86):
                    p=mix(a,b,pos)
                    bar(p-n*44.+Z*3.,p-n*11.+Z*107.,12.,16.,IVORY)
                if (b-a).length()>308.:
                    c=mix(a,b,.42)+n*17.+Z*61.
                    with frame(c,axes=(u,n,Z)):
                        box(O,(121.,9.,51.),GHOST,4.)
                        box((.0,5.,.0),(103.,3.,41.),DARK,1.4)
                        bar((-37.,9.,-13.),(36.,9.,-13.),8.,11.,TRIM)
                        for t in S:bar((t*42.,9.,-17.),(t*42.,9.,17.),9.,10.,TRIM)
    ship.piece('Boarding',[bound((x,s*(half(x)+1.),401.),(82.,14.,840.))for x,s in BOARDS],'Ladder')
    for x,s in BOARDS:
        deck_ladder(x,s,f)
        if f:
            p=V(x,(half(x)-103.)*s,PROM+.47)
            panel(p,Y*143.,X*112.,STRIPE,Z)
            line(p-X*67.-Y*s*73.,p+X*67.-Y*s*73.,9.,YELLOW)

def bench(c,yaw,full,wide=221.,cushion=None):
    """Weathered teak bench facing +Y, cast ends and slatted back."""
    with frame(c,Z,yaw):
        if not full:
            box((.0,.0,39.),(wide,51.,14.),WOOD)
            box((.0,-28.,68.),(wide,12.,54.),WOOD)
            for s in S:box((s*wide*.39,.0,17.),(12.,44.,34.),TRIM)
            return
        for s in S:
            x=.41*s*wide
            box((x,.0,4.),(19.,69.,6.),TRIM,1.2)
            bar((x,-19.,4.),(x,-27.,85.),9.,10.,IRON)
            bar((x,21.,4.),(x,19.,44.),9.,9.,IRON)
            bar((x,-26.,39.),(x,29.,39.),9.,8.,IRON)
            bar((x,-21.,67.),(x,18.,67.),7.,7.,STEEL0)
            bar((x,18.,67.),(x,18.,42.),7.,7.,STEEL0)
            for t in S:boltcap((x,26.*t,7.2),Z,2.19,STEEL0,False)
        if cushion:
            box((.0,.0,49.),(wide,51.,16.),cushion,4.)
            with frame((.0,-28.,77.),X,9.):box(O,(wide,15.,61.),cushion,5.)
        else:
            for i in range(5):box((.0,-21.+10.5*i,45.),(wide,9.,5.2),WOOD*(.93+.04*(i%3)))
            for i in range(4):
                z=58.+11.*i
                box((.0,-23.-1.4*i,z),(wide,5.2,9.1),WOOD*(1.09-.06*(i%3)))
                for t in S:boltcap((.41*wide*t,-20.3-1.4*i,z),Y,1.2,CHROME,False)
def seats(ship):
    f=ship.full
    stands=((1427.,-425.,0.),(1661.,-425.,180.),(1437.,319.,0.),(1661.,319.,180.))
    ship.piece('SternSeats',[bound((x,y,PROM+49.),(83.,229.,96.))for x,y,a in stands],
               'Fittings','Equipment')
    for x,y,a in stands:bench((x,y,PROM),a-90.,f)
    ship.piece('Safety',[bound((6142.,-821.,871.),(326.,117.,103.)),
                         bound((2630.,821.,871.),(326.,117.,103.))],'Fittings','Equipment')
    for s,x in ((-1,6142.),(1,2630.)):berth_vest(s,x,f)
    # Aft information kiosk under the roof lip. Passengers can pass both ends.
    ship.piece('RouteBoard',[bound((2794.,368.,942.),(63.,307.,244.))],'Fittings','Equipment')
    with frame((2794.,368.,PROM)):
        for t in S:
            box((.0,t*129.,57.),(22.,27.,114.),TRIM)
            box((.0,t*129.,3.),(53.,43.,6.),STEEL0)
        box((.0,.0,155.),(34.,307.,178.),NAVY,8. if f else .0)
        logo((-17.5,.0,158.),-X,281.,143.,'fmap')
        logo((17.5,.0,158.),X,282.,146.,'froute')
        if f:
            box((.0,.0,242.),(62.,309.,13.),TEAL,2.)
            panel((-23.,.0,234.),X*12.,Y*267.,SOFT,-Z)

def launch(ship):
    f=ship.full
    ship.piece('Rescue',[
        bound((3627.,871.,957.),(737.,203.,166.)),bound((3621.,881.,1061.),(451.,174.,118.)),
        bound((3380.,821.,996.),(46.,83.,352.)),bound((3905.,821.,996.),(46.,83.,352.))
        ],'Fittings','Steel')
    with frame((3628.,872.,902.)):
        # Plumb transom and fine bow with a continuous rubber fender.
        prof=[(-353.,54.,.0,89.),(-321.,89.,-13.,92.),(-206.,106.,-28.,93.),
              (19.,108.,-31.,97.),(173.,98.,-22.,101.),(266.,68.,3.,113.),(347.,8.,46.,149.)]
        sections0=[]
        for x,w,z,h in prof:
            shape=[(-w,h),(-.94*w,.46*(z+h)),(-.63*w,z+11.),(-.28*w,z),
                   (.28*w,z),(.63*w,z+11.),(.94*w,.46*(z+h)),(w,h)]
            sections0.append([V(x,y,v)for y,v in shape])
        skin(sections0,ORANGE,smooth=True)
        for s in S:
            line0=[(x,s*w,h-8.)for x,w,z,h in prof]
            pipe(line0,7.1,TAR,7 if f else 4)
            if f:pipe([(x,s*w,h-19.)for x,w,z,h in prof],2.2,IVORY,5)
        with frame((-28.,.0,88.)):
            rows=[]
            cabin=((-214.,56.,9.),(-178.,81.,77.),(-124.,84.,116.),(82.,84.,119.),
                   (141.,79.,111.),(194.,61.,68.),(225.,49.,12.))
            for x,w,h in cabin:
                rows.append([V(x,w*y,h*z)for y,z in ((-1.,.0),(-1.,.56),(-.83,.92),
                    (-.46,1.),(.46,1.),(.83,.92),(1.,.56),(1.,.0))])
            skin(rows,ORANGE,smooth=True)
            def at(x,t,off=1.):
                for (a,w,h),(b,v,k) in sections(cabin):
                    if x<=b:
                        ratio=sat((x-a)/(b-a))
                        return V(x,mix(w,v,ratio)+off,mix(h,k,ratio)*t)
            for s in S:
                with frame(axes=(X,Y*s,Z)):
                    for x in (-92.,-23.,46.,110.):
                        r=28. if x<80. else 25.
                        for k in (0,1):
                            if k==0:a,b,t,u,d,m=x-r-3.,x+r+3.,.087,.55,.81,DARK
                            else:a,b,t,u,d,m=x-r,x+r,.112,.53,1.27,GLASS0
                            quad(at(a,t,d),at(b,t,d),at(b,u,d),at(a,u,d),m,Y)
                    if f:
                        pipe([(-144.,72.,89.),(-117.,71.,106.),(94.,69.,106.),(151.,67.,83.)],3.7,WHITE0,6)
                        for x in (-117.,94.):bar((x,71.,106.),(x,53.,101.),4.,3.,WHITE0)
            box((.0,.0,116.),(214.,104.,8.),WHITE0,3. if f else .0)
            if f:
                for x in (-78.,69.):
                    box((x,.0,124.),(54.,61.,9.),ORANGE,2.)
                    handle((x-14.,.0,129.),(x+14.,.0,129.),Z,4.7,2.6,ZINC,6)
                cylinder((.0,.0,119.),(.0,.0,132.),8.,TRIM,8)
                cylinder((.0,.0,131.),(.0,.0,143.),7.,AMBER,8)
        if f:
            logo((-353.6,.0,51.),-X,77.,35.,'fraft',base=TRIM)
            bar((-364.,65.,-72.),(358.,65.,-72.),18.,24.,MIST)
        for x in (-248.,277.):
            box((x,-64.,-6.),(37.,53.,153.),GHOST)
            bar((x,-67.,28.),(x,-67.,248.),24.,31.,IVORY)
            bar((x,-68.,206.),(x,67.,286.),23.,27.,WHITE0)
            bar((x,-67.,263.),(x,72.,286.),15.,17.,WHITE0)
            if f:
                cylinder((x-12.,66.,269.),(x+12.,66.,269.),14.,TRIM,9)
                bar((x,66.,273.),(x,17.,124.),3.8,4.6,TRIM)
                bar((x,66.,273.),(x,93.,74.),3.8,4.3,TRIM)
                bar((x,-67.,199.),(x,69.,32.),4.1,4.1,TRIM)
                box((x,-11.,-56.),(54.,161.,28.),ZINC,3.)
                torus((x,73. if x>0 else 109.,69.),Y,14.,3.1,TRIM,12,5)
        if f:
            for x in (-295.,-137.,86.,241.):
                p=V(x,112. if x>-270. and x<181. else 100. if x<0. else 86.,53.)
                torus(p,Y,16.,4.1,TAR,12,6)
                bar(p+Z*14.,p+Z*41.-Y*6.,3.2,3.1,COIR)

def rafts(ship):
    f=ship.full
    for s,xc in ((-1,3667.),(1,5320.)):
        ship.piece(oriented('Liferafts',s),[bound((xc,s*849.,919.),(623.,179.,197.))],
                   'Fittings','Equipment')
        with frame((xc,s*849.,PROM),axes=(X,Y*s,Z)):
            if not f:
                box((.0,.0,31.),(535.,97.,57.),TRIM)
                for x in (-153.,153.):
                    cylinder((x-140.,.0,115.),(x+140.,.0,115.),56.,IVORY,7)
                    for q in (-76.,76.):
                        cylinder((x+q-6.,.0,115.),(x+q+6.,.0,115.),58.,ORANGE,7,cap=False)
                continue
            for x in (-298.,.0,298.):
                bar((x,-84.,4.),(x,-84.,142.),7.,8.,TRIM)
                bar((x,75.,4.),(x,75.,91.),7.,8.,TRIM)
                bar((x,-84.,97.),(x,79.,59.),11.,8.,TRIM)
                if f:
                    bar((x,-83.,26.),(x,73.,66.),8.,8.,MIST)
                    box((x,-82.,5.),(36.,46.,10.),GHOST)
            for x in (-153.,153.):
                with frame((x,.0,115.)):
                    profile=[(-143.,37.),(-139.,47.),(-124.,54.),(-105.,56.),(105.,56.),
                             (124.,54.),(139.,47.),(143.,37.)]
                    lathe(O,X,profile,IVORY,13 if f else 7)
                    disk((143.4,.0,.0),X,33.,MIST,11 if f else 7)
                    for q in (-76.,76.):
                        cylinder((q-5.,.0,.0),(q+5.,.0,.0),57.8,ORANGE,14 if f else 7,cap=False)
                    if f:
                        for q in (-98.,98.):
                            cylinder((q-1.9,.0,.0),(q+1.9,.0,.0),56.9,TAR,14,cap=False)
                        for t in S:
                            logo((.0,56.7*t,.0),Y*t,82.,38.,'fraft')
                            boltcap((143.,.0,21.*t),X,3.6,ZINC)
            if f:
                for x in (-307.,307.):
                    bar((x,-74.,84.),(x,-15.,139.),6.,6.,GHOST)
                    bar((x,39.,73.),(x,16.,139.),6.,6.,GHOST)
                    cylinder((x,-17.,139.),(x,17.,139.),11.,TRIM,8)
                    cylinder((x,-11.,139.),(x,11.,139.),13.,COIR,8)

def windlass(c,s,f):
    with frame(c,axes=(X,Y*s,Z)):
        box((.0,.0,11.),(206.,159.,22.),TEAL,5. if f else .0)
        if not f:
            box((.0,.0,60.),(111.,144.,91.),MIST)
            cylinder((.0,-102.,85.),(.0,113.,85.),43.,TEAL,7)
            bar((.0,.0,92.),(172.,139.,19.),9.,9.,TRIM)
            return
        for y in (-63.,2.,63.):
            prism([(-73.,y-6.,18.),(73.,y-6.,18.),(31.,y-6.,118.),(-37.,y-6.,118.)],Y*12.,MIST)
        cylinder((.0,-101.,87.),(.0,112.,87.),28.,IRON,12 if f else 7)
        for y in (-91.,-51.,-13.,14.,49.,92.):
            cylinder((.0,y-3.,87.),(.0,y+3.,87.),45.,TEAL,12 if f else 7)
        if f:
            for t in range(8):
                cylinder((.0,-48.+t*4.,87.),(.0,-45.+t*4.,87.),38.,COIR,13,cap=False)
            for i in range(13):
                with frame((.0,31.,87.),Y,i*360./13.):
                    box((.0,.0,36.),(9.4,29.,12.),TRIM)
            for t in S:
                c=V(.0,114.*t,87.)
                disk(c,Y*t,19.,TRIM,11)
                boltcap(c,Y*t,7.,ZINC)
            cylinder((-47.,-114.,9.),(-47.,-114.,105.),11.,YELLOW,8)
            box((-47.,-114.,111.),(37.,27.,31.),DARK,3.1)
            for j in S:disk((-66.,-114.+j*6.,114.),-X,4.,RED0 if j>0 else TEAL,7)
            for t in S:
                bar((-121.,124.*t,15.),(113.,124.*t,15.),9.,9.,TRIM)
                for x in (-118.,115.):bar((x,.0,.0),(x,123.*t,15.),9.,7.,GHOST)
                line((-129.,t*138.,.39),(122.,t*138.,.39),9.,YELLOW)
            # Anchor rode leading into a chain pipe under the raised bulwark.
            p=V(191.,139.,17.)
            cylinder(p-Z*17.,p+Z*11.,33.,TRIM,11)
            disk(p+Z*11.51,Z,25.,BLACK0,11)
            cp=[V(11.,31.,119.),V(48.,41.,67.),V(81.,63.,34.),V(169.,120.,35.),p]
            pipe(cp,6.,TAR,7)
            for a,b in sections(cp):
                d=(b-a).unit()
                n0=Z.cross(d).unit()
                for j in range(4):
                    torus(mix(a,b,(j+.5)/4.),n0 if j%2 else d.cross(n0),7.2,2.82,IRON,8,4)
def mooring(ship):
    f=ship.full
    ship.piece('Capstans',[bound((8180.,s*334.,891.),(249.,257.,142.))for s in S],'Fittings')
    for s in S:windlass((8180.,334.*s,PROM),s,f)
    ship.piece('Bits',[bound((x,y,PROM+43.),(116.,96.,86.))for x,y in
               ((7791.,733.),(7791.,-733.),(8611.,323.),(8611.,-323.))],'Fittings')
    for s in S:
        for x,y in ((7791.,733.),(8611.,323.)):
            with frame((x,s*y,PROM)):
                box((.0,.0,8.),(113.,91.,16.),MIST,3. if f else .0)
                for t in S:
                    c=V(t*31.,.0,.0)
                    if f:
                        cylinder(c+Z*9.,c+Z*73.,16.,IRON,10)
                        cylinder(c+Z*68.,c+Z*81.,22.,TRIM,10)
                    else:bar(c+Z*9.,c+Z*81.,38.,38.,TRIM)
                if f:
                    for z in (21.,29.,37.):
                        path=[V(cosd(i*30.)*56.,sind(i*30.)*23.,z)for i in range(12)]
                        pipe(path,4.1,COIR,5,loop=True)
                    for x,y in corners:boltcap((x*43.,y*33.,17.),Z,3.,TRIM,False)
    ship.piece('Jackstaff',[bound((8792.,.0,1028.),(43.,41.,416.)),
                            bound((9009.,.0,874.),(33.,67.,108.))],'Fittings')
    with frame((8792.,.0,PROM)):
        box((217.,.0,54.),(34.,71.,112.),IVORY)
        box((.0,.0,8.),(81.,63.,16.),TRIM,2. if f else .0)
        cylinder(O,Z*417.,9.1,WHITE0,9 if f else 6,4.3)
        cylinder(Z*417.,Z*433.,7.64,BEACON,9 if f else 6)
        for s in S:
            bar((.0,102.*s,2.),(.0,.0,95.),7.,8.,GHOST)
            if f:bar((.0,.0,371.),(109.,133.*s,96.),1.81,1.9,TRIM)
        # A swallowtail burgee in the operator's colors, reefed by wind.
        for j in range(7):
            def q(i,k):
                u=i/7.
                p=V(-164.*u,18.*sin(u*8.1),392.-13.*u)
                return p+Z*k*(48.-15.*u)
            a=q(j,.0);b=q(j+1,.0)
            for t in S:
                c=q(j,t);d=q(j+1,t)
                m=TEAL if t<0 else YELLOW
                if j==6:
                    face([a,c,d],m,Y);face([a,c,d],m,-Y)
                else:
                    quad(a,b,d,c,m,Y);quad(a,b,d,c,m,-Y)
def promenade(ship):
    promenade_rails(ship)
    seats(ship)
    launch(ship)
    rafts(ship)
    mooring(ship)
