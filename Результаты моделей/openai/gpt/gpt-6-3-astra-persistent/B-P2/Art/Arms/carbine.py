"""Kestrel R4 modular rifle. Original visible exterior, shared geometry for variants."""
from parts import *

def cheek(g,m=KHAKI,tube_color=GUN):
    cyl(g,'x',(-11.56,0,-.496),1.655,12.72,tube_color,b=.079,n=24)
    box(g,(-11.62,0,-2.056),(9.67,1.35,1.072),BLACK,b=.103)
    cyl(g,'x',(-6.684,0,-.508),1.879,1.21,BLACK,b=.081,n=22)
    if not g.low:
        for i in range(8):
            with g.group(rot=(0,0,i*45),pivot=(-6.684,0,-.508)):
                box(g,(-6.765,0,1.326),(.608,.618,.14),DARK,b=.046)
        for j in range(3):
            cyl(g,'x',(-7.537-j*.293,0,-.508),1.702,.119,STEEL,b=.033,n=22)
        for j in range(4):box(g,(-8.628-j*1.092,-.251,1.125),(.61,.071,.061),GRAY)
    # Molded cheek riser and side struts
    cuff=[(-2.486,-1.272),(-1.534,-3.18),(1.534,-3.18),(2.486,-1.272),(2.563,.112),(1.597,1.298),(.788,1.587),(-.788,1.587),(-1.597,1.298),(-2.563,.112)]
    profile(g,'x',cuff,-29.262,-12.36,m,b=.211,r=.27,steps=2)
    profile(g,'x',[(-2.632,-.114),(-1.624,1.344),(-.792,1.683),(.792,1.683),(1.624,1.344),(2.632,-.114),(2.612,-.72),(-2.612,-.72)],-28.68,-13.1,m.tint(.922),b=.102,r=.16,steps=2)
    shape=[(-29.448,-9.991),(-25.65,-9.619),(-17.649,-5.192),(-16.678,-3.722),(-12.697,-3.57),(-12.623,-1.184),(-29.335,-1.265)]
    profile(g,'y',shape,-1.767,1.767,m,b=.148,r=.37,steps=2)
    pad=[(-30.586,-10.625),(-28.967,-10.574),(-28.787,.693),(-29.232,1.438),(-30.432,1.438),(-30.647,.597),(-30.332,-3.495),(-30.492,-8.392),(-30.816,-9.836)]
    profile(g,'y',pad,-1.978,1.978,RUBBER,b=.172,r=.215,steps=2)
    if g.low:return
    for s in (-1,1):
        m0=m.tint(.684)
        profile(g,'y',[(-27.015,-8.384),(-24.792,-7.95),(-19.259,-4.676),(-19.447,-3.952),(-27.218,-3.967)],min(s*1.756,s*1.832),max(s*1.756,s*1.832),m0,b=.027,r=.32,steps=3)
        profile(g,'y',[(-26.385,-7.719),(-24.521,-7.178),(-20.214,-4.59),(-26.559,-4.565)],min(s*1.827,s*1.854),max(s*1.827,s*1.854),m.tint(.788),r=.297,steps=2)
        box(g,(-21.035,s*2.554,-.095),(12.861,.152,.595),m.tint(.95),b=.047,r=.23,axis='y')
        for j in range(7):
            with g.group(rot=(5,0,0),pivot=(-20,0,-.1)):
                box(g,(-20+(j-3)*.645,2.638*s,-.056),(.284,.069,.407),m.tint(.767),b=.026,axis='y')
        box(g,(-28.021,1.794*s,-6.22),(.737,.157,4.469),BLACK,b=.062,r=.28,axis='y')
        cyl(g,'y',(-16.823,s*1.906,-2.346),.806,.791,GUN,b=.084,n=16)
        cyl(g,'y',(-16.823,s*2.318,-2.346),.536,.113,SLOT,n=18,b=.041)
        screw(g,mul(Y,s),(-27.971,s*2.437,-.891),r=.247,m=GUN,kind='torx')
        screw(g,mul(Y,s),(-21.41,s*1.787,-3.473),r=.246,m=BLACK)
        screw(g,mul(Y,s),(-13.978,s*2.041,-2.155),r=.211,m=GUN)
    profile(g,'y',[(-18.86,-5.227),(-14.352,-5.653),(-14.131,-4.732),(-15.53,-3.509),(-18.953,-3.275)],-1.11,1.11,BLACK,b=.098,r=.121,steps=2)
    for i in range(7):
        x=-18.326+i*.546
        box(g,(x,0,-5.308-(x+18.326)*.113),(.206,1.869,.248),DULL,b=.047)
    for i in range(13):
        z=-9.933+.828*i;x=-30.449-.012*(z+4.388)**2
        box(g,(x,0,z),(.436,3.546,.413),RUBBER,b=.064,r=.106,axis='x',steps=2)
    mark(g,'tanhead',(-23.759,-2.649,-.115),1.13,.53)

