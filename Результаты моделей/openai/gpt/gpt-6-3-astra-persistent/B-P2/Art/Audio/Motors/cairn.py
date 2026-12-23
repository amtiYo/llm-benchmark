"""Cairn 74 twin-bank diesel, running gear and crew station sounds.
All moving layers loop on exact multiples of the cylinder and shoe periods.
"""
import math
from collision import *
from flight import shaft,intake

IDLE=54.
RATIO=2.25
LINKS=64
CYCLE=8.
RUN=7.
SHOE_CM=141.*tau/56.

def banks(r,t,full):
    """Model the two banks separately. Each cylinder seats, injects and
    releases pressure through its own short path into the exhaust manifold.
    """
    s=duration(t)
    hz=IDLE*(RATIO if full else 1.)
    n=round(hz*s)
    assert n%12==0
    phase=t*hz
    phase+=(.027 if full else .052)*variation(r,s,2.77,.31)
    phase+=(.0068 if full else .0091)*variation(r,s,17.,3.1)
    crank=tau*phase/12.
    ring=np.array([.989,1.139,.819,.966,1.17,.871,1.013,.897,1.031,1.072,.933,1.011])
    runners=np.array([.052,.188,.128,.213,.042,.101,.135,.078,.012,.16,.179,.223])
    body=blank(s)
    mechanical=blank(s)
    air=blank(s)
    for side in range(2):
        event=np.floor((phase-side)*.5+.429).astype(int)*2+side
        cyl=event%12
        shift=r.normal(0.,.0112 if full else .0197,n)[event%n]
        p=phase-event-shift
        power=ring[cyl]*(1.+r.normal(0.,.073 if full else .119,n)[event%n])
        power*=1.+.037*np.cos(2.*crank-.36)+.047*np.sin(3.*crank+.423)
        power*=flutter(r,s,3.8,.522,.73)
        angle=p-runners[cyl]-(.114 if side else .0)
        # Separate the sharp valve opening, long positive exhaust lobe,
        # reflected pressure and the smaller after-pulse.
        w=.083 if full else .071
        exhaust=.779*np.exp(-((angle+.063)/(w*.661))**2)
        exhaust+=1.02*np.exp(-((angle-.041)/(w*1.483))**2)
        exhaust-=.816*np.exp(-((angle-.264)/(w*1.671))**2)
        exhaust+=.267*np.exp(-((angle-.494)/(w*.98))**2)
        exhaust*=power*(1.+.089*cyc_noise(r,s,353.,3200.))
        exhaust=cycle_color(exhaust,20.7,813. if full else 587.,2)
        # Thick exhaust ducts reflect a fraction of each stroke back to the grille.
        low=exhaust
        for delay,gain in ((.00263,-6.8),(.00471,-10.51),(.008,-13.1),(.01288,-17.4)):
            low=low+np.roll(exhaust,count(delay*(1.021 if side else .891)))*amp(gain)
        low=cycle_eq(low,(73.,2.11,.977),(196.,1.24,2.22),(463.,-.87,2.41))
        mix(body,low,(-3.64 if full else -2.54) if side else 0.)
        # Fuel injection and valve closures throw a dry, short clatter above the bass.
        spark=np.exp(-((p+.073)/.039)**2)+.36*np.exp(-((p-.394)/.062)**2)
        metal=cyc_noise(r,s,591.,2560.,2)+.731*cyc_noise(r,s,2140.,7110.,3)
        metal*=.057+1.273*spark*power
        mix(mechanical,metal,-1.7*side)
        inlet=.539*cyc_noise(r,s,562.,1240.)+cyc_noise(r,s,182.,539.)+.197*cyc_noise(r,s,1570.,4270.)
        inlet*=.289+.823*np.exp(-((p-.253)/.218)**2)*power
        mix(air,inlet,-1.4*side)
    # The transmission transmits structure-borne crank orders to the turret basket.
    block=blank(s)
    for harmonic,level in ((6,-2.14),(12,-1.6),(18,-4.17),(24,-6.22),(27,-10.77),(30,-10.26),(36,-7.11),(48,-9.41)):
        angle=harmonic*crank+r.uniform(-pi,pi)
        angle+=.254*np.sin(2.*crank+r.uniform(-pi,pi))+.052*np.cos(7.*crank)
        block+=np.sin(angle)*amp(level)*flutter(r,s,9.1,1.66)
    return unit(body),unit(mechanical),unit(air),unit(cycle_color(block,36.,981.)),crank

