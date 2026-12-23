"""Low-floor island service bus. Regional route boards and freight lockers."""
from civic_heavy import *

HANDRAIL=paint('b9a159',.57,.21,0,.81)
PAX=paint('415052',.83,.07,0,.83,'cloth')
PAX_BACK=paint('344346',.84,.11,0,.84)
STRIP=paint('a39b85',.62,.21,0,.71)
READER=paint('376975',.44,.19,0,.63)

def destination(c):
    return (WHITE.uv('terminus'+str(c.variant%3)).m(glow=.083,rough=.41,detail=.24) if not c.burnt else GRILLE)

def bus_front(c,h):
    n=X
    screen=lambda u,t:h.face(1,u,t,0.)
    raised=lambda u,t:h.face(1,u,t,1.58)
    pane(c,screen,X,CRACKED if c.hurt else WINDOW,GASKET,c.burnt,(.037,.963,.027,.743))
    # Backlit destination board above the curved glass.
    patch(raised,grid(.17,.83,9 if c.full else 4),[.759,.846,.958],destination(c),X,
          lambda u,t:(1.-(u-.17)/.66,1.-(t-.759)/.199))
    patch(raised,grid(.0,1.,10 if c.full else 5),[.974,1.],c.paint,X)
    front_strip(c,1,-1.,1.,.809,1.,GASKET,1.01,12)
    front_strip(c,1,-1.,1.,.481,.519,c.trim,1.54,12)
    front_strip(c,1,-.948,.948,.076,.087,SKIRT,2.1,10)
    if c.full:
        if not c.burnt:
            F=lambda u,t:raised(u,t)+X*2.83
            # Pantograph arms, with the blades nearly upright when parked.
            for u in (.186,.624):
                a=F(u,.029);b=F(u+.172,.236)
                bar(a,b,1.87,1.47,SKIRT)
                bar(a+Y*6,b+Y*4,1.53,1.22,PLASTIC)
                seam([F(u+.152,.081),b,F(u+.201,.486)],1.9,OBSIDIAN)
                cylinder(a-X*2.,a+X*1.41,2.63,SKIRT,8)
            permit=raised(.884,.091)
            label(permit,-Y*10,Z*10,'permit',WHITE*.87,n=X)
            v=raised(.15,.128)
            label(v,-Y*25,Z*12.7,'park',WHITE*.74,n=X)
        # Heater duct at the foot of the screen and service release catches.
        for s in S:
            f=lambda u,t:c.front(1,u*s,t,1.96)
            louver(c,f,X,.601,.925,.681,.763,3)
            q=f(.686,.823)
            box(q,(3.8,17.4,4.4),ROUGH,.79)
            patch(raised,[.5+s*.378,.5+s*.439],[.922,.948],GLOWWHITE,X)
        badge(c.front(1,0.,.656,2.15),X,12.41)
        front_strip(c,1,-.61,.61,.535,.559,ALLOY,1.36,8)
    truck_lamps(c,c.trim)
    for s in S:
        point=h.side(s,c.x-42,.778,1.86)
        bus_mirror(c,point,s,1.06 if s>0 else 1.)
