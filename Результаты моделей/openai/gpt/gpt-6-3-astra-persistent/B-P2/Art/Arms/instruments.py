"""Detailed handheld radio and optics. Each hand pose is built around the working surfaces."""
import argparse
from gear import *
from action_hands import hand_panel,REFLECT
from dmr import dial_band

# Eye-facing station. The player reads the display along +X. The supply case
# version uses the same dimensions, with its back resting on the ground.
LCD=M((55,84,66),.29,.214,None,0.,0.,.267)
INK=M((167,201,146),.24,.163,None,0.,0.,.613)
MIC=M((36,38,36),.716,.078,'grip',.96,.14)
INK_D=M((186,182,156),.73,.014,'cast',.62,.02)
AMBER=M((250,124,39),.37,.11,None,0.,0.,1.24)
PWR=M((78,212,136),.27,.05,None,0.,0.,1.33)
R_WRIST=(-4.598,-5.941,-8.071)
R_ELBOW=(-28.19,-24.735,-24.464)
G_WRIST=(-4.785,-9.244,-4.315)
G_ELBOW=(-23.73,-26.189,-24.679)
FOCUS=(0,0,1.485)

def tactile(g,path,normal,seed,index=False):
    """Stitched tip covers and flexible double knuckle shells for close camera work."""
    sk=Skin(path,normal,steps=3,seed=seed,wrinkle=.024)
    sk.panel(g,TWILL,n=18,caps=True)
    sk.pad(g,PLATE,.141,.35,.422,2.733,h=.119,n=10,nr=7,base=.07)
    sk.pad(g,PAD,.396,.578,.562,2.643,h=.146,n=10,nr=6,base=.064)
    sk.pad(g,PALM if not index else GRIP,.622,.94,-.123,3.319,h=.101,n=12,nr=9,base=.07)
    if index:
        sk.pad(g,PLATE,.639,.787,.398,2.793,h=.125,n=11,nr=6,base=.179)
        sk.line(g,STITCH,.194,.812,.144,.139,h=.074,r=.023,n=17,stitches=True)
        sk.line(g,STITCH,.199,.855,3.043,3.112,h=.083,r=.027,n=18,stitches=True)
    sk.line(g,SEAM,.132,.866,.292,.256,h=.088,r=.037,n=18)
    sk.line(g,SEAM,.161,.847,2.895,2.978,h=.081,r=.034,n=15)

def side_wrap(g,palm):
    """A narrow wrap around the thumb side keeps the fold line out of the padded palm."""
    palm.panel(g,LEATHER,n=30,caps=True)
    palm.pad(g,PALM,.176,.867,-2.889,-.371,h=.123,n=16,nr=13)
    palm.pad(g,REAR,.188,.671,.135,3.046,h=.167,n=16,nr=11)
    palm.pad(g,GRIP,.542,.916,.172,3.053,h=.192,n=18,nr=9,base=.07)
    for j in range(4):
        a0=.311+j*.671
        palm.pad(g,PLATE,.568,.883,a0,a0+.614,h=.246,n=7,nr=8,base=.178)
    palm.line(g,STITCH,.243,.772,2.973,3.041,h=.171,r=.034,stitches=True)
    palm.pad(g,TWILL,.14,.578,.239,2.842,h=.143,n=13,nr=8,base=.134)
    for k in range(3):
        a=.797+k*.767
        palm.line(g,SEAM,.19,.503,a,a+.036,h=.264,r=.073,n=9)
        palm.line(g,STITCH,.226,.488,a+.094,a+.137,h=.302,r=.036,n=8,stitches=True)
    palm.pad(g,REAR,.239,.798,-.481,.218,h=.114,base=.122,n=10,nr=12)
    palm.line(g,SEAM,.223,.807,.179,.172,h=.224,r=.044,n=13)
    palm.line(g,STITCH,.243,.763,.112,.083,h=.246,r=.029,n=13,stitches=True)
    palm.line(g,SEAM,.244,.769,-.368,-.398,h=.213,r=.047,n=15)
    palm.line(g,STITCH,.242,.769,-.306,-.322,h=.237,r=.028,n=15,stitches=True)

