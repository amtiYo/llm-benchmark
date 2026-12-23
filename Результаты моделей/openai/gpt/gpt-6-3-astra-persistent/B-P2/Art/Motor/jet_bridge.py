"""Faceted armoured wheelhouse and navigation mast for the Lucerna 13."""
from jet_core import *

def ringpts(z,stern,beam,aft,bow,end,fw):
    side=[V(stern,beam-31.,z),V(aft,beam,z),
          V(bow,beam,z),V(end,fw,z)]
    return side+[mirror(p,-1)for p in reversed(side)]
SOLE=ringpts(105.,-347.,155.,-302.,68.,146.,107.)
LOWER=ringpts(123.,-347.,153.,-302.,69.,144.,106.)
SILL=ringpts(202.,-330.,141.,-293.,71.,123.,98.)
HEADER=ringpts(309.,-337.,154.,-299.,87.,149.,109.)
TOP=ringpts(319.,-337.,154.,-299.,87.,149.,109.)
EAVE=ringpts(319.,-356.,171.,-312.,98.,177.,118.)
LID=ringpts(330.,-353.,168.,-311.,97.,174.,118.)
def outward(a,b,d):
    q=(b-a).cross(d-a).unit()
    if q.dot(V(a.x+95.,a.y,.0))<0.:q=-q
    return q
def plate_band(lo,hi,m,inner=TRIM):
    for (a,b),(d,c)in zip(run(lo),run(hi)):
        n=outward(a,b,d)
        quad(a,b,c,d,m,n)
        if inner:quad(a,b,c,d,inner,-n)
def corner(a,b,c,d,r):
    pts=[]
    for p,q,t in ((a,b,d),(b,c,a),(c,d,b),(d,a,c)):
        pts.extend((p+(t-p).unit()*r,p+(q-p).unit()*r))
    return pts
