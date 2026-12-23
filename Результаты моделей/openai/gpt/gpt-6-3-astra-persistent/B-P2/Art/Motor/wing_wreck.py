"""Skua T.9 belly landing. A severed wingtip, crushed motor, split canopy
and kinked tail form a single static aftermath model in each LOD."""
from wing_core import *
from wing_body import point,canopy
from wing_foils import MAIN,at_x,foil
from wreck_core import axes,vec,clip,ramp,blend,norm,dot,between,unitrows

CUT=399.
TIP=V(-12.,490.,154.)
SEAM=paint('4c4a49',.74,.22,.0,.98,'grit')
COKE=paint('17181c',.85,.03,.0,.99,'seal')
WIRE=paint('453834',.76,.17,.0,.95,'grit')
SCAR=paint('b9b29f',.55,.61,.0,.94,'grit')
FLAKE=paint('9d6243',.73,.27,.0,.99,'grit')
GLINT=paint('c8ecff',.27,.49,.0,.28,'glass')

def tile(a,name):
    x,y=a['uv'].astype('d').T*SIZE
    l,t,r,b=REGIONS[name]
    return (x>l-.13)&(x<r+.13)&(y>t-.13)&(y<b+.13)

def burn(a):
    p=a['p'].astype('d')
    x,y,z=p.T
    albedo=a['c'][:,:3].astype('d')
    rough,metal,glow,detail=a['m'].copy().T
    hot=np.maximum.reduce([between(p,c,r)for c,r in (
        ((296.,-39.,178.),(171.,122.,101.)),((-56.,53.,219.),(198.,97.,149.)),
        ((-243.,-12.,163.),(96.,105.,89.)),((74.,-359.,96.),(141.,109.,102.)),
        ((-34.,384.,153.),(176.,112.,91.)),((-517.,-123.,179.),(95.,111.,86.)))])
    coarse=.67*np.sin(.043*x+.031*y-.034*z)+.27*np.sin(.064*y-.081*z+.041*x)
    streak=.59*np.cos(.17*x-.077*y+.004*z)+.32*np.sin(.064*x+.14*y-.013*z)
    fleck=.47*np.sin(.31*x-.184*y+.24*z)+.33*np.cos(.22*z+.145*x+.184*y)
    soot=clip(.31+.89*hot+.23*coarse+.11*streak+.26*fleck)
    dust=clip(.39-.47*hot+.63*fleck-.31*coarse+.17*streak)
    ox=clip(.46+.49*np.cos(.032*x+.031*y+.064*z+.62*streak)-.19*coarse+.24*fleck-.44*soot)
    rust=blend(np.array([98.,82.,68.]),np.array([142.,82.,45.]),ox)
    rust=blend(rust,np.array([146.,142.,128.]),dust*.54)
    ember=blend(np.array([26.,25.,27.]),np.array([58.,52.,47.]),clip(.52+.49*streak+.36*fleck))
    raw=blend(rust,ember,soot)
    edge=clip((metal-.31)*1.57)*clip(.69-.41*hot+.55*fleck)
    raw=blend(raw,np.array([173.,167.,154.]),edge*.74)
    value=np.clip(albedo.mean(axis=1)/115.,.19,1.31)
    rgb=raw*np.clip(.37+.72*value+.14*fleck+.05*streak,.21,1.44)[:,None]
    # Keep panel lines and navy livery ghosted through the burned skin.
    large=tile(a,'keel')|tile(a,'wing')|tile(a,'fin')|tile(a,'under')
    restored=tile(a,'emblem')|tile(a,'serial')|tile(a,'site')|tile(a,'vent')|tile(a,'rotor')
    restored|=tile(a,'rescue')|tile(a,'brake')|tile(a,'lamp')|tile(a,'nostep')|tile(a,'tape')
    glass=tile(a,'glass')
    carbon=tile(a,'char')
    preserved=clip(.83-.56*soot+.09*dust-.08*hot+.11*fleck)
    tint=np.column_stack((1.11+.41*ox,.92+.09*ox,.81+.05*dust))
    rgb[large]=albedo[large]*preserved[large,None]*tint[large]
    dull=clip(.78-.41*soot-.16*hot+.17*dust+.09*fleck)
    rgb[restored]=albedo[restored]*dull[restored,None]*np.array([1.13,.97,.89])
    rgb[carbon]=albedo[carbon]*(.89-.29*soot[carbon,None])
    rgb[glass]=albedo[glass]*(.75+.17*streak[glass,None])
    use=tile(a,'white')
    l,t,r,b=REGIONS['grit']
    xx=.51+.41*np.sin(.024*x+.041*y+.01*z)
    yy=.48+.37*np.cos(.037*z-.012*x+.023*y)
    a['uv'][use]=np.column_stack((l+xx[use]*(r-l),t+yy[use]*(b-t)))/SIZE
    rgb[use]*=1.13
    dark=(glow>.01)&~glass
    rgb[dark]=blend(rgb[dark],np.array([31.,29.,29.]),.82)
    a['c'][:,:3]=np.clip(rgb,8,255).astype('u1')
    a['m'][:,0]=np.where(glass,.24,np.clip(.63+.14*soot+.082*streak+.061*fleck-.11*edge,.44,.98))
    a['m'][:,1]=np.where(glass,.53,np.clip(.22+.46*metal-.11*soot+.06*dust,.03,.81))
    a['m'][:,2]=0.
    a['m'][:,3]=np.where(glass,.2,.99)