def key(g,y,z,legend):
    with g.group(at=(-2.558,y,z)):
        box(g,(.081,0,0),(.277,1.293,1.092),SLOT,b=.057,r=.203,axis='x')
        box(g,O,(.337,1.092,.921),SEA if legend=='ok' else BLACK,b=.117,r=.192,axis='x')
        def line(a,b,w=.041):
            d=sub(b,a)
            # Severely foreshortened strokes still leave an edge at 720p.
            with g.group(at=lerp(a,b,.5),rot=(0,0,-math.degrees(math.atan2(d[2],d[1])))):
                box(g,O,(.019,length(d),w),INK_D)
        if isinstance(legend,int):
            seq=('abcedf','bc','abged','abgcd','fgbc','afgcd','afgecd','abc','abcdefg','abcdfg')
            segs=[((-.127,.224),(.127,.224)),((.142,.201),(.142,.031)),((.142,-.03),(.142,-.207)),((-.127,-.225),(.127,-.225)),
                  ((-.143,-.198),(-.143,-.022)),((-.143,.029),(-.143,.195)),((-.124,0),(.124,0))]
            for i,(a,b) in enumerate(segs):
                if 'abcdefg'[i] in seq[legend]:line((-.179,*a),(-.179,*b),.07)
            if legend==5:cyl(g,'x',(-.195,-.315,0),.058,.056,DULL,b=.013,n=8)
        elif legend=='ok':
            line((-.18,-.247,-.038),(-.18,-.083,-.193),.092)
            line((-.18,-.106,-.193),(-.18,.251,.175),.086)
        else:
            mark(g,'btn3',(-.183,0,0),.591,.591,'back')

