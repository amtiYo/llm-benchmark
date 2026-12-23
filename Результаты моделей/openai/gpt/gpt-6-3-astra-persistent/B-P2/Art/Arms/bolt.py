"""Peregrine M93. Chassis rifle, external bolt and high magnification field optic."""
from hands import *
from carbine import grip,guard
from dmr import glass_face,dial_band

STONE=M((157,144,114),.633,.239,'paint',.751,.221)
SHALE=M((120,112,92),.598,.267,'paint',.754,.208)
MOSS=M((86,91,73),.597,.227,'paint',.714,.191)
FELT=M((103,102,81),.901,.021,'cord',.895,.049)
WAX=M((127,118,92),.833,.029,'nylon',.891,.081)
CARBON=M((61,63,61),.503,.449,'cast',.79,.215)
BLUED=M((64,68,69),.384,.657,'steel',.779,.255)
CASE=M((46,52,48),.574,.288,'cast',.754,.265)
LEAD=M((43,46,46),.751,.039,'grip',.818,.153)
WOOD=M((86,80,61),.847,.041,'grip',.87,.124)
POWDER=M((169,137,86),.435,.627,'steel',.74,.257)
PHOSPHOR=M((154,186,69),.216,.124,None,.02,.05,.167)
L_SHIFT=(4.3,0,-.52)
L_ELBOW=(-1.221,-30.764,-21.026)
KNOB=(-1.211,6.12,-4.307)
REAR=-6.271
SIGHT=8.7

def stock(g):
    # Split rear chassis. Broad cutaway where the handle and glove travel during the cycle.
    box(g,(-11.961,0,-3.522),(10.892,3.669,2.532),CASE,b=.212,r=.697,axis='x')
    box(g,(-20.111,0,-3.278),(9.992,4.217,3.886),SHALE,b=.247,r=.581,axis='x')
    profile(g,'y',[(-24.991,-4.113),(-22.743,-4.735),(-17.274,-5.052),(-10.52,-5.233),
                   (-7.793,-4.623),(-7.474,-3.879),(-16.334,-3.554),(-22.743,-3.519)],
            -1.751,1.751,STONE,b=.168,r=.217,steps=2)
    for z in (-2.897,-7.77):
        cyl(g,'x',(-27.271,0,z),.932,9.034,BLUED,b=.064,n=20)
        cyl(g,'x',(-30.457,0,z),1.236,2.554,CASE,b=.087,n=20)
    p=[(-24.512,-9.652),(-20.847,-8.508),(-18.489,-4.971),(-16.23,-4.081),(-16.124,-2.453),
       (-23.812,-2.014),(-25.581,-3.628),(-25.729,-7.991)]
    profile(g,'y',p,-1.777,1.777,SHALE,b=.184,r=.331,steps=2)
    box(g,(-23.441,0,-7.604),(5.744,3.648,2.981),STONE,b=.255,r=.541,axis='y',steps=2)
    p=[(-32.657,-10.511),(-31.075,-10.31),(-30.422,-9.154),(-30.145,-3.345),
                       (-30.519,.687),(-31.421,1.871),(-32.901,1.913)]
    profile(g,'y',p,-1.984,1.984,STONE,b=.161,r=.264,steps=2)
    box(g,(-33.061,0,-4.287),(1.388,4.113,12.77),BLACK,b=.199,r=.526,axis='x',steps=2)
    pad=[(-35.316,-10.843),(-33.379,-10.849),(-33.385,2.11),(-34.241,2.197),(-35.17,1.684),(-35.031,-4.621),(-35.44,-9.586)]
    profile(g,'y',pad,-2.256,2.256,RUBBER,b=.242,r=.379,steps=3)
    # Adjustable cheek rest and support pins.
    for x in (-24.364,-19.364):
        cyl(g,'z',(x,0,.191),.773,3.477,STEEL,b=.092,n=16)
        cyl(g,'z',(x,0,-.863),.95,.968,BLACK,b=.071,n=14)
    rest=[(-2.659,.112),(-2.673,1.318),(-2.211,2.429),(-1.361,3.013),(-.346,3.237),
          (1.176,3.113),(2.052,2.578),(2.591,1.565),(2.623,.087)]
    profile(g,'x',rest,-29.564,-16.537,LEAD,b=.229,r=.34,steps=2)
    box(g,(-22.643,0,.247),(12.462,4.878,1.248),CASE,b=.169,r=.517)
    if g.low:return
    for s in (-1,1):
        for x,z in ((-31.56,-8.449),(-31.464,-3.664),(-23.57,-7.319),(-17.167,-3.331)):
            screw(g,mul(Y,s),(x,s*(1.986 if x< -29 else (2.116 if z>-6 else 1.829)),z),r=.414,m=CARBON,kind='hex',out=.136,ring=True)
        for j in range(3):box(g,(-11.093-j*1.163,s*1.829,-3.561),(.462,.181,.819),GUN,b=.067,r=.211,axis='y',steps=2)
        box(g,(-22.916,s*2.613,.836),(11.421,.248,1.082),BLACK,b=.072,r=.322,axis='y',steps=2)
        for xx in (-27.53,-18.483):
            screw(g,mul(Y,s),(xx,2.749*s,.787),r=.292,m=STEEL,kind='torx',out=.113)
        knurl(g,'y',(-21.201,2.189*s,-2.883),1.146,1.472,CARBON,n=14)
        screw(g,mul(Y,s),(-21.201,2.922*s,-2.883),r=.629,m=GUN,kind='slot',angle=s*37,out=.112)
        cyl(g,'y',(-7.956,1.993*s,-3.555),1.015,.978,CASE,b=.09,n=16)
        cyl(g,'y',(-7.956,2.491*s,-3.555),.685,.094,SLOT,b=.038,n=16)
        mark(g,'serial2',(-23.334,2.762*s,.811),5.583,.726,'l' if s<0 else 'r')
    for j in range(12):
        z=-10.276+j*1.059
        box(g,(-35.122-.005*(z+4.324)**2,0,z),(.446,4.133,.409),PAD,b=.066,r=.159,axis='x',steps=2)
    for x in (-26.102,-26.964,-27.826):
        cyl(g,'x',(x,0,-2.897),.972,.177,IRON,b=.037,n=16)
    loop(g,(-23.472,0,-9.744),rot=(0,90,90),w=3.224,h=1.558,m=CARBON)
    box(g,(-19.333,0,-9.324),(4.712,2.984,1.477),LEAD,b=.241,r=.447,axis='y')
    box(g,(-21.162,0,-7.886),(1.748,2.377,2.231),CASE,b=.142)
    for j in range(4):box(g,(-20.664+j*.912,0,-10.007),(.432,2.496,.29),RUBBER,b=.067)

