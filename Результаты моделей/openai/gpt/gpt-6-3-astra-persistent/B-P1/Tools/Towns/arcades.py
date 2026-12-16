"""Miraluz windbreaks, shutters and hanging linens. All curtains are modelled cloth."""
from deco import *
from hotel import LEVELS,PLANS,wing_edge


def cloth(g,pts,m,normal):
    for ids in ((0,1,2),(0,2,3)):
        tri=[pts[i] for i in ids]
        g.poly(tri,m,normal)
        g.poly([sub(p,mul(normal,.009)) for p in tri],m.tint(.931),mul(normal,-1))


def linen(g,x,y,z,w,h,seed=0.,draw=1.,support=None):
    """Pinned folds open towards the bottom and trail off in the sea breeze."""
    if not g.mid:
        return
    n,m=(16,8) if g.near else (6,3)
    def thread(i,j):
        u,t=i/n,j/m
        phase=6.6*pi*u+.392*sin(t*4.838+seed)+.32*sin(pi*t)
        hem=.051*sin(6.6*pi*u)+.014*sin(31.*u)
        gather=1.-.219*sin(t*pi)+.071*t
        billow=(.281+.137*sin(6.53*u+seed))*sin(2.058*t)
        a=x-(.066+.034*t)*sin(phase)-billow*draw
        b=y+(u-.5)*w*gather+(.071*t+.032*sin(3.*t))*cos(seed)
        c=z+h*(1.-t)+hem*t+.094*(u-.5)*t
        return (a,b,c)
    for i in range(n):
        for j in range(m):
            points=[thread(i,j),thread(i+1,j),thread(i+1,j+1),thread(i,j+1)]
            mat=(BEACH if j==m-1 else CREAM_FABRIC).vary(seed+i*.131,.046)
            cloth(g,points,mat,NX)
            if g.near and j in (3,m-1):
                # Woven bands follow the folds along the hem and at the tie.
                base=.517 if j==3 else .283
                span=.184 if j==3 else .112
                pts=[lerp(points[a],points[b],u) for a,b,u in
                     ((0,3,base),(1,2,base),(1,2,base+span),(0,3,base+span))]
                g.poly([sub(p,(.006,0,0)) for p in pts],BISQUE if j==3 else MINT,NX)
    g.cyl((x,y-.65*w,z+h+.027),(x,y+.65*w,z+h+.027),.033,BRASS,6)
    if support is not None:
        for side in BOTH:
            p=(x,y+.521*w*side,z+h+.027)
            g.cyl(p,(x,p[1],support),.022,GOLD,5)
    if g.near:
        for i in range(0,n+1,4):
            p=thread(i,0)
            g.cyl(p,(x,p[1],z+h+.036),.021,GOLD,5)


def striped_awning(g,x,y,z,width,depth,shade=RED_FABRIC):
    if not g.mid:
        return
    def point(t,u):
        return x-t*depth,y+width*u,z-.356*t-.147*sin(t*2.83)
    n=2*round(width/.681)+1
    for i in range(n):
        a,b=i/n-.5,(i+1)/n-.5
        col=(shade if i%2==0 else CREAM_FABRIC).vary(i,.094)
        segments=4 if g.near else 1
        for j in range(segments):
            lo,hi=j/segments,(j+1)/segments
            cloth(g,(point(lo,a),point(lo,b),point(hi,b),point(hi,a)),col,Z)
        u,v,w=point(1,a)
        p,q,r=point(1,b)
        corners=[(u,v,w),(p,q,r),(p,q,r-.124),(p,q-.067,r-.183),(u,v+.067,w-.183),(u,v,w-.124)]
        g.poly(corners,col,NX)
        if g.near:
            g.poly([add(a,(.009,0,0)) for a in corners],col.tint(.896),X)
    if g.near:
        for s in BOTH:
            v=s*.483
            tip=point(1,v)
            g.beam((x+.094,y+width*v,z-1.026),tip,.041,.039,BRASS)
        g.cyl(point(1,-.507),point(1,.507),.029,FINE_BRASS,7)


FINE_BRASS=paint('ad8c4f')
BISQUE=fabric('c2965d')


