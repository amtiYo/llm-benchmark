"""Original external props for the Lark and Carrick in Breakwater.
Everything here is game art in local viewmodel space. All shells are closed.
"""
from pathlib import Path
import argparse
from gear import *
from action_hands import REFLECT
import support_hands

LACQUER=M((92,99,86),.571,.311,'paint',.741,.256)
PALE=M((221,218,191),.689,.137,'paint',.617,.119)
GHOST=M((159,163,142),.647,.163,'paint',.761,.177)
BAND=M((60,83,86),.592,.247,'paint',.713,.273)
MOLD=M((50,52,47),.629,.061,'poly',.777,.171)
FIBER=M((52,53,45),.843,.019,'nylon',.852,.117)
WELT=M((132,121,87),.853,.023,'cord',.87,.089)
RUB=M((46,45,41),.793,.017,'grip',.823,.112)
TIP=M((167,101,47),.674,.143,'paint',.781,.176)
FOLD=M((184,119,51),.841,.017,'cord',.857,.076)
RIVET=M((105,103,88),.467,.56,'steel',.72,.217)
DARK=M((27,27,25),.737,.046,'poly',.643,.087)
TAPE=M((86,87,72),.858,.032,'nylon',.898,.067)
LIGHT=M((231,164,76),.233,.107,None,.016,.024,1.67)
DOT=M((178,193,142),.211,.064,None,.011,.036,1.173)
LOGO=M((38,39,37),.664,.019,'cast',.78,.11)
SMOKE_MIN=-7.733

def curved(g,key,angle,z,r,width,height,steps=24,m=WHITE):
    """Arc stencils remain flush with a rolled metal surface."""
    u0,v0,u1,v1=MARK[key]
    for j in range(steps):
        a,b=j/steps,(j+1)/steps
        pts=[];ns=[];uvs=[]
        for t,h,q in ((a,-.5,v1),(b,-.5,v1),(b,.5,v0),(a,.5,v0)):
            th=angle-(t-.5)*width/r
            c,s=cos(th),sin(th)
            pts.append((r*c,r*s,z+h*height))
            ns.append((c,s,0.))
            uvs.append((mix(u0,u1,t),q))
        g.face(pts,ns,m,uvs)

