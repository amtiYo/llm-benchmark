"""Coastal air, pines, rigging and passing gusts.

Slow turbulent flow drives separate speed, flutter and resonant bands.
Field recordings preserve organic texture under the synthetic oscillators.
"""
from rain import protect
from atmosphere import *

SKY=9.843
GALE=8.311
PINES=9.017
RIG=8.667
GUSTS=(2.474,3.719,3.193,4.173)

def howl(r,s,mph,diameter,spread,life,active):
    """Aeolian vibration about a cylindrical obstruction. The shedding
    velocity sets the carrier frequency. Random phase wandering and
    intermittent lock-in broaden the tone without a continuous alarm note.
    """
    t=clock(s)
    q=variation(r,s,2.1,.37)
    speed=mph*(.44704+.0187*q)
    speed*=1.+.017*variation(r,s,4.7,.73)
    f=.201*speed/diameter
    f*=1.+spread*(.7*variation(r,s,11.47,2.971)+.36*variation(r,s,46.47,16.3))
    # Preserve the integrated pitch curve and wrap oscillator phase exactly.
    p=np.cumsum(f)/RATE
    p+=(round(p[-1])-p[-1])*(np.arange(len(p))+1)/len(p)
    p=tau*p+r.uniform(-pi,pi)
    z=np.sin(p)+.256*np.sin(2.*p+.316)+.133*np.sin(3.*p+1.317)
    noise=cyc_noise(r,s,67.,215.)*.267
    z+=noise*np.sin(p-.42)+.383*np.sin(p+2.17*variation(r,s,7.19,1.31))
    gate=ease(variation(r,s,life),-.314,.877)
    y=z*gate*flutter(r,s,11.23,1.71)*active
    return unit(cycle_color(y,63.,3440.,3))

def turbulence(r,s,gale=False):
    """Wind varies at the scale of the front, then eddies at the roofline."""
    broad=flutter(r,s,.881,2.144 if gale else 1.117)
    rough=flutter(r,s,2.487,1.363 if gale else .911)
    gust=wind(r,s,33.,117.,7.37,2.41 if gale else 1.33,4)
    lee=wind(r,s,89.,284.,5.49,1.37,3)
    roll=wind(r,s,203.,610.,3.913,1.176)
    air=wind(r,s,372.,1160.,3.61,.87)
    veil=wind(r,s,1090.,3180.,3.33,1.11)
    edge=wind(r,s,2610.,8730.,4.91,.73)
    y=(.637 if gale else .317)*gust*rough
    y+=.863*lee+.721*roll+.611*air*rough+.371*veil+.217*edge
    return unit(y*broad),broad,rough

def overcast():
    name='WOvercast'
    r=random(name)
    s=SKY
    x=blank(s)
    air,front,small=turbulence(r,s)
    # The sheltered low pressure band comes from the actual Bura at Vodice.
    body=cycle('bura',48.173,s,.936,38.,316.,.911,4)
    pine=cycle('gavdos',51.163,s,.87,94.,7340.,.917)
    shade=cycle('woods',19.619,s,.913,334.,8070.,.613)
    canopy=cycle('leaf',19.337,s,.786,214.,3170.,.73)
    mix(x,protect(body,5.16),-.61)
    mix(x,pine*front,.457)
    mix(x,shade*small,-6.733)
    mix(x,canopy,-6.61)
    mix(x,air,.173)
    horizon=cycle('gusty',11.61,s,.874,42.,1860.,.751,3)
    mix(x,protect(horizon,5.91),.71)
    vent=cycle('wild',3.891,s,.731,129.,916.,.637,3)
    mix(x,vent*front,-15.31)
    mix(x,howl(r,s,16.73,.0081,.057,1.13,small),-17.173)
    mix(x,wind(r,s,137.,244.,6.81,1.33)*front,-5.631)
    x=cycle_eq(x,(84.,-.831,2.71),(237.,.91,.713),(473.,-.671,1.17),
               (1570.,-1.11,.93),(3890.,-2.017,.91))
    return bed(name,protect(x,5.641),-18.86,37.,9460.,.336,3.84)

