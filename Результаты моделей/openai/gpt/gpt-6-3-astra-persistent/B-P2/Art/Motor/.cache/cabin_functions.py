def communication():
    # The upper row houses the watch receiver, guarded station controls,
    # propulsion interlocks and an independent emergency radio.
    ink=paint('313c42',.58,.26,.0,.78,'jarmor')
    with frame((-14.,-41.,306.),Y,-15.):
        box((16.,.0,1.5),(35.,147.,31.),TAR,2.1)
        for k in range(4):
            y=(k-1.5)*35.
            with frame((-2.1,y,.0)):
                box((.7,.0,.0),(2.47,34.41,23.1),ink,.67)
                for i,j in corners:screw((-.61,i*15.77,j*10.09))
                if k==0:
                    inset((-1.43,-3.3,1.),20.,14.6,'jradio')
                    knob((-.67,11.3,4.),2.79,mat=DIE,t=-21.)
                    knob((-.67,11.3,-4.1),2.13,t=-59.)
                    panel((-1.72,-8.,-8.57),Y*7.33,Z*.69,MINT,-X)
                    panel((-1.72,1.,-8.57),Y*7.33,Z*.69,ORANGE,-X)
                elif k==1:
                    inset((-1.36,.0,2.1),27.31,15.7,'jcircuits')
                    for i in range(4):
                        p=V(-1.11,(i-1.5)*7.31,-8.)
                        box(p,(.91,4.32,2.1),KNOB,.24)
                        panel(p-X*.51,Y*2.7,Z*.53,VERDE if i==1 else MINT,-X)
                elif k==2:
                    inset((-1.38,-4.,2.1),20.31,13.1,'jmode')
                    p=V(-.61,11.,3.1)
                    cylinder(p,p-X*1.14,3.8,TRIM,11)
                    cylinder(p-X*1.01,p-X*2.46,2.81,FIRE,11)
                    disk(p-X*2.51,-X,2.21,SIGNAL,12)
                    handle(p-Y*3.93,p+Y*3.93,-X,4.1,.59,SUN)
                    for i in range(5):lever((-.83,(i-2)*5.7,-7.41),i%3==0,FIRE if i==3 else PALE)
                else:
                    inset((-1.31,5.,1.41),20.11,14.31,'jengine')
                    for i in range(2):lever((-.81,-10.,3.31-8.*i),True,PALE)
                    p=V(-1.37,5.,-7.5)
                    panel(p,Y*19.,Z*1.4,MARK.uv('jtape'),-X)
        bar((-1.,-71.,-12.),(-1.,71.,-12.),3.,2.6,TRIM)
        for i in range(3):
            y=(i-1)*35.
            p=V(-2.41,y,-12.1)
            box(p,(4.1,3.3,4.61),DIE,.71)
            cap(p-X*2.16,-X,.71,NUT,False)
        for t in S:handle((-3.,70.8*t,8.),(-3.,70.8*t,-7.),-X,4.1,.61,METAL)
    # A ribbed hand microphone on a coiled cord, parked outboard of the pilot.
    with frame((-56.,-125.,229.),Z,-43.):
        box((.0,.0,-3.),(13.,12.,31.),TRIM,1.92)
        box((-5.,.0,4.),(9.4,11.,17.),FRAME,2.3)
        panel((-9.79,.0,6.),Y*8.46,Z*7.3,MESH,-X)
        for y in S:screw((-9.81,3.7*y,.0),.43)
        box((-7.,-5.,3.),(4.66,2.81,7.23),FIRE,.76)
        panel((-9.74,.0,1.2),Y*4.77,Z*1.,GOLD,-X)
        for z in range(4):bar((-9.41,-3.8,3.7+z*1.53),(-9.41,3.8,3.7+z*1.53),1.53,.61,IRON)
        cylinder((-4.,.0,11.),(-4.,.0,15.81),2.51,DIE,8,1.44)
    bar((-54.,-125.,217.),(-41.,-108.,207.),7.,7.,IRON)
    edge([(-59.,-122.,244.),(-54.,-123.,251.),(-48.,-123.,255.)]+
         [V(-46.+1.68*cosd(k*60.),-123.+1.68*sind(k*60.),255.+k*.52)for k in range(60)]
         +[(-44.,-121.,292.),(-38.,-113.,301.),(-17.,-105.,304.)],.66,KNOB,5)
    for t in S:
        y=t*123.
        for u in (-2.,2.):
            edge([(46.,y,301.),(21.,y,309.),(-32.,y+u,308.),(-97.,y+u,312.),
                  (-161.,y+u,305.),(-247.,y+u,307.),(-290.,y+u,296.)],1.74,HOSE,5)
        for x in (-7.,-91.,-143.,-267.):bar((x,y-8.,313.),(x,y+8.,313.),4.57,12.41,GLOOM)
        handle((-63.,t*107.,317.),(-141.,t*107.,317.),-Z,13.,2.1,METAL,6)
        for x in (-68.,-145.):
            box((x,t*107.,315.),(14.,11.,8.17),FRAME,1.6)
            screw((x-7.12,t*107.,315.),.8)
        for x in (-128.,33.,-259.):
            p=V(x,t*62.,316.)
            box(p,(56.,16.,6.),TRIM,1.67)
            panel(p-Z*3.06,X*47.,Y*10.,MESH,-Z)
            panel(p-Z*3.21,X*43.,Y*7.,LAMP if x!=-128. else SIGNAL,-Z)
            for i in S:bar(p+X*(11.*i)-Y*8.-Z*3.9,p+X*(11.*i)+Y*8.-Z*3.9,1.77,1.3,DIE)
    for y in (-83.,.0,83.):bar((-323.,y,318.),(93.,y,318.),4.21,6.1,TRIM)
    for x in (-223.,-97.,56.):bar((x,-137.,314.),(x,137.,314.),7.,3.,FRAME)
