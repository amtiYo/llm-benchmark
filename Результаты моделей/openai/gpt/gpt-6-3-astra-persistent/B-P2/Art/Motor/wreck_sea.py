"""R-14 adrift, with a folded radar arch, punctured tube and shattered outboard."""
from wreck_core import *
import boat,mount

def hulk(p):
    x,y,z=p.T
    buckle=between(p,(142,-82,52),(116,72,48))
    port=between(p,(-139,-52,97),(113,84,89))
    lift=between(p,(-286,-35,31),(91,116,43))
    ripple=np.sin(x*.071+y*.028+z*.035)
    return vec(x+6*port-7*lift,y+14*buckle-.118*(z-47)+4*lift,
               z-24+x*.059+.119*y+buckle*(6*ripple-11)+port*11-10*lift)

def cowl_crumple(p):
    x,y,z=p.T
    dent=between(p,(-18,-28,3),(29,27,42))
    return vec(x+4*dent,y+16*dent,z+6*dent-4.*np.cos(.081*x+.037*y))

def cowl_piece():
    w=Wreck('Cowl',True,873,centers=[((-23,-23,14),(51,53,51))],debris=True)
    with w.part(warp=cowl_crumple,split=26),w.omit(lambda p,m:p.z < -24.9):
        with frame((49,0,-43)):boat.drive(True)
        box((0,0,-24.6),(77,45,5),BURNT,1.52)
        for t in S:bar((-33,18*t,-26),(27,18*t,-26),6,4,SLAG,.67)
    with w.part(warp=cowl_crumple,heat=-2):
        shards((-18,-32,-4),X,Z,-Y,(22,16),13,8,SCAR)
        wires((-31,4,-21),(-11,9,-21),-Z,3,7,9,.68)
        for t in S:
            box((-29,13*t,-27),(7,5,7),HOT,.66)
            bolt((-29,13*t,-31),-Z,1.83,STEEL)
    w.save()

def broken_engine(full):
    # Exposed, blackened mechanical mass under the missing port cowl.
    box((-43,0,26),(73,54,23),SLAG,3.8 if full else 0)
    box((-41,0,54),(53,44,41),SCAR,3.4 if full else 0)
    cylinder((-52,0,73),(-52,0,81),16,HOT,12 if full else 7)
    if not full:return
    cylinder((-52,0,81),(-52,0,83),11,DARKPLATE,12)
    bolt((-52,0,83.5),Z,4.1,STEEL)
    for i in range(9):
        a=tau*i/9
        bolt((-52+13*cos(a),13*sin(a),81),Z,1.16,REBAR)
    for s in S:
        for i in range(4):
            x=-61+12*i
            box((x,21*s,56),(9,14,32),SLAG,1.3)
            box((x,26*s,57),(6,6,24),DARKPLATE,1.1)
            bolt((x,28*s,63),Y*s,2.1,CAST)
        bar((-69,30*s,44),(-17,30*s,44),3,4,HOT,.61)
        pipe([(-36,17*s,76),(-23,19*s,78),(-12,23*s,62),(-13,26*s,51),(-4,28*s,28)],2.3,LOOM,6)
    with frame((-80,0,42),Y,-17):
        box(O,(15,39,23),HOT,2.11)
        panel((-7.6,0,0),Y*36,Z*21,SCAR.uv('vent'),-X)
    wires((-74,-4,45),(-57,23,48),-X,5,23,13,1.1)

