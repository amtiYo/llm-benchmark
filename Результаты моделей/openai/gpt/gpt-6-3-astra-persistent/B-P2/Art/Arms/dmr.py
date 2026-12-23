"""Marlin D82 marksman rifle with long eye relief scope, adjustable chassis and folded bipod."""
from carbine import grip,guard,guard_panel
from hands import *
OLIVE=M((102,103,82),.59,.257,'paint',.81,.211)
CARBON=M((57,59,57),.47,.438,'cast',.72,.252)
BLUED=M((55,58,59),.37,.64,'steel',.72,.278)
FIBER=M((66,67,61),.651,.055,'grip',.818,.113)

def glass_face(g,x,r,back=True,n=40):
    if g.low or g.name not in ('ArmDMR','ArmTube','ArmBolt'):
        mat=WHITE._replace(rough=.206,metal=.285,glow=.037,detail=.02)
        x0,y0,x1,y1=MARK['lens']
        seq=12 if g.low else n
        for j in range(seq):
            a,b=j*tau/seq,(j+1)*tau/seq
            pts=[(x,0,0),(x,r*cos(a),r*sin(a)),(x,r*cos(b),r*sin(b))]
            uvv=[(mix(x0,x1,.5+.5*y/r),mix(y0,y1,.5-.5*z/r)) for x,y,z in pts]
            g.face(pts,NX if back else X,mat,uvv)
        return
    # Slightly convex sealed glass. Reflections roll over the smoothly changing
    # normals. The colored ghost on the inner coating has its own falloff, with
    # a bright crescent across the upper left and a fainter warm return.
    side=-1. if back else 1.
    angle=-.164 if g.name.startswith('ArmBolt') else .24 if g.name.startswith('ArmTube') else 0.
    if not back:angle+=.438
    rows=(0.,.17,.31,.456,.592,.686,.734,.769,.808,.834,.873,.914,.941,.957,1.)
    count=n+8
    rings=[]
    for f in rows:
        row=[]
        for j in range(count):
            a=tau*j/count
            y=f*cos(a);z=f*sin(a)
            u=f*cos(a+angle);v=f*sin(a+angle)
            bend=.091 if back else .061
            p=(x+side*bend*r*(1.-f*f),r*y,r*z)
            norm=unit((side,2.*bend*y,2.*bend*z))
            sky=.5+.5*math.tanh((v-.218*u-.103-.088*u*u)/.159)
            crest=math.exp(-((u+.497)/.39)**2-((v-.442-.191*u)/.328)**2)
            line=math.exp(-((v-.174*u-.422)/.091)**2-((u+.33)/.497)**2)
            ghost=math.exp(-((u+.55)/.27)**2-((v-.62)/.273)**2)
            arc=ghost*math.exp(-((f-.809)/.034)**2)
            burn=math.exp(-((u-.425)/.514)**2-((v+.661)/.277)**2)
            rim=math.exp(-((f-.925)/.027)**2)
            depth=clamp(1.11-.471*f*f)
            tint=(18.,25.,32.)
            for level,col in ((sky*depth,(17.,37.,48.)),(crest,(18.,37.,43.)),
                              (line,(18.,24.,27.)),(rim,(36.,29.,47.)),
                              (ghost,(26.,41.,47.)),(arc,(66.,83.,85.)),
                              (burn,(29.,13.,17.)),(burn*rim,(48.,19.,14.))):
                tint=mad(tint,col,level)
            glint=math.exp(-((u+.472)/.176)**2-((v-.666)/.141)**2-((f-.809)/.017)**2)
            tint=mad(tint,(66.,61.,53.),glint)
            fade=.64+.36*clamp((1.-f)*21.)
            glass=M(mul(tint,fade*.946),.152+.052*f,.217,None,.013,.0,.199+.126*arc+.129*glint)
            row.append(g.vertex(p,norm,uv(WHITE,0.,0.),glass))
        rings.append(row)
    for k,(a,b) in enumerate(zip(rings,rings[1:])):
        for j in range(count):
            h=(j+1)%count
            g.tri(a[j],b[j],b[h])
            if k:g.tri(a[j],b[h],a[h])

