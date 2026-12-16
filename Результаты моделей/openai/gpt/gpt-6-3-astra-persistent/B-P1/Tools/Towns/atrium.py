"""Public spaces, brass chandelier, terrazzo and soft interior lighting."""
from furniture import *
from hotel import LEVELS,OCULUS
import numpy as np


def inlay(g):
    if not g.mid:
        return
    z=.179
    for s in BOTH:
        for x0,x1 in ((-10.456,-2.631),(2.631,9.816)):
            g.face(((x0+x1)*.5,s*1.847,z),(x1-x0,0,0),(0,.153,0),ROSE,Z)
            g.face(((x0+x1)*.5,s*2.013,z),(x1-x0,0,0),(0,.057,0),BRASS,Z)
    n=72 if g.near else 24
    defs=[(.03,.94,SOAPSTONE),(.945,1.049,BRASS),(1.05,2.411,BEIGE),
          (2.426,2.527,ROSE),(2.544,2.764,SOAPSTONE),(2.781,2.832,BRASS)]
    for lo,hi,m in defs:
        annulus(g,0,0,z,lo,hi,m,n)
    # A noon sun above a fan of inlaid coloured stone.
    for i in range(24):
        a,b=i*tau/24,(i+1)*tau/24
        r=2.381 if i%2 else 1.93
        p=(cos(a+.017)*1.084,sin(a+.017)*1.084,z+.004)
        q=(cos(b-.017)*1.084,sin(b-.017)*1.084,z+.004)
        tip=(cos(.5*(a+b))*r,sin(.5*(a+b))*r,z+.004)
        g.poly((p,q,tip),ROSE if i%2 else PATINA,Z)
        if g.near:
            c=(a+b)*.5
            v=(cos(c),sin(c),0)
            side=cross(Z,v)
            center=add(mul(v,2.657),mul(Z,z+.006))
            g.face(center,mul(add(v,side),.093),mul(sub(v,side),.093),GOLD,Z)
    if g.near:
        with g.frame((0,0,z+.009),pitch=-90):
            shell_mark(g,0,0,-.061,1.159,GOLD)
        for side in BOTH:
            for j in range(17):
                x=-9.62+j*1.091
                g.face((x,side*3.243,z),(.14,.14,0),(-.14,.14,0),ROSE,Z)


BEIGE=plaster('e0cba6')


