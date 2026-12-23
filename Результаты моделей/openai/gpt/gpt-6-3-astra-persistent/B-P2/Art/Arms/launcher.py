"""Sable AT modular shoulder launcher with sealed replaceable forward pod."""
from carbine import grip,guard
from hands import *
from dmr import glass_face,dial_band

TUBE=M((86,91,67),.668,.128,'paint',.799,.142)
COIL=M((77,78,59),.704,.07,'cord',.844,.121)
CAUTION=M((185,146,69),.637,.179,'paint',.797,.173)
CASING=M((79,81,73),.597,.304,'cast',.711,.196)
PANEL=M((61,63,58),.683,.187,'poly',.66,.188)
LOCK=M((117,103,76),.541,.367,'steel',.824,.203)

L_SHIFT=(-2.788,-3.091,-6.619)
R_SHIFT=(0,0,-4.235)

def bumper(g,x,front=True):
    hx=2.134 if front else 1.882
    tube(g,'x',(x,0,0),6.668,4.633,hx*2,RUBBER,b=.311,n=28,inside=DARK)
    tube(g,'x',(x+(.351 if front else -.351),0,0),6.819,6.279,hx*1.14,DULL,b=.127,n=12)
    if g.low:return
    for j in range(12):
        with g.group(rot=(0,0,j*30)):
            box(g,(x,0,6.817),(hx*1.663,2.083,.641),RUBBER,b=.141,r=.314,axis='z',steps=2)
            for k in (-1,1):
                box(g,(x+k*.641,0,7.144),(.348,1.732,.143),DULL,b=.051)
            if j%2==0:
                screw(g,X if front else NX,(x+(hx if front else -hx),0,5.489),r=.301,m=GUN,kind='hex',out=.133)

def control_optic(g):
    # Offset wide-angle sight. Rear aperture is centered at (0,-8,+3).
    with g.group(at=(0,-8,3)):
        box(g,(9.351,2.444,-2.066),(15.521,6.253,5.947),PANEL,b=.311,r=.746,axis='x')
        box(g,(9.449,-.132,-2.431),(14.827,4.89,4.881),TUBE,b=.268,r=.49,axis='x')
        xsection=[(-3.228,-2.781),(-2.732,-3.839),(2.347,-3.839),(3.227,-2.896),(3.227,1.883),(2.049,3.239),(-1.928,3.239),(-3.229,2.113)]
        profile(g,'x',xsection,4.211,14.693,CASING,b=.213,r=.332)
        cyl(g,'x',(15.842,0,0),3.129,3.419,BLACK,b=.192,n=24)
        tube(g,'x',(18.125,0,0),3.376,2.791,2.894,GUN,b=.121,n=32,inside=DARK)
        glass_face(g,18.384,2.823,False,n=30)
        cyl(g,'x',(4.124,0,0),3.423,4.378,GUN,b=.169,n=32)
        tube(g,'x',(1.256,0,0),3.961,3.002,2.62,RUBBER,b=.165,n=44,inside=SLOT)
        glass_face(g,.706,3.084)
        box(g,(6.432,-.243,-4.427),(10.334,5.233,2.625),BLACK,b=.315,r=.427,axis='x')
        mark(g,'pressure',(1.239,-.811,-4.919),3.423,.921,'back')
        knurl(g,'z',(10.177,-.117,3.744),1.898,1.722,BLACK,n=22)
        knurl(g,'y',(10.052,-3.498,.727),1.686,1.157,GUN,n=16)
        if g.low:return
        tube(g,'x',(.199,0,0),3.354,2.948,.369,GUN,b=.063,n=40)
        tube(g,'x',(.366,0,0),3.111,2.906,.163,BLUED_L,b=.044,n=36)
        for j in range(16):
            with g.group(rot=(0,0,j*22.5)):
                box(g,(1.633,0,3.913),(1.72,.551,.303),DULL,b=.074,r=.123,axis='z',steps=2)
        for j in range(6):
            with g.group(rot=(0,0,j*60+17)):
                box(g,(-.041,0,3.521),(.167,.586,.187),DARK,b=.046)
        cyl(g,'x',(3.523,0,0),3.557,.53,LOCK,b=.069,n=32)
        cyl(g,'z',(10.177,-.117,4.71),1.71,.32,STEEL,b=.086,n=24)
        screw(g,Z,(10.177,-.117,4.883),r=1.293,m=BLACK,kind='slot',angle=13,out=.121)
        dial_band(g,'z',(10.177,-.117,3.28),1.952,.564)
        screw(g,NY,(10.052,-4.113,.727),r=1.084,m=BLACK,kind='slot',angle=38,out=.251)
        box(g,(9.763,-3.268,-1.974),(8.749,.363,2.369),GUN,b=.139,r=.257,axis='y')
        for k in range(4):
            xx=6.911+k*1.851
            box(g,(xx,-3.57,-1.971),(1.571,.387,1.694),RUBBER,b=.121,r=.364,axis='y')
            mark(g,'btn'+str(k),(xx,-3.777,-1.971),1.263,1.261)
        for xx in (5.148,13.821):
            screw(g,NY,(xx,-3.228,.185),r=.369,m=GUN,kind='torx',out=.151)
            screw(g,Z,(xx,0,3.242),r=.328,m=STEEL,kind='hex',out=.166)
        box(g,(6.256,-2.079,3.132),(3.313,1.541,.639),BLACK,b=.118)
        mark(g,'range',(6.28,-2.092,3.464),2.858,.79,'top',rot=90)
        cyl(g,'x',(1.211,1.782,-4.344),.194,.116,CYAN,n=10)
        cyl(g,'x',(1.211,1.274,-4.344),.171,.116,DARK,n=10)
        hose(g,[(16.842,-1.671,-3.336),(15.323,-2.238,-5.287),(12.715,-.951,-6.362),(10.122,1.416,-7.453),(6.167,3.671,-8.179),(4.447,4.948,-8.668)],.184,RUBBER,n=8,steps=3)