def breech(g):
    # Clearance under the rotating handle, open right face, raised left locking shoulder.
    low=[(-8.886,-2.449),(-8.329,-4.409),(-5.322,-4.797),(-2.137,-4.901),(6.496,-5.123),
         (6.668,-7.761),(7.318,-8.728),(17.634,-8.534),(18.791,-5.568),(19.527,-2.721),
         (18.973,-1.601),(1.448,-1.59),(-1.916,-2.553),(-6.847,-2.451)]
    profile(g,'y',low,-2.065,2.065,STONE,b=.194,r=.156,steps=2)
    box(g,(10.956,0,-1.679),(21.881,4.389,.735),CASE,b=.097,r=.163)
    # The upper is cut away on the right, exposing the moving bolt.
    profile(g,'x',[(-2.262,-1.479),(-1.328,-1.778),(-1.289,1.998),(-1.711,2.062),(-2.223,1.413)],
               -4.445,20.247,CASE,b=.089)
    box(g,(10.247,0,1.944),(19.93,3.771,.622),CASE,b=.1,r=.293,axis='z',steps=2)
    for x,w in ((2.667,4.374),(18.577,4.764)):
        profile(g,'x',[(-2.083,-1.502),(2.043,-1.502),(2.278,-.783),(2.278,.828),(1.813,1.927),
             (-1.815,1.927),(-2.124,.813)],x-w*.5,x+w*.5,CASE,b=.131,r=.18,steps=2)
    box(g,(10.29,0,2.302),(20.49,3.152,.469),BLUED,b=.11,r=.247)
    rail(g,.453,20.413,2.381,CARBON)
    box(g,(12.307,0,-8.393),(11.171,4.626,1.083),SHALE,b=.16,r=.294,axis='y',steps=2)
    mark(g,'peregrine',(10.277,-2.287,.008),9.27,1.497)
    for s in (-1,1):
        p=[(7.369,-7.798),(17.49,-7.664),(18.508,-3.298),(18.384,-2.346),(9.141,-2.346),(7.498,-3.447)]
        profile(g,'y',p,min(2.013*s,2.257*s),max(2.013*s,2.257*s),SHALE,b=.09,r=.224,steps=2)
        mark(g,'bolt',(12.466,s*2.281,-5.694),5.79,1.971,'l' if s<0 else 'r')
        if g.low:continue
        for x,z in ((-4.846,-3.706),(-1.446,-3.781),(3.684,-3.493),(5.98,-3.479),(8.319,-5.268),(16.851,-4.918),(17.646,-3.269)):
            screw(g,mul(Y,s),(x,(2.267 if x>7 else 2.084)*s,z),r=.32 if x>7 else .263,m=GUN,kind='torx',out=.103,ring=True,angle=x)
        for x in (2.634,18.897):
            screw(g,mul(Y,s),(x,2.297*s,.142),r=.549,m=CARBON,kind='hex',ring=True,out=.147)
        box(g,(12.643,s*2.274,-3.472),(6.649,.148,.927),STONE,b=.057,r=.311,axis='y',steps=2)
        mark(g,'serial2',(12.51,s*2.357,-3.475),4.97,.691,'l' if s<0 else 'r')
        box(g,(6.789,s*2.113,-5.438),(1.256,.437,2.434),CASE,b=.092,r=.39,axis='y',steps=2)
        for j in range(3):box(g,(6.783,s*2.352,-6.037+j*.552),(.916,.178,.277),BLUED,b=.048)
    box(g,(-3.436,-1.854,-1.522),(5.302,1.146,1.058),CASE,b=.147,r=.377,axis='y',steps=2)
    if g.low:return
    # Thumb safety pad and load indicator project to the left for visibility.
    cyl(g,'y',(-3.337,-2.364,-1.626),.864,.581,CARBON,b=.104,n=16)
    with g.group(rot=(16,0,0),pivot=(-3.337,0,-1.626)):
        box(g,(-4.426,-2.721,-1.634),(3.651,.589,.928),GUN,b=.127,r=.339,axis='y',steps=2)
        for j in range(4):
            box(g,(-5.866+j*.467,-3.019,-1.634),(.203,.132,.771),DARK,b=.046)
    for x,m in ((-4.41,GRAY),(-2.057,RED)):
        cyl(g,'y',(x,-2.396,-1.891),.184,.19,m,b=.032,n=10)
    screw(g,NY,(-3.387,-3.029,-1.638),r=.316,m=STEEL,kind='hex',out=.065)
    box(g,(-3.51,-2.227,.061),(1.188,.493,1.756),CARBON,b=.084,r=.322,axis='y',steps=2)
    for j in range(3):box(g,(-3.495,-2.471,-.429+j*.446),(.819,.172,.177),BLACK,b=.036)
    for x in (7.595,16.952):
        screw(g,NZ,(x,0,-8.907),r=.231,m=BLACK,out=.108)

