"""Wheelhouse, sun deck and navigation silhouette for Vela Bianca."""
from ferry_core import *
from ferry_promenade import bench
from ferry_saloon import LCD,LIGHTBOARD

SILL=1253.
BROW=1435.
REAR=5480.
SIDE=540.
CHEEK=6280.
NOSE=6570.
FWD=365.
GREENLED=paint('87fbe6',.4,.16,1.31,.23)
COTE=paint('386171',.54,.18,0,.81,'fgrit')
COAM=paint('334450',.61,.12,0,.82,'fgrit')
NAVMAT=BANNER.m(glow=.95,detail=.18)
CHAR=paint('263740',.62,.08,.0,.87)
SEAL=paint('253139',.76,.11,.0,.92,'fseal')
SUNSCREEN=paint('85a9b5',.19,.47,.02,.15,'fglass')

def upper_rail(ship):
    f=ship.full
    for s in S:
        for i,(a,b)in enumerate(((2670.,4820.),(4820.,6870.))):
            start=V(a,s*772.,SUN)
            end=V(b,s*772.,SUN)
            ship.piece(oriented('SunRail'+str(i),s),[axisbox(start+Z*53.,end+Z*53.,13.,106.)],'Fittings')
            railing(start,end,f,height=106.,pitch=151.,main=WHITE0,base=TEAL)
            if f:
                for x in spans(a+109.,b-109.,383.):
                    p=V(x,772.*s,SUN)
                    bar(p+Z*62.,p-Y*s*34.,5.,6.,GHOST)
                lifering((4150. if i==0 else 6190.,s*781.,SUN+61.),Y*s,True)
    for i,(x,y)in enumerate(((2670.,-320.),(6870.,330.))):
        q=[(V(x,-772.,SUN),V(x,y-116.,SUN)),(V(x,y+116.,SUN),V(x,772.,SUN))]
        ship.piece('SunReturn'+str(i),[axisbox(a+Z*53.,b+Z*53.,15.,106.)for a,b in q],'Fittings')
        for a,b in q:railing(a,b,f,height=106.,pitch=138.,main=WHITE0,base=TEAL)
        if f:
            sign=-1. if i==0 else 1.
            c=V(x+sign*7.,-y,1229.)
            logo(c,X*sign,223.,59.,'fbridge',base=TRIM)
            for s in S:
                q=V(x,y+s*116.,SUN)
                bar(q,q+Z*114.,10.,11.,TEAL)
                cylinder(q+Z*111.,q+Z*121.,7.1,SOFT,8)
    for x,s in ((4240.,-1.),(4820.,1.)):
        ship.piece('SunSeats'+('L'if s<0 else'R'),[
            bound((x,s*497.,1209.),(91.,296.,98.)),
            bound((x+231.,s*497.,1209.),(91.,296.,98.))],'Fittings','Equipment')
        if f:
            bench((x,497.*s,SUN),-90.,f,287.)
            bench((x+231.,497.*s,SUN),90.,f,287.)
            for y in (412.*s,589.*s):
                cylinder((x+115.,y,SUN),(x+115.,y,SUN+66.),7.,GHOST,7)
                cylinder((x+115.,y,SUN+64.),(x+115.,y,SUN+72.),33.,WOOD,13)
                disk((x+115.,y,SUN+72.4),Z,32.,WOOD,12)
    ship.piece('Lockers',[bound((4944.,-689.,1231.),(424.,96.,142.)),
                          bound((4048.,689.,1231.),(424.,96.,142.))],'Fittings','Equipment')
    for s,x in ((-1,4944.),(1,4048.)):
        with frame((x,689.*s,SUN),axes=(X,Y*s,Z)):
            box((.0,.0,71.),(424.,96.,142.),IVORY,8. if f else .0)
            box((.0,.0,137.),(426.,99.,17.),TEAL)
            if f:
                for i in range(-2,3):
                    box((i*81.,-51.,69.),(78.,6.,119.),MIST,1.7)
                    louver((i*81.,-54.,41.),-Y,47.,19.,True)
                    handle((i*81.+29.,-55.,66.),(i*81.+29.,-55.,91.),-Y,5.,1.91,CHROME,5)
                    if i%2==0:logo((i*81.,-54.,95.),-Y,41.,42.,'fvest')

