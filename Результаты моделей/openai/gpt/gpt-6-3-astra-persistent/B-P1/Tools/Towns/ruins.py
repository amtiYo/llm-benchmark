"""Small sections of collapsed island buildings.

The pieces share a 4 by 6 m envelope. Half-buried footings span shallow
craters, while the central crossing stays below the player's step height.
"""
from forge import *
from stencil import text, halfplane
from props import fragment, wall_remnant

CLAY=plaster('994f37')
RED_TILE=plaster('b86542')
AGGREGATE=rock('8a7e6a')._replace(scale=.519)
FINE=plaster('ac9b80')
MORTAR=plaster('746b60')
DUST=plaster('988675')
TERRAZZO=plaster('b3ac92')
TILE=plaster('c7baa3')._replace(rough=.654)
CELADON=plaster('527976')._replace(rough=.628)
MARINE=timber('2c635f')
IVORY_COAT=plaster('d2c19e')
CORAL_COAT=plaster('ad654b')
JADE_COAT=plaster('5a8d83')
BLACKENED=timber('403735')
SPLIT=timber('c99255')
WIRE=aged('78422e')
ASH_GRAY=plaster('676363')
TAR=plaster('393d3b')
PLATE=aged('527176')
SAIL_COLOR=timber('81613d')
FLOOR=.157


def prism(g,x0,x1,y0,y1,z0,z1):
    g.solid(((x0+x1)*.5,(y0+y1)*.5,(z0+z1)*.5),(x1-x0,y1-y0,z1-z0))


def center(p):
    return sum(a for a,b in p)/len(p),sum(b for a,b in p)/len(p)


def course(g,ends,material,seed):
    """Course of exposed clay brick. Remnant ends can be sheared diagonally."""
    y0,y1,z0,z1=ends
    g.box((0,(y0+y1)*.5,(z0+z1)*.5),(.213,y1-y0,z1-z0-.0005),MORTAR.vary(seed,.087))
    if not g.near:
        return
    w=y1-y0
    count=max(1,round(w/.327))
    cuts=[y0]
    for i in range(1,count):
        cuts.append(y0+w*i/count+.103*(noise(seed,192)-.5)+.047*(noise(seed,i,36)-.5))
    cuts.append(y1)
    for k,(a,b) in enumerate(zip(cuts,cuts[1:])):
        margin=.005+.005*noise(seed,k,8)
        l,r=a+margin,b-margin
        z=z0+.007
        t=z1-.006
        tilt=.027*(noise(k,seed,64)-.5)
        dl=.013+.074*noise(seed,k,3)**2
        dr=.014+.052*noise(seed,k,4)**2
        if r-l<.186:
            dl=min(dl,.092*(r-l))
            dr=min(dr,.097*(r-l))
        # A shallow octagonal arris leaves a dark mortar line around the brick.
        shape=[(l,z+.023),(l+.021,z),(r-.018,z+.003),(r,z+.016),
               (r,t-dr),(r-dr,t+tilt),(l+dl,t),(l,t-dl)]
        m=material.vary(seed+k*.721,.229)
        for s in BOTH:
            x=s*(.123+.008*noise(k,s,seed))
            a=[(x,y,v) for y,v in shape]
            b=[(.098*s,y,v) for y,v in shape]
            g.poly(a,m,mul(X,s),uv=shape)
            for i in range(len(shape)):
                j=(i+1)%len(shape)
                # Cross product of the edge with X points outward in YZ.
                normal=cross(sub(a[j],a[i]),X)
                g.poly((a[i],a[j],b[j],b[i]),m.tint(.714 if i in (0,1,2) else 1.091),
                       normal)


def chips(g,x,y,z,height,seed,mask):
    """A hairline crack splitting into two or three branches on the finish."""
    v=y
    w=z
    width=.004+.011*noise(seed,12)
    for i in range(8):
        if w<.184:
            break
        left=width
        width*=.847
        ny=v+.131*(noise(seed,i)-.5)
        nz=max(.139,w-height*(.057+.117*noise(seed,i,11)))
        if not mask(ny,nz):
            break
        g.ink(x,[(v-left,w),(v+left,w),(ny+width,nz),(ny-width,nz)],TAR)
        if i in (2,4,6):
            d=(.043+.099*noise(seed,i,6))*(-1 if i==4 else 1)
            if mask(ny+d,nz-.062):
                g.ink(x-.001,[(ny,nz),(ny+d,nz-.062),(ny-.006,nz)],MORTAR)
        w,v=nz,ny


