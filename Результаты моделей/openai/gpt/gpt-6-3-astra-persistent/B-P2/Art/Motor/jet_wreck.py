"""Static post-fire Lucerna hulls and a loosely fractured navigation scanner."""
from jet_core import *
from jet_drive import exhaust,hatch,radar
from jet_hull import hull,beam,freeboard
from jet_bridge import bridge,EAVE,LID
from wreck_core import axes,vec,clip,ramp,blend,norm,dot,between,unitrows,split_large

CINDER=paint('2a2825',.82,.11,.0,.98,'jarmor')
SCAR=paint('9f9688',.59,.48,.0,.93,'jpipe')
MICA=paint('b9b6ac',.26,.48,.0,.21,'jglass')
DULL=paint('47372c',.77,.19,.0,.97,'jarmor')
SHADOW=paint('1e2021',.84,.06,.0,.94)
WIRE=paint('4d3e35',.67,.24,.0,.78,'jpipe')
def tile(a,name):
    x,y=a['uv'].astype('d').T*SIZE
    l,t,r,b=REGIONS[name]
    return (x>l-.13)&(x<r+.13)&(y>t-.13)&(y<b+.13)

def damage(a,fragment=False):
    p=a['p'].astype('d')
    x,y,z=p.T
    albedo=a['c'][:,:3].astype('d')
    rough,metal,glow,detail=a['m'].copy().T
    hot=np.maximum.reduce([between(p,c,r)for c,r in (
        ((-471.,41.,142.),(141.,169.,86.)),((-188.,-128.,163.),(121.,101.,96.)),
        ((-51.,.0,281.),(191.,169.,126.)),((86.,138.,97.),(151.,121.,87.)),
        ((333.,-23.,176.),(87.,116.,141.)),((-168.,37.,411.),(174.,157.,167.)))])
    coarse=.61*np.sin(.048*x+.027*y-.034*z)+.27*np.cos(.069*y-.079*z+.041*x)
    stain=.49*np.cos(.14*x-.073*y+.007*z)+.41*np.sin(.052*x+.17*y-.016*z)
    fleck=.47*np.sin(.294*x-.18*y+.21*z)+.34*np.cos(.29*z+.149*x+.179*y)
    soot=clip(.31+.91*hot+.23*coarse+.19*stain+.23*fleck)
    dust=clip(.36-.38*hot+.62*fleck-.21*coarse+.12*stain)
    ox=clip(.49+.43*np.cos(.042*x+.039*y+.044*z+.63*stain)-.17*coarse+.26*fleck-.23*soot)
    rust=blend(np.array([101.,83.,69.]),np.array([153.,83.,43.]),ox)
    rust=blend(rust,np.array([146.,142.,128.]),dust*.54)
    ember=blend(np.array([24.,25.,27.]),np.array([61.,54.,49.]),clip(.47+.44*stain+.36*fleck))
    raw=blend(rust,ember,soot)
    edge=clip((metal-.32)*1.57)*clip(.76-.41*hot+.55*fleck)
    raw=blend(raw,np.array([165.,161.,146.]),edge*.74)
    value=np.clip(albedo.mean(axis=1)/115.,.24,1.31)
    rgb=raw*np.clip(.37+.72*value+.14*fleck+.05*stain,.25,1.53)[:,None]
    large=tile(a,'jhull')|tile(a,'jhouse')|tile(a,'jdecks')
    livery=tile(a,'jnum')|tile(a,'jcrest')|tile(a,'jname')|tile(a,'jship')|tile(a,'jvent')
    livery|=tile(a,'jrescue')|tile(a,'jtech')|tile(a,'jstern')|tile(a,'jbarrel')
    glass=tile(a,'jglass')
    carbon=tile(a,'jscorch')
    preserved=clip(.79-.59*soot+.08*dust-.07*hot+.11*fleck)
    tint=np.column_stack((1.21+.53*ox,.92+.09*ox,.81+.05*dust))
    rgb[large]=albedo[large]*preserved[large,None]*tint[large]
    dull=clip(.73-.48*soot-.16*hot+.14*dust+.09*fleck)
    rgb[livery]=albedo[livery]*dull[livery,None]*np.array([1.13,.97,.89])
    rgb[carbon]=albedo[carbon]*(.89-.29*soot[carbon,None])
    rgb[glass]=albedo[glass]*(.79+.15*stain[glass,None])
    if fragment:rgb=blend(rgb,albedo*.87,clip(.49-.0067*y))
    use=tile(a,'white')
    l,t,r,b=REGIONS['jarmor']
    xx=.51+.41*np.sin(.024*x+.041*y+.01*z)
    yy=.48+.37*np.cos(.037*z-.012*x+.023*y)
    a['uv'][use]=np.column_stack((l+xx[use]*(r-l),t+yy[use]*(b-t)))/SIZE
    dark=(glow>.01)&~glass
    rgb[dark]=blend(rgb[dark],np.array([31.,29.,29.]),.82)
    a['c'][:,:3]=np.clip(rgb,8,255).astype('u1')
    a['m'][:,0]=np.where(glass,.24,np.clip(.64+.13*soot+.092*stain+.064*fleck-.11*edge,.44,.98))
    a['m'][:,1]=np.where(glass,.57,np.clip(.22+.46*metal-.11*soot+.06*dust,.03,.81))
    a['m'][:,2]=0.
    a['m'][:,3]=np.where(glass,.2,.99)

