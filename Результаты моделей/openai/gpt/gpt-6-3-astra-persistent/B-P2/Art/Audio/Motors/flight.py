"""Interior and exterior transport beds, fighter passes, helicopter and UAV propulsion."""
from console import *
from foley import dull,click

def shaft(r,t,base,partials,slip=.004,breathe=1.6):
    """Shaft-order tones with coherent speed fluctuations and independent loading."""
    s=duration(t)
    drift=variation(r,s,breathe,.41)
    phase=t*(tau*round(s*base)/s)+r.uniform(-pi,pi)+slip*base*drift
    x=t*0.
    for harmonic,level in partials:
        env=flutter(r,s,2.4,.74)
        x+=np.sin(phase*harmonic+r.uniform(-pi,pi))*amp(level)*env
    return unit(x)

def turbine_cluster(r,t,pods=4,base=87.5):
    """Slightly separated cores create a moving interference pattern."""
    x=t*0.
    for j in range(pods):
        f=base+(j-.5*(pods-1))*r.uniform(.31,.67)
        blade=shaft(r,t,f,[(1,-1.7),(2,-5.7),(3,-7.2),(4,-11.3),(6,-13.7),(19,-24.3)],.0046,.88)
        x+=blade*flutter(r,duration(t),1.2,1.08)
    return unit(x)

def intake(r,t,order,pods):
    """Compressor fan clusters. Blade tips drift with their shafts, and small
    amounts of broadband phase noise keep the partials from becoming pure notes.
    """
    s=duration(t)
    x=blank(s)
    for j in range(pods):
        pitch=order*(1.+(j-(pods-1)*.5)*r.uniform(.0052,.011))
        p=t*(tau*round(s*pitch)/s)+r.uniform(-pi,pi)
        p+=5.76*variation(r,s,1.31)+.97*variation(r,s,8.9,1.41)
        p+=.31*variation(r,s,68.3,11.44)
        env=flutter(r,s,1.4,1.58)*flutter(r,s,15.,.66)
        x+=(np.sin(p)+.398*np.sin(2.*p)+.164*np.sin(3.*p+1.54))*env
    z=shaft(r,t,order*.346,[(1,-1.7),(2,-5.7),(3,-7.2),(4,-11.3)],.011,1.8)
    x=unit(x)+.818*z
    return unit(x+wind(r,s,order*.752,order*1.41,3.8,1.37,5)*1.07)

def cabin():
    r=random('VCabin')
    s=10.14
    t=clock(s)
    x=blank(s)
    # Long wave engine beats transmitted through four pylons and the deck.
    mix(x,wind(r,s,30.,89.,1.4,.86),-2.7)
    mix(x,wind(r,s,90.,183.,1.3,1.09),-4.1)
    mix(x,turbine_cluster(r,t,4,91.47),-2.7)
    mix(x,tiled(r,'landing',11.924,11.538,s,.784,37.,1290.,1.26),-2.7)
    mix(x,tiled(r,'road',17.01,13.2,s,.916,36.,486.,1.3),-8.3)
    mix(x,tiled(r,'fast',.25,8.94,s,.729,156.,1290.,.78),-7.9)
    # A filtered hardware recording anchors the upper-midrange.
    core=tiled(r,'turbine',2.57,13.,s,.744,209.,5530.,1.17)
    core=cycle_eq(core,(1964.,-2.37,3.8),(3000.,-2.67,3.3))
    mix(x,core,-4.1)
    shells=tiled(r,'cabin',1.78,11.87,s,.818,128.,1380.,1.)
    shells=cycle_eq(shells,(658.,-5.8,5.6),(218.,-1.6,4.7))
    mix(x,shells,-4.1)
    mix(x,intake(r,t,1219.,4),-12.14)
    mix(x,wind(r,s,371.,1590.,2.8,1.18),-11.9)
    mix(x,wind(r,s,1520.,4410.,4.7,1.15),-16.6)
    # A pair of loose web straps and panel fasteners are felt intermittently.
    for i in range(19):
        at=r.uniform(0.,s)
        rough=r.uniform(.71,1.09)
        if i%4==0:
            bump=dull(r,93.*rough,.024,.24)
            periodic_play(x,at,bump,r.uniform(-8.,-4.6))
        latch=click(r,int(r.choice([12,23,24,26,27])),rough,3580.,.106)
        periodic_play(x,at+r.uniform(0,.052),latch,r.uniform(-10.2,-4.9))
        if i%3==0:periodic_play(x,at+.067,latch,-12.1)
    x=cycle_eq(x,(135.,1.29,.87),(574.,-1.29,.63),(2050.,.94,.76))
    return loop('VCabin',x,-18.54,-3.15,30.,6900.,.56,1.16)

