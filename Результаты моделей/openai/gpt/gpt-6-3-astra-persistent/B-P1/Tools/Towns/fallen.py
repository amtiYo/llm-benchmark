"""Ground-scale scatter. Every leaf, printed ticket and stone is geometry."""
from forge import *
from stencil import text

DRY=[Mat(v,.85,.013,tex=2,scale=3.116)
     for v in ('aa703b','c69341','94653a','b8a04f','986142','8d7439','7a8844','8e913e')]
GRIT=[plaster(c) for c in ('a79579','948e7b','655f50','746f5f','b2a488')]
NEWS=Mat('e5d7af',.876,.017,tex=1,scale=2.178)
POSTER=Mat('dc6636',.816,.011,tex=1,scale=1.974)
INK_BLUE=Mat('33605c',.821,.011,tex=1,scale=1.991)
FERN=timber('94713d')
COIR=timber('806034')
HUSK=[timber(c) for c in ('9c794a','a3854b','96763e','927143','a68d54')]


def grit(g,p,r,h,seed):
    """A low, fractured pebble settling into the ground."""
    m=GRIT[seed%len(GRIT)].vary(seed,.119)
    n=4 if g.near else 3
    tip=add(p,(r*(noise(seed,2)-.5),r*.468*(noise(seed,7)-.5),h))
    ring=[]
    for i in range(n):
        a=tau*(i/n+noise(seed,i,3)*.153)
        ring.append(add(p,(r*cos(a),r*(.52+.327*noise(seed,i))*sin(a),-.005)))
    for a,b in zip(ring,ring[1:]+ring[:1]):
        g.poly((a,b,tip),m,Z,tints=(.718,.827,1.128))


def fallen_leaf(g,p,angle,scale,seed,m=None):
    """Windblown sea grape leaf with a rolled edge and ochre spine."""
    if m is None:
        m=DRY[seed%len(DRY)]
    along=(cos(angle),sin(angle),0.)
    across=cross(Z,along)
    length=.163*scale
    width=(.034+.019*noise(seed,8))*scale
    curl=(.013+.018*noise(seed,19))*scale
    if not g.near:
        a=add(p,mul(across,width))
        b=add(p,mul(across,-width))
        c=add(p,mul(along,length*.5))
        d=add(p,mul(along,-length*.5))
        g.poly([a,c,b,d],m,Z)
        return
    last=None
    for i in range(5):
        t=i/4
        x=length*(t-.5)
        y=width*.22*sin(4*t+seed)
        h=.004+curl*(.062+2.691*(t-.491)**2)
        q=add(p,add(mul(along,x),add(mul(across,y),mul(Z,h))))
        r=width*(.026+.974*sin(pi*t)**.633)
        a=add(q,add(mul(across,r),mul(Z,.343*r)))
        b=add(q,add(mul(across,-r),mul(Z,.177*r+.091*r*sin(i))))
        if last:
            g.poly((last[0],last[1],q,a),m,Z,tints=(1.03,.79,.927,1.179))
            g.poly((last[1],last[2],b,q),m,Z,tints=(.93,.84,.931,.916))
            if i==4 and seed%3==0:
                root=add(q,mul(along,.027*scale))
                g.poly((q,root,add(q,mul(across,.007))),m.tint(.669),Z)
        last=(a,q,b)


def flyer(g,p,angle,style):
    """Half-folded printed ephemera from the quayside stalls."""
    with g.frame(p,yaw=angle):
        sx,sy=((.237,.299) if style==0 else (.116,.207))
        main=NEWS if style==0 else INK_BLUE
        mark=INK_BLUE if style==0 else NEWS
        g.face((0,-.116*sy,.008),(.981*sx,0,0),(0,.768*sy,0),main,Z)
        with g.frame((0,sy*.266,.008),roll=18 if style else 32):
            g.face((0,sy*.117,0),(.981*sx,0,0),(0,.234*sy,0),main.tint(.944),Z)
            if g.near:
                for i in range(4):
                    g.face((sx*(i-1.5)*.117,sy*.119,.002),(sx*.063,0,0),(0,sy*.162,0),mark,Z)
        if not g.near:
            return
        with g.frame((0,-.116*sy,.011),pitch=-90):
            if style:
                text(g,0,0,.014,'FERRY',.026,mark,1.36,3.682)
                g.sign(0,0,-.017,.144,.009,POSTER)
                g.brand(0,.036,-.035,.017,NEWS)
            else:
                g.sign(0,0,.071,.207,.066,POSTER)
                text(g,-.002,0,.071,'SOL',.041,NEWS,1.627,4.27,1.221)
                g.sign(0,-.051,-.032,.094,.093,mark)
                g.brand(-.002,-.051,-.031,.057,NEWS)
                for i in range(8):
                    w=.063+.017*noise(13,i)
                    g.sign(0,.011+.5*w,.011-i*.014,w,.006,mark)