def grip(g,m=DULL):
    shape=[(-5.513,-3.415),(-4.638,-5.392),(-2.465,-6.739),(-4.502,-15.975),(-4.074,-16.49),(.379,-16.684),(1.178,-15.977),(.783,-14.659),(3.511,-5.219),(1.898,-4.059)]
    profile(g,'y',shape,-1.644,1.644,m,b=.368,r=.441,steps=3)
    with g.group(rot=(-2,0,0),pivot=(-1.6,0,-16.22)):
        box(g,(-1.656,0,-16.215),(5.804,3.496,1.128),RUBBER,b=.174,r=.547,axis='z')
    if g.low:return
    for s in (-1,1):
        gripshape=[(-2.103,-7.381),(-3.741,-15.169),(.113,-15.514),(2.847,-6.381),(.558,-6.389)]
        profile(g,'y',gripshape,min(s*1.622,s*1.708),max(s*1.622,s*1.708),m._replace(tile='grip').tint(.849),b=.041,r=.41,steps=3)
        screw(g,mul(Y,s),(-1.777,1.709*s,-14.644),r=.206,m=GUN,kind='hex')
        mark(g,'blackhead',(-.257,s*1.736,-10.439),1.961,1.453,'l' if s<0 else 'r',rot=18 if s>0 else -18)
    for i in range(9):
        z=-7.55-i*.917
        box(g,(3.51+.294*(z+5.219),0,z),(.412,2.679,.355),RUBBER,b=.081,axis='x')
    # trigger and lower loop as visible silhouette
def guard(g,m=GUN):
    profile(g,'y',[(1.94,-8.864),(6.794,-8.604),(7.397,-7.094),(7.489,-5.613),(6.945,-5.491),(6.482,-7.68),(5.998,-7.977),(2.455,-8.19)],-.748,.748,m,b=.077)
    profile(g,'y',[(3.622,-4.567),(4.261,-4.554),(4.002,-5.923),(4.557,-7.429),(4.049,-7.29),(3.501,-6.637),(3.39,-5.811)],-.377,.377,BLACK,b=.076,r=.115,steps=2)