def plaster_skin(g,rows,surface,base,seed):
    y0,y1=rows[0][:2]
    w=y1-y0
    count=max(7,round(w/.067)) if g.near else max(3,round(w/.203))
    def height(y):
        return max([r[3] for r in rows if r[0]<=y<=r[1]],default=.171)
    lines=[]
    ys=[(i+.238*(noise(i,seed,721)-.5))/count for i in range(count+1)]
    for i,t in enumerate(ys):
        y=y0+.037+t*(w-.074)
        cap=min(height(y-.037),height(y+.037))
        loss=.096+.161*noise(seed,i,1)**2+.137*(1.+sin(y*6.328+seed))
        z=max(.183,cap-loss)
        lines.append((y,z))
    for i in range(1,len(lines)-1):
        y,z=lines[i]
        lines[i]=y,.523*z+.238*lines[i-1][1]+.239*lines[i+1][1]
    for side in BOTH:
        m=surface if side<0 else plaster('b8b097')
        x=side*.154
        for i,((a,u),(b,v)) in enumerate(zip(lines,lines[1:])):
            shell=[(a,.032),(b,.032),(b,v),(a,u)]
            def panel(shape,col):
                if len(shape)<3:
                    return
                g.poly([(x,y,z) for y,z in shape],col,mul(X,side),shape)
            cut=.437
            panel(halfplane(shell,(0,cut),(1,cut),1),m)
            panel(halfplane(shell,(0,cut),(1,cut),-1),base)
            p=(x,a,u)
            q=(x,b,v)
            g.poly((p,q,(side*.101,b,v+.023),(side*.101,a,u+.016)),FINE.vary(seed+i,.129),Z)
            if g.near and i%3==0:
                extent=min(.058,(b-a)*.53)
                y=(a+b)*.5
                t=(u+v)*.5-.036
                g.poly([(x+side*.002,y-extent,t-.008),(x+side*.002,y,t+.032),
                        (x+side*.002,y+extent*.338,t-.063)],MORTAR,mul(X,side))
        for k in (0,-1):
            y,z=lines[k]
            g.poly([(x,y,.039),(x,y,z),(.105*side,y,z),(.105*side,y,.039)],FINE,NY if k==0 else Y)
    if g.near:
        def mask(y,z):
            return y0+.085<y<y1-.085 and .178<z<height(y)-.324
        for i in range(3):
            y,z=lines[round(count*(.227+.278*i))]
            if z>.571:
                chips(g,-.158,y,z-.063,z,seed+i,mask)


def wall(g,x,sections,col,bottom,seed,mat=CLAY):
    """Masonry built from the surviving limits of each running-bond course."""
    with g.frame((x,0,0)):
        rows=[(a,b,.066+i*.156,.066+(i+1)*.156) for i,(a,b) in enumerate(sections)]
        if g.mid:
            for i,ends in enumerate(rows):
                course(g,ends,mat,seed+i*103)
            plaster_skin(g,rows,col,bottom,seed)
        else:
            for i in range(0,len(rows),2):
                a,b,z0,z1=rows[i]
                z1=rows[min(len(rows)-1,i+1)][3]
                g.box((0,(a+b)*.5,(z0+z1)*.5),(.267,b-a,z1-z0-.003),
                      bottom if i==0 else col.tint(.896))
        if g.near:
            for i in range(0,len(rows),3):
                y0,y1,z0,z1=rows[min(len(rows)-1,i+1)]
                z=rows[min(len(rows)-1,i+2)][3]
                prism(g,-.142,.142,y0,y1,.022,z-.025)


def timber_shard(g,a,b,w,h,color,seed,twist=0.,amount=.193):
    """A splintered beam whose upper and lower fibres break at different lengths."""
    d=length(sub(b,a))
    n=unit(sub(b,a))
    side=perp(n)
    up=cross(n,side)
    with g.frame(a,axes=(n,side,up)),g.frame(roll=twist):
        if not g.mid:
            g.box((.5*d,0,0),(d,w,h),color)
            return
        slices=9 if g.near else 3
        top=[]
        bottom=[]
        for i in range(slices+1):
            y=w*(i/slices-.5)
            shift=min(.55*d,amount)*(.346+.614*noise(seed,i,65))
            t=d-shift if i%2 else d-.127*shift
            u=d-.732*shift if (i+seed)%3==0 else d-.333*shift
            top.append((t,y,h*.5))
            bottom.append((u,y,-h*.5))
        for i in range(slices):
            j=i+1
            q0,q1=top[i],top[j]
            r0,r1=bottom[i],bottom[j]
            m=color.vary(seed+i,.117)
            for p,q,normal in ((q0,q1,Z),(r0,r1,NZ)):
                u,v=(0,p[1],p[2]),(0,q[1],q[2])
                g.poly((u,v,q,p),m,normal,[a[:2] for a in (u,v,q,p)])
            for tri in ((q0,q1,r0),(r0,q1,r1)):
                g.poly(tri,SPLIT.vary(i,.221),X)
        for k,s in ((0,-1),(-1,1)):
            y=s*w*.5
            v=top[k]
            u=bottom[k]
            g.poly(((0,y,-.5*h),u,v,(0,y,.5*h)),color,mul(Y,s))
        g.face((0,0,0),(0,w,0),(0,0,h),color.tint(.734),NX)
        if g.near:
            for i in (1,3,6):
                x,y,z=top[i]
                a=(x-.08,y,z-.014)
                b=(x+.114*noise(i,seed),y+.009,z+.012+.034*noise(seed,i))
                c=(x-.042,y+.021,z-.012)
                g.poly((a,b,c),SPLIT,Z)
                g.poly((a,b,c),SPLIT.tint(.768),NZ)


