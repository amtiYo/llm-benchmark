"""Close and distant shot design for the twelve weapon keys."""
from acoustics import *
from foley import mechanism, ACTIONS
from dataclasses import dataclass
import airdrop

@dataclass(frozen=True)
class Voice:
    duration:float
    cadence:float
    pulse:float
    weight:float
    crack:float
    body:float
    core:float
    chest:float
    bite:float
    edge:float
    action:float
    return_db:float
    target:float
    level:float

VOICES={
    # seconds, cadence, compression width (ms), time scale, Hz (body, first report, resonance,
    # secondary resonance, presence), early grit, action, field returns, true peak, 10 ms RMS
    'Carbine':Voice(.88,.087,.556,1.,103.,538.,1080.,379.,3010.,-15.6,-25.1,-30.6,-1.9,-9.6),
    'DMR':Voice(1.43,.236,.743,1.27,83.,422.,903.,291.,2640.,-14.4,-24.3,-26.9,-1.46,-8.5),
    'SMG':Voice(.62,.066,.381,.779,142.,684.,1490.,528.,3880.,-17.5,-21.6,-33.5,-2.36,-11.2),
    'Pistol':Voice(1.04,.171,.475,.91,125.,595.,1230.,475.,2430.,-15.2,-22.3,-28.3,-2.15,-9.7),
    'Tube':Voice(1.63,1.12,.876,1.54,72.,344.,691.,257.,1960.,-20.2,-23.8,-28.2,-1.52,-9.3),
    'LMG':Voice(.96,.103,.656,1.09,93.,483.,971.,331.,3310.,-15.4,-21.9,-29.6,-1.95,-9.8),
    'MG':Voice(1.07,.093,.849,1.29,78.,393.,832.,274.,2430.,-17.1,-23.9,-28.6,-1.86,-9.5),
    'Cannon':Voice(1.88,.42,1.123,1.89,65.,293.,621.,222.,1860.,-16.2,-21.3,-26.4,-1.41,-8.5),
    'Pod':Voice(1.29,.34,.792,1.26,83.,432.,757.,318.,2340.,-17.3,-24.4,-29.6,-1.72,-9.5),
    'Coax':Voice(.82,.085,.613,1.008,107.,477.,972.,386.,2740.,-17.,-23.,-31.7,-2.1,-10.3),
    'Shotgun':Voice(1.184,.245,.838,1.195,86.,335.,721.,241.,3260.,-15.35,-21.6,-28.4,-1.65,-8.97),
    'Bolt':Voice(1.968,1.16,.689,1.42,79.,431.,1100.,296.,3340.,-13.6,-21.54,-25.3,-1.42,-8.36)
}
KEYS=list(VOICES)
# Final close-perspective contour. Leave each weapon a different lower-mid
# profile for playback on speakers with little output in the bottom octave.
EQ={
    'Carbine':((145.,4.7,.76),(673.,-1.42,.84),(2280.,1.61,1.39),(3620.,-.7,1.04)),
    'DMR':((97.,3.12,.72),(522.,-2.03,1.),(6170.,1.47,.74)),
    'SMG':((205.,3.26,.78),(831.,-1.83,.9),(3910.,1.71,1.09)),
    'Pistol':((158.,2.94,.83),(683.,-1.77,1.23),(1280.,1.71,1.17),(4650.,.97,1.18)),
    'Tube':((189.,-.85,.94),(1300.,1.14,.73),(3990.,1.74,1.02)),
    'LMG':((93.,3.94,.74),(387.,1.46,1.13),(3290.,1.16,.86)),
    'MG':((74.,2.44,.72),(444.,-1.55,1.1),(1350.,2.54,.9),(3100.,1.61,.91)),
    'Cannon':((181.,-1.21,.91),(1210.,1.27,.83),(3600.,1.06,1.02)),
    'Pod':((186.,-.88,.84),(2720.,1.54,.87),(6940.,1.43,1.4)),
    'Coax':((154.,1.37,.79),(607.,-1.79,1.27),(1950.,1.61,1.17)),
    'Shotgun':((104.,3.53,.81),(216.,1.44,.89),(684.,-2.331,.89),(2260.,1.38,.979)),
    'Bolt':((71.,3.78,.74),(173.,1.58,1.14),(715.,-1.74,.783),(2860.,1.61,.93),(6170.,2.22,1.14)),
}
CLOSE=(.05932,4.62571,10.15509,14.76876,19.64391,21.66534,24.1156,26.32918,29.00803)
RANGE=(.62419,6.87301,10.74736,15.31911,20.29478)
HEAVY=(.00454,1.14074,2.72458,.45848,1.73961,3.23509)
MOTOR=((.58444,.91933),(7.27531,7.59543),(19.22199,19.7326))

