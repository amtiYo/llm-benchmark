"""Coastal high street planting and the low boundaries of private gardens."""
from forge import *
from arch_flora import fan_leaf,scrub
from greenery import blade
from fallen import grit,fallen_leaf
from deco import volume,shell_mark

STEM=timber('685337')
BARK=timber('80603d')
RUSHES=[Mat(v,.765,.012,.048,tex=2,scale=.856) for v in
        ('729249','83963d','96a653','759645','94a044','8f8e46','779044','aa9b58','b59d57')]
TRUMPET=[Mat(v,.652,.018) for v in ('ba3b23','d8652a','eea240','e5bb6e')]
BRACKEN=[Mat(v,.741,.021,.036,tex=2,scale=.896) for v in
         ('5a7a36','698c39','739142','547339','849b4c','405d2f','789842')]
BOUGAINVILLEA=[Mat(v,.682,.021,.068,tex=1,scale=1.94) for v in
               ('bd2957','dc5183','cc326f','e6558e','f06e98','c6386e','bd3981','dc4165')]
FERRO=aged('2c5757')
DAUB=plaster('d3c5a6')
COAST=plaster('bf7152')
GLAZE=Mat('267575',.273,.163,tex=1,scale=1.)
BRONZE=Mat('ba8c50',.391,.561,tex=0)


def reed(g,p,angle,scale,seed):
    """A reed curved by the onshore wind. The central pleat catches the sun."""
    growth=(cos(angle),sin(angle),0.)
    side=cross(Z,growth)
    m=RUSHES[(seed+int(scale*5))%len(RUSHES)]
    h=scale*(.639+.441*noise(seed,8))
    spread=scale*(.141+.296*noise(seed,7))
    width=scale*(.009+.021*noise(seed,9))*(1. if g.near else 1.99 if g.mid else 3.118)
    n=4 if g.near else 2 if g.mid else 1
    wave=.187+.496*noise(seed,2)
    old=None
    for i in range(n+1):
        t=i/n
        a=add(p,add(mul(growth,spread*t**1.684),mul(Z,h*(t*wave+.381*sin(2.519*t)))))
        a=add(a,(scale*t*.097,scale*t*t*.148,.0))
        trans=add(side,mul(growth,.512*sin(3.127*t+angle)))
        w=width*(.021+.871*(1.-t)+.492*sin(pi*t))
        pair=[add(a,mul(trans,w*s)) for s in BOTH]
        if old:
            pts=[old[0],old[1],pair[1],pair[0]]
            direct=unit(cross(sub(pts[1],pts[0]),sub(pts[2],pts[0])))
            low=.586+.651*(i-1)/n
            high=.592+.611*t
            for sign in BOTH:
                # Split the twisted tip rather than projecting a single plane.
                for indices in ((0,1,2),(0,2,3)):
                    points=[pts[j] for j in indices]
                    color=m if sign>0 else m.tint(.871)
                    tones=[low if j<2 else high for j in indices]
                    g.poly(points,color,mul(direct,sign),tints=tones)
        old=pair


def plume(g,p,seed,scale):
    y=.231*scale
    x=(noise(seed,23)-.5)*.312
    a,b=add(p,(.026,x*.51,scale*.438)),add(p,(x,y,scale*.806))
    c=add(b,(x*.472,y*.219,scale*.217))
    if g.near:
        g.cable([p,a,b,c],.007,RUSHES[2],4)
        for i in range(7):
            root=lerp(b,c,i/8)
            angle=seed+i*2.39
            tip=add(root,(.031*cos(angle),.037*sin(angle),.049))
            m=TRUMPET[(seed+i)%3]
            fan_leaf(g,root,tip,(-.031*sin(angle),.031*cos(angle),.0),(.01,.0,.017),m)
    else:
        fan_leaf(g,p,c,(.033,.014,0),(.048,.018,.017),RUSHES[3])
        fan_leaf(g,b,c,(.027,.023,0),(.012,.024,.021),TRUMPET[seed%3])


