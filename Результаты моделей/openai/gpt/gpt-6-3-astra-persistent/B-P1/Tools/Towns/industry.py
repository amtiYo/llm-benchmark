"""Rescue station, freight terminal, hangar and the communications outpost."""
from roofs import *

RESCUE=paint('167f85')
BONE=paint('e5e3d8')
SEA=paint('295864')
SALMON=paint('c65a39')
SIGNAL=lamp('67f2df',2.4)

def clinic_mark(g,x,y,z,size,m=RESCUE):
    g.sign(x,y,z,size,.328*size,m)
    for s in BOTH:
        g.sign(x,y+s*0,z+s*size*.332,.328*size,.334*size,m)

def terminal(g,p,scale=1.):
    """Compact workstation with an ID strip and an oscillogram."""
    if not g.near:
        return
    with g.frame(p):
        s=scale
        g.box((.063*s,0,.026*s),(.288*s,.355*s,.052*s),INK,.008*s)
        g.box((.102*s,0,.183*s),(.062*s,.121*s,.276*s),IRON,.014*s)
        with g.frame((0,0,.387*s),pitch=-9):
            g.box(ZERO,(.061*s,.681*s,.421*s),INK,.019*s)
            g.sign(-.034*s,0,0,.627*s,.363*s,Mat('10364a',.233,.291,.476,5))
            for i in range(5):
                g.sign(-.037*s,-.193*s,(.12-i*.059)*s,(.087+.088*noise(i))*s,.015*s,SIGNAL.glow(.64))
            for j in range(10):
                h=(.038+.126*noise(4,j))*s
                g.sign(-.037*s,(-.029+.034*j)*s,-.113*s+h/2,.017*s,h,SIGNAL if j!=7 else AMBER)
            g.brand(-.038*s,.167*s,.113*s,.053*s,SIGNAL)
        g.box((-.192*s,0,.017*s),(.139*s,.428*s,.032*s),DARK,.009*s)
        for i in range(3):
            g.face(((-.221+.029*i)*s,0,.035*s),(.019*s,0,0),(0,.364*s,0),INK,Z)

def locker(g,p,n=3,m=BLUE):
    if not g.mid:
        return
    with g.frame(p):
        width=.507*n
        g.box((0,0,1.016),(.574,width,1.928),m,.019,solid=True)
        g.box((0,0,.089),(.543,width-.053,.165),INK,.008)
        for i in range(n):
            y=(i-(n-1)*.5)*.507
            g.box((-.291,y,1.019),(.041,.485,1.856),m.vary(i,.104),.009)
            if g.near:
                for k in range(5):
                    g.sign(-.315,y,1.591+k*.043,.302,.017,INK)
                    g.sign(-.315,y,.259+k*.043,.302,.017,INK)
                g.box((-.318,y-.173,1.031),(.043,.047,.237),ZINC,.004)
                g.sign(-.316,y,1.366,.169,.103,WHITE)
                text(g,-.318,y,1.366,f'{i+1:02}',.069,INK,1.763)

def cot(g,p,m=RESCUE):
    """Rest bed with folded cover, side rails and pillow. Head at local +X."""
    with g.frame(p):
        g.solid((0,0,.509),(2.149,.979,1.018))
        if not g.mid:
            return
        g.box((0,0,.524),(2.157,.982,.097),IRON,.028)
        g.box((0,0,.654),(2.085,.947,.175),fabric('f1e7d8'),.072)
        g.box((-.381,0,.75),(1.256,.902,.131),fabric('569597'),.043)
        g.box((.711,0,.799),(.502,.821,.151),fabric('f4f3ea'),.066)
        if g.near:
            for s in BOTH:
                g.box((s*1.061,0,.797),(.091,1.012,.539),m,.037)
                g.box((s*1.061,0,1.071),(.118,.872,.092),BONE,.031)
                for k in BOTH:
                    g.box((s*.838,k*.362,.301),(.082,.083,.466),STEEL,.013)
                    g.cyl((s*.838,k*.362-.031,.106),(s*.838,k*.362+.031,.106),.108,RUBBER,10)
                g.cable([(-.519,s*.48,.504),(-.519,s*.48,.981),(-.431,s*.48,1.073),
                         (.749,s*.48,1.073),(.844,s*.48,.979),(.844,s*.48,.513)],.022,ZINC,6)
            g.box((.113,0,.811),(.098,.921,.022),WHITE,.006)
            g.box((-.198,0,.825),(.055,.923,.017),WHITE,.004)

