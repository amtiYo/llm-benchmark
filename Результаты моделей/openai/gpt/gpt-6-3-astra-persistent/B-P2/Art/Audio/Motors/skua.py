"""Skua T.9 single-engine turboprop. The two engine loops each contain an
integer number of whole five-bladed propeller revolutions. A third loop
follows airspeed independently and supplies the canopy rush and buffet.
"""
import math
from collision import *
from flight import intake,shaft

PROP_CYCLE=6.
BLADES=5
IDLE_RPM=690.
GOV_RPM=1850.
GUST_PERIOD=8.32
GEAR_TIME=1.15

def field_order(s,full):
    """Stabilize a measured blade-passage curve through a field flyover.
    Map recorded time to integrated propeller phase before resampling. Use
    the receding low order at idle and a different angle's second order
    at flight speed. The upper blade texture is synthesized separately.
    """
    from scipy.interpolate import PchipInterpolator
    from scipy.ndimage import uniform_filter1d
    u=np.array([95.5,95.,93.5,91.5,90.5,92.,91.5,89.,88.5,84.5,82.5,79.5,75.5,
                73.,69.,67.,64.5,62.5,61.4,59.7,58.5,57.7,56.5,55.8,55.3,54.7,
                54.5,54.5,54.,54.,53.5,53.,52.5,52.5,53.,54.])
    measured=np.arange(len(u))*.5+12.2
    hz=GOV_RPM*BLADES/120. if full else IDLE_RPM*BLADES/60.
    start=14.831 if full else 20.317
    end=24.18 if full else 28.373
    source=local('flyprop',start,end-start)
    # A slow pitch curve follows the approach and retreat, leaving natural
    # faster blade-to-blade motion intact. Reject isolated spurious peaks.
    curve=PchipInterpolator(measured,u)(np.arange(len(source))/RATE+start)
    curve=uniform_filter1d(curve,count(.543),mode='nearest')
    phase=np.cumsum(curve/hz)-curve[0]/hz
    y=np.interp(np.arange(int(phase[-1])),phase,source)
    y=color(y,123. if full else 44.,1810. if full else 908.,4)
    if full:y=eq(y,(154.,1.61,1.72),(237.,-1.24,2.4),(440.,2.11,1.51))
    scale=uniform_filter1d(y*y,count(.221),mode='nearest')
    scale=np.sqrt(np.maximum(1.e-10,scale))
    y/=uniform_filter1d(scale,count(.132),mode='nearest')
    assert duration(y)>s+.782,(full,duration(y))
    return unit(seam(y,s,.693,.023))

def propeller(r,t,full):
    """Five slightly different blade passages. Each pressure event broadens
    under load, with a much faster, noisy suction edge near the blade tip.
    """
    s=duration(t)
    revolutions=round((GOV_RPM if full else IDLE_RPM)*s/60.)
    n=revolutions*BLADES
    phase=n*t/s
    phase+=(.027 if full else .047)*variation(r,s,2.23,.38)
    phase+=(.0043 if full else .0091)*variation(r,s,11.31,3.8)
    shaft_phase=phase*tau/BLADES
    event=np.floor(phase+.42).astype(int)
    index=event%BLADES
    p=phase-event-r.normal(0.,.0028 if full else .0048,n)[event%n]
    p-=np.array([.008,-.006,.002,.001,-.004])[index]
    k=np.array([1.019,.972,1.032,.938,1.019])[index]*(1.+r.normal(0.,.041,n)[event%n])
    k*=1.+.037*np.cos(shaft_phase+.331)+.024*np.sin(2.*shaft_phase-.474)
    k*=flutter(r,s,4.027,.511)
    # Unequal leading and trailing lobes, then the reflected edge of the disc.
    w=.109 if full else .087
    blade=(1.143*np.exp(-((p+.057)/w)**2)-.924*np.exp(-((p-.128)/(w*1.28))**2))
    blade+=.226*np.exp(-((p-.286)/(w*.661))**2)
    blade*=k
    blade=cycle_color(blade,33.,1360. if full else 789.)
    # Blade-passage and shaft-order vibration drive the mounts and instrument panel.
    body=blank(s)
    for order,dbv in ((1,-12.),(2,-9.41),(3,-6.11),(4,-11.2),(5,-1.47),(6,-13.1),(8,-16.31),
                      (10,-5.7),(12,-18.14),(15,-9.78),(20,-13.31),(25,-15.71),(30,-17.917)):
        tone=np.sin(order*shaft_phase+r.uniform(-pi,pi)+.161*np.sin(2.*shaft_phase-.631))
        tone*=flutter(r,s,5.63,1.174)
        body+=tone*amp(dbv)
    body=cycle_color(body,34.,1640.,2)
    # Short tip roar and the softer low-frequency wash behind the propeller.
    tip=cyc_noise(r,s,617.,2180.)+.846*cyc_noise(r,s,2040.,5730.,3)+.24*cyc_noise(r,s,4100.,9770.,3)
    pulse=.223+1.336*np.exp(-((p+.026)/.079)**2)+.357*np.exp(-((p-.106)/.177)**2)
    tip*=pulse*k
    wash=cyc_noise(r,s,116.,581.)+.643*cyc_noise(r,s,474.,1310.)
    wash*=(.337+.741*np.exp(-((p-.121)/.227)**2))*k
    return unit(blade),unit(body),unit(tip),unit(wash),p

