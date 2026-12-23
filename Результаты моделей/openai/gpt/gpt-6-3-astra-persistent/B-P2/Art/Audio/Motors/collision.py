"""Brakes, plate hits and chassis collisions."""
from controls import *
from impacts import shards,shot_tick,glance
from impacts import splinter

def skid(r,s,kind):
    """Tire stick-slip and the rising edge of a hard stop, slowing to a scuff."""
    t=clock(s)
    z=t/s
    x=blank(s)
    shift=(.701 if kind==0 else .812 if kind==2 else 1.)
    rate=shift*(581.+146.*ease(z,.04,.32)-273.*ease(z,.44,.92))
    rate+=37.*grain(r,s,6.,19.)+11.*grain(r,s,31.,89.)
    p=tau*np.cumsum(rate)/RATE
    buzz=np.sin(p)+.52*np.sin(2.*p+.86)+.57*np.sin(1.364*p-.76)
    edge=grain(r,s,439.,1720.,3)+.61*grain(r,s,1510.,4170.,3)
    x+=.47*unit(buzz)+.83*unit(edge)
    x*=ease(z,0.,.157)*ease(z,1.,.51)*drift(r,s,23.1,1.63)
    scrape=grain(r,s,116.,478.,2)+.47*grain(r,s,516.,1140.)
    scrape*=ease(z,0.,.077)*ease(z,1.,.71)*drift(r,s,31.,2.4)
    x+=scrape*(1.09 if kind==0 else .869)
    x+=.63*stipple(r,s,173,(670.,6380.),.0024)
    return setlevel(fade(x,.001,.031),-6.,17.)

def brake(kind):
    name='VBrake'+str(kind)
    r=random(name)
    s=(.957,.864,.921,.753)[kind]
    t=clock(s)
    x=blank(s)
    if kind==0:
        # Air release and a separate overrun rattle.
        play(x,.0,alloy(r,4,.657),-1.6)
        play(x,.008,dull(r,117.,.023,.39),-2.37)
        play(x,.027,valve(r,.721,.019,.92),-.6)
        play(x,.094,skid(r,.476,kind),-3.57)
        play(x,.434,alloy(r,3,.563),-4.71)
        play(x,.449,plate(r,144.,.041,.281),-5.7)
        play(x,.478,dull(r,104.,.018,.26),-1.44)
        play(x,.57,valve(r,.329,.017,.766),-6.14)
        play(x,.643,alloy(r,13,.756),-8.13)
    if kind==1:
        # Propeller load reverses, followed by water slapping the transom.
        rate=.96-.46*ease(t,.041,.311)+.17*ease(t,.437,.627)
        gate=ease(t,.0,.064)*ease(t,.75,.32)
        x+=setlevel(pull('VDrive1',t,rate,.862)*gate,-7.41,23.)
        play(x,.01,click(r,1,.661),-4.71)
        play(x,.031,rinse(r,.582),-1.17)
        play(x,.179,dull(r,89.,.027,.47),-.87)
        play(x,.241,rinse(r,.564),-1.93)
        play(x,.35,alloy(r,16,.943,131.,3670.),-4.19)
        mist=take('water',.783,.51,.873,441.,13900.,.043,.193)
        play(x,.273,setlevel(mist,-10.7,17.))
    if kind==2:
        # Final blade load with a metallic settling response at skid contact.
        rate=1.-.119*ease(t,.0,.421)+.11*ease(t,.49,.827)
        gate=ease(t,.0,.069)*ease(t,s,.43)
        x+=setlevel(pull('VDrive2',t,rate,1.961)*gate,-7.29,27.)
        play(x,.013,skid(r,.494,kind),-5.54)
        play(x,.086,valve(r,.476,.017,1.14),-6.12)
        play(x,.164,alloy(r,16,.673),-3.18)
        play(x,.171,plate(r,136.,.089,.408),-2.33)
        play(x,.186,dull(r,81.,.024,.51),-.1)
        play(x,.242,alloy(r,8,.621),-5.27)
        play(x,.456,dull(r,109.,.017,.33),-3.87)
        play(x,.468,alloy(r,28,.841),-5.93)
    if kind==3:
        play(x,.0,skid(r,.593,kind),-.03)
        play(x,.043,stone(r,'Soil',.876),-5.67)
        play(x,.271,alloy(r,3,.83),-4.61)
        play(x,.316,dull(r,118.,.019,.41),-1.17)
        play(x,.338,alloy(r,24,.774),-4.37)
        play(x,.37,shards(r,.261),-8.14)
        play(x,.487,alloy(r,23,.71),-8.21)
    x=eq(x,(123.,1.93,1.13),(523.,-.92,.82),(4550.,-1.97,.59))
    return one(name,microspace(x,r,-18.,1.2),-14.64,-3.22,43.,14000.,.00031,.062,.77)

