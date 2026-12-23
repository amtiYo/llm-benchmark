"""Island couriers and power maintenance vans with tall, ribbed bodywork."""
from civic_light import *

SEALED=paint('2d3333',.53,.22,0,.81,'rubstrip')
BLUEGREY=paint('475965',.46,.21,0,.72,'lacquer')
CABLIGHT=paint('b9ad84',.41,.2,0,.61)
HONEY=WHITE.uv('matrix')*.78
EMERGENCY=paint('265b84',.31,.16,0,.32,'clearcap')
SHELTER=paint('d5d4cb',.54,.18,0,.63,'lacquer')
HIGHVIS=paint('dad470',.45,.14,0,.74,'lacquer')

def lightbar(c,p,w=134):
    with frame(p):
        half=w*.5
        box((0.,0.,3.4),(27.,w,6.1),SKIRT,2.4 if c.full else 0)
        box((0.,0.,10.),(22.,w*.39,9.3),ALLOY,2.1 if c.full else 0)
        for s in S:
            p=V(0.,w*.35*s,10.)
            box(p,(24.,w*.29,10.6),EMERGENCY,2.57 if c.full else 0)
            box((.0,w*.32*s,-.6),(14.,7.,6.8),SKIRT,.91 if c.full else 0)
            if c.full:
                for t in S:
                    for j in S:
                        lens=p+V(t*12.23,w*.064*j,0)
                        panel(lens,Y*(w*.113),Z*5.8,EMERGENCY*1.72,X*t)
                    panel((11.3*t,0,10),Y*(w*.34),Z*6.37,HONEY,X*t)
                box((0,s*(half-.51),9.9),(16.,2.,8.4),EMERGENCY*.69,1.)
                panel((0,s*(half+.68),9.9),X*11.9,Z*5.1,EMERGENCY*1.55,Y*s)

def ambulance(c,cab):
    lightbar(c,(116,0,252.5),142.)
    # Raised medical ventilation cassette, extraction cap and radio aerials.
    box((-65,0,255.7),(109,104,11.6),c.trim,4.3 if c.full else 0)
    box((-68,0,263.2),(103,96,12.),c.paint,5.6 if c.full else 0)
    cylinder((-197,0,253),(-197,0,265),17.6,c.trim,16 if c.full else 8)
    if c.full:
        for x in (-91.,-48.):
            disk(V(x,0,269.43),Z,18.3,HONEY,16,ref=X)
            for h in range(5):
                q=pi*h/5.
                a=V(cos(q),sin(q),0)*17.9
                p=V(x,0,269.76)
                bar(p-a,p+a,1.31,1.11,SKIRT)
            disk(V(x,0,270.47),Z,5.46,ROUGH,11,ref=X)
        cylinder((-197,0,264),(-197,0,267),19.6,c.paint,16)
        torus((-197,0,264),Z,18.1,.94,SKIRT,18,4,ref=X)
        for s in S:
            p=V(58,s*61,250.7)
            box(p,(11,8,7),PLASTIC,1.4)
            cylinder(p,p+V(-16,0,55 if s<0 else 31),1.,SKIRT,6,.47)
    for s in S:
        n=Y*s
        seq=grid(-270.,21.,10 if c.full else 5)
        for lo,hi,col in ((.786,.918,SHELTER),(.761,.804,HIGHVIS)):
            patch(lambda x,t:c.sidepoint(x,t,s,2.1),seq,[lo,hi],col,n)
            patch(lambda x,t:c.sidepoint(x,t,s,1.86),[31,53,95,141],[lo,hi],col,n)
        # A small secondary insignia on each cab door.
        uv=lambda u,t:((.52*u if s>0 else .52*(1.-u)),1.-t)
        patch(lambda u,t:c.side(66+39*u,53+46*t,s,1.14),[0.,.5,1.],[0.,.46,1.],
              WHITE.uv('responder'),n,uv)
        p=c.sidepoint(-246,.405,s,1.5)
        panel(p,X*44,Z*18,POLY.uv('reflect'),n)
        # Rear warning pattern rises toward the centre seam.
        near=lambda u,t:c.front(-1,s*u,t,2.36)
        high=lambda u,t:cab.screen(-1,.5+u*.5*s,t,2.74)
        uv=lambda u,t:((u-.041)/.72,1.-(t-.631)/.324)
        patch(near,grid(.041,.749,5),[.631,.778,.955],POLY.uv('reflect'),-X,uv)
        patch(lambda u,t:cab.screen(-1,.5+.5*u*s,t,2.02),[.23,.51,.73],[.689,.747],HIGHVIS,-X)
        patch(high,grid(.166,.736,4),[.108,.321,.623],WHITE.uv('responder'),-X,
              lambda u,t:((u-.166)/.57*.53,1.-(t-.108)/.515))
        p=high(.687,.923)
        box(p,(8.,29.,11.4),PLASTIC,2.4 if c.full else 0)
        panel(p-X*4.11,Y*25.1,Z*8.74,EMERGENCY*1.53,-X)
        light=c.front(1,.53*s,.469,3.8)
        box(light,(7.,18.,7.1),SKIRT,1.8 if c.full else 0)
        panel(light+X*3.86,Y*15.3,Z*4.6,EMERGENCY*1.43,X)
        if c.full:
            for x in (-231,-124,-16):
                pos=mix(c.upper(x,s),cab.roof(x,s),.894)+n*2.7
                box(pos,(18.,4.7,7.),SKIRT,1.87)
                panel(pos+n*2.43,X*16,Z*5.5,GLOWWHITE,n)
            for x in (-74,-19):
                q=V(x,s*46.9,262.1)
                panel(q+n*1.6,X*33,Z*6,HONEY,n)

