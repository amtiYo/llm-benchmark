"""One broken front corner and a collapsed saddle for the static Q7 wreck.
Coordinates stay relative to the original ground origin. The loose right
front wheel is a separate fragment centered at the original axle.
"""
from quad_core import *
from wreck_core import axes,ramp,between,blend,clip,ink,split_large,vec
REGIONS['dust']=REGIONS['qpaint']
HEAT=[((68.,36.,53.),(62.,49.,44.)),((4.,-4.,39.),(64.,41.,54.)),((-81.,13.,67.),(31.,27.,36.))]
def tint(a,centers=HEAT,level=.16):
    # The same burned paint logic as the larger vehicles. This sheet has
    # a reserved qpaint tile for material that used to be just a flat tint.
    ink(a,centers,np.full(len(a),level,dtype='f'))
def fold(points):
    x,y,z=points.T
    nose=between(points,(75.,42.,85.),(45.,33.,36.))
    saddle=between(points,(-4.,-7.,89.),(57.,36.,39.))
    luggage=between(points,(-91.,-39.,103.),(36.,43.,23.))
    bent=ramp(z,74.,115.)
    base=ramp(x,-91.,77.)*.079+.051
    frame=between(points,(73.,43.,37.),(46.,26.,29.))
    twist=1.73*np.sin(x*.13+y*.37)+1.53*np.sin(y*.19-z*.15)
    u= x+(z-16.)*.051 -nose*(12.+twist*.7)-saddle*3.1-luggage*7.
    v= y+(z-36.)*.097 +nose*(8.+twist)-saddle*2.7-luggage*4.3+frame*6.7
    w= z -12. -x*.041-y*base
    w-= nose*(14.+2.73*twist)+4.*frame+saddle*(9.4+twist)+luggage*(11.+twist)
    w+= bent*(1.71*np.sin(x*.21-.17*y)-1.9)
    return vec(u,v,w)
def axle(point):
    x,y,z=point.T
    return vec(x+.14*z,y+.13*x,z-(x*.031+y*.096))
def helm(points):
    x,y,z=points.T
    drop=ramp(z,93.,120.)
    roll=drop*-.37*y
    return vec(x-8.*drop+roll*.37,y-6.*drop,z-9.*drop+roll*.71)
def shatter(m,item,cut=None,warp=None,bend=True,split=.0,light=.16):
    name,p,r,k,_=item
    a,i=load(name)
    transform(a,p,r,k)
    if split:a,i=split_large(a,i,split)
    if cut is not None:i=i[~cut(a['p'][i].mean(axis=1))]
    if warp:move(a,warp)
    if bend:move(a,fold)
    tint(a,level=light)
    i+=len(m.v)
    m.v.extend(v.tobytes()for v in a)
    m.i.extend(i.flatten().tolist())
def remove(p):
    x,y,z=p.T
    # Rip away the unsupported starboard flare, right lamp and strips of
    # the rear duffel. The rack remains loosely tethered to one bracket.
    hit=(y>32.+4.*np.sin(x*.31))&(x>42.+4.*np.sin(z*.39))&(z<94.)
    blown=(x>89.)&(y>23.)&(z>68.)&(z<91.)
    flap=(x< -102.)&(y< -47.)&(z<34.+.31*(x+102.)+4.*np.sin(y*.37))
    loose=(x< -69.)&(y< -4.)&(z>112.+2.73*np.sin(x*.21+y*.17))
    dash=(x>39.)&(x<79.)&(z>106.)
    return hit|blown|flap|loose|dash

def broken(t):
    x,y,z=t.T
    u=ramp(y,23.,57.)
    return vec(x+9.*u,y+4.3*u,z-2.7*u+.24*u*(x-69.))
def settle(point):
    x,y,z=point.T
    # Simulate tire sidewalls folding under the stationary weight.
    amount=ramp(z,8.,-6.)
    return vec(x+.37*amount*np.sin(.22*y),y+1.1*amount*np.sin(y*.31),np.maximum(.09+.014*z,z))