def hit(kind):
    name='VHit'+str(kind)
    r=random(name)
    s=(.553,.438,.526,.492)[kind]
    f=(164.,233.,301.,231.)[kind]
    pitch=(.66,.814,.92,.784)[kind]
    x=blank(s)
    play(x,.0,shot_tick(r,13700.,.0024),-1.27)
    play(x,.00018,norm(shock(r,.000314,.000067)),-1.47)
    play(x,.0008,alloy(r,(6,26,4,8)[kind],pitch),-.74)
    play(x,.0011,dull(r,f*.856,.013,.26),-.14)
    play(x,.0014,plate(r,f,.061 if kind else .079,s),-.74)
    play(x,.0024,plate(r,f*2.67,.042,.272),-3.24)
    play(x,.004,click(r,(18,27,17,14)[kind],pitch),-3.42)
    if kind==0:
        play(x,.007,plate(r,89.,.067,.46),-4.44)
        play(x,.012,glance(r,.214,False),-9.16)
    if kind==1:
        play(x,.003,splinter(r,.226,213.,.011),-2.48)
        play(x,.016,rinse(r,.301),-8.71)
    if kind==2:
        play(x,.011,glance(r,.183),-9.47)
        play(x,.014,shards(r,.273),-7.92)
    if kind==3:
        play(x,.006,spring(r,1040.,.026),-5.18)
        play(x,.024,shards(r,.294,True),-11.1)
    play(x,.016,resound(x,r,s-.017,-22.6,.47,.73),-.24)
    x=eq(x,(263.,1.39,.94),(1170.,.91,.73),(5300.,-1.71,.66))
    return one(name,x,-15.31,-3.23,63.,15200.,.00018,.068,.89)

def crash(kind):
    name='VCrash'+str(kind)
    r=random(name)
    s=(1.174,.936,1.097,1.031)[kind]
    base=(69.,103.,92.,87.)[kind]
    pitch=(.546,.748,.63,.684)[kind]
    x=blank(s)
    # Impulse into the frame, then slower deformation as the body settles.
    play(x,.0,alloy(r,(12,16,17,18)[kind],pitch),-.97)
    play(x,.0018,setlevel(mass(r,base,.31,1.71),-5.19))
    play(x,.004,plate(r,base*1.56,.091,.613),-3.91)
    play(x,.007,plate(r,base*3.04,.054,.394),-4.33)
    play(x,.008,setlevel(roll(r,.711,.113,base*1.3),-6.24,21.))
    play(x,.013,alloy(r,(10,28,8,4)[kind],pitch*.86),-2.37)
    play(x,.026,splinter(r,.231,base*2.41,.039),-5.11)
    play(x,.049,alloy(r,2,pitch*.977),-3.81)
    play(x,.051,dull(r,base*1.37,.024,.68),-2.93)
    play(x,.072,stone(r,'Concrete',pitch),-3.47)
    play(x,.091,shards(r,.537),-4.78)
    fold=grab('metal',13.37+kind*.433,.487,pitch*.843,136.,7490.,.012,.179)
    play(x,.068,setlevel(fold,-11.92,16.))
    play(x,.163,setlevel(mass(r,base*1.3,.226,1.12),-9.41))
    play(x,.173,alloy(r,3,pitch),-4.74)
    if kind==0:
        play(x,.047,valve(r,.417,.031,.684),-7.21)
        play(x,.089,alloy(r,15,.574),-3.41)
        play(x,.217,plate(r,91.,.133,.771),-6.11)
        play(x,.341,alloy(r,9,.521),-4.67)
        play(x,.36,dull(r,93.,.027,.28),-4.11)
    if kind==1:
        play(x,.026,rinse(r,.726),-1.61)
        play(x,.183,rinse(r,.604),-3.42)
        play(x,.217,plate(r,96.,.083,.514),-5.21)
        play(x,.263,dull(r,112.,.021,.17),-3.46)
        play(x,.304,splinter(r,.281,223.,.043),-5.91)
    if kind==2:
        play(x,.043,skid(r,.422,2),-4.97)
        play(x,.029,shards(r,.691,True),-5.13)
        play(x,.252,spring(r,326.,.061),-6.33)
        play(x,.273,alloy(r,13,pitch),-3.78)
        play(x,.321,plate(r,143.,.079,.57),-6.67)
    if kind==3:
        play(x,.017,shards(r,.811,True),-3.97)
        play(x,.023,plate(r,1690.,.061,.424,True),-6.33)
        play(x,.087,alloy(r,4,pitch),-3.42)
        play(x,.123,skid(r,.417,3),-6.43)
        play(x,.247,plate(r,178.,.063,.482),-5.73)
    for j in range(13):
        at=.104+.048*j+r.uniform(-.041,.039)
        part=alloy(r,int(r.choice([7,9,13,19,21,23,25,26,28])),r.uniform(.531,1.07),180.,6890.,.177)
        play(x,at,part,-8.51-j*.76+r.uniform(-3.,2.))
    x+=resound(x,r,s,-17.8,.938,1.18)
    x=eq(x,(108.,2.61,.94),(404.,-.76,.89),(1660.,1.09,.73),(4900.,-2.03,.66))
    return one(name,microspace(x,r,-17.5,1.42),-12.93,-2.62,33.,14900.,.00016,.123,1.09)

def build():
    for k in range(4):
        brake(k);hit(k);crash(k)
        print(f'Rendered vehicle {k} braking and collisions',flush=True)

if __name__=='__main__':build()