def workmirror(c,p,s,scale=1.):
    with frame(p,axes=(X,Y*s,Z)):
        a=V(3,0,-12);b=V(-4,scale*23,-6)
        box((0,0,-4),(13,6.7,27),PLASTIC,2.4 if c.full else 0)
        bar(a,b,6.2,5.2,SKIRT,.91 if c.full else 0)
        if c.burnt and s<0:return
        with frame(b,X,-47 if c.hurt and s<0 else -5):
            box((0,0,9),(12.3,17.1*scale,35*scale),PLASTIC,4.7 if c.full else 0)
            if c.full:
                panel((-6.18,0,14),Y*14*scale,Z*20.8*scale,REFLECT*.79,-X)
                panel((-6.21,0,-3),Y*14.1*scale,Z*8.46*scale,REFLECT,-X)
                box((5.9,0,3),(1.6,14.4*scale,4.6),ROUGH,.58)
                panel((6.83,0,3),Y*12.7*scale,Z*2.7,GLOWAMBER,X)
                seam([(-2,0,22),(-4,-scale*12,18),(-4,-scale*23,17)],3.7,PLASTIC)

def ladder(c,p,length,width=45,steps=12,industrial=False):
    """Telescoping aluminium ladder on a crossbar carrier."""
    with frame(p):
        for j in range(2 if c.full else 1):
            z=j*4.54;r=width*.5-j*4
            ln=length-j*29
            mat=ALLOY if j==0 else DULL
            for s in S:
                box((0,s*r,z),(ln,3.8,6.6),mat,.67 if c.full else 0)
                if c.full:
                    box((0,s*(r+2),z),(ln-6,.36,2.76),ROUGH)
                    for t in S:box((t*(ln*.5-2),s*r,z),(7.7,4.1,7.1),REDSTRAP,.83)
            n=steps if c.full else (steps+1)//2
            for x in grid(-ln*.5+14,ln*.5-14,n-1):
                box((x,0,z),(3.3,r*2,3.2),ALLOY)
            if industrial and j==1:
                for s in S:box((0,s*(r-5),z+5),(ln-32,3.6,4.2),SATIN)
        for q in S:
            x=q*length*.263
            box((x,0,8.48),(4.1,width+5.1,1.3),REDSTRAP)
            for s in S:box((x,s*(width*.5+2.6),1.2),(4.1,1.4,15.2),REDSTRAP)

