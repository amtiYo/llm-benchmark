"""The Works. Shared numbered pipework, civil profiles and circular floors."""
from aerostyle import *
from operations import trace,ring

FLOOR=.17
MEZZ=4.37
TRANSFER=8.57
WATERLINE=.059
LIME=plaster('d3ceb7')
CRETE=plaster('a3a59b')
BLISTER=plaster('8c8271')
WASH=plaster('e2d6ae')
MOSS=plaster('706f50')
SCALE=plaster('d5bc83')
SODA=plaster('c7d3b3')
SLUDGE=plaster('63543e')
CINNABAR=plaster('b75434')
QUARRY=rock('484a43')
SHALE=rock('78664f')
UMBER=rock('744731')
SULFUR=Mat('e5ab37',.683,.103,0,1,.75)
STEAM=Mat('558688',.634,.194,0,4,.63)
DUSK=Mat('293c40',.654,.282,0,4,.387)
BOILER=aged('2d6a69')
BAY=aged('3f8784')
MACHINERY=aged('993b27')
VERMILION=aged('ce4a2d')
TARNISH=aged('774931')
CORROSION=aged('a85c31')
WORN=aged('b39c74')
MARKER=aged('e5ae3d')
BRINE=aged('af8531')
SALTWHITE=aged('e0d9c0')
INSULATION=Mat('b4b1a2',.45,.481,0.,4,.521)
CAST=Mat('4d5959',.511,.491,0.,4,.948)
LAMINA=Mat('b1a177',.466,.418,0.,4,.729)
MUTED=Mat('282722',.693,.282,0.,7,.395)
LAVA=lamp('ff8532',3.31)
TOPAZ=lamp('ffd450',3.915)
HEAT=lamp('ffb039',6.311)
FIRE=lamp('ff6326',2.749)
PILOT=lamp('ffa839',2.636)
IRIDESCENT=lamp('72ffcb',1.927)
SALINE=Mat('458883',.254,.39,.148,5)
SPRAY=Mat('8cbd9b',.329,.273,.136,5)

STACK_POINTS=((-7.316,-4.907,.187),(7.642,4.388,.187),(-1.415,9.341,.187),(-9.784,2.52,.187),
              (-12.,0.,8.587),(0.,12.,8.587),(12.,0.,8.587))
DYNAMO_POINTS=((-4.716,3.407,.187),(6.335,3.294,.187),(-7.521,-9.648,.187),(7.771,-8.446,.187),
               (8.599,7.953,4.387),(-8.753,3.963,8.587),(5.617,12.41,8.587))
YARD_POINTS=((-6.348,3.86,.187),(-1.712,-6.36,.187),(6.758,2.646,.187))
WORKS_LAYOUT={
    'stack':((-15,25,0),90,[30,30,54]),
    'vent':((-15,25,0),90,[8,8,.34]),
    'conduit':((2.5,25,0),0,[6.4,6.6,12.5]),
    'dynamo':((19.5,25,0),90,[22,29,19]),
    'wellhead':((-22,-24,0),-90,[21,24,17]),
    'flywheel':((25.7,21.8,2.65),90,[1.6,4.4,4.4])
}
WORKS_PATH=[(-12.4,0.,0.),(-7.42,0.,.17),(-7.42,6.54,.17),(7.42,6.54,4.37),(7.42,9.58,4.37),
            (-7.42,9.58,8.57),(-7.42,12.37,8.57),(0.,12.37,8.57),(0.,14.01,8.57)]
STACK_PARTS=('base','apron','waist','rim','intake_a','intake_b','intake_c','intake_d')
DYNAMO_PARTS=('base','lower','upper','roof','front','rear','west','east','engine')
YARD_PARTS=('base','north','south','pipes')
WORKS_PARTS={'stack':STACK_PARTS,'dynamo':DYNAMO_PARTS,'wellhead':YARD_PARTS}
WORKS_CACHES={'stack':STACK_POINTS,'dynamo':DYNAMO_POINTS,'wellhead':YARD_POINTS}


def polar(r,t,z=0.):
    return r*cos(t),r*sin(t),z