def power(full):
    name='VDrive5' if full else 'VIdle5'
    r=random(name)
    s=PROP_CYCLE
    t=clock(s)
    x=blank(s)
    blade,body,tip,wash,p=propeller(r,t,full)
    mix(x,blade,1.839 if full else 1.982)
    mix(x,body,-2.641 if full else -3.49)
    mix(x,tip,-5.79 if full else -9.186)
    mix(x,wash,-3.11 if full else -4.81)
    mix(x,field_order(s,full),1.187 if full else .96)
    # Propeller pitch is governed. The gas generator, gearbox and compressor
    # carry a less perfectly locked and higher-pitched sound at both settings.
    if full:
        field=tiled(r,'dash',13.677,8.516,s,1.018,218.,7620.,.79)
        texture=tiled(r,'dash',8.369,5.157,s,1.149,309.,2440.)
        compressor=tiled(r,'turbine',2.584,10.113,s,1.034,914.,6910.)
        reducer=shaft(r,t,717.7,((1,-1.33),(2,-9.1),(3,-14.33)),.0084,2.21)
        whistle=intake(r,t,2743.,1)
        cockpit=tiled(r,'cabin',.332,7.838,s,1.081,46.,610.,.611)
    else:
        field=tiled(r,'dash',25.841,8.329,s,.831,194.,7300.,.631)
        texture=tiled(r,'dash',13.391,8.721,s,.686,357.,2310.,.641)
        compressor=tiled(r,'turbine',4.133,9.026,s,.723,788.,7380.)
        reducer=shaft(r,t,317.47,((1,-.971),(2,-4.73),(3,-8.4),(4,-12.1)),.0128,2.51)
        whistle=intake(r,t,1749.,1)
        cockpit=tiled(r,'cabin',1.336,7.911,s,.817,43.,592.,.691)
    # Avoid a fixed high whine competing with radio traffic.
    field=cycle_eq(field,(4186. if full else 2041.,-5.31,7.46),(1440.,-1.071,.731))
    compressor=cycle_eq(compressor,(2457.,-3.71,2.67),(3160.,-2.67,1.31))
    field*=.939+.426*np.exp(-((p-.191)/.135)**2)
    mix(x,field,3.586 if full else 2.869)
    mix(x,texture,-3.897 if full else -2.644)
    mix(x,compressor,-4.76 if full else -4.13)
    mix(x,reducer,-12.049 if full else -14.57)
    mix(x,whistle,-12.49 if full else -14.41)
    mix(x,cockpit,-6.37 if full else -7.281)
    mix(x,wind(r,s,37.,127.,4.77,1.61),-4.183 if full else -5.933)
    mix(x,wind(r,s,172.,711.,6.86,1.84),-7.47 if full else -8.13)
    mix(x,wind(r,s,2120.,6730.,4.16,1.25),-17.863 if full else -18.33)
    x=cycle_eq(x,(69.,1.51,.849),(157.,1.63,.93),(391.,-1.69,1.27),
               (1730.,-1.91,.737),(3100.,-1.342,1.33),(8460.,-2.84,.616))
    return loop(name,x,-16.86 if full else -17.57,-2.71,30.,12730.,.893,1.491)