def airlifter():
    r=random('VAirlift')
    s=8.665
    t=clock(s)
    x=blank(s)
    mix(x,tiled(r,'landing',11.766,9.78,s,.894,38.,5990.,.89),-1.1)
    mix(x,tiled(r,'fast',.138,8.92,s,.877,171.,8550.,.96),-6.64)
    mix(x,tiled(r,'turbine',5.602,10.64,s,.947,128.,10900.,.89),-2.78)
    mix(x,tiled(r,'pass',8.67,7.81,s,.841,41.,2910.,.414),-1.8)
    mix(x,turbine_cluster(r,t,4,90.88),-7.12)
    mix(x,intake(r,t,1222.,4),-8.85)
    mix(x,wind(r,s,38.,152.,2.,1.14),-3.97)
    mix(x,wind(r,s,238.,857.,1.4,1.4),-6.1)
    mix(x,wind(r,s,645.,3400.,6.,1.38),-11.2)
    mix(x,wind(r,s,2760.,12800.,14.,1.7),-15.1)
    # Airframe resonance shifts some energy into the lower octaves.
    x=cycle_eq(x,(235.,1.67,.68),(1940.,-1.84,.85),(4100.,-.9,.7))
    return loop('VAirlift',x,-16.8,-2.61,31.,14400.,.84,1.84)

def jet_far():
    r=random('VJetFar')
    s=9.842
    t=clock(s)
    x=blank(s)
    mix(x,tiled(r,'landing',8.443,11.82,s,.887,43.,3520.,1.17),-.7)
    mix(x,tiled(r,'pass',8.17,8.88,s,.777,52.,2490.,.78),-3.4)
    mix(x,tiled(r,'fast',.67,8.53,s,.72,155.,3240.,.74),-10.07)
    mix(x,tiled(r,'turbine',9.688,9.28,s,.91,250.,4100.,.99),-5.6)
    mix(x,intake(r,t,1075.,2),-12.66)
    mix(x,wind(r,s,93.,376.,1.35,1.8),-2.78)
    mix(x,wind(r,s,376.,2270.,2.47,1.7),-12.1)
    # A slower change in arrival angle shifts the entire distant image in pitch.
    z=t/s
    sample=np.arange(len(t))+RATE*(.18142*np.sin(z*tau)+.0137*np.sin(z*2*tau))
    x=np.interp(sample,np.arange(len(t)),x,period=len(t))
    x*=.85+.24*np.sin(z*tau-.61)+.069*np.sin(z*2*tau+.86)
    return loop('VJetFar',x,-18.1,-3.1,36.,5270.,.63,3.6)

def jet(i):
    """The cue occurs 41 ms before the escort is abeam. Delay the strongest
    pressure rise until it has covered the offset over the cargo ramp.
    """
    name='VJet'+str(i)
    r=random(name)
    length=(3.176,3.449)[i]
    t=clock(length)
    apex=(.164,.196)[i]
    gap=(27.,34.)[i]
    speed=(144.,164.)[i]
    along=(t-apex)*speed
    distance=np.sqrt(gap*gap+along*along)
    radial=speed*along/distance
    arrival=1./(1.+radial/343.)
    # Exhaust strengthens briefly after the closest point.
    directivity=.68+.63*ease(t,.033,apex+.129)
    envelope=(gap/distance)**1.17*directivity*ease(t,.0,.074)
    x=blank(length)
    def flypast(source,start,scale,low,high,tint):
        slope=arrival*scale
        address=np.cumsum(slope)
        y=local(source,start,address[-1]/RATE+.015)
        y=color(y,low,high,3)
        clip=np.interp(address,np.arange(len(y)),y)
        clip*=envelope**tint
        return clip
    # Stable turbine band, Doppler-shifted air roar and the close shearing edge.
    coat=flypast('turbine',1.221+i*5.094,.966+i*.063,148.,11200.,1.66)
    mix(x,coat,-2.14)
    burst=flypast('fast',3.067-i*2.013,1.079-i*.07,123.,9870.,1.12)
    mix(x,burst,-4.9)
    mix(x,flypast('pass',8.461+i*1.27,1.03-i*.11,37.,4250.,.89),-.9)
    mix(x,flypast('landing',19.353-i*1.771,.971,36.,7990.,1.22),-2.9)
    back=grain(r,length,42.,188.)+.91*grain(r,length,184.,790.)
    back*=envelope**1.32*drift(r,length,21.,1.17)
    mix(x,back,-4.2)
    # A thin compressor scream drops quickly in pitch as the aircraft passes.
    edge=np.zeros_like(t)
    for k in range(3):
        f=(1298.,1477.)[i]+k*13.9
        p=(tau*f/RATE)*np.cumsum(arrival)
        p+=1.38*grain(r,length,2.,14.,3)+.29*grain(r,length,31.,87.,2)
        edge+=(np.sin(p)+.59*np.sin(p*2.)+.34*np.sin(p*3.+1.9))*drift(r,length,13.4,1.67)
    edge*=envelope**1.53*(1.-.73*ease(t,.082,apex+.16))
    mix(x,edge,-10.91)
    # A turbulent shear layer trails the wing.
    whip=grain(r,length,773.,4500.)+.47*grain(r,length,3120.,10900.)
    whip*=envelope**1.98*drift(r,length,47.,1.78)
    mix(x,whip,-7.41)
    # The pressure peak rattles the transport on the first pass.
    rush=grain(r,length,44.,124.)*np.exp(-.5*((t-apex)/.047)**2)
    mix(x,rush,-7.3 if i==0 else -8.6)
    jetbody=eq(x,(343.,1.91,.73),(2110.,-1.62,.92),(4280.,-1.34,.83))
    # A delayed wash against the fuselage scatters toward the open ramp.
    y=jetbody.copy()
    play(y,.017, -color(jetbody,120.,4280.),-12.3)
    play(y,.046,color(jetbody,68.,2620.),-15.)
    play(y,.114,color(jetbody,71.,1430.),-18.)
    y*=ease(t,.0,.046)*ease(t,length,length-.96)
    return one(name,y,(-12.9,-13.5)[i],-2.21,34.,15300.,.002,.13,.81)