def clinic(g):
    d,w,t,cx=10.14,14.707,.254,.312
    high=4.177
    foundation(g,11.632,15.224,(0,0),CONCRETE,plaster('bbcac5'),'tile')
    g.spot((-3.161,-3.958,.188))
    g.spot((2.686,-4.399,.188))
    g.spot((3.326,1.995,.188))
    g.spot((-2.806,2.426,.188))
    g.spot((.104,-3.392,.188))
    if g.mid:
        # Floor wayfinding stripe, sightline from the front to the rear exit.
        g.face((.16,-2.323,FLOOR+.005),(10.103,0,0),(0,.12,0),RESCUE,Z)
        g.face((.16,-.51,FLOOR+.005),(10.103,0,0),(0,.119,0),RESCUE,Z)
        with g.frame((-3.165,-1.416,FLOOR+.006),pitch=-90):
            clinic_mark(g,0,0,0,1.094)
    for side,p,yaw,width in elevations(d,w,t,cx):
        g.part(side,'wall')
        with g.frame(p,yaw):
            if side=='front':
                holes=[(-1.419,2.633,FLOOR,3.167),(3.777,3.821,1.392,3.048),(-4.937,2.461,1.23,3.048)]
            elif side=='back':
                holes=[(1.419,2.244,FLOOR,2.915),(-3.336,3.139,1.519,2.918),(4.981,2.539,1.295,2.911)]
            elif side=='west':
                holes=[(.031,2.104,FLOOR,2.96),(-2.992,1.996,1.392,2.981),(2.986,2.019,1.392,2.981)]
            else:
                holes=[(-2.175,3.518,2.212,3.366),(2.175,3.518,2.212,3.366)]
            wall(g,width,high,holes,PLASTER,t,plaster('dae1d9'),base=(.905,plaster('438387')),
                 stripe=(3.841,.186,RESCUE))
            for h in holes:
                trim(g,h,t,SEA,IVORY,False)
                if side=='east' or side=='front' and h[0]>2:
                    mullions(g,h,t,4,1)
            if g.mid:
                for s in BOTH:
                    g.box((-.043,s*(width*.5-.146),2.192),(.163,.308,4.087),BONE,.017)
            if side=='front':
                # Projecting cantilever and an emergency-blue identification totem.
                g.box((-.427,-1.419,3.481),(1.302,4.788,.318),RESCUE,.044,solid=True)
                g.box((-.223,.981,2.097),(.478,1.298,3.901),SEA,.044,solid=True)
                g.box((-.457,.981,2.671),(.174,1.183,1.105),BONE,.043)
                clinic_mark(g,-.553,.981,2.671,.819,RESCUE.glow(1.158))
                if g.mid:
                    for side_ in BOTH:
                        g.box((-.367,-1.419+side_*(1.605 if side_>0 else 1.997),1.762),(.388,.163,3.189),IRON,.019)
                    g.sign(-1.084,-1.419,3.469,4.667,.071,SIGNAL.glow(.74))
                    text(g,-.474,.981,1.688,'AID',.386,WHITE.glow(.718),1.571)
                    g.brand(-.474,.981,.686,.314,SIGNAL)
                    wall_lamp(g,-2.962,2.763,SIGNAL)
                    if g.near:
                        plate(g,-.084,-3.243,1.749,'ENTRY',.633,.271,RESCUE)
                        g.sign(-.048,4.582,3.669,4.176,.427,IVORY)
                        text(g,-.051,4.582,3.669,'STATION 06',.241,SEA,1.676,3.093,1.287)
                        for s in BOTH:
                            g.box((-.722,-1.416+s*.832,3.315),(.472,.059,.044),GLOW,.008)
                with g.frame((t,0,0),yaw=180):
                    counter(g,(-.447,-4.622,FLOOR),3.619,.787,1.043,BONE,RESCUE)
                    terminal(g,(-.443,-4.997,1.217))
            elif side=='back':
                for sign in BOTH:
                    downpipe(g,sign*6.858,high)
                meter(g,-.669,1.973)
                fanbox(g,(0,-5.854,2.621),BONE)
                with g.frame((t,0,FLOOR),yaw=180):
                    locker(g,(-.344,.764,0),3,IVORY)
                    counter(g,(-.399,-4.925,0),3.366,.738,1.039,RESCUE,BONE)
                    terminal(g,(-.387,-4.401,1.042))
            elif side=='west':
                wall_lamp(g,1.426,2.678,SIGNAL)
                slatted_vent(g,-3.027,.728,1.608,.677,DARK)
                with g.frame((t,0,FLOOR),yaw=180):
                    counter(g,(-.41,-2.916,0),2.78,.743,.941,IVORY,SEA)
                    locker(g,(-.319,3.175,0),3,SEA)
            else:
                with g.frame((t,0,FLOOR),yaw=180):
                    for s in BOTH:
                        cot(g,(-1.219,s*2.186,0))
                        counter(g,(-.396,s*3.483,0),.894,.617,.918,RESCUE,BONE)
                        terminal(g,(-.382,s*3.483,.923),.817)
                    # Folding privacy screen.
                    g.solid((-1.606,0,1.132),(2.861,.113,2.229))
                    if g.mid:
                        g.box((-1.619,0,2.181),(2.886,.059,.071),ZINC,.012)
                        for x in (-.189,-3.018):
                            g.box((x,0,1.099),(.094,.082,2.199),IRON,.009)
                        for i in range(23 if g.near else 5):
                            n=23 if g.near else 5
                            x0=-.206-i*2.801/n
                            a=(x0,(-1)**i*.047,1.183)
                            b=(x0-2.801/n,(-1)**(i+1)*.047,1.183)
                            for normal in (Y,NY):
                                g.face(lerp(a,b,.5),sub(a,b),(0,0,1.962),fabric('7bb9b4').vary(i,.05),normal)
                counter(g,(5.576,.412,FLOOR),3.117,.823,1.064,RESCUE,PLASTER)
                terminal(g,(5.611,.602,1.241))
    flat(g,11.867,15.789,high-.014,BONE,CONCRETE,RESCUE,.314,.426)
    z=high+.303
    solar(g,(2.776,-3.485,z+.007),2,5,angle=14)
    rooftop_hvac(g,(2.292,4.561,z))
    with g.frame((1.644,6.262,z),yaw=90):
        vane(g,ZERO,1.814)
    with g.frame((-2.581,.713,z+.012),pitch=-90):
        g.sign(0,0,0,4.517,4.521,BONE)
        clinic_mark(g,-.005,0,0,3.325,RESCUE)
    for a,b in product(BOTH,repeat=2):
        ceiling_strip(g,(a*2.492,b*3.443,high-.077),2.399)

