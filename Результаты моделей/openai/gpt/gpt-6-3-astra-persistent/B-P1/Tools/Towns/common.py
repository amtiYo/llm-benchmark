"""Architectural assemblies shared by the hamlets, harbour and summit buildings."""
from math import degrees, atan2, hypot
from forge import *
from stencil import text, plate, arrow
from props import life_ring
from greenery import blade

FLOOR=.17
LOCAL_LIGHT=lamp('ffdf9a',2.45)
PANES=Mat('355561',.17,.54,tex=5)
SAGE=timber('528376')
MARINE=timber('216068')
LINEN=timber('dfdaad')
TERRACOTTA=plaster('af5539')
SEAGRASS=timber('65885d')

def foundation(g,d,w,center=(0,0),wall=CONCRETE,floor=CEMENT,kind='slab',bottom=-1.24):
    g.part('base','base')
    cx,cy=center
    h=FLOOR-bottom
    g.solid((cx,cy,bottom+h*.5),(d,w,h))
    with g.frame((cx,cy,0)):
        g.box((0,0,bottom+h*.5-.006),(d,w,h-.012),wall,.023,grid=2.74,skip=[NZ])
        if kind=='plank' and g.mid:
            n=round(d/.216) if g.near else round(d/.78)
            span=d/n
            for i in range(n):
                x=-d*.5+(i+.5)*span
                offset=.12*(noise(i,8)-.5)
                for k,s in enumerate(BOTH):
                    width=w*.5-s*offset*w
                    y=(w-width)*s*.5
                    mat=floor.vary(i*2+k,.144 if g.near else .084)
                    g.face((x,y,FLOOR),(span-.006,0,0),(0,width-.006,0),mat,Z,grid=1.066)
            g.box((0,0,.09),(d+.031,w+.031,.126),floor.tint(.75),.017,skip=[Z,NZ])
        elif kind=='tile' and g.near:
            nx=round(d/.795)
            ny=round(w/.795)
            for i in range(nx):
                for j in range(ny):
                    x=-d*.5+(i+.5)*(d/nx)
                    y=-w*.5+(j+.5)*(w/ny)
                    m=floor.vary(i*ny+j,.068)
                    g.face((x,y,FLOOR),(d/nx-.007,0,0),(0,w/ny-.007,0),m,Z)
        else:
            g.face((0,0,FLOOR),(d,0,0),(0,w,0),floor,Z,grid=.91)
            if g.near:
                for extent,axis,along in ((d,X,mul(Y,w)),(w,Y,mul(X,d))):
                    count=max(1,round(extent/3.5))
                    for i in range(1,count):
                        p=add((0,0,FLOOR+.002),mul(axis,(i/count-.5)*extent))
                        g.face(p,mul(axis,.012),along,floor.tint(.66),Z)
        if g.mid:
            # Compression joints and the drip edge of the projecting sill.
            for xsign in BOTH:
                g.box((xsign*d*.5,0,.086),(.044,w,.084),wall.tint(.79),.009)
                g.box((0,xsign*w*.5,.086),(d,.044,.084),wall.tint(.79),.009)

def elevations(d,w,t=.242,cx=0,cy=0):
    return [('front',(cx-d*.5,cy,0),0,w),
            ('back',(cx+d*.5,cy,0),180,w),
            ('west',(cx,cy-w*.5,0),90,d-2*t),
            ('east',(cx,cy+w*.5,0),270,d-2*t)]

def wall_sections(width,high,holes,low=FLOOR):
    # Break a facade into rectangular solids around collision-accurate openings.
    start=-width*.5
    for yc,w,z0,z1 in sorted(holes):
        a,b=yc-w*.5,yc+w*.5
        if a<start-.0001 or b>width*.5+.0001 or z1>high+.0001 or z0<low-.0001 or z1<z0:
            raise ValueError(f'Bad openings {holes} in {width:.3f}m facade')
        if a-start > .001:
            yield start,a,low,high
        if z0-low > .001:
            yield a,b,low,z0
        if high-z1 > .001:
            yield a,b,z1,high
        start=b
    if width*.5-start > .001:
        yield start,width*.5,low,high

