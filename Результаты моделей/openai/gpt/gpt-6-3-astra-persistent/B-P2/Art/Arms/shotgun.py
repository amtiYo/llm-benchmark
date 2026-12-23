"""Gannet 12. A short field shotgun with a trussed stock, shell caddy and armored wide window."""
from hands import *
from stores import hull,SHELL_BRASS,REDPOLY
from carbine import grip,guard

UMBRA=M((127,105,79),.566,.296,'paint',.754,.255)
CLAY=M((111,88,68),.529,.317,'paint',.829,.275)
HEAT=M((74,72,64),.499,.414,'cast',.779,.242)
PLASTIC=M((60,59,53),.745,.066,'poly',.749,.169)
SHIELD=M((73,77,73),.524,.314,'cast',.751,.238)
RELEASE=M((164,86,47),.538,.434,'paint',.67,.184)
INK=M((31,33,32),.586,.213,'cast',.591,.092)
TEAL=M((28,51,57),.158,.512,None,.12,.02)
L_SHIFT=(-1.5,0,-.42)
L_ELBOW=(-5.414,-28.494,-20.47)

def hinge_stock(g):
    # Side-hinged skeleton with stepped elastomer cheek and anti-slip shoulder pad.
    box(g,(-7.277,0,-.582),(3.287,4.236,4.613),PLASTIC,b=.228,r=.547,axis='x')
    cyl(g,'z',(-7.821,1.756,-.447),1.004,4.861,HEAT,b=.116,n=16)
    box(g,(-9.678,0,-1.082),(2.164,4.731,5.917),UMBRA,b=.213,r=.487,axis='x')
    beam_profile=[(-28.185,-2.131),(-23.54,-2.321),(-19.644,-1.516),(-10.121,-1.382),
                  (-9.613,-1.026),(-9.685,.781),(-11.289,1.385),(-27.704,1.134)]
    profile(g,'y',beam_profile,-1.787,1.787,UMBRA,b=.193,r=.28,steps=2)
    foot=[(-29.547,-9.938),(-26.441,-9.321),(-23.161,-8.582),(-19.186,-6.387),(-13.186,-4.516),
          (-10.191,-4.171),(-9.633,-2.429),(-12.516,-2.7),(-18.514,-4.561),(-22.894,-6.693),(-26.263,-7.143),(-26.841,-1.719),(-29.544,-1.284)]
    profile(g,'y',foot,-1.29,1.29,UMBRA.tint(.904),b=.153,r=.315,steps=2)
    profile(g,'y',[(-29.897,-10.513),(-28.317,-10.217),(-27.961,.835),(-28.463,1.739),(-29.966,1.614)],-1.752,1.752,HEAT,b=.202,r=.255,steps=2)
    pad=[(-31.589,-10.806),(-30.984,-10.871),(-29.466,-10.682),(-29.62,1.721),(-30.711,1.729),
         (-31.539,.876),(-31.329,-3.86),(-31.407,-8.117),(-31.814,-10.18)]
    profile(g,'y',pad,-2.192,2.192,RUBBER,b=.257,r=.412,steps=2)
    cheek=[(-2.482,-1.26),(-2.58,-.103),(-2.123,1.137),(-1.296,1.788),(1.296,1.788),(2.123,1.137),(2.58,-.103),(2.482,-1.26)]
    profile(g,'x',cheek,-28.317,-12.861,PLASTIC,b=.219,r=.411,steps=2)
    box(g,(-25.546,0,-5.444),(1.891,2.934,6.772),UMBRA,b=.22)
    if g.low:return
    for j in range(10):
        z=-9.717+1.079*j
        box(g,(-31.387-.004*(z+4.124)**2,0,z),(.397,3.951,.368),GRIP,b=.068,r=.143,axis='x',steps=2)
    for s in (-1,1):
        cy=s*2.388
        box(g,(-21.06,cy,-.691),(11.961,.361,.702),PLASTIC.tint(.881),b=.079,r=.292,axis='y',steps=2)
        for x in (-25.78,-16.418):
            screw(g,mul(Y,s),(x,cy+s*.208,-.698),r=.184,kind='torx')
        for x,z in ((-28.68,-7.783),(-28.68,-2.339),(-11.037,-.404)):
            screw(g,mul(Y,s),(x,1.796*s,z),r=.308,m=GUN,kind='hex',ring=True)
        cyl(g,'y',(-24.911,1.362*s,-6.883),.954,1.369,HEAT,b=.121,n=16)
        cyl(g,'y',(-24.911,2.041*s,-6.883),.586,.101,SLOT,b=.041,n=16)
        screw(g,mul(Y,s),(-9.652,2.358*s,-2.469),r=.361,m=BLACK,kind='hex',out=.101)
        box(g,(-9.673,s*2.37,.499),(1.136,.119,1.419),CLAY,b=.039,r=.227,axis='y',steps=2)
    box(g,(-7.468,-2.313,-.489),(1.911,.633,2.339),GUN,b=.121,r=.398,axis='y')
    for j in range(4):box(g,(-7.483,-2.64,-1.128+j*.446),(1.334,.091,.149),DARK)
    for z in (-1.671,.719):cyl(g,'z',(-7.821,1.756,z),1.037,.101,DARK,n=16)
    screw(g,Z,(-7.821,1.756,2.017),r=.65,kind='hex',out=.076)
    screw(g,Z,(-9.797,-1.471,1.899),r=.339,kind='torx',out=.081,ring=True)

