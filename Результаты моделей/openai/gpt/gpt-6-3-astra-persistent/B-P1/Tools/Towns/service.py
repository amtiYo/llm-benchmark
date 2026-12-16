"""Island ground-service equipment and wheels shared with the parked saloon."""
from aerostyle import *
from checkin import suitcase

ROAD_TIRE=Mat('252524',.84,.031,0.,0,1.43)
TREAD=Mat('323330',.804,.019,0.,3,1.042)
BEAD=Mat('42423e',.758,.042,0.,4,.929)
WHEEL=Mat('bbc0b6',.476,.547,0.,4,1.519)
CHROME=Mat('c7d3ce',.252,.804,0.,0,1.13)
ALLOY=Mat('788689',.392,.676,0.,0,1.36)
COWL=aged('e4d7ae')
GLAZE=paint('ffc574')
BALLAST=aged('2e4247')
MUD=Mat('776857',.91,.013,0.,1,1.664)
STEEL_BLUE=aged('46585d')
BRAKE=Mat('c52e1b',.223,.294,.13,5)
VINYL=Mat('3d4442',.536,.062,0.,3,1.623)
HEADLIGHT=Mat('e1d3ab',.244,.382,.317,5)


def tire(g,p,r,w,rim=WHEEL,model=0,squash=False,turn=0.):
    """One outward-facing wheel with a dished hub and shoulder lugs.
    The local axle points along +Y. The old car's low wheel has a shorter
    loaded sidewall with a wider contact patch, modelled only below the rim.
    """
    with g.frame(p,yaw=turn):
        start=len(g.current.vertex)
        n=(24 if model else 18) if g.near else 11 if g.mid else 7
        a,b=(0,-w*.5,0),(0,w*.5,0)
        if not g.mid:
            g.cyl(a,b,r,ROAD_TIRE,n)
            with g.frame(b,yaw=-90):
                disc(g,-.003,0,0,r*.587,rim,7)
            if squash:
                flatten(g,start,w)
            return
        profile=[(.0,.51),(.033,.803),(.118,.937),(.193,.987),(.36,1.),(.647,1.),
                 (.832,.987),(.931,.924),(.986,.829),(1.,.693),(.962,.559)]
        if g.near:
            g.revolved(a,b,[(t,v*r) for t,v in profile],[ROAD_TIRE,ROAD_TIRE,TREAD,TREAD,TREAD,
                       TREAD,ROAD_TIRE,ROAD_TIRE,ROAD_TIRE,ROAD_TIRE],n,caps=False)
            # Moulded lettering band and external sidewall rib.
            g.revolved(a,b,[(.998,.714*r),(1.004,.748*r),(.999,.781*r)],
                       [IVORY.tint(.741) if model else BEAD,BEAD],n,caps=False)
            for i in range(24 if model else 18):
                with g.frame(pitch=i*360./(24 if model else 18)):
                    for s in BOTH:
                        v1=(.023,s*.181*w,.999*r)
                        v2=(-.021,s*.343*w,.991*r)
                        v3=(-.029,s*.342*w,.99*r)
                        v4=(.015,s*.182*w,.998*r)
                        g.poly((v1,v2,v3,v4),ROAD_TIRE.tint(.752),Z)
                    g.face((.003,0,1.001*r),(r*.139,w*.251,0),(r*-.036,.002,0),ROAD_TIRE,Z)
            g.revolved(a,b,[(1.001,.564*r),(1.022,.613*r),(1.034,.632*r)],WHEEL,n,caps=False)
        else:
            g.revolved(a,b,[(0,.847*r),(.174,r),(.811,r),(1.,.858*r)],
                       ROAD_TIRE,n)
        if squash:
            flatten(g,start,w)
        if g.near:
            g.revolved(a,b,[(.243,.572*r),(.933,.583*r),(.992,.552*r),(.894,.482*r),(.892,.241*r)],
                       [STEEL_BLUE,rim,CHROME,rim],n)
            g.revolved(a,b,[(.893,.287*r),(.954,.267*r),(1.037,.203*r),(1.066,.15*r)],
                       [STEEL_BLUE,rim,CHROME if model else TANGERINE],12)
            with g.frame((0,.397*w,0),yaw=-90):
                for i in range(8):
                    ang=tau*i/8
                    y,z=.382*r*cos(ang),.382*r*sin(ang)
                    disc(g,-.002,y,z,.076*r,ONYX,7)
                    if i%2==0:
                        g.cyl((-.004,y*.568,z*.568),(-.052,y*.568,z*.568),.041*r,STEEL,6,smooth=False)
        else:
            g.cyl((0,w*.472,0),(0,w*.531,0),r*.62,rim,9,r2=.546*r)
            with g.frame((0,w*.535,0),yaw=-90):
                disc(g,0,0,0,.219*r,STEEL_BLUE,7)


