"""Access deck and paired steam lines between the hall and the chimney."""
from volta import *

LOW=-2.937
HIGH=2.77


def girder(g,s):
    """Underslung trusses carry the pipe saddles outside a broad service path."""
    y=s*1.841
    g.box((-.06,y,8.247),(5.817,.326,.403),BOILER)
    g.box((-.061,y,7.236),(5.796,.264,.259),CAST)
    if g.mid:
        for i in range(8):
            x0=LOW+i*.708
            x1=LOW+(i+1)*.708
            v=y+.007*((i%2)-.5)
            g.beam((x0,v,8.12 if i%2 else 7.216),(x1,v,7.216 if i%2 else 8.12),
                   .164,.159,CORROSION if i==3 else STEAM)
        for z in (7.128,7.363):
            g.box((-.051,y,z),(5.764,.341,.046),DUSK)
    for x in (-2.553,-.093,2.426):
        g.box((x,y,7.746),(.192,.186,1.197),CAST)
        g.beam((x,y,7.356),(x,3.09*s,8.024),.207,.141,TARNISH)
    if g.near:
        g.box((-.06,s*1.862,8.489),(5.789,.173,.181),CAST)
        walkrail(g,line((-2.828,1.826*s),(2.685,1.826*s)),TRANSFER,BRINE)
    else:
        g.box((-.06,1.826*s,9.584),(5.572,.083,.087),BRINE)


def deck(g):
    g.box((-.084,0.,8.351),(5.659,3.603,.453),CAST,solid=False)
    volume(g,-2.889,2.787,-1.892,1.892,8.137,TRANSFER)
    if not g.mid:return
    g.box((-.086,0.,8.56),(5.673,3.618,.052),DUSK)
    for i in range(12):
        x=-2.668+i*.466
        g.face((x,0.,8.589),(.449,0.,0.),(0.,3.489,0.),CAST.vary(i,.221),Z)
        if g.near:
            for j in range(3):
                u=x+(j-1)*.143
                g.face((u,0.,8.591),(.036,0.,0.),(0.,3.423,0.),IRON,Z)
                if i in (0,11):
                    g.face((u,0.,8.593),(.021,0.,0.),(0.,3.377,0.),BRINE,Z)
            for s in BOTH:
                g.face((x,.994*s,8.601),(.454,0,0),(0,.073,0),MARKER,Z)
                g.face((x,1.473*s,8.596),(.019,0,0),(0,.307,0),DUSK,Z)
                if not i%3:
                    g.face((x,1.219*s,8.594),(.294,0,0),(0,.116,0),PILOT,Z)
    for i in range(4):
        x=-2.322+i*1.456
        g.box((x,0.,7.984),(.244,4.102,.314),STEAM)
        if g.near:
            for side in BOTH:
                g.beam((x,0.,7.932),(x,.699*side,7.357),.151+.008*side,.179,TARNISH)
            g.box((x,0.,7.491),(.158,.157,.851),DUSK)
            g.box((x,0.,7.282),(.19,3.797,.147),CAST)
    if g.near:
        for s in BOTH:
            stripe(g,-.113+s*1.803,0.,1.691,8.607,.198,13,MARKER,IVORY)
            g.beam((-.27+s*2.444,-1.863,7.194+.071*s),(-.27-s*2.444,1.863,7.194+.071*s),
                   .104,.138,TARNISH)
        floor_legend(g,(-.078,0.,8.604),90,'PIPE 07',.445,SALTWHITE)


def transfer_lines(g,s):
    y=2.559*s
    r=.462 if s>0 else .397
    z=8.974
    a,b=(-3.109,y,z),(2.901,y,z)
    material=CORROSION if s>0 else BOILER
    g.cyl(a,b,r,material,choose(g,16,8,5))
    clearance(g,a,b,r)
    if not g.mid:return
    for i,(x,col) in enumerate(((-2.836,TARNISH),(-.969,CAST),(1.671,CAST),(2.664,TARNISH))):
        joint(g,(x,y,z),X,r,col,g.near and i==1)
    if g.near:
        for k,x in enumerate((-2.137,-1.942,.511,2.089)):
            g.cyl((x,y,z),(x+.142,y,z),r+.004,IVORY if k%2 else MARKER,16,caps=False)
        z0=8.412
        g.cyl((-2.994,y+.367*s,z0),(2.896,y+.367*s,z0),.161,INSULATION,9)
        for x in (-2.319,1.413):
            joint(g,(x,y+.367*s,z0),X,.164,CORROSION)
        for x in (-2.934,2.721):
            g.box((x,y,z),(.273,1.323,1.651),DUSK,.053)
            g.box((x,y,z-.668),(.414,1.431,.324),TARNISH)
        # Interleaved flow arrows painted onto the cylinder's upper side.
        with g.frame((.109,y,z),yaw=90.,pitch=-90):
            for i in range(5):
                u=.343*i-.686
                v=u if s==1 else -u
                for t in BOTH:
                    g.ink(-r-.006,[(v+s*.068,0.),(v-s*.036,.115*t),(v-s*.151,.115*t),(v-s*.06,0.)],
                          BRINE if i%2 else IVORY)
        if s>0:
            g.cyl((.791,y,8.877),(.791,y,9.629),.139,CAST,10)
            handwheel(g,(.791,y,9.848),Z,.318,VERMILION)
        else:
            with g.frame((.851,-2.381,9.493),yaw=-90):
                g.cyl((.091,0,-.309),(.092,0,.074),.075,LAMINA,9)
                dial(g,(0.,0.,.144),.174,-24.)


def gate(g,i):
    x=(-2.561,2.436)[i]
    with g.frame((x,0.,0.),yaw=180 if i else 0):
        for s in BOTH:
            g.box((0.,2.053*s,10.164),(.178,.208,3.854),STEAM,solid=True)
            g.beam((0.,2.063*s,10.912),(0.,1.182*s,11.948),.127,.158,BOILER)
            if g.near:
                for z in (9.226,10.327):
                    g.box((.013,2.053*s,z),(.244,.242,.297),MARKER)
        g.box((0.,0.,11.961),(.294,4.301,.461),BOILER,solid=True)
        if not g.near:return
        g.box((-.182,0.,11.812),(.121,2.929,.782),DUSK)
        g.sign(-.248,0.,12.096,2.799,.058,MARKER)
        text(g,-.25,0.,11.821,'RING 07' if i else 'TURBINE',.361,IVORY,2.082,3.983)
        strip(g,(-.119,0.,11.441),1.883,PILOT)
        for side in BOTH:
            g.box((.027,1.939*side,8.233),(.319,2.148,.331),CAST)
            g.box((-.155,1.728*side,11.883),(.04,.571,.213),MARKER)


def conduit(g):
    g.part()
    deck(g)
    for s in BOTH:
        girder(g,s)
        transfer_lines(g,s)
    for i in range(2):
        gate(g,i)
    if g.near:
        for j,s in enumerate(BOTH):
            for k in range(2):
                g.sag((-2.555,(1.857-.317*k)*s,12.158),(2.425,(1.857-.317*k)*s,12.158),
                      .043 if not k else .022,RUBBER,.314+.218*k+.17*j,8,5)
