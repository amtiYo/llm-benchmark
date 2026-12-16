"""Split caldera rim on the coast. +X points offshore, Y follows the coast."""
from basalt import *
from stencil import text, arrow
from arch_flora import foot_cover, crown_cover, scrub
from greenery import pebble

WARM=lamp('ffbf6a',2.915)
TRACK=Mat('896f4f',.917,.015,tex=7,scale=.438)
HEWN=rock('918672')._replace(scale=.37)
DEEP=rock('4e514a')._replace(scale=.319)
SAIL=timber('98704c')
PILOT=timber('33726b')
ROPES=timber('beac85')
ROUTE_Y=1.858
TOP_LANDING=-17.633
LANTERNS=((-39.315,1.813,5.269),
          (-34.181,-2.337,5.526),
          (-29.017,2.079,5.418),
          (-23.354,-2.034,5.27),
          (-18.872,1.884,5.41))


def volume(g,x0,x1,y0,y1,z0,z1):
    if g.near and x1>x0 and y1>y0 and z1>z0:
        g.solid(((x0+x1)*.5,(y0+y1)*.5,(z0+z1)*.5),(x1-x0,y1-y0,z1-z0))


def cave_surface(g,land):
    for x,y in ((-34.61,-2.245),(-29.141,2.388),(-23.324,-1.982)):
        g.spot((x,y,CAVE_FLOOR+.03))
    # The basalt ledge runs all the way through the western sea stack.
    # A thin upper skin covers the submerged shelf at either mouth.
    x0,x1=-41.351,-16.936
    n,m=(27,11) if g.near else (14,6) if g.mid else (8,3)
    lines=[]
    for i in range(n+1):
        x=x0+(x1-x0)*i/n
        cy,r,h=cave(x)
        row=[]
        for j in range(m+1):
            t=2*j/m-1
            y=cy+(r+.138)*t
            dx=.36*(noise(i,j)-.5) if i not in (0,n) else .0
            z=CAVE_FLOOR+.011*(noise(i,j,492)-.5)
            row.append((x+dx,y,z))
        lines.append(row)
    for i in range(n):
        for j in range(m):
            a,b=lines[i],lines[i+1]
            p=(a[j],b[j],b[j+1],a[j+1])
            col=HEWN.vary(i*.763+j,.111)
            g.poly(p,col,Z,uv=[q[:2] for q in p])
        for k,s in ((0,-1),(-1,1)):
            a,b=lines[i][k],lines[i+1][k]
            g.poly((a,b,sub(b,(0,0,.774)),sub(a,(0,0,.781))),DEEP,mul(Y,s))
    for k,s in ((0,-1),(-1,1)):
        line=lines[k]
        for j in range(m):
            a,b=line[j],line[j+1]
            depth=.528 if s<0 else 3.284
            g.poly((a,b,sub(b,(.25*s,0,depth)),sub(a,(.25*s,0,depth))),HEWN.tint(.721),mul(X,s))
    if not g.near:
        return
    edges=(x0,-39.62,-36.817,-33.112,-29.97,-26.44,-23.218,-21.324,-19.641,x1)
    for lo,hi in zip(edges,edges[1:]):
        x=(lo+hi)*.5
        cy,r,h=cave(x)
        ym=cy-r*.841
        yp=cy+r*.841
        # The drowned shelf and the two sides of the cavern occupy separate
        # boxes. The opening remains continuous from the beach to the channel.
        left=land.ray(x,3.567,axis=1,side=-1)
        ymin=min(ym-.154,left+.362) if left is not None else ym-.099
        if lo<=-39.62:
            ymin=ym-.11
        volume(g,lo,hi,ymin,5.619,-27.9,CAVE_FLOOR)
        if lo<x0+1.2:
            continue
        top=land.ray(x,0.)
        cap=min(SADDLE-.279,top-.116) if top is not None else SADDLE-3.521
        roof=min(CAVE_FLOOR+h*.851,cap-.089)
        volume(g,lo,hi,ym,yp,roof,cap)
        volume(g,lo,hi,yp,5.619,CAVE_FLOOR,cap)
        for a,b in ((ymin,min(ym,-7.934)),(max(-7.934,ymin),ym)):
            if b<=a+.013:
                continue
            z=land.ray(x,(a+b)*.5)
            if z is None or z<CAVE_FLOOR:
                continue
            volume(g,lo,hi,a,b,CAVE_FLOOR,z-.163)
        # Match the upper outcrop above the roof without blocking the trail.
        if top is not None and lo<-21.335:
            volume(g,lo,hi,ym,5.566,cap,top-.204)


