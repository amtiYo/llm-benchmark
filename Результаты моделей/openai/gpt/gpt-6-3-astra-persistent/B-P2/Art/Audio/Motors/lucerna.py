"""Lucerna 13. Two separate 12-cylinder diesel banks, waterline exhausts,
marine gear and just enough impeller sound to tie the moving wake to the boat.
"""
from collision import *
from flight import intake,shaft
from scipy.ndimage import uniform_filter1d
from scipy.interpolate import PchipInterpolator

MARINE_CYCLE=8.
WASH_PERIOD=9.125
IDLE_RPM=(630.,645.)
LOAD_RPM=(2280.,2265.)

def orders(name,start,end,hz,sampled,low,high):
    """Match the harmonic comb in a stable recording to a new firing order.
    Use integrated frequency to preserve the shorter individual fluctuations.
    """
    raw=local(name,start,end-start)
    assert abs(duration(raw)-(end-start))<.002
    # Keep overloads in nearby material out of these clean time selections.
    if name=='diesel':assert peak(raw)<.99,(start,end,db(peak(raw)))
    time=np.arange(len(raw))/RATE+start
    curve=PchipInterpolator(*sampled,extrapolate=True)(time)
    curve=uniform_filter1d(curve,count(.341),mode='nearest')
    phase=np.cumsum(curve/hz)-curve[0]/hz
    v=np.interp(np.arange(int(phase[-1])),phase,raw)
    v=color(v,low,high,4)
    root=uniform_filter1d(v*v,count(.219),mode='nearest')
    power=uniform_filter1d(np.sqrt(np.maximum(1.e-14,root)),count(.166),mode='nearest')
    return unit(v[count(.074):]/power[count(.074):])

def join_order(x,y,width=.375,adjust=.049):
    """Find a good comb match and preserve power as the angle changes."""
    n,m=count(width),count(adjust*2.)
    a=x[-n:]
    b=y[:n+m]
    corr=signal.fftconvolve(b,a[::-1],mode='valid')
    energy=np.cumsum(np.r_[0.,b*b])
    corr/=np.sqrt(np.dot(a,a)*(energy[n:]-energy[:-n]))
    j=int(np.argmax(corr))
    theta=easestep(np.linspace(0.,1.,n))*(pi*.5)
    ca,sa=np.cos(theta),np.sin(theta)
    bridge=(ca*a+sa*b[j:j+n])/np.sqrt(1.+2.*ca*sa*np.clip(corr[j],-.53,1.))
    return np.concatenate([x[:-n],bridge,y[j+n:]])

# Tabulated spectral peaks (Hz) from the quietest onboard sections of the
# field recordings. The two isolated engine takes have separate reference orders.
WHEEL=(np.arange(13)+.75,np.array([97.,96.12,97.62,97.25,96.62,97.12,97.38,97.,
        96.88,96.75,96.75,97.,96.62]))
THROB=(np.arange(20)+.75,np.array([158.25,158.38,158.62,158.38,158.25,158.12,158.,
        158.,158.12,158.25,158.25,158.25,158.12,158.38,158.38,158.12,157.88,158.,157.88,158.]))

def field(full):
    s=MARINE_CYCLE
    if full:
        wheel=orders('ferry',1.33,12.347,114.,WHEEL,43.,1081.)
        # The loud source has several incidents of microphone wind. Join
        # only three much steadier sections around the overloaded takes.
        out=orders('diesel',.23,4.963,228.,THROB,63.,2481.)
        out=join_order(out,orders('diesel',8.37,11.27,228.,THROB,63.,2481.))
        out=join_order(out,orders('diesel',13.154,20.231,228.,THROB,63.,2481.))
    else:
        wheel=orders('ferry',1.681,12.233,94.5,WHEEL,49.,1197.)
        out=orders('diesel',13.023,20.192,126.,THROB,43.,1819.)
    return unit(seam(wheel,s,.667,.021)),unit(seam(out,s,.604,.019))

