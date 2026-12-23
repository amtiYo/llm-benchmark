"""L-4 rail light, compact P-45 module and switchable lens inserts."""
from fit_hardware import *
from pistol import pistol_light
from dmr import glass_face

LAMP={
    0:(41.714,-4.641,.461),
    1:(47.331,-4.592,.516),
    2:(30.482,-4.847,.531),
    3:(12.12,0.,-3.866),
    5:(43.263,-4.881,.614),
    6:(42.178,-5.011,.027),
    7:(48.673,-4.721,.613),
}

def bracket(g):
    # Offset shoe over the left side rail, stepped out to the battery clamp.
    profile(g,'x',[(1.031,-.716),(1.497,-1.31),(2.14,-1.31),(2.447,-.981),
                   (2.447,.984),(2.166,1.116),(1.577,1.116),(1.031,.574)],-3.537,.749,BLACK,b=.092)
    box(g,(-1.417,2.284,-.014),(4.536,.409,1.791),GUN,b=.096,r=.17,axis='y',steps=2)
    for u in (-1,1):
        box(g,(-1.479,1.917,u*.914),(4.531,.817,.511),OIL,b=.083,r=.13,axis='y',steps=2)
        for k in (0,1):
            box(g,(-2.611+k*2.517,2.089,u*.621),(.639,.713,.84),SMOKE,b=.086)
    if g.low:return
    box(g,(-1.336,1.967,1.207),(4.267,.813,.31),BLUED,b=.069,r=.167,steps=2)
    for k in range(2):
        xx=-2.73+k*2.751
        screw(g,Z,(xx,1.946,1.339),r=.344,m=STEEL,kind='torx',out=.112,angle=31*k)
    for k in range(4):
        box(g,(-2.028+k*.457,1.964,1.386),(.243,.59,.109),OIL,b=.037)
    box(g,(-1.386,1.994,-1.381),(4.11,.918,.441),BLACK,b=.073,r=.218,steps=2)
    cyl(g,'x',(-1.396,1.963,-1.449),.354,4.316,GUN,b=.059,n=18)
    screw(g,NX,(-3.594,1.962,-1.451),r=.237,m=OIL,kind='slot',out=.121,angle=-17)
    screw(g,X,(.771,1.963,-1.447),r=.28,m=GUN,kind='torx',out=.106)

