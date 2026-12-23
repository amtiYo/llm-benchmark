"""Drive-on deck shell, ventilation openings, utility rooms and stairs."""
from ferry_core import *

# Ventilated sides with a solid name panel between the central two openings.
PANELS=[(1140.,2680.,1570.,2332.),(2680.,4160.,2770.,3300.),
        (4160.,5500.,4970.,5430.),(5500.,7190.,5600.,6690.)]
def rise_wall(a,b,y0,y1,z0,z1,col,full,trim=False):
    pos=V((a+b)*.5,(y0+y1)*.5,(z0+z1)*.5)
    box(pos,(b-a,y1-y0,z1-z0),col,omit=(-2,2))
    if full:
        tiled((pos.x,y1,pos.z),X*(b-a),Z*(z1-z0),Y,col,(773.,375.))
        tiled((pos.x,y0,pos.z),-X*(b-a),Z*(z1-z0),-Y,IVORY,(417.,327.))
        if trim:
            panel((pos.x,y0-.42,pos.z),-X*(b-a),Z*(z1-z0),GHOST,-Y)
    else:
        panel((pos.x,y1,pos.z),X*(b-a),Z*(z1-z0),col,Y)
        panel((pos.x,y0,pos.z),X*(b-a),Z*(z1-z0),IVORY,-Y)
def portal(a,b,full):
    # Broad air openings have deep steel coamings and a returned edge.
    y0=893.;y1=961.
    for h in (457.,683.):
        wall(a-13.,b+13.,y0-4.,y1+5.,h-6.,h+6.,MIST,2.1 if full else .0)
    for x in (a,b):wall(x-7.,x+7.,y0-4.,y1+5.,451.,689.,MIST,2.1 if full else .0)
    for x in (a,b):
        for z in (457.,683.):
            i=1. if x==a else -1.;j=1. if z==457. else -1.
            prism([(x,y0,z),(x+i*41.,y0,z),(x,y0,z+j*32.)],Y*(y1-y0),IVORY)
    if full:
        bar((a,931.,497.),(b,931.,497.),5.,5.,YELLOW)
        for x in spans(a,b,391.)[1:-1]:
            bar((x,927.,463.),(x,927.,682.),13.8,14.,WHITE0)
            wall(x-11.3,x+11.3,926.,960.,452.,486.,TRIM)
            wall(x-11.3,x+11.3,926.,960.,664.,694.,TRIM)
        for x in range(int(a)+33,int(b),139):
            for z in (457.,683.):boltcap((x,966.,z),Y,1.66,STEEL0,False)
        for z in (404.,421.):
            cylinder((a-77.,899.,z),(b+76.,899.,z),4.,TEAL,6)
