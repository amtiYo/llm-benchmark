"""Static aftermath of the Cairn 74. Burnt optics, wrecked running gear and a
dislodged turret. The same deformation is applied to both detail levels."""
from tank_core import *
from wreck_core import axes,vec,clip,ramp,blend,norm,dot,between
from tank_tracks import shoe

YAW=-26.
BANK=-6.5
SINK=5.25
SHIFT=V(-18.,13.,-5.)
ROTOR=np.asarray(axes(0,0,YAW),float)
FALL=np.asarray(axes(BANK,SINK),float)
STAIN=paint('b68967',.74,.22,0,.98,'grit')
COAL=paint('17191c',.84,.06,0,.99,'grit')
SOOT=paint('343436',.79,.16,0,.97,'milled')
BURNT=paint('864e2f',.78,.27,0,.94,'grit')

def heat(v):
    """Soot, coarse oxidation and directionally streaked ash. Keep the
    existing wheel and marking UVs. Replace camouflage with a rusted tile."""
    p=v['p'].astype(float);x,y,z=p.T
    albedo=v['c'][:,:3].astype(float)
    uv=v['uv'].astype(float)*SIZE
    def tile(name):
        x1,y1,x2,y2=REGIONS[name]
        u,w=uv.T
        return (u>=x1-.13)&(u<=x2+.13)&(w>=y1-.13)&(w<=y2+.13)
    # Continuous over pieces, including their common welded boundaries.
    hot=np.maximum.reduce((between(p,(-203.,62.,139.),(182.,166.,154.)),
                           between(p,(74.,-92.,159.),(165.,123.,146.)),
                           between(p,(49.,91.,213.),(99.,85.,117.)),
                           between(p,(-198.,-138.,115.),(156.,113.,97.))))
    band=.53*np.sin(.043*x+.031*y-.034*z)+.38*np.sin(.064*y-.081*z+.041*x)
    run=.59*np.cos(.173*x-.073*y+.007*z)+.39*np.sin(.064*x+.14*y-.013*z)
    speck=.46*np.sin(.311*x-.183*y+.241*z)+.31*np.cos(.227*z+.145*x+.184*y)
    soot=clip(.21+.83*hot+.31*band+.07*run+.23*speck)
    dust=clip(.43+.62*speck-.31*band+.2*run-.34*hot)
    oxide=clip(.34+.37*np.cos(.032*x+.031*y+.064*z+.62*run)-.17*band+.25*speck-.56*soot)
    rust=blend(np.array([73.,62.,53.]),np.array([137.,74.,38.]),oxide)
    rust=blend(rust,np.array([140.,136.,121.]),dust*.54)
    char=blend(np.array([25.,26.,28.]),np.array([53.,47.,42.]),clip(.52+.51*run+.29*speck))
    raw=blend(rust,char,soot)
    rough,metal,glow,detail=v['m'].copy().T
    edges=clip((metal-.32)*1.44)*clip(.69-.47*hot+.51*speck)
    raw=blend(raw,np.array([163.,153.,138.]),edges*.76)
    intensity=np.clip(albedo.mean(axis=1)/115.,.23,1.23)
    rgb=raw*np.clip(.27+.77*intensity+.15*speck+.04*run,.24,1.39)[:,None]
    # Field paint and larger side panels use a dedicated ash and rust sheet.
    for name in ('field','apron','fabric','weave'):
        use=tile(name)
        if not use.any():continue
        l,t,r,b=REGIONS[name]
        q=(uv[use]-np.array((l,t)))/np.array((r-l,b-t))
        # Sampling stays in this tile on every triangle.
        l,t,r,b=REGIONS['rusted']
        v['uv'][use]=(np.array([l,t])+q*np.array([r-l,b-t]))/SIZE
        base=np.clip(albedo[use].mean(axis=1)/188.,.35,1.13)
        tone=np.clip(.86-.46*soot[use]+.17*dust[use]+.11*speck[use],.28,1.07)
        rgb[use]=(base*tone)[:,None]*np.array([218.,244.,255.])
    # Untiled brackets and edges receive an added world-space scuff layer.
    use=tile('white')
    l,t,r,b=REGIONS['grit']
    xx=.51+.42*np.sin(.024*x+.041*y+.01*z)
    yy=.48+.37*np.cos(.037*z-.012*x+.023*y)
    v['uv'][use]=np.column_stack((l+xx[use]*(r-l),t+yy[use]*(b-t)))/SIZE
    rgb[use]*=1.1
    # Keep identification possible at a distance through char and mud.
    restored=tile('platoon')|tile('hull')|tile('unit')|tile('watch')|tile('weight')|tile('chev')
    restored|=tile('road')|tile('sprocket')|tile('pin')|tile('louver')|tile('mesh')|tile('shoe')
    keep=np.clip(.82-.36*soot-.11*hot+.19*dust+.09*speck,.32,.94)
    rgb[restored]=keep[restored,None]*albedo[restored]*np.array([1.13,.97,.94])
    rgb[glow>.01]=blend(rgb[glow>.01],np.array([32.,32.,33.]),.81)
    v['c'][:,:3]=np.clip(rgb,8,255).astype('u1')
    v['m'][:,0]=np.clip(.63+.14*soot+.084*run+.061*speck-.09*edges,.43,.98)
    v['m'][:,1]=np.clip(.18+.46*metal-.121*soot+.062*dust,.03,.81)
    v['m'][:,2]=0.
    v['m'][:,3]=.99