def dial_band(g,axis,p,r,h,key='dial',start=0.,span=tau,ng=48):
    if g.low:return
    x0,y0,x1,y1=MARK[key]
    a,u,v=basis(axis)
    for j in range(ng):
        theta=start+j*span/ng;phi=start+(j+1)*span/ng
        n0=add(mul(u,cos(theta)),mul(v,sin(theta)))
        n1=add(mul(u,cos(phi)),mul(v,sin(phi)))
        p0=mad(p,n0,r);p1=mad(p,n1,r)
        pts=[mad(p0,a,-h*.5),mad(p1,a,-h*.5),mad(p1,a,h*.5),mad(p0,a,h*.5)]
        u0=mix(x0,x1,j/ng);u1=mix(x0,x1,(j+1)/ng)
        if axis=='z':u0=x0+x1-u0;u1=x0+x1-u1
        g.face(pts,[n0,n1,n1,n0],WHITE.tint(.805),[(u0,y1),(u1,y1),(u1,y0),(u0,y0)])
def riflescope(g,x=-2,z=8):
    with g.group(at=(x,0,z)):
        rail_mount(g,13.048,-5.535,15.947,width=4.251)
        for xx in (8.572,17.563):
            profile(g,'x',[(-1.811,-4.819),(1.811,-4.819),(1.937,-4.108),(1.478,-2.841),(1.601,-.671),(-1.601,-.671),(-1.478,-2.841),(-1.937,-4.108)],xx-1.144,xx+1.144,BLACK,b=.105)
            cyl(g,'x',(xx,0,0),2.012,2.411,DULL,b=.096,n=32)
            box(g,(xx,0,.157),(2.361,5.651,.512),GUN,b=.075,r=.231)
            if not g.low:
                for s in (-1,1):
                    box(g,(xx,s*2.205,.477),(2.353,1.357,.793),BLACK,b=.108,r=.23)
                    for dx in (-.58,.58):
                        screw(g,Z,(xx+dx,s*2.339,.886),r=.292,m=STEEL,kind='torx',out=.121)
                    box(g,(xx,s*1.537,-2.936),(1.386,.217,1.327),GUN,b=.086,r=.183,axis='y')
                    screw(g,mul(Y,s),(xx,1.658*s,-2.943),r=.456,m=BLACK,kind='hex',out=.179)
        # One-piece dark anodized barrel, flare and sunshade
        path=[(.831,0),(.831,2.661),(4.978,2.661),(6.795,1.716),(7.667,1.628),(19.994,1.628),(21.011,1.907),(24.867,3.019),(25.783,3.102),(31.931,3.102),(32.231,2.908),(32.231,0)]
        lathe(g,'x',O,path,CARBON,n=40)
        tube(g,'x',(.575,0,0),2.91,2.377,1.373,BLACK,b=.075,n=44,inside=SLOT)
        glass_face(g,.48,2.458)
        tube(g,'x',(32.59,0,0),3.161,2.827,1.634,BLACK,b=.09,n=40,inside=SLOT)
        glass_face(g,32.733,2.86,False)
        cyl(g,'x',(5.475,0,0),2.726,1.923,DULL,b=.122,n=32)
        # Range and windage towers
        box(g,(13.146,0,.034),(5.093,3.566,3.431),BLACK,b=.362,r=.621,axis='x')
        for s in (1,-1):
            cyl(g,'y',(13.152,2.303*s,.105),1.917,1.725,GUN,b=.124,n=28)
            knurl(g,'y',(13.152,3.312*s,.105),1.934,.877,BLACK,n=23)
            cyl(g,'y',(13.152,3.821*s,.105),1.662,.214,GUN,b=.059,n=26)
            if not g.low:
                screw(g,mul(Y,s),(13.152,3.945*s,.105),r=1.106,m=BLACK,kind='slot',out=.081,angle=21)
                dial_band(g,'y',(13.155,s*2.372,.105),1.932,.792)
                for j in range(3):
                    a=tau*j/3+.223
                    screw(g,mul(Y,s),(13.152+1.376*sin(a),3.947*s,.105+1.376*cos(a)),r=.169,m=IRON,kind='torx',out=.052)
        cyl(g,'z',(13.152,0,2.243),2.041,2.051,GUN,b=.119,n=26)
        knurl(g,'z',(13.152,0,3.747),2.194,1.193,BLACK,n=28)
        cyl(g,'z',(13.152,0,4.379),1.994,.254,STEEL,b=.069,n=32)
        if g.low:return
        dial_band(g,'z',(13.152,0,2.593),2.064,1.013)
        screw(g,Z,(13.152,0,4.516),r=.871,m=BLACK,kind='slot',angle=-4,out=.145)
        box(g,(11.107,0,1.877),(.105,.18,.387),RED)
        # Ocular trim / protected rear ring
        tube(g,'x',(.342,0,0),2.405,2.29,.244,BLUED,b=.036,n=40)
        tube(g,'x',(.211,0,0),2.424,2.308,.143,DARK,b=.028,n=40)
        tube(g,'x',(.021,0,0),2.931,2.752,.496,RUBBER,b=.057,n=44)
        tube(g,'x',(.721,0,0),2.932,2.785,.346,GUN,b=.059,n=44)
        cyl(g,'x',(1.965,0,0),2.72,.211,BLACK,b=.049,n=34)
        for j in range(24):
            with g.group(rot=(0,0,15*j)):
                box(g,(5.589,0,2.738),(1.47,.324,.184),BLACK,b=.047)
                if j%4==0:
                    box(g,(2.43,0,2.675),(.538,.108,.073),GRAY)
        for j in range(6):
            with g.group(rot=(0,0,j*60+32)):
                box(g,(-.119,0,2.578),(.081,.324,.166),SLOT,b=.026)
        dial_band(g,'x',(3.628,0,0),2.677,1.229,key='zoom',start=1.449,span=1.945,ng=23)
        mark(g,'scopeID',(5.653,-2.833,-.027),1.396,.23)
        with g.group(rot=(0,0,37)):
            profile(g,'x',[(-.784,2.461),(.783,2.461),(.629,3.091),(.321,4.024),(-.342,4.024),(-.626,3.091)],5.035,6.237,BLACK,b=.122,r=.18)
            screw(g,NX,(5.017,0,3.359),r=.211,m=STEEL,kind='hex')
        # Bell markings and muted amber witness band
        for xx,rr,w,col in ((24.738,3.159,.246,GUN),(26.063,3.158,.337,BRASS.tint(.799)),(30.87,3.176,.532,GUN)):
            cyl(g,'x',(xx,0,0),rr,w,col,b=.048,n=38)
        for j in range(12):
            with g.group(rot=(0,0,j*30)):
                box(g,(28.486,0,3.098),(3.144,.512,.167),DULL,b=.059,axis='z',r=.17,steps=2)
        box(g,(13.152,0,-4.154),(6.663,3.13,.651),GUN,b=.079)
        mark(g,'glass',(13.212,-2.147,-4.982),2.01,.726)