def choose(g,near,middle,far):
    return near if g.near else middle if g.mid else far


def circular_volume(g,r0,r1,z0,z1,n=24,a0=0.,a1=tau,cover=False):
    """Radial wedge cover for circular decks, with no central collision."""
    if not g.near:
        return
    step=(a1-a0)/n
    inner=r0*cos(step*.5)
    outer=r1 if cover else r1*cos(step*.5)
    dy=2*r1*sin(step*.5)+.028
    for i in range(n):
        with g.frame(yaw=math.degrees(a0+(i+.5)*step)):
            volume(g,inner,outer,-.5*dy,.5*dy,z0,z1)


def sector(g,r0,r1,z0,z1,a,b,col,n=1,solid=False,top=None,caps=True):
    """One arcuate form, carrying continuous winding and a flat painted top."""
    track=circular(0.,0.,r0,a,b,n)
    ribbon(g,track,z0,z1,0.,r1-r0,col,paint=top,endcaps=caps)
    if solid:
        circular_volume(g,r0,r1,z0,z1,max(1,math.ceil((b-a)*r1/2.5)),a,b)


def decal_ring(g,r,start,end,z,w,m,n=48):
    annulus(g,0,0,z,r-w*.5,r+w*.5,m,n,start,end)


def clearance(g,p,q,r,extra=0.):
    if not g.near:
        return
    length2d=math.hypot(p[0]-q[0],p[1]-q[1])
    delta=q[2]-p[2]
    if length2d<.03:
        g.solid(lerp(p,q,.5),(1.748*r,1.748*r,abs(delta)+extra))
    else:
        a=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))
        with g.frame(lerp(p,q,.5),yaw=a):
            g.solid(ZERO,(length2d+extra,1.87*r,abs(delta)+1.85*r))


def joint(g,p,axis,r,paint=CAST,bolted=False):
    """Flange with a dark gasket, through bolts and a patch of cleaner paint."""
    col=paint if not bolted else CORROSION
    n=choose(g,14,9,6)
    d=unit(axis)
    i,j=perp(d),cross(d,perp(d))
    width=min(.146,r*.457)
    a,b=sub(p,mul(d,width)),add(p,mul(d,width))
    if g.near:
        g.revolved(a,b,[(0,r*1.015),(.089,r*1.177),(.391,r*1.177),(.417,r*1.094),
                        (.547,r*1.094),(.576,r*1.177),(.914,r*1.177),(1,r*1.02)],
                   [col,paint,col,TAR,col,paint,col],n,caps=False)
        if bolted:
            for k in range(8):
                t=tau*k/8
                u=add(p,mul(add(mul(i,cos(t)),mul(j,sin(t))),r*1.106))
                g.cyl(sub(u,mul(d,width*1.097)),add(u,mul(d,width*1.097)),min(.028,.062*r),
                      STEEL,5,smooth=False)
    elif g.mid or bolted:
        g.cyl(a,b,r*1.168,paint,n)


def elbow_path(points,r,n):
    """Quadratic bends with explicit tangents, preserving normal continuity as
    a long section turns into a short coupling. Consecutive points are corners.
    """
    axes=[unit(sub(q,p)) for p,q in zip(points,points[1:])]
    result=[(points[0],axes[0])]
    for k in range(1,len(points)-1):
        a,b,c=points[k-1:k+2]
        incoming,outgoing=axes[k-1:k+1]
        l=min(r*2.747,length(sub(b,a))*.477,length(sub(c,b))*.477)
        start=sub(b,mul(incoming,l))
        end=add(b,mul(outgoing,l))
        if dot(incoming,outgoing)<-.93:
            raise ValueError(f'Pipe doubles back at {b}')
        for i in range(n+1):
            t=i/n
            p=lerp(lerp(start,b,t),lerp(b,end,t),t)
            result.append((p,unit(lerp(incoming,outgoing,t))))
    result.append((points[-1],axes[-1]))
    return result


