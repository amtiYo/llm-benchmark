"""Highline's common airside palette, open glazing, rails and livery."""
from gardens import *

CHALK=plaster('eee6cb')
SILICA=plaster('d3d5c9')
HONEY=plaster('d2c19e')
FLINT=plaster('898d89')
DECK=Mat('8d9189',.672,.19,tex=1,scale=.724)
LINO=Mat('8b9b93',.4,.15,tex=1,scale=.39)
BRAZIL=timber('9b633e')
HULL=aged('1f4652')
SASH=aged('315a61')
SKY=aged('407d84')
PEBBLE=aged('94a29b')
TANGERINE=aged('ec6329')
BEAK=aged('ff9838')
OXIDE=aged('b3421c')
SAFETY=aged('fbbf55')
NACRE=aged('eee6d0')
OPTIC=Mat('447997',.19,.659,tex=5)
NIMBUS=Mat('295265',.182,.581,tex=5)
HORIZON=Mat('6bb4bb',.231,.533,tex=5)
CITRUS=lamp('ffbf4a',2.57)
TUBE=lamp('ffeac9',3.529)
STRIP=lamp('aff6f7',2.115)
RUBY=lamp('fa321b',8.4)
MICA=Mat('2e3b40',.438,.223,tex=5)
TAR=Mat('222933',.758,.038,tex=3,scale=1.131)


def disc(g,x,y,z,r,m,n=18,start=0,end=tau):
    partial=abs(end-start)<tau-.001
    v=[(y,z)] if partial and abs(end-start)<=pi-.01 else []
    v.extend((y+r*cos(start+i*(end-start)/n),z+r*sin(start+i*(end-start)/n)) for i in range(n+int(partial)))
    g.ink(x,v,m)


def insignia(g,x,y,z,h,m=TANGERINE,sun=SAFETY):
    """Sunset between two swept, upward wings over a receding runway."""
    def flash(pts):
        g.ink(x,[(y+h*u,z+h*v) for u,v in pts],m)
    disc(g,x,y,z+.227*h,.252*h,sun,16 if g.near else 7)
    for s in BOTH:
        flash([(s*.067,-.084),(s*.296,-.078),(s*1.013,.366),(s*.49,.298)])
        flash([(s*.094,-.144),(s*.241,-.154),(s*.735,-.007),(s*.526,-.021)])
        flash([(s*.018,-.058),(s*.03,-.057),(s*.210,-.427),(s*.04,-.473)])


def highline(g,x,y,z,h,m=WHITE,wing=TANGERINE,subtitle=''):
    insignia(g,x,y-3.54*h,z,1.127*h,wing)
    text(g,x,y+1.026*h,z,'HIGHLINE',h,m,1.963,3.097,.952,.168)
    if g.near and subtitle:
        text(g,x,y+1.007*h,z-.946*h,subtitle,.232*h,m,1.469,4.853,1.18)

def checkers(g,track,z0,z1,depth,a=TANGERINE,b=NACRE,rows=2,first=0,pitch=0.):
    """Individual flush ceramic safety panels swept around a curved edge."""
    def tiles(k):
        n=math.hypot(track[k+1][0]-track[k][0],track[k+1][1]-track[k][1])
        return max(1,round(n/(pitch or ((z1-z0)/rows))))
    k=first
    gap=.008 if g.near else 0
    for i,(p,q) in enumerate(zip(track,track[1:])):
        p0,p1=station(p,0.,depth),station(q,0.,depth)
        length_=math.dist(p0,p1)
        if length_<.001:
            continue
        n=tiles(i)
        for j in range(n):
            for row in range(rows):
                lo=z0+(z1-z0)*row/rows+gap
                hi=z0+(z1-z0)*(row+1)/rows-gap
                l=lerp(p0,p1,j/n+gap/length_)
                r=lerp(p0,p1,(j+1)/n-gap/length_)
                u,v=unit((p[2],p[3],0.)),unit((q[2],q[3],0.))
                normal=unit(add(u,v))
                col=(b if (k+row)%2==0 else a)
                if g.near:
                    col=col.vary(k*49+row,.062)
                g.poly(((*l[:2],lo),(*r[:2],lo),(*r[:2],hi),(*l[:2],hi)),col,normal,
                       tints=(.814,.873,1.034,1.044) if g.near else None)
            k+=1
    return k


