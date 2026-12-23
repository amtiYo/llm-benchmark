"""Surface recordings backed by the common heel, shank and moving load."""
from stage import *

# Each in-point includes roughly 4 ms of leading air.
GRASS=(.1014,.8020,1.4938,2.2738,3.0547,3.7941)
EARTH=(.2713,.8819,1.5007,2.1151,4.7652,6.1084)
LOOSE=(3.452,5.4512,12.9312,17.1194,18.770,20.5602)
HARD=(.0959,.6933,1.2557,1.8078,2.3967,3.0141)
GRIT=(.0978,.8566,1.5602,2.2316)
CRUSH=(32.178,32.797,33.388,34.002,34.616,35.224)
PLANK=(.0987,.5343,.9341,1.3987,1.8242,2.2603)
PLATFORM=(1.5058,3.0083,4.5295,6.0241,7.4854,9.0068)
DECK=(2.1421,2.7165,3.2786,4.6762,5.8692,6.5479)
ASPHALT=(.3265,3.2982,5.0866,5.9626,7.5411,7.8756)
STEEL=(.6078,1.1145,1.6190,2.1973,3.7701,4.9971)
SAND=(149.431,150.244,152.151,155.247,157.248,160.010)
WET=(.7387,1.2872,2.4012,2.9378,3.5578,4.5601)
DROP=(22.821,24.073,24.766,59.219,106.335,107.789)
SURFACES=('Soil','Hard','Stone','Wood','Metal','Sand','Water')
TIMES=(.315,.286,.368,.326,.403,.336,.474)
LEVEL=(-16.6,-15.7,-16.2,-16.0,-16.2,-16.8,-16.9)
ECHO=(-24.,-16.4,-20.,-17.5,-17.2,-24.,-22.)
WEIGHT=(-7.4,-8.7,-9.6,-12.1,-12.8,-7.2,-14.5)

def boot(r,f=129.,hard=1.,step=1.,weight=1.):
    """The heel compresses, sole takes load and forefoot makes contact.
    Low pressure is followed by offset midrange detail from the tread.
    """
    s=r.uniform(.944,1.054)*step
    x=blank(.174)
    a=r.uniform(.0018,.0058)
    layer(x,a+.0019,mass(r,f*s,.159,weight*r.uniform(1.02,1.32)),-7.,20.)
    layer(x,a,dull(r,272.*s,.0096*weight,.38*hard),-9.)
    layer(x,a+.002,dull(r,493.*s,.0057*weight,.49),-17.+db(hard))
    layer(x,a+r.uniform(.025,.046),dull(r,179.*s,.0134,.21),r.uniform(-16.9,-12.4))
    toe=r.uniform(.041,.078)/step
    layer(x,toe,dull(r,278.*s,.0067,.42),r.uniform(-17.4,-12.4))
    layer(x,toe+.0041,dull(r,314.*s,.0051,.27),r.uniform(-23.3,-17.1))
    return fade(x,.001,.038)

