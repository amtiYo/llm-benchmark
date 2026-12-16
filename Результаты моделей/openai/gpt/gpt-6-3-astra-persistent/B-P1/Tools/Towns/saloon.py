"""Maré 67, a stationary island sedan abandoned beside the coast road.

The shell is lofted from belt-line stations. Door outlines, rust and arch beads
follow the stampings so flourishes on the bent panels stay in the same plane
at every steering angle and level of detail.
"""
from service import *
from operations import trace

FOG=Mat('a7aa92',.568,.194,0.,4,.559)
SURF=Mat('4f928b',.402,.331,0.,4,.633)
DEAD_PAINT=Mat('82aa9d',.575,.171,0.,4,.694)
MEMPHIS=Mat('387f7d',.441,.318,0.,4,.644)
SOOT=Mat('292d2c',.718,.122,0.,4,.816)
COACH=Mat('e5d7af',.458,.223,0.,4,.584)
PIPING=Mat('947553',.561,.121,0.,3,1.714)
BROCADE=Mat('a47e50',.832,0.,0.,3,1.126)
PIT=Mat('6b4028',.944,.119,0.,4,1.361)
ROT=Mat('984c28',.836,.103,0.,4,1.439)
CHIP=Mat('c8803d',.735,.164,0.,4,1.83)
PRIMER=Mat('c2bc9f',.73,.176,0.,4,1.774)
GLARE=Mat('436c78',.138,.722,0.,5)
SHADOW=Mat('243a40',.193,.649,0.,5)
SPLINTER=Mat('aad8cc',.213,.592,.038,5)
HAIRLINE=Mat('779996',.357,.432,0.,5)
PALE_LAMP=Mat('eccf91',.285,.591,.046,5)
INDICATOR=Mat('e69132',.245,.469,.082,5)
REFLEX=Mat('9f3524',.241,.383,.082,5)
# Longitudinal stations give the half-width, sill, belt and centre heights.
BUCK=((-2.26,.738,.357,.873,.921),(-2.218,.831,.302,.913,.957),
      (-2.109,.876,.239,.927,.968),(-1.843,.893,.213,.928,.981),
      (-1.396,.904,.206,.926,.986),(-.869,.906,.201,.916,.983),
      (-.219,.911,.201,.916,.971),(.671,.913,.212,.917,.964),
      (1.094,.907,.221,.913,.957),(1.428,.902,.223,.907,.947),
      (1.883,.893,.231,.883,.913),(2.074,.869,.251,.858,.881),
      (2.182,.818,.324,.826,.85),(2.23,.741,.363,.789,.831))
SWAGE=((0,.063),(.139,.021),(.273,.009),(.586,.0),(.749,.003),(.911,.011),(1,.043))
AXLES=(-1.424,1.409)
RAD=.401
FENDER=.341
REAR=-1.372
FORE=1.006


def blend(stations,x):
    if x<=stations[0][0]:
        return stations[0][1:]
    for p,q in zip(stations,stations[1:]):
        if x<=q[0]:
            t=(x-p[0])/(q[0]-p[0])
            return tuple(m+(n-m)*t for m,n in zip(p[1:],q[1:]))
    return stations[-1][1:]

def side(x,t,right=True):
    w,lo,hi,_=blend(BUCK,x)
    y=w-blend(SWAGE,t)[0]
    dent=0.
    if right:
        dent=.044*math.exp(-((x+.716)/.239)**2-((t-.496)/.189)**2)
        dent+=.022*math.exp(-((x+.457)/.116)**2-((t-.417)/.136)**2)
    return (x,y-dent,lo+t*(hi-lo))

def bonnet(x,v):
    w,_,belt,crown=blend(BUCK,x)
    return (x,(w-.043)*v,belt+(crown-belt)*(1.-abs(v)**3.57))

def uv_normal(fn,u,v,hint):
    du=sub(fn(u+.001,v),fn(u-.001,v))
    dv=sub(fn(u,v+.001),fn(u,v-.001))
    n=unit(cross(du,dv))
    return n if dot(n,hint)>0 else mul(n,-1)

def inside(l,r,i,n):
    return l+(r-l)*i/n


def patch(g,fn,u0,u1,v0,v1,nu,nv,col,hint,light=None,gap=0.,scale=(1.,1.)):
    vertices={}
    for i in range(nu+1):
        for j in range(nv+1):
            u,v=inside(u0,u1,i,nu),inside(v0,v1,j,nv)
            normal=uv_normal(fn,u,v,hint)
            p=add(fn(u,v),mul(normal,gap))
            uv=u*scale[0],v*scale[1]
            vertices[i,j]=(p,normal,uv,light(u,v) if light else 1.)
            if i and j:
                keys=((i-1,j-1),(i,j-1),(i,j),(i-1,j))
                pts,normals,uvs,tint=zip(*(vertices[k] for k in keys))
                g.poly(pts,col,hint,uvs,normals,tint)


def outline(g,fn,pts,col,hint,offset=.003):
    if len(pts)<3:
        return
    q=[]
    for p in pts:
        if not q or math.dist(q[-1],p)>.00001:
            q.append(p)
    if math.dist(q[-1],q[0])<.00001:
        q.pop()
    if len(q)<3:
        return
    positions=[]
    normals=[]
    for u,v in q:
        n=uv_normal(fn,u,v,hint)
        positions.append(add(fn(u,v),mul(n,offset)))
        normals.append(n)
    g.poly(positions,col,hint,q,normals)


