"""Roof cladding, ridge assemblies and rooftop equipment."""
from common import *

def roof_plane(g,span,eave,rise,width,taper,m,kind,seed,valley=False):
    """Trapezoid along +X, starting at an eave and ending at a ridge."""
    slope=hypot(span,rise)
    def pt(t,u,dz=0.):
        return (span*t,(u-.5)*(width-2*taper*t),eave+rise*t+dz)
    a,b,c,d=pt(0,0),pt(0,1),pt(1,1),pt(1,0)
    tri=length(sub(c,d))<.001
    g.poly((a,b,c) if tri else (a,b,c,d),m.tint(.74 if g.near else .956),Z)
    if g.mid:
        a,b,c,d=pt(0,0,-.087),pt(0,1,-.087),pt(1,1,-.087),pt(1,0,-.087)
        g.poly((a,b,c) if tri else (a,b,c,d),ASH,NZ)
    if g.near and kind=='pantile':
        rows=max(2,round(slope/.361))
        for row in range(rows):
            t0=row/rows
            t1=(row+1)/rows
            count=max(1,round((width-2*t0*taper)/.311))
            col=m.vary(seed+row*.721,.085)
            for i in range(count):
                u0=(i+.014)/count
                u1=(i+.986)/count
                dz=.041+noise(row,i,seed)*.011
                a,b,c,d=pt(t0,u0,dz),pt(t0,u1,dz),pt(t1,u1,.012),pt(t1,u0,.012)
                tile=col.vary(seed+row*83+i,.096)
                g.poly((a,b,c) if tri and row+1==rows else (a,b,c,d),tile,Z)
            g.poly((pt(t0,0,.009),pt(t0,1,.009),pt(t0,1,.048),pt(t0,0,.048)),col.tint(.694),NX)
    if kind=='metal' and g.mid:
        count=max(1,round(width/(.428 if g.near else 1.091)))
        for i in range(count):
            u0=i/count
            u1=(i+1)/count
            a,b,c,d=pt(0,u0,.006),pt(0,u1,.006),pt(1,u1,.006),pt(1,u0,.006)
            col=m.vary(i+seed,.127)
            if i%7 not in (0,1):
                col=col._replace(tex=0)
            if g.near:
                g.poly((a,b,c) if tri else (a,b,c,d),col,Z)
            else:
                # Extra support rows stop the occlusion at the eave and ridge
                # darkening a whole sheet as the camera moves away.
                for j in range(3):
                    a,b=pt(j/3,u0,.006),pt(j/3,u1,.006)
                    c,d=pt((j+1)/3,u1,.006),pt((j+1)/3,u0,.006)
                    g.poly((a,b,c) if tri and j==2 else (a,b,c,d),col,Z)
            if g.near:
                g.beam(pt(0,u0,.012),pt(1,u0,.012),.042,.061,col.tint(1.089))
                for k in (0,1):
                    span_len=width/count
                    q=pt(.148+k*.699,(i+.462)/count,.011)
                    g.face(q,mul(unit((span,0,rise)),.021),(0,.021,0),STEEL,Z)
                if i%4==0:
                    with g.frame(pt(0,u0,.012),pitch=degrees(atan2(rise,span))):
                        g.face((.476,span_len*.17,0),(.936,0,0),(0,.021,0),RUST,Z)
    if g.mid and not g.near and kind=='pantile':
        # Broad rows pick up variation between clay tiles without drawing
        # every individual tile, while the hips occlude only their edges.
        n=max(3,round(width/2.1))
        for i in range(7):
            t0,t1=i/7,(i+1)/7
            for j in range(n):
                u0,u1=j/n,(j+1)/n
                a,b,c,d=pt(t0,u0,.019),pt(t0,u1,.019),pt(t1,u1,.019),pt(t1,u0,.019)
                mat=m.vary(seed+i*13+j,.082)
                g.poly((a,b,c) if tri and i==6 else (a,b,c,d),mat,Z)
    if valley:
        return
    g.box((0,0,eave-.07),(.118,width+.031,.196),m.tint(.724),.014)
    if g.mid:
        g.box((-.039,0,eave-.168),(.169,width+.045,.099),ASH,.011)
    if g.near:
        g.cyl((-.125,-width*.5,eave-.109),(-.125,width*.5,eave-.109),.066,IRON,9)
        n=max(1,round(width/1.125))
        for i in range(n):
            g.box((-.134,((i+.5)/n-.5)*width,eave-.146),(.156,.051,.071),DARK)

