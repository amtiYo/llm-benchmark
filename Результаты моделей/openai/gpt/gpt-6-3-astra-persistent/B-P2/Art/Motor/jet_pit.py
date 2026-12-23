"""Wheel, throttle, navigation and helm equipment for the Lucerna 13."""
from jet_core import *

FRAME=paint('414b51',.63,.18,0,.91,'jseal')
SURFACE=paint('36424a',.67,.17,0,.97,'jarmor')
CARD=paint('0e1e23',.32,.19,.53,.12)
MINT=paint('809a9d',.43,.31,.31,.17)
SIGNAL=paint('de4230',.41,.23,1.51,.19)
NUM=paint('d5ddcf',.49,.14,.53,.17)
SOFT=paint('393e41',.77,.02,0,.91,'jchair')
KNOB=paint('252a2d',.87,.04,0,.94,'jseal')
TRAY=paint('485153',.72,.05,0,.91,'jgrip')

def helm():
    # The rim is shared by the exterior and interior view. Its axis, major
    # diameter and grip thickness are the contacts used by the hand solver.
    r=17.42
    torus(O,X,r,2.02,KNOB,45,9)
    for i in range(3):
        with frame(O,X,120*i-15 if i==1 else 120*i+15 if i==2 else 0):
            a=V(.77,.0,-3.81)
            b=V(-.27,.0,-16.1)
            bar(a,b,3.54,1.56,SPRING,.26,up=X)
            bar(a-X*.87,b-X*.83,2.97,.28,METAL,.11,up=X)
            for k in (.19,.48,.74):
                p=mix(a,b,k)-X*1.04
                disk(p,-X,.94,DIE,8)
                stamp(p-X*.056,-X,.69,INK,7)
            box(b+Z*.78,(3.61,4.14,3.23),MATT,.81)
            panel(b-X*1.88+Z*1.37,Y*3.,Z*.62,SPRING,-X)
    lathe(O,X,[(-3.2,3.66),(-2.51,4.71),(-.74,4.96),(.0,5.08),(3.3,4.76),(5.,3.91)],TRIM,19)
    cylinder(-X*3.47,-X*3.04,3.37,METAL,18)
    disk(-X*3.5,-X,3.13,MARK.uv('jcrest'),21,ref=Y)
    for i in range(6):
        p=V(-2.95,4.17*cosd(i*60.),4.17*sind(i*60.))
        cap(p,-X,.31,ALU,False)
    with frame((.0,.0,r),X,90.):
        cylinder(-Z*.98,Z*.98,2.15,GOLD,12)
        for t in S:cylinder(Z*(1.12*t),Z*(1.41*t),2.1,PALE,11)
    for s in S:
        for i in range(4):
            with frame(O,X,s*(37.+12.1*i)):
                torus((.0,.0,r),Y,1.99,.115,TRIM,11,4)

def throttle():
    for s in S:
        with frame((.0,s*7.4,.0)):
            cylinder(-Y*2.7,Y*2.7,5.1,DIE,11)
            box((.0,.0,10.7),(3.7,2.36,20.),METAL,.57)
            panel((-1.94,.0,11.),Y*1.11,Z*9.44,DIE,-X)
            box((.0,.0,21.1),(5.4,4.67,9.76),TRIM,1.14)
            box((-.32,.0,24.),(6.76,5.5,5.64),TAR,1.32)
            p=V(.0,s*2.77,24.)
            cylinder(p,p+Y*(.63*s),2.24,DIE,10)
            cylinder(p+Y*(s*.61),p+Y*(s*.91),1.81,FIRE if s==1 else DARK,9)
            cap(p+Y*(s*.96),Y*s,.54,NUT,False)
            box((-.91,.0,26.99),(3.53,3.1,.71),IRON,.3)
            panel((-.71,.0,27.39),Y*1.7,X*1.92,GOLD if s==1 else PALE,Z)
    p=Z*24.
    cylinder(p-Y*6.24,p+Y*6.24,2.12,KNOB,13)
    for i in range(8):
        y=(i-3.5)*1.13
        torus(p+Y*y,Y,2.09,.111,TRIM,11,4)

