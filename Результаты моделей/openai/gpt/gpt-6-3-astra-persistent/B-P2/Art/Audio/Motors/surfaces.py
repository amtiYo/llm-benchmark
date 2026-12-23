"""Looping travel and wreck layers. Short foley cuts are shared by the entry,
hydraulic, damage and landing sequences in events.py.
"""
from console import *
from foley import dull,click,sleeve,spring
from impacts import rinse,plate,stone

# Times on the mono 48 kHz resample, with about 1.5 ms of lead-in.
METAL=[
    (.16018,.312), (5.49743,.372), (34.61738,.389), (35.60088,.181),
    (36.11249,.213), (39.83152,.196), (40.73386,.278), (45.16056,.198),
    (46.45930,.237), (52.46842,.212), (53.70066,.217), (54.89905,.177),
    (60.98827,.342), (64.22038,.148), (66.46501,.228), (70.68417,.193),
    (74.27341,.411), (80.54971,.239), (83.24882,.272),
    (94.62299,.081), (99.33775,.109), (107.71192,.143), (115.35022,.119),
    (131.64171,.098), (141.33392,.106), (148.6358,.187), (155.2642,.149),
    (161.80251,.151), (170.37711,.201), (172.09844,.128)
]

@lru_cache(maxsize=32)
def cut(index):
    at,span=METAL[index]
    return local('metal',at,span)

def alloy(r,index,speed=1.,low=87.,high=14200.,secs=.42):
    src=cut(index)
    speed*=r.uniform(.971,1.034)
    y=bend(src,speed)[:count(secs)]
    y=fade(color(y,low,high),.00019,min(.041,.21*duration(y)))
    return setlevel(y,-6.,7.)

def rumble():
    r=random('VRumble')
    s=9.364
    x=blank(s)
    mix(x,tiled(r,'road',24.842,12.37,s,1.066,34.,1130.,.856),-.46)
    mix(x,tiled(r,'road',37.412,13.89,s,.817,98.,354.,.617),-4.19)
    mix(x,wind(r,s,51.,164.,4.7,1.42),-2.63)
    mix(x,wind(r,s,197.,417.,6.2,1.28),-6.47)
    mix(x,wind(r,s,460.,1720.,7.4,1.49),-10.08)
    mix(x,wind(r,s,1420.,5420.,8.7,1.64),-15.06)
    # Coupled wheel motion. A dirt patch rolls under both axles.
    road=blank(s)
    for j in range(27):
        at=r.uniform(0.,s)
        freq=r.uniform(59.,151.)
        rock=gas(r,.227,freq,r.uniform(.011,.026),-5.3,.864)
        bump=setlevel(rock,-6.,12.)
        bump+=setlevel(roll(r,.227,.032,156.),-10.74)
        offset=r.uniform(.129,.191)
        periodic_play(road,at,bump,r.uniform(-4.3,.0))
        periodic_play(road,at+offset,bump,r.uniform(-6.3,-1.7))
        if j%2==0:
            hardware=alloy(r,int(r.choice([7,9,13,16,24,28])),.742,177.,1480.,.154)
            periodic_play(road,at+.013,hardware,r.uniform(-12.,-7.3))
    mix(x,road,-8.84)
    gravel=blank(s)
    for i in range(208):
        at=r.uniform(.0,s)
        if i%7==0:
            pebble=stone(r,'Soil',r.uniform(.714,1.137))
            level=r.uniform(-9.7,-3.4)
        else:
            pebble=dull(r,r.uniform(237.,1460.),r.uniform(.001,.006),r.uniform(.17,.8))
            level=r.uniform(-11.,-2.)
        periodic_play(gravel,at,pebble,level)
        if i%5==1:periodic_play(gravel,at+.017,pebble,level-6.)
    mix(x,cycle_color(gravel,167.,5440.,2),-14.96)
    x=cycle_eq(x,(102.,2.01,.917),(1740.,-1.36,.74))
    return loop('VRumble',x,-17.97,-3.07,36.,8170.,.72,1.83)

def track():
    r=random('VTrack')
    s=6.874
    x=blank(s)
    mix(x,tiled(r,'road',17.226,11.349,s,.813,49.,614.,.817),-3.23)
    mix(x,tiled(r,'metal',13.014,6.229,s,.562,176.,2780.,.49),-7.61)
    mix(x,wind(r,s,100.,313.,5.6,1.71),-3.02)
    mix(x,wind(r,s,331.,1230.,8.9,1.26),-7.13)
    mix(x,wind(r,s,950.,3740.,13.3,1.84),-14.2)
    # Eight wheel hubs, sympathetic suspension rattle and short tread impacts.
    links=blank(s)
    period=127
    bank=[alloy(r,k,.674,163.,5430.,.118) for k in [3,4,5,6,9,13,17,18,23,26]]
    hard=[click(r,k,.742,6430.,.079) for k in [1,3,7,10,22,32]]
    soft=[dull(r,r.uniform(138.,264.),r.uniform(.006,.011),.61) for j in range(10)]
    for j in range(period):
        at=(j+r.uniform(-.041,.076))*s/period
        emph=1.48*np.sin(j*tau*17./period)+r.uniform(-2.87,1.36)
        periodic_play(links,at,soft[int(r.integers(len(soft)))],emph-1.2)
        periodic_play(links,at+.0026,bank[int(r.integers(len(bank)))],emph-.68)
        if j%2==0:periodic_play(links,at+.014,hard[int(r.integers(len(hard)))],emph-6.44)
        if j%5==2:periodic_play(links,at+.023,bank[int(r.integers(len(bank)))],emph-3.72)
    mix(x,links,-.54)
    suspension=blank(s)
    for j in range(24):
        at=r.uniform(.0,s)
        bump=alloy(r,int(r.choice([8,10,13,15,16,27,28])),r.uniform(.539,.89),91.,4480.,.238)
        periodic_play(suspension,at,bump,r.uniform(-7.,-1.))
        if j%3==0:
            body=plate(r,r.uniform(87.,143.),.041,.216)
            periodic_play(suspension,at+.006,body,-4.63)
    mix(x,suspension,-8.13)
    x=cycle_eq(x,(151.,1.24,.81),(883.,-1.3,1.14),(3180.,-1.21,.71))
    return loop('VTrack',x,-17.44,-2.93,43.,10800.,1.29,1.39)