def handset(g):
    # Shockproof split shell with a slide-in battery, injection ribs and a belt clip.
    box(g,(.083,0,-4.419),(4.937,6.574,16.573),TRIM,b=.279,r=.739,axis='z',steps=5)
    box(g,(.024,0,-10.492),(4.968,6.813,4.921),MIC,b=.26,r=.74,axis='z')
    box(g,(.013,0,-8.365),(4.988,6.829,.213),DARK,b=.046,r=.742,axis='z')
    box(g,(.029,0,-12.292),(5.061,6.836,.452),DULL,b=.123,r=.791,axis='z')
    box(g,(-.168,0,-1.033),(4.771,6.842,10.791),BLACK,b=.297,r=.803,axis='z',steps=5)
    for s in (-1,1):
        for j in range(6):box(g,(-.111,3.319*s,-11.63+j*1.079),(3.172,.293,.471),RUBBER,b=.094)
        box(g,(.03,s*3.411,1.888),(3.438,.214,4.201),RUBBER,b=.079,r=.46,axis='y')
        for j in range(4):box(g,(.021,s*3.526,1.026+j*.759),(2.263,.11,.342),DULL,b=.037)
        for z in (3.882,-1.689,-6.348,-11.882):
            screw(g,NX,(-2.483,s*2.581,z),r=.192,m=STEEL,kind='torx',out=.077,ring=True,angle=z)
        box(g,(1.187,3.453*s,-4.362),(1.376,.397,4.789),DULL,b=.149,r=.437,axis='y')
    box(g,(2.659,0,-3.381),(.543,3.313,10.661),BLACK,b=.112,r=.417,axis='x')
    for s in (-1,1):box(g,(2.931,s*1.142,-3.162),(.286,.251,8.294),GUN,b=.086)
    loop(g,(-.147,3.727,-11.247),rot=(90,0,0),w=2.713,h=1.617,r=.172)
    # PTT is a separate sliding component. The tiny LED under its upper
    # edge is uncovered by a shutter in the same part.
    box(g,(-.176,-3.561,-2.337),(2.154,.507,6.423),DULL,b=.187,r=.426,axis='y',steps=4)
    box(g,(-.157,-3.817,-.428),(1.786,.238,2.24),SLOT,b=.078,r=.27,axis='y')
    for j in range(3):box(g,(-.169,-3.819,-2.146-j*1.086),(1.58,.331,.737),MIC,b=.098,r=.207,axis='y')
    box(g,(-1.267,3.512,.467),(1.292,.441,2.76),MIC,b=.13,r=.241,axis='y')
    for j,z in enumerate((-.087,1.099)):
        box(g,(-1.274,3.83,z),(.951,.343,1.038),BLACK,b=.107,r=.219,axis='y')
        mark(g,'btn'+str(2-j),(-1.273,4.015,z),.731,.731,'r')
    # Speaker grille, raised bridge and staggered screen masks.
    box(g,(-2.55,0,2.896),(.227,5.069,2.376),MIC,b=.091,r=.541,axis='x')
    for j in range(8):
        z=1.969+.267*j
        box(g,(-2.677,0,z),(.154,4.447-.267*abs(j-3.5),.136),SLOT,b=.043,r=.062,axis='x')
        for s in (-1,1):
            box(g,(-2.735,1.981*s,z),(.246,.219,.263),DULL,b=.037)
    for s in (-1,1):box(g,(-2.753,1.081*s,2.927),(.118,.184,2.247),DULL,b=.034)
    box(g,(-2.568,0,-.055),(.396,5.966,3.171),TRIM,b=.137,r=.369,axis='x',steps=5)
    frame(g,'x',(-2.827,0,-.042),5.788,2.936,.361,.316,.242,BLACK,SLOT,b=.064,steps=4)
    box(g,(-2.795,0,-.041),(.069,5.394,2.469),LCD,b=.022)
    mark(g,'radio',(-2.851,-.538,-.012),3.889,1.403,'back',m=WHITE._replace(glow=.703,rough=.232,metal=.153))
    # Battery, incoming signal meter and status lights.
    frame(g,'x',(-2.879,2.071,.602),.839,.506,.052,.056,.073,INK,b=.013,steps=1)
    for j in range(3):box(g,(-2.892,2.26-j*.203,.598),(.031,.158,.311),INK)
    for j in range(4):box(g,(-2.886,1.758+j*.218,-.661+j*.094),(.031,.14,.204+j*.188),INK)
    for j,(y,c) in enumerate(((2.606,PWR),(-2.65,AMBER))):
        cyl(g,'x',(-2.625,y,2.227),.24,.246,GUN,b=.044,n=14)
        cyl(g,'x',(-2.73,y,2.227),.165,.132,c,b=.043,n=16)
    box(g,(-2.58,-2.657,2.245),(.202,.692,.673),SLOT,b=.072)
    # Tactile keypad with raised legends and the VHF range engraved into the cap.
    box(g,(-2.323,0,-4.267),(.424,5.992,4.738),GRIP,b=.163,r=.335,axis='x')
    for i,legends in enumerate(((1,2,3,'ok'),(4,5,6,0),(7,8,9,'pwr'))):
        for j,v in enumerate(legends):key(g,(j-1.5)*1.433,-2.697-i*1.325,v)
    box(g,(-2.553,0,-6.759),(.175,4.494,1.153),DARK,b=.056,r=.16,axis='x')
    mark(g,'freq',(-2.659,0,-6.773),4.165,.887,'back')
    box(g,(-2.446,0,-9.814),(.222,4.738,2.071),DULL,b=.086,r=.247,axis='x')
    mark(g,'tac',(-2.579,0,-9.768),4.287,1.489,'back')
    # Spring collar, flexible whip and knurled rotary channel select.
    for y,r in ((1.914,.947),(-1.561,1.242)):
        cyl(g,'z',(-.267,y,4.327),r,.513,TRIM,b=.119,n=26)
        tube(g,'z',(-.268,y,4.616),r*.93,r*.72,.134,IRON,b=.029,n=22)
    with g.group(at=(-.267,1.914,4.294)):
        cyl(g,'z',(0,0,.683),.774,1.221,GUN,b=.127,n=24)
        for j in range(5):cyl(g,'z',(0,0,.446+j*.157),.822,.095,MIC,b=.029,n=18)
        lathe(g,'z',O,[(.941,.58),(1.485,.6),(1.973,.463),(7.786,.378),(8.613,.423),(8.737,.36),(8.793,.0)],RUBBER,n=22)
        for z in (1.914,2.151,2.39,7.503):cyl(g,'z',(0,0,z),.501 if z<5 else .424,.138,BLACK,b=.041,n=18)
    with g.group(at=(-.267,-1.561,4.422)):
        knurl(g,'z',(0,0,1.018),1.166,1.671,GUN,n=16,b=.127)
        cyl(g,'z',(0,0,1.819),.961,.187,BLACK,b=.077,n=24)
        box(g,(0,-.436,1.923),(.121,.762,.043),LIME,b=.01)
        screw(g,Z,(0,0,1.898),r=.258,m=GUN,kind='slot',out=.096)