def hip(g,d,w,eave,rise,m=TERRACOTTA,kind='pantile',ceiling=LINEN):
    assert w>d
    g.part('roof','roof')
    ridge=w-d
    # The visible profile and landing collision taper together.
    g.solid((0,0,eave-.091),(d,w,.213))
    n=max(4,round(rise/.339))
    for k in range(n):
        footprint=d*(1-(k+.5)/n)
        g.solid((0,0,eave+rise*(k+.5)/n),(footprint,footprint+ridge,rise/n))
    for ix,(p,yaw,width) in enumerate((((-d*.5,0,0),0,w),((d*.5,0,0),180,w),
                                        ((0,-w*.5,0),90,d),((0,w*.5,0),270,d))):
        with g.frame(p,yaw=yaw):
            roof_plane(g,d*.5,eave,rise,width,d*.5,m,kind,ix*39)
    if g.mid:
        g.cyl((0,-ridge*.5-.161,eave+rise+.057),(0,ridge*.5+.161,eave+rise+.057),
              .143,m.tint(1.113),10 if g.near else 6)
        for i,j in product(BOTH,repeat=2):
            a=(i*d*.5,j*w*.5,eave+.054)
            b=(0,j*ridge*.5,eave+rise+.087)
            g.cyl(a,b,.119,m.tint(1.1),9 if g.near else 5)
            if g.near:
                for k in range(13):
                    g.cyl(lerp(a,b,(k+.22)/13),lerp(a,b,(k+.338)/13),.128,m.tint(.823),8,caps=False)
    g.face((0,0,eave-.154),(d-.029,0,0),(0,w-.029,0),ceiling,NZ,grid=1.006)
    if g.near:
        n=max(2,round(w/1.404))
        for i in range(n):
            g.box((0,w*((i+.5)/n-.5),eave-.198),(d-.186,.106,.102),TEAK,.008)

def gable(g,d,w,eave,rise,m=RED,kind='metal',ends=TEAK,ceiling=LINEN,overhang=.366):
    g.part('roof','roof')
    g.solid((0,0,eave-.116),(d,w,.259))
    n=max(4,round(rise/.364))
    for k in range(n):
        g.solid((0,0,eave+rise*(k+.5)/n),(d*(1-(k+.5)/n),w,rise/n))
    for i,angle in enumerate((0,180)):
        with g.frame(yaw=angle):
            with g.frame((-d*.5,0,0)):
                roof_plane(g,d*.5,eave,rise,w,0,m,kind,12*i)
            with g.frame((0,-w*.5+overhang,0),yaw=90):
                verts=[(0,-d*.5,eave-.192),(0,d*.5,eave-.192),(0,0,eave+rise-.084)]
                g.poly(verts,ends,NX)
                if g.mid:
                    for side in BOTH:
                        g.beam((-.068,side*d*.5,eave-.091),(-.068,0,eave+rise-.063),
                               .121,.176,ends.tint(.73),.009)
                        g.beam((-overhang,side*d*.5,eave-.051),(-overhang,0,eave+rise-.031),
                               .111,.174,m.tint(.78),.009)
                    g.box((-.041,0,eave-.061),(.171,d,.183),ends.tint(.71),.012)
                    if g.near:
                        for k in range(-4,5):
                            y=k*d/11
                            height=(1-abs(y)*2/d)*(rise+.067)-.109
                            if height>.06:
                                g.box((-.022,y,eave+height*.5),(.069,.075,height),ends.tint(.85))
                        slatted_vent(g,0,eave+rise*.386,min(1.818,d*.27),rise*.421,IRON)
    g.cyl((0,-w*.5-.041,eave+rise+.033),(0,w*.5+.041,eave+rise+.033),
          .119,m.tint(.861),9 if g.near else 5)
    g.face((0,0,eave-.149),(d-.028,0,0),(0,w-.029,0),ceiling,NZ,grid=1.439)
    if g.mid:
        for i in range(max(1,round(w/1.923))):
            y=(i+.5)*w/round(w/1.923)-w*.5
            g.box((0,y,eave-.224),(d-.169,.126,.159),ASH,.006)

