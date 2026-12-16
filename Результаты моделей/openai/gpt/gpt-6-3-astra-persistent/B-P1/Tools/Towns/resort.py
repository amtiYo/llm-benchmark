"""Miraluz beach court. The shallow ornamental basin and the garden pavilions
are freestanding buildings so either can survive the collapse of the hotel.
"""
from gardens import *

COURT=(6.92,11.936,2.411)
BASIN=(3.841,8.528,1.963)
LIMESTONE=Mat('e5d7b8',.523,.023,tex=1,scale=.787)
TURQUOISE=Mat('319493',.276,.161,tex=5)
BLUE_TILE=Mat('27616a',.244,.253,tex=5)
CERAMIC=Mat('d6d8b8',.281,.109,tex=5)
PLUNGE=Mat('248995',.139,.374,.043,5,1.041)
SETT=plaster('9b8d72')
CANVAS=fabric('d56447')


def extent(x,y,r,t):
    """Width of a horizontal slice through the rounded court."""
    h=max(.0,abs(t)-y+r)
    return x-r+sqrt(max(0.,r*r-h*h))


def terrace(g,x,y,r,z=FLOOR,pitch=.72,m=LIMESTONE):
    outline=rounded(g,-x,x,-y,y,-1.47,z,r,m,9,True)
    edge(g,outline,-.46,z-.028,.012,COTTA)
    if g.mid:
        ribbon(g,outline,z-.161,z-.042,-.043,.051,SHELL)
        edge(g,outline,z-.112,z-.077,.055,BRASS)
        ribbon(g,outline,z-.031,z+.007,-.262,-.201,ROSE)
        if g.near:
            ribbon(g,outline,z-.023,z+.008,-.199,-.142,SOAPSTONE)
            for dx,dy,right in ((x,y,True),(y,x,False)):
                n=round(2*dy/pitch)
                for j in range(1,n):
                    u=dy*(2*j/n-1.)
                    if abs(u)>dy-.11:
                        continue
                    v=extent(dx,dy,r,u)-.096
                    if right:
                        g.face((0,u,z+.003),(2*v,0,0),(0,.008,0),SETT,Z)
                    else:
                        g.face((u,0,z+.004),(.008,0,0),(0,2*v,0),SETT,Z)
    return outline


def reflection(g):
    """Baked water surface over a faded tile sunburst.

    Vertex normals are the analytic derivatives of four short travelling
    wave trains. They carry the directional glint as the view changes. Colour
    variations below that reflection suggest light focused on the mosaic.
    """
    xh,yh,r=BASIN
    nx,ny=(56,124) if g.near else (26,54) if g.mid else (8,16)
    last=[]
    for j in range(ny+1):
        y=(yh+.037)*(2*j/ny-1.)
        w=extent(xh,yh,r,y)+(.144 if abs(y)>yh-r else .052)
        row=[]
        for i in range(nx+1):
            x=w*(2*i/nx-1.)
            a=7.94*x+1.89*y+.811*sin(2.932*y)
            b=3.882*x-6.731*y+1.54*sin(1.379*x)
            c=10.381*y+4.338*x+.477*sin(4.127*y-.396*x)
            d=4.811*x+3.983*y
            z=.215+.0068*sin(a)+.0049*sin(b)+.0063*sin(c)+.0047*sin(d)
            t=.477*cos(4.127*y-.396*x)
            u=(.0068*cos(a)*7.94+.0049*cos(b)*(3.882+2.12366*cos(1.379*x))
               +.0063*cos(c)*(4.338-.396*t)+.0047*cos(d)*4.811)
            v=(.0068*cos(a)*(1.89+2.377852*cos(2.932*y))-.0049*cos(b)*6.731
               +.0063*cos(c)*(10.381+4.127*t)+.0047*cos(d)*3.983)
            n=unit((-u,-v,1.))
            depth=min(w-abs(x),yh-abs(y))
            shallow=math.exp(-max(.0,depth)*1.937)
            # Crossed caustics lightly distort the tiled emblem.
            twist=.576*sin(c)+.759*sin(d)
            caustic=(1.-abs(cos(3.41*x+.81*y+twist)))**3
            caustic+=(1.-abs(sin(3.97*y-1.773*x+.783*sin(a))))**3
            radius=math.hypot(x+.037*twist,y+.058*sin(b))
            phi=math.atan2(y,x)+.018*twist
            ring=max(0.,1.-abs(radius-2.471)*6.9)
            fan=abs(cos(8*phi))**4*max(0.,1.-abs(radius-1.438)*1.148)
            sun=max(.0,min(1.,(.792-radius)*8.71))
            motif=ring+fan+sun if g.mid else .0
            shade=.849+.074*sin(1.776*x+.847*y)+.089*sin(.793*y)
            shine=shallow*23.+caustic*29.
            color=tuple(byte(n) for n in (33*shade+129*motif+shine,
                                          152*shade+66*motif+shine,
                                          171*shade+39*motif+shine*.864))
            row.append(g.current.point((x,y,z),n,(x,y),PLUNGE.other(color)))
            if i and j:
                g.current.tri.extend(((last[i-1],last[i],row[i]),(last[i-1],row[i],row[i-1])))
        last=row