BLUED_L=M((48,57,58),.297,.697,'steel',.598,.261)

def launcher_rear(g):
    cyl(g,'x',(-8.764,0,0),5.113,56.658,TUBE,b=.149,n=32)
    tube(g,'x',(-36.773,0,0),5.712,4.017,6.781,CASING,b=.163,n=32,inside=DARK)
    cyl(g,'x',(-37.128,0,0),4.649,.547,SLOT,b=.087,n=24)
    bumper(g,-40.347,False)
    for x,w,r,m in ((-33.562,1.836,5.759,CAUTION),(-31.237,.682,5.51,CAUTION),(-20.632,11.548,5.427,COIL),(-27.869,1.889,5.743,CASING),(-13.163,2.148,5.758,CASING),(-7.899,2.677,5.487,BLACK),(12.077,2.271,5.657,BLACK),(16.886,2.849,5.463,TUBE)):
        cyl(g,'x',(x,0,0),r,w,m,b=.124,n=32)
    # Padded shoulder saddle
    shape=[(-31.913,-4.506),(-12.773,-4.506),(-10.913,-6.532),(-13.972,-7.779),(-24.765,-7.547),(-28.428,-8.789),(-31.374,-10.511),(-32.846,-9.207)]
    profile(g,'y',shape,-2.871,2.871,TUBE,b=.321,r=.457)
    box(g,(-19.33,0,-7.527),(13.967,6.52,1.988),RUBBER,b=.321,r=.553)
    for s in (-1,1):
        box(g,(-21.239,5.103*s,-.682),(12.547,1.744,5.488),PANEL,b=.268,r=.627,axis='y')
        box(g,(-21.239,5.971*s,-.746),(10.673,.496,4.321),RUBBER,b=.171,r=.626,axis='y')
        if not g.low:
            for j in range(9):box(g,(-25.643+j*1.087,6.177*s,-.704),(.61,.353,3.808),DULL,b=.143,r=.269,axis='y')
            for x1 in (-27.912,-13.187):
                screw(g,mul(Y,s),(x1,s*5.61,.812),r=.612,m=GUN,kind='hex',out=.188)
    # Lower control case and forward pistol grip
    p=[(-6.683,-3.699),(-5.586,-7.737),(-2.478,-9.122),(6.382,-9.167),(8.039,-8.174),(13.84,-7.662),(14.414,-4.16)]
    profile(g,'y',p,-2.743,2.743,CASING,b=.236,r=.417)
    with g.group(at=R_SHIFT):grip(g,DULL);guard(g,BLACK)
    box(g,(7.711,0,-10.635),(1.594,2.191,5.152),BLACK,b=.191,r=.29)
    mark(g,'tube',(10.39,-2.768,-6.363),4.617,1.546)
    for s in (-1,1):
        box(g,(.576,2.927*s,-6.573),(8.766,.677,3.184),PANEL,b=.162,r=.372,axis='y')
        cyl(g,'y',(.778,s*3.454,-6.633),1.039,.857,BLACK,b=.149,n=16)
        if g.low:continue
        screw(g,mul(Y,s),(.778,3.897*s,-6.633),r=.711,m=IRON,kind='slot',angle=27)
        for x1 in (-3.106,3.967):screw(g,mul(Y,s),(x1,3.304*s,-6.772),r=.367,m=GUN,kind='torx')
        for j,col in enumerate((GRAY,RED,RED)):
            cyl(g,'y',(1.988+.461*j,3.398*s,-5.99),.179,.327,col,n=10)
    # Upper transport handle secured across two cast bands.
    for xx in (-7.722,11.949):
        box(g,(xx,1.363,5.927),(2.389,3.084,3.768),CASING,b=.219,r=.419,axis='x')
        screw(g,NY,(xx,-.193,6.246),r=.518,m=GUN,kind='hex')
    p=[(-8.778,6.841),(-8.462,8.869),(-7.311,9.858),(11.376,9.858),(12.984,8.884),(13.182,6.904),(11.101,6.715),(9.928,7.773),(-5.523,7.773),(-6.874,6.782)]
    profile(g,'y',p,.267,2.389,BLACK,b=.185,r=.241)
    box(g,(2.217,1.327,8.851),(13.486,2.684,2.648),DULL,b=.182,r=.592,axis='x')
    if g.low:return
    for j in range(9):
        box(g,(-3.444+j*1.421,1.327,8.841),(.658,2.812,2.749),RUBBER,b=.109,r=.741,axis='x',steps=2)
    for xx in (-10.392,8.45):
        loop(g,(xx,5.353,-1.453),rot=(0,0,90),w=3.651,h=1.832)
    box(g,(-3.624,-5.112,-.129),(5.476,.531,4.896),TUBE,b=.115,r=.436,axis='y')
    mark(g,'serial2',(-3.626,-5.393,.416),4.801,.727)
    mark(g,'caution',(-3.626,-5.393,-.724),4.221,.749)
    mark(g,'sable',(1.466,5.143,.211),13.471,2.129,'r')