def box_mag(g):
    with g.group(at=(12.247,0,-8.217),rot=(1.61,0,0)):
        box(g,(0,0,-1.711),(9.907,3.634,10.837),CARBON,b=.194,r=.367,axis='z')
        box(g,(0,0,-6.913),(10.445,4.248,1.317),CASE,b=.169,r=.499)
        box(g,(0,0,-3.531),(10.154,3.896,2.739),WAX,b=.118,r=.391)
        box(g,(0,0,-2.066),(10.119,3.921,.351),LEAD,b=.052)
        if not g.low:
            box(g,(0,0,3.292),(9.633,3.299,2.184),DARK,b=.152)
            cyl(g,'x',(-1.107,-.223,4.367),.712,6.718,BRASS,b=.073,n=14)
            lathe(g,'x',(0,-.223,4.367),[(1.921,.694),(2.367,.483),(3.405,.392),(4.111,.268),(4.518,.055)],POWDER,n=14)
        for s in (-1,1):
            mark(g,'mag05',(-1.436,2.013*s,-3.451),3.437,1.674,'l' if s<0 else 'r')
            if g.low:continue
            for x1 in (-3.911,-2.167,1.289,3.668):
                box(g,(x1,1.788*s,-5.447),(.688,.295,1.437),CASE,b=.069,r=.287,axis='y',steps=2)
                box(g,(x1,1.788*s,-1.263),(.688,.273,1.213),CASE,b=.072,r=.277,axis='y',steps=2)
            for x1 in (-3.774,3.774):
                screw(g,mul(Y,s),(x1,2.151*s,-6.96),r=.259,m=STEEL,kind='torx',out=.067)
            box(g,(2.724,s*1.994,-3.457),(2.617,.211,1.127),CORD,b=.082)
            mark(g,'dir',(2.742,s*2.112,-3.461),2.167,.679,'l' if s<0 else 'r',rot=180 if s<0 else 0)