def sides(ship):
    f=ship.full
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            for idx,(a,b,c,d) in enumerate(PANELS):
                def piecebox(a,b,z0,z1):
                    return bound(((a+b)*.5,s*925.,.5*(z0+z1)),(b-a,68.,z1-z0))
                ship.piece(oriented('Garage'+str(idx),s),[
                    piecebox(a,b,CAR,463.),piecebox(a,b,677.,783.),
                    piecebox(a,c+6.,463.,677.),piecebox(d-6.,b,463.,677.)])
                rise_wall(a,b,891.,959.,CAR,457.,HULL,f)
                rise_wall(a,c,891.,959.,457.,683.,HULL,f)
                rise_wall(d,b,891.,959.,457.,683.,HULL,f)
                rise_wall(a,b,891.,959.,683.,785.,HULL,f)
                portal(c,d,f)
                # The colored boot stripe steps up slightly aft of the name.
                for h,v,col in ((347.,371.,NAVY),(397.,416.,TEAL),
                               (698.,754.,NAVY),(754.,769.,TIDE)):
                    panel(((a+b)*.5,959.47,.5*(h+v)),X*(b-a),Z*(v-h),col,Y)
                panel(((a+b)*.5,890.53,389.),-X*(b-a),Z*89.,TEAL,-Y)
                panel(((a+b)*.5,890.38,717.),-X*(b-a),Z*45.,MIST,-Y)
                if idx==1:
                    logo((4091.,959.8,555.),Y,1374.,241.,'fname',base=DARK,full=f)
                if idx==3:
                    logo((6963.,959.6,566.),Y,319.,158.,'fco',full=f)
                if idx==0:
                    logo((1364.,959.6,565.),Y,169.,166.,'fsail',base=TRIM,full=f)
                if not f:continue
                for x in (a+47.,b-54.):
                    wall(x-17.,x+17.,864.,892.,CAR,782.,MIST,2.)
                    bar((x,866.,735.),(x,784.,783.),23.,27.,TRIM,2.)
                    panel((x,863.,424.),-X*30.,Z*159.,STRIPE,-Y)
                    box((x,874.,357.),(52.,54.,34.),TEAL,4.)
                for y,z,r,m in ((862.,736.,7.,RED0),(843.,751.,6.4,ZINC),(826.,762.,4.7,TRIM)):
                    cylinder((a,y,z),(b,y,z),r,m,7,cap=False)
                for x in spans(a+146.,b-117.,377.):
                    bar((x,894.,713.),(x,813.,713.),6.4,6.1,GHOST)
                    bar((x,819.,712.),(x,819.,783.),6.2,6.1,GHOST)
                if idx in (0,3):
                    x=1400. if idx==0 else 6920.
                    fire((x,890.,476.),-Y)
                if idx==1:
                    for x in (3534.,3910.):
                        louver((x,891.,621.),-Y,244.,101.,True)
                    logo((3716.,889.,474.),-Y,214.,66.,'fcar',base=TRIM)
                if idx==2:
                    logo((4667.,889.,609.),-Y,186.,73.,'ffwd',base=DARK)
                    fire((4313.,890.,494.),-Y)
            # Fore narrowing follows the outer plating. The inner rail is
            # clear of the port stair approach and the garage turn-around.
            p=V(7190.,925.,561.5);q=V(7775.,850.,561.5)
            ship.piece(oriented('GarageFore',s),[axisbox(mirrored(p,s),mirrored(q,s),72.,443.)])
            for u,v in sections(stations(7190.,7775.)):
                for h,k,m in ((CAR,457.,HULL),(457.,687.,HULL),(687.,698.,IVORY),
                              (698.,754.,NAVY),(754.,769.,TIDE),(769.,785.,HULL)):
                    a=V(u,959. if u==7190. else half(u),h)
                    b=V(v,half(v),h)
                    n=Z.cross(b-a).unit()
                    quad(a,b,b+Z*(k-h),a+Z*(k-h),m,n)
                    a-=Y*65.;b-=Y*65.
                    quad(a,b,b+Z*(k-h),a+Z*(k-h),IVORY if h>450 else TEAL,-n)
            n=Z.cross(q-p).unit()
            c=mix(p,q,.5)+n*49.
            louver(c,n,345.,121.,f)
            if f:
                for x in (7301.,7510.,7671.):
                    y=half(x)+14.
                    bar((x,y,407.),(x,y,745.),7.2,7.3,TRIM)

def stair(ship,tag,args,key):
    x0,x1,y,z0,z1=args
    a=V(x0,y,z0);b=V(x1,y,z1)
    f=ship.full
    reach=abs(x1-x0);rise=z1-z0
    side=1. if x1>x0 else -1.
    runsteps=28 if rise>400. else 20
    step=reach/runsteps;h=rise/runsteps
    blocks=[stair_bounds(args)[0]]
    for s in S:
        off=V(.0,105.*s,48.)
        blocks.append(axisbox(a+off,b+off,12.,111.))
    depth=reach*.39;height=rise*.55
    blocks.append(bound((x1-side*depth*.5,y,z0+height*.5),(depth,201.,height)))
    ship.piece('Steps'+tag,blocks)
    with frame(a,axes=(X*side,Y*side,Z)):
        run=V(reach,.0,rise)
        bar((.0,.0,-11.),run-Z*11.,213.,22.,TRIM)
        if f:
            for i in range(runsteps):
                x=(i+.5)*step;z=(i+1)*h
                m=YELLOW if i==0 or i==runsteps-1 else ZINC
                box((x,.0,z-3.4),(step+1.,212.,6.8),m)
                panel((x,.0,z+.19),Y*207.,X*(step-.31),TREAD,Z)
                box((x-.5*step,.0,z-.5*h),(3.1,208.,h),GHOST)
                bar((x-.39*step,-103.,z+.41),(x-.39*step,103.,z+.41),3.12,.87,
                     YELLOW if i%7==0 else IVORY)
        for s in S:
            root=Y*s*105.
            bar(root-Z*7.,root+run-Z*7.,11.25,28.,WHITE0)
            cylinder(root+Z*99.,root+run+Z*99.,4.15,YELLOW if rise>410. else TEAL,8 if f else 5)
            for i in range((5 if f else 2)+1):
                q=root+run*i/(5 if f else 2)
                bar(q,q+Z*100.,6.17,6.23,WHITE0)
            if f:
                cylinder(root+Z*56.,root+run+Z*56.,2.81,ZINC,6)
                for i in range(7):
                    q=root+run*(i+.33)/7.
                    boltcap(q+Y*s*6.-Z*8.,Y*s,2.03,TRIM,False)
        # Enclosed equipment cabinet under the last third of each flight.
        box((reach-.5*depth,.0,.5*height),(depth,199.,height),IVORY,4. if f else .0)
        if f:
            for s in S:
                c=V(reach-.52*depth,s*99.76,.5*height)
                louver(c,Y*s,depth*.65,height*.53,True)
            logo((reach+.1,.0,.59*height),X,164.,48.,key,base=TRIM)
            logo((reach-depth-.1,.0,.61*height),-X,89.,91.,'fup',base=TRIM)
    if z1==PROM:
        # Keep a return rail around the open upper part of the stairwell.
        k=x0+side*294.
        blocks=[]
        for s in S:blocks.append(axisbox((k,y+s*120.,z1+51.),(x1,y+s*120.,z1+51.),13.,103.))
        blocks.append(bound((k,y,z1+51.),(12.,240.,103.)))
        ship.piece('Guard'+tag,blocks,'Fittings')
        for s in S:
            railing((k,y+s*120.,z1),(x1,y+s*120.,z1),f,pitch=145.,wood=True)
        railing((k,y-120.,z1),(k,y+120.,z1),f,pitch=129.,wood=True)
        if f:logo((k-side*7.,y,z1+65.),-X*side,136.,43.,'fcar',base=TRIM)