def lower(g,m=BROWN):
    # Sculpted lower body, flare at magazine well.
    p=[(-5.975,-1.423),(-5.42,-3.161),(-4.821,-4.041),(-2.23,-4.783),(5.774,-5.256),(6.856,-6.248),(6.836,-8.622),(7.359,-9.121),(14.987,-8.093),(15.604,-7.274),(15.359,-4.942),(15.924,-3.951),(15.426,-1.646)]
    profile(g,'y',p,-1.834,1.834,m,b=.171,r=.163,steps=2)
    shape=[(6.323,-8.746),(7.047,-9.581),(15.375,-8.401),(15.964,-7.477),(15.749,-6.85),(6.611,-8.205)]
    profile(g,'y',shape,-2.171,2.171,m.tint(.935),b=.123,r=.135,steps=2)
    for s in (-1,1):
        yy=s*1.861
        profile(g,'y',[(7.629,-7.982),(15.413,-6.825),(15.148,-2.483),(7.863,-2.296)],min(s*1.782,s*1.99),max(s*1.782,s*1.99),m.tint(.97),b=.082,r=.138,steps=2)
        if g.low:continue
        for x,z,r in ((-3.579,-3.063,.346),(1.711,-3.166,.218),(4.22,-3.461,.23),(14.477,-3.087,.41)):
            cyl(g,'y',(x,yy,z),r+.094,.139,m.tint(.833),b=.038,n=14)
            screw(g,mul(Y,s),(x,yy+.072*s,z),r=r,m=GUN,kind='hex' if r>.32 else 'pin',out=.108)
        box(g,(5.582,yy,-3.192),(.541,.28,2.465),m,b=.102,r=.165,axis='y')
        # selector rocker
        cyl(g,'y',(-.547,1.933*s,-3.435),.594,.419,DARK,b=.073,n=16)
        with g.group(rot=(-13,0,0),pivot=(-.54,0,-3.434)):
            box(g,(-1.391,s*2.297,-3.449),(2.58,.362,.683),BLACK,b=.116,r=.285,axis='y')
            for j in range(4):box(g,(-2.366+j*.273,s*2.498,-3.449),(.108,.076,.52),GUN)
        screw(g,mul(Y,s),(-.529,s*2.484,-3.427),r=.284,m=IRON,kind='torx')
        for q,col in enumerate((GRAY,RED,RED)):
            a=2.86-q*.896
            cyl(g,'y',(-.548+1.013*cos(a),1.849*s,-3.44+.968*sin(a)),.154,.095,col,b=.026,n=9)
    if g.low:
        mark(g,'carbine',(10.91,-2.033,-5.907),4.377,1.569)
        mark(g,'tanhead',(11.67,2.033,-5.241),2.755,2.302,'r')
        for s in (-1,1):
            cyl(g,'y',(-.547,1.933*s,-3.435),.594,.419,DARK,n=12)
            box(g,(-1.391,s*2.297,-3.449),(2.58,.362,.683),BLACK)
    if not g.low:
        mark(g,'carbine',(10.91,-2.023,-5.907),4.377,1.569)
        mark(g,'tanhead',(11.67,2.023,-5.241),2.755,2.302,'r')
        mark(g,'long',(11.084,-2.026,-3.261),4.087,.681)
        # Release paddles
        box(g,(7.029,-2.074,-3.747),(2.543,.477,.68),GUN,b=.076,r=.27,axis='y')
        box(g,(6.196,-2.344,-2.698),(.667,.187,2.673),BLACK,b=.063,r=.158,axis='y')
        box(g,(6.201,-2.541,-1.68),(1.328,.37,1.73),GUN,b=.113,r=.29,axis='y')
        for i in range(4):box(g,(6.2,-2.736,-2.174+i*.348),(1.071,.093,.132),DARK)
        box(g,(8.664,2.071,-4.795),(1.327,.448,1.145),BLACK,b=.082,r=.47,axis='y')
        for i in range(3):box(g,(8.664,2.313,-5.098+i*.322),(.927,.063,.133),GUN)

