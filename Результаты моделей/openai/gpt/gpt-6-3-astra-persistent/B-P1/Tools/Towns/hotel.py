"""The Miraluz Hotel. Three floors, a roof garden and two independent stairways.

The load-bearing frames and their curtain walls have stable indices. Upper
decks of one wing may fail without taking down the stairs on the opposite side.
"""
from deco import *

LEVELS=(FLOOR,4.57,8.97,13.37)
RISE=4.4
LANDINGS=(-7.36,7.46)
RUN=11.
COUNT=20
TREAD=RUN/COUNT
STEP=RISE/COUNT
CENTRE=6.30
INNER=7.90
OUTER=11.10
BAY=12.70
HALF=RUN/2
NAOS=4.105
OCULUS=(-2.418,1.682)
PLANS=[(-10.913,10.169,20.511,5.398),(-10.817,10.196,20.486,5.337),
       (-10.392,9.941,19.982,5.123),(-9.929,9.631,19.396,4.769)]
PARTS=('base','arcade','sky','west','west_upper','east','east_upper',
       'entry','rear','crown','west_lobby','west_bay','east_lobby','east_bay')


def wing_edge(g,k,inset=0.,start=CENTRE,arcs=None):
    """Clockwise from the sea, around both rounded corners to the rear gallery."""
    x0,x1,y,r=PLANS[k]
    front=(x0+r,y-r)
    rear=(x1-r,y-r)
    n=arcs or (10 if g.near else 7 if g.mid else 4)
    a=circular(*front,r-inset,pi,.5*pi,n)
    b=circular(*rear,r-inset,.5*pi,0,n)
    return [(x0+inset,start,-1.,0.)]+a+b+[(x1-inset,start,1.,0.)]


def trim_deck(g,track,k):
    z=LEVELS[k]
    if k==0:
        edge(g,track,-1.69,z,0,CONCRETE)
        if g.mid:
            edge(g,track,-.373,z,.014,COTTA)
        return
    if not g.mid:
        edge(g,track,z-.472,z,0,SHELL)
        return
    edge(g,track,z-.449,z,0,SALT)
    ribbon(g,track,z-.29,z+.003,-.017,.127,SHELL)
    if g.near:
        # Parallel projecting bands pick out the balcony line at grazing angles.
        ribbon(g,track,z-.433,z-.361,-.028,.051,COTTA)
        edge(g,track,z-.138,z-.083,.131,LOTUS)
        edge(g,track,z-.348,z-.325,.007,BRASS)
        salt_bloom(g,track,z-.285,z-.145,.127,k+3)


def slab_panel(g,x0,x1,y0,y1,k,cap=()):
    z=LEVELS[k]
    low=z-.449 if k else -1.69
    material=MARBLE if k==0 else SAND if k==3 else SALT
    volume(g,x0,x1,y0,y1,low,z)
    x,y=(x0+x1)*.5,(y0+y1)*.5
    u,v=x1-x0,y1-y0
    g.face((x,y,z),(u,0,0),(0,v,0),material,Z,grid=2.172)
    g.face((x,y,low),(u,0,0),(0,v,0),SHELL,NZ,grid=2.7)
    for normal in cap:
        h=(z+low)*.5
        a,b=x+(u*.5-.004)*normal[0],y+(v*.5-.004)*normal[1]
        g.face((a,b,h),(u*normal[1],v*normal[0],0),(0,0,z-low),SALT,normal)


