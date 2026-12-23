"""Skua pilot's station. Mechanical backups, flight display, HUD combiner,
side stick and throttle. All moving parts use the same Aviation.inl pivots."""
from wing_core import *
from wing_body import canopy,point,BOW

CASE=paint('242e31',.57,.14,.0,.87,'grit')
COAMING=paint('354142',.68,.04,.0,.86,'seal')
GASKET=paint('182022',.79,.02,.0,.91,'seal')
SWITCH=paint('606c67',.56,.18,.0,.83,'grit')
FRAME=paint('444f50',.58,.27,.0,.83,'grit')
PANEL1=paint('3b4548',.52,.23,.0,.78,'grit')
EDGE0=paint('172124',.68,.13,.0,.79)
KNOB=paint('4e5755',.55,.14,.0,.82,'seal')
FERRULE=paint('7c8079',.41,.51,.0,.81,'grit')
METAL0=paint('a7aaa0',.41,.54,.0,.71,'grit')
MARINE=paint('576660',.62,.16,.0,.88,'grit')
RCAP=paint('ab3d2c',.46,.17,.027,.69,'grit')
MCAP=paint('cca357',.49,.21,.019,.78,'grit')
LEGEND=paint('d9d4bf',.57,.06,.12,.68)
WARM=paint('ffb24c',.4,.09,1.51,.03)
GLOW=paint('adf3c3',.44,.05,1.49,.11)
FROST=paint('b9edec',.4,.05,1.41,.08)
DIM=paint('5ba495',.46,.06,.54,.27)
SHADELED=paint('537369',.47,.07,.29,.26)
BACKLIGHT=paint('f4fcf0',.41,.09,1.34,.14)
DIAL=paint('eaf2e6',.47,.08,.91,.14)
EDGEGLASS=paint('7b9d94',.24,.39,.11,.21)
GLASSLIGHT=paint('bbd3bf',.19,.41,.29,.07)
BLANK=paint('151d23',.58,.09,.16,.3)

def screw(p,r=.42,angle=0,large=False):
    with frame(p,X,angle):
        if large:
            cylinder((.0,.0,.0),(-r*.37,.0,.0),r*1.14,CASE,10)
            cylinder((-r*.27,.0,.0),(-r*.63,.0,.0),r,SWITCH,9,r*.89)
        face_x=-r*.631 if large else -.039
        stamp((face_x,.0,.0),-X,r*.86,FERRULE if large else METAL0,8)
        panel((face_x-.021,.0,.0),Y*r*.27,Z*r*1.35,GASKET,-X)
        if not large:panel((face_x-.032,.0,.0),Y*r*1.24,Z*r*.24,GASKET,-X)

def annulus(c,r,inner,tex,steps=44):
    for i in range(steps):
        a,b=i*tau/steps,(i+1)*tau/steps
        pts=[V(0.,q*cos(t),q*sin(t)) for q,t in ((inner,a),(r,a),(r,b),(inner,b))]
        coords=[(.5+.5*p.y/r,.5-.5*p.z/r)for p in pts]
        face([V(c)+p for p in pts],DIAL.uv(tex),-X,coords)

def dial_parts():
    m=start('Globe')
    rows=[];uv=[]
    for i in range(29):
        lat=pi*((i+.004)/28.008-.5)
        row=[];tex=[]
        for j in range(57):
            u=j/56.;a=tau*(u-.5)
            row.append(V(-cos(lat)*cos(a),cos(lat)*sin(a),sin(lat))*10.1)
            tex.append((u,.5-lat/pi))
        rows.append(row);uv.append(tex)
    patch(rows,uv,DIAL.uv('globe'),lambda i,j,p:p,True,lambda i,j,p:p)
    finish(m,0)
    m=start('Rose')
    disk((-.21,.0,.0),-X,8.35,BACKLIGHT.uv('rose'),38,ref=Y)
    finish(m,0)
    for short in (False,True):
        m=start('Short'if short else 'Needle')
        x=-.23 if short else -.38
        if short:
            poly=[(x,-.21,-.55),(x,-.23,1.76),(x,.0,2.77),(x,.23,1.76),(x,.21,-.55)]
            prism(poly,-X*.13,WARM)
        else:
            poly=[(x,-.18,-.97),(x,-.11,4.36),(x,.0,4.63),(x,.11,4.36),(x,.18,-.97)]
            prism(poly,-X*.09,FROST)
            cylinder((-.41,.0,.0),(-.67,.0,.0),.57,CASE,12,bv=.07)
            disk((-.682,.0,.0),-X,.34,SWITCH,10)
            panel((-.681,.0,.0),Y*.39,Z*.13,FERRULE,-X)
        finish(m,0)
    m=start('Tape')
    for s in S:
        p=V(.0,s*.412,.0)
        face([p,p+s*.62*Y+.32*Z,p+s*.62*Y-.32*Z],WARM,-X)
    panel(O,Y*.74,Z*.12,GLOW,-X)
    finish(m,0)