def swathe(g,fn,a,b,width,col,hint,offset=.003,n=1):
    """Narrow line in the parameter space of an existing body panel."""
    u,v=b[0]-a[0],b[1]-a[1]
    d=math.hypot(u,v)
    if d<.00001:
        return
    d0,d1=width if isinstance(width,tuple) else (width,width)
    old=None
    for i in range(n+1):
        t=i/n
        w=.5*(d0+(d1-d0)*t)
        x,y=a[0]+t*u,a[1]+t*v
        p,q=(x+v/d*w,y-u/d*w),(x-v/d*w,y+u/d*w)
        if old:
            outline(g,fn,[*old,q,p],col,hint,offset)
        old=(p,q)


def arch_point(cx,a):
    return cx-RAD*cos(a),FENDER+RAD*.993*sin(a)

def wheel_cut(x0,x1):
    for cx in AXLES:
        if abs(.5*(x0+x1)-cx)<RAD-.000001:
            return cx
    return None

def opening(cx,x):
    if cx is None:
        return 0.
    floor=FENDER+.993*sqrt(max(0.,RAD**2-(x-cx)**2))
    w,lo,hi,z=blend(BUCK,x)
    return (floor-lo)/(hi-lo)

def panels(g,right):
    """Clip each skin strip against the two wheel-arch profiles. Centred
    door dents draw extra stations where the side pressing changes most."""
    n=16 if g.near else 9 if g.mid else 5
    xs=[b[0] for b in BUCK]
    if g.near:
        xs.extend([-.997,-.91,-.803,-.728,-.601,-.511,-.418,-.316,-.077,.315,.511,.917])
    elif not g.mid:
        xs=[xs[i] for i in (0,2,4,6,9,11,13)]
    for cx in AXLES:
        xs+=[arch_point(cx,pi*i/n)[0] for i in range(n+1)]
    xs=sorted(set(xs))
    thresholds=[.0,.068,.139,.273,.41,.511,.586,.749,.814,.911,1.] if g.near else (
                [0.,.177,.586,.911,1.] if g.mid else [0.,.653,1.])
    def state(x,t):
        return side(x,t,right)
    for x0,x1 in zip(xs,xs[1:]):
        cx=wheel_cut(x0,x1)
        l0,l1=opening(cx,x0),opening(cx,x1)
        for t0,t1 in zip(thresholds,thresholds[1:]):
            poly=[(x0,t0),(x1,t0),(x1,t1),(x0,t1)]
            if max(l0,l1)>t0:
                cut=[]
                for p,q in zip(poly,poly[1:]+poly[:1]):
                    u=p[1]-l0-(l1-l0)*(p[0]-x0)/(x1-x0)
                    v=q[1]-l0-(l1-l0)*(q[0]-x0)/(x1-x0)
                    if u>=-.000001:
                        cut.append(p)
                    if u*v<0 and min(abs(u),abs(v))>.000001:
                        k=u/(u-v)
                        cut.append((p[0]+k*(q[0]-p[0]),p[1]+k*(q[1]-p[1])))
                poly=cut
            if len(poly)<3:
                continue
            c=SURF if x0>-1.032 or x0< -1.834 or not right else MEMPHIS
            if t1<=.139:
                c=MEMPHIS.tint(.681)
            elif t0>=.911:
                c=DEAD_PAINT
            normals=[uv_normal(state,u,v,Y) for u,v in poly]
            tone=[.693+.328*v+.069*noise(u,v,23) for u,v in poly]
            g.poly([state(u,v) for u,v in poly],c,Y,poly,normals,tone)
        if cx is None:
            a,b=state(x0,0),state(x1,0)
            g.poly((a,b,(x1,.499,b[2]),(x0,.499,a[2])),SOOT,NZ)
    for cx in AXLES:
        # The lower arch returns into the rocker at both ends.
        path=[(cx-RAD,0.)]
        arc=[]
        for i in range(n+1):
            x,z=arch_point(cx,i*pi/n)
            t=opening(cx,x)
            arc.append((x,t))
        path.extend(arc)
        path.append((cx+RAD,0.))
        for i,((x,u),(v,t)) in enumerate(zip(path,path[1:])):
            p,q=state(x,u),state(v,t)
            axis=(cx-(x+v)*.5,0.,FENDER-(p[2]+q[2])*.5)
            g.poly((p,q,(q[0],.509,q[2]),(x,.509,p[2])),SOOT,axis)
            if g.near:
                def raised(j):
                    a,b=path[j]
                    s=.0 if j==0 else pi if j==n+2 else pi*(j-1)/n
                    return a-.028*cos(s),b+.044*sin(s)
                outer=raised(i),raised(i+1)
                outline(g,state,[(x,u),(v,t),outer[1],outer[0]],DEAD_PAINT.edge(),Y,.004)
        if g.mid:
            g.cable([add(state(x,u),(0,.008,0)) for x,u in path],.013,WHEEL if right else FOG,6 if g.near else 4)
    if g.mid:
        body_trim(g,state,right)