def wall(g,width,high,holes,m=PLASTER,t=.242,interior=None,base=None,
         stripe=None,siding=None,low=FLOOR,grid=.846):
    if interior is None:
        interior=m
    for j,(a,b,z0,z1) in enumerate(wall_sections(width,high,holes,low)):
        w,h=b-a,z1-z0
        y,z=(a+b)*.5,(z0+z1)*.5
        g.box((t*.5,y,z),(t,w,h),m.tint(.742) if siding and g.mid else m,grid=grid,
              solid=True,skip=[X])
        g.face((t,y,z),(0,w,0),(0,0,h),interior,X,grid=grid)
        if base:
            h0,outer=base
            if z0<h0:
                cut=min(z1,h0)
                g.face((-.024,y,(z0+cut)/2),(0,w,0),(0,0,cut-z0),outer,NX,grid=grid)
                if g.near and h0<z1:
                    g.box((-.018,y,h0),(.066,w,.061),outer.tint(.88),.005)
        if stripe:
            center,ht,col=stripe
            iz0=max(center-ht/2,z0)
            iz1=min(center+ht/2,z1)
            if iz1>iz0:
                g.sign(-.04,y,(iz0+iz1)/2,w,iz1-iz0,col)
        if g.near:
            if siding=='shiplap':
                count=round(h/.206)
                for i in range(max(1,count)):
                    dz=h/max(1,count)
                    p0=z0+i*dz
                    col=m.vary(i+j*.451,.104)
                    g.face((-.014,y,p0+dz*.5),(0,w,0),(.017,0,dz-.008),col,NX,grid=1.48)
                    g.sign(-.022,y,p0+.004,w,.009,col.tint(.62))
            elif siding=='standing':
                count=max(1,round(w/.254))
                for i in range(count):
                    dy=w/count
                    u=a+(i+.5)*dy
                    mat=m.vary(i+j*.451,.105)
                    g.face((-.01,u,z),(0,dy-.007,0),(0,0,h),mat,NX,grid=1.35)
                    g.face((-.022,u-dy*.42,z),(0,.037,0),(0,0,h),mat.tint(1.09),NX)
                    g.face((-.016,u-dy*.42+.017,z),(.012,.008,0),(0,0,h),mat.tint(.82),NX)
            elif z0==low and w>.5:
                # Fine stains at the splash zone, concentrated at the corners.
                height=min(.42,h*.36)
                g.scuff(-.003,y,z0+.52*height,w*.925,height,m.tint(.736),j+high,7)
            if abs(z0-low)<.01:
                g.box((t+.019,y,z0+.064),(.041,w,.13),interior.tint(.709),.005,
                      skip=[NX,NZ,NY,Y])
            if abs(z1-high)<.01:
                g.box((t+.013,y,z1-.081),(.037,w,.156),interior.tint(.824),.004,
                      skip=[NX,Z,NY,Y])
        elif siding and g.mid:
            g.sign(-.014,y,z,w,h,m)

def trim(g,hole,t=.242,m=MARINE,sill=LINEN,lintel=True,force=False,sill_depth=.517):
    """Framing stays outside the aperture for clean capsule movement."""
    y,w,z0,z1=hole
    door=z0<=FLOOR+.01
    if not g.mid and not force:
        g.sign(-.055,y,z1+.088,w+.342,.168,m)
        if not door:
            g.sign(-.069,y,z0-.081,w+.25,.153,sill)
    if g.mid or force:
        for s in BOTH:
            v=y+s*(w/2+.061)
            g.box((-.033,v,(z0+z1)*.5),(.13,.124,z1-z0+.012),m,.011)
            if g.near:
                g.box((t+.03,v,(z0+z1)*.5),(.073,.126,z1-z0+.022),m.tint(.89),.007)
                g.box((t*.5,v-s*.046,(z0+z1)*.5),(t+.075,.036,z1-z0),m.tint(.83))
        g.box((-.045,y,z1+.065),(.151,w+.279,.146),m,.011)
        if g.near:
            g.box((t+.026,y,z1+.064),(.074,w+.263,.132),m.tint(.96),.009)
        if lintel:
            g.box((-.081,y,z1+.167),(.264,w+.415,.064),sill,.009)
        if not door:
            g.box((.055,y,z0-.057),(sill_depth,w+.31,.119),sill,.017)
            if g.near:
                g.box((-.033,y,z0-.142),(.119,w+.195,.07),m,.005)
        elif g.near:
            g.box((.074,y,FLOOR+.011),(.461,w+.062,.024),sill,.006)