def upper(g,m=GUN):
    body=[(-1.99,-1.397),(-1.601,-2.239),(1.601,-2.239),(1.99,-1.397),(1.99,.779),(1.24,1.966),(-1.24,1.966),(-1.99,.779)]
    profile(g,'x',body,-5.997,15.683,m,b=.14,r=.137,steps=2)
    box(g,(4.972,0,1.756),(21.849,2.789,.736),m,b=.063)
    rail(g,-5.259,15.917,2.039,m)
    # Forward shell deflector
    profile(g,'z',[(-2.237,1.784),(-1.521,2.965),(.207,3.581),(2.396,1.947)],-1.455,.942,m,b=.127,r=.251,steps=2)
    box(g,(2.353,-1.952,-.326),(14.163,.223,1.512),m.tint(.82),b=.084,r=.537,axis='y',steps=2)
    box(g,(.931,-2.099,-.164),(10.598,.159,.831),SLOT,b=.052,r=.331,axis='y',steps=2)
    box(g,(8.477,1.996,-.009),(12.106,.198,1.869),BLACK,b=.069,r=.422,axis='y',steps=2)
    if g.low:
        mark(g,'kestrel',(12.395,-2.022,-.429),4.472,.768)
        return
    box(g,(8.334,2.11,-.058),(10.909,.063,1.261),SLOT,r=.326,axis='y')
    box(g,(8.277,2.232,-1.826),(11.463,.331,1.622),GUN,b=.076,r=.166,axis='y')
    box(g,(8.277,2.412,-1.881),(9.772,.05,.79),BLACK,b=.022,r=.186,axis='y')
    for j in range(4):cyl(g,'x',(4.153+j*2.788,2.39,-1.04),.186,2.322,STEEL,b=.043,n=10)
    mark(g,'kestrel',(12.395,-2.011,-.429),4.472,.768)
    for s in (-1,1):
        box(g,(3.837,s*1.983,-1.81),(17.376,.197,.364),m.tint(.842),b=.061)
        for xx in (-4.246,14.48):screw(g,mul(Y,s),(xx,2.076*s,-1.721),r=.223,m=STEEL,kind='torx')
        # Small raised rib visible behind optic
        profile(g,'y',[(-5.97,.768),(-3.351,.79),(-3.229,1.663),(-5.554,1.747)],min(s*1.38,s*1.966),max(s*1.38,s*1.966),m,b=.071)
    box(g,(-5.887,0,1.317),(1.329,6.436,.786),BLACK,b=.094,r=.374,axis='z')
    box(g,(-5.597,-2.971,1.498),(1.501,1.412,.939),GUN,b=.119,r=.233)
    for s in (-1,1):
        for j in range(4):box(g,(-6.588,s*(2.064+j*.284),1.378),(.163,.151,.647),GUN)
        screw(g,Z,(-5.733,s*2.449,1.809),r=.261,m=STEEL,kind='torx',out=.122)
    box(g,(-6.223,0,.409),(.167,3.263,.678),DARK,b=.068,r=.243,axis='x')
    for i in range(3):box(g,(-6.337,0,.214+i*.182),(.093,2.786,.076),GUN)
    # Engraved index marks on flat-top spine
    for i in range(4):box(g,(10.178+i*1.062,-.527,2.725),(.096,.392,.035),GRAY)

def moving(g):
    # Non-functional exterior slide and charging tab.
    box(g,(8.548,2.107,-.031),(9.34,.173,1.146),STEEL,b=.049,r=.176,axis='y')
    box(g,(4.348,-2.211,-.183),(2.69,.321,.718),GUN,b=.099,r=.187,axis='y')
    box(g,(3.927,-2.804,-.138),(1.35,1.198,.685),BLACK,b=.126)
    if g.low:return
    box(g,(4.072,-3.381,-.092),(2.41,.577,.979),GUN,b=.135,r=.253,axis='y')
    for j in range(5):box(g,(3.263+j*.404,-3.669,-.096),(.186,.075,.68),BLACK)
    box(g,(7.626,2.202,-.054),(.331,.073,.973),DARK)
    box(g,(12.092,2.207,-.028),(1.086,.072,.525),DARK,r=.186,axis='y')

