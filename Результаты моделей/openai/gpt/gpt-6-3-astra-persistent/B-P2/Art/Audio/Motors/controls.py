"""Hydraulic ramp, green light, ignition, entry, weapon selector and egress."""
from surfaces import *
from foley import drag

def wet(r,x,scale=1.):
    """Early reflections between the hard surfaces of a vehicle."""
    room=microspace(x,r,-13.7,scale)
    ir=blank(.334*scale)
    t=clock(duration(ir))
    z=r.standard_normal(len(ir))
    z*=ease(t,.009*scale,.029*scale)*np.exp(-t/(.067*scale))
    z=color(z,117.,4190.,2)
    ir+=z/np.sqrt(np.sum(z*z))
    room+=signal.fftconvolve(x,ir)[:len(x)]*amp(-15.)
    return room

def valve(r,seconds,quick=.008,air=1.):
    t=clock(seconds)
    z=t/seconds
    air1=grain(r,seconds,688.*air,2310.*air,3)
    air2=grain(r,seconds,2050.*air,8930.*air,3)
    x=.79*air1+.94*air2+.45*grain(r,seconds,252.*air,807.*air)
    x*=ease(t,.0,quick)*np.exp(-1.76*z)*ease(z,1.,.51)
    x*=drift(r,seconds,41.,1.4)
    x+=.24*gas(r,seconds,143.*air,.026,-2.14,.91)
    return setlevel(fade(x,.00037,.053),-6.,15.)

def actuator(r,rpm,amount,partial_base,coast=.16):
    """One hydraulic pump with its valve train and spur gears. The changing
    pump load drives all the gear ratios together through one bend in pitch.
    """
    s=duration(rpm)
    x=blank(s)
    jitter=1.+.0086*grain(r,s,2.4,11.3)+.002*grain(r,s,17.,54.)
    p=np.cumsum(rpm*jitter)*(tau/RATE)
    for k,g in ((1,0.),(2,-3.6),(3,-5.7),(4,-11.2),(7,-9.6),(11,-16.3)):
        x+=np.sin(p*k+r.uniform(-pi,pi))*amp(g)*drift(r,s,13.,.84)
    x=unit(x)
    spray=grain(r,s,90.,411.,3)+.61*grain(r,s,383.,1570.,3)+.39*grain(r,s,1570.,5160.,3)
    spray*=1.+.241*np.sin(p*partial_base)+.121*np.sin(p*2.*partial_base-.831)
    x+=.91*unit(spray)*drift(r,s,17.,1.32)
    whir=np.sin(p*partial_base+.62*grain(r,s,7.,19.,2))
    whir+=.67*np.sin(p*(partial_base-.047)+.31*grain(r,s,16.,42.,2))
    x+=whir*(.47+coast*drift(r,s,13.,2.3))
    return setlevel(fade(x*amount,.00073,.038),-6.,17.)