def stillage(g,p,w=1.384,d=1.191,h=1.445,m=SEA,strap=YELLOW):
    """Reusable stack of banded weatherproof freight."""
    with g.frame(p):
        g.solid((0,0,h*.5),(d,w,h))
        if not g.mid:
            return
        g.box((0,0,h*.5+.064),(d-.046,w-.061,h-.128),m,.037)
        g.box((0,0,.101),(d,w,.08),OAK,.009)
        for side in BOTH:
            y=side*w*.269
            g.box((0,y,h*.5+.074),(d-.021,.058,h-.131),strap)
            g.box((0,side*(w*.5-.164),.045),(d-.042,.163,.09),ASH)
        if g.near:
            for z in (.288,h-.121):
                g.box((0,0,z),(d-.026,w-.023,.062),DARK)
            for xsign in BOTH:
                with g.frame(yaw=180 if xsign>0 else 0):
                    x=-d*.5+.022
                    g.brand(x-.002,0,.647*h,.238,IVORY)
                    plate(g,x,0,h*.389,'RT22',.332,.138,IVORY,INK)
                    for i in BOTH:
                        g.box((x-.017,i*w*.269,h*.651),(.027,.073,.099),IRON,.006)
            for s in BOTH:
                with g.frame(yaw=s*90):
                    g.sign(-w*.5+.021,0,h*.517,d*.716,.041,strap)

def racks(g,p,w=3.911,d=.949,h=3.75,rows=3):
    with g.frame(p):
        g.solid((0,0,h*.5),(d,w,h))
        if not g.mid:
            return
        for i,j in product(BOTH,repeat=2):
            g.box((i*(d*.5-.067),j*(w*.5-.067),h*.5),(.115,.121,h),BLUE,.009)
        for k in range(rows):
            z=.129+k*(h-.192)/rows
            g.box((0,0,z),(d,w,.154),ORANGE,.017)
            height=(h-.192)/rows
            count=max(1,int((w-.25)/.734))
            spacing=(w-.251)/count
            for i in range(count):
                y=spacing*(i+.5-count*.5)
                bh=height*(.511+.285*noise(i,k))
                shade=timber('98795b') if (i+k)%3 else TIDE
                g.box((0,y,z+.077+bh*.5),(d*.91,spacing-.04,bh),shade.vary(i+k),.012)
                if g.near:
                    x=-d*.455-.004
                    g.sign(x,y,z+.077+bh*.5,.037,bh-.016,STRAP)
                    g.sign(x,y+.164,z+.172+bh*.5,.237,.122,WHITE)
                    g.sign(x-.002,y+.163,z+.18+bh*.5,.136,.038,INK)
                    g.sign(-d*.5-.004,y,z,.174,.083,WHITE)

def drums(g,p,n=3,m=BLUE):
    with g.frame(p):
        g.solid((0,0,.558),(.742,.728*n,1.116))
        if g.mid:
            for i in range(n):
                y=(i+.5-n*.5)*.728
                g.cyl((0,y,0),(0,y,1.086),.342,m.vary(i),12 if g.near else 7)
                if g.near:
                    for z in (.039,.362,.733,1.053):
                        g.cyl((0,y,z-.024),(0,y,z+.024),.363,DARK,12)
                    g.cyl((.133,y,1.081),(.133,y,1.108),.052,STEEL,8)
                    g.sign(-.347,y,.544,.154,.172,IVORY)
                    g.brand(-.35,y,.544,.074,m)

def door_roller(g,hole,accent=ORANGE):
    y,w,z0,z1=hole
    if not g.mid:
        return
    g.box((-.108,y,z1+.274),(.539,w+.634,.561),INK,.023)
    g.box((-.357,y,z1+.297),(.127,w+.582,.427),accent,.018)
    g.chevrons(-.422,y,z1+.284,w*.939,.209,YELLOW,INK,max(7,int(w*3.732)))
    for s in BOTH:
        v=y+s*(w*.5+.126)
        g.box((-.063,v,(z1+z0)*.5),(.274,.268,z1-z0+.122),DARK,.014)
        g.box((-.203,v,z0+.686),(.041,.248,1.361),YELLOW,.009)
        if g.near:
            for i in range(3):
                g.sign(-.228,v,z0+.26+i*.339,.219,.136,INK)
            g.box((-.254,v,z1-.164),(.104,.145,.223),IRON,.021)
            g.sign(-.31,v,z1-.164,.092,.183,SIGNAL)
            g.cyl((.308,v,z0),(.308,v,z1+.179),.043,STEEL,8)
    if g.near:
        # The retractable panel is parked overhead.
        for i in range(5):
            g.box((.564,y,z1+.057+i*.137),(.648,w-.046,.122),IVORY,.014)
        for s in BOTH:
            g.box((.401,y+s*(w*.5-.069),z1+.141),(.224,.083,.792),IRON,.009)