def slab(g,seed,tiles=True):
    """Cell fracture, chipped perimeter and the remains of a glazed tile floor."""
    perimeter=[(-1.692,-2.208),(-1.457,-2.672),(-.58,-2.798),(1.034,-2.657),(1.569,-2.171),
               (1.686,.118),(1.593,1.858),(1.264,2.571),(-.781,2.793),(-1.649,2.418)]
    # Extend the skirt well beneath ground level. The adjoining terrain can
    # already be cratered when a building falls.
    ring=[(a,b,.021) for a,b in perimeter]
    for i,a in enumerate(ring):
        b=ring[(i+1)%len(ring)]
        ax,ay=a[:2]
        bx,by=b[:2]
        lo=(ax*.935,ay*.947,-1.621-.17*noise(seed,i))
        hi=(bx*.935,by*.947,-1.621-.17*noise(seed,(i+1)%len(ring)))
        g.poly((a,lo,hi,b),AGGREGATE.vary(i+seed,.113))
    g.poly(ring,TAR,Z)
    prism(g,-1.578,1.525,-2.526,2.526,-1.467,FLOOR)
    sites=[(-1.26+(i+.026)*.826+.327*(noise(seed,i,j)-.5),
             -2.146+j*1.037+.494*(noise(seed,i,j,3)-.5)) for i in range(4) for j in range(5)]
    sites += [(.087+.436*cos(i*2.39),.447+.366*sin(i*2.39)) for i in range(4)]
    if not g.mid:
        sites=sites[::3]
    floors=[]
    for k,(x,y) in enumerate(sites):
        section=list(perimeter)
        for u,v in sites:
            if (u,v)==(x,y):
                continue
            a=((x+u)*.5,(y+v)*.5)
            b=(a[0]+y-v,a[1]+u-x)
            section=halfplane(section,a,b,1)
            if len(section)<3:
                break
        if len(section)<3:
            continue
        cx,cy=center(section)
        angle=seed+4.621*k
        dx=.061*cos(angle)*noise(k,seed)
        dy=.067*sin(angle)*noise(seed,k)
        level=.102+.078*noise(seed,k,711)
        edge=max(abs(cx)/1.467,abs(cy)/2.425)
        shrink=.979+.017*noise(k,seed,541)-(.047+.106*noise(seed,k,132))*max(0.,2*edge-1.)
        def plane(u,v,cx=cx,cy=cy,dx=dx,dy=dy,level=level):
            return level+(u-cx)*dx+(v-cy)*dy
        face=[(cx+(a-cx)*shrink,cy+(b-cy)*shrink) for a,b in section]
        top=[(a,b,plane(a,b)) for a,b in face]
        floors.append((face,plane))
        m=FINE.vary(k+seed,.134)
        g.poly(top,m,Z,face)
        for i,a in enumerate(top):
            j=(i+1)%len(top)
            b=top[j]
            c=(a[0],a[1],-.093)
            d=(b[0],b[1],-.093)
            if g.near:
                t=sub(a,mul(Z,.019+.022*noise(seed,k,i)))
                u=sub(b,mul(Z,.021+.015*noise(seed,i,k)))
                g.poly((b,a,t,u),m.tint(.821))
                g.poly((u,t,c,d),AGGREGATE.vary(k+i,.126))
            else:
                g.poly((b,a,c,d),AGGREGATE.vary(k+i,.126))
        if g.near and tiles and cx>-.841 and (cy>-.38 or seed%2):
            # Each tile is clipped against this slab's own fracture lines.
            for i in range(-4,5):
                for j in range(-7,8):
                    tile=section_tile(face,i,j)
                    if len(tile)<3 or noise(k,i,j,seed)<.126:
                        continue
                    if seed==821:
                        color=CORAL_COAT if i==0 or j==-3 else TILE
                    elif seed==438:
                        color=CELADON if i==-1 or j in (-4,5) else TILE
                    else:
                        color=plaster('82816e') if i==1 or j in (-4,-3) else TILE
                    flat=[(u,v,plane(u,v)+.013) for u,v in tile]
                    g.poly(flat,color.vary(seed+i+j*5,.082),Z,tile)
                    for n,a in enumerate(flat):
                        b=flat[(n+1)%len(flat)]
                        g.poly((a,sub(a,(0,0,.014)),sub(b,(0,0,.014)),b),DUST)
        elif tiles and cx>-.841 and cy>-.38 and g.mid:
            # One broad painted terrain patch is enough at intermediate LOD.
            g.poly([add(p,(0,0,.011)) for p in top],TILE.vary(k+seed,.149),Z,face)
    eroded_edge(g,perimeter,seed)
    def support(x,y):
        for shape,height in floors:
            if all((q[0]-p[0])*(y-p[1])-(q[1]-p[1])*(x-p[0])>-.027
                   for p,q in zip(shape,shape[1:]+shape[:1])):
                return height(x,y)+.006
        return .014
    return support