def transmit(g):
    box(g,(-.162,-3.972,-.426),(1.61,.584,2.083),ORANGE,b=.142,r=.327,axis='y',steps=5)
    for j in range(4):box(g,(-.166,-4.234,-1.007+j*.4),(1.089,.143,.123),BROWN,b=.035)
    # The black flag under the indicator slides left, revealing the amber light.
    box(g,(-2.829,-2.641,2.228),(.108,.371,.431),BLACK,b=.039,r=.118,axis='x')

def push(g):
    # The thumb is its own rigid component. The cuff hides the moving joint.
    p=[(-4.689,-5.511,-8.067,1.9,1.645),(-4.093,-4.931,-6.663,2.116,1.741),
       (-3.808,-4.584,-5.176,1.791,1.629),(-3.253,-4.946,-3.762,1.569,1.429),
       (-2.667,-5.346,-2.588,1.419,1.281),(-1.831,-5.556,-1.509,1.267,1.136),
       (-.814,-5.563,-.755,1.197,1.124),(.324,-5.426,-.322,1.114,.944),
       (.98,-5.384,-.329,.685,.576),(1.274,-5.311,-.348,.204,.186)]
    finger(g,p,(-.839,-.148,.509),19,accent=True)
def receiving(g):
    palm=Skin(
        [(-5.892,-6.121,-8.611,2.943,2.258),R_WRIST+(3.432,2.387),(-3.178,-5.593,-7.162,4.027,2.603),
        (-1.481,-5.265,-6.517,4.553,2.271),(.419,-5.214,-6.246,4.476,1.978),
        (2.083,-5.044,-6.094,4.333,1.687),(3.114,-4.342,-6.228,3.911,1.399)],
        widths=[(-.411,.147,.872),(-.389,.178,.903),(-.321,.147,.938),(-.211,.089,.959),(-.151,-.016,.972),(-.128,-.079,.986),(-.066,-.153,.973)],steps=3,seed=8)
    hand_panel(g,palm,1)
    # The heel presses the edge of the battery against the ring and little fingers.
    h=Skin([(-5.868,-5.672,-8.511,2.447,1.812),(-4.728,-4.179,-8.312,2.879,2.056),
            (-4.213,-3.117,-8.538,2.527,1.569),(-3.725,-2.442,-8.789,2.121,1.191),(-3.326,-1.888,-8.904,1.507,.962)],
            widths=[(.31,.031,-.941),(.211,.038,-.952),(.147,-.093,-.989),(.139,-.086,-.988),(.221,.017,-.974)],steps=3,seed=14)
    h.panel(g,LEATHER,n=19,caps=True)
    h.pad(g,PALM,.108,.83,.416,2.818,h=.157,n=10,nr=8)
    h.pad(g,REAR,.179,.928,.821,2.377,h=.131,n=10,nr=8,base=.18)
    h.line(g,STITCH,.211,.818,1.142,1.278,h=.32,r=.033,n=10,stitches=True)
    h.line(g,STITCH,.18,.81,.436,.485,h=.173,r=.038,n=9,stitches=True)
    for j,(z,r,yend,tip) in enumerate(((-2.836,1.079,3.952,1.34),(-4.918,1.119,4.298,.925),(-7.117,1.047,4.137,1.348),(-9.129,.942,3.415,2.11))):
        x=3.401-.039*j
        p=[(.694,-5.287,z-.251,1.28*r,1.185*r),(2.547,-4.724,z-.038,1.179*r,1.113*r),
           (3.275,-3.477,z+.018,1.06*r,1.081*r),(x,-1.871,z+.152,r,.978*r),
           (x+.129,.046,z+.238,.964*r,.982*r),(x+.013,1.942,z+.309,.937*r,.918*r),
           (x-.475,yend-.729,z+.277,.91*r,.886*r),(tip+.617,yend-.141,z+.19,.786*r,.794*r),
           (tip+.22,yend,z+.132,.591*r,.554*r),(tip,yend-.011,z+.116,.135,.143)]
        finger(g,p,(.712,-.659,.146),seed=23+j,index=j==0)
    sleeve(g,R_WRIST,R_ELBOW,True,True,13)
