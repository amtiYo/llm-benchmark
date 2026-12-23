"""Fair hull lofts, rubbing strakes, shore ramp, anchor pockets and garage."""
from ferry_core import *

def strake(x,z,s=1,raise_=.0):
    # Aft the waterplane is broad and flat. The forefoot draws back strongly
    # below the sheer, with the two anchors recessed into flared shoulders.
    width=half(x)
    depth=sat((CAR-z)/(CAR+252.))
    low=sat((113.-z)/362.)
    forward=sat((x-7300.)/1725.)
    aft=sat((1520.-x)/695.)
    u=x-346.*forward**2.11*depth+89.*aft**2*depth
    w=(width*(1.-.051*depth-.084*depth*forward-.59*low**3.4))
    return V(u,(w+raise_)*s,z)
def courses(a,b,low,high,col,s=1,full=True,offset=.0):
    xs=stations(a,b)
    for x0,x1 in sections(xs):
        for x,y in sections(spans(x0,x1,912. if full else 1930.)):
            u=strake(x,low,s,offset);v=strake(y,low,s,offset)
            p=strake(y,high,s,offset);q=strake(x,high,s,offset)
            fn=(q-u).cross(v-u).unit()
            if fn.y*s<0:fn=-fn
            mat=col*(1.+.037*sin(x*.0161))
            quad(u,v,p,q,mat,fn)
def rubbing(a,b,z,r,full,s,mat=TAR):
    pts=[strake(x,z,s,2.1)for x in stations(a,b)]
    if full:
        pipe(pts,r,mat,8,caps=True)
        for t in S:pipe([p+Z*(r*t*.74)for p in pts],r*.41,mat*1.14,6)
    else:
        for u,v in sections(pts):bar(u,v,r*1.8,r*2.,mat)
