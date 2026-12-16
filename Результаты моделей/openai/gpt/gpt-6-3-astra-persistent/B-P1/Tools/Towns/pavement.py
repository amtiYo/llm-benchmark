"""Reversible five-metre footpath modules for coastal high streets.

The curb faces local -X. Adjacent lengths meet along Y regardless of style.
The lower forecourt runs in the other direction, from street to doorstep.
"""
from forge import *
from deco import annulus,volume
from fallen import grit,fallen_leaf

WALKS=('walk','walk_drain','walk_drop','walk_brick')
WIDTH=2.4
PITCH=5.
TOP=.15
LOW=.041
COURT=.078
GUTTER=-.944
LIME=plaster('c7beab')
BLOCK=plaster('b9b29f')
STONE=plaster('a8a396')
CAPE=plaster('918d7d')
MORTAR=plaster('756e5d')
PATCH=plaster('969084')
FISSURE=plaster('655f51')
RUBBLE=plaster('998d76')
PAINT=plaster('d3b261')
BLUE=plaster('4a7c7c')
TILE=plaster('af7357')
QUARRY=plaster('b99672')
CAST=Mat('4c524f',.486,.451,tex=4,scale=.884)
OXIDE=Mat('865e42',.586,.399,tex=4,scale=.788)
SHADOW=Mat('2c312d',.87,.038,tex=1,scale=.391)


def grade(x,y):
    a=min(1.,max(.0,(x-GUTTER)/1.044))
    b=min(1.,max(.0,(abs(y)-.782)/.803))
    return TOP-(TOP-LOW)*(1.-a)*(1.-b)


def flat(x,y):
    return TOP


def forecourt(x,y):
    return COURT


def patch(g,path,z,m,cast=.0):
    points=[(x,y,z(x,y)+cast) for x,y in path]
    g.poly(points,m,Z,path)


def fissure(g,p,q,z,seed,w=.013,n=7,m=FISSURE,h=.003):
    """Crack with a wandering centre and a few fine forks."""
    dx,dy=q[0]-p[0],q[1]-p[1]
    span=math.hypot(dx,dy)
    nx,ny=-dy/span,dx/span
    old=None
    for i in range(n+1):
        t=i/n
        jiggle=span*.118*(noise(i,seed,10)-.5)*sin(t*pi)
        a=p[0]+t*dx+nx*jiggle,p[1]+t*dy+ny*jiggle
        radius=w*(.741-.671*t)*(.849+.446*noise(i,seed,12))
        pair=[(a[0]+nx*s*radius,a[1]+ny*s*radius) for s in BOTH]
        if old:
            patch(g,[old[0],old[1],pair[1],pair[0]],z,m,h)
        if n>4 and i in (2,4):
            size=span*(.097+.144*noise(i,seed,3))
            sign=1 if i==4 else -1
            tip=(a[0]+size*(sign*nx+.386*ny),a[1]+size*(sign*ny-.386*nx))
            fissure(g,a,tip,z,seed+i,radius*.491,3,m,h+.001)
        old=pair


