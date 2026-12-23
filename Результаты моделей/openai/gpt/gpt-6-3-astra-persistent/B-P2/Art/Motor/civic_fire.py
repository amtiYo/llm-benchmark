"""Island rescue apparatus with a crew cab, shutters, hose reel and ladders."""
from civic_heavy import *

FIREHOSE=paint('99392c',.68,.04,0,.94,'cloth')
OCHRE=paint('b69457',.68,.06,0,.89,'cloth')
VALVE=paint('74211c',.57,.26,0,.87)
FROST=paint('989d9a',.51,.49,0,.68,'locker')
TAPE=WHITE.uv('reflect').m(rough=.41,metal=.12,detail=.72)*.89
BARLEY=paint('cebc83',.57,.19,0,.83)
TWIST=paint('676a66',.69,.2,0,.94,'beltline')
def flash(c,p,n,w=15,h=7,col=EMERGENCY):
    n=V(n);u=n.cross(Z)
    with frame(p,axes=(u,n,Z)):
        if c.full:box(O,(w+2.7,4.2,h+2.3),SKIRT,1.03)
        panel(Y*2.39,X*w,Z*h,col,Y)
        if c.full:
            for s in S:panel(Y*2.43+X*w*.241*s,X*w*.36,Z*h*.71,col*1.24,Y)
def fire_face(c,h):
    screen=lambda u,t:h.face(1,u,t)
    raised=lambda u,t:h.face(1,u,t,1.57)
    pane(c,screen,X,CRACKED if c.hurt else WINDOW,c.paint,c.burnt,(.034,.966,.095,.792))
    patch(raised,grid(.089,.911,8 if c.full else 3),[.819,.967],c.trim,X)
    patch(lambda u,t:h.face(1,u,t,2.1),grid(.338,.662,5 if c.full else 2),[.822,.964],
          WHITE.uv('rescue')*.93 if not c.burnt else c.trim,X,
          lambda u,t:(1.-(u-.338)/.324,1.-(t-.822)/.142))
    # Sun shield, lock levers and three windshield wipers.
    if c.full:
        patch(lambda u,t:h.face(1,u,t,2.94),grid(.033,.967,9),[.787,.814],PLASTIC,X)
        if not c.burnt:
            F=lambda u,t:h.face(1,u,t,2.67)
            for i,u in enumerate((.157,.461,.739)):
                a=F(u,.097);b=F(u+.106,.193)
                bar(a,b,1.66,1.46,SKIRT)
                bar(b,F(u+.147,.371),1.41,1.22,PLASTIC)
                seam([F(u+.072,.116),b,F(u+.19,.551)],1.74,OBSIDIAN)
                cylinder(a-X*2.,a+X*1.23,1.98,SKIRT,8)
            label(F(.853,.181),-Y*11,Z*11,'permit',WHITE*.87,n=X)
    patch(raised,grid(.041,.959,10),[.067,.09],SKIRT,X)
    # Large service grille, bright trim and recessed blue strobes.
    fn=lambda u,t:c.front(1,u,t,1.72)
    louver(c,fn,X,-.552,.552,.516,.952,5,silver=False)
    truck_lamps(c,RESP if not c.burnt else c.trim)
    front_strip(c,1,-.974,.974,.954,.988,c.trim,2.11,12)
    front_strip(c,1,-.489,.489,.071,.129,SKIRT,4.49,8)
    for s in S:
        plate=lambda u,t:c.front(1,u*s,t,2.18)
        stamp_panel(plate,bevel_outline(.619,.926,.551,.864,.033,.062),X,c.trim,SKIRT,.061)
        flash(c,plate(.774,.705),X,22.,11.,EMERGENCY*1.31)
        patch(lambda u,t:c.front(1,s*u,t,2.4),[.623,.919],[.866,.931],HIGHVIS,X)
        flash(c,raised(.5+.434*s,.891),X,10.,8.,GLOWWHITE)
        if c.full:
            q=c.front(1,.423*s,.369,5.1)
            box(q,(5.,13.,8.42),ROUGH,1.13)
            torus(q+X*3.,Y,4.36,1.22,DARKSTEEL,10,5,ref=X)
            bar(plate(.558,.683),plate(.583,.881),2.71,2.7,SATIN)
    if c.full:
        front_strip(c,1,-.42,.42,.728,.759,ALLOY,3.8,7)
        badge(c.front(1,0.,.757,4.42),X,14.4)