def confirm(g):
    palm=Skin([(-6.977,8.802,-10.711,2.963,2.136),(-5.632,7.728,-10.239,3.316,2.387),
               (-4.276,6.807,-9.484,4.093,2.461),(-2.556,6.108,-8.848,4.448,2.299),
               (-.556,5.571,-8.317,4.53,2.139),(1.14,5.317,-7.905,4.338,1.937),(2.45,4.859,-7.719,3.853,1.417)],
              widths=[(.46,.081,-.872),(.427,.066,-.895),(.393,.118,-.907),(.309,.179,-.943),(.237,.204,-.938),(.173,.186,-.951),(.143,.087,-.973)],steps=3,seed=28)
    hand_panel(g,palm)
    p=[(-5.496,7.628,-9.922,1.981,1.742),(-4.753,6.243,-8.673,2.104,1.831),
       (-4.291,4.868,-7.543,1.792,1.596),(-4.072,3.845,-6.218,1.572,1.391),
       (-3.917,2.994,-4.953,1.339,1.246),(-3.801,2.539,-3.844,1.226,1.144),
       (-3.725,2.172,-2.968,1.146,1.036),(-3.642,2.055,-2.371,.894,.817),
       (-3.625,2.068,-1.967,.561,.51),(-3.629,2.11,-1.869,.167,.144)]
    finger(g,p,(-.987,-.021,.17),seed=17,accent=True)
    for j,(z,r,xend) in enumerate(((-4.997,1.048,3.716),(-7.037,1.077,3.857),(-9.161,.981,3.116),(-11.088,.929,2.851))):
        # Rest on the far edge. The receiving hand grips the opposite side.
        p=[(.11,5.715,z-.713,1.222*r,1.173*r),(1.753,5.495,z-.238,1.087*r,1.103*r),
           (3.216,5.213,z+.221,1.019*r,1.06*r),(4.342,4.294,z+.17,.975*r,.973*r),
           (4.791,3.063,z+.049,.947*r,.935*r),(4.773,1.868,z-.163,.918*r,.894*r),
           (xend+.393,1.156,z-.452,.881*r,.839*r),(xend,.326,z-.731,.757*r,.695*r),
           (xend-.33,.179,z-.929,.46,.437),(xend-.458,.147,z-1.026,.144,.139)]
        finger(g,p,(.303,.934,-.159),seed=31+j,index=j==0)
    sleeve(g,(-5.632,7.728,-10.239),(-23.813,30.872,-26.994),False,False,6)

def ocular(g,sign):
    """Slightly convex field lens and a grazing reflection on its inner coating."""
    x0,y0,x1,y1=MARK['lens']
    radii=(.0,.279,.478,.598,.712,.769,.817,.858,.905,.958,1.)
    n=56
    rings=[]
    for r in radii:
        row=[]
        for i in range(n):
            angle=tau*i/n
            ct,st=cos(angle),sin(angle)
            y,z=r*ct,r*st
            x=-7.167+.044*r*r
            p=(x,y*1.794,z*1.794)
            normal=unit((-1.,y*.051,z*.051))
            top=math.exp(-((angle-2.283-.052*sign)/.45)**2-((r-.806)/.067)**2)
            line=math.exp(-((angle-2.391-.052*sign)/.241)**2-((r-.819)/.032)**2)
            lower=math.exp(-((angle-5.719-.062*sign)/.718)**2-((r-.748)/.046)**2)
            color=(241.-21.*top,252.-15.*lower,248.-32.*lower)
            mat=WHITE._replace(c=color,rough=.223,metal=.261,glow=.118+.516*top+1.814*line+.712*lower,detail=.021)
            uvv=(mix(x0,x1,.5+.5*y),mix(y0,y1,.5-.5*z))
            row.append(g.vertex(p,normal,uvv,mat))
        rings.append(row)
    for a,b in zip(rings,rings[1:]):
        for i in range(n):
            j=(i+1)%n;g.quad(a[i],a[j],b[j],b[i])

