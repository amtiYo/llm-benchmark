"""Generator train, brass stator, glazed instrument table and maintenance log."""
from volta import *
from operations import SCREEN,DISPLAY,STANDBY,paperwork

H=2.65
COPPER=Mat('c8783c',.376,.713,.049,4,.731)
WIRE=Mat('d89149',.341,.638,.059,4,.715)
LACQUER=aged('257979')
RED_OIL=aged('ab452d')
SOOT=aged('34474a')


def spindle(g,x0,x1,r,m,n=None,closed=True):
    g.cyl((x0,0.,H),(x1,0.,H),r,m,n or choose(g,24,12,8),caps=closed)


def bedplate(g):
    g.box((.013,0.,.291),(12.48,4.935,.293),BLISTER,.073,solid=True)
    # The swept volume of the wheel belongs to the engine. A stepped proxy
    # follows the circumference, keeping the corners open around the guard.
    for y,z in ((4.148,1.752),(3.327,3.291),(1.754,4.183)):
        volume(g,-3.92,-2.48,-.5*y,.5*y,H-z*.5,H+z*.5)
    for x,w in ((-4.879,1.589),(.424,5.483),(4.247,1.426)):
        g.box((x,0.,.816),(w,2.138,.893),CAST,.077,solid=True)
        if g.mid:
            g.box((x,0.,.551),(w+.229,2.427,.253),BOILER)
            for s in BOTH:
                g.box((x,s*.821,1.29),(w+.079,.529,.811),STEAM)
                if g.near:
                    for side in BOTH:
                        u=x+.371*w*side
                        g.box((u,1.149*s,.764),(.29,.335,.384),DUSK)
                        cylinder(g,u,1.219*s,.916,1.061,.076,LAMINA,6)
    if g.mid:
        for side in BOTH:
            y=side*2.174
            g.box((.019,y,.429),(12.049,.239,.083),DUSK)
            if g.near:
                for i in range(24):
                    x=-5.729+.497*i
                    g.face((x,y,.477),(.412,0,0),(0,.187,0),MARKER if i%2 else IVORY,Z)
                for x in (-5.916,5.916):
                    g.box((x,side*1.596,.534),(.319,.677,.231),BLISTER)
                    g.box((x,side*1.601,.68),(.183,.359,.081),PILOT)
    if g.near:
        walkrail(g,line((-5.974,-2.397),(5.898,-2.397)),.442,MARKER,CAST)
        walkrail(g,line((-5.989,2.356),(-1.869,2.356)),.442,MARKER,CAST)


def bearing(g,x,sign):
    """Split pillow block on a bolted sole with the oil feed just above it."""
    g.box((x,0.,1.966),(.963,1.644,1.682),BOILER,.096,solid=True)
    spindle(g,x-.493,x+.493,.827,BOILER,choose(g,16,10,6))
    if not g.mid:return
    g.box((x,0.,H-.087),(1.088,1.982,.211),STEAM)
    a=x+.498*sign
    spindle(g,a,a+.063*sign,.763,CAST,16)
    if g.near:
        spindle(g,a+.041*sign,a+.117*sign,.586,IRON,18)
        spindle(g,a+.105*sign,a+.141*sign,.391,SOOT,18)
        spindle(g,a+.117*sign,a+.153*sign,.246,STEEL,14)
        for i in range(10):
            t=tau*i/10
            p=a+.045*sign,.651*cos(t),H+.651*sin(t)
            g.cyl(p,add(p,(.109*sign,0.,0.)),.049,WORN,6,smooth=False)
        for s in BOTH:
            for d in BOTH:
                cylinder(g,x+.297*d,.884*s,H-.099,H+.177,.073,LAMINA,6)
        cylinder(g,x,.023,H+.731,H+.971,.099,CAST,10)
        cylinder(g,x,.023,H+.926,H+1.116,.141,COPPER,10)