def crew_cab(c,h,s):
    n=Y*s
    # Rear crew window, B pillar and main driver window.
    spans=[(89,'pillar'),(193,'crew'),(211,'pillar'),(345,'driver'),
           (350,'divider'),(368,'quarter'),(c.x,'pillar')]
    a=h.a
    for b,typ in spans:
        if typ in ('pillar','divider'):
            h.close(s,a,b,c.paint if typ=='pillar' else PLASTIC)
        elif typ=='quarter' and not c.full:
            h.close(s,a,b,c.paint)
        else:
            missing=c.burnt or c.hurt and ((s<0 and typ=='driver') or (s>0 and typ=='crew'))
            color=CRACKED if c.hurt else (WINDOW*.79 if typ=='crew' else WINDOW)
            h.glass(s,a,b,color,missing,.142 if typ=='crew' else .102,.789,c.paint)
        a=b
    h.ledge(s,.822,c.paint)
    # Long stripe above the steps and grille.
    middle=lambda x,t:c.sidepoint(x,t,s,1.66)
    upper=lambda x,t:h.side(s,x,t,1.24)
    patch(middle,grid(82.,362.,9 if c.full else 5),[.856,.978],c.trim,n)
    patch(middle,grid(80.,361.,9 if c.full else 5),[.799,.839],HIGHVIS,n)
    for x in (102.,227.):
        door_handle(c,x,124,s)
    # Bright pressed steps at the front and below the rear crew doors.
    for x,w in ((123.,76.),(326.,71.)):
        for i in range(2 if c.full else 1):
            p=V(x,(c.y-4.)*s,27.+21.*i)
            box(p,(w,16.,8.6),SKIRT,1.51 if c.full else 0)
            panel(p+n*8.14,X*(w-5),Z*5.2,WALK,n)
            if c.full:panel(p+Z*4.44,X*(w-4),Y*13,WALK,Z)
        p=V(x,(c.y-4.)*s,63.)
        box(p,(w,14.,8.6),c.trim,1.67 if c.full else 0)
    # Door crest and station identifier.
    if not c.burnt:
        patch(lambda x,t:c.sidepoint(x,t,s,2.47),[286.,305.,331.],[.412,.592,.802],WHITE.uv('squad')*.91,n,
              lambda x,t:((x-286.)/45. if s>0 else 1.-(x-286.)/45.,1.-(t-.412)/.39))
        patch(lambda x,t:c.sidepoint(x,t,s,2.18),[88.,168.],[.426,.698],WHITE.uv('rescue')*.92,n,
              lambda x,t:((x-88.)/80. if s>0 else 1.-(x-88.)/80.,1.-(t-.426)/.272))
    if c.full:
        for x in (81.,201.,357.):
            seam([upper(x,t) for t in (0.,.31,.61,.834)],1.21,OBSIDIAN,n)
        for x in (81.,357.):
            seam([middle(x,t) for t in (.114,.387,.61,.862,1.)],1.09,OBSIDIAN,n)
        seam([middle(x,t) for x,t in ((201.,1.),(200.,.918),(186.,.779),(173.,.574),(166.,.388),(161.,.118))],1.17,OBSIDIAN,n)
        for x in (81.,201.):
            p=upper(x,.526)
            q=middle(x,.797)
            v=n*4.61
            bar(q+v,p+v,2.83,2.61,ALLOY)
            for pt in (p,q):box(pt+n*2.23,(5.72,6.21,5.47),SKIRT,1.17)
        patch(upper,[94.,187.],[.663,.692],GASKET,n)
        patch(upper,[145.,148.],[.668,.777],SKIRT,n)
        patch(upper,[298.,301.],[.113,.77],PLASTIC,n)
        strobe(c,middle(275.,.752),s)
        patch(upper,[91.,186.],[.03,.049],c.trim,n)
        panel(upper(242,.177),X*s*16.76,Z*8.1,WHITE.uv('park'),n)
        if c.variant==2:
            for i in range(4):angular_dark(middle(143+i*8,.728-i*.046),n,rnd(1.7,2.8))
    bus_mirror(c,h.side(s,c.x-41,.747,1.3),s,.916)

