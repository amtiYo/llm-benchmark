"""Entrance canopy and hotel envelope, with a circular skylight above the lane."""
from skyline import *
ROADBED=paint('635f56',.92,.01,.77,'quay')
FACADE=paint('c8c0ab',.83,.01,.67,'ivory')
LINTEL=paint('d9cfba',.81,.02,.58,'concrete')

def axiscolumn(L,p,width=64,h=424):
    with L.at(p):
        L.solid(-width*.5,width*.5,-width*.5,width*.5,0,h,CAST)
        if L.mid:
            L.box((0,0,33),(width+6,width+6,66),TILE,skip=[-3])
            L.box((0,0,h-19),(width*1.41,width*1.4,39),FACADE,skip=[3])
            if L.hi:
                for z in [8,67,h-38]:L.box((0,0,z),(width+9,width+9,8),GOLDMETAL)
                for s in (-1,1):
                    L.box((s*width*.5,0,217),(7,18,266),VENEER)
                    L.box((0,s*width*.5,217),(18,7,266),VENEER)
def elevation(g):
    for s in (-1,1):
        x=ENTRY if s>0 else -1250
        yaw=0 if s>0 else 180
        key='Entrance' if s>0 else 'PoolDoor'
        L=g.piece(key)
        G=g.piece('Glass'+key,'Pane','Glass',key)
        with L.at((x,0,0),angles=(0,0,yaw)),G.at((x,0,0),angles=(0,0,yaw)):
            L.solid(-39,11,-470,470,308,424,IVORY)
            for tag in (-1,1):
                y=tag*444
                axiscolumn(L,(0,y,0),59,314)
                a,b=sorted((tag*189,tag*417))
                glass(L,G,a,b,5,303,2,True)
                if L.mid:
                    for side in (-1,1):
                        L.box((5,y+side*25,161),(72,9,306),LEAD)
                    L.box((12,tag*189,158),(27,19,312),GOLDMETAL)
                    L.box((39,tag*211,121),(14,9,72),GOLDMETAL)
                    if L.hi:
                        L.box((7,tag*311,283),(25,242,14),DEEP)
                        L.skin((19,tag*310,211),117,54,'welcome' if s>0 else 'water',X)
                        L.pin((41,y,226),17,42,LEAD,Z,8)
                        L.pin((42,y,233),18,27,CANDLE,Z,10)
            L.box((2,0,313),(69,934,27),DEEP)
            if L.mid:
                L.box((4,0,416),(79,1054,29),TILE)
                framepanel(L,(26,0,365),399,84,ink('title' if s==1 else 'water',.31),base=PLUM,depth=21)
                framepanel(L,(-49,0,367),211,68,ink('clear',.49),-X,DEEP,4,12)
                if L.hi:
                    L.box((14,0,303),(28,378,9),CANDLE)
                    for dx in (-88,-67):L.box((dx,0,2),(7,374,4),GOLDMETAL)
            if s==1:
                for side in (-1,1):
                    L.solid(-299,0,side*436,side*465,0,424,BRICK)
                    if L.mid:L.box((-132,side*469,163),(229,18,279),VENEER)
        for t in (-1,1):
            wing=label(s*t)
            part=('Garden' if s<0 else 'Bay')+wing
            x0=1267 if s>0 else -1250
            yc=s*t*1185
            L=g.piece(part)
            G=g.piece('Glass'+part,'Pane','Glass',part)
            with L.at((x0,yc,0),angles=(0,0,yaw)),G.at((x0,yc,0),angles=(0,0,yaw)):
                L.solid(-21,25,-715,715,0,74,LINTEL)
                L.solid(-25,26,-715,715,326,424,IVORY)
                for y0 in [-689,0,689]:
                    axiscolumn(L,(0,y0,74),62,252)
                for j,(a,b) in enumerate([(-658,-31),(31,658)]):
                    glass(L,G,a,b,74,326,4,True,broken=(s<0 and t<0 and j==1))
                    if L.mid:
                        L.box((27,(a+b)*.5,73),(41,b-a,13),VENEER)
                        L.box((25,(a+b)*.5,325),(42,b-a,17),ALLOY)
                        if L.hi:
                            if s==1:
                                curtain(L,-37,a+13,a+154,79,319)
                                if j==0:curtain(L,-41,b-188,b-11,79,319,TOWEL)
                            else:
                                L.box((42,(a+b)*.5,311),(92,b-a,19),VENEER)
                                L.box((67,(a+b)*.5,293),(52,b-a,19),PLUM)
                if L.mid:
                    for y in [-680,0,680]:L.box((37,y,215),(24,38,413),CLAY)
                    L.box((33,0,399),(39,1432,25),TILE)
                    if L.hi:
                        for y in range(-626,663,93):
                            L.box((39,y,366),(34,31,42),ALLOY)
                            L.box((55,y,366),(9,18,44),MICA)
                if s<0 and t==1:
                    if L.mid:framepanel(L,(62,0,369),372,79,'buffet',depth=39)
            # Window returns tie into the short service wings beside the drums.
            with L.at((0,1883*s*t,0),angles=(0,0,yaw)):
                L.solid(839,1251,-17,17,0,424,BRICK)
                if L.mid:
                    for xx in (900,1016,1132):
                        L.box((xx,t*22,204),(29,38,369),IVORY)
            if s>0:g.link(part,'Floor1'+('A' if t<0 else 'C'))
    L=g.piece('Columns')
    for x in (-724,736):
        for y in [-1575,-489,408,1615]:axiscolumn(L,(x,y,0),68)
    L=g.piece('Truss','Roof',parent='Columns')
    for y in [-1575,-489,408,1615]:
        L.solid(-1250,1263,y-34,y+34,372,424,IVORY)
        if L.mid:
            L.box((0,y,368),(1991,34,11),VENEER)
            if L.hi:
                for j in range(9):
                    x=-819+208*j
                    L.disc((x,y,361),10,GOLDMETAL,-Z,8,up=X)
                    L.disc((x,y,360.5),7,CANDLE,-Z,8,up=X)
    g.link('Columns','Floor1B')

