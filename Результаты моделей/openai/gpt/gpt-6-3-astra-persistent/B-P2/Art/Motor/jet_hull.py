"""Wave-piercing aluminium hull, reinforced shoulders and deck structure."""
from jet_core import *

# X at deck edge, outer shoulder radius, sheer height, depth, cutwater overhang.
STATIONS=[(-595.,179.,104.,-51.,.0),(-539.,194.,105.,-63.,.0),
          (-352.,201.,107.,-74.,.0),(-104.,202.,107.,-74.,.0),(133.,200.,107.,-74.,.0),
          (259.,191.,108.,-71.,.0),(351.,174.,110.,-67.,.0),(438.,147.,112.,-61.,.4),
          (514.,109.,115.,-56.,2.8),(567.,68.,119.,-52.,11.1),
          (601.,33.,122.,-41.,21.),(620.,10.,124.,-31.,33.8),(627.,2.3,124.5,-21.,38.)]

def intervals(lo,hi):
    xs=[lo]+[a[0]for a in STATIONS if lo<a[0]<hi]+[hi]
    return zip(xs,xs[1:])
def profile(x):
    for a,b in zip(STATIONS,STATIONS[1:]):
        if x<=b[0]+.001:
            return [mix(q,t,sat((x-a[0])/(b[0]-a[0])))for q,t in zip(a[1:],b[1:])]
    return STATIONS[-1][1:]
def freeboard(x):return profile(x)[1]
def beam(x):return profile(x)[0]
def hullrow(x):
    r,h,low,lead=profile(x)
    return [V(x,.0,h),V(x,r*.925,h),V(x+lead*.106,r,h-14.),
            V(x+lead*.317,r,h-36.),V(x+lead*.731,r*.935,26.),
            V(x+lead*.774,r*.967,19.),V(x+lead*.941,r*.88,5.),
            V(x+lead,r*.818,.0),V(x+lead*.911,r*.693,low*.33),
            V(x+lead*.657,r*.326,low*.814),V(x+lead*.611,r*.269,low*.79),
            V(x+lead*.411,r*.062,low),V(x+lead*.403,.0,low)]
def point(x,band,pos=.5):
    q=hullrow(x)
    return mix(q[band],q[band+1],pos)
def normal(x,band):
    dx=point(min(STEM,x+.9),band)-point(max(STERN,x-.9),band)
    q=hullrow(x)
    return dx.cross(q[band+1]-q[band]).unit()
def side(x,v=.5,off=.0):return point(x,3,v)+normal(x,3)*off
def paint_side(x0,x1,v0,v1,key,s,h=.33,m=MARK):
    for a,b in intervals(x0,x1):
        u0=(a-x0)/(x1-x0);u1=(b-x0)/(x1-x0)
        if s<0:u0,u1=1.-u0,1.-u1
        quad(side(a,v0,h),side(b,v0,h),side(b,v1,h),side(a,v1,h),m.uv(key),
             normal(.5*(a+b),3),((u0,0.),(u1,0.),(u1,1.),(u0,1.)))
def shell(f):
    uvs=(.0,.0,.12,.271,.604,.679,.785,.822,.91,.98,.98,1.,1.)
    mats=(NONSKID,PLATE,PLATE,PLATE,PLATE*.91,PLATE,PLATE,PLATE,LOW*.71,LOW*.91,LOW*.76,DIE)
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            for a,b in zip(STATIONS,STATIONS[1:]):
                x=a[0];y=b[0]
                r=hullrow(x);q=hullrow(y)
                for k,mat in enumerate(mats):
                    u=(x-STERN)/(STEM-STERN);v=(y-STERN)/(STEM-STERN)
                    n=normal(x,k);m=normal(y,k)
                    quad(r[k],q[k],q[k+1],r[k+1],mat,(n,m,m,n),
                         ((u,uvs[k]),(v,uvs[k]),(v,uvs[k+1]),(u,uvs[k+1])))
            # Transom and the narrow return at the inverted stem.
            for x,n in ((STERN,-X),(STEM,X)):
                row=hullrow(x)
                for i in range(1,len(row)-2):
                    a=row[i];b=row[i+1]
                    quad(a,b,V(b.x,0.,b.z),V(a.x,0.,a.z),
                         (DIE if i>6 else HELM)if x==STERN else (DARK if i>6 else LEAD),n)
            paint_side(362.,459.,.11,.94,'jnum',s,.49)
            paint_side(-498.,-427.,.27,.91,'jship',s,.48)
            # Structural nose strip and longitudinal planing rails.
            for k,lo,hi,r,m in ((1,STERN,STEM,2.4,SPRING),(5,STERN,615.,3.84,TRIM),(9,-592.,511.,2.66,CABLE)):
                if f:
                    pts=[hullrow(u)[k]for u,v in intervals(lo,hi)]+[hullrow(hi)[k]]
                    pipe(pts,r,m,6,caps=True)
                else:
                    for a,b in intervals(lo,hi):bar(hullrow(a)[k],hullrow(b)[k],r*1.6,r*1.6,m)
    edge([(628.,.0,125.),(640.,.0,89.),(657.,.0,27.),(665.,.0,.0),(660.,.0,-11.)],
         3.14,NUT,6 if f else 4)
    if f:
        for i,k in ((.42,8),(.74,8),(.13,10)):
            for s in S:
                pts=[mirror(point(a,k,i),s)for a,b in intervals(-591.,487.)]+[mirror(point(487.,k,i),s)]
                pipe(pts,1.94,BURNISH,6)