def warp(p):
    x,y,z=p.T
    # Buckle at the aft service bay and torque the high fin toward the port wing.
    rear=ramp(-x,198.,321.)
    tail=(p-(-267.,0.,157.))@np.asarray(axes(10.,-7.5,-18.))+(-267.,0.,157.)
    delta=tail-p
    fin=rear*np.maximum(z-251.,0.)
    spine=between(p,(-253.,1.,164.),(49.,72.,97.))
    engine=between(p,(288.,-27.,174.),(109.,71.,102.))
    crush=between(p,(113.,-29.,267.),(98.,85.,81.))
    bend=between(p,(-65.,39.,266.),(71.,71.,62.))
    root=between(p,(-47.,127.,138.),(109.,99.,49.))
    pleat=np.sin(x*.17-y*.031+z*.013)
    run=np.sin(y*.092+x*.031-z*.079)
    dx=delta[:,0]*rear+spine*(6.*pleat+3.1*run)-27.*engine+11.*crush-19.*bend
    dy=delta[:,1]*rear+spine*(10.*run+8.*pleat)-8.1*engine-22.1*crush-11.21*bend-.54*fin
    dz=delta[:,2]*rear+spine*(7.6*run+4.*pleat)-17.3*engine-43.*crush-33.*bend-.21*fin
    dz+=-7.*root+6.6*root*run
    # A broken port spar folds back and buckles at the aileron.
    joint=ramp(-y,248.,388.)
    wing=(p-(-61.,-324.,143.))@np.asarray(axes(23.,-9.,-21.))+(-61.,-324.,143.)
    wing-=p
    dx+=joint*wing[:,0]
    dy+=joint*wing[:,1]
    dz+=joint*wing[:,2]+8.4*joint*np.sin(.027*x+.043*y)
    # The severed starboard wing hangs from one rail.
    side=ramp(y,173.,419.)
    dx-=side*27.
    dy+=side*11.
    dz+=side*(19.1-.169*x)+5.24*side*run
    # Underwing pods and nacelle meet the road before the upper works.
    belly=79.+6.2*ramp(x,108.,273.)-10.*rear
    belly+=3.8*between(p,(.0,.0,83.),(237.,53.,84.))
    dx-=7.*ramp(x,194.,372.)
    dz-=belly
    dz-=10.1*ramp(x,347.,409.)
    q=z+dz
    crush=np.maximum(-q,0.)
    dx-=.42*crush
    dy+=np.sign(y)*.28*crush
    q=np.where(q<5.,5.-5.47*(1.-np.exp((np.minimum(q,5.)-5.)/5.79)),q)
    return vec(x+dx,y+dy,q)

def blade(p):
    x,y,z=p.T
    r=np.hypot(y,z-HUB.z)
    a=np.arctan2(y,z-HUB.z)
    outer=np.maximum(r-48.,.0)
    # Slacken intact roots and curl the lower blades back under the intake.
    travel=ramp(r,42.,133.)
    fall=ramp(HUB.z-z,18.,104.)
    snap=ramp(y,-31.,-102.)*ramp(z,131.,96.)
    dx=-outer*(.37+.65*fall)-12.*np.sin(.037*r)*travel
    dy=-13.*travel*(1.13+np.cos(3.*a))+8.*snap
    dz=outer*(-.26*np.cos(a)+.11*np.sin(a))-.38*outer*fall+16.*snap
    return vec(x+dx,y+dy,z+dz)

def fragment(p):
    x,y,z=p.T
    t=ramp(y,CUT,579.)
    return vec(x+6.1*t,y-4.*t,z-12.4*t+4.4*np.sin(.024*y-.029*x))-TIP