def eroded_edge(g,perimeter,seed):
    """Broken fill, grit and masonry extending beyond the crumbling perimeter."""
    stations=[]
    for a,b in zip(perimeter,perimeter[1:]+perimeter[:1]):
        count=max(1,round(math.dist(a,b)/(.19 if g.near else .47 if g.mid else 1.24)))
        for i in range(count):
            t=i/count
            x=a[0]+t*(b[0]-a[0])
            y=a[1]+t*(b[1]-a[1])
            k=len(stations)
            stretch=.938+.122*noise(k,seed,571)
            apron=1.056+.194*noise(seed,k,251)
            z=.013+.164*noise(k,seed,76)**1.331
            u=max(-1.981,min(1.981,x*apron))
            v=max(-2.976,min(2.976,y*apron))
            points=[(x*.794,y*.794,.023),(x*stretch,y*stretch,z),(u,v,-.033-.119*noise(seed,k,211))]
            stations.append(points)
    for i,a in enumerate(stations):
        b=stations[(i+1)%len(stations)]
        for j in (0,1):
            m=AGGREGATE.vary(i+j*.167,.183)
            g.poly((a[j],a[j+1],b[j+1]),m,Z)
            g.poly((a[j],b[j+1],b[j]),m,Z)
        if g.near and noise(seed,i,711)>.231:
            p=lerp(a[1],b[1],.31+.337*noise(i,seed,419))
            radius=.081+.149*noise(seed,i,39)
            r=min(radius,1.971-abs(p[0]),2.966-abs(p[1]))
            if r>.037:
                with g.frame(p,yaw=seed+i*67):
                    fragment(g,r,[FINE,AGGREGATE,CONCRETE,DUST,MORTAR][i%5],i+39)


def weather(g,seed):
    """Baked smoke and ochre residue across the surviving materials."""
    x0=-.87+.381*sin(seed)
    y0=(-1 if seed%2 else 1)*(1.26+.332*cos(seed))
    for i,p in enumerate(g.current.vertex):
        x,y,z=p[:3]
        streak=.273*sin(2.427*x+3.118*y+.341*z)+.127*cos(11.62*y-.312*x)
        d0=(x-x0)**2+(((y-y0)*.722+.139))**2
        d1=(x-.64)**2+((y+y0)*1.241-.371)**2
        spread=max(.0,1.4-d0+streak)*.523+max(.0,1.21-d1-.84*streak)*.491
        ash=min(.771,spread)*(1.-.387*min(z,1.) if z>0 else 1.)
        tint=.954+.061*sin(6.221*x+2.724*y-.319*z)
        c=(byte(p[12]*(tint-.469*ash)),byte(p[13]*(tint-.516*ash)),
           byte(p[14]*(tint-.447*ash)))
        g.current.vertex[i]=(*p[:12],*c,255)


def crushed(g,p,rx,ry,h,seed):
    """A load of fallen aggregate beneath a beam or slab."""
    n=21 if g.near else 5 if g.mid else 1
    for i in range(n):
        ang=2.39996323*i+seed
        r=sqrt(i/n)
        x=rx*r*cos(ang)
        y=ry*r*sin(ang)
        z=h*max(0.,1.-r*r)*.761
        radius=min(.311,.263+.168*noise(seed,i))*(1.-.296*r)
        with g.frame(add(p,(x,y,z)),yaw=ang*57.296,roll=21*noise(i,seed)):
            fragment(g,radius,(ASH_GRAY,MORTAR,AGGREGATE,CLAY)[i%4],seed+i)


def section_tile(section,i,j):
    pitch=.419
    a,b=i*pitch+.016,(i+1)*pitch+.006
    lo,hi=j*pitch+.028,(j+1)*pitch+.018
    if all(x<a for x,y in section) or all(x>b for x,y in section):
        return []
    if all(y<lo for x,y in section) or all(y>hi for x,y in section):
        return []
    shape=section
    for start,end in (((a,lo),(b,lo)),((b,lo),(b,hi)),((b,hi),(a,hi)),((a,hi),(a,lo))):
        shape=halfplane(shape,start,end,1)
    if len(shape)<3 or abs(sum(x*v-u*y for (x,y),(u,v) in zip(shape,shape[1:]+shape[:1])))<.00033:
        return []
    return shape


def scatter(g,support,seed,industrial=False):
    """Loose stone, burnt wood splints and chips of roof ceramic."""
    palette=[DUST,CONCRETE,ASH_GRAY,CEMENT,AGGREGATE,MORTAR,CLAY if not industrial else BLACKENED]
    count=181 if g.near else 27 if g.mid else 6
    for i in range(count):
        radius=.329 if i<9 else .197 if i<31 else .125 if i<85 else .077 if i<133 else .041
        r=radius*(.54+.514*noise(seed,i,3))
        if i<32:
            y=(1 if noise(seed,i,29)>.5 else -1)*(1.278+1.267*noise(seed,i,9))
            x=-.717+1.849*(noise(seed,i,6)-.42)
        else:
            x=(noise(seed,15,i)-.5)*3.619
            y=(noise(seed,35,i)-.5)*5.568
        if abs(y)<.971:
            r=min(r,.113)
        p=(x,y,support(x,y)-r*.087)
        if i<94:
            with g.frame(p,yaw=i*136,pitch=56*(noise(seed,i,67)-.5),roll=66*(noise(i,seed,98)-.5)):
                fragment(g,r,palette[(seed+i)%len(palette)],seed+i)
        elif i%3==0:
            with g.frame(p,yaw=tau*i*6,pitch=21*(noise(seed,i)-.5)):
                g.box((0,0,r*.211),(r*2.841,r*.83,r*.63),ASH if industrial else RED_TILE)
        else:
            u=-.36+noise(i,seed)*.62
            v=add(p,(-r,r*u,.001))
            w=add(p,(r,r*.762,.003))
            h=add(p,(0,-r,.007))
            t=add(p,(r*.21,-r*.44,r*.752))
            for a,b in ((v,w),(w,h),(h,v)):
                g.poly((a,b,t),palette[(i+seed)%len(palette)],Z)
    if g.near:
        for i in range(7):
            y=(1.181+1.266*noise(seed,i,24))*(1 if i%2 else -1)
            x=-1.426+2.291*noise(seed,i,53)
            end=(x+.419+.387*noise(i,seed,13),y+.416*(noise(seed,i,4)-.5))
            timber_shard(g,(x,y,support(x,y)+.036),(*end,support(*end)+.071),.063,.051,
                         (ASH,BLACKENED,TEAK)[i%3],seed+i,56*noise(i,82),.11)