def channel(r,t,full,side):
    """Combustion and exhaust for one V12. Both governors wander a little."""
    s=duration(t)
    rpm=(LOAD_RPM if full else IDLE_RPM)[side]
    n=int(round(rpm*s*.1))
    assert n%12==0
    phase=t*n/s+.127+side*.317
    phase+=(.069 if full else .099)*variation(r,s,.87,.23)
    phase+=(.027 if full else .034)*variation(r,s,2.31,.91)
    phase+=.0077*variation(r,s,11.21,3.39)
    crank=tau*phase/6.
    i=np.floor(phase+.397).astype(int)
    idx=i%n
    cyl=i%12
    # Separate amplitudes, runner lengths and cyclic engine imbalances.
    power=np.array([1.173,.852,.941,1.021,.739,1.092,.996,.973,.876,1.119,.934,1.178])[cyl]
    runner=np.array([.012,.107,.041,.093,.027,.161,.033,.171,.089,.073,.065,.127])[cyl]
    power*=1.+r.normal(.0,.081 if full else .113,n)[idx]
    power*=1.+.043*np.sin(crank*.5+.76)+.037*np.cos(2.*crank-.99)
    power*=flutter(r,s,3.177,.703,.811)
    phase_err=r.normal(.0,.00871 if full else .0156,n)[idx]
    z=phase-i-phase_err
    u=z-runner
    # Paired transom exhausts. The pressure lobe is slightly asymmetric,
    # has a long expansion phase and a smaller returning edge.
    w=.103 if full else .068
    primary=.841*np.exp(-((u+.057)/(.671*w))**2)
    primary+=1.104*np.exp(-((u-.031)/(w*1.173))**2)
    primary-=.971*np.exp(-((u-.194)/(w*1.637))**2)
    primary+=.29*np.exp(-((u-.366)/(w*.796))**2)
    primary*=power*(1.+.093*cyc_noise(r,s,447.,3130.))
    primary=cycle_color(primary,23.1,839. if full else 617.,2)
    # The crossing waterline briefly muffles each opening, with a different
    # air path and pressure reflection on each side of the transom.
    ripple=.517+.184*variation(r,s,1.13,.37)+.067*variation(r,s,4.21,.93)
    cover=easestep(np.clip(ripple,0.,1.))
    path=.00211+.00156*cover+.000371*variation(r,s,3.391)
    reflected=np.interp((np.arange(len(t))-path*RATE)%len(t),np.arange(len(t)+1),np.r_[primary,primary[0]])
    exhaust=primary*(1.-.236*cover)-reflected*(.097+.221*cover)
    for lag,gain in ((.00267,-9.41),(.00411,-12.17),(.00719,-14.62)):
        exhaust+=np.roll(primary,count(lag*(.859 if side else 1.)))*amp(gain)
    exhaust=cycle_eq(exhaust,(97.,2.77,.981),(311.,-2.67,1.437),(489.,-1.11,1.162))
    # A clocked valve tick and a lower, gas-loaded sound at the exhaust seat.
    tick=np.exp(-((z+.088)/.048)**2)+.364*np.exp(-((z-.232)/.058)**2)
    inj=cyc_noise(r,s,817.,2470.,3)+.783*cyc_noise(r,s,2260.,7140.,3)
    inj*=.101+tick*power*1.491
    seat=cyc_noise(r,s,329.,1447.)+.287*cyc_noise(r,s,841.,2110.)
    seat*=.171+power*(.719*np.exp(-((u-.18)/.177)**2)+.116*np.sin(crank*2.+.653))
    # Three-bounce hull resonance, bank rhythm and free crank orders.
    body=blank(s)
    for k,g in ((1,-11.1),(2,-6.7),(3,-1.47),(4,-11.1),(5,-9.57),(6,-.13),
                (8,-10.51),(9,-5.7),(12,-4.71),(15,-9.37),(18,-8.13),(24,-11.11)):
        tone=np.sin(k*crank+r.uniform(-pi,pi)+.138*np.sin(crank+.871)+.082*np.sin(crank*.5))
        body+=tone*amp(g)*flutter(r,s,7.17,1.32)
    body=cycle_color(body,32.,961.,2)
    bubbles=cyc_noise(r,s,82.,341.)+.31*cyc_noise(r,s,251.,1490.)
    bubbles*=(.164+cover**2)*(.73+.173*np.sin(crank*3.+.713))*flutter(r,s,31.,1.27)
    return unit(exhaust),unit(inj),unit(seat),unit(body),unit(bubbles),crank