def cap(angles,a,b,x0,z,sharp):
    # The rounded shoulders of a superellipse keep the through lane open.
    c=np.cos(angles);s=np.sin(angles)
    return xyz(x0+a*curve(c,sharp),b*curve(s,sharp),z)
def drive(g):
    D=g.piece('Drive','Deck')
    D.tile((1560,1970,-1410,1410),0,59,FLOOR,tile=482)
    D.tile((1970,3083,-1410,1410),0,62,ROADBED,tile=751)
    D.tile((3083,3520,-1410,1410),0,57,QUAY,tile=493)
    if D.mid:
        for x in (2007,3045):
            D.box((x,0,.61),(12,2819,.91),WHEAT)
        for i in range(-5,6):
            D.box((2528,257*i,.66),(13,107,.71),PALE)
        D.skin((1693,0,1.3),418,154,'title',Z,-X)
        if D.hi:
            for x in (1956,3099):
                D.box((x,0,.47),(19,2818,1.21),MID)
                for y in range(-1385,1401,26):D.skin((x,y,1.29),14,14,DARK,Z,Y)
    L=g.piece('Porte','Wall')
    for x in (1848,3206):
        for s in (-1,1):
            with L.at((x,s*664,0)):
                L.collider((0,0,212),(97,123,424))
                # Tapered splayed V supports, clad in thin strips of tile.
                for side in (-1,1):
                    z=v([0,47,334,432])
                    width=v([39,36,22,32])
                    mid=side*v([9,22,149,197])
                    shaft=v([36,32,31,48])
                    ribs=[xyz(shaft,mid-width,z),xyz(shaft,mid+width,z),xyz(-shaft,mid+width,z),xyz(-shaft,mid-width,z)]
                    for j in range(4):
                        L.grid(np.stack([ribs[j],ribs[(j+1)%4]],axis=1),[TILE,IVORY,BRICK,IVORY][j])
                    if L.mid:
                        L.beam((32,side*21,57),(36,side*198,423),17,9,GOLDMETAL,normal=X)
                        if L.hi:L.beam((-35,side*21,57),(-36,side*198,423),13,10,COPPER,normal=X)
                L.box((0,0,21),(101,141,42),CAST,L.pick(3,0,0))
                if L.mid:
                    L.box((0,0,47),(86,138,13),TARNISH)
                    L.box((0,0,218),(86,216,16),IVORY)
                    L.box((0,0,208),(62,173,9),CANDLE)
                    if L.hi:
                        for y in (-49,49):L.pin((0,y,238),4,202,ALLOY,Z,7)
                        L.box((0,0,237),(74,135,31),DARK)
                        L.skin((38,0,237),123,27,'rope')
            if x>2500:g.light('Porte',(x-83,s*664,209),484,True)
    R=g.piece('Oculus','Roof',parent='Porte')
    n=R.pick(57,25,17)
    a=np.linspace(0,tau,n)
    P=cap(a,1031,1299,2481,452,.59)
    Q=cap(a,347,491,2481,452,1)
    # A true oval oculus looks straight down from the terrace to the lane.
    for j in [0,1]:
        P0=P+Z*(-28+66*j)
        Q0=Q+Z*(-28+66*j)
        N=np.broadcast_to(Z*(2*j-1),(2,n,3))
        R.grid([P0,Q0],CAST if j else WHITE,N=N,wrap=True)
    R.grid([P-Z*28,P+Z*38],IVORY,wrap=True)
    R.grid([Q+Z*38,Q-Z*28],TILE,wrap=True)
    R.hit(1455,2145,-992,992,424,490)
    R.hit(2818,3511,-942,942,424,490)
    for s in (-1,1):
        R.hit(1771,3195,s*501,s*1233,424,490)
        R.hit(2143,2819,s*425,s*501,424,490)
    if R.mid:
        inward=unit(v([2481,0,452])-P)
        for z,h,m in [(17,19,TILE),(-17,11,GOLDMETAL)]:
            R.stripbox(P+Z*z-inward*6,Z*h,inward*7,m,caps=False)
        R.stripbox(Q-Z*22,Z*13,unit(Q-[2481,0,452])*27,GOLDMETAL,caps=False)
        M=cap(a,1014,1277,2481,418,.59)
        R.pipe(M,4,CANDLE,R.pick(6,4,3),closed=True)
        if R.hi:
            for i in range(0,n-1,2):
                start=Q[i]-Z*29
                end=P[i]-Z*29
                R.beam(start,end,16,16,VENEER)
                R.beam(blend(start,end,.19)-Z*9,blend(start,end,.83)-Z*9,8,7,CANDLE)
            for j in range(2):
                path=cap(a,411+173*j,579+203*j,2481,416,.82)
                R.pipe(path,6.6,LEAD,4,closed=True)
        R.box((3488,0,454),(78,797,101),DEEP)
        R.skin((3528,0,454),747,88,ink('title',.31))
    L=g.piece('Marquee','Roof',parent='Entrance')
    L.solid(1180,1734,-736,736,409,438,IVORY)
    L.box((1621,0,395),(298,1390,31),VENEER)
    if L.mid:
        L.box((1680,0,372),(43,1182,21),COAST)
        L.box((1680,0,358),(21,1083,7),CANDLE)
        if L.hi:
            for y in range(-636,667,61):L.box((1684,y,390),(164,23,19),ALLOY)
    # Traces of the evacuation queue are kept off the through lane.
    A=g.piece('Dropoff','Fittings','Equipment')
    for x,yaw,y in [(3183,-114,-1111),(3252,41,992),(1727,12,1006)]:
        with A.at((x,y,0),angles=(0,0,yaw)):
            A.collider((0,0,43),(156,81,86))
            A.box((0,0,45),(153,79,81),VENEER)
            if A.mid:
                for z in [12,74]:A.box((0,0,z),(157,81,14),TRAVEL)
                A.skin((0,-42,45),109,39,'crate',-Y)
                if A.hi:luggage(A,(12,0,87),7,COAST,False,False)
    for s in (-1,1):
        A.collider((1884,s*297,42),(36,36,84))
        A.pin((1884,s*297,0),17,83,MID,Z,A.pick(12,6,4))
        if A.mid:
            A.pin((1884,s*297,64),18,8,GOLDMETAL,Z,9)
            A.pin((1884,s*297,82),13,7,CANDLE,Z,9)