def grass(g,p,h,seed):
    with g.frame(p):
        for i in range(14 if g.near else 4 if g.mid else 2):
            a=i*2.39996323+seed*.69
            r=.139*noise(i,seed,5)
            origin=(r*cos(a),r*sin(a),-.051)
            reed(g,origin,a,h*(.552+.536*noise(i,seed,14)),seed*17+i)


def thicket(g):
    g.part()
    for i in range(12 if g.mid else 5):
        n=11 if g.mid else 4
        y=-1.396+2.617*i/n
        x=.243*sin(i*1.697+.932)
        h=.363+.583*noise(i,19)
        grass(g,(x,y,0),h,73+i*19)
        if g.mid:
            if i in (0,3,7,10):
                scrub(g,(x-.097,y,-.021),h*.483,16+i,False)
            if i in (1,2,6,9):
                plume(g,(x,y,0),37+i,.752+.221*noise(i,8))
            if g.near and i in (2,4,7,10):
                for j in range(4):
                    blade(g,(-x,y,-.049),2.399*j+i,.453+.419*noise(i,j),
                          .414,.051,RUSHES[(i+j)%7],6,.781)
    if g.near:
        for i in range(26):
            p=.591*sin(i*2.91),3.127*(noise(i,6)-.5),-.002
            if i%2==0:
                grit(g,p,.019+.066*noise(i,8),.021+.056*noise(i,79),i+19)
            else:
                fallen_leaf(g,p,2.391*i,.751+.42*noise(i,3),i+31)


def petal(g,a,b,width,bend,m):
    """A pointed six-sided bract, curled forward on one side."""
    dt=sub(b,a)
    normal=unit(cross(dt,width))
    middle=add(lerp(a,b,.284),mul(bend,.711))
    end=add(lerp(a,b,.682),bend)
    points=[a,sub(middle,mul(width,.733)),sub(end,width),b,
            add(end,mul(width,.943)),add(middle,mul(width,.69))]
    axis=unit(width)
    f0=unit(add(normal,mul(axis,.39)))
    f1=unit(sub(normal,mul(axis,.37)))
    normals=[normal,f1,f1,normal,f0,f0]
    tones=(.621,.928,1.112,1.196,1.011,.972)
    uv=[(.0,.0),(.281,-.364),(.734,-.489),(1.,0),(.724,.476),(.281,.371)]
    g.poly(points,m,normal,uv,normals,tones)
    g.poly(points,m.tint(.927),mul(normal,-1),uv,[mul(q,-1) for q in normals],tones)


def bracts(g,p,angle,seed,scale):
    """Three pink-magenta bracts cup the small white flowers at their centre."""
    m=BOUGAINVILLEA[seed%len(BOUGAINVILLEA)]
    axis=unit((-.894,.576*cos(angle),.493*sin(angle)))
    axial=perp(axis)
    crosswise=cross(axis,axial)
    for k in range(3 if g.near else 2):
        theta=angle+k*2.094
        side=add(mul(axial,cos(theta)),mul(crosswise,sin(theta)))
        tangent=cross(axis,side)
        tip=add(p,mul(add(mul(axis,.788),side),scale))
        col=m.vary(k+seed,.103)
        leaf=petal if g.near else fan_leaf
        leaf(g,p,tip,mul(tangent,scale*.561),mul(axis,scale*.213),col)
    if g.near and seed%3==0:
        mid=add(p,mul(axis,scale*.831))
        g.face(mid,mul(axial,.025),mul(crosswise,.021),IVORY,axis)


