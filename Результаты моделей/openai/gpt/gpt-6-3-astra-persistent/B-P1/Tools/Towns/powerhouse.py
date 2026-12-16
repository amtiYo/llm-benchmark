"""Solfatara turbine shed. Masonry shells are separate from the active machinery."""
from volta import *
from catwalk import decks
from sawmill import roof,WIDTH,EAVE,GLARE,GREY
from alternator import train

RUST_RED=plaster('9e4f37')
IVORY_DUST=plaster('d7cfaf')
TURQUOISE=plaster('39676a')
STAINED=plaster('9b927f')
STONE=plaster('afab94')
INDIGO=aged('103f4a')
IRON_GLASS=Mat('4f7e82',.212,.499,.061,5)
SLATE_GLASS=Mat('20444d',.203,.488,.018,5)
SIDING=aged('a7aaa0')
BAY_POST=aged('2d4b52')


def iron_post(g,y,h,seed):
    """I-section steel in front of one of the block walls."""
    mid=h*.5+.147
    g.box((-.071,y,mid),(.371,.236,h+.103),BAY_POST)
    if not g.near:return
    g.box((-.239,y,mid),(.076,.384,h+.067),STEAM)
    g.box((.168,y,mid),(.09,.289,h+.076),CAST)
    g.box((-.092,y,.713),(.489,.41,1.119),BLISTER,.033)
    for z,col in ((1.821,MARKER),(2.236,WORN),(2.531,MARKER)):
        g.box((-.281,y,z),(.028,.356,.194),col)
    for i in range(8):
        u=y+(noise(i,seed,92)-.5)*.274
        z=h*(i+.117+noise(i,seed,74)*.657)/9
        g.ink(-.289,[(u-.014,z),(u+.013,z+.094),(u+.011,z-.184)],TARNISH)


def panes(g,a,b,z0,z1,seed,upper=False,openable=False):
    """Clerestory glazing in broad open frames. Leave whole panels missing
    where the shell has weathered, including their corresponding solids.
    """
    h=z1-z0
    y=(a+b)*.5
    width=b-a
    if not g.mid:
        g.box((0.,y,(z0+z1)*.5),(.123,width-.102,h),IRON_GLASS)
        return
    for z in (z0,z1):
        g.box((-.037,y,z),(.326,width-.017,.216),BAY_POST)
    count=max(1,round(width/1.696))
    pitch=width/count
    intervals=[]
    for i in range(count):
        u=a+i*pitch
        v=u+pitch
        if g.near:
            g.box((-.069,u+.016,(z0+z1)*.5),(.199,.084,h-.127),STEAM,skip=(Y,Z,NZ))
        missing=(i==1 or i==count-2) and count>3 and openable
        if missing:continue
        if intervals and math.isclose(intervals[-1][-1],u):intervals[-1][-1]=v
        else:intervals.append([u,v])
        if g.near:
            g.box((-.041,(u+v)*.5,z0+.591*h),(.122,pitch-.044,.071),SHEET_GLASS,skip=(Y,NY))
        for j in range(2 if g.near else 1):
            lo=z0+j*.591*h
            hi=z0+.591*h if not j and g.near else z1
            color=(GLARE if upper else GREY) if (seed+i+j)%3 else (IRON_GLASS if upper else SLATE_GLASS)
            col=color.vary(seed+i*11+j,.178)
            g.sign(-.057,(u+v)*.5,(lo+hi)*.5,pitch,hi-lo,col)
            g.face((.034,(u+v)*.5,(lo+hi)*.5),(0.,pitch,0.),(0.,0.,hi-lo),IRON_GLASS.glow(.2),X)
            if g.near and j==1 and (seed+i)%3==1:
                g.ink(-.064,[(u+.118,lo+.122),(u+.176,lo+.122),(u+.651,hi-.128),(u+.539,hi-.128)],
                      GLARE.tint(1.121))
    for u,v in intervals:volume(g,-.093,.079,u,v,z0,z1)
    if g.near:
        g.box((-.036,b-.017,(z0+z1)*.5),(.194,.094,h-.116),STEAM,skip=(Z,NZ))

SHEET_GLASS=aged('5e807d')


