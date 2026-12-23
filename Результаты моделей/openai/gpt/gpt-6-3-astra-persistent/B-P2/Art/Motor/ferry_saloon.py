"""Passenger salon, its large sea windows, information kiosk and coffee bar."""
from ferry_core import *
from ferry_promenade import bench
BLUEGLASS=GLASS0*.86
RUG=paint('347482',.82,.02,0,.91,'fchair')
CLAY=paint('ad6349',.71,.06,0,.81,'fgrit')
CUP=paint('f6e8d2',.37,.01,0,.39)
LCD=BANNER.m(glow=.57,detail=.18)
LIGHTBOARD=BANNER.m(glow=.28,detail=.36)

def sun_deck(ship):
    f=ship.full
    for i,(a,b)in enumerate(((2670.,4670.),(4670.,6870.))):
        ship.piece('Sun'+str(i),[limits(a,b,-788.,788.,1126.,SUN),
                   stair_bounds((AFTSUN,FORSUN)[i])[1]])
        for y in S:
            floor(a,b,*sorted((y*788.,y*312.)),SUN,APRON,IVORY,34.,full=f)
        floor(a,b,-312.,312.,SUN,TEAK,IVORY,34.,(157.,232.),f)
        for s in S:
            bar((a,s*787.,1139.),(b,s*787.,1139.),14.,29.,IVORY)
            bar((a,s*789.,1129.),(b,s*789.,1129.),18.,9.,TEAL)
            if f:
                bar((a,s*746.,1119.),(b,s*746.,1119.),17.,18.,GHOST)
                bar((a,s*626.,1121.),(b,s*626.,1121.),17.,14.,MIST)
                for x in spans(a+117.,b-113.,408.):
                    box((x,658.*s,1112.),(13.,259.,23.),IVORY)
                    lamp((x+44.,s*666.,1117.),61.,SOFT,False)
        if not f:continue
        lo=max(3100.,a);hi=min(5970.,b)
        tiled(((lo+hi)*.5,.0,1125.7),Y*1019.,X*(hi-lo),-Z,IVORY,(174.,263.))
        for s in S:
            for y in (119.,399.):
                bar((lo,y*s,1119.),(hi,y*s,1119.),11.,13.,WOOD)
        for x in spans(lo+93.,hi-97.,324.):
            box((x,.0,1118.),(8.7,1028.,14.),MIST)
            for s in S:
                lamp((x+59.,256.*s,1114.),137.,SOFT,True)
                if i==0:
                    panel((x+143.,257.*s,1125.2),X*63.,Y*34.,VENT,-Z)
        for x in ((3360.,4010.)if not i else(4990.,5710.)):
            ship.lamp((x,0.,1070.),524.)
        # Rosewood edging around the salon entrance mats and the directional
        # stripe through the centre. The middle kiosk interrupts the long view.
        for s in S:
            line((lo,147.*s,PROM+.31),(hi,147.*s,PROM+.31),5.4,TEAL)
            line((lo,157.*s,PROM+.31),(hi,157.*s,PROM+.31),1.9,YELLOW)
            for x in range(int(lo)+266,int(hi),326):
                line((x,149.*s,PROM+.29),(x,511.*s,PROM+.29),1.3,WOOD)
        for x in ((3230.,)if not i else(5840.,)):
            panel((x,.0,PROM+.42),Y*211.,X*183.,RUG,Z)
            panel((x,.0,PROM+.57),Y*124.,X*97.,BANNER.uv('fsail'),Z)
    supports=[(x,617.*s)for x in (2960.,6130.) for s in S]
    ship.piece('Stanchions',[bound((x,y,974.),(37.,37.,308.))for x,y in supports])
    for x,y in supports:
        with frame((x,y,PROM)):
            cylinder(O,Z*307.,13.,IVORY,11 if f else 5)
            if f:
                cylinder(O,Z*71.,15.,TEAL,12)
                cylinder(Z*68.,Z*81.,15.2,ZINC,12)
                box(Z*7.,(49.,49.,14.),GHOST,2.)
                for s in S:
                    bar((.0,.0,243.),(.0,82.*s,301.),8.1,13.,IVORY)
                    box((s*14.,.0,148.),(6.,31.,71.),DARK,2.)
                    logo((s*17.,.0,153.),X*s,26.,26.,'fup')
                    bar((s*16.,.0,136.),(s*16.,.0,121.),5.,17.,SOFT)
                for a,b in corners:boltcap((a*17.,b*17.,14.),Z,2.1,TRIM,False)