def flat(g,d,w,z,fascia=PLASTER,top=CONCRETE,stripe=TIDE,thick=.314,railheight=.396):
    g.part('roof','roof')
    g.box((0,0,z+thick*.5),(d,w,thick),fascia,.031,grid=1.826,solid=True)
    g.face((0,0,z+thick+.004),(d-.06,0,0),(0,w-.06,0),top,Z,grid=1.393)
    for name,p,yaw,width in elevations(d,w,.16):
        with g.frame(p,yaw=yaw):
            if stripe is not None:
                g.sign(-.003,0,z+thick*.54,width-.047,thick*.33,stripe)
            if railheight>.01:
                g.box((.081,0,z+thick+railheight*.5),(.162,width,railheight),fascia,.016,grid=1.655,solid=True)
                if g.mid:
                    g.box((.081,0,z+thick+railheight),(.202,width,.058),IRON,.007)
            if g.near:
                for i in range(1,round(width/2.5)):
                    y=(i/round(width/2.5)-.5)*width
                    g.sign(-.006,y,z+thick*.52,.016,thick-.039,IRON)

def solar(g,p,rows=2,cols=3,d=1.87,w=1.064,angle=12):
    """Inclined glass photovoltaic modules mounted behind their roof curb."""
    with g.frame(p):
        for i in range(rows):
            for j in range(cols):
                x=(i-(rows-1)*.5)*(d+.198)
                y=(j-(cols-1)*.5)*(w+.081)
                high=.104+d*math.sin(math.radians(angle))
                g.solid((x,y,high*.5),(d-.071,w,high))
                if g.mid:
                    for s in BOTH:
                        height=.104+(high-.104)*.5+d*.304*s*math.tan(math.radians(angle))-.034
                        g.box((x+d*.304*s,y,height*.5),(.086,w*.687,height),IRON)
                with g.frame((x,y,.104+(high-.104)*.5),pitch=angle):
                    g.box((0,0,0),(d,w,.071),ZINC,.011)
                    g.face((0,0,.039),(d-.058,0,0),(0,w-.058,0),Mat('233c59',.187,.665,tex=5),Z)
                    if g.near:
                        for k in range(1,6):
                            g.face((d*(k/6-.5),0,.042),(.009,0,0),(0,w-.061,0),STEEL,Z)
                        for k in range(1,4):
                            g.face((0,w*(k/4-.5),.043),(d-.064,0,0),(0,.008,0),STEEL,Z)

def rooftop_hvac(g,p,m=IVORY):
    with g.frame(p):
        g.box((0,0,.493),(1.524,2.573,.879),m,.029,solid=True)
        if g.mid:
            g.box((0,0,.105),(1.631,2.643,.166),DARK,.012)
            for side in BOTH:
                y=side*.642
                g.cyl((0,y,.919),(0,y,.973),.541,INK,16 if g.near else 8)
                if g.near:
                    for i in range(7):
                        with g.frame((0,y,.978),yaw=i*360/7):
                            g.poly([(.078,-.008,0),(.322,-.057,0),(.483,.082,0),(.435,.176,0),(.116,.033,0)],IRON,Z)
                    g.cyl((0,y,.967),(0,y,1.015),.095,ZINC,9)
            for yaw in (0,180):
                with g.frame(yaw=yaw):
                    with g.frame((-.751,0,0)):
                        slatted_vent(g,0,.551,2.214,.499,STEEL)

def vane(g,p,h=2.255):
    with g.frame(p):
        g.cyl((0,0,0),(0,0,h),.054,IRON,7,.035)
        if g.mid:
            g.cyl((0,0,h-.096),(0,0,h+.01),.069,AMBER,7)
            g.beam((-.526,0,h*.73),(.73,0,h*.73),.052,.049,STEEL)
            g.box((.603,0,h*.73),(.293,.063,.361),ORANGE,.014)
            for i in range(4):
                z=h*.4+i*.142
                g.cyl((-.479,0,z),(.479,0,z),.019,ZINC,5)
