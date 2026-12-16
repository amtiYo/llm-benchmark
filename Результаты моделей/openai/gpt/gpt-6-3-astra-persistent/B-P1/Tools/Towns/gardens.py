"""Planters, patterned sailcloth and trailing bougainvillea for the Miraluz."""
from furniture import *
from arcades import linen,cloth
from arch_flora import scrub,fan_leaf
from greenery import blade

LEAVES=[Mat(v,.746,.018,tex=2,scale=.65) for v in
        ('45622e','608738','56743d','4c6329','798f48','426739','8c9d4c')]
BOUGAINVILLEA=[Mat(v,.721,.006) for v in ('b6374e','d94b55','e77469','ed9465')]
SOIL=rock('543a29')
LATTICE=timber('875c40')


def palm_spray(g,p,h,seed):
    """Fan of bent pinnate leaves growing from the same pot."""
    n=9 if g.near else 5 if g.mid else 3
    for i in range(n):
        theta=2.39996323*i+.613*seed
        out=(cos(theta),sin(theta),0.)
        side=cross(Z,out)
        bend=.474+.49*noise(i,seed,91)
        reach=h*(.277+.383*noise(i,seed,47))*(1.131-.531*bend)
        high=h*(.817+.248*noise(seed,i,31))
        def rib(t):
            r=reach*t**1.716
            z=high*(bend*t+.361*sin(2.94*t))
            return add(p,add(mul(out,r),mul(Z,z)))
        m=LEAVES[(i+seed)%len(LEAVES)]
        if g.near:
            count=6
            for j in range(count):
                lo=.116+.877*j/count
                hi=.116+.877*(j+1)/count
                a,b=rib(lo),rib(hi)
                w=max(.011,h*.108*sin(pi*lo)**.639)
                for s in BOTH:
                    drop=.827 if j<4 else 1.23
                    c=add(b,add(mul(side,s*w),add(mul(out,.819*w),mul(Z,-drop*w*.632))))
                    d=add(a,add(mul(side,.72*w*s),add(mul(out,.518*w),mul(Z,-drop*w*.589))))
                    color=m.vary(j,.164)
                    for tri in ((a,b,d),(b,c,d)):
                        g.poly(tri,color,Z,tints=(.746,.924,1.079))
                        g.poly(tri,color.tint(.816),NZ)
            g.cyl(p,rib(.216),.016,m,4)
        else:
            fan_leaf(g,p,rib(1.),mul(side,h*.177),mul(Z,h*.233),m)


def urn(g,p,seed,h=1.54,r=.369):
    with g.frame(p):
        height=r*1.847
        pot=COTTA if seed%3 else LOUVRE
        volume(g,-r*.871,r*.871,-r*.871,r*.871,0.,height)
        if g.near:
            g.revolved(ZERO,(0,0,height),
                       [(0.,r*.661),(.134,r*.741),(.822,r*.964),(.837,r*1.063),
                        (.927,r*1.068),(.962,r*.92),(1.,r*.828)],
                       [SAND,pot,pot,SALT,BRASS,SOIL],12)
            g.cyl((0,0,height*.31),(0,0,height*.347),r*.834,BRASS,12,caps=False)
        elif g.mid:
            g.cyl(ZERO,(0,0,height),r*.741,pot,7,r)
        else:
            return
        palm_spray(g,(0,0,height-.083),h,seed)
        if g.near:
            scrub(g,(0,0,height-.072),r*1.462,seed,True)


def vine(g,p,seed,drop):
    n=6 if g.near else 3
    def point(t):
        return add(p,(-.417*sin(1.946*t)-.073*sin(8*t),
                      .231*sin(4.187*t+.281*seed)*t,-drop*t**1.37))
    if g.mid:
        g.cable([point(i/n) for i in range(n+1)],.014 if g.near else .029,LEAVES[2],4 if g.near else 3)
        count=round(drop*9.472) if g.near else 5
        for i in range(count):
            u=i/count
            a=point(u)
            v=(.748+.356*noise(seed,i))*(1.-.529*u)
            side=(-1 if i%2 else 1)*v
            b=add(a,(-.128*v,.288*side,-.182*v))
            width=mul(unit((.016,.724,side)),(.106 if g.near else .19)*v)
            fan_leaf(g,a,b,width,(-.029,0,.011),LEAVES[(i+seed)%len(LEAVES)])
            if g.near and noise(seed,i,11)>.641:
                for j in range(3):
                    t=tau*j/3+seed
                    tip=add(b,(-.061,.077*cos(t),.077*sin(t)))
                    fan_leaf(g,b,tip,(0,-.041*sin(t),.041*cos(t)),(-.022,0,.005),
                             BOUGAINVILLEA[(seed+i+j)%len(BOUGAINVILLEA)])
    else:
        fan_leaf(g,p,point(.93),(0,.313,0),(-.227,.034,.019),LEAVES[0])


