"""Segmented road deck, open maintenance walks and independent barriers."""
from foundry import *

def roadskin(a,b,s,z=.0,tint=1.):
    # The road atlas covers both lanes and two 600 cm bays. The shared center
    # edge splits the dashed marking so it follows the damaged slab.
    u=(a%1200.)/1200.
    v=u+(b-a)/1200.
    assert v<=1.00001
    uv=((u,.5),(v,.5),(v,.5-.5*s),(u,.5-.5*s))
    quad((a,.0,z),(b,.0,z),(b,ROAD,z),(a,ROAD,z),ROADWAY*tint,Z,uv)
def expansion(x,s,t,f,limit=350.):
    with frame((x,.0,.0),axes=(X*t,Y,Z)):
        panel((11.,limit*.5,.13),Y*limit,X*22.,JOINT,Z)
        if not f:return
        for k in (3.,19.):
            box((k,limit*.5,.23),(1.72,limit,.51),NUT)
        for k in range(10):
            p=V(18.,(k+.5)*limit/10.,.57)
            disk(p,Z,2.1,IRON,7)
            stamp(p+Z*.13,Z,1.31,RIVET,6)
        for k in range(4):
            q=V(13.,(k+.5)*limit/4.,-10.)
            bar(q-Y*17.,q+Y*17.,8.21,6.81,IRON)
def lane(i,s,f,ramp=False):
    a=i*BAY;b=a+BAY
    x=(a+b)*.5
    with frame(axes=(X,Y*s,Z)):
        if f:
            box((x,175.,-24.1),(599.4,349.81,36.8),STONE,1.31)
            box((x,175.,-3.1),(599.76,349.87,6.2),ASPHALT,omit=(3,))
            for xe in (a+.24,b-.24):
                # Reinforcement and aggregate edges become visible if a slab breaks.
                for k in (38.,89.,171.,247.,319.):
                    p=V(xe,k,-24.)
                    disk(p+(X if xe>x else -X)*.12,X if xe>x else -X,2.49,LOWSTONE,7)
                for k in (-13.,-36.):bar((xe,11.,k),(xe,341.,k),.42,1.6,LOWSTONE)
            panel((a+.86,174.8,.046),X*1.72,Y*349.6,TAR,Z)
            # Surface studs and storm slots at the base of every other unit.
            for k in range(2):
                q=V(a+82.+k*300.,330.,.25)
                box(q,(11.3,7.3,1.76),IRON,.76)
                for t in S:panel(q+X*(t*5.73),Y*5.67,Z*1.23,REF_RED if t==s else REF_WHT,t*X)
                q=V(a+166.+k*300.,333.7,.0)
                box(q,(54.1,18.,.77),TRIM)
                panel(q+Z*.54,X*51.,Y*15.3,LATTICE,Z)
                for j in S:cap(q+V(j*24.6,.0,.58),Z,.93,FLAT)
        else:
            box((x,175.,-21.51),(BAY,350.,43.),LOWSTONE,omit=(3,))
        roadskin(a,b,s,.0,(.982,1.013,1.,.992)[i])
        if i==0:expansion(a,s,1,f)
        if i==(1 if ramp else 3):expansion(b,s,-1,f)