def bus_tail(c,h):
    end=lambda u,t:h.face(-1,u,t)
    elevated=lambda u,t:h.face(-1,u,t,1.48)
    base=lambda u,t:c.front(-1,u,t,1.78)
    gone=c.hurt
    pane(c,end,-X,TINT,c.paint,gone,(.121,.879,.173,.751))
    patch(elevated,grid(.314,.686,5 if c.full else 2),[.789,.942],destination(c),-X)
    patch(elevated,grid(.126,.874,7),[.077,.141],c.trim,-X)
    bumper(c,-1,.026,.32,c.trim,end=31,depth=4.8)
    louver(c,base,-X,-.582,.582,.477,.913,8)
    reg(c.plate,c.front(-1,0.,.244,6.51),-X,full=c.full)
    for s in S:
        f=lambda u,t:base(u*s,t)
        shape=bevel_outline(.729,.918,.303,.979,.022,.041)
        stamp_panel(f,shape,-X,OBSIDIAN,SKIRT,.084)
        for i,col in enumerate((GLOWTAIL,GLOWWHITE,GLOWAMBER,GLOWTAIL)):
            p=f(.833,.428+i*.141)-X*1.2
            if c.full:
                cylinder(p+X*2,p-X*.5,6.5,PLASTIC,11)
                disk(p-X*.62,-X,5.7,col if not c.burnt else ROUGH,11,ref=Y)
            else:disk(p,-X,5.8,col,7,ref=Y)
        p=elevated(.5+s*.403,.859)
        panel(p-X*1.1,Y*19.4,Z*6.8,GLOWTAIL,-X)
        if c.full:
            seam([f(*q) for q in ((.629,.947),(.631,.532),(.564,.389),(.0,.389))],1.26,OBSIDIAN,-X)
            panel(f(.757,.194)-X*4,Y*21,Z*6,GLOWTAIL,-X)
            for x in (.238,.53):
                box(f(x,.961),(3.8,13.2,4.1),SKIRT,.69)
            for z in (.261,.39,.513,.647):
                patch(elevated,[.5+s*.42,.5+s*.481],[z,z+.024],SKIRT,-X)
    if c.full:
        p=c.front(-1,-.518,.045,4.7)
        cylinder(p+X*14,p,6.3,ROUGH,11)
        disk(p-X*.31,-X,5.4,OBSIDIAN,11,ref=Y)
        panel(elevated(.18,.826),Y*27,Z*15,WHITE.uv('park'),-X)
        badge(elevated(.5,.103),-X,8.2)

def bus_door(c,h,s,a,b):
    # A two-leaf glazed door, compressed rubber seal and step sill.
    n=Y*s
    m=(a+b)*.5
    def where(x,f,d=.0):
        if f<=0:return c.sidepoint(x,1.+f,s,d)
        return h.side(s,x,f,d)
    xs=grid(a,b,6 if c.full else 3)
    patch(lambda u,t:where(u,t,1.67),xs,[-1.,-.51,-.14,.0],GASKET,n)
    patch(lambda u,t:where(u,t,.23),xs,[.781,.943,1.],GASKET,n)
    for j,(lo,hi) in enumerate(((a,m),(m,b))):
        fn=lambda u,t:where(mix(lo,hi,u),t*.795,2.83)
        out=c.burnt or (c.hurt and j==0)
        if c.full:pane(c,fn,n,CRACKED if c.hurt else WINDOW,PLASTIC,out,(.092,.908,.067,.944))
        else:
            def pane_colour(i,j):
                if not i==j==1:return GASKET
                return None if out else WINDOW
            patch(fn,[.0,.118,.879,1.],[.0,.057,.919,1.],pane_colour,n)
        patch(lambda x,t:where(x,t,2.58),[lo+4,hi-4],[-.836,-.092],(BLANK if c.hurt else WINDOW*.67),n)
        if c.full:
            for x in (lo+4,hi-4):
                seam([where(x,v,3.21) for v in (-.96,-.48,.0,.37,.756)],1.26,DARKSTEEL,n)
            p=where(lo+8.,-.542,3.)
            box(p,(2.3,4.,48),SKIRT,.57)
            panel(where(.5*(lo+hi),.21,3.73),X*11.7,Z*4.76,HIGHVIS,n)
    seam([where(m,q,3.31) for q in (-.93,.0,.43,.758)],3.3,OBSIDIAN,n)
    box(where(m,-.952,3.4),(b-a+6,10.6,6.7),SKIRT,1.81 if c.full else 0)
    if c.full:
        # External request button, rubbers and anti-slip edge.
        p=where(a+9,.087,4.1)
        cylinder(p-n,p+n*1.11,4.6,HANDRAIL,10)
        disk(p+n*1.23,n,2.67,OBSIDIAN,10,ref=X)
        panel(where(m,-.963,9.),X*(b-a-7),Z*2.67,HIGHVIS,n)
        for x in (a+1,b-1):
            box(where(x,.376,2.1),(3.,3.8,158.),OBSIDIAN,.63)