def chartstation():
    # Armoured glazing faces the sea. The navigator has an angled chart,
    # independent radio and a separate air-intake safety cutoff.
    box((4.,74.,153.),(81.,111.,86.),DARK,5.1)
    box((-9.,72.,192.),(78.,111.,16.),SURFACE,3.3)
    with frame((-47.,70.,209.),axes=station_axes(0)):
        box((11.,.0,.0),(26.,98.,49.),FRAME,2.41)
        box((.0,.0,.0),(6.,96.,46.1),DIE,1.21)
        inset((-4.1,-13.,1.),37.,37.,'jchart',1.81)
        for s in S:bar((-7.,-33.,s*21.),(-7.,6.,s*21.),10.,2.36,TRIM,.51)
        inset((-4.1,-40.,8.7),10.7,11.3,'jfreq')
        for s in S:knob((-3.11,-40.,-6.+4.*s),2.46,t=s*27.)
        for t in S:handle((-3.31,t*45.9,-16.),(-3.31,t*45.9,16.),-X,5.1,1.1,METAL)
        inset((-4.13,23.61,11.31),23.,14.1,'jradio')
        inset((-4.13,23.61,-6.41),23.,15.1,'jkey')
        for i in range(4):
            p=V(-3.18,39.6,(i-1.5)*8.31)
            if i>=2:knob(p,2.21,t=84.-i*43.)
            else:lever(p,i==1)
        for y in (-43.9,7.89,43.72):
            for s in S:screw((-3.13,y,s*20.),.62)
        bar((-4.,-48.,-20.),(-4.,48.,-20.),4.7,2.71,TRIM)
    # Footwell and the emergency breaker bank below the lip.
    box((-41.,74.,156.),(15.,97.,41.),FRAME,2.4)
    for k in range(3):
        with frame((-49.,45.+k*29.,156.)):
            if k==0:
                inset((-1.,.0,.0),24.,16.,'jcircuits')
                for i in range(3):lever((-.28,(i-1)*6.7,-12.46),i!=2)
            else:
                vent(O,-X,21.,17.,True,MESH)
                for s in S:cap((.0,s*11.,12.7),-X,1.32,NUT,False)
    box((-77.,71.,128.),(63.,64.,36.),DARK,2.87)
    panel((-79.,71.,146.17),X*51.,Y*56.,GRIP,Z)
    edge([(-42.,19.,180.),(-81.,18.,179.),(-91.,19.,168.),(-91.,19.,121.)],2.42,METAL,7)
    handle((-49.,38.,179.),(-49.,92.,179.),-X,13.,2.41,NUT,6)

