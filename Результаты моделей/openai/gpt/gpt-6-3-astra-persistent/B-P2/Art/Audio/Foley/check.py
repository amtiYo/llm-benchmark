"""Integrity, duration, level, loop, gait, timing and layer checks. No playback."""
from strides import *
import prone,bluewater

def bank():
    for surf in SURFACES:
        for i in range(6):yield 'FStep'+surf+str(i),surf,False,.34
    for name,n,group,gain in (
        ('FKit',4,'stride webbing',.13),('FJump',3,'lift',.28),('FLand',3,'pack landing',.42),
        ('FVault',2,'vault',.32),('FLadder',4,'climb',.26),('FLeaf',4,'brush',.17),
        ('FSwim',4,'swim',.28),('FBreath',4,'exertion',.14),('FPain',4,'reaction',.28)):
        for i in range(n):yield name+str(i),group,False,gain
    for name,group,gain in (
        ('FChute','deployment',.54),('FFlutter','canopy',.14),
        ('FHeal','dressing',.26),('FPlate','armor insert',.31),
        ('FHealSet','dressing fastener',.19),('FPlateSet','armor fastener',.21),
        ('FRadioIn','squelch in',.19),('FRadioOut','squelch out',.19),('FChest','cache',.36)):
        yield name,group,name=='FFlutter',gain
    for action in (prone,bluewater):
        for key,secs,gain,tag in action.events():yield key,tag,False,gain

GAINS={name:gain for name,group,looped,gain in bank()}

def source_audit():
    entries=sources.donors()
    assert {p.stem for p in RAW.glob('*.mp3')}==set(entries)
    shared=existing()
    for name in ('bolt','slide','gear','paper','water'):
        path=ROOT.parent/'Arms'/'Raw'/(name+'.mp3')
        assert shared[name]['license']==sources.LICENSE
        assert sources.digest(path)==shared[name]['sha256']
    for name,d in entries.items():
        assert sources.digest(RAW/(name+'.mp3'))==d['sha256']
        assert d['license']==sources.LICENSE and d['id'] in d['file'] and d['id'] in d['page']
    shared_file('Destruction','bubble')
    print(f'{len(entries)} movement recordings and 6 shared recordings passed their hashes')

def verify():
    hashes=set()
    rows=[]
    total=0.
    size=0
    score=[]
    for name,group,looped,gain in bank():
        path=READY/(name+'.wav')
        size+=path.stat().st_size
        checksum=sources.digest(path)
        assert checksum not in hashes,name
        hashes.add(checksum)
        x=sound(name)
        total+=duration(x)
        assert np.isfinite(x).all() and abs(np.mean(x))<.00014,name
        tp=db(true_peak(np.pad(x,288,mode='wrap') if looped else x))
        assert -22.<tp<-2.3,(name,tp)
        seam=''
        if looped:
            step=abs(x[0]-x[-1])/rms(np.diff(x))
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
        for key,seconds in [('FPlate',1.58),('FHeal',2.38),('FFlutter',6.928)]:
            if name==key:assert len(x)==count(seconds)
        if name.startswith('FStep'):
            first=np.flatnonzero(abs(x)>peak(x)*.24)[0]/RATE
            assert first<.062,(name,first)
        if name in ('FChest','FChute','FPlate'):
            apex=np.argmax(signal.fftconvolve(x*x,np.ones(count(.031)),mode='same'))/RATE
            print(f'{name} strongest window centered at {apex:.3f} s')
            interval={'FChest':(.235,.292),'FChute':(.25,.462),'FPlate':(1.29,1.42)}[name]
            assert interval[0]<apex<interval[1],(name,apex)
        rows.append((name,group,'loop' if looped else 'once',f'{duration(x):.6f}',f'{gain:.2f}',f'{tp:.2f}',
                     f'{db(loudest(x,31.)):.2f}',f'{db(rms(x)):.2f}',seam,checksum))
    assert {p.stem for p in READY.glob('*.wav')}==set(GAINS)
    print(f'{len(rows)} unique PCM16 mono clips at 48 kHz, {total:.3f} seconds, {size/1048576:.3f} MiB')
    print(f'{len(score)} loop seam, boundary slope or curvature {max(score):.3f} x typical RMS')
    with (ROOT/'Clips.csv').open('w',newline='') as f:
        out=csv.writer(f)
        out.writerow(('key','group','play','seconds','suggested_gain','true_peak_dBTP','max_31ms_dBFS','rms_dBFS','seam_ratio','sha256'))
        out.writerows(rows)

def cue(x,key,t,gain=1.,speed=1.):
    return play(x,t,bend(sound(key),speed)*GAINS[key]*gain)