def warp(p,tipped):
    x,y,z=p.T
    # Buckled sheerline and twisted afterbody. The bow is split from the
    # impact and the arch lies broken over the upper bridge.
    joint=ramp(-x,351.,507.)
    stern=(p-(-396.,.0,107.))@np.asarray(axes(-9.,-7.,11.))+(-396.,.0,107.)
    delta=stern-p
    spine=between(p,(-391.,81.,122.),(92.,161.,76.))
    engine=between(p,(-467.,56.,143.),(112.,144.,113.))
    bridge=between(p,(-127.,26.,312.),(177.,194.,127.))
    breach=between(p,(76.,134.,142.),(109.,94.,102.))
    pierce=between(p,(562.,-61.,99.),(87.,104.,74.))
    pleat=np.sin(x*.162-y*.035+z*.014)
    run=np.sin(y*.086+x*.027-z*.079)
    dx=delta[:,0]*joint+spine*(6.*pleat+3.1*run)+24.*engine-23.*bridge-13.*breach-18.*pierce
    dy=delta[:,1]*joint+spine*(10.*run+8.*pleat)+9.1*engine-31.4*bridge-29.*breach+11.*pierce
    dz=delta[:,2]*joint+spine*(7.6*run+4.*pleat)-29.1*engine-37.*bridge-17.41*breach-14.*pierce
    rail=ramp(np.abs(y),126.,174.)*ramp(z,82.,174.)*ramp(-z,-244.,-162.)
    dx+=13.*rail*pleat;dy+=rail*(22.*run+4.);dz-=rail*(29.+13.*run)
    # Compression of the sloped forward side and the port wall.
    corner=between(p,(-219.,-147.,167.),(81.,63.,109.))
    roof=between(p,(53.,137.,303.),(66.,74.,111.))
    dx+=11.3*corner*run-19.*roof;dy+=34.1*corner-37.*roof
    dz-=corner*(22.+13.*pleat)+47.*roof
    # The upper instrument mast breaks above its base and bends to starboard.
    high=ramp(z,322.,407.)*ramp(-x,22.,153.)
    arch=(p-(-232.,.0,358.))@np.asarray(axes(-39.,-24.,9.))+(-232.,.0,358.)
    dx+=high*(arch[:,0]-x-19.);dy+=high*(arch[:,1]-y+9.)
    dz+=high*(arch[:,2]-z-37.)
    # Crumpled traverse support with a sag near the end of the gun tube.
    turret=ramp(x,248.,303.)*ramp(z,107.,153.)
    station=(p-(351.,.0,126.))@np.asarray(axes(17.,8.,.0))+(351.,.0,126.)
    dx+=turret*(station[:,0]-x-7.);dy+=turret*(station[:,1]-y+8.)
    dz+=turret*(station[:,2]-z-14.)-ramp(x,404.,579.)*ramp(z,128.,168.)*21.
    q=p+vec(dx,dy,dz)
    if tipped:q=q@np.asarray(axes(23.,-2.7,.0))+(.0,.0,-53.)
    else:q+=np.array((.0,.0,-12.))
    return q