def needle(short):
    r=5.84 if short else 7.77
    tip=V(-.14,.0,r)
    base=V(-.14,.0,-r*.22)
    quad(base+Y*.29,base-Y*.29,tip-Y*.071,tip+Y*.071,ORANGE if short else SIGNAL,-X)
    stripe(base-X*.071,tip-X*.071,.112,-X,NUM)
    cylinder(X*.21,-X*.27,.79,SPRING,9)
    disk(-X*.28,-X,.65,TRIM,9)
    stamp(-X*.33,-X,.23,ORANGE if short else SIGNAL,7)
def rose():
    disk(O,-X,15.,DIODES.uv('jrose'),47,ref=Y)
def bearing():
    # Angular bearing of the turret relative to the vessel, shown over true N.
    p=-X*.261
    for a,b in ((1.6,4.1),(4.8,6.1),(6.7,8.1),(11.9,13.2)):
        stripe(p+Z*a,p+Z*b,.171,-X,ORANGE)
    face((p+Y*.82+Z*13.53,p-Y*.82+Z*13.53,p+Z*11.87),ORANGE,-X)
def sweep():
    # The scan follows the external antenna. Sparse trailing strokes preserve
    # the distance grid underneath the radial phosphor trace.
    for i,mat in enumerate((VERDE,ICONS*.81,ICONS*.49,ICONS*.33,ICONS*.21)):
        with frame(O,X,1.74*i):
            stripe(Z*(.64+i*.71),Z*13.14,.176 if not i else .117,-X,mat)
    disk(-X*.04,-X,.31,ICONS,8)
def elevation():
    face((Y*.77-Z*.49,Y*.77+Z*.49,-Y*.51),ORANGE,-X)
def build():
    for tag,fn in (('Wheel',helm),('Throttle',throttle),('Needle',lambda:needle(False)),
                   ('Short',lambda:needle(True)),('Rose',rose),('Bearing',bearing),
                   ('Sweep',sweep),('Elevation',elevation)):
        m=start(tag)
        fn()
        finish(m,19 if tag in ('Wheel','Throttle') else 0,13.)

def screw(c,r=.44):
    p=V(c)
    disk(p,-X,r*1.34,MATT,7)
    disk(p-X*.04,-X,r,SPRING,7)
    t=V(.0,sind(p.y*137.+p.z*17.),cosd(p.y*137.+p.z*17.))*r*.81
    stripe(p-t-X*.09,p+t-X*.09,r*.37,-X,INK)
def dial(c,r,tex=None):
    p=V(c)
    cylinder(p+X*.43,p-X*.19,r*1.047,DIE,24)
    disk(p-X*.21,-X,r*1.021,INK,27)
    if tex:disk(p-X*.31,-X,r,DIODES.uv(tex),27,ref=Y)
    for t in S:
        for s in S:screw(p+V(-.04,s*r*.794,t*r*.807),.43)
def knob(c,r=1.42,mat=TAR,t=37.):
    p=V(c)
    cylinder(p,p-X*.47,r*1.24,TRIM,11)
    cylinder(p-X*.42,p-X*1.76,r,mat,11,flat=True)
    cylinder(p-X*1.41,p-X*1.93,r*.83,DIE,11)
    q=p-X*1.981
    stripe(q,q+V(.0,sind(t),cosd(t))*r*.93,r*.27,-X,PALE)
def inset(c,w,h,tex,bezel=.81):
    p=V(c)
    box(p+X*.88,(1.93,w+2.*bezel,h+2.*bezel),KNOB,.43)
    panel(p-X*.17,Y*w,Z*h,LCD.uv(tex),-X)
    for s in S:screw(p+V(-.17,s*(w+bezel)*.5,-.5*h),.27)
def lever(c,armed,color=PALE):
    p=V(c)
    cylinder(p,p-X*.83,.96,SPRING,7,flat=True)
    q=p-X*2.3+Z*(.97 if armed else -.97)
    cylinder(p-X*.61,q,.26,METAL,6)
    cylinder(mix(p,q,.77),q-X*.31,.47,color,6)
    panel(p+Z*1.74,Y*1.47,Z*.42,VERDE if armed else DIE,-X)