def reception(g):
    """Key drawers and cast brass branding beside the original concierge desk."""
    with g.frame((0,4.267,FLOOR),yaw=90):
        profile=rounded(g,-.617,.491,-2.346,2.346,-.016,1.129,.371,MARQUETRY,7,True)
        rim=rounded(g,-.689,.555,-2.395,2.395,1.107,1.226,.409,MARBLE,6)
        g.box((1.638,0,1.597),(.211,5.291,3.176),DEEP_BLUE,.081,solid=True)
        if not g.mid:
            return
        rounded(g,-.683,.556,-2.381,2.381,.059,.191,.389,BRASS,6)
        ribbon(g,profile,.997,1.061,-.013,.064,BRASS)
        if g.near:
            for i in range(33):
                y=(i-16)*.116
                g.box((-.618,y,.591),(.057,.053,.797),SUNWOOD.vary(i,.117),skip=(X,Z,NZ))
            for s in BOTH:
                for k in range(6):
                    a=.17+k*.242
                    y=(1.975+.391*sin(a))*s
                    x=-.253-.384*cos(a)
                    with g.frame((x,y,.581),yaw=-s*math.degrees(a)):
                        g.box((0,0,0),(.049,.053,.791),SUNWOOD,skip=(X,Z,NZ))
        g.box((-.663,0,.626),(.058,.869,.679),BRASS,.036)
        g.sign(-.698,0,.634,.791,.611,DEEP_BLUE)
        shell_mark(g,-.703,0,.641,.561,GOLD)
        for s in BOTH:
            g.box((1.484,s*2.083,1.583),(.154,.909,2.787),SUNWOOD,.019)
            g.sign(1.401,s*2.083,1.639,.814,2.316,WALNUT)
            if g.near:
                for j in range(10):
                    v=.58+.229*j
                    g.box((1.346,s*2.081,v),(.175,.838,.023),JASMINE)
                    for i in range(3):
                        y=s*2.081+.261*(i-1)
                        if noise(j,i,s)>.526:
                            g.box((1.347,y,v+.109),(.102,.183,.193),BEACH,.011)
                            g.sign(1.294,y,v+.104,.112,.041,GOLD)
                for k in (-1,1):
                    g.box((1.353,s*2.081+.131*k,1.677),(.169,.019,2.174),JASMINE)
        shell_mark(g,1.518,0,2.438,.721,GOLD_GLOW)
        text(g,1.517,0,1.851,'RECEPTION',.236,GOLD_GLOW,1.339,4.724,1.178)
        for s in BOTH:
            g.sign(1.518,s*.719,1.593,1.168,.021,GOLD)
            g.sign(1.518,s*.746,1.514,.897,.016,BRASS)
        if g.near:
            # Brochures, old service bell, desk lamps and a guest-book.
            for s in BOTH:
                x,y=-.057,1.821*s
                cylinder(g,x,y,1.223,1.259,.118,BRASS,9)
                cylinder(g,x,y,1.241,1.594,.019,GOLD,8)
                g.cyl((x,y,1.552),(x,y,1.803),.179,PALE_GLOW,13,.131)
                cylinder(g,x,y,1.799,1.823,.14,BRASS,13)
            for i in range(4):
                with g.frame((-.163,1.107,1.242+i*.034),yaw=4*i-10):
                    g.box((0,0,.014),(.357,.254,.026),BEACH,.004)
                    g.face((0,0,.029),(.358,0,0),(0,.254,0),[PATINA,COTTA,SOAPSTONE,ROSE][i],Z)
            g.revolved((-.383,.012,1.221),(-.383,.012,1.393),
                       [(0,.106),(.217,.109),(.317,.093),(.492,.089),(.744,.061),(.82,.024),(1,.027)],
                       [WALNUT,BRASS,GOLD,GOLD,GOLD,BRASS],14)
            with g.frame((-.124,-.916,1.237),yaw=-21):
                g.box((0,0,0),(.328,.476,.037),LEATHER,.006)
                for s in BOTH:
                    g.box((0,.109*s,.034),(.296,.201,.026),TOWEL,.006)
                    for i in range(7):
                        g.face((.11-i*.032,.11*s,.049),(.004,0,0),(0,.142,0),MARQUETRY,Z)
                g.cyl((-.093,.134,.061),(.119,.188,.064),.011,BRASS,6)


def atrium_lounge(g):
    with g.frame((0,-4.669,FLOOR),yaw=-90):
        g.box((1.287,0,1.506),(.173,5.31,2.971),LOTUS,.066,solid=True)
        banquette(g,(.573,0,0),0,4.45,COBALT)
        if not g.mid:
            return
        wall_picture(g,1.159,0,1.972,2.77,1.557)
        for s in BOTH:
            fluted(g,(1.169,s*1.976,1.677),.841,2.299,.071,IPE,.093)
            sconce(g,(1.097,s*1.983,1.989))
            pedestal(g,(-.669,s*1.131,0),.407,.537)
            if g.near:
                with g.frame((-.717,s*1.087,.561),yaw=57*s):
                    g.box((0,0,0),(.26,.336,.043),BEACH,.008)
                    g.face((0,0,.023),(.261,0,0),(0,.336,0),ROSE,Z)
                    g.face((0,.063,.029),(.163,0,0),(0,.029,0),GOLD,Z)