def power(full):
    name='VDrive6' if full else 'VIdle6'
    r=random(name)
    s=MARINE_CYCLE
    t=clock(s)
    x=blank(s)
    a,b=field(full)
    mix(x,a,2.61 if full else 4.141)
    mix(x,b,.17 if full else 3.871)
    for side in range(2):
        exhaust,inj,seat,body,water,crank=channel(r,t,full,side)
        # Keep the engine mounts and their own transom outlet in the same
        # pressure polarity at the primary order before combining the sides.
        primary=np.exp(-1j*6.*crank)
        if ((primary@body)*np.conj(primary@exhaust)).real<0.:body=-body
        y=blank(s)
        mix(y,exhaust,3.17 if full else 2.41)
        mix(y,inj,-8.13 if full else -10.871)
        mix(y,seat,-3.137 if full else -4.17)
        mix(y,body,-3.51 if full else -3.631)
        mix(y,water,-6.08 if full else -6.914)
        # A pressure-fed intake and reduction whine are independently
        # governed. Their beat drifts apart under acceleration.
        f=((1620.,1641.) if full else (703.,691.))[side]
        whistle=intake(r,t,f,1)
        gearbox=shaft(r,t,(546.7 if full else 184.3)*(1.-.013*side),
            [(1,-1.27),(2,-7.93),(3,-11.77),(5,-16.31)],.0143,2.71)
        mix(y,whistle,-10.98 if full else -16.361)
        mix(y,gearbox,-15.73 if full else -19.86)
        # The marine shaft drives a compact axial-flow impeller. A little
        # of its blade rhythm bleeds into the pressure noise at the intake.
        pump=cyc_noise(r,s,97.,623.)+.691*cyc_noise(r,s,516.,2380.)
        pump*=1.+.177*np.cos(4.*crank+.373)+.079*np.sin(8.*crank)
        mix(y,pump*flutter(r,s,3.27,1.4),-6.11 if full else -8.67)
        mix(x,y,4.02 if not side else 2.797)
        if not side:
            valve=inj
            order=crank
    # Hull and waterline vibration. The sharper running texture comes from
    # the topside field source, through a different filter at each speed.
    engine=tiled(r,'diesel',.17,4.681,s,1.346 if full else .891,437.,6250.)
    mix(x,engine*(1.+.181*np.sin(6.*order-.419)),-2.131 if full else -.16)
    mix(x,tiled(r,'bow',51.47 if full else 87.37,13.173,s,.811 if full else .647,97.,5810.),-9.16 if full else -8.74)
    mix(x,wind(r,s,39.,89.,2.44,1.71),-3.569 if full else -4.137)
    mix(x,wind(r,s,82.,241.,7.14,1.317),-5.144 if full else -7.918)
    mix(x,valve,-11.637 if full else -15.673)
    x=cycle_eq(x,(71.,1.89,1.417),(237.,-.793,1.161),(790.,-.863,.83),(2840.,-2.47,.76))
    if full:
        x=cycle_eq(x,(83.,2.761,.814),(113.,1.037,1.173),(228.,1.13,1.83),(369.,-.817,1.19))
    else:x=cycle_eq(x,(131.,2.71,1.81),(376.,1.16,.83),(2714.,-1.719,.69),(5441.,-2.973,1.377))
    return loop(name,x,-16.77 if full else -17.51,-2.81,30.,13500.,.916,1.53)

