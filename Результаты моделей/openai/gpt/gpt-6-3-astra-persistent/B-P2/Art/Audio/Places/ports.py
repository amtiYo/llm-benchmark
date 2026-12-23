"""Marina atmosphere with lapping hulls, rigging, channel bells and belfry."""
from stage import *

MOOR=15.341
STAY=(1.824,2.093)
BUOY=(3.276,3.892)
CHAPEL=(4.325,5.542)

def bronze(r,seconds,f,small):
    """A pair of very slightly split modes for each bell partial.

    The high components decay sooner than the large moving mass. Different
    contacts excite different proportions of the sound, even on one bell.
    """
    t=clock(seconds)
    y=blank(seconds)
    lifetime=(.718 if small else 1.382)*r.uniform(.957,1.023)
    for k,(ratio,gain,decay) in enumerate(((.5,-8.7,1.09),(1.,-.91,.899),(1.192,-6.1,.79),
            (1.513,-10.9,.768),(2.018,-4.7,.74),(2.548,-11.2,.673),(2.692,-13.7,.533),
            (3.326,-14.4,.513),(4.369,-15.1,.321),(4.831,-16.,.268),(5.807,-17.8,.196),(6.896,-19.2,.177))):
        phase=r.uniform(-pi,pi)
        u=f*ratio
        split=(.71+.331*k)*(1.51 if small else .716)
        a=np.sin(tau*u*t+phase)+r.uniform(.211,.481)*np.sin(tau*(u+split)*t+phase*.97)
        a*=np.exp(-t/(lifetime*decay))*amp(gain+r.uniform(-1.37,1.46))
        y+=a
    return fade(y,.0023,.196)

def buoy(k):
    key='PBuoy'+str(k)
    r=random(key)
    s=BUOY[k]
    x=blank(s)
    f=(587.2,561.7)[k]
    hits=(((.188,-9.6),(.907,-14.4)),((.226,-11.1),(.561,-15.6),(1.582,-9.7)))[k]
    layer(x,.0,track('lap',(42.412,7.385)[k],s,.763,153.,5760.,.144,.636),-24.,68.)
    for j,(at,g) in enumerate(hits):
        b=bronze(r,s-at,f,True)
        layer(x,at,b,g,76.)
        knock=modes(r,.241,((187.,0.,1.02),(423.,-2.,.57),(781.,-2.,.71),(1189.,-3.,.84)),.039,.061,.002)
        knock+=shaped(r,.241,831.,4330.,.001,.003,.009)
        layer(x,at-.008,knock,g-4.1)
        layer(x,at-.074,track('dock',(12.529,19.614,29.383)[j],.42,.911,860.,7710.,.041,.168),g-13.3)
    x=space(x,r,'quay',-14.2,1.413)
    x=eq(x,(1138.,-1.6,2.74),(2230.,-.9,2.61))
    return master(key,x,-19.4,-5.1,129.,6820.,.008,.189,.151)

def chapel(k):
    key='PChapel'+str(k)
    r=random(key)
    s=CHAPEL[k]
    x=blank(s)
    strikes=(((.144,1.118,-8.4),),((.185,9.931,-8.1),(2.278,11.882,-9.9)))[k]
    speed=(.591,.733)[k]
    for at,begin,g in strikes:
        # Keep the dispersed edge of each clock strike. A new lower body
        # and a long courtyard return give the bell weight at a distance.
        y=track('belfry',begin,3.034 if k==0 else 2.43,speed,260.,7340.,.019,.348)
        layer(x,at,y,g,44.)
        note=bronze(r,s-at-.064,911.24*speed,False)
        layer(x,at+.067/speed,note,g-1.71,94.)
        thump=shaped(r,.61,109.,412.,.021,.067,.137)
        layer(x,at+.057,thump,g-9.7,67.)
    x=space(x,r,'chapel',-6.1,1.28)
    # The wall across the square sends a softened second arrival.
    z=color(x,202.,3470.,3)
    play(x,.129+.019*k,z,-14.56)
    x=space(x,r,'alley',-13.7,1.539)
    return master(key,x,-19.4,-5.32,121.,5420.,.019,.381,.13)

