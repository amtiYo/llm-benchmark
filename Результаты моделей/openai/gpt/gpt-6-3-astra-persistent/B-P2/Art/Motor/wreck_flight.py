"""Hard landing deformation, separated rotor tip and broken tail of the A-38."""
from wreck_core import *
import heli

def softdeck(z):
    return np.where(z>=5,z,5+7*np.tanh((z-5)*.142857))
def crush(p):
    x,y,z=p.T
    force=between(p,(233,-26,241),(119,89,103))
    motor=between(p,(-81,-128,241),(87,75,73))
    nose=between(p,(459,0,131),(94,76,71))
    mast=np.maximum(z-324.,0.)*(1-ramp(np.abs(x),22.,76.))
    shiver=.63*np.sin(.061*x+.09*y-.048*z)+.27*np.cos(.117*x-.084*y)
    dx=-21*force+8*motor*shiver-26*nose-.54*mast
    dy=-.146*(z-131)+.027*x+18*force+motor*(14.+7*shiver)-.15*mast
    dz=-39.-.031*np.maximum(x,-260)+.146*y-(28+6*shiver)*force-19*nose-.23*mast
    return vec(x+dx,y+dy,softdeck(z+dz))

def torn_foil(seq,full,tear=True):
    rows=[]
    for x,y,z,w,twist in seq:
        v=rot(Y,X,twist);up=rot(Z,X,twist);o=V(x,y,z)
        rows.append([o+v*w+up*1.1,o+v*(w*.56)+up*2.53,o-v*w+up*.29,
                     o-v*w-up*1.19,o+v*w-up*1.52])
    skin(rows,lambda i,j:heli.WARN if not tear and i==len(rows)-2 else
         (REBAR if j in (0,4) else heli.BLADE),False)
    if full:
        pipe([r[2] for r in rows],1.28,SCAR,5)
        pipe([r[0] for r in rows],.92,ASH,5)
        for k,r in enumerate(rows[1:-1]):
            if k%3==0:
                bar(r[0]+Z*.31,r[2]+Z*.31,2.1,1.31,heli.WARN,up=X)
    if tear:
        tip=rows[-1]
        a=tip[0];b=tip[2]
        along=(tip[1]-rows[-2][1]).unit()
        up=(a-b).cross(along).unit()
        for i in range(7 if full else 3):
            count=7 if full else 3
            q=mix(a,b,i/count)
            r=mix(a,b,(i+1)/count)
            end=mix(q,r,rnd(-.3,1.45))+along*rnd(3.1,17.4)+up*rnd(-4.,5.)
            prism((q,r,end),up*1.66,SCALD if i%2 else ASH)
            if full:bar(q,end,.66,.92,SHORN)

def blade_piece():
    # The long delaminated starboard-leading tip is centred near radius 455.
    w=Wreck('Blade',True,873,centers=[((-132,-33,0),(131,48,77))],debris=True)
    with w.part(split=43),frame(O,Z,13):
        seq=[(-141,0,4,16,-7),(-93,3,7,17,0),(-44,5,11,17,7),(27,1,6,17,11),
             (94,-4,-1,16,19),(112,-8,-7,15,21),(125,-13,-13,14,24),(155,-22,-19,11,31)]
        torn_foil(seq,True,False)
        for i in range(11):
            a=V(-137.,-16.+3*i,4.-.3*i)
            b=a+Y*3.4
            c=a-X*rnd(7.,23.)+Y*rnd(-4.,4.)+Z*rnd(-11.,12.)
            prism((a,b,c),Z*1.3,SCAR if i%2 else ASH)
            bar(c,b,.84,.83,HOT)
        for x in (-102,-81,-39,18,39):
            w0=4.+7.*cos(x*.023)
            bar((x,16,w0),(x+18,18,w0+1),.87,2.3,REBAR)
    w.save()