def skylight(g,k):
    """A circular opening through both upper decks above the open lobby."""
    x,r=OCULUS
    z=LEVELS[k]
    low=z-.449
    front,back,_,_=PLANS[k]
    slab_panel(g,front,x-r,-CENTRE,CENTRE,k,(Y,NY))
    slab_panel(g,x+r,back,-CENTRE,CENTRE,k,(Y,NY))
    n=8 if g.near else 5 if g.mid else 3
    shade=SALT if k==2 else SAND
    for s in BOTH:
        with mirror(g,s):
            slab_panel(g,x-r,x+r,r,CENTRE,k,(Y,))
    for q in range(4):
        track=circular(x,0,r,pi*.5*q,pi*.5*(q+1),n)
        corner=(x+r*(1 if q in (0,3) else -1),r*(1 if q<2 else -1))
        for a,b in zip(track,track[1:]):
            uv=[a[:2],b[:2],corner]
            g.poly([(u,v,z) for u,v in uv],shade,Z,uv)
            g.poly([(u,v,low) for u,v in uv],SHELL,NZ,uv)
    if g.near:
        for s in BOTH:
            with mirror(g,s):
                for i in range(1,5):
                    y0,y1=r*i/5,r*(i+1)/5
                    dx=r*sqrt(1.-((i+.53)/5)**2)
                    for a,b in ((x-r,x-dx),(x+dx,x+r)):
                        volume(g,a,b,y0,y1,low,z)
    rim=circular(x,0,r,0,tau,4*n)
    edge(g,rim,low,z,.0,LOTUS,True)
    guard(g,circular(x,0,r+.119,0,tau,4*n),z,1)
    if g.mid:
        ribbon(g,rim,low-.161,low+.031,-.072,.203,SHELL)
        ribbon(g,rim,low-.217,low-.154,-.027,.158,GOLD_GLOW)


def central_floor(g,k):
    front,back,_,_=PLANS[k]
    if k==1:
        slab_panel(g,front,-HALF,-CENTRE,CENTRE,k,(Y,NY,X))
        slab_panel(g,HALF,back,-CENTRE,CENTRE,k,(Y,NY,NX))
        for s in BOTH:
            with mirror(g,s):
                slab_panel(g,-HALF,HALF,NAOS,CENTRE,k,(Y,NY))
                guard(g,line((-HALF,NAOS+.087),(HALF,NAOS+.087)),LEVELS[k],0)
                guard(g,line((-HALF+.043,CENTRE-.134),(HALF-.043,CENTRE-.134)),LEVELS[k],2)
        for x in (-HALF-.087,HALF+.087):
            guard(g,line((x,-NAOS+.059),(x,NAOS-.059)),LEVELS[k],0)
    elif k>=2:
        skylight(g,k)
    else:
        slab_panel(g,front,back,-CENTRE,CENTRE,k,(Y,NY))
    trim_deck(g,line((front,-CENTRE),(front,CENTRE)),k)
    trim_deck(g,line((back,CENTRE),(back,-CENTRE)),k)
    if k==0:
        tile_marks(g,front,back,-CENTRE,CENTRE,.17,1.083)
    else:
        z=LEVELS[k]
        guard(g,line((front+.177,-CENTRE),(front+.177,CENTRE)),z,style=1 if k==2 else 2)
        guard(g,line((back-.176,CENTRE),(back-.176,-CENTRE)),z,style=0)
        if k==3:
            for s in BOTH:
                with mirror(g,s):
                    guard(g,line((-HALF+.032,CENTRE-.143),(HALF+.032,CENTRE-.143)),z,2)
                    tile_marks(g,-5.51,5.51,1.946,5.924,z,1.264)
        if g.near:
            for x in (front+.553,back-.541):
                g.face((x,0,z+.006),(.168,0,0),(0,12.58,0),ROSE,Z)