def delayed(z,t,cut,life):
    return z*(1.-ease(t,cut,cut+life))

def band(r,secs,lo,hi,hold,rise=.0002):
    t=clock(secs)
    y=grain(r,secs,lo,hi)
    y*=np.exp(-t/hold)*ease(t,0.,rise)
    return fade(y,end=secs*.18)

def report(r,name,i,voice):
    """Microphone detail. Keep the clean attack of each isolated recording.
    Secondary microphones contribute only a narrow band and a short period of
    their original level, reducing overload and keeping repeated shots distinct.
    """
    v=voice
    if name in airdrop.EXTRA:return airdrop.direct(r,name,i,v)
    small=name in ('SMG','Pistol')
    rocket=name in ('Pod','Tube')
    j=KEYS.index(name)
    x=blank(.238*v.weight)
    speed=(.99,.856,1.18,1.06,.639,.912,.804,.653,.738,.954)[j]*r.uniform(.981,1.021)
    slot=(i*2+j*3+(1 if i>=4 else 0))%len(CLOSE)
    start=CLOSE[slot]
    clean=take('close',start,min(duration(x),.144/speed),speed,142.,17900.,.00013,.039)
    clean=eq(clean,(602.*speed,-2.3,1.69),(2540.*speed,2.4,.74),(7220.*speed,2.6,.68))
    main_db=-11.63
    if small:main_db=-15.3
    if name in ('LMG','MG','Coax'):main_db=-13.6
    if rocket:main_db=-17.4
    play(x,.00004,setlevel(clean,main_db+r.uniform(-.63,.37)))
    if small:
        s=r.uniform(1.05,1.18) if name=='SMG' else r.uniform(.883,.945)
        lip=take('range',RANGE[(i+j)%5],.059,s,659.,14200.,.00017,.019)
        lip=eq(lip,(836.,-2.,1.),(3120.,-1.6,.87))
        play(x,.00014,setlevel(lip,-15.6))
        y=take('short',.12406,.118,s,248.,7550.,.0002,.045)
        play(x,.00177,setlevel(y,-16.2 if name=='Pistol' else -18.3))
    if name in ('Carbine','Pistol','SMG','Coax','LMG'):
        s=speed*r.uniform(.922,1.11)
        y=take('carbine',.03367,.125,s,703. if not small else 1180.,14500.,.00017,.062)
        y=eq(y,(2390.,1.9,.87),(6460.,-1.8,.74))
        # Open up the secondary mic early. Let its own decaying energy through behind the shot.
        t=np.arange(len(y))/RATE
        y*=1.-.52*ease(t,.005,.021)+.56*ease(t,.028,.074)
        play(x,r.uniform(.00018,.00076),setlevel(y,v.edge))
    if name in ('DMR','LMG','Cannon','MG','Carbine'):
        s=speed*r.uniform(.959,1.08)
        y=take('marksman',.0,.084/s,s,832.,15100.,.00013,.032)
        y=eq(y,(2140.,-2.,.57),(4910.,1.6,.94))
        level=v.edge-2.1 if name in ('LMG','Carbine') else v.edge
        play(x,r.uniform(.00036,.00153),setlevel(y,level))
    if name in ('MG','Coax','LMG','Cannon','DMR'):
        d={'MG':-13.95,'Cannon':-15.1,'Coax':-16.9,'LMG':-17.3,'DMR':-19.5}[name]
        s=(.75 if name=='Cannon' else 1.22 if name in ('Coax','LMG') else 1.)*r.uniform(.95,1.06)
        y=take('mg',HEAVY[(2*i+j)%6],.081/s,s,72.,3260.,.00023,.028)
        t=np.arange(len(y))/RATE
        y*=np.exp(-t/(.031*v.weight))*(1.+.13*ease(t,.008,.025))
        play(x,.00074,setlevel(y,d))
    if name in ('Cannon','Tube','Pod'):
        y=take('boom',.00383,.268,speed*1.103,48.,2780.,.00019,.106)
        y*=np.exp(-np.arange(len(y))/(RATE*.093))
        play(x,r.uniform(.0015,.0031),setlevel(y,-14.5 if name=='Cannon' else -18.4))
    return fade(x,.0001,.036)