def vertical_ribs(g,x,y,z,width,h,m=LOTUS):
    g.box((x,y,z+h*.5),(.452,width,h),m,.077,solid=True)
    if not g.mid:
        return
    for i in (-1,0,1):
        v=y+i*width*.247
        length=h-.482-abs(i)*.461
        g.box((x-.243,v,z+h*.5),(.124,width*.159,length),SHELL,.023)
    g.box((x-.073,y,z+.237),(.536,width+.041,.477),DEEP_BLUE,.033)
    if g.near:
        g.box((x-.071,y,z+.466),(.557,width+.061,.059),BRASS)
        g.scuff(x-.229,y,z+h*.147,width*.731,h*.083,SAND,11,11)
        g.scuff(x-.228,y,z+h*.903,width*.798,h*.111,SALT,38,9)


def window_bay(g,k,s,front):
    """The broad opening between the porte-cochère and the curved salon."""
    front_x,back_x,_,_=PLANS[k]
    z=LEVELS[k]
    h=LEVELS[k+1]-z-.433
    inset=.614 if not k else 1.447 if k==1 else 1.601
    x=front_x+inset if front else back_x-inset
    door_y=9.536
    radius=1.725 if k==0 else 1.613
    # The rear windbreaks face inland.
    with g.frame((x,door_y,z),yaw=0 if front else 180):
        for j in BOTH:
            with mirror(g,j):
                span=(3.642 if (j>0)==front else 3.219)
                stepped_glass(g,line((0,radius),(0,span)),0,h,WINDOW if front else DARK_GLASS)
                vertical_ribs(g,-.012,radius+.217,0,.446,h,COTTA if k==1 else SALT)
                if k==0:
                    sconce(g,(-.318,radius+.217,1.752),.794)
                if k and g.mid and front:
                    linen(g,-.091,radius-.312,.369,.623,2.77,seed=j+s*k+2.37,
                          draw=1. if k==1 else .691,support=3.811)
        arch_spandrel(g,-.224,.226,0,2.537,h+.014,radius,MILK)
        if g.mid:
            g.box((-.261,0,h-.136),(.133,3.433,.236),MARQUETRY,.022)
            if g.near:
                for t in range(5):
                    w=(t-2)*.572
                    g.box((-.319,w,h-.136),(.049,.054,.269),GOLD)
            if front:
                hanging_lamp(g,(.191,0,3.63),.694,1.128)
                if k==1 or k==0 and s>0:
                    striped_awning(g,-.266,0,h-.16,3.786,1.237 if k else 1.759,
                                   RED_FABRIC if k else MINT)
            if not k and not front:
                # A rear loading entrance, clearly distinct from the grand lobby.
                g.box((-.362,0,3.215),(.153,2.637,.471),DEEP_BLUE,.022)
                with mirror(g,s):
                    text(g,-.449,0,3.205,'GARDEN',.212,SHELL,1.316,4.116,1.093)
    if front:
        vertical_ribs(g,x-.083,6.566,z,.629,h,COTTA if k!=1 else LOTUS)
        vertical_ribs(g,x-.031,12.784,z,.683,h,SALT)
    else:
        with g.frame((x,6.846,z),yaw=180):
            vertical_ribs(g,.026,0,0,.596,h,SAND)


def corner_panels(g,k):
    """Curved sunshade bands and raised piers on the ballroom glazing."""
    z=LEVELS[k]
    shift=.852 if k==0 else 1.67
    track=wing_edge(g,k,shift,13.253)
    glass=(WINDOW if k==0 else LAGOON if k==1 else DARK_GLASS)
    stepped_glass(g,track,z,3.956,glass,True,False)
    front,back,side,r=PLANS[k]
    if g.mid:
        ledge=offset(track,.117)
        ribbon(g,ledge,z+.184,z+.532,-.097,.132,LOTUS if k==1 else SHELL)
        ribbon(g,ledge,z+3.516,z+3.658,-.112,.307,SHELL)
        if g.near:
            for t in (3.104,3.278):
                ribbon(g,track,z+t,z+t+.047,.037,.21,IPE)
            salt_bloom(g,ledge,z+.184,z+.525,.132,k+71)
            salt_bloom(g,ledge,z+3.516,z+3.658,.307,k+119)
        # Thicker vertical mullions split the panes at either end of the curves.
        centres=((front+r,side-r),(back-r,side-r))
        for i,angle in ((0,pi),(0,pi*.708),(0,pi*.5),(1,pi*.5),(1,.269*pi),(1,0)):
            x,y=centres[i]
            p=(x+(r-shift)*cos(angle),y+(r-shift)*sin(angle),z)
            with g.frame(p,yaw=math.degrees(angle)+180):
                g.box((-.084,0,1.956),(.293,.292,3.921),SHELL,.049)
                if g.near:
                    g.box((-.237,0,1.891),(.041,.114,2.703),GOLD,.012)
        for i in (-1,0,1):
            x=(front+back)*.5+i*2.794
            with g.frame((x,side-shift,z),yaw=-90):
                if k==0:
                    g.box((-.136,0,1.944),(.327,.409,3.814),COTTA,.046)
                    sconce(g,(-.31,0,2.261),1.121)
                elif k==1:
                    striped_awning(g,-.132,0,3.459,2.734,1.371)
                elif g.near:
                    fluted(g,(-.127,0,1.785),.637,2.484,.107,IPE,.119)