def masonry(g,a,b,z0,z1,seed):
    col=(IVORY_DUST,STONE,IVORY_DUST,STAINED)[seed%4]
    width=b-a
    y=(a+b)*.5
    h=z1-z0
    g.box((0.,y,(z0+z1)*.5),(.317,width,h),col,grid=2.037 if g.near else 0.,solid=True)
    if not g.mid:return
    g.sign(-.163,y,z0+.371,width,.707,RUST_RED)
    g.face((.163,y,z0+.337),(0,width,0),(0,0,.643),TURQUOISE,X)
    if not g.near:return
    for height in (.224,.494):
        g.sign(-.166,y,z0+height,width,.019,BLISTER)
    # Uneven chipped paint at ground level and below the projecting sills.
    for j in range(11):
        v=y+(width-.284)*((j+.252+.49*noise(j,seed,378))/11-.5)
        g.ink(-.173,[(v-.037,z0+.717),(v+.028,z0+.737),(v+.031,z0+.634)],BLISTER)
    for i in range(9):
        u=y+(width-.457)*(noise(i,seed,3)-.5)
        h=.073+.423*noise(i,seed,31)
        w=.027+.113*noise(i,seed)
        g.ink(-.168-.00054*i,[(u-w,z1-.018),(u+w,z1-.018),(u+.033,z1-h-.017),(u-.02,z1-h-.251)],STAINED)
    for i in range(1,max(1,round(h/.312))):
        z=z0+.307*i
        if z>z0+.776:
            g.sign(-.164,y,z,width,.014,STAINED)


def lower_panel(g,a,b,seed,window):
    if window and b-a>2.771:
        masonry(g,a,b,FLOOR,1.478,seed)
        panes(g,a,b,1.512,4.876,seed,False,seed%2==0)
        g.box((0.,(a+b)*.5,5.234),(.353,b-a,.627),SIDING,solid=True)
        for z in (1.497,4.831):
            g.box((-.063,(a+b)*.5,z),(.389,b-a-.096,.164),SALTWHITE)
    else:
        masonry(g,a,b,FLOOR,5.533,seed)
        if g.near and b-a>2.013:
            y=(a+b)*.5
            w=min(2.41,b-a-.711)
            g.box((-.173,y,3.669),(.111,w,1.147),DUSK)
            for i in range(8):
                g.box((-.224,y,3.167+.138*i),(.141,w-.094,.081),
                      CAST if i%2 else STEAM,skip=(X,Y,NY))
            g.sign(-.162,y,1.229,b-a,.158,RUST_RED)


def portal(g,y,w,h,primary=False,serial=0):
    """Shutter lifted partway, dark iron tracks and bright yellow threshold."""
    for side in BOTH:
        u=y+side*(w*.5-.093)
        g.box((-.084,u,(FLOOR+h)*.5),(.406,.228,h-FLOOR+.028),BOILER,solid=True)
        if g.mid:
            g.box((-.278,u,1.41),(.073,.193,2.411),BRINE)
            if g.near:
                for k in range(4):
                    g.sign(-.318,u,.586+.482*k,.184,.198,DUSK)
                g.box((-.244,u,h-.231),(.083,.247,.577),CAST)
    top=5.587
    if h<top-.062:
        g.box((.036,y,(top+h)*.5),(.159,w-.241,top-h),STEAM,solid=True)
        if g.near:
            n=max(1,int((top-h)/.176))
            for i in range(n):
                g.box((-.061,y,h+.085+i*.176),(.056,w-.286,.039),DUSK,skip=(X,Y,NY))
            g.box((.033,y,h+.033),(.223,w-.177,.111),DUSK)
            g.chevrons(-.104,y,h+.137,w-.343,.158,MARKER,SALTWHITE,24,.551)
    if primary:
        g.box((-.082,y,5.572),(.512,w+.396,.211),SALTWHITE)
        if g.near:
            strip(g,(.042,y,h-.051),w*.551,TUBE)
            g.box((-.312,y,h+.581),(.071,2.382,.458),BOILER)
            work_badge(g,-.352,y-.841,h+.586,.414)
            text(g,-.353,y+.124,h+.59,'BAY 0'+str(serial+1),.213,WHITE,2.135,3.861)
    if g.near and not primary:
        g.box((-.056,y,h+.368),(.206,w-.261,.591),INDIGO)
        text(g,-.165,y,h+.382,'SERVICE',.311,IVORY,2.041,3.29)