def tube(g,points,r,col,n=None,bends=None,cap=True,bands=True,solid=False):
    """Bent coated tube with curved UVs, optional open ends and sleeve joints."""
    if n is None:
        n=choose(g,12,7,5) if r>.283 else choose(g,8,6,4)
    if bends is None:
        bends=choose(g,5,3,2) if r>.183 else choose(g,3,2,1)
    path=elbow_path(points,r,bends)
    prev=None
    traveled=0.
    for k,(p,d) in enumerate(path):
        i=perp(d) if prev is None else unit(sub(i,mul(d,dot(d,i))))
        j=cross(d,i)
        ring_=[]
        for l in range(n+1):
            a=tau*l/n
            normal=add(mul(i,cos(a)),mul(j,sin(a)))
            ring_.append((add(p,mul(normal,r)),normal))
        if prev is not None:
            v=traveled+math.dist(path[k-1][0],p)
            for l in range(n):
                pts,normals=zip(prev[l],ring_[l],ring_[l+1],prev[l+1])
                uv=[(traveled,tau*r*l/n),(v,tau*r*l/n),(v,tau*r*(l+1)/n),(traveled,tau*r*(l+1)/n)]
                mat=col.vary(l,.053) if g.near else col
                shade=[.947+.067*nn[2] for nn in normals]
                g.poly(pts,mat,normals[0],uv,normals,shade)
            traveled=v
        if cap and k in (0,len(path)-1):
            g.poly([q for q,u in ring_[:-1]],col,mul(d,-1 if k==0 else 1))
        prev=ring_
    if solid:
        for a,b in zip(points,points[1:]):
            clearance(g,a,b,r)
    if bands:
        for k,(a,b) in enumerate(zip(path,path[1:])):
            dist=math.dist(a[0],b[0])
            if dist<max(.619,r*1.4) or dot(a[1],b[1])<.997:
                continue
            count=max(1,int(dist/4.971))
            for l in range(count):
                f=(l+.553)/count
                joint(g,lerp(a[0],b[0],f),a[1],r,CAST,k==0 and l==0)
            if g.near and dist>r*6.719:
                axis=a[1]
                for j,color in enumerate((MARKER,SALTWHITE)):
                    p=lerp(a[0],b[0],.118+j*r*.317/dist)
                    g.cyl(p,add(p,mul(axis,r*.203)),r+.008,color,n,caps=False)


def handwheel(g,p,axis,r,paint=VERMILION):
    """Decorative hand wheel and a spindle on a rusted pipe casing."""
    d=unit(axis)
    i=perp(d)
    j=cross(d,i)
    g.cyl(sub(p,mul(d,r*.882)),add(p,mul(d,r*.12)),r*.158,STEEL,8 if g.near else 5)
    if g.mid:
        g.loop(p,d,.879*r,.099*r,paint,14 if g.near else 9,5 if g.near else 3)
        for k in range(3 if g.near else 2):
            t=pi*k/(3 if g.near else 2)+.174
            v=mul(add(mul(i,cos(t)),mul(j,sin(t))),.916*r)
            g.cyl(add(p,v),sub(p,v),(.061+.004*k)*r,paint,5 if g.near else 3,caps=False)
        if g.near:
            g.cyl(sub(p,mul(d,r*.116)),add(p,mul(d,r*.137)),.213*r,DUSK,6,smooth=False)

def dial(g,p,r=.161,tilt=0.):
    with g.frame(p,roll=tilt):
        g.cyl((-.051,0,0),(.081,0,0),r,CAST,16 if g.near else 7)
        disc(g,-.054,0,0,r*.842,SALTWHITE,16 if g.near else 7)
        if g.near:
            g.loop((-.049,0,0),X,.933*r,.071*r,STEEL,15,4)
            for i in range(13):
                t=-.547+i*4.235/12
                a=(.569*r*cos(t),.569*r*sin(t))
                b=(.783*r*cos(t),.783*r*sin(t))
                trace(g,-.057,a,b,r*.061,RED if i<3 else DUSK)
            trace(g,-.059,(.124*r,-.147*r),(-.198*r,.573*r),r*.084,DUSK)
            disc(g,-.061,0,0,.123*r,MACHINERY,8)