def magazine(g,m=DULL,tape=True):
    # Arc formed by split panels, pronounced foot and reinforced vertical webs.
    path=[(6.982,-7.232),(14.692,-6.251),(15.474,-12.401),(16.427,-16.248),(18.446,-21.479),(11.39,-24.297),(9.303,-19.073),(8.254,-14.928)]
    profile(g,'y',path,-1.588,1.588,m,b=.272,r=.366,steps=3)
    magazine_edge(g,(10.836,0,-6.733),7.25,7.492,3.137)
    with g.group(rot=(21,0,0),pivot=(14.809,0,-22.843)):
        box(g,(14.809,0,-22.843),(8.241,3.664,1.346),m.tint(.894),b=.144,r=.433,axis='z')
        box(g,(14.809,0,-22.302),(8.041,3.453,.375),BLACK,b=.057)
    if tape:
        with g.group(rot=(14,0,0),pivot=(12.883,0,-16.414)):
            box(g,(12.548,0,-16.414),(7.878,3.615,2.953),KHAKI._replace(tile='cord'),b=.116,r=.227)
            if g.low:
                mark(g,'mag03',(12.867,-1.837,-16.368),2.803,1.851)
            if not g.low:
                mark(g,'mag03',(12.867,-1.832,-16.368),2.803,1.851)
                mark(g,'dir',(12.917,1.833,-16.326),3.173,1.207,'r')
                box(g,(12.548,0,-15.79),(7.959,3.645,.133),KHAKI.tint(.903))
    if g.low:
        for xx,zz,t in ((11.72,-10.408,8.4),(12.159,-13.663,9.8),(13.737,-19.303,18.3),(14.199,-20.785,20.72)):
            with g.group(rot=(t,0,0),pivot=(xx,0,zz)):
                box(g,(xx,0,zz),(6.927,3.368,.332),m.tint(1.164))
        return
    for s in (-1,1):
        for j in range(5):
            x=8.182+j*1.37
            a=[(x,-9.859+(x-8)*.144),(x+.714,-9.756+(x-8)*.144),(x+1.314,-13.724+(x-8)*.173),(x+1.693,-15.975+(x-8)*.21),(x+3.478,-21.992+(x-8)*.373),(x+2.748,-22.289+(x-8)*.373),(x+.783,-16.754+(x-8)*.211)]
            profile(g,'y',a,min(s*1.57,s*1.657),max(s*1.57,s*1.657),m.tint(.687),b=.036,r=.145,steps=2)
        for xx,zz,t in ((11.72,-10.408,8.4),(12.159,-13.663,9.8),(13.737,-19.303,18.3),(14.199,-20.785,20.72)):
            with g.group(rot=(t,0,0),pivot=(xx,0,zz)):
                box(g,(xx,s*1.635,zz),(6.927,.198,.332),m.tint(1.164),b=.056,r=.154,axis='y',steps=2)
        with g.group(rot=(9.16,0,0),pivot=(10.733,0,-11.982)):
            box(g,(10.733,s*1.687,-11.982),(1.312,.157,2.635),BLACK,b=.057,r=.532,axis='y')
            for i in range(3):
                cyl(g,'x',(10.733,s*1.717,-12.591+i*.618),.196,.844,BRASS.tint(.811),b=.047,n=9)
    for i in range(6):
        x=15.694+i*.182
        box(g,(x,0,-12.277-i*.635),(.349,2.854,.252),m.tint(1.093),b=.053)

def guard_panel(g,x0,x1,m,vent=True,steps=6):
    # Negative space windows formed by interrupted flanks.
    if not vent:
        box(g,((x0+x1)*.5,-2.127,0),(x1-x0,.316,1.989),m,b=.052)
        return
    for s in (-1,1):
        box(g,((x0+x1)*.5,-2.126,.718*s),(x1-x0,.31,.485),m,b=.044,axis='x')
    if g.low:
        for j in range(1,steps):box(g,(mix(x0,x1,j/steps),-2.116,0),(.782,.327,1.087),m)
        return
    dx=(x1-x0)/steps
    for j in range(steps+1):
        x=x0+j*dx
        if not (0<j<steps):
            box(g,(x,-2.132,0),(.669,.327,1.534),m,b=.046)
            continue
        w=.392
        path=[(x-w-.332,-.852),(x+w+.332,-.852),(x+w+.332,-.482),(x+w,-.244),(x+w,.244),(x+w+.332,.482),(x+w+.332,.852),(x-w-.332,.852),(x-w-.332,.482),(x-w,.244),(x-w,-.244),(x-w-.332,-.482)]
        profile(g,'y',path,-2.281,-1.971,m,b=.04)