def glasses(g):
    # Sealed magnesium bridge, IPD hinge and folding ocular boots.
    box(g,(.139,0,.346),(8.941,8.666,2.978),TRIM,b=.482,r=1.293,axis='z',steps=5)
    cyl(g,'x',(0,0,.753),1.517,10.94,BLACK,b=.206,n=36)
    knurl(g,'x',(-5.372,0,.729),1.311,.867,GUN,n=16,b=.117)
    cyl(g,'x',(-5.849,0,.737),.972,.184,TRIM,b=.056,n=32)
    tube(g,'x',(-5.964,0,.737),.822,.695,.143,BLACK,b=.023,n=36)
    screw(g,NX,(-5.96,0,.737),r=.536,m=GUN,kind='slot',out=.104,ring=True,angle=-12.)
    box(g,(2.242,0,1.917),(3.228,2.166,.484),DRAB,b=.159,r=.451,axis='z')
    mark(g,'scopeID',(2.327,.071,2.176),1.947,.581,'top')
    for s in (-1,1):
        for x in (-4.213,4.413):
            cyl(g,'z',(x,s*1.812,1.936),.371,.296,DULL,b=.051,n=16)
            screw(g,Z,(x,s*1.812,2.033),r=.264,m=STEEL,kind='torx',out=.071)
        with g.group(at=(0,4.157*s,0)):
            lathe(g,'x',O,[(-6.43,0),(-6.43,2.237),(-4.426,2.327),(-3.887,2.705),(-3.117,3.051),
                            (-2.742,3.107),(1.387,3.194),(2.978,3.457),(5.642,3.457),(5.933,3.223),(5.933,0)],DRAB,n=44)
            # Ocular. The diopter scale sits inside a narrow metal race.
            tube(g,'x',(-6.581,0,0),2.446,1.733,2.396,BLACK,b=.105,n=44,inside=SLOT)
            ocular(g,s)
            # Peak and valley in the boot let it fold back for wearing eye protection.
            for j in range(3):
                tube(g,'x',(-6.928-j*.204,0,0),2.589+.034*j,2.417,.136,MIC,b=.039,n=52)
            # Molded diopter and indexing marks on the eyecup.
            for j in range(11):
                a=(j-5)*7.19
                with g.group(rot=(0,0,a)):
                    box(g,(-8.026,0,2.243),(.062,.069,.19 if j%5==0 else .109),TRIM,b=.015)
                    if j==0:box(g,(-8.036,0,2.242),(.072,.234,.046),GUN,b=.014)
                    if j==5:box(g,(-8.049,0,2.243),(.082,.126,.163),KHAKI,b=.021)
            for s1 in (-1,1):
                with g.group(rot=(0,0,s1*61.73)):
                    screw(g,NX,(-8.01,0,2.268),r=.087,m=DULL,kind='hex',out=.063)
            for x,r in ((-7.18,1.879),(-7.281,1.888),(-7.391,1.898)):
                tube(g,'x',(x,0,0),r,r-.207,.071,DARK,b=.013,n=44,inside=BLACK)
            lathe(g,'x',O,[(-7.911,1.926),(-7.735,1.817),(-7.38,1.774),(-6.368,1.813),(-6.141,2.284),
                            (-6.257,2.449),(-6.797,2.527),(-7.283,2.571),(-7.609,2.632),(-7.841,2.591),
                            (-7.985,2.432),(-8.031,2.274),(-7.971,2.051)],RUBBER,n=52,closed=True)
            tube(g,'x',(-6.461,0,0),2.547,2.352,.115,MIC,b=.039,n=44)
            tube(g,'x',(-6.287,0,0),2.523,2.329,.109,MIC,b=.035,n=44)
            cyl(g,'x',(-5.736,0,0),2.486,.947,TRIM,b=.099,n=44)
            dial_band(g,'x',(-5.734,0,0),2.499,.672,start=.774,span=1.77,ng=20)
            knurl(g,'x',(-4.911,0,0),2.679,.789,DULL,n=20,b=.139)
            tube(g,'x',(-4.462,0,0),2.727,2.142,.173,STEEL,b=.046,n=40)
            tube(g,'x',(-4.188,0,0),2.706,2.117,.379,BLACK,b=.081,n=40)
            box(g,(-4.292,0,2.696),(.283,.137,.107),LIME,b=.021)
            for j in range(19):
                a=(j-9)*5.78
                with g.group(rot=(0,0,a)):
                    box(g,(-6.087,0,2.48),(.209 if j%3==0 else .147,.076,.087),GRAY if j%3==0 else IRON,b=.014)
            for j in range(15):
                angle=42+j*18.43
                with g.group(rot=(0,0,angle)):
                    box(g,(-.292,.017,3.131),(4.276,.432,.341),TRIM,b=.092,r=.133)
                    if j%3==0:
                        box(g,(.292,.049,3.312),(2.57,.196,.091),COVER,b=.042)
            tube(g,'x',(2.718,0,0),3.564,3.21,.566,RUBBER,b=.161,n=44)
            box(g,(-.127,.036,3.057),(3.637,2.704,.663),DRAB,b=.181,r=.449,axis='z')
            box(g,(-.281,.058,3.408),(1.293,2.334,.16),BLACK,b=.062,r=.176,axis='z')
            mark(g,'dual',(-.269,.051,3.505),2.134,.659,'top')
            # Front shield, drain channels and objective.
            tube(g,'x',(6.216,0,0),3.627,2.955,2.682,BLACK,b=.163,n=32,inside=DARK)
            for k in range(4):tube(g,'x',(5.291+k*.448,0,0),3.704,3.212,.321,RUBBER,b=.109,n=34)
            tube(g,'x',(7.359,0,0),3.542,2.942,.453,TRIM,b=.111,n=32,inside=SLOT)
            glass_face(g,6.487,3.019,False,n=28)
            loop(g,(-3.91,s*2.761,-1.147),w=1.725,h=2.112,r=.195)
            for x in (-4.613,-3.481):
                box(g,(x,s*2.227,-1.082),(.455,1.073,.448),BLACK,b=.096)
            # Stitched webbing follows the wrist and hangs under the instrument.
            strand=[(-3.876,s*3.431,-1.08),(-4.109,s*3.738,-1.721),(-4.363,s*3.258,-2.576),
                    (-4.076,s*2.656,-5.737),(-5.221,s*2.091,-10.711),(-7.641,s*2.916,-18.302),
                    (-10.356,s*2.176,-28.622),(-16.918,s*1.452,-51.532)]
            profile=[(*p,w,.127) for p,w in zip(strand,[.536,.612,.629,.627,.643,.884,.914,.953])]
            strap=Skin(profile,widths=[X,(.998,.067,.039),(.978,.193,-.06),(.976,.167,-.037),(.945,.232,-.1),(.872,.261,-.168),(.854,.331,-.226),(.811,.394,-.264)],steps=3,seed=12,wrinkle=.024)
            strap.panel(g,CORD,n=8,caps=True)
            for j in (1.09,2.087):
                strap.line(g,TAPE,.097,.526,j,j+.137,h=.071,r=.045,n=14)
            with g.group(at=(-5.141,s*2.124,-10.039),rot=(10,-7.84*s,.11)):
                box(g,O,(1.774,.487,2.122),TAPE,b=.177,r=.264,axis='y')
                frame(g,'y',(.038,.088,-.109),2.112,2.271,.622,.393,.384,BLACK,TRIM,b=.098,steps=3)
                box(g,O,(1.946,.834,.369),DULL,b=.084)