def beacon(c,p,col=AMBER,size=1.):
    with frame(p):
        n=14 if c.full else 8
        cylinder(O,Z*4,11.8*size,SKIRT,n,9.3*size)
        cylinder(Z*4,Z*15*size,8.51*size,col.m(rough=.33,metal=.12),n,7.4*size)
        if c.full:
            cylinder(Z*15*size,Z*16.8*size,7.42*size,col*.79,n,5.6*size)
            for z in [4.8,10.7]:torus(Z*z*size,Z,(9.1-z*.097)*size,.51,col*.63,14,4)
            for s in S:
                for t in S:bolt(V(6.6*s,6.6*t,3.63),Z,.93,SATIN,6)

def workrack(c,cab):
    for x in (-233,-117,21):
        z=262.
        box((x,0,z),(6,176,6.3),SATIN,1.31 if c.full else 0)
        for s in S:
            y=s*73.
            h=cab.roof(x,s*.89).z-2
            shape=(9.,8.,267.-h)
            box((x,y,.5*(267.+h)),shape,SKIRT,1.27 if c.full else 0)
            box((x,s*87.2,z+3.1),(8,5,12.9),SKIRT,1.12 if c.full else 0)
    ladder(c,(-109,30,268.),314,47,11)
    for s in range(2):
        v=V(-252,-51+s*11,270)
        cylinder(v,v+X*300,5.7,ALLOY,10 if c.full else 5)
        if c.full:
            cylinder(v-X*1.6,v+X*3,6.1,SKIRT,10)
            cylinder(v+X*297,v+X*303,6.1,STRAP,10)
    beacon(c,(86,-31,251.5),AMBER)
    if c.full:
        bar((53,-22,253),(37,-22,288),1.3,1.26,ROUGH)
        box((53,-22,254),(8,5,5),SKIRT,1.49)
def van_front(c,cab):
    cab.roofskin(5)
    fn=lambda u,t:cab.screen(1,u,t)
    n=V(.84,0,.55).unit()
    pane(c,fn,n,CRACKED if c.hurt else WINDOW,c.paint,c.burnt,(.038,.962,.038,.721))
    if c.full:
        F=lambda u,t:cab.screen(1,u,t,2.19)+Z*.48
        if not c.burnt:
            wiper(F,.12,.242,.566,.117)
            wiper(F,.495,.697,.917,.137,.018)
        patch(F,grid(.118,.883,8),[.764,.78],c.paint*.82,X)
        for s in S:
            for i in range(3):
                u=.5+s*(.194+i*.064)
                patch(F,[u,u+.035],[.798,.829],c.paint*.67,X)
        if not c.burnt:
            u=.871;t=.14
            p=F(u,t)
            label(p,-Y*8,n.cross(Y)*8,'permit',WHITE*.82,n=n)
    c.upper_deck(cab.e,c.x);cowl(c,cab)
    interior(c,31,cab.e,117,86,cab.sideh,False)
    if c.hurt:
        panel((36,0,138),-Y*167,Z*184,PANEL,X)
        panel((37,0,156),-Y*65,Z*49,OBSIDIAN,X)
        for y in range(-73,77,24):box((38,y,151),(3.,3.,139),SKIRT)
        if c.full:
            box((37,0,212),(9,158,9),PLASTIC,1.4)
            box((38,0,97),(9,155,11),SKIRT,1.4)
def livery(c):
    return 'courier' if c.variant==0 else ('utility' if c.utility else 'responder')