def shutters(g,hole,palette=(MARINE,SAGE),span=.477):
    y,w,z0,z1=hole
    h=z1-z0
    m,slats=palette
    for sign in BOTH:
        pivot=y+sign*(w*.5+.151)
        if not g.mid:
            g.sign(-.074,pivot+sign*(span*.5-.071),z0+h*.5,span+.142,h,m)
            continue
        with g.frame((-.074,pivot,z0),yaw=sign*(6+9*noise(y,w,sign))):
            off=sign*span*.5
            g.box((0,off,h*.5),(.051,span,h),m.tint(.685),.007)
            if g.near:
                for u in (-.5,.5):
                    g.box((-.034,off+u*(span-.065),h*.5),(.071,.064,h+.018),m,.006)
                for z in (.053,h*.5,h-.053):
                    g.box((-.044,off,z),(.061,span-.074,.079),m,.007)
                n=max(1,round((h-.18)/.127))
                for i in range(n):
                    z=.094+(i+.5)*(h-.188)/n
                    g.face((-.045,off,z),(0,span-.091,0),(.061,0,(h-.197)/n-.017),
                           slats.vary(i+sign*.025,.084),NX)
                for z in (.185,h-.185):
                    g.box((-.082,off-sign*(span*.5-.073),z),(.015,.142,.046),DARK,.004)
            else:
                g.sign(-.034,off,h/2,span-.098,h-.161,slats)

def mullions(g,hole,t=.242,cols=3,rows=2,frame=INK,glass=PANES):
    y,w,z0,z1=hole
    h=z1-z0
    g.solid((t*.5,y,z0+h*.5),(.051,w,h))
    g.box((t*.5,y,z0+h*.5),(.051,w+.015,h+.019),glass)
    if g.mid:
        for col in range(1,cols):
            g.box((t*.5,y+w*(col/cols-.5),z0+h*.5),(.105,.066,h+.028),frame,.004)
        for row in range(1,rows):
            g.box((t*.5,y,z0+h*row/rows),(.101,w+.027,.065),frame,.004)
        if g.near:
            for i in range(cols):
                col=y+w*(i/cols-.5)
                glass_col=glass.tint(.825+.185*noise(i,z1))
                g.sign(t*.5-.029,col+.5*w/cols,z0+h*.665,w/cols-.061,.58*h,glass_col)

def downpipe(g,y,height,m=IVORY):
    if not g.mid:
        return
    x=-.144
    g.cyl((x,y,.26),(x,y,height-.142),.057,m,8 if g.near else 5)
    g.cyl((x,y,.296),(x-.197,y,.077),.057,m,8 if g.near else 5)
    g.cyl((x,y,height-.152),(x-.156,y,height+.034),.057,m,8 if g.near else 5)
    if g.near:
        for z in (.437,height*.5,height-.387):
            g.cyl((x,y,z-.038),(x,y,z+.038),.068,DARK,8)
            g.box((-.061,y,z),(.145,.094,.069),IRON,.004)

def wall_lamp(g,y,z,col=LOCAL_LIGHT):
    if g.mid:
        g.box((-.094,y,z),(.181,.235,.371),DARK,.021)
        g.box((-.186,y,z),(.114,.185,.271),col,.021)
        if g.near:
            for s in BOTH:
                g.box((-.191,y,z+s*.157),(.213,.246,.059),INK,.009)
                g.cyl((-.25,y+s*.067,z-.147),(-.25,y+s*.067,z+.147),.009,IRON,5)