def lower(p):
    x,y,z=p.T
    aft=between(p,(-223.,163.,100.),(104.,58.,91.))
    fore=between(p,(108.,-175.,88.),(88.,62.,103.))
    deck=between(p,(-249.,-46.,148.),(116.,96.,49.))
    shoulder=between(p,(-271.,-173.,81.),(83.,68.,71.))
    sag=8.7+6.6*ramp(-x,-241.,239.)+2.17*np.sin(.017*x+.016*y)
    plated=ramp(z,4.,121.)
    join=ramp(np.abs(y),107.,152.)*ramp(z,67.,11.)
    dx=(9.*aft-4.1*fore+7.13*deck-5.3*shoulder)*plated
    dy=(12.*fore-28.*aft+11.*shoulder-3.1*deck)*plated
    dy+=join*(17.1*between(p,(-221.,142.,14.),(104.,64.,67.))-
              8.93*between(p,(109.,-141.,19.),(91.,81.,48.)))
    dz=-(sag+14.7*fore+12.6*aft+18.28*deck+9.1*shoulder)*plated
    dz+=(5.94*fore+5.78*aft+4.74*deck)*np.sin(x*.068-y*.026+z*.034)*plated
    return vec(x+dx,y+dy,z+dz)

def capsize(p):
    # Local +X follows the jammed barrel. Tilt, shift, then bend the two
    # slender aerials independently above the stowage basket.
    local=(p-ARMOR)@ROTOR.T
    x,y,z=local.T
    tail=ramp(-x,66.,111.)*np.maximum(z-133.,0.)
    antenna=np.maximum(tail-16.,0.)
    crush=between(local,(5.,61.,145.),(47.,41.,42.))
    hole=between(local,(-139.,-127.,69.),(62.,58.,67.))
    hit=between(local,(101.,85.,65.),(54.,63.,61.))
    bend=(np.maximum(x-309.,0.)/350.)**1.87
    dx=4.2*hole-17.5*hit+4.6*crush-.92*antenna
    dy=11.46*hole+5.17*hit+14.27*crush+antenna*np.sign(y)*.49+17.6*bend
    dz=-19.92*crush+7.18*hole-8.74*hit-.97*antenna-53.91*bend
    return vec(x+dx,y+dy,z+dz)@FALL@ROTOR+ARMOR+SHIFT

def buckle(center,right,up,n,w,h,depth,count,full):
    # Dish with a torn, peeled lip and an abraded undercoat.
    center=V(center);n=V(n)
    ends=[]
    for j in range(count):
        a=tau*(j+rnd(-.19,.19))/count
        ends.append((V(right)*w*cos(a)+V(up)*h*sin(a))*rnd(.82,1.12))
    for j,(a,b) in enumerate(run(ends)):
        outer=center+a
        edge=center+b
        u=center+.73*a+n*1.6;v=center+.73*b+n*1.6
        quad(outer,edge,v,u,SOOT*rnd(.79,1.37),n)
        face([center+n*.41,u,v],COAL*.67,n)
        if j%5==1:continue
        d=depth*rnd(.48,1.31)
        tip=center+mix(a,b,rnd(.27,.73))*rnd(.43,1.12)+n*d
        peak=center+a*.75+n*(d*.52)
        normal=(v-u).cross(tip-u).unit()
        poly=[u,v,tip,peak]
        if full:
            prism(poly,normal*rnd(.41,1.22),BURNT*rnd(.76,1.27))
            if j%3:bar(peak,tip,1.11,1.23,STAIN)
        else:
            face(poly,STAIN,normal);face(poly,SOOT,-normal)