def handle(g):
    cyl(g,'x',(6.222,0,0),1.262,19.991,STEEL,b=.137,n=28)
    cyl(g,'x',(-1.551,0,0),1.559,3.664,CARBON,b=.169,n=24)
    cyl(g,'x',(-3.531,0,0),1.462,1.71,CASE,b=.15,n=22)
    cyl(g,'x',(-4.551,0,0),1.053,.611,BLUED,b=.095,n=19)
    cyl(g,'x',(-4.962,0,0),.517,.484,BLACK,b=.076,n=14)
    cyl(g,'x',(-5.238,0,0),.336,.139,RED,b=.037,n=12)
    root=(-.944,1.091,-.141);bend=(-.997,3.354,-1.223)
    beam(g,root,bend,.751,CARBON,bevel=.097,n=14)
    direction=unit(sub(KNOB,bend))
    beam(g,mad(bend,direction,-.417),mad(KNOB,direction,-.255),.539,BLUED,bevel=.084,n=16)
    with g.group(at=KNOB,axes=orient(direction,up=X)):
        body=[(-2.154,0),(-2.154,.871),(-1.917,1.059),(-1.453,1.156),(-1.11,1.406),
              (.836,1.588),(1.242,1.488),(1.448,1.274),(1.467,.886),(1.323,.789),(1.322,0)]
        lathe(g,'x',O,body,CASE,n=27,bands={5:BLUED,7:GUN,8:BLACK,9:DARK})
        if not g.low:
            cyl(g,'x',(-1.675,0,0),1.194,.227,BLUED,b=.056,n=18)
            for k in range(14):
                with g.group(rot=(0,0,k*360/14)):
                    with g.group(at=(.079,0,1.484),rot=(5,0,0)):
                        box(g,O,(1.933,.247,.233),LEAD,b=.067,r=.123,axis='z',steps=2)
            screw(g,X,(1.368,0,0),r=.673,m=GUN,kind='hex',out=.169)
            tube(g,'x',(-.911,0,0),1.472,1.334,.156,SHALE,b=.031,n=20)
    if g.low:return
    for j in range(5):
        with g.group(rot=(0,0,72*j)):
            box(g,(9.674,0,1.249),(9.347,.391,.126),BLUED.tint(.713),b=.043,r=.166)
            box(g,(-2.271,0,1.569),(1.391,.441,.093),STEEL,b=.037,r=.191)
    for x1 in (-3.937,-3.497,-3.116):tube(g,'x',(x1,0,0),1.491,1.374,.153,GUN,b=.041,n=18)

def fluted(g,x0,x1):
    if g.low:
        cyl(g,'x',((x0+x1)*.5,0,0),1.508,x1-x0,CARBON,n=18)
        return
    rows=[];sh=[];coords=[]
    n=48;ng=17
    for j in range(ng+1):
        t=j/ng;x=mix(x0,x1,t);row=[];shade=[];tex=[]
        for i in range(n+1):
            a=i*tau/n+1.794*t
            f=min(1.,t*ng,(1-t)*ng)*(0,.482,1.,1.,.493,0)[i%6]
            r=1.521-.206*f
            if i<n:row.append((x,r*cos(a),r*sin(a)));shade.append(1.-f*.165)
            tex.append(uv(BLUED,(t-.5)*12.,(i/n-.5)*9.311))
        rows.append(row);sh.append(shade);coords.append(tex)
    ribbon(g,rows,BLUED,tex=coords,shade=sh)

def binding(g,start,end,r,s,seed=5):
    """Irregular overlapping twill and loosened ties, with rolled edges and fibers."""
    cloth=SLEEVE.tint(.967)
    if g.low:
        cyl(g,'x',((start+end)*.5,0,0),r+.161,end-start,cloth,n=16)
        for t in (.141,.847):
            cyl(g,'x',(mix(start,end,t),0,0),r+.265,1.988,FELT,n=16)
        return
    rng=random.Random(seed)
    n=20
    # Narrow wraps wind down the barrel. Different roll and tension avoids stamped repeats.
    pitch=(end-start)/s
    def point(f,a,y=0):
        z=.118*sin(3*a+f*.714)+.154*sin(a*2.7+f*.282)
        rad=r+.179+.043*sin(5*a+f*.689)+.033*sin(7*a-f*2.661)+.038*sin(12*a+f+seed)+y
        return mix(start,end,f/s)+z,rad*cos(a),rad*sin(a)
    for j in range(s):
        color=rng.choice([cloth,cloth.tint(.99),cloth.tint(1.09),FELT]) if j>0 else cloth
        angle=rng.uniform(-.041,.051)
        slope=rng.uniform(-.116,.132)
        rows=[];shade=[];tex=[]
        for k,d in enumerate((-.081,.004,.191,.672,.917,1.028,1.047)):
            row=[];sh=[];coords=[]
            for i in range(n+1):
                a=tau*i/n
                f=j+d+.175*cos(a+.283*j)+slope*sin(a*1.038+j*.71)
                bump=(.004,.095,.074,.129,.124,.197,-.037)[k]+.041*sin(i*1.67+j+k*2.941)
                if i<n:
                    row.append(point(f,a,bump))
                    sh.append((.74,.94,.892,1.,.954,1.032,.681)[k])
                coords.append(uv(color,(f-s*.5)*pitch,(a-pi)*r*.98))
            rows.append(row);shade.append(sh);tex.append(coords)
        ribbon(g,rows,color,shade=shade,tex=tex)
        if j>0 and rng.random()<.548:
            edge=rows[-2]
            hose(g,edge[3:16],.059,FELT,n=5)
    for j,t in enumerate((.157,.856)):
        x=mix(start,end,t)
        with g.group(at=(x,0,0),rot=((-5 if j==0 else 8),2.77*j,0)):
            w=1.414
            ellipse(g,[(-.839,r+.17,r+.19,.693),(-.727,r+.364,r+.387),(.516,r+.418,r+.415),(.717,r+.273,r+.251,.72)],
               FELT if j else WAX,n=22,wrinkle=.024,seed=seed+j,warp=.076,bias=2.69,uf=.597)
            h=r+.391
            box(g,(0,-h,.061),(1.281,.453,1.977),CORD,b=.077)
            for z in (-.68,.68):
                box(g,(0,-h-.267,z),(1.511,.162,.237),CARBON,b=.057)
            # Frayed short overlap tabs.
            for k in range(5):
                xj=-.503+.247*k
                hose(g,[(xj,-h-.231,-.638),(xj+.089,-h-.299,-.913),
                        (xj+rng.uniform(-.212,.154),-h-.267,-1.179-rng.random()*.32)],.039,STITCH.tint(.809),n=4)
    for j in range(7):
        a=rng.uniform(1.26,3.849);f=rng.uniform(.782,s-.571)
        width=rng.uniform(.119,.241)
        points=[];shade=[];tex=[]
        for k in range(6):
            row=[];sh=[];coords=[]
            for u in (-1,1):
                aa=a-.089*k+u*width/(2*r)
                row.append(point(f+k*.077,aa,.297+.076*k+.076*sin(k*1.693+j)))
                sh.append(.923+.111*sin(aa+k*.791))
                coords.append(uv(FELT,j-2.+u*.22,k*.448))
            points.append(row);shade.append(sh);tex.append(coords)
        ribbon(g,points,FELT if j%2 else WAX,closed=False,tex=tex,shade=shade)