def wash():
    """Twin jets eject two sheets. Port and starboard meet in a long,
    fizzing center wake. The ship cuts through a short, irregular chop.
    """
    name='VJetWash'
    r=random(name)
    s=WASH_PERIOD
    t=clock(s)
    x=blank(s)
    # Continuous exterior wash on three different portions of the voyage.
    outside=tiled(r,'bow',88.467,14.18,s,1.219,227.,13910.,.924)
    near=tiled(r,'bow',53.71,13.43,s,.958,187.,13710.,.85)
    lower=tiled(r,'bow',113.83,12.137,s,.624,73.,5110.,.877)
    mix(x,near,1.47)
    mix(x,outside,.89)
    mix(x,lower,1.11)
    # Two pump jets drive the stream near the stern. Keep their broad
    # pressure noise behind the detached spray.
    for side in range(2):
        throat=wind(r,s,128.,467.,2.83,1.33)+.653*wind(r,s,393.,1481.,6.75,1.61)
        blade=osc(t,145.8+1.141*side,.716*variation(r,s,5.63))
        throat*=1.+.117*blade+.058*osc(t,289.4+1.87*side)
        noise=wind(r,s,1260.,5980.,6.35,1.74,4)+.391*wind(r,s,3980.,13210.,9.26,1.83,3)
        stream=throat*1.126+noise*.611
        stream*=flutter(r,s,1.17,1.51,.49)
        mix(x,stream,-1.69-1.071*side)
    # The cavity behind each broken wave fills in after the initial blow.
    # A thin sheet of droplets detaches almost a tenth of a second later.
    crests=blank(s)
    body=blank(s)
    wet_air=blank(s)
    for j in range(14):
        at=(j+r.uniform(-.234,.75))*s/14.
        strength=r.uniform(-8.31,-.17)
        span=r.uniform(.287,.663)
        u=clock(span)
        push=gas(r,span,r.uniform(73.,136.),r.uniform(.035,.077),-3.31,.894)
        rattling=plate(r,r.uniform(74.,161.),r.uniform(.014,.029),.204)
        water=grab('bow',r.uniform(61.11,71.34),span,r.uniform(.79,1.34),378.,12710.,.014,span*.52)
        water*=.71+.36*np.cos(pi*u/span)
        spray=grain(r,span,1150.,5340.,3)+.671*grain(r,span,4110.,11360.,3)
        spray*=ease(u,.0,.068)*ease(u,span,span*.391)*drift(r,span,83.,2.66)
        periodic_play(body,at-.029,setlevel(push,-8.7,23.),strength)
        periodic_play(body,at-.017,rattling,strength-9.78)
        periodic_play(crests,at,rinse(r,.313),strength-3.7)
        periodic_play(crests,at+.013,setlevel(water,-5.7,19.),strength)
        periodic_play(wet_air,at+.061,setlevel(spray,-12.1,14.),strength)
        if j%3==1:
            periodic_play(body,at+.014,alloy(r,17,.647,219.,4030.,.117),strength-16.871)
    # Small air pockets rise in pitch as they collapse. Group larger
    # pockets into short trains displaced from the turbulent jet sheets.
    foam=blank(s)
    for j in range(294):
        at=r.uniform(.0,s)
        f0=r.uniform(413.,1940.)
        gain=r.uniform(-10.4,.1)
        for k in range(r.integers(3,10)):
            f=f0*r.uniform(.671,2.164)
            hold=r.uniform(.0026,.0091)*(1300./f)**.43
            u=clock(hold*6.37)
            d=np.sin(tau*f*(u+r.uniform(.051,.14)*u*u/hold))
            bubble=d*np.exp(-u/hold)*ease(u,0.,hold*.133)
            periodic_play(foam,at+r.exponential(.022),fade(bubble,0.,.002),gain+r.uniform(-4.3,.14))
    mix(x,body,-4.47)
    mix(x,crests,-5.71)
    mix(x,wet_air,-10.264)
    mix(x,foam,-13.98)
    mix(x,wind(r,s,43.,193.,2.76,1.71),-4.19)
    mix(x,wind(r,s,276.,941.,7.14,1.41),-5.01)
    x=cycle_eq(x,(131.,.891,1.041),(388.,-1.171,1.411),(1180.,-1.63,.917),(3250.,-1.011,.741))
    return loop(name,x,-17.811,-3.22,55.,13400.,.767,1.96)