def launch(r,name,i,length):
    """Split ignition from a distant motor roar and reconform the sound to a closer perspective."""
    x=blank(length)
    big=name=='Tube'
    start,burn=MOTOR[(i+(0 if big else 1))%3]
    speed=r.uniform(.888,1.015) if big else r.uniform(1.05,1.27)
    pop=take('rocket',start,.295/speed,speed,47.,8290.,.00021,.112)
    pop*=np.exp(-np.arange(len(pop))/(RATE*.091))
    play(x,.00042,setlevel(pop,-12.1))
    # Read a variable-speed path without phase resets. The source bandwidth here is below 9 kHz.
    t=clock(length-.041)
    raw=take('rocket',burn-.017,length*2.7,1.,69.,9110.,.002,.19)
    step=speed*(1.71+.93*np.exp(-t/.117))
    travel=np.cumsum(step)
    recede=np.interp(travel,np.arange(len(raw)),raw)
    life=.332 if big else .219
    recede*=ease(t,.0,.042)*np.exp(-t/life)
    recede=eq(recede,(372.,1.8,.78),(1270.,1.6,.77),(3720.,-1.6,.83))
    air=grain(r,len(t)/RATE,780.,5920.,2)+.32*grain(r,len(t)/RATE,5410.,11250.,1)
    air*=drift(r,len(t)/RATE,42.,1.46)*ease(t,.002,.023)*np.exp(-t/(life*.48))
    play(x,.029,setlevel(recede,-18.3 if big else -19.4,31.))
    play(x,.015,setlevel(air,-24.7,31.))
    return fade(x,.00008,.174)

def charge(r,name,i):
    v=VOICES[name]
    w=v.weight*r.uniform(.954,1.038)
    heavy=name in ('Cannon','Pod','Tube','MG','Shotgun','Bolt')
    x=blank(v.duration)
    # The impulse front leads the broader lower midrange and the mass coupled to the frame.
    pulse=shock(r,v.pulse*.001*r.uniform(.91,1.09),.000061 if heavy else .000046)
    play(x,.00013,norm(pulse),-3.1)
    play(x,.0,report(r,name,i,v))
    play(x,r.uniform(.00073,.0017),setlevel(mass(r,v.crack,.18*w,w),-13.2 if heavy else -14.1))
    burn=gas(r,.159*w,v.body,.0128*w,-3.3,.807)
    play(x,.00064,setlevel(burn,-15.8 if not heavy else -15.3))
    mist=band(r,.103*w,v.core*.794,v.bite*2.13,.0074*w)
    air=band(r,.086*w,6200.,13800.,.0078*w)
    play(x,.00032,setlevel(mist,v.edge-2.))
    play(x,.00014,setlevel(air,v.edge-8.3))
    # Delayed ground reflection. A rough surface scatters the highest band.
    ground=color(fade(x[:count(.038*w)],end=.012),98.,6700.)
    play(x,r.uniform(.0041,.0063),ground,-12.3)
    x=eq(x,(v.chest,1.43,.82),(v.bite,2.2,.96),(v.bite*.56,-1.4,.91))
    x=setlevel(x,-9.)
    body=roll(r,min(v.duration,.557*w),life=.043*w,base=v.crack*1.27)
    play(x,.0063,setlevel(body,-19.7 if heavy else -22.8,19.))
    if name in ('Pod','Tube'):x+=launch(r,name,i,v.duration)
    if name=='Cannon':
        # The mount and hull catch two diminishing low reflections.
        play(x,.021,setlevel(mass(r,51.,.331,2.23),-14.9,17.))
        play(x,.044,setlevel(mass(r,64.,.296,1.76),-19.5,17.))
        play(x,.023,setlevel(roll(r,.912,.139,83.),-18.7,29.))
    if name=='Bolt':airdrop.broadside(r,x)
    return fade(x,.00008,.108)

