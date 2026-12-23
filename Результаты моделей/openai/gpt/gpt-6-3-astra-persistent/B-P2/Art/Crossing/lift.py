"""Hydraulic double leaf for the optional navigation span of Ponte Alto."""
from roadway import *
import review
PORT=277.

def spine(y,w,outer,f):
    # The free edge gets progressively lighter. The orthotropic bottom flange
    # follows the web. Both ends are clear during the initial few degrees.
    xz=[(4.,-29.),(1196.,-29.),(1196.,-58.),(994.,-68.),
        (701.,-96.),(395.,-108.),(198.,-101.),(4.,-84.)]
    pts=[V(x,y-w*.5,z)for x,z in xz]
    prism(pts,Y*w,BLUE0 if outer else DARK)
    for s in S:
        panel0=[V(x,y+s*(w*.5+.13),z)for x,z in xz]
        uv=[(x/1196.,sat(-(z+29.)/79.))for x,z in xz]
        face(panel0,BEAM if outer else WEB,Y*s,uv)
    if f:
        for a,b in rows(pts[2:]):
            bar(a+Y*w*.5,b+Y*w*.5,w+9.,4.7,CAP0 if outer else PLATE,up=Z)
        for k in range(7):
            x=67.+k*168.
            bottom=np.interp(x,[v.x for v in reversed(pts[2:])],[v.z for v in reversed(pts[2:])])
            box((x,y,(bottom-26.)*.5),(7.13,w+4.4,-bottom-23.),BLUE0)
            for s in S:
                for z in (bottom+8.,-37.):
                    cap((x,y+s*(w*.5+2.36),z),Y*s,2.4,NUT)
        if outer:
            sign((624.,y+w*.5+2.,-64.),Y,179.,46.,'cStripe',True,IRON)
            for x in (179.,1043.):
                cover((x,y+w*.5+2.7,-51.),Y,7.23,REF_YEL,True)
def bearing(f):
    y=PORT
    for t in S:
        # The rod eye sits between a pair of flanged triangular steel lugs.
        plate=[V(x,y+t*27.,z)for x,z in ((371.,-96.),(534.,-97.),(495.,-145.),
                                       (468.,-170.),(437.,-165.),(419.,-149.))]
        prism(plate,Y*(t*9.),PLATE)
        if f:
            for x in (417.,478.):cap((x,y+t*36.2,-114.),Y*t,3.8,NUT,True)
            bar((456.,y+t*36.,-149.),(406.,y+t*36.,-101.),6.,7.,BLUE0)
    pin=V(LUG.x,y,LUG.z)
    cylinder(pin-Y*42.,pin+Y*42.,16.1,IRON,13 if f else 7)
    for t in S:
        if f:
            cylinder(pin+Y*(t*37.),pin+Y*(t*43.),20.6,BLUE0,13)
            cap(pin+Y*(t*43.2),Y*t,8.1,CAP0,True)
    box((454.,y,-97.),(172.,86.,17.),BLUE0,3.1 if f else .0)
def sillwork(f):
    # Counterweighted spans would need a long rear pit. This crossing uses
    # cylinders housed in the piers, with a folded steel box under each leaf.
    for x in (41.,221.,367.,634.,936.,1151.):
        h=53. if x<936. else 34.
        beam((x,-471.,-27.-h*.5),(x,471.,-27.-h*.5),24.,h,BLUE,WEB,f)
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            spine(278.,36.,False,f)
            spine(463.,24.,True,f)
            bearing(f)
            if f:
                beam((7.,88.,-48.),(1188.,88.,-48.),23.,40.,BLUE,WEB,True)
                for x in (64.,267.,675.,1006.):
                    box((x,185.,-30.),(91.,126.,12.),IRON,2.13)
                    panel((x,185.,-36.17),X*79.,Y*108.,GRIP,-Z)
                    for a,b in corners:cap((x+a*39.7,185.+b*51.,-36.1),-Z,2.43,NUT)
                for x in (76.,678.):
                    bar((x,94.,-69.),(x+181.,261.,-69.),14.,5.73,BEAM)
                    bar((x+21.,260.,-72.),(x+181.,94.,-72.),14.,5.73,BEAM)
                for i in range(3):
                    y=355.+22.*i
                    edge([(17.,y,-42.),(106.,y,-46.),(214.,y,-57.),(418.,y,-52.),
                          (669.,y,-69.),(894.,y,-52.),(1144.,y,-47.)],
                         6.1 if i==1 else 4.1,(COPPER,DARK,CABLE)[i],6)
                for x in (132.,594.,1089.):
                    edge([(x,332.,-28.),(x,332.,-68.),(x,344.,-78.),
                          (x,418.,-78.),(x,428.,-67.),(x,428.,-28.)],3.1,HOOP,6)
    box((20.,.0,-29.),(34.,959.,54.),BLUE0,3.47 if f else .0)
    box((1184.,.0,-42.),(21.,943.,41.),DARK,3.31 if f else .0)
    for y in (-366.,-126.,126.,366.):
        p=V(1195.,y,-31.)
        box(p,(4.3,98.,42.),TRIM,1.41 if f else .0)
        if f:image(p+X*2.33,X,91.,34.,'cStripe')