def shell_caddy(g):
    # Four familiar red hulls peeking over the elastic. The stamped tops are visible from the eye.
    c=(2.76,-2.282,-.045)
    box(g,c,(10.616,.163,4.834),DARK,b=.061,r=.277,axis='y',steps=2)
    box(g,add(c,(0,-.288,-.012)),(10.49,.62,4.71),CORD.tint(.816),b=.146,r=.313,axis='y',steps=2)
    for j in range(4):
        x=-.862+2.403*j
        z=(.126,-.081,.167,.052)[j]
        with g.group(at=(x,-3.716,z),rot=(-90,0,(3,37,-11,27)[j])):
            hull(g)
        if g.low:
            cyl(g,'z',(x,-3.716,-.568),1.122,2.882,NYLON,n=10)
            continue
        band=NYLON._replace(tile='cord')
        # Wide webbing arcs across the shells and flattens against the rear plate.
        rings=[];tex=[]
        for zz,r in ((-2.214,1.042),(-2.093,1.147),(-1.927,1.158),(.479,1.136),(.637,1.065)):
            row=[(x-r*.94,-2.714,zz),(x-r,-3.448,zz)]
            for k in range(11):
                a=mix(pi,2*pi,k/10)
                row.append((x+r*cos(a),-3.716+r*sin(a),zz+.047*sin(4.09*a+j)))
            row+=[(x+r,-3.448,zz),(x+r*.94,-2.714,zz)]
            rings.append(row)
            tex.append([uv(band,.42*i-2.98,zz) for i in range(len(row))])
        ribbon(g,rings,band,closed=False,tex=tex)
        for row in (rings[1],rings[-2]):thread(g,row,TAPE.tint(1.267),r=.031,step=.282)
        if j<3:
            box(g,(x+1.199,-3.401,-.756),(.209,1.279,2.771),CORD,b=.077)
        if j==0:
            with g.group(at=(x,-3.716,z)):
                # Red molded witness band under the elastic.
                cyl(g,'z',(0,0,-2.523),1.011,.124,REDPOLY.tint(.848),b=.032,n=18)
    if g.low:return
    for x in (-2.09,7.595):
        for z in (-1.912,1.708):screw(g,NY,(x,-2.926,z),r=.195,m=GUN,kind='torx',out=.064)
    # Sewn pull loop and a tucked edge
    box(g,(8.318,-2.677,-.443),(1.411,.251,1.917),CORD,b=.082)
    frame(g,'z',(9.04,-2.73,-.437),1.623,.887,1.528,.471,.208,REAR,b=.05,steps=3)