def shroud(full):
    # Exposed deck grille, rolled-back access door and torn fan housing.
    with frame((-241.,-33.,164.)):
        cylinder((0.,0.,-18.),(0.,0.,2.6),37.,SOOT,14)
        disk((0.,0.,2.81),Z,32.1,COAL,16)
        buckle((2.,.0,2.51),X,Y,Z,53.,39.,23.,13 if full else 8,full)
        with frame((-14.,-41.,.0),X,52.):
            box((.0,16.,.0),(82.,53.,7.31),REDHOT,1.71 if full else .0)
            for i in range(-2,3):
                y=15.8+i*8.6
                box((.0,y,4.6),(72.,4.71,4.2),SOOT)
        if full:
            for i in range(7):
                x=rnd(-42.,48.)
                pipe([(x,21.,-4.),(x+2.,16.,6.),(x-1.,9.,rnd(9.,19.)),
                    (x+4.,3.,rnd(6.,15.)),(x+7.,-4.,rnd(3.,11.))],rnd(.41,1.33),BURNT,6)
    for s,x in ((1,-207.),(-1,126.)):
        with frame((x,174.*s,103.),axes=(X,Y*s,Z)):
            with frame((-37.,5.,12.),X,rnd(18.,42.)):
                # One surviving hinge holds up a bent fragment of the skirt.
                outline=[(-3.,29.),(31.,21.),(48.,-9.),(23.,-2.),(7.,-26.),(-6.,-18.)]
                facet([V(a,.0,z) for a,z in outline],Y,6.1,REDHOT,1.11 if full else .0)
                if full:
                    for q in (-11.,13.):hexnut((2.,.0,q),Y,2.,STAIN)
            buckle((26.,5.2,-4.),X,Z,Y,18.,24.,16.,11 if full else 6,full)
            if full:
                for i in range(7):
                    a=-33.+11.*i
                    pipe([(a,.0,18.),(a+2.,8.,8.),(a+7.,7.,-5.),(a+4.,9.,-21.),
                        (a-3.,12.,rnd(-51.,-31.))],rnd(.53,1.57),CABLE,6)
    # A stretched section slumps away from the right rear sprocket. Dropped
    # links still attached by a single pin lead down to ground level.
    path=[(-337.,141.,88.),(-349.,148.,71.),(-347.,162.,54.),(-337.,177.,41.),
          (-325.,188.,31.),(-312.,197.,22.),(-299.,202.,14.),(-285.,204.,7.9),
          (-269.,207.,6.),(-253.,211.,5.9),(-237.,213.,5.9),(-221.,213.,6.1)]
    for j,(a,b) in enumerate(zip(path,path[1:])):
        p=V(a);q=V(b)
        x,y,z=local_frame(q-p,Z)
        with frame((p+q)*.5,axes=(x,y,z)):
            if full:shoe(j<4)
            else:box(O,((q-p).length(),59.,7.8),BURNT)
    if full:
        for i in range(6):
            with frame((-195.+23.*i,187.+rnd(.0,28.),rnd(2.94,5.1)),Z,rnd(-34.,41.)):
                box((0.,.0,1.71),(rnd(11.,21.),rnd(7.,19.),5.26),STAIN,1.)
                box((.0,.0,4.21),(rnd(4.,13.),3.8,2.86),SOOT)
        # Kinked front mud flap, peeled free of its bracket.
        bar((355.,-168.,79.),(381.,-194.,42.),15.,3.2,SOOT)
        bar((381.,-194.,42.),(374.,-171.,14.),17.,4.1,SOOT)
        buckle((333.,-176.,104.),X,Z,-Y,22.,27.,11.,11,True)