def boat_crash(full):
    boat.FULL=full
    w=Wreck('Boat',full,518,hulk,[((-294,-69,43),(197,122,98)),
             ((-12,9,71),(131,131,144)),((159,-111,25),(146,86,67))])
    with w.part(split=122):
        boat.hull();boat.transom()
    def burst(p):
        x,y,z=p.T
        port=ramp(-y,71.,101.)*ramp(x,-37.,98.)*(1-ramp(x,195.,311.))
        stbd=ramp(y,73.,104.)*ramp(x,-360.,-257.)*(1-ramp(x,-169.,-33.))
        ripple=np.sin(x*.17-y*.13)+.52*np.cos(.24*x-.19*z)
        return vec(x+3.1*port*ripple,
                   y+port*((-y-114)*.41-4*ripple)+stbd*(111-y)*.34,
                   z-port*(.69*(z-45.)+4.3*ripple)-stbd*(.61*(z-31.)+5*ripple))
    def split_tube(p,n):
        x,y,z=p.T
        return (y<-132)&(x>95)&(x<197)&(z>59)
    with w.part(warp=burst,cut=split_tube,split=116):
        boat.tubes(16)
    with w.part(warp=burst,heat=-2):
        if full:
            # Torn reinforced fabric, webbing and exposed woven backing.
            for j in range(9):
                x=91+13*j
                a=V(x,-145,65+rnd(-4.,11.))
                b=a+X*rnd(9.,19.)+Z*rnd(-7.,6.)
                c=a-Y*rnd(5.,17.)-Z*rnd(18.,37.)+X*rnd(-11.,9.)
                d=c+X*rnd(11.,23.)+Y*rnd(-3.,11.)+Z*rnd(-11.,3.)
                prism([a,b,d,c],Y*1.35,SLAG if j%3 else LACQUER)
                bar(c,d,1.42,1.13,ASH)
            pipe([(59,-121,82),(81,-148,67),(113,-159,42),(164,-165,38),
                  (212,-157,58),(248,-129,82)],1.8,LOOM,6)
            wires((118,-142,66),(169,-146,66),-Y,6,22,17,.8)
    def consoles(p):
        x,y,z=p.T
        fall=np.maximum(z-71.,0.)
        d=between(p,(14,-53,158),(58,67,48))
        return vec(x+.28*fall+7*d,y-.16*fall+5*d,z-.1*fall-19*d)
    with w.part(warp=consoles,split=97,heat=.18):
        boat.console()
        with frame(boat.HELM,axes=axes(13.,45.,24.)):
            torus(O,X,17.6,2.,SLAG,21 if full else 12,6 if full else 4)
            cylinder((-2,0,0),(7,0,0),4.6,HOT,9)
            for i in range(3):
                a=tau*i/3
                bar(O,(0,17.4*cos(a),17.4*sin(a)),2.41,2.,REBAR)
        if full:
            for t in S:
                bar((-55,5+4*t,123),(-61,5+4*t,137),2.87,2.37,REBAR,.31)
            cylinder((-61,-1,137),(-61,11,137),2.71,LOOM,8)
    with w.part(warp=consoles,heat=-2):
        if full:
            shards((28,-4,164),X,Y,Z,(21,46),17,8,SCAR)
            shards((-15,26,145),Y,Z,-X,(15,12),11,7,SLAG)
            wires((-16,39,154),(-9,55,143),-X,5,27,18,1.)
            pipe([(19,-25,163),(25,-37,189),(45,-43,197),(63,-69,166),(35,-78,141)],2.1,LOOM,7)
            looseplates((21,-7,167),31,5)
    def fold(p):
        x,y,z=p.T
        # The arch folds aft around a crushed diagonal hinge.
        a=ramp(z,91.,177.)
        theta=a*1.04
        d=z-116.
        t=np.maximum(z-269.,0)
        dx=x+181.
        return vec(-181.+dx*np.cos(theta)-d*np.sin(theta)-.059*y*a+.51*t,
                   y-.31*d*a-.62*t,116.+dx*np.sin(theta)+d*np.cos(theta)+.135*y*a-.97*t)
    with w.part(warp=fold,split=62,heat=.12):
        boat.arch()
        if full:
            wires((-193,54,241),(-174,69,235),X,5,64,26,1.22)
            pipe([(-171,-71,211),(-176,-89,185),(-159,-99,149),(-176,-110,116),(-169,-83,96)],2.3,LOOM,7)
    for s in S:
        def drop(p):
            x,y,z=p.T
            d=np.maximum(z-89.,0.)
            return vec(x+(.28 if s>0 else -.41)*d,y-.18*d,z-.36*d)
        with w.part(warp=drop,heat=.24):
            boat.seat(-102,29*s,46,False)
            boat.FULL=False
            boat.seat(-231,38*s,46,True)
            boat.FULL=full
    with w.part(heat=.24):
        with frame((-356,58,43),axes=axes(-12.,-19.,18.)):
            boat.drive(full)
        with frame((-356,-58,43),axes=axes(8.,7.,-17.)):
            with w.omit(lambda p,m:p.z>61.5):
                boat.drive(full)
            broken_engine(full)
    # Twisted station jammed over the burst tube. The end of the barrel has snapped.
    base=np.array(boat.BASE);turn=np.array(axes(17.,8.,-84.))
    def post(p):
        return base+p@turn
    with w.part(warp=post,heat=.18):
        mount.cradle(False,full)
    def barrel(p):
        x,y,z=p.T
        d=np.maximum(x-76.,0.)
        return base+(np.array((13,0,28))+vec(x-.17*d,y-.21*d,z-.41*d)@np.array(axes(6.,16.,7.)))@turn
    with w.part(warp=barrel,heat=.24),w.omit(lambda p,m:p.x>91 or p.x<-24):
        mount.weapon(False,full)
        cylinder((61,0,0),(94,0,0),3.7,SLAG,8)
        if full:
            ring((94,0,0),X,4.8,2.46,2.14,HOT,11)
            wires((45,0,0),(57,1,1),Y,3,12,6,.47)
    if full:
        with w.part(heat=-2):
            wires((309,15,114),(313,21,128),-Y,5,25)
            looseplates((252,27,76),38,8)
            looseplates((99,16,47),46,7)
            looseplates((-187,41,47),34,6)
            # Uneven deck planks and cable lying across the burned deck.
            bar((-198,87,46),(-71,74,56),5.1,9.3,HOT,.74)
            pipe([(-179,-91,89),(-147,-79,74),(-142,-59,52),(-114,-71,51),(-66,-71,47)],2.,SCAR,7)
            bar((76,58,127),(97,81,61),3.3,6.1,SCAR,.77)
    w.save()

def inspect_boat():
    specimen('Boat',(1121,-1262,515),(-1233,944,492),(0,0,64),37,True,details=[
             ('boatbow',(561,-517,327),(159,0,65),55),
             ('boatside',(-593,-773,266),(-183,-24,67),47)])