def valves(c,p,n):
    # Recessed pressure controls under the stepped lid.
    n=V(n);u=n.cross(Z)
    with frame(p,axes=(u,n,Z)):
        if c.full:box(O,(63.,9.,97.),SKIRT,3.13)
        panel(Y*4.61,X*59.7,Z*93.1,WHITE.uv('pump')*.94,Y)
        if c.full:
            for s in S:
                q=V(14.1*s,5.7,-32.1)
                cylinder(q-Y,q+Y*4.1,7.53,DARKSTEEL,12,8.42)
                torus(q+Y*4.21,Y,7.94,.76,SATIN,10,3,ref=X)
                disk(q+Y*4.37,Y,6.6,OBSIDIAN,11,ref=X)
                for i in range(3):
                    a=V(s*8.71,6.,-5.-6.7*i)
                    box(a,(9.,3.,3.1),VALVE if i==1 else ROUGH)
                p=V(14.07*s,5.7,17.4)
                torus(p,Y,12.,1.08,SATIN,11,3,ref=X)
            box((.0,6.,44.),(55.,6.5,4.7),DULL,.73)
            box((.0,7.,-45.),(58.,5.3,4.8),ROUGH,.72)

def coupling(c,p,n,r=8.):
    n=V(n);u=n.cross(Z)
    if not c.full:
        disk(V(p)+n*3.1,n,r,ROUGH,7,ref=u)
        return
    with frame(p,axes=(u,n,Z)):
        cylinder(-Y*2.4,Y*4.1,r,ROUGH,11 if c.full else 6)
        cylinder(Y*4.1,Y*5.5,r*1.13,ALLOY,11 if c.full else 6)
        disk(Y*5.66,Y,r*.81,GASKET,11 if c.full else 6,ref=X)
        if c.full:
            torus(Y*5.7,Y,r*.86,r*.063,SATIN,10,3,ref=X)
            for s in S:
                box((r*s,4.7,0.),(3.88,5.11,4.22),DULL)
            bar((.0,5.8,-r*.91),(.0,5.7,r*.91),1.6,1.13,DARKSTEEL)
def reel(c,p,n,r=34.):
    n=V(n);u=n.cross(Z)
    if not c.full:
        disk(V(p)+n*4.4,n,r,VALVE,9,ref=u)
        disk(V(p)+n*5.3,n,r*.33,ALLOY,6,ref=u)
        return
    with frame(p,axes=(u,n,Z)):
        cylinder(-Y*3,Y*5.4,r,VALVE,18 if c.full else 8)
        disk(Y*5.6,Y,r*.923,FIREHOSE,18 if c.full else 8,ref=X)
        if c.full:
            for i in range(4):torus(Y*5.7,Y,r*(.31+.176*i),r*.093,FIREHOSE,13,4,ref=X)
            for i in range(3):
                a=i*tau/3.
                p=V(.0,9.,.0);q=V(cos(a)*r,9.,sin(a)*r)
                bar(p,q,4.3,2.67,VALVE,up=Y)
            torus(Y*9.,Y,r*.94,1.54,VALVE,13,4,ref=X)
        cylinder(Y*5.2,Y*12.1,r*.246,ALLOY,10 if c.full else 6)
        disk(Y*12.27,Y,r*.159,PLASTIC,9,ref=X)
def locker(c,p,n,width,height,shut=1.):
    n=V(n);u=n.cross(Z)
    with frame(p,axes=(u,n,Z)):
        # Framed recess and horizontal roller shutter.
        low=height*.5-height*shut
        high=height*.5-5.
        if c.full:box(O,(width,5.7,height),ROUGH,1.46,omit=(2,))
        if shut!=1.:
            patch(lambda x,z:V(x,3.14,z),grid(-width*.482,width*.482,6 if c.full else 2),
                  grid(-height*.49,low+4.,5 if c.full else 2),OBSIDIAN,Y)
        if shut>.084:
            y=4.26 if c.full else 4.1
            cloth=(c.paint if c.burnt else FROST*1.24)
            patch(lambda x,z:V(x,y,z),grid(-width*.461,width*.461,5 if c.full else 2),
                  grid(low+4.,high,5 if c.full else 2),cloth,Y,lambda x,z:(x/width+.5,.5-z/height),
                  tint=lambda x,z:.91+.071*sin(z*.014)+.025*cos(x*.047))
            box((0.,4.7,low+4.4),(width-6.1,4.44,6.4),SATIN,.86 if c.full else 0)
            if c.full:
                box((.0,7.,low+8.81),(24.,4.64,7.6),SKIRT,.79)
                panel((.0,9.43,low+8.9),X*17.,Z*3.47,ALLOY,Y)
                bolt((.0,9.84,low+9.1),Y,1.22,PLASTIC,6)
        if c.full:
            for s in S:
                x=s*(width*.5-2.11)
                box((x,3.1,0.),(4.1,4.8,height+1),ALLOY,.71)
                for t in S:disk((x,5.72,t*(height*.5-8)),Y,.86,ROUGH,6,ref=X)
            box((0.,4.1,height*.5+1.66),(width+1.,6.1,4.61),ROUGH,.66)