def signboard(g,rear):
    """A two-colour enamel sign with aged painted lettering, lean sun hood
    and scratched brackets standing away from the ribbed metal facade."""
    y=-.477 if not rear else .477
    z=7.113
    col=BOILER if not rear else DUSK
    w=15.256 if not rear else 13.134
    g.box((-.284,y,z),(.128,w,2.37),col)
    if g.mid:
        text(g,-.354,y+.834,z+.257,'SOLFATARA' if not rear else 'TURBINE',1.096,
             SALTWHITE,2.011,3.569,1.108)
        work_badge(g,-.356,y-w*.5+1.314,z+.13,1.518,MARKER,NACRE)
    if not g.near:return
    g.box((-.378,y,8.263),(.242,w+.09,.123),WORN)
    g.sign(-.354,y,z-.997,w-.061,.127,MARKER)
    text(g,-.359,y+.851,z-.662,'GEOTHERMAL   07',.29,IVORY,1.768,4.271,1.123)
    for s in BOTH:
        for i in range(4):
            g.sign(-.36,y+(w*.5-.694)*s,z-.733+.064*i,.614,.029,MARKER)
        g.box((-.297,y+s*(w*.5-.086),z),(.184,.164,2.251),BRINE)
    for i in range(24):
        u=y+(w-.816)*((i+.27+.46*noise(i,11 if rear else 4))/24.-.5)
        h=.017+.074*noise(i,93)
        g.sign(-.362,u,z-1.071,.058+.097*noise(i,72),h,TARNISH)


def fascia(g,a,b,seed,side):
    y=(a+b)*.5
    w=b-a
    col=STEAM if not side else BOILER
    g.box((0.,y,7.043),(.364,w,2.976),col,solid=True)
    if not g.mid:return
    for z,c in ((5.723,LAMINA),(8.343,SALTWHITE)):
        g.box((-.066,y,z),(.292,w-.086,.142),c)
    if not g.near:return
    n=max(1,round(w/.283))
    for j in range(n):
        yy=a+(j+.5)*w/n
        g.sign(-.186,yy,7.021,.067,2.682,col.tint(.69))
        g.sign(-.187,yy+.044,7.024,.019,2.681,col.tint(1.233))
        if (j+seed)%7==0:
            g.sign(-.188,yy-.024,7.473,.037,1.166,CORROSION)
    for j in range(max(1,round(w/1.251))):
        yy=y+(w-.716)*(noise(j,seed,441)-.5)
        for q in range(4):
            u=yy+.137*(q-1.5)
            v=7.652+.728*(noise(q,j,seed)-.5)
            g.ink(-.191-.00062*j,[(u-.014,v),(u+.031,v+.113),(u+.031,v-.124)],TARNISH)


def highlights(g,a,b,seed):
    y=(a+b)*.5
    w=b-a
    panes(g,a,b,8.636,11.632,seed,True,seed%2==0)
    g.box((0.,y,12.056),(.408,w,.937),SIDING,solid=True)
    if g.near:
        g.sign(-.21,y,12.117,w,.369,RUST_RED)
        count=max(2,round(w/.77))
        for i in range(count):
            u=a+w*(i+.321+noise(i,seed,76)*.337)/count
            if noise(i,seed,183)<.341:continue
            h=.128+.467*noise(i,seed,441)
            w0=.013+.074*noise(i,seed,168)
            g.ink(-.214,[(u-w0,12.373),(u+w0,12.373),
                         (u+.024*w0,12.373-h),(u-.013,12.37-h)],STAINED)
        g.box((-.164,y,12.489),(.173,w-.056,.169),CAST)


