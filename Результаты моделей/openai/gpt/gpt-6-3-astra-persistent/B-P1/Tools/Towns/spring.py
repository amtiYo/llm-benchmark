"""Surface grille over the open spring in The Works cooling chimney."""
from volta import *


def boiling(g):
    """Layered natural-colour hot spots, warm towards the centre of the well."""
    count=choose(g,40,18,10)
    bottom=.026
    cylinder(g,0,0,-.331,bottom,3.376,DUSK,count)
    colors=(HEAT,TOPAZ,LAVA,TOPAZ,FIRE,LAVA)
    radial=(0.,.476,1.016,1.536,2.079,2.56,3.117)
    if not g.near:
        annulus(g,0,0,bottom+.006,.019,3.139,TOPAZ,count)
        return
    for i in range(count):
        a,b=i*tau/count,(i+1)*tau/count
        for j,(u,v) in enumerate(zip(radial,radial[1:])):
            z=bottom+.004
            pts=[polar(v,a,z),polar(v,b,z),polar(u,b,z)]
            if u:
                pts.append(polar(u,a,z))
            tones=[.861+.195*noise(*p) for p in pts]
            g.poly(pts,colors[j].glow(colors[j].light*(.681+.311*noise(i,j))),Z,
                   uv=[q[:2] for q in pts],tints=tones)
    for i in range(13):
        a=tau*noise(i,571)
        r=.45+1.896*noise(i,104)
        p=polar(r,a,.033)
        w=.019+.094*noise(i,743)
        annulus(g,*p,w*.716,w,HEAT,9)


def intake(g):
    """Splayed guard ribs expose a pool of steam-lit brine below the mesh."""
    count=choose(g,36,18,12)
    if not g.mid:
        for j in range(12):
            a=j*tau/12
            g.face(polar(1.619,a,.155),polar(2.56,a),polar(.176,a+.5*pi),DUSK,Z)
        annulus(g,0,0,.161,.622,.772,CAST,12)
        return
    # Light comes through the open strips between the spiral guard ribs.
    inner,outer=.777,2.742
    t1=.118
    for i in range(count):
        a=i*tau/count
        sector_angle=tau/count
        p=polar(inner,a,.143)
        q=polar(outer,a+t1,.155)
        thick=choose(g,.041,.092,.146)
        g.beam(p,q,thick,.042,CAST if i%3 else LAMINA)
        if g.near:
            for j in range(2):
                v0=a+(j+1)*sector_angle/3.
                p1=polar(inner,v0,.112)
                q1=polar(outer,v0+t1,.117)
                across=mul(unit(cross(sub(q1,p1),Z)),.013)
                g.poly([sub(p1,across),sub(q1,across),add(q1,across),add(p1,across)],DUSK,Z)
            if i%3==0:
                g.beam(add(p,(0,0,.027)),add(q,(0,0,.024)),.046,.01,MARKER)
    for j in range(choose(g,6,3,1)):
        r=1.054+j*(.291 if g.near else .539)
        n=48 if g.near else count
        track=circular(0.,0.,r,.0,tau,n)
        if g.near:
            annulus(g,0,0,.139,r-.016,r+.016,CAST,n)
            edge(g,track,.111,.14,.016,CAST)
        else:
            annulus(g,0,0,.137,r-.031,r+.031,DUSK,n)
    for r0,r1 in ((.681,.794),(2.704,2.851)):
        n=choose(g,48,24,12)
        sector(g,r0,r1,.029,.167,0.,tau,DUSK,n,top=INSULATION)
        if g.mid:
            decal_ring(g,(r0+r1)*.5,0,tau,.169,.028,BRINE,n)
    if g.mid:
        for i in range(12):
            t=tau*i/12
            g.beam(polar(.156,t,.156),polar(.749,t,.156),.049,.031,LAMINA)
            if g.near:
                p=polar(.744,t,.166)
                g.cyl(p,add(p,(0,0,.021)),.033,STEEL,6,smooth=False)
        sector(g,.221,.313,.051,.172,0,tau,IRON,18 if g.near else 9)
        cylinder(g,0,0,.093,.147,.219,HEAT,16 if g.near else 8)


def arrows(g):
    """A repeating inlaid chevron points inward from the surrounding walk."""
    n=choose(g,72,36,18)
    if not g.mid:
        annulus(g,0.,0.,.162,2.837,4.,CAST,n)
        decal_ring(g,2.913,0.,tau,.17,.156,HEAT,n)
        return
    sector(g,2.853,4.,-.427,.162,0.,tau,CAST,n,top=DUSK)
    for i in range(12):
        t=tau*i/12
        if g.near:
            between=tau/24-.007
            sector(g,3.181,3.936,.16,.181,t-between,t+between,STEEL,6,top=CAST.vary(i))
            sector(g,2.941,3.104,.137,.178,t-between,t+between,MUTED,6,top=BRINE)
            for s in BOTH:
                a=t+s*.193
                for r in (3.313,3.824):
                    p=polar(r,a,.178)
                    g.cyl(p,add(p,(0,0,.021)),.046,STEEL,6,smooth=False)
                    g.face(add(p,(0,0,.024)),(.051,0,0),(0,.016,0),DUSK,Z)
        with g.frame(polar(3.548,t,.189),yaw=math.degrees(t)+180,pitch=-90):
            if i%3 or not g.near:
                for s in BOTH:
                    for j in range(2 if g.mid else 1):
                        z=.037-j*.261
                        g.ink(-.002,[(0,z),(s*.439,z-.131),(s*.439,z+.037),(0,z+.189)],
                              TOPAZ if j==0 else MARKER)
            else:
                text(g,0,0,.031,'UPDRAFT',.173,WHITE,1.758,3.947,1.179)
                g.sign(0,0,.217,1.159,.027,PILOT)
                g.chevrons(0,0,-.192,1.248,.132,MARKER,IVORY,17,.492)
            if g.mid:
                for s in BOTH:
                    g.sign(-.003,s*.694,0.,.077,.441,MARKER)
    decal_ring(g,2.891,0.,tau,.17,.052,HEAT,n)
    decal_ring(g,3.146,0.,tau,.163,.029,TOPAZ,n)
    decal_ring(g,3.957,0.,tau,.165,.058,MARKER,n)


def vent(g):
    g.part()
    volume(g,-2.62,2.62,-2.62,2.62,-.413,FLOOR)
    circular_volume(g,2.51,3.98,-.41,FLOOR,20,cover=True)
    boiling(g)
    intake(g)
    arrows(g)
