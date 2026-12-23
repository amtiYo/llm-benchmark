"""Ponte Alto crossing. Original bridge motion, relay, bell and hard stop cues."""
from controls import *

SHARED={"Destruction":("creak","scrap","sheet")}
GATE=1.65
STROKE=6.6
PULSE=.76
BANK=(
    ('VSpanRelay','bridge relay',False,.31),
    ('VSpanBell','bridge bell',False,.40),
    ('VSpanGate','crossing gates',False,.38),
    ('VSpanDrive','bridge hydraulics',True,.37),
    ('VSpanHigh','upper stop',False,.54),
    ('VSpanLow','lower stop',False,.60),
)

def rack(x,r,tilt=1.,body=-13.6,tail=-18.7):
    """Early lateral returns from the trusses, a low deck and a softer quay."""
    y=microspace(x,r,-16.3,1.81*tilt)
    m=np.array([.00827,.02132,.03836,.07620,.09617,.15189,.17921,.23917])
    for j,d in enumerate(m):
        v=color(x,130./tilt,6300./(1.+d*10.4),2)*(-1 if j in (0,2,5,6) else 1)
        play(y,d*tilt,v,body-.84*j)
    ir=blank(.817*tilt)
    t=clock(duration(ir))
    a=grain(r,duration(ir),84./tilt,2480.,2)+.18*grain(r,duration(ir),2620.,5530.,2)
    a*=ease(t,.033*tilt,.112*tilt)*np.exp(-t/(.134*tilt))
    ir+=a/np.sqrt(a@a)
    y+=signal.fftconvolve(x,ir)[:len(y)]*amp(tail)
    return y


def relay():
    name='VSpanRelay'
    r=random(name)
    x=blank(.482)
    t=clock(duration(x))
    # Finger contact and detent lead the heavy switch enclosed under the panel.
    play(x,.0003,click(r,1,1.184),-6.73)
    play(x,.004,alloy(r,19,.899,267.,8770.),-8.3)
    play(x,.011,dull(r,411.,.007,.82),-6.9)
    bolt=grab('trunk',.722,.186,1.338,154.,9640.,.0004,.042)
    play(x,.026,setlevel(bolt,-7.3,9.))
    play(x,.031,alloy(r,3,.78,144.,11200.),-4.11)
    play(x,.0323,plate(r,371.,.019,.136),-3.1)
    play(x,.0418,alloy(r,25,.66,332.,10200.),-8.14)
    play(x,.054,dull(r,191.,.015,.76),-2.)
    pull=ease(t,.014,.028)*ease(t,.189,.044)
    coil=(np.sin(t*tau*99.83)+.39*np.sin(t*tau*199.66)+.24*np.sin(t*tau*398.61))
    coil+=.48*grain(r,duration(x),348.,1530.)
    play(x,0.,setlevel(coil*pull,-17.1))
    play(x,.079,click(r,6,.762),-9.17)
    play(x,.111,spring(r,403.,.024),-10.89)
    play(x,.182,alloy(r,10,1.267,713.,9670.,.176),-13.6)
    return one(name,microspace(x,r,-17.1,.71),-13.42,hpf=76.,end=.079)