def brake(g):
    # Three rectangular side windows, directing attention to the long, heavy muzzle silhouette.
    cyl(g,'x',(80.019,0,0),1.664,2.074,BLACK,b=.124,n=8,smooth=False,offset=pi/8)
    cyl(g,'x',(81.547,0,0),1.917,1.611,CARBON,b=.115,n=8,smooth=False,offset=pi/8)
    for s in (-1,1):
        p=[(-2.069,.944),(-1.648,1.703),(-1.094,1.966),(1.094,1.966),(1.648,1.703),(2.069,.944)]
        profile(g,'x',[(y,z*s) for y,z in p],82.286,92.486,BLUED,b=.081)
    for j in range(4):
        x=82.727+3.031*j
        p=[(-1.773,-1.193),(1.773,-1.193),(2.071,-.809),(2.071,.809),(1.773,1.193),
           (-1.773,1.193),(-2.071,.809),(-2.071,-.809)]
        profile(g,'x',p,x-.466,x+.466,CARBON,b=.082)
        if g.low:continue
        for s in (-1,1):box(g,(x,s*2.073,0),(.533,.089,1.461),GUN,b=.032)
    tube(g,'x',(92.177,0,0),1.087,.676,.646,BLUED,b=.067,n=20,inside=SLOT)
    cyl(g,'x',(92.243,0,0),.692,.051,SLOT,n=14)
    if not g.low:
        for j in range(3):box(g,(84.391+j*3.077,0,1.973),(1.464,1.17,.102),SLOT,b=.041,r=.329,steps=2)
        for s in (-1,1):screw(g,mul(Y,s),(81.343,1.766*s,.021),r=.376,m=GUN,kind='hex')

def folded_bipod(g):
    box(g,(49.96,0,-3.081),(5.826,4.344,1.881),GUN,b=.184,r=.347,steps=2)
    box(g,(49.237,0,-4.372),(4.791,3.173,1.38),MOSS,b=.106,r=.448,axis='y',steps=2)
    for s in (-1,1):
        cy=s*2.626
        with g.group(at=(50.624,cy,-3.734),rot=(1.288,2.441*s,0)):
            cyl(g,'y',O,1.476,2.144,CASE,b=.139,n=18)
            cyl(g,'x',(8.713,0,0),.876,16.987,CARBON,b=.107,n=14)
            cyl(g,'x',(6.951,0,0),1.033,9.163,MOSS,b=.119,n=12)
            cyl(g,'x',(16.297,0,0),1.073,1.976,CASE,b=.123,n=16)
            cyl(g,'x',(19.443,0,0),.701,6.636,BLUED,b=.077,n=14)
            cyl(g,'x',(22.213,0,0),1.209,2.311,RUBBER,b=.217,n=14)
            if g.low:continue
            for j in range(3):cyl(g,'x',(21.594+j*.557,0,0),1.294,.211,LEAD,b=.046,n=14)
            for j in range(6):cyl(g,'x',(11.55+j*.674,0,0),.954,.359,BLACK,b=.061,n=12)
            for j in range(3):box(g,(6.837,1.002*s,-.424+j*.421),(7.147,.113,.206),SHALE,b=.036)
            for j in range(4):
                cyl(g,'y',(17.898+j*.829,.686*s,0),.201,.092,SLOT,n=8)
            knurl(g,'y',(0,1.113*s,0),1.176,.615,GUN,n=16)
            screw(g,mul(Y,s),(0,1.433*s,0),r=.678,m=STEEL,kind='hex',out=.166)
            box(g,(1.319,1.095*s,-.789),(3.109,.486,.579),CARBON,b=.096,axis='y',r=.183)
    if not g.low:
        knurl(g,'z',(49.69,0,-5.319),1.197,.842,CARBON,n=14)
        screw(g,NZ,(49.683,0,-5.694),r=.649,m=BLACK,kind='hex',out=.133)