def ramp():
    name='VRamp'
    r=random(name)
    s=3.8
    t=clock(s)
    x=blank(s)
    z=t/s
    # Match the ramp and lip axes and the piston velocity in Motor/Airlift.inl.
    deck=np.minimum(clamp(z/.21),clamp((1.-z)/.21))
    lift=(z-.085)/.87
    lip=np.minimum(clamp(lift/.21),clamp((1.-lift)/.21))
    angle=(24.-np.cumsum(deck)/np.sum(deck)*(24.+np.degrees(np.arctan2(80.,380.))))*pi/180.
    strut=np.sqrt((14.+232.*np.cos(angle)+13.*np.sin(angle))**2+
                  (217.-13.*np.cos(angle)+232.*np.sin(angle))**2)
    traction=norm(np.abs(np.gradient(strut)))
    # Paired latches pull away from the floor before the deck is lowered.
    play(x,.0,click(r,7,.54,11900.),-1.6)
    play(x,.009,alloy(r,12,.677),.07)
    play(x,.011,plate(r,93.,.078,.521),-.61)
    play(x,.013,setlevel(mass(r,79.,.251,1.3),-5.73))
    play(x,.043,alloy(r,3,.637),-2.37)
    play(x,.057,spring(r,263.,.046),-5.43)
    play(x,.079,alloy(r,6,.491),-4.25)
    play(x,.093,click(r,1,.673,13700.),-3.64)
    play(x,.103,valve(r,.487,.014,.84),-4.37)
    play(x,.132,alloy(r,17,.641),-3.47)
    play(x,.144,dull(r,102.,.023,.053),-1.24)
    play(x,.311,alloy(r,4,.713),-4.44)
    play(x,.324,plate(r,152.,.071,.366),-6.73)
    play(x,.356,click(r,3,.587),-6.73)
    # Pump runs against the closed valve, unloads as the pistons accelerate,
    # then briefly labors again at the end of the stroke.
    power=ease(t,.034,.249)*ease(t,3.719,3.418)
    f=101.+54.*ease(t,.073,.364)+33.*traction-21.*lip
    f+=17.*np.sin(2.42*angle)-16.*ease(t,3.131,3.543)
    pump=actuator(r,f,power*(.71+.27*traction),5.31)
    play(x,.0,pump,-5.17)
    aux=actuator(r,153.+36.*lip-12.*traction,lip**.53,4.27)
    play(x,.0,aux,-10.07)
    # Piston friction and rolling hardware are most audible at mid-stroke.
    noise=grain(r,s,61.,228.,2)+.871*grain(r,s,307.,1080.)
    noise+=.434*grain(r,s,1183.,3780.,3)
    noise*=traction**.53*drift(r,s,13.,1.81)
    play(x,.0,setlevel(noise,-10.22,19.))
    rollers=grab('metal',13.218,s,.776,137.,3610.,.078,.141)
    rollers*=.73*deck+.41*lip
    play(x,.0,setlevel(rollers,-15.92,16.))
    chain=grab('metal',47.531,s,.657,324.,7320.,.084,.178)
    chain*=.57*deck+.56*lip
    play(x,.0,setlevel(chain,-18.48,17.))
    # Buckles and latches rattle against the hull at uneven stroke intervals.
    for i in range(31):
        z=(i+.47+r.uniform(-.29,.29))/31.
        at=t[np.searchsorted(np.cumsum(deck)/np.sum(deck),z)]
        key=int(r.choice([7,9,10,13,19,21,24,26,28]))
        y=alloy(r,key,r.uniform(.5,1.07),180.,6890.,.134)
        play(x,at,y,r.uniform(-17.,-9.17))
        if i%7==3:play(x,at+.016,dull(r,151.,.014,.45),-10.43)
    # Pinch, lip stop and heavy end travel, each with a separate physical event.
    play(x,3.208,valve(r,.433,.051,.837),-7.73)
    play(x,3.382,alloy(r,2,.542),-5.37)
    play(x,3.445,alloy(r,18,.631),-3.91)
    play(x,3.471,dull(r,93.,.024,.36),-3.7)
    play(x,3.578,alloy(r,8,.74),-1.93)
    play(x,3.604,plate(r,126.,.053,.201),-4.2)
    play(x,3.624,setlevel(mass(r,74.,.18,1.34),-6.01))
    play(x,3.653,alloy(r,3,.771,123.,9700.,.141),-2.7)
    play(x,3.714,click(r,16,.74,5710.,.073),-6.1)
    x=wet(r,x,1.83)
    x=eq(x,(127.,1.67,.74),(392.,-1.31,.86),(1020.,1.37,.91),(4180.,-1.61,.62))
    return one(name,x,-14.21,-2.98,33.,11700.,.00031,.062,.77)

def green():
    name='VGreen'
    r=random(name)
    s=.473
    x=blank(s)
    play(x,.0,click(r,4,.863,13300.,.073),-3.43)
    play(x,.008,spring(r,587.,.0168),-5.3)
    # A two-burst panel sounder. Mechanical onset, near-unison resonators,
    # strong low mids to carry through the open-ramp wash.
    for at,span,base in ((.013,.129,657.),(.183,.216,823.)):
        t=clock(span)
        f=base*(1.+.009*np.sin(t*tau*51.)-.053*np.exp(-t/.008))
        p=tau*np.cumsum(f)/RATE
        tone=np.sin(p)+.491*np.sin(2.*p+.1)+.318*np.sin(3.*p+1.)
        tone+=.312*np.sin(1.019*p+.82)+.181*np.sin(4.*p)
        tone=dirt(tone,1.31)
        tone+=.14*grain(r,span,371.,4410.)
        gate=ease(t,.0,.008)*ease(t,span,span-.021)
        gate*=.863+.131*np.cos(t*tau*39.)+.115*np.exp(-t/.027)
        play(x,at,setlevel(tone*gate,-6.,16.))
        play(x,at+span-.004,alloy(r,19,.931,541.,7340.,.076),-9.14)
    play(x,.402,dull(r,256.,.009),-10.54)
    return one(name,wet(r,x,1.12),-15.04,-3.28,172.,8380.,.00028,.042,.61)

def pull(name,t,rate,offset=0.,low=35.,high=7300.):
    """Audition-free variable pickup of a rendered cyclic engine layer."""
    source=cycle_color(sound(name),low,high)
    samples=np.cumsum(rate)+RATE*offset
    return np.interp(samples,np.arange(len(source)),source,period=len(source))