def bumper(f):
    # Recessed D section in replaceable lengths, each with a bolted toe piece.
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            groups=((-594.,-354.),(-348.,-91.),(-85.,138.),(144.,349.),(355.,512.),(518.,591.))
            for j,(lo,hi)in enumerate(groups):
                pts=[a for a,b in intervals(lo,hi)]+[hi]
                def p(x):
                    v=point(x,2,.49)
                    return v+Y*1.41
                if f:
                    rows=[]
                    for x in pts:
                        c=p(x)
                        rows.append([c+V(.0,y,z)for y,z in
                           ((-3.,12.),(3.,12.),(6.7,8.4),(7.7,2.3),(7.5,-6.8),
                            (4.4,-10.9),(-.3,-12.),(-3.,-11.))])
                    skin(rows,MATT,smooth=True)
                    for h in (6.2,-4.3):
                        edge([p(x)+Y*7.51+Z*h for x in pts],1.28,TAR,5)
                    for x in (lo+6.,hi-6.):
                        pos=p(x)+Y*8.
                        n=normal(x,2)
                        z0=degrees(atan2(-n.x,n.y))
                        with frame(pos,Z,z0):
                            box(O,(6.4,5.1,26.),DIE,.71)
                            for i in S:cap((.0,2.61,i*7.73),Y,1.53,NUT,False)
                else:
                    for x,y in zip(pts,pts[1:]):bar(p(x),p(y),11.8,24.,TAR)
            if f:
                # Small inspection ports and seawater discharges interrupt
                # the wide painted run between the spray rail and rub rail.
                for x in (-562.,-381.,-158.,151.,237.,499.):
                    n=normal(x,3);q=side(x,.57,1.12)
                    cylinder(q-n*1.97,q+n*1.27,8.61,DIE,10)
                    disk(q+n*1.43,n,6.11,INK,10)
                    ring(q+n*1.62,n,7.88,6.31,1.,SPRING,10)
                for x in (-310.,-233.,21.,111.,286.):
                    c=side(x,.45,1.19);n=normal(x,3)
                    with frame(c,axes=(n.cross(Z).unit(),n,n.cross(Z).unit().cross(n))):
                        box(O,(32.,3.8,13.2),DIE,1.87)
                        panel((0.,2.08,.0),X*28.,Z*9.,MESH,Y)
                        for t in S:bar((14.6*t,2.6,-5.7),(14.6*t,2.6,5.7),2.,1.61,GREY)
                for lo,hi in ((-536.,-271.),(-196.,-11.),(58.,249.),(459.,547.)):
                    for a,b in intervals(lo,hi):
                        stripe(side(a,.918,.91),side(b,.918,.91),2.1,normal(.5*(a+b),3),DARK)
            for x in (-503.,-336.,-13.,281.,492.):
                c=point(x,1,.43);n=normal(x,1)
                if f:
                    cylinder(c-n*3.,c+n*1.1,7.7,IRON,9)
                    cap(c+n*1.21,n,3.8,STEEL,False)
                else:disk(c+n*.77,n,6.,TRIM,7)
def cleat(c,angle,f):
    with frame(c,Z,angle):
        box((0.,0.,1.27),(37.,17.,2.87),IRON,.94 if f else 0.)
        for t in S:
            if f:
                cylinder((9.*t,0.,1.),(10.5*t,0.,13.4),3.7,NUT,7)
                for j in S:cap((15.*t,j*6.2,2.84),Z,1.19,SPRING,False)
            else:bar((9.*t,0.,1.),(10.5*t,0.,13.4),6.,7.,NUT)
        bar((-24.,0.,13.),(24.,0.,13.),7.8,6.1,METAL,1.54 if f else .0)