def flatten(g,start,width):
    # The body rests low at one corner. Compress the radial moulding smoothly,
    # leaving a trace of rubber below grade to avoid a visible air gap.
    piece=g.current
    for i in range(start,len(piece.vertex)):
        v=piece.vertex[i]
        h=v[2]
        if h>.069:
            continue
        a=.069-h
        z=.069-.083*math.tanh(a/.083)
        sign=math.copysign(1,v[1]-g.origin[1])
        y=v[1]+sign*.117*width*min(1.,a/.186)
        piece.vertex[i]=(v[0],y,z,*v[3:])


def hook(g,p,flip=False):
    """Cast tow pin and a longitudinal bracket."""
    with g.frame(p,yaw=180 if flip else 0):
        g.box((.008,0,-.041),(.197,.211,.066),BALLAST,.014)
        if g.mid:
            g.box((.031,0,.093),(.164,.21,.057),HULL,.018)
            cylinder(g,-.013,0,-.092,.153,.037,SAFETY,9)
            if g.near:
                g.cyl((-.014,-.073,.163),(-.014,.073,.163),.013,STEEL,7)
                for side in BOTH:
                    g.box((.092,side*.084,.028),(.047,.041,.113),STEEL_BLUE)


def tug_front(g):
    """Bullnose apron with recessed radiator, bumper and lamps."""
    rounded(g,.353,1.441,-.743,.743,.628,1.026,.144,TANGERINE,5)
    rounded(g,.412,1.411,-.714,.714,1.024,1.071,.124,COWL,5)
    with g.frame((1.472,0,0),yaw=180):
        g.box((0,0,.716),(.119,1.362,.537),COWL,.044)
        g.box((-.073,0,.384),(.247,1.598,.239),BALLAST,.041)
        g.box((-.071,0,.779),(.061,.827,.426),INK,.017)
        if not g.mid:
            return
        g.chevrons(-.201,0,.393,1.081,.167,TANGERINE,IVORY,11,.571)
        for s in BOTH:
            y=s*.536
            g.box((-.183,s*.683,.391),(.097,.181,.227),TAR,.027)
            g.cyl((-.024,y,.818),(-.106,y,.818),.117,HULL,13 if g.near else 7)
            g.cyl((-.108,y,.818),(-.136,y,.818),.092,HEADLIGHT,12 if g.near else 6,r2=.076)
            g.box((-.069,y,.608),(.046,.179,.062),AMBER.glow(.64),.013)
            if g.near:
                g.loop((-.119,y,.818),X,.098,.012,CHROME,14,4)
                for j in range(4):
                    g.sign(-.139,y+(j-1.5)*.032,.818,.006,.097,IVORY)
                g.cyl((-.218,s*.554,.368),(-.234,s*.554,.368),.02,STEEL,6)
        for j in range(9 if g.near else 4):
            z=.609+j*(.041 if g.near else .093)
            g.box((-.106,0,z),(.033,.788,.017 if g.near else .033),STEEL)
        if g.near:
            g.box((-.139,0,.771),(.052,.274,.142),HULL,.012)
            insignia(g,-.169,0,.77,.108,IVORY,BEAK)
            g.scuff(-.205,0,.417,1.036,.126,BALLAST,137,19)
    if g.mid:
        with g.frame((1.092,0,1.077),yaw=180,pitch=-90):
            insignia(g,0,0,0,.496,TANGERINE,OXIDE)
    if g.near:
        for i in BOTH:
            for j in range(6):
                y=i*(.431+j*.034)
                g.face((.671,y,1.074),(.284,0,0),(0,.018,0),HULL,Z)
            g.cyl((.563,i*.651,1.104),(1.257,i*.651,1.104),.016,STEEL,7)
            for x in (.574,1.23):
                cylinder(g,x,i*.651,1.07,1.106,.02,STEEL,8)