def forend(g,x0=15.276,x1=46.629,m=KHAKI,n=6,module_slot=True):
    a=x0+2.747;b=x1-1.582
    # Inner barrel silhouette and machined octagonal shell
    cyl(g,'x',((x0+x1)*.5,0,0),1.247,x1-x0+.415,BLACK,b=.063,n=16)
    for i in range(8):
        with g.group(rot=(0,0,i*45)):
            guard_panel(g,a,b,m,vent=i not in (2,6),steps=n)
    for lo,hi,col in ((x0,a+.121,m),(b-.123,x1,m),(x0-.12,x0+.292,GUN)):
        cyl(g,'x',((lo+hi)*.5,0,0),2.476,hi-lo,col,b=.112,n=8,smooth=False,offset=pi/8)
    rail(g,x0+.633,x1-.184,2.222,m)
    if g.low:
        box(g,(30.963,0,-.086),(10.336,4.987,1.575),DULL)
        box(g,(26.16,0,-3.441),(1.893,2.371,3.302),BLACK)
        return
    for s in (-1,1):
        box(g,(x0+1.91,s*2.284,-.159),(2.77,.294,2.144),m.tint(.926),b=.115,r=.391,axis='y',steps=2)
        for j in range(2):
            screw(g,mul(Y,s),(x0+1.286+j*1.274,s*2.443,-.134),r=.408,m=GUN,kind='torx',out=.135,angle=j*.377)
        screw(g,mul(Y,s),(x1-.706,s*2.313,.061),r=.295,m=GUN,kind='hex',out=.089,ring=True)
        for xx in (a+.595,b-.62):
            cyl(g,'x',(xx,0,0),1.512,.664,GUN,b=.089,n=16)
        # Side insert, textured hand stop, several lugs
        box(g,(30.963,s*2.275,-.086),(10.336,.327,1.575),DULL,b=.077,r=.46,axis='y')
        for j in range(12):
            xx=26.811+j*.756
            box(g,(xx,s*2.44,-.086),(.363,.152,1.225),RUBBER,b=.054,r=.152,axis='y',steps=1)
    profile(g,'y',[(24.51,-2.147),(36.62,-2.137),(36.02,-2.868),(27.66,-3.154),(26.983,-4.631),(25.858,-5.208),(24.783,-4.912)],-1.195,1.195,BLACK,b=.138,r=.163,steps=2)
    for j in range(7):box(g,(28.181+j*1.016,0,-3.021+j*.031),(.475,2.241,.341),DULL,b=.057)
    for s in (-1,1):screw(g,mul(Y,s),(25.981,s*1.213,-3.767),r=.275,m=STEEL,kind='torx')

def carbine(body,mag,bolt):
    cheek(body)
    grip(body)
    guard(body, BROWN)
    lower(body)
    upper(body,GUN.tint(.915))
    moving(bolt)
    magazine(mag)
    forend(body)
    short_barrel(body,start=45.628,end=56,wide=.946)
    reflex(body)
    # Keep the short rear rail clear for the fold-away magnifier saddle.
    for side in (-1,1):
        box(body,(-2.127,1.204*side,2.257),(4.618,.276,.438),STEEL,b=.033)
        if not body.low:
            for j in range(5):box(body,(-4.046+j*.923,1.349*side,2.346),(.451,.078,.181),BLACK,b=.028)
    # Offset to the right rail to preserve the reticle.
    with body.group(at=(39.422,1.917,1.22),rot=(0,0,56)):
        module(body,x=0,z=.012,y=.069,h=BROWN)