def tile_ring(g,profile,z,d0,d1,pitch=.139):
    """Hand set glazed tesserae. Broader straight edges are split into tiles."""
    offset_index=0
    for p,q in zip(profile,profile[1:]):
        a,b=station(p,z,d0),station(q,z,d0)
        c,d=station(p,z,d1),station(q,z,d1)
        n=max(1,round(length(sub(a,b))/pitch))
        for i in range(n):
            t=(i+.028)/n
            u=(i+.972)/n
            corners=[lerp(a,b,t),lerp(a,b,u),lerp(c,d,u),lerp(c,d,t)]
            m=[BLUE_TILE,TURQUOISE,CERAMIC,TURQUOISE][(offset_index+i)%4]
            g.poly(corners,m.vary(offset_index+i,.094),Z,[p[:2] for p in corners])
        offset_index+=n


def basin(g):
    x,y,r=BASIN
    shape=rounded_outline(-x,x,-y,y,r,12 if g.near else 7 if g.mid else 3)
    reflection(g)
    ribbon(g,shape,FLOOR-.029,.308,-.028,.304,MARBLE)
    edge(g,shape,.179,.297,-.032,BLUE_TILE,True)
    # A shallow standing surface, with a higher curb at the straight edges.
    volume(g,-x-.144,x+.144,-y+r*.28,y-r*.28,FLOOR-.018,.214)
    volume(g,-x+r*.41,x-r*.41,-y-.068,y+.068,FLOOR-.017,.214)
    for s in BOTH:
        volume(g,s*(x+.138)-.152,s*(x+.138)+.152,-y+r,y-r,FLOOR-.013,.307)
        volume(g,-x+r,x-r,s*(y+.138)-.152,s*(y+.138)+.152,FLOOR-.012,.307)
    if not g.mid:
        return
    ribbon(g,shape,.281,.311,.041,.197,BLUE_TILE)
    ribbon(g,shape,.246,.314,.221,.245,BRASS)
    ribbon(g,shape,.155,.184,.314,.469,SOAPSTONE)
    if g.near:
        tile_ring(g,shape,.314,.046,.192)
        tile_ring(g,shape,.187,.322,.466,.183)
        # Brass lips and drain covers against the long sides of the pool.
        for s in BOTH:
            for sign in BOTH:
                px,py=(x+.689)*s,sign*4.371
                g.box((px,py,FLOOR+.003),(.158,2.416,.032),DARK,.012)
                for i in range(30):
                    t=py+(i-14.5)*.079
                    g.face((px,t,FLOOR+.024),(.146,0,0),(0,.044,0),BRASS,Z)
                for j in BOTH:
                    g.box((px+j*.081,py,FLOOR+.011),(.021,2.402,.033),ZINC)


