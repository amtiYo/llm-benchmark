"""Coastal scrub, pandanus palms and curtains of trailing beach morning glory.

The cliff supplies the position of each root. The same seeds at all resolutions
keep the silhouette plants and their principal fronds in place across LODs.
"""
from basalt import *
from greenery import blade

MOSS=Mat('4e6b31',.774,.031,tex=2,scale=.549)
LEAF=[MOSS.other(c) for c in ('657d39','586e33','7b9039','638440','718c4a','3d5a28','9a9f51')]
RIND=timber('7c6a4e')
BARK=timber('685239')
BINE=timber('516139')
POLLEN=Mat('ffbb36',.63,.02)
PETAL=Mat('ce4429',.57,.026)
SHRUB=Mat('788d40',.718,.012,tex=3,scale=.785)


def fan_leaf(g,a,b,width,bend,color):
    """Two-sided kite split on the midrib, with sunlit tips."""
    mid=add(lerp(a,b,.536),bend)
    left=add(mid,width)
    right=sub(mid,width)
    ns=unit(cross(sub(left,a),sub(b,a)))
    ns2=unit(cross(sub(b,a),sub(right,a)))
    chord=unit(add(ns,ns2))
    if dot(ns,chord)<.42:
        # A tight fold keeps independent normals across its midrib.
        directions=(ns,ns2)
    else:
        directions=(chord,chord)
    for k,(p,t,shared) in enumerate(((left,ns,directions[0]),(right,ns2,directions[1]))):
        uv=((0,0),(.461,.148-.296*k),(1,0))
        normal=(shared,t,shared)
        g.poly((a,p,b),color,t,uv,normal,tints=(.632,.903+.11*k,1.173))
        # A separate, shaded underside keeps the foliage opaque in silhouette.
        g.poly((a,p,b),color.tint(.893),mul(t,-1),uv,[mul(q,-1) for q in normal],tints=(.632,.886,1.096))


def scrub(g,p,h,seed,bloom=False,detailed=False):
    angle=tau*noise(seed)
    n=7 if detailed and g.near else 9 if g.near else 5 if g.mid else 3
    for i in range(n):
        theta=angle+i*2.39996323
        direction=(cos(theta),sin(theta),0.)
        tangent=cross(Z,direction)
        s=noise(i,seed,183)
        spread=h*(.642+.477*noise(i,seed,321))*(1.-.461*s)
        lift=h*(.274+.721*s)
        center=add(p,mul(direction,.102*h))
        tip=add(center,add(mul(direction,spread),mul(Z,lift)))
        bend=add(mul(Z,h*(.097+.191*noise(i,seed,13))),mul(tangent,.112*h))
        size=h*(.116+.094*noise(i,seed,37))*(1. if g.near else 1.62)
        wide=add(mul(tangent,size),mul(Z,h*(.174*noise(seed,i,22)-.091)))
        m=LEAF[(int(seed)+i)%len(LEAF)]
        if detailed and g.near and i%2==0:
            blade(g,center,theta,lift,spread,size,m,4,.79)
        else:
            fan_leaf(g,center,tip,wide,bend,m)
    if bloom and g.near:
        # A pair of warm bracts just above the centre of the rosette.
        for k in range(2):
            a=add(p,(.125*k,-.142*k,.519*h))
            b=add(a,(.153,-.066,.389*h))
            fan_leaf(g,a,b,(.039,.028,0),(-.019,.025,.042),MOSS)
            for i in range(3):
                u=angle+i*2.117+k
                tip=add(b,(.184*cos(u),.184*sin(u),.165+.061*i))
                fan_leaf(g,sub(b,mul(Z,.064)),tip,(-.071*sin(u),.071*cos(u),0),(.01,.01,.063),
                         PETAL if i<2 else POLLEN)