def meter(g,y,z):
    if not g.near:
        return
    g.box((-.121,y,z),(.226,.524,.759),IVORY,.018)
    g.box((-.242,y,z),(.036,.493,.703),IRON,.009)
    g.sign(-.263,y,z+.094,.353,.176,INK)
    g.sign(-.265,y-.023,z+.094,.216,.054,AQUA.glow(.855))
    for k in range(4):
        g.sign(-.264,y,z-.164-k*.041,.303,.019,DARK)
    for k in BOTH:
        g.cyl((-.072,y+k*.127,z-.361),(-.072,y+k*.127,.067),.034,DARK,7)
    plate(g,-.264,y,z+.263,'RT-3',.306,.107)

def slatted_vent(g,y,z,w,h,m=IRON,back=INK):
    if not g.mid:
        return
    g.box((-.06,y,z),(.123,w,h),back,.017)
    if g.near:
        n=max(3,round(h/.09))
        for i in range(n):
            g.face((-.147,y,z+h*((i+.5)/n-.5)),(0,w-.068,0),(.041,0,h/n*.714),m,NX)
        for s in BOTH:
            g.box((-.124,y+s*(w*.5-.015),z),(.088,.064,h+.049),m,.006)
            g.box((-.124,y,z+s*(h*.5-.013)),(.085,w+.057,.062),m,.006)

def fanbox(g,p,m=IVORY,scale=1.):
    """Heat exchanger on a cantilever bracket."""
    if not g.mid:
        return
    with g.frame(p):
        s=scale
        g.box((-.245*s,0,0),(.444*s,1.121*s,.734*s),m,.029*s)
        g.box((-.473*s,-.123*s,0),(.031*s,.74*s,.671*s),DARK,.008*s)
        if g.near:
            y=-.123*s
            g.cyl((-.484*s,y,0),(-.504*s,y,0),.299*s,ONYX,19)
            for i in range(6):
                with g.frame((-.506*s,y,0),roll=i*60):
                    g.ink(0,[(-.037*s,.027*s),(.035*s,.039*s),(.118*s,.186*s),(.066*s,.264*s),(-.079*s,.252*s)],IRON)
            g.cyl((-.501*s,y,0),(-.526*s,y,0),.072*s,STEEL,9)
            for i in range(3):
                g.loop((-.527*s,y,0),X,(.113+i*.086)*s,.007*s,ZINC,16,4)
            for i in range(9):
                g.sign(-.47*s,.39*s,(-.23+.055*i)*s,.193*s,.025*s,INK)
            for i in BOTH:
                g.box((-.244*s,i*.409*s,-.41*s),(.487*s,.069*s,.085*s),IRON,.005*s)
                g.beam((-.054*s,i*.409*s,-.631*s),(-.391*s,i*.409*s,-.442*s),.052*s,.067*s,IRON)
            g.brand(-.472*s,.399*s,.266*s,.101*s,RED)

def rail(g,p,length,height=.92,m=TEAK,fill=LINEN,collision=True,industrial=False):
    """A railing along local Y, e.g. the edge of a balcony."""
    with g.frame(p):
        if collision:
            g.solid((0,0,height*.5),(.112,length,height))
        if not g.mid:
            g.box((0,0,height-.051),(.117,length,.105),m)
            return
        steps=max(1,round(length/(1.79 if industrial else 1.36)))
        for i in range(steps+1):
            y=(i/steps-.5)*length
            width=.063 if industrial else .106
            g.box((0,y,height*.5),(width,width,height),m,.007 if not industrial else 0)
            if g.near and not industrial:
                g.box((0,y,height+.019),(.146,.146,.069),m.tint(1.076),.009)
        g.box((0,0,height-.031),(.079 if industrial else .14,length,.079),m,.009)
        g.box((0,0,height*(.495 if industrial else .194)),(.057,length,.066),fill)
        if g.near and not industrial:
            for i in range(steps):
                for j in range(1,7):
                    y=((i+j/7)/steps-.5)*length
                    g.box((0,y,height*.564),(.051,.055,height*.74),fill)
        if g.near and industrial:
            g.box((0,0,.076),(.033,length,.102),m)