def parasol(g,p,seed,r=1.266,m=CANVAS):
    """A twelve-gore umbrella with bowed seams and hanging scallops."""
    with g.frame(p,yaw=seed*31.684):
        volume(g,-.086,.086,-.086,.086,.011,2.611)
        cylinder(g,0,0,-.013,.126,.31,SAND,12 if g.near else 6)
        cylinder(g,0,0,.117,2.84,.045,MARQUETRY,8 if g.near else 5)
        if g.mid:
            cylinder(g,0,0,.107,.316,.114,BRASS,8)
            cylinder(g,0,0,2.041,2.153,.103,GOLD,8)
            g.revolved((0,0,2.752),(0,0,2.947),
                       [(0.,.114),(.324,.048),(.614,.079),(.87,.067),(1.,.026)],GOLD,9)
        sides=12
        nx,ny=(3,4) if g.near else (1,2) if g.mid else (1,1)
        for j in range(sides):
            shade=(m if j%2==0 else CREAM_FABRIC).vary(seed+j,.048)
            def gore(u,t,drop=.0):
                angle=tau*(j+u)/sides
                rho=r*(.027+.973*t)*(1.-.016*sin(pi*u))
                wave=.007*sin(j*2.37+seed)*sin(pi*u)
                sag=.069*sin(pi*u)*t**1.173
                z=2.781-.321*t-.199*t*t-sag+wave-drop
                return rho*cos(angle),rho*sin(angle),z
            for i in range(nx):
                a,b=i/nx,(i+1)/nx
                for k in range(ny):
                    u,v=k/ny,(k+1)/ny
                    pts=(gore(a,u),gore(b,u),gore(b,v),gore(a,v))
                    if g.mid:
                        cloth(g,pts,shade,Z)
                    else:
                        g.poly(pts,shade,Z)
                if g.mid:
                    theta=tau*(j+(a+b)*.5)/sides
                    corners=(gore(a,1),gore(b,1),gore(b,1,.095+.061*sin(pi*b)),
                             gore(a,1,.095+.061*sin(pi*a)))
                    cloth(g,corners,shade.tint(.953),(cos(theta),sin(theta),0.))
            if g.near:
                arm=[sub(gore(0,k/ny),(0,0,.022)) for k in range(ny+1)]
                g.cable(arm,.017,JASMINE,5)
                g.cyl((0,0,2.097),arm[2],.013,BRASS,4)


def poolside(g,p,yaw,seed,shade):
    with g.frame(p,yaw=yaw):
        parasol(g,(.087,0,.0),seed,1.248,shade)
        lounge(g,(-.08,-.836,0),-6,MINT,False)
        lounge(g,(-.192,.887,0),5,BEACH)
        if g.mid:
            pedestal(g,(-.526,0,0),.289,.382,SOAPSTONE)
        if g.near:
            # A rolled towel, with the selvedge at each end.
            with g.frame((-.551,0,.477),yaw=16):
                g.cyl((0,-.187,0),(0,.187,0),.105,TOWEL,10)
                for s in BOTH:
                    g.cyl((0,.121*s,0),(0,.146*s,0),.107,MINT,10,caps=False)
                    g.cyl((0,.188*s,0),(0,.195*s,0),.067,BEACH,9)


def towels(g,p,yaw):
    """A tiny pavilion attendant's station with folded cloth and room tags."""
    with g.frame(p,yaw=yaw):
        g.box((0,0,.811),(.776,1.938,1.647),IPE,.036,solid=True)
        if not g.mid:
            return
        g.sign(-.397,0,.811,1.743,1.519,WALNUT)
        g.box((0,0,1.633),(.883,2.077,.106),MARBLE,.022)
        for i in range(3):
            h=.161+.439*i
            g.box((-.413,0,h),(.084,1.814,.071),MARQUETRY)
            if g.near:
                for j in range(3):
                    for k in range(2 if i or j else 1):
                        with g.frame((-.371,(j-1)*.579,h+.129+k*.134),
                                     yaw=7.*sin(4.721*i+1.773*j+k)):
                            m=MINT if j==1 else TOWEL if i!=1 else BEACH
                            g.box(ZERO,(.192,.506,.139),m,.029)
                            g.sign(-.098,0,.017,.427,.018,CREAM_FABRIC)
        for s in BOTH:
            g.box((0,.573*s,1.934),(.067,.084,.631),BRASS)
        g.box((0,0,2.171),(.12,1.637,.378),DEEP_BLUE,.031)
        if g.near:
            text(g,-.068,0,2.174,'TOWELS',.178,PALE_GLOW,1.356,3.719)
            for s in BOTH:
                g.sign(-.075,.672*s,2.151,.153,.024,GOLD)
            g.box((-.489,0,1.367),(.048,1.788,.353),LOUVRE,.012)
            hotel_name(g,-.523,0,1.343,.157,False)