def sever(a,i,split,positive):
    # Cut both skins and the aileron exactly along a torn rib.
    if not len(i):return a,i
    dist=(a['p'][:,1]-split)*(1. if positive else -1.)
    keep=dist[i]>=0.
    whole=i[keep.all(axis=1)]
    sliced=i[keep.any(axis=1)&~keep.all(axis=1)]
    if not len(sliced):return a,whole
    added=[];trims=[];seen={}
    def mid(x,y):
        key=(min(x,y),max(x,y))
        if key in seen:return seen[key]
        t=dist[x]/(dist[x]-dist[y])
        q=np.empty(1,dtype=DTYPE)
        for k in ('p','n','uv','c','m'):
            q[k]=(1.-t)*a[x][k].astype('d')+t*a[y][k]
        q['n']=unitrows(q['n'])
        idx=len(a)+len(added)
        seen[key]=idx
        added.append(q)
        return idx
    for tri in sliced:
        ring=[]
        for x,y in run(list(tri)):
            if dist[x]>=0.:ring.append(x)
            if (dist[x]<0.)!=(dist[y]<0.):ring.append(mid(x,y))
        trims.extend((ring[0],x,y)for x,y in zip(ring[1:],ring[2:]))
    return np.concatenate([a,*added]),np.vstack((whole,np.asarray(trims,dtype='u4')))

def spun(tag,p,rot):
    data=(DEST/('Mot'+tag+'.bwm')).read_bytes()
    sig,n,nt=struct.unpack_from('<4sII',data)
    assert sig==b'BWM1'
    a=np.frombuffer(data,dtype=DTYPE,offset=12,count=n).copy()
    i=np.frombuffer(data,dtype='<u4',offset=12+n*52,count=nt).copy().reshape(-1,3)
    a['p']=a['p']@rot+p;a['n']=a['n']@rot
    return a,i

def remove(a,i):
    g=tile(a,'glass')[i].all(axis=1)
    x,y,z=a['p'][i].mean(axis=1).T
    gap=((x>-131.)&(x<118.) & (z>201.+8.*np.sin(.063*x-.12*y)))
    gap|=((x>=117.)&(x<163.)&(y>11.)&(z>216.))
    gap|=((x<-109.)&(x>-152.)&(z>219.)&(y<-8.))
    # A second burst throws the central hoop clear over the port sill.
    hoop=(np.abs(x+11.)<6.)&(z>246.)&(y<3.)
    return i[~((g&gap)|hoop)]

def cables(a,b,n,count,drop=27.):
    for i in range(count):
        u=(i+rnd(.08,.92))/count
        p=mix(V(a),V(b),u)
        q=p+n*rnd(3.,16.)+V(rnd(-4.,4.),rnd(-3.,3.),rnd(-4.,7.))
        r=q+n*rnd(3.,14.)-Z*rnd(4.,8.)
        end=r+V(rnd(-11.,11.),rnd(-9.,9.),-drop*rnd(.48,1.18))
        pipe([p,q,r,mix(r,end,.72)+n*rnd(-5.,5.),end],rnd(.48,1.17),(WIRE,COKE,SEAM)[i%3],6)
        cylinder(end,end-Z*rnd(1.,4.),.48,SCAR,5)

def tear(center,u,v,n,w,h,depth,count,full):
    center=V(center);n=V(n).unit()
    pts=[]
    for j in range(count):
        a=tau*(j+rnd(-.19,.19))/count
        pts.append((V(u)*w*cos(a)+V(v)*h*sin(a))*rnd(.81,1.14))
    for j,(a,b) in enumerate(run(pts)):
        p=center+a;q=center+b
        d=center+.77*a+n*1.6;e=center+.77*b+n*1.6
        quad(p,q,e,d,SEAM*rnd(.79,1.37),n)
        # A skirt spans the skin curvature and sinks behind the ripped edge.
        quad(p,q,q-n*17.,p-n*17.,SEAM,(a+b).unit())
        face([center+n*.41,d,e],COKE*.67,n)
        if j%5==1:continue
        reach=depth*rnd(.48,1.31)
        tip=center+mix(a,b,rnd(.27,.73))*rnd(.48,1.17)+n*reach
        crest=center+a*.81+n*(reach*.52)
        normal=(e-d).cross(tip-d).unit()
        poly=[d,e,tip,crest]
        if full:
            prism(poly,normal*rnd(.41,1.22),FLAKE*rnd(.76,1.27))
            if j%3:bar(crest,tip,1.11,1.23,SCAR)
        else:
            face(poly,FLAKE,normal);face(poly,SEAM,-normal)