def window_box(g,p,width,seed):
    """A narrow tray secured to the outside of an upper balcony railing."""
    with g.frame(p):
        g.box((0,0,0),(.374,width,.331),COTTA,.031)
        if g.mid:
            g.box((0,0,.147),(.419,width+.062,.112),SAND,.019)
            g.face((0,0,.211),(.341,0,0),(0,width-.068,0),SOIL,Z)
            if g.near:
                for s in BOTH:
                    g.box((.013,width*.33*s,-.113),(.503,.087,.194),BRASS,.008)
        n=max(3,round(width/.313)) if g.near else max(2,round(width/.591))
        for i in range(n):
            y=width*((i+.5)/n-.5)
            if g.mid:
                scrub(g,(0,y,.162),.374+.28*noise(i,seed,28),seed+i*3,False)
            if i%2==0:
                vine(g,(-.063,y,.219),seed+i,.814+1.287*noise(seed,i,8))


def planter(g,p,yaw,w,seed,h=.674,d=.941):
    with g.frame(p,yaw=yaw):
        rounded(g,-d*.5,d*.5,-w*.5,w*.5,-.043,h-.029,.208,SALT,4,True)
        if g.mid:
            rounded(g,-d*.5-.026,d*.5+.026,-w*.5-.041,w*.5+.041,h-.081,h,.222,COTTA,4)
            g.face((0,0,h+.006),(d-.119,0,0),(0,w-.166,0),SOIL,Z)
            if g.near:
                g.sign(-d*.5-.005,0,h*.36,w-.391,.071,BRASS)
                shell_mark(g,-d*.5-.007,0,h*.677,.172,DEEP_BLUE)
        n=max(3,round(w/.45)) if g.near else 3 if g.mid else 2
        for i in range(n):
            y=w*((i+.5)/n-.5)
            s=seed+i
            lift=.567+.361*noise(s,21)
            scrub(g,((.184 if i%2 else -.166)*d,y,h-.051),lift,s,i%3==0)
            if g.near and i%3==0:
                for j in range(3):
                    blade(g,(.03,y,h-.066),.623*s+j*2.39,lift*1.34,.573,.097,LEAVES[(s+j)%7],4)


def canopy(g,x0,x1,y0,y1,z,seed,shade=CREAM_FABRIC):
    """Stitched fabric stretches across a roof frame, loose between the ribs."""
    n,m=(21,12) if g.near else (7,4) if g.mid else (2,1)
    def point(i,j):
        u,v=i/n,j/m
        wave=.153*(1-cos(u*pi*4.))
        flutter=.046*sin(u*19.144+seed+v*1.272)
        drop=sin(v*pi)
        top=z-.216*sin(pi*u)-drop*(wave+flutter)
        return x0+(x1-x0)*u,y0+(y1-y0)*v,top
    for i in range(n):
        for j in range(m):
            p,q=point(i,j),point(i+1,j)
            u,v=point(i,j+1),point(i+1,j+1)
            col=shade.vary(i//3+seed,.054)
            if j in (0,m-1) and g.near:
                col=RED_FABRIC if seed%2 else MINT
            if g.mid:
                cloth(g,(p,q,v,u),col,Z)
            else:
                g.poly((p,q,v,u),col,Z)


def pergola(g,p,d,w,h,seed,curtains=False):
    """Teak shade structure, open to the front with a bowed fabric ceiling."""
    with g.frame(p):
        x,y=d*.5,w*.5
        for a,b in product(BOTH,repeat=2):
            u,v=a*x,b*y
            g.box((u,v,h*.5),(.237,.237,h+.134),MARQUETRY,.027,solid=True)
            if g.mid:
                g.box((u,v,.273),(.356,.356,.579),SALT,.039)
                g.box((u,v,.579),(.329,.329,.081),BRASS,.009)
                g.beam((u,v,h-.772),(u-.827*a,v,h-.076),.123,.133,IPE)
                if g.near:
                    g.box((u,v,h-.239),(.278,.278,.154),BRASS,.013)
                    g.beam((u,v,h-.577),(u,v-.571*b,h-.039),.095,.084,JASMINE)
        for s in BOTH:
            g.box((s*x,0,h),(.311,w+.681,.216),IPE,.021)
            g.box((0,s*y,h+.036),(d+.563,.271,.194),MARQUETRY,.019)
        volume(g,-x-.201,x+.201,-y-.228,y+.228,h-.121,h+.147)
        if g.mid:
            count=13 if g.near else 6
            for i in range(count):
                u=(i/(count-1)-.5)*(d-.419)
                g.box((u,0,h+.201),(.128,w+.464,.182),LATTICE,.009)
            if curtains:
                for s in BOTH:
                    linen(g,-x+.071,s*(y-.618),.161,1.11,h-.199,seed+s,.84)
                    with g.frame((x-.133,s*(y-.601),0),yaw=180):
                        linen(g,0,0,.164,1.091,h-.214,seed+7*s,.483)
        canopy(g,-x+.147,x-.147,-y+.132,y-.132,h-.101,seed)