def chassis(g):
    fluted(g,20.227,80.352)
    for x,width in ((21.8,5.158),(52.428,2.438)):
        p=[(-2.391,-1.636),(-1.562,-3.471),(1.562,-3.471),(2.391,-1.636),
           (2.391,.864),(1.27,2.067),(-1.27,2.067),(-2.391,.864)]
        profile(g,'x',p,x-width*.5,x+width*.5,STONE,b=.138,r=.188,steps=2)
    box(g,(38.019,0,-2.729),(30.474,4.074,1.369),SHALE,b=.178,r=.269,axis='x',steps=2)
    for s in (-1,1):
        box(g,(38.228,2.208*s,1.082),(29.716,.545,.657),STONE,b=.097)
        box(g,(38.228,2.177*s,-1.527),(29.714,.711,1.243),STONE,b=.143,r=.264,axis='x',steps=2)
        for j in range(6):
            with g.group(at=(24.182+j*5.391,2.216*s,-.087),rot=(12*(-1)**j,0,0)):
                box(g,O,(1.018,.534,2.596),STONE,b=.107)
        if not g.low:
            for x1 in (20.676,23.031,52.364):
                screw(g,mul(Y,s),(x1,s*2.411,-.316),r=.437,m=CARBON,kind='torx',out=.177,ring=True,angle=x1)
            for j in range(3):
                x1=38.296+4.658*j
                box(g,(x1,2.084*s,-2.711),(3.781,.114,.696),CASE,b=.052,r=.302,axis='y',steps=2)
    # Padded supports for the gloved palm.
    for s in (-1,1):
        box(g,(34.861,s*2.369,-.651),(13.284,.437,2.839),WOOD,b=.144,r=.601,axis='y',steps=3)
        if not g.low:
            for j in range(10):
                box(g,(29.346+1.193*j,s*2.552,-.703),(.688,.236,2.134),FELT,b=.058,r=.325,axis='y',steps=2)
            for x in (29.325,40.571):screw(g,mul(Y,s),(x,s*2.714,-.734),r=.297,m=BLACK,kind='torx')
    box(g,(33.302,0,-3.486),(13.914,3.149,.722),WOOD,b=.146,r=.406,steps=2)
    rail(g,20.656,31.411,2.006,CARBON)
    rail(g,46.733,53.654,2.011,CARBON)
    box(g,(21.847,0,-3.771),(4.977,4.448,1.479),CARBON,b=.14,r=.294,steps=2)
    if not g.low:
        for s in (-1,1):
            screw(g,mul(Y,s),(21.843,2.236*s,-3.734),r=.411,m=GUN,kind='hex',out=.097)
        cyl(g,'x',(55.169,0,0),1.673,.864,BLACK,b=.091,n=18)
        for j in range(3):cyl(g,'x',(76.663+j*.644,0,0),1.572,.283,CASE,b=.067,n=16)
    binding(g,57.153,74.922,1.54,6)
    folded_bipod(g)
    brake(g)

def saddle(g):
    # Stepped mounts are direct to the upper receiver, preserving a clear view of the bolt.
    rail_mount(g,16.139,-5.904,17.146,width=4.386,side=-1,label=False)
    for x1 in (10.539,21.697):
        p=[(-1.884,-5.212),(1.884,-5.212),(1.831,-4.283),(1.336,-3.491),(1.621,-1.196),
           (1.004,-.58),(-1.004,-.58),(-1.621,-1.196),(-1.336,-3.491),(-1.831,-4.283)]
        profile(g,'x',p,x1-1.196,x1+1.196,CASE,b=.112,r=.139,steps=2)
        cyl(g,'x',(x1,0,0),2.192,2.528,CASE,b=.119,n=26)
        box(g,(x1,0,.108),(2.441,6.259,.39),BLUED,b=.083)
        for s in (-1,1):
            box(g,(x1,2.447*s,.424),(2.483,1.336,.849),CARBON,b=.101,r=.287,steps=2)
            if g.low:continue
            for dx in (-.576,.576):
                screw(g,Z,(x1+dx,2.48*s,.874),r=.344,m=STEEL,kind='torx',out=.123,angle=dx+1.51)
            box(g,(x1,s*1.443,-3.344),(1.518,.404,1.918),BLACK,b=.095,axis='y',r=.317,steps=2)
            screw(g,mul(Y,s),(x1,s*1.639,-3.411),r=.447,m=GUN,kind='hex',out=.193)
        if g.low:continue
        box(g,(x1,0,2.143),(1.586,1.336,.113),GUN,b=.041)
        screw(g,Z,(x1,0,2.193),r=.35,m=BLACK,kind='slot',angle=-21)
    box(g,(16.1,0,-4.926),(8.669,3.737,.482),GUN,b=.077)
    if not g.low:mark(g,'scopeID',(16.341,-2.36,-5.486),4.877,.658)