def drone():
    r=random('VDrone')
    s=6.874
    t=clock(s)
    x=blank(s)
    # A four-blade pusher propeller with slow governor correction and a thin reduction gear.
    frequency=24.6
    spin=variation(r,s,1.73,.314)
    base=t*(tau*round(s*frequency)/s)+spin*.1134+.013*variation(r,s,12.4,5.3)
    h=t*0.
    for harmonic,amount in ((1,-10.),(2,-4.),(3,-9.),(4,0.),(5,-11.),(6,-6.3),(8,-3.3),(12,-4.),(16,-4.1),(20,-5.6),(24,-11.),(32,-15.6),(44,-18.),(52,-24.)):
        h+=np.sin(base*harmonic+r.uniform(-pi,pi))*amp(amount)*flutter(r,s,6.,1.23)
    rotor=1.+.281*np.sin(base*4.)+.126*np.sin(base*8.+1.2)
    mix(x,h,3.98)
    mix(x,shaft(r,t,56.31,[(11,0.),(16,-2.7),(21,-4.1),(26,-6.8),(32,-9.9)],.012,2.3),-10.41)
    mix(x,tiled(r,'hover',.09,2.42,s,1.279,124.,3140.),-7.1)
    mix(x,tiled(r,'truck',23.844,5.207,s,1.016,220.,4400.),-2.27)
    mix(x,wind(r,s,268.,1730.,1.83,1.35)*rotor,-7.21)
    mix(x,wind(r,s,120.,262.,1.28,1.18),-7.9)
    mix(x,wind(r,s,1090.,4940.,4.8,1.45),-14.4)
    x=cycle_eq(x,(195.,1.1,1.),(406.,2.9,.8),(1820.,-1.31,.78))
    return loop('VDrone',x,-18.2,-3.2,58.,6590.,.64,1.94)

def blade_rush(r,t,loaded):
    """Blade passage pressure, load ripples and air impulses tied to the 4-blade rig."""
    s=duration(t)
    turns=round(35.1*s/tau)
    p=t*(turns/s)
    p+=.0023*variation(r,s,1.33)+.00031*variation(r,s,10.,3.2)
    raw=p*4.
    index=np.floor(raw+.5).astype(int)%4
    where=raw%1.
    scale=(np.array([1.06,.83,.957,.74]) if loaded else np.array([1.03,.82,.946,.853]))[index]
    k=((where+.5)%1.-.5)
    width=.074 if loaded else .089
    pressure=np.exp(-(k/width)**2)-.61*np.exp(-((k-.13)/(width*1.46))**2)
    pressure+=.42*np.exp(-((k+.26)/(width*.62))**2)
    shape=np.exp(-((k+.042)/.174)**2)*scale
    pulse=.76+(1.26 if loaded else 1.07)*shape+.19*np.cos(p*tau-.61)
    body=pressure*scale*flutter(r,s,13.,1.66)
    flap=cyc_noise(r,s,73.,189.)+.63*cyc_noise(r,s,188.,720.)
    hiss=cyc_noise(r,s,706.,3280.)+.43*cyc_noise(r,s,3180.,7410.)
    # An advancing blade encounters its predecessor's turbulent wake.
    buff=flap*pulse+.97*shape*hiss*flutter(r,s,41.,1.64)
    low=cycle_color(body,24.,240.,2)
    return unit(low),unit(buff),pulse