def crust(r,secs,tone=1.,density=57):
    """Tiny displacements of the ground cover, including the sole release."""
    s=r.uniform(.925,1.062)*tone
    x=blank(secs)
    p=stipple(r,secs,density,(1120.*s,10360.*s),.0025/s)
    layer(x,0.,p,-6.)
    layer(x,.004,stipple(r,secs*.73,density//2,(417.*s,2813.*s),.0032),-7.)
    amt=r.integers(8,20)
    for k in range(amt):
        t=r.exponential(.043)
        pitch=r.uniform(567.,1976.)*s
        y=modes(r,.028,[pitch,pitch*1.73,pitch*2.83],r.uniform(.0014,.0033))
        level=r.uniform(-19.,-13.)-42.*t
        layer(x,t,y,level,4.)
    return fade(x,.0009,.056)

def dust(r,secs,factor=.82):
    # Pressure, rotation, release. Small irregular grains make the motion legible at quiet levels.
    t=clock(secs)
    roll=grain(r,secs,382.*factor,1500.*factor,1)+.52*grain(r,secs,1650.*factor,6580.*factor,2)
    roll*=drift(r,secs,132.,3.2)*drift(r,secs,36.,2.15)
    roll*=ease(t,0.,r.uniform(.004,.015))*np.exp(-t/r.uniform(.027,.051))
    return fade(roll,.001,.039)

def foot(surface,k):
    idx=SURFACES.index(surface)
    key='FStep'+surface+str(k)
    r=random(key)
    seconds=TIMES[idx]
    x=blank(seconds)
    # Alternate slightly between the two boots without changing the walking cadence.
    s=(.991 if k%2 else 1.014)*r.uniform(.964,1.037)
    hard=(.68,1.27,1.05,1.,1.16,.65,.76)[idx]
    f=(131.,143.,138.,119.,124.,118.,107.)[idx]
    layer(x,.0,boot(r,f,hard,s,1./hard**.32),WEIGHT[idx])
    if surface=='Soil':
        y=track('earth',EARTH[k],.242,s,96.,13200.)
        y=eq(y,(171.,-3.,.81),(409.,1.7,.74),(3770.,-.8,.84))
        layer(x,.0,y,-6.8)
        y=track('grass',GRASS[k],.237,s*.966,76.,15200.)
        y=eq(y,(190.,-1.6,.89),(1180.,3.4,.84),(5270.,1.5,.74))
        layer(x,r.uniform(.004,.013),y,-9.1)
        layer(x,.009,crust(r,.196,1.14,66),r.uniform(-17.4,-13.7))
        y=track('pebble',CRUSH[(k+3)%6]+.044,.169,s*1.194,817.,12900.,.011,.052)
        layer(x,r.uniform(.052,.098),y,-17.)
        layer(x,.043,dust(r,.154,1.05),-20.)
    elif surface=='Hard':
        # The recorded strike has a harder, upper-midrange click. Support it with
        # an offset sole slap and the short rubber pivot after weight transfer.
        y=track('stone',HARD[k],.182,s*.923,106.,12400.,.0028,.063)
        layer(x,r.uniform(.004,.012),eq(y,(319.,-2.9,.76),(1740.,1.4,.69),(4880.,1.3,.79)),-9.)
        y=track('asphalt',ASPHALT[k],.208,s*1.037,84.,10200.,.003,.094)
        layer(x,.0,eq(y,(231.,-.6,.77),(6630.,-3.4,.65)),-7.2)
        layer(x,r.uniform(.022,.048),track('plank',PLANK[(k+2)%6],.101,s*1.112,370.,9200.,.002),-16.2)
        layer(x,.004,crust(r,.114,1.07,42),r.uniform(-19.1,-16.8))
        y=track('earth',LOOSE[k]+.017,.175,s*1.17,328.,11300.,.014,.058)
        layer(x,r.uniform(.042,.075),y,r.uniform(-15.3,-13.1))
        layer(x,.019,dust(r,.171,1.1),-17.5)
        y=track('pebble',CRUSH[(k+2)%6]+.031,.19,1.12*s,234.,10300.,.016,.055)
        layer(x,r.uniform(.026,.058),y,-11.8)
    elif surface=='Stone':
        y=track('grit',GRIT[k%4],.268,s*(.949 if k<4 else 1.123),121.,15300.)
        layer(x,.0,y,-7.5 if k<4 else -10.7)
        y=track('pebble',CRUSH[k],.268,s*1.16,90.,15100.)
        layer(x,.001,y,-8.7 if k<4 else -5.9)
        layer(x,r.uniform(.005,.021),track('stone',HARD[k],.182,s*.867,128.,12100.),-11.1)
        layer(x,.039,crust(r,.286,.933,83),-15.6)
        layer(x,.067,dust(r,.177,.9),-17.5)
        for n in range(r.integers(3,8)):
            at=r.uniform(.103,.263)
            h=r.uniform(1200.,2410.)
            chip=modes(r,.034,[h,h*1.52,h*2.69],r.uniform(.0018,.0044))
            layer(x,at,chip,r.uniform(-27.,-20.)-43.*at,4.)
    elif surface=='Wood':
        y=track('plank',PLANK[k],.239,s*.956,78.,15200.)
        layer(x,.0,eq(y,(258.,-1.8,.88),(1670.,1.4,.74),(5200.,2.,.69)),-6.)
        layer(x,.0024,track('stone',HARD[k],.187,s*1.096,440.,12700.),-13.)
        layer(x,.013,track('earth',LOOSE[k],.169,s*1.087,628.,12400.),-15.1)
        # Flexural response of a board. Broader resonances for the planks sitting
        # on joists, smaller ones for the upper fibers against the sole.
        y=modes(r,.249,[(147.,-.1,1.),(382.,-1.6,.58),(754.,-5.,.53),(1276.,-7.6,.32)],.038,.052,.00079)
        layer(x,.0031,y,-14.)
        layer(x,.037,dust(r,.129,.92),-19.)
    elif surface=='Metal':
        y=track('steel',STEEL[k],.314,s*.906,153.,15300.)
        y=eq(y,(637.*s*.906,-3.3,1.81),(2710.,3.7,.74))
        layer(x,.016,y,-13.9)
        y=track('deck',DECK[k],.373,s*.965,92.,10300.,.003,.121)
        layer(x,.003,y,-10.3)
        y=track('platform',PLATFORM[k],.356,s*1.018,93.,13600.,.002,.127)
        y=eq(y,(83.,-3.8,.73),(741.,1.8,.89))
        layer(x,.0012,y,-6.2)
        z=(3.377,3.935,4.634,5.217,5.873,7.777)[k]
        y=track('stair',z,.246,s*.984,96.,8970.,.005,.117)
        layer(x,.001,y,-13.)
        layer(x,.009,track('stone',HARD[k],.172,s*.917,114.,14200.),-12.4)
        y=track('earth',LOOSE[k]+.031,.176,s*1.13,517.,12400.,.015,.071)
        layer(x,r.uniform(.048,.080),y,-15.4)
        y=track('pebble',CRUSH[(k+1)%6]+.056,.18,1.176*s,367.,10300.,.021,.067)
        layer(x,r.uniform(.031,.063),y,-15.2)
        layer(x,.003,plate(r,r.uniform(132.,154.),.079,.356),-18.5)
        layer(x,.052,plate(r,r.uniform(321.,425.),.046,.224),-21.)
        layer(x,.013,crust(r,.132,1.28,37),-20.)
    elif surface=='Sand':
        # Wet sand combines granular pressure with a faint water release.
        y=track('earth',LOOSE[k],.247,s*.854,99.,9680.)
        layer(x,.0,eq(y,(352.,-1.9,.91),(6200.,-2.1,.87)),-8.6)
        y=track('shore',SAND[k],.26,s*1.02,235.,13600.,.009,.070)
        layer(x,.006,y,-10.5)
        y=track('puddle',WET[k]+.03,.185,s*.981,358.,11100.,.012,.075)
        layer(x,.034,y,-16.1)
        layer(x,.013,dust(r,.212,.81),-14.5)
        layer(x,.069,crust(r,.196,.83,41),-17.)
        layer(x,.012,dull(r,180.,.018,.4),-10.9)
    else:
        # Keep the initial boot under a broad water sheet. Carry lighter drops
        # across the second half of a stride without another full contact.
        y=track('puddle',WET[k]+.023,.318,s*1.044,131.,14800.,.015,.082)
        layer(x,.0,eq(y,(7190.,-2.1,.76)),-5.7)
        y=track('shore',DROP[k],.41,s*1.128,237.,13800.,.012,.133)
        layer(x,.005,y,-7.3)
        layer(x,r.uniform(.017,.041),fade(rinse(r,.357),.012,.067),-13.5)
        layer(x,.013,take('water',.079+.074*k,.273,s*1.217,313.,15200.,.016,.156),-10.8)
        layer(x,.108,track('sweep',.186+1.013*k,.326,s*1.126,449.,13700.,.026,.163),-14.8)
    # A light scuff leads the heel by a few milliseconds. This also separates
    # the impact from the kit rustle that begins at the animation cue.
    if idx<6:
        lead=r.uniform(.016,.029)
        prev=x
        x=blank(seconds)
        play(x,lead,prev)
        z=track('pebble',CRUSH[(k+4)%6]+.114,.088,s*1.25,270.,9680.,.003,.047)
        layer(x,.0,z,(-16.,-15.6,-14.5,-17.,-17.1,-15.7)[idx])
        layer(x,.002,dust(r,.093,.825),-18.)
    x=microspace(x,r,ECHO[idx],r.uniform(.914,1.11))
    if idx in (1,3,4):
        play(x,.0,resound(x,r,seconds,-33.5,.53,.73))
    return master(key,x,LEVEL[idx]+r.uniform(-.31,.31),-3.5,61.,15700.,.00047,.044)

def swim(k):
    key='FSwim'+str(k)
    r=random(key)
    x=blank((.685,.721,.692,.708)[k])
    s=r.uniform(.946,1.072)
    # At phase zero one arm is forward. Splash as it enters, lower the
    # turbulence as the hand pulls under, then break the surface on recovery.
    layer(x,.0,track('shore',(22.825,24.611,30.191,107.894)[k],.478,s,199.,14700.,.013,.152),-8.9)
    layer(x,.018,take('water',.062+.144*k,.331,s*1.116,224.,14900.,.013,.178),-8.)
    y=track('sweep',(.392,2.438,4.379,5.892)[k],.542,s*1.161,139.,10700.,.013,.212)
    layer(x,.042,eq(y,(381.,.6,.64),(901.,-.83,.77)),-6.7)
    layer(x,.008,rinse(r,.376),-10.4)
    layer(x,.107,gas(r,.489,158.,.137,-1.7,.88),-12.3)
    y=track('shore',25.91+2.873*k,.319,s*1.476,529.,14500.,.029,.171)
    layer(x,.247,y,-15.)
    layer(x,.355,take('water',1.814+.271*k,.324,s*1.176,914.,13000.,.018,.167),-19.3)
    layer(x,.345,rinse(r,.307),-16.9)
    return master(key,microspace(x,r,-21.),-16.8,-3.15,59.,14200.,.001,.088)

if __name__=='__main__':
    for name in SURFACES:
        for i in range(6):foot(name,i)
    for i in range(4):swim(i)