def deck(f):
    # Fore socket and collar. Cambered plating meets the level turntable.
    cylinder((353.,0.,106.),TURRET-Z*2.,84.,LOW,28 if f else 11,81.)
    cylinder(TURRET-Z*3.,TURRET,82.,IRON,28 if f else 11)
    if f:
        for i in range(25):
            with frame((353.,.0,0.),Z,i*360./25):
                cap((74.,.0,119.),Z,1.72,METAL,False)
                if i%2==0:
                    bar((77.,0.,108.),(94.,.0,113.),7.,7.,HELM)
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            # High textured walkways and low toe rails along each cabin side.
            for xa,xb in ((-584.,-371.),(-356.,-84.),(-72.,114.),(124.,264.),(269.,462.)):
                for a,b in intervals(xa,xb):
                    def toe(x):return V(x,beam(x)*.89,freeboard(x)+3.)
                    bar(toe(a),toe(b),4.3,7.91,HELM,.6 if f else .0)
                    if f:
                        def anti(x):return V(x,beam(x)*.843,freeboard(x)+.37)
                        stripe(anti(a),anti(b),12.,Z,GRIP)
                        stripe(anti(a)+Y*9.,anti(b)+Y*9.,2.37,Z,SUN)
                if f:
                    for x in (xa+9.,xb-9.):cap((x,beam(x)*.89,freeboard(x)+6.71),Z,1.42,METAL,False)
            # Strongly raked rails with break points for boarding and the gun.
            for x0,x1,h in ((-562.,-388.,58.),(-346.,-124.,54.),(-99.,117.,51.),(134.,248.,36.)):
                a=V(x0,beam(x0)*.886,freeboard(x0))
                b=V(x1,beam(x1)*.886,freeboard(x1))
                if not f:
                    bar(a,a+Z*h,5.1,5.1,IRON)
                    bar(a+Z*h,b+Z*h,5.1,5.1,IRON)
                    bar(b,b+Z*h,5.1,5.1,IRON)
                    continue
                mid=mix(a,b,.5)
                edge([a,a+Z*(h-12.),a+X*11.+Z*h,b-X*11.+Z*h,b+Z*(h-12.),b],2.42,CABLE,7)
                bar(mid,mid+Z*h,3.9,4.2,SPRING)
                cylinder(a+Z*(h*.47),b+Z*(h*.47),1.37,METAL,6)
                for pos in (a,mid,b):
                    cylinder(pos-Z*1.,pos+Z*6.,5.,IRON,7)
                for pos in (a+X*21.,b-X*22.):
                    bar(pos-X*7.+Z*h,pos+X*7.+Z*h,6.,6.,GOLD)
            for x in (-565.,-321.,253.,466.):
                cleat((x,beam(x)*.773,freeboard(x)),.0 if x<0 else -18.,f)
            if not f:continue
            for x in (-233.,-11.,211.,425.):
                c=V(x,beam(x)*.798,freeboard(x)+.12)
                panel(c,Y*13.,X*76.,MESH,Z)
                for t in S:cap(c+X*t*35.,Z,.91,SPRING,False)
            # Fold-flat fairleads on the exposed foredeck.
            for x in (282.,413.,504.):
                p=V(x,beam(x)*.639,freeboard(x)+.67)
                cylinder(p-Z*2.,p+Z*2.7,11.4,TRIM,9)
                bar(p-X*8.+Z*3.,p+X*8.+Z*3.,3.9,4.,NUT)
            edge([(459.,101.,113.),(481.,96.,127.),(550.,53.,133.),(574.,28.,120.)],2.24,SPRING,7)
    with frame((531.,0.,117.5),Y,-4.):
        box((0.,0.,.0),(76.,92.,5.41),HELM,1.6 if f else .0)
        if f:
            panel((0.,0.,2.94),Y*82.,X*64.,GRIP,Z)
            for t in S:
                bar((-36.,t*32.,4.),(-28.,t*32.,4.),8.3,3.1,ALU)
                box((36.,t*25.,4.),(14.,21.,5.),NUT,1.74)
            cylinder((.0,0.,3.1),(0.,0.,4.8),11.,DIE,12)
            bar((-7.,.0,5.),(7.,0.,5.),5.,4.,NUT)
    if f:
        # Short pennant mount and bow recovery eye.
        cylinder((599.,.0,121.),(599.,.0,127.),11.,IRON,9)
        torus((601.,.0,130.),Y,8.,2.26,METAL,12,6)
        for t in S:
            with frame((220.,79.*t,110.)):
                box(O,(88.,87.,7.),GLOOM,2.1)
                box((0.,.0,4.),(78.,76.,2.7),HELM)
                panel((.0,.0,5.52),Y*66.,X*65.,GRIP,Z)
                handle((-11.,-11.,5.6),(11.,-11.,5.6),Z,4.,1.93,IRON,6)
                for a,b in corners:cap((34.*a,32.*b,5.7),Z,1.36,NUT,False)
                for y in (-29.,29.):bar((39.,y-6.,7.),(39.,y+6.,7.),4.,3.3,ALU)
def damage():
    for s,x,v,r in ((1,-223.,.56,11.),(1,-116.,.49,14.),(1,396.,.47,13.),
                    (-1,161.,.55,14.),(-1,221.,.51,8.),(-1,-481.,.39,7.)):
        with frame(axes=(X,Y*s,Z)):
            crater(side(x,v,1.46),normal(x,3),r,True)
            for i in range(5):
                a=x+rnd(-61.,61.);b=rnd(.13,.87)
                crater(side(a,b,.81),normal(a,3),rnd(1.17,4.51))
def hull(full,damaged=False):
    shell(full)
    bumper(full)
    deck(full)
    if damaged:damage()