def east_mass(g,sea):
    if not g.near:
        return
    edges=(17.446,20.348,24.241,27.819,TRAIL_END,35.916,39.743)
    for x0,x1 in zip(edges,edges[1:]):
        x=.5*(x0+x1)
        lo=sea.ray(x,3.451,axis=1,side=-1)
        hi=sea.ray(x,3.451,axis=1,side=1)
        if lo is None or hi is None:
            continue
        edges_y=(lo+.314,-6.156,-ROUTE_Y,ROUTE_Y,6.724,hi-.331)
        for i,(y0,y1) in enumerate(zip(edges_y,edges_y[1:])):
            if y1<y0:
                continue
            top=sea.ray(x,(y0+y1)*.5)
            if top is None:
                continue
            if i==2 and x1<=TRAIL_END+.01:
                top=SADDLE-.053
            volume(g,x0,x1,y0,y1,-27.85,top-.187)


def guidepost(g,p,number,lit=False):
    x,y,z=p
    if g.near:
        g.revolved(p,add(p,Z),[(-.431,.073),(.124,.077),(.152,.082),(.181,.082),
                              (.212,.076),(.661,.069),(.853,.081),(.934,.078),(1.041,.059)],
                   [ASH,IRON,ORANGE if number%2==0 else IRON,IRON,ASH,PILOT,ROPES,ASH],7,smooth=False)
    else:
        g.cyl((x,y,z-.431),(x,y,z+1.041),.073,ASH,5,.059,smooth=False)
    if lit:
        g.cyl((x,y,z+.971),(x,y,z+1.026),.137,DARK,9)
        g.cyl((x,y,z+1.023),(x,y,z+1.218),.114,WARM,9,.087)
        if g.near:
            g.cyl((x,y,z+1.219),(x,y,z+1.296),.138,IRON,9,.046)
            for s in BOTH:
                g.cyl((x+s*.098,y,z+1.02),(x+s*.098,y,z+1.238),.013,INK,5)


def railing(g,points,illuminate=False):
    if not g.mid:
        return
    for i,p in enumerate(points):
        guidepost(g,p,i,illuminate and i%3==0)
        if i==0:
            continue
        prev=points[i-1]
        a,b=add(prev,(0,0,.914)),add(p,(0,0,.914))
        g.sag(a,b,.027,ROPES,.116,6 if g.near else 3,5 if g.near else 3)
        if g.near:
            x,y,z=lerp(p,prev,.5)
            g.solid((x,y,z+.466),(abs(p[0]-prev[0])+.143,abs(p[1]-prev[1])+.143,
                                  abs(p[2]-prev[2])+.936))


def hewn_step(g,x,y,z,direction,index):
    # The hand-hewn treads are split roughly along the grain of the lava.
    w=WIDTH-.039
    splits=[-.5*w,(noise(index,23)-.5)*.81,.5*w] if g.near else [-.5*w,.5*w]
    for j,(a,b) in enumerate(zip(splits,splits[1:])):
        center=.5*(a+b)
        m=HEWN.vary(index*.74+.281*j,.097)
        lip=x-direction*(RUN-.006)*.5
        back=x+direction*(RUN-.006)*.5
        def section(v):
            return [(lip,v,z-.614),(lip,v,z-.021),(lip+direction*.019,v,z),(back,v,z),(back,v,z-.614)]
        left=section(y+a+.005)
        right=section(y+b-.006)
        for k,normal in enumerate((mul(X,-direction),mul(X,-direction),Z)):
            g.poly((left[k],right[k],right[k+1],left[k+1]),m.edge() if k==1 else m,normal)
        g.poly(left,m,NY)
        g.poly(right,m,Y)
        if g.near:
            g.face((x-direction*.173,y+center,z+.002),(.023,0,0),(0,b-a-.078,0),m.tint(.713),Z)
            if j==1 and index%3==0:
                g.face((x,y+center+(b-a)*.236,z+.004),(.228,0,0),(0,.111,0),YELLOW,Z)