def blade_recording(t,key,at,secs,source_bpf,speed,lo,hi):
    """Re-time a recorded blade train around its pressure maxima. Matching
    passage cadence here preserves the spectrum of the original airflow.
    """
    x=color(local(key,at,secs),lo,hi)
    n=round(duration(t)*35.1*4./tau)
    hop=len(t)/n
    e=np.abs(x)
    a=np.dot(e,np.exp(1j*tau*source_bpf*np.arange(len(x))/RATE))
    center=(1.+np.angle(a)/tau)*RATE/source_bpf
    starts=np.arange(center,len(x)-hop*.801,RATE/source_bpf)
    starts=starts[starts>hop*.768]
    grain_samples=np.arange(-int(hop*.727),int(hop*.727))
    w=ease(np.abs(grain_samples/hop),.727,.273)
    y=np.zeros_like(t)
    power=y.copy()
    addr=np.arange(len(x))
    for j in range(n):
        samples=starts[j%len(starts)]+grain_samples*speed
        indices=(round(j*hop)+grain_samples)%len(t)
        y[indices]+=np.interp(samples,addr,x)*w
        power[indices]+=w*w
    return unit(y/np.sqrt(power))

def helicopter(loaded):
    name=('VDrive' if loaded else 'VIdle')+'2'
    r=random(name)
    # Use 31 complete main-rotor turns, for exactly 124 blade passages.
    s=round((tau*31./35.1)*RATE)/RATE
    t=clock(s)
    x=blank(s)
    low,buff,pulse=blade_rush(r,t,loaded)
    mix(x,low,-4.56 if loaded else -6.31)
    mix(x,buff,-3.18 if loaded else -4.94)
    field=blade_recording(t,'wings',1.578 if loaded else .11,7.66,17.18,1.05 if loaded else .97,112.,8940.)
    mix(x,field*(pulse*.43+.61),.61 if loaded else -.78)
    field=blade_recording(t,'spin',.614 if loaded else .074,5.1,16.85,1.06 if loaded else .956,84.,7740.)
    mix(x,field,-3.57 if loaded else -1.94)
    field=blade_recording(t,'rotor',.117 if loaded else .047,5.91,17.923,.971,42.,417.)
    mix(x,field,-5.31 if loaded else -4.87)
    mix(x,tiled(r,'hover',.018,2.56,s,1.301 if loaded else 1.291,540.,7300.),-9.78 if loaded else -10.37)
    # Tail gearbox and two turbine stages make the upper texture distinct from a piston vehicle.
    mix(x,shaft(r,t,24.78,[(4,0.),(8,-5.1),(12,-8.1),(16,-9.4),(20,-11.)],.006),-11.2)
    mix(x,turbine_cluster(r,t,2,146. if loaded else 138.),-12.1)
    h=tiled(r,'cabin',21.46 if loaded else 3.11,8.3,s,.867 if loaded else .824,184.,6210.)
    h=cycle_eq(h,(680.,-4.3,4.),(3370.,-5.1,2.34),(5190.,-5.7,1.77))
    mix(x,h,-8.7 if loaded else -9.83)
    h=tiled(r,'turbine',6.41 if loaded else 2.71,7.6,s,.827 if loaded else .768,364.,8740.)
    mix(x,h,-10.97 if loaded else -12.56)
    mix(x,wind(r,s,34.,126.,2.9,.96)*pulse,-5.9 if loaded else -8.6)
    mix(x,wind(r,s,620.,4170.,2.27,1.26)*pulse,-12.1 if loaded else -14.3)
    x=cycle_eq(x,(77.,1.6,1.36),(328.,-1.23,.69),(1780.,1.24,.91),(3570.,-1.6,.79))
    return loop(name,x,-16.72 if loaded else -17.51,-2.56,29.,11400.,.83,1.46)

def build():
    cabin();airlifter();jet_far();drone()
    for i in range(2):jet(i);helicopter(bool(i))
    print('Rendered transport, escorts, rotorcraft, drone and distant flight',flush=True)

if __name__=='__main__':build()