def open_pipe(g,p,r,col=CAST,ground=0.,solid=False):
    """A vent lip around a dark, recessed opening. p is the steam origin."""
    x,y,z=p
    n=choose(g,16,10,7)
    a=x,y,ground
    g.cyl(a,p,r,col,n,caps=False)
    top=(x,y,z-.002)
    g.revolved((x,y,z-r*.343),top,[(0,r*1.011),(.181,r*1.151),(.928,r*1.151),
               (1.,r),(.993,r*.761),(.034,r*.761)],
               [CORROSION,CAST,STEEL,CAST,MUTED],n,caps=False)
    g.cyl((x,y,z-r*.733),(x,y,z-r*.31),r*.811,ONYX,n)
    if solid:
        clearance(g,a,p,r)

def turret_base(g,x,y,h,r,seed=1):
    """Cast foot of an industrial instrument, with drain holes and anchors."""
    n=choose(g,16,10,6)
    with g.frame((x,y,0.)):
        cylinder(g,0,0,FLOOR,h,r,CRETE,n,True)
        cylinder(g,0,0,h-.084,h+.067,.928*r,CAST,n)
        if g.near:
            for i in range(6):
                a=tau*i/6+seed
                p=polar(.763*r,a,h+.066)
                g.cyl(p,add(p,(0,0,.087)),.046,STEEL,6,smooth=False)

def work_badge(g,x,y,z,h,paint=MARKER,spark=IVORY):
    """Power station crest. Three rising vapour ribbons above the black shore."""
    for j in range(3):
        u=(j-1)*.201
        pts=[(u-.079,-.181),(u+.038,-.181),(u+.157,.216),(u+.069,.386)]
        g.ink(x,[(y+h*a,z+h*b) for a,b in pts],paint)
    g.ink(x,[(y+h*a,z+h*b) for a,b in ((-.531,-.234),(.531,-.234),(.291,-.411),(-.291,-.411))],spark)


def walkrail(g,track,z=TRANSFER,col=MARKER,post=DUSK,h=1.106,solid=True):
    """Industrial steel rail with foot guard, hollow uprights and a brass top.
    Declutter the smaller supports before they become subpixel highlights.
    """
    if g.near and solid:
        collision_track(g,track,z,z+h,.109)
    if not g.mid:
        edge(g,track,z+h-.182,z+h,0,col)
        if len(track)>16:
            for i,p in enumerate(track):
                if i%2:continue
                v=station(p,z+h*.5)
                g.face(v,(-p[3]*.123,p[2]*.123,0.),(0,0,h),post,(p[2],p[3],0.))
        return
    if not g.near:
        edge(g,track,z+h-.136,z+h,.041,col)
        edge(g,track,z+h-.136,z+h,-.042,col,True)
        edge(g,track,z,z+.146,.041,post)
        for i,p in enumerate(joints(track,2.4)):
            if len(track)>18 and i%2:continue
            u,v=station(p,z),station(p,z+h)
            d=(-p[3]*.073,p[2]*.073,0)
            q=[sub(u,d),add(u,d),add(v,d),sub(v,d)]
            g.poly(q,post,(p[2],p[3],0.))
            g.poly(q,post,(-p[2],-p[3],0.))
        return
    if len(track)==2 and abs(track[0][0]-track[-1][0])<.001:
        z+=.007
    ribbon(g,track,z-.014,z+.161,-.068,.04,post,paint=STEEL)
    ribbon(g,track,z+h-.082,z+h,-.049,.04,col,paint=col.tint(1.197))
    ribbon(g,track,z+.521,z+.574,-.018,.013,CAST)
    for i,p in enumerate(joints(track,1.51)):
        v=station(p,z+.572)
        g.box(v,(.071,.068,.968),post,skip=(Z,NZ))
        if i%2==0 and (len(track)>2 or (i and math.dist(p[:2],track[-1][:2])>.25)):
            g.box(station(p,z+.197),(.089,.092,.183),TARNISH,skip=(NZ,))
            g.box(station(p,z+h-.149),(.084,.079,.121),col,skip=(Z,NZ))
        if len(track)>3 and not i%9:
            g.box(station(p,z+h),(.12,.108,.107),CAST)