def caution_post(g,p):
    with g.frame(p):
        g.solid((0,0,.531),(.228,.228,1.076))
        if g.mid:
            g.cyl((0,0,.0),(0,0,1.039),.097,YELLOW,9)
            g.cyl((0,0,1.029),(0,0,1.087),.094,INK,9,.064)
            if g.near:
                for z in (.51,.886):
                    g.cyl((0,0,z-.074),(0,0,z+.074),.1,INK,9)
                g.box((0,0,.039),(.251,.25,.079),IRON,.013)

def floor_lane(g,x0,x1,y,width,m=YELLOW,centerline=False):
    if not g.mid:
        return
    for s in BOTH:
        g.face(((x0+x1)*.5,y+s*width*.5,FLOOR+.005),(x1-x0,0,0),(0,.109,0),m,Z)
    if centerline:
        count=round((x1-x0)/1.768)
        for i in range(count):
            x=x0+(x1-x0)*(i+.5)/count
            g.face((x,y,FLOOR+.006),(.994,0,0),(0,.122,0),WHITE,Z)

def pipework(g,x,y,h,m=SALMON):
    if not g.mid:
        return
    for i in range(3):
        v=y+.309*i
        c=(m,IRON,m.tint(.84))[i]
        with g.frame((x,v,0)):
            g.cyl((0,0,.064),(0,0,h),.106,c,9 if g.near else 6)
            g.cyl((0,0,h),(.342,0,h+.179),.102,c,9 if g.near else 6)
            if g.near:
                for z in (.464,1.441,h-.511):
                    g.cyl((0,0,z-.039),(0,0,z+.039),.139,STEEL,8)
                    g.box((.107,0,z),(.259,.067,.097),IRON)

def truss(g,p,length,depth=.868,m=SEA):
    """Warren truss centred on local Y. The origin lies on its top chord."""
    with g.frame(p):
        for z in (0,-depth):
            g.box((0,0,z),(.153,length,.121),m)
        if g.mid:
            n=max(1,round(length/(depth*.94)))
            for i in range(n):
                a=(0,length*(i/n-.5),-depth*(i%2))
                b=(0,length*((i+1)/n-.5),-depth*((i+1)%2))
                g.beam(a,b,.079,.081,m.tint(.924))

def depot(g):
    d,w,t=11.806,15.804,.221
    high=5.614
    foundation(g,12.436,16.158,(0,0),CONCRETE,plaster('828884'))
    floor_lane(g,-6.108,6.108,-1.767,4.608)
    for p in [(-3.559,-5.371,.183),(-2.801,2.651,.183),(3.794,4.019,.183),
              (3.295,-4.754,.183),(.157,-1.587,.183)]:
        g.spot(p)
    for side,p,yaw,width in elevations(d,w,t):
        g.part(side,'wall')
        with g.frame(p,yaw):
            if side=='front':
                holes=[(-1.767,4.946,FLOOR,4.501),(4.516,2.088,FLOOR,2.911)]
            elif side=='back':
                holes=[(1.767,4.946,FLOOR,4.501),(-4.451,2.547,1.377,3.046)]
            elif side=='west':
                holes=[(-2.835,3.166,2.985,4.379),(2.835,3.166,2.985,4.379)]
            else:
                holes=[(-3.39,1.966,1.281,2.993),(0,2.217,FLOOR,3.119),(3.333,2.13,3.187,4.539)]
            wall(g,width,high,holes,aged('697a7a'),t,plaster('a8a798'),base=(.878,CONCRETE),
                 stripe=(5.176,.287,ORANGE),siding='standing',grid=1.26)
            for h in holes:
                if h[3]>4.44 and h[2]<.28:
                    door_roller(g,h,ORANGE)
                    for sign in BOTH:
                        caution_post(g,(-.432,h[0]+sign*(h[1]*.5+.327),FLOOR))
                else:
                    trim(g,h,t,DARK,IRON)
                    if h[2]>2.64:
                        mullions(g,h,t,4,1)
            if g.mid:
                for s in BOTH:
                    g.box((-.026,s*(width*.5-.117),(high+FLOOR)*.5),(.17,.24,high-FLOOR),SEA,.008)
            if side=='front':
                # The large bay number is legible from the air.
                g.box((-.084,-6.035,3.023),(.083,2.825,3.497),SEA,.017)
                text(g,-.131,-6.035,3.404,'07',1.578,BONE,1.787,2.939,.933)
                if g.mid:
                    g.brand(-.131,-6.035,1.982,.666,ORANGE)
                    g.box((-.062,4.107,4.266),(.105,5.576,1.008),IVORY,.011)
                    text(g,-.121,4.107,4.262,'FREIGHT',.557,INK,1.776,3.122,1.254,.13)
                    wall_lamp(g,3.053,2.776)
                    slatted_vent(g,6.684,2.558,1.289,1.031,IRON)
                    meter(g,2.007,1.601)
                else:
                    g.sign(-.115,4.107,4.266,5.576,1.008,IVORY)
                    g.sign(-.125,4.107,4.266,4.188,.38,IRON)
                with g.frame((t,0,FLOOR),yaw=180):
                    stillage(g,(-.837,-1.986,0),1.542,1.307,1.248,TIDE)
            elif side=='back':
                downpipe(g,7.127,high)
                pipework(g,-.169,-2.542,high-.418)
                wall_lamp(g,-1.177,3.174)
                with g.frame((t,0,FLOOR),yaw=180):
                    counter(g,(-.427,4.397,0),3.29,.766,1.044,BLUE,ASH)
                    terminal(g,(-.492,4.672,1.047))
            elif side=='west':
                if g.mid:
                    g.brand(-.047,2.073,2.084,1.163,YELLOW)
                pipework(g,-.19,-.418,high-.381,BLUE)
                with g.frame((t,0,FLOOR),yaw=180):
                    racks(g,(-.601,-2.481,0),4.911,1.107,2.813,3)
                    drums(g,(-.477,2.736,0),5,TAN)
                    stillage(g,(-2.189,.671,0),2.711,1.284,1.429,BLUE)
            elif side=='east':
                slatted_vent(g,3.171,1.917,2.176,.94)
                downpipe(g,-4.94,high)
                wall_lamp(g,-1.446,2.793)
                with g.frame((t,0,FLOOR),yaw=180):
                    racks(g,(-.558,-3.45,0),3.441,.976,3.023,3)
                    stillage(g,(-.763,2.835,0),2.619,1.354,1.134,BLUE)
    gable(g,12.542,16.697,5.747,1.316,aged('90948a'),'metal',SEA,aged('85897b'),.448)
    # Continuous glazed monitor along the ridge.
    g.box((0,0,7.191),(1.926,11.771,.846),DARK,.041,solid=True)
    g.box((0,0,7.663),(2.138,12.064,.179),IVORY,.026,solid=True)
    if g.mid:
        for yaw in (0,180):
            with g.frame(yaw=yaw):
                g.sign(-.968,0,7.256,11.596,.449,GLASS)
                for k in range(10):
                    g.sign(-.971,(k-4.5)*1.147,7.26,.051,.502,IVORY)
        for i in (-1,0,1):
            truss(g,(i*3.732,0,5.452),15.54,.718,DARK)
            for j in BOTH:
                ceiling_strip(g,(i*3.732,j*3.691,4.618),2.73)