def body_trim(g,fn,right):
    rear=[(-.856,.143),(-.903,.478),(-1.003,.676),(-1.09,.998)]
    for a,b in zip(rear,rear[1:]):
        swathe(g,fn,a,b,.012,SOOT,Y,.006,5 if g.near else 2)
    for x in (-.253,.814):
        swathe(g,fn,(x,.121),(x+.017,.998),.012,SOOT,Y,.006,9 if g.near else 5)
    swathe(g,fn,(-2.166,.831),(2.127,.831),.057,BALLAST,Y,.004,28 if g.near else 11)
    swathe(g,fn,(-2.174,.846),(2.133,.846),.017,CHROME,Y,.008,31 if g.near else 11)
    swathe(g,fn,(-1.,.139),(.983,.139),.057,SASH,Y,.012,16 if g.near else 5)
    swathe(g,fn,(-1.,.149),(.983,.149),.019,ALLOY,Y,.019,11)
    for x in (-.875,-.089):
        p=fn(x,.722)
        g.box(add(p,(0,.017,0)),(.181,.032,.055),SOOT,.014)
        g.box(add(p,(0,.043,.005)),(.151,.046,.026),CHROME,.011)
        if g.near:
            g.cyl(add(p,(.142,0,0)),add(p,(.142,.022,0)),.019,ALLOY,9)
            g.box(add(p,(.141,.024,0)),(.008,.003,.021),ONYX)
    for x in (-2.118,2.018):
        p=fn(x,.67)
        tilt=math.degrees(math.atan2(fn(x+.041,.67)[1]-fn(x-.041,.67)[1],.082))
        with g.frame(p,yaw=tilt):
            g.box((0,.007,0),(.146,.026,.067),WHEEL,.009)
            g.box((0,.022,0),(.114,.013,.046),INDICATOR if x>0 else REFLEX,.006)
    if not g.near:
        return
    swathe(g,fn,(-2.173,.962),(2.117,.962),.009,COACH,Y,.008,37)
    for x in (-.594,.559):
        swathe(g,fn,(x-.28,.203),(x+.28,.203),.009,DEAD_PAINT,Y,.007,7)
    for cx in AXLES:
        for i in range(10):
            t=pi*(i+.58)/10.
            x,_=arch_point(cx,t)
            v=opening(cx,x)
            a,b=x-.027*cos(t),v+.043*sin(t)
            c,d=x-.052*cos(t),v+.071*sin(t)
            swathe(g,fn,(a,b),(c,d),(.014,.007),PIT if i%3 else ROT,Y,.009)
    if not right:
        # Service flap under the rear belt moulding.
        border=[(-1.932,.417),(-1.823,.543),(-1.845,.692),(-2.019,.704),(-2.068,.527),(-2.018,.421)]
        for a,b in zip(border,border[1:]+border[:1]):
            swathe(g,fn,a,b,.012,NIGHT,Y,.006,2)
    for i in range(4):
        x=1.862+i*.052
        swathe(g,fn,(x,.371),(x-.043,.561),.027,SOOT,Y,.007,2)
    corrosion(g,fn,right)


def chip(g,fn,x,t,w,h,seed,hint=Y,depth=.009):
    """Feathered primer, ochre border and iron oxide around a meandering peel."""
    a,b=w*.451,h*.422
    n=9
    edges=[]
    for j in range(n+1):
        u=(j/n-.5)*2
        k=(.113+.887*abs(sin(pi*j/n))**.63)*(.64+.502*noise(seed,j,61))
        lean=(noise(seed,j)-.5)*.436*b
        hi=t+b*k*(.457+.543*noise(seed,j,20))+lean
        lo=t-b*k*(.381+.642*noise(seed,j,21))+lean
        edges.append((x+a*u,lo,hi))
    for j,((u,lo,hi),(v,o,p)) in enumerate(zip(edges,edges[1:])):
        center=.5*(hi+lo)
        mid=.5*(o+p)
        def band(f):
            return ((u,center+(lo-center)*f),(v,mid+(o-mid)*f),
                    (v,mid+(p-mid)*f),(u,center+(hi-center)*f))
        outline(g,fn,band(1.),PRIMER.tint(.828),hint,depth)
        outline(g,fn,band(.833),ROT.vary(seed+j,.19),hint,depth+.0015)
        outline(g,fn,band(.351),PIT.vary(seed+j),hint,depth+.0029)
        if not j%2:
            q=.013+noise(j,seed)*.022
            v=t+(-1 if j%4 else 1)*h*.539
            outline(g,fn,[(u,v),(u+q,v+.004),(u+.618*q,v+.017)],CHIP,hint,depth+.0018)
    for j in range(13):
        dx=x+a*2.849*(noise(seed,j,14)-.5)
        dy=t+b*3.072*(noise(seed,j,13)-.5)
        r=.002+.008*noise(seed,j,11)
        outline(g,fn,[(dx-r,dy),(dx,dy-.729*r),(dx+1.176*r,dy+.296*r),(dx,dy+1.82*r)],
                PIT if j%2 else ROT,hint,depth+.0037)