def partition(g,k,s):
    """The guest corridor runs behind the open stairs. Keep the landings clear."""
    z=LEVELS[k]
    h=LEVELS[k+1]-z-.43
    front,back,side,r=PLANS[k]
    x0=front+(.852 if not k else 1.67)
    x1=back-(.852 if not k else 1.67)
    y=13.321
    with g.frame((0,y,z),yaw=90):
        g.box((.013,0,h*.5),(.219,11.529,h),SHELL if k else LOTUS,.021,grid=2.14,solid=True)
        for side in BOTH:
            # Door heads at the ends of the passage carry room numbers.
            extent=(-x0 if side>0 else x1)-.047
            q=(extent+5.734)*.5
            w=extent-5.734
            g.box((0,q*side,h-.61),(.237,w,1.231),SALT,.018,solid=True)
            if g.mid:
                g.box((-.134,q*side,h-.991),(.084,1.518,.291),MARQUETRY,.016)
                with mirror(g,s):
                    label=('LOUNGE' if side>0 else 'SALON') if not k else (
                        str(k+1)+'0'+str(1+int(side>0)+2*int(s>0)))
                    text(g,-.181,q*side*s,h-.989,label,.131,GOLD_GLOW,1.453,3.221,.971)
                g.box((.027,side*5.744,h*.5),(.307,.228,h-.026),MARQUETRY,.016)
        if g.mid:
            # Facing the stairs, a rhythmic band of inset clerestories.
            g.box((-.098,0,.631),(.138,11.489,1.271),SAND,.011)
            g.box((-.147,0,1.331),(.117,11.514,.076),MARQUETRY)
            for i in range(-2,3):
                v=i*2.198
                g.box((-.152,v,2.593),(.182,1.893,1.974),SALT,.069)
                g.sign(-.248,v,2.603,1.639,1.716,DARK_GLASS)
                if g.near:
                    for j in (-1,0,1):
                        g.box((-.259,v+j*.372,2.606),(.067,.043,1.731),GOLD)
                        g.box((-.256,v,2.968+j*.176),(.091,1.642,.044),MARQUETRY)
            for y in (-4.571,-2.241,0,2.241,4.571):
                g.box((.166,y,1.916),(.097,.109,3.797),MARQUETRY)
    if k:
        # A low transverse partition leaves a walkable corridor to both suites.
        end=PLANS[k][2]-1.683
        g.box((0,(15.717+end)*.5,z+1.984),(.195,end-15.717,3.945),
              LOTUS if k==1 else SALT,.033,grid=1.736,solid=True)
        if g.mid:
            for side in BOTH:
                with g.frame((.103*side,16.914,z+1.783),yaw=180 if side>0 else 0):
                    fluted(g,(-.017,0,0),1.767,3.543,.093,IPE,.131)


def arcade_side(g,k,s):
    window_bay(g,k,s,True)
    window_bay(g,k,s,False)
    corner_panels(g,k)
    partition(g,k,s)
    from suites import suite_art
    suite_art(g,k,s)


def facade(g,s,name):
    g.part(name+'_lobby','wall')
    with mirror(g,s):
        arcade_side(g,0,s)
    g.part(name+'_bay','wall')
    with mirror(g,s):
        arcade_side(g,1,s)
        arcade_side(g,2,s)