def walkway_leaf(f):
    grating(13.,1190.,f,481.,density=47)
    rails(276.,1189.,f,478.,114.,7)
    # The handrail and inner crash beam taper down to the pivot so that a
    # raised leaf stays on its own side of the static approach frame.
    for t in ((.0,1.) if f else (.0,)):
        y=478.
        if t==.0:
            bar((24.,y,7.),(279.,y,114.),6.11,6.11,HOOP)
            bar((26.,y,7.),(278.,y,11.),6.,7.,TRIM)
        else:
            for x,z in ((127.,48.),(211.,81.),(274.,110.)):
                bar((x,y,4.),(x,y,z),5.,5.,NUT)
            edge([(16.,y,4.),(161.,y,46.),(278.,y,66.)],1.61,CABLE)
    # A lightweight crash beam and painted continuous low kerb.
    box((619.,364.,8.),(1134.,34.,17.),BLUE0,1.31 if f else .0)
    for z in (36.,63.):
        bar((205.,364.,z),(1187.,364.,z),24.,21.,BLUE0,1.6 if f else .0)
        bar((32.,364.,7.),(205.,364.,z),21.,13.,WEB)
    for k in range(6):
        x=206.+k*193.
        box((x,364.,43.),(17.,31.,71.),BEAM,1.67 if f else .0)
        if f:
            box((x,364.,77.),(19.,34.,4.),CAP0,.91)
            for s in S:
                for z in (33.,64.):cap((x,364.+s*15.71,z),Y*s,2.63,NUT,True)
    for y in (350.,378.):
        for z in (33.,62.):
            box((694.,y,z),(989.,6.11,16.23),IVORY,1.71 if f else .0)
            if f:
                n=Y if y>364. else -Y
                for j in range(5):
                    p=V(276.+j*193.,y,z)+n*3.23
                    panel(p,X*71.,Z*13.,RED,n)
                    if z>50.:panel(p+n*.14,X*38.,Z*4.3,REF_RED,n)
    for x in (246.,531.,799.,1144.):
        box((x,364.,74.),(18.,18.,7.),IRON,1.13 if f else .0)
        panel((x-9.17,364.,74.),Y*14.,Z*5.,REF_YEL,-X)
    # Interlocking staggered end plate.
    box((1192.,421.,-6.),(9.71,128.,22.),PLATE)
    panel((1192.,421.,5.11),X*9.,Y*117.,GRIP,Z)
def leaf(f):
    box((600.,.0,-15.),(1192.,700.,30.),BLUE0,omit=(3,))
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            roadskin(1.7,600.,s,tint=.94)
            roadskin(600.,1199.2,s,tint=.94)
            expansion(1.7,s,1,f)
            expansion(1199.2,s,-1,f)
            if f:
                for x in (139.,1073.):
                    panel((x,171.,.081),X*7.7,Y*303.,TAR,Z)
                    for k in range(8):
                        p=V(x,27.+41.*k,.17)
                        cap(p,Z,2.3,NUT)
                panel((623.,329.,.091),X*1113.,Y*17.,GRIP,Z)
            walkway_leaf(f)
    sillwork(f)
def ram(f):
    for s in S:
        with frame((.0,s*PORT,.0)):
            cylinder(-Y*26.,Y*26.,27.,BLUE0,14 if f else 7)
            cylinder(X*11.,X*537.,21.7,BEAM,16 if f else 7)
            cylinder(X*34.,X*493.,23.4,SKY,16 if f else 7)
            cylinder(X*509.,X*546.,26.7,IRON,14 if f else 8)
            if not f:continue
            for x in (23.,59.,241.,438.,498.,529.):
                cylinder(X*x,X*(x+9.),26.1,TRIM if x<500. else DARK,15)
            for x in (64.,256.,454.):
                cylinder(X*x,X*(x+7.),26.74,SUN,15)
            ring((543.,.0,.0),X,27.1,16.8,6.1,NUT,16)
            for i in range(10):
                p=V(541.,21.43*cosd(i*36.),21.43*sind(i*36.))
                cap(p,X,1.84,NUT,True)
            for t in S:
                edge([(31.,21.*t,.0),(39.,29.*t,.0),(69.,31.*t,.0),(446.,31.*t,.0),
                      (503.,30.*t,.0),(523.,23.*t,.0)],2.61,CABLE,6)
                for x in (67.,241.,446.):box((x,27.*t,.0),(8.3,11.3,9.),TRIM,1.1)
                sign((308.,23.8*t,.0),Y*t,76.,23.,'cStripe',True,PLATE)
            cap((.0,26.1,.0),Y,9.1,ALUM,True)
            cap((.0,-26.1,.0),-Y,9.1,ALUM,True)
def rod(f):
    for s in S:
        with frame((.0,s*PORT,.0)):
            cylinder(-X*538.,-X*21.,15.4,CHROME,16 if f else 8)
            cylinder(-X*39.,-X*11.,18.7,NUT,13 if f else 7,21.)
            cylinder(-Y*23.,Y*23.,24.11,TRIM,15 if f else 7)
            if f:
                for y in S:
                    cylinder(Y*(y*19.),Y*(y*24.),23.,BLUE0,15,bv=1.36)
                    ring(Y*(y*24.1),Y,18.3,11.7,2.17,NUT,13)
                cylinder(-X*44.,-X*37.,18.8,TAR,15)
def snapshot(name,opening):
    poses=review.pose(opening,1.-opening,True)
    pieces=[]
    for tag,p,r in poses:
        a,i=review.load(tag)
        a['p']=a['p']@np.asarray(r)+p
        a['n']=a['n']@np.asarray(r)
        m=create(tag)
        m.v.extend(q.tobytes()for q in a);m.i.extend(i.reshape(-1).tolist())
        pieces.append(m)
    bake(pieces,name,False,0)
def build():
    for full in (True,False):
        for tag,fn in (('Leaf',leaf),('Ram',ram),('Rod',rod)):
            tag0=tag if full else tag+'Low'
            m=create(tag0)
            fn(full)
            bake([m],tag0,False,21 if full else 13)
    snapshot('ClosedLow',.0)
    snapshot('OpenLow',1.)
if __name__=='__main__':build()