def knob(c,r,angle,mat=SWITCH,lum=False):
    with frame(c,X,angle):
        cylinder((.13,.0,.0),(-.36*r,.0,.0),r*1.23,GASKET,14)
        cylinder((-.34*r,.0,.0),(-1.68*r,.0,.0),r,mat,14,r*.94,bv=r*.18)
        for i in range(9):
            with frame(O,X,i*40.):
                box((-r,.0,r*.966),(r*.88,r*.22,r*.178),FRAME)
        disk((-r*1.71,.0,.0),-X,r*.813,KNOB,13)
        panel((-r*1.745,.0,r*.43),Y*.161*r,Z*.59*r,GLOW if lum else LEGEND,-X)

def backup(s):
    with frame((135.,41.*s,236.),Z,s*25.7),frame(O,Y,19.):
        box((6.22,0.,.0),(12.,13.61,14.4),CASE,1.12)
        # Keep the face at local X=0 and the dynamic needles just above it.
        ring((.36,.0,.0),X,6.53,5.17,1.61,FRAME,28)
        ring((-.31,.0,.0),X,5.89,5.21,.81,GASKET,30)
        disk((-.084,.0,.0),-X,5.23,DIAL.uv('speed'if s<0 else 'alt'),36,ref=Y)
        for i in range(4):
            with frame(O,X,45.+90.*i):
                screw((-.493,.0,6.14),.29,i*31,True)
        box((2.61,.0,-9.41),(8.33,13.43,5.99),FRAME,.73)
        knob((-1.87,s*3.47,-9.29),1.31,-s*31)
        panel((-1.602,-s*2.08,-9.13),Y*4.74,Z*2.27,LABEL.uv('tape'),-X)
LABEL=paint('f2f0de',.52,.06,.041,.72)

def attitude():
    with frame((151.8,.0,236.),Y,-PANEL):
        # The gimbal rotates inside a real circular aperture. The centre
        # of the sphere protrudes beyond the ring, like a mechanical ADI.
        ring((1.1,.0,.0),X,12.42,8.03,4.8,FRAME,36)
        ring((-1.32,.0,.0),X,11.31,7.64,.77,CASE,36)
        ring((-1.61,.0,.0),X,10.96,10.49,.38,SWITCH,36)
        ring((-1.68,.0,.0),X,8.21,7.59,.48,GASKET,36)
        annulus((-1.76,.0,.0),10.68,7.94,'adi')
        for s in S:
            for t in S:
                c=V(.79,s*9.41,t*8.81)
                box(c,(3.7,4.43,4.48),CASE,.73)
                screw(c-X*1.87,.55,36*s,True)
            knob((-1.32,s*8.6,-7.84),.91,s*23.)
            # Fixed aircraft symbol with two clipped wings.
            c=V(-4.84,3.8*s,.0)
            panel(c,Y*4.6,Z*.31,WARM,-X)
            panel(c-Y*2.16*s-Z*.44,Y*.31,Z*1.1,WARM,-X)
            panel((-4.88,s*6.37,.0),Y*.61,Z*.37,WARM,-X)
        disk((-4.85,.0,.0),-X,.31,WARM,8)
        box((.94,.0,-13.7),(6.31,23.61,7.38),PANEL1,.66)
        box((-2.18,.0,-13.93),(.84,20.87,5.66),GASKET,.32)
        label((-2.61,.0,-13.87),Y*20.17,Z*5.27,'warn',DIAL,n=-X,offset=.032)
        for s in S:
            for t in S:screw((-2.31,10.83*s,-13.89+t*1.8),.24)
        with frame((.0,.0,-23.6)):
            box((.0,.0,.0),(5.8,23.41,12.32),FRAME,.87)
            box((-2.79,.0,.0),(1.34,12.47,11.21),CASE,.41)
            label((-3.49,.0,.0),Y*11.74,Z*10.79,'aux',DIAL,n=-X,offset=.03)
            for s in S:
                knob((-2.91,8.71*s,.64),1.51,s*37.)
                for j in range(3):panel((-2.97,8.79*s,-2.36-j*.46),Y*2.19,Z*.128,LEGEND,-X)