def bouquet(g,p,scale,seed,bloom=True):
    count=10 if g.near else 4 if g.mid else 2
    for i in range(count):
        angle=2.39996323*i+.718*seed
        radius=scale*(.592+.52*noise(i,seed,5))
        side=(0,cos(angle),sin(angle))
        tangent=cross(NX,side)
        grow=.614+.627*noise(i,seed,7)
        tip=add(p,add(mul(side,radius),mul(NX,radius*grow*.48)))
        width=.334 if g.near else .627 if g.mid else 1.127
        m=BRACKEN[(seed+i)%len(BRACKEN)]
        if not g.mid and bloom and i==1:
            m=BOUGAINVILLEA[seed%len(BOUGAINVILLEA)]
        leaf=petal if g.near and i%3==0 else fan_leaf
        leaf(g,p,tip,mul(tangent,width*radius),mul(NX,.148*radius),m)
        if not bloom or not g.mid:
            continue
        if (g.near and i%3==0) or (not g.near and i==1):
            loc=add(lerp(p,tip,.676),mul(NX,radius*.249))
            bracts(g,loc,angle,seed+i*61,scale*(.348 if g.near else .688))


def drape(g,p,length,seed,spread=.692):
    """A flowering runner under its own weight."""
    n=7 if g.near else 4 if g.mid else 2
    def point(t):
        return add(p,(-.172*sin(2.311*t)-.057*t*sin(7.*t+seed),
                      spread*(.288*sin(4.01*t+seed)*t+.481*t*cos(seed)),-length*t**1.374))
    if g.mid:
        g.cable([point(i/n) for i in range(n+1)],.014 if g.near else .027,STEM,4 if g.near else 3)
    for i in range(1,n+1):
        u=i/n
        size=(.223 if g.near else .286 if g.mid else .354)*(1.-.518*u)
        bouquet(g,point(u),size,seed+7*i,i%3!=0)