def precision_stock(g):
    cyl(g,'x',(-16.886,0,-.965),1.607,21.948,BLACK,b=.123,n=20)
    profile(g,'y',[(-31.237,-9.608),(-27.462,-9.121),(-24.332,-7.65),(-15.772,-5.972),(-8.574,-4.154),(-6.813,-2.415),(-6.011,-.685),(-26.145,-.962),(-27.436,1.066),(-30.944,1.17)],-1.884,1.884,OLIVE,b=.198,r=.293,steps=2)
    box(g,(-32.533,0,-4.173),(2.638,4.455,12.673),RUBBER,b=.258,r=.876,axis='y')
    box(g,(-30.647,0,-4.173),(1.481,4.172,11.985),GUN,b=.132)
    for x in (-25.78,-17.612):cyl(g,'z',(x,0,1.211),.718,3.294,STEEL,b=.074,n=12)
    box(g,(-21.831,0,2.384),(16.004,4.991,2.568),FIBER,b=.317,r=.852,axis='x')
    for s in (-1,1):
        p=[(-27.689,-7.871),(-16.228,-4.886),(-11.621,-2.506),(-26.569,-2.353)]
        profile(g,'y',p,min(1.861*s,1.972*s),max(1.861*s,1.972*s),BLACK,r=.315,steps=2)
        if g.low:continue
        for x,z in ((-28.743,-2.683),(-28.763,-7.212),(-13.061,-1.557)):
            cyl(g,'y',(x,2.044*s,z),.774,.518,OLIVE.tint(.74),b=.073,n=16)
            screw(g,mul(Y,s),(x,s*2.311,z),r=.444,m=GUN,kind='torx',out=.125)
        for j in range(7):
            box(g,(-25.763+j*1.158,2.004*s,-3.747),(.324,.153,2.343-.146*j),OLIVE,b=.052,r=.15,axis='y',steps=2)
        knurl(g,'y',(-20.481,2.389*s,-1.678),1.026,1.212,GUN,n=16)
        screw(g,mul(Y,s),(-20.481,3.027*s,-1.678),r=.637,m=BLACK,kind='slot',angle=-21)
    if g.low:return
    for j in range(11):box(g,(-33.843,0,-9.211+j*1.019),(.448,3.86,.447),RUBBER,b=.073)
    for x in (-28.864,-14.629):cyl(g,'x',(x,0,-.351),1.769,.539,GUN,b=.094,n=16)
    mark(g,'serial2',(-20.886,-2.511,2.473),5.233,.608)
    loop(g,(-25.629,0,-8.765),rot=(0,90,90),w=3.326,h=1.882)