def push(p,w,h,m=SWITCH,glow=None):
    with frame(p):
        box((.0,.0,.0),(1.14,w,h),GASKET,.23)
        box((-.48,.0,.0),(.71,w*.88,h*.79),m,.13)
        panel((-.855,.0,.0),Y*w*.46,Z*h*.094,glow or LEGEND,-X)
def display(s):
    with frame((147.,s*23.2,235.),Z,12.*s),frame(O,Y,-PANEL):
        box((5.61,.0,.0),(9.94,24.32,29.8),CAM,.82)
        box((.79,.0,.0),(1.21,23.01,28.19),CASE,.51)
        if s>0:
            box((.24,.0,.0),(.61,19.24,23.73),GASKET,.22)
            label((-.052,.0,.0),Y*18.5,Z*23.,'turbine',BACKLIGHT,n=-X,offset=.046)
        else:
            box((.24,.0,.0),(.61,20.16,20.31),GASKET,.22)
            label((-.052,.0,.0),Y*19.29,Z*19.53,'nav',BACKLIGHT,n=-X,offset=.046)
            # Fixed direction index and own-aircraft silhouette.
            face([(-.35,.0,7.48),(-.35,-.53,8.5),(-.35,.53,8.5)],WARM,-X)
            for t in S:
                panel((-.32,3.4*t,.0),Y*1.07,Z*.11,GLOW,-X)
                panel((-.32,.91*t,.02),Y*1.71,Z*.29,FROST,-X)
                panel((-.32,.43*t,-1.27),Y*.87,Z*.22,FROST,-X)
            panel((-.33,.0,.0),Y*.27,Z*3.67,FROST,-X)
            face([(-.33,.0,2.07),(-.33,-.177,1.31),(-.33,.177,1.31)],FROST,-X)
            for t in S:
                for i in range(4):
                    y=-6.66+i*4.42
                    panel((-.279,y,t*11.13),Y*3.32,Z*.43,DIM if i==1 else EDGE0,-X)
        # Raised switch rails surround the inset electronic glass.
        for t in S:
            with frame((-.34,11.06*t,.0)):
                box(O,(1.13,2.21,27.7),PANEL1,.35)
                for i in range(7):
                    push((-.7,.0,(i-3.)*3.14),1.81,2.32,KNOB,DIM if i==0 else None)
                for z in (-12.3,12.3):screw((-.99,.0,z),.38,s*42.,True)
            with frame((-.27,.0,13.1*t)):
                box(O,(1.11,20.43,2.71),FRAME,.33)
                for i in range(5):push((-.57,(i-2.)*3.55,.0),2.72,1.97,KNOB)
        box((1.64,.0,-20.4),(8.44,23.32,11.28),CASE,1.02)
        for t in (-1,1):
            box((-2.34,5.57*t,-20.27),(1.21,10.9,10.41),FRAME,.38)
            if t==s:
                label((-2.96,5.54*t,-20.28),Y*10.,Z*9.64,'touch',LABEL,n=-X,offset=.036)
            elif s<0:
                cylinder((-2.94,5.54*t,-20.28),(-3.76,5.54*t,-20.28),4.56,CASE,19)
                disk((-3.84,5.54*t,-20.28),-X,4.14,DIAL.uv('sd'),23,ref=Y)
                continue
            else:
                label((-2.96,5.54*t,-18.48),Y*9.36,Z*4.43,'tape',LABEL,n=-X,offset=.036)
            for i in (0,1,2):
                c=V(-3.01,5.47*t+3.01*(i-1.),-22.83)
                cylinder(c,c-X*1.36,.83,CASE,10)
                cylinder(c-X*1.34,c-X*2.69+Z*.66,.32,METAL0,8)
                cylinder(c-X*2.49+Z*.58,c-X*3.48+Z*.91,.441,MCAP if i==2 else SWITCH,8)