def tyre(m,item,corner,full):
    name,c,r,k,_=item
    p=np.asarray(c)
    a,i=load(name)
    ang=(16.,-31.,.0) if corner==0 else (-6.,4.,.0) if corner==2 else (12.,1.,.0)
    spin=axes(ang[0],ang[2],ang[1])
    rot=np.asarray(r)@np.asarray(spin)
    loc=fold(np.asarray([p]))[0]
    loc[2]=[24.3,.0,28.7,25.1][corner]
    transform(a,loc,rot,k)
    move(a,settle)
    tint(a,level=.13)
    i+=len(m.v)
    m.v.extend(v.tobytes()for v in a)
    m.i.extend(i.flatten().tolist())
def collapse(m):
    # Compile procedural details in a temporary group, then fold them
    # through precisely the same field as the body so they stay attached.
    first=len(m.v)
    m.unique={}
    origin=V(69.,39.,31.)
    with frame(origin,Z,-23.):
        n=V(.23,.91,.41).unit()
        p=V(5.,11.,-.0)
        cylinder(p-n*7.1,p+n*1.1,8.41,IRON,17)
        disk(p+n*1.27,n,8.2,BRAKE,18,ref=X)
        cylinder(p+n*.1,p+n*3.41,4.3,CRANK,12)
        for t in range(5):
            phi=t*72.
            a=n.orth();b=n.cross(a)
            cap(p+n*3.43+(a*cosd(phi)+b*sind(phi))*3.11,n,.61,STEEL)
    # Torn rail, dangling mudguard and crushed starboard lamp pod.
    pipe0([(39.3,29.,73.),(51.1,34.,76.),(54.1,45.,71.),(61.41,51.3,63.),
           (71.61,52.,62.),(85.,46.,58.),(90.,38.,62.)],1.27,CRANK,7)
    for i in range(15):
        u=i/14.
        a=V(40.+49.*u,32.+rnd(-1.,1.4),84.+8.*sind(180.*u))
        b=a+V(rnd(2.,6.1),rnd(4.,17.),rnd(-18.,6.1))
        c=a+V(rnd(7.,10.),.0,rnd(-1.,2.3))
        prism([a,b,c],Z*1.33,ARMOR if i%3 else CRANK)
        if i%2==1:bar(a,b,.69,.97,IRON)
    for i in range(5):
        a=V(57.+7.*i,31.,74.)
        p=[a,a+V(-2.,8.,-3.),a+V(-6.,11.,-12.),a+V(1.,16.,-20.),
           a+V(i-4.,21.,rnd(-31.,-23.))]
        pipe0(p,.54,HOSE if i%2 else IRON)
        bar(p[-1],p[-1]-Z*2.3,.51,.51,BRASS)
    # Inner face of a ripped-off decorative panel.
    path=[V(x,33.,z)for x,z in ((46.,65.),(54.,79.),(74.,85.),(86.,71.),(93.,68.),
          (90.,56.),(71.,57.),(67.,65.),(56.,58.))]
    shell(path,Y,3.37,TRIM,.81)
    for x,z in ((54.,72.),(71.,79.),(82.,69.),(84.,63.)):
        cap((x,33.11,z),Y,.84,STEEL)
        ding((x+1.71,33.21,z-2.),Y,1.56)
    # Dash missing its cowl, one loose gauge and split cable sheath.
    box((52.,.0,104.1),(14.,18.,7.11),IRON,1.63)
    with frame((47.,-7.,111.1),Z,-41.):
        cylinder(O,X*7.,5.73,IRON,11)
        ring(O,X,5.91,4.11,1.23,CRANK,13)
        disk(-X*.41,-X,4.1,MATT,13)
        bar((.0,.0,-3.),(-1.,.0,-8.),2.71,3.11,IRON)
    for i in range(5):
        pipe0([(50.,i-3.,102.),(51.+i,3.*i,109.),(56.+i,3.*i+1.,114.-i),
               (61.+i,2.*i+1.,112.-i),(66.+i,3.*i+1.,98.+rnd(-2.,8.))],.67,CABLE,5)
    # A ruptured rear bag, torn plies and the contents exposed to heat.
    box((-84.,-20.,108.),(25.,39.,10.),TWILL,3.21)
    for i in range(8):
        x=rnd(-97.,-72.);y=rnd(-39.,-3.)
        with frame((x,y,rnd(107.,111.)),Z,rnd(-34.,34.)):
            box(O,(rnd(5.,11.),rnd(6.,12.),rnd(5.,12.)),WEB,1.41)
    pipe0([(-97.,-46.,109.),(-103.,-39.,114.),(-100.,-21.,117.),
           (-103.,-7.,111.),(-105.,-1.,97.)],1.03,WEB)
    # Add shadows beneath the ripped edges using the same occlusion pass.
    a=np.frombuffer(b''.join(m.v[first:]),dtype=DTYPE).copy()
    move(a,fold)
    tint(a,level=.03)
    m.v[first:]=[v.tobytes()for v in a]