def wing_floor(g,k):
    """Plate with a rectangular stair cut and two circular outer corners."""
    front,back,side,r=PLANS[k]
    z=LEVELS[k]
    low=z-.449 if k else -1.69
    side0=side-r
    color=MARBLE if k==0 else SAND if k==3 else SALT
    if k==0:
        slab_panel(g,front,back,CENTRE,side0,k,(NY,))
    else:
        cut=BAY if k<3 else 9.5
        slab_panel(g,front,-HALF,CENTRE,cut,k,(NY,X))
        slab_panel(g,HALF,back,CENTRE,cut,k,(NY,NX))
        slab_panel(g,front,back,cut,side0,k)
        g.face((0,cut,(z+low)*.5),(RUN,0,0),(0,0,z-low),SALT,NY)
        if k==3:
            guard(g,line((-HALF,9.617),(HALF,9.617)),z,2)
        else:
            guard(g,line((-HALF,BAY+.123),(HALF,BAY+.123)),z,2)
    boundary=wing_edge(g,k)
    n=(len(boundary)-4)//2
    for i in range(n):
        p,q=boundary[1+i],boundary[2+i]
        u,v=boundary[-2-i],boundary[-3-i]
        a,b=station(p,z),station(q,z)
        c,d=station(v,z),station(u,z)
        # Three strips keep the interior bright and distribute contact shadows.
        cuts=(0.,.271,.53,.769,1.) if g.near else (0.,1.)
        for t0,t1 in zip(cuts,cuts[1:]):
            pts=(lerp(a,d,t0),lerp(b,c,t0),lerp(b,c,t1),lerp(a,d,t1))
            uv=[v[:2] for v in pts]
            g.poly(pts,color,Z,uv)
            g.poly([(x,y,low) for x,y,z in pts],SHELL,NZ,uv)
    for i in range(6):
        a,b=.5*pi*i/6,.5*pi*(i+1)/6
        dx=r*(1.-cos(.5*(a+b)))
        volume(g,front+dx,back-dx,side0+r*sin(a),side0+r*sin(b),low,z)
    trim_deck(g,boundary,k)
    if k>0:
        guard(g,wing_edge(g,k,.173,CENTRE+.126),z,1 if k==2 else 0 if k==1 else 2)
    if g.near:
        tile_marks(g,-4.931,4.931,13.368,side-.381,z,1.023)
        for x in (front+.553,back-.541):
            g.face((x,(side0+CENTRE)*.5,z+.006),(.168,0,0),(0,side0-CENTRE,0),ROSE,Z)
        for x in (-5.346,5.346):
            for y in (CENTRE+.403,BAY-.349):
                g.face((x+.073*(1 if x>0 else -1),y,z+.005),(.104,0,0),(0,.642,0),BRASS,Z)


def directory(g,k,side):
    """An enamel index for each gallery, facing its stair approach."""
    if not g.mid:
        return
    x,y=(6.037,13.212) if k==1 else (-6.042,6.742)
    with g.frame((x,y,LEVELS[k]+1.842),yaw=180 if k==1 else 0):
        g.box((-.289,0,0),(.127,1.012,.639),BRASS,.028,solid=True)
        g.box((-.35,0,0),(.059,.964,.596),DEEP_BLUE,.021)
        if g.near:
            with mirror(g,side):
                label=['TERRACE','SUITES','ROOF'][k]
                text(g,-.387,0,-.116,label,.124,PALE_GLOW,1.289,3.664,1.0)
                text(g,-.388,.101,.116,str(k+2),.163,GOLD_GLOW,1.531,3.071)
                with g.frame((-.388,-.098,.116),roll=90):
                    arrow(g,0,0,0,.187,.136,GOLD_GLOW)
                for s in BOTH:
                    g.sign(-.391,s*.312,.101,.173,.013,BRASS)
                    for j in BOTH:
                        g.sign(-.391,s*.423,j*.226,.027,.027,GOLD)