def chassis(g):
    # Broad upper extrusion, lower flare and separate ejector panel.
    p=[(-2.271,-1.873),(-1.819,-2.542),(1.819,-2.542),(2.271,-1.873),(2.271,1.21),
       (1.496,2.139),(-1.496,2.139),(-2.271,1.21)]
    profile(g,'x',p,-6.412,18.442,UMBRA,b=.137,r=.177,steps=2)
    lower=[(-6.48,-1.883),(-5.543,-3.735),(-2.185,-4.763),(6.341,-5.178),(6.79,-7.862),
           (7.379,-9.205),(16.473,-8.57),(17.927,-4.64),(18.414,-1.483)]
    profile(g,'y',lower,-1.943,1.943,CLAY,b=.153,r=.241,steps=2)
    box(g,(6.241,0,2.073),(23.462,3.169,.683),HEAT,b=.094,r=.221,axis='z',steps=2)
    rail(g,-4.611,17.503,2.312,GUN,w=2.24)
    box(g,(6.131,2.263,-.109),(21.169,.193,2.007),DARK,b=.082,r=.659,axis='y',steps=3)
    p=[(7.088,-8.347),(7.096,-6.339),(8.094,-2.469),(17.601,-2.461),(16.717,-7.622)]
    for s in (-1,1):
        profile(g,'y',p,min(1.914*s,2.169*s),max(1.914*s,2.169*s),UMBRA,b=.104,r=.227,steps=2)
        box(g,(4.379,s*2.234,-1.797),(25.41,.379,.313),CLAY,b=.071)
        with g.group(rot=(4,0,0),pivot=(11.905,0,-8.775)):
            box(g,(11.905,1.829*s,-8.775),(10.616,1.087,1.012),HEAT,b=.15,r=.293,axis='y',steps=2)
        mark(g,'shotgun',(12.551,s*2.195,-6.678),4.664,1.644,'l' if s<0 else 'r')
    # Marks stay legible on the world pickup.
    mark(g,'gannet',(13.178,-2.311,.116),6.847,1.197)
    shell_caddy(g)
    if g.low:return
    box(g,(5.963,2.362,-.139),(20.437,.072,1.513),SLOT,r=.631,axis='y',steps=2)
    box(g,(11.408,-2.272,-1.144),(4.311,.1,.375),CLAY.tint(.827),b=.026)
    mark(g,'uid',(11.398,-2.339,-1.153),3.051,.275)
    for s in (-1,1):
        # Contoured rocker, release tab and witness marks
        cyl(g,'y',(-1.346,2.089*s,-3.613),.697,.546,BLACK,n=18,b=.079)
        with g.group(rot=(-7,0,0),pivot=(-1.317,0,-3.613)):
            box(g,(-2.624,2.546*s,-3.612),(3.637,.46,.74),HEAT,b=.128,r=.292,axis='y')
            for j in range(5):box(g,(-4.083+j*.393,2.783*s,-3.631),(.168,.087,.527),DARK)
        for x in (-2.403,-.219):
            cyl(g,'y',(x,2.003*s,-3.496),.168,.186,GRAY if x< -1. else RELEASE,b=.026,n=10)
        screw(g,mul(Y,s),(-1.346,2.786*s,-3.606),r=.371,kind='torx',angle=s*.717,out=.077)
        for x,z,r in ((-5.032,-3.113,.346),(1.361,-3.446,.264),(5.171,-3.588,.379)):
            screw(g,mul(Y,s),(x,1.964*s,z),r=r,m=GUN,kind='hex' if r>.29 else 'pin',ring=True,out=.116)
        for x,z in ((-5.677,.34),(-3.727,-.64),(17.321,-.111)):
            screw(g,mul(Y,s),(x,2.311*s,z),r=.384,m=STEEL,kind='torx',ring=True,out=.131,angle=x)
        for x in (9.124,15.898):
            screw(g,mul(Y,s),(x,2.194*s,-3.498),r=.364,m=GUN,kind='hex',ring=True,out=.112)
        box(g,(12.398,s*2.216,-4.29),(5.775,.195,1.182),CLAY,b=.072,r=.223,axis='y',steps=2)
        mark(g,'long',(12.398,s*2.331,-4.268),4.797,.886,'l' if s<0 else 'r')
        for x in (7.767,15.862):
            screw(g,mul(Y,s),(x,s*2.387,-8.746+(x-11.9)*.071),r=.205,m=STEEL,kind='torx')
        box(g,(6.867,2.158*s,-4.073),(1.614,.661,2.599),HEAT,b=.109,r=.398,axis='y')
        box(g,(6.732,2.517*s,-4.331),(1.516,.262,1.718),GUN,b=.07,r=.332,axis='y')
        for j in range(4):box(g,(6.738,2.66*s,-4.888+j*.36),(1.132,.101,.142),DARK)
    box(g,(-5.941,0,1.947),(1.637,3.119,.621),HEAT,b=.104,axis='x')
    for j in range(3):box(g,(-6.775,0,1.797+.183*j),(.111,2.319,.093),STEEL)
    # Sight adjustment screws and non-reflective spine
    for x in (-3.377,-1.38,15.073):screw(g,Z,(x,0,2.971),r=.275,m=BLACK,kind='hex')