def gust():
    """Uncoupled airflow over the canopy and wing roots. Irregular low-frequency
    buffet, short skin rattles and a narrow whistle on the canopy rail.
    """
    name='VGust'
    r=random(name)
    s=GUST_PERIOD
    t=clock(s)
    x=blank(s)
    gust=flutter(r,s,1.166,1.83,.24)
    buffeting=wind(r,s,33.,123.,6.77,1.68)*gust
    wash=wind(r,s,96.,241.,5.11,1.96)+.791*wind(r,s,238.,630.,11.47,1.746)
    air=wind(r,s,512.,1890.,3.77,1.63)+.793*wind(r,s,1820.,6370.,7.14,1.48)
    edge=wind(r,s,3930.,11400.,8.18,1.218)
    field=tiled(r,'flyprop',17.12,8.421,s,.881,241.,1480.,.71)
    cockpit=tiled(r,'cabin',.239,8.87,s,.923,126.,4510.,.84)
    shear=tiled(r,'fast',1.331,9.611,s,.781,538.,8180.,.839)
    mix(x,buffeting,-1.03)
    mix(x,wash,.983)
    mix(x,air*gust,-3.83)
    mix(x,edge,-14.583)
    mix(x,field,-5.78)
    mix(x,cycle_eq(cockpit,(3610.,-4.11,4.01),(1800.,-3.42,3.71)),-5.673)
    mix(x,shear,-3.11)
    # Low rattles skip between fasteners without introducing a hard repeating beat.
    rattle=blank(s)
    for j in range(44):
        start=r.uniform(0.,s)
        freq=r.uniform(157.,318.)
        q=dull(r,freq,.0086,.411)
        amount=r.uniform(-9.01,-3.41)
        periodic_play(rattle,start,q,amount)
        periodic_play(rattle,start+r.uniform(.0047,.0117),q,amount-4.6)
        if j%3==0:
            periodic_play(rattle,start+.0017,alloy(r,int(r.choice([7,13,22,25])),.61,271.,4730.,.154),amount-4.13)
    mix(x,rattle,-18.31)
    whine=shaft(r,t,927.86,((1,-.369),(2,-6.711),(3,-14.633)),.0143,1.39)
    mix(x,whine*flutter(r,s,1.763,2.97),-19.32)
    source=tiled(r,'dash',16.683,7.937,s,.796,271.,6470.)
    diffuser=cycle_color(cockpit,147.,2800.,3)
    mix(x,source,1.21)
    mix(x,diffuser,-2.472)
    x=cycle_eq(x,(63.,.86,.94),(224.,-.71,.91),(1170.,-1.26,.714),(3560.,-1.533,.786))
    return loop(name,x,-18.69,-3.48,33.,13500.,.636,2.628)