def seat(c):
    with frame(c):
        box((.0,.0,-62.),(43.,49.,16.),DARK,3.3)
        cylinder((.0,.0,-59.),(.0,.0,-13.),11.,IRON,10)
        for k in range(4):
            box((.0,.0,-55.+9.*k),(27.,31.,6.4),MATT,1.71)
            for s in S:bar((s*14.,-13.,-59.),(s*14.,-13.,-13.),3.71,3.71,NUT)
        box((.0,.0,-11.),(47.,53.,9.),TRIM,3.1)
        box((2.,.0,-5.),(47.,49.,11.),SOFT,4.6)
        for x in (-14.,-2.,11.):box((x,.0,-.7),(12.41,39.,4.1),TWILL,1.4)
        with frame((-22.,.0,.0),Y,-7.):
            box((-6.,.0,31.),(13.,51.,67.),TRIM,4.1)
            box((.0,.0,31.),(12.,47.,67.),SOFT,3.71)
            for i in range(4):box((5.41,.0,11.+13.*i),(6.1,37.,13.61),PAD,2.3)
            for t in S:
                bar((-6.,t*13.,56.),(-6.,t*13.,71.),3.41,3.71,METAL)
                box((4.3,t*23.,32.),(12.,8.,53.),SOFT,3.93)
                edge([(3.,t*21.,5.),(9.,t*21.,12.),(9.,t*21.,50.),(4.,t*20.,62.)],.53,WEB,4)
            box((-4.,.0,79.),(16.,33.,23.),SOFT,5.3)
            panel((4.29,.0,79.),Y*19.,Z*11.,MARK.uv('jship')*.73,X)
            box((-13.,.0,26.),(12.,39.,37.),CANVAS,3.4)
            for t in S:
                bar((-19.,t*14.,9.),(-19.,t*14.,43.),4.,3.,WEB)
                box((-19.,t*14.,24.),(4.,6.,9.),TRIM,1.1)
            handle((-13.,-16.,54.),(-13.,16.,54.),-X,8.,1.62,SPRING,6)
def interior():
    seat((-131.,-46.,178.))
    seat((-140.,72.,178.))
    # Exposed deck runs and interior lining. Marine vinyl over dark backing.
    for side in S:
        with frame(axes=(X,Y*side,Z)):
            edge([(-297.,137.,116.),(-295.,138.,182.),(-277.,139.,190.),
                  (26.,139.,190.),(66.,139.,171.)],3.71,TRIM)
            for k,x in enumerate((-248.,-139.,-32.)):
                box((x,134.,156.),(99.,14.,73.),SURFACE,2.7)
                for i,j in corners:cap((x+i*41.,126.,156.+j*29.),-Y,1.26,NUT,False)
                if k==0:vent((x,127.,154.),-Y,58.,26.,True)
                else:
                    panel((x,126.83,155.),-X*61.,Z*37.,MESH,-Y)
                    handle((x-37.,126.,183.),(x+37.,126.,183.),-Y,9.,2.,NUT,6)
                bar((x-49.,130.,198.),(x+49.,130.,198.),12.,12.,FRAME)
            for x in (-278.,-116.):
                bar((x,112.,199.),(x,133.,197.),7.,8.,IRON)
                cap((x,117.,204.),Z,1.87,NUT,False)
            box((-305.,86.,162.),(45.,69.,101.),CANVAS,4.91)
            for y in (67.,104.):
                bar((-281.,y,113.),(-281.,y,209.),4.,3.,WEB)
                box((-281.,y,164.),(6.,8.,13.),TRIM,1.21)
            for x in (-256.,-218.):
                panel((x,72.,107.41),X*35.,Y*89.,GRIP,Z)
        y=side*33.
        bar((-319.,y,107.),(-24.,y,107.),7.,3.7,TRIM)
    panel((-325.,.0,243.),-Y*57.,Z*51.,GLASS,X)
    plate((-326.,.0,178.),X,31.,19.,'jlock')
    for s in S:handle((-326.,41.*s,157.),(-326.,41.*s,193.),X,11.,2.21,NUT)