def stack(ship,s):
    f=ship.full
    ship.piece(oriented('Funnel',s),[
        bound((3470.,s*497.,1329.),(594.,236.,338.)),
        bound((3394.,s*497.,1635.),(516.,208.,274.)),
        bound((3348.,s*497.,1817.),(402.,183.,93.))])
    with frame((3470.,s*497.,SUN),axes=(X,Y*s,Z)):
        # Curved elliptical-corner casing, swept aft over the public deck.
        profile=[(.0,.0,603.,242.,IVORY),(31.,.0,603.,242.,TEAL),
                 (167.,-17.,574.,242.,TEAL),(219.,-29.,557.,237.,NAVY),
                 (462.,-81.,511.,221.,TIDE),(484.,-86.,507.,219.,TEAL),
                 (522.,-95.,496.,216.,YELLOW),(546.,-101.,490.,213.,NAVY),
                 (577.,-109.,481.,211.,BLACK0),(611.,-117.,470.,207.,BLACK0)]
        if not f:profile=[profile[i]for i in (0,1,3,5,7,9)]
        rows=[[V(x+dx,dy,z)for dx,dy in rounded(w,d,62.,4 if f else 1)]for z,x,w,d,c in profile]
        skin(rows,lambda i,j:profile[i][-1],smooth=False)
        # Parallel bands wrap both the hull-facing and deck-facing cheeks.
        for t in S:
            normal=V(.0,t,.033).unit()
            c=V(-56.,t*116.,340.)
            u=X;v=V(-.18,-.035*t,1.)
            quad(c-u*119.-v*106.,c+u*119.-v*106.,c+u*119.+v*106.,c-u*119.+v*106.,
                 BANNER.uv('fsail'),normal)
        for t in S:
            c=V(-111.+t*127.,.0,605.)
            cylinder(c,c+Z*62.,77.,TAR,16 if f else 7,71.)
            cylinder(c+Z*62.,c+Z*76.,74.,TRIM,16 if f else 7)
            disk(c+Z*76.5,Z,65.,BLACK0,17 if f else 7)
            if f:
                ring(c+Z*75.,Z,75.,68.,4.,IRON,17)
                for k in (-27.,.0,27.):
                    bar(c+V(-59.,k,77.),c+V(59.,k,77.),5.,5.,TRIM)
        if not f:return
        for t in S:
            louver((-28.,t*122.,112.),Y*t,318.,81.,True)
            bar((-254.,t*121.,24.),(221.,t*121.,24.),11.,17.,IVORY)
            for x in (-215.,181.):
                bar((x,t*102.,46.),(x-94.,t*99.,575.),8.6,8.4,TEAL*.71)
            for i in range(5):boltcap((-197.+88.*i,t*124.,24.),Y*t,3.,ZINC,False)
        # Vent risers and emergency pull on the service walk.
        for i in range(3):
            y=(i-1)*47.
            path=[(314.,y,5.),(314.,y,91.),(285.,y,165.),(253.,y,206.),
                  (177.,y,370.),(141.,y,395.)]
            pipe(path,7. if i else 5.,MIST if i else RED0,7)
            for h in (47.,73.):cylinder((314.,y,h),(314.,y,h+4.7),10.,STEEL0,7)
        for x in (-277.,243.):
            box((x,.0,13.),(93.,238.,26.),WHITE0,3.)
        fire((-319.,.0,134.),-X)
        bar((-314.,.0,67.),(-288.,.0,234.),39.,29.,TEAL)
        logo((-313.,.0,224.),-X,87.,42.,'fraft',base=TRIM)
        # Upper cooling grilles fitted flush behind the dark crown lip.
        for t in S:
            with frame((-111.,t*111.,563.),axes=(X,Y*t,Z)):
                panel((.0,.0,.0),X*307.,Z*17.,VENT,Y)
                for i in range(7):
                    box((-141.+47.*i,.0,.0),(6.,6.,22.),TRIM)