CAM=paint('394444',.67,.17,.0,.92,'seal')

def combiner():
    # Unfilled, double-edge combiner glass. The inner field is reserved for
    # camera-aligned targeting and flight symbology drawn by the game.
    points=[V(145.1,-13.7,252.3),V(145.1,13.7,252.3),V(152.6,16.3,270.8),
            V(154.7,13.4,277.4),V(154.7,-13.4,277.4),V(152.6,-16.3,270.8)]
    n=V(-1.,.0,.32).unit()
    pipe(points,.189,EDGEGLASS,6,loop=True)
    pipe([p+n*.34 for p in points],.092,GLASSLIGHT,5,loop=True)
    for s in S:
        p=V(144.7,s*13.7,252.61)
        q=V(147.1,s*14.51,257.7)
        bar(p-Z*2.,q,.97,1.12,COAMING,.21)
        bar(p-Y*s*.51,q-Y*s*.49,.36,.71,SWITCH,.13)
        with frame(p):
            box((.0,.0,-.36),(4.1,2.7,5.74),CASE,.52)
            cylinder((.0,-2.11,.84),(.0,2.11,.84),1.41,FRAME,12)
            cap((.0,-s*2.17,.84),-s*Y,.81,METAL0)
            screw((-2.07,.0,.0),.41,19.*s,True)
            panel((-2.12,.0,-1.41),Y*.53,Z*.31,DIM,-X)
        # Inner edge registration marks stay clear of centre.
        for j in (0,1):
            c=V(150.+j*3.5,(15.+j*.22)*s,262.87+10.9*j)
            panel(c,Y*1.31,Z*.103,DIM,-X)
    with frame((148.9,.0,249.9)):
        box((5.4,.0,-.17),(20.3,28.,7.14),COAMING,1.18)
        box((5.51,.0,3.32),(14.,20.,1.4),FRAME,.58)
        panel((5.1,.0,4.08),Y*16.8,X*10.41,IR,Z)
        box((-4.06,.0,.0),(2.81,23.61,4.24),FRAME,.55)
        label((-5.52,-6.49,-.13),Y*7.61,Z*3.07,'tape',LABEL,n=-X,offset=.04)
        for y in (-10.9,10.9):screw((-5.49,y,.0),.36,27.,True)
        for i in range(4):push((-5.31,1.17+i*2.42,.0),1.86,1.84,SWITCH,DIM if i%2 else FROST)