def charging(g):
    box(g,(9.772,2.384,-.079),(12.47,.179,1.307),STEEL,b=.081,r=.363,axis='y')
    cyl(g,'y',(6.423,2.953,-.051),.632,1.244,GUN,b=.09,n=16)
    cyl(g,'y',(6.423,4.384,-.051),.922,1.877,DULL,b=.135,n=16)
    if g.low:return
    for j in range(4):cyl(g,'y',(6.423,3.819+j*.389,-.051),.977,.163,HEAT,b=.038,n=14)
    screw(g,Y,(6.423,5.354,-.051),r=.638,m=STEEL,kind='torx',out=.093)
    box(g,(11.437,2.493,-.072),(.618,.102,1.032),INK,b=.036)
    box(g,(13.663,2.492,-.083),(2.431,.079,.586),DARK,b=.033,r=.231,axis='y',steps=2)

def action_guard(g):
    # Slotted upper sun shield and stippled lower handguard. Open passages and a dark barrel read through.
    cyl(g,'x',(36.277,0,0),1.451,38.129,HEAT,b=.097,n=24)
    cyl(g,'x',(33.733,0,-2.14),.814,32.273,BLACK,b=.076,n=18)
    profile(g,'x',[(-2.482,-1.167),(-1.378,-3.427),(1.378,-3.427),(2.482,-1.167),(2.493,.32),(-2.493,.32)],
            18.412,42.764,PLASTIC,b=.211,r=.471,steps=2)
    for x,w in ((18.782,1.951),(42.788,1.288)):
        profile(g,'x',[(-2.318,-1.445),(-1.462,-3.165),(1.462,-3.165),(2.318,-1.445),(2.318,.755),
               (1.581,1.993),(-1.581,1.993),(-2.318,.755)],x-w*.5,x+w*.5,HEAT,b=.107,r=.269,steps=2)
    for s in (-1,1):
        # Folded metal flanks, upper ventilation windows and lower grooves.
        p=[(-2.334,-.537),(-2.452,.326),(-1.376,1.934),(-.987,1.893),(-2.233,-.607)]
        p=[(x*s,z) for x,z in p]
        for j in range(8):
            x=19.542+3.156*j
            with g.group(at=(x,0,0)):
                profile(g,'x',p,-.373,.373,CLAY,b=.039)
        box(g,(30.61,s*2.293,.062),(23.535,.453,.658),CLAY,b=.078,axis='x')
        box(g,(30.61,s*1.424,1.733),(23.459,.428,.706),CLAY,b=.08,axis='x')
        for x in (21.797,39.694):
            box(g,(x,2.411*s,-.682),(3.511,.373,1.63),HEAT,b=.097,r=.36,axis='y',steps=2)
            for dx in (-.857,.857):
                screw(g,mul(Y,s),(x+dx,2.626*s,-.671),r=.344,m=GUN,kind='torx',out=.122)
        box(g,(29.963,2.407*s,-.754),(12.861,.492,1.741),GRIP,b=.142,r=.39,axis='y',steps=2)
        if not g.low:
            for j in range(11):
                x=24.951+j
                with g.group(at=(x,2.53*s,-1.328),rot=(16,0,0)):
                    box(g,(0,0,.49),(.459,.474,1.736),PLASTIC,b=.071,r=.193,axis='y',steps=2)
            for j in range(5):
                x=33.339+j*1.614
                box(g,(x,1.85*s,-2.392),(.573,.449,.601),HEAT,b=.121,axis='x')
    box(g,(30.822,0,1.968),(23.681,2.777,.339),CLAY,b=.073)
    if not g.low:
        for j in range(8):
            box(g,(20.561+j*2.93,0,2.132),(1.927,1.146,.092),DARK,b=.04,r=.393,axis='z',steps=2)
    # Molded fore and rear stops under the grip.
    p=[(20.441,-2.379),(20.722,-4.828),(21.884,-5.524),(23.027,-5.341),(24.021,-3.476),(37.365,-3.338),
       (38.091,-4.446),(39.771,-4.328),(40.743,-2.584)]
    profile(g,'y',p,-1.443,1.443,PLASTIC,b=.176,r=.237,steps=2)
    rail(g,38.183,43.211,2.01,GUN)
    profile(g,'x',[(-1.867,-1.431),(-1.118,-2.993),(1.118,-2.993),(1.867,-1.431),
                   (1.867,.719),(1.223,1.549),(-1.223,1.549),(-1.867,.719)],46.876,48.48,HEAT,b=.109,r=.239,steps=2)
    cyl(g,'x',(49.327,0,-2.087),.918,1.953,HEAT,b=.107,n=16)
    # Short castellated muzzle shroud with an open, soot-blackened mouth.
    cyl(g,'x',(53.876,0,0),1.675,1.442,HEAT,b=.086,n=8,smooth=False,offset=pi/8)
    tube(g,'x',(57.057,0,0),1.866,1.077,5.886,BLACK,b=.108,n=24,inside=SLOT)
    cyl(g,'x',(57.163,0,0),1.117,.063,SLOT,n=14)
    if not g.low:
        for j in range(8):
            with g.group(rot=(0,0,j*45)):
                box(g,(57.118,0,1.858),(2.691,.658,.109),SLOT,b=.041,r=.317,axis='z',steps=2)
        for k in (54.841,55.375,59.432):
            tube(g,'x',(k,0,0),1.949,1.82,.262,HEAT,b=.047,n=22)
        for zz in (-1.883,.121):
            for s in (-1,1):
                screw(g,mul(Y,s),(47.563,1.755*s,zz),r=.345,m=STEEL,kind='hex',out=.135)
        knurl(g,'x',(50.326,0,-2.087),.937,.715,BLACK,n=12)
        for s in (-1,1):screw(g,mul(Y,s),(22.289,1.456*s,-4.203),r=.366,m=GUN,kind='hex',ring=True)
    # Protected post above the forward rail. Keep the side lug clear for the lamp.
    box(g,(40.395,0,2.878),(3.655,2.368,.585),BLACK,b=.093)
    for s in (-1,1):
        profile(g,'y',[(39.183,3.126),(39.271,3.854),(40.839,4.632),(41.768,4.451),(41.608,3.031)],
                min(s*.811,s*1.199),max(s*.811,s*1.199),GUN,b=.084,r=.127,steps=2)
    cyl(g,'z',(40.679,0,3.719),.204,1.117,BLACK,b=.031,n=10)
    cyl(g,'z',(40.679,0,4.191),.209,.181,GRAY,b=.019,n=10)
    for side in (-1,1):
        box(g,(40.737,side*2.319,-.256),(4.234,.438,1.624),HEAT,b=.099)
        for k in range(4):
            box(g,(39.173+1.037*k,side*2.633,-.256),(.582,.349,1.814),GUN,b=.053)