def palm(g,cliff,x,y,h,sweep,seed):
    """Small windswept palms, with broken frond tips and a ringed crownshaft."""
    z=cliff.ray(x,y)
    if z is None:
        return
    h=min(h,37.57-z)
    if h<2.61:
        return
    def stem(t):
        sway=(.161+.176*noise(seed,17))*sin(pi*t)
        return x+sweep[0]*t*t+sway, y+sweep[1]*t*t-.24*sin(pi*t),z-.336+h*t
    n=8 if g.near else 5 if g.mid else 3
    nodes=[stem(i/n) for i in range(n+1)]
    g.cable(nodes,.14,RIND,9 if g.near else 5)
    if g.near:
        for i in range(14):
            t=.077+.064*i
            g.cyl(stem(t),stem(t+.009),.154,BARK,8,.139,caps=False)
        g.solid((x+sweep[0]*.1,y+sweep[1]*.1,z+1.197),(.263,.267,2.447))
    g.cyl(stem(.839),stem(1.032),.203,BINE,8 if g.near else 4,.126)
    start=stem(1.)
    for i in range(13 if g.near else 9 if g.mid else 6):
        a=seed+2.39996323*i+.228*noise(i,seed,46)
        d=(cos(a),sin(a),0)
        side=cross(Z,d)
        v=noise(i,seed,34)
        arch=.52+1.091*v
        reach=1.568+1.078*noise(i,seed,35)
        bend=-1.582+2.194*v
        # The trade wind carries a frond further on the leeward side.
        bias=(.482*sweep[0],.422*sweep[1],0)
        def rib(t):
            return add(start,add(add(mul(d,t*reach),mul(bias,t*t)),mul(Z,t*bend+arch*sin(2.657*t))))
        w=.263+.147*noise(i,seed,77)
        color=LEAF[(i+seed)%len(LEAF)] if v>.165 else MOSS.other('8d7642')
        if not g.mid:
            fan_leaf(g,start,rib(1),mul(side,w*1.193),mul(Z,arch*.585),color)
            continue
        count=8 if g.near else 4
        for k in range(count):
            lo,hi=k/count,(k+1)/count
            p,q=rib(lo),rib(hi)
            width=w*max(.076,sin(pi*lo)**.57)
            end=w*max(.092,max(0,sin(pi*hi))**.61)
            for s in BOTH:
                l=width*(.768+.32*noise(seed,i,s,k))
                r=end*(.68+.361*noise(seed,i,s,k+1))
                u=add(p,(0,0,-.669*l))
                v=add(q,(0,0,-.671*r))
                a=add(u,add(mul(side,s*l),mul(d,l*(1.+.281*noise(seed,i,k)))))
                b=add(v,add(mul(side,s*r),mul(d,r*(1.+.233*noise(seed,i,k+1)))))
                if g.near and noise(seed,i,s,k,9)>.663:
                    b=lerp(q,b,.519)
                for f in ((p,a,q),(q,a,b)):
                    g.poly(f,color,Z,tints=(.844,.919,1.126))
                    g.poly(f,color.tint(.769),NZ)
    if g.near:
        for i in range(5):
            a=seed+2.389*i
            p=add(stem(.961),(.188*cos(a),.188*sin(a),-.051))
            g.cyl(sub(p,(0,0,.222)),p,.062,LEAF[0],7,.124)
            g.cyl(p,add(p,(0,0,.096)),.124,LEAF[1],7,.058)


