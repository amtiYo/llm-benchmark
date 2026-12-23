"""Audit field recordings, PCM files, loop seams and representative mixes.
This script performs array math only and never opens an audio device.
"""
from console import *
from cairn import IDLE,RATIO,CYCLE,LINKS,RUN
from skua import PROP_CYCLE,BLADES,IDLE_RPM,GOV_RPM,GUST_PERIOD,GEAR_TIME
from main_gun import CLOSE,FIELD,NEAR_GAIN,FAR_GAIN
import lucerna,air_warning,span,quad

def bank():
    for k in range(8):
        for prefix,kind,cycle,gain in (
            ('VIdle','idle',True,.28),('VDrive','drive',True,.28),
            ('VStart','ignition',False,.36),('VBoard','boarding',False,.36),
            ('VDoor','dismount',False,.36),('VBrake','braking',False,.32),
            ('VCrash','collision',False,.55),('VHit','plate impact',False,.40)):
            yield prefix+str(k),kind,cycle,gain
    for name,group,cycle,gain in (
        ('VGust','canopy airflow',True,.16),
        ('VAltitude','terrain warning',False,.18),('VStall','stall horn',False,.16),
        ('VJetWash','waterjet wash',True,.16),
        ('VGearUp','retract gear',False,.33),('VGearDown','extend gear',False,.33),
        ('VTread','tank tracks',True,.15),('VRumble','road',True,.13),('VTrack','heavy tread',True,.13),
        ('VWake','spray',True,.13),('VFire','burning wreck',True,.24),
        ('VCabin','transport interior',True,.22),('VAirlift','transport exterior',True,.26),
        ('VJetFar','distant flight',True,.19),('VDrone','reconnaissance',True,.19),
        ('VJet0','escort one',False,.48),('VJet1','escort two',False,.48),
        ('VRamp','cargo hydraulics',False,.46),('VGreen','jump cue',False,.35),
        ('VBelt0','primary selector',False,.31),('VBelt1','secondary selector',False,.31)):
        yield name,group,cycle,gain

    yield quad.MIDDLE
    yield from span.BANK
    for k in range(4):yield 'GTank'+str(k),'near main gun',False,NEAR_GAIN
    for k in range(2):yield 'GFTank'+str(k),'distant main gun',False,FAR_GAIN

GAINS={name:gain for name,group,cycle,gain in bank()}

def source_audit():
    entries=sources.donors()
    assert {p.stem for p in RAW.glob('*.mp3')}==set(entries)
    for name,data in entries.items():
        assert sources.digest(RAW/(name+'.mp3'))==data['sha256']
        assert data['license']==sources.LICENSE
        assert data['id'] in data['file'] and data['id'] in data['page']
    shared=existing()
    for name in ('bolt','slide','gear','brick','water'):
        path=ROOT.parent/'Arms'/'Raw'/(name+'.mp3')
        assert shared[name]['license']==sources.LICENSE
        assert sources.digest(path)==shared[name]['sha256']
    others=5
    for album,names in (*span.SHARED.items(),*quad.SHARED.items()):
        for key in names:
            shared_file(album,key)
            others+=1
    print(f'{len(entries)} motor recordings and {others} shared foley sources passed their hashes')