def gong():
    name='VSpanBell'
    r=random(name)
    s=1.097
    x=blank(s)
    t=clock(s)
    # The armature sounds a few milliseconds before a single off-axis strike.
    play(x,.0002,alloy(r,26,1.173,277.,11040.,.15),-11.19)
    play(x,.0081,click(r,7,1.276),-13.93)
    play(x,.0147,alloy(r,2,1.182,470.,12830.,.126),-4.4)
    play(x,.0156,plate(r,614.,.022,.195),-9.3)
    # A thin bronze shell splits slightly along each of its principal axes.
    # Mode decay shortens with frequency. The lower struck note can continue
    # softly behind the next strike without chorus or a phase-locked click.
    t=np.maximum(t-.0152,0.)
    p=tau*t
    body=blank(s)
    for f,level,life,split in [
        (403.4,-12.,.188,1.44),(711.6,-2.14,.271,3.83),
        (1049.2,0.,.218,6.52),(1632.4,-5.69,.184,9.21),
        (2129.7,-9.41,.108,5.63),(2715.5,-11.27,.091,10.47),
        (3146.2,-11.73,.058,16.9),(4231.7,-14.5,.061,9.43),
        (5342.5,-17.67,.031,23.1),(6841.,-20.11,.023,12.12)]:
        bend=.094*np.exp(-t/.008)
        a=np.sin(p*f+bend+r.uniform(-.51,.51))
        b=np.sin(p*(f+split)-bend+r.uniform(-1.,1.))
        body+=(a+.483*b)*np.exp(-t/life)*amp(level)
    body*=ease(t,.0,.00034)
    play(x,0.,setlevel(body,-6.5,20.))
    play(x,.061,alloy(r,9,1.03,414.,8430.,.151),-13.23)
    play(x,.093,spring(r,482.,.031),-12.47)
    play(x,.145,alloy(r,21,.764,160.,7940.,.176),-15.31)
    y=rack(x,r,.92,-13.1,-15.71)
    y=eq(y,(1013.,-1.42,.817),(2222.,-1.76,1.34),(4724.,-1.54,.8))
    return one(name,y,-14.24,-3.18,hpf=128.,high=12600.,drive=.49,end=.193)


def crossing():
    name='VSpanGate'
    r=random(name)
    s=GATE
    t=clock(s)
    x=blank(s)
    play(x,.0003,alloy(r,17,.74,144.,11700.),-5.3)
    play(x,.0073,dull(r,181.,.016,.87),-3.57)
    play(x,.023,alloy(r,9,.641),-3.67)
    play(x,.041,plate(r,238.,.056,.38),-4.63)
    # Gear motor spools while the arm is still vertical. Gravity takes over,
    # then the clutch comes off at the horizontal rubber stop.
    speed=ease(t,.046,.262)*ease(t,1.525,1.284)
    torque=.74+.32*ease(t,.09,.75)+.16*ease(t,1.067,1.296)
    current=ease(t,.023,.163)*ease(t,1.551,1.303)
    base=53.+87.*speed+17.*ease(t,.39,.893)-22.*ease(t,1.17,1.493)
    play(x,0.,actuator(r,base,current*torque,6.18),-7.57)
    drive=np.cumsum((base*7.824+1.371*grain(r,s,4.,14.))*(tau/RATE))
    whirr=np.sin(drive)+.667*np.sin(1.973*drive+.78)+.227*np.sin(3.017*drive-.991)
    whirr*=current*drift(r,s,26.,2.34)
    play(x,0.,setlevel(whirr,-15.58))
    travel=norm(np.cumsum(speed))
    crack=grab('metal',13.832,s,.837,121.,6340.,.018,.16)
    play(x,0.,setlevel(crack*speed*torque,-12.43,18.))
    hinge=grab('metal',47.837,s,.632,277.,7380.,.09,.275)
    play(x,0.,setlevel(hinge*speed,-15.21,17.))
    # The arm squeaks under load before dropping onto the end rubber.
    pivot=borrow('Destruction','creak',4.291,.931,.723,147.,9270.,.017,.19)
    play(x,.147,setlevel(pivot,-12.1,17.))
    pivot=borrow('Destruction','creak',20.046,.463,.541,119.,7160.,.013,.064)
    play(x,.949,setlevel(pivot,-11.63,19.))
    hanger=borrow('Destruction','scrap',4.709,.431,.641,368.,8930.,.019,.136)
    play(x,1.171,setlevel(hanger,-13.49))
    # Loose hangers follow the arm and run over the toothed travel guide.
    for j in range(19):
        at=t[np.searchsorted(travel,(j+r.uniform(.26,.86))/19.)]
        play(x,at,alloy(r,int(r.choice([7,9,19,21])),r.uniform(.668,1.26),438.,6740.,.092),r.uniform(-23.3,-15.2))
    play(x,1.412,alloy(r,20,.617),-10.87)
    play(x,1.491,alloy(r,1,.639,86.,9110.,.19),-2.37)
    play(x,1.495,dull(r,119.,.029,.71),-2.123)
    play(x,1.496,plate(r,167.,.087,.232),-3.14)
    catch=grab('trunk',4.307,.212,.964,72.,6710.,.0006,.066)
    play(x,1.495,setlevel(catch,-8.87))
    play(x,1.519,alloy(r,13,.83),-4.63)
    play(x,1.566,click(r,10,.947),-8.6)
    play(x,1.592,spring(r,271.,.034),-12.16)
    return one(name,rack(x,r,.754,-17.17,-16.67),-13.7,hpf=57.,drive=.765,end=.051)