def hull(ship):
    f=ship.full
    ship.piece('Keel',[
        limits(825,1140,-882,882,-212,300),limits(1140,7340,-940,940,-237,300),
        limits(7340,7780,-868,868,-214,300),limits(7780,8270,-731,731,-181,300)])
    profile=[(-252.,RUST),(-139.,RUST*.86),(-51.,RUST),(12.,NAVY*.74),(66.,NAVY),
             (179.,NAVY),(217.,TEAL),(233.,YELLOW),(240.,HULL),(340.,HULL)]
    if not f:profile=[(-252.,RUST),(-52.,RUST),(12.,NAVY),(217.,TEAL),(233.,HULL),(340.,HULL)]
    for s in S:
        for (z,m),(t,_)in sections(profile):courses(STERN,BOW,z,t,m,s,f)
        rubbing(STERN+7.,8791.,176.,19.,f,s)
        rubbing(1170.,7740.,304.,9.2,f,s,TRIM)
        if f:
            for i,x in enumerate((1191.,1814.,2865.,4268.,5592.,6908.,7663.)):
                p=strake(x,193.,s,13.)
                with frame(p,axes=(X,Y*s,Z)):
                    box((.0,.0,37.),(42.,24.,153.),TAR,6.6)
                    for t in S:bar((13.*t,11.,-27.),(13.*t,11.,103.),8.,6.,TAR*.74)
                    for h in (-28.,78.):boltcap((.0,12.4,h),Y,4.1,ZINC,False)
            for x in (1364.,7352.):
                for i in range(10):
                    p=strake(x,48.+i*17.,s,1.52)
                    panel(p,X*(26. if i%2 else 41.),Z*5.,IVORY,Y*s)
            for x in (1820.,2800.,3600.,4800.,5800.,6340.,7160.):
                p=strake(x,276.,s,3.)
                cylinder(p-Y*s*4.,p+Y*s*5.,12.6,IRON,9)
                disk(p+Y*s*5.31,Y*s,8.6,BLACK0,9)
    for x,n in ((STERN,-X),(BOW,X)):
        for (z,m),(t,_)in sections(profile):
            a=strake(x,z,-1);b=strake(x,z,1)
            c=strake(x,t,1);d=strake(x,t,-1)
            quad(a,b,c,d,m,n)
    for x,y in sections(stations(STERN,BOW)):
        quad(strake(x,-252.,-1),strake(y,-252.,-1),strake(y,-252.,1),strake(x,-252.,1),RUST,-Z)
    # The closed forepeak contains the windlass machinery and terminates the
    # drive-through turning bay. Its plating flares above the working deck.
    ship.piece('Forepeak',[
        limits(7760,8170,-743,743,290,778),limits(8170,8500,-605,605,-165,778),
        limits(8500,8760,-440,440,-135,778),limits(8760,8940,-228,228,-61,778)])
    ranges=((340.,456.,HULL),(456.,472.,TEAL),(472.,698.,HULL),(698.,754.,NAVY),
            (754.,769.,TIDE),(769.,792.,HULL))
    for s in S:
        for lo,hi,c in ranges:courses(7760.,BOW,lo,hi,c,s,f)
        # Recessed hawse and two broad flukes, aligned to the bow tangent.
        p0=strake(8420.,513.,s)
        p1=strake(8780.,513.,s)
        u=(p1-p0).unit()
        n=Z.cross(u)*s
        with frame(mix(p0,p1,.41)+n*7.,axes=(u,n,Z)):
            cylinder((.0,-11.,.0),(.0,7.,.0),55.,TRIM,14 if f else 8)
            disk((.0,7.3,.0),Y,48.,BLACK0,14 if f else 8,ref=X)
            bar((.0,4.,31.),(.0,16.,-97.),17.,18.,IRON)
            bar((-69.,13.,-75.),(69.,13.,-75.),18.,19.,TAR)
            for t in S:
                fluke=[V(x*t,9.,z) for x,z in ((8.,-93.),(81.,-89.),(82.,-27.),(56.,-58.))]
                prism(fluke,Y*20.,IRON)
            if f:
                ring((.0,6.,.0),Y,57.,48.,5.,GHOST,15)
                torus((0.,17.,7.),Y,13.3,4.,ZINC,12,6)
                bar((-19.,12.,-96.),(19.,12.,-96.),21.,24.,IRON,2.)
        if f:
            for x in (7810.,8070.,8260.,8380.,8790.):
                p=strake(x,727.,s,2.3)
                n=Z.cross(strake(x+1.,727.,s)-strake(x-1.,727.,s)).unit()*s
                cylinder(p-n*3.,p+n*4.6,17.1,ZINC,10)
                disk(p+n*4.84,n,14.1,DARK,10)
        # A painted nameplate on the nearly straight section of the shoulder.
        a=strake(7870.,581.,s,2.6);b=strake(8420.,581.,s,2.6)
        u=(b-a).unit();n=Z.cross(u)*s
        logo(mix(a,b,.5),n,463.,168.,'fport')
    for lo,hi,c in ranges:panel((BOW,.0,(lo+hi)*.5),-Y*84.,Z*(hi-lo),c,X)
    wall(7760.,7780.,-876.,876.,CAR,783.,IVORY)
    panel((7759.51,.0,472.),Y*1752.,Z*255.,BLUE,-X)
    logo((7759.,.0,606.),-X,427.,153.,'froute',base=TRIM,full=f)
    if f:
        for s in S:
            louver((7759.,s*483.,637.),-X,237.,103.,True)
            fire((7759.,s*297.,459.),-X)
            for i in range(5):
                x=7755.;y=s*(376.+i*86.)
                panel((x,y,407.),Y*49.,Z*63.,STRIPE,-X)
            bar((7750.,s*819.,374.),(7750.,s*819.,771.),32.,29.,TRIM)
    for s in S:
        # Tapered side volumes meet the foredeck to give continuous support
        # right out to the bulwark, including the narrowing tip of the bow.
        def shoulder(u,v):
            p=strake(u,580.,s);q=strake(v,580.,s)
            d=(q-p).unit();n=Z.cross(d)*s
            width=139. if u==7760. else 196.
            inset=n*(.5*width)
            return axisbox(p-inset,q-inset+(d*52. if v==BOW else O),width,480.)
        ship.piece(oriented('Cheek',s),[shoulder(u,v)for u,v in
                   sections((7760.,8420.,8780.,8960.,BOW))])
        rubbing(7755.,8920.,392.,13.,f,s,TRIM)
        for x in (7982.,8341.,8831.):
            p=strake(x,417.,s,8.)
            cylinder(p-Z*29.,p+Z*59.,12.2,TRIM,7 if f else 5)
    lane(ship)
    shore(ship)