def platform(g,x0,x1,y0,y1,z,wood=True,floor=True):
    if floor:
        volume(g,x0,x1,y0,y1,-26.,z)
    x,y=(x0+x1)*.5,(y0+y1)*.5
    d,w=x1-x0,y1-y0
    base=SAIL if wood else HEWN
    g.box((x,y,z-.227),(d,w,.427),base.tint(.736),.035,grid=1.257)
    if g.near:
        n=max(1,round(d/(.233 if wood else .83)))
        for i in range(n):
            col=base.vary(34+i,.123)
            a=x0+(i+.5)*d/n
            g.face((a,y,z),(d/n-.009,0,0),(0,w-.017,0),col,Z,grid=1.144)
            for s in BOTH:
                g.face((a,y+s*(.5*w-.162),z+.003),(.031,0,0),(0,.031,0),DARK,Z)
    else:
        g.face((x,y,z),(d,0,0),(0,w,0),base,Z)
    if wood and g.mid:
        for i in BOTH:
            v=y+i*(w*.5-.151)
            g.box((x,v,z-.359),(d+.041,.196,.231),ASH,.017)
            for j in BOTH:
                a=x+j*(d*.5-.257)
                g.cyl((a,v,z-6.355),(a,v,z+.026),.143,ASH,8,.117)
                if g.near:
                    for k in (0,1):
                        z0=z-.709-k*.209
                        g.cyl((a,v,z0),(a,v,z0+.129),.149,IRON,8)
                    g.beam((a,v,z-1.812),(x,v,z-.327),.172,.153,ASH,.008)


def stairway(g):
    half=WIDTH*.5
    lower,mid,high=LOWER_Y
    top0=CAVE_FLOOR
    top1=CAVE_FLOOR+RISE
    top2=CAVE_FLOOR+2*RISE
    platform(g,-40.528,LOW,lower-half,lower+half,top0,False)
    platform(g,HIGH,TOP_LANDING,mid-half,lower+half,top1)
    platform(g,-40.528,LOW,high-half,mid+half,top2)
    # This return runs above the cavern. Keep the space below its deck open.
    platform(g,HIGH,TOP_LANDING,-ROUTE_Y,high+half,SADDLE,False,False)
    volume(g,HIGH,TOP_LANDING,-ROUTE_Y,high+half,SADDLE-.795,SADDLE)
    volume(g,HIGH,TOP_LANDING,high-half,high+half,-25.,SADDLE)
    for level,y in enumerate(LOWER_Y):
        direction=1 if level!=1 else -1
        z0=CAVE_FLOOR+level*RISE
        for i in range(TREADS):
            x=LOW+RUN*(i+.5) if direction>0 else HIGH-RUN*(i+.5)
            top=z0+STEP*(i+1)
            volume(g,x-.5*RUN,x+.5*RUN,y-half,y+half,-26.,top)
            if g.mid:
                hewn_step(g,x,y,top,direction,i+37*level)
        if not g.mid:
            g.face(((LOW+HIGH)*.5,y,z0+.5*RISE+.106),(HIGH-LOW,0,RISE*direction),
                   (0,WIDTH,0),HEWN,Z)
        railing(g,[(LOW+u*(HIGH-LOW)/8,y+1.292,z0+.132+RISE*(u/8 if direction>0 else 1-u/8))
                   for u in range(9)],True)
    rim_x=TOP_LANDING-.132
    for x,y0,y1,z in [(rim_x,mid-half+.186,lower+half-.231,top1),
                      (-40.388,high-half+.176,mid+half-.193,top2),
                      (rim_x,high-1.33,high+1.278,SADDLE)]:
        railing(g,[(x,y0+u*(y1-y0)/3,z) for u in range(4)],False)
    if g.mid:
        for x,z in ((HIGH,top1),(-40.338,top2)):
            y=lower+1.289 if x==HIGH else mid+1.289
            reach=(TOP_LANDING-HIGH-.411) if x==HIGH else LOW-x
            a=(x+.107,y,z)
            b=(x+reach,y,z)
            g.sag(add(a,(0,0,.924)),add(b,(0,0,.915)),.027,ROPES,.153,7)
        with g.frame((-39.481,11.975,top0),yaw=0):
            g.box((0,0,.904),(.133,.118,1.976),ASH,.017)
            g.box((-.058,0,1.664),(.121,1.326,.409),PILOT,.023)
            if g.near:
                text(g,-.123,.111,1.662,'RIDGE',.169,WHITE,1.467,3.473,1.014,.134)
                g.brand(-.124,-.447,1.666,.167,YELLOW)
                g.bolts(-.128,0,1.667,1.197,.313,.014)