def facade(g,rear=False):
    g.part('rear' if rear else 'front','wall')
    with g.frame((10.556 if rear else -10.556,0.,0.),yaw=180 if rear else 0.):
        # Main drive-through and the separate inspection door on the generator side.
        y=10.947 if rear else -10.947
        bounds=[-WIDTH+.139,-2.748,2.748,WIDTH-.139]
        points=sorted(bounds+[y-1.683,y+1.683])
        for i,(a,b) in enumerate(zip(points,points[1:])):
            u=(a+b)*.5
            if abs(u-y)<.125:portal(g,u,b-a,3.293)
            elif abs(u)<.145:portal(g,0.,b-a,4.981,True,int(rear))
            else:lower_panel(g,a,b,3*i+int(rear),i in (2,4) or b-a>4.221)
        fascia(g,points[0],points[-1],31+int(rear),False)
        signboard(g,rear)
        weathering(g,rear)
        for i in range(4):
            lo=(i-2)*7.047
            hi=lo+7.047
            highlights(g,lo,hi,i+13*int(rear))
        for i,u in enumerate((-13.857,-7.134,-2.811,2.811,7.134,13.857)):
            iron_post(g,u,12.239,i+int(rear)*5)
        if g.near:
            for s in BOTH:
                v=s*8.789
                g.box((-.237,v,7.128),(.094,1.417,1.497),RUST_RED)
                text(g,-.295,v,7.144,'07',.744,SALTWHITE,2.121,3.619)
                g.box((-.268,v,6.212),(.136,1.673,.241),DUSK)
                strip(g,(-.269,v,6.14),1.344,PILOT)


def flank(g,east=False):
    g.part('east' if east else 'west','wall')
    with g.frame((0.,14.081 if east else -14.081,0.),yaw=-90 if east else 90):
        w=2.415 if east else 2.934
        for sign in BOTH:
            y=sign*.5*(w+10.313)
            a,b=sorted((sign*w,sign*10.311))
            # The wall openings line up with the street entrance and the bridge.
            lower_panel(g,a,b,9+int(east)*3+sign,True)
            highlights(g,a,b,16+int(east)*4+sign)
            for u in (w+.069,6.731,10.147):iron_post(g,sign*u,12.223,9+sign+int(u))
            if g.mid:
                work_badge(g,-.279,y,7.171,1.26)
                text(g,-.287,y,6.119,'VAPOR',.27,IVORY,1.748,3.794)
        portal(g,0.,w*2,4.516,True,2+int(east))
        fascia(g,-10.316,10.316,466+int(east),True)
        if east:
            for s in BOTH:
                g.box((-.079,s*2.293,10.519),(.378,.221,3.986),BOILER,solid=True)
                if g.mid:
                    g.box((-.243,s*2.293,9.42),(.097,.234,1.489),BRINE)
            g.box((-.034,0.,12.233),(.44,w*2,.642),STEAM,solid=True)
            if g.near:
                g.chevrons(-.259,0.,12.017,4.472,.158,BRINE,IVORY,27,.68)
                strip(g,(-.042,0.,11.891),2.831,TUBE)
        else:
            highlights(g,-w,w,7)
            if g.mid:
                g.box((-.219,0.,7.193),(.111,7.219,1.623),DUSK)
                text(g,-.281,0.,7.25,'THE WORKS',.697,IVORY,2.145,3.871)
                g.sign(-.286,0.,6.613,6.994,.119,BRINE)


def dynamo(g):
    decks(g)
    roof(g)
    facade(g,False)
    facade(g,True)
    flank(g,False)
    flank(g,True)
    train(g)


def weathering(g,rear):
    """Gutter drains, sun-faded ceramic isolates and the old fascia feed."""
    if not g.near:return
    for side in BOTH:
        y=(13.29 if side>0 else 8.104)*side
        x=-.347
        z=.431 if not rear else 1.718
        g.cyl((x,y,z),(x,y,12.493),.116,INSULATION if side>0 else CORROSION,8)
        for i in range(4):
            h=1.936+3.073*i
            g.box((-.192,y,h),(.372,.149,.171),DUSK)
            g.cyl((x,y,h-.074),(x,y,h+.074),.137,CAST,6)
            g.cyl((x,y,h+.104),(x,y,h+.162),.121,BRINE,6,caps=False)
        if not rear:
            g.box((-.266,y,.386),(.421,.418,.474),BLISTER,.071)
        g.box((-.293,y,12.38),(.311,.58,.312),DUSK)
    for j in range(2):
        u=(10.943 if rear else -10.943)
        z=5.164+j*.251
        g.sag((-.282,u-2.67,z),(-.301,u+2.671,z+.418),.029 if j else .038,
              RUBBER,.329+.261*j,10,5)
        for s in BOTH:
            y=u+s*2.67
            g.cyl((-.092,y,z+.21+s*.208),(-.378,y,z+.21+s*.208),.083,CAST,6,caps=False)
            g.cyl((-.301,y,z+.21+s*.208),(-.349,y,z+.21+s*.208),.117,BONE_GUTTER,6)

BONE_GUTTER=aged('b8ad96')