def lane(ship):
    f=ship.full
    ship.piece('VehicleDeck',[
        limits(825,1150,-885,885,299,CAR),limits(1150,7340,-949,949,299,CAR),
        limits(7340,7550,-912,912,299,CAR),limits(7550,7760,-875,875,299,CAR)])
    for a,b in sections(stations(STERN,7760.)):
        for x,y in sections(spans(a,b,344. if f else 1280.)):
            bounds=[(.0,266.,ROAD),(266.,548.,ROAD*1.04),(548.,.0,WALK)]
            for s in S:
                for lo,hi,col in bounds:
                    a0=lo*s;b0=(hi or half(x))*s;b1=(hi or half(y))*s
                    quad((x,a0,CAR),(x,b0,CAR),(y,b1,CAR),(y,a0,CAR),col,Z)
    for s in S:
        for y,thick,c in ((262.,8.,IVORY),(549.,8.,YELLOW),(585.,3.1,IVORY)):
            line((852.,s*y,CAR+.37),(7589.,s*y,CAR+.37),thick,c)
        if f:
            for x in range(1350,7570,642):
                p=V(x,556.*s,CAR+.57)
                panel(p,Y*26.,X*104.,GRILL,Z)
                for k in range(4):
                    q=p+X*(k*111.)-Y*s*69.
                    disk(q,Z,10.3,ZINC,9)
                    disk(q+Z*.31,Z,7.3,IRON,9)
                    bar(q-X*6.+Z*.51,q+X*6.+Z*.51,2.91,2.43,GHOST)
            for x in (1690.,2810.,3950.,5080.,6200.,7280.):
                a=V(x,s*548.,CAR+.44)
                b=V(x,s*290.,CAR+.44)
                line(a,b,7.,IVORY)
                line(b,b+X*44.,7.,IVORY)
    for x in (1360.,3540.,5520.,6800.):
        panel((x,.0,CAR+.44),Y*139.,X*141.,BANNER.uv('flow'),Z)
    if f:
        for x in range(1680,7420,360):
            line((x,.0,CAR+.41),(x+186.,.0,CAR+.41),6.4,IVORY)
        for s in S:
            for x in range(1180,1241,60):
                for j in range(6):
                    panel((x,s*(209.+j*72.),CAR+.54),Y*37.,X*47.,IVORY,Z)
            line((1268.,s*154.,CAR+.52),(1268.,s*781.,CAR+.52),6.,YELLOW)
            line((7601.,s*126.,CAR+.52),(7601.,s*741.,CAR+.52),12.,YELLOW)
        for i in range(9):
            panel((7661.,-641.+i*160.,CAR+.52),Y*160.,X*74.,STRIPE,Z)