def rib(full,broken):
    # A depth rib is visible through the peeled aluminium skin. Disconnected
    # cable ends and twisted spars stay with their respective halves.
    t=-1. if broken else 1.
    plane=CUT+3. if broken else CUT-2.
    u=(plane-61.)/cosd(DIHEDRAL)
    n=Y*t
    with frame((.0,61.,124.),X,DIHEDRAL):
        pts=[foil(MAIN,u,j/16.,1)for j in range(17)]
        pts.extend(foil(MAIN,u,j/16.,-1)for j in range(16,-1,-1))
        face(pts,COKE,n)
        for x in (-65.,-37.,-16.,9.,33.,56.):
            p=at_x(MAIN,u,x,1);q=at_x(MAIN,u,x,-1)
            bar(p,q,3.8,2.4,FLAKE)
            if x in (-37.,9.,33.):
                mid=(p+q)*.5
                d=n*rnd(11.,23.)+V(rnd(-4.,3.),0.,rnd(-6.,4.))
                bar(mid-n*9.,mid+d,4.1,3.46,SEAM)
                bar(mid+d,mid+d+n*3.+Z*4.3,3.42,2.84,SCAR)
        count=15 if full else 8
        for sign in S:
            root=[foil(MAIN,u,j/count,sign)for j in range(count+1)]
            for j,(p,q)in enumerate(zip(root,root[1:])):
                e=p+n*rnd(2.,11.)+sign*Z*rnd(-2.,7.)
                f=mix(p,q,rnd(.29,.98))+n*rnd(11.,21.)+sign*Z*rnd(-6.,19.)
                col=(SEAM,FLAKE,OXIDE,SCAR)[j%4]
                skin=[p,q,f,e]
                normal=(q-p).cross(e-p).unit()
                if full:
                    prism(skin,normal*.92,col)
                    if j%3==2:bar(e,f,.81,1.12,SCAR)
                else:
                    face(skin,col,normal);face(skin,SEAM,-normal)
        if full:
            if broken:cables((-34.,u,.0),(24.,u,.0),n,3,7.)
            else:cables((-65.,u,.0),(44.,u,.0),n,8,31.)

def cabin(full):
    # Two blackened frames and their sprung harnesses are exposed where the
    # acrylic has separated from the canopy rails.
    box((0.,.0,159.),(351.,88.,18.),COKE)
    box((-159.,.0,203.),(16.,71.,65.),SEAM,2.4 if full else .0)
    for s in S:
        box((.0,41.*s,183.),(327.,12.,32.),SEAM)
        if full:
            pipe([canopy(x,s*90.)-Y*s*5.2+Z*2.7 for x in range(-151,178,31)],2.2,SEAM,7)
            for x in range(-132,164,43):
                box((x,33.6*s,189.),(39.,8.4,14.),PANEL0,1.26)
                panel((x,33.6*s,196.17),X*35.,Y*7.,VENT,Z)
                for k in (-13.,11.):
                    cap((x+k,33.*s,196.4),Z,1.6,SCAR,False)
            for x in (-123.,11.):
                bar((x,20.*s,149.),(x,20.*s,199.),5.17,4.29,COKE)
                bar((x,19.*s,199.),(x+26.,21.*s,187.),4.88,3.8,SEAM)
            for i in range(7):
                x=-114.+38.*i
                p=canopy(x,s*90.)
                r=canopy(x+26.,s*90.)
                q=p+V(rnd(2.,29.),-s*rnd(.0,7.),rnd(4.,26.))
                if i%4!=3:prism([p,r,q],Y*s*.73,GLINT)
    for x,z in ((25.,175.),(-108.,187.)):
        box((x+12.,.0,168.),(42.,37.,38.),COKE)
        with frame((x,0.,z)),frame(O,Y,rnd(-18.,21.)):
            box((.0,.0,31.),(13.,47.,76.),COKE,2.3 if full else .0)
            box((16.,.0,1.),(42.,45.,12.),SEAM)
            box((.0,.0,78.),(17.,29.,26.),PANEL0,2. if full else .0)
            if full:
                for s in S:
                    bar((-6.,23.*s,1.),(-5.,23.*s,77.),4.4,4.6,SEAM)
                    bar((-6.,23.*s,75.),(.0,12.*s,88.),5.,4.41,SEAM)
                    pipe([(.0,13.*s,76.),(11.,16.*s,68.),(17.,14.*s,49.),
                          (21.,18.*s,42.),(19.,23.*s,27.)],1.38,WIRE,6)
                    cap((7.,17.*s,53.),X,1.4,SCAR)
        with frame((x+(122. if x>0. else 104.),.0,z+33.)):
            box((.0,.0,.0),(21.,77.,39.),COKE,2.4 if full else .0)
            box((.0,.0,-43.),(17.,75.,56.),SEAM)
            if full:
                for s in S:
                    box((-11.,21.*s,6.),(3.,23.,21.),SEAM,1.)
                    panel((-12.7,21.*s,6.),Y*19.,Z*17.,OXIDE,-X)
    if full:
        cables((.0,18.,257.),(-6.,39.,241.),X,5,21.)
        cables((118.,-38.,231.),(114.,11.,227.),-X,7)
        bar((-12.,32.,202.),(-13.,59.,239.),5.4,4.2,OXIDE)
        bar((-13.,59.,239.),(-39.,91.,202.),4.3,3.7,SEAM)
        bar((-39.,91.,202.),(-76.,84.,166.),4.1,3.9,FLAKE)