def roof_clay(g,support,seed,side):
    """Cascading curved tile shards, a few still attached to the battens."""
    if not g.mid:
        return
    for i in range(8 if g.near else 3):
        x=-.465+.41*(i%4)
        y=side*(1.404+.379*(i//4))
        top=support(x,y)
        with g.frame((x,y,top+.138 if i<4 else top+.063),
                     yaw=13*side+39*noise(i,seed),pitch=23*noise(i,29)-11,roll=24*noise(i,56)-12):
            n=8 if g.near else 3
            col=RED_TILE.vary(i+seed,.162)
            def edge(j):
                angle=pi*j/n
                v=.162*cos(angle)
                z=.112*sin(angle)
                a=-.187-.087*noise(seed,i,j)
                b=.138+.112*noise(i,seed,j)
                return (a,v,z),(b,v,z-.053)
            for k in range(n):
                u,v=edge(k)
                a,b=edge(k+1)
                g.poly((u,v,b),col,Z)
                g.poly((u,b,a),col,Z)
                if g.near:
                    def back(p):return sub(p,(0,0,.026))
                    g.poly([back(p) for p in (u,v,b)],col.tint(.762),NZ)
                    g.poly([back(p) for p in (u,b,a)],col.tint(.762),NZ)
                    g.poly((u,a,back(a),back(u)),CLAY,NX)
                    g.poly((v,b,back(b),back(v)),CLAY,X)
    timber_shard(g,(-.573,side*1.395,.248),(1.282,side*1.491,.222),.093,.138,ASH,seed,7)


def bent_wire(g,start,seed,s=1):
    if not g.mid:
        return
    x,y,z=start
    d=.145+.079*noise(seed,39)
    path=[(x,y,z-.19),(x+.017,y,z+.077),(x+.061,y+s*.019,z+.169),
          (x+.139,y+s*.054,z+.214),(x+.258,y+s*.108,z+.194),
          (x+.411,y+s*.096,z+.092),(x+.557,y+s*d,z+.039)]
    g.cable(path if g.near else path[::2],.013 if g.near else .021,WIRE,6 if g.near else 3)
    if g.near:
        g.cyl((x+.013,y,z+.031),(x+.017,y,z+.067),.019,TAR,6)


def louvre(g,p):
    """Old wooden louvres held together on a single rusted hinge."""
    with g.frame(p,yaw=31,pitch=16,roll=8):
        timber_shard(g,(0,-.331,0),(0,-.331,.518),.087,.121,MARINE,171,2,.122)
        timber_shard(g,(0,.331,0),(0,.331,.763),.087,.116,MARINE,215,-6,.154)
        g.box((0,0,.064),(.092,.759,.093),MARINE,.011)
        if g.mid:
            for i in range(7):
                z=.157+.064*i
                left=-.307 if i<4 else -.307+.109*(i-3)
                with g.frame((.005,.014,z),pitch=-27):
                    g.box((0,left*.5+.147,0),(.116,.294-left,.027),MARINE.vary(i*9,.159),.005)
            if g.near:
                for z in (.153,.401):
                    g.box((-.073,-.33,z),(.028,.123,.064),WIRE,.004)
                    g.cyl((-.094,-.371,z-.048),(-.094,-.371,z+.048),.016,IRON,6)
        else:
            g.box((0,0,.281),(.056,.634,.449),MARINE)


def ruin_wall(g):
    g.part()
    support=slab(g,821)
    rows=[(-2.575,-.941),(-2.573,-.984),(-2.556,-1.063),(-2.544,-1.147),
          (-2.544,-1.191),(-2.544,-2.116),(-2.511,-2.11),(-2.494,-2.178),(-2.491,-2.265)]
    wall(g,-.893,rows,IVORY_COAT,JADE_COAT,138)
    with g.frame((-.693,-2.464,0),yaw=-90):
        wall(g,0,[(0,1.771),(0,1.663),(0,1.497),(0,1.333),(0,.971),(0,.813),(0,.367)],
             IVORY_COAT,JADE_COAT,124)
    wall(g,-.893,[(1.115,2.596),(1.334,2.563),(1.488,2.528),(1.686,2.373)],
         IVORY_COAT,JADE_COAT,272)
    g.box((-.952,-1.679,.912),(.519,1.247,.137),TILE,.023,solid=True)
    timber_shard(g,(-.977,-2.024,.93),(-1.043,-2.018,1.684),.142,.136,MARINE,179,-3)
    if g.near:
        g.solid((-.994,-2.021,1.272),(.154,.151,.735))
        g.box((-1.019,-1.517,.991),(.114,.913,.062),MARINE,.006)
        g.box((-1.056,-1.231,.772),(.065,.141,.184),TILE,.014)
        g.sign(-1.216,-1.671,.909,.894,.021,JADE_COAT)
    louvre(g,(-1.061,-1.633,.965))
    if g.mid:
        timber_shard(g,(-1.146,-1.087,.936),(-1.463,-.921,.187),.099,.091,MARINE,31)
        timber_shard(g,(-.573,-2.283,1.023),(1.214,-1.456,.227),.147,.134,BLACKENED,45,21)
        bent_wire(g,(-.728,-2.38,.969),39)
        bent_wire(g,(-.832,2.174,.582),37,-1)
    roof_clay(g,support,837,1)
    crushed(g,(.17,-2.066,.186),.848,.373,.274,83)
    scatter(g,support,381)
    weather(g,381)


def ruin_door(g):
    g.part()
    support=slab(g,438)
    wall(g,-.864,[(-2.615,-1.129),(-2.527,-1.131),(-2.379,-1.126),(-2.222,-1.127),
                   (-2.091,-1.125),(-1.743,-1.124),(-1.42,-1.126)],CORAL_COAT,IVORY_COAT,143)
    wall(g,-.864,[(1.115,2.663),(1.117,2.613),(1.117,2.565),(1.117,2.511),
                   (1.117,2.261),(1.117,1.981),(1.117,1.814),(1.121,1.683),(1.126,1.472)],
         CORAL_COAT,IVORY_COAT,358)
    g.box((-.866,0,.19),(.581,2.337,.103),CEMENT,.012)
    for s in BOTH:
        y=s*1.014
        h=1.655 if s>0 else 1.193
        timber_shard(g,(-.911,y,.079),(-.916,y+.021*s,h),.168,.334,TEAK,731+s,-.4)
        timber_shard(g,(-1.067,y,.105),(-1.082,y+.028*s,h-.084),.112,.077,MARINE,71+s,4)
        prism(g,-1.107,-.739,y-.086,y+.086,.139,h-.07)
        if g.near:
            for z in (.337,.936):
                g.box((-1.124,y,z),(.028,.125,.186),WIRE,.005)
                g.bolts(-1.143,y,z,.071,.104,.012,IRON)
                g.cyl((-1.101,y-s*.072,z-.112),(-1.101,y-s*.072,z+.112),.031,WIRE,8)
            g.sign(-1.124,y,.672,.087,.194,IRON)
            g.sign(-1.127,y,.692,.041,.093,INK)
        bent_wire(g,(-.834,s*1.343,h-.296),37+s,s)
    if g.mid:
        # The lower panels of the door lie on the interior floor.
        with g.frame((.409,1.762,.327),yaw=-4,pitch=-6,roll=11):
            g.box((0,0,-.057),(2.018,1.083,.084),ASH,.011)
            n=7 if g.near else 3
            for i in range(n):
                y=1.049*((i+.5)/n-.5)
                timber_shard(g,(-.986,y,0),(.943+.151*noise(1,i),y,0),1.049/n-.009,.061,MARINE,i*23,0,.164)
            for x in (-.674,.537):
                g.box((x,.001,.068),(.117,1.064,.099),TEAK,.011)
            if g.near:
                g.box((-.071,.409,.061),(.247,.079,.047),IRON,.007)
                g.cyl((-.101,.411,.077),(-.101,.411,.185),.033,STEEL,8)
                g.cyl((-.101,.411,.175),(.056,.411,.176),.028,IRON,8)
                for x,y in product((-.674,.537),(-.421,.421)):
                    g.cyl((x,y,.11),(x,y,.132),.021,ZINC,6)
        prism(g,-.649,1.38,1.241,2.193,.148,.41)
        timber_shard(g,(-.986,-1.127,.916),(.856,-1.924,.283),.143,.161,TEAK,481,13)
        timber_shard(g,(-.986,-1.127,.826),(1.231,-1.426,.189),.108,.097,MARINE,112,3)
        if g.near:
            # Door number in the same cut metal lettering as the coastal homes.
            g.box((-1.021,1.456,.843),(.109,.362,.258),TEAK,.014)
            g.sign(-1.077,1.456,.844,.313,.203,MARINE)
            text(g,-1.079,1.454,.842,'14',.137,IVORY,1.494,3.015,1.137)
            g.bolts(-1.082,1.458,.84,.269,.153,.009)
    roof_clay(g,support,387,-1)
    crushed(g,(.174,1.944,.112),.761,.372,.171,217)
    scatter(g,support,458)
    weather(g,458)


def flanged(g,line,w,h,col,seed):
    """Buckled steel web drawn through the measured stations of a fallen truss."""
    if not g.mid:
        for a,b in zip(line,line[1:]):
            g.beam(a,b,w*.677,h,col)
        return
    b=w*.5
    a=h*.5
    t=.017
    shape=[(-b,-a),(b,-a),(b,-a+t),(.011,-a+t),(.011,a-t),(b,a-t),
           (b,a),(-b,a),(-b,a-t),(-.011,a-t),(-.011,-a+t),(-b,-a+t)]
    if not g.near:
        shape=[(-b,-a),(b,-a),(b,a),(-b,a)]
    rings=[]
    for i,p in enumerate(line):
        tangent=unit(sub(line[min(i+1,len(line)-1)],line[max(0,i-1)]))
        side=perp(tangent)
        vertical=cross(tangent,side)
        roll=.667*(noise(i,seed,771)-.5)
        u=add(mul(side,cos(roll)),mul(vertical,sin(roll)))
        v=add(mul(side,-sin(roll)),mul(vertical,cos(roll)))
        rings.append([add(p,add(mul(u,x),mul(v,y))) for x,y in shape])
    for k,(a,b) in enumerate(zip(rings,rings[1:])):
        for i in range(len(shape)):
            j=(i+1)%len(shape)
            m=(RUST if i in (1,5,7,11) else col).vary(i+seed,.151)
            for verts in ((a[i],a[j],b[i]),(b[i],a[j],b[j])):
                g.poly(verts,m)
    for k in (0,-1):
        p=rings[k]
        direction=sub(line[k],line[1 if k==0 else -2])
        for indices in ([(0,1,2,11),(3,4,9,10),(5,6,7,8)] if g.near else [(0,1,2,3)]):
            g.poly([p[j] for j in indices],WIRE,direction)


def gantry(g):
    top=[(-1.438,1.632,1.222),(-.756,1.669,1.476),(-.185,1.844,1.059),
         (.456,1.784,.729),(1.516,1.596,.634)]
    foot=[(-1.415,1.412,.327),(-.707,1.453,.411),(-.121,1.596,.316),
          (.538,1.343,.256),(1.479,1.314,.314)]
    flanged(g,top,.157,.179,PLATE,141)
    flanged(g,foot,.156,.141,BLUE,138)
    for i in range(5):
        g.beam(foot[i],top[i],.079,.096,IRON,.007)
        if i<4:
            g.beam(top[i] if i%2 else foot[i],foot[i+1] if i%2 else top[i+1],.084,.096,
                   PLATE if i%2 else BLUE,.007)
        if g.near:
            for j,p in enumerate((top[i],foot[i])):
                with g.frame(p,roll=-16):
                    g.box((0,-.074,0),(.242,.029,.218),IRON,.007)
                    if i==1 and j==0:
                        g.box((0,-.091,0),(.233,.017,.089),YELLOW,.004)
                    for x,z in product((-.084,.084),(-.071,.071)):
                        g.cyl((x,-.085,z),(x,-.111,z),.019,ZINC,6)
    prism(g,-1.491,-.439,1.351,1.769,.149,1.317)
    prism(g,-.458,.184,1.463,1.892,.149,1.071)
    prism(g,.172,1.485,1.272,1.861,.147,.664)
    if g.mid:
        g.beam((-.756,1.669,1.398),(-.342,2.528,.192),.113,.129,PLATE,.008)
        g.beam((-.185,1.836,1.021),(.423,2.399,.156),.079,.127,IRON,.009)
        p=[(-.74,1.583,1.35),(-.931,1.428,1.237),(-1.132,1.354,.917),
           (-1.187,1.337,.691),(-1.105,1.294,.524),(-.934,1.268,.461),
           (-.633,1.269,.571),(-.247,1.351,.792),(-.167,1.597,1.037)]
        g.cable(p,.039,RUBBER,7 if g.near else 4)
        g.cyl((-.726,1.665,1.584),(-.75,1.623,1.449),.071,DARK,8)
        if g.near:
            for j in range(7):
                x=.659+.119*j
                g.box((x,1.222,.305),(.047,.056,.11),ORANGE,.008)
    # A triangulated remnant of the factory end wall and its sole surviving bay.
    wall(g,-.943,[(1.145,2.57),(1.318,2.478),(1.652,2.467)],
         plaster('707a7a'),plaster('5a6766'),458,ASH_GRAY)


def torn_sheet(g):
    """Corrugated roof panel curled back along its torn lower edge."""
    def sample(t,u):
        # Four points per rib keep the fold sharp in silhouette.
        rib=max(0.,1.-abs((u*9)%1-.5)*4.)
        curl=max(0.,t-.786)/.214
        z=.232+.81*(1.-t)**1.331+.123*sin(2.84*pi*t+.56)*sin(pi*t)
        z+=.092*sin(4.541*u+.621)*(.33+t)+.285*u*curl**2
        y=-2.393+1.191*u+.183*(t-.5)+.063*sin(5.192*t)
        x=-.943+2.361*t-.141*(u-.5)+curl*.217*(noise(189,u)-.5)
        if g.near:
            z+=.054*min(1,rib)
        return (x,y,z)
    cols=36 if g.near else 9 if g.mid else 3
    rows=14 if g.near else 6 if g.mid else 3
    for i in range(rows):
        for j in range(cols):
            a=sample(i/rows,j/cols)
            b=sample((i+1)/rows,j/cols)
            c=sample((i+1)/rows,(j+1)/cols)
            d=sample(i/rows,(j+1)/cols)
            panel=aged('839190').vary(j//4,.167)
            if i==rows-3:
                panel=ORANGE.tint(.734)
            if j<cols*.331:
                panel=PLATE
            if g.near and j%4 in (1,2):
                panel=panel.tint(.826)
            for tri in ((a,b,d),(b,c,d)):
                g.poly(tri,panel,Z)
                if g.mid:
                    g.poly([sub(p,(0,0,.017)) for p in tri],DARK,NZ)
            if i==rows-1:
                g.poly((b,sub(b,(0,0,.018)),sub(c,(0,0,.018)),c),RUST,X)
    if g.near:
        for j in range(9):
            u=(j+.5)/9
            p=sample(1/7,u)
            g.cyl(p,add(p,(0,0,.028)),.019,STEEL,6)
    prism(g,-.86,-.279,-2.445,-1.202,.149,.917)
    prism(g,-.27,.263,-2.334,-1.169,.149,.592)


def ruin_truss(g):
    g.part()
    support=slab(g,174,False)
    gantry(g)
    wall(g,-.934,[(-2.486,-1.213),(-2.435,-1.273),(-2.428,-1.281),
                    (-2.415,-1.341),(-2.194,-1.537)],plaster('758086'),IVORY_COAT,183,ASH_GRAY)
    g.box((-.953,-1.839,.881),(.359,1.336,.188),PLATE,.016)
    g.box((-.922,-1.823,.973),(.231,1.213,.167),IRON,.018)
    if g.mid:
        g.box((-1.119,-1.878,.729),(.081,1.136,.281),DARK,.014)
        g.chevrons(-1.163,-1.882,.682,.971,.088,YELLOW,INK,9,.712)
        g.brand(-1.164,-2.269,.789,.103,IVORY)
        if g.near:
            text(g,-1.164,-1.492,.791,'06',.084,WHITE,1.58)
            g.bolts(-1.166,-1.876,.73,1.048,.193,.011)
            g.scuff(-1.166,-1.861,.624,.817,.063,RUST,31,9)
            # Buckled rolling shutter tracks still bolted to the fallen jamb.
            for k in BOTH:
                g.box((-1.128,-1.854+.609*k,.615),(.192,.078,.846),IRON,.009)
                g.cyl((-1.217,-1.854+.609*k,.444),(-1.257,-1.854+.609*k,.444),.032,STEEL,6)
        g.cable([(-1.186,-1.241,.959),(-1.354,-1.267,.821),(-1.487,-1.39,.548),
                 (-1.52,-1.537,.387),(-1.413,-1.747,.325),(-1.206,-1.967,.362),
                 (-1.142,-2.252,.527)],.018,WIRE,6 if g.near else 3)
    torn_sheet(g)
    crushed(g,(.579,1.78,.149),.814,.397,.199,294)
    crushed(g,(-.331,-1.839,.173),.711,.317,.246,34)
    scatter(g,support,371,True)
    weather(g,371)


def handrail(g):
    spine=[(-1.387,-2.119,.229),(-.843,-2.335,.331),(-.223,-2.295,.393),
           (.379,-2.217,.606),(1.278,-2.113,.458)]
    g.cable(spine,.063,PLATE,10 if g.near else 5)
    lower=[(-1.235,-1.354,.166),(-.816,-1.53,.168),(-.28,-1.548,.177),
           (.389,-1.487,.228),(1.354,-1.346,.163)]
    if g.mid:
        g.cable(lower,.047,IRON,9 if g.near else 4)
        for i in range(len(spine)-1):
            g.beam(spine[i],lower[i],.061,.068,PLATE,.007)
            if g.near:
                for t in (.24,.497,.743):
                    a=lerp(spine[i],spine[i+1],t)
                    b=lerp(lower[i],lower[i+1],t)
                    if i==2 and t!=.743:
                        b=add(b,(0,-.31,.048))
                    g.cyl(a,b,.024,PLATE,6)
                with g.frame(spine[i],yaw=4):
                    g.cyl((-.041,0,0),(.041,0,0),.074,IRON,9)
        for p in (spine[-1],lower[-1]):
            g.cyl(p,add(p,(.048,0,0)),.066,ORANGE,8)
    prism(g,-.024,1.242,-2.29,-1.941,.16,.519)


def ruin_slab(g):
    g.part()
    support=slab(g,347)
    # The upper terrace landed diagonally across its own floor. Embedded
    # aggregate and reinforcement are exposed on both edges of the break.
    wall_remnant(g,(-.291,1.732,.347),(-8,9,5),(2.47,1.163,.262),IVORY_COAT,734,True)
    wall_remnant(g,(.757,1.916,.274),(78,-11,-13),(1.416,.864,.248),CELADON,829,False)
    wall_remnant(g,(-.984,-1.967,.274),(103,6,-9),(1.367,1.003,.228),TERRAZZO,41,False)
    prism(g,-.918,.383,1.246,2.207,.065,.472)
    prism(g,.362,1.217,1.333,2.212,.084,.625)
    handrail(g)
    if g.mid:
        timber_shard(g,(.962,-2.446,.145),(-1.347,-1.492,.321),.109,.147,SAIL_COLOR,631,29)
        for i in range(3):
            y=1.647+.134*i
            g.cable([(.92,y,.439),(1.133,y,.511),(1.337,y+.097,.537),
                     (1.477,y+.126,.446),(1.569,y+.083,.287)],.023,WIRE,7 if g.near else 3)
        if g.near:
            for k in range(3):
                x=-.954+.116*k
                g.cyl((x,-2.283,.272),(x+.141,-2.456,.381),.023,WIRE,6)
    crushed(g,(.572,1.767,.138),.964,.498,.343,177)
    crushed(g,(-.763,-2.157,.13),.598,.365,.127,473)
    scatter(g,support,647)
    weather(g,647)