def precision_mag(g):
    with g.group(rot=(4,0,0),pivot=(11.771,0,-8.521)):
        box(g,(11.771,0,-11.378),(8.752,3.766,12.179),CARBON,b=.247,r=.497)
        box(g,(11.771,0,-17.065),(9.192,4.083,1.276),RUBBER,b=.132,r=.539)
        for j in range(4):
            box(g,(8.983+j*1.911,0,-12.706),(.972,3.917,6.411),BLACK,b=.069,r=.398,axis='y',steps=2)
        box(g,(11.771,0,-10.433),(8.894,4.067,.651),OLIVE,b=.124)
        if g.low:return
        magazine_edge(g,(11.771,0,-5.284),0.,8.507,3.722)
        for s in (-1,1):
            box(g,(12.572,1.957*s,-14.198),(4.733,.161,1.322),DARK,b=.062)
            mark(g,'serial2',(12.572,2.069*s,-14.185),4.189,.671,'l' if s<0 else 'r')
            for j in range(3):box(g,(8.343+j*3.351,s*1.936,-16.742),(.543,.289,.443),GUN,b=.068)

def precision_bolt(g):
    box(g,(11.46,2.175,.017),(10.765,.218,1.329),STEEL,b=.079)
    box(g,(3.358,-2.312,.05),(4.178,.311,.981),BLUED,b=.103)
    cyl(g,'y',(3.246,-3.133,.021),.419,1.837,GUN,b=.07,n=12)
    cyl(g,'y',(3.246,-4.63,.021),.744,1.786,BLACK,b=.142,n=16)
    if g.low:return
    for j in range(4):cyl(g,'y',(3.246,-4.12-j*.38,.021),.788,.169,CARBON,b=.033,n=14)
    screw(g,NY,(3.246,-5.552,.021),r=.422,m=STEEL,kind='torx')