def bridge_glass(ship,tag,a,b,offA,offB,n,segments):
    f=ship.full
    u=V(a)+Z*SILL;v=V(b)+Z*SILL
    ca=V(a)+V(offA)+Z*BROW;cb=V(b)+V(offB)+Z*BROW
    n=V(n).unit()
    shift=(V(offA)+V(offB))*.25
    ship.piece('Glass'+tag,[axisbox(u+shift+Z*(BROW-SILL)*.5,v+shift+Z*(BROW-SILL)*.5,
        46.,BROW-SILL)],'Pane','Glass')
    count=segments if f else 1
    for j in range(count):
        t=j/count;w=(j+1)/count
        p=mix(u,v,t);q=mix(u,v,w)
        r=mix(ca,cb,w);z=mix(ca,cb,t)
        dir=(q-p).cross(z-p).unit()
        if dir.dot(n)<0.:dir=-dir
        quad(p,q,r,z,SUNSCREEN*(.91+.091*cos(j*.85)),dir)
        if f:
            bar(p,z,13.,14.,DARK)
            bar(p+n*8.,z+n*8.,4.7,4.7,TEAL)
            bar(p-n*7.,z-n*7.,5.6,6.,MIST)
            for a0,b0 in ((p,q),(z,r)):bar(a0,b0,13.4,11.,DARK)
            # Short parked wiper arms under the sloping windscreen.
            if n.x>.82:
                k=mix(p,q,.77)+n*7.+Z*11.
                o=mix(p,q,.18)+n*13.+Z*51.
                bar(k,o,2.4,2.4,TRIM)
                bar(o-Z*33.-n*6.,o+Z*42.+n*9.,2.8,3.8,BLACK0)
                cylinder(k-n*13.,k+n*3.,4.3,TRIM,7)
    if f:bar(v,cb,13.,14.,DARK)