def garden_beacon(g,x,y):
    base=FLOOR
    g.box((x,y,base+.537),(.549,.549,1.104),COTTA,.046,solid=True)
    if g.mid:
        cylinder(g,x,y,base+1.037,base+1.241,.346,SHELL,10)
        cylinder(g,x,y,base+1.146,base+1.183,.36,GOLD,10,cap=False)
        cylinder(g,x,y,base+1.208,base+2.523,.123,MARQUETRY,9)
        cylinder(g,x,y,base+2.387,base+2.661,.239,BRASS,10)
        g.revolved((x,y,base+2.561),(x,y,base+3.291),
                   [(0.,.191),(.163,.291),(.736,.29),(.863,.257),(1.,.067)],
                   [BRASS,PALE_GLOW,BRASS,GOLD],10)
        if g.near:
            for i in range(5):
                a=tau*i/5
                cylinder(g,x+.286*cos(a),y+.286*sin(a),base+2.656,base+3.116,.024,GOLD,5)
            for i in range(3):
                g.box((x,y,base+.184+i*.109),(.561,.564,.049),SALT,.018)


def pool_inlay(g):
    """Blue and cream mosaic nameplates at the two ways onto the court."""
    for sign in BOTH:
        with g.frame((5.673*sign,0,FLOOR+.009),yaw=180 if sign>0 else 0,pitch=-90):
            g.sign(0,0,0,3.717,.794,BLUE_TILE)
            if not g.near:
                continue
            text(g,-.004,0,.0,'MIRALUZ',.357,CERAMIC,1.411,4.731,1.021)
            for s in BOTH:
                g.sign(-.003,0,.331*s,3.641,.026,TURQUOISE)
                shell_mark(g,-.004,1.496*s,0,.354,GOLD)
                for j in range(9):
                    g.sign(-.005,1.767*s,(j-4)*.068,.051,.056,CERAMIC)


def pool(g):
    g.part()
    terrace(g,*COURT)
    basin(g)
    if g.mid:
        pool_inlay(g)
    poolside(g,(5.597,3.712,FLOOR),0,49,CANVAS)
    poolside(g,(-5.519,-3.882,FLOOR),180,32,MINT)
    poolside(g,(-5.571,5.448,FLOOR),180,29,CANVAS)
    towels(g,(6.077,-3.147,FLOOR),0)
    planter(g,(5.982,-7.006,FLOOR),0,3.482,190,.869,1.007)
    for s in BOTH:
        planter(g,(-3.417*s,10.719*s,FLOOR),-90*s,3.341,51+13*s,.738,.959)
        garden_beacon(g,5.182*s,9.979*s)
        urn(g,(3.568*s,10.282*s,FLOOR),83+s,1.983,.517)
        g.spot((5.611*s,7.823*s,FLOOR+.017))


VERDIGRIS=Mat('4d8982',.393,.478,tex=4,scale=.419)
COPPER=Mat('9f643c',.354,.623,tex=4,scale=.676)
PATINATED=Mat('325e5c',.458,.386,tex=4,scale=.527)
PILLARS=(2.952,3.319)
CEILING=3.581


def roof_skin(g):
    """A rising copper roof over a round-edged masonry cornice."""
    xh,yh,r=3.466,3.951,1.191
    track=rounded(g,-xh,xh,-yh,yh,CEILING,3.955,r,SHELL,8)
    if g.mid:
        ribbon(g,track,3.617,3.683,-.092,.074,LOTUS)
        edge(g,track,3.749,3.822,.006,ROSE)
        ribbon(g,track,3.915,3.997,-.132,.132,SALT)
        salt_bloom(g,track,3.813,3.916,.0,31)
        if g.near:
            ribbon(g,track,3.567,3.612,-.137,.019,GOLD)
            tile_ring(g,track,4.,-.051,.084,.144)
    volume(g,-xh,xh,-yh,yh,CEILING,3.983)
    n=6 if g.near else 3 if g.mid else 2
    eaves=rounded_outline(-3.312,3.312,-3.762,3.762,1.144,n)
    peak=rounded_outline(-1.026,1.026,-1.283,1.283,.882,n)
    def height(t):return 3.952+.903*t-.181*sin(pi*t)
    def point(i,t):return lerp(station(eaves[i],height(t)),station(peak[i],height(t)),t)
    runs=5 if g.near else 3 if g.mid else 1
    for i in range(len(eaves)-1):
        a,b=point(i,0),point(i+1,0)
        count=max(1,round(length(sub(a,b))/.483)) if g.near else 1
        edge_tangent=unit(sub(b,a))
        for j in range(count):
            col=VERDIGRIS.vary(i*217+j,.081)
            start,end=j/count,(j+1)/count
            seam=[]
            for k in range(runs):
                u,v=k/runs,(k+1)/runs
                p,q=point(i,u),point(i+1,u)
                w,z=point(i,v),point(i+1,v)
                corners=[lerp(p,q,start),lerp(p,q,end),lerp(w,z,end),lerp(w,z,start)]
                uv=[(dot(a,edge_tangent),a[2]*2.817) for a in corners]
                g.poly(corners,col,Z,uv,tints=(.784,.861,1.066,1.031))
                if g.mid:
                    seam.append(corners[0])
            if g.mid:
                seam.append(corners[-1])
                g.cable(seam,.026 if g.near else .046,PATINATED if j else COPPER,
                        5 if g.near else 3)
    top=[point(i,1) for i in range(len(peak)-1)]
    g.poly(top,VERDIGRIS,Z,[p[:2] for p in top])
    # Approximate the curved roof with steps under 30 cm high. The centre
    # lantern has its own support, so aerial arrivals can stand on the roof.
    for i in range(5):
        t=(i+.611)/5
        x,y=3.312-2.286*t,3.762-2.479*t
        volume(g,-x,x,-y,y,3.894,height(t))