def sea_glazing(ship,tag,s,x0,x1):
    f=ship.full
    lo=904.;hi=1074.
    c=(x0+x1)*.5
    half=(x1-x0)*.5
    ship.piece('Window'+tag,[bound((c,s*526.,.5*(lo+hi)),(x1-x0,21.,hi-lo))],'Pane','Glass')
    with frame((.0,s*526.,.0),axes=(X,Y*s,Z)):
        n=max(1,int(round((x1-x0)/186.)))
        if not f:n=max(1,n//2)
        for j,(a,b)in enumerate(sections(spans(x0,x1,(x1-x0)/n+.1))):
            h=hi-lo
            # The glazed exterior is one-sided. The inner cabin can see out.
            panel(((a+b)*.5,.0,(lo+hi)*.5),X*(b-a),Z*h,BLUEGLASS*(.97+.1*sin(j)),Y)
            if f:
                box((a,.0,(lo+hi)*.5),(10.,19.,h),DARK,1.3)
                for t in S:bar((a,10.*t,lo),(a,10.*t,hi),4.,3.,STEEL0)
                c=(a+b)*.5
                bar((c-19.,-3.,lo+12.),(c+19.,-3.,lo+12.),3.,2.4,CHROME)
                for k in S:
                    bar((c+k*19.,-3.,lo+12.),(c+k*19.,2.,lo+4.),3.,2.1,TRIM)
        if f:
            for z in (lo+3.,hi-4.):box((c if n==1 else (x0+x1)*.5,.0,z),(half*2.,16.,7.),DARK)

def long_walls(ship):
    f=ship.full
    for s in S:
        for i,(a,b)in enumerate(((3100.,4410.),(4650.,5970.))):
            galley=s==-1 and i==1
            tag=oriented(str(i),s)
            u=a+84.;v=(a+381. if galley else b-84.)
            blocks=[]
            for x0,x1,z0,z1 in ((a,b,PROM,904.),(a,b,1074.,1126.),
                             (a,u,904.,1074.),(v,b,904.,1074.)):
                blocks.append(bound(((x0+x1)*.5,526.*s,(z0+z1)*.5),(x1-x0,32.,z1-z0)))
            ship.piece('Cabin'+tag,blocks,'Wall')
            with frame((.0,s*526.,.0),axes=(X,Y*s,Z)):
                wall(a,b,-16.,16.,PROM,904.,IVORY)
                wall(a,b,-16.,16.,1074.,1126.,IVORY)
                wall(a,u,-16.,16.,904.,1074.,IVORY)
                wall(v,b,-16.,16.,904.,1074.,IVORY)
                wall(a,b,13.,18.,PROM+6.,PROM+28.,TEAL)
                wall(a,b,13.,18.,1094.,1115.,NAVY)
                for z in (901.,1077.):
                    wall(u-6.,v+6.,-17.,17.,z-5.,z+5.,DARK)
                for x in (u,v):wall(x-5.,x+5.,-17.,17.,894.,1082.,DARK)
                if f:
                    c=.5*(a+b)
                    tiled((c,-16.3,862.),-X*(b-a),Z*82.,-Y,WOOD,(201.,166.))
                    box((c,-18.,892.),(b-a,18.,13.),WOOD,2.7)
                    box((c,-19.,831.),(b-a,7.,22.),TRIM)
                    box((c,-19.,1092.),(b-a,8.,27.),TEAL)
                    for x in (u-31.,v+33.):
                        box((x,-18.,975.),(22.,7.,291.),WOOD)
                    for x in (a+19.,b-19.):
                        box((x,17.,971.),(23.,12.,302.),GHOST)
                    if galley:
                        logo((5465.,16.7,986.),Y,541.,123.,'fcafe',base=NAVY)
                        logo((5501.,-17.,993.),-Y,792.,159.,'ftile',base=WOOD)
                    else:
                        # Small brass-window coamings with two seal lines.
                        for z in (900.,1076.):bar((u,17.,z),(v,17.,z),4.7,6.11,ZINC)
                        for x in (u,v):bar((x,17.,900.),(x,17.,1076.),4.73,6.12,ZINC)
                        for x in spans(u+22.,v-22.,200.):
                            boltcap((x,18.,906.),Y,1.65,STEEL0,False)
                        if i==1:logo((5275.,19.2,866.),Y,214.,41.,'fsalon')
                elif galley:
                    logo((5465.,16.7,986.),Y,541.,123.,'fcafe')
            sea_glazing(ship,tag,s,u,v)
            ship.link('Cabin'+tag,'Window'+tag)
        ship.piece(oriented('Passage',s),[bound((4530.,s*526.,1093.),(240.,38.,66.)),
            bound((4416.,s*526.,940.),(16.,39.,240.)),bound((4644.,s*526.,940.),(16.,39.,240.))])
        with frame((.0,s*526.,.0),axes=(X,Y*s,Z)):
            box((4530.,.0,1093.),(241.,38.,66.),IVORY)
            for x in (4416.,4644.):box((x,.0,940.),(16.,39.,240.),TEAL,2. if f else .0)
            if f:
                logo((4530.,19.,1090.),Y,174.,42.,'fsalon',LIGHTBOARD,TRIM)
                logo((4530.,-19.,1090.),-Y,171.,42.,'fexit',LCD,TRIM)
                box((4530.,.0,PROM+1.23),(215.,44.,2.46),TREAD)
                panel((4530.,83.,PROM+.71),X*214.,Y*97.,RUG,Z)
def doorway(ship,front):
    f=ship.full
    x=5970. if front else 3100.
    n=1. if front else -1.
    blocks=[bound((x,.0,1094.),(37.,243.,64.))]
    for s in S:blocks.append(bound((x,314.*s,973.),(36.,388.,306.)))
    ship.piece('Entrance'+('Fwd'if front else'Aft'),blocks,'Wall')
    with frame((x,.0,PROM),axes=(X*n,Y*n,Z)):
        box((.0,.0,274.),(37.,243.,64.),TEAL)
        for s in S:
            box((.0,s*314.,153.),(36.,388.,306.),IVORY)
            box((.0,s*122.,121.),(51.,17.,242.),TEAL)
            box((17.,s*314.,287.),(8.,389.,22.),NAVY)
            box((17.,s*314.,17.),(8.,389.,22.),TEAL)
            if f:
                box((18.,s*204.,125.),(16.,126.,249.),MIST,4.)
                box((28.,s*204.,159.),(4.,109.,134.),DARK,1.)
                panel((31.,s*204.,159.),-Y*97.,Z*121.,GLASS0,X)
                logo((33.,s*204.,153.),X,63.,43.,'fsail')
                handle((31.,s*165.,83.),(31.,s*165.,147.),X,7.2,2.2,STEEL0,6)
                wall(-21.,-18.,*sorted((s*138.,s*493.)),26.,99.,WOOD)
                if s<0:
                    fire((18.,s*396.,114.),X)
                    logo((-18.6,s*321.,167.),-X,286.,128.,'froute',base=TRIM)
                else:
                    logo((18.,s*381.,157.),X,184.,133.,'fco',base=TRIM)
                    logo((-18.6,s*321.,169.),-X,287.,134.,'fmap',base=WOOD)
                for d in (-45.,45.):boltcap((21.,s*314.+d,287.),X,1.9,CHROME,False)
        logo((19.,.0,271.),X,211.,52.,'fsalon',LIGHTBOARD,TRIM,f)
        if f:
            logo((-19.,.0,271.),-X,211.,52.,'fexit',LCD,TEAL)
            box((.0,.0,2.),(44.,219.,4.),TREAD)
            box((48.,.0,248.),(101.,571.,12.),IVORY,1.4)
            panel((59.,.0,241.5),X*24.,Y*237.,SOFT,-Z)

def booth(x,y,index,f):
    col=(CANVAS,TAN,SEAT,CANVAS)[index%4]
    for s in S:
        bench((x+s*118.,y,PROM),s*90.,f,224.,col)
    if f:
        for y0 in (y-61.,y+61.):
            box((x,y0,PROM+4.),(49.,65.,8.),TRIM,1.4)
            cylinder((x,y0,PROM+6.),(x,y0,PROM+73.),8.4,CHROME,8)
        box((x,y,PROM+74.),(81.,206.,7.),WOOD,2.2)
        box((x,y,PROM+78.),(77.,203.,3.),CUP,1.2)
        with frame((x,y,PROM+79.7),Z,7*index-11.):
            if index%2==0:
                panel((7.,-23.,.31),Y*26.,X*19.,BANNER.uv('fmap'),Z)
                box((4.,-7.,2.3),(13.,17.,4.7),CLAY,.61)
            cylinder((-9.,72.,.0),(-9.,72.,17.),4.7,CUP,9,5.6)
            disk((-9.,72.,17.2),Z,4.7,DARK,9)
            if index in (0,3):
                box((.0,79.,10.),(22.,8.,19.),TEAL,1.4)
                logo((.0,74.9,9.),-Y,20.,14.,'fco')
def seating(ship):
    f=ship.full
    for i,(x,y) in enumerate(((3780.,-349.),(3780.,349.),(5310.,349.))):
        blocks=[]
        for t in S:
            blocks.append(bound((x+209.*t,y,PROM+51.),(323.,231.,102.)))
        ship.piece('Booth'+str(i),blocks,'Fittings','Equipment')
        if not f:continue
        for t in S:booth(x+209.*t,y,i+(1 if t>0 else 0),f)
    ship.piece('Information',[bound((4505.,.0,948.),(101.,193.,256.))],'Fittings','Equipment')
    if f:
        with frame((4505.,.0,PROM)):
            box((.0,.0,22.),(103.,197.,44.),DARK,6.)
            box((.0,.0,143.),(81.,177.,226.),WOOD,4.)
            box((.0,.0,247.),(91.,189.,19.),TEAL,4.)
            for s in S:
                box((42.*s,.0,149.),(9.4,162.,125.),TRIM,3.)
                logo((47.*s,.0,149.),X*s,149.,94.,'fmap'if s>0 else'froute',LCD)
                logo((47.*s,.0,105.),X*s,149.,13.,'fcafe')
                box((55.*s,.0,94.),(27.,179.,7.),WOOD,2.)
                logo((.0,89.*s,163.),Y*s,68.,67.,'fsail')
                panel((55.*s,.0,98.),Y*79.,X*13.,DARK,Z)
                for k in range(5):disk((55.*s,-27.+13.*k,98.31),Z,3.,YELLOW if k==1 else TEAL,8)

def galley(ship):
    f=ship.full
    ship.piece('Cafe',[bound((5282.,-238.,883.),(592.,93.,126.)),
        bound((5256.,-473.,884.),(431.,67.,128.)),bound((5716.,-371.,943.),(114.,242.,246.))],
        'Fittings','Equipment')
    if not f:return
    with frame((5282.,-238.,PROM)):
        box((.0,.0,55.),(581.,79.,110.),WOOD,6.)
        box((.0,.0,16.),(588.,84.,23.),TEAL,3.)
        box((.0,.0,113.),(607.,101.,12.),WOOD,3.8)
        box((.0,.0,122.),(605.,99.,9.),CUP,3.)
        for t in S:
            for x in range(129,284,22):box((x*t,41.,61.),(7.,5.6,80.),WOOD*.76)
        logo((.0,41.,64.),Y,224.,48.,'fcafe',base=NAVY)
        box((172.,.0,141.),(54.,34.,29.),DARK,3.)
        with frame((172.,.0,161.),X,-17.):
            box(O,(57.,6.,32.),IRON,1.2)
            logo((.0,3.3,.0),Y,51.,26.,'fkeys',LCD)
        for x in (-267.,-243.,-218.):
            cylinder((x,-5.,126.),(x,-5.,156.),8.,TRIM,11)
            cylinder((x,-5.,155.),(x,-5.,161.),8.6,CHROME,11)
            disk((x,-5.,161.2),Z,5.2,BLACK0,9)
        for x in (-137.,-115.,-93.,-71.,-49.):
            cylinder((x,-9.,126.),(x,-9.,144.),5.1,CUP,9,6.3)
            disk((x,-9.,144.2),Z,5.1,DARK,9)
        with frame((.0,.0,276.)):
            bar((-194.,.0,.0),(194.,.0,.0),8.,6.,TRIM)
            for x in (-154.,-46.,46.,154.):
                cylinder((x,.0,28.),(x,.0,-43.),1.8,TRIM,6)
                cylinder((x,.0,-56.),(x,.0,-41.),17.,TEAL,11,6.)
                disk((x,.0,-56.4),-Z,14.,SOFT,11)
    with frame((5256.,-473.,PROM)):
        box((.0,.0,61.),(431.,67.,122.),IVORY,1.4)
        box((.0,.0,123.),(445.,74.,9.),WOOD,2.2)
        box((68.,-4.,155.),(97.,52.,57.),DARK,3.)
        box((68.,23.,173.),(103.,17.,23.),ZINC,2.)
        for x in (46.,68.,91.):
            disk((x,32.1,173.),Y,5.,YELLOW if x==68 else TRIM,9)
            cylinder((x,21.,138.),(x,21.,149.),5.,CUP,9,6.)
        for x in (-179.,-111.,-43.,25.,93.,161.):
            box((x,35.,66.),(63.,4.,92.),MIST)
            handle((x-17.,36.,91.),(x+17.,36.,91.),Y,5.1,1.71,CHROME,6)
        bar((-121.,22.,126.),(-121.,22.,193.),7.,7.,NAVY)
        logo((-121.,26.,186.),Y,96.,94.,'fmenu',LIGHTBOARD,NAVY)
    with frame((5716.,-371.,PROM)):
        box((.0,.0,123.),(114.,242.,246.),TEAL,8.)
        box((.0,121.,141.),(101.,13.,161.),TRIM,3.)
        logo((.0,127.6,145.),Y,84.,111.,'fmenu',LCD)
        logo((-58.,.0,186.),-X,207.,59.,'fcafe',base=NAVY)
        louver((.0,121.,31.),Y,78.,31.,True)
        for i in range(4):box((-57.,.0,31.+i*37.),(6.,222.,6.),MIST)
def saloon(ship):
    sun_deck(ship)
    long_walls(ship)
    doorway(ship,False)
    doorway(ship,True)
    seating(ship)
    galley(ship)