def flight(g,k,side):
    """A full-width stair, supported on one frame with the landing it reaches."""
    direction=-1 if k==1 else 1
    cy=OUTER if k==1 else INNER
    z0=LEVELS[k]
    x0=-direction*HALF
    z1=LEVELS[k+1]
    y0,y1=cy-1.6,cy+1.6
    directory(g,k,side)
    def point(t,y=cy,h=0.):
        return x0+t*direction*RUN,y,z0+t*RISE+h
    for i in range(COUNT):
        xa,xb=x0+i*direction*TREAD,x0+(i+1)*direction*TREAD
        x=(xa+xb)*.5
        low=z0+STEP*i
        high=low+STEP
        volume(g,min(xa,xb),max(xa,xb),y0,y1,FLOOR if k==0 else low-.276,high)
        if g.mid:
            p=(x,cy,high)
            g.face(p,(TREAD,0,0),(0,3.2,0),MARBLE.vary(i+k*21,.071),Z)
            g.face((xa,cy,(high+low)*.5),(0,3.2,0),(0,0,STEP),LOTUS,mul(X,-direction))
            if g.near:
                g.face((xa+direction*.069,cy,high+.003),(.067,0,0),(0,2.978,0),SAND,Z)
                g.face((xa-.003*direction,cy,high-.037),(0,3.198,0),(0,0,.068),BRASS.tint(.894),mul(X,-direction))
                g.face((xa+direction*.125,cy,high+.005),(.017,0,0),(0,2.953,0),SOAPSTONE,Z)
                if i%4==0:
                    g.face((xa-.003*direction,cy,high-.117),(0,.573,0),(0,0,.019),PALE_GLOW,mul(X,-direction))
                for s in BOTH:
                    if not i%2:
                        g.face((xa-.005*direction,cy+s*1.193,high-.089),(0,.273,0),(0,0,.031),
                               GOLD_GLOW,mul(X,-direction))
            for s in BOTH:
                y=cy+1.6*s
                g.poly(((xa,y,low),(xa,y,high),(xb,y,high)),COTTA,mul(Y,s))
    if not g.mid:
        g.face((0,cy,z0+RISE*.5+.103),(direction*RUN,0,RISE),(0,3.2,0),MARBLE,Z)
    if k>0:
        g.face((0,cy,z0+RISE*.5-.338),(direction*RUN,0,RISE),(0,3.2,0),SALT,NZ)
        g.face((-x0,cy,z1-.167),(0,3.2,0),(0,0,.339),SALT,mul(X,direction))
    for s in BOTH:
        y=cy+s*1.6
        p,q=point(0,y),point(1,y)
        if k==0:
            g.poly((p,q,(q[0],y,z0)),SHELL,mul(Y,s))
        else:
            g.poly((p,q,sub(q,(0,0,.339)),sub(p,(0,0,.339))),SHELL,mul(Y,s))
        v=cy+s*1.489
        if k==1 and s<0:
            v+=.044
        g.beam(point(0,v,.176),point(1,v,.176),.179,.341,LOTUS)
        g.beam(point(0,v,1.134),point(1,v,1.134),.119,.09,WALNUT,.013)
        for i in range(5):
            p=point((i+.5)/5,v,.951)
            if g.near:
                g.solid(p,(RUN/5,.141,1.977))
        if g.mid:
            g.beam(point(0,v,.41),point(1,v,.41),.076,.054,BRASS)
            for i in range(COUNT+1):
                u=i/COUNT
                h=.061 if i%4 else .132
                if g.near or i%4==0:
                    g.box(point(u,v,.714),(h,h,.791),BRASS if i%4 else LOUVRE,skip=(Z,NZ))
                if g.near and i%4==0:
                    g.box(point(u,v,1.083),(.156,.146,.094),GOLD)
            if g.near:
                for t in (.826,.951):
                    g.beam(point(0,v,t),point(1,v,t),.033,.031,BRASS)
    if not k:
        g.face((-x0,cy,z0+RISE*.5),(0,3.2,0),(0,0,RISE),COTTA,X,grid=1.47)
        if g.mid:
            with g.frame((-x0,cy,z0),yaw=180):
                g.box((-.052,0,1.82),(.091,2.934,3.444),SUNWOOD,.019)
                fluted(g,(-.119,0,1.839),2.743,3.246,.073,WALNUT,.129)
                shell_mark(g,-.181,0,1.968,.934,GOLD)


def columns(g,k):
    z,top=LEVELS[k],LEVELS[k+1]-.439
    for x in (-6.042,6.037):
        pillar(g,x,6.742,z,top,.251,k==0,True)
        pillar(g,x,13.212,z,top,.246,False,True)
        pillar(g,x,16.572,z,top,.248,k==0)
    for x in (-8.729,8.528):
        pillar(g,x,12.257,z,top,.189,False)
        pillar(g,x,8.043,z,top,.191,False)