def flag(g,x0,x1,y0,y1,z,m,seed,edge=.007,crumb=.04,curb=False):
    """A cast slab with uneven broken corners, a bevel and a shallow drip face."""
    def n(i):return noise(i,seed)
    if not g.near:
        patch(g,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z,m)
        return
    r=[min((x1-x0)*.26,(y1-y0)*.27,edge+.004+crumb*n(i)**2) for i in range(4)]
    def rim(e):
        f=e*.57
        return [(x0+e,y0+r[0]+f),(x0+r[0]+f,y0+e),(x1-r[1]-f,y0+e),(x1-e,y0+r[1]+f),
                (x1-e,y1-r[2]-f),(x1-r[2]-f,y1-e),(x0+r[3]+f,y1-e),(x0+e,y1-r[3]-f)]
    top=rim(edge)
    bottom=rim(0.)
    patch(g,top,z,m)
    for i,(p,q) in enumerate(zip(bottom,bottom[1:]+bottom[:1])):
        a,b=top[i],top[(i+1)%8]
        pts=[(*p,z(*p)-edge),(*q,z(*q)-edge),(*b,z(*b)),(*a,z(*a))]
        col=m.edge().vary(seed+i,.054)
        g.poly(pts,col,Z)
        if curb or edge>.008:
            ud=(p[1],q[1]) if abs(p[0]-q[0])<abs(p[1]-q[1]) else (p[0],q[0])
            depth=.293 if curb else .043
            down=[(*p,z(*p)-depth),(*q,z(*q)-depth)]
            m0=m.tint(.839).vary(seed+i,.083)
            g.poly([down[0],down[1],pts[1],pts[0]],m0,
                   uv=[(ud[0],0),(ud[1],0),(ud[1],depth),(ud[0],depth)],
                   tints=(.63,.69,1.103,.983))


def bed(g,x0,x1,y0,y1,xs,ys,level,grout,material):
    """Concrete core with buried skirt, including the ramp under a driveway."""
    def plane(x,y):return level(x,y)-grout
    for a,b in zip(xs,xs[1:]):
        for u,v in zip(ys,ys[1:]):
            patch(g,[(a,u),(b,u),(b,v),(a,v)],plane,material)
    for x,s in ((x0,NX),(x1,X)):
        for a,b in zip(ys,ys[1:]):
            za,zb=plane(x,a),plane(x,b)
            g.poly([(x,a,-.57),(x,b,-.57),(x,b,zb),(x,a,za)],material,s,
                   [(a,-.57),(b,-.57),(b,zb),(a,za)])
    for y,s in ((y0,NY),(y1,Y)):
        for a,b in zip(xs,xs[1:]):
            za,zb=plane(a,y),plane(b,y)
            g.poly([(a,y,-.568),(b,y,-.568),(b,y,zb),(a,y,za)],material,s,
                   [(a,-.568),(b,-.568),(b,zb),(a,za)])


def curb_mark(g,a,b,z,m,seed):
    """An uneven stripe of old municipal paint around the curb lip."""
    n=11 if g.near else 1
    for i in range(n):
        u=a+(b-a)*i/n
        v=a+(b-a)*(i+1)/n
        t=.092 if g.near else .105
        x=-1.173
        worn=t*(.792+.191*noise(seed,i,8))
        path=[(x,u),(x+worn,u),(x+t,v),(x,v)]
        if g.near and noise(seed,i,11)>.846:
            continue
        patch(g,path,z,m.vary(i,.078),.005)
        if g.near:
            h=.071*(.531+.469*noise(seed,i,9))
            g.poly([(-1.201,u,z(-1.2,u)-.038),(-1.201,u,z(-1.2,u)-.033-h),
                    (-1.201,v,z(-1.2,v)-.036-h*.816),(-1.201,v,z(-1.2,v)-.039)],m,NX)


def granite(g,seed,level,style):
    joints=[-2.496,-1.585,-.782,.782,1.585,2.496] if style=='drop' else (
        [-2.496,-1.517,-.519,.519,1.493,2.496] if style=='drain' else
        [-2.496,-1.647,-.83,.078,.86,1.676,2.496])
    for i,(a,b) in enumerate(zip(joints,joints[1:])):
        if style=='drain' and i==2:
            inlet(g)
            continue
        shade=LIME.vary(i+seed,.098)
        flag(g,-1.198,GUTTER-.005,a+.006,b-.006,level,shade,seed+i,.024,.059,True)
        if g.mid and not g.near:
            g.poly([(-1.196,a,level(-1.196,a)),(-1.196,b,level(-1.196,b)),
                    (-1.196,b,-.068),(-1.196,a,-.068)],shade.tint(.784),NX)
        if style=='drop' and i in (1,3):
            curb_mark(g,a+.073,b-.073,level,PAINT,i)
        if style=='brick' and i%3==0:
            curb_mark(g,a+.063,b-.141,level,BLUE,i)
        if style=='drain' and i in (1,3):
            curb_mark(g,a+.122,a+.316,level,PAINT,i+8)
        if g.near:
            if noise(i,seed,393)>.339 and style!='drop':
                y=.384*a+.616*b
                fissure(g,(-1.171,y),(-.993,y+.159),level,seed+i,.007,4)
            g.scuff(-1.202,(a+b)*.5,level(-1.18,(a+b)*.5)-.065,
                    (b-a)*.778,.073,CAPE,seed+i,6)