def main_rotor(w):
    full=w.full
    centre=V(tuple(crush(np.asarray([heli.MAIN],dtype='d'))[0]))
    with w.part(bend=False,heat=.24):
        with frame(centre,axes=axes(3,-9,0)),w.omit(lambda q,m: (q-centre).length()>89.):
            heli.rotor(full)
    # Four distinct failure modes leave a short torn tip, a snapped stub and
    # two bent foils that fold down to the ground.
    paths=[
        [(73,0,6,7,0),(114,0,7,17,3),(191,7,6,17,5),(237,6,-6,16,9),
         (271,2,-9,17,11),(302,-6,-21,16,21)],
        [(75,0,1,7,0),(112,0,1,17,-4),(137,10,-13,16,-19),(151,16,-53,15,-52)],
        [(74,0,-8,7,0),(116,0,-11,17,-8),(192,7,-24,17,-13),(321,21,-45,17,-3),
         (378,36,-59,17,11),(423,56,-121,17,27),(449,91,-184,16,39),
         (477,112,-272,16,18),(498,125,8-centre.z,15,7),(549,156,4-centre.z,13,1)],
        [(74,0,-4,7,0),(116,-2,-9,17,4),(173,-4,-31,17,7),(196,11,-83,17,-19),
         (225,39,-169,16,-39),(259,65,-257,16,-37),(298,81,12-centre.z,16,-14),
         (346,96,5-centre.z,15,-4),(408,121,3.8-centre.z,13,2)]]
    with w.part(bend=False,heat=.03):
        for k,path in enumerate(paths):
            with frame(centre,Z,13+90*k):
                torn_foil(path,full,k<2)
        if full:
            wires(centre+Y*20,centre-X*10-Y*20,-X,6,45,19,1.43)
            for s in S:bar(centre+Y*23*s,centre+V(22,s*30,-38),3.71,2.84,REBAR,.59)

def tail(p):
    x,y,z=p.T
    d=np.maximum(-x-344.,0.)
    hinge=between(p,(-348,-12,193),(42,71,79))
    kink=clip(d/109.)
    return vec(x+.093*d+8*hinge,
               y+.29*d-.36*(z-194)*kink+8*np.sin(x*.17+z*.051)*hinge,
               z-.316*d+.096*y*kink+14*np.cos(.073*x+.129*z)*hinge)

def damaged_tail(w):
    full=w.full
    def tailcut(c,n):
        x,y,z=c.T
        return ((x<-739)&(z<156)) | ((x<-328)&(x>-387)&(y<-27)&(z>182))
    with w.part(warp=tail,cut=tailcut,split=78):
        heli.boom()
    with w.part(warp=tail,heat=.21):
        # The tail rotor remains as three short blade roots and a sheared hub.
        with frame(heli.TAIL):
            cylinder((0,8,0),(0,-14,0),13,SCAR,12 if full else 7)
            bolt((0,-14,0),-Y,5.7,STEEL)
            for j,(a,l) in enumerate(((12,61),(107,23),(190,83),(274,47))):
                with frame(O,Y,a):
                    bar((9,0,0),(27,0,1),8.1,7.6,CAST,.79 if full else 0)
                    prism([(22,-1,-5),(l-9,-1,-7),(l,-1,1),(l-4,-1,8),(22,-1,7)],Y*2.4,heli.BLADE)
                    if full:
                        cylinder((18,-6,0),(18,6,0),3.,HOT,7)
                        bar((l-6,-1.7,-3),(l-8,-1.7,6),2.1,1.3,ASH)
                        prism([(l-4,-1,5),(l+13,-8,2),(l-8,-1,-4)],Y*1.3,REBAR)
        with frame((-348,0,184)):
            cylinder((-29,0,0),(28,0,0),34,SLAG,14 if full else 7)
            for x in (-24,18):ring((x,0,0),X,43,38,4.,SCALD,14 if full else 7)
            if full:
                bar((-48,24,-19),(43,38,-11),4.8,6.1,SHORN)
                bar((-57,39,-24),(49,47,8),5.4,6.8,HOT)
    with w.part(warp=tail,heat=-2):
        shards((-351,-45,201),X,Z,-Y,(42,32),15 if full else 8,22,SCAR,full,True)
        if full:
            wires((-354,-41,205),(-319,-38,177),-Y,8,66,21,1.74)
            pipe([(-332,-43,199),(-356,-89,162),(-393,-94,124),(-411,-71,143),(-403,-43,167)],3.3,LOOM,7)
            shards((-648,15,226),X,Z,Y,(37,13),11,9,SLAG)