def force():
    name='WGale'
    r=random(name)
    s=GALE
    x=blank(s)
    air,front,small=turbulence(r,s,True)
    # A gust across stone, screened openings and the edge of a pine stand.
    body=cycle('bura',113.317,s,.947,42.,513.,.72,4)
    baffle=cycle('bura',18.194,s,.823,121.,1710.,.883,3)
    wave=cycle('gavdos',65.941,s,1.013,119.,8190.,.619)
    pine=cycle('leaf',4.517,s,.871,111.,4710.,.793)
    seamwind=cycle('mistral',39.387,s,.717,671.,4700.,.799,3)
    mix(x,protect(body,6.11),-.763)
    mix(x,protect(baffle,5.67),-4.631)
    mix(x,wave*front,-1.47)
    mix(x,pine*small,-2.433)
    mix(x,seamwind*front,-8.311)
    mix(x,air*small,.873)
    vent=cycle('wild',31.31,s,1.071,114.,1310.,.617,3)
    mix(x,vent*small,-9.41)
    gust=cycle('gusty',86.476,s,.991,36.,3920.,.716,3)
    mix(x,protect(gust,5.677)*front,1.783)
    mix(x,wind(r,s,34.,114.,7.31,2.613,3)*front,-2.663)
    mix(x,wind(r,s,247.,783.,5.19,1.749)*front,-5.173)
    mix(x,wind(r,s,1630.,5170.,3.44,1.283)*front,-6.384)
    mix(x,howl(r,s,42.71,.0124,.053,.91,front),-11.273)
    mix(x,howl(r,s,44.83,.0076,.083,1.51,small),-14.11)
    x=cycle_eq(x,(56.,.641,.917),(94.,-.763,2.417),(217.,.74,1.113),
               (831.,-1.173,.933),(2200.,-1.431,.77),(6100.,-1.73,.84))
    return bed(name,protect(x,5.941),-17.86,37.,11800.,.471,4.313)

def bark(r,length,freq):
    """A branch flexes through irregular stick-slip contacts."""
    x=blank(length)
    t=clock(length)
    y=grain(r,length,263.,1370.)+.453*grain(r,length,1770.,6270.)
    phase=tau*np.cumsum(freq*(1.+.141*grain(r,length,3.7,13.7)))/RATE
    y*=.61+.426*np.sin(phase)
    y+=.346*np.sin(2.*phase+.351)+.17*np.sin(4.*phase-.917)
    y*=ease(t,.0,.19*length)*ease(t,length,.461*length)*drift(r,length,44.,3.51)
    return setlevel(fade(y,.0014,.063),-7.4,16.)

def needles(r,s,front):
    # Hundreds of very short leaf-to-leaf contacts grouped in passing gusts.
    y=blank(s)
    xx=clock(.028)
    for i in range(63):
        time=r.uniform(.0,s)
        duration_s=r.uniform(.047,.683)
        n=r.poisson(duration_s*74.)
        size=r.uniform(.71,1.41)
        for j in range(n):
            at=(time+r.uniform(.0,duration_s))%s
            shape=xx*size
            click=np.exp(-shape/r.uniform(.0017,.0053))
            click*=r.normal(size=len(click))*ease(xx,.0,.000117)*ease(xx,.027,.02)
            pitch=r.uniform(1070.,3540.)
            click+=.17*np.sin(tau*pitch*shape)*np.exp(-shape/.00217)
            level=r.uniform(-9.31,-.37)+db(front[count(at)%len(front)])
            periodic_play(y,at,click,level)
    return unit(cycle_color(y,840.,13100.,3))