def fragment(p):
    x,y,z=p.T
    bend=ramp(y,13.,79.)
    return p+vec(-8.1*bend+1.4*np.sin(.17*y),-5.*bend,12.*bend-.73*np.sin(x*.34))
def cables(a,b,n,count,drop=27.):
    for i in range(count):
        u=(i+rnd(.08,.92))/count
        p=mix(V(a),V(b),u)
        q=p+n*rnd(3.,16.)+V(rnd(-4.,4.),rnd(-3.,3.),rnd(-4.,7.))
        r=q+n*rnd(3.,14.)-Z*rnd(4.,8.)
        end=r+V(rnd(-11.,11.),rnd(-9.,9.),-drop*rnd(.48,1.18))
        pipe([p,q,r,mix(r,end,.72)+n*rnd(-5.,5.),end],rnd(.48,1.17),(WIRE,MATT,CINDER)[i%3],6)
        cylinder(end,end-Z*rnd(1.,4.),.48,SCAR,5)

def tear(center,u,v,n,w,h,depth,count,full):
    center=V(center);n=V(n).unit()
    pts=[]
    for j in range(count):
        a=tau*(j+rnd(-.19,.19))/count
        pts.append((V(u)*w*cos(a)+V(v)*h*sin(a))*rnd(.82,1.11))
    for j,(a,b) in enumerate(run(pts)):
        p=center+a;q=center+b
        d=center+.77*a+n*1.6;e=center+.77*b+n*1.6
        quad(p,q,e,d,DULL*rnd(.79,1.37),n)
        quad(p,q,q-n*17.,p-n*17.,DULL,(a+b).unit())
        face([center+n*.41,d,e],SHADOW*.67,n)
        if j%5==1:continue
        reach=depth*rnd(.48,1.17)
        tip=center+mix(a,b,rnd(.27,.73))*rnd(.48,1.17)+n*reach
        crest=center+a*.81+n*(reach*.52)
        normal=(e-d).cross(tip-d).unit()
        poly=[d,e,tip,crest]
        if full:
            prism(poly,normal*rnd(.41,1.22),BROWN*rnd(.76,1.27))
            if j%3:bar(crest,tip,1.11,1.23,SCAR)
        else:
            face(poly,BROWN,normal);face(poly,DULL,-normal)
def interior(f):
    # The flash scorched the seats, removed the screens and opened the roof.
    for y in (-46.,72.):
        box((-131.,y,151.),(49.,49.,74.),CINDER,3.7 if f else .0)
        box((-158.,y,216.),(16.,49.,79.),DULL,4.2 if f else .0)
        if f:
            for t in S:bar((-164.,y+t*22.,178.),(-168.,y+t*17.,259.),4.34,4.3,SCAR)
            bar((-164.,y+17.,256.),(-168.,y-17.,259.),4.4,4.,SCAR)
            plate((-134.,y,188.),Z,37.,27.,'jscorch')
    box((18.,.0,153.),(94.,216.,91.),CINDER,5.3 if f else .0)
    for i in range(-1,2):
        with frame(screen(i),axes=station_axes(i)):
            box((.0,.0,.0),(19.,39.,42.),DULL,2.1 if f else .0)
            panel((-9.61,.0,.0),Y*34.,Z*37.,SCORCH,-X)
    if f:
        cables((-36.,-121.,224.),(-26.,-14.,225.),-X,5,39.)
        cables((-161.,143.,301.),(-51.,141.,301.),Y,4,43.)
        cables((-68.,-143.,313.),(66.,-147.,310.),-Y,3,56.)
        for t in S:
            edge([(-188.,t*67.,118.),(-149.,t*72.,209.),(-164.,t*59.,248.)],2.7,CINDER)
            for x in (-81.,-7.,48.):
                bar((x,t*78.,317.),(x+17.,t*103.,294.),7.,6.,CINDER)
                bar((x+17.,t*103.,294.),(x+11.,t*148.,308.),6.,5.,SCAR)