def turrets(g):
    x=16.072
    box(g,(x,0,0),(6.314,3.685,3.728),CARBON,b=.462,r=.676,axis='x')
    for s in (-1,1):
        with g.group(at=(x,0,0),rot=(0,0,s*90)):
            # Variable focus and wind caps with a slotted plate, calibrated rings and witness ticks.
            r=2.187 if s<0 else 2.094
            cyl(g,'z',(0,0,2.456),r,1.945,CASE,b=.139,n=28)
            knurl(g,'z',(0,0,4.039),r+.113,1.388,CARBON,n=23)
            cyl(g,'z',(0,0,4.761),r-.096,.343,CASE,b=.066,n=24)
            if g.low:continue
            dial_band(g,'z',(0,0,2.668),r+.028,1.021)
            box(g,(-r-.027,0,1.859),(.112,.153,.443),GRAY)
            for x1 in (-1.133,1.133):
                for y1 in (-1.132,1.132):
                    screw(g,Z,(x1,y1,4.951),r=.181,m=IRON,kind='torx',out=.036,angle=x1+y1)
            if s==-1:
                cyl(g,'z',(0,0,4.927),1.389,.147,BLACK,b=.057,n=18)
                mark(g,'mrad',(0,0,5.016),2.029,.694,'top',rot=-90)
            else:
                screw(g,Z,(0,0,4.94),r=1.073,m=GUN,kind='slot',out=.188,angle=17)
    with g.group(at=(x,0,0)):
        cyl(g,'z',(0,0,2.836),2.39,2.748,CASE,b=.147,n=32)
        knurl(g,'z',(0,0,4.802),2.513,1.679,CARBON,n=29,b=.093)
        cyl(g,'z',(0,0,5.637),2.336,.319,GUN,b=.088,n=32)
        if g.low:return
        tube(g,'z',(0,0,2.157),2.461,2.237,.223,POWDER,b=.038,n=28)
        dial_band(g,'z',(0,0,3.147),2.414,1.299)
        screw(g,Z,(0,0,5.774),r=.986,m=BLACK,kind='slot',out=.126,angle=-12)
        for j in range(4):
            a=.527+j*pi/2
            screw(g,Z,(1.611*cos(a),1.611*sin(a),5.804),r=.302,m=IRON,kind='torx',out=.072)
        box(g,(-2.427,0,2.063),(.142,.217,.782),RED)
        box(g,(-2.511,0,4.118),(.142,.131,.366),GRAY)

def spirit(g):
    # Peripheral anti-cant level, clear aperture kept unobstructed.
    with g.group(at=(9.73,-3.862,-1.663)):
        box(g,(.257,.87,.036),(1.662,3.549,1.386),CASE,b=.135,r=.343,axis='x',steps=2)
        box(g,(-.692,-.638,0),(1.477,5.064,1.61),CARBON,b=.147,r=.482,axis='x',steps=3)
        if g.low:
            box(g,(-1.429,-.698,.037),(.163,2.548,.557),PHOSPHOR)
            return
        frame(g,'x',(-1.465,-.707,.023),3.493,1.284,.398,.487,.161,GUN,BLACK,b=.039,steps=3)
        box(g,(-1.472,-.722,.032),(.154,3.251,.998),SLOT,b=.046,r=.405,axis='x',steps=2)
        cyl(g,'y',(-1.457,-.718,.032),.272,2.637,PHOSPHOR,b=.067,n=16)
        for d in (-1,1):
            for j in range(2):
                cyl(g,'y',(-1.478,-.718+d*(.474+j*.097),.032),.297,.055,BLACK,n=12)
            screw(g,NX,(-1.433,-.663+2.011*d,.107),r=.231,m=GUN,kind='hex',out=.066)
        cyl(g,'y',(-1.507,-.724,.077),.238,.647,PHOSPHOR.tint(.688),b=.111,n=16)
        cyl(g,'y',(-1.531,-.724,.074),.232,.571,PHOSPHOR.tint(1.44),b=.11,n=16)
        box(g,(-1.749,-.727,.163),(.025,2.119,.047),PHOSPHOR.tint(1.552))
        for x1 in (-.939,-.023):screw(g,Z,(x1,-2.491,.839),r=.215,m=STEEL,kind='torx',out=.053)