def ignition_stage(r,side):
    """The starter turns the crank, several strokes miss, then the
    governor catches. A separate vent rattle appears under the high idle.
    """
    s=1.417
    x=blank(s)
    t=clock(s)
    run=.373+.033*side
    kick=.592+.011*side
    rpm=149.*ease(t,.013,.124)+36.*ease(t,.128,run)+(811.+33.*side)*ease(t,run,kick)
    rpm-=(366.+18.*side)*ease(t,kick,.934)
    rpm+=12.*grain(r,s,2.1,5.63)+8.61*grain(r,s,7.,12.)
    rpm=np.maximum(.0,rpm)
    p=np.cumsum(rpm/60.)*(tau/RATE)
    wheel=np.sin(p*73.+.71)+.491*np.sin(p*127.+.47)+.647*np.sin(p*49.-.71)
    wheel+=.73*grain(r,s,291.,1980.,2)+.446*grain(r,s,1400.,4930.,2)
    wheel*=ease(t,.003,.073)*ease(t,run+.109,run-.013)
    wheel*=.774+.133*np.cos(p*3.+.411)+.167*np.sin(6.*p)
    play(x,.0,setlevel(wheel,-11.33))
    # Fit the loaded pinion and first combustions of a field recording
    # to the two distinct starts. Keep the starter higher than high idle.
    field=local('starter',.0,1.84)
    pinion=PchipInterpolator([0.,.031,.137,run,kick,.903,1.311,s],
        [0.,.031,.182,.561+.029*side,.731,.954,1.211,1.29])(t)
    measured=np.interp(pinion*RATE,np.arange(len(field)),field)
    measured=color(measured,79.,4990.,3)
    measured=eq(measured,(146.,2.21,.712),(362.,-1.947,.819),(2910.,-2.17,.73))
    measured*=ease(t,.0,.009)*ease(t,s,.837)
    play(x,.0,setlevel(measured,-6.331,31.))
    # A pair of per-cylinder pulse trains catches in the last moments of cranking.
    hiss=grain(r,s,210.,1060.,3)+.511*grain(r,s,953.,3460.,3)
    pressure=.883*np.sin(6.*p)+.667*np.sin(3.*p+.86)+.327*np.sin(12.*p-.314)
    pressure+=.247*np.sin(9.*p+.861)+.361*np.sin(2.*p+.37)
    pressure+=.71*hiss*(.27+.81*np.maximum(.0,np.cos(6.*p-.77))**4)
    pressure*=ease(t,run-.054,kick-.07)*ease(t,s,.83)*drift(r,s,17.,1.031)
    play(x,0.,setlevel(pressure,-10.841,41.))
    for j,u in enumerate((.117,.186,.244,.268,run-.071,run-.024,run+.044)):
        tap=gas(r,.093,113.+j*8.4,.01143,-2.14,.777)
        play(x,u,setlevel(tap,-9.41,12.),(-3.477 if j>3 else -11.713))
        play(x,u+.003,spring(r,371.+j*19.4,.0076),(-11.47 if j>3 else -17.14))
    play(x,run,click(r,1 if side else 7,.627,6910.,.094),-6.341)
    play(x,run+.004,alloy(r,4 if side else 10,.617,102.,7610.,.183),-6.47)
    play(x,run+.007,dull(r,117.,.0211,.463),-3.49)
    play(x,run+.019,plate(r,93.,.0461,.394),-5.38)
    play(x,run+.084,valve(r,.413,.023,.738),-8.74)
    bed=grab('diesel',1.731 if side else 14.339,.827,1.023 if side else .841,176.,5560.,.093,.326)
    play(x,run-.017,setlevel(bed,-11.17,31.))
    bubbles=grab('bow',35.84+.611*side,.73,.676,183.,6130.,.073,.267)
    play(x,run+.013,setlevel(bubbles,-15.71,31.))
    play(x,run+.058,rinse(r,.431),-12.14)
    return setlevel(fade(x,.001,.091),-6.,31.)