def wake():
    r=random('VWake')
    s=9.151
    x=blank(s)
    # Exclude the outboard tone so the hiss and water sheets can decelerate
    # independently of propeller throttle.
    front=tiled(r,'marine',91.374,12.33,s,1.03,684.,13700.,1.13)
    back=tiled(r,'marine',157.491,13.78,s,.823,719.,9700.,.91)
    mix(x,cycle_color(front,513.,0.,5),.16)
    mix(x,cycle_color(back,516.,0.,5),-2.03)
    mix(x,wind(r,s,113.,292.,2.6,1.63),-4.58)
    mix(x,wind(r,s,285.,806.,3.2,1.83),-2.41)
    mix(x,wind(r,s,813.,1980.,2.94,1.6),-4.61)
    mix(x,wind(r,s,1380.,6840.,4.75,2.1),-10.94)
    mix(x,wind(r,s,3730.,11740.,5.86,2.63),-15.31)
    # Each bow impact pushes out a near sheet followed by mist and droplets.
    crests=blank(s)
    for j in range(12):
        at=(j+r.uniform(.1,.94))*s/12.
        wave=rinse(r,r.uniform(.393,.657))
        spray=take('water',r.uniform(.54,.91),.618,r.uniform(.84,1.22),291.,11040.,.041,.21)
        hull=gas(r,.48,r.uniform(114.,187.),.079,-4.37,.89)
        weight=r.uniform(-5.,.04)
        periodic_play(crests,at,fade(wave,.012,.057),weight)
        periodic_play(crests,at-.029,setlevel(hull,-6.67,19.),weight)
        periodic_play(crests,at+.053,setlevel(spray,-10.9,13.),weight)
    mix(x,crests,-4.57)
    foam=blank(s)
    for j in range(1010):
        span=np.exp(r.uniform(np.log(.0027),np.log(.014)))
        freq=np.exp(r.uniform(np.log(377.),np.log(3970.)))
        t=clock(span*5.4)
        chirp=freq*(t+r.uniform(.018,.087)*t*t/span)
        bubble=np.sin(tau*chirp)*ease(t,.0,span*.21)*np.exp(-t/span)
        periodic_play(foam,r.uniform(.0,s),fade(bubble,.0,.003),r.uniform(-9.,1.41))
    mix(x,foam,-16.3)
    x=cycle_eq(x,(183.,1.03,.86),(897.,-1.16,.71),(4910.,-1.42,.84))
    return loop('VWake',x,-17.6,-2.94,61.,13900.,.95,1.84)

def flame():
    r=random('VFire')
    s=9.813
    x=blank(s)
    # A turbulent, fuel-rich flame with occasional hotter jets from the wreck.
    mix(x,tiled(r,'flame',.269,6.189,s,.771,43.,4410.,.82),-.73)
    mix(x,tiled(r,'flame',.647,5.977,s,1.17,426.,7810.,.98),-6.73)
    mix(x,wind(r,s,56.,171.,3.94,1.64),-3.17)
    mix(x,wind(r,s,258.,971.,3.38,1.21),-7.63)
    mix(x,wind(r,s,1820.,7210.,5.76,1.74),-15.73)
    plume=blank(s)
    for j in range(11):
        at=r.uniform(.0,s)
        span=r.uniform(.321,.773)
        y=gas(r,span,r.uniform(72.,193.),span*.194,-.97,.94)
        y+=.29*gas(r,span,r.uniform(383.,763.),span*.227,-5.24,.83)
        periodic_play(plume,at,fade(y,.043,.1),r.uniform(-5.,.3))
    mix(x,plume,-7.3)
    # Irregular pops produce their own clouds of lighter crackle.
    sparks=blank(s)
    for j in range(34):
        at=r.uniform(.0,s)
        f=r.uniform(378.,2280.)
        snap=shock(r,r.uniform(.00012,.00059),.00009,.43)
        crack=gas(r,.068,f,.0037,-5.27,.86)
        strength=r.uniform(-9.4,.31)
        periodic_play(sparks,at,snap,strength+.97)
        periodic_play(sparks,at+.00046,crack,strength-.54)
        for k in range(int(r.integers(6,19))):
            tick=gas(r,.019,r.uniform(1260.,4870.),r.uniform(.00057,.0023),-5.8,.74)
            delay=r.exponential(.093)
            periodic_play(sparks,at+delay,tick,strength+r.uniform(-12.,-4.6)-14.*delay)
    mix(x,cycle_color(sparks,333.,13100.),-11.8)
    x=cycle_eq(x,(173.,1.03,1.29),(522.,-1.18,.92),(3650.,-1.08,.64))
    return loop('VFire',x,-18.54,-2.87,39.,13500.,1.46,2.43)

def build():
    for layer in (rumble,track,wake,flame):
        layer()
        print('Rendered '+layer.__name__,flush=True)

if __name__=='__main__':build()