def start_turbine():
    """Starter relay, compressed starter spin, light-off and prop governor catch."""
    name='VStart5'
    r=random(name)
    s=1.889
    t=clock(s)
    x=blank(s)
    play(x,.0,click(r,8,.814),-3.3)
    play(x,.012,dull(r,242.,.008,.41),-5.31)
    play(x,.019,alloy(r,19,.791),-4.9)
    play(x,.049,alloy(r,7,.837),-6.44)
    # A small electric starter runs ahead of the compressor. Its pitch
    # jumps briefly as the overrunning clutch releases at light-off.
    starter=.133+.71*ease(t,.033,.345)+.217*ease(t,.347,.484)-.613*ease(t,.538,.741)
    gear=ease(t,.039,.127)*ease(t,.763,.483)
    play(x,.0,actuator(r,31.+187.*starter,gear,7.611,.184),-4.81)
    play(x,.128,drag(r,.159,.961,.267),-8.53)
    for i,at in enumerate([.174,.218,.268,.319,.364,.417]):
        play(x,at,click(r,(14,16,14,16,14,16)[i],.827,8200.),-15.31+i*.211)
        play(x,at+.002,dull(r,186.,.0067,.426),-15.63+i*.286)
    # Acceleration through the lightly loaded stage is faster. Keep the
    # field-recorded intake noise and compressor tones on the same ramp.
    speed=.174+.361*ease(t,.034,.534)+.451*ease(t,.399,1.276)-.068*ease(t,1.163,1.417)
    compressor=ease(t,.024,.313)*ease(t,1.801,1.091)
    field=local('dash',8.63,2.079)
    w=np.interp(np.cumsum(speed),np.arange(len(field)),field)
    w=color(w,287.,8390.,3)
    w=eq(w,(3530.,-2.91,2.73),(2100.,-2.17,1.31))
    x+=setlevel(w*compressor,-3.96,23.)
    drive=1.+.017*grain(r,s,2.1,7.3)
    phase=np.cumsum(speed*drive)*tau/RATE
    whine=np.sin(phase*1721.+.796)+.436*np.sin(phase*3481.)+.266*np.sin(phase*4190.-.613)
    x+=setlevel(whine*compressor,-16.341,23.)
    # Turbine whir lives above the propeller even at low speed.
    turbine=local('turbine',3.371,2.104)
    turbine=np.interp(np.cumsum(speed*1.117),np.arange(len(turbine)),turbine)
    turbine=color(turbine,474.,7400.,3)
    x+=setlevel(turbine*compressor,-7.12,26.)
    # Ignition, chamber surge, and low-frequency engine mounting movement.
    play(x,.346,valve(r,.491,.053,.83),-4.11)
    play(x,.407,dull(r,123.,.017,.413),-6.97)
    play(x,.432,setlevel(gas(r,.697,111.,.224,-3.3,.86),-10.21,34.))
    play(x,.441,alloy(r,13,.756),-7.38)
    play(x,.564,alloy(r,24,.642),-9.17)
    play(x,.734,plate(r,131.,.046,.278),-9.6)
    rate=.124+.26*ease(t,.201,.619)+.691*ease(t,.476,1.238)-.072*ease(t,1.239,1.508)
    mechanical=ease(t,.147,.826)*ease(t,1.831,1.016)
    x+=setlevel(pull('VIdle5',t,rate,.883,33.,12100.)*mechanical,-4.16,33.)
    pressure=np.cumsum(rate)*tau/RATE*(IDLE_RPM*BLADES/60.)
    beat=(1.-np.cos(pressure))**3
    wash=grain(r,s,91.,447.)+.417*grain(r,s,681.,2150.)
    x+=setlevel(beat*wash*mechanical,-12.68,27.)
    x=eq(x,(101.,1.83,.71),(514.,-.941,1.381),(2920.,-1.11,1.141))
    return one(name,microspace(x,r,-20.4,1.07),-14.11,-2.93,33.,13670.,.00024,.079,.863)

def canopy(enter):
    """Webbing, shoulder harness, sliding canopy motor and pressure seal."""
    name='VBoard5' if enter else 'VDoor5'
    r=random(name)
    s=.897 if enter else .852
    t=clock(s)
    x=blank(s)
    pitch=.937 if enter else 1.058
    if enter:
        # The belt pin snaps home before the bubble seals.
        play(x,.0,sleeve(r,.242,1.011,.437,1.441),-2.13)
        play(x,.027,dull(r,136.,.023,.391),-.41)
        play(x,.039,alloy(r,28,.76,149.,8340.),-4.68)
        play(x,.073,drag(r,.143,.914,.381),-5.87)
        play(x,.133,alloy(r,21,.938),-3.87)
        play(x,.151,click(r,15,.941),-2.7)
        play(x,.154,spring(r,1107.,.014),-6.44)
        play(x,.188,alloy(r,20,.986),-3.43)
    else:
        play(x,.0,alloy(r,4,.871),-2.91)
        play(x,.003,click(r,17,.973),-3.83)
        play(x,.026,valve(r,.333,.013,.911),-2.84)
        play(x,.043,dull(r,183.,.016,.356),-2.21)
        play(x,.048,spring(r,552.,.033),-6.33)
        play(x,.098,sleeve(r,.178,.923,.516,1.301),-4.6)
        play(x,.127,alloy(r,23,.831),-6.4)
    start=.092 if enter else .058
    end=.494 if enter else .426
    vel=ease(t,start,start+.113)*ease(t,end,end-.143)
    rpm=(128.+119.*vel+22.*ease(t,end-.167,end-.076))*pitch
    play(x,.0,actuator(r,rpm,vel,3.719,.21),-6.94 if enter else -5.63)
    rail=grab('metal',13.49 if enter else 14.37,s,.846*pitch,183.,5310.,.016,.069)
    x+=setlevel(rail*vel,-11.47,17.)
    play(x,start+.041,drag(r,.273,pitch,.419),-6.81)
    play(x,start+.067,valve(r,.327,.072,.647),-7.83)
    # Trapped air changes as the canopy crosses the lip. Mask the high end
    # of the turbine through the plexiglass in the second half of boarding.
    tint=ease(t,end-.197,end) if enter else ease(t,end,end-.212)
    air=grain(r,s,123.,517.)+.414*grain(r,s,713.,2740.)
    x+=setlevel(air*vel*(1.-.686*tint),-13.12,28.)
    at=end-.023
    slam=grab('trunk',4.306,.333,pitch,76.,4610.,.001,.089)
    play(x,at,setlevel(slam,-7.7 if enter else -10.13,13.))
    play(x,at+.006,plate(r,217. if enter else 239.,.044,.238),-3.51)
    play(x,at+.013,alloy(r,2 if enter else 9,.972),-3.41)
    play(x,at+.016,dull(r,122. if enter else 149.,.021,.336),-.14)
    play(x,at+.052,alloy(r,27 if enter else 25,.873),-4.13)
    if enter:
        play(x,at+.019,valve(r,.275,.023,.61),-6.64)
        play(x,at+.088,alloy(r,22,.864),-3.27)
        play(x,at+.106,click(r,18,.734),-3.92)
        play(x,at+.107,dull(r,229.,.019,.378),-5.14)
        play(x,at+.163,sleeve(r,.127,1.13,.53),-7.16)
    else:
        play(x,at+.071,sleeve(r,.277,1.014,.471,1.146),-3.33)
        play(x,at+.143,click(r,6,.962),-2.17)
        play(x,at+.188,alloy(r,25,.89),-3.36)
        play(x,at+.203,dull(r,159.,.016,.41),-1.33)
    return one(name,wet(r,x,.751),-14.54,-3.08,51.,13900.,.00023,.069,.793)