def glazing(a,b,d,c,f,breakage=False,window_wiper=False):
    n=outward(a,b,d)
    u=(b-a).unit()
    v=(d-a).unit()
    if breakage:
        # Fracture confined to the edges of a single outer pane.
        corners=[a,b,c,d]
        for x,y in run(corners):
            k=max(3,round((x-y).length()/13.))
            for i in range(k):
                p=mix(x,y,i/k);q=mix(x,y,(i+1)/k)
                mid=mix(p,q,rnd(.17,.82))
                r=mix(mid,(a+b+c+d)*.25,rnd(.08,.51))+n*rnd(-2.,3.)
                face([p,q,r],GLASS,n);face([q,p,r],GLASS*.72,-n)
                if f:bar(q,r,.81,.61,METAL)
    else:
        quad(a,b,c,d,GLASS,n)
    if not f:return
    q=corner(a,b,c,d,9.)
    for j,(p,t)in enumerate(run(q)):
        bar(p,t,5.61,8.43,MATT,up=n)
        if j%2==1:bar(p+n*4.3,t+n*4.3,1.92,1.74,SPRING,up=n)
        else:
            p0=(a,b,c,d)[(j//2+1)%4]
            face([p0+n*2.7,p+n*2.7,t+n*2.7],GLOOM,n)
            face([p0-n*2.7,p-n*2.7,t-n*2.7],TRIM,-n)
    for p,t in ((a,b),(d,c)):
        bar(p-n*3.,t-n*3.,8.31,7.17,DARK,up=n)
    if window_wiper:
        # The blade rests just off the pillar on a parked pantograph arm.
        for j in (0,1):
            start=mix(a,b,.187+.039*j)+v*3.+n*9.7
            end=mix(a,b,.903+.029*j)+v*(12.9+2.7*j)+n*10.
            bar(start,end,1.41,1.46,IRON)
            cylinder(start-n*12.,start+n*1.1,2.77,DIE,7)
        stop=mix(a,b,.942)+v*13.5+n*10.
        blade=mix(d,c,.938)-v*14.2+n*8.
        bar(stop-v*9.,blade,2.2,3.8,TRIM)
        bar(stop+n*1.9,blade-v*11.+n*1.9,1.44,2.,SPRING)
def pane_row(i,f,damaged):
    a=SILL[i];b=SILL[(i+1)%8]
    d=HEADER[i];c=HEADER[(i+1)%8]
    n=outward(a,b,d)
    spans=(.0,1.)
    if i==3:spans=(.0,.326,1.)
    if i==1:spans=(.0,.263,.572,1.)
    if i==5:spans=(.0,.428,.737,1.)
    if i in (0,6,7):
        quad(a,b,c,d,HOUSE,n)
        if f:quad(a,b,c,d,TRIM,-n)
        return
    for j,(x,y)in enumerate(zip(spans,spans[1:])):
        p=mix(a,b,x);q=mix(a,b,y)
        t=mix(d,c,x);r=mix(d,c,y)
        broken=damaged and ((i==5 and j==2) or (i==1 and j==1) or i==2)
        glazing(p,q,t,r,f,broken,window_wiper=i==3)
        if x>0. and not f:bar(p,t,9.3,13.4,DIE,up=n)
        if f and x>0.:
            bar(p,t,9.3,13.4,DIE,up=n)
            bar(p+n*6.4,t+n*6.4,7.71,3.1,LEAD,up=n)
            for k in (.075,.29,.734,.923):
                pt=mix(p,t,k)+n*8.14
                cap(pt,n,1.24,SPRING,False)
            bar(p-n*8.,t-n*8.,5.72,5.71,TRIM,up=n)
def canopy(f,damaged,open_roof=False):
    plate_band(SOLE,LOWER,GLOOM)
    plate_band(LOWER,SILL,HOUSE)
    plate_band(HEADER,TOP,DARK)
    for i in range(8):
        pane_row(i,f,damaged)
        a=SILL[i];b=HEADER[i]
        n=outward(SILL[i],SILL[(i+1)%8],b)
        bar(a-Z*4.,b+Z*6.,11.91,13.51,HELM if f else DARK,up=n)
        if f:
            bar(a+n*6.,b+n*6.,7.,3.,CROWN,up=n)
            bar(a-n*8.,b-n*8.,9.2,9.2,DARK,up=n)
            for t in (.15,.58,.89):
                cap(mix(a,b,t)+n*8.,n,1.41,NUT,False)
    for (a,b),(u,v)in zip(run(SILL),run(LOWER)):
        n=outward(u,v,a)
        bar(a-Z*2.,b-Z*2.,12.,8.9,HELM)
        if f:
            bar(u-Z*3.,v-Z*3.,8.,12.,CABLE)
            for t in (.11,.53,.89):cap(mix(u,v,t)+n*4.4,n,1.73,NUT,False)
            bar(a-n*5.-Z*1.3,b-n*5.-Z*1.3,11.,7.,DIE)
    if f:
        # A slab of sloping ballistic armour below the windscreen.
        n=outward(LOWER[3],LOWER[4],SILL[3])
        plate0=[mix(LOWER[i],SILL[i],h)+n*4.7 for i,h in ((3,.13),(4,.13),(4,.83),(3,.83))]
        facet(plate0,n,5.2,HELM,1.4)
        for t in (.03,.235,.758,.972):
            for h in (.18,.77):
                pt=mix(mix(LOWER[3],LOWER[4],t),mix(SILL[3],SILL[4],t),h)+n*4.81
                cap(pt,n,1.83,NUT)
        plate(mix(mix(LOWER[3],LOWER[4],.5),mix(SILL[3],SILL[4],.5),.487)+n*4.87,
              n,62.,26.,'jship')
    if not f:
        n=outward(LOWER[3],LOWER[4],SILL[3])
        plate(mix(mix(LOWER[3],LOWER[4],.5),mix(SILL[3],SILL[4],.5),.487)+n*1.41,
              n,62.,26.,'jship',full=False)
    plate_band(EAVE,LID,CROWN)
    if not open_roof:
        panel_face(EAVE,-Z,GLOOM)
        panel_face(LID,Z,HELM)
    for a,b in run(EAVE):
        bar(a+Z*1.,b+Z*1.,11.,6.4,TRIM)
        if f:bar(a+Z*9.4,b+Z*9.4,4.7,3.61,LIP)
    if f:
        for i in (1,2,3,4,5):
            n=outward(SILL[i],SILL[i+1],HEADER[i])
            a=HEADER[i]+n*2.;b=HEADER[i+1]+n*2.
            # Narrow hydrophobic visor and black inner gutter.
            quad(a,b,b+n*15.+Z*5.,a+n*15.+Z*5.,TRIM,-Z)
            bar(a+n*15.+Z*5.,b+n*15.+Z*5.,3.7,5.1,IRON)
def sides(f,damaged):
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            # Weight-saving angled lower door plated over the machinery bay.
            n=outward(LOWER[1],LOWER[2],SILL[1])
            def side(x,h,pad=.0):
                return V(x,mix(153.,141.,h),mix(123.,202.,h))+n*pad
            for x,width in ((-243.,91.),(-108.,139.),(17.,83.)):
                rows=[side(x+width*i*.5,h,2.6)for i,h in ((-1,.073),(1,.073),(1,.856),(-1,.856))]
                facet(rows,n,4.66,HOUSE if x!=17 else HELM,.98 if f else 0.)
                if f:
                    for i,j in corners:cap(side(x+width*i*.43,.46+.32*j,2.73),n,1.67,NUT,False)
            plate(side(-101.,.47,2.67),n,84.,41.,'jname',full=f)
            decal(side(18.,.51,2.77),n,45.,45.,'jcrest')
            vent(side(-243.,.47,2.78),n,63.,36.,f)
            if f:
                # The upper run stands clear of the glass so faces can pass.
                edge([(-297.,151.,148.),(-302.,166.,165.),(-306.,166.,254.),
                     (-310.,157.,284.)],3.71,HELM,7)
                for x in (-282.,-195.,-124.,-41.,41.):
                    p=side(x,.911,2.5)
                    bar(p,p+n*8.,9.,8.,DIE)
                edge([side(x,.91,12.)for x in (-282.,-164.,-41.,41.)],2.42,METAL,7)
                panel(side(-164.,.46,3.1),X*17.,Z*29.,MARK.uv('jtech'),Y)
                for x in (-184.,-25.):
                    c=side(x,.47,4.)
                    handle(c-Z*13.,c+Z*13.,n,6.1,1.61,SPRING,6)
                # Repeater compass, deck work lights and handrail loops.
                for x in (-239.,-52.,45.):
                    box((x,161.,312.),(31.,14.,8.),DIE,1.)
                    panel((x,161.,307.8),X*24.,Y*10.,LAMP,-Z)
                for x in (-222.,-144.):
                    bar((x,159.,311.),(x,163.,324.),4.23,5.1,IRON)
                edge([(-282.,151.,328.),(-268.,151.,344.),(19.,151.,344.),(41.,151.,328.)],2.54,NUT,7)
                for x in (-192.,-53.):bar((x,151.,329.),(x,151.,344.),4.,5.,IRON)
                # A shallow folded lookout mirror, with both bright and black faces.
                q=V(85.,175.,254.)
                edge([(78.,151.,283.),(78.,179.,283.),(85.,179.,267.)],2.16,DIE,6)
                with frame(q,Z,-19.):
                    box(O,(8.,23.,31.),LOW,2.81)
                    panel((-4.21,.0,.0),Y*19.,Z*26.,GLASS,-X)
                    cap((4.1,.0,.0),X,1.82,NUT)
                if damaged:
                    crater(side(-73.,.48,5.28),n,9.1,True)
                    crater(side(-142.,.22,4.71),n,5.4)
                    for i in range(6):crater(side(rnd(-161.,-71.),rnd(.17,.8),4.6),n,rnd(1.7,3.9))
            pos=nav(1)
            box(pos-X*16.-Y*4.,(12.,20.,17.),TRIM,1.67 if f else .0)
            box(pos-X*5.-Y*9.,(31.,5.,17.),TRIM,1.14 if f else .0)
            cylinder(pos-Z*6.2,pos+Z*6.2,7.76,PORT if s<0 else STBD,10 if f else 6)
            if f:
                for t in S:box(pos+Z*(7.6*t),(26.,21.,3.14),GLOOM,.47)
def hatch(f,damaged):
    # The rear bulkhead carries a weather door with paired dog levers, a
    # powered vent and an illuminated secondary station above the ladder.
    with frame((-342.,.0,107.)):
        box((1.,.0,98.),(17.,109.,196.),LOW,4.37 if f else .0)
        box((-8.,.0,101.),(6.,96.,183.),HOUSE,3.21 if f else .0)
        box((-12.,.0,142.),(3.43,68.,63.),TRIM,1.54 if f else .0)
        panel((-13.92,.0,142.),Y*61.,Z*56.,GLASS,-X)
        if f:
            for t in S:
                bar((-14.,t*41.,19.),(-14.,t*41.,163.),3.,5.,CABLE)
                bar((-18.,t*51.,12.),(-18.,t*51.,182.),4.4,4.1,NUT)
                for z in (38.,104.,162.):
                    box((-14.,56.*t,z),(11.,28.,14.),GLOOM,1.21)
                    cylinder((-17.,56.*t,z-12.),(-17.,56.*t,z+12.),4.11,SPRING,7)
                handle((-11.,34.*t,69.),(-11.,34.*t,99.),-X,9.,2.34,METAL)
            box((-13.,.0,64.),(6.,63.,61.),HELM,2.)
            plate((-16.21,.0,64.),-X,52.,33.,'jlock')
            edge([(-18.,-35.,121.),(-24.,-35.,118.),(-24.,35.,118.),(-18.,35.,121.)],2.21,NUT)
            if damaged:
                for j in range(6):crater((-18.,rnd(-31.,31.),rnd(31.,91.)),-X,rnd(2.,5.))
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            box((-334.,84.,201.),(9.3,61.,172.),HELM,3.3 if f else .0)
            vent((-340.,84.,252.),-X,45.,54.,f,MESH)
            if f:
                box((-342.,84.,181.),(22.,59.,69.),GLOOM,2.8)
                panel((-353.3,84.,187.),Y*44.,Z*31.,MARK.uv('jpump'),-X)
                handle((-353.,69.,159.),(-353.,99.,159.),-X,5.4,1.5,NUT)
                for t in S:cap((-354.,109.,181.+19.*t),-X,1.79,NUT,False)
                box((-351.,103.,299.),(9.,37.,17.),DIE,2.)
                panel((-355.8,103.,299.),Y*31.,Z*12.,LAMP,-X)
                edge([(-333.,131.,153.),(-355.,138.,166.),(-355.,138.,289.),(-332.,131.,301.)],3.,HELM,7)
                for z in (199.,252.):bar((-332.,127.,z),(-355.,138.,z),3.,4.,SPRING)
    if f:
        box((-356.,.0,120.),(39.,92.,7.),GLOOM,1.87)
        panel((-361.,.0,123.68),Y*82.,X*24.,GRIP,Z)
        for i in range(3):panel((-372.,(i-1)*26.,124.),Y*21.,X*3.,GOLD,Z)
def roof(f):
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            box((-61.,71.,333.),(123.,96.,9.),LOW,2.61 if f else .0)
            box((-63.,71.,338.),(112.,86.,5.71),CROWN,2.26 if f else .0)
            if f:
                panel((-63.,71.,341.1),X*98.,Y*74.,GRIP,Z)
                for x in (-117.,-11.):
                    for y in (41.,107.):
                        cylinder((x,y-8.,341.),(x,y+8.,341.),4.36,METAL,7)
                        box((x+4.,y,341.),(15.,7.,5.21),IRON,1.1)
                handle((-61.,61.,341.),(-61.,82.,341.),Z,4.7,1.71,METAL,6)
                plate((-91.,72.,341.47),Z,32.,19.,'jlock')
                vent((-281.,94.,330.),Z,64.,91.,True)
                for x in (-194.,):
                    cylinder((x,111.,330.),(x,111.,338.),11.1,TRIM,9,9.7)
                    disk((x,111.,338.2),Z,6.4,LOW,9)
            # VHF whip on each quarter. The mast head carries its own beacon.
            a=V(-306.,122.,330.)
            cylinder(a,a+Z*21.,9.,GLOOM,9 if f else 5,6.4)
            bar(a+Z*19.,a+Z*209.-X*23.,3.,2.84,IRON)
            if f:
                for i in range(6):
                    cylinder(a+Z*(18.+i*3.),a+Z*(19.5+i*3.),5.7,TAR,8)
                bar(a+Z*162.-X*17.,a+Z*183.-X*19.,3.6,3.87,GOLD)
def mast(f):
    # Tapered, canted support for the rotating scanner. There is a clear
    # 184 cm sweep below the high crosshead and ahead of the aft channel.
    foot=V(-205.,.0,330.)
    box(foot+Z*2.,(107.,124.,8.),GLOOM,2.7 if f else .0)
    span=[(333.,-204.,98.,111.,13.),(387.,-226.,84.,81.,12.),
          (428.,-233.,62.,64.,8.)]
    skin([[V(x+u,v,z)for u,v in rounded(w,h,b,1)]for z,x,w,h,b in span],
         lambda i,j:HELM*(.83 if i==0 else .97)*(1.08 if j%2==0 else .95),smooth=False)
    box((-225.,.0,432.),(98.,76.,12.),IRON,3.8 if f else .0)
    cylinder(RADAR-Z*32.,RADAR-Z*17.,21.,CROWN,12 if f else 7,17.1)
    if f:
        cylinder(RADAR-Z*21.,RADAR-Z*18.6,18.1,TRIM,12)
        for s in S:
            p=V(-216.,s*39.,401.)
            bar(p,p-X*59.,6.1,5.51,IRON)
            bar(p-X*58.,p-X*86.+Z*28.,6.1,5.51,IRON)
            bar(p-X*86.+Z*28.,V(-308.,.0,430.),6.1,5.51,IRON)
            bar(p,V(-222.,s*26.,402.),7.1,6.1,IRON)
        for a,b in corners:cap(foot+V(47.*a,56.*b,6.),Z,2.4,NUT,False)
        n=V(.876,.0,.483)
        plate((-171.,.0,365.),n,51.,26.,'jship',bg=DARK)
        edge([(-216.,.0,331.),(-275.,.0,351.),(-319.,.0,405.),(-319.,.0,478.)],3.1,CABLE,6)
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            bar((-232.,34.,393.),(-249.,124.,415.),11.,8.,GLOOM)
            bar((-253.,34.,358.),(-249.,111.,410.),5.1,5.1,METAL)
            box((-249.,117.,416.),(31.,27.,6.),MOUNT,1.3 if f else .0)
            cylinder((-249.,117.,419.),(-249.,117.,439.),10.7,CROWN if s==-1 else GLOOM,9 if f else 5,8.8)
            if f:
                cylinder((-249.,117.,428.),(-249.,117.,432.),11.,TAR,9)
                cylinder((-249.,117.,438.),(-249.,117.,443.),9.,PALE,9,6.7)
                cap((-249.,117.,444.),Z,2.21,NUT)
                edge([(-198.,39.,341.),(-210.,58.,385.),(-241.,65.,404.),(-249.,115.,418.)],2.08,CABLE)
                for i in range(3):
                    box((-226.-i*4.,39.-i*2.7,381.+11.*i),(37.,9.,6.7),TRIM,.71)
                p=V(-232.,48.,366.)
                decal(p,V(.0,.974,.23),39.,17.,'jtech')
    # Aft brace and light staff remain behind the array at every rotation.
    bar((-244.,.0,362.),(-319.,.0,443.),21.,24.,GLOOM)
    bar((-319.,.0,436.),(-319.,.0,486.),21.,23.,GLOOM)
    bar((-319.,.0,479.),(-248.,.0,519.),17.,18.,GLOOM)
    box((-252.,.0,521.),(51.,29.,7.),GLOOM,1.71 if f else .0)
    cylinder((-248.,.0,522.),(-248.,.0,552.),8.,CROWN,9 if f else 5,6.21)
    cylinder((-248.,.0,553.),(-248.,.0,567.),7.1,BEACON,10 if f else 5)
    if f:
        for z in (551.,568.):cylinder((-248.,.0,z-2.),(-248.,.0,z+2.),8.1,DARK,9)
        for t in S:
            edge([(-313.,t*11.,426.),(-326.,t*12.,484.),(-279.,t*13.,510.),
                  (-251.,t*11.,521.)],1.61,METAL)
            bar((-318.,t*7.,461.),(-321.,t*43.,461.),6.1,7.3,IRON)
            cylinder((-321.,t*42.,457.),(-322.,t*42.,499.),4.3,CROWN,8,2.7)
            bar((-322.,t*42.,499.),(-323.,t*42.,544.),1.81,1.76,DARK)
        lamp((-331.,.0,481.),-X,8.1,LAMP)
    # Paired remote lamp and electro-optical watch assembly on the bridge cap.
    for s in S:
        with frame((96.,s*99.,330.)):
            cylinder(O,Z*7.,26.,GLOOM,14 if f else 7,24.)
            cylinder(Z*6.,Z*17.,19.2,HELM,12 if f else 7,17.)
            box((.0,.0,18.),(33.,51.,7.),DIE,1.31 if f else .0)
            for t in S:
                box((.0,t*21.,31.),(19.,7.,30.),HELM,2.36 if f else .0)
                if f:
                    cylinder((.0,t*15.,43.),(.0,t*27.,43.),7.4,DIE,10)
                    cap((.0,t*27.,43.),Y*t,3.3,ALU,False)
            with frame((.0,.0,43.)):
                cylinder(-X*14.,X*17.,17.2,CROWN,16 if f else 7,bv=3.1 if f else .0)
                cylinder(X*16.,X*23.,16.8,TRIM,16 if f else 7)
                disk(X*23.19,X,14.2,LAMP if s==-1 else GLASS,16 if f else 7)
                if f:
                    if s==-1:
                        ring(X*23.,X,17.,14.,2.,NUT,14)
                        for k in range(6):
                            disk((23.42,8.9*cosd(k*60.),8.9*sind(k*60.)),X,3.64,BULB,9)
                        disk(X*23.53,X,4.8,BEACON,10)
                    else:
                        for j in S:
                            c=V(23.,j*6.,j*1.6)
                            cylinder(c,c+X*2.,6.76,DIE,9)
                            disk(c+X*2.11,X,5.5,LENS,10)
                        box((21.,.0,15.),(23.,23.,3.),GLOOM,1.)
                    for x in (-11.,-6.,-.0):cylinder(X*x,X*(x+1.6),18.,DIE,14)
                    edge([(-13.,-4.,-4.),(-23.,-2.,-12.),(-23.,-2.,-26.),(-14.,-1.,-37.)],1.87,CABLE)
            if f:
                for a,b in corners:cap((a*15.,b*15.,7.1),Z,1.61,SPRING,False)
    if f:
        for t in S:
            with frame((96.,t*27.,345.)):
                box((.0,.0,-9.),(26.,11.,16.),TRIM,1.3)
                lathe(O,X,[(-22.,4.),(-19.,6.),(1.,5.),(19.,7.),(27.,12.)],HELM,11)
                cylinder(X*24.,X*29.,10.4,METAL,11,12.4)
                disk(X*29.17,X,10.1,MATT,11)
                stamp(X*29.24,X,4.2,TRIM,9)
def bridge(f,damaged,open_roof=False):
    canopy(f,damaged,open_roof)
    sides(f,damaged)
    hatch(f,damaged)
    roof(f)
    mast(f)