def chandelier(g):
    """Three tiers of ribbed amber glass, shaped around an open central drum."""
    x,y=1.309,0
    z=LEVELS[2]-.449
    with g.frame((x,y,z)):
        n=36 if g.near else 18 if g.mid else 9
        r=1.483
        g.cyl((0,0,-.149),(0,0,.019),r,MARQUETRY,n)
        g.cyl((0,0,-.192),(0,0,-.134),1.109,GOLD,n)
        if g.mid:
            g.loop((0,0,-.201),Z,.813,.031,PALE_GLOW,n,5)
            for j in range(6):
                a=tau*j/6
                high=(.911*cos(a),.911*sin(a),-.183)
                low=(1.667*cos(a),1.667*sin(a),-2.658)
                g.cyl(high,low,.021,BRASS,6)
        g.cyl((0,0,-.132),(0,0,-3.734),.079,GOLD,n//2)
        for i,(r,h,m) in enumerate(((1.691,2.617,36),(1.218,3.109,27),(.743,3.593,18))):
            rim=circular(0,0,r,0,tau,n)
            ribbon(g,rim,-h-.079,-h+.066,-.074,.074,BRASS)
            edge(g,rim,-h-.298,-h-.076,.0,PALE_GLOW)
            edge(g,rim,-h-.298,-h-.076,-.023,PALE_GLOW,True)
            if g.near:
                for k in range(m):
                    a=tau*k/m
                    radius=r+.074
                    x,y=radius*cos(a),radius*sin(a)
                    depth=.481+.241*noise(i,k,3)
                    g.revolved((x,y,-h-depth),(x,y,-h-.049),
                               [(0,.026),(.138,.053),(.871,.061),(1,.052)],
                               [GOLD,GOLD_GLOW,BRASS],6)
            if g.mid:
                for k in range(3):
                    a=tau*k/3+i
                    p=(cos(a)*r,sin(a)*r,-h)
                    g.cyl((0,0,-h),p,.026,BRASS,5)
    # Cove lighting under the three exposed edges of the gallery soffit.
    if g.mid:
        for s in BOTH:
            g.box((0,4.227*s,4.056),(10.822,.151,.138),MARQUETRY,.019)
            g.face((0,4.227*s,3.984),(10.647,0,0),(0,.082,0),PALE_GLOW,NZ)
            g.box((5.665*s,0,4.069),(.186,8.447,.122),MARQUETRY,.022)
            g.face((5.665*s,0,4.003),(.086,0,0),(0,8.271,0),PALE_GLOW,NZ)
            for k in range(4):
                y=s*(.863+1.339*k)
                hanging_lamp(g,(7.476,y,4.138),.476,.863)


def lobby(g):
    inlay(g)
    reception(g)
    atrium_lounge(g)
    if g.mid:
        luggage(g,(-8.953,-4.335,FLOOR),23)
        luggage(g,(8.646,3.911,FLOOR),-19)
    if g.near:
        with g.frame((-9.403,0,.186)):
            g.box((0,0,0),(1.496,3.418,.032),COBALT,.009)
            for s in BOTH:
                g.face((0,s*1.591,.019),(1.415,0,0),(0,.073,0),GOLD,Z)
            with g.frame((0,0,.024),pitch=-90):
                text(g,0,0,0,'MIRALUZ',.321,GOLD,1.218,4.61,.981)


def interior_response(g):
    """Coarse indirect warmth from the pendants and the sunlit central atrium.

    Opaque glazing and thin awnings need enough fill to preserve shape even on
    machines where the runtime uses a single directional light and skylight.
    """
    sources=[(1.309,0,4.997,6.69),(-1.672,4.215,1.824,3.81),
             (1.681,4.216,1.817,3.874),(-2.271,-5.741,2.146,3.826),
             (2.241,-5.71,2.083,3.83)]
    for piece in g.pieces:
        rows=np.asarray(piece.vertex)
        x,y,z=rows[:,:3].T
        valid=(abs(x)<10.277)&(abs(y)<19.683)&(z>.079)&(z<13.11)&(rows[:,10]<.021)
        ids=np.flatnonzero(valid)
        pos=rows[valid,:3]
        normal=rows[valid,3:6]
        lights=np.zeros(len(ids))
        for u,v,w,r in sources:
            diff=np.asarray((u,v,w))-pos
            dist=np.linalg.norm(diff,axis=1)
            dotval=np.sum(diff*normal,axis=1)/np.maximum(.05,dist)
            lights+=np.clip(1.-dist/r,0.,1.)**2*(.227+np.maximum(0,dotval))
        x,y,z=pos.T
        mask=np.clip((9.419-abs(x))*.859,0,1)*np.clip((18.831-abs(y))*.849,0,1)
        mask*=np.clip((13.298-z)*.781,0,1)
        sky=np.exp(-.154*((x-OCULUS[0])**2+y**2))
        # Brass tread lights and the bedside lamps cast a softer pool on the
        # adjacent stone. Keep recessed stair flights legible from both ends.
        steps=np.clip((7.063-abs(x))*.871,0.,1.)*np.clip((4.062-abs(abs(y)-9.533)),0.,1.)
        rooms=np.exp(-.105*((abs(x)-3.619)**2+(abs(y)-14.241)**2))
        value=mask*(.079+.138*sky+.427*lights+.139*steps+.127*rooms)
        for i,t,a in zip(ids,value,lights*mask):
            if t<.009:
                continue
            p=piece.vertex[i]
            c=(byte(p[12]*(1.+.118*a)),p[13],byte(p[14]*(1.-.113*a)))
            piece.vertex[i]=(*p[:10],min(.536,t),p[11],*c,255)