def start():
    r=random('VStart6')
    x=blank(1.818)
    play(x,.0,click(r,26,1.12,12500.,.09),-4.41)
    play(x,.009,alloy(r,23,.836,172.,8410.),-7.11)
    play(x,.015,dull(r,282.,.00917,.257),-8.311)
    play(x,.061,ignition_stage(r,0))
    play(x,.237,ignition_stage(r,1),-1.66)
    play(x,.539,alloy(r,9,.537,131.,3430.),-9.38)
    play(x,.687,plate(r,113.,.0677,.474),-5.26)
    play(x,.911,click(r,35,.913,8630.,.109),-7.681)
    play(x,1.07,dull(r,134.,.01971,.263),-5.84)
    play(x,1.083,alloy(r,12,.679,116.,6370.,.147),-8.06)
    play(x,1.197,grab('bow',113.91,.537,.779,339.,8300.,.083,.23)*11.7,-5.19)
    x=eq(x,(113.,1.936,1.11),(397.,.83,.861),(1690.,-1.82,.838),(4910.,-1.076,.617))
    return one('VStart6',wet(r,x,.883),-12.771,-3.71,43.,11800.,end=.091,drive=.741)

def bridge(enter):
    """Wet deck step, grab bar and a sealed aluminum door into the wheelhouse."""
    name='VBoard6' if enter else 'VDoor6'
    r=random(name)
    x=blank(.946 if enter else .913)
    # A hand falls on the guard. Weight shifts onto the next deck rib.
    spray=.009 if enter else .427
    step=.082 if enter else .469
    play(x,.0,sleeve(r,.207,.89,.177,1.26),-5.871)
    play(x,.006,click(r,24 if enter else 9,.817,9370.,.143),-3.78)
    play(x,.024,alloy(r,19 if enter else 26,.851,327.,9100.,.114),-5.44)
    play(x,.031,dull(r,194.,.01131,.244),-3.47)
    play(x,spray,rinse(r,.369),-8.67)
    drops=grab('bow',67.81 if enter else 91.14,.456,1.15,468.,12370.,.017,.189)
    play(x,spray+.021,setlevel(drops,-14.187,21.))
    play(x,step,plate(r,138.,.047,.346),-3.71)
    play(x,step+.003,dull(r,89.,.0219,.341),-1.11)
    play(x,step+.01,alloy(r,15 if enter else 13,.554,86.,4750.,.144),-4.39)
    play(x,step+.074,sleeve(r,.228,.849,.377,1.191),-5.374)
    # Two opposed dogs on a central lever. The seal releases with a hiss.
    release=.149 if enter else .041
    latch=grab('trunk',.722,.174,.924 if enter else .861,161.,9200.,.001,.039)
    play(x,release,setlevel(latch,-7.77,14.))
    play(x,release+.007,alloy(r,4 if enter else 9,.761,143.,8930.,.207),-2.67)
    play(x,release+.011,plate(r,321.,.0346,.213),-6.163)
    play(x,release+.059,alloy(r,17 if enter else 16,.71,96.,6350.,.184),-4.19)
    play(x,release+.071,dull(r,243.,.01491,.373),-4.77)
    play(x,release+.088,valve(r,.236,.014,.716),-8.1)
    play(x,release+.113,drag(r,.231,.837,.446),-7.48)
    play(x,release+.17,sleeve(r,.272,.921,.576,.877),-6.331)
    # The door lands in the rubber gasket. The outer latch and the interior
    # handle strike after the low body of the door has already closed.
    seal=.469 if enter else .323
    stop=grab('trunk',4.299,.337,.724 if enter else .818,57.,5360.,.00068,.141)
    play(x,seal,setlevel(stop,-6.27,19.))
    play(x,seal+.003,dull(r,117.,.01931,.243),-1.14)
    play(x,seal+.009,alloy(r,1 if enter else 8,.746,171.,7630.,.239),-1.471)
    play(x,seal+.011,plate(r,196.,.0761,.373),-2.174)
    play(x,seal+.041,click(r,13 if enter else 27,.813,8310.,.161),-3.331)
    play(x,seal+.073,spring(r,731.,.0168),-5.813)
    if enter:
        play(x,.621,sleeve(r,.293,.834,.579,1.237),-6.136)
        play(x,.701,click(r,26,.889,12910.,.082),-6.717)
        play(x,.712,dull(r,198.,.00941,.246),-4.731)
    else:
        play(x,.541,alloy(r,24,.826,261.,7250.,.119),-6.611)
        play(x,.627,rinse(r,.271),-7.37)
        play(x,.634,dull(r,145.,.0231,.336),-2.711)
        play(x,.657,plate(r,163.,.0413,.246),-4.617)
    x=eq(x,(113.,1.41,.84),(379.,.98,.893),(2310.,-1.62,.874),(5710.,-1.28,.812))
    return one(name,wet(r,x,.841 if enter else 1.17),-14.4,-3.14,53.,11940.,end=.067,drive=.784)