def corrosion(g,fn,right):
    seed=157 if right else 382
    for j,(x,t,w,h) in enumerate(((-2.037,.249,.197,.167),(-.831,.261,.227,.144),
                                    (.111,.221,.329,.074),(.739,.309,.251,.141),
                                    (2.076,.206,.164,.143),(-1.357,.869,.182,.101))):
        chip(g,fn,x,t,w,h,seed+j)
    if right:
        chip(g,fn,-.541,.516,.381,.113,631)
        for j in range(8):
            x=-.873+j*.083
            swathe(g,fn,(x,.651-.042*j),(x+.271,.693-.041*j),(.013,.003),PRIMER,Y,.016,5)
    for i in range(31):
        x=-.945+noise(seed,i,2)*1.827
        y=.048+noise(seed,i,9)*.081
        outline(g,fn,[(x,y),(x+.018,y+.024),(x+.053,y+.005)],MUD.vary(i),Y,.004)

TOP_FORE=.461
TOP_REAR=-.833

def front_glass(u,v):
    x=FORE+(TOP_FORE-FORE)*v+(.074-.027*v)*(1.-u*u)
    return x,(.775-.142*v)*u,.969+.508*v+.017*sin(pi*v)+.023*(1.-u*u)

def rear_glass(u,v):
    x=REAR+(TOP_REAR-REAR)*v-(.061-.026*v)*(1.-u*u)
    return x,(.775-.142*v)*u,.969+.508*v+.017*sin(pi*v)+.023*(1.-u*u)

def side_glass(u,v):
    x0=REAR+(TOP_REAR-REAR)*v
    x1=FORE+(TOP_FORE-FORE)*v
    return (x0+(x1-x0)*u,
            .775-.142*v+(.016+.01*v)*sin(pi*u),
            .969+.508*v+.017*sin(pi*v)+.022*sin(pi*u))

def lid(u,v):
    a=rear_glass(u,1)
    b=front_glass(u,1)
    return a[0]+v*(b[0]-a[0]),(.633+.026*sin(pi*v))*u,1.477+.023*(1.-u*u)+(.022+.032*(1.-u*u))*sin(pi*v)