def rescue_sides(c,s):
    n=Y*s
    # Tall tool compartments, shorter over the rear axle, and body supports.
    for i,(a,b,base) in enumerate(((-368,-251,70),(-240,-127,116),(-116,42,70))):
        x=.5*(a+b);w=b-a;h=234.-base
        exposed=(s==1 and i==2) or (s==-1 and c.variant==2 and i==0)
        depth=118.8
        pos=V(x,s*depth,234.-h*.5)
        locker(c,pos,n,w,h,.2 if exposed else 1.)
        if exposed:
            if i==2:
                p=V(x+22,s*(depth+5.9),141.)
                valves(c,p,n)
                reel(c,V(x-41,s*(depth+6.4),157.),n,24.3)
                for q in (-48.,-19.):coupling(c,V(x+q,s*(depth+6.3),99.),n,8.12)
                if c.full:
                    p=V(x+2,s*(depth+3.1),191.)
                    box(p,(145.,17.2,6.3),DULL,.87)
                    panel(p+Z*3.32,X*138.,Y*14.,WALK,Z)
            else:
                for j in range(4):
                    p=V(x,s*125.,92.+21*j)
                    box(p,(97.,7.,16.),FIREHOSE if j%2==1 else OCHRE,3.43 if c.full else 0)
                    if c.full:
                        panel(p+n*3.61,X*90.,Z*12.1,TWIST,n)
                        box(p-Z*9.1,(104.,11.1,3.2),DARKSTEEL,.59)
        if c.full:
            # Thin metal shutter reflectors, inspection stickers and sill lights.
            if not exposed:
                y=126.2 if c.full else 124.3
                p=V(x,s*y,base+13.8)
                panel(p,X*(w-18),Z*4.,HIGHVIS,n)
                if i==1 and not c.burnt:
                    pos=V(x,126.2*s,191.6)
                    panel(pos,X*s*82.,Z*26.,WHITE.uv('rescue')*.87,n)
            p=V(x,119.7*s,247.8)
            flash(c,p,n,44.,8.91,GLOWWHITE)
            for a0 in (a,b):
                box((a0,s*118.7,232.),(4.,9.,11.),DULL,.83)
        if i!=1:
            p=V(x,119.4*s,66.1)
            box(p,(w,13.,7.1),ROUGH,1.12 if c.full else 0)
            panel(p+n*6.67,X*(w-8),Z*4.43,WALK,n)
            if c.full:
                if i==2:panel(p+Z*3.63,X*(w-4.),Y*11.,WALK,Z)
                box((x,115.52*s,46.),(w-4.,11.,28.),c.paint,3.61)
                panel((x,121.4*s,47.),X*(w-14.),Z*9.86,TAPE,n)
            strobe(c,V(a+14,122.*s,43.),s)
    # Upper coaming, marker stripe and lights. A gap separates cab and tank.
    box((-159.,117.6*s,261.),(438.,6.6,11.6),c.trim,1.72 if c.full else 0)
    panel((-159.,121.2*s,261.),X*425.,Z*3.7,HIGHVIS,n)
    box((56.,118.3*s,160.),(11.,6.4,204.),c.trim,1.06 if c.full else 0)
    flash(c,(-366,119.8*s,245.),n,19.,10.,EMERGENCY*1.47)
    if c.full:
        # Hose-access rear step, mudguard and side rail.
        box((-247.,102.*s,36.4 if c.burnt else 26.),(3.11,32.,30.),SKIRT,.83)
        box((-184.,119.9*s,109.),(101.,4.,5.),ROUGH,.77)
        p=V(-374.,124.*s,133.)
        bar(p-Z*49,p+Z*71,3.8,3.8,ALLOY)
        for z in (-49.,71.):box(p+Z*z-n*3.,(6.,8.6,5.),SKIRT,.81)
        label(V(55.,122.4*s,104.),X*s*7,Z*13.4,'sticker',WHITE*.78,n=n)