def lark(g,q):
    # Rolled case, folded lip and white identity bands.
    n=48 if q>1 else 36 if q else 24
    if not q:
        lathe(g,'z',O,[(SMOKE_MIN,0.),(SMOKE_MIN,2.669),(-7.281,2.66),(-5.436,2.66),
              (1.45,2.66),(2.936,2.66),(3.127,2.309),(3.511,2.31),(3.687,1.914),(3.687,0)],
              LACQUER,n=n,bands={1:STEEL,2:PALE,4:PALE,5:BAND,6:BLACK,7:GHOST,8:PALE})
        box(g,(1.981,.467,3.83),(1.711,1.089,.587),MOLD)
        box(g,(2.671,.437,2.246),(.387,1.119,3.371),MOLD)
        mark(g,'fsBird',(.0,.0,3.716),2.588,2.399,'top',rot=29.,m=WHITE.tint(.918))
        for angle in (-2.541,.601):
            curved(g,'fsSmoke',angle,-6.29,2.69,5.497,.779,10)
            curved(g,'fsLark',angle,2.307,2.689,3.7,.679,8)
        frame(g,'y',(.144,-2.564,3.109),2.599,1.968,.284,.786,.24,STEEL)
        box(g,(.11,-2.663,2.268),(1.217,.344,.518),FOLD)
        return
    path=[(SMOKE_MIN,0),(SMOKE_MIN,2.628),(-7.67,2.746),(-7.481,2.769),
          (-7.397,2.689),(-7.29,2.643),(-7.073,2.643),(-6.919,2.66),
          (-5.691,2.66),(-5.59,2.653),(-5.346,2.653),(-5.276,2.634),
          (-5.116,2.588),(-4.977,2.617),(-4.897,2.624),
          (1.467,2.624),(1.681,2.646),(2.918,2.646),(3.191,2.711),
          (3.341,2.683),(3.379,2.579),(3.379,2.191),(3.329,2.109),(3.331,0)]
    lathe(g,'z',O,path,LACQUER,n=n,bands={0:TRIM,1:IRON,2:RIVET,3:STEEL,4:GUN,5:BAND,6:GHOST,
          7:PALE,8:GHOST,9:BAND,10:GUN,11:TRIM,12:STEEL,13:RIB,15:GHOST,16:PALE,17:BAND,18:RIVET,
          19:STEEL,20:GUN,21:DARK,22:MOLD})
    cyl(g,'z',(0,0,3.486),2.264,.367,MOLD,b=.09,n=n)
    tube(g,'z',(0,0,3.613),2.327,2.074,.243,SEAL,b=.049,n=n)
    cyl(g,'z',(0,0,3.723),1.999,.177,PALE,b=.049,n=n)
    tube(g,'z',(0,0,3.811),2.09,1.934,.127,GHOST,b=.037,n=n)
    # Shoulder stencil and cap stamp face the throwing hand.
    u0,v0,u1,v1=MARK['fsBird']
    a,b,_=rotation((0.,-29.,0.))
    pts=[];uvs=[]
    for j in range(n):
        x,y=cos(tau*j/n),sin(tau*j/n)
        pts.append(mad(mad((0.,0.,3.825),a,1.739*y),b,1.739*x))
        uvs.append((mix(u0,u1,.5+.453*x),mix(v0,v1,.5-.491*y)))
    g.face(pts,Z,WHITE.tint(.926),uvs)
    if q>1:tube(g,'z',(0,0,3.828),1.811,1.706,.062,PALE.tint(.914),b=.019,n=n)
    for angle in (-2.541,.601):
        curved(g,'fsSmoke',angle,-6.29,2.677 if q>1 else 2.69,5.497,.779,n//2)
        curved(g,'fsLark',angle,2.307,2.666 if q>1 else 2.689,3.7,.679,n//2)
    if q>1:
        tube(g,'z',(0,0,-7.631),2.719,2.517,.123,RING_TINT,b=.029,n=n)
        tube(g,'z',(0,0,-5.074),2.629,2.56,.061,RING_TINT,b=.018,n=n)
        for j in (-1,1):
            angle=-.977+(pi if j>0 else 0)
            curved(g,'fsRim',angle,2.279,2.675,2.114,.557,14,m=WHITE.tint(.977))
            curved(g,'fsLot' if j<0 else 'fsUnit',angle,-3.661,2.645,4.76,.451,24,m=WHITE.tint(.94))
        curved(g,'fsCoast',-2.57,-1.131,2.645,5.51,.427,26,m=WHITE.tint(.936))
        curved(g,'fsRead',-2.57,-1.741,2.645,4.217,.381,21,m=WHITE.tint(.912))
        for j in range(16):
            with g.group(rot=(0,j*22.5,0)):
                box(g,(2.296,0,3.597),(.117,.396,.261),MOLD,b=.036,r=.076,axis='x',steps=2)
                if j%4==0:box(g,(2.367,0,3.621),(.024,.146,.151),GHOST,b=.009,r=.036,axis='x',steps=2)
        for j in range(8):
            with g.group(rot=(0,j*45.,0)):
                box(g,(2.649,0,-7.188),(.041,.353,.099),PALE,b=.012)
                box(g,(2.671,0,2.944),(.039,.071,.234),RIVET,b=.012)
        for j in range(18):
            yl=sin(j*3.13)*.113
            with g.group(rot=(0,-122.+1.191*j,0)):
                box(g,(2.644,0,-2.773+yl),(.029,.05 if j%3 else .091,.616-.176*(j%2)),GHOST,b=.009)
    # Formed guard at the side of the cap and a textile identification loop.
    with g.group(rot=(0,12.,0)):
        p=[(1.654,4.228),(2.114,4.321),(2.716,3.871),(2.917,3.414),(2.956,.397),
           (2.793,.231),(2.594,.43),(2.604,3.163),(2.086,3.896),(1.584,3.824)]
        profile(g,'y',p,-.716,.716,MOLD,b=.083,r=.113,steps=2)
        box(g,(2.109,0,3.864),(.909,1.814,.676),GUN,b=.144,r=.21,axis='y',steps=3)
        cyl(g,'y',(2.167,0,3.997),.261,2.024,RIVET,n=14,b=.036)
        if q>1:
            for j in (-1,1):screw(g,mul(Y,j),(2.167,j*1.013,3.997),r=.193,m=STEEL,kind='slot',out=.056,angle=31)
            for k in range(4):box(g,(2.937,0,.794+.47*k),(.111,1.133,.177),MOLD,b=.044)
            box(g,(2.177,0,4.291),(.374,.871,.123),TIP,b=.031)
    with g.group(at=(.11,-2.371,3.196),rot=(0,-6.,27.)):
        frame(g,'y',O,2.617,2.067,.257,.974,.211,STEEL,b=.046,steps=5)
        box(g,(.0,.273,.843),(1.161,.634,.567),GUN,b=.117,r=.179,axis='x')
        box(g,(.0,-.091,-.92),(1.217,.29,.514),FOLD,b=.074,r=.111)
        if q>1:
            for k in range(4):box(g,(-.371+.257*k,-.243,-.92),(.137,.041,.279),FIBER,b=.012)
            box(g,(0.,-.031,.879),(.891,.117,.274),STEEL,b=.041)
            screw(g,NY,(0.,-.097,.891),r=.116,m=RIVET,kind='slot',out=.047,angle=-18.)
RING_TINT=RIVET.tint(.71)

# The Carrick P-2 is a fictitious wearable case. Only the closed exterior is modeled.
FENNEL=M((78,82,66),.844,.013,'nylon',.948,.074)
GUSSET=M((70,74,60),.87,.016,'cord',.923,.047)
CRUST=M((71,74,64),.584,.114,'poly',.777,.158)
BRIAR=M((119,111,85),.797,.077,'cord',.841,.092)
TEXT=M((193,181,137),.633,.072,'paint',.69,.062)
CLAY=M((169,75,37),.637,.087,'poly',.781,.136)
EMBER=M((156,69,34),.474,.164,'paint',.792,.226)
EYE=M((50,64,56),.194,.211,None,.041,.086,.179)
CORD_T=M((74,68,54),.829,.017,'cord',.913,.09)

def webbing(g,y):
    # Woven reinforcing strip wraps from bottom seam up over the top lip.
    c=y*.073
    path=[(.94,-5.616,0.),(.609,-5.986,-.014),(-.273,-6.058,-.023),
          (-1.543,-6.099,-.041),(-2.569,-5.973,-.123),(-2.96,-5.472,-.086),
          (-3.127,-4.943,-.039),(-3.163,-4.373,-.006),(-3.126,-3.074,.042),
          (-3.194,-1.876,.011),(-3.157,-.587,-.016),(-3.19,.816,-.034),
          (-3.149,2.657,-.044),(-3.18,3.98,-.027),(-3.106,5.183,.011),
          (-2.737,5.701,.021),(-2.194,6.042,.035),(-1.273,6.031,-.016),
          (-.518,6.047,-.011),(.629,5.978,.014),(1.032,5.638,0.)]
    p=spline(path,2);r=[];tex=[];data=[];d=0.
    # A sampled cross-section, with rolled edges and a shallow raised center.
    lateral=[(-.861,-.128),(-.952,-.071),(-.97,.012),(-.936,.083),(-.824,.107),(-.717,.093),
        (-.487,.043),(-.146,.107),(.281,.067),(.708,.086),(.881,.133),(.942,.084),(.967,.009),
        (.941,-.087),(.813,-.151),(.03,-.182)]
    for j,(x,z,dy) in enumerate(p):
        a,b=p[max(0,j-1)],p[min(len(p)-1,j+1)]
        if j:d+=math.dist(a,(x,z,dy))
        vec=unit((a[1]-b[1],0.,b[0]-a[0]))
        row=[];tx=[];shade=[]
        for i,(l,h) in enumerate(lateral+[lateral[0]]):
            q=sin(1.872*d+1.23*l+c)*cos(.853*d+3.89*l)
            v=(x,y+dy+l+.012*q,z)
            if i<len(lateral):
                row.append(mad(v,vec,h+.032*q))
                shade.append(1+.108*q-.05*(i%3==0))
            tx.append(uv(FOLD,d*.461,l*.679))
        r.append(row);tex.append(tx);data.append(shade)
    ribbon(g,r,FOLD if y<0 else BRIAR,flip=True,tex=tex,caps=True,shade=data)
    for j in (4,10):
        line=[mad(row[j],NX,.018) for row in r]
        thread(g,line,TEXT,r=.023,step=.326)
    # Double welt and fabric overlaps. The colors differ slightly between sides.
    for j in (-1,1):
        at=(-3.335,y,j*3.624)
        box(g,at,(.347,2.397,1.591),FIBER,b=.114,r=.17,axis='x')
        box(g,add(at,(-.133,0,0)),(.286,2.072,1.146),CORD_T,b=.083,r=.113,axis='x')
        frame(g,'x',add(at,(-.322,0.,0.)),2.484,1.693,.321,.411,.256,MOLD,b=.069,steps=4)
        box(g,add(at,(-.332,0.,0.)),(.26,.281,1.48),MOLD,b=.061,r=.12,axis='y')
        for s in (-1,1):
            box(g,add(at,(-.419,s*.517,0.)),(.23,.677,1.193),TAPE,b=.062,r=.091,axis='y')
            for k in range(3):
                box(g,add(at,(-.541,s*.517,-.316+.309*k)),(.047,.579,.097),GUSSET,b=.012)
        for k in (3,5):
            p1=(-3.287,y-.674,j*(2.103+.14*k));p2=(-3.286,y+.674,j*(2.136+.141*k))
            beam(g,p1,p2,.039,BRIAR,n=5)
    for j in (-1,1):thread(g,[(-3.299,y+j*.724,-2.576),(-3.298,y-j*.723,2.601)],BRIAR,r=.027,step=.306)

def pack_skin(g):
    # A gently compressed soft shell with corner wrinkles and an inset seam.
    p=[(-3.008,13.16,8.941,.719),(-2.999,14.781,9.943,.811),
       (-2.893,15.796,10.977,1.091),(-2.671,16.371,11.357,1.187),
       (-2.473,16.494,11.561,1.433),(-2.316,16.199,11.341,1.263),
       (-2.16,16.691,11.721,1.581),(-1.961,16.827,11.766,1.589),
       (-1.776,16.819,11.718,1.497),(-1.361,16.931,11.841,1.518),
       (-.714,16.811,11.676,1.476),(-.297,16.872,11.788,1.571),
       (.027,16.924,11.776,1.489),(.463,16.673,11.579,1.564),
       (.664,16.353,11.219,1.479),(.773,15.789,10.939,1.221)]
    rings=[];tex=[];shade=[]
    for j,(x,w,h,r) in enumerate(p):
        row=[];u=[];tint=[];d=0.
        outline=rect(w,h,r=r,steps=7)
        outline=[(mix(a[0],b[0],k/n),mix(a[1],b[1],k/n)) for a,b in zip(outline,outline[1:]+outline[:1]) for n in [12 if math.dist(a,b)>2 else 1] for k in range(n)]
        for i,(y,z) in enumerate(outline+[outline[0]]):
            if i:d+=math.dist(outline[i-1],(y,z))
            v=.067*sin(1.237*y+2.146*z+1.13*x)*cos(3.783*x-1.6*y+.209*z)
            q=.041*cos(2.919*y+1.804*z-.734*x)+.029*cos(4.391*z-3.1*x-.326*y)
            t=sin(y*2.514+z*2.339+.969*x)
            if i<len(outline):
                row.append((x+v*.533+q*.196,y*(1.+q*.012+v*.014),z*(1.+q*.017+v*.019)))
                tint.append((.833 if j in (1,5,14) else 1.)+q+v+.037*t)
            u.append(uv(FENNEL,d*.231,x*.379))
        rings.append(row);tex.append(u);shade.append(tint)
    ribbon(g,rings,FENNEL,tex=tex,shade=shade,caps=True)
    for i in (4,6,13):
        hose(g,rings[i]+[rings[i][0]],.057 if i==4 else .081,GUSSET if i!=6 else WELT.tint(.77),n=6)
    thread(g,rings[3]+[rings[3][0]],STITCH,r=.025,step=.301)
    # Underlap panel backs the embossed rear nameplate.
    box(g,(-2.76,.0,0.),(.672,14.682,10.274),GUSSET,b=.287,r=.816,axis='x',steps=7)
    frame(g,'x',(-3.02,0,0),14.471,10.059,.234,.791,.178,TAPE,b=.073,steps=6)
    for i in (-1,1):
        thread(g,[(-3.117,-6.472,4.611*i),(-3.119,6.487,4.611*i)],WELT,r=.026,step=.272)
        thread(g,[(-3.117,6.686*i,-4.386),(-3.117,6.681*i,4.417)],WELT,r=.026,step=.274)
        webbing(g,5.231*i)

def relief(g,x,y,z,k):
    # Original embossed double-chevron symbol used on both pieces of equipment.
    for j in (-1,1):
        with g.group(at=(x,y,z),axes=I if j==1 else REFLECT):
            path=[(.031,.523),(.694,.126),(.694,-.136),(.031,.227)]
            profile(g,'x',[(y*k,z*k) for y,z in path],-.049,.018,TIP,b=.013,r=.018,steps=2)
            path=[(.031,.117),(.461,-.09),(.461,-.371),(.031,-.171)]
            profile(g,'x',[(y*k,z*k) for y,z in path],-.034,.011,TIP,b=.011,r=.02,steps=2)

def plaque(g,q):
    # Legible identification at both pickup and hero scales.
    box(g,(-3.129,0.,.327),(.373,7.991,7.198),LOGO,b=.134,r=.826,axis='x',steps=6)
    box(g,(-3.294,0.,.326),(.171,7.18,6.813),MOLD,b=.067,r=.467,axis='x')
    box(g,(-3.352,0.,.519),(.122,6.184,2.484),DARK,b=.046,r=.303,axis='x')
    mark(g,'fsPack',(-3.431,0.,1.014),5.759,.994,'back',m=WHITE.tint(.961))
    mark(g,'fsDeploy',(-3.432,0.,-.092),3.881,.657,'back',m=WHITE.tint(.879))
    box(g,(-3.384,0.,-2.073),(.151,6.214,.881),DARK,b=.063,r=.24,axis='x')
    mark(g,'fsCaution',(-3.481,0.,-2.081),5.303,.521,'back',m=WHITE.tint(.933))
    if q<2:
        relief(g,-3.432,0.,2.617,1.117)
        mark(g,'fsCoast',(-2.992,-.183,4.332),5.693,.38,'back',m=WHITE.tint(.831))
        frame(g,'x',(-2.967,0.,.0),14.471,10.059,.234,.791,.178,TAPE)
        for i in (-1,1):
            for j in (-1,1):
                cyl(g,'x',(-3.421,i*3.027,j*2.817+.317),.201,.117,IRON,n=6,smooth=False)
            for k in range(5):box(g,(-3.409,(1.12+.296*k)*i,2.589),(.114,.122,.673),CRUST)

        box(g,(-3.445,.0,-1.063),(.171,3.436,.449),DARK)
        for k in range(3):box(g,(-3.556,-.964+.966*k,-1.061),(.084,.747,.19),TIP if k==0 else CRUST)
        box(g,(-3.082,-.03,-4.073),(.311,6.742,.739),FOLD)
        mark(g,'fsPackTag',(-3.254,-.023,-4.071),6.027,.511,'back',m=WHITE.tint(.917))
        frame(g,'x',(-3.392,0.,.327),7.773,6.982,.219,.616,.22,CRUST)
        return
    frame(g,'x',(-3.39,0.,.327),7.773,6.982,.219,.616,.22,CRUST,b=.062,steps=5)
    for i in (-1,1):
        for j in (-1,1):
            screw(g,NX,(-3.434,i*3.027,j*2.817+.317),r=.193,m=IRON,kind='torx',out=.056,angle=1.37*j+.42*i,ring=True)
        for k in range(5):
            y=(1.12+.296*k)*i
            box(g,(-3.393,y,2.589),(.114,.122,.673),CRUST,b=.044,axis='x',r=.058)
        box(g,(-3.398,i*2.473,-1.067),(.161,.917,.149),RUB,b=.055)
    relief(g,-3.432,0.,2.617,1.117)
    box(g,(-3.442,0.,-1.063),(.164,3.391,.387),DARK,b=.081,r=.186,axis='x',steps=4)
    for k in range(3):
        box(g,(-3.527,-.964+.966*k,-1.061),(.057,.747,.19),TIP if k==0 else CRUST,b=.019,r=.083,axis='x')
    mark(g,'fsCoast',(-3.128,-.183,4.332),5.693,.38,'back',m=WHITE.tint(.831))
    box(g,(-3.162,-.03,-4.073),(.146,6.742,.739),FOLD,b=.054,r=.11,axis='x')
    mark(g,'fsPackTag',(-3.249,-.023,-4.071),6.027,.511,'back',m=WHITE.tint(.917))
    for j in (-1,1):
        beam(g,(-3.238,3.163*j,-4.317),(-3.237,3.163*j,-3.853),.038,WELT,n=6)

def carrick(g,q):
    # The front seat is deliberately featureless against the landing surface.
    box(g,(.811,0.,0.),(.729,16.283,11.158),RUB,b=.24,r=1.108,axis='x',steps=5)
    box(g,(1.187,0.,0.),(.743,16.571,11.419),CRUST,b=.259,r=1.029,axis='x',steps=5)
    box(g,(1.692,0.,0.),(.572,12.113,10.948),MOLD,b=.145,r=.37,axis='x',steps=5)
    box(g,(2.657,0.,0.),(2.348,10.342,9.866),RUB,b=.58,r=1.142,axis='x',steps=6)
    if q>1:
        pack_skin(g)
        frame(g,'x',(2.762,0.,0.),10.483,10.084,.543,.944,.636,BOTTOM,b=.119,steps=6)
        for i in (-1,1):
            box(g,(1.36,i*7.297,.0),(.491,1.946,8.98),MOLD,b=.197,r=.447,axis='x')
            for j in range(6):
                box(g,(1.585,i*7.29,-3.531+1.397*j),(.203,1.207,.843),RUB,b=.082,r=.267,axis='x')
            box(g,(-.65,i*7.985,0), (3.221,1.02,9.481),GUSSET,b=.279,r=.771,axis='y')
            for j in range(3):
                box(g,(-.616,i*8.371,-2.886+j*2.886),(2.637,.407,1.978),FIBER,b=.149,r=.357,axis='y')
        for j in (-1,1):
            box(g,(-.683,0,j*5.856),(2.681,6.43,.396),CORD_T,b=.143,r=.342,axis='z')
            box(g,(-.726,0,j*6.034),(1.338,5.754,.195),DARK,b=.081,r=.163)
            for i in (-1,1):screw(g,mul(Z,j),(-.699,2.562*i,j*6.138),r=.171,m=IRON,kind='slot',out=.056,angle=13*i+58*j)
            mark(g,'fsShell' if j==1 else 'fsModel',(-.69,.0,j*6.149),4.193,.684,'top' if j==1 else 'bottom')
    else:
        body=rect(16.713,11.723,r=1.28,steps=1)
        profile(g,'x',body,-2.963,.724,FENNEL)
        for i in (-1,1):
            box(g,(-1.116,i*5.214,0.),(3.678,1.961,12.297),FOLD if i<0 else BRIAR)
            box(g,(-3.038,i*5.214,0.),(.452,1.946,11.471),FOLD if i<0 else BRIAR)
            for j in (-1,1):
                box(g,(-3.393,i*5.214,j*3.643),(.824,2.421,1.617),MOLD)
                box(g,(-3.833,i*5.214+j*.511,3.643),(.163,.671,1.116),TAPE)
                box(g,(-3.833,i*5.214+j*.511,-3.643),(.163,.671,1.116),TAPE)
                beam(g,(-3.29,i*5.214+j*.774,-2.432),(-3.291,i*5.214-j*.774,2.432),.069,GUSSET,n=4)
        box(g,(-.719,0.,5.946),(1.741,5.877,.319),DARK)
        mark(g,'fsShell',(-.711,.0,6.132),4.389,.789,'top')
        if q:
            for j in (-1,1):box(g,(1.341,7.24*j,0.),(.569,1.997,9.397),MOLD)
    plaque(g,q)

# The hand controller uses the same ribbing and emblem as the case, at smaller scale.
BUTTON=(0.,-.119,-.128)

def remote(g,q):
    # Recessed two-tone overmolded shell and sightly tapered side grips.
    shape=[(-1.912,-5.911),(1.908,-5.911),(2.302,-5.473),(2.609,-1.89),(2.574,4.763),
           (2.151,5.381),(-2.141,5.381),(-2.592,4.791),(-2.636,-1.92),(-2.336,-5.492)]
    profile(g,'x',shape,-1.446,1.496,MOLD,b=.237,r=.315,steps=4)
    profile(g,'x',[(y*1.038,z*1.013) for y,z in shape],-.497,-.263,CRUST,b=.086,r=.321,steps=4)
    box(g,(.668,0.,-.027),(1.926,4.702,9.791),RUB,b=.393,r=.793,axis='x')
    box(g,(-1.318,0.,.147),(.528,4.803,9.899),LOGO,b=.163,r=.514,axis='x',steps=5)
    box(g,(-1.571,0.,3.341),(.291,4.529,2.973),CRUST,b=.115,r=.414,axis='x',steps=5)
    box(g,(-1.728,0.,3.38),(.187,4.147,2.451),DARK,b=.081,r=.312,axis='x',steps=4)
    box(g,(-1.836,0.,3.487),(.112,3.951,1.993),EYE,b=.046,r=.174,axis='x')
    mark(g,'fsScreen',(-1.908,0.,3.965),3.431,.467,'back',m=WHITE._replace(glow=.349))
    mark(g,'fsLink',(-1.911,-.638,3.091),1.946,.674,'back',m=WHITE._replace(glow=.39))
    # The opaque shield normally occludes the status tile.
    box(g,(-1.926,1.097,3.079),(.102,.912,.52),DARK,b=.044,r=.177,axis='x')
    box(g,(-1.979,1.097,3.079),(.068,.784,.391),LIGHT,b=.028,r=.143,axis='x')
    box(g,(-1.54,0.,-3.69),(.243,3.899,1.748),CRUST,b=.099,r=.317,axis='x')
    mark(g,'fsUnit',(-1.688,0.,-3.267),3.211,.492,'back',m=WHITE.tint(.881))
    if q>1:
        frame(g,'x',(-1.691,.0,3.337),4.604,3.037,.327,.423,.172,MOLD,b=.056,steps=5)
        for i in (-1,1):
            box(g,(-1.638,i*1.906,-.047),(.402,.477,3.662),RUB,b=.166,r=.19,axis='x')
            box(g,(-1.78,i*1.981,.418),(.358,.298,2.159),CRUST,b=.124,r=.141,axis='x')
            screw(g,NX,(-1.475,i*1.808,4.988),r=.184,m=STEEL,kind='torx',out=.062,angle=.673*i,ring=True)
            screw(g,NX,(-1.587,i*1.792,-4.631),r=.162,m=RIVET,kind='torx',out=.063,angle=.381*i,ring=True)
            for k in range(3):
                screw(g,mul(Y,i),(.387,2.612*i,-2.163+3.038*k),r=.18,m=STEEL,kind='slot',out=.047,angle=31*k+67*i,ring=True)
            for k in range(12):
                z=-4.211+.477*k
                y=i*(2.576+.093*min(0.,z+1.771))
                with g.group(at=(.033,y,z),rot=(10.5*i,0,0)):
                    box(g,O,(1.844,.259,.303),RUB,b=.072,r=.126,axis='y',steps=2)
            box(g,(.364,i*2.569,2.83),(1.634,.369,1.959),CRUST,b=.132,r=.224,axis='y')
            for k in range(4):box(g,(.28,i*2.744,2.277+.369*k),(.926,.161,.163),MOLD,b=.052)
        box(g,(-1.75,0.,-4.052),(.286,3.669,.608),FIBER,b=.117,r=.143,axis='x')
        for k in range(9):box(g,(-1.891,-1.471+.368*k,-4.053),(.117,.173,.394),MOLD,b=.046,r=.067,axis='x',steps=2)
        box(g,(-.22,0.,5.302),(2.38,3.838,.463),RUB,b=.159,r=.315)
        mark(g,'fsModel',(-.181,0.,5.561),2.774,.682,'top',m=WHITE.tint(.891))
        box(g,(-1.678,.0,-2.268),(.328,3.396,.639),LOGO,b=.132,r=.296,axis='x')
        mark(g,'fsRead',(-1.872,0.,-2.285),3.177,.306,'back')
        # Flexible tail tab with a worn orange selvage.
        frame(g,'x',(-.036,-1.003,-6.014),2.147,1.314,.957,.464,.237,RUB,b=.097,steps=4)
        with g.group(at=(-.003,-1.121,-6.773),rot=(13.,4.,17.)):
            box(g,O,(1.237,.829,.872),CORD_T,b=.232,r=.263,axis='y')
            box(g,(-.311,-.057,-1.316),(.457,1.019,2.491),TAPE,b=.138,r=.164,axis='x')
            box(g,(-.337,-.069,-2.203),(.549,1.084,.831),FOLD,b=.078,r=.146,axis='x')
            mark(g,'fsAct',(-.558,-.062,-1.341),1.25,.331,'back',rot=90.,m=WHITE.tint(.761))
            for j in (-1,1):thread(g,[(-.559,.317*j-.057,-.159),(-.56,.317*j-.069,-2.456)],WELT,r=.026,step=.248)
            for j in range(4):box(g,(-.608,-.346+.173*j,-2.199),(.046,.089,.37),WELT,b=.013)
    else:
        for i in (-1,1):
            box(g,(0.,2.511*i,-1.159),(1.805,.447,5.631),RUB)
        box(g,(-.146,-1.013,-6.793),(.516,1.086,2.073),TAPE)
    # The exposed cap is an independently animated visual element.
    with g.group(at=BUTTON):
        cyl(g,'x',(-1.584,0,0),1.683,.221,DARK,n=40,b=.089)
        tube(g,'x',(-1.731,0,0),1.661,1.299,.299,CRUST,n=40,b=.071,inside=RUB)
        tube(g,'x',(-1.875,0,0),1.503,1.293,.167,EMBER,n=40,b=.061)
        if q>1:
            for j in range(20):
                with g.group(rot=(0,0,18.*j)):box(g,(-1.853,0,1.588),(.144,.141,.174),MOLD,b=.037,steps=1)

def key_cap(g,q):
    n=48 if q>1 else 28
    with g.group(at=BUTTON):
        lathe(g,'x',O,[(-2.324,.0),(-2.307,.867),(-2.266,1.033),(-2.193,1.17),
                       (-2.088,1.203),(-1.651,1.184),(-1.631,.0)],CLAY,n=n,bands={2:EMBER,3:EMBER,4:RUB,5:MOLD})
        if q>1:
            tube(g,'x',(-2.309,0,0),.958,.897,.063,EMBER,n=n,b=.015)
            relief(g,-2.365,.0,-.013,.938)

def status(g,q):
    box(g,(-2.019,1.097,3.079),(.068,.816,.434),MOLD,b=.021,r=.164,axis='x')
    box(g,(-2.064,1.097,3.079),(.043,.399,.126),DOT,b=.018,r=.057,axis='x')

def collection(g):
    # The player's pickup shows both pieces rather than doubling world instances.
    with g.group(rot=(-90,0,0)):carrick(g,1)
    with g.group(at=(-.83,11.67,-2.201),rot=(-90,0,0)):
        remote(g,1);key_cap(g,1);status(g,1)

def emit(key,make,*args,samples=88,low=False,metal=False,center=False):
    g=Mesh('Arm'+key,low=low)
    make(g,*args)
    d=g.data()
    p=d[0]['p']
    if center:
        d=transform(d,at=-.5*(p.max(axis=0)+p.min(axis=0)))
        p=d[0]['p']
    if samples:bake([d],samples=samples,strength=.34 if low else .45)
    if metal:d=distress(d,seed=sum(map(ord,g.name)))
    write(g.name,d)
    print(g.name,len(d[1]),'tri',p.min(axis=0).round(3),p.max(axis=0).round(3),flush=True)
    return d

def build(parts=(),samples=88):
    if not parts or 'smoke' in parts:
        emit('Smoke',lark,2,samples=samples,metal=True)
        emit('SmokeCase',lark,1,samples=min(samples,44),low=True,center=True)
        emit('SmokeLow',lark,0,samples=min(samples,24),low=True)
    if not parts or 'pack' in parts:
        emit('Carrick',carrick,2,samples=samples,metal=True)
        emit('CarrickLow',carrick,0,samples=min(samples,36),low=True)
    if not parts or 'grip' in parts:
        for left,hand in ((True,'L'),(False,'R')):
            emit('Carrick'+hand,support_hands.carrying,left,samples=samples)
            emit('CarrickGrip'+hand,support_hands.curl,left,samples=samples)
    if not parts or 'click' in parts:
        emit('RemoteR',support_hands.holding,samples=samples)
        emit('RemoteThumb',support_hands.clicking,samples=samples)
    if not parts or 'remote' in parts:
        emit('Remote',remote,2,samples=samples,metal=True)
        emit('RemoteCap',key_cap,2,samples=samples,metal=True)
        emit('RemoteDot',status,2,samples=samples)
    if not parts or 'case' in parts or 'remote' in parts:
        emit('CarrickCase',collection,samples=min(samples,44),low=True,center=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('parts',nargs='*')
    parser.add_argument('--ao',type=int,default=88)
    args=parser.parse_args()
    build(args.parts,args.ao)