def launcher_lock(g):
    # Removable-pod collar and guarded catch
    tube(g,'x',(19.322,0,0),5.976,4.869,2.933,CASING,b=.177,n=34,inside=DARK)
    for x in (18.019,20.581):tube(g,'x',(x,0,0),6.119,5.719,.414,BLACK,b=.061,n=32)
    box(g,(19.355,-5.943,.116),(3.141,1.128,4.743),BLACK,b=.173,r=.581,axis='y')
    box(g,(19.342,-6.673,.146),(2.23,.773,5.685),LOCK,b=.153,r=.487,axis='y')
    box(g,(19.382,-6.976,2.822),(2.659,.819,1.483),CAUTION,b=.125)
    if g.low:return
    screw(g,NY,(19.326,-7.106,-1.551),r=.611,m=GUN,kind='hex')
    for j in range(3):box(g,(19.331,-7.131,-.131+j*.62),(1.861,.167,.289),GUN,b=.054)
    for j in range(9):
        with g.group(rot=(0,0,j*36+14)):
            box(g,(19.274,0,5.971),(2.114,1.562,.236),TUBE,b=.066)
            screw(g,Z,(19.381,0,6.121),r=.316,m=GUN,kind='hex')

def launcher_pod(g):
    cyl(g,'x',(38.982,0,0),5.233,36.611,TUBE,b=.145,n=36)
    tube(g,'x',(58.601,0,0),5.571,4.573,8.486,TUBE,b=.205,n=36,inside=DARK)
    bumper(g,62.869)
    cyl(g,'x',(56.998,0,0),4.677,.693,SLOT,n=24)
    for x,w,r,m in ((22.183,2.784,5.491,BLACK),(25.221,1.227,5.414,CAUTION),(41.823,1.962,5.572,CASING),(45.31,1.333,5.431,CAUTION),(48.347,.729,5.411,CAUTION),(55.946,1.641,5.731,BLACK),(59.447,1.332,5.814,CASING)):
        cyl(g,'x',(x,0,0),r,w,m,b=.122,n=36)
    for s in (-1,1):
        box(g,(33.21,5.092*s,.427),(14.691,.72,4.493),TUBE,b=.164,r=.361,axis='y')
        mark(g,'sable',(33.21,5.48*s,1.022),10.441,1.973,'l' if s<0 else 'r')
        mark(g,'serial2',(33.674,5.481*s,-.772),8.248,.849,'l' if s<0 else 'r')
    # Pod handhold, mounted toward the support side
    box(g,(29.444,-2.123,-4.766),(14.294,4.926,2.192),TUBE,b=.187,r=.398,axis='z')
    box(g,(28.734,-3.091,-6.657),(13.781,4.745,4.377),DULL,b=.227,r=.961,axis='x')
    if g.low:return
    cyl(g,'x',(20.693,0,0),4.811,.593,CASING,b=.087,n=24)
    tube(g,'x',(20.372,0,0),4.164,3.794,.357,BLACK,b=.066,n=24)
    cyl(g,'x',(20.418,0,0),3.853,.322,COIL,b=.057,n=20)
    mark(g,'top',(20.239,0,.21),5.074,1.151,'back')
    for j in range(9):
        box(g,(23.311+j*1.382,-3.091,-6.657),(.91,4.927,4.529),GRIP,b=.111,r=.892,axis='x',steps=2)
    for k in range(8):
        with g.group(rot=(0,0,k*45)):
            box(g,(51.95,0,5.281),(4.986,2.143,.424),TUBE.tint(.867),b=.111,r=.491)
            box(g,(51.94,0,5.517),(4.143,1.417,.102),PANEL,b=.041,r=.448)
            screw(g,Z,(58.809,0,5.701),r=.309,m=GUN)
    for s in (-1,1):
        for x1 in (26.872,39.673):
            screw(g,mul(Y,s),(x1,5.492*s,.149),r=.416,m=GUN,kind='torx')
    box(g,(33.467,0,5.137),(12.493,4.257,.718),TUBE,b=.164,r=.477)
    mark(g,'top',(33.621,0,5.523),7.373,1.54,'top',rot=90)
    for s in (-1,1):box(g,(33.611,1.496*s,5.523),(9.779,.398,.167),CAUTION,b=.05)
def launcher(body,mag,bolt):
    launcher_rear(body);control_optic(body)
    launcher_pod(mag);launcher_lock(bolt)
def launcher_hands(l,r):
    with l.group(at=L_SHIFT):lhand(l)
    sleeve(l,add(LEFT_W,L_SHIFT),(-4.583,-31.44,-24.877))
    with r.group(at=R_SHIFT):rhand(r)
    sleeve(r,add(RIGHT_W,R_SHIFT),(-25.873,17.997,-32.543),False,False,4)