def start(kind):
    name='VStart'+str(kind)
    r=random(name)
    heli=kind==2
    s=(1.143,.993,1.836,1.06)[kind]
    t=clock(s)
    x=blank(s)
    pitch=(.691,1.07,.919,.844)[kind]
    play(x,.0,click(r,(6,4,0,13)[kind],pitch),-4.1)
    play(x,.018,dull(r,178.*pitch,.009,.57),-3.2)
    play(x,.047,alloy(r,(3,23,21,25)[kind],pitch),-7.3)
    if heli:
        # Turbine spools under an increasing blade train.
        rate=.267+.74*ease(t,.03,1.357)
        gate=ease(t,.071,.307)*ease(t,1.81,1.06)
        play(x,.0,actuator(r,97.+312.*rate,gate,4.81),-7.11)
        h=pull('VIdle2',t,rate,.648)
        blade=ease(t,.103,.921)*ease(t,1.794,1.169)
        play(x,.0,setlevel(h*blade,-5.41,31.))
        turn=grab('turbine',3.24,2.57,.839,341.,8790.,.063,.17)
        spool=np.interp(np.cumsum(.374+.693*rate),np.arange(len(turn)),turn)
        play(x,.0,setlevel(spool*gate,-8.93,24.))
        play(x,.107,valve(r,.661,.037,.84),-9.04)
        play(x,.261,alloy(r,9,.639),-8.8)
        play(x,.446,setlevel(gas(r,.429,117.,.163,-5.11,.94),-10.33,26.))
    else:
        catch=(.31,.242,.0,.264)[kind]
        drag_rate=10.4+3.41*ease(t,.036,catch)+6.71*ease(t,catch-.043,catch+.087)
        compression=tau*np.cumsum(drag_rate)/RATE
        rotor=28.+31.*ease(t,.034,.124)+7.1*np.sin(compression)
        rotor+=47.*ease(t,catch-.057,catch+.063)
        gate=ease(t,.015,.066)*ease(t,catch+.088,catch-.004)
        play(x,.0,actuator(r,rotor*pitch,gate,9.23),-.94)
        # Pinion whine follows individual compression strokes and briefly
        # rises to its unloaded speed when the engine catches.
        gear_phase=tau*np.cumsum((rotor+23.)*pitch*9.34)/RATE
        whine=np.sin(gear_phase)+.68*np.sin(2.*gear_phase+.76)+.42*np.sin(3.*gear_phase)
        whine*=gate*(1.+.374*np.sin(compression-.631))
        play(x,.0,setlevel(whine,-10.51,20.))
        gear=grab('truck',.374,s,1.14,326.,4360.,.01,.04)
        play(x,.0,setlevel(gear*gate,-9.42,14.))
        for j in range(4):
            at=.062+(.063 if kind==0 else .051)*j
            play(x,at,dull(r,r.uniform(116.,188.)*pitch,.013,.59),r.uniform(-7.,-2.87))
            play(x,at+.004,alloy(r,int(r.choice([7,9,23,24,26])),pitch,214.,4710.,.089),-12.4)
        rate=.317+1.062*ease(t,catch-.048,catch+.169)-.371*ease(t,catch+.177,catch+.55)
        rev=ease(t,catch-.11,catch+.036)*ease(t,s,s-.43)
        x+=setlevel(pull('VIdle'+str(kind),t,rate,.747)*rev,-5.29,31.)
        x+=setlevel(pull('VDrive'+str(kind),t,rate/2.25,.211)*rev,-10.35,27.)
        play(x,catch,setlevel(mass(r,99.*pitch,.217,1.17),-7.04))
        play(x,catch+.031,setlevel(gas(r,.374,151.*pitch,.069,-3.96,.81),-9.7,17.))
        play(x,catch+.053,alloy(r,(13,27,17,28)[kind],pitch),-10.11)
        if kind==0:play(x,.554,valve(r,.448,.027,.91),-9.71)
        if kind==1:play(x,.311,rinse(r,.456),-7.46)
        if kind==3:play(x,.327,click(r,31,.74,9800.),-8.72)
    x=eq(x,(133.,1.69,.88),(467.,-.7,.93),(2660.,-1.13,.91))
    return one(name,microspace(x,r,-19.,1.31),-14.11,-2.91,36.,12700.,.00031,.072,.84)