def focus(g):
    with g.group(at=FOCUS):
        knurl(g,'x',(-1.966,0,0),1.977,3.346,BLACK,n=26,b=.168)
        tube(g,'x',(-3.638,0,0),1.811,1.143,.256,TRIM,b=.076,n=34)
        for j in range(26):
            with g.group(rot=(0,0,360*j/26)):
                box(g,(-1.936,0,1.989),(2.582,.177,.154),MIC,b=.062)
                if j%3==0:box(g,(-3.376,0,1.957),(.232,.105,.097),LIME if j==0 else IRON,b=.038)
        box(g,(-1.724,0,2.077),(1.286,.147,.079),GRAY,b=.019)

def glass_grip(g,left,index_only=False):
    with g.group(axes=I if left else REFLECT):
        if not index_only:
            palm=Skin(
                [(-5.628,-9.376,-5.259,2.788,2.071),G_WRIST+(3.273,2.417),(-3.448,-9.353,-2.681,4.087,2.423),
                (-2.161,-9.302,-1.068,4.614,2.189),(-.947,-9.027,.276,4.682,1.976),
                (-.182,-8.368,1.776 if left else 1.615,4.349,1.667),(.077,-7.545,2.583 if left else 2.448,3.876,1.294)],
                widths=[(-.759,.038,.637),(-.788,.03,.619),(-.823,.063,.563),(-.854,.063,.464),(-.898,.034,.344),(-.956,-.021,.191),(-.983,-.088,.123)],steps=3,seed=8 if left else 25)
            side_wrap(g,palm)
        # Index finger of the left hand just touches the focus wheel. The right
        # hand limits its reach so that no two knuckles compete for that space.
        for j,(x,r,zbase,endx,endy,endz) in enumerate((
            (-2.936,1.056,2.822,-2.492,.203,3.753),(-.794,1.073,2.829,-.273,.462,3.263),
            (1.372,1.048,2.562,1.411,.996,2.783),(3.376,.929,2.066,3.265,2.329,2.971))):
            if (left and j==0)!=index_only:continue
            if not left:
                endy+=(1.117,.704,.631,.437)[j]
                endz+=(.114,.319,.376,.151)[j]
                endx-=.246
                zbase-=.112
            t=4.189+.041*j
            p=[(x-.733,-8.937,zbase-1.583,1.218*r,1.126*r),
               (x-.264,-8.167,zbase-.492,1.112*r,1.073*r),
               (x,-7.263,zbase+.387,1.083*r,1.028*r),
               (x+.153,-5.943,t-.243,1.018*r,.983*r),
               (x+.126,-4.579,t+.157,.975*r,.954*r),
               (mix(x,endx,.53),mix(-4.556,-endy,.412),t+.078,.937*r,.922*r),
               (mix(x,endx,.763),mix(-4.556,-endy,.736),mix(t+.103,endz,.314),.912*r,.864*r),
               (endx,-endy-.216,endz+.313,.757*r,.673*r),
               (endx,-endy-.037,endz+.118,.534*r,.483*r),(endx,-endy,endz,.181,.159)]
            tactile(g,p,(.028,-.688,.749),seed=(23 if left else 29)+j,index=j==0)
        if index_only:return
        thumb=[(-4.784,-8.798,-4.127,1.911,1.742),(-4.077,-7.138,-4.214,2.124,1.796),
               (-3.119,-5.777,-4.286,1.902,1.469),(-2.191,-4.612,-4.213,1.559,1.352),
               (-1.077,-3.452,-4.108,1.331,1.246),(.049,-2.397,-3.761,1.244,1.093),
               (1.013,-1.835,-3.286,1.108,.981),(1.786,-1.441,-2.816,.911,.89),
               (2.236,-1.291,-2.503,.671,.567),(2.369,-1.262,-2.277,.196,.157)]
        finger(g,thumb,(-.702,.371,-.609),seed=25,accent=True)
    s=-1. if left else 1.
    wrist=G_WRIST if left else (G_WRIST[0],-G_WRIST[1],G_WRIST[2])
    elbow=G_ELBOW if left else (-23.387,25.353,-24.138)
    sleeve(g,wrist,elbow,left,left,19 if left else 17)