def roofbreach(f):
    # Keep a continuous slab around the hole, including the anchor for
    # the damaged side lamp. Its inner edge exposes the ribs of the roof.
    inner=[V(-19.,99.,337.),V(17.,111.,324.),V(69.,118.,321.),V(74.,86.,341.),
           V(62.,28.,337.),V(37.,12.,333.),V(7.,4.,329.),V(-28.,19.,313.)]
    for (a,b),(c,d),(u,v)in zip(run(LID),run(EAVE),run(inner)):
        e=u-Z*9.;g=v-Z*9.
        quad(a,b,v,u,HELM,Z)
        quad(c,d,g,e,GLOOM,-Z)
        n=(v-u).cross(Z).unit()
        if n.dot((u+v)*.5-V(24.,63.,330.))>.0:n=-n
        quad(u,v,g,e,CHIP,n)
        if f:
            p=mix(u,v,.21)
            q=mix(u,v,.84)
            tip=mix(u,v,.42)+n*rnd(12.,32.)+Z*rnd(-13.,34.)
            prism([p,q,tip],Z*-2.1,DULL)
            bar(u+Z*.46,p,1.66,1.71,SCAR)
            bar(p,tip,1.61,1.82,SCAR)
    for y in (22.,78.):
        bar((-44.,y,321.),(13.,y,304.),5.76,6.11,CINDER)
        bar((11.,y,305.),(88.,y,319.),6.11,4.87,SCAR)
def sternbay(f):
    with frame((-469.,-93.,123.),Z,-6.):
        box((7.,.0,12.),(116.,64.,36.),CINDER,4.4 if f else .0)
        with frame((8.,2.,33.),X,12.):
            box(O,(121.,71.,7.),DULL,2.01 if f else .0)
            if f:
                for t in S:bar((-47.,t*31.,4.),(49.,t*31.,4.),4.06,5.1,SCAR)
                plate(O+Z*3.71,Z,37.,27.,'jscorch')
                cables((11.,33.,1.),(45.,33.,1.),Y,3,21.)
        for t in S:box((-53.,t*29.,13.),(5.,7.,35.),SCAR)
    for s in S:
        bar((-469.+s*54.,43.,121.),(-469.+s*54.,146.,126.),14.,16.,CINDER)
        bar((-469.+s*54.,146.,122.),(-469.+s*48.,169.,156.),9.,12.,DULL)