def reverse():
    """Lower two reversing buckets against the jet, then drive the displaced
    water forward along the hull. The engine is already playing separately.
    """
    name='VBrake6'
    r=random(name)
    s=1.186
    t=clock(s)
    x=blank(s)
    play(x,.0,click(r,26,.851,9720.,.084),-4.711)
    play(x,.009,alloy(r,13,.614,113.,7210.,.211),-1.627)
    play(x,.014,dull(r,173.,.01139,.293),-4.173)
    for side in range(2):
        at=.027+.061*side
        u=clock(.376)
        load=ease(u,.0,.054)*ease(u,.364,.236)
        pressure=119.+41.*ease(u,.023,.127)-67.*ease(u,.16,.343)
        play(x,at,actuator(r,pressure,load,7.23),-9.17-.73*side)
        play(x,at+.013,valve(r,.487,.014,.664),-7.39)
        play(x,at+.237,alloy(r,13 if side else 5,.637,94.,5470.,.193),-5.14)
        play(x,at+.251,dull(r,108.,.0189,.251),-3.611)
        play(x,at+.257,plate(r,136.,.0511,.346),-5.617)
        play(x,at+.25,rinse(r,.57),-6.417)
        water=grab('bow',55.91 if side else 87.741,.786,.933 if side else 1.173,221.,12800.,.02,.413)
        play(x,at+.237,setlevel(water,-11.16,19.))
    # The first wave of spray hits the stern, the second rolls past the rails.
    speed=.931-.347*ease(t,.02,.296)+.144*ease(t,.343,.584)-.127*ease(t,.639,.983)
    force=ease(t,.0,.168)*ease(t,s,.469)
    load=pull('VDrive6',t,speed,1.647,68.,1630.)
    x+=setlevel(load*force,-11.41,31.)
    spray=pull('VJetWash',t,speed+.273,5.113,142.,10710.)
    spray*=ease(t,.117,.336)*ease(t,s,.639)
    x+=setlevel(spray,-10.141,31.)
    play(x,.367,setlevel(gas(r,.61,93.,.0714,-3.616,.861),-8.417))
    play(x,.527,rinse(r,.513),-5.61)
    play(x,.548,alloy(r,28,.793,161.,4770.,.154),-8.84)
    play(x,.693,rinse(r,.446),-8.41)
    play(x,.729,plate(r,111.,.0661,.411),-7.193)
    x=eq(x,(137.,1.746,.831),(317.,.84,.717),(3380.,-1.43,.611))
    return one(name,wet(r,x,.691),-14.073,-3.737,49.,11900.,end=.083,drive=.711)