def ruptures(full):
    # Deformed motor access panels and a split at the tail root.
    for x,a,w,h,d in ((266.,-22.,44.,26.,29.),(321.,21.,31.,17.,13.),
                      (-251.,41.,29.,18.,19.),(-223.,-36.,21.,16.,12.)):
        p=point(x,a,1.1);n=V(.0,sind(a),cosd(a))
        tear(p,X,n.cross(X),n,w,h,d,13 if full else 7,full)
    with frame((244.,-51.,188.),X,-37.):
        box((17.,.0,24.),(54.,3.1,57.7),OXIDE,1.52 if full else .0)
        if full:
            panel((17.,-1.64,24.),-X*41.,Z*36.,VENT,-Y)
            cables((-7.,.0,12.),(41.,.0,21.),-Y,5)
    with frame(O,axes=(X,-Y,Z)),frame((.0,61.,124.),X,DIHEDRAL):
        p=at_x(MAIN,254.,31.,1,1.2)
        tear(p,X,Y,Z,36.,29.,17.,13 if full else 7,full)
        with frame((32.,229.,17.),X,47.):
            box((.0,16.,.0),(52.,33.,2.47),FLAKE)
            if full:bar((-21.,7.,1.4),(19.,7.,1.4),1.7,1.8,SCAR)
    if full:
        for i in range(6):
            p=point(-239.+i*4.1,51.)
            pipe([p,p+V(-21.,14.,14.),p+V(-41.,17.,3.),p+V(-58.,12.,-21.)],rnd(.41,1.22),SEAM,6)
        for x,y in ((92.,139.),(-64.,-110.),(-174.,21.)):
            tear((x,y,144.),X,Y,Z,14.,8.,7.,9,True)

def build(full,broken=False):
    m=start('Tip' if broken else 'Wreck'+('' if full else 'Low'),seed=793)
    rib(full,broken)
    if not broken:
        cabin(full)
        ruptures(full)
    arr=np.frombuffer(b''.join(m.v),dtype=DTYPE).copy()
    idx=np.asarray(m.i,dtype='u4').reshape(-1,3)
    m.v=[];m.i=[];m.unique={}
    def add(a,i,prop=False):
        if not len(i):return
        used,inv=np.unique(i,return_inverse=True)
        a=a[used]
        burn(a)
        if prop:move(a,blade)
        move(a,fragment if broken else warp)
        m.i.extend((inv+len(m.v)).reshape(-1).tolist())
        m.v.extend(q.tobytes()for q in a)
    add(arr,idx)
    items=pose(turn=-.56,lift=-.69,rotor=.37,gear=.0,flaps=.39,rudder=.72,
               low=not full,power=.0,damaged=True)[-1]
    for slot,(tag,p,r,atlas) in enumerate(items):
        if slot>=(8 if full else 2):continue
        assert atlas is None
        a,i=spun(tag,p,np.asarray(r))
        if slot==0:i=remove(a,i)
        if slot==1:
            # One blade snapped between shank and tip.
            x,y,z=a['p'][i].mean(axis=1).T
            i=i[~((y<-36.)&(z>229.)&(z-HUB.z*1.04>-y*.91))]
        a,i=sever(a,i,CUT,broken)
        add(a,i,slot==1)
    correct(m)
    v=np.frombuffer(b''.join(m.v),dtype=DTYPE)
    print('bounds',v['p'].min(axis=0).round(1),v['p'].max(axis=0).round(1))
    finish(m,19 if full else 12,48.,.32)

if __name__=='__main__':
    build(True);build(False);build(True,True)
