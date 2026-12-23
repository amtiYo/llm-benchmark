"""Private cars and working pickups with empty cabs and island cargo."""
from civic_lamps import *

WOOD=paint('a1855e',.86,.02,0,.91,'oblique')
ROPE=paint('aba387',.85,.0,0,.97)
ISLAND=paint('316575',.61,.14,0,.87)
STRAP=paint('b16a31',.83,.08,0,.88,'cloth')
REDSTRAP=paint('7c3a2f',.78,.09,0,.79,'cloth')

def cowl(c,cab):
    if not c.full:return
    q=cab.e+3.
    # Raised ridge and the narrow wiper scuttle.
    patch(lambda u,t:c.upper(t,u,.59),grid(-.822,.822,12),[q-2.8,q+1.5],OBSIDIAN,Z)
    for s in S:
        w=.528 if c.k<=1 else .462
        p=c.upper(q+4,s*w,.77)
        box(p,(2.21,3.54,1.49),PLASTIC,.68)
        path=[c.upper(x,s*(.63-.1*((x-cab.e)/(c.x-cab.e))),.53) for x in c.marks(cab.e+8,c.x-9)]
        seam(path,1.61,c.paint*1.03,Z)
    if not c.burnt and c.variant==0:
        u=.15;t=.189
        p=cab.screen(1,u,t,1.83)
        w=cab.screen(1,u-.08,t)-cab.screen(1,u+.08,t)
        h=cab.screen(1,u,t+.11)-cab.screen(1,u,t-.11)
        label(p,w.unit()*12,h.unit()*6,'park',WHITE*.78,n=h.cross(w).unit())
def rails(c,cab):
    # The compact has a removable load carrier on its rails.
    points=[-108,-92,-52,-20,12]
    for s in S:
        p=[cab.roof(q,.773*s,4.24) for q in points]
        seam(p,2.71,ROUGH if c.variant==1 else SKIRT,Z)
        for q in [points[0],points[-1]]:
            a=cab.roof(q,.773*s)
            box(a+Z*1.81,(13.1,7.3,7.22),SKIRT,1.9 if c.full else 0)
    if c.variant==1:
        for x in (-89,-17):
            z=c.h+4.4
            box((x,0,z),(5.5,131,3.82),ALLOY,1.42 if c.full else 0)
            for s in S:
                box((x,s*52,z-2.3),(11.3,9.23,9.8),SKIRT,2.43 if c.full else 0)
                if c.full:box((x,s*65,z),(6.1,2.87,4.1),OBSIDIAN,.76)
def strap(c,x,z,s,colour):
    # Short tie-down to the steel bed cleat.
    bar((x,s*81,114),(x-5,s*55,z),3.42,.51,colour)
    bar((x-5,s*55,z),(x-6,s*.1,z+.64),3.42,.51,colour)
    if c.full:
        box((x-2,s*72,120),(5.9,6.8,4.23),ROUGH,.71)
        box((x-2,s*72,122),(3.4,6.21,2.17),ALLOY,.69)
def chest(c,p,w,l,h,col,closed=True):
    with frame(p):
        box((0,0,h*.5),(w,l,h),col,2.6 if c.full else 0)
        box((0,0,h-2),(w+2.6,l+2,4.2),col*1.04,1.1 if c.full else 0)
        if c.full:
            for t in S:
                box((t*(w*.5+.7),0,h*.68),(2.2,17,5),INSIDE,.81)
                for s in S:
                    box((t*(w*.5-5),s*l*.5,h*.4),(3.4,2.8,h*.71),col*.84,.84)
                for q in S:box((w*q*.31,t*l*.5,h*.5),(2.7,1.9,h*.77),col*.92)
            patch(lambda u,f:V(u,f,h+.47),grid(-w*.39,w*.39,4),[-l*.41,l*.41],
                  WHITE.uv('shuttered').m(metal=.28)*.68,Z)
            if closed:label((-.5*w-1.11,0,h*.367),Y*7,Z*14,'sticker',WHITE*.89,n=-X)
def dockwork(c):
    # Harbor variant. Stack of insulated boxes and wire-thin mooring line.
    for p,w,l,h,colour in (((-115,14,83.8),44,92,42,SKIRT),((-171,23,84),47,63,38,ISLAND),
                           ((-221,21,84),45,65,41,FADE),((-161,-48,84),57,48,42,ROUGH)):
        chest(c,p,w,l,h,colour)
    if c.full:
        for i in range(5):
            p=(-214+sin(i)*1.3,-45+sin(i*.513)*2,85+i*2.7)
            torus(p,Z,21-i*.83,1.54,ROPE,14,5,ref=X)
        for i in range(3):
            with frame((-119+i*9,-53,90),Y,8-i*4):
                cylinder((0,0,0),(0,0,57),3.5,ROUGH,8)
                cylinder((0,0,54),(0,0,61),4.32,SATIN,8)
                disk((0,0,61.1),Z,3.21,OBSIDIAN,8,ref=X)
    for s in S:strap(c,-161,127,s,REDSTRAP)