def spotlight(g,pistol=False):
    if pistol:
        with g.group(at=mul(LAMP[3],-1)):
            pistol_light(g)
        if g.low:return
        # The switch and tiny indicator are visible on the near side.
        box(g,(-1.226,-1.797,.044),(3.531,.197,1.343),BLACK,b=.053,r=.221,axis='y')
        mark(g,'fitLamp',(-1.261,-1.911,.231),3.161,.49,m=WHITE.tint(.853))
        mark(g,'fitSwitch',(-1.261,-1.914,-.337),2.72,.321,m=WHITE.tint(.713))
        cyl(g,'y',(-3.92,-1.866,.197),.234,.177,BLACK,b=.043,n=16)
        cyl(g,'y',(-3.92,-1.963,.197),.126,.077,SAGE,b=.021,n=12)
        return
    bracket(g)
    if g.low:
        cyl(g,'x',(0,0,0),1.371,8.17,OIL,n=16)
        cyl(g,'x',(3.767,0,0),1.716,4.19,BLACK,n=18)
        tube(g,'x',(5.731,0,0),1.711,1.223,.873,OIL,n=18,inside=STEEL)
        glass_face(g,5.876,1.216,False,16)
        return
    # Rear overmolded pressure switch and slightly proud seal.
    cyl(g,'x',(-.57,0,0),1.317,6.977,SMOKE,b=.156,n=30)
    tube(g,'x',(-3.617,0,0),1.406,1.211,.687,OIL,b=.049,n=34)
    tube(g,'x',(-4.063,0,0),1.367,1.094,.343,DULL,b=.073,n=32,inside=SLOT)
    cyl(g,'x',(-4.146,0,0),1.013,.366,RUBBER,b=.071,n=32)
    tube(g,'x',(-4.313,0,0),.913,.771,.113,FLAT,b=.023,n=26)
    for i in range(-2,3):
        box(g,(-4.371,0,i*.243),(.111,1.171-.113*abs(i),.123),DULL,b=.047,r=.061,axis='x',steps=2)
    for j in range(12):
        with g.group(rot=(0,0,j*30.)):
            box(g,(-3.63,0,1.407),(.547,.337,.177),BLACK,b=.054,r=.119,steps=2)
    cyl(g,'x',(-4.176,-.67,.711),.26,.163,OIL,b=.039,n=16)
    cyl(g,'x',(-4.291,-.67,.711),.141,.089,SAGE,b=.027,n=14)
    # Faceted end plate and recessed, coated reflector.
    front=[(1.37,0.),(1.37,1.331),(1.51,1.434),(2.22,1.434),(2.31,1.337),
           (2.736,1.337),(3.123,1.69),(4.967,1.69),(5.031,1.61),(5.221,1.61),
           (5.316,1.716),(5.894,1.716),(6.13,1.591),(6.13,1.327),
           (6.02,1.251),(5.34,1.251),(5.11,1.093),(5.11,0.)]
    lathe(g,'x',O,front,BLACK,n=36,bands={1:STEEL,2:BLAST,4:SLOT,5:GUN,6:SMOKE,7:STEEL,
          8:SLOT,9:SALT,10:OIL,11:STEEL,12:SMOKE,13:IRON,14:BLAST,15:STEEL,16:GLASS})
    for j in range(12):
        with g.group(rot=(0,0,j*30.)):
            box(g,(4.116,0,1.697),(1.597,.443,.166),BLACK,b=.057,r=.217,steps=3)
            box(g,(5.637,0,1.707),(.437,.267,.119),SMOKE,b=.037,r=.119,steps=2)
    tube(g,'x',(5.767,0,0),1.22,1.132,.304,SALT,b=.027,n=34,inside=OIL)
    with g.group(at=O):
        glass_face(g,5.876,1.232,False,36)
    tube(g,'x',(5.886,0,0),1.19,1.083,.076,BLUE,b=.021,n=34,inside=SAGE)
    tube(g,'x',(6.023,0,0),1.276,1.201,.117,BLAST,b=.031,n=32)
    cyl(g,'x',(5.917,0,0),.371,.077,SAGE,b=.027,n=24)
    tube(g,'x',(5.949,0,0),.367,.251,.066,BLUED,b=.026,n=22)
    cyl(g,'x',(5.977,0,0),.231,.064,GOLD,b=.018,n=16)
    for i,xx in enumerate((-2.871,1.021)):
        tube(g,'x',(xx,0,0),1.453,1.231,.377,GUN,b=.061,n=30)
        for j in range(8):
            with g.group(rot=(0,0,j*45)):
                box(g,(xx,0,1.457),(.247,.527,.103),BLACK,b=.032,r=.114,steps=2)
    stencil(g,'fitLamp',-.923,1.346,3.126,.581,ang=24.,color=.854)
    stencil(g,'fitSwitch',-.931,1.346,2.847,.314,ang=-3.,color=.713)
    stencil(g,'fitCanID',-.927,1.344,3.1,.231,ang=-39.,color=.536)
    # Protected raised push-pad beside the knurling.
    box(g,(-.913,.026,1.261),(3.427,1.137,.611),OIL,b=.117,r=.31,steps=3)
    box(g,(-.914,.051,1.583),(2.886,.893,.236),RUBBER,b=.057,r=.231,steps=3)
    for k in range(7):
        x=-2.013+k*.367
        box(g,(x,.051,1.709),(.187,.673,.099),DULL,b=.037,r=.076,steps=2)
    box(g,(-2.17,.791,1.172),(.526,.193,.294),ORANGE,b=.031)

def shine(g,pistol=False):
    """Cold-white lens with a dimmer edge and tiny warm-white switch telltale."""
    bright=WHITE._replace(c=(239,248,255),rough=.17,metal=.037,glow=29.1)
    medium=bright._replace(c=(181,223,248),glow=8.31)
    rim=bright._replace(c=(87,123,136),glow=2.173)
    ready=bright._replace(c=(183,238,131),glow=1.437)
    x=4.773 if pistol else 6.031
    r=1.146 if pistol else 1.113
    surface=[(x-.056,r),(x-.016,r*.887),(x,r*.663),(x+.017,r*.311),(x+.026,.0)]
    lathe(g,'x',O,surface,bright,n=24,bands={0:rim,1:medium,2:bright,3:bright})
    if pistol:cyl(g,'y',(-3.92,-2.018,.197),.12,.063,ready,b=.017,n=12)
    else:cyl(g,'x',(-4.343,-.67,.711),.133,.054,ready,b=.016,n=12)