def ruptures(f):
    tear((93.,195.,79.),X,Z,Y,58.,44.,29.,19,f)
    tear((-231.,-188.,83.),X,Z,-Y,68.,39.,23.,17,f)
    tear((-161.,-151.,154.),X,Z,-Y,48.,31.,26.,17,f)
    tear((-192.,161.,161.),X,Z,Y,43.,31.,19.,15,f)
    tear((-462.,117.,136.),X,Y,Z,73.,51.,39.,17,f)
    tear((296.,-83.,112.),X,Y,Z,47.,41.,31.,13,f)
    tear((-205.,.0,447.),X,Y,Z,19.,16.,18.,11,f)
    if not f:return
    cables((-221.,-13.,446.),(-211.,12.,445.),Z,6,36.)
    cables((-308.,54.,105.),(-367.,93.,119.),Z,5,53.)
    cables((-189.,-145.,184.),(-116.,-144.,176.),-Y,6,49.)
    for t in S:
        center=V(-211.,t*196.,96.)
        edge([center+X*31.,center+Y*t*16.+Z*11.,center-X*31.+Y*t*23.,
              center-X*57.+Y*t*11.-Z*47.],2.56,DULL)
        for k in range(13):
            x=rnd(-69.,419.)
            p=V(x,rnd(beam(x)*.52,beam(x)*.81)*t,freeboard(x)-1.2)
            with frame(p,Z,rnd(.0,359.)):
                prism([(-9.,1.,.0),(-3.,-4.,.0),(7.,-4.,3.),(13.,6.,1.)],Z*rnd(.41,1.4),SCAR)
def remove(a,i):
    g=tile(a,'jglass')[i].all(axis=1)
    x,y,z=a['p'][i].mean(axis=1).T
    pane=((x>-315.)&(x<172.)&(z>216.)&(z<306.))
    pane&=(np.ptp(a['p'][i][:,:,2],axis=1)>61.)
    return i[~(g&pane)]
def cut_radar():
    radar(True)
    for n in range(5):
        edge([(.0,2.*n-3.,-12.),(-3.,n*4.-3.,-21.),
              (-7.+n,13.-4.*n,-25.),(-8.+n,12.-6.*n,-28.)],.66,WIRE,6)
    tear((13.,41.,.0),Y,Z,X,21.,8.,8.,13,True)
def insert(m,a,i):
    used,inv=np.unique(i,return_inverse=True)
    m.v.extend(p.tobytes()for p in a[used])
    m.i.extend((inv+len(m.v)-len(used)).reshape(-1).tolist())
def build(full,tipped,broken=False):
    m=start('Debris' if broken else ('List' if tipped else 'Wreck')+('' if full else 'Low'),seed=1714)
    if broken:cut_radar()
    else:
        hull(full,full)
        exhaust(full);hatch(full);sternbay(full)
        bridge(full,True,True)
        roofbreach(full)
        interior(full)
        ruptures(full)
    a=np.frombuffer(b''.join(m.v),dtype=DTYPE).copy()
    i=np.asarray(m.i,dtype='u4').reshape(-1,3)
    m.v=[];m.i=[];m.unique={}
    if not broken:
        i=remove(a,i)
        if full:a,i=split_large(a,i,153.)
    insert(m,a,i)
    if not broken:
        cam,opt,gun,cols,items,aux,auto=pose(yaw=-19. if tipped else 31.,pitch=-11.5,
                                           fire=1.,low=not full,steer=.74,throttle=-.43)
        for tag,p,r,atlas in items:
            if tag in ('Jet','JetLow','JetWheel','JetThrottle','JetRadar'):continue
            data=(DEST/('Mot'+tag+'.bwm')).read_bytes()
            sig,n,nt=struct.unpack_from('<4sII',data)
            assert sig==b'BWM1'
            a=np.frombuffer(data,dtype=DTYPE,offset=12,count=n).copy()
            i=np.frombuffer(data,dtype='<u4',offset=12+n*52,count=nt).copy().reshape(-1,3)
            a['p']=a['p']@np.asarray(r)+p;a['n']=a['n']@np.asarray(r)
            insert(m,a,i)
    v=np.frombuffer(b''.join(m.v),dtype=DTYPE).copy()
    damage(v,broken)
    move(v,fragment if broken else lambda p:warp(p,tipped))
    m.v=[p.tobytes()for p in v]
    print('bounds',v['p'].min(axis=0).round(1),v['p'].max(axis=0).round(1))
    finish(m,19 if full else 12,48.,.31)
if __name__=='__main__':
    build(True,False,True)
    for tipped in (False,True):
        for full in (True,False):build(full,tipped)