def chevrons(c,x,y,width,base,height):
    for s in S:
        a=y+s*width*.5
        us=grid(.0,1.,5 if c.full else 2)
        patch(lambda u,t:V(x,mix(y,a,u),base+height*t),us,[0.,.51,1.],TAPE if not c.burnt else c.trim,-X)
def fire_tail(c):
    # The central bay can be rolled up, exposing the reel and intake valves.
    x=-c.x;open_door=c.variant!=1
    locker(c,(x-1.,0.,151.),-X,144.,166.,.193 if open_door else 1.)
    if open_door:
        reel(c,(x-6.1,-28.,155.),-X,35.9)
        valves(c,(x-6.1,34.,143.),-X)
        for y in (-49.,-21.):coupling(c,(x-7.,y,94.),-X,8.5)
        if c.full:
            p=V(x-8.6,0.,113.)
            box(p,(15.8,130.,5.3),DARKSTEEL,.94)
            panel(p+Z*2.83,X*14.,Y*129.,WALK,Z)
            for s in S:
                bar((x-8.,s*67.,118.),(x-8.,s*67.,203.),2.77,3.8,ALLOY)
                box((x-10.,s*41.,199.),(10.,34.,5.),GLOWWHITE,.76)
    # Diagonal warning strips across the high back and the step.
    chevrons(c,x-1.,0.,209.,238.,23.)
    bumper(c,-1,.026,.316,SKIRT,end=33,depth=5.1)
    chevrons(c,x-6.43,.0,176.,46.,16.)
    reg(c.plate,V(x-9.,36.,54.),-X,full=c.full)
    for s in S:
        p=V(x-2.,91.*s,117.)
        box(p,(7.,28.4,108.),SKIRT,2.52 if c.full else 0)
        for z,col in ((-38.,GLOWWHITE),(-14.,GLOWTAIL),(10.,GLOWAMBER),(34.,GLOWTAIL)):
            q=p+Z*z-X*4.44
            if c.full:
                cylinder(q+X*3.,q-X*.87,9.7,DARKSTEEL,11)
                disk(q-X*1.1,-X,8.6,col if not c.burnt else ROUGH,11,ref=Y)
            else:disk(q,-X,9.,col,8,ref=Y)
        p=V(x-2.,91.*s,218.)
        flash(c,p,-X,21.,14.,EMERGENCY*1.31)
        flash(c,p-Z*21,-X,21.,11.,GLOWWHITE)
        if c.full:
            box((x-3.1,s*109.,156.),(12.,6.1,178.),c.trim,1.6)
            strobe(c,V(x+22,119.*s,51.),s)
    # Narrow rear platform and the fold-up ladder.
    box((x-9.,0.,33.),(26.,204.,7.9),ROUGH,1.47 if c.full else 0)
    panel((x-11.4,0.,37.1),X*20.,Y*201.,WALK,Z)
    for y in (-106.,-78.):
        box((x-22.,y,165.),(4.3,4.4,220.),SATIN,.6 if c.full else 0)
        if c.full:
            for z in (63.,180.,264.):box((x-14.,y,z),(19.,5.7,5.3),DULL,.73)
    for i in range(8 if c.full else 5):
        h=62.+(27.1 if c.full else 46.3)*i
        box((x-22.,-92.,h),(5.,29.,3.8),ALLOY)
    if c.full:
        for i in range(4):
            q=V(x-4.1,-49.+i*28.,60.1)
            bolt(q,-X,1.31,ROUGH,7)
        p=V(x-4.,-57.,252.)
        label(p,Y*10,Z*17,'sticker',WHITE*.82,n=-X)