def ridge(g,crown):
    start,end=TOP_LANDING,TRAIL_END
    n=64 if g.near else 32 if g.mid else 16
    planes=[]
    for j in range(n+1):
        x=start+(end-start)*j/n
        top=spine(x)
        y=.231*sin(x*.52)+.088*sin(1.116*x)
        width=1.816+.271*noise(x,116)
        row=[]
        for i in range(7):
            t=(i-3)/3
            depth=.066*noise(x,i,321)*abs(t)
            row.append((x,y+t*width+.278*(noise(x,i,261)-.5),top+.011-depth))
        planes.append(row)
    def earth(x,y,z):
        # A soft and slightly wandering edge between volcanic ash and track.
        center=.131*sin(x*.531)+.131*sin(x*1.14)
        edge=min(1.,max(0.,(abs(y-center)+.414*noise(x,y,47)-.913)*1.111))
        unlit=(136-66*edge,109-32*edge,76-41*edge)
        tint=.862+.171*noise(x,y,7)+.094*sin(x*.683+y)
        return TRACK.other(tuple(byte(v*tint) for v in unlit))
    for j in range(n):
        a,b=planes[j],planes[j+1]
        count=6 if g.near else 3 if g.mid else 2
        skip=6//count
        for i in range(0,6,skip):
            pts=(a[i],b[i],b[i+skip],a[i+skip])
            idx=[g.current.point(p,Z,p[:2],earth(*p)) for p in pts]
            g.current.tri.extend(((idx[0],idx[1],idx[2]),(idx[0],idx[2],idx[3])))
        for k,s in ((0,-1),(-1,1)):
            p,q=a[k],b[k]
            g.poly((p,q,sub(q,(0,0,.428)),sub(p,(0,0,.428))),HEWN,mul(Y,s))
    if g.near:
        # Preserve step height across the incline while merging the flat
        # eastern end into a single collision block.
        foot=np.linspace(start,18.,31)
        for x0,x1 in zip(foot,foot[1:]):
            x=(x0+x1)*.5
            z=spine(x)
            h=max(20.165,23.68-4.414*(abs(x)/18)**2.4)
            volume(g,x0,x1,-ROUTE_Y,ROUTE_Y,h,z)
        volume(g,18.,end,-ROUTE_Y,ROUTE_Y,SADDLE-.57,SADDLE)
        for j in range(11):
            a=-17.6+3.2*j
            b=a+3.2
            x=.5*(a+b)
            z=spine(x)-.267
            bottom=max(20.216,23.807-4.41*(abs(x)/18)**2.4)
            for s in BOTH:
                boundary=crown.ray(x,.5*(z+bottom),axis=1,side=s)
                if boundary is None:
                    continue
                edge=s*(abs(boundary)-.422)
                lo,hi=sorted((s*ROUTE_Y,edge))
                volume(g,a,b,lo,hi,bottom,z)