def dmr(body,mag,bolt):
    g=body
    precision_stock(g)
    grip(g,FIBER)
    guard(g,OLIVE)
    precision_mag(mag);precision_bolt(bolt)
    p=[(-7.851,-2.987),(-4.128,-4.244),(-1.771,-4.888),(5.88,-4.983),(6.902,-6.313),(6.628,-9.181),(16.991,-8.299),(17.752,-2.998),(17.273,.961),(12.614,1.562),(-7.176,1.154)]
    profile(g,'y',p,-2.025,2.025,OLIVE,b=.174,r=.189,steps=2)
    top=[(-2.141,-1.957),(2.141,-1.957),(2.141,1.032),(1.363,1.861),(-1.363,1.861),(-2.141,1.032)]
    profile(g,'x',top,-7.22,18.652,CARBON,b=.138,r=.156,steps=2)
    box(g,(5.512,0,1.804),(25.185,3.182,.553),CARBON,b=.087)
    rail(g,-6.681,19.614,2.051,BLACK)
    box(g,(.931,-2.156,.047),(14.612,.121,1.409),SLOT,b=.043,r=.508,axis='y')
    box(g,(10.783,2.157,.041),(13.209,.132,1.693),SLOT,b=.047,r=.471,axis='y')
    for s in (-1,1):
        p=[(7.349,-8.413),(16.361,-7.698),(16.731,-2.844),(7.764,-2.727)]
        profile(g,'y',p,min(s*1.996,s*2.167),max(s*1.996,s*2.167),OLIVE.tint(.912),b=.055,r=.279)
        mark(g,'dmr',(11.928,2.187*s,-5.967),4.564,1.836,'l' if s<0 else 'r')
        box(g,(12.071,s*2.093,-8.545),(10.723,.561,.563),OLIVE,b=.087)
        if g.low:continue
        for xx,zz,r in ((-5.22,-2.639,.373),(-2.129,-2.854,.407),(2.873,-3.346,.234),(6.034,-2.871,.295),(15.518,-3.877,.436)):
            screw(g,mul(Y,s),(xx,2.185*s,zz),r=r,m=GUN,kind='torx',out=.112,ring=True)
        cyl(g,'y',(-.323,2.151*s,-3.607),.576,.542,BLACK,b=.09,n=16)
        box(g,(-1.229,2.414*s,-3.556),(2.414,.408,.657),DULL,b=.106,r=.239,axis='y')
        screw(g,mul(Y,s),(-.303,2.625*s,-3.575),r=.264,m=IRON)
        cyl(g,'y',(.715,s*2.073,-3.111),.159,.182,RED,n=10)
        box(g,(6.613,s*2.189,-3.917),(1.133,.382,1.617),GUN,b=.097,r=.277,axis='y')
        for j in range(3):box(g,(6.61,s*2.413,-4.366+j*.468),(.887,.083,.176),DARK)
    mark(g,'marlin',(12.543,-2.172,.191),6.945,1.006)
    # Long chassis and exposed barrel
    cyl(g,'x',(38.761,0,0),1.271,42.372,BLUED,b=.112,n=18)
    for j in range(8):
        with g.group(rot=(0,0,j*45)):
            guard_panel(g,20.051,48.471,OLIVE,vent=j not in (2,6),steps=6)
    for x,h in ((18.847,3.066),(49.74,2.788)):
        cyl(g,'x',(x,0,0),2.499,h,OLIVE,b=.147,n=8,smooth=False,offset=pi/8)
    rail(g,18.744,34.314,2.222,CARBON)
    rail(g,46.87,51.036,2.222,CARBON)
    for s in (-1,1):
        box(g,(35.027,2.252*s,-.141),(12.838,.468,1.645),FIBER,b=.103,r=.531,axis='y')
        if not g.low:
            for j in range(9):box(g,(30.051+j*1.253,2.481*s,-.147),(.662,.139,1.327),BLACK,b=.049)
            for x1 in (18.183,19.641,49.367):
                screw(g,mul(Y,s),(x1,2.344*s,.033),r=.429,m=BLACK,kind='hex',out=.162,ring=True)
    box(g,(32.523,0,-2.722),(12.616,2.676,.814),FIBER,b=.162)
    # Folded support legs run tight to the muzzle shroud
    box(g,(46.33,0,-2.975),(4.982,4.674,1.672),DULL,b=.157)
    for s in (-1,1):
        cyl(g,'y',(45.211,2.317*s,-2.996),1.144,1.839,CARBON,b=.126,n=16)
        cyl(g,'x',(53.744,2.223*s,-3.201),.797,16.8,BLACK,b=.108,n=14)
        cyl(g,'x',(58.641,2.223*s,-3.201),.861,4.117,OLIVE,b=.087,n=14)
        cyl(g,'x',(62.27,2.223*s,-3.201),1.187,1.651,RUBBER,b=.246,n=14)
        if not g.low:
            screw(g,mul(Y,s),(45.211,3.273*s,-2.996),r=.616,m=GUN,kind='slot',angle=-17)
            for j in range(6):cyl(g,'x',(46.944+j*.557,2.223*s,-3.201),.869,.249,STEEL,b=.037,n=12)
            for j in range(3):cyl(g,'x',(61.723+j*.455,2.223*s,-3.201),1.257,.187,DARK,b=.042,n=14)
    cyl(g,'x',(54.567,0,0),1.372,.749,BLACK,b=.094,n=18)
    # Exposed barrel and brake, retaining the original muzzle socket.
    cyl(g,'x',(58.317,0,0),1.457,1.827,CARBON,b=.114,n=22)
    short_barrel(g,58.218,78.,1.161,m=CARBON)
    if not g.low:
        for i in range(8):
            with g.group(rot=(0,0,i*45)):
                box(g,(65.712,0,1.133),(11.271,.374,.077),CARBON,b=.031,r=.176,axis='z',steps=2)
        for x in (59.987,60.617,71.64):
            cyl(g,'x',(x,0,0),1.237,.327,BLACK,b=.046,n=20)
    riflescope(g)
def dmr_hands(l,r):
    with l.group(at=(3.945,0,0)):lhand(l)
    sleeve(l,add(LEFT_W,(3.945,0,0)),(-.886,-29.527,-19.581))
    rhand(r)
    sleeve(r,RIGHT_W,RIGHT_E,False,False,5)