def rig(r,length,f):
    """Elastic line and a thin tubular mast after one contact."""
    y=modes(r,length,((f,.0,1.14),(1.287*f,-3.3,.81),(2.717*f,-4.,.474),
         (3.751*f,-5.1,.69),(5.187*f,-8.6,.562),(7.151*f,-11.9,.284)),.094,.019,.00089)
    t=clock(length)
    a=np.exp(-t/.117)*np.sin(tau*f*(1.757*t+.00038*np.exp(-t/.016)))
    return fade(y+.316*a,.0017,.062)

def stay(k):
    key='PStay'+str(k)
    r=random(key)
    s=STAY[k]
    x=blank(s)
    roof=track('dock',(11.717,29.391)[k],s,1.118,364.,8210.,.047,.31)
    layer(x,.0,roof,-8.4,74.)
    hits=((.129,.368,.913,1.026),(.279,.427,.738,1.214,1.456))[k]
    f=(748.,615.)[k]
    for i,at in enumerate(hits):
        hit=rig(r,min(s-at,.683),f*(1. if i%2==0 else .867))
        layer(x,at,hit,(-6.7,-9.6,-7.5,-10.3,-13.1)[i],24.)
        layer(x,at+.009,shaped(r,.198,840.,6280.,.003,.009,.038),-15.3-i*.36)
        layer(x,at-.026,shaped(r,.357,121.,377.,.019,.034,.09),-13.4-.73*i)
    line=track('door',(1.072,2.134)[k],.663,.793,488.,3910.,.113,.27)
    layer(x,.032,line,-14.2,67.)
    x=space(x,r,'quay',-12.4,1.07)
    return master(key,x,-18.54,-4.71,122.,10600.,.009,.193,.18)

def moor():
    key='PMoor'
    r=random(key)
    x=blank(MOOR)
    roll=variation(r,MOOR,.43)
    # Water along two faces of a hull. A lower hollow chamber builds as
    # the water rises, then opens and releases in the trough.
    lap=cycle('lap',7.828,MOOR,.758,159.,11400.,.866)
    wash=cycle('lap',41.027,MOOR,.926,121.,8920.,1.037)
    mix(x,steady(lap,3.18)*amp(roll*1.319),-4.1)
    mix(x,steady(wash,3.73)*amp(-roll*1.168),-7.3)
    body=cyc_noise(r,MOOR,75.,339.)*amp(2.714*roll)
    mix(x,resonant(body,122.,5.3,True),-11.9)
    mix(x,resonant(lap,298.,7.4,True),-9.1)
    mix(x,wind(r,MOOR,149.,869.,1.392,.937),-11.7)
    mast=cycle('dock',10.137,MOOR,.976,604.,13100.,.947)
    mask=ease(roll,-.864,.946)
    mix(x,mast*(.66+.36*mask),-9.7)
    for j,at in enumerate((.638,2.023,4.177,6.412,9.217,10.861,13.311)):
        tone=r.uniform(438.,719.)
        for k in range(1+int(j in (0,3,5))):
            wrapped(x,rig(r,.615,tone),at+k*r.uniform(.17,.359),r.uniform(-15.1,-11.3))
    for j,at in enumerate((1.462,5.833,10.037,12.611)):
        z=track('door',(1.25,2.181,3.091,3.753)[j],.839,r.uniform(.621,.891),241.,3870.,.077,.292)
        wrapped(x,z,at,r.uniform(-17.8,-13.1),69.)
    x=space(x,r,'quay',-16.6,.921,True)
    return ambience(key,x,-20.4,-4.26,87.,13100.,2.74)

def build():
    moor()
    for k in range(2):
        stay(k)
        buoy(k)
        chapel(k)

if __name__=='__main__':build()