def cabin(w):
    full=w.full
    with w.part(split=68),w.omit(lambda p,m:m is heli.PANE):
        heli.glazing()
    with w.part(heat=.27,split=71):
        box((263,0,122),(181,134,21),BURNT,3.6 if full else 0)
        box((205,0,188),(19,122,127),SLAG,2.67 if full else 0)
        box((336,0,163),(29,110,56),SCAR,3.1 if full else 0)
        box((339,0,188),(38,114,8),SLAG,1.5 if full else 0)
        with frame((354,0,166),Y,55):
            box(O,(57,111,8),SLAG,1.21 if full else 0)
            if full:
                panel((0,0,4.11),-Y*94,-X*36,SCAR.uv('vent'),Z)
                for t in S:bar((-19,46*t,5),(21,46*t,5),4,2.7,HOT,.57)
        box((176,0,227),(36,111,85),SLAG,2.1 if full else 0)
        for x,z in ((234,156),(94,191)):
            box((x,0,z),(56,55,17),SCAR,3.1 if full else 0)
            with frame((x-19,0,z+37),Y,8 if x<150 else -14):
                box(O,(15,51,74),SLAG,2.7 if full else 0)
                box((1,0,37),(14,39,26),BURNT,2.4 if full else 0)
                if full:
                    box((7,0,0),(7,37,48),BURNT,1.6)
                    for s in S:
                        bar((9,17*s,-21),(13,6*s,31),4.31,1.94,HOT,.61)
                        box((11,9*s,12),(4,7,6),SCAR,.86)
            for s in S:
                box((x+14,43*s,z+1),(109,26,34),SLAG,2.7 if full else 0)
                if full:
                    panel((x+18,43*s,z+18.21),X*63,Y*24,ASH.uv('equipment'),Z)
                    for xx in (x+5,x+21,x+41):cylinder((xx,43*s,z+18),(xx,43*s,z+21),2.64,DARKPLATE,8)
        if full:
            for s in S:
                with frame((317,26*s,171),Y,18):
                    box(O,(16,38,36),SLAG,1.6)
                    box((-8.3,0,0),(2,34,32),BURNT,.71)
                    panel((-9.4,0,0),Y*29,Z*28,SLAG.uv('glass'),-X)
                    for k in (-13,-5,2,11):box((-9.7,k,14.4),(1.2,4.7,1.56),SCAR)
            bar((278,13,135),(302,8,173),3.,4.7,HOT,.42)
            box((303,8,173),(8,7,8),SLAG,.88)
            wires((308,-47,171),(319,-13,169),-X,6,32,12,.87)
            pipe([(298,44,174),(277,48,194),(258,34,176),(228,36,175)],2.61,SCAR,6)
    if full:
        with w.part(heat=-2,split=64):
            for s in S:
                shardglass((186,73*s,165),(358,62*s,148),Y*s,Z*24,14)
                shardglass((33,74*s,183),(160,76*s,166),Y*s,Z*22,11)
                shardglass((41,53*s,304),(148,57*s,304),Y*s,-Z*19,9)
            shardglass((370,-59,149),(370,58,149),V(3,0,2),V(-18,0,26),11)
            shardglass((289,-57,267),(289,53,267),V(3,0,2),V(7,0,-14),13)
            wires((239,-61,267),(278,-46,258),-Y,5,48,17,.83)
            wires((61,56,299),(128,53,298),Y,6,36,17,1.11)
            looseplates((253,9,167),31,8)