def curtain(g,cliff,x,z,side,drop,seed,branches):
    """Follow an undercut lip, then let a few tendrils hang well clear of it."""
    count=branches if g.near else max(1,branches//2) if g.mid else 1
    for strand in range(count):
        u=(strand+.5)/count-.5
        a=x+1.916*u
        crown=z+.551*noise(seed,strand)
        edge=cliff.ray(a,crown,axis=1,side=side)
        if edge is None:
            continue
        # A plant roots against the edge on a rock shelf half a metre inboard.
        top=cliff.ray(a,edge-.516*side,limit=crown+1.4)
        if top is None or top<crown-.19:
            top=crown+.138
        y=side*min(15.793,abs(edge)+.386)
        away=(0,side,0)
        root=(a,edge-side*.591,top-.264)
        upper=(a+.095,y,crown+.137)
        low=crown-drop*(1.-.943*abs(u))*(.814+.334*noise(seed,strand,5))
        low=max(20.64 if abs(a)<16.23 else 2.393,low)
        if crown-low<.717:
            continue
        # Close to the mouth, leave a clear rectangular flight channel.
        if cliff.part==LINK and not g.mid and strand>0:
            continue
        d=.871*noise(seed,strand,38)-.43
        n=6 if g.near else 3 if g.mid else 2
        def pendant(t):
            dx=d*t+.141*sin(5.832*t+.527*seed)*t
            dy=.187*sin(pi*t)+.06*sin(11.714*t)
            return a+.095+dx, y+side*dy, crown+.137-(crown+.137-low)*t
        stem=[root,upper]+[pendant(i/n) for i in range(1,n+1)]
        color=LEAF[(seed+strand)%len(LEAF)]
        if g.mid:
            g.cyl(root,upper,.052,BINE,4,caps=False)
            g.cable(stem[1:],.048 if g.near else .076,BINE,4 if g.near else 3)
        else:
            fan_leaf(g,root,pendant(1),mul(X,.559),mul(away,.667),color)
            continue
        leaves=round((crown-low)*2.823)+3 if g.near else 7
        for k in range(leaves):
            t=k/leaves
            p=pendant(t)
            v=(1-.683*t)*(.713+.552*noise(k,strand,seed))
            r=((k%2)*2-1)*v
            leaf=add(p,(.453*r,side*(.164+.097*noise(k,seed))*v,-.359*v))
            width=mul(unit((.631,.114*side,r)),(.158 if g.near else .268)*v)
            fan_leaf(g,p,leaf,width,mul(away,.095*v),color.vary(k+.439*seed,.218))
        if strand==count//2:
            scrub(g,(a,edge-side*.628,top-.186),.871,seed)


def brushes(g,cliff,seed):
    # Sparse bands follow the foot of the steepest slopes and both trail verges.
    for i in range(137 if cliff.part==LINK else 95):
        u=seed+i
        s=-1 if noise(u,228)<.5 else 1
        if cliff.part==LINK:
            x=-16.458+34.424*noise(u,493)
            y=s*(2.567+4.372*noise(u,112))
        elif cliff.part==LAND:
            x=-38.128+16.133*noise(u,293)
            y=-10.986+15.131*noise(u,561)
        else:
            x=18.514+19.621*noise(u,642)
            y=s*(2.794+8.071*noise(u,58))
        if not g.near and i>22:
            continue
        if not g.mid and i>5:
            continue
        z=cliff.ray(x,y)
        if z is None or z<9.36:
            continue
        # Skip false overhang roots on sheer vertical faces.
        test=cliff.ray(x+.211,y+s*.157)
        if test is None or abs(z-test)>.661:
            continue
        h=.31+.859*noise(u,123)**2
        if i<22:
            h+=.417
        detailed=abs(y)<3.846 and x>-16.945 and h>.58
        scrub(g,(x,y,z-.122),h,u,i%8==4,detailed)


def foot_cover(g,land,sea):
    for cliff,seed in ((land,1237),(sea,1573)):
        brushes(g,cliff,seed)
    for cliff,x,y,h,sweep,seed in (
        (land,-27.9,-5.491,5.879,(-1.03,-.52),6),
        (land,-24.619,-7.246,3.951,(.57,-.77),21),
        (sea,30.763,5.18,5.617,(1.27,-.21),42),
        (sea,27.283,7.823,4.173,(.433,.159),58),
        (sea,23.353,-5.117,4.85,(.315,-.819),79)):
        palm(g,cliff,x,y,h,sweep,seed)
    for i,(cliff,x,z,s,d) in enumerate((
        (land,-34.774,21.941,-1,6.714), (land,-32.447,22.386,-1,8.678),
        (land,-27.638,25.17,-1,4.628), (land,-25.209,29.272,-1,8.934),
        (land,-21.413,21.892,-1,9.273), (land,-18.942,16.827,-1,3.71),
        (sea,19.87,22.317,-1,4.736), (sea,22.125,24.136,-1,8.94),
        (sea,31.577,21.297,-1,6.872),(sea,26.67,19.697,1,7.512),
        (sea,23.214,23.966,1,8.885), (sea,34.38,20.218,1,6.374))):
        curtain(g,cliff,x,z,s,d,524+i,4+i%3)


def crown_cover(g,crown):
    brushes(g,crown,1787)
    for x,y,h,sweep,seed in ((-8.411,3.217,4.169,(-.665,.414),72),
                             (10.714,-3.471,4.726,(1.29,-.419),143)):
        palm(g,crown,x,y,h,sweep,seed)
    for s,places in ((-1,(-15.27,-11.11,-9.41,-5.585,.195,2.712,8.214,12.722,14.379)),
                     (1,(-12.914,-8.282,-4.178,2.112,6.624,12.394,15.337))):
        for i,x in enumerate(places):
            seed=924+i+231*s
            curtain(g,crown,x,spine(x)-.762,s,3.712+5.416*noise(seed),seed,3+i%3)