def coils(g):
    """Stepped laminated iron and exposed copper windings on a stationary drum."""
    g.solid((.993,0.,H),(6.131,3.321,3.315))
    n=choose(g,24,12,8)
    spindle(g,-2.331,4.231,1.243,SOOT,n)
    spindle(g,-2.119,-1.92,1.447,BRINE,n)
    spindle(g,-1.884,.269,1.349,COPPER,n)
    spindle(g,.321,3.116,1.812,LACQUER,n)
    spindle(g,3.174,3.663,1.464,STEAM,n)
    for x in (.321,3.107):
        spindle(g,x-.13,x+.159,1.871,CAST,n)
    if not g.mid:return
    # The narrow interleaved bands remain legible as the separate rotor spins.
    for j in range(9 if g.near else 5):
        x=-1.876+(.22 if g.near else .411)*j
        spindle(g,x,x+.116,1.419,WIRE,n,False)
        if g.near:
            spindle(g,x+.116,x+.169,1.412,TARNISH,n,False)
    for a in range(12 if g.near else 6):
        with g.frame((0.,0.,H),roll=360*a/(12 if g.near else 6)):
            g.box((-.891,1.443,0.),(2.139,.089,.147),DUSK)
            g.box((1.716,1.832,0.),(2.649,.139,.174),STEAM)
            if g.near:
                for x in (.551,2.966):
                    g.box((x,1.842,0.),(.163,.221,.309),LAMINA)
                for j in range(2):
                    g.box((1.741,1.824,.296+.146*j),(2.283,.036,.087),BOILER)
                p=(.17,1.648,0.)
                g.cyl(p,add(p,(-.114,0.,0.)),.066,LAMINA,6,smooth=False)
                g.cyl((3.212,1.712,0.),(3.399,1.712,0.),.079,STEEL,6,smooth=False)
    if g.near:
        with g.frame((1.671,1.946,H),yaw=-90):
            g.box((.013,0.,0.),(.133,2.037,.796),BAY,.048)
            g.sign(-.059,0.,0.,1.911,.711,DUSK)
            text(g,-.063,.226,.103,'UNIT 07',.203,SALTWHITE,1.851,3.618)
            text(g,-.064,.226,-.151,'GENERATOR',.083,MARKER,1.841,3.583)
            work_badge(g,-.064,-.619,.043,.446)
            for s in BOTH:
                for t in BOTH:
                    g.cyl((-.063,s*.894,t*.298),(-.084,s*.894,t*.298),.022,STEEL,6)
        for x in (.821,2.387):
            g.box((x,0.,4.517),(.483,.771,.312),CAST,.041)
            g.loop((x,0.,4.746),Y,.224,.068,MARKER,16,6,start=0.,end=pi)


def return_line(g):
    """Two lines vanish into the auxiliary well and feed the turbine casing."""
    if not g.mid:
        g.cyl((3.982,-.093,3.884),(3.982,-.093,6.351),.406,CORROSION,6)
        g.cyl((3.982,-.093,6.351),(3.982,-4.593,6.351),.413,CORROSION,6)
        return
    tube(g,[(3.982,-.093,3.342),(3.982,-.093,6.351),(3.982,-4.593,6.351),
            (-1.991,-4.593,6.351),(-1.991,-4.593,-.046)],.454,CORROSION,
        n=choose(g,12,7,5),bends=5 if g.near else 2,bands=g.near,solid=True)
    turret_base(g,-1.991,-4.593,.497,.824,47)
    if g.near:
        tube(g,[(2.669,.073,4.227),(2.669,.073,5.814),(2.669,-3.851,5.814),
                (-.717,-3.851,5.814),(-.717,-3.851,.155)],.227,INSULATION,
            n=9,bends=3,bands=False,solid=True)
        joint(g,(-.717,-3.851,1.614),Z,.229,TARNISH)
        for x,y,r,z in ((-1.991,-4.593,.456,1.797),(-.717,-3.851,.225,1.276)):
            with g.frame((x,y,z),yaw=90):
                g.cyl((-.087,0.,0.),(-r-.298,0.,0.),r*.677,CAST,10)
                handwheel(g,(-r-.413,0.,0.),NX,.367,MARKER if x< -1. else VERMILION)
                g.cyl((.012,0.,r),(.012,0.,r+.632),.071,STEEL,8)
                dial(g,(-r+.058,0.,r+.523),.196,27)
                g.cyl((.019,0.,r+.523),(-r+.086,0.,r+.523),.068,STEEL,9)
        for x in (-.742,2.597):
            g.box((x,-4.176,5.469),(.224,2.124,.244),STEAM)
            g.box((x,-4.876,2.897),(.182,.214,5.377),CAST,solid=True)
            g.beam((x,-4.871,4.423),(x,-3.849,5.429),.091,.119,TARNISH)
        for s in BOTH:
            g.box((3.947,-.097+.517*s,3.916),(.983,.211,.569),MACHINERY,.053)