def carriage(r,s,revs,companion):
    # The two hydraulic groups share a mains frequency. Shaft slip changes
    # their phase and the load on individual vanes.
    t=clock(s)
    shaft=t*tau*revs/s
    shaft+=.206*variation(r,s,.87)+.033*variation(r,s,4.6)+.004*variation(r,s,23.)
    power=flutter(r,s,1.1,.867)*flutter(r,s,7.,.62)
    vane=shaft*9.+.27*np.sin(shaft-.83)
    pinion=shaft*(23. if companion else 27.)+.154*np.sin(shaft*2.+.17)
    y=blank(s)
    casing=blank(s)
    for k,g in ((2,0.),(3,-1.7),(4,-4.23),(5,-4.57),(7,-8.93),(11,-13.31)):
        casing+=np.sin(shaft*k+r.uniform(-pi,pi))*amp(g)
    mix(y,casing*power,-1.41)
    motor=.731*np.sin(vane)+.27*np.sin(2.*vane+.671)+.184*np.sin(4.*vane+1.673)
    whine=np.sin(pinion+.237)+.561*np.sin(2.*pinion-.227)+.243*np.sin(3.*pinion-.632)
    whine+=.316*np.sin(pinion+shaft-.44)+.243*np.sin(pinion-2.*shaft+1.31)
    whine*=.831+.176*np.sin(shaft*3.+.31)+.146*np.sin(vane-.91)
    mix(y,motor*power,-4.11)
    mix(y,whine*flutter(r,s,5.48,1.92),-5.48)
    oil=.677*wind(r,s,93.,480.,5.7,1.41)+.55*wind(r,s,498.,1740.,3.31,1.73)
    oil+=.172*wind(r,s,1740.,6170.,17.43,2.1)
    oil*=power*(1.+.27*np.sin(vane)+.23*np.sin(shaft*3.-.37))
    mix(y,oil,.67)
    return y


def drive():
    name='VSpanDrive'
    r=random(name)
    s=STROKE
    t=clock(s)
    y=blank(s)
    mix(y,carriage(r,s,163,False))
    mix(y,carriage(r,s,161,True),-2.67)
    core=osc(t,100.)+.741*osc(t,50.,.371)+.291*osc(t,300.,1.211)
    mix(y,core*flutter(r,s,2.4,.719),-9.16)
    mix(y,tiled(r,'tracks',.887,9.432,s,.597,57.,913.),-4.28)
    mix(y,tiled(r,'turbine',3.24,8.5,s,.679,324.,6690.),-7.11)
    mix(y,tiled(r,'metal',13.218,3.8,s,.634,169.,4136.),-8.6)
    # A slow bearing flex is followed by the smaller chatter of the end rails.
    q=variation(r,s,1.81)
    p=t*tau*round(348.37*s)/s+2.17*variation(r,s,3.21)+.173*variation(r,s,69.)
    bearing=np.sin(p)+.54*np.sin(p*2.+.54)+.33*np.sin(p*3.+.861)
    flex=(bearing+.52*wind(r,s,314.,1790.,32.,1.8))*(.043+ease(q,.67,2.38))
    mix(y,flex,-13.111)
    for i in range(28):
        at=(i+r.uniform(.07,.93))*s/28.
        key=int(r.choice((1,5,9,10,14,17,18,24)))
        h=alloy(r,key,r.uniform(.314,.633),91.,4610.)
        periodic_play(y,at,h,r.uniform(-10.2,-4.17))
        if i%7==4:
            periodic_play(y,at+.013,plate(r,105.,.131,.66),-4.14)
            periodic_play(y,at+.041,dull(r,109.,.037,.61),-4.73)
    y=cycle_eq(y,(66.,1.713,.786),(465.,-1.383,.734),(974.,1.632,.687),(2532.,-1.93,1.14))
    for delay,weight in ((.00671,-16.31),(.0138,-20.4),(.0218,-18.48),(.0377,-22.39)):
        y+=amp(weight)*np.roll(y,count(delay))
    return loop(name,y,-17.72,-2.91,31.,12600.,.73,1.75)