def builder(c):
    # Builder variant. Crossbar, strapped tool case and worn wooden planks.
    for s in S:
        p=V(-96,69*s,114)
        bar(p,p+Z*63,5.2,6.7,ROUGH)
        bar(p-X*36,p+Z*42,4,5,ROUGH)
        if c.full:box(p,(12,11,5),SKIRT,1.03)
    box((-96,0,177),(7.7,165,5),ALLOY,1.47 if c.full else 0)
    if c.full:
        for i in range(3):box((-96,0,130+i*14),(2.6,133,2.8),ROUGH)
    chest(c,(-119,23,84),40,82,41,ALLOY)
    for i in range(5):
        h=156-i*4;z=86.4+i*6.4
        for j in range(3):
            with frame((-166+rnd(-4.,3.),-47+11.8*j,z),Z,rnd(-1.3,1.6)):
                box(O,(h,10.6,6),WOOD*rnd(.81,1.13),.79 if c.full else 0)
                if c.full:
                    for side in S:panel((0,0,side*3.1),X*h,Y*10.4,WOOD*rnd(.97,1.24),Z*side)
    for s in S:strap(c,-119,127,s,STRAP)
    for x in (-213,-156):
        box((x,-36,116.3),(4.1,37.7,1.4),REDSTRAP)
        for s in S:box((x,-36+s*18.72,100),(4.1,1.3,33),REDSTRAP)
def bed(c,cab):
    x=-c.x
    a=x+11.;b=cab.a-8.
    # Pressed steel box, wheel tubs and slatted floor.
    box((.5*(a+b),0,80.9),(b-a+14.,154,5.3),c.trim,1.63 if c.full else 0)
    panel((.5*(a+b),0,83.7),Y*152,X*(b-a+13.),c.trim.uv('shuttered') if not c.burnt else c.trim,Z)
    for t,p in ((-1,x+6),(1,cab.a-5)):
        box((p,0,98),(12.3,166,35.9),c.paint,1.31 if c.full else 0)
        if c.full:box((p,0,115.9),(13.1,168,3.4),SKIRT,.91)
    for s in S:
        # The top of each bedside follows the rounded exterior profile.
        mids=c.marks(x,cab.a)
        def ring(u,t):
            p=c.upper(u,s)
            return mix(p,V(p.x,s*74.1,p.z-.41),t)
        patch(ring,mids,[0.,1.],c.paint,Z)
        patch(lambda u,t:mix(ring(u,1),V(c.reach(u),s*73.6,79.),t),mids,[0.,1.],c.trim,-Y*s)
        bar((x+12,77*s,114),(cab.a-6,s*77,115),9.2,4.36,SKIRT,1.53 if c.full else 0)
        # Exposed caps over the inner arc of each wheel.
        box((c.axles[0],63*s,86),(83.,22.,14.),c.trim,6.33 if c.full else 0)
        if c.full:
            for a0 in (x+28.,x+75.,cab.a-26):
                box((a0,s*79,117),(10,7,3),ROUGH,.78)
                cylinder((a0-3,s*78,119),(a0+3,s*78,119),1.2,DARKSTEEL,6)
            seam([c.sidepoint(cab.a-6,q,s,.72) for q in (0.,.33,.75,1.)],.91,OBSIDIAN,Y*s)
            x0=c.axles[0]-c.arch-4.1
            sag=7 if c.burnt else 0
            box((x0,s*(c.track+1),23+sag),(2.57,c.tread*2+2,27),SKIRT,.63)
            bar((x0-1.35,s*69,12+sag),(x0-1.35,s*88,12+sag),.64,1.73,ROUGH)
    if not c.hurt:
        (dockwork if c.variant==0 else builder)(c)
    if c.hurt and c.full:
        for i in range(2 if c.burnt else 4):
            with frame((-170+i*14,(-1)**i*28,90+i*4),Z,rnd(-17,21)):
                box(O,(68,12,4),WOOD if not c.burnt else c.trim,1.2)
                box((-29,0,3),(4,16,2),ROUGH,.71)

def light(c):
    opts=((-185,-133,38,108,66.1,140.,4.7),
          (-170,-93,44,110,71.8,138.,4.1),
          (-79,-65,56,130,78.,181.,2.8))
    cab=Cabin(c,*opts[c.k])
    if c.k<2:c.upper_deck(-c.x,cab.a)
    else:bed(c,cab)
    c.upper_deck(cab.e,c.x)
    cab.light();nose(c);tail(c);cowl(c,cab)
    if c.k==0 and not c.burnt:rails(c,cab)