def ceiling_strip(g,p,w=1.856):
    if g.mid:
        g.box(p,(.244,w,.083),IRON,.011)
        for s in BOTH:
            g.box(add(p,(s*.05,0,-.065)),(.073,w-.161,.052),GLOW.glow(2.2),.009)

def ceiling_fan(g,p):
    if not g.near:
        return
    with g.frame(p):
        g.cyl((0,0,-.246),(0,0,.014),.031,INK,7)
        g.cyl((0,0,-.311),(0,0,-.196),.147,DARK,13,.113)
        g.cyl((0,0,-.354),(0,0,-.31),.103,LOCAL_LIGHT,13,.127)
        for a in range(5):
            with g.frame((0,0,-.257),yaw=72*a+17,roll=9):
                g.box((.491,0,0),(.748,.166,.027),TEAK,.007)
                g.box((.172,0,0),(.153,.092,.032),ZINC,.004)

def pendant(g,p,length=.59,m=INK):
    if g.mid:
        base=add(p,(0,0,-length))
        g.cyl(p,base,.012,INK,5)
        g.cyl(base,add(base,(0,0,-.129)),.061,m,11,.223)
        g.cyl(add(base,(0,0,-.128)),add(base,(0,0,-.169)),.184,LOCAL_LIGHT,11,.12)

def planter(g,p,width=1.72,pot=TERRACOTTA,seed=5):
    """Planter with folded canna leaves and flowering spikes."""
    if not g.mid:
        return
    with g.frame(p):
        g.box((0,0,.146),(.401,width,.276),pot,.019)
        g.box((0,0,.28),(.44,width+.044,.063),pot.tint(1.076),.014)
        g.face((0,0,.316),(.352,0,0),(0,width-.091,0),ASH,Z)
        n=max(2,round(width/.338)) if g.near else 3
        for bush in range(n):
            y=width*((bush+.5)/n-.5)
            x=.134*(noise(seed,bush,3)-.5)
            root=(x,y,.302)
            for i in range(5 if g.near else 3):
                t=2.3999*i+noise(seed,bush)*tau
                length=.295+.279*noise(i,bush,seed,42)
                width_=.052+.046*noise(seed,i)
                col=Mat(('466438','648c43','375f42','75944b','698638')[(i+2*bush)%5],
                        .577,.013,tex=2,scale=.793)
                blade(g,root,t,length,length*.718,width_,col,5 if g.near else 2,.529+.435*noise(seed,bush,i))
            if g.near and bush%2==0:
                bud=add(root,(.017,.006,.267+.193*noise(seed,bush)))
                g.cyl(root,bud,.009,paint('689039'),5)
                for i in range(3):
                    blade(g,bud,2.4*i+seed,.14-.032*i,.053+.031*i,.038,(YELLOW,RED,ORANGE)[i],2,.913)

def counter(g,center,w=2.288,d=.684,h=.972,m=MARINE,top=CEMENT):
    """Closed built-in storage backed by a wall. Local -X is the user-facing side."""
    x,y,z=center
    g.solid((x,y,z+h*.5),(d,w,h))
    if not g.mid:
        return
    with g.frame(center):
        g.box((0,0,h*.5),(d-.042,w-.061,h-.085),m.tint(.694),.013)
        g.box((0,0,h-.038),(d,w,.076),top,.017)
        if g.near:
            count=max(1,round(w/.62))
            for i in range(count):
                v=(i+.5)*w/count-w*.5
                dx=-d*.5+.016
                g.box((dx,v,h*.356),(.041,w/count-.023,h*.53),m.vary(i,.063),.008)
                g.box((dx,v,h*.763),(.041,w/count-.023,h*.23),m,.006)
                g.box((dx-.03,v,h*.773),(.039,.185,.027),STEEL,.007)
            g.box((0,0,.067),(d-.07,w-.086,.12),DARK,.009)