def house(ship):
    f=ship.full
    ship.piece('WheelhouseRear',[
        limits(REAR-16.,REAR+16.,-SIDE,-109.,SUN,1454.),
        limits(REAR-16.,REAR+16.,109.,SIDE,SUN,1454.),
        limits(REAR-16.,REAR+16.,-109.,109.,1402.,1454.)],'Wall')
    for s in S:
        with frame((REAR,.0,SUN),axes=(X,Y*s,Z)):
            box((.0,324.5,147.),(32.,431.,294.),IVORY)
            box((.0,324.5,33.),(34.,431.,47.),TEAL)
            box((.0,113.,122.),(45.,14.,244.),NAVY)
            box((-17.,318.,179.),(8.,337.,152.),DARK,3.1 if f else .0)
            for y in (241.,401.):
                panel((-21.4,y,179.),Y*151.,Z*134.,GLASS0,-X)
            if f:
                box((16.,251.,133.),(8.,234.,101.),WOOD)
                logo((20.6,251.,138.),X,213.,71.,'ffwd')
                for t in S:bar((-23.,318.+t*163.,74.),(-23.,318.+t*163.,266.),6.11,7.,GHOST)
                for y in (131.,508.):bar((18.,y,.0),(18.,y,291.),7.11,7.73,TRIM)
                if s<0:fire((-19.,433.,101.),-X)
    box((REAR,.0,1428.),(33.,219.,52.),NAVY)
    logo((REAR-17.,.0,1427.),-X,201.,43.,'fbridge',LIGHTBOARD,TRIM,f)
    if f:
        logo((REAR+17.,.0,1427.),X,191.,39.,'fexit',LCD,TRIM)
        box((REAR,.0,SUN+1.6),(47.,211.,3.2),TREAD)
    # A single broad forward face blends into two swept bridge wings. The
    # tilted glass projects beyond the sill and breaks in independent pairs.
    p=(NOSE,-FWD,.0);q=(NOSE,FWD,.0)
    z=.5*(SILL+SUN)
    ship.piece('WheelhouseFront',[
        axisbox(V(p)+Z*z,V(q)+Z*z,39.,SILL-SUN),
        bound((NOSE+37.,.0,1444.),(41.,778.,24.))])
    box((NOSE,.0,z),(39.,2.*FWD,SILL-SUN),HULL)
    box((NOSE+37.,.0,1444.),(41.,2.*FWD+48.,24.),NAVY)
    box((NOSE,.0,1248.),(49.,2.*FWD+21.,17.),TEAL)
    box((NOSE,.0,1177.),(42.,2.*FWD+21.,21.),NAVY)
    logo((NOSE+21.,.0,1214.),X,283.,48.,'fname',full=f)
    for i in range(4):
        t=i/4.;u=(i+1)/4.
        bridge_glass(ship,'Front'+str(i),mix(V(p),V(q),t),mix(V(p),V(q),u),
            V(37.,mix(-19.,19.,t),.0),V(37.,mix(-19.,19.,u),.0),X,2)
    for s in S:
        p=V(REAR,s*SIDE,.0);m=V(CHEEK,s*SIDE,.0);q=V(NOSE,s*FWD,.0)
        a=V(.0,s*21.,.0);b=V(19.,s*21.,.0);c=V(37.,s*19.,.0)
        ship.piece(oriented('Wheelhouse',s),[
            axisbox(p+Z*z,m+Z*z,38.,SILL-SUN),axisbox(m+Z*z,q+Z*z,39.,SILL-SUN),
            axisbox(p+a+Z*1444.,m+b+Z*1444.,39.,24.),
            axisbox(m+b+Z*1444.,q+c+Z*1444.,39.,24.)])
        for x,y,d,e in ((p,m,a,b),(m,q,b,c)):
            bar(x+Z*z,y+Z*z,38.,SILL-SUN,IVORY)
            bar(x+Z*1248.,y+Z*1248.,48.,16.,TEAL)
            bar(x+Z*1177.,y+Z*1177.,42.,21.,NAVY)
            bar(x+d+Z*1444.,y+e+Z*1444.,39.,24.,NAVY)
            if f:
                bar(x+Z*1214.,y+Z*1214.,42.,5.,TIDE)
                for t in (.16,.5,.84):
                    u=mix(x,y,t);n=Z.cross(y-x).unit()*s
                    boltcap(u+Z*1249.+n*24.,n,2.31,ZINC,False)
        for x,d in ((p,a),(m,b),(q,c)):
            bar(x+Z*SILL,x+d+Z*BROW,21.,22.,NAVY)
        bridge_glass(ship,oriented('Aft',s),p,mix(p,m,.5),a,mix(a,b,.5),Y*s,2)
        bridge_glass(ship,oriented('Fore',s),mix(p,m,.5),m,mix(a,b,.5),b,Y*s,2)
        bridge_glass(ship,oriented('Cheek',s),m,q,b,c,Z.cross(q-m)*s,2)
    # A pressed lip shades the forward windows, with an unbroken navigation
    # stripe and two red/green side light cages at the outer corners.
    ship.piece('BridgeRoof',[
        limits(5370.,6406.,-664.,664.,1454.,ROOF),
        limits(6406.,6706.,-495.,495.,1454.,ROOF)])
    cells=[(5370.,-596.),(5428.,-662.),(6310.,-662.),(6690.,-427.),
           (6712.,-386.),(6712.,386.),(6690.,427.),(6310.,662.),(5428.,662.),(5370.,596.)]
    rim=[V(x,y,1454.)for x,y in cells]
    prism(rim,Z*36.,IVORY)
    for a,b in run(rim):
        bar(a+Z*26.,b+Z*26.,12.,18.,TEAL)
        if f:bar(a+Z*8.,b+Z*8.,8.,8.,NAVY)
    if f:
        tiled((5971.,.0,1453.6),X*968.,Y*1022.,-Z,IVORY,(246.,211.))
        for x in (5600.,5840.,6080.,6320.):
            bar((x,-519.,1446.),(x,519.,1446.),17.,12.,DARK)
            for s in S:lamp((x,s*266.,1439.),81.,SOFT,False)
        ship.lamp((5790.,.0,1407.),564.)
        ship.lamp((6238.,.0,1406.),492.)
        for x in (5481.,6494.):
            bar((x,-518.,1493.),(x,518.,1493.),7.,6.,GHOST)
        for s in S:
            with frame((6310.,624.*s,ROOF),axes=(X,Y*s,Z)):
                box((.0,.0,16.),(86.,71.,31.),NAVY,2.)
                box((.0,-29.,43.),(99.,9.,62.),WHITE0)
                cylinder((.0,8.,32.),(.0,8.,61.),13.,TEALTAIL if s>0 else REDTAIL,11)
                cylinder((.0,8.,61.),(.0,8.,66.),15.,TRIM,12)
                for t in S:bar((t*14.,13.,34.),(t*14.,13.,64.),2.11,2.6,ZINC)
                handle((-62.,-14.,.0),(-132.,-14.,.0),Z,21.,4.2,TRIM,7)