def vines(g):
    """Ground-rooted vine climbing the nearest wall at X approximately +0.48."""
    g.part()
    base=.161,-.413,-.118
    for i,(y,h) in enumerate(((-1.307,2.343),(-.829,3.137),(.427,2.961),(1.452,2.757))):
        points=[]
        n=7 if g.near else 5 if g.mid else 3
        for j in range(n+1):
            t=j/n
            p=(base[0]+.093*sin(7.*t+1.462*i)-.16*t,
               base[1]+(y-base[1])*t**1.784+.276*sin(6.137*t+i)*t,
               base[2]+t*(h-base[2]))
            points.append(p)
        if g.mid:
            g.cable(points,.042 if i==0 else .024,BARK if i%2 else STEM,6 if g.near else 4)
        for j,p in enumerate(points[max(1,n//3):]):
            seed=i*137+j*11
            h=.193+.127*noise(seed,8)
            size=h*(1. if g.near else 1.329 if g.mid else 1.563)
            bouquet(g,p,size,seed,j>=2)
        seed=i*137+(len(points)-max(1,n//3)-1)*11
        drape(g,points[-1],1.058+.872*noise(i,34),seed+3,.483)
        if g.near:
            for j in (3,5):
                a=points[j]
                b=add(a,(-.217,.316*cos(seed+j),.236))
                g.cyl(a,b,.016,STEM,5,.008)
                bouquet(g,b,.154,seed+j,True)
    if g.mid:
        scrub(g,(.166,-.473,-.093),.489,37,False)
        points=[(-.071,-1.354,2.133),(-.106,-.746,2.627),(-.183,.016,2.518),(-.071,.741,2.597)]
        g.cable(points,.018,STEM,5)
        for i in range(5 if g.near else 3):
            bouquet(g,(-.186,-.714+(.344 if g.near else .682)*i,2.542+.146*sin(i)),.207,23+i,True)
        # A younger shoot on the shaded side connects the long runner to
        # the crown. Leave gaps between the older woody stems below.
        points=[(.061,-.343,1.187),(.031,.457,1.592),(-.116,.818,2.151),(-.088,.371,2.581)]
        g.cable(points,.016,BARK,5)
        for i,(p,q) in enumerate(zip(points,points[1:])):
            bouquet(g,p,.251,195+i,False)
            if g.near:
                bouquet(g,lerp(p,q,.493),.184,71+i,False)
    if g.near:
        for i in range(13):
            p=.54*(noise(i,71)-.67),2.682*(noise(i,151)-.5),.004
            fallen_leaf(g,p,1.396*i,.437+.299*noise(i,13),75+i,
                        BOUGAINVILLEA[i%len(BOUGAINVILLEA)] if i%3 else BRACKEN[i%7])


def gatepost(g,y):
    g.box((0,y,.466),(.443,.417,2.093),DAUB,.041,grid=.833,solid=True)
    g.box((0,y,1.492),(.537,.489,.144),COAST,.019)
    if not g.mid:
        return
    g.box((0,y,.117),(.494,.463,.374),STONE,.029)
    g.box((0,y,1.401),(.476,.458,.091),CEMENT,.012)
    g.box((0,y,1.584),(.434,.392,.077),DAUB,.019)
    if g.near:
        for i in range(2):
            g.box((0,y,.327+i*.137),(.462,.438,.057),GLAZE,.008)
        for side in BOTH:
            with g.frame((0,y,1.183),yaw=180 if side>0 else 0):
                with g.frame((-.224,0,0),roll=45):
                    g.box(ZERO,(.043,.239,.239),GLAZE,.009)
                    g.sign(-.024,0,0,.146,.146,BRONZE)
                shell_mark(g,-.251,0,.012,.102,GLAZE)
                g.scuff(-.224,0,-.453,.319,.364,CEMENT,41+side,13)


STONE=plaster('ad9e88')


def fence(g):
    g.part()
    g.box((0,0,.145),(.283,4.618,1.246),DAUB,.031,grid=1.132,solid=True)
    g.box((0,0,.756),(.361,4.597,.142),COAST,.018)
    for s in BOTH:
        gatepost(g,2.244*s)
    volume(g,-.051,.051,-2.116,2.116,1.146,1.341)
    g.box((0,0,1.318),(.082,4.402,.079),FERRO,.013)
    if g.mid:
        g.box((0,0,1.194),(.043,4.281,.046),FERRO)
        g.box((0,0,.047),(.329,4.483,.327),STONE,.018)
        for i in range(-10,11,1 if g.near else 2):
            h=1.389+.039*cos(i*1.571)
            y=i*.194
            offset=(.069,-.042,-.031) if i==4 else ZERO
            g.beam((0,y,.804),add((0,y,h),offset),.033,.036,FERRO)
            if g.near and i%2==0:
                u,v,w=add((0,y,h),offset)
                g.cyl((u,v,w-.033),(u,v,w+.039),.057,BRONZE,6,.019)
        if g.near:
            for i in range(-5,5):
                y=(2*i+1)*.194
                g.loop((0,y,1.017),X,.149,.017,FERRO,10,4)
            for k in range(8):
                y=.511*(k-3.5)
                g.box((0,y,.827),(.394,.494,.069),COAST.vary(k,.127),.01)
                for s in BOTH:
                    with g.frame((0,y,.548),yaw=180 if s>0 else 0):
                        if k%2:
                            g.sign(-.144,0,0,.399,.087,GLAZE)
                        g.scuff(-.146,0,-.181,.419,.247,STONE,4+15*k,12)
        grass(g,(-.223,-1.873,0),.516,437)
        grass(g,(.269,1.72,0),.429,137)
        g.cable([(-.262,-1.793,-.068),(-.228,-1.701,.631),(-.309,-1.509,1.177),
                 (-.059,-1.556,1.361)],.027,STEM,5)
    # A flowering cluster spills over the short garden boundary.
    for i,p in enumerate(((-.123,-1.926,1.362),(-.06,-1.557,1.361),(-.137,-1.146,1.319))):
        bouquet(g,p,.261 if g.near else .316,23+i,True)
        if i!=1:
            drape(g,p,.821 if i==0 else .387,7+i,.367)