def mat(g,center,size,m=BLUE):
    if not g.near:
        return
    x,y,z=center
    a,b=size
    g.box((x,y,z+.013),(a,b,.024),m,.006)
    for s in BOTH:
        g.face((x+s*(a*.5-.103),y,z+.027),(.021,0,0),(0,b-.083,0),WHITE,Z)
        g.face((x,y+s*(b*.5-.085),z+.027),(a-.166,0,0),(0,.022,0),WHITE,Z)

def wall_art(g,y,z,w=1.42,h=.96,wood=ASH,style="sunset"):
    """A sunset print above the sideboard."""
    if not g.near:
        return
    g.box((-.036,y,z),(.071,w,h),wood,.015)
    g.sign(-.075,y,z,w-.071,h-.071,WHITE)
    if style=='regatta':
        g.sign(-.078,y,z,w-.159,h-.158,paint('769995'))
        g.sign(-.081,y,z-.191*h,w-.159,.273*h,BLUE)
        def shape(coords,col):
            g.ink(-.087,[(y+a*(w-.161),z+b*(h-.158)) for a,b in coords],col)
        shape([(-.326,-.122),(.287,-.122),(.177,-.259),(-.231,-.259)],INK)
        shape([(-.103,.426),(-.103,-.081),(-.283,-.081)],WHITE)
        shape([(-.072,.372),(.221,-.08),(-.072,-.08)],ORANGE)
        for i in range(5):
            g.sign(-.091,y+(-.244+.121*i)*w,z-(.294+.024*(i%2))*h,.089*w,.009*h,WHITE)
        return
    if style=='botanical':
        g.sign(-.078,y,z,w-.159,h-.158,plaster('dda565'))
        g.cyl((-.08,y+.134*w,z+.193*h),(-.083,y+.134*w,z+.193*h),.122*min(w,h),plaster('eee2c9'),17)
        with g.frame((-.086,y,z),roll=-19):
            g.sign(0,0,.002,.023*w,.723*h,paint('225756'))
            for i in range(5):
                mid=(-.312+.118*i)*h
                for s in BOTH:
                    angle=i*.055
                    reach=s*w*(.129+.118*sin(.52+i*.839))
                    g.ink(-.003,[(0,mid),(reach*.663,mid+h*.044),(reach,mid+h*.151),
                                 (.479*reach,mid+h*.123),(.008*s,mid+h*.084)],
                          paint('225756').tint(1.+.118*((i+s)%3)))
        return
    g.sign(-.078,y,z,w-.159,h-.158,TIDE)
    g.cyl((-.081,y+.112*w,z+.078*h),(-.085,y+.112*w,z+.078*h),.24*h,YELLOW,17)
    for i in range(3):
        base=z+(.02-i*.125)*h
        for j in range(4):
            center=y+(j-1.5)*(w-.158)/4
            span=(w-.158)/8
            col=(MARINE,BLUE,INK)[i]
            g.ink(-.087-i*.002,[(center-span,base),(center+span,base),(center+span*.269,base+h*(.07+.193*noise(i,j)))],col)
        g.sign(-.087-i*.002,y,base-.057*h,w-.161,.121*h,(MARINE,BLUE,INK)[i])


def wall_clock(g,y,z,r=.275):
    if not g.near:
        return
    with g.frame((0,y,z)):
        g.cyl((0,0,0),(-.084,0,0),r,ASH,21)
        g.cyl((-.082,0,0),(-.092,0,0),r*.883,IVORY,21)
        for i in range(12):
            with g.frame(roll=i*30):
                g.sign(-.094,0,.723*r,.034*r,(.189 if i%3==0 else .094)*r,INK)
        for angle,span in ((57,.442),(-84,.737)):
            with g.frame(roll=angle):
                g.sign(-.097,0,.5*span*r,.048*r,span*r,INK)
        g.cyl((-.096,0,0),(-.106,0,0),r*.089,ORANGE,8)