def base(g):
    g.part('base','base')
    from atrium import lobby
    from suites import salon
    central_floor(g,0)
    lobby(g)
    from gardens import urn
    for s in BOTH:
        urn(g,(-10.931,5.114*s,-.021),341+s,1.53,.39)
        urn(g,(5.266,2.716*s,FLOOR),350+s,1.419,.387)
    for s in BOTH:
        with mirror(g,s):
            wing_floor(g,0)
            salon(g,s)
            g.spot((1.732,15.77,FLOOR+.017))
    for x,y in ((-3.817,2.568),(2.918,-2.573)):
        g.spot((x,y,FLOOR+.017))


def arcade(g):
    g.part('arcade','roof')
    from suites import promenade
    central_floor(g,1)
    promenade(g)
    from gardens import window_box
    window_box(g,(-10.928,-3.261,5.426),2.167,49)
    window_box(g,(-10.928,4.117,5.426),1.893,126)
    g.spot((-7.318,-2.713,LEVELS[1]+.017))
    g.spot((7.023,2.571,LEVELS[1]+.017))
    for s in BOTH:
        with mirror(g,s):
            for x in (-6.113,5.981):
                pillar(g,x,4.832,FLOOR,LEVELS[1]-.443,.311,True)
                pillar(g,x,4.832,LEVELS[1],LEVELS[2]-.447,.261,False,True)


def sky(g):
    g.part('sky','roof')
    central_floor(g,2)
    central_floor(g,3)
    from atrium import chandelier
    chandelier(g)
    from suites import sky_lounge,roof_core
    sky_lounge(g)
    roof_core(g)
    g.spot((-3.777,2.481,LEVELS[2]+.017))
    g.spot((3.811,-2.682,LEVELS[2]+.017))
    g.spot((-2.163,-3.472,LEVELS[3]+.017))
    g.spot((3.218,3.186,LEVELS[3]+.017))
    for s in BOTH:
        with mirror(g,s):
            for x in (-6.115,5.973):
                pillar(g,x,4.832,LEVELS[2],LEVELS[3]-.443,.249)
            guard(g,line((-HALF+.009,CENTRE-.112),(HALF-.006,CENTRE-.112)),LEVELS[2],2)


def wing(g,s,name):
    from suites import suite,roof_garden
    g.part(name,'roof')
    with mirror(g,s):
        wing_floor(g,1)
        columns(g,0)
        flight(g,0,s)
        trailing(g,1,s)
        suite(g,1,s)
        g.spot((1.043,15.733,LEVELS[1]+.017))
    g.part(name+'_upper','roof')
    with mirror(g,s):
        for k in (1,2):
            wing_floor(g,k+1)
            columns(g,k)
            flight(g,k,s)
            trailing(g,k+1,s)
        suite(g,2,s)
        roof_garden(g,s)
        g.spot((-1.764,15.298,LEVELS[2]+.017))
        g.spot((1.412,14.216,LEVELS[3]+.017))


def trailing(g,k,s):
    from gardens import window_box
    z=LEVELS[k]
    front,back,_,_=PLANS[k]
    for y,width,seed in ((3.689,1.847,47),(6.818,1.757,61),(12.687,2.214,157)):
        if y<CENTRE or (k==2 and y>10 and s>0):
            continue
        if k==1 and y<8 and s>0:
            continue
        window_box(g,(front-.116,y,z+.889),width,seed+s*9+k*73)
    with g.frame((back+.083,8.116 if k!=3 else 13.103,z+.911),yaw=180):
        window_box(g,ZERO,1.933,237+k+s*7)


def hotel(g):
    base(g)
    arcade(g)
    sky(g)
    for s,name in ((-1,'west'),(1,'east')):
        wing(g,s,name)
    from marquee import front
    from arcades import facade
    front(g)
    for s,name in ((-1,'west'),(1,'east')):
        facade(g,s,name)
    from atrium import interior_response
    interior_response(g)
    assert [g.name+'_'+s for s in PARTS]==[p.name for p in g.pieces]