def verify():
    hashes=set()
    rows=[]
    total=0.
    size=0
    score=[]
    for name,kind,cycle,gain in bank():
        path=READY/(name+'.wav')
        size+=path.stat().st_size
        checksum=sources.digest(path)
        assert checksum not in hashes,name
        hashes.add(checksum)
        x=sound(name)
        total+=duration(x)
        assert np.isfinite(x).all() and abs(np.mean(x))<.00014,name
        tp=db(true_peak(np.pad(x,288,mode='wrap') if cycle else x))
        assert -22.<tp<-1.87,(name,tp)
        seam=''
        if cycle:
            v=np.r_[x[-1:],x]
            step=abs(v[1]-v[0])/rms(np.diff(x))
            bend=abs(x[-1]+x[1]-2.*x[0])/rms(np.diff(x,2))
            score.append(max(step,bend))
            seam='%.4f'%score[-1]
            assert max(step,bend)<1.9,(name,step,bend)
            assert max(abs(x[0]),abs(x[-1]))<.017,name
            assert -20.6<db(rms(x))<-15.8,(name,db(rms(x)))
            power=np.mean(x[:len(x)//4800*4800].reshape(-1,4800)**2,axis=1)
            assert np.min(power)>.1*rms(x)**2,(name,db(np.sqrt(np.min(power))))
        else:
            assert x[0]==0. and x[-1]==0. and db(rms(x[-count(.005):]))<-48.,name
            assert db(loudest(x,31.))>-23.,name
        if name in quad.REFERENCES:
            hz=quad.RPM[quad.REFERENCES.index(name)]/120.
            assert duration(x)==quad.CYCLE and hz*quad.CYCLE%1.==0.
            p=np.arange(len(x))/RATE
            band=color(x,1740.,7000.)
            power=abs(np.exp(1j*p*tau*hz)@(band*band))/np.sum(band*band)
            assert db(power)> -29.,(name,db(power))
            print(f'{name} {hz*quad.CYCLE:.0f} firing orders, mechanical modulation {db(power):.2f} dB')
        if name in ('VIdle4','VDrive4'):
            assert duration(x)==CYCLE
            order=IDLE*(RATIO if 'Drive' in name else 1.)
            assert abs(order*CYCLE/12.-round(order*CYCLE/12.))<1.e-6
        if name in ('VIdle5','VDrive5'):
            assert duration(x)==PROP_CYCLE
            revs=(GOV_RPM if name=='VDrive5' else IDLE_RPM)*PROP_CYCLE/60.
            assert abs(revs-round(revs))<1.e-6
            f=revs*BLADES/PROP_CYCLE
            p=np.arange(len(x))/RATE
            level=db(abs(np.exp(1j*p*tau*f)@x)/len(x))
            assert level>-39.,(name,f,level)
            print(f'{name} {revs:.0f} revolutions, {f:.3f} Hz blade-pass coefficient {level:.2f} dB')
        if name=='VGust':assert duration(x)==GUST_PERIOD
        if name in ('VIdle6','VDrive6'):
            assert duration(x)==lucerna.MARINE_CYCLE
            revs=lucerna.LOAD_RPM if name=='VDrive6' else lucerna.IDLE_RPM
            t=np.arange(len(x))/RATE
            for rpm in revs:
                order=rpm*.1
                assert order*duration(x)%12==0.
                v=db(abs(np.exp(1j*t*tau*order)@x)/len(x))
                assert v>-46.,(name,rpm,v)
                print(f'{name} {rpm:.0f} RPM, {order:.2f} Hz pressure coefficient {v:.2f} dB')
        if name=='VJetWash':assert duration(x)==lucerna.WASH_PERIOD
        if name=='VAltitude':
            assert len(x)==count(air_warning.PULL)
            for pos in air_warning.PULSES:
                top=db(rms(x[count(pos+.007):count(pos+.067)]))
                assert -21.<top<-10.,(name,pos,top)
                if pos!=air_warning.PULSES[-1]:
                    rest=db(rms(x[count(pos+.103):count(pos+.124)]))
                    assert rest<top-12.,(name,pos,top,rest)
        if name=='VStall':
            assert len(x)==count(air_warning.STALL)
            sustain=x[count(.067):count(.417)]
            assert -16.<db(rms(sustain))<-11.
            f={int(k) for k,v in peaks(sustain,n=6)}
            assert any(424<i<435 for i in f) and any(634<i<647 for i in f),f
        if name in ('VGearUp','VGearDown'):assert len(x)==count(GEAR_TIME)
        if name=='VTread':
            assert duration(x)==RUN and LINKS*RUN%16==0
        if name.startswith('GTank'):
            assert duration(x)==CLOSE
            assert -12.7<db(loudest(x,100.))<-9.
            assert db(rms(x[:count(.004)]))>-18.
            assert db(rms(x[count(.498):count(.763)]))<-19.
            assert -57.<db(rms(x[count(1.59):count(1.91)]))<-34.
        if name.startswith('GFTank'):assert duration(x)==FIELD
        if name=='VRamp':assert len(x)==182400
        if name in ('VIdle2','VDrive2'):assert abs(duration(x)*35.1/tau-31.)<.0001
        if name in ('VJet0','VJet1'):
            apex=np.argmax(signal.fftconvolve(x*x,np.ones(count(.051)),mode='same'))/RATE
            assert .09<apex<.34,(name,apex)
            print(f'{name} strongest window centered at {apex:.3f} s')
        rows.append((name,kind,'loop' if cycle else 'once',f'{duration(x):.6f}',f'{gain:.2f}',f'{tp:.2f}',
                     f'{db(loudest(x,31.)):.2f}',f'{db(rms(x)):.2f}',seam,checksum))
    assert {p.stem for p in READY.glob('*.wav')}==set(GAINS)
    print(f'{len(rows)} unique PCM16 mono clips at 48 kHz, {total:.3f} seconds, {size/1048576:.3f} MiB')
    print(f'{len(score)} loop seams, largest boundary slope or curvature {max(score):.3f} x typical RMS')
    with (ROOT/'Clips.csv').open('w',newline='') as f:
        out=csv.writer(f)
        out.writerow(('key','group','play','seconds','suggested_gain','true_peak_dBTP','max_31ms_dBFS','rms_dBFS','seam_ratio','sha256'))
        out.writerows(rows)

def layer(x,name,at=0.,gain=1.):
    y=sound(name)*GAINS[name]
    if np.ndim(gain):
        assert len(gain)==len(x)
        x+=np.resize(y,len(x))*gain
    else:play(x,at,y*gain)

def pickup(key,rate,weight):
    x=sound(key)
    samples=np.cumsum(rate)-rate[0]
    return np.interp(samples,np.arange(len(x)),x,period=len(x))*weight*GAINS[key]

def driving(kind):
    t=clock(8.82)
    x=blank(duration(t))
    k=str(kind)
    layer(x,'VStart'+k)
    layer(x,'VBoard'+k)
    load=ease(t,1.08,3.54)-ease(t,4.14,4.87)+.763*ease(t,4.87,5.67)-.763*ease(t,6.17,7.04)
    engine=ease(t,.0,1.63 if kind==2 else .441)*ease(t,8.74 if kind==2 else 8.22,7.87)
    if kind==7:
        engine=ease(t,.397,1.08)*ease(t,8.52,7.88)
        rate=1.+(quad.RPM[2]/quad.RPM[0]-1.)*load
        idle=np.clip(rate,.8,2.)
        mid=np.clip(rate/(quad.RPM[1]/quad.RPM[0]),.53,1.88)
        drive=np.clip(rate/(quad.RPM[2]/quad.RPM[0]),.52,1.08)
        a=ease(load,.10,.23)
        b=ease(load,.47,.73)
        c=a*.5+b*.5
    elif kind==2:
        rate=.59+.42*engine+.014*load
        idle=drive=rate
        c=load
    elif kind==5:
        engine=ease(t,.17,1.67)*ease(t,8.62,7.88)
        ratio=GOV_RPM/IDLE_RPM
        rate=1.+(ratio-1.)*load
        idle=np.clip(rate,.76,1.94)
        drive=np.clip(rate/ratio,.52,1.11)
        c=ease(load,.21,.54)
    elif kind==6:
        engine=ease(t,.17,1.06)*ease(t,8.52,7.88)
        ratio=lucerna.LOAD_RPM[0]/lucerna.IDLE_RPM[0]
        rate=1.+(ratio-1.)*load
        idle=np.clip(rate,.85,2.25)
        drive=np.clip(rate/ratio,.48,1.08)
        c=ease(load,.22,.46)
    else:
        rate=.96+1.77*load
        idle=np.clip(rate,.85,1.82)
        drive=np.clip(rate/2.25,.56,1.26)
        c=ease(load,.18,.48)
    if kind==7:
        w=np.cos(a*pi*.5),np.sin(a*pi*.5)*np.cos(b*pi*.5),np.sin(b*pi*.5)
        assert np.max(np.abs(w[0]*w[2]))<.0001 and np.max(np.abs(sum(l*l for l in w)-1.))<1.e-5
        for clip,rate,weight in zip(quad.REFERENCES,(idle,mid,drive),w):
            x+=pickup(clip,rate,weight*engine)
        overlap=((a>.16)&(a<.84))|((b>.16)&(b<.84))
    else:
        drive_mix=pickup('VDrive'+k,drive,np.sin(c*pi*.5)*engine)
        idle_mix=pickup('VIdle'+k,idle,np.cos(c*pi*.5)*engine)
        x+=drive_mix+idle_mix
        overlap=(c>.16)&(c<.84)
    transition=db(rms(x[overlap]))
    assert -36.<transition<-21.,(kind,transition)
    if kind==5:
        x+=pickup('VGust',.78+.42*load,ease(load,.093,.911))
        layer(x,'VGearUp',1.737)
        layer(x,'VGearDown',5.51)
        layer(x,'VAltitude',2.637)
        layer(x,'VAltitude',3.637)
        layer(x,'VStall',5.417)
        layer(x,'VStall',6.417)
    if kind==6:
        x+=pickup('VJetWash',.82+.29*load,ease(load,.062,.884))
    if kind==7:layer(x,'VRumble',gain=load)
    if kind not in (2,4,5,6,7):layer(x,('VTrack','VWake','','VRumble')[kind],gain=load)
    if kind==4:
        x+=pickup('VTread',np.clip(1.573*load,.48,1.46),ease(load,.0,.521))
        layer(x,'GTank0',2.03)
        layer(x,'GTank2',6.30)
    if kind==0:layer(x,'VRumble',gain=.57*load)
    layer(x,'VBelt0',2.94)
    layer(x,'VHit'+k,3.47)
    layer(x,'VHit'+k,3.534)
    layer(x,'VCrash'+k,4.357)
    layer(x,'VBrake'+k,6.714)
    layer(x,'VDoor'+k,7.87)
    tp=db(true_peak(x))
    assert tp<-.46,(kind,tp)
    print(f'Vehicle {kind}  test mix {tp:6.2f} dBTP    crossfade RMS {transition:6.2f} dBFS')

def airlift():
    t=clock(12.)
    x=blank(duration(t))
    clear=5.8
    opened=ease(t,clear-3.8,clear)
    layer(x,'VCabin',gain=np.sqrt(1.-opened*.68))
    layer(x,'VAirlift',gain=opened*.81)
    for name,when in [('VRamp',clear-3.8),('VGreen',clear),('VJet0',clear+.539),('VJet1',clear+1.799)]:
        layer(x,name,when)
    tp=db(true_peak(x))
    assert tp<-.46,tp
    print(f'Transport test mix {tp:.2f} dBTP')

def valves():
    # Mechanical rattles need to follow the firing phase. A periodic detector
    # isolates the pressure envelope of the high-frequency cylinder noise.
    for k,base in ((0,48.),(1,60.),(3,44.),(4,IDLE)):
        for name,f in (('VIdle',base),('VDrive',base*RATIO)):
            x=sound(name+str(k))
            t=np.arange(len(x))/RATE
            band=color(x,1830.,7000.)
            strength=db(abs(np.exp(1j*t*tau*f)@(band*band))/np.sum(band*band))
            assert strength>-29.,(name,k,strength)
    for name,rpm in (('VIdle6',lucerna.IDLE_RPM),('VDrive6',lucerna.LOAD_RPM)):
        x=sound(name)
        t=np.arange(len(x))/RATE
        band=color(x,1830.,7000.)
        for speed in rpm:
            v=db(abs(np.exp(1j*t*tau*speed*.1)@(band*band))/np.sum(band*band))
            assert v>-31.,(name,speed,v)
    print('All piston engines retain valve detail at the expected firing order')

def bridge():
    assert len(sound('VSpanGate'))==count(span.GATE)
    assert len(sound('VSpanDrive'))==count(span.STROKE)
    bell=sound('VSpanBell')
    assert db(rms(bell[count(span.PULSE):]))< -33.
    assert db(rms(bell[:count(.08)]))> -21.
    for stop in ('VSpanHigh','VSpanLow'):
        x=blank(11.57)
        layer(x,'VSpanRelay')
        for k in range(12):layer(x,'VSpanBell',.063+k*span.PULSE)
        layer(x,'VSpanGate',.117)
        layer(x,'VSpanDrive',1.75)
        layer(x,stop,1.75+span.STROKE)
        peak=db(true_peak(x))
        assert -11.<peak<-2.,(stop,peak)
        print(f'Bridge sequence through {stop} {peak:.2f} dBTP')

def main():
    source_audit()
    verify()
    valves()
    for k in range(8):driving(k)
    airlift()
    bridge()

if __name__=='__main__':main()