def bezel(i):
    # All three screen bases are shared with Panel() in Interceptor.inl.
    h=20.83;w=19.93
    box((6.3,.0,.0),(13.5,2.*w,2.*h),FRAME,1.36)
    box((.13,.0,.0),(1.96,2.*w-1.11,2.*h-.93),DIE,.7)
    box((-.57,.0,.0),(1.3,36.57,36.47),MATT,.52)
    if i==0:
        panel((-1.26,.0,.0),Y*35.61,Z*35.91,CARD,-X)
        dial((-1.46,.0,.75),15.43)
        p=V(-2.59,.0,.75)
        face((p-Y*.63-Z*.96,p+Y*.63-Z*.96,p+Z*1.57),NUM,-X)
        for z in (-1.6,-2.36):stripe(p+Z*z-Y*.56,p+Z*z+Y*.56,.23,-X,MINT)
        q=p+Z*16.34
        face((q-Y*.72,q+Y*.72,q-Z*1.38),ORANGE,-X)
        for k in range(-2,11):
            p=V(-1.46,15.92,1.3*k-4.48)
            stripe(p,p+Y*(.37 if k%2 else .81),.14,-X,MINT if k else VERDE)
        panel((-1.62,.0,-15.99),Y*12.,Z*2.71,LCD.uv('jmode'),-X,
              uv=((.0,.41),(.66,.41),(.66,.094),(.0,.094)))
    elif i==-1:
        panel((-1.26,.0,.0),Y*35.61,Z*35.91,LCD.uv('jgauge'),-X)
        dial((-1.51,.0,6.44),9.25,'jspeed')
        for s in S:dial((-1.51,s*9.3,-8.8),6.89,'jrevs')
    else:
        panel((-1.29,.0,.0),Y*35.61,Z*35.91,LCD.uv('jscope'),-X)
    for s,t in corners:screw((-1.05,s*18.31,t*18.87),.41)
    for s in S:
        bar((-.97,-17.16,s*18.4),(-.97,17.16,s*18.4),.61,.91,TRIM)
        for k in range(6):
            pos=V(-1.28,(k-2.5)*4.86,s*19.03)
            box(pos,(1.06,3.81,1.63),KNOB,.24)
            panel(pos-X*.58,Y*(1.16+.63*(k%2)),Z*.27,
                  (ORANGE if k==1 else VERDE) if k==i+2 else MINT,-X)
    for s in S:
        knob((-1.11,s*16.64,-18.68),1.27,t=s*31.)
        bar((-1.37,s*18.86,-14.),(-1.37,s*18.86,14.),1.16,1.17,TRIM)
        panel((-2.04,s*18.92,12.41),Y*.39,Z*2.23,VERDE if s==1 else MINT,-X)
    # Recessed glare hoods and a narrow sunshade at the upper edge.
    bar((-5.7,-19.67,20.72),(-5.7,19.67,20.72),16.7,2.47,MATT,.71)
    for s in S:
        facet(((-12.9,s*19.61,20.3),(1.04,s*19.61,20.3),(1.04,s*19.61,9.1)),
              Y*s,1.23,TRIM,.24)
def console():
    # Pedestal racks, instrument backs, foot well and steering column.
    for i in range(-1,2):
        with frame(screen(i),axes=station_axes(i)):
            bezel(i)
            box((20.,.0,-11.),(22.,39.,57.),DARK,2.36)
    prism([(-42.,-113.,113.),(-28.,-113.,199.),(-14.,-113.,228.),
           (32.,-113.,229.),(87.,-113.,198.),(84.,-113.,112.)],Y*137.,SURFACE)
    box((41.,-.0,188.),(111.,219.,37.),FRAME,5.)
    box((64.,-.0,201.),(94.,233.,12.),TAR,4.21)
    for s in S:
        panel((81.,76.*s,207.11),Y*47.,X*27.,MESH,Z)
        for i in range(4):
            x=73.+i*5.36
            bar((x,s*53.,207.4),(x,s*99.,207.4),1.52,1.63,TRIM)
        bar((97.,s*101.,191.),(119.,s*86.,209.),5.,7.,DIE)
    with frame(HUB,Y,27.):
        cylinder(X*2.21,X*51.,3.27,METAL,12)
        lathe(O,X,[(7.,4.71),(8.,5.46),(14.,5.31),(16.,6.9),(29.,7.14),(31.,8.81),
                   (39.,9.26),(41.,11.1),(45.,11.2)],TRIM,14)
        for k in range(5):cylinder(X*(14.3+2.32*k),X*(15.3+2.32*k),7.51,MATT,12)
        cylinder(X*7.4,X*9.,5.63,NUT,12)
        for s in S:
            edge([(16.,3.*s,.0),(13.,8.*s,2.),(13.,13.*s,3.)],1.01,IRON,6)
            cylinder((13.,12.*s,3.),(13.,18.1*s,3.),1.87,MATT,9,2.06)
            cylinder((13.,16.*s,3.),(13.,16.8*s,3.),2.08,NUT,9)
    # Shock-absorber footboard and retaining lips at boot height.
    box((-74.,-46.,129.),(63.,64.,37.),DARK,3.44)
    panel((-79.,-46.,147.71),X*37.,Y*56.,GRIP,Z)
    for s in S:
        bar((-83.,-46.+25.*s,148.),(-42.,-46.+25.*s,148.),3.,5.,IRON)
        handle((-48.,-46.+22.*s,175.),(-48.,-46.+22.*s,192.),-X,6.1,1.31,METAL)