def lantern(g):
    n=24 if g.near else 12 if g.mid else 8
    g.revolved((0,0,4.728),(0,0,5.587),
               [(0.,1.074),(.187,1.088),(.239,.913),(.642,.893),
                (.712,1.052),(.779,1.067),(.891,.747),(.947,.476),(1.,.112)],
               [COTTA,SHELL,LAGOON,COPPER,BRASS,VERDIGRIS,VERDIGRIS,PATINATED],n)
    cylinder(g,0,0,5.533,5.763,.111,GOLD,8)
    volume(g,-.876,.876,-.876,.876,4.731,5.496)
    if g.mid:
        for i in range(12):
            with g.frame(yaw=i*30.):
                g.box((.919,0,5.098),(.084,.073,.397),BRASS)
                if g.near:
                    g.beam((.117,0,5.588),(.846,0,5.456),.037,.041,COPPER)
                    g.box((.918,0,5.141),(.089,.146,.066),GOLD)
        cylinder(g,0,0,4.817,4.861,1.099,BRASS,n,cap=False)


def eaves(g):
    x,y=PILLARS
    roof_skin(g)
    lantern(g)
    arch_spandrel(g,-x-.156,-x+.166,0,2.573,CEILING+.027,y-.12,SHELL)
    for s in BOTH:
        with g.frame((0,y*s,0),yaw=-90*s):
            arch_spandrel(g,-.141,.163,0,2.609,CEILING+.011,x-.126,SALT)
            if g.mid:
                with g.frame((-.034,0,FLOOR)):
                    guard(g,line((0,-x+.16),(0,x-.143)),0,2)
                    linen(g,-.191,2.143,.151,.848,2.413,1.973+s,.436,3.433)
                    linen(g,-.19,-2.083,.174,1.112,2.377,.913-s,.57,3.433)
            if g.mid:
                window_box(g,(-.513,-.719*s,3.946),1.847,29+21*s)
        for t in BOTH:
            pillar(g,x*t,y*s,FLOOR,CEILING+.013,.226,True,t>0)
            if g.mid:
                with g.frame((x*t,y*s,1.941),yaw=180 if t>0 else 0):
                    sconce(g,(-.223,0,0),.691)
        if g.mid:
            linen(g,-x-.134,2.628*s,.283,1.047,2.487,3.119+s,.739,3.609)
            hanging_lamp(g,(-2.127,2.714*s,CEILING+.012),.651,.983)
    if g.mid:
        # A slim teak ceiling with the hotel emblem in a recessed bronze ring.
        n=35 if g.near else 9
        for i in range(n):
            u=(i-(n-1)*.5)*5.473/n
            g.box((u,0,CEILING-.037),(5.279/n,6.237,.106),IPE.vary(i,.114),skip=(Z,))
        cylinder(g,0,0,3.371,3.541,1.193,DEEP_BLUE,28 if g.near else 12)
        cylinder(g,0,0,3.342,3.414,1.244,GOLD,28 if g.near else 12,cap=False)
        if g.near:
            for i in range(16):
                with g.frame((0,0,3.367),yaw=22.5*i):
                    g.box((.774,0,-.013),(.724,.059,.044),BRASS)
        hanging_lamp(g,(0,0,3.417),.694,1.618)
        # Enamel name over the arch with banded returns.
        g.box((-3.547,0,3.783),(.167,3.621,.572),BRASS,.036)
        g.box((-3.618,0,3.787),(.093,3.531,.487),DEEP_BLUE,.023)
        hotel_name(g,-3.669,0,3.784,.337)
        for s in BOTH:
            shell_mark(g,-3.681,1.446*s,3.759,.321,GOLD_GLOW)
            if g.near:
                window_box(g,(-3.412,s*2.381,4.011),1.079,43+s*12)