def retract(up):
    """Tricycle gear. Two clusters of latches, overlapping door and strut
    actuators, wheel spin and pressure buffeting through the exposed bays.
    """
    name='VGearUp' if up else 'VGearDown'
    r=random(name)
    s=GEAR_TIME
    t=clock(s)
    x=blank(s)
    pitch=.824 if up else .763
    # Momentary selector and solenoid. Door rams run a fraction ahead of legs.
    play(x,.0,click(r,1 if up else 7,pitch),-2.33)
    play(x,.012,alloy(r,24 if up else 23,.947),-3.36)
    play(x,.014,dull(r,190.*pitch,.009,.434),-3.98)
    play(x,.037,valve(r,.376,.014,.873),-4.83)
    play(x,.053,alloy(r,7 if up else 3,pitch),-4.46)
    play(x,.068,dull(r,107.,.023,.289),-.934)
    lift=ease(t,.096,.297)*ease(t,.966,.784)
    rush=ease(t,.057,.168)*ease(t,.276,.164)+ease(t,.796,.929)*ease(t,1.017,.931)
    rpm=128.+42.*ease(t,.069,.183)+17.*ease(t,.636,.784)-29.*ease(t,.79,.97)
    rpm+=(-21.34 if up else 23.41)*np.sin(pi*ease(t,.154,.781))
    play(x,.0,actuator(r,rpm,lift,4.87,.163),-2.27)
    play(x,.0,actuator(r,98.+95.*rush,.81*rush,3.56,.18),-6.86)
    for j in range(3):
        at=.074+.018*j+r.uniform(-.005,.003)
        play(x,at,plate(r,(193.,179.,244.)[j],.033,.23),-6.377)
        play(x,at+.004,alloy(r,(8,13,16)[j],pitch,174.,5460.,.227),-4.3-j*1.471)
    spray=grain(r,s,55.,164.)+.646*grain(r,s,216.,481.)+.27*grain(r,s,586.,1930.)
    spray*=drift(r,s,17.,1.671)*lift
    x+=setlevel(spray,-10.11 if up else -8.891,25.)
    rub=grab('metal',13.918 if up else 15.322,s,.741 if up else .911,139.,6480.,.009,.12)
    x+=setlevel(rub*lift,-11.21,17.)
    # Residual spin as the tires disappear. A down cycle carries a loaded
    # spring instead, until each over-center brace seats in succession.
    if up:
        omega=54.1-34.4*ease(t,.047,.821)
        phase=np.cumsum(omega)*tau/RATE
        tire=np.sin(phase)+.61*np.sin(2.*phase-.621)+.436*np.sin(5.*phase)
        tire+=(1.+.64*np.sin(phase))*grain(r,s,141.,617.)
        x+=setlevel(tire*ease(t,.003,.121)*ease(t,.744,.311),-12.31,26.)
        play(x,.328,alloy(r,26,.593),-9.16)
    else:
        play(x,.335,spring(r,379.,.086),-9.77)
        play(x,.538,drag(r,.143,.74,.177),-7.31)
        play(x,.709,spring(r,271.,.076),-7.39)
    play(x,.711,valve(r,.317,.057,.719),-5.8)
    for i,at in enumerate([.797,.823,.859] if up else [.781,.827,.866]):
        p=(.72,.694,.873)[i]
        play(x,at,dull(r,(112.,107.,143.)[i],.018,.319),-.49-i*.914)
        play(x,at+.002,alloy(r,((16,18,6) if up else (10,12,8))[i],p,114.,6830.,.216),-2.48-i*1.311)
        play(x,at+.004,plate(r,(171.,157.,229.)[i],.034,.201),-4.611-i*.77)
    play(x,.923,alloy(r,2 if up else 4,pitch,143.,8920.,.172),-3.16)
    play(x,.946,dull(r,133.*pitch,.018,.376),-.77)
    play(x,.954,alloy(r,27 if up else 28,.827),-4.71)
    play(x,.994,click(r,19 if up else 18,.937),-5.3)
    play(x,1.003,spring(r,1179.,.0097),-8.417)
    x=eq(wet(r,x,.833),(113.,1.611,1.283),(361.,-.978,.87),(2650.,-1.579,.611))
    return one(name,x,-14.37,-3.18,43.,12410.,.00027,.066,.843)