def magazine(g):
    p=[(7.716,-5.283),(16.211,-5.269),(16.586,-13.02),(17.522,-18.733),(18.951,-23.313),
       (10.893,-25.669),(9.267,-20.408),(8.218,-14.207)]
    profile(g,'y',p,-1.72,1.72,PLASTIC,b=.298,r=.414,steps=2)
    with g.group(rot=(16,0,0),pivot=(14.996,0,-24.396)):
        box(g,(14.996,0,-24.396),(9.257,4.132,1.667),INK,b=.149,r=.646,axis='z')
        box(g,(14.996,0,-23.759),(9.042,3.893,.687),HEAT,b=.072)
        if not g.low:
            for s in (-1,1):
                for i in range(6):box(g,(11.876+i*1.231,s*2.087,-24.486),(.551,.089,.849),HEAT,b=.034)
    with g.group(rot=(10,0,0),pivot=(13.081,0,-17.832)):
        box(g,(13.081,0,-17.832),(8.75,3.838,3.319),CORD,b=.167,r=.417)
        for s in (-1,1):mark(g,'mag08',(13.097,1.979*s,-17.821),2.627,1.731,'l' if s<0 else 'r')
    # Rib cage and two red shell count windows.
    for s in (-1,1):
        with g.group(rot=(5.4,0,0),pivot=(12.41,0,-12.265)):
            box(g,(12.41,1.71*s,-12.265),(6.843,.202,4.629),GRIP,b=.078,r=.39,axis='y',steps=2)
            for j in range(3):
                box(g,(10.865+j*1.833,1.83*s,-12.133),(.839,.177,4.759),HEAT,b=.062,r=.404,axis='y',steps=2)
            box(g,(15.038,1.849*s,-12.147),(1.475,.19,4.152),BLACK,b=.063,r=.46,axis='y',steps=2)
            if not g.low:
                for j in range(2):
                    cyl(g,'x',(15.046,s*1.803,-13.075+j*1.823),.435,1.006,REDPOLY.tint(.884),b=.072,n=12)
                box(g,(12.271,1.943*s,-15.268),(8.021,.239,.393),HEAT,b=.079)
        for j in range(3):
            with g.group(at=(14.161+j*.194,1.762*s,-20.298-j*.923),rot=(13,0,0)):
                box(g,O,(7.809,.309,.469),HEAT,b=.071,r=.213,axis='y',steps=2)
        if not g.low:
            box(g,(12.029,1.754*s,-8.916),(8.193,.249,.353),HEAT,b=.056)
    if g.low:return
    # Red hull seen briefly as the replacement box comes into frame.
    box(g,(11.941,0,-5.558),(8.267,3.291,1.504),BLACK,b=.215)
    with g.group(at=(11.981,0,-4.511)):hull(g)
    for s in (-1,1):
        box(g,(11.941,1.303*s,-4.332),(7.921,.683,1.387),HEAT,b=.079,r=.243,axis='y',steps=2)

