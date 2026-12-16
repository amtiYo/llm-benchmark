"""Rotating airport accessories, fixed wind mast, landing strip lighting."""
from aerostyle import *

LIGHTGREEN=lamp('36ffad',9.76)
STONEWHITE=lamp('fffadc',10.91)
EDGE_BLUE=lamp('69cfff',6.475)
SOCK_WHITE=fabric('ede5c9')
SOCK_ORANGE=fabric('ed5e1b')
SOCK_ROPE=fabric('b04b21')


def beacon(g):
    """Two opposed cowlings on one independent rotating yoke."""
    g.part()
    n=21 if g.near else 11 if g.mid else 7
    g.revolved((0,0,-.013),(0,0,.341),[(0,.371),(.339,.379),(.382,.301),(1,.267)],
               [HULL,STEEL,TANGERINE],n)
    g.box((0,0,.593),(.418,.674,.629),HULL,.041)
    for i,light in enumerate((LIGHTGREEN,STONEWHITE)):
        with g.frame((0,0,.581),yaw=180*i):
            if g.mid:
                shape=[(0,.348),(.149,.471),(.213,.474),(.823,.436),(.881,.48),(1.,.48)]
                g.revolved((-.091,0,0),(-1.026,0,0),shape,
                           [STEEL,HULL,TANGERINE,HULL,STEEL],n)
            else:
                g.cyl((-.091,0,0),(-1.029,0,0),.478,TANGERINE,n)
            g.cyl((-1.026,0,0),(-1.089,0,0),.431,light,n,r2=.392)
            if g.near:
                for j in range(3):
                    g.loop((-1.09,0,0),X,.139+j*.101,.012,light.tint(.723).glow(3.5),20,4)
                for k in range(8):
                    with g.frame(roll=45*k):
                        g.cyl((-.346,.467,0),(-.84,.439,0),.021,ZINC,6)
                        g.cyl((-1.024,.458,0),(-1.042,.458,0),.016,HULL,6)
                with g.frame((-.784,0,0),yaw=0):
                    g.revolved((-.407,0,0),(-.217,0,0),[(0,.479),(1,.484)],HULL,11,caps=False,start=-.462,end=pi+.462)
                g.box((-.514,0,.434),(.398,.116,.091),SASH,.023)
                g.sign(-1.099,0,0,.807,.012,IVORY)
                g.sign(-1.101,0,0,.018,.789,IVORY)
    if g.near:
        for i in BOTH:
            y=i*.423
            g.box((0,y,.477),(.208,.066,.619),NACRE,.033)
            g.cyl((0,y,.576),(0,y*1.221,.576),.134,HULL,14)
            g.cyl((0,y,.576),(0,y*1.267,.576),.059,STEEL,6,smooth=False)
        cylinder(g,0,0,.774,1.017,.143,SASH,12)
        cylinder(g,0,0,1.014,1.076,.116,RUBY,12)


def mast(g):
    """Fixed base, with the fabric and the rotating collar in a separate mesh."""
    g.part()
    n=14 if g.near else 8 if g.mid else 5
    volume(g,-.519,.519,-.519,.519,-.311,.254)
    volume(g,-.149,.149,-.149,.149,.211,7.462)
    cylinder(g,0,0,-.619,.247,.689,FLINT,n)
    cylinder(g,0,0,.238,.397,.482,HULL,n)
    segments=[(.356,1.428,IVORY),(1.428,2.749,TANGERINE),(2.749,3.966,NACRE),
              (3.966,5.17,TANGERINE),(5.17,6.391,NACRE),(6.391,7.381,TANGERINE)]
    def radius(z):
        return .169-.097*z/7.381
    for a,b,col in segments:
        g.cyl((0,0,a),(0,0,b),radius(a),col,n,r2=radius(b),caps=False)
    cylinder(g,0,0,7.163,7.227,.153,SASH,n)
    cylinder(g,0,0,7.465,7.599,.134,HULL,n)
    cylinder(g,0,0,7.597,7.817,.103,RUBY,n)
    if not g.mid:
        return
    for i in range(4):
        with g.frame(yaw=90*i):
            g.beam((.507,0,.244),(.106,0,1.467),.094,.109,IVORY,.012)
            g.box((.498,0,.279),(.251,.148,.053),SASH)
            if g.near:
                cylinder(g,.583,0,.278,.344,.042,STEEL,6)
                cylinder(g,.376,.129,.392,.43,.031,STEEL,6)
    if g.near:
        cylinder(g,0,0,1.383,1.518,.19,TANGERINE,n)
        g.box((-.206,0,1.237),(.067,.414,.359),HULL,.013)
        text(g,-.243,0,1.306,'WIND',.071,IVORY,1.467,3.039)
        g.chevrons(-.244,0,1.155,.381,.084,SAFETY,HULL,9,.571)
        for side in BOTH:
            g.cyl((0,0,6.979),(0,side*.354,7.093),.028,STEEL,7)
            g.cyl((0,side*.354,7.093),(.063,side*.43,6.99),.051,HULL,7,r2=.081)
            g.cyl((.063,side*.43,6.99),(.073,side*.442,6.971),.076,TUBE,7)
        g.cable([(.158,0,.472),(.207,0,.488),(.228,0,.552),(.154,0,2.327),
                 (.097,0,6.911),(.01,0,7.014)],.014,TAR,5)