def leaves():
    name='WLeaves'
    r=random(name)
    s=PINES
    x=blank(s)
    front=flutter(r,s,.91,2.77)
    rustle=flutter(r,s,4.731,1.017)
    high=cycle('gavdos',99.617,s,1.082,331.,15100.,.71)
    close=cycle('woods',59.271,s,1.013,471.,14200.,.69)
    broad=cycle('leaf',33.247,s,.937,173.,8470.,.741)
    damp=cycle('mistral',47.716,s,1.116,1510.,13100.,.611,4)
    mix(x,protect(high,7.03)*rustle,.61)
    mix(x,protect(close,7.41)*front,2.311)
    mix(x,broad,-1.67)
    mix(x,damp*front,-6.31)
    mix(x,wind(r,s,149.,513.,4.63,1.47)*front,-5.37)
    mix(x,wind(r,s,917.,3310.,7.43,1.16)*rustle,-8.173)
    mix(x,wind(r,s,4310.,10900.,4.83,1.14)*front,-9.41)
    mix(x,protect(needles(r,s,front),11.74),-3.61)
    # A few quieter branch contacts sit behind the canopy. Keep them
    # diffuse enough to avoid a regular beat over repeated playback.
    joints=blank(s)
    for i in range(13):
        periodic_play(joints,r.uniform(.0,s),bark(r,r.uniform(.071,.23),r.uniform(171.,354.)),r.uniform(-7.,-1.))
    mix(x,joints,-17.91)
    x=cycle_eq(x,(371.,.691,.844),(1220.,-.83,.813),(3190.,-1.831,.63),(9310.,-.91,.737))
    return bed(name,protect(x,6.71,.0019,.006),-19.14,97.,14700.,.377,4.33)

def cable(r,s,motion):
    """Small halyard strikes. Closely spaced pairs come from a single
    slack rope moving against a hollow aluminum spar.
    """
    x=blank(s)
    for i in range(11):
        at=r.uniform(.0,s)
        level=db(motion[count(at)%len(motion)])+r.uniform(-7.31,-1.89)
        freq=r.uniform(534.,603.)
        tone=modes(r,.187,[(freq,.0,1.217),(1.883*freq,-3.11,1.),(2.612*freq,-4.86,.97),
                           (4.37*freq,-7.41,.671),(7.16*freq,-14.21,.431)],.024,.021,.00033)
        t=clock(duration(tone))
        tick=.686*grain(r,duration(tone),416.,5410.)*np.exp(-t/.0043)
        tone=fade(color(tone+tick,303.,6130.),.00017,.047)
        periodic_play(x,at,tone,level)
        if i%3!=1:
            periodic_play(x,at+r.uniform(.057,.147),tone,level-r.uniform(2.1,7.1))
    return unit(x)

def lines():
    name='WLines'
    r=random(name)
    s=RIG
    x=blank(s)
    load=flutter(r,s,.947,2.41)
    rail=cycle('mast',18.617,s,.951,133.,5390.,.861)
    harbor=cycle('mast',32.413,s,.741,260.,4810.,.714)
    land=cycle('bura',155.576,s,.967,91.,1420.,.793,3)
    # The prominent ferry wire partial is retuned and kept intermittent.
    wire=cycle('wire',48.291,s,.593,437.,2410.,.831,3)
    lock=ease(variation(r,s,.83),-.431,1.041)*load
    mix(x,protect(rail,6.11),1.141)
    mix(x,protect(harbor,6.63)*load,.41)
    mix(x,protect(land,5.73),-3.817)
    mix(x,wire*lock,-15.71)
    vent=cycle('wild',57.616,s,.937,174.,1470.,.631,3)
    mix(x,vent*load,-12.131)
    mix(x,howl(r,s,36.64,.0087,.044,1.077,load),-9.83)
    mix(x,howl(r,s,35.18,.0063,.061,1.376,load),-12.31)
    mix(x,wind(r,s,136.,534.,6.34,1.533)*load,-5.49)
    mix(x,wind(r,s,587.,1370.,6.714,1.316)*load,-5.31)
    mix(x,wind(r,s,1810.,5360.,7.311,1.314),-8.31)
    mix(x,cable(r,s,load),-18.463)
    x=cycle_eq(x,(237.,.86,.77),(719.,-2.147,2.17),(2170.,-1.67,.831),(3170.,-1.93,.74))
    return bed(name,protect(x,6.63,.0024,.0063),-19.37,96.,9460.,.473,4.71)