def pendant(g,p,mount):
    with g.frame(p):
        if g.near:
            g.cyl((0,0,.209),(0,0,mount+.112),.019,INK,5)
            g.cyl((0,0,mount-.112),(0,0,mount+.097),.118,DARK,8)
            g.revolved(ZERO,Z,[(-.246,.085),(-.203,.19),(-.162,.188),(.151,.181),(.163,.221),
                               (.208,.221),(.257,.137),(.259,.048)],
                       [BLUE,YELLOW,lamp('ffba61',7.716),DARK,ORANGE,PILOT,BLUE],9)
            for i in range(5):
                a=tau*i/5
                g.cyl((.202*cos(a),.202*sin(a),-.182),(.197*cos(a),.197*sin(a),.182),.013,INK,4)
        else:
            g.cyl((0,0,-.191),(0,0,.21),.18,WARM,5)


def grotto(g,land):
    """A former tourist walk, now serving as a sheltered supply cache."""
    if not g.mid:
        return
    last=None
    for p in LANTERNS:
        roof=land.ray(p[0],p[1],side=-1,limit=p[2]+.33)
        if roof is None:
            continue
        pendant(g,p,roof-p[2])
        a=add(p,(0,0,.711))
        if last and g.near:
            g.sag(last,a,.018,INK,.371,6,4)
        last=a
    if not g.near:
        return
    for s in BOTH:
        for i in range(16):
            seed=143+i+s*17
            x=-40.356+i*1.448+.407*noise(i,s,51)
            z=CAVE_FLOOR
            cy,r,h=cave(x)
            y=cy+s*(r-.491-.293*noise(seed))
            cache=min(math.hypot(x-u,y-v) for u,v,w in g.loot)
            radius=min(.252+.637*noise(i,s,3),cache-.821)
            if radius<.191:
                continue
            top=z+radius*(.458+1.439*noise(i,s,67))
            joint(g,x,y,z-.481,top,radius,(.117,.214*s),seed,wet=False,solid=radius>.555 and top>z+.43)
            if i in (0,1,13,14,15):
                scrub(g,(x+.083,y+.207*s,top-.125),.43+.263*noise(i,s,1),235+i+s,i%2==0,True)
    with g.frame((-41.105,-2.481,CAVE_FLOOR),yaw=-7):
        g.box((0,0,.968),(.138,.153,2.316),ASH,.021)
        g.box((-.097,0,1.716),(.127,1.356,.451),PILOT,.016)
        g.box((-.102,.116,1.334),(.113,1.144,.243),SAIL,.011)
        text(g,-.164,.128,1.718,'COVE',.227,WHITE,1.33,3.694,.946,.096)
        g.brand(-.165,-.451,1.718,.183,YELLOW)
        g.bolts(-.164,0,1.716,1.226,.347,.013)
        text(g,-.163,.118,1.33,'LOW TIDE',.099,IVORY,1.33,3.5,.871,.033)
    for s in BOTH:
        railing(g,[(-17.387,s*(1.428+.776*i),CAVE_FLOOR) for i in range(3)],True)
    # The old lookout has lost its centre rail to a wave.
    for s in BOTH:
        x=-17.39
        y=s*1.428
        z=CAVE_FLOOR+.773
        g.cable([(x,y,z),(x,y-s*.222,z-.161),(x,y-s*.271,z-.497)],.039,ROPES,5)
        g.cyl((x,y-s*.275,z-.516),(x,y-s*.275,z-.581),.063,YELLOW,6)