def impact():
    """A sharp strike on the armored cabin and a softer moving deck resonance."""
    name='VHit6'
    r=random(name)
    s=.573
    x=blank(s)
    play(x,.0,shot_tick(r,11630.,.00291),-1.74)
    play(x,.00017,norm(shock(r,.000436,.000059)),-2.36)
    play(x,.00093,alloy(r,12,.771,86.,13430.,.191),-1.17)
    play(x,.0013,dull(r,141.,.01287,.317),-.74)
    play(x,.0023,plate(r,237.,.0729,.514),-1.147)
    play(x,.0037,plate(r,561.,.0498,.403),-3.517)
    play(x,.0061,alloy(r,3,.941,149.,7430.,.143),-5.44)
    play(x,.016,plate(r,117.,.0711,.496),-5.26)
    play(x,.027,glance(r,.197,False),-10.263)
    play(x,.046,rinse(r,.337),-14.48)
    play(x,.083,alloy(r,28,.677,319.,7910.,.176),-13.11)
    x=eq(x,(216.,1.214,.939),(1070.,1.057,.914),(5170.,-1.851,.749))
    return one(name,wet(r,x,1.173),-14.97,-3.41,61.,13900.,.00013,.067,.833)

def collision():
    """Bow impact, plate buckle and water thrown back against the wheelhouse."""
    name='VCrash6'
    r=random(name)
    s=1.383
    x=blank(s)
    play(x,.0,alloy(r,16,.537,63.,11310.,.416),-.64)
    play(x,.0014,setlevel(mass(r,69.,.391,1.74),-5.11))
    play(x,.0017,dull(r,93.,.0187,.51),-.84)
    play(x,.0034,plate(r,108.,.0871,.637),-2.67)
    play(x,.0068,plate(r,251.,.0591,.417),-4.18)
    play(x,.009,setlevel(roll(r,.842,.113,87.),-6.071,26.))
    play(x,.013,alloy(r,8,.444,113.,9810.,.371),-2.43)
    play(x,.021,alloy(r,5,.511,89.,7940.,.313),-3.118)
    play(x,.036,splinter(r,.267,217.,.043),-6.619)
    play(x,.061,dull(r,121.,.0193,.471),-2.381)
    play(x,.068,alloy(r,27,.587,86.,7850.,.311),-5.177)
    play(x,.101,shards(r,.418),-6.71)
    deform=grab('metal',13.37,.581,.614,132.,8310.,.013,.219)
    play(x,.084,setlevel(deform,-11.37,16.))
    play(x,.172,setlevel(mass(r,91.,.323,1.191),-9.57))
    play(x,.18,alloy(r,19,.667,91.,5340.,.227),-4.924)
    play(x,.184,plate(r,131.,.0791,.434),-5.147)
    play(x,.216,rinse(r,.433),-3.71)
    play(x,.271,alloy(r,14,.637,174.,7710.,.206),-6.81)
    wash=grab('bow',136.711,.986,.641,132.,11800.,.043,.39)
    play(x,.239,setlevel(wash,-11.57,19.))
    play(x,.351,rinse(r,.581),-5.716)
    play(x,.367,plate(r,167.,.0647,.413),-7.37)
    play(x,.419,rinse(r,.494),-7.84)
    play(x,.476,alloy(r,23,.643,211.,6210.,.217),-9.661)
    play(x,.698,rinse(r,.476),-10.14)
    play(x,.763,dull(r,103.,.0263,.371),-8.31)
    play(x,.798,plate(r,223.,.0411,.363),-10.731)
    play(x,.012,resound(x,r,s-.014,-18.761,.846,1.184),-.63)
    x=eq(x,(93.,1.871,.793),(197.,.84,1.124),(647.,-.74,.93),(3610.,-1.837,.84))
    return one(name,wet(r,x,1.037),-11.79,-2.936,36.,13600.,.00017,.113,.871)

def build():
    power(False)
    power(True)
    wash()
    start()
    bridge(True)
    bridge(False)
    reverse()
    impact()
    collision()

if __name__=='__main__':build()