def shell(g,p,yaw,seed):
    """Dry coconut with a flaked patch of coir."""
    with g.frame(p,yaw=yaw,pitch=11):
        color=COIR.vary(seed,.197)
        g.revolved((-.142,0,0),(.127,0,0),
                   [(0,.023),(.176,.079),(.619,.115),(.853,.097),(1.,.049)],
                   [FERN,color,color,color.tint(.753)],8 if g.near else 5,smooth=False)
        if g.near:
            for i in range(3):
                a=tau*i/3
                y,z=.022*cos(a),.022*sin(a)
                g.cyl((.123,y,z),(.131,y,z),.012,ASH,5)
            for i in range(4):
                y=(i-1.5)*.026
                u=.061+.022*noise(seed,i)
                g.poly([(-.099,y,u),(-.012,y+.009,.131),(.053,y+.021,.102)],
                       DRY[(seed+i)%len(DRY)],Z)


def fallen_palm(g,p,angle,scale,seed):
    """Split and buckled windfall frond with tapered vanes along the rachis."""
    with g.frame(p,yaw=angle):
        n=29 if g.near else 10 if g.mid else 5
        def backbone(t):
            return (scale*(.116*sin(3.661*t)+.019*sin(11*t)),
                    scale*(t-.483)*2.694,
                    scale*(.031+.148*sin(pi*t)*(.687+.313*sin(5.43*t))))
        if g.mid:
            g.cable([backbone(i/n) for i in range(n+1)],.014*scale,FERN,5 if g.near else 3)
            if g.near:
                g.cyl(backbone(0),backbone(.134),.056*scale,COIR,7,.021*scale)
        for i in range(n):
            t=.116+.829*i/n
            a,b=backbone(t),backbone(t+.683/n)
            for side in BOTH:
                k=seed+7*i+side*2
                if g.near and noise(k,193)>.894:
                    continue
                spread=scale*(.218+.238*noise(k,4))*(.226+.774*sin(pi*t)**.78)
                skew=.29+.592*noise(k,6)
                tip=a[0]+side*spread,a[1]+spread*skew,.014+.047*noise(k,51)
                m=HUSK[k%5].vary(i,.079)
                if not g.mid:
                    g.poly((a,b,tip),m,Z)
                    continue
                p,q=a,b
                count=4 if g.near else 2
                for j in range(1,count+1):
                    fraction=j/count
                    delta=sin(fraction*pi)
                    h=delta*.034*sin(i*1.18+side)
                    u=add(lerp(a,tip,fraction),
                          (side*spread*.138*delta,-spread*.231*delta,h))
                    width=scale*(.048 if g.near else .183)*(.892+.254*noise(k,j,17))
                    width*=1.-.929*fraction**2
                    v=add(u,(-.531*width*side,width,.416*width))
                    g.poly((p,q,v),m,Z,tints=(1.099,.781,.862))
                    g.poly((p,v,u),m,Z,tints=(1.099,.862,1.099))
                    p,q=u,v


def litter(g):
    g.part()
    flyer(g,(-.073,-.164,.002),-31,0)
    flyer(g,(.263,.791,.004),69,1)
    if g.mid:
        flyer(g,(-.431,-1.147,.006),31,1)
        for i in range(29 if g.near else 11):
            pos=(.881*(noise(i,5)-.5),2.784*(noise(i,83)-.5),.002)
            grit(g,pos,.019+.037*noise(i,4),.007+.031*noise(i,61),37+i)
        for i in range(8):
            y=2.647*(noise(i,111)-.5)
            fallen_leaf(g,(.342*sin(i*3.771),y,.004),i*2.39,.673+.522*noise(i,13),54+i)
        # A dented paper juice cup lying on its side.
        with g.frame((.169,-.681,.064),yaw=27,pitch=5):
            n=9 if g.near else 5
            g.revolved((-.077,0,0),(.089,0,0),
                       [(0.,.041),(.093,.042),(.731,.052),(.914,.054),(1.,.051)],
                       [NEWS,POSTER,NEWS,NEWS],n)
            if g.near:
                g.cyl((.089,0,0),(.094,0,0),.043,ASH,9)
                g.cyl((.093,0,0),(.168,.011,.014),.006,NEWS,5)
                with g.frame((0,-.049,0),yaw=90):
                    g.brand(-.008,0,0,.042,NEWS)


def fronds(g):
    g.part()
    fallen_palm(g,(-.124,.043,0.),7,.974,9)
    if g.mid:
        shell(g,(.471,-.429,.088),-38,17)
        shell(g,(.337,-.641,.091),43,28)
        for i in range(16 if g.near else 8):
            p=.622*sin(i*2.381+.813),2.743*(noise(i,77)-.5),.007
            fallen_leaf(g,p,i*2.399,.711+.467*noise(i,1),77+i)
        if g.near:
            for i in range(21):
                p=(1.288*(noise(i,21)-.5),2.871*(noise(i,33)-.5),.002)
                grit(g,p,.014+.044*noise(i,3),.015+.022*noise(i,5),18+i)