def shutters(g):
    """Timber privacy screen with inset leaf-shaped vents facing the sea."""
    x,y=PILLARS
    with g.frame((x,0,FLOOR)):
        g.box((0,0,1.703),(.249,6.532,3.418),MARQUETRY,.031,solid=True)
        if not g.mid:
            return
        for s in BOTH:
            with g.frame(yaw=180 if s>0 else 0):
                for sign in BOTH:
                    cy=2.396*sign
                    g.box((-.146,cy,1.926),(.142,1.251,2.721),SALT,.018)
                    g.sign(-.222,cy,1.921,1.114,2.629,DEEP_BLUE)
                    for j in range(13 if g.near else 5):
                        z=.747+2.349*j/(12 if g.near else 4)
                        with g.frame((-.209,cy,z),pitch=-27):
                            g.box(ZERO,(.236,1.059,.097),LOUVRE)
                fluted(g,(-.163,0,1.711),3.497,3.343,.117,SUNWOOD,.119)
                g.cyl((-.188,0,2.139),(-.342,0,2.139),.828,BRASS,24)
                g.cyl((-.319,0,2.139),(-.371,0,2.139),.764,DEEP_BLUE,24)
                shell_mark(g,-.378,0,2.152,1.277,GOLD)
                if g.near:
                    for k in BOTH:
                        sconce(g,(-.279,k*1.217,2.173),.683)
                        for t in range(3):
                            g.sign(-.296,k*1.074,.943+.097*t,.713+.125*t,.044,GOLD)
                g.box((-.174,0,.259),(.319,6.374,.481),LOTUS,.026)


def beach_rug(g):
    """Woven mat with nested diamonds and fringed ends under the daybeds."""
    if not g.mid:
        return
    g.face((-.371,0,FLOOR+.011),(4.146,0,0),(0,5.628,0),MINT,Z)
    if not g.near:
        return
    with g.frame((-.371,0,FLOOR+.013)):
        for s in BOTH:
            for i in range(3):
                t=.124+.127*i
                col=CREAM_FABRIC if i!=1 else BISCUIT
                g.face(((2.073-t)*s,0,.003*i),(.061,0,0),(0,5.63-2*t,0),col,Z)
                g.face((0,(2.814-t)*s,.003*i+.001),(4.143-2*t,0,0),(0,.064,0),col,Z)
            for j in range(43):
                a=(j-21)*.127
                g.face((s*2.118,a,0),(.146,.016*s,0),(0,.011,0),CREAM_FABRIC,Z)
        for i in range(-2,3):
            for j in range(-3,4):
                with g.frame((i*.641,j*.639,.003),yaw=45):
                    g.face(ZERO,(.378,0,0),(0,.378,0),MINT.tint(.861),Z)
                    g.face((0,0,.002),(.227,0,0),(0,.227,0),COBALT,Z)
                    g.face((0,0,.004),(.091,0,0),(0,.091,0),BEACH,Z)


def pavilion(g):
    g.part()
    terrace(g,3.931,4.429,1.318,m=MARBLE)
    eaves(g)
    shutters(g)
    beach_rug(g)
    banquette(g,(2.071,0,FLOOR),0,3.977,MINT)
    lounge(g,(-.824,-2.241,FLOOR),-11,BEACH)
    lounge(g,(-.926,2.239,FLOOR),8,CANVAS)
    for s in BOTH:
        pedestal(g,(.793,1.816*s,FLOOR),.342,.516,SOAPSTONE)
        urn(g,(2.019,2.744*s,FLOOR),33+s,1.691,.437)
    if g.near:
        case(g,(-1.782,1.379,FLOOR+.018),21,HIDE)
        ottoman(g,(1.227,-1.104,FLOOR),RED_FABRIC,.284)
    g.spot((.272,0,FLOOR+.017))
    for i,p in enumerate(g.current.vertex):
        x,y,z=p[:3]
        if z>3.64 or z<.1 or p[10]>.001:
            continue
        v=max(.0,min(1.,3.164-abs(x),3.618-abs(y)))
        if v:
            fill=v*(.087+.221*math.exp(-.288*(x*x+y*y+(z-2.611)**2)))
            g.current.vertex[i]=(*p[:10],fill,*p[11:])