def test_motion():
    mx=[]
    for s in SURFACES:
        levels=[]
        for dt in (.156,.207,.273,.352,.49):
            x=blank(4.79)
            r=random('gait'+s+str(dt))
            cue(x,'FBreath1',.084)
            cue(x,'FBreath2',1.214)
            cue(x,'FBreath3',2.31)
            for i,t in enumerate(np.arange(.046,4.2,dt)):
                cue(x,'FStep'+s+str(i%6),t,r.uniform(.93,1.06),r.uniform(.949,1.049))
                cue(x,'FKit'+str(i%4),t,r.uniform(.78,1.26),r.uniform(.913,1.109))
                if i%7==3:cue(x,'FLand'+str(i%3),t)
                if i%5==1:cue(x,'FLeaf'+str(i%4),t-.032)
            levels.append(db(true_peak(x)))
        mx.extend(levels)
    print(f'{len(mx)} layered stride checks, highest {max(mx):.2f} dBTP')
    assert max(mx)<-2.
    x=blank(9.1)
    cue(x,'FChute',.12)
    cue(x,'FFlutter',.369)
    for k in range(4):cue(x,'FBreath'+str(k),1.275+k*1.234)
    cue(x,'FLand1',7.243)
    cue(x,'FStepMetal4',7.246)
    cue(x,'FKit1',7.251)
    for k in range(4):cue(x,'FLadder'+str(k),7.623+k*.161)
    print(f'Canopy, deck landing and climb {db(true_peak(x)):.2f} dBTP')
    assert db(true_peak(x))<-2.

def low_motion():
    # Match the wrist and eye movement in ArmMotion.inl. A planted elbow
    # should follow the cue promptly. Clearance at the end exposes the heel.
    rising=[]
    elbows=[]
    recovery=[]
    for key,secs,gain,tag in prone.events():
        y=sound(key)
        assert count(secs)==len(y),(key,duration(y))
        env=signal.fftconvolve(y*y,np.ones(count(.031)),mode='same')
        center=np.argmax(env)/RATE
        if tag=='slide':
            rising.append(center)
            assert abs(center-prone.KNEE)<.061,(key,center)
            at=prone.PLANT
            contact=db(loudest(y[count(at-.019):count(at+.048)],13.))
            valley=db(loudest(y[count(at-.063):count(at-.027)],13.))
            recovery.append(contact-valley)
            assert contact>-24.9 and contact>valley+3.,(key,valley,contact)
            assert db(loudest(y[count(.291):count(.536)],29.))>-25.,key
        if tag=='crawl':
            elbows.append(center)
            assert .005<center<.074,(key,center)
            assert db(loudest(y[count(.011):count(.044)],11.))> -22.,key
            assert db(loudest(y[count(.229):count(.311)],19.))> -28.,key
        if key=='FProneDown':assert .206<center<.355,(key,center)
        if key=='FProneUp':assert .011<center<.287,(key,center)
    print(f'Knees {min(rising):.3f}–{max(rising):.3f}s, recovery ≥{min(recovery):.1f} dB above release, elbows {min(elbows):.3f}–{max(elbows):.3f}s')
    peaks=[]
    for surf in prone.GROUNDS:
        for i in range(2):
            for interval in (.381,.442,.521,.78):
                y=blank(9.71)
                cue(y,'FProneDown',.0)
                for k in range(8):
                    cue(y,'FCrawl'+surf+str((i+k)%2),.361+k*interval,speed=(.97 if k%2 else 1.03))
                for k in range(5):cue(y,'FBreath'+str(k%4),k*1.49)
                cue(y,'FProneUp',.377+8.*interval)
                cue(y,'FStepHard4',.733+8.*interval)
                cue(y,'FSlide'+surf+str(i),1.024+8.*interval)
                peaks.append(db(true_peak(y)))
    assert max(peaks)<-4.,peaks
    print(f'{len(peaks)} stance and slide sequences. Highest {max(peaks):.2f} dBTP')

def swimming():
    contacts=[]
    crests=[]
    layers=[]
    for key,seconds,gain,group in bluewater.events():
        y=sound(key)
        assert count(seconds)==len(y),(key,duration(y))
        env=signal.fftconvolve(y*y,np.ones(count(.031)),mode='same')
        center=np.argmax(env)/RATE
        first=np.flatnonzero(abs(y)>.24*peak(y))[0]/RATE
        if group=='kick':
            contacts.append(first)
            assert first<.031 and center<.214,(key,first,center)
            assert db(loudest(y[count(.124):count(.275)],31.))>-23.6,key
        elif group=='water entry':
            crests.append(center)
            assert first<.023 and .02<center<.146,(key,first,center)
            assert db(loudest(y[count(seconds-.442):],31.))>-26.,key
        else:
            assert .044<center<.718,(key,center)
    # Test alternating hands, overlapping kicks, randomized exertion and an
    # abrupt water entry in a single channel, prior to panning and ducking.
    for dt in (.448,.664):
        for i in range(4):
            x=blank(6.6)
            r=random('stroke'+str(i)+str(dt))
            cue(x,'FPlunge'+str(i),.01)
            for k,t in enumerate(np.arange(.177,6.,dt)):
                cue(x,'FSwim'+str((k+i)%4),t,1.,r.uniform(.963,1.046))
                cue(x,'FKick'+str((i+3*k)%4),t+.303*dt,1.27,r.uniform(.954,1.061))
            for k in range(4):
                cue(x,'FSwimAir'+str((k+i)%3),.345+k*1.294,1.08,r.uniform(.97,1.03))
            layers.append(db(true_peak(x)))
    assert max(layers)<-3.,layers
    print(f'Kick onset {min(contacts):.3f}–{max(contacts):.3f} s, entry apex {min(crests):.3f}–{max(crests):.3f} s')
    print(f'{len(layers)} overlapping water entries and swim sequences. Highest {max(layers):.2f} dBTP')

def main():
    source_audit()
    verify()
    test_motion()
    low_motion()
    swimming()

if __name__=='__main__':main()