def fragments(m,full):
    first=len(m.v)
    m.unique={}
    # A loose reflector and starboard wing flakes lie under the missing tire.
    for i in range(27 if full else 5):
        x=rnd(28.,107.);y=rnd(22.,64.)
        with frame((x,y,.18),Z,rnd(-180.,180.)):
            w=rnd(.97,4.61);h=rnd(1.11,5.97)
            q=[(-w,-h*.36,.0),(-w*.26,-h,.0),(w*.71,-h*.87,.0),
               (w*.93,h*.67,.0),(-w*.47,h,.0)]
            prism(q,Z*rnd(.31,1.17),IRON if i%3 else CRANK)
    for k in range(2 if full else 1):
        p=V(87.+k*6.1,59.-k*12.,1.3)
        path=[p,p+V(9.,1.34,.0),p+V(14.,6.,.0),p+V(14.,12.,.0),p+V(11.,16.,.0)]
        pipe0(path,1.16,CRANK,6)
    a=np.frombuffer(b''.join(m.v[first:]),dtype=DTYPE).copy()
    tint(a,level=.09)
    m.v[first:]=[v.tobytes()for v in a]
def column(m,full):
    # Bent center spindle embedded into the tank cowl at both resolutions.
    first=len(m.v)
    m.unique={}
    bar((47.,.0,93.),(34.,-6.,109.),7.11,7.71,IRON,.41 if full else .0)
    if not full:
        bar((59.,19.,42.),(81.,57.,29.),6.11,8.,IRON)
        cylinder((80.,55.,27.),(80.,59.,27.),8.3,CRANK,8)
        bar((57.,17.,84.),(61.,47.,58.),3.,3.41,IRON)
        box((52.,.0,103.),(13.,14.,7.),IRON)
        box((-81.,-21.,107.),(27.,31.,10.),WEB)
    a=np.frombuffer(b''.join(m.v[first:]),dtype=DTYPE).copy()
    move(a,fold)
    tint(a,level=.07)
    m.v[first:]=[v.tobytes()for v in a]
def wreck(full):
    m=start('Wreck' if full else 'WreckLow',371)
    cam,rot,items,man=pose(steer=.91,wheels=(6.,2.,3.,7.),damage=True,low=not full)
    shatter(m,items[0],cut=remove,split=27. if full else 31.)
    shatter(m,items[1],warp=helm)
    for k,item in enumerate(items[2:6]):
        if k!=1:tyre(m,item,k,full)
    if full:
        for j,item in enumerate(items[6:14]):
            shatter(m,item,warp=broken if j//2==1 else None)
        collapse(m)
    column(m,full)
    fragments(m,full)
    a=np.frombuffer(b''.join(m.v),dtype=DTYPE).copy()
    below=a['p'][:,2]<.0
    a['p'][below,2]=.04
    m.v=[v.tobytes()for v in a]
    finish(m,31 if full else 14,17.,.46)
def fragment():
    m=start('Debris',157)
    item=('MotQuadTire',O,AX,V(1.,1.,1.),'MotQuad')
    shatter(m,item,warp=axle,bend=False,light=.23)
    for k in range(5):
        a=k*72.
        p=V(4.31*cosd(a),-12.,4.31*sind(a))
        cylinder(p,p-Y*rnd(1.,2.7),.71,CRANK,7)
    finish(m,24,13.,.37)
def build():
    for full in (True,False):wreck(full)
    fragment()
if __name__=='__main__':build()