def swivel(c,angle):
    with frame(c,Z,angle):
        cylinder(O,Z*7.,25.,IRON,11)
        cylinder(Z*5.,Z*46.,11.,TRIM,10,7.)
        box(Z*48.,(61.,61.,17.),SEAL,6.)
        box(Z*57.,(61.,59.,12.),CANVAS,4.2)
        with frame((-31.,.0,91.),Y,-8.):
            box(O,(16.,62.,74.),SEAL,6.1)
            box((7.,.0,1.),(9.1,56.,64.),CANVAS,3.)
            box((.0,.0,47.),(22.,44.,21.),SEAL,4.)
        for s in S:
            box((.0,33.*s,81.),(48.,9.,11.),SEAL,3.)
            bar((-17.,33.*s,49.),(-17.,33.*s,78.),5.,6.,CHROME)
def controls():
    with frame((6327.,.0,SUN)):
        # A matte floating instrument coaming. Chart repeater, anti-clutter
        # radar, analog backup gauges and a small collision-warning strip.
        box((9.,.0,49.),(91.,621.,98.),COAM,4.)
        box((.0,.0,24.),(105.,637.,35.),CHAR,2.)
        box((-14.,.0,95.),(136.,655.,19.),DARK,4.)
        for y in (-235.,-154.,-72.,.0,80.,166.,247.):
            box((-38.,y,61.),(7.,67.,41.),TRIM,1.21)
            for t in S:boltcap((-41.7,y+t*27.,61.),-X,1.41,ZINC,False)
        for j,y in enumerate((-252.,-144.,-36.,72.,181.,264.)):
            w=78. if j>3 else 92.
            with frame((12.,y,117.),Y,23.):
                box(O,(16.,w,61.),DARK,3.4)
                logo((-8.46,.0,3.),-X,w-10.,46.,('fradar','fhelm','fmap','fradar','fhelm','fkeys')[j],NAVMAT)
                for i in range(5):
                    p=V(-9.,(i-2)*9.,-24.)
                    disk(p,-X,1.54,GREENLED if i==3 else MIST,7)
            box((-48.,y,106.),(32.,w-11.,3.8),IRON,.73)
            panel((-48.,y,108.31),Y*(w-14.),X*27.,NAVMAT.uv('fkeys'),Z)
        for y in (-205.,-111.,129.,221.):
            cylinder((-63.,y,107.),(-63.,y,128.),2.4,CHROME,7)
            cylinder((-63.,y-6.,128.),(-63.,y+6.,128.),5.,SEAL,8)
        box((-57.,.0,68.),(45.,39.,37.),CHAR,3.8)
        with frame((-89.,.0,85.),Y,17.):
            cylinder((-23.,.0,.0),(59.,.0,.0),9.,IRON,9)
            cylinder((7.,.0,.0),(24.,.0,.0),12.8,TRIM,11,14.4)
            cylinder((6.3,.0,.0),(9.,.0,.0),12.87,CHROME,11)
            torus((-24.,.0,.0),X,24.,3.23,SEAL,21,6)
            cylinder((-31.,.0,.0),(-16.,.0,.0),7.2,CHROME,9)
            disk((-31.29,.0,.0),-X,5.87,COAM,10)
            logo((-31.41,.0,.0),-X,7.23,7.23,'fsail')
            for i in range(4):
                with frame((-22.,.0,.0),X,i*90.+38.):
                    bar(O,Z*23.4,3.21,4.8,TRIM)
            cylinder((-34.,.0,24.),(-23.,.0,24.),3.71,TRIM,9)
        for s in S:
            bar((-68.,s*311.,107.),(56.,s*311.,107.),4.,4.,STEEL0)
            handle((-51.,s*328.,58.),(-51.,s*328.,93.),Y*s,6.,2.1,CHROME,6)