sets={
    'Radio':(('RadioSet',handset),('RadioPTT',transmit),('RadioThumb',push),('RadioL',receiving),('RadioR',confirm)),
    'Glasses':(('GlassBody',glasses),('GlassRing',focus),('GlassIndex',lambda g:glass_grip(g,True,True)),('GlassL',lambda g:glass_grip(g,True)),('GlassR',lambda g:glass_grip(g,False)))
}
def generate(keys,ao=36):
    for k in keys:
        pieces={}
        for tag,fn in sets[k]:
            g=Mesh('Arm'+tag)
            fn(g)
            d=g.data()
            if tag in ('RadioSet','RadioPTT','GlassBody','GlassRing'):
                d=distress(d,seed=sum(map(ord,tag)),density=.076)
            pieces[g.name]=d
        if ao:
            # Overall contacts for the two grips. The separate right thumb
            # approaches from a distance, so retain less shadow at its rest.
            if k=='Radio':
                confirm_part='ArmRadioR'
                bake([pieces[confirm_part]],samples=ao,radius=3.46,strength=.39)
                bake([d for key,d in pieces.items() if key!=confirm_part],samples=ao,radius=3.61,strength=.401)
            else:
                bake(list(pieces.values()),samples=ao,radius=3.68,strength=.409)
        for tag,d in pieces.items():
            write(tag,d)
            print(tag,len(d[0]),len(d[1]),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--ao',type=int,default=72)
    p.add_argument('keys',nargs='*')
    args=p.parse_args()
    generate(args.keys or sets.keys(),args.ao)
