"""Tramontana Q7. Parallel twin with a continuously variable belt drive."""
from collision import *

RPM=(1350.,3240.,7200.)
CYCLE=8.
REFERENCES=('VIdle7','VMid7','VDrive7')
MIDDLE=('VMid7','midrange',True,.28)


def crank(r,s,k):
    """Two combustion events per cycle. A slight unequal spacing in time
    survives the smooth cross-fade from idle to the high-load engine."""
    t=clock(s)
    turns=round(RPM[k]*s/120.)
    phi=turns*t/s
    phi+=(.069,.044,.024)[k]*variation(r,s,(1.13,1.66,2.7)[k])
    phi+=(.0068,.0043,.0017)[k]*variation(r,s,12.41,4.17)
    phi+=.0013*variation(r,s,29.3,12.8)
    assert np.min(np.diff(phi))>0.
    return phi,turns


def grains(r,key,start,avail,nominal,q,turns,shape,lo,hi):
    """Fit actual pressure pulses to the new throttle band. Extract one
    voiced window per source cycle. Keep their texture at a natural speed as
    the distance between pulses changes. Weighted overlaps close the ring."""
    x=local(key,start,avail)
    assert peak(x)<.992,(key,start)
    env=color(np.sqrt(np.abs(color(x,251.,7150.,3))),nominal*.768,nominal*1.237,4)
    indices=signal.find_peaks(env,distance=round(RATE/nominal*.671))[0]
    indices=indices[(indices>count(.154))&(indices<len(x)-count(.157))]
    assert len(indices)>.73*avail*nominal,(key,len(indices))
    y=blank(duration(q))
    raw=color(x,lo,hi,4)
    # Map each peak onto the corresponding valve contact at variable speed.
    pitch=(turns/duration(q)/nominal)**shape
    cycle_samples=len(q)/turns
    a=np.arange(-round(cycle_samples*.914),round(cycle_samples*.914)+1)
    w=.5+.5*np.cos(pi*a/(cycle_samples*.918))
    levels=np.zeros_like(y)
    order=0
    source=np.arange(len(raw))
    centers=np.interp(np.arange(turns),np.r_[q[-count(.13):]-turns,q,q[:count(.13)]+turns],
                      np.arange(-count(.13),len(q)+count(.13)))
    for j in range(turns):
        if j==0 or order>=len(indices):
            order=int(r.integers(0,max(1,len(indices)//6)))
        anchor=float(indices[order])
        # Include the cyclic phase error at the first event.
        center=int(round(centers[j]))
        at=(center+a)%len(q)
        p=anchor+a*pitch*r.uniform(.989,1.011)
        v=np.interp(p,source,raw)
        v*=w/max(.001,rms(v))
        y[at]+=v
        levels[at]+=w*w
        order+=1
    assert np.min(levels)>.15
    return unit(y/np.sqrt(levels))


def pipes(r,q,turns,k):
    """Pressure, runner return, airbox and valve train share crank phase."""
    s=duration(q)
    y=blank(s)
    valve=blank(s)
    flow=blank(s)
    hz=turns/s
    drift_db=(.96,.81,.62)[k]
    for j,offset in enumerate((0.,.375)):
        local_phase=q-offset
        event=np.floor(local_phase+.43).astype(int)
        idx=event%turns
        jitter=r.normal(0.,(.0041,.0026,.00116)[k],turns)
        z=local_phase-event-jitter[idx]
        power=r.uniform(.841,1.143,turns)[idx]*(.828 if j else 1.)
        width=(.019,.031,.048)[k]
        pulse=np.exp(-(z/width)**2)-.586*np.exp(-((z-width*1.949)/(width*1.41))**2)
        pulse+=.307*np.exp(-((z-width*3.77)/(width*1.17))**2)
        pulse*=power
        for dt,scale in ((.00131,.574),(.00291,-.311),(.00423,.372)):
            pulse+=np.roll(pulse,count(dt*(1.+j*.173)))*scale
        y+=pulse
        valve+=power*(np.exp(-((z+.114)/.012)**2)+.55*np.exp(-((z-.232)/.024)**2))
        flow+=power*(np.exp(-((z+.063)/.074)**2)+.66*np.exp(-((z-.063)/.114)**2))
    t=clock(s)
    # Coupled rotations of crankshaft, belt and clutch basket.
    rpm=2.*tau*q
    case=.632*np.sin(rpm+.614)+.73*np.sin(rpm*2.-.364)+.481*np.sin(rpm*3.+.233)
    case+=.281*np.sin(rpm*.5-.79)+.342*np.sin(rpm*1.5+1.191)
    case*=flutter(r,s,7.,drift_db)
    x=blank(s)
    mix(x,cycle_color(y,31.,(523.,837.,1510.)[k],2),.0)
    mix(x,cycle_color(case,33.,613.,2),(-5.73,-5.43,-5.84)[k])
    note=(79.,108.,156.)[k]
    x=cycle_eq(x,(note,2.37,1.23),(184.,-.41,1.137),(351.,1.61,.71))
    x=unit(x)
    hiss=.752*wind(r,s,154.,617.,13.,1.1)+.648*wind(r,s,479.,2130.,9.,1.3)
    hiss+=.23*wind(r,s,1840.,7630.,13.,1.84)
    mix(x,hiss*(.386+flow),(-8.04,-6.84,-5.64)[k])
    tick=wind(r,s,628.,4610.,17.,1.62)+.48*wind(r,s,3330.,9930.,22.,1.81)
    mix(x,tick*(.099+valve),(-13.37,-14.5,-15.58)[k])
    # Belt whirr follows the primary variator, with faint bearing noise.
    whine=(376.,698.,1556.)[k]
    p=tau*t*round(whine*s)/s+(q-hz*t)*tau*(whine/hz)
    p+=.116*variation(r,s,18.75)
    belt=np.sin(p)+.42*np.sin(2.*p+.41)+.29*np.sin(p+rpm-.61)
    belt+=.628*wind(r,s,whine*.83,whine*1.18,13.,1.73,3)
    mix(x,belt*flutter(r,s,4.1,2.56),(-23.41,-18.68,-17.38)[k])
    return x


def loop_quad(k):
    s=CYCLE
    name=REFERENCES[k]
    r=random(name)
    q,n=crank(r,s,k)
    y=blank(s)
    mix(y,pipes(r,q,n,k),(-3.24,-3.47,-1.421)[k])
    if k==0:
        airbox=tiled(r,'twin',40.132,12.76,s,.891,49.,8540.)
        body=grains(r,'twin',23.24,11.02,12.66,q,n,.91,44.,7180.)
        case=grains(r,'four',.24,5.19,13.16,q+.331,n,.511,211.,8460.)
        rasp=tiled(r,'quad',3.84,7.63,s,1.026,241.,9340.)
    elif k==1:
        airbox=tiled(r,'trail',194.182,11.136,s,.945,49.,9110.)
        body=grains(r,'trail',193.146,12.061,28.46,q,n,.862,57.,8190.)
        case=grains(r,'twin',41.3,12.84,12.68,q+.371,n,.41,177.,9340.)
        rasp=tiled(r,'quad',12.22,4.38,s,1.302,301.,9970.)
    else:
        airbox=tiled(r,'trail',52.89,5.47,s,1.836,57.,9130.)
        body=grains(r,'trail',51.914,7.04,32.13,q,n,.79,69.,9280.)
        case=grains(r,'trail',193.76,11.228,28.46,q+.369,n,.731,175.,10610.)
        rasp=tiled(r,'quad',14.786,2.173,s,1.668,380.,9310.)
    mix(y,body,(-.37,-.46,-1.13)[k])
    mix(y,airbox,(-1.36,-.85,-3.77)[k])
    if k==2:
        low=np.sin(2.*tau*q-.432)+.372*np.sin(tau*q+.31)
        low+=.629*wind(r,s,51.,139.,17.,1.62,3)
        mix(y,low*flutter(r,s,13.,1.68),-4.77)
    mix(y,case,(-4.81,-4.41,-4.11)[k])
    mix(y,rasp,(-10.31,-8.39,-7.37)[k])
    y=cycle_eq(y,(41.,-2.27,.863),(89.,1.17,.733),(253.,-.973,.779),
               (1281.,1.436,.79),(2710.,-1.11,1.18),(5923.,-1.34,.83))
    for delay,lev in ((.00231,-17.1),(.00621,-17.4),(.01131,-21.5)):
        y+=np.roll(y,count(delay))*amp(lev)
    return loop(name,y,(-18.13,-17.67,-17.24)[k],-2.87,33.,14500.,.87,1.74)

SHARED={'Foley':('deck','earth','coat','gravel')}


def start():
    name='VStart7'
    r=random(name)
    s=1.583
    t=clock(s)
    x=blank(s)
    # Weatherproof rocker, solenoid, starter, then two irregular catches.
    play(x,.0002,click(r,1,1.228,9600.),-4.1)
    play(x,.014,alloy(r,19,1.216,293.,8710.,.137),-8.67)
    play(x,.033,dull(r,293.,.013,.81),-7.03)
    play(x,.041,alloy(r,20,.783,138.,7260.,.149),-4.47)
    starter=grab('quad',.116,.27,1.192,101.,12300.,.002,.068)
    play(x,.041,setlevel(starter,-8.14,17.))
    catch=grab('quad',.871,1.432,1.12,57.,10540.,.071,.341)
    play(x,.086,setlevel(catch,-6.41,23.))
    twin=grab('twin',7.303,1.438,1.066,94.,8810.,.007,.443)
    play(x,.074,setlevel(twin,-8.14,21.))
    gate=ease(t,.047,.097)*ease(t,.662,.501)
    rate=36.+43.*ease(t,.05,.154)+9.*ease(t,.247,.473)+24.*ease(t,.49,.665)
    rate+=3.8*np.sin(tau*5.96*t+.132)
    motor=actuator(r,rate,gate,8.43)
    play(x,0.,motor,-4.81)
    burst=ease(t,.49,.663)*ease(t,1.46,1.02)
    rate=.69+.61*ease(t,.474,.707)-.312*ease(t,.776,1.31)
    exhaust=pull('VIdle7',t,rate,.421,38.,7940.)
    play(x,0.,setlevel(exhaust*burst,-7.46,31.))
    for j,d in enumerate((.495,.603,.664)):
        play(x,d,setlevel(mass(r,103.+j*18.,.167,.71),-9.+j*.87))
    play(x,.614,alloy(r,23,.933,248.,10960.,.218),-12.18)
    return one(name,microspace(x,r,-16.47,.847),-14.11,-3.22,hpf=36.,end=.18,drive=.718)


def ride(board):
    name='VBoard7' if board else 'VDoor7'
    r=random(name)
    s=.919 if board else .847
    x=blank(s)
    a=.004 if board else .327
    b=.342 if board else .046
    # Open saddle. One boot catches the foot grate and the seat compresses
    # under the rider as their sling and glove brush the fuel cover.
    grate=borrow('Foley','deck',3.2786 if board else 6.5479,.313,1.17 if board else 1.047,133.,9730.,.001,.076)
    play(x,a,setlevel(grate,-7.16,8.))
    play(x,a+.003,alloy(r,15,.831,129.,8120.,.219),-8.74)
    play(x,a+.017,plate(r,303.,.044,.34),-9.17)
    play(x,a+.028,dull(r,136.,.023,.61),-6.2)
    cloth=borrow('Foley','coat',6.08 if board else 2.77,.493,1.177,184.,10470.,.016,.134)
    play(x,.027,setlevel(cloth,-8.13,19.))
    play(x,.064,sleeve(r,.354,1.08,.46,.96),-4.83)
    sweep=borrow('Foley','coat',1.121 if board else 6.691,.387,.838,154.,11300.,.02,.067)
    play(x,.313 if board else .213,setlevel(sweep,-10.67,16.))
    play(x,b,drag(r,.273,1.047,.49),-8.13)
    play(x,b+.021,alloy(r,9,1.187,338.,8610.,.127),-8.61)
    play(x,b+.049,dull(r,106. if board else 138.,.046,.39),-4.51)
    play(x,b+.054,setlevel(mass(r,86.,.174,1.2),-12.04))
    play(x,b+.098,spring(r,350.,.033),-9.16)
    play(x,b+.114,sleeve(r,.234,.914,.21,.76),-6.51)
    if board:
        play(x,.624,click(r,6,.844,10240.),-6.73)
        play(x,.636,dull(r,198.,.014,.73),-9.34)
        play(x,.687,alloy(r,27,1.182,470.,8110.,.137),-12.11)
    else:
        step=borrow('Foley','earth',1.5007,.27,.917,93.,10890.,.002,.052)
        play(x,.528,setlevel(step,-6.21,17.))
        play(x,.532,dull(r,104.,.034,.51),-2.64)
        play(x,.547,sleeve(r,.237,1.23,.42,1.17),-7.9)
    y=eq(x,(245.,-2.84,.77),(1422.,.92,.88))
    return one(name,microspace(y,r,-17.29,.819),-14.54,-3.61,hpf=68.,end=.091,drive=.647)


def brake():
    name='VBrake7'
    r=random(name)
    s=.853
    x=blank(s)
    t=clock(s)
    v=1.-ease(t,.03,.644)
    play(x,.0,skid(r,.557,3),-1.67)
    play(x,.011,click(r,3,.738,8710.),-7.62)
    play(x,.031,alloy(r,14,1.084,187.,8460.,.179),-8.6)
    road=borrow('Foley','gravel',4.799,.627,.757,183.,11630.,.006,.214)
    play(x,.033,setlevel(road,-7.67,18.))
    # Tire knobs lose their rhythm and the deck rebounds.
    spin=tau*np.cumsum(138.*v+29.)/RATE
    scrub=grain(r,s,117.,779.,2)+.773*grain(r,s,1030.,4410.,2)
    scrub*=ease(t,.0,.09)*ease(t,.661,.241)*(.73+.34*np.sin(spin))
    play(x,.0,setlevel(scrub,-12.1,19.))
    play(x,.243,dull(r,117.,.031,.54),-4.37)
    play(x,.249,spring(r,325.,.047),-7.42)
    play(x,.381,alloy(r,27,.811,147.,9640.,.24),-5.73)
    play(x,.427,dull(r,137.,.026,.31),-5.41)
    play(x,.479,alloy(r,8,.761,187.,9910.,.22),-7.41)
    return one(name,microspace(x,r,-18.34,.873),-14.21,-3.34,hpf=54.,end=.137)


def hit():
    name='VHit7'
    r=random(name)
    s=.592
    x=blank(s)
    play(x,.0001,alloy(r,12,.894,127.,11800.),-.347)
    play(x,.0011,plate(r,213.,.062,.427),.713)
    play(x,.0037,dull(r,149.,.022,.88),.611)
    play(x,.006,setlevel(mass(r,128.,.18,.881),-8.7))
    play(x,.012,alloy(r,24,.641,132.,12600.),-4.52)
    play(x,.0144,spring(r,417.,.056),-4.73)
    play(x,.0441,alloy(r,6,1.019,731.,10730.,.163),-11.21)
    play(x,.0873,alloy(r,7,1.104,336.,10400.,.282),-9.71)
    play(x,.131,plate(r,345.,.073,.328),-8.76)
    flex=borrow('Destruction','sheet',3.097,.256,.752,271.,11450.,.0004,.153)
    play(x,.006,setlevel(flex,-10.13,11.))
    return one(name,microspace(x,r,-15.31,.748),-12.68,-2.87,hpf=61.,end=.118,drive=.818)


def crash():
    name='VCrash7'
    r=random(name)
    s=1.343
    x=blank(s)
    play(x,.0002,alloy(r,12,.663),.3)
    play(x,.0023,alloy(r,5,.527),.61)
    play(x,.0034,plate(r,151.,.121,.613),-.83)
    play(x,.0071,setlevel(mass(r,86.,.337,1.48),-2.81))
    play(x,.0091,dull(r,119.,.043,.381),-1.51)
    play(x,.016,spring(r,277.,.084),-5.14)
    fold=borrow('Destruction','sheet',5.0706,.841,.92,147.,10400.,.001,.22)
    play(x,.027,setlevel(fold,-9.41,21.))
    rack=borrow('Destruction','scrap',10.817,.807,.914,182.,11470.,.001,.281)
    play(x,.048,setlevel(rack,-8.61,18.))
    play(x,.106,plate(r,233.,.077,.441),-6.54)
    play(x,.119,dull(r,138.,.029,.418),-5.93)
    play(x,.153,alloy(r,10,.82),-7.36)
    play(x,.231,spring(r,387.,.043),-9.14)
    for j in range(12):
        at=.32+r.uniform(0.,.554)
        play(x,at,alloy(r,int(r.choice([7,9,23,26])),r.uniform(.82,1.37),470.,11700.,.166),-9.4-13.*at)
    body=grab('trunk',4.307,.543,.538,69.,1230.,.001,.247)
    play(x,.072,setlevel(body,-6.73,23.))
    play(x,.093,setlevel(roll(r,.412,.092,94.),-11.37,17.))
    play(x,.281,dull(r,106.,.036,.72),-4.38)
    play(x,.314,plate(r,204.,.074,.34),-8.31)
    x=eq(x,(1121.,-2.3,.73),(357.,1.6,.81),(3781.,-2.6,.741))
    early=microspace(x,r,-14.27,.942)
    early+=resound(x[:count(.359)],r,s,-21.24,.84,.83)
    return one(name,early,-12.31,-2.74,hpf=42.,high=15700.,end=.177,drive=.822)


def build():
    for k in range(3):loop_quad(k)
    start()
    ride(True)
    ride(False)
    brake()
    hit()
    crash()


if __name__=='__main__':build()