def inlet(g):
    """Cast-iron storm inlet with a recessed mouth and broken grating."""
    g.box((-1.064,0,.066),(.263,1.019,.157),CAST,.014,skip=(NZ,))
    if not g.mid:
        return
    g.sign(-1.198,0,.072,.907,.089,SHADOW)
    g.face((-1.064,0,.149),(.178,0,0),(0,.935,0),SHADOW,Z)
    if g.near:
        for i in range(17):
            y=(i-8)*.054
            if i==12:
                # Broken tooth in the iron grid.
                g.box((-.998,y,.146),(.073,.022,.021),OXIDE)
                g.beam((-1.141,y,.157),(-1.107,y+.011,.138),.018,.021,OXIDE)
            else:
                g.box((-1.064,y,.147),(.191,.021,.022),CAST.vary(i,.219),skip=(NZ,))
            if i%2==0:
                g.box((-1.194,y,.071),(.024,.022,.098),CAST.vary(i,.213),skip=(NZ,X))
        for x,y in product((-1.158,-.966),(-.479,.479)):
            g.cyl((x,y,.138),(x,y,.162),.019,OXIDE,6)


def ironwork(g):
    """A utility cover with a spalled outer cement ring, studs and keyways."""
    x,y=.592,-1.081
    n=24 if g.near else 10
    if g.near:
        annulus(g,x,y,.154,.323,.418,CAPE,n)
        annulus(g,x,y,.163,.316,.358,OXIDE,n)
    g.cyl((x,y,.136),(x,y,.159),.327,CAST,n,caps=True)
    if not g.near:
        return
    annulus(g,x,y,.164,.277,.303,SHADOW,n)
    annulus(g,x,y,.168,.117,.146,IRON,n)
    for i in range(12):
        with g.frame((x,y,.168),yaw=i*30.):
            g.box((.211,0,-.004),(.106,.022,.018),IRON.vary(i,.212),skip=(NZ,))
            if i%3==0:
                g.cyl((.336,0,-.014),(.336,0,.003),.018,STEEL,6)
            if i in (2,8):
                g.face((.262,.044,.001),(.041,0,0),(0,.029,0),SHADOW,Z)
    with g.frame((x,y,.166),pitch=-90):
        g.brand(0,0,0,.098,IVORY)


def tactile(g):
    """Two ribbed ochre inserts either side of the centre of the curb ramp."""
    for s in BOTH:
        cy=.348*s
        def raised(x,y):return grade(x,y)+.006
        patch(g,[(-.799,cy-.319),(-.461,cy-.319),(-.461,cy+.319),(-.799,cy+.319)],
              raised,PAINT)
        if g.near:
            for i in range(7):
                x=-.77+i*.047
                g.face((x,cy,raised(x,cy)+.004),(.024,0,.0025),(0,.589,0),PAINT.tint(.814),Z)
            for a,b in product(BOTH,repeat=2):
                x=-.632+.121*a
                y=cy+.292*b
                g.cyl((x,y,raised(x,y)-.004),(x,y,raised(x,y)+.008),.013,IRON,5)