def diesel(full):
    name=('VDrive4' if full else 'VIdle4')
    r=random(name)
    t=clock(CYCLE)
    s=duration(t)
    x=blank(s)
    body,hardware,air,block,crank=banks(r,t,full)
    mix(x,body,3.11 if full else 2.92)
    mix(x,block,-5.17 if full else -5.86)
    mix(x,hardware,-7.89 if full else -6.21)
    mix(x,air,-3.51 if full else -5.54)
    # Match the most stable measured field orders to each reference speed.
    # Use steady sections to avoid bringing unrelated transients into the loops.
    if full:
        exhaust=tiled(r,'panzer',71.044,7.743,s,1.1329,81.,817.)
        engine=tiled(r,'panzer',54.646,8.527,s,1.0496,753.,6110.)
        blower=tiled(r,'panzer',27.687,7.382,s,1.1896,539.,8710.)
    else:
        exhaust=tiled(r,'panzer',23.16,11.23,s,1.0636,61.,1490.)
        engine=tiled(r,'panzer',15.17,4.866,s,.7187,362.,5310.,.51)
        blower=tiled(r,'panzer',54.338,8.917,s,.927,397.,7360.)
    mix(x,exhaust,1.38 if full else .42)
    mix(x,engine*(1.+.116*np.cos(6.*crank-.891)),-1.42 if full else -.31)
    mix(x,blower,-4.2 if full else -5.71)
    # Two compressors vary independently around their governed speed.
    whine=blank(s)
    for side,f in enumerate((1291.,1322.) if full else (638.,659.)):
        hot=intake(r,t,f,1)
        coil=shaft(r,t,f,((1,-1.22),(2,-9.86),(3,-14.53)),.021,1.91)
        mix(whine,hot+coil*.416,-.96*side)
    mix(x,whine,-11.33 if full else -16.76)
    # Clutch whine, gear mesh and radiator air. Narrow bands sit underneath
    # the broad pulsating intake noise and the subharmonic exhaust flutter.
    mesh=shaft(r,t,417.33 if full else 191.3,((1,-1.31),(2,-3.84),(4,-10.43)),.009,3.63)
    mesh*=flutter(r,s,4.71,.89)
    mix(x,mesh,-14.31 if full else -19.75)
    mix(x,wind(r,s,34.,118.,3.76,1.44),-5.22 if full else -6.31)
    mix(x,wind(r,s,92.,241.,7.14,1.74),-6.49 if full else -9.73)
    mix(x,wind(r,s,1810.,5650.,3.31,1.12),-16.36 if full else -20.57)
    x=cycle_eq(x,(63.,2.36,1.09),(147.,.72,.76),(287.,-1.11,1.56),(1430.,-.97,.811),(2870.,-2.31,.713))
    if full:
        # Two long, open exhausts bark in alternation. Pressure from one
        # bank reaches the outside microphone a fraction of a stroke late.
        low=np.sin(6.*crank-.53+.119*np.sin(2.*crank))
        low+=.416*np.sin(5.*crank+.31)+.373*np.sin(7.*crank-.134)
        bank=unit(low)*flutter(r,s,5.61,1.44,.58)
        bank+=.546*wind(r,s,37.,82.,6.17,1.88)
        mix(x,bank,1.68)
        x=cycle_eq(x,(61.,1.62,1.539),(121.5,2.07,1.92),(733.,-1.63,1.37))
    return loop(name,x,-16.53 if full else -17.27,-2.83,27.7,12300.,.974,1.37)