def brow():
    # Raised glareshield. An inner liner masks the far side of the nose.
    box((177.,.0,210.),(45.,95.,65.3),CASE,4.1)
    box((191.,.0,222.),(29.,81.,28.),GASKET,3.)
    box((163.,.0,189.),(39.,92.,51.),GASKET,3.)
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            bar((177.,32.,243.),(141.,44.,240.),14.,5.74,COAMING,1.32)
            bar((157.,8.,249.),(143.,35.,250.),12.7,5.,COAMING,1.31)
            bar((152.,36.,236.),(144.,53.,220.),14.,25.,CASE,1.23)
            # Cushion over the display stack.
            with frame((149.,24.,253.4),Z,12.):
                box((5.,.0,-1.),(21.,24.1,4.47),COAMING,.81)
                box((-4.91,.0,-.13),(3.1,23.44,2.82),GASKET,.83)
                for i in range(4):
                    c=V(-6.51,-8.12+i*5.42,.0)
                    box(c,(.79,4.46,1.66),SWITCH,.12)
                    panel(c-X*.43,Y*3.43,Z*.54,SHADELED if i!=1 else FROST,-X)
            with frame((138.,42.,245.15),Z,24.):
                box((4.7,.0,.0),(17.,14.1,3.46),COAMING,.81)
                box((-3.27,.0,.0),(2.81,13.,2.74),GASKET,.61)
                label((-4.77,.0,.0),Y*10.34,Z*1.67,'master'if s<0 else 'servo',LABEL,n=-X,offset=.031)
            # Padded rail and a thin exposed wire beside the windshield.
            pipe([(146.,14.,253.),(145.,26.,253.),(143.,34.,251.),
                  (138.,40.,248.),(133.,47.,246.),(131.,49.,238.),(129.,49.,217.)],1.43,GASKET,8)
            pipe([(151.,17.,254.),(148.,26.,254.),(145.,34.,251.4),
                  (140.,42.,246.),(134.,49.,244.),(131.,51.,225.)],.43,FRAME,6)
            # Wraparound outer dash and side console.
            box((143.,47.,205.),(22.,16.,39.),CASE,2.)
            box((82.,44.,191.),(101.,17.3,23.1),PANEL1,1.39)
            box((77.,42.,203.),(92.,15.4,3.11),FRAME,.69)
            for i in range(4):
                x=50.+12.*i
                box((x,42.,204.4),(10.1,13.3,1.17),CASE,.41)
                label((x,42.,205.13),Y*12.,X*9.,'touch',LABEL,n=Z,offset=.033)
                for y in (38.,42.,46.):
                    p=V(x-2.6,y,205.23)
                    cylinder(p,p+Z*2.41,.81,EDGE0,9)
                    cap(p+Z*2.41,Z,.46,METAL0,False)
            box((106.,44.,191.),(39.,17.,26.),COAMING,.71)
            box((139.,39.,146.),(21.,18.,77.),GASKET,1.68)
            # Sidewall, ducting and short grab handle below the instrument hood.
            side=[(21.,49.,138.),(159.,49.,138.),(171.,49.,239.),
                  (141.,49.,241.),(111.,49.,214.),(64.,49.,200.),(21.,49.,198.)]
            prism(side,Y*3.1,CASE)
            pipe([(21.,49.,198.),(64.,49.,200.),(111.,49.,214.),
                  (141.,49.,241.),(161.,49.,241.)],1.61,GASKET,8)
            box((134.,48.9,216.),(17.31,5.,24.),PANEL1,.67)
            panel((134.,46.31,216.),X*13.9,Z*21.2,VENT,-Y)
            handle((108.,48.,208.),(124.,48.,221.),-Y,3.8,.93,MARINE,7)
            bar((117.,48.,210.),(147.,48.,227.),2.66,1.55,GASKET,.44)
            box((119.,48.1,203.),(9.27,3.,6.76),FRAME,.48)
            panel((119.,46.31,203.),X*7.61,Z*4.41,MARK.uv('stripe'),-Y)
    box((93.,0.,136.),(151.,84.,6.),GASKET,.9)
    box((116.,.0,169.),(53.,23.,41.),CASE,3.)
    box((37.,.0,207.),(14.,42.,69.),BAG,3.74)

def bow():
    # The forward hoop and internal handles frame the outside scene.
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            angles=[i*4. for i in range(23)]
            line=[canopy(BOW,a,-1.41)-X*2.43 for a in angles]
            pipe(line,.74,FRAME,8)
            pipe([canopy(BOW,a,.12)-X*2.89 for a in angles],.56,GASKET,7)
            pipe([canopy(BOW,a,-1.03)-X*.95 for a in angles],2.08,CASE,8)
            for i,a in enumerate((6.,14.,23.,32.,42.,52.,63.,74.)):
                p=canopy(BOW,a,-.31)-X*3.43
                screw(p,.53,i*17.,True)
            with frame(canopy(BOW,40.,-.62)-X*2.1,X,-17.):
                box((-.51,.0,.0),(4.,3.8,11.6),FRAME,.93)
                box((-2.38,.0,.0),(1.48,2.91,9.78),GASKET,.47)
                for t in S:screw((-3.16,.0,3.92*t),.41,23.*t)
                for k in range(4):
                    z=k*1.36-2.16
                    box((-3.11,.0,z),(.64,1.98,.97),PANEL1,.13)
                    panel((-3.47,.0,z),Y*1.31,Z*.34,(DIM,GLOW,DIM,WARM)[k if s>0 else 3-k],-X)
            p=canopy(BOW,50.,-1.11)
            q=canopy(BOW,58.,-1.17)
            handle(p,q,-X,3.69,.67,SWITCH,7)