def concrete(g,seed,level,style):
    ys=[-2.495,-1.585,-.782,.782,1.585,2.495] if style=='drop' else [
        -2.495,-1.604,-.527,.583,1.594,2.495]
    for row,(x0,x1) in enumerate(((GUTTER,.098),(.1,1.188))):
        for i,(a,b) in enumerate(zip(ys,ys[1:])):
            k=i+row*19+seed
            mat=(STONE if style=='drain' else BLOCK).vary(k,.084)
            if noise(k,93)>.891:
                mat=LIME.vary(k,.068)
            # A patch of contrasting stone where the water main was opened.
            if row==1 and i==3 and style=='plain':
                mat=PATCH
            flag(g,x0+.004,x1-.004,a+.006,b-.006,level,mat,k,.01,.067)
            if g.near:
                if style!='drop' and noise(k,43)>.527:
                    u=lerp((x0,a,0),(x1,b,0),.417+.176*noise(k,55))
                    fissure(g,(x0+.067,a+.157),(u[0],u[1]),level,k,.011)
                if noise(k,81)>.649 and (style!='drop' or row==1):
                    with g.frame(((x0+x1)*.5,(a+b)*.5,TOP+.002),pitch=-90):
                        g.scuff(0,0,0,(b-a)*.808,(x1-x0)*.893,CAPE,k,7)
    if style=='drain':
        ironwork(g)
    if style=='drop':
        tactile(g)


def salt_runoff(g,top,x,y,radius,seed,m):
    """Dark iron wash at seams, evaporating towards the drier outer edge."""
    for i in range(9):
        x0=x+.041+.731*radius*noise(seed,i)
        depth=(.048+.313*noise(i,seed,9))*radius
        h=top(x0,y)+.0015+.000076*i
        extent=.041+.034*noise(i,81)
        path=[(x0,y+.016,h),(x0+extent,y+.016,h),
              (x0+.714*extent,y+depth,h),(x0+.123*extent,y+depth*.915,h)]
        if depth>.039:
            g.poly(path,m,Z,[p[:2] for p in path],tints=(.68,.78,1.016,.983))


def seam_debris(g,seed,level,style):
    if not g.near:
        return
    sign=1 if style in ('drop','plain') else -1
    y=.637*sign if style=='drain' else 1.779*sign
    if style=='drain':
        salt_runoff(g,level,GUTTER,-.507,.947,seed,STONE)
    if style=='plain':
        salt_runoff(g,level,.116,.591,1.029,seed,PATCH)
    for i in range(12):
        u=GUTTER+.061*(noise(seed,i,3)-.47)
        v=y+.719*(noise(i,seed,8)-.5)
        grit(g,(u,v,level(u,v)-.005),.007+.016*noise(seed,i,4),.011+.017*noise(seed,i,9),i+seed)
    for i in range(3 if style=='drain' else 1):
        u=GUTTER+.131*(noise(i,seed)-.314)
        v=y+.329*(noise(i,seed,47)-.48)
        fallen_leaf(g,(u,v,level(u,v)+.004),noise(i,seed,9)*tau,.601+.261*noise(i,seed,19),i+seed)