def panel(g,track,z0,z1,d0,d1,m,reverse=False,fade=True):
    """Glazing or spandrel with a raked profile and continuous corner normals."""
    s=-1 if reverse else 1
    slope=-(d1-d0)/(z1-z0)
    for p,q in zip(track,track[1:]):
        p0,q0=station(p,z0,d0),station(q,z0,d0)
        p1,q1=station(p,z1,d1),station(q,z1,d1)
        if math.dist(p0,q0)<.0001:
            continue
        u,v=(mul(unit((pt[2],pt[3],slope)),s) for pt in (p,q))
        tints=(.714,.783,1.157,1.093) if fade else None
        g.poly((p0,q0,q1,p1),m,u,normals=(u,v,v,u),tints=tints)


def joints(track,pitch,omit_last=False):
    for i,(a,b) in enumerate(zip(track,track[1:])):
        n=max(1,round(math.dist(a[:2],b[:2])/pitch))
        for j in range(n+int(i==len(track)-2 and not omit_last)):
            t=j/n
            yield tuple(x+(y-x)*t for x,y in zip(a,b))

def rail(g,track,z,color=SAFETY,post=HULL,h=1.039,plinth=.168,solid=True):
    """Metal crash rail with offset bolts and worn handgrip."""
    closed=math.dist(track[0][:2],track[-1][:2])<.001
    if solid and g.near:
        collision_track(g,track,z,z+h,.104)
    if not g.mid:
        edge(g,track,z,z+plinth,0,SILICA)
        edge(g,track,z+h-.115,z+h,0,color)
        return
    ribbon(g,track,z-.019,z+plinth,-.074,.042,SILICA,paint=IVORY)
    ribbon(g,track,z+h-.08,z+h,-.046,.048,color)
    if g.near:
        ribbon(g,track,z+.572*h,z+.612*h,-.011,.023,post)
        if plinth<.314:
            ribbon(g,track,z+.376*h,z+.401*h,-.014,.016,IRON)
    for i,p in enumerate(joints(track,1.451 if g.near else 2.317,closed)):
        v=station(p,z+(plinth+h-.04)*.5)
        g.box(v,(.069,.071,h-plinth-.036),post,skip=(Z,NZ))
        if g.near and not i%2:
            g.box(station(p,z+plinth+.046),(.091,.104,.093),STEEL,skip=(NZ,))
            g.box(station(p,z+h-.126),(.083,.086,.091),post.tint(.862),skip=(Z,))

def strip(g,p,w=1.394,light=TUBE,vertical=False):
    """Linear canopy light. Local Y is the long axis."""
    with g.frame(p,pitch=90 if vertical else 0):
        g.box((0,0,-.041),(.193,w,.083),HULL)
        g.box((0,0,-.091),(.151,w-.067,.059),light,.018)
        if g.near:
            for s in BOTH:
                g.box((0,s*(w*.5-.087),-.071),(.21,.046,.138),STEEL)
                g.box((s*.092,0,-.112),(.014,w-.23,.019),IRON)

def stripe(g,x,y,w,z,depth=.163,n=11,m=TANGERINE,alt=NACRE,slope=.591):
    """Stencil hazard markings onto a horizontal surface, along local Y."""
    with g.frame((x,y,z),pitch=-90):
        g.chevrons(0,0,0,w,depth,m,alt,n,slope)


def floor_legend(g,p,yaw,word,h,m=IVORY):
    with g.frame(p,yaw=yaw,pitch=-90):
        text(g,0,0,0,word,h,m,1.864,3.52,1.09)


def signpost(g,p,yaw,primary,detail,col=HULL,w=2.24,icon=True):
    """An enamel directional plate with a warm backlit strip across its top."""
    with g.frame(p,yaw=yaw):
        g.box((0,0,0),(.083,w,.546),col,.022)
        if not g.mid:
            return
        g.sign(-.045,0,.222,w-.083,.027,TUBE)
        dy=.243 if icon else 0.
        text(g,-.047,dy,.074,primary,.148,NACRE,1.851,3.61,.989)
        if icon:
            insignia(g,-.048,-w*.5+.293,.021,.229,NACRE)
        if g.near:
            text(g,-.048,dy,-.116,detail,.066,SAFETY,1.412,3.931)
            g.bolts(-.043,0,-.013,w-.111,.394,.016)
            g.scuff(-.05,0,-.227,w-.138,.052,IRON,9,13)