def control(right):
    m=start('Stick' if right else 'Lever')
    h=34. if right else 29.
    s=1 if right else -1
    cylinder((0.,0.,-7.),(0.,.0,5.),4.57,CASE,13,bv=.51)
    for i in range(4):
        z=i*2.01
        cylinder((0.,.0,z),(0.,.0,z+2.28),4.3-.59*i,TREAD,14,3.92-.53*i,bv=.41)
    cylinder((.0,.0,6.),(.0,.0,h-4.),1.79,FRAME,11)
    cylinder((.0,.0,7.),(.0,.0,h-11.),2.24,CASE,11,bv=.23)
    for i in range(2):
        cylinder((.0,.0,h-15.+i*2),(.0,.0,h-14.+i*2),2.41,FERRULE,12)
    with frame((.0,.0,h),Z,-13. if right else 12.):
        cylinder((.0,.0,-6.81),(.0,.0,6.64),1.71,PANEL1,13)
        cylinder((.0,.0,-5.51),(.0,.0,5.62),2.04,GASKET,16,bv=.27)
        for i in range(6):
            z=-4.57+i*1.71
            cylinder(Z*z,Z*(z+.39),2.084,TREAD,12,cap=False)
        for t in S:cylinder(Z*(5.2*t),Z*(6.09*t),2.31,CASE,14,bv=.16)
        with frame((-.34,.0,6.47),Z,16.*s):
            box(O,(5.37,5.81,3.66),PANEL1,.74)
            box((.0,.0,.84),(5.67,6.08,2.65),CASE,.72)
            box((-.14,.0,1.89),(5.17,5.47,1.37),FRAME,.37)
            if right:
                cylinder((-1.,-.93,2.56),(-1.,-.93,2.94),1.17,GASKET,11)
                cylinder((-1.,-.93,2.91),(-1.,-.93,3.47),.91,RCAP,12,bv=.11)
                box((-.71,1.08,2.84),(2.49,.29,1.33),COAMING,.11)
                cylinder((.83,1.64,2.43),(.83,1.64,3.28),.72,FERRULE,10)
                bar((2.,.0,-.31),(3.91,.0,-2.67),1.63,.88,CASE,.11)
                bar((3.91,.0,-2.67),(3.19,.0,-3.74),1.63,.88,CASE,.11)
            else:
                cylinder((-.36,.0,2.43),(-.36,.0,3.51),1.64,KNOB,12,bv=.24)
                for i in range(4):
                    with frame((-.36,.0,3.58),Z,i*90):
                        box((.83,.0,.0),(1.01,.31,.16),COAMING,.067)
                disk((-.36,.0,3.614),Z,.41,SWITCH,9)
            cylinder((-2.76,-.81*s,.41),(-3.43,-.81*s,.41),1.16,EDGE0,12,bv=.16)
            disk((-3.47,-.81*s,.41),-X,.94,KNOB if right else MCAP,11)
            box((-2.96,1.12*s,.46),(1.36,1.31,2.04),GASKET,.22)
            for i in range(4):box((-3.67,1.12*s,i*.37-.13),(.19,1.14,.167),SWITCH,.045)
            for i in S:screw((-2.76,1.9*i,-.41),.21,11.*i)
    finish(m,24,7.,.41)
def build():
    dial_parts();control(True);control(False)
    m=start('Pit',seed=198)
    attitude();combiner();brow();bow()
    for s in S:display(s);backup(s)
    correct(m)
    finish(m,32,14.,.41)
if __name__=='__main__':build()