def van_flank(c,cab,s):
    n=Y*s
    # Pressed cargo side and rolled eaves, terminating at the cab pillar.
    def body(x,t,d=.0):
        q=(x+c.x)/(c.x+23)
        b=mix(cab.b,22,q)
        start=c.upper(x,s)
        return mix(start,cab.roof(b,s),t)+n*(2.33*sin(pi*t)+d)
    xs=c.marks(-c.x,23)+[-25,-114,-176,-265]
    xs.sort()
    ts=[0.,.041,.087,.33,.496,.676,.806,.84,.931,1.] if c.full else [0.,.413,.784,1.]
    patch(body,xs,ts,c.paint,n)
    if c.hurt:
        # A darkened inner return remains behind the buckled seam.
        patch(lambda u,t:body(u,t,-4.1)-Z*.47,[-c.x,-175,-42,24],[0.,.51,1.],INSIDE,n)
        patch(lambda x,t:body(x,t,-4.2)-Z*1.52,[-c.x,-252,-113,23],[.88,1.],PANEL,n)
    frame_skin=lambda x,v:body(x,v,1.07)
    def lip(x1,x2,lo,hi):
        points=bevel_outline(x1,x2,lo,hi,11,.078)
        for a,b in run(points):
            p=body(*a,.91);q=body(*b,.91)
            v=V(0.,-.7*s,-.6 if a[1]<.5 else .6)
            quad(p,q,q+v,p+v,c.paint*.71,n)
    if not c.hurt:
        seq=grid(-238,-105,6 if c.full else 3)
        def uv(x,t):
            f=(x-seq[0])/(seq[-1]-seq[0])
            return f if s>0 else 1.-f,1.-(t-.101)/.651
        patch(frame_skin,seq,[.101,.283,.557,.752],WHITE.uv(livery(c))*.913,n,uv)
    if c.full:
        lip(-266,-96,.044,.791);lip(-87,12,.044,.791)
        patch(lambda x,t:body(x,t,.72),xs,[.829,.847],c.paint*.69,n)
        patch(lambda x,t:body(x,t,.84),xs,[.913,.961],c.paint*1.09,n)
        patch(lambda x,t:body(x,t,1.16),xs,[.976,.994],ROUGH,n)
        if c.hurt:
            for i in range(6):
                p=body(-150+i*9,.403+sin(i*1.51)*.1,1.)
                angular_dark(p,n,rnd(1.71,3.06))
        if s>0:
            # Sliding panel rail, locking channel and recessed handle.
            seam([body(u,.824,1.49) for u in (-264,-225,-173,-95,7)],3.2,SKIRT,n)
            seam([body(u,.813,1.92) for u in (-263,-225,-173,-95,7)],1.13,DULL,n)
            for x in (-92,19):
                seam([body(x,t,1.26) for t in (0.,.32,.56,.839)],1.19,OBSIDIAN,n)
                seam([c.sidepoint(x,t,s,1.41)for t in (.091,.28,.59,.9,1.)],1.19,OBSIDIAN,n)
            seam([c.sidepoint(u,.091,s,1.4)for u in (-92,-49,-4,19)],1.18,OBSIDIAN,n)
            box(c.sidepoint(2,.771,s,2.14),(6.1,4.1,24.7),SKIRT,1.68)
            box(c.sidepoint(2,.768,s,5.72),(3.2,4.44,17.2),ROUGH,1.27)
        if s<0:
            ellipse(c.side(-113,95,s,1.),X*8.4,Z*8.4,SKIRT,12,n)
            ellipse(c.side(-113,95,s,1.21),X*7.9,Z*7.9,c.paint,12,n)
    # Continuous lower sill and self-coloured plastic rub strips.
    for a,b in ((-277,-221),(-127,136),(229,254)):
        uv=grid(a,b,5 if c.full else 2)
        patch(lambda x,v:c.sidepoint(x,v,s,1.54),uv,[.144,.219],SKIRT,n)
        if c.full:patch(lambda x,v:c.sidepoint(x,v,s,1.31),uv,[.02,.079],PLASTIC,n)
    patch(lambda x,v:c.sidepoint(x,v,s,1.16),grid(-276,18,8 if c.full else 4),[.788,.894],c.trim,n)
    for x in (-229,-93,99):
        h=c.sidepoint(x,.229,s,1.9)
        box(h,(10.6,1.89,4.5),SKIRT,.78 if c.full else 0)
        panel(h+n*1.04,X*8.82,Z*3.1,GLOWAMBER,n)
    # A short B pillar closes the cargo bulkhead. Separate quarter light in the A pillar.
    up=(23,22)
    for at,kind in [((39,37),'paint'),((174,119),'window'),((179,123),'seal'),
                    ((213,133),'quarter'),((cab.e,cab.d),'paint')]:
        fn=lambda u,t:cab.side(up,at,s,u,t)
        if kind in ('window','quarter'):
            gone=c.burnt or (c.hurt and s<0 and kind=='window')
            pane(c,fn,n,CRACKED if c.hurt else WINDOW,c.paint,gone,(.046,.956,.041,.707))
        else:
            patch(fn,[0.,1.],ts,c.paint if kind=='paint' else SKIRT,n)
        up=at
    workmirror(c,c.side(188,119,s,.84)+Z*12,s)
    door_handle(c,57,109,s)
    if not c.full:return
    angles=((31,131),(32,103),(31,38),(121,38),(134,52),(145,79),
            (169,92),(198,97),(214,106),(221,116))
    seam([c.side(x,z,s,1.24) for x,z in angles],1.04,OBSIDIAN,n)
    seam([cab.side((31,31),(217,131),s,0,t,.96) for t in (0,.26,.56,.71)],.84,OBSIDIAN,n)
    box((84,(c.y+.1)*s,21.),(90,8,7.8),SKIRT,2.1)
    panel((84,(c.y+1.)*s,25.1),X*86,Y*6,WHITE.uv('step'),Z)
    for x in c.axles:
        q=x-c.arch-5
        box((q,s*c.track,27 if c.burnt else 22),(3.6,25.,25.7),PLASTIC,.81)