def touchdown():
    """Each main wheel chirps as slip drops. Main and nose oleos follow."""
    name='VBrake5'
    r=random(name)
    s=.913
    x=blank(s)
    t=clock(s)
    for i,at in enumerate([.0,.021,.252]):
        p=(1.,.916,1.237)[i]
        l=(.0,-2.61,-4.961)[i]
        # Excite tire modes and a broad stick-slip rasp while each wheel
        # synchronizes. The smaller nose tire runs faster.
        u=.187/p
        tt=clock(u)
        z=tt/u
        spin=ease(z,.0,.93)**.6
        hz=783.+326.*spin-637.*spin**2+43.*grain(r,u,11.,36.)
        ph=np.cumsum(hz)*tau*p/RATE
        chirp=grain(r,u,413.,2050.,3)+.49*grain(r,u,1610.,5430.)
        chirp+=.673*np.sin(ph)+.458*np.sin(1.173*ph+.759)+.292*np.sin(2.*ph-.853)
        chirp*=ease(z,0.,.086)*ease(z,1.,.39)*drift(r,u,47.,1.97)
        chirp+=.621*grain(r,u,114.,621.)*ease(z,.0,.173)*ease(z,1.,.44)
        play(x,at,setlevel(fade(chirp,.00011,.024),-6.841+l,21.))
        play(x,at+.013,dull(r,93.*p,.024,.369),-.443+l)
        play(x,at+.032,alloy(r,(16,18,8)[i],p*.681,147.,6910.),-4.39+l)
        play(x,at+.035,plate(r,140.*p,.069,.389),-3.68+l)
        play(x,at+.044,valve(r,.391,.019,p*.614),-4.16+l)
        play(x,at+.081,dull(r,138.*p,.017,.441),-2.37+l)
        play(x,at+.193,alloy(r,(24,26,27)[i],p*.721),-6.1+l)
    road=grab('road',32.264,s,1.21,38.,2730.,.037,.316)
    x+=setlevel(road*ease(t,.727,.284),-9.17,33.)
    x+=setlevel(stipple(r,s,131,(460.,3190.),.0024)*ease(t,.011,.078)*ease(t,.735,.317),-13.17,18.)
    play(x,.129,alloy(r,7,.731),-6.11)
    play(x,.147,dull(r,83.,.021,.441),-4.1)
    play(x,.494,spring(r,478.,.033),-6.381)
    x=eq(x,(113.,1.464,1.17),(364.,-.71,.821),(3440.,-1.947,.79))
    return one(name,microspace(x,r,-18.31,.943),-14.14,-3.19,42.,12750.,.00024,.057,.846)