def puff(kind):
    """A passing front, a close gust, a canopy surge and a long lee-side howl."""
    name='WGust'+str(kind)
    r=random(name)
    s=GUSTS[kind]
    t=clock(s)
    z=t/s
    x=blank(s)
    # The audible pressure front leads the faster hiss. Behind the
    # obstruction a second eddy returns along the opposite face.
    crest=(.273,.329,.461,.396)[kind]
    band=(.123,.191,.171,.194)[kind]
    rec=(.629,.674,.717,.729)[kind]
    front=np.exp(-.6*((z-crest)/band)**2)
    lee=np.exp(-.6*((z-rec)/(band*.617))**2)
    gate=ease(z,.0,crest*.67)*ease(z,1.,rec)
    pressure=front+.37*lee
    wash=.47*front+.693*lee
    voice=(2.417,15.917,111.763,155.431)[kind]
    ground=fragment('bura',voice,s,(.947,1.037,.89,.837)[kind],39.,683.,.019,.337,4)
    canopy=fragment('gavdos',(62.51,78.37,34.621,98.33)[kind],s,(1.09,.874,1.173,.74)[kind],147.,7260.,.013,.231)
    needle=fragment('woods',(65.412,77.371,53.617,126.131)[kind],s,.881,471.,13100.,.017,.247)
    awning=fragment('mast',(21.431,31.61,41.131,37.113)[kind],s,.837,230.,5370.,.032,.176)
    mix(x,protect(ground,5.31)*pressure,(-.63,1.643,-3.11,-.74)[kind])
    mix(x,protect(canopy,6.43)*wash,(-.937,-.417,1.113,-1.741)[kind])
    mix(x,protect(needle,6.11)*wash,(-5.431,-6.11,.741,-7.63)[kind])
    mix(x,protect(awning,5.67)*wash,(-8.33,-5.63,-9.47,-2.11)[kind])
    mix(x,wind(r,s,34.,103.,9.31,1.948)*pressure,(.873,.326,-3.131,-2.711)[kind])
    mix(x,wind(r,s,87.,267.,7.973,1.717)*pressure,.413)
    mix(x,wind(r,s,217.,774.,6.376,1.536)*front,-1.764)
    mix(x,wind(r,s,780.,1610.,4.376,1.374)*wash,-4.643)
    mix(x,wind(r,s,1730.,4780.,5.773,1.07)*wash,-6.311)
    mix(x,wind(r,s,4230.,10300.,7.373,1.273)*front,-11.437)
    horizon=fragment('gusty',(9.371,44.893,82.431,92.641)[kind],s,(.74,1.137,1.09,.871)[kind],41.,2730.,.021,.17)
    mix(x,protect(horizon,5.41)*front,(1.33,.714,-2.61,-.614)[kind])
    if kind in (1,3):
        vent=fragment('wild',14.731 if kind==1 else 45.711,s,.914 if kind==1 else 1.173,116.,1317.,.07,.26)
        mix(x,vent*wash,-9.373 if kind==1 else -8.13)
    speed=(29.,39.,31.,34.)[kind]*(.739+.267*front+.104*lee)
    mix(x,howl(r,s,speed,(.0097,.011,.0078,.0091)[kind],.063,1.417,wash),(-14.21,-10.11,-15.31,-8.93)[kind])
    if kind==2:mix(x,protect(needles(r,s,wash),9.31),-9.411)
    if kind==3:
        wire=fragment('wire',27.117,s,.687,471.,2470.,.126,.336)
        mix(x,wire*lee,-15.31)
    x*=gate*drift(r,s,3.714,1.11)
    x=eq(x,(91.,-.731,1.731),(207.,.86,1.311),(793.,-.831,.83),(2710.,-1.977,.61))
    return event(name,x,-16.31,-3.33,41.,11400.,.023,.231,.431,143.)

def build():
    for method in (overcast,force,leaves,lines):
        x=method()
        print(f'{method.__name__:12s} {duration(x):.3f}s {db(rms(x)):.2f} dBFS',flush=True)
    for i in range(len(GUSTS)):
        x=puff(i)
        print(f'WGust{i} {duration(x):.3f}s {db(true_peak(x)):.2f} dBTP',flush=True)

if __name__=='__main__':build()