def bus_sides(c,h,s):
    n=Y*s
    # Nominal x stations of passenger windows, driver window and boarding doors.
    spans=[(-450,'end'),(-318,'glass'),(-193,'glass')]
    if s>0:spans+=[(-61,'door')]
    else:spans+=[(-61,'glass')]
    spans+=[(71,'glass'),(203,'glass'),(346,'glass'),(445,'door' if s>0 else 'driver'),(471,'end')]
    a=-c.x
    for i,(b,kind) in enumerate(spans):
        if kind=='end':h.close(s,a,b,c.paint)
        elif kind=='door':bus_door(c,h,s,a,b)
        else:
            missing=c.burnt or (c.hurt and ((i+(1 if s>0 else 0))%3==0))
            cracked=c.hurt and not missing and i%2==1
            color=CRACKED*.79 if cracked else (WINDOW*.84 if kind=='driver' else TINT)
            h.glass(s,a,b,color,missing)
            f=lambda x,t:h.side(s,x,t,1.31)
            if c.full:
                g=.564 if kind=='driver' else .602
                patch(f,[a+4,b-4],[g,g+.023],OBSIDIAN,n)
                patch(f,[.5*(a+b)-1.38,.5*(a+b)+1.38],[g,.738],SKIRT,n)
                patch(f,[a,a+3.1],[.036,.742],SKIRT,n)
                if i==4 and not c.burnt:
                    pos=f(b-18,.132)
                    panel(pos+n*.44,X*13,Z*5.7,REDSTRAP,n)
                if i==6 and s<0:panel(f(a+17,.114),X*s*16.7,Z*8.,WHITE.uv('park'),n)
        a=b
    h.ledge(s,.783,c.paint)
    door_segs=((-459,-197),(-56,342),(449,462)) if s>0 else ((-451,454),)
    for lo,hi in door_segs:
        xs=grid(lo,hi,max(2,int((hi-lo)/(48 if c.full else 93))))
        side=lambda x,t:c.sidepoint(x,t,s,1.94)
        patch(side,xs,[.813,.893],c.trim,n)
        patch(side,xs,[.925,1.],GASKET,n)
        if c.full:patch(side,xs,[.892,.909],ALLOY,n)
    if not c.burnt:
        f=lambda x,t:c.sidepoint(x,t,s,1.88)
        xs=grid(74.,161.,5 if c.full else 2)
        patch(f,xs,[.283,.537,.811],WHITE.uv('transit')*.91,n,
              lambda x,t:((x-74)/87 if s>0 else 1.-(x-74)/87,1.-(t-.283)/.528))
    # Rear engine bay, leading underfloor hatches and maintenance catches.
    service=lambda x,t:c.sidepoint(x,t,s,1.31)
    louver(c,service,n,-437,-338,.249,.794,7)
    for x in (-325.,-24.,232.,329.):
        strobe(c,service(x,.143 if x not in (-325.,329.) else .751),s)
    if c.full:
        for i,(lo,hi) in enumerate(((-424,-339),(-48,59),(64,165),(171,233))):
            points=bevel_outline(lo,hi,.126,.783,4.76,.054)
            seam([service(*q) for q in (*points,points[0])],.91,PLASTIC,n)
            if i!=0:
                x=.5*(lo+hi)
                p=service(x,.208)
                box(p,(14.1,3.1,4.72),SKIRT,.87)
                panel(p+n*1.63,X*9.5,Z*2.23,ALLOY,n)
        for x in c.axles:
            p=c.sidepoint(x-c.arch-7,.044,s,-18.)
            box(p+Z*(1 if c.burnt else -3),(3.,34.,32.),SKIRT,.53)
        if s==1:
            # Small side destination display and boarding camera.
            seq=grid(235.,325.,4)
            patch(lambda x,t:h.side(s,x,t,2.31),seq,[.539,.729],destination(c),n)
            box(h.side(s,368,.897,4.16),(20.,11.,6.31),PLASTIC,1.32)
        if c.variant==2:
            for i in range(6):
                p=service(17+4.3*i,.517+.041*i+.1*sin(i*3.13))
                angular_dark(p,n,rnd(1.62,2.63))