def door(kind,enter):
    name=('VBoard' if enter else 'VDoor')+str(kind)
    r=random(name)
    s=(.837,.737,.809,.724)[kind]+(.023 if enter else .0)
    x=blank(s)
    pitch=(.634,.947,.788,.921)[kind]*(1. if enter else 1.064)
    # First-person glove contact and shifting load-bearing gear.
    play(x,.0,sleeve(r,.224,.78,.27,1.37),-5.18)
    play(x,.012,click(r,3 if enter else 14,pitch),-6.74)
    play(x,.043,dull(r,213.*pitch,.007,.32),-4.)
    play(x,.104,alloy(r,24 if enter else 25,pitch),-5.86)
    play(x,.178,sleeve(r,.282,.84 if enter else 1.02,.57,1.24),-7.8)
    if kind==1:
        # Rubber tube, wet sole and a hollow aluminum deck.
        play(x,.017,rinse(r,.491),-4.87 if enter else -7.91)
        play(x,.089,dull(r,121.,.019,.211),-1.74)
        play(x,.16,alloy(r,28,.76,117.,3810.),-5.77)
        play(x,.209,plate(r,274.,.039,.213),-4.41)
        play(x,.217,dull(r,96.,.021,.17),-1.01)
        play(x,.224,alloy(r,16,.976,171.,3710.),-5.34)
        play(x,.318,click(r,5 if enter else 15,.93),-4.24)
        play(x,.356,rinse(r,.362),-9.11 if enter else -2.97)
        play(x,.417,sleeve(r,.214,.92,.4),-6.34)
    else:
        # The latch release is independent of the heavy close.
        release=grab('trunk',.722,.237,pitch,91.,9740.,.001,.039)
        slam=grab('trunk',4.301,.367,pitch,43.,10800.,.001,.048)
        at=(.371,.277,.314,.298)[kind] if enter else (.253,.271,.237,.217)[kind]
        play(x,.049,setlevel(release,-6.47,13.))
        play(x,.054,alloy(r,(4,9,7,23)[kind],pitch),-2.93)
        play(x,.134,drag(r,.167,pitch,.27),-7.66)
        if kind==2:
            play(x,.043,valve(r,.341,.036,.83),-5.46)
            play(x,.137,spring(r,447.,.019),-9.14)
        if kind==0:
            play(x,.097,alloy(r,10,.527),-3.51)
            play(x,.123,plate(r,154.,.054,.293),-6.86)
        play(x,at,setlevel(slam,-6.77 if enter else -8.13,13.))
        lag=at+.016/pitch
        play(x,lag,dull(r,141.*pitch,.023,.24),-1.01)
        play(x,lag+.004,plate(r,(113.,142.,187.,143.)[kind],.055,.33),-3.41)
        play(x,lag+.011,alloy(r,(12,2,15,3)[kind],pitch),-1.73 if kind==0 else -5.14)
        play(x,lag+.038,click(r,8 if enter else 6,pitch),-4.04)
        play(x,lag+.087,alloy(r,27 if enter else 29,pitch),-7.46)
        if enter:
            play(x,lag+.146,click(r,19,.931),-5.72)
            play(x,lag+.172,dull(r,218.,.011,.417),-8.41)
        else:
            play(x,lag+.166,sleeve(r,.204,1.07,.61),-6.3)
            play(x,lag+.202,dull(r,157.,.013,.61),-5.19)
    x=wet(r,x,(1.33,.79,.92,.84)[kind])
    return one(name,x,-14.68,-3.12,47.,13700.,.00031,.077,.81)

def belt(secondary):
    name='VBelt'+str(int(secondary))
    r=random(name)
    x=blank(.457 if secondary else .367)
    pitch=.863 if secondary else .723
    play(x,.0,click(r,0 if secondary else 6,pitch),-2.1)
    play(x,.014,alloy(r,24 if secondary else 21,pitch),-3.4)
    play(x,.016,dull(r,264.*pitch,.011,.58),-2.1)
    play(x,.044,drag(r,.189 if secondary else .142,pitch),-4.71)
    latch=.236 if secondary else .182
    play(x,latch-.043,click(r,32 if secondary else 17,pitch),-4.81)
    play(x,latch,alloy(r,4 if secondary else 7,pitch),-.39)
    play(x,latch+.006,click(r,3 if secondary else 8,pitch),-.15)
    play(x,latch+.012,spring(r,472.*pitch,.021),-4.67)
    play(x,latch+.013,dull(r,171.*pitch,.014,.42),-.71)
    play(x,latch+.037,click(r,27,pitch,9200.,.069),-4.04)
    return one(name,wet(r,x,.91),-15.3,-3.18,88.,13700.,.00019,.059,.71)

def build():
    ramp();green()
    print('Rendered D-76 hydraulic ramp and go signal',flush=True)
    for k in range(4):
        start(k);door(k,True);door(k,False)
        print(f'Rendered vehicle {k} ignition, boarding and egress',flush=True)
    for k in range(2):belt(k)

if __name__=='__main__':build()