def kerb(a,b,f,mark=True):
    # A chamfered concrete safety profile. The walking side is nearly upright.
    sec=[(347.,-.97),(347.,10.),(353.,23.),(357.,47.),(358.,73.),(361.,78.),
         (370.,78.),(373.,74.),(375.,39.),(380.,16.),(381.,12.),(381.,-.97)] if f else [
         (347.,-.97),(347.,11.),(359.,78.),(372.,78.),(381.,-.97)]
    path=[V(a,y,z)for y,z in sec]
    off=X*(b-a)
    for j,(p,q)in enumerate(run(path)):
        n=X.cross(q-p).unit()
        if n.dot((p+q)*.5-V(a,364.,33.))<0.:n=-n
        mat=CEMENT if abs(n.y)>.2 else EDGE if n.z>.0 else LOWSTONE
        if n.z<-.87:continue
        uv=UV if abs(n.z)>.94 else ((.0,sat(1.-p.z/78.)),(1.,sat(1.-p.z/78.)),
                                      (1.,sat(1.-q.z/78.)),(.0,sat(1.-q.z/78.)))
        quad(p,p+off,q+off,q,mat,n,uv)
    face(path,LOWSTONE,-X)
    face([p+off for p in path],LOWSTONE,X)
    if not f:return
    for x in (a+2.,b-2.):
        bar((x,358.,73.),(x,352.6,22.),1.81,1.91,EDGE)
        bar((x,373.3,72.),(x,374.9,42.),1.41,1.67,EDGE)
    x=a+(82. if mark else 198.)
    for sign0 in S:
        p=V(x,364.+sign0*6.4,57.)
        disk(p+Y*sign0,sign0*Y,3.8,LOWSTONE,11)
        stamp(p+Y*(1.12*sign0),Y*sign0,2.81,IRON,8)
    # Recessed anchor, reflector cap and the joiners between precast lengths.
    box((x,364.4,78.51),(13.,8.84,2.4),TRIM,.61)
    box((x,364.4,81.1),(5.,7.11,4.7),IVORY,.67)
    for s in S:panel((x+2.61*s,364.4,81.33),Y*5.21,Z*2.7,REF_RED if s==1 else REF_WHT,X*s)
    q=V(.5*(a+b),346.7,4.6)
    panel(q,X*36.,Z*7.7,INK,-Y)
    for t in (-1,0,1):bar(q+V(t*9.,-.31,-4.1),q+V(t*9.,-.31,4.1),1.41,1.48,TRIM)
    for x in (a+26.,b-26.):
        p=V(x,357.21,59.)
        panel(p,X*15.,Z*18.,EDGE,-Y)
        cap(p-Y*.29,-Y,2.1,RIVET,True)
def barrier(i,s,f,first=None,last=None):
    a=i*BAY;b=a+BAY
    if first is not None:a=first
    if last is not None:b=last
    with frame(axes=(X,Y*s,Z)):
        if f:
            mid=(a+b)*.5
            kerb(a+.49,mid-.53,True)
            kerb(mid+.51,b-.49,True,False)
            box((mid,364.,31.),(2.31,18.,63.),LOWSTONE)
            for x in (a+6.,mid,b-6.):
                bar((x,356.3,47.),(x,357.17,68.),6.,1.43,IRON)
                for z in (51.,63.):cap((x,355.19,z),-Y,1.23,ALUM)
        else:kerb(a,b,False)
def grating(a,b,f,out=483.,density=50):
    x=(a+b)*.5;length=b-a
    w=out-381.;y=(out+381.)*.5
    if f:
        # Real gaps between the galvanized transverse strips. Fine longitudinal
        # rods keep the view through to the sea without a transparent material.
        n=max(1,round(length*density/BAY))
        for k in range(n):
            pos=a+(k+.5)*length/n
            box((pos,y,1.21),(length*.44/n,w,7.58),ZINC*(.93+.08*cos(k*8.46)),omit=(2,-2))
        for yy in (389.,409.,430.,451.,out-11.):
            box((x,yy,.17),(length,1.61,8.1),TRIM)
        for j in range(3):
            p=V(a+(j+.5)*length/3.,y,-9.41)
            box(p,(11.16,w,11.46),BLUE)
            for t in S:bar(p+Y*(t*(w*.5-8.)),p+Y*(t*(w*.5-8.))+Z*12.,5.,4.,NUT)
    else:
        panel((x,y,GRATE),X*length,Y*w,LATTICE,Z)
        panel((x,y,-9.),X*length,Y*w,LATTICE*.81,-Z)
    for yy in (384.,out-4.):
        box((x,yy,-7.41),(length,7.61,25.),BLUE)
        if f:box((x,yy,4.8),(length,11.1,1.7),HOOP)
    if f:
        for xx in (a+5.7,b-5.7):
            box((xx,y,5.13),(9.71,w,1.36),IRON)
            for t in S:cap((xx,y+t*(w*.5-11.),5.84),Z,1.21,NUT)