def hatch_ceiling(ship):
    f=ship.full
    # The roof beams, utility runs, vents and lamps share the slabs above.
    for tag,a,b,y0,y1 in (
        ('Aft',1140.,1844.,-948.,948.),('AftNotch',1844.,2370.,-960.,560.),
        ('Mid',2370.,6620.,-960.,960.),('ForeNotch',6620.,7146.,-560.,942.),
        ('Fore',7146.,7760.,-867.,867.)):
        boxes=[limits(a,b,y0,y1,782.,PROM)]
        if tag=='Mid':boxes.extend(stair_bounds(row)[1]for row in (LANDING,FORE))
        if tag=='AftNotch':boxes.append(limits(a,b,800.,960.,782.,PROM))
        if tag=='ForeNotch':boxes.append(limits(a,b,-949.,-800.,782.,PROM))
        if tag=='Fore':
            boxes.append(limits(a,7420.,-923.,-867.,782.,PROM))
            boxes.append(limits(a,7420.,867.,923.,782.,PROM))
        ship.piece('Prom'+tag,boxes)
        if tag=='Mid':
            floor(a,b,-960.,-526.,PROM,APRON,IVORY,38.,full=f)
            floor(a,b,526.,960.,PROM,APRON,IVORY,38.,full=f)
            floor(a,3100.,-526.,526.,PROM,TEAK,IVORY,38.,(141.,292.),f)
            floor(3100.,5970.,-526.,526.,PROM,FLOOR,IVORY,38.,full=f)
            floor(5970.,b,-526.,526.,PROM,TEAK,IVORY,38.,(141.,292.),f)
        elif tag=='Fore':
            for u,v in sections(stations(a,b)):
                for s in S:
                    a0=V(u,.0,PROM);a1=V(u,half(u)*s,PROM)
                    b1=V(v,half(v)*s,PROM);b0=V(v,.0,PROM)
                    quad(a0,a1,b1,b0,APRON,Z)
                    quad(a0-Z*38.,a1-Z*38.,b1-Z*38.,b0-Z*38.,IVORY,-Z)
                    quad(a1,b1,b1-Z*38.,a1-Z*38.,HULL,Y*s)
        else:
            floor(a,b,y0,y1,PROM,APRON,IVORY,38.,full=f)
            if tag=='AftNotch':floor(a,b,800.,960.,PROM,APRON,IVORY,38.,full=f)
            if tag=='ForeNotch':floor(a,b,-949.,-800.,PROM,APRON,IVORY,38.,full=f)
        if tag=='Aft':
            # Mark the loading portal and keep full clearance beneath it.
            box((1161.,.0,778.),(75.,1901.,34.),MIST,3.8 if f else .0)
            logo((1122.,.0,789.),-X,223.,52.,'fheight',base=TRIM,full=f)
            for s in S:
                for i in range(5):
                    logo((1121.,s*(173.6+i*91.2),786.),-X,91.2,42.,'fstripe',full=f)
                if f:
                    q=V(1112.,s*601.,770.)
                    box(q,(31.,61.,47.),DARK,5.)
                    disk(q-X*16.,-X,17.,TEALTAIL,10)
                    box(q+Z*24.,(49.,72.,11.),TRIM,2.)
        if not f:continue
        for x in spans(a+66.,b-71.,321.):
            y=(y0+y1)*.5;w=y1-y0-34.
            box((x,y,776.),(13.,w,11.8),GHOST)
            box((x,y,768.3),(51.,w,5.1),MIST)
        for y in (-395.,-173.,173.,395.):
            box(((a+b)*.5,y,771.),(b-a,24.,18.),MIST)
        for x in ((1530.,)if tag=='Aft'else (2160.,)if tag=='AftNotch'else
                  (2860.,3470.,4080.,4690.,5300.,5910.,6520.)if tag=='Mid'else
                  (6910.,)if tag=='ForeNotch'else(7430.,)):
            for s in S:
                lamp((x,s*289.,772.),139.,TUBE,True)
            if x in (1530.,2860.,4080.,5300.,6520.,7430.):ship.lamp((x,.0,721.),768.)
    # Upper foredeck follows the bow contour.
    ship.piece('PromBow',[
        limits(7760.,8140.,-762.,762.,782.,PROM),limits(8140.,8460.,-640.,640.,782.,PROM),
        limits(8460.,8720.,-469.,469.,782.,PROM),limits(8720.,8945.,-211.,211.,782.,PROM)])
    for a0,b0 in sections(stations(7760.,BOW)):
        for a,b in sections(spans(a0,b0,254. if f else 991.)):
            for s in S:
                d=V(a,s*half(a),PROM);e=V(b,s*half(b),PROM)
                q=V(a,.0,PROM);r=V(b,.0,PROM)
                n=Z.cross(e-d).unit()*s
                for i in range(3 if f else 1):
                    k=3 if f else 1
                    quad(mix(q,d,i/k),mix(q,d,(i+1)/k),mix(r,e,(i+1)/k),mix(r,e,i/k),APRON,Z)
                quad(d,e,e-Z*38.,d-Z*38.,HULL,n)
                quad(q-Z*38.,r-Z*38.,e-Z*38.,d-Z*38.,HULL,-Z)
    panel((BOW,.0,801.),-Y*84.,Z*38.,HULL,X)