def hangar_roof(g):
    g.part('roof','roof')
    halfwidth=11.823
    length=19.731
    lift=3.882
    eave=6.112
    radius=(halfwidth*halfwidth+lift*lift)/(2*lift)
    angle=math.asin(halfwidth/radius)
    center=eave+lift-radius
    def point(x,t,dr=0):
        return (x,(radius+dr)*sin(t),center+(radius+dr)*cos(t))
    def normal(t):
        return 0,sin(t),cos(t)
    def height(y):
        return center+math.sqrt(radius*radius-y*y)
    # Landing volumes follow the arched skin, leaving the hangar fully open below.
    count=17
    for i in range(count):
        y=(i+.5-count*.5)*(2*halfwidth/count)
        z=height(y)
        delta=abs(height(y+halfwidth/count)-height(y-halfwidth/count))
        g.solid((0,y,z-.087),(length,2*halfwidth/count,.211+delta*.699))
        for s in BOTH:
            g.solid((s*9.382,y,.5*(eave+z)-.104),(.299,2*halfwidth/count,z-eave+.209))
    segments=26 if g.near else 14 if g.mid else 8
    sheets=21 if g.near else 9 if g.mid else 7
    for i in range(sheets):
        a,b=((i/sheets-.5)*length,((i+1)/sheets-.5)*length)
        shade=paint('b9bdb8').vary(i,.108)
        if i in (0,sheets-1):
            shade=SEA
        if abs(i-sheets*.738)<sheets*.054:
            shade=SALMON
        for j in range(segments):
            ta,tb=angle*(j*2/segments-1),angle*((j+1)*2/segments-1)
            pts=(point(a,ta),point(b,ta),point(b,tb),point(a,tb))
            normals=(normal(ta),normal(ta),normal(tb),normal(tb))
            uv=((a,ta*radius),(b,ta*radius),(b,tb*radius),(a,tb*radius))
            col=shade.vary(i*segments+j,.041)
            if j in (0,segments-1):
                col=SEA
            if i%4==2 and i<sheets-1 and abs(j-segments*.5)<segments*.086:
                col=PANES.tint(1.229)
            g.poly(pts,col,uv=uv,normals=normals)
            if g.mid:
                h=-.161
                pts=(point(a,ta,h),point(b,ta,h),point(b,tb,h),point(a,tb,h))
                interior=Mat('a5b1aa',.827,.089,tex=1,scale=.35)
                if i%4==2 and abs(j-segments*.5)<segments*.086:
                    interior=GLOW.glow(.724)
                g.poly(pts,interior,NZ,uv,[mul(q,-1) for q in normals])
        if g.near:
            for j in range(segments):
                ta,tb=angle*(j*2/segments-1),angle*((j+1)*2/segments-1)
                g.poly((point(a,ta,.011),point(a+.033,ta,.074),point(a+.033,tb,.074),point(a,tb,.011)),IRON)
                g.poly((point(a+.033,ta,.074),point(a+.072,ta,.011),point(a+.072,tb,.011),point(a+.033,tb,.074)),ZINC)
    for s in BOTH:
        y=s*11.763
        g.box((0,y,6.061),(length,.284,.361),SEA,.029)
        if g.mid:
            g.box((0,y,5.921),(length+.057,.371,.086),ORANGE,.017)
        with g.frame((s*9.493,0,0),yaw=180 if s>0 else 0):
            for i in range(segments):
                t0,t1=angle*(2*i/segments-1),angle*(2*(i+1)/segments-1)
                a,b=point(0,t0),point(0,t1)
                bands=5 if g.near else 1
                for j in range(bands):
                    aa=(0,a[1],5.996)
                    bb=(0,b[1],5.996)
                    lo,hi=j/bands,(j+1)/bands
                    geom=[lerp(aa,a,lo),lerp(bb,b,lo),lerp(bb,b,hi),lerp(aa,a,hi)]
                    g.poly(geom,SEA,NX)
                    if g.mid:
                        g.poly([(.071,q[1],q[2]) for q in geom],IRON,X)
                if g.mid:
                    for x,axis in ((-.434,NX),(-.193,X)):
                        g.poly([point(x,t0,-.221),point(x,t0,.184),point(x,t1,.184),
                                point(x,t1,-.221)],IVORY,axis)
                    for dr,sign in ((-.221,-1),(.184,1)):
                        ns=[mul(normal(t),sign) for t in (t0,t1,t1,t0)]
                        g.poly([point(-.434,t0,dr),point(-.434,t1,dr),point(-.193,t1,dr),
                                point(-.193,t0,dr)],IVORY,ns[0],normals=ns)
                    if g.near:
                        y0,z0=a[1],a[2]
                        g.sign(-.008,y0,(z0+5.961)*.5,.061,z0-5.936,IRON)
            g.box((-.038,0,6.326),(.136,23.403,.172),SALMON,.019)
            if not g.mid:
                g.sign(-.151,0,7.833,12.777,1.087,PANES)
            if g.mid:
                g.box((-.059,0,7.833),(.148,12.931,1.228),DARK,.012)
                g.sign(-.141,0,7.833,12.777,1.087,PANES)
                for k in range(12):
                    g.box((-.144,(k-5.5)*1.138,7.833),(.064,.074,1.131),STEEL)
                text(g,-.031,0,8.967,'SKYPORT',.649,BONE,1.781,3.98,1.49,.136)
                if g.near:
                    for side in BOTH:
                        g.brand(-.028,side*7.694,7.182,.823,YELLOW)
                        for x in (-.127,.146):
                            g.box((x,side*8.109,6.541),(.169,.173,.244),NEON.glow(2.834),.011)
    if g.mid:
        # Long span arches, ridge beam and suspended inspection lights.
        for i in (-2,-1,0,1,2):
            x=i*3.679
            for j in range(segments//2):
                t0=angle*(4*j/segments-1)
                t1=angle*(4*(j+1)/segments-1)
                g.beam(point(x,t0,-.332),point(x,t1,-.332),.213,.343,DARK)
            for s in BOTH:
                g.box((x,s*11.394,3.183),(.198,.271,6.029),SEA)
                if g.near:
                    g.cyl((x,s*5.106,8.925),(x,s*5.106,7.246),.041,DARK,6)
                    ceiling_strip(g,(x,s*5.106,7.203),2.077)
        if g.near:
            for y in (-7.791,0,7.791):
                g.box((0,y,height(y)-.353),(18.951,.267,.277),IRON)
            # Bridge-mounted maintenance hoist.
            truss(g,(1.714,0,6.914),21.469,.702,YELLOW)
            g.box((1.714,3.918,6.077),(.992,2.034,.519),YELLOW,.059)
            g.box((1.714,3.918,5.74),(.883,1.572,.283),INK,.031)
            for side in BOTH:
                g.cyl((1.714,3.918+side*.4,5.729),(1.714,3.918+side*.184,4.501),.023,DARK,6)
            g.box((1.714,3.918,4.434),(.293,.658,.337),YELLOW,.024)
            g.loop((1.714,3.918,4.081),X,.236,.043,IRON,17,6,.391,5.819)

def hangar(g):
    d,w,t=18.962,23.023,.285
    high=6.084
    foundation(g,19.812,23.782,(0,0),BASALT,plaster('828583'))
    floor_lane(g,-9.769,9.769,0,6.341,YELLOW,True)
    if g.mid:
        for s in BOTH:
            for i in range(5):
                x=(i-2)*3.862
                g.face((x,s*7.282,FLOOR+.005),(.093,0,0),(0,6.862,0),IVORY,Z)
                if g.near:
                    with g.frame((x+.656,s*4.666,FLOOR+.009),pitch=-90):
                        text(g,0,0,0,'0'+str(3+i),.471,WHITE)
        for j in range(7):
            g.face((-9.491,(j-3)*1.664,FLOOR+.009),(.644,0,0),(0,.414,0),YELLOW,Z)
    for p in [(-6.878,-3.891,.186),(-4.796,7.291,.186),(4.957,-7.409,.186),
              (7.094,4.118,.186),(-1.487,1.063,.186),(.393,-7.707,.186)]:
        g.spot(p)
    for side,p,yaw,width in elevations(d,w,t):
        g.part(side,'wall')
        with g.frame(p,yaw):
            if side=='front':
                holes=[(0,13.984,FLOOR,5.458)]
            elif side=='back':
                holes=[(0,6.871,FLOOR,4.792),(-7.396,4.584,3.048,4.776),(7.423,4.716,3.048,4.776)]
            elif side=='west':
                holes=[(0,2.865,FLOOR,3.372),(-5.106,4.68,3.147,4.983),(5.106,4.68,3.147,4.983)]
            else:
                holes=[(0,4.583,3.167,4.838),(-5.813,2.645,FLOOR,3.485),(5.657,3.524,1.413,3.171)]
            wall(g,width,high,holes,paint('b0b6b1'),t,plaster('9da7a3'),base=(1.846,plaster('506979')),
                 stripe=(5.726,.261,SALMON),siding='standing',grid=1.894)
            for h in holes:
                if h[3]>4.44 and h[2]<.28:
                    door_roller(g,h,SEA)
                else:
                    trim(g,h,t,DARK,STEEL)
                    if h[2]>2.64:
                        mullions(g,h,t,5,1)
            if g.mid:
                for s in BOTH:
                    g.box((-.039,s*(width*.5-.164),3.124),(.237,.338,5.969),SEA,.008)
            if side=='front':
                for s in BOTH:
                    y=s*9.193
                    caution_post(g,(-.361,s*7.642,FLOOR))
                    g.box((-.077,y,2.956),(.191,3.704,5.498),SEA,.031)
                    text(g,-.239,y,3.233,'04',1.967,BONE,1.883,2.946,.912)
                    if not g.mid:
                        g.sign(-.221,y,2.94,3.485,5.256,SALMON)
                    if g.mid:
                        g.box((-.179,y,2.94),(.108,3.485,5.256),SALMON,.016)
                        g.brand(-.246,y,1.277,.564,INK)
                        if g.near:
                            g.chevrons(-.244,y,.623,3.226,.267,YELLOW,INK,17)
                            for k in range(9):
                                g.sign(-.249,y+(k-4)*.358,4.898,.076,.906,IRON)
                            g.box((-.198,y,5.628),(.254,3.523,.092),DARK,.009)
                    with g.frame((t,0,FLOOR),yaw=180):
                        stillage(g,(-1.184,y,0),2.543,1.803,1.533,TAN)
            elif side=='back':
                for s in BOTH:
                    pipework(g,-.216,s*10.199,high-.376,SALMON)
                    wall_lamp(g,s*4.221,3.194)
                    fanbox(g,(0,s*7.134,2.383),IVORY,.869)
                with g.frame((t,0,FLOOR),yaw=180):
                    racks(g,(-.671,-6.975,0),6.092,1.191,2.711,3)
                    counter(g,(-.489,6.367,0),3.585,.869,1.076,SEA,IVORY)
                    terminal(g,(-.468,6.611,1.078))
                    locker(g,(-.402,9.223,0),4,BLUE)
            elif side=='west':
                for s in BOTH:
                    slatted_vent(g,s*5.477,1.211,3.004,1.074,IRON)
                    downpipe(g,s*8.565,high)
                    wall_lamp(g,s*1.773,2.971)
                with g.frame((t,0,FLOOR),yaw=180):
                    racks(g,(-.604,5.271,0),4.925,1.068,3.132,3)
                    drums(g,(-.618,-5.425,0),6,TAN)
                    stillage(g,(-4.774,-5.367,0),2.339,1.753,1.967,SEA)
                    stillage(g,(-4.697,-3.145,0),1.852,1.682,1.218,TAN)
            elif side=='east':
                wall_lamp(g,-3.966,2.952)
                meter(g,-3.149,1.774)
                pipework(g,-.158,2.844,high-.42,BLUE)
                slatted_vent(g,5.527,4.817,3.374,.794)
                with g.frame((t,0,FLOOR),yaw=180):
                    racks(g,(-.688,1.977,0),3.919,1.096,3.156,3)
                    drums(g,(-.583,-2.066,0),4,SEA)
                    stillage(g,(-4.583,.581,0),1.738,2.094,1.778,SALMON)
                    stillage(g,(-4.494,2.536,0),1.715,2.171,1.308,TAN)
    hangar_roof(g)

def antenna(g,p,h):
    """Segmented four-legged mast with distinct microwave and panel arrays."""
    with g.frame(p):
        def w(z):
            return 1.367-1.071*z/h
        def col(i):
            return BONE if i%2==0 else SALMON
        bands=8
        for i in range(bands):
            z0=h*i/bands
            z1=h*(i+1)/bands
            span=w((z0+z1)*.5)
            if i%2==0:
                g.solid((0,0,z1),(span*1.93,span*1.93,2*h/bands))
            for yaw in range(0,360,90):
                with g.frame(yaw=yaw):
                    p0=(-w(z0),-w(z0),z0)
                    p1=(-w(z0),w(z0),z0)
                    q0=(-w(z1),-w(z1),z1)
                    q1=(-w(z1),w(z1),z1)
                    if g.near:
                        g.cyl(p0,q0,.115,col(i),8)
                        g.cyl(p0,p1,.083,col(i),7)
                        g.cyl(p0,q1,.058,col(i),6)
                        g.cyl(p1,q0,.058,col(i),6)
                    else:
                        g.beam(p0,q0,.161,.161,col(i))
                        if g.mid:
                            g.beam(p0,p1,.121,.121,col(i))
                            g.beam(p0,q1,.1,.1,col(i))
                    if i==0:
                        g.box(p0,(.682,.681,.437),CONCRETE,.024)
            if i in (4,7):
                g.box((0,0,z1),(span*3.189,span*3.189,.126),DARK,.012)
        for index,yaw in enumerate((0,90,180,270)):
            with g.frame(yaw=yaw):
                z=h*.873
                g.box((-1.119,0,z),(.273,.537,2.411),BONE,.069)
                if g.mid:
                    for side in BOTH:
                        g.box((-.724,0,z+side*.652),(.873,.142,.149),IRON,.014)
                    g.sign(-1.259,0,z-.758,.292,.068,ORANGE)
                    g.cyl((-1.161,0,z+1.164),(-1.161,0,z+1.732),.031,DARK,6)
                    if index%2==0:
                        with g.frame((-1.203,0,h*.57),pitch=-12):
                            g.cyl((1.002,0,0),(.319,0,0),.166,IRON,9)
                            g.cyl((.421,0,0),(-.116,0,0),.443,BONE,16,.838)
                            g.cyl((-.1,0,0),(-.183,0,0),.857,SEA,16)
                            g.cyl((-.181,0,0),(-.211,0,0),.789,BONE,16)
                            g.brand(-.217,0,.118,.461,SALMON)
                    elif g.near:
                        g.cyl((-1.39,0,h*.526),(-1.39,0,h*.786),.04,STEEL,6)
                        g.box((-.836,0,h*.601),(1.389,.116,.103),DARK)
        g.cyl((0,0,h),(0,0,h+1.018),.076,STEEL,8)
        g.cyl((0,0,h+.886),(0,0,h+1.112),.148,NEON,8)
        if g.near:
            for s in BOTH:
                g.cyl((.31*s,.031,0),(.31*s,.031,h-.056),.051,STEEL,7)
            for i in range(48):
                z=h*(i+.5)/48
                g.cyl((-.333,.031,z),(.333,.031,z),.026,STEEL,5)

def server(g,p,w=1.782):
    with g.frame(p):
        g.box((0,0,1.228),(.853,w,2.461),DARK,.028,solid=True)
        if g.mid:
            for s in BOTH:
                y=s*w*.244
                g.box((-.423,y,1.264),(.071,w*.463,2.186),INK,.013)
                for k in range(12 if g.near else 4):
                    z=.353+(.164 if g.near else .529)*k
                    g.sign(-.464,y,z,w*.429,.132,IRON if k%4==0 else BLUE)
                    g.sign(-.469,y-w*.142,z,.118,.022,SIGNAL if k%5 else AMBER)
                    g.sign(-.469,y+w*.064,z,w*.231,.047,ONYX)

def relay(g):
    d,w,t=9.675,9.834,.316
    high=3.817
    foundation(g,10.477,10.332,(0,0),BASALT,plaster('828884'))
    for p in [(-3.002,2.613,.186),(-2.218,-2.249,.188),(2.644,2.198,.186),(2.064,-1.876,.186)]:
        g.spot(p)
    for side,p,yaw,width in elevations(d,w,t):
        g.part(side,'wall')
        with g.frame(p,yaw):
            if side=='front':
                holes=[(0,2.196,FLOOR,2.89),(-3.133,2.269,1.491,2.419)]
            elif side=='back':
                holes=[(0,2.168,FLOOR,2.887),(3.139,2.309,1.467,2.41)]
            elif side=='west':
                holes=[(-2.515,2.485,2.183,2.893),(2.504,2.503,2.216,2.933)]
            else:
                holes=[(0,1.966,FLOOR,2.875)]
            wall(g,width,high,holes,CONCRETE,t,plaster('788685'),base=(.717,plaster('525f65')),stripe=(3.301,.279,SALMON))
            for h in holes:
                trim(g,h,t,DARK,STEEL)
                if side=='west':
                    mullions(g,h,t,3,1)
            if g.mid:
                for s in BOTH:
                    g.box((-.073,s*(width*.5-.213),1.978),(.304,.473,3.717),IRON,.024)
                    g.chevrons(-.23,s*(width*.5-.213),.816,.442,.59,YELLOW,INK,4)
            if side=='front':
                g.box((-.097,2.96,1.898),(.127,2.256,2.051),SEA,.039)
                if g.mid:
                    text(g,-.168,2.96,2.119,'R9',.858,BONE,1.744)
                    text(g,-.169,2.96,1.389,'UPLINK',.216,AMBER,1.513)
                    wall_lamp(g,-1.549,2.542,AMBER)
                    meter(g,1.488,1.671)
                with g.frame((t,0,FLOOR),yaw=180):
                    counter(g,(-.462,3.078,0),2.69,.783,1.056,BLUE,IRON)
                    terminal(g,(-.47,3.127,1.062))
            elif side=='back':
                fanbox(g,(0,-2.88,2.067))
                pipework(g,-.127,2.527,3.511,SALMON)
                with g.frame((t,0,FLOOR),yaw=180):
                    locker(g,(-.389,-3.048,0),4,BLUE)
            elif side=='west':
                slatted_vent(g,-2.531,1.318,2.119,.783)
                fanbox(g,(0,2.541,1.338),BONE)
                with g.frame((t,0,FLOOR),yaw=180):
                    server(g,(-.469,2.684,0))
                    server(g,(-.469,.686,0))
                    counter(g,(-.446,-2.178,0),2.648,.746,.972,SEA,IRON)
                    terminal(g,(-.427,-2.071,.978))
                    terminal(g,(-.427,-3.063,.978))
            else:
                downpipe(g,3.532,high)
                meter(g,-2.919,1.645)
                with g.frame((t,0,FLOOR),yaw=180):
                    server(g,(-.474,-2.723,0))
                    server(g,(-.474,2.711,0))
    flat(g,10.672,10.672,high-.014,CONCRETE,CONCRETE,SEA,.367,.278)
    antenna(g,(.601,.719,4.153),16.296)
    rooftop_hvac(g,(-2.714,-2.289,4.175),IVORY)
    solar(g,(2.144,-3.276,4.176),1,2,angle=19)
    for s in BOTH:
        ceiling_strip(g,(s*2.293,0,high-.1),2.018)
