"""Dynamic rotor. The axis is local X at the centre of the hub."""
from volta import *


def forging(g):
    n=choose(g,40,20,12)
    spokes=10 if g.mid else 5
    rim=aged('a33826')
    # The copper race is inset between two dark steel retaining lips.
    if g.mid:
        sector(g,1.793,2.088,-.411,.411,0.,tau,CAST,n)
        outer=circular(0.,0.,2.091,0.,tau,n)
        edge(g,outer,-.317,.317,.011,MACHINERY)
        if g.near:
            for z in (-.201,0.,.201):
                edge(g,outer,z-.051,z+.051,.017,CORROSION)
            for s in BOTH:
                z=.407*s
                sector(g,1.717,2.126,z-.046,z+.046,0.,tau,rim,n,top=VERMILION)
                with g.frame((0.,0.,s*.457),roll=0 if s>0 else 180):
                    for i in range(10):
                        a=tau*i/10+.043
                        b=a+.169
                        annulus(g,0,0,.001,1.789,2.073,SALTWHITE,3,a,b)
                        annulus(g,0,0,.001,1.793,2.073,MARKER,1,b+.043,b+.091)
                        annulus(g,0,0,.001,1.792,1.824,LAMINA,3,b+.112,b+.43)
                        p=polar(1.954,a+.409,.002)
                        g.cyl(p,add(p,(0,0,.068)),.057,STEEL,6,smooth=False)
        else:
            annulus(g,0,0,.414,1.831,2.019,VERMILION,n)
    else:
        sector(g,1.717,2.092,-.46,.46,0.,tau,rim,n)
    for i in range(spokes):
        with g.frame(yaw=360.*i/spokes):
            if g.near:
                p=(.523,0.,0.)
                q=(1.788,.279,0.)
                g.beam(p,q,.266,.386,STEAM,.029)
                for s in BOTH:
                    d=(0.,0.,.197*s)
                    g.beam(add(p,d),add(q,d),.133,.056,CAST)
                g.box((1.648,.247,0.),(.278,.367,.484),CORROSION,.033)
            else:
                g.beam((.439,0.,0.),(1.848,.209,0.),.265 if g.mid else .341,.411,STEAM)
    if g.near:
        profile=[(0,.325),(.026,.429),(.132,.454),(.155,.59),(.19,.654),(.811,.654),(.862,.611),
                 (.884,.491),(.984,.491),(1.,.432)]
        g.revolved((0.,0.,-.646),(0.,0.,.646),profile,
                   [CAST,INSULATION,DUSK,STEEL,BOILER,CAST,CORROSION,STEEL,DUSK],24)
        for s in BOTH:
            with g.frame((0.,0.,.649*s),roll=0 if s>0 else 180):
                annulus(g,0.,0.,.004,.321,.366,TARNISH,24)
                cylinder(g,0.,0.,-.014,.036,.217,DUSK,16)
                for i in range(8):
                    p=polar(.283,tau*i/8,.0)
                    g.cyl(p,add(p,(0,0,.046)),.042,LAMINA,6,smooth=False)
    else:
        cylinder(g,0.,0.,-.634,.634,.559,BOILER,14 if g.mid else 8)


def flywheel(g):
    g.part()
    with g.frame(pitch=-90):
        forging(g)