def eyepiece(g):
    # Rubberized ocular rim, recessed blue lens and scalloped throw ring.
    tube(g,'x',(.084,0,0),3.192,2.536,1.183,LEAD,b=.124,n=46,inside=SLOT)
    tube(g,'x',(.781,0,0),3.087,2.493,.753,CASE,b=.083,n=46,inside=BLACK)
    glass_face(g,.697,2.631,n=46)
    cyl(g,'x',(5.972,0,0),3.052,2.875,CASE,b=.159,n=36)
    knurl(g,'x',(6.263,0,0),3.113,2.196,LEAD,n=25,b=.078)
    with g.group(rot=(0,0,-46)):
        p=[(-1.212,2.884),(1.212,2.884),(.996,3.451),(.494,4.268),(.43,4.679),(-.399,4.677),(-.546,4.282),(-.992,3.673)]
        profile(g,'x',p,5.362,7.079,CARBON,b=.114,r=.199,steps=2)
        screw(g,NX,(5.329,0,3.68),r=.379,m=STEEL,kind='hex',out=.141)
    if g.low:return
    tube(g,'x',(-.438,0,0),3.256,2.845,.374,RUBBER,b=.079,n=46,inside=LEAD)
    tube(g,'x',(-.223,0,0),2.705,2.478,.593,BLUED,b=.053,n=46,inside=SLOT)
    tube(g,'x',(.198,0,0),2.541,2.352,.378,CARBON,b=.021,n=44,inside=BLACK)
    tube(g,'x',(.456,0,0),2.481,2.323,.284,DARK,b=.025,n=44,inside=GLASS)
    tube(g,'x',(1.576,0,0),2.948,2.763,.331,POWDER,b=.058,n=38)
    tube(g,'x',(2.167,0,0),2.941,2.799,.217,CASE,b=.039,n=38)
    cyl(g,'x',(3.564,0,0),2.92,1.987,CARBON,b=.072,n=38)
    for j in range(8):
        with g.group(rot=(0,0,45*j+22.5)):
            box(g,(-.536,0,2.755),(.104,.277,.163),SLOT,b=.036)
            box(g,(1.161,0,3.071),(.367,.426,.193),CARBON,b=.043)
    # Engraved graduations face the operator along the rear circumference.
    dial_band(g,'x',(3.462,0,0),2.941,1.317,key='highzoom',start=3.542,span=-1.828,ng=25)
    for j in range(11):
        a=math.degrees(1.715+j*.183)-90.
        with g.group(rot=(0,0,-a)):
            box(g,(2.591,0,2.949),(.296 if j%2==0 else .173,.089,.073),GRAY)
    with g.group(rot=(0,0,-71.64)):
        p=[(-.153,2.943),(.153,2.943),(0,3.114)]
        profile(g,'x',p,2.224,2.569,RED,b=.014)
    for j in range(13):
        with g.group(rot=(0,0,j*(360/13))):
            box(g,(6.277,0,3.143),(1.571,.546,.194),LEAD,b=.063,r=.249,axis='z',steps=2)
    tube(g,'x',(7.867,0,0),2.304,2.048,.329,POWDER,b=.053,n=32)
    tube(g,'x',(8.412,0,0),2.018,1.733,.457,CASE,b=.041,n=32)

def optic(g):
    with g.group(at=(REAR,0,SIGHT)):
        p=[(1.193,0),(1.193,2.866),(6.801,2.866),(7.329,2.631),(8.583,1.836),
           (24.388,1.836),(25.744,2.115),(29.814,3.347),(31.634,3.634),(39.878,3.634),
           (40.214,3.426),(40.214,0)]
        lathe(g,'x',O,p,CARBON,n=42)
        saddle(g);eyepiece(g);spirit(g);turrets(g)
        tube(g,'x',(41.213,0,0),3.645,3.281,3.183,CASE,b=.103,n=38,inside=SLOT)
        glass_face(g,40.353,3.393,False,n=40)
        # Wrapped bell with two circumferential bands, retaining caps and guard strap.
        binding(g,31.742,39.143,3.621,3,seed=13)
        if g.low:return
        for x1,r,w,m in ((29.942,3.516,.349,POWDER),(30.702,3.628,.376,GUN),(40.176,3.687,.474,CARBON),(42.254,3.763,.786,LEAD)):
            tube(g,'x',(x1,0,0),r,r-.223,w,m,b=.061,n=37)
        for j in range(12):
            with g.group(rot=(0,0,j*30)):
                box(g,(41.568,0,3.615),(1.218,.487,.205),CASE,b=.063,r=.211,axis='z',steps=2)
        # Thin honeycomb mask on the front element.
        for j in range(-4,5):
            for k in range(-4,5):
                p=(40.712,.699*j,.87*(k+.5*(j%2)))
                if math.hypot(p[1],p[2])>2.936:continue
                tube(g,'x',p,.482,.445,.586,CASE,n=6,inside=DARK)

def bolt(body,mag,moving):
    stock(body)
    breech(body)
    grip(body,LEAD);guard(body,SHALE)
    box_mag(mag);handle(moving)
    chassis(body)
    optic(body)
def bolt_hands(l,r):
    with l.group(at=L_SHIFT):lhand(l)
    sleeve(l,add(LEFT_W,L_SHIFT),L_ELBOW,seed=16)
    rhand(r);sleeve(r,RIGHT_W,RIGHT_E,False,False,5)