def interior(ship):
    f=ship.full
    ship.piece('Helm',[bound((6306.,.0,1232.),(161.,649.,146.)),
        bound((6112.,-106.,1228.),(83.,76.,136.)),bound((6109.,181.,1228.),(87.,77.,136.))],
        'Fittings','Equipment')
    if f:
        controls()
        swivel((6112.,-106.,SUN),11.)
        swivel((6109.,181.,SUN),-31.)
    ship.piece('Charts',[bound((5741.,392.,1216.),(317.,161.,112.)),
                         bound((5738.,-429.,1263.),(391.,134.,206.))],'Fittings','Equipment')
    if f:
        with frame((5741.,392.,SUN)):
            box((.0,.0,52.),(292.,139.,104.),TEAL,3.)
            box((.0,.0,107.),(317.,161.,11.),WOOD,3.)
            for x in (-91.,.0,91.):
                for i in range(3):
                    box((x,-73.,21.+i*31.),(86.,7.,27.),GHOST,1.4)
                    handle((x-17.,-77.,21.+i*31.),(x+17.,-77.,21.+i*31.),-Y,4.7,1.41,CHROME,5)
            with frame((.0,.0,113.),Z,-6.):
                box(O,(179.,117.,1.21),SALT0)
                panel((.0,.0,.81),-X*161.,Y*103.,BANNER.uv('fmap'),Z)
                cylinder((31.,-61.,.0),(131.,-61.,.0),4.3,IVORY,7)
            bar((-131.,31.,108.),(-131.,31.,167.),4.6,4.1,TRIM)
            bar((-131.,31.,165.),(-91.,-6.,172.),4.31,4.2,TRIM)
            cylinder((-91.,-6.,163.),(-91.,-6.,176.),14.,TEAL,10,7.1)
            disk((-91.,-6.,162.7),-Z,11.1,SOFT,11)
        with frame((5738.,-429.,SUN)):
            box((.0,.0,103.),(391.,134.,206.),COAM,3.7)
            for i in range(4):
                x=(i-1.5)*93.
                box((x,69.,103.),(86.,6.,188.),TRIM,1.4)
                louver((x,72.,41.),Y,61.,36.,True)
                logo((x,72.,149.),Y,74.,59.,'fhelm'if i%2 else'fkeys',LCD,CHAR)
                for z in (89.,102.):
                    for j in range(5):disk((x+(j-2.)*13.,73.,z),Y,3.3,GREENLED if j==2 else DARK,7)
                handle((x+32.,72.,77.),(x+32.,72.,109.),Y,5.1,1.7,CHROME,5)