def readout(g,x,y,z,seed):
    """A local recorder with three live traces, an old alarm light and paper roll."""
    g.sign(x,y,z,.804,.441,SCREEN)
    for i in range(7):
        v=z-.171+.057*i
        g.sign(x-.001,y,v,.773,.003,STEAM.tint(.673))
    for k in range(3):
        path=[]
        for i in range(15):
            u=y-.34+.048*i
            v=z-.114+.111*k+.023*sin(i*.713+k+seed)+.0151*noise(i,k)
            if i==(seed+4)%8+4:v+=.046
            path.append((u,v))
        for a,b in zip(path,path[1:]):
            trace(g,x-.003,a,b,.012,DISPLAY if k!=1 else STANDBY)
    for i in range(4):
        g.sign(x-.004,y-.217+.156*i,z-.183,.131,.011,STANDBY if i==seed%4 else STEAM)


def dispatch(g):
    """Operator's workstation painted to match the generating set."""
    with g.frame((.267,3.347,FLOOR),yaw=-90):
        g.box((0.,0.,.479),(.971,4.172,.953),STEAM,.043,solid=True)
        g.box((.118,0.,1.431),(.53,4.177,1.174),DUSK,.051,solid=True)
        if not g.mid:return
        g.box((-.061,0.,.936),(1.106,4.369,.106),LAMINA)
        if not g.near:return
        for s in BOTH:
            g.sign(-.49,s*1.118,.489,1.881,.706,BOILER)
            for i in range(5):
                g.sign(-.494,s*1.119,.678-.046*i,1.536,.027,DUSK)
            g.box((-.523,s*.291,.344),(.089,.146,.069),STEEL)
        for j in range(3):
            y=(j-1)*1.378
            g.box((-.157,y,1.497),(.083,1.303,.889),CAST,.017)
            g.sign(-.202,y,1.499,1.257,.837,WORN if j==2 else SOOT)
            if j<2:
                readout(g,-.209,y+.087,1.567,4+j)
                text(g,-.216,y+.081,1.232,'FLOW' if j==0 else 'OUTPUT',.086,IVORY,1.731,3.471)
                for k in range(5):
                    g.box((-.232,y-.467,1.803-.117*k),(.087,.114,.069),
                          STANDBY if k==j else BOILER)
            else:
                for i in BOTH:
                    dial(g,(-.252,y+.283*i,1.584),.218,43*i)
                g.sign(-.206,y,1.246,1.118,.161,DUSK)
                text(g,-.214,y,1.247,'PRESSURE',.097,SALTWHITE,1.627,3.711)
        # Three labelled selector rows, a pencil and the shift's handwritten log.
        for j in range(3):
            for i in range(8):
                y=-1.814+.146*i
                g.box((-.296-j*.103,y,1.011),(.076,.097,.051),
                      PILOT if i==3+j else VERMILION if not i else CAST)
        g.box((-.544,-1.359,1.021),(.096,.329,.059),DUSK)
        g.sign(-.596,-1.358,1.018,.267,.021,PILOT)
        paperwork(g,(-.364,.216,.994),7,3)
        g.box((-.387,1.366,1.017),(.317,.569,.043),DUSK,.013)
        for j in range(4):
            for i in range(8):
                g.face((-.291-.057*j,1.183+.054*i,1.041),(.039,0,0),(0,.042,0),IVORY if i%3 else CAST,Z)
        g.box((.041,0.,2.027),(.787,4.316,.171),STEAM)
        strip(g,(-.276,0.,2.007),3.765,TUBE)


def train(g):
    g.part('engine','wall')
    with g.frame((0.,-6.2,0.)):
        bedplate(g)
        # The two stubs terminate outside the swept flange except at the axle.
        spindle(g,-4.51,-3.876,.197,STEEL)
        spindle(g,-2.524,-1.917,.201,STEEL)
        bearing(g,-4.973,-1)
        bearing(g,4.682,1)
        coils(g)
        return_line(g)
        dispatch(g)