def bounce_light(g):
    """Bake the soft amber pools around the cave lamps into the stone material.

    The sources move and disappear with the same destructible mesh. They add
    no runtime lights, shadow maps or additional material slots.
    """
    verts=g.current.vertex
    rows=np.asarray(verts)
    x,y,z=rows[:,:3].T
    useful=(x<-16.612)&(abs(y)<5.671)&(z>2.104)&(z<10.776)&(rows[:,11]==6)
    subset=rows[useful]
    light=np.zeros(len(subset))
    for p in LANTERNS:
        d=np.asarray(p)-subset[:,:3]
        r=np.linalg.norm(d,axis=1)
        facing=np.maximum(0,(subset[:,3:6]*d).sum(axis=1)/np.maximum(.05,r))
        light+=np.clip(1.-r/5.817,0.,1.)**2*(.271+.871*facing)
    for k,t in zip(np.flatnonzero(useful),light):
        if t<.009:
            continue
        v=verts[k]
        tone=(byte(v[12]*(1.+t*1.397)),byte(v[13]*(1.+t*.631)),byte(v[14]*(1.-t*.093)))
        verts[k]=(*v[:10],min(.952,t*1.493),v[11],*tone,255)


def pennant(g,x,y,h):
    """Salt-bleached trail pennants caught in the trade wind."""
    at=spine(x)
    with g.frame((x,y,at),yaw=27):
        g.cyl((0,0,-.454),(0,0,h),.064,SAIL,7 if g.near else 5,.052)
        if g.near:
            g.solid((0,0,h*.5),(.108,.113,h))
            for z,m in ((h-.114,ROPES),(h-.733,ROPES),(.563,TIDE),(.411,YELLOW)):
                g.cyl((0,0,z),(0,0,z+.102),.073,m,7)
        n=8 if g.near else 4 if g.mid else 2
        cloth=[fabric(c) for c in ('145c60','e8d0a4','c95529')]
        for i,col in enumerate(cloth):
            def stitch(t):
                length=(1.74,1.633,1.87)[i]
                u=.106+length*t
                v=.177*sin(t*7.933)+.123*t*sin(12.4*t+.276*i)
                w=h-.064-.203*i-.183*t+.039*sin(5.18*t+i*.623)
                height=.186*(1.-t*.721)
                return (u,v,w),(u,v+.031,w-height)
            for j in range(n):
                a,b=stitch(j/n)
                c,d=stitch((j+1)/n)
                for p in ((a,b,d),(a,d,c)):
                    g.poly(p,col,Y)
                    g.poly(p,col.tint(.917),NY)


def trail(g):
    pennant(g,3.126,1.779,2.946)
    pennant(g,27.113,-1.774,3.254)
    if not g.near:
        return
    for k in range(63):
        x=-17.167+48.316*noise(k,701)
        y=(1 if noise(k,138)<.5 else -1)*(.927+.717*noise(k,512))
        p=(x,y,spine(x)-.037)
        r=.082+.165*noise(k,529)**3
        pebble(g,p,r,.069+.421*r,k)
    # Bunches of beach rye colonising the margins of the track.
    for i in range(67):
        x=-17.211+48.453*noise(i,833)
        s=1 if noise(i,352)>.5 else -1
        y=s*(1.422+.417*noise(i,144))
        h=.193+.297*noise(i,73)
        for j in range(5):
            p=(x+.144*cos(i+j),y+.128*sin(j),spine(x)-.122)
            d=(cos(i+2.44*j),sin(i+2.44*j),0)
            wide=mul(cross(d,Z),.073)
            mid=add(add(p,mul(d,.093)),mul(Z,h*.761))
            end=add(add(p,mul(d,.336*noise(i,j))),mul(Z,h*(.78+.633*noise(j,i,3))))
            m=timber(('63742e','91863c','849c42','77813d','989d49')[j])
            l,r=add(mid,wide),sub(mid,wide)
            for tri in ((p,r,l),(l,r,end)):
                g.poly(tri,m,Z,tints=(.843,1.041,1.145))
                g.poly(tri,m.tint(.816),NZ)


def arch(g):
    g.part('base','base')
    land=Cliff(g,LAND)
    sea=Cliff(g,SEA)
    cave_surface(g,land)
    east_mass(g,sea)
    faults(g)
    stairway(g)
    foot_cover(g,land,sea)
    grotto(g,land)
    bounce_light(g)
    g.part('crown','roof')
    crown=Cliff(g,LINK)
    ridge(g,crown)
    crown_cover(g,crown)
    trail(g)