def bus_inside(c,h):
    if not c.hurt:return
    # Seats and rails remain visible through the broken windows.
    floor=64.
    panel((0,0,floor),X*925,Y*222,OBSIDIAN,Z)
    for s in S:
        p=V(0.,104.*s,95.)
        panel(p,X*887,Z*57,CAB,-Y*s)
        patch(lambda x,q:mix(V(c.reach(x),s*104.,123.),c.upper(x,s),q),grid(-447.,447.,15),[0.,1.],PANEL,Z)
        if c.full:
            bar((-433,s*46,226),(385,s*46,226),3,3,HANDRAIL)
            bar((-438,s*78,231),(376,s*78,231),4,5,ROUGH)
        for x in (-393,-316,-240,-165,-88,-11,66,143,220,297):
            if s>0 and -192.<x<-61.:continue
            if c.full:
                for q in (57.,92.):
                    p=V(x-19,s*q,121.)
                    with frame(p,Y,-11 if not c.burnt else -24+sin(x*.161+q)*18.):
                        box(O,(9.71,31.61,64.4),PAX_BACK)
                        panel((5.,0.,1.),Y*27.4,Z*60.,PAX,X)
                        box((3.,0.,33.),(8.,23.,6.1),PAX)
                box((x,s*74.,91.),(41.,66.3,10.),PAX)
                box((x,s*74.,75.),(18.,18.,22.),PLASTIC)
            else:box((x,s*74.,121.),(11.,66.,65.),PAX_BACK)
        for x in (-207.,-41.,185.,328.):
            box((x,s*46.,144.),(3.1,3.1,164.),HANDRAIL)
            if c.full:
                box((x,s*46.,124.),(5.3,5.3,14.),PLASTIC)
                bar((x,s*46,177),(x,s*109,177),2.6,2.6,HANDRAIL)
        if c.full:
            for x in (-133.,12.,94.,263.):
                p=V(x,46*s,226.)
                box(p-Z*8.6,(2.3,1.4,17.2),PANEL)
                torus(p-Z*18.4,Y,4.87,1.11,HANDRAIL,8,4,ref=X)
    box((-428,0,88),(59.,204.,73.),PANEL)
    box((408,-42,102),(59.,126.,61.),SKIRT,5.1 if c.full else 0)
    if c.full:
        seat(c,(353,-60,92),1.08)
        torus((385,-58,134),V(.51,0,-.863).unit(),20.,1.82,OBSIDIAN,12,5,ref=Y)
        cylinder((397,-58,111),(385,-58,134),4,PLASTIC,7)
        box((381,18,142),(19,14,24),READER,1.3)
    panel((444,0,97),Y*207,Z*61,SKIRT,-X)
def rooftop(c,h):
    # Axial condenser bank on a rolling plinth and opening roof vents.
    paintwork=c.paint if c.burnt else SHELTER
    box((-132.,0.,298.),(248.,161.,11.),SKIRT,4.6 if c.full else 0)
    box((-133.,0.,305.),(245.,159.,15.),paintwork,6.3 if c.full else 0)
    for x in (97.,289.,-363.):
        box((x,0.,298.),(72.,83.,8.),SKIRT,2.6 if c.full else 0)
        box((x,0.,302.),(70.,81.,5.4),paintwork,2.5 if c.full else 0)
    if c.full:
        for x in (-207.,-134.,-61.):
            p=V(x,0.,312.67)
            disk(p,Z,32.4,GRILLE,19,ref=X)
            torus(p+Z*.13,Z,31.67,1.42,ROUGH,16,5,ref=X)
            for j in range(5):
                a=V(cos(j*pi/5),sin(j*pi/5),0.)*31.
                bar(p-a+Z*.9,p+a+Z*.9,2.11,1.37,SKIRT)
            cylinder(p,p+Z*2.67,7.4,ROUGH,10)
        for s in S:
            panel((-132,s*79.61,305.8),X*211.,Z*7.,GRILLE,Y*s)
            for x in (-355.,57.,312.):
                bar((x-72,s*88.,296.),(x+58,s*88.,296.),4.6,3.6,DULL)
def bus(c):
    h=Upper(c,-c.x,289.6,19.7,7.71,6.43,5.43)
    h.crown(c.paint);bus_front(c,h);bus_tail(c,h)
    for s in S:bus_sides(c,h,s)
    bus_inside(c,h);rooftop(c,h)