def brickwork(g,x0,x1,y0,y1,z,seed,style):
    warm=(TILE,RUBBLE,QUARRY,BLOCK,QUARRY)
    pale=(LIME,BLOCK,STONE,BLOCK,CAPE)
    colors=warm if style=='brick' else pale
    nx=7 if style=='brick' else 12
    ny=9 if style=='brick' else 6
    if not g.near:
        nx=4 if style=='brick' else 6
        ny=6 if style=='brick' else 4
    for i in range(nx):
        w=(x1-x0)/nx
        u,v=x0+w*i,x0+w*(i+1)
        length=(y1-y0)/ny
        offset=.5 if i%2 else .0
        for j in range(ny+int(bool(offset))):
            a=max(y0,y0+(j-offset)*length)
            b=min(y1,y0+(j+1-offset)*length)
            k=seed+19*i+j
            col=colors[int(noise(k,3)*len(colors))].vary(k,.09) if g.near else (
                QUARRY if style=='brick' else BLOCK).vary(k,.094)
            if g.near:
                # Shallow chisel around each paver. The continuous mortar
                # surface closes the gap between adjacent stones.
                e=.008
                rim=[(u+e,a+e),(v-e,a+e),(v-e,b-e),(u+e,b-e)]
                patch(g,rim,z,col)
                old=[(u+.001,a+.001),(v-.001,a+.001),(v-.001,b-.001),(u+.001,b-.001)]
                for t in range(4):
                    h,q=old[t],old[(t+1)%4]
                    c,d=rim[t],rim[(t+1)%4]
                    g.poly([(*h,z(*h)-.009),(*q,z(*q)-.009),(*d,z(*d)),(*c,z(*c))],
                           col.edge().tint(.916 if t%2 else 1.029),Z)
            else:
                patch(g,[(u+.006,a+.006),(v-.006,a+.006),(v-.006,b-.006),(u+.006,b-.006)],z,col)
    if g.near:
        for i in range(4):
            x=x0+(x1-x0)*(.127+.688*noise(seed,i))
            y=y0+(y1-y0)*(.119+.663*noise(i,seed))
            fissure(g,(x,y),(x+.262,y+.209),z,i+seed,.009,5)


def walkway(g,style):
    g.part()
    seed={'plain':109,'drop':83,'brick':47,'drain':76}[style]
    level=grade if style=='drop' else flat
    xs=[-1.189,GUTTER,.1,1.191] if style=='drop' else [-1.189,1.191]
    ys=[-2.498,-1.585,-.782,.782,1.585,2.498] if style=='drop' else [-2.498,2.498]
    if g.near:
        if style=='drop':
            for yi,yj in zip(ys,ys[1:]):
                for xi,xj in ((-1.2,-.375),(-.375,1.2)):
                    h=level(.5*(xi+xj),.5*(yi+yj))
                    volume(g,xi,xj,yi,yj,-.48,h)
        else:
            volume(g,-1.2,1.2,-2.5,2.5,-.479,TOP)
    if not g.mid:
        bed(g,xs[0],xs[-1],ys[0],ys[-1],[-1.189,1.191],[-2.498,2.498],
            flat,0.,QUARRY if style=='brick' else STONE)
        g.face((-1.071,0,.155),(.239,0,0),(0,4.994,0),LIME,Z)
        return
    grout=.011 if style=='brick' else .032 if g.near else .014
    bed(g,xs[0],xs[-1],ys[0],ys[-1],xs,ys,level,grout,MORTAR)
    granite(g,seed,level,style)
    if style=='brick':
        brickwork(g,GUTTER,1.188,-2.493,2.493,flat,seed,style)
    else:
        concrete(g,seed,level,style)
    seam_debris(g,seed,level,style)


def walk(g):
    walkway(g,'plain')


def walk_drain(g):
    walkway(g,'drain')


def walk_drop(g):
    walkway(g,'drop')


def walk_brick(g):
    walkway(g,'brick')


def apron(g):
    g.part()
    x,y=2.395,1.793
    volume(g,-2.4,2.4,-1.8,1.8,-.321,COURT)
    bed(g,-x,x,-y,y,[-x,x],[-y,y],forecourt,.011 if g.mid else 0.,
        MORTAR if g.mid else BLOCK)
    if g.mid:
        brickwork(g,-x+.008,x-.008,-y+.182,y-.182,forecourt,7,'court')
        for s in BOTH:
            for i in range(6):
                a=-x+.01+i*.795
                y0=s*(y-.094)
                patch(g,[(a,y0-.081),(a+.782,y0-.081),(a+.782,y0+.081),(a,y0+.081)],
                      forecourt,(TILE if i%3 else QUARRY).vary(i+17,.112))