def cage(x,y,z,full):
    with frame((x,y,z)):
        box((.0,.0,13.),(171.,119.,21.),WOOD,2. if full else .0)
        if not full:
            box((.0,.0,84.),(163.,114.,127.),GREEN0)
            return
        for i,j in corners:
            bar((82.*i,54.*j,18.),(82.*i,54.*j,167.),6.2,7.21,TRIM)
        for h in (29.,98.,152.):
            for s in S:
                bar((-84.,s*55.,h),(84.,s*55.,h),5.,6.,GHOST)
                bar((s*83.,-56.,h),(s*83.,56.,h),5.,6.,GHOST)
        for i in range(3):
            for j in S:
                x=(i-1)*52.;y=25.*j;h=rnd(74.,101.)
                box((x,y,24.+h*.5),(49.,46.,h),random.choice((STONE,COIR,WOOD)),2.)
                box((x,y,24.+h),(8.,47.,1.4),YELLOW)
        for s in S:
            for i in range(8):
                x=-62.+17.7*i
                bar((x,s*55.,33.),(x,s*55.,149.),1.81,1.93,ZINC)
            logo((.0,s*58.,78.),Y*s,65.,31.,'fco')
        for x in (-52.,52.):bar((x,-62.,142.),(x,62.,142.),7.,4.,COIR)
def stores(ship):
    f=ship.full
    for i,(x,y) in enumerate(((1918.,-749.),(3190.,712.),(4234.,-717.))):
        ship.piece('Freight'+str(i),[
            bound((x-92.,y,417.),(171.,119.,154.)),
            bound((x+92.,y+17.,417.),(171.,119.,154.))],'Fittings','Equipment')
        cage(x-92.,y,CAR,f);cage(x+92.,y+17.,CAR,f)
    for s,x in ((-1,3110.),(1,4630.)):
        ship.piece(oriented('Stores',s),[
            bound((x,s*821.,459.),(387.,114.,238.))],'Fittings','Equipment')
        with frame((x,s*821.,CAR),axes=(X,Y*s,Z)):
            box((.0,.0,119.),(387.,114.,238.),IVORY,4. if f else .0)
            box((.0,.0,211.),(394.,119.,34.),TEAL)
            if not f:continue
            for k in range(4):
                x=k*93.-139.5
                box((x,-59.,103.),(88.,6.,177.),GHOST,1.21)
                louver((x,-63.,151.),-Y,57.,33.,True)
                handle((x+33.,-62.,86.),(x+33.,-62.,112.),-Y,6.4,1.94,CHROME,6)
                logo((x,-63.,92.),-Y,29.,29.,'fvest')
def garage(ship):
    sides(ship)
    hatch_ceiling(ship)
    for tag,args,key in zip(('Aft','Fore','SunAft','SunFore'),STAIRS,('fcar','fcar','fbridge','fbridge')):
        stair(ship,tag,args,key)
    stores(ship)