SALT0=paint('dddbc7',.81,.02,.0,.88,'fgrit')
def mast(ship):
    f=ship.full
    ship.piece('Radar',[bound((5907.,.0,1670.),(199.,186.,361.)),
                         bound((5855.,.0,1941.),(74.,73.,202.)),
                         bound((6194.,-377.,1580.),(127.,134.,183.)),
                         bound((6194.,377.,1580.),(127.,134.,183.))],'Fittings')
    with frame((5907.,.0,ROOF)):
        box((.0,.0,29.),(232.,212.,57.),IVORY,8. if f else .0)
        rows=[]
        for x,z,w in ((.0,29.,167.),(-16.,141.,143.),(-45.,318.,81.),(-51.,367.,69.)):
            rows.append([V(x+a*w*.5,b*w*.5,z)for a,b in corners])
        skin(rows,IVORY,False)
        cylinder((-51.,.0,341.),(-51.,.0,512.),23.,IVORY,10 if f else 6,13.)
        cylinder((-51.,.0,493.),(-51.,.0,651.),11.,WHITE0,9 if f else 5,6.)
        cylinder((-51.,.0,651.),(-51.,.0,671.),9.,REDTAIL,9 if f else 5)
        for y,z in ((371.,206.),(254.,387.),(139.,521.)):
            x=-21. if z<280 else -51.
            box((x,.0,z),(47.,2.*y,22.),WHITE0)
            for s in S:
                bar((x,.0,z-119.),(x,s*y*.86,z),11.,15.,MIST)
                if f:
                    cylinder((x,s*y,z),(x,s*y,z+71.),4.,TRIM,6,2.7)
                    cylinder((x,s*y,z+69.),(x,s*y,z+81.),7.7,BEACON if z<400. else REDTAIL,7)
                    for k in (.24,.56,.81):
                        box((x,y*k*s,z),(48.,7.,24.),TEAL)
                        bar((x,y*k*s,z),(x,y*k*s,z+63.),5.,5.,WHITE0)
                    bar((x,10.*s,z+63.),(x,y*.82*s,z+63.),4.,4.,WHITE0)
                else:bar((x,s*y,z),(x,s*y,z+81.),9.,9.,TRIM)
        for x,z,reach in ((128.,299.,186.),(-153.,427.,134.)):
            bar((-51.,.0,z-33.),(x,.0,z-33.),83.,22.,WHITE0)
            bar((-48.,.0,z-144.),(x,.0,z-33.),13.,19.,TRIM)
            cylinder((x,.0,z-33.),(x,.0,z+7.),31.,GHOST,10 if f else 6,26.)
            with frame((x,.0,z+17.),Z,14. if x>0. else -41.):
                box(O,(32.,reach*2.,24.),IVORY,3.4 if f else .0)
                box((16.,.0,.0),(6.2,reach*1.94,14.),NAVY)
        for s in S:
            with frame((287.,s*377.,.0)):
                cylinder(O,Z*83.,29.,IVORY,11 if f else 6,24.)
                cylinder(Z*67.,Z*86.,67.,MIST,15 if f else 7)
                if f:
                    sphere(Z*119.,(67.,67.,72.),IVORY,16,10)
                    cylinder(Z*111.,Z*119.,67.7,TEAL,16,cap=False)
                    for i in range(5):
                        u=V(cosd(72.*i),sind(72.*i),.0)
                        bar(u*39.+Z*3.,u*22.+Z*43.,8.,8.,IVORY)
                else:cylinder(Z*86.,Z*181.,65.,IVORY,8,39.)
            if f:
                bar((-41.,65.*s,312.),(-172.,479.*s,12.),2.13,2.1,TRIM)
                bar((-51.,11.*s,601.),(-63.,247.*s,387.),1.81,1.7,TRIM)
                bar((-51.,11.*s,507.),(-21.,353.*s,206.),1.9,1.7,TRIM)
                post=V(576.,s*291.,13.)
                cylinder(post,post+Z*41.,17.,TRIM,8)
                cylinder(post+Z*36.,post+Z*62.,21.,MIST,9)
                bar(post+Z*37.,post+Z*81.,13.,14.,TRIM)
                a=post+Z*77.
                cylinder(a-X*34.,a+X*31.,19.,WHITE0,11,26.)
                disk(a+X*31.4,X,23.,GLASS0,12)
                disk(a+X*31.7,X,14.,BEACON*.69,10)
                cylinder((-247.,s*254.,.0),(-247.,s*254.,142.),7.,TRIM,7)
                cylinder((-247.,s*254.,141.),(-247.,s*254.,376.),3.4,WHITE0,6,1.51)
                bar((-247.,s*221.,21.),(-247.,s*254.,89.),5.6,6.,WHITE0)
        if f:
            for t in S:bar((92.,t*23.,15.),(22.,t*23.,312.),5.,6.1,TRIM)
            for z in range(68,291,26):
                x=92.-(z-15.)*.233
                bar((x,-23.,z),(x,23.,z),3.,3.,MIST)
            for s in S:
                p=V(78.,s*211.,206.)
                bar((p.x-97.,p.y,p.z),p,12.,14.,MIST)
                cylinder(p,p+X*66.,8.,MIST,9,24.)
                disk(p+X*67.,X,21.,DARK,9)

def bridge(ship):
    upper_rail(ship)
    for s in S:stack(ship,s)
    house(ship)
    interior(ship)
    mast(ship)