def track_loop():
    """Two track runs. Each pitch advances one link. Seven wheel pairs bear
    the load, with a much sparser loose-skirt rattle above the sprocket pulse.
    """
    name='VTread'
    r=random(name)
    s=RUN
    t=clock(s)
    x=blank(s)
    # Track rattle, tight upper run and chatter against the road wheels.
    pitch=tiled(r,'tracks',.791,10.64,s,.814,396.,7570.)
    chain=tiled(r,'panzer',43.633,7.066,s,.853,238.,8410.)
    road=tiled(r,'tracks',2.939,8.377,s,.778,55.,271.)
    mix(x,pitch,-1.043)
    mix(x,chain,-2.34)
    mix(x,road,-3.94)
    mix(x,wind(r,s,49.,186.,7.9,1.76),-6.46)
    mix(x,wind(r,s,351.,1011.,12.66,2.51),-7.63)
    mix(x,wind(r,s,2060.,7650.,21.18,1.91),-14.86)
    rolls=blank(s)
    teeth=blank(s)
    skirts=blank(s)
    heavy=[alloy(r,j,r.uniform(.483,.634),221.,6400.,.071) for j in (3,7,9,10,12,16,19,21,24,26)]
    quiet=[plate(r,r.uniform(193.,316.),r.uniform(.008,.015),.084) for j in range(18)]
    rubber=[dull(r,r.uniform(111.,163.),r.uniform(.009,.013),.417) for j in range(19)]
    clips=[click(r,j,.616,9310.,.054) for j in (2,7,10,17,21,27,34)]
    for side in (0,1):
        for j in range(round(s*LINKS)):
            phase=j/LINKS
            slip=math.sin(tau*phase*12./s+side)*.042+math.cos(tau*phase*6./s)*.051
            at=(j+.481*side+slip+r.uniform(-.076,.071))/LINKS
            energy=r.uniform(-4.3,.75)+1.35*math.cos(j*tau/16+.317*side)
            periodic_play(rolls,at,rubber[r.integers(len(rubber))],energy)
            periodic_play(teeth,at+.00138,quiet[r.integers(len(quiet))],energy-1.29)
            # Every few links a roller takes up slack with a louder irregular knock.
            if r.random()<.347:
                periodic_play(teeth,at+r.uniform(.001,.008),heavy[r.integers(len(heavy))],energy+r.uniform(-2.61,1.21))
            if r.random()<.177:
                periodic_play(teeth,at+.00211,clips[r.integers(len(clips))],energy-3.68)
            if j%16==3:
                periodic_play(rolls,at+.00142,heavy[(j//16)%len(heavy)],energy-2.97)
        for j in range(24):
            at=r.uniform(0.,s)
            flake=alloy(r,int(r.choice([4,8,11,13,16,18,26,29])),r.uniform(.43,.861),133.,8130.,.263)
            periodic_play(skirts,at,flake,r.uniform(-4.7,-.28))
            if j%3==0:
                periodic_play(skirts,at+.047,alloy(r,24,.519,88.,4260.,.164),-3.28)
                periodic_play(skirts,at+.079,rubber[j%len(rubber)],-4.81)
    mix(x,rolls,-1.11)
    mix(x,teeth,-.417)
    mix(x,skirts,-6.97)
    pitch=shaft(r,t,LINKS,((2,-4.7),(3,-1.831),(4,-5.97),(5,-9.48),(8,-11.983),(14,-17.07)),.019,1.71)
    mix(x,pitch,-10.94)
    x=cycle_eq(x,(97.,2.11,1.31),(353.,-1.43,.814),(1550.,1.87,.998),(6140.,-2.87,.891))
    return loop(name,x,-17.78,-3.12,47.,12700.,.853,2.61)

def crank():
    name='VStart4'
    r=random(name)
    s=1.417
    t=clock(s)
    x=blank(s)
    # First contactor and starter pinion engaging the flywheel.
    play(x,.0,click(r,6,.623),-4.9)
    play(x,.017,alloy(r,24,.651,227.,7570.,.131),-6.2)
    play(x,.028,dull(r,111.,.012,.47),-3.84)
    play(x,.051,valve(r,.397,.014,.621),-5.67)
    gate=ease(t,.042,.101)*ease(t,.539,.381)
    order=tau*np.cumsum(8.9+5.1*ease(t,.053,.379)+10.41*ease(t,.329,.531))/RATE
    rpm=21.31+20.56*ease(t,.063,.21)+47.8*ease(t,.344,.521)+4.51*np.sin(order-.87)
    play(x,.0,actuator(r,rpm,gate,7.88),-1.11)
    gear=tau*np.cumsum(7.11*(21.+rpm))/RATE
    whine=np.sin(gear)+.478*np.sin(2.*gear+.76)+.261*np.sin(3.*gear+.137)
    play(x,.0,setlevel(gate*whine*(1.+.281*np.sin(order-.412)),-12.1,18.))
    for j,when in enumerate((.087,.177,.261,.319,.364,.406)):
        play(x,when,dull(r,r.uniform(86.,131.),r.uniform(.012,.021),.581),-5.33+.614*j)
        play(x,when+.006,alloy(r,[7,9,13,28,21,24][j],.489,263.,4730.,.121),-9.76+.331*j)
    # A short field section begins on the first exhaust cough. The steady
    # piston loops supply a separate overshoot and rundown to governed idle.
    throw=grab('panzer',9.631,1.016,1.061,197.,7210.,.026,.321)
    play(x,.303,setlevel(throw,-8.32,29.))
    rate=.244+1.169*ease(t,.336,.587)-.443*ease(t,.598,1.116)
    rev=ease(t,.287,.435)*ease(t,s,1.013)
    idle=pull('VIdle4',t,rate,.671)
    load=pull('VDrive4',t,rate/RATIO,1.877)
    x+=setlevel(idle*rev,-5.78,34.)+setlevel(load*rev,-8.93,31.)
    play(x,.381,setlevel(mass(r,73.,.341,1.59),-6.42,23.))
    play(x,.419,setlevel(gas(r,.531,174.,.097,-4.51,.823),-8.67,22.))
    play(x,.452,plate(r,137.,.109,.561),-9.47)
    play(x,.579,alloy(r,13,.644),-10.14)
    play(x,.733,valve(r,.492,.031,.711),-10.4)
    play(x,.814,alloy(r,17,.643),-9.27)
    x=eq(x,(96.,1.93,1.03),(439.,-.83,.93),(2440.,-1.44,.89))
    return one(name,microspace(x,r,-18.34,1.32),-13.84,-2.89,31.,13200.,.00031,.108,.863)

def hatch(enter):
    name='VBoard4' if enter else 'VDoor4'
    r=random(name)
    s=1.054 if enter else .97
    x=blank(s)
    # Glove slips off the locking handle. Two steel dogs release in succession.
    play(x,.0,sleeve(r,.247,.819,.283,1.263),-5.31)
    play(x,.01,click(r,22 if enter else 3,.73),-6.18)
    play(x,.029,dull(r,153.,.012,.331),-4.1)
    play(x,.049,alloy(r,11 if enter else 9,.657),-3.47)
    release=grab('trunk',.722,.273,.581 if enter else .763,103.,9730.,.001,.041)
    play(x,.061,setlevel(release,-6.27,19.))
    play(x,.112,click(r,26 if enter else 4,.572),-2.46)
    play(x,.123,plate(r,217.,.043,.327),-5.02)
    # Counterbalanced hatch, vent and deck contact. The ring settles firmly.
    play(x,.143,drag(r,.231,.671,.324),-6.74)
    play(x,.147,valve(r,.41 if enter else .301,.031,.776),-7.11)
    play(x,.199,sleeve(r,.387,.784,.57,1.24),-7.72)
    play(x,.273,dull(r,124.,.013,.29),-4.68)
    play(x,.284,alloy(r,17 if enter else 14,.587,124.,7410.,.237),-5.78)
    slam=.446 if enter else .363
    latch=grab('trunk',4.301,.461,.514 if enter else .626,34.,7730.,.0005,.119)
    play(x,slam,setlevel(latch,-5.79,19.))
    play(x,slam+.002,alloy(r,6 if enter else 16,.59),-.74)
    play(x,slam+.004,dull(r,88. if enter else 101.,.017,.62),.44)
    play(x,slam+.007,plate(r,134. if enter else 151.,.087,.504),-1.58)
    play(x,slam+.011,plate(r,321. if enter else 357.,.063,.311),-5.79)
    play(x,slam+.041,alloy(r,24 if enter else 9,.56),-3.74)
    play(x,slam+.119,click(r,13 if enter else 27,.614),-4.97)
    play(x,slam+.162,sleeve(r,.31,.858,.537,1.38),-5.89 if enter else -3.76)
    play(x,slam+.211,click(r,21 if enter else 6,.643),-7.39)
    x=eq(x,(89.,1.76,.963),(326.,-.68,.781),(1300.,1.12,.816),(4740.,-2.41,.63))
    return one(name,wet(r,x,1.32),-14.61,-3.11,49.,11600.,.00023,.076,.78)

def track_stop():
    name='VBrake4'
    r=random(name)
    s=1.149
    t=clock(s)
    x=blank(s)
    # Loaded tracks shed speed, slip and come off tension.
    speed=.927-.62*ease(t,.061,.477)-.227*ease(t,.472,.646)
    gate=ease(t,.0,.035)*ease(t,.706,.418)
    run=pull('VTread',t,speed,.744)
    play(x,.0,setlevel(run*gate,-6.31,26.))
    play(x,.005,alloy(r,4,.601),-4.13)
    play(x,.016,valve(r,.714,.012,.843),-.27)
    play(x,.041,skid(r,.529,0),-5.34)
    # Narrow squeal in the final drive, under a wider scrape.
    freq=421.+113.*ease(t,.007,.21)-258.*ease(t,.164,.588)+19.*grain(r,s,8.,37.)
    ang=tau*np.cumsum(freq)/RATE
    squeal=np.sin(ang)+.614*np.sin(2.*ang-.901)+.39*np.sin(3.*ang+.107)
    squeal*=ease(t,.049,.223)*ease(t,.524,.387)*drift(r,s,26.,2.44)
    x+=setlevel(squeal,-10.26,17.)
    play(x,.163,stone(r,'Soil',.819),-7.85)
    play(x,.276,alloy(r,16,.516,89.,5610.,.411),-5.29)
    # Skirt chatter trails the final metal-on-metal squeal, in two bursts.
    hinges=grab('tracks',1.117,.843,.547,293.,7120.,.068,.314)
    play(x,.103,setlevel(hinges,-9.43,27.))
    release=grab('panzer',20.135,.667,.793,758.,8560.,.037,.216)
    play(x,.214,setlevel(release,-11.43,27.))
    play(x,.477,alloy(r,26,.624,223.,6910.,.263),-5.311)
    play(x,.501,dull(r,94.,.023,.49),-2.116)
    play(x,.513,plate(r,121.,.092,.534),-6.55)
    play(x,.571,plate(r,362.,.047,.376),-8.77)
    play(x,.578,valve(r,.491,.02,.913),-5.03)
    play(x,.734,alloy(r,17,.641,127.,5730.,.263),-7.749)
    play(x,.751,dull(r,113.,.014,.29),-6.547)
    x=eq(x,(112.,2.32,1.173),(619.,-1.26,.714),(4310.,-1.791,.737))
    return one(name,microspace(x,r,-18.14,1.43),-14.81,-3.09,36.,13600.,.00022,.086,.81)

def armor_ping():
    name='VHit4'
    r=random(name)
    s=.614
    x=blank(s)
    play(x,.0,shot_tick(r,13740.,.0028),-1.51)
    play(x,.00018,norm(shock(r,.000286,.000061)),-1.34)
    play(x,.00054,alloy(r,8,.789,309.,13900.,.27),-.86)
    play(x,.0011,dull(r,96.,.017,.43),-.27)
    play(x,.0014,plate(r,148.,.063,.441),-2.138)
    play(x,.0021,plate(r,371.,.058,.308),-2.86)
    play(x,.0036,click(r,7,.586),-3.86)
    play(x,.0071,plate(r,81.,.081,.439),-4.611)
    play(x,.0091,alloy(r,13,.612),-5.34)
    play(x,.014,glance(r,.267,False),-9.691)
    play(x,.036,alloy(r,28,.832,741.,8310.,.248),-8.56)
    play(x,.0023,splinter(r,.132,175.,.018),-4.173)
    x+=resound(x,r,s,-23.,.517,.738)
    x=eq(x,(173.,1.729,.93),(681.,-.84,.814),(3210.,1.076,.814),(6370.,-1.821,.598))
    return one(name,x,-15.31,-3.179,57.,15100.,.00017,.072,.894)

def armor_crash():
    name='VCrash4'
    r=random(name)
    s=1.339
    x=blank(s)
    # Broad load into a rigid hull. The external skirts and deck take
    # independent blows and keep rattling after the impact has passed.
    play(x,.0,alloy(r,12,.482),-1.1)
    play(x,.0013,setlevel(mass(r,61.,.393,1.86),-5.51,16.))
    play(x,.0024,plate(r,116.,.126,.711),-2.43)
    play(x,.0036,plate(r,316.,.069,.541),-3.26)
    play(x,.0069,setlevel(roll(r,.891,.128,77.),-7.14,23.))
    play(x,.0146,alloy(r,15,.494),-1.92)
    play(x,.028,splinter(r,.267,192.,.044),-4.72)
    play(x,.042,alloy(r,2,.542),-2.18)
    play(x,.055,dull(r,107.,.019,.518),-2.24)
    play(x,.069,stone(r,'Concrete',.548),-3.79)
    play(x,.078,shards(r,.634),-5.61)
    bend=grab('metal',13.37,.578,.473,92.,5870.,.012,.183)
    play(x,.083,setlevel(bend,-11.06,22.))
    play(x,.105,valve(r,.341,.023,.71),-8.08)
    play(x,.144,alloy(r,18,.567),-3.61)
    play(x,.164,plate(r,83.,.152,.977),-3.42)
    play(x,.219,setlevel(mass(r,91.,.323,1.511),-8.37,14.))
    play(x,.269,alloy(r,8,.514),-3.61)
    play(x,.384,alloy(r,9,.562),-5.41)
    play(x,.427,dull(r,97.,.018,.374),-3.348)
    for j in range(18):
        at=.135+.047*j+r.uniform(-.041,.039)
        part=alloy(r,int(r.choice([7,9,13,19,21,23,25,26,28])),r.uniform(.417,.91),164.,7430.,.247)
        play(x,at,part,-8.41-j*.79+r.uniform(-3.,2.))
    x+=resound(x,r,s,-17.63,1.046,1.29)
    x=eq(x,(91.,2.16,.981),(361.,-.87,.737),(1440.,.79,.891),(4440.,-1.74,.684))
    return one(name,microspace(x,r,-17.91,1.73),-12.31,-2.51,31.,14700.,.00014,.137,1.081)

def build():
    diesel(False)
    diesel(True)
    track_loop()
    crank()
    hatch(True)
    hatch(False)
    track_stop()
    armor_ping()
    armor_crash()
    print('Rendered the Cairn 74 powertrain, running gear and hull',flush=True)

if __name__=='__main__':build()