def tug_cab(g):
    """Open-sided electric tractor cab with a thin fibreglass sun roof."""
    g.box((-.241,0,.598),(.431,.548,.302),SASH,.023)
    cushion(g,(-.234,0,.782),(.449,.532,.132),VINYL,.084)
    with g.frame((-.464,0,1.027),pitch=8.7):
        cushion(g,ZERO,(.119,.533,.552),VINYL,.069)
    g.box((.336,0,.718),(.194,1.086,.576),COWL,.023)
    rounded(g,-.743,.498,-.743,.743,1.713,1.819,.135,COWL,4)
    for s in BOTH:
        y=s*.638
        g.box((-.564,y,1.328),(.078,.094,.838),HULL)
        g.beam((.376,y,.921),(.217,y,1.754),.082,.071,HULL)
    if not g.mid:
        return
    rounded(g,-.695,.457,-.683,.683,1.816,1.858,.113,TANGERINE,4)
    for y in BOTH:
        g.cyl((-.449,y*.291,.788),(-.429,y*.291,1.059),.017,STEEL,6)
        g.box((-.314,y*.291,1.014),(.314,.057,.063),VINYL,.017)
        g.box((-.121,y*.748,1.754),(.797,.026,.067),SASH)
    # Interior fittings are ornamental and do not implement vehicle controls.
    with g.frame((.103,-.021,1.029),pitch=-39):
        g.cyl((0,0,0),(.251,0,0),.033,TAR,9 if g.near else 5)
        g.loop(ZERO,X,.178,.018,TAR,17 if g.near else 9,5 if g.near else 3)
        if g.near:
            g.cyl((-.019,0,0),(.057,0,0),.059,IRON,9)
            for i in range(3):
                t=tau*i/3+.51
                g.cyl((0,0,0),(0,.166*cos(t),.166*sin(t)),.014,STEEL,6)
    with g.frame((.239,0,.968),pitch=-31):
        g.box(ZERO,(.116,.864,.213),BALLAST,.018)
        if g.near:
            for i in range(3):
                y=-.231+i*.184
                disc(g,-.061,y,0,.078,STEEL,12)
                disc(g,-.064,y,0,.061,INK,12)
                disc(g,-.067,y,0,.041,HEADLIGHT,8)
            for i in range(4):
                g.sign(-.062,.224+i*.043,-.014,.026,.057,TANGERINE if i==3 else IVORY)
    if g.near:
        for s in BOTH:
            g.beam((.274,s*.646,1.411),(.144,s*.824,1.49),.021,.028,STEEL)
            g.box((.143,s*.811,1.503),(.043,.124,.181),HULL,.017)
            g.sign(.118,s*.811,1.503,.101,.153,OPTIC)
            for x in (-.344,.119):
                g.box((x,s*.739,1.778),(.119,.043,.057),AMBER.glow(.341),.013)
        g.cyl((-.559,-.636,1.471),(-.559,.636,1.471),.023,IRON,6)
        g.cyl((.243,-.639,1.606),(.243,.639,1.606),.021,IRON,6)
        g.cable([(-.237,-.407,.517),(-.152,-.422,.818),(-.109,-.417,.842)],.017,STEEL,5)
        g.box((-.109,-.417,.843),(.091,.071,.061),TAR,.024)
        strip(g,(-.087,0,1.724),.451)
    cylinder(g,-.417,0,1.843,1.901,.109,BALLAST,10 if g.near else 6)
    g.cyl((-.417,0,1.899),(-.417,0,1.996),.086,CITRUS,12 if g.near else 6,r2=.074)