def wingpart(p):
    x,y,z=p.T
    d=np.maximum(-y-111.,0.)
    raise_tip=np.maximum(y-202.,0.)
    return vec(x+.13*d-.21*raise_tip,y-.17*d,z-.47*d+.51*raise_tip)
def stores(p,m):
    x,y,z=p
    return abs(y)>240 and (z<174 or z>191)

def heli_crash(full):
    heli.FULL=full
    w=Wreck('Heli',full,432,crush,[((-74,-98,202),(201,137,123)),
           ((214,-24,138),(179,113,139)),((-378,14,161),(121,116,118))])
    with w.part(split=97):
        heli.body();heli.gearbox()
    with w.part(split=79,heat=.11),w.omit(lambda p,m:p.y<-129 and -132<p.x<1 and 204<p.z<267):
        heli.engines()
    with w.part(heat=-2,split=69):
        box((-57,-113,231),(124,29,60),SLAG,1.73 if full else 0)
        shards((-57,-142,234),X,Z,-Y,(65,34),17 if full else 8,26,SCAR,full,True)
        if full:
            wires((-87,-144,228),(-28,-148,215),-Y,9,43,16,1.49)
            cylinder((-132,-126,235),(-15,-126,235),17.3,HOT,14)
            for x in (-115,-91,-67,-61,-29):
                ring((x,-127,235),X,18.3,13.3,2.7,REBAR,16)
            shards((168,94,117),X,Z,Y,(33,22),13,14,SCAR)
            shards((-96,145,252),X,Z,Y,(34,24),13,8,SCAR)
            shards((34,-77,115),X,Z,-Y,(44,27),13,14,SCALD)
            wires((-221,97,253),(-238,119,252),Y,5,54)
    cabin(w)
    damaged_tail(w)
    def crumpled_skid(p):
        x,y,z=p.T
        d=1-ramp(z,8.,81.)
        c=between(p,(188,-109,24),(56,26,48))
        d0=between(p,(-115,109,14),(33,29,47))
        return vec(x+9*c,y+np.sign(y)*d*(29+21*c)+16*d0,
                   z+d*(40.5-.177*y+.031*x)+11*c+7*d0)
    with w.part(warp=crumpled_skid,split=69):
        heli.skid()
    with w.part(warp=wingpart,split=81,heat=.08),w.omit(stores):
        heli.wings()
    if full:
        with w.part(warp=wingpart,heat=-2):
            shards((14,-217,189),X,Y,Z,(38,23),12,13,SCAR)
            wires((-18,-238,181),(56,-239,179),-Y,7,32)
            wires((-24,249,178),(44,253,179),Y,6,25)
            pipe([(-47,-115,151),(-82,-159,125),(-42,-205,144),(26,-226,143)],2.8,HOT,6)
    with w.part(heat=.17):
        heli.sensor()
        with frame((376,0,64),axes=axes(-26,6,31)):
            heli.cannon(full)
    if full:
        with w.part(heat=-2):
            shards((436,33,138),X,Z,Y,(28,17),12,9,SCAR)
            wires((418,43,122),(401,49,133),Y,4,28,8,1.32)
        with w.part(bend=False,heat=.11):
            looseplates((346,-61,3.6),54,11)
            looseplates((-365,-71,3.8),52,7)
            looseplates((-116,134,4.6),63,9)
            bar((-382,-52,3.6),(-319,-92,2.3),7.4,3.,REBAR)
    main_rotor(w)
    w.save()

def inspect_heli():
    specimen('Heli',(1260,-1715,763),(-1310,1661,801),(-151,-61,126),43,details=[
             ('helicab',(523,-653,306),(111,-14,152),60),
             ('helitail',(-906,-668,438),(-509,16,129),54),
             ('heliover',(97,357,1978),(-147,-106,167),48)])