def sock_point(t,a):
    """A laid-over fabric cone with a round hoop, soft pleats and a curling tail."""
    x=.578+3.066*t+.052*t*t*sin(3*a+1.48)
    center_y=.11*sin(t*4.29)*t+.161*t*t*t
    center_z=-.041-.857*t*t-.069*sin(10.21*t)*t
    pleat=.016*sin(a*7.+t*9)*sin(t*pi)+.031*sin(4*a-6*t)*t
    wrinkle=t*(.012*cos(11*a+22*t)+.014*sin(3*a-17*t))
    width=.531-.371*t+pleat+wrinkle
    return (x+width*.291*t*sin(a),center_y+width*(1+.128*t)*cos(a),center_z+width*sin(a))


def sock(g):
    """The orange-and-white fabric is thin and open at both ends."""
    g.part()
    n=25 if g.near else 12 if g.mid else 6
    m=5 if g.near else 2 if g.mid else 1
    cylinder(g,0,0,-.117,.112,.129,TANGERINE,10 if g.near else 6)
    if g.mid:
        cylinder(g,0,0,.068,.117,.141,STEEL,10)
        g.loop((.571,0,-.041),X,.529,.022,IVORY,n,6 if g.near else 4)
    for i in range(4 if g.mid else 2):
        a=tau*i/(4 if g.mid else 2)+.543
        p=sock_point(0,a)
        g.cyl((.044,0,0),p,.015 if g.near else .023,STEEL,5 if g.near else 3,caps=False)
    def normal(t,a):
        tangent=sub(sock_point(t+.002,a),sock_point(t-.002,a))
        along=sub(sock_point(t,a+.002),sock_point(t,a-.002))
        return unit(cross(along,tangent))
    for j in range(5*m):
        tone=SOCK_ORANGE if not (j//m)%2 else SOCK_WHITE
        t0,t1=j/(m*5),(j+1)/(m*5)
        for i in range(n):
            a,b=i*tau/n,(i+1)*tau/n
            args=((t0,a),(t0,b),(t1,b),(t1,a))
            vertices=[sock_point(t,v) for t,v in args]
            normals=[normal(t,v) for t,v in args]
            tint=[.887+.096*sin(v)+.051*sin(7.*v+13*t) for t,v in args]
            uv=[(t*3.1,v*.42) for t,v in args]
            g.poly(vertices,tone,normals[0],uv,normals if g.mid else None,tint)
            if g.mid:
                # Separate the lining from the sunlit outer cloth so the two
                # faces receive their own AO and there is no coincident seam.
                order=(0,3,2,1)
                inner=[mul(normals[k],-1) for k in order]
                inside=[add(vertices[k],mul(vec,.005)) for k,vec in zip(order,inner)]
                # Preserve the diagonal on each folded quad. Reversing all
                # four corners makes a lining cut across its own outer shell.
                g.poly(inside,tone.tint(.793),inner[0],[uv[k] for k in order],inner)
        if g.near and (j+1)%m==0:
            pts=[sock_point(t1,i*tau/n) for i in range(n+1)]
            g.cable(pts,.0075,SOCK_ROPE if j%2==0 else IVORY,4)
    if g.near:
        for i in range(2):
            a=tau*(2+13*i)/n
            pts=[add(sock_point(j/(m*5),a),mul(normal(j/(m*5),a),.004)) for j in range(5*m+1)]
            g.cable(pts,.009,SOCK_ROPE,4)


def lights(g):
    """A low splayed guide light, visible from both ends of a landing approach."""
    g.part()
    g.box((0,0,.039),(1.128,1.719,.357),FLINT,.061,solid=True)
    g.box((0,0,.284),(.969,1.578,.169),BEAK,.022)
    volume(g,-.361,.361,-.7,.7,.247,.819)
    if g.mid:
        g.chevrons(-.488,0,.281,1.498,.137,HULL,SAFETY,13,.689)
        g.chevrons(-.568,0,.114,1.022,.031,HULL,IVORY,8,-.52)
    for s in BOTH:
        y=s*.374
        cylinder(g,.003,y,.361,.576,.187,HULL,10 if g.near else 5)
        with g.frame((-.013,y,.692),pitch=-16):
            n=16 if g.near else 8 if g.mid else 6
            g.cyl((-.228,0,0),(.282,0,0),.279,TANGERINE,n,r2=.211)
            g.cyl((-.289,0,0),(-.216,0,0),.281,HULL,n)
            g.cyl((-.337,0,0),(-.281,0,0),.193 if g.near else .23,EDGE_BLUE,n,r2=.237)
            g.cyl((.282,0,0),(.31,0,0),.145,RUBY,n)
            if g.near:
                for i in range(3):
                    g.loop((-.342,0,0),X,.073+.048*i,.01,STRIP,14,4)
                for i in range(6):
                    a=i*tau/6
                    c,t=cos(a),sin(a)
                    g.cyl((-.291,.256*c,.256*t),(-.307,.256*c,.256*t),.013,STEEL,6)
                g.revolved((-.431,0,0),(-.265,0,0),[(0,.283),(.99,.287),(1,.271),(.001,.268)],
                           DARK,11,caps=False,start=-.412,end=pi+.412)
        if g.mid:
            yi=s*.745
            g.cable([(-.411,yi,.324),(-.099,yi,.942),(.06,yi,1.018),
                     (.202,yi,.937),(.41,yi,.338)],.036,NACRE,6 if g.near else 4)
            if g.near:
                g.bolts(-.569,.684*s,.086,.129,.111,.014)
                g.sag((.225,s*.312,.514),(.388,s*.082,.353),.018,TAR,.059,6,5)
    if g.near:
        g.scuff(-.49,0,.279,1.39,.133,HULL,759,21)
        plate(g,-.569,0,.062,'HL / 02',.314,.091)