def collar(full):
    with frame(ARMOR,Z,YAW):
        cylinder((2.,0.,-26.),(2.,0.,1.4),99.1,COAL,21 if full else 12)
        ring((.0,.0,-3.3),Z,112.,92.,5.,SOOT,21 if full else 12)
        if full:
            for i in range(18):
                with frame(O,Z,20.*i):
                    box((102.,0.,-6.),(9.4,8.2,11.4),BURNT)
                    bolt((112.,0.,-3.),X,1.76,STAIN,6)
        # The access cover is torn off its seat, resting on the catch.
        with frame((-28.,-59.,119.)):
            disk((.0,.0,-1.34),Z,29.8,COAL,16)
            ring((.0,.0,-2.14),Z,31.7,28.6,2.6,SOOT,16)
            buckle((1.,4.,.0),X,Y,Z,28.,23.,16.,13 if full else 7,full)
            with frame((1.,-27.,-3.),X,-74.):
                cylinder((.0,-29.,-2.),(.0,-29.,2.),27.6,REDHOT,14)
                disk((.0,-29.,2.14),Z,23.,SOOT,13)
                if full:
                    ring((.0,-29.,2.6),Z,25.17,23.41,1.9,STAIN,17)
                    handle((-11.,-41.,2.),(11.,-41.,2.),Z,4.71,1.61,IRON,7)
        buckle((68.,131.,49.),X,Z,Y,24.,31.,16.,12 if full else 7,full)
        if full:
            buckle((-122.,-147.,61.),X,Z,-Y,29.,21.,17.,13,True)
            for i in range(5):
                x=-159.+i*12.
                pipe([(x,-141.,79.),(x+3.,-151.,71.),(x+4.,-151.,53.),
                      (x-4.,-159.,41.),(x+5.,-167.,rnd(14.,42.))],rnd(.54,1.29),SOOT,6)
            # Torn mesh stowage frame.
            bar((-198.,87.,51.),(-265.,93.,24.),4.,3.4,SOOT)
            bar((-265.,93.,24.),(-214.,31.,57.),4.31,4.,SOOT)
            bar((-214.,31.,57.),(-247.,14.,42.),4.,4.,BURNT)

def loaded(tag):
    data=(DEST/('Mot'+tag+'.bwm')).read_bytes()
    sig,n,nt=struct.unpack_from('<4sII',data)
    assert sig==b'BWM1'
    a=np.frombuffer(data,dtype=DTYPE,offset=12,count=n).copy()
    i=np.frombuffer(data,dtype='<u4',offset=12+n*52,count=nt).copy().reshape(-1,3)
    return a,i

def build(full):
    m=open_mesh('Wreck'+('' if full else 'Low'),seed=375)
    verts=[];indices=[];num=0
    def add(a,i,shape):
        nonlocal num
        move(a,shape);heat(a)
        verts.append(a);indices.append(i+num)
        num+=len(a)
    for extra,shape in ((shroud,lower),(collar,capsize)):
        m.v=[];m.i=[];m.unique={}
        extra(full)
        a=np.frombuffer(b''.join(m.v),dtype=DTYPE).copy()
        i=np.asarray(m.i,dtype='u4').reshape(-1,3)
        add(a,i,shape)
    items=pose(yaw=YAW,pitch=-9.5,fire=.54,course=27.,travel=6.7,damaged=True,low=not full)[-1]
    for slot,(tag,p,r,atlas) in enumerate(items):
        assert atlas is None
        a,i=loaded(tag);r=np.asarray(r)
        a['p']=a['p']@r+p;a['n']=a['n']@r
        if tag in ('TankRoad','TankDrive','TankIdler'):
            # Remove walls and axle ends concealed inside the hull.
            center=a['p'][i].mean(axis=1)
            i=i[(np.abs(center[:,1])>119.)|(center[:,2]<43.)]
            if slot in (4,8):
                # One wheel at each torn skirt is skewed outward on a bent arm.
                side=1 if slot==4 else -1
                ids=side*a['p'][:,1]>0.
                axis=np.asarray((p.x,side*SPAN,p.z))
                rot=np.asarray(axes(side*(-17.),0.,-12.*side))
                a['p'][ids]=(a['p'][ids]-axis)@rot+axis+np.array((8.,side*17.,5.31))
                a['n'][ids]=a['n'][ids]@rot
        if tag in ('TankRun','TankRamp'):
            q=a['p'][i].mean(axis=1)
            i=i[(q[:,2]>1.1) & ((np.abs(q[:,1])>150.) | (q[:,2]>13.))]
        if tag in ('TankHead','TankHeadHit','TankHeadLow','TankBarrel','TankMantlet','TankGunLow'):
            add(a,i,capsize)
        else:add(a,i,lower)
    v=np.concatenate(verts);i=np.concatenate(indices)
    p=v['p'][i].astype('d')
    fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    flip=dot(fn,v['n'][i].mean(axis=1))>0.
    i[flip]=i[flip,::-1]
    i=i[norm(fn)>1e-6]
    used,inv=np.unique(i,return_inverse=True)
    v=v[used]
    m.v=[x.tobytes() for x in v];m.i=inv.astype('u4').reshape(-1).tolist()
    print('bounds',v['p'].min(axis=0).round(1),v['p'].max(axis=0).round(1))
    finish(m,19 if full else 13,52.,.31)

if __name__=='__main__':
    build(True);build(False)