def van_rear(c,cab):
    fn=lambda u,t:cab.screen(-1,u,t)
    F=lambda u,t:cab.screen(-1,u,t,1.17)
    near=lambda u,t:c.front(-1,u,t,1.04)
    patch(fn,grid(0.,1.,14 if c.full else 6),[0.,.178,.48,.774,.91,1.],c.paint,-X)
    if c.hurt:
        patch(lambda u,t:fn(u,t)+X*3.4,grid(0.,1.,6),[.0,.481,1.],INSIDE,-X)
    for s in S:
        lo,hi=(.112,.468) if s<0 else (.532,.888)
        if not c.hurt:
            stamp_panel(F,bevel_outline(lo,hi,.117,.679,.033,.055),-X,c.paint*.91,c.paint,.076)
            if s==1 and (c.variant!=1 or c.utility):
                patch(lambda u,t:cab.screen(-1,u,t,2.34),grid(.551,.868,4),[.174,.31,.52,.618],
                      WHITE.uv(livery(c))*.91,-X)
        else:
            stamp_panel(F,bevel_outline(lo,hi,.117,.679,.033,.055),-X,c.paint*.78,SKIRT,.061)
        if c.full:
            seam([F(.5+s*u,t) for u,t in ((.391,.0),(.392,.44),(.38,.738),(.359,.82),(.272,.841),(.0,.841))],1.1,OBSIDIAN,-X)
            seam([near(u*s,t) for u,t in ((.773,1.),(.777,.74),(.757,.303),(.0,.301))],1.03,OBSIDIAN,-X)
            for pos in (near(.793*s,.45),F(.5+.39*s,.59)):
                box(pos,(5.2,15,7),SKIRT,1.39)
                cylinder(pos-X*2.78-Z*5,pos-X*2.78+Z*5,1.81,ROUGH,7)
            patch(lambda u,t:cab.screen(-1,u,t,1.67),[.5+s*.413,.5+s*.473],[.046,.093],GLOWTAIL,-X)
    seam([near(0.,t) for t in (.3,.601,1.)]+[F(.5,t) for t in (.26,.561,.842)],1.21,OBSIDIAN,-X)
    if c.full:
        m=near(-.11,.694)
        box(m,(4.,6.,22.),SKIRT,1.64)
        box(m-X*2.1,(4.1,3.4,17.),ROUGH,1.37)
        stamp_panel(F,bevel_outline(.373,.627,.885,.934,.019,.016),-X,GLOWTAIL,OBSIDIAN,.173)
        left=near(-.446,.561)
        label(left-X*.46,Y*7,Z*14,'sticker',WHITE*.81,n=-X)
        p=near(.0,.14)
        box(p-X*2.5,(15.,124.,8),SKIRT,2.53)
        panel(p+V(-2.51,0,4.16),X*13,Y*117,WHITE.uv('step'),Z)
    tail(c)
def van(c):
    cab=Cabin(c,-c.x,-277.,144.,232.,88.1,242.6,2.8)
    van_front(c,cab)
    for s in S:van_flank(c,cab,s)
    van_rear(c,cab)
    nose(c)
    if c.variant==1:
        if c.utility:workrack(c,cab)
        else:ambulance(c,cab)