def rescue_roof(c,h):
    # Recessed load bed, ladder rollers and service walkway.
    panel((-159.,0.,267.6),X*434.,Y*220.,WALK,Z)
    for s in S:
        rail=V(-163.,s*110.,279.1)
        box(rail,(433.,3.8,4.1),SATIN,.74 if c.full else 0)
        for x in ((-364.,-171.,41.) if c.full else (-364.,41.)):
            box((x,s*110.,272.),(4.3,4.4,14.61),ROUGH)
        if c.full:
            for x in (-301.,-33.):
                box((x,s*59.,271.4),(9.,96.,7.6),SKIRT)
    ladder(c,(-164.,51.,278.6),386.,48.,15,True)
    if c.full and c.variant!=2:
        for x in (-342.,-161.,21.):
            cylinder((x,21.,277.),(x,84.,277.),3.83,DULL,7)
            for y in (16.,86.):box((x,y,278.1),(8.,5.1,19.4),ROUGH,.72)
    # Long suction tubes carried opposite the ladder tray.
    for y in (-83.,-59.):
        a=V(-354.,y,280.6);b=V(27.,y,280.6)
        cylinder(a,b,10.7,TWIST,11 if c.full else 6)
        if c.full:
            for x in (-334.,-274.,-121.,-13.):
                cylinder((x,y,280.6),(x+6.,y,280.6),11.1,FIREHOSE if x>-281 else ROUGH,10)
            for s,p in ((-1,a),(1,b)):
                cylinder(p,p+X*s*11.,11.4,SATIN,11)
                disk(p+X*s*11.16,X*s,8.7,OBSIDIAN,10,ref=Y)
    # Stowage bin and lifting straps.
    box((-122.,-17.,278.),(199.,42.,21.),ROUGH,2.91 if c.full else 0)
    box((-122.,-17.,289.),(201.,43.,4.),ALLOY,1.13 if c.full else 0)
    for x in (-194.,-42.):box((x,-17.,291.),(4.1,46.,2.3),SKIRT)
    # Crew cab vents, aerial, warning beacons, horns and the main lightbar.
    lightbar(c,(312.,0.,267.6),158.)
    if not c.burnt and c.full:
        for s in S:beacon(c,(-366.,s*93.,267.),EMERGENCY*1.53,.92)
    box((157.,0.,267.),(71.,86.,9.),SKIRT,2.1 if c.full else 0)
    box((157.,0.,271.9),(66.,82.,5.),c.trim,1.17 if c.full else 0)
    if c.full:
        for s in S:
            p=V(298.,s*91.,274.)
            cylinder(p-X*36.,p,2.8,DULL,7,3.61)
            cylinder(p,p+X*24.,3.72,SATIN,9,7.92)
            disk(p+X*24.21,X,6.82,OBSIDIAN,10,ref=Y)
            box(p-X*17-Z*4,(11.,8.,12.),SKIRT,.82)
        box((187.,-66.,267.),(9.8,9.4,6.3),ROUGH,1.28)
        cylinder((187.,-66.,269.),(174.,-66.,329.),1.34,SKIRT,7,.49)
        panel((157.,0.,274.56),X*54.,Y*68.,FROST,Z)

def rescue(c):
    # A separate crew cab leaves a visible joint ahead of the tank body.
    h=Upper(c,76.,260.9,19.4,2.,7.42,5.48)
    h.crown(c.paint);fire_face(c,h)
    patch(lambda u,t:h.face(-1,u,t),grid(.0,1.,6),[0.,.48,1.],c.paint,-X)
    box((67.,0.,164.),(20.,213.,169.),PLASTIC,5.7 if c.full else 0)
    box((-161.,0.,198.),(445.,233.,139.),c.paint,5.6 if c.full else 0,omit=(2,-2))
    for s in S:
        patch(lambda x,z:V(x,116.5*s,z),grid(-378.,56.,10 if c.full else 4),
              [132.,175.,214.,262.] if c.full else [129.,268.],c.paint,Y*s)
        crew_cab(c,h,s)
        rescue_sides(c,s)
    fire_tail(c);rescue_roof(c,h)
    if c.hurt:
        interior(c,79.,377.,136.,117.,260.,True)
        panel((79.,0.,178.),-Y*223.,Z*159.,PANEL,X)
        if c.full:
            box((86.,0.,231.),(11.,209.,13.),PLASTIC,2.6)
            for s in S:
                box((194.,s*89.,171.),(5.3,5.2,145.),ALLOY,.61)
                box((176.,s*71.,125.),(37.,53.,24.),PANEL,2.7)