def rails(a,b,f,y=POST,h=114.,n=4):
    # Tubular top rail over a thin safety cable and kick board.
    p=V(a,y,h)
    q=V(b,y,h)
    if not f:
        bar(p,q,6.,6.,SKY)
        bar((a,y,49.),(b,y,49.),4.44,4.,TRIM)
        for i in range(3):
            x=mix(a,b,(i+.5)/3.)
            box((x,y,58.),(6.,6.,115.),BLUE0)
        return
    cylinder(p,q,3.43,HOOP,8)
    for z in (39.,76.):bar((a,y,z),(b,y,z),2.71,2.46,IRON)
    for x in (a+9.,b-9.):
        cylinder((x-6.,y,h),(x+6.,y,h),4.3,ZINC,8)
        cap((x,y,h+4.4),Z,.93,NUT)
    for i in range(n):
        x=a+(i+.5)*(b-a)/n
        box((x,y,58.4),(6.,6.,113.),PLATE,.49)
        box((x,y,9.),(18.,9.1,7.4),BLUE0)
        cap((x,y-4.71,9.),-Y,1.43,NUT)
        for z in (39.,76.):
            box((x,y, z),(8.61,6.1,7.17),RIVET)
            cap((x,y-3.11,z),-Y,1.27,CAP0)
        bar((x-5.,y,111.),(x+5.,y,111.),7.,7.,ZINC)
    box(((a+b)*.5,y,13.2),(b-a,2.11,17.),BLUE0)
    bar((a,y,21.5),(b,y,21.5),4.,3.,HOOP)
def walkway(i,s,f,ramp=False):
    a=i*BAY;b=a+BAY
    with frame(axes=(X,Y*s,Z)):
        grating(a,b,f)
        rails(a,b,f)
        if ramp:
            beam((a,504.,-31.),(b,504.,-31.),36.,69.,BLUE,BEAM,f)
            if f:
                for k in range(3):
                    x=a+99.+200.*k
                    box((x,506.,-28.),(28.,24.,67.),BLUE0)
                    for d,e in corners:cap((x+8.*d,518.13,-28.+19.*e),Y,2.4,NUT)
        if f:
            for z,t in ((-17.,CABLE),(-26.,COPPER)):
                edge([(a,471.,z),(a+140.,471.,z-3.),(a+298.,471.,z),
                      (a+476.,471.,z-4.),(b,471.,z)],2.31,t)
def frame_bay(i,f):
    a=i*BAY;b=a+BAY
    c=(a+b)*.5
    beam((c,-507.,-83.),(c,507.,-83.),32.,81.,BLUE,BEAM,f)
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            for y in (119.,329.):
                beam((a,y,-71.),(b,y,-71.),29.,55.,DARK,WEB,f)
            if not f:continue
            for y in (122.,265.,386.,433.):
                box((c,y,-81.),(31.,4.7,73.),WEB)
                box((c,y,-122.),(38.,24.,7.),BLUE0)
                for x in (c-11.,c+11.):cap((x,y,-125.6),-Z,2.56,NUT)
            for j in S:
                bar((c+j*263.,117.,-94.),(c+j*22.,328.,-93.),12.,6.71,BLUE0)
                bar((c+j*209.,381.,-24.),(c+j*209.,469.,-71.),11.,8.3,WEB)
                bar((c+j*209.,331.,-68.),(c+j*209.,475.,-68.),12.,7.71,BLUE)
            # Utility bundle and low-slung suspension straps, clear of the keel.
            for j in range(3):
                y=405.+j*14.
                edge([(a,y,-62.),(c-139.,y,-73.),(c,y,-61.),(c+153.,y,-76.),(b,y,-62.)],
                     5.61,(CABLE,IRON,COPPER)[j],7)
            for x in (a+59.,b-59.):
                edge([(x,391.,-16.),(x,391.,-75.),(x,399.,-81.),
                      (x,444.,-81.),(x,449.,-73.),(x,449.,-17.)],2.47,HOOP,6)