def gatebase():
    with frame(LEVER):
        box((-.0,3.,-43.),(46.,23.,86.),DARK,3.6)
        box((.0,1.21,-7.3),(43.,24.,19.4),SURFACE,2.16)
        cylinder(-Y*11.3,Y*11.3,7.63,FRAME,15)
        for s in S:
            cylinder(Y*(s*4.8),Y*(s*9.9),8.43,MATT,15)
            for t in S:
                z=V(t*13.,s*6.,2.71)
                box(z,(8.,9.1,1.63),KNOB,.66)
                panel(z+Z*.94,Y*7.33,X*6.73,GRIP,Z)
            with frame((.0,.0,.0),Y,s*24.):
                bar((.0,-3.,7.61),(.0,3.,7.61),.83,.56,PALE)
        box((.0,.0,6.91),(11.,6.91,2.43),IRON,.67)
        panel((.0,.0,8.23),Y*5.22,X*8.46,MARK.uv('jtape'),Z)
        for i in range(5):
            p=V((i-2)*5.,11.3,1.9)
            cylinder(p,p+Z*1.46,1.64,KNOB,9)
            disk(p+Z*1.51,Z,1.27,ORANGE if i==1 else FIRE if i==4 else NUT,9)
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
    bar((-56.,-125.,221.),(-56.,-132.,196.),7.11,7.14,DIE)
    box((-56.,-129.,205.),(15.,14.,7.),FRAME,1.66)
    cylinder((-14.,-113.,298.),(-26.,-113.,298.),2.71,TRIM,9,2.1)
    cylinder((-23.,-113.,298.),(-28.,-113.,298.),2.14,METAL,9,1.19)
    edge([(-59.,-122.,244.),(-54.,-123.,251.),(-48.,-123.,255.)]+
         [V(-46.+1.68*cosd(k*60.),-123.+1.68*sind(k*60.),255.+k*.52)for k in range(60)]
         +[(-44.,-121.,292.),(-39.,-116.,298.),(-27.,-113.,298.)],.66,KNOB,5)
    for t in S:
        y=t*123.
        for u in (-2.,2.):
            edge([(46.,y,301.),(21.,y,309.),(-32.,y+u,308.),(-97.,y+u,312.),
                  (-161.,y+u,305.),(-247.,y+u,307.),(-290.,y+u,296.),
                  (-313.,y+u,295.)],1.74,HOSE,5)
        edge([(46.,y,301.),(61.,y,307.),(83.,y,313.)],2.42,HOSE,5)
        box((-311.,y,295.),(16.,21.,17.),TRIM,2.1)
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
        for t in S:handle((-2.61,t*46.76,-16.),(-2.61,t*46.76,16.),-X,3.8,.91,SPRING)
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
            panel((4.29,.0,79.),-Y*19.,Z*11.,MARK.uv('jship')*.73,X)
            edge([(8.,17.,54.),(9.71,11.,40.),(9.4,.0,31.),(8.7,-9.,17.),
                  (11.41,-18.,6.)],2.01,WEB,6)
            box((11.67,-12.,14.),(4.21,6.83,6.13),TRIM,1.01)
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

def cabin():
    console()
    gatebase()
    communication()
    chartstation()
    interior()
if __name__=='__main__':build()