def landing(high):
    name='VSpanHigh' if high else 'VSpanLow'
    r=random(name)
    s=1.893 if high else 2.341
    x=blank(s)
    speed=1.09 if high else .878
    at=.011 if high else .016
    # Massive stops press the whole section into motion. Secondary joints
    # answer one by one down the deck as the two trusses unload.
    play(x,.0001,alloy(r,24,.718*speed,274.,10500.),-4.)
    play(x,.004,alloy(r,12,.491*speed,61.,9270.),-1.43)
    play(x,at,alloy(r,16,.339*speed,46.,8940.),.43)
    play(x,at+.00031,plate(r,127.*speed,.141,s*.561),-2.03)
    play(x,at+.002,setlevel(mass(r,76.*speed,.431,1.83),-4.17),-.48)
    play(x,at+.004,setlevel(roll(r,.737,.128,77.*speed),-9.4,31.))
    # End plates bend and struck hardware rattles back onto the leaf.
    sheet=borrow('Destruction','sheet',3.0841 if high else .0094,1.026,.573*speed,95.,10670.,.001,.241)
    play(x,at+.002,setlevel(sheet,-5.24,21.))
    clatter=borrow('Destruction','scrap',2.461 if high else 8.037,.996,.61*speed,139.,11610.,.002,.263)
    play(x,at+.046,setlevel(clatter,-7.49,18.))
    kink=borrow('Destruction','creak',10.407 if high else 21.389,.467,.424*speed,164.,8500.,.002,.16)
    play(x,at+.026,setlevel(kink,-12.5))
    # Acoustically separate bridge void, curb and heavy deck sections.
    road=modes(r,s,[(48.,-2.,1.21),(73.,0.,1.26),(100.,-1.4,.81),(146.,-4.1,.92),
                     (214.,-6.,.73),(277.,-7.7,.67),(465.,-8.37,.59),(871.,-11.81,.49)],
               .221,.056,.0037)
    road*=drift(r,s,14.4,1.31)
    play(x,at+.007,setlevel(road,-10.74,31.))
    for j,d in enumerate((.029,.073,.131,.219,.303,.514)):
        if high:d*=.861
        g=-3.71-2.37*j
        play(x,at+d,alloy(r,(3,6,9,11,15,20)[j],r.uniform(.36,.837)*speed,119.,7640.),g)
        play(x,at+d+.0007,dull(r,128.*speed,.023,.47),g-.67)
        play(x,at+d+.0081,plate(r,(178.+j*22.)*speed,.137,.617),g-1.74)
    chain=grab('metal',46.51 if high else 49.19,1.03,.473*speed,428.,7830.,.004,.32)
    play(x,.072,setlevel(chain,-16.87,17.))
    if high:
        play(x,.081,valve(r,.878,.032,.87),-7.48)
        play(x,.348,spring(r,243.,.079),-9.87)
    else:
        latch=grab('trunk',4.307,.538,.414,52.,4720.,.0009,.121)
        play(x,.136,setlevel(latch,-8.83))
        play(x,.237,alloy(r,14,.537),-5.931)
        play(x,.247,plate(r,152.,.19,.896),-5.37)
        play(x,.342,valve(r,.673,.044,.51),-11.23)
        play(x,.511,alloy(r,7,.482),-9.918)
    y=rack(x,r,1.44,-13.72,-12.1)
    y+=resound(x[:count(.658)],r,s,-17.91,1.186,1.21)
    y=eq(y,(121.,1.01,.71),(311.,-1.31,.84),(1332.,1.51,.91),(3730.,-1.8,.61))
    return one(name,y,-12.4,-2.47,hpf=29.,high=13900.,drive=.851,end=.28)


def build():
    relay()
    gong()
    crossing()
    drive()
    landing(True)
    landing(False)


if __name__=='__main__':build()