def hit_skin():
    """Thin metal flex and a high, fast ringing cluster through the canopy."""
    name='VHit5'
    r=random(name)
    s=.471
    x=blank(s)
    play(x,.0,shot_tick(r,13731.,.00213),-.81)
    play(x,.00019,norm(shock(r,.000341,.000067)),-1.613)
    play(x,.00067,alloy(r,6,.943),-.437)
    play(x,.0011,dull(r,242.,.012,.311),-.217)
    play(x,.0013,plate(r,291.,.043,.283),-.657)
    play(x,.0016,plate(r,971.,.031,.197),-1.331)
    play(x,.00179,plate(r,1931.,.024,.161,True),-4.431)
    play(x,.004,alloy(r,23,.961),-4.141)
    play(x,.007,plate(r,153.,.053,.337),-3.37)
    play(x,.012,glance(r,.173),-10.433)
    play(x,.018,shards(r,.219),-8.724)
    play(x,.026,spring(r,916.,.023),-9.73)
    x=eq(wet(r,x,.731),(263.,1.23,.936),(1460.,.74,.61),(5630.,-2.51,.71))
    return one(name,x,-15.27,-3.16,67.,15140.,.00013,.067,.883)

def crash_nose():
    name='VCrash5'
    r=random(name)
    s=1.179
    x=blank(s)
    t=clock(s)
    play(x,.0,alloy(r,16,.537),-.718)
    play(x,.0014,setlevel(mass(r,77.,.367,1.714),-4.917))
    play(x,.0023,plate(r,131.,.071,.453),-3.79)
    play(x,.0036,plate(r,279.,.056,.318),-3.6)
    play(x,.006,setlevel(roll(r,.767,.127,133.),-6.71,21.))
    play(x,.012,alloy(r,10,.671),-1.681)
    play(x,.019,splinter(r,.314,184.,.038),-3.416)
    play(x,.025,shards(r,.631,True),-4.191)
    play(x,.033,plate(r,1764.,.041,.31,True),-4.411)
    play(x,.049,alloy(r,12,.697),-2.937)
    play(x,.051,dull(r,136.,.023,.387),-2.49)
    play(x,.071,stone(r,'Concrete',.78),-3.416)
    play(x,.086,valve(r,.476,.017,.731),-4.147)
    play(x,.127,alloy(r,3,.534),-3.961)
    play(x,.166,shards(r,.611),-5.719)
    play(x,.197,setlevel(mass(r,107.,.326,1.237),-8.231))
    fold=grab('metal',13.871,.573,.604,123.,6810.,.013,.216)
    play(x,.064,setlevel(fold,-10.841,19.))
    # A decelerating scrape excites alternating edges of the propeller.
    rate=.537-.466*ease(t,.015,.683)
    motor=pull('VDrive5',t,rate,.913,57.,9180.)
    x+=setlevel(motor*ease(t,.0,.037)*ease(t,.66,.213),-10.47,23.)
    at=.044
    for i in range(13):
        freq=rate[count(at)]*GOV_RPM*BLADES/60.
        pitch=.84-.023*i
        level=-6.93-.617*i+r.uniform(-1.3,1.39)
        play(x,at,alloy(r,int(r.choice([7,13,16,19,23,24,27])),pitch,147.,7460.,.135),level)
        play(x,at+.003,plate(r,326.*pitch,.017,.129),level-.978)
        at+=r.uniform(.984,1.019)/freq
    play(x,.254,dull(r,111.,.027,.61),-4.11)
    play(x,.279,plate(r,227.,.091,.568),-5.63)
    play(x,.331,alloy(r,18,.629),-4.19)
    play(x,.398,dull(r,102.,.018,.714),-5.21)
    play(x,.491,alloy(r,7,.537),-6.71)
    play(x,.517,shards(r,.419),-8.91)
    play(x,.723,alloy(r,23,.583),-11.73)
    x+=resound(x,r,s,-17.413,.864,1.31)
    x=eq(x,(107.,2.11,.987),(437.,-.96,.877),(1510.,.747,.84),(5100.,-2.17,.837))
    return one(name,microspace(x,r,-17.671,1.17),-12.91,-2.69,34.,14600.,.00017,.123,1.013)

def build():
    power(False)
    power(True)
    gust()
    start_turbine()
    canopy(True)
    canopy(False)
    retract(True)
    retract(False)
    touchdown()
    hit_skin()
    crash_nose()
    print('Rendered Skua T.9 engine, canopy, airflow, landing gear, touchdown and damage',flush=True)

if __name__=='__main__':build()