def shore(ship):
    f=ship.full
    start=V(.0,.0,280.);end=V(RAMP,.0,CAR)
    ship.piece('Ramp',[
        slope(start,end,960.,31.),
        axisbox((18.,-471.,333.),(845.,-471.,392.),18.,104.),
        axisbox((18.,471.,333.),(845.,471.,392.),18.,104.)])
    rise=60./RAMP
    def top(x,y=.0,h=.0):return V(x,y,280.+x*rise+h)
    normal=V(-rise,.0,1.).unit()
    for x0,x1 in sections(spans(.0,RAMP,235. if f else 853.)):
        for i in range(4):
            y0=-480.+240.*i;y1=y0+240.
            quad(top(x0,y0),top(x0,y1),top(x1,y1),top(x1,y0),TREAD*(.91+.091*(i%2)),normal)
        quad(top(x0,-480.,-31.),top(x0,480.,-31.),top(x1,480.,-31.),top(x1,-480.,-31.),TRIM,-normal)
    for x,n in ((.0,-X),(RAMP,X)):
        panel(top(x,.0,-15.5),Y*960.,Z*31.,IRON,n)
    for s in S:
        quad(top(.0,s*480.),top(RAMP,s*480.),top(RAMP,s*480.,-31.),top(.0,s*480.,-31.),TRIM,Y*s)
        bar(top(2.,s*469.,-5.),top(849.,s*469.,-5.),24.,57.,YELLOW)
        line(top(8.,s*424.,.44),top(830.,s*424.,.44),13.,YELLOW,normal)
        railing(top(21.,s*473.),top(825.,s*473.),f,pitch=167.,main=YELLOW)
        if f:
            for i in range(6):
                x=7.+i*141.
                b=top(x,s*482.,-6.)
                e=top(x+129.,s*482.,-6.)
                quad(b-Z*23.,e-Z*23.,e+Z*23.,b+Z*23.,STRIPE,Y*s)
            for i in range(4):
                x=155.+i*192.;p=top(x,s*461.,5.)
                cylinder(p,p+Z*26.,11.,TRIM,8)
                boltcap(p+Z*26.,Z,4.,YELLOW,False)
    if f:
        for x in range(31,811,39):
            for y in (-266.,266.):
                bar(top(x,y-137.,1.),top(x,y+137.,1.),4.23,2.72,IRON)
        for x in (47.,801.):line(top(x,-439.,.37),top(x,439.,.37),14.,IVORY,normal)
    else:
        for x in (103.,440.,779.):bar(top(x,-432.,.7),top(x,432.,.7),6.,3.,TRIM)
    for x in (201.,611.):
        panel(top(x,.0,.61),Y*112.,V(123.,.0,123.*rise),BANNER.uv('flow'),normal)
    for s in S:
        ship.piece(oriented('Gate',s),[
            bound((1012.,s*816.,559.),(374.,123.,438.)),
            bound((963.,s*586.,541.),(238.,159.,402.)),
            bound((879.,s*720.,408.),(91.,178.,139.))])
        with frame((.0,.0,CAR),axes=(X,Y*s,Z)):
            box((988.,806.,197.),(329.,139.,398.),HULL,14. if f else .0)
            box((998.,807.,384.),(364.,161.,33.),WHITE0,7. if f else .0)
            box((949.,589.,183.),(183.,147.,362.),IVORY,17. if f else .0)
            box((907.,584.,48.),(173.,157.,97.),TEAL,8. if f else .0)
            box((886.,716.,68.),(89.,186.,137.),NAVY)
            logo((823.,799.,239.),-X,113.,114.,'fsail',full=f)
            logo((856.,590.,216.),-X,104.,105.,'ffire',base=WHITE0,full=f)
            logo((856.,589.,124.),-X,138.,55.,'fstripe',full=f)
            # A paired ram and cable support the ramp. Grooves and rotating
            # sheaves in the quarter towers catch light from the terminal.
            a=V(939.,511.,291.);b=V(307.,469.,-12.)
            mid=mix(a,b,.53)
            cylinder(a,mid,14.,WHITE0,10 if f else 6)
            cylinder(mid,b,8.6,CHROME,9 if f else 5)
            bar((902.,495.,307.),(82.,469.,-17.),3.8,4.1,IRON)
            cylinder((851.,448.,-11.),(851.,574.,-11.),21.,TRIM,14 if f else 6)
            cylinder((862.,467.,322.),(862.,534.,322.),42.,NAVY,15 if f else 8)
            disk((862.,466.,322.),-Y,33.,YELLOW,13 if f else 7)
            if f:
                for z in (21.,77.,294.,331.):
                    wall(847.,1054.,511.,665.,z,z+8.,TRIM,1.54)
                disk((862.,465.,322.),-Y,22.,TRIM,13)
                boltcap((862.,464.,322.),-Y,7.,ZINC)
                louver((1023.,737.,256.),-Y,141.,83.,True)
                for i in range(3):bar((832.,700.+i*21.,147.),(975.,700.+i*21.,147.),8.,9.,COIR)
                bar((866.,774.,397.),(866.,774.,458.),9.,10.,TRIM)
                cylinder((866.,774.,451.),(866.,774.,468.),14.,AMBER,10)
                box((946.,724.,147.),(121.,42.,24.),ZINC,4.)
                for x in (917.,976.):
                    cylinder((x,723.,151.),(x,723.,181.),13.,TRIM,8)
                    cylinder((x,723.,178.),(x,723.,186.),18.,TRIM,9)