def safety_glass(g,fn,hint,coords,nx,nz,rear=False):
    a,b,c,d=coords
    glow=lambda u,v:.597+.63*(v-c)/(d-c)+.052*math.sin(7.071*u+.27*v)
    patch(g,fn,a,b,c,d,nx,nz,GLARE if not rear else SHADOW.tint(1.411),hint,glow)
    if g.mid:
        patch(g,fn,a,b,c,d,max(2,nx//2),max(2,nz//2),SHADOW.tint(.674),mul(hint,-1),gap=.017)
        if g.near:
            for z,m in ((.087,SHADOW),(.872,HAIRLINE.tint(.717))):
                swathe(g,fn,(a,z),(b,z),.008,m,hint,.003,nx)


def weather_crack(g,fn,hint,center,extent,seed):
    """Irregular radial splinters and a few non-concentric subsidiary breaks."""
    u,v=center
    u0,u1,v0,v1=extent
    strands=[]
    n=15 if g.near else 7
    for i in range(n):
        theta=(i+noise(seed,i,0)*.449)*tau/n
        c,s=cos(theta),sin(theta)
        reach=min((u1-u)/c if c>0 else (u0-u)/c,(v1-v)/s if s>0 else (v0-v)/s)
        reach*=.763+.227*noise(i,seed,4) if not i%3 else .22+.46*noise(seed,i,4)
        scale=.0047 if g.near else .0074
        points=[(u,v)]
        count=6 if g.near else 3
        for j in range(1,count+1):
            t=(j/count)**1.443
            r=t*reach
            noise_=min(.041,r*.42)*(noise(i,j,seed)-.5)
            b=u+r*c-s*noise_,v+r*s+c*noise_
            a=points[-1]
            color=SPLINTER if j<3 or i%3==0 else HAIRLINE
            if g.near:
                swathe(g,fn,a,b,(scale*2.39,scale*1.711),SHADOW,hint,.003)
            swathe(g,fn,a,b,(scale*1.294,scale*.557),color,hint,.005)
            if j==3 and not i%2 and g.near:
                e=(u+r*(c+.482*s),v+r*(s-.393*c))
                swathe(g,fn,b,e,(.0038,.0014),HAIRLINE,hint,.005)
            points.append(b)
        strands.append(points)
    if g.near:
        for i,path in enumerate(strands):
            for j in (1,2,3):
                if noise(i,j,seed+7)>.564 or (j<3 and i%2):
                    a=path[j]
                    b=strands[(i+1)%n][j if i%2 or j==1 else j-1]
                    swathe(g,fn,a,b,.0028,HAIRLINE,hint,.006)
            if i%2:
                outline(g,fn,[path[0],path[1],strands[(i+1)%n][1]],SPLINTER,hint,.0065)


def screens(g):
    n=11 if g.near else 6 if g.mid else 3
    k=6 if g.near else 3 if g.mid else 1
    for front in (True,False):
        fn=front_glass if front else rear_glass
        hint=X if front else NX
        safety_glass(g,fn,hint,(-.945,.945,.066,.949),n,k,not front)
        patch(g,fn,-1.,-.945,0.,1.,1,k,COACH,hint)
        patch(g,fn,.945,1.,0.,1.,1,k,COACH,hint)
        patch(g,fn,-.945,.945,0.,.066,n,1,SOOT,hint)
        patch(g,fn,-.945,.945,.949,1.,n,1,COACH,hint)
        for i in range(n):
            u,v=-1.+i*2/n,-1.+(i+1)*2/n
            a,b=fn(u,.0),fn(v,.0)
            g.poly((a,b,sub(b,(0,0,.097)),sub(a,(0,0,.097))),SURF,hint)
        if not g.mid:
            continue
        if front:
            weather_crack(g,fn,hint,(.351,.418),(-.89,.931,.071,.939),572)
            if g.near:
                # The passenger wiper has stopped halfway up the cracked glass.
                for side in BOTH:
                    u=side*.393
                    a=(u+.263,.078)
                    b=(u-.131,.166 if side<0 else .244)
                    c=(u-.567,.228 if side<0 else .417)
                    d=(u+.218,.104 if side<0 else .13)
                    swathe(g,fn,c,d,.034,SOOT,hint,.017,9)
                    swathe(g,fn,a,b,.024,STEEL_BLUE,hint,.026,7)
                    swathe(g,fn,c,d,.014,IRON,hint,.021,9)
        elif g.near:
            for i in range(9):
                z=.134+i*.093
                swathe(g,fn,(-.909,z),(.91,z),.0057,IRON,hint,.003,13)
            swathe(g,fn,(-.904,.13),(-.904,.883),.013,BRASS,hint,.006,6)
            swathe(g,fn,(.904,.13),(.904,.883),.013,BRASS,hint,.006,6)
            # Washed-out inspection label and a sun-bleached stripe.
            outline(g,fn,[(-.804,.242),(-.628,.216),(-.619,.386),(-.796,.413)],COACH,hint,.006)
            swathe(g,fn,(-.764,.356),(-.653,.339),.023,RED,hint,.009)
        for s in BOTH:
            swathe(g,fn,(.947*s,.031),(.947*s,.975),.021,CHROME,hint,.009,k)
        for t in (.061,.953):
            swathe(g,fn,(-.953,t),(.953,t),.024,WHEEL,hint,.007,n)


def broken_window(g):
    """The right-hand front window is mostly gone. The ragged lower strip
    still sits in its channel and gives a view through to the seats."""
    fn=side_glass
    parms=[(.476,.436),(.509,.204),(.528,.313),(.539,.189),(.581,.127),
           (.61,.246),(.626,.149),(.687,.077),(.713,.134),(.74,.079),
           (.79,.116),(.819,.27),(.84,.186),(.882,.517)]
    if not g.near:
        parms=parms[::3]+[parms[-1]]
    for (x,a),(y,b) in zip(parms,parms[1:]):
        pts=[(x,.061),(y,.061),(y,b),(x,a)]
        outline(g,fn,pts,GLARE,Y,.0)
        if g.mid:
            outline(g,fn,pts,SHADOW,NY,.009)
            swathe(g,fn,(x,a),(y,b),.008,SPLINTER,Y,.003)
            if g.near and a>.24:
                p=(x*.823+y*.177,.087)
                swathe(g,fn,(x,a),p,(.004,.001),HAIRLINE,Y,.005)
    if g.near:
        for i in range(8):
            x=.48+i*.047
            p=side_glass(x,.031)
            with g.frame(add(p,(0,.047,.005)),yaw=i*77):
                g.poly(((-.027,0,0),(.016,-.016,0),(.011,.013,.008)),SPLINTER,Z)


def greenhouse_side(g,right):
    fn=side_glass
    n=9 if g.near else 4 if g.mid else 2
    k=6 if g.near else 3 if g.mid else 1
    for a,b,col in ((0.,.119,SURF),(.433,.476,SOOT),(.882,.895,WHEEL),(.951,1.,COACH)):
        patch(g,fn,a,b,.06,.953,2 if g.near else 1,k,col,Y)
    patch(g,fn,0.,1.,.0,.06,n,1,SURF,Y)
    patch(g,fn,0.,1.,.953,1.,n,1,COACH,Y)
    safety_glass(g,fn,Y,(.119,.433,.06,.953),n,k,True)
    safety_glass(g,fn,Y,(.895,.951,.06,.953),2,k)
    if right:
        broken_window(g)
    else:
        safety_glass(g,fn,Y,(.476,.882,.06,.953),n,k)
    # Shoulder where the sill narrows and rises towards the windows.
    for i in range(n):
        u,v=i/n,(i+1)/n
        a,b=fn(u,0),fn(v,0)
        p,q=side(a[0],1,right),side(b[0],1,right)
        g.poly((a,b,q,p),DEAD_PAINT,Z)
    for u,s in ((0.,-1),(1.,1)):
        upper=fn(u,0.)
        edge_=side(upper[0],1.,right)
        inner=(upper[0],upper[1]-.006,edge_[2]-.011)
        g.poly((upper,edge_,inner),SURF,mul(X,s))
    if not g.mid:
        return
    for v in (.04,.952):
        swathe(g,fn,(.012,v),(.984,v),.023,CHROME,Y,.014,n)
    for u in (.119,.433,.476,.948):
        swathe(g,fn,(u,.04),(u,.973),.009,WHEEL,Y,.009,k)
    if g.near:
        for x,u in ((-1.09,.119),(-.236,.476),(.831,.927)):
            a=add(side(x,1.,right),(0,.003,.004))
            b=add(side_glass(u,0.),(0,.003,.003))
            g.beam(a,b,.011,.006,SOOT)
        for j in range(3):
            u=.028+.021*j
            swathe(g,fn,(u,.183),(u-.006,.646),.011,SOOT,Y,.007,k)
        if not right:
            weather_crack(g,fn,Y,(.198,.672),(.127,.419,.072,.939),517)
        # One folded mirror, one still out over the verge.
        with g.frame((.661,.815,.971),yaw=42 if right else 1):
            g.beam((.017,-.057,0),(-.013,.071,.084),.044,.047,BALLAST)
            g.box((0,.121,.121),(.093,.196,.137),SURF,.032)
            g.sign(-.05,.121,.122,.151,.093,GLARE)
            g.sign(-.052,.121,.136,.142,.014,HORIZON)


def interior(g):
    if not g.mid:
        return
    g.box((0,0,.373),(2.329,1.452,.112),SOOT)
    for side in BOTH:
        y=side*.361
        for x in (-.731,.126):
            tilt=13 if x>0 else 8
            col=BROCADE if x>0 else PIPING
            cushion(g,(x,y,.543),(.569,.658,.218),col,.093)
            with g.frame((x-.248,y,.827),pitch=tilt):
                cushion(g,ZERO,(.163,.633,.642),col,.063)
                if g.near:
                    for j in range(5):
                        g.box((.082,(j-2)*.103,.026),(.017,.021,.452),PIPING,.006)
                    if x>0:
                        for s in BOTH:
                            cylinder(g,0,s*.118,.291,.441,.011,STEEL,6)
                        cushion(g,(0,0,.436),(.136,.399,.186),BROCADE,.056)
        g.box((-.192,.713*side,.694),(2.239,.091,.468),PIPING,.024)
        if g.near:
            g.box((.201,.652*side,.774),(.412,.123,.068),TAR,.018)
            g.box((.419,.631*side,.864),(.129,.061,.041),ALLOY)
    g.box((-.998,0,.906),(.684,1.461,.083),PIPING,.031)
    g.box((.791,0,.859),(.438,1.414,.236),TAR,.054)
    g.box((.321,0,.492),(.783,.174,.196),WALNUT,.029)
    if g.near:
        g.box((.579,0,.853),(.081,1.306,.107),BRAZIL,.016)
        for i in range(4):
            y=(i-1.5)*.291
            g.box((.542,y,.851),(.023,.177,.092),SOOT,.009)
            for j in range(3):
                g.sign(.527,y,.822+j*.028,.146,.008,IRON)
        with g.frame((.348,-.349,.937),pitch=-31):
            g.loop(ZERO,X,.197,.016,SOOT,19,5)
            g.cyl((-.021,0,0),(.282,0,0),.051,TAR,9)
            for j in range(3):
                t=tau*j/3+.199
                g.cyl((0,0,0),(0,.187*cos(t),.187*sin(t)),.014,STEEL,6)
        g.box((.424,0,1.362),(.062,.286,.086),TAR,.017)
        g.sign(.39,0,1.364,.247,.057,GLARE)
        g.cyl((.424,0,1.382),(.481,0,1.474),.016,IRON,6)
        g.cyl((.424,0,1.34),(.406,.016,1.201),.003,IVORY,5)
        with g.frame((.406,.016,1.153),yaw=-21):
            g.box(ZERO,(.013,.061,.099),TANGERINE,.008)
            g.sign(-.009,0,.018,.046,.023,NACRE)
        for t in BOTH:
            g.box((.273,.354*t,1.404),(.191,.442,.032),COACH,.015)
        # A folded map and the bag left on the rear bench.
        with g.frame((.113,.346,.659),yaw=22.):
            g.face(ZERO,(.241,0,0),(0,.349,0),NACRE,Z)
            g.face((.062,0,.002),(.083,0,0),(0,.327,0),HORIZON,Z)
            for j in range(5):
                g.face((-.092+.022*j,.074,.002),(.007,0,0),(0,.133,0),TIDE,Z)
        case(g,(-.661,.272,.654),11,LEATHER,(.386,.481,.153))

def covers(g):
    n=12 if g.near else 5 if g.mid else 2
    for front in (False,True):
        xs=[p[0] for p in BUCK if (p[0]>FORE if front else p[0]<REAR)]
        if not g.mid:
            xs=[xs[0],xs[len(xs)//2],xs[-1]]
        xs=[FORE]+xs if front else xs+[REAR]
        for x0,x1 in zip(xs,xs[1:]):
            patch(g,bonnet,x0,x1,-1,1,1,n,DEAD_PAINT if front else SURF,Z,
                  light=lambda x,y:.903+.133*(1-abs(y))+.037*math.sin(5.47*x))
        if g.mid:
            u0,u1=(1.17,2.117) if front else (-2.177,-1.469)
            for s in BOTH:
                swathe(g,bonnet,(u0,.841*s),(u1,.841*s),.013,SOOT,Z,.006,n)
                swathe(g,bonnet,(u0,.757*s),(u1,.716*s),.024,SURF.edge(),Z,.007,n)
            for x in (u0,u1):
                swathe(g,bonnet,(x,-.841),(x,.841),.014,SOOT,Z,.005,n)
    # Parchment-coloured roof and the chrome rain gutters.
    shape=8 if g.near else 4 if g.mid else 2
    patch(g,lid,-1.,1.,0.,1.,n,shape,COACH,Z,scale=(.764,1.353))
    if g.mid:
        patch(g,lid,-1.,1.,.0,1.,n,shape,FOG,NZ,gap=.024)
        for s in BOTH:
            g.cable([add(lid(s,j/shape),(0,.009*s,.014)) for j in range(shape+1)],
                     .014,WHEEL,6 if g.near else 4)
    if g.near:
        # Vent slots behind the bonnet seam.
        for k in range(19):
            v=(k-9)*.081
            swathe(g,bonnet,(1.107,v),(1.151,v-.014),.018,STEEL_BLUE,Z,.011)
        for i,(fn,u,v,w,h) in enumerate(((bonnet,1.847,.414,.322,.127),
                    (bonnet,2.046,-.197,.141,.227),(bonnet,1.231,-.638,.117,.071),
                    (bonnet,-2.108,-.445,.164,.119),(lid,.719,.798,.164,.071),
                    (lid,-.252,.054,.394,.052))):
            chip(g,fn,u,v,w,h,733+i,Z,.006)
        for i in range(42):
            x=1.179+noise(i,69)*.842
            y=noise(102,i)*1.537-.769
            w=.008+noise(i,44)*.043
            outline(g,bonnet,[(x,y),(x+w,y-.02),(x+.026,y+.012)],PRIMER.vary(i),Z,.004)
        # Trunk handle and the slight kink in the old radio aerial.
        g.box((-2.123,0,.976),(.074,.236,.044),STEEL,.013)
        g.cyl((-1.917,-.622,.886),(-1.914,-.622,.989),.031,STEEL_BLUE,9)
        g.cable([(-1.914,-.622,.983),(-1.976,-.602,1.257),(-2.086,-.614,1.436),
                 (-2.164,-.662,1.487)],.007,CHROME,5)
        g.cyl((-2.161,-.661,1.482),(-2.178,-.665,1.491),.013,SOOT,7)


def plate_tag(g,p,code):
    with g.frame(p):
        g.box(ZERO,(.027,.426,.148),NIGHT,.009)
        g.sign(-.016,0,0,.401,.126,COACH)
        if g.near:
            text(g,-.018,.021,.0,code,.072,HULL,1.832,2.774,.966)
            g.sign(-.019,-.167,0,.049,.119,TANGERINE)
            g.sign(-.021,-.167,.013,.028,.027,WHITE)
            for j in BOTH:
                disc(g,-.022,j*.159,.046,.006,STEEL,6)


def body_end(g,front):
    # Work in the same exterior frame at both ends of the vehicle.
    x=2.23 if front else -2.26
    w,lo,belt,crown=blend(BUCK,x)
    n=12 if g.near else 5 if g.mid else 2
    for i in range(n):
        u,v=i/n,(i+1)/n
        a,b=bonnet(x,2*u-1),bonnet(x,2*v-1)
        p,q=(x,(u-.5)*1.296,lo),(x,(v-.5)*1.296,lo)
        g.poly((p,q,b,a),SURF,X if front else NX)
    for s in BOTH:
        edge0=(x,s*.648,lo)
        edge1=bonnet(x,s)
        for (u,_),(v,_) in zip(SWAGE,SWAGE[1:]):
            a,b=side(x,u),side(x,v)
            a,b=(a[0],a[1]*s,a[2]),(b[0],b[1]*s,b[2])
            c,d=lerp(edge0,edge1,u),lerp(edge0,edge1,v)
            pts=[a,b,d,c] if v<1 else [a,b,c]
            g.poly(pts,MEMPHIS,X if front else NX)
    with g.frame((x,0,0),yaw=180 if front else 0):
        dz=0. if front else .044
        track=rounded(g,-.127,.211,-.874,.874,.286+dz,.419+dz,.141,ALLOY,5)
        g.box((.0,0,.467+dz),(.107,1.469,.124),SURF,.028)
        if g.mid:
            ribbon(g,track,.318+dz,.371+dz,-.002,.009,SOOT)
            for s in BOTH:
                y=.536*s
                g.box((-.118,y,dz+.367),(.056,.097,.192),TAR,.012)
                if g.near:
                    for j in range(3):
                        g.sign(-.149,y,.387+dz-.027*j,.078,.009,IRON)
            if g.near:
                for i in range(8):
                    y=-.648+i*.179
                    g.scuff(-.131,y,dz+.392,.144,.041,ROT,11+i,4)
        if front:
            grille(g)
        else:
            tail(g)


def grille(g):
    g.box((-.017,0,.641),(.087,1.506,.318),SOOT,.049)
    for s in BOTH:
        y=.527*s
        g.box((-.063,y,.637),(.047,.442,.29),ALLOY,.027)
        g.box((-.088,y,.636),(.028,.414,.261),NIGHT,.012)
        for j in range(2 if g.mid else 1):
            u=y+s*(.094 if not j else -.101)
            r=.102 if not j else .083
            n=16 if g.near else 8 if g.mid else 6
            g.cyl((-.097,u,.655),(-.126,u,.655),r,WHEEL,n,r2=r*.951)
            broken=s==1 and j==0
            g.cyl((-.121,u,.655),(-.146,u,.655),r*.877,
                  SHADOW if broken else PALE_LAMP,n,r2=r*.737)
            if g.near:
                g.loop((-.147,u,.655),X,r*.784,.009,CHROME,14,4)
                if broken:
                    for k in range(7):
                        a=k*tau/7
                        g.ink(-.15,[(u+.068*cos(a),.655+.068*sin(a)),
                            (u+.069*cos(a+.444),.655+.069*sin(a+.444)),
                            (u+.031*cos(a+.31),.655+.031*sin(a+.31))],SPLINTER)
                else:
                    for k in range(5):
                        v=k*.023-.046
                        g.sign(-.149,u+v,.655,.008,1.379*sqrt((r*.756)**2-v**2),COACH)
        if g.mid:
            g.box((-.083,y,.474),(.052,.274,.068),BALLAST,.011)
            g.sign(-.112,y,.474,.241,.045,INDICATOR)
            if g.near:
                for i in range(8):
                    g.sign(-.116,y-.091+i*.026,.48,.007,.031,COACH)
    if g.mid:
        g.box((-.077,0,.638),(.043,.624,.289),ALLOY,.014)
        g.sign(-.101,0,.641,.596,.239,ONYX)
        for j in range(7 if g.near else 4):
            z=.544+j*(.032 if g.near else .063)
            g.box((-.106,0,z),(.028,.581,.013),CHROME)
        plate_tag(g,(-.146,0,.361),'CQ 721')
        if g.near:
            for s in BOTH:
                g.sign(-.121,s*.016,.649,.019,.202,HULL)
                g.ink(-.128,[(s*.031,.699),(s*.058,.677),(0.,.596)],CHROME)
            disc(g,-.124,0,.649,.068,STEEL,11)
            disc(g,-.126,0,.649,.059,MEMPHIS,11)


def tail(g):
    g.box((-.019,0,.701),(.093,1.458,.314),MEMPHIS,.041)
    g.box((-.051,0,.819),(.079,1.417,.043),CHROME)
    for s in BOTH:
        y=.537*s
        g.box((-.049,y,.644),(.091,.407,.25),CHROME,.032)
        g.box((-.094,y,.644),(.043,.378,.21),TAR,.017)
        if not g.mid:
            g.sign(-.122,y,.643,.347,.18,REFLEX)
            continue
        for i in range(3):
            u=y+s*(i-1)*.117
            g.box((-.124,u,.645),(.034,.107,.177),(IVORY,REFLEX,INDICATOR)[i],.012)
            if g.near:
                for j in range(6):
                    g.sign(-.143,u,.591+j*.023,.086,.009,REFLEX if i==1 else WHEEL)
        if g.near:
            g.bolts(-.118,y,.653,.319,.136,.009,WHEEL)
    if g.mid:
        plate_tag(g,(-.081,0,.632),'CQ 721')
        text(g,-.069,0,.751,'MARE 67',.059,CHROME,1.892,3.737,1.133,.239)
        if g.near:
            g.cyl((.467,.584,.193),(-.099,.584,.189),.051,ALLOY,12)
            g.box((.331,.561,.244),(.136,.194,.093),STEEL_BLUE,.011)
            disc(g,-.102,.584,.189,.038,TAR,11)
            g.cyl((-.097,-.31,.787),(-.132,-.31,.787),.022,CHROME,8)
            g.scuff(-.068,0,.554,.471,.065,PIT,643,11)


def sedan(g):
    g.part()
    volume(g,-2.277,2.257,-.876,.876,.107,.924)
    volume(g,-1.096,.864,-.726,.726,.894,1.361)
    volume(g,-.887,.517,-.655,.655,1.349,1.523)
    # The right front tyre has lost pressure. Springs at opposite corners
    # keep the other wheels in contact as the body lists towards the gutter.
    for s in BOTH:
        with mirror(g,s):
            tire(g,(AXLES[0],.761,.323),.337,.213,WHEEL,1)
            flat=s>0
            tire(g,(AXLES[1],.768,.248 if flat else .321),.336,.222,ALLOY if flat else WHEEL,1,
                 flat,turn=-6.1*s)
    with g.frame((0,0,-.011),pitch=-1.263,roll=-1.516):
        g.box((-.074,0,.462),(4.161,1.039,.471),SOOT)
        for s in BOTH:
            with mirror(g,s):
                panels(g,s>0)
                greenhouse_side(g,s>0)
                if g.mid:
                    g.box((-.012,.646,.277),(1.843,.271,.109),SOOT)
                    for x in AXLES:
                        g.cyl((x,.118,.332),(x,.756,.332),.093,ALLOY,8)
                        g.box((x-.419,.711,.228),(.029,.263,.18),SOOT,.019)
        screens(g)
        covers(g)
        interior(g)
        body_end(g,True)
        body_end(g,False)