def tug(g):
    g.part()
    volume(g,-1.521,1.595,-.776,.776,.141,1.032)
    volume(g,-.703,.419,-.708,.708,1.686,1.879)
    volume(g,-.616,-.409,-.634,.634,1.,1.372)
    g.box((0,0,.332),(2.943,.896,.393),BALLAST,.056)
    g.box((-.068,0,.419),(.948,1.491,.126),IRON,.031)
    rounded(g,-1.439,-.541,-.763,.763,.667,1.069,.108,COWL,4)
    g.box((-1.442,0,.631),(.138,1.493,.541),TANGERINE,.021)
    g.box((-1.473,0,.317),(.116,1.456,.166),BALLAST,.016)
    g.box((-1.546,0,.324),(.188,.231,.111),BALLAST,.014)
    hook(g,(-1.688,0,.353))
    for s in BOTH:
        with mirror(g,s):
            tire(g,(-1.023,.644,.311),.327,.294,HULL)
            tire(g,(1.018,.641,.277),.294,.237,TANGERINE)
            g.box((-.073,.641,.323),(.812,.301,.122),HULL,.027)
            for x in (-1.053,1.022):
                h=.697 if x<0 else .646
                g.box((x,.628,h),(.902,.381,.097),BALLAST,.024)
                g.box((x-.441,.648,h-.13),(.044,.318,.266),SASH)
            if g.mid:
                g.box((-.048,.734,.272),(.739,.247,.067),SILICA,.017)
                g.box((-.023,.708,.465),(.743,.169,.039),SAFETY)
                if g.near:
                    for j in range(9):
                        g.box((-.37+j*.079,.8,.307),(.026,.109,.016),HULL)
                    g.cable([(-.43,.689,.47),(-.452,.782,.674),(-.477,.79,.819),
                             (-.567,.774,.944),(-.571,.655,1.226)],.019,STEEL,6)
        if g.mid:
            with g.frame((0,.767*s,0),yaw=-90*s):
                text(g,-.004,-s*.979,.913,'HL 27',.139,HULL,1.885,3.257,1.102)
                if g.near:
                    g.sign(-.006,-s*1.008,.792,.651,.036,TANGERINE)
                    for i in range(7):
                        g.box((.019,s*(.694+.083*i),.845),(.051,.031,.246),HULL)
                    g.sign(.013,s*1.293,.858,.096,.138,CITRUS)
                    for j in range(3):
                        g.scuff(-.003,s*(-1.198+j*.229),1.004,.172,.074,MUD,741+j,6)
                        g.scuff(-.057,s*(.791+j*.232),.624,.167,.051,MUD,561+j,5)
                    for x in (-1.053,1.022):
                        z=.697 if x<0 else .646
                        for k in BOTH:
                            g.cyl((-.052,s*(x+.331*k),z),(-.068,s*(x+.331*k),z),.017,STEEL,7)
        if g.mid:
            g.box((-1.519,.568*s,.732),(.057,.238,.126),BALLAST,.013)
            g.sign(-1.553,.568*s,.732,.206,.091,BRAKE)
    if g.mid:
        g.chevrons(-1.514,0,.553,1.401,.144,HULL,SAFETY,15,-.533)
        text(g,-1.515,0,.794,'SERVICE',.093,NACRE,1.753,3.338,1.071)
        g.box((-.999,0,1.078),(.701,1.221,.049),STEEL_BLUE,.014)
        if g.near:
            g.bolts(-1.521,0,.704,1.393,.285,.017)
            for i in range(11):
                g.face((-.972,(i-5)*.103,1.106),(.589,0,0),(0,.062,0),TAR,Z)
            plate(g,-1.534,.472,.303,'H-027',.297,.113)
            g.scuff(-1.517,0,.448,1.267,.079,RUST,315,14)
    tug_front(g)
    tug_cab(g)