def arcade(g):
    # A thin lens carrier floats within a separate reinforced wrap-around impact guard.
    with g.group(at=(3.25,0,8)):
        rail_mount(g,3.586,-5.284,8.514,width=4.217,side=1)
        p=[(-1.033,-4.422),(7.653,-4.422),(8.413,-3.93),(8.413,-2.858),(7.969,-2.451),
           (5.634,-2.193),(-.643,-2.193),(-1.086,-2.767)]
        profile(g,'y',p,-2.386,2.386,BLACK,b=.141,r=.181,steps=2)
        box(g,(2.634,0,-2.511),(6.853,5.476,.731),SHIELD,b=.139,r=.363)
        def pane(k):
            # Chamfers along the sight corners preserve peripheral vision.
            path=[(-2.569+k*.39,-2.351+k),(2.569-k*.39,-2.351+k),(3.583-k,-1.337+k*.34),
                  (3.446-k,1.581-k*.38),(2.451-k*.37,2.584-k),(-2.451+k*.37,2.584-k),
                  (-3.446+k,1.581-k*.38),(-3.583+k,-1.337+k*.34)]
            if g.low:return path
            return roundpath(path,.307 if k>.4 else .463,3)
        def layer(a,b,x0,x1,outside,inside,bevel=.049,lip=None):
            A=pane(a);B=pane(b)
            if g.low:
                bands(g,'x',O,[(x0,A,outside),(x1,A,outside),(x1,B,inside),(x0,B,outside)])
            else:
                r=bevel;C=pane(a+r);D=pane(b-r)
                bands(g,'x',O,[(x0,C,outside.tint(1.19)),(x0+r,A,outside),(x1-r,A,outside.tint(1.16)),
                               (x1,C,outside),(x1,D,inside),(x1-r,B,inside),(x0+r,B,inside.tint(.887)),(x0,D,lip or outside)])
        layer(0,.263,-.213,4.996,SHIELD,HEAT,bevel=.052)
        layer(.403,.756,.172,4.798,INK,BLACK,bevel=.072,lip=GUN)
        layer(.777,.886,.737,4.336,DARK,TEAL,bevel=.023)
        # Emitter electronics, rubber face and adjustment switch covers.
        box(g,(-1.025,0,-3.416),(.354,4.727,1.562),HEAT,b=.123,r=.271,axis='x')
        box(g,(-1.223,0,-3.421),(.163,4.514,1.392),INK,b=.056,r=.351,axis='x')
        cyl(g,'x',(6.679,1.622,-2.974),1.275,4.237,SHIELD,b=.1,n=19)
        cyl(g,'x',(8.613,1.622,-2.974),1.313,1.061,BLACK,b=.081,n=17)
        if g.low:
            mark(g,'azimuth',(-1.326,0,-3.311),2.21,.673,'back')
            return
        # Iridescent colored inner edge, no opaque geometry across the aperture.
        layer(.891,.979,1.938,2.246,TEAL,TEAL.tint(1.62),bevel=.017)
        layer(.84,.941,4.324,4.579,BLACK,DARK,bevel=.019)
        for s in (-1,1):
            # Rubberized pads and colored witness lines within the protective feet.
            box(g,(2.397,2.851*s,-2.201),(5.186,.613,1.771),SHIELD,b=.103,r=.264,axis='y')
            for x1 in (.415,4.149):
                screw(g,mul(Y,s),(x1,3.162*s,-2.444),r=.414,m=GUN,kind='torx',out=.134,angle=.673*x1,ring=True)
            for x1 in (.394,3.808):
                screw(g,mul(Y,s),(x1,3.524*s,.377),r=.309,m=GUN,kind='hex',out=.116)
            for j in range(3):
                with g.group(at=(1.376+j*.631,3.529*s,.187),rot=(18,0,0)):
                    box(g,O,(.25,.126,1.432),HEAT,b=.051,r=.117,axis='y',steps=2)
            # Round fasteners brace each end of the angled brow.
            with g.group(at=(1.083,2.916*s,2.091),rot=(0,0,s*43)):
                box(g,(1.187,0,0),(4.36,.993,.144),SHIELD.tint(.904),b=.042,r=.329,axis='z',steps=2)
                for x1 in (-.351,2.722):screw(g,Z,(x1,0,.087),r=.249,m=STEEL,kind='torx',out=.052)
            box(g,(-.229,1.932*s,2.443),(.089,.49,.088),GRAY)
            box(g,(-.224,3.379*s,-.62),(.089,.099,.472),GRAY)
            box(g,(-1.344,1.518*s,-3.426),(.24,1.097,1.051),RUBBER,b=.071,r=.186,axis='x')
            mark(g,'btn1' if s>0 else 'btn2',(-1.481,1.518*s,-3.429),.751,.746,'back')
        mark(g,'azimuth',(-1.32,0,-3.295),1.749,.545,'back')
        # Signal lamp and index bar.
        box(g,(-1.335,0,-3.877),(.064,1.687,.134),BLACK,b=.025)
        for j in range(4):box(g,(-1.382,-.582+.391*j,-3.87),(.03,.259,.095),GUN if j>1 else CYAN.tint(.566))
        for x1 in (1.387,2.777,4.161):box(g,(x1,0,2.583),(.197,3.957,.079),HEAT,b=.022)
        box(g,(2.329,0,2.616),(3.671,1.288,.156),SHIELD,b=.065,r=.324,axis='z')
        mark(g,'serial2',(2.33,0,2.71),3.037,.441,'top',rot=90)
        knurl(g,'x',(8.836,1.622,-2.974),1.313,.773,BLACK,n=18,b=.086)
        screw(g,X,(9.267,1.622,-2.974),r=.913,m=HEAT,kind='slot',angle=-23,out=.084)
        with g.group(at=(6.777,-2.379,-3.02)):
            cyl(g,'y',O,1.341,.494,BLACK,b=.074,n=22)
            knurl(g,'y',(0,-.469,0),1.244,.696,SHIELD,n=17)
            screw(g,NY,(0,-.847,0),r=.897,m=HEAT,kind='slot',angle=53,out=.116)
            box(g,(-1.067,-.783,.024),(.247,.178,.113),LIME)
        hose(g,[(7.173,2.597,-2.641),(7.607,2.934,-2.367),(8.719,2.982,-2.721),(9.198,2.784,-2.887),
                (9.119,2.39,-3.939),(8.428,2.092,-4.132)],.073,BLACK,n=6,steps=2)
        mark(g,'gauge',(6.912,2.41,-3.814),2.184,.461,'r')
def shotgun(body,mag,bolt):
    hinge_stock(body)
    chassis(body)
    guard(body,HEAT)
    grip(body,PLASTIC)
    action_guard(body)
    arcade(body)
    magazine(mag)
    charging(bolt)
def shotgun_hands(l,r):
    with l.group(at=L_SHIFT):lhand(l)
    sleeve(l,add(LEFT_W,L_SHIFT),L_ELBOW,seed=5)
    rhand(r);sleeve(r,RIGHT_W,RIGHT_E,False,False,5)