def landscape(r,name,i,v,far,secs):
    """Measured late returns from outdoors. Early overload and unrelated events are excluded."""
    if name in airdrop.EXTRA:return airdrop.distant(r,name,i,far,secs)
    x=blank(secs)
    small=name in ('SMG','Pistol')
    heavy=name in ('MG','Pod','Tube','Cannon')
    speed=(1.03 if small else .746 if heavy else .923)*r.uniform(.933,1.09)
    y=take('range',RANGE[(KEYS.index(name)+2*i)%5]+.035,min(secs,1.287/speed),speed,146.,7700.,.024,.137)
    y=eq(y,(832.*speed,-2.9,.79),(1450.*speed,-1.4,.9))
    play(x,.035/speed,setlevel(y,-7.,34.))
    s=speed*r.uniform(.941,1.074)
    if name in ('Carbine','DMR','LMG','Cannon','MG'):
        b=take('marksman',.119,min(secs,.812/s),s,236.,5490.,.089,.154)
        b*=np.exp(-np.arange(len(b))/(RATE*.276))
        play(x,.061/s,setlevel(b,-14.,34.))
    if small:
        b=take('short',.196,min(secs,.913/s),s,234.,7180.,.022,.177)
        play(x,.055/s,setlevel(b,-9.,34.))
    if far or heavy:
        b=take('field',.943,min(secs,.899/s),s,110.,3740.,.071,.177)
        b*=np.exp(-np.arange(len(b))/(RATE*.235))
        play(x,.091/s,setlevel(b,-8.9,34.))
    if heavy:
        b=take('boom',.249,min(secs,1.125/s),s,42.,1170.,.063,.192)
        b*=np.exp(-np.arange(len(b))/(RATE*.323))
        play(x,.068,setlevel(b,-8.,34.))
    return fade(x,.0001,min(.17,secs*.25))

def near_shot(name,i,empty=False):
    key='G'+name+('Last' if empty else '')+str(i)
    r=random(key)
    v=VOICES[name]
    y=charge(r,name,i)
    # Keep exterior energy separate from local mechanism and mount movement.
    echo=resound(y,r,v.duration,v.return_db,.92,v.weight)
    y+=echo
    y+=setlevel(landscape(r,name,i,v,False,v.duration),v.return_db-2.,29.)
    if name=='Bolt':y+=airdrop.ridge(r,y)
    y+=setlevel(mechanism_padded(r,name,v.duration,empty),v.action,7.)
    if name=='Pistol':
        y=eq(y,(236.,1.2,.9),(4540.,-1.9,1.18))
    if name=='SMG':
        y=eq(y,(113.,-1.9,1.),(1130.,1.7,.98),(3140.,-1.5,.74))
    if name in ('Coax','MG'):
        y=eq(y,(326.,1.43,.74),(3920.,-1.33,.81))
    if name in ('Cannon','Tube'):
        y=eq(y,(99.,1.76,.66),(927.,-1.56,.91))
    y=eq(y,*EQ[name],(10600.,-1.32,.72))
    return export(key,y,v.target,v.level,32. if v.weight>1.17 else 41.,.94,end=.101)

def mechanism_padded(r,name,seconds,empty=False):
    x=blank(seconds)
    play(x,0.,mechanism(r,name,empty))
    return x

def far_shot(name,i):
    key='GF'+name+str(i)
    r=random(key)
    v=VOICES[name]
    length=round(v.duration*1.09+.19,3)
    x=blank(length)
    near=charge(r,name,i+4)
    far=color(near,58.,5580. if name in ('SMG','Pistol') else 4610.,3)
    far=eq(far,(123.,-2.8,.63),(634.,2.86,.89),(1880.,-1.7,.86))
    play(x,.0,setlevel(far,-11.2))
    if name not in ('Tube','Pod'):
        # The outlying hills soften transients and scatter sound back toward the listener.
        s=r.uniform(.801,.944) if v.weight>1.16 else r.uniform(.919,1.14)
        body=take('field',.59731,.153/s,s,138.,3440.,.0018,.048)
        t=np.arange(len(body))/RATE
        body*=np.exp(-t/(.0161*v.weight))
        play(x,.00076,setlevel(body,-16.6))
    echo=resound(x,r,length,-22.7,1.04,v.weight,True)
    y=landscape(r,name,i+3,v,True,length)
    play(x,.004,echo)
    x+=setlevel(y,-24.2 if v.weight>=1.15 else -25.9,34.)
    x+=setlevel(roll(r,length,.087*v.weight,v.crack*1.33),-23.9,24.)
    if name=='Bolt':x+=airdrop.ridge(r,x,True)
    x=color(x,46.,5870.,2)
    return export(key,x,-3.2,-12.7,39.,.69,end=.149)

def build(keys=KEYS):
    for name in keys:
        for i in range(4):near_shot(name,i)
        for i in range(2):far_shot(name,i)
        if name=='Bolt':
            for i in range(2):near_shot(name,i,True)
        print('Rendered '+name+' near and distant',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('keys',nargs='*')
    args=parser.parse_args()
    build(args.keys or KEYS)