def canvas_top(g):
    """Stitched luggage canopy over three bent metal bows."""
    n=13 if g.near else 5 if g.mid else 3
    nx=10 if g.near else 3 if g.mid else 1
    x0,x1=-1.342,1.129
    def point(u,v):
        x=x0+(x1-x0)*u
        y=v*.817
        z=1.913-.158*v*v
        if g.near:
            z+=.011*sin(v*12+u*4)*(1.-v*v)+.009*sin(u*6.28*7)*v*v-.052*sin(2*pi*u)**2
        return x,y,z
    for i in range(nx):
        for j in range(n):
            args=[(k/nx,2.*l/n-1.) for k,l in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
            pts=[point(x,y) for x,y in args]
            tex=[(x*2.85,y*.841) for x,y in args]
            normals=[unit((0,y*.371,1.)) for x,y in args]
            col=BEACH.vary(i+j,.029)
            g.poly(pts,col,Z,tex,normals)
            if g.mid:
                g.poly([sub(pts[k],(0,0,.019)) for k in (0,3,2,1)],BEACH.tint(.837),NZ)
    for s in BOTH:
        for i in range(nx):
            a=point(i/nx,s)
            b=point((i+1)/nx,s)
            depth=.143
            c=sub(b,(0,0,depth))
            d=sub(a,(0,0,depth))
            g.poly((a,b,c,d),SASH,mul(Y,s))
            if g.mid:
                g.beam(lerp(c,d,.018) if i+1==nx else c,lerp(d,c,.018) if i==0 else d,.037,.033,TANGERINE)
                if g.near:
                    for side in BOTH:
                        u=lerp(a,b,.5+side*.203)
                        v=add(u,(0,s*.004,-.066))
                        g.face(v,(.067,0,.279*(b[2]-a[2])),(0,0,.025),IVORY,mul(Y,s))
    for k in (0.,.5,1.):
        if not g.mid and k==.5:
            continue
        def at(j):
            return point(k,(2*j/n-1.)*.983)
        if g.mid:
            g.cable([sub(at(j),(0,0,.039)) for j in range(n+1)],.034,STEEL,6 if g.near else 3)
        if k!=.5:
            x=x0 if not k else x1
            q=[(x,-.806,1.553),(x,.806,1.553)]
            q.extend([point(k,1.-2*j/n) for j in range(n+1)])
            g.poly(q,BEACH,X if k else NX)
            if not k or g.near:
                with g.frame((x,0,1.691),yaw=180 if k else 0):
                    text(g,-.006,0,0,'HIGHLINE',.14,HULL,1.816,3.588,1.126,.157)
            if g.mid:
                g.box((x,0,1.568),(.074,1.588,.078),SASH)
    if g.near:
        # Keep a rain cover tightly rolled over the loading side.
        g.cyl((-1.281,.748,1.526),(1.067,.748,1.526),.087,BEACH,11)
        for i in range(4):
            x=-1.104+i*.653
            g.cyl((x-.04,.748,1.526),(x+.043,.748,1.526),.096,STRAP,10)
            g.box((x,.813,1.615),(.076,.03,.171),STRAP)
            g.box((x,.846,1.573),(.062,.04,.063),BRASS)

def folds(g):
    """A second curtain has been pushed towards the back and tied up."""
    n=25 if g.near else 9
    def point(u,v):
        x=-1.308+(.794-.197*sin(v*pi))*u+.029*sin(pi*v)
        y=-.768+.053*sin(36*u+3*v)+.011*sin(v*11+19*u)
        z=1.662-1.024*v+.029*v*sin(18*u)
        return x,y,z
    m=7 if g.near else 2
    for i,j in product(range(n),range(m)):
        args=[(k/n,l/m) for k,l in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
        pts=[point(u,v) for u,v in args]
        normals=[]
        for u,v in args:
            tangent=sub(point(u+.01,v),point(u-.01,v))
            normals.append(unit((tangent[1],-tangent[0],0)))
        mat=BEACH if j!=m-1 else TANGERINE
        g.poly(pts,mat,NY,normals=normals,tints=[.731+.279*(y+1.01) for _,y,_ in pts])
        if g.near:
            g.poly([add(q,(0,.022,0)) for q in pts],BEACH.tint(.746),Y)
    if g.near:
        g.cable([point(1.,i/m) for i in range(m+1)],.012,IVORY,5)
        g.box((-1.037,-.834,1.123),(.672,.036,.093),STRAP,.009)
        g.box((-1.072,-.855,1.123),(.116,.024,.097),BRASS,.009)


def hold_net(g,s):
    """Braided straps and inset turnbuckles run from the bed to the top rail."""
    y=s*.699
    for i in range(5):
        x=-1.292+i*.591
        g.box((x,y,.996),(.04,.031,.782),STRAP)
        if g.near:
            g.box((x,y+.018*s,.741),(.056,.026,.067),WHEEL)
            g.box((x,y+.034*s,.736),(.036,.013,.046),HULL)
        if i<4 and g.near:
            for t in BOTH:
                a=(x+.017,y,.994+.247*t)
                b=(x+.578,y,.994-.247*t)
                g.beam(a,b,.014,.028,STRAP if t>0 else LEATHER)
    g.box((-.108,y,1.344),(2.414,.051,.056),STEEL_BLUE)
    if g.near:
        g.box((-.108,y,.991),(2.401,.037,.036),STRAP)
        for i in range(4):
            x=-.995+i*.591
            g.box((x,y+.027*s,.992),(.073,.021,.063),TAN)

def cart(g):
    g.part()
    volume(g,-1.318,1.099,-.759,.759,.093,1.813)
    volume(g,1.096,1.638,-.168,.168,.188,.389)
    g.box((-.113,0,.341),(2.497,.961,.267),BALLAST,.029)
    g.box((-.104,0,.553),(2.561,1.592,.139),TANGERINE,.023)
    g.box((-.107,0,.628),(2.419,1.485,.047),STEEL_BLUE)
    # Rear pin uses the same coupling position as the tractor so several
    # baggage carts can follow it with exactly 3.4 metres between origins.
    g.box((-1.447,0,.32),(.393,.224,.117),BALLAST,.014)
    hook(g,(-1.688,0,.353))
    for s in BOTH:
        with mirror(g,s):
            for x in (-.88,.716):
                tire(g,(x,.652,.218),.236,.191,COWL)
                g.box((x,.628,.491),(.636,.323,.064),BALLAST,.018)
            g.beam((.81,.48,.359),(1.641,.037,.364),.089,.091,HULL)
            for x in (-1.313,1.103):
                g.box((x,.711,1.179),(.078,.088,1.214),HULL,.013)
                if g.near:
                    g.box((x,.714,.757),(.104,.126,.238),STEEL_BLUE,.017)
                    g.box((x,.712,1.418),(.089,.114,.211),IVORY)
            if g.mid:
                for x in (-1.291,1.083):
                    g.beam((x,.714,1.298),(x,.429,1.637),.061,.063,IVORY)
        if g.mid:
            with g.frame((-.104,s*.801,.553),yaw=-90*s):
                g.chevrons(0,0,0,1.916,.103,HULL,SAFETY,21,.544)
                for t in BOTH:
                    g.box((-.008,t*1.082,0),(.061,.199,.092),BALLAST)
                    g.sign(-.042,t*1.082,0,.162,.061,BRAKE)
        if g.mid:
            hold_net(g,s)
    if g.mid:
        g.loop((1.699,0,.369),Z,.064,.022,STEEL,14,5)
        for x in (-1.307,1.093):
            for k in range(3):
                g.box((x,0,.779+k*.192),(.057,1.456,.107),COWL,.009)
            if g.near:
                g.box((x,0,1.469),(.084,1.443,.101),TANGERINE)
        with g.frame((-1.349,0,.953)):
            g.box(ZERO,(.043,.822,.299),SASH,.023)
            text(g,-.027,0,0,'C / 08',.137,NACRE,1.98,3.546)
        if g.near:
            for s in BOTH:
                g.sign(-1.389,s*.579,.566,.231,.086,BRAKE)
                g.box((-1.339,s*.556,.529),(.098,.289,.106),INK)
                g.cyl((-.94,.774*s,.493),(-.94,.823*s,.493),.023,STEEL,7)
            plate(g,-1.395,.031,.511,'HL-08',.321,.109)
        # Each item is separate geometry, but all luggage is batched into
        # the cart mesh including the protective side net.
        case(g,(-.844,-.362,.653),88,HIDE,(.544,.789,.247))
        case(g,(-.873,-.374,.916),89,SAGE,(.481,.692,.245))
        case(g,(-.838,-.356,1.181),96,LEATHER,(.443,.672,.243))
        suitcase(g,(-1.029,.307,.653),-2,OXIDE,71)
        suitcase(g,(-.566,.296,.653),7,COBALT,37)
        suitcase(g,(-.089,-.347,.653),-8,SAGE,45)
        case(g,(.087,.328,.653),95,RED_FABRIC,(.471,.711,.278))
        case(g,(.084,.367,.946),80,HIDE,(.429,.681,.266))
        suitcase(g,(.672,.319,.653),-3,COWL,51)
        case(g,(.561,-.327,.653),90,HULL,(.474,.735,.304))
        case(g,(.54,-.342,.976),79,OXIDE,(.479,.669,.306))
        folds(g)
    else:
        g.box((-.101,0,.936),(2.238,1.287,.662),BROWN)
        g.box((-.337,0,1.312),(1.593,1.111,.213),COWL)
    canvas_top(g)
