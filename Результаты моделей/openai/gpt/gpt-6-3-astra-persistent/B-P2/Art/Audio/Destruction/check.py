"""Offline-only checks for the D-series bank. Uses signal arrays, no playback."""
from exterior import *

BANK={
    'Blast':(4,'HE impact',.57),
    'Shell':(4,'offshore shell',.61),
    'Pass':(4,'incoming shell',.25),
    'Far':(4,'distant blast',.34),
    'Wreck':(3,'vehicle destruction',.55),
    'Water':(3,'sea impact',.54),
    'Wash':(2,'returning spray',.27),
    'Cave':(3,'collapse',.46),
    'Distant':(2,'distant collapse',.30),
    'Glass':(3,'pane',.24),
    'Stone':(3,'masonry',.29),
    'Steel':(3,'alloy',.26),
    'Wood':(3,'timber',.27),
    'Earth':(3,'aggregate',.22)
}

def source_audit():
    entries=sources.donors()
    assert {p.stem for p in RAW.glob('*.mp3')}==set(entries)
    for name,d in entries.items():
        assert sources.digest(RAW/(name+'.mp3'))==d['sha256']
        assert d['license']==sources.LICENSE and d['id'] in d['file'] and d['id'] in d['page']
    shared=existing()
    for name in ('brick','water'):
        path=ROOT.parent/'Arms'/'Raw'/(name+'.mp3')
        assert shared[name]['license']==sources.LICENSE
        assert sources.digest(path)==shared[name]['sha256']
    print(f'{len(entries)} source recordings and 2 shared recordings passed their hashes')

def verify():
    hashes=set()
    rows=[]
    total=0.
    size=0
    pressure=[]
    for group,(n,desc,gain) in BANK.items():
        levels=[]
        air=[]
        peaks=[]
        for i in range(n):
            key='D'+group+str(i)
            path=READY/(key+'.wav')
            size+=path.stat().st_size
            checksum=sources.digest(path)
            assert checksum not in hashes,key
            hashes.add(checksum)
            x=sound(key)
            total+=duration(x)
            assert np.isfinite(x).all() and abs(np.mean(x))<.00014,key
            assert x[0]==0. and x[-1]==0. and db(rms(x[-count(.005):]))<-56.,key
            tp=db(true_peak(x))
            assert -20.<tp<-1.51,(key,tp)
            energy=signal.fftconvolve(x*x,np.ones(count(.031)),mode='same')
            apex=np.argmax(energy)/RATE
            peaks.append(apex)
            level=db(loudest(x,31.))
            levels.append(level)
            hi=db(rms(color(x,3300.,13900.,3))/rms(x))
            air.append(hi)
            if group=='Pass':
                assert len(x)==count(.86) and .458<apex<.82,(key,apex)
                # The strongest narrow-band frequency descends before impact.
                def tone(a,b):
                    section=x[count(a):count(b)]
                    freqs,power=signal.welch(section,fs=RATE,nperseg=3072)
                    band=(freqs>=420)&(freqs<3800)
                    return freqs[band][np.argmax(power[band])]
                first,last=tone(.197,.453),tone(.676,.826)
                assert first>last*1.14,(key,first,last)
            if group=='Wash':
                assert .55<apex<1.6,(key,apex)
                assert db(loudest(x[:count(.13)],31.))<level-10.,key
                assert -40.<db(loudest(x[count(2.4):],31.))<level-4.,key
            if group in ('Cave','Distant'):
                assert .391<apex<1.676,(key,apex)
            if group in ('Blast','Shell','Wreck','Water'):
                assert apex<.132,(key,apex)
                low=db(rms(color(x[:count(.19)],38.,238.,3)))
                assert low>-21.,(key,low)
                pressure.append(low)
            if group in ('Distant','Far'):
                assert hi<-18.,(key,hi)
            rows.append((key,desc,'once',f'{duration(x):.6f}',f'{gain:.2f}',f'{tp:.2f}',f'{level:.2f}',
                f'{db(rms(x)):.2f}',f'{apex:.4f}',f'{hi:.2f}',checksum))
        assert np.ptp(levels)<2.,(group,levels)
        print(f'{group:8s} max 31 ms {np.mean(levels):5.2f} dBFS   high band {np.mean(air):5.2f} dB   apex range {min(peaks):5.3f}–{max(peaks):5.3f} s')
    assert {p.stem for p in READY.glob('*.wav')}=={row[0] for row in rows}
    print(f'{len(rows)} unique PCM16 mono clips at 48 kHz, {total:.3f} seconds, {size/1048576:.3f} MiB')
    print(f'Close pressure, initial 190 ms at 38–238 Hz, {min(pressure):.2f} to {max(pressure):.2f} dBFS')
    with (ROOT/'Clips.csv').open('w',newline='') as f:
        out=csv.writer(f)
        out.writerow(('key','group','play','seconds','suggested_gain','true_peak_dBTP','max_31ms_dBFS','rms_dBFS','apex_seconds','relative_air_dB','sha256'))
        out.writerows(rows)

def cue(x,group,i,t,gain=1.):
    n,desc,scale=BANK[group]
    y=sound('D'+group+str(i%n))
    return play(x,t,y*scale*gain)

def stress():
    results=[]
    for k in range(6):
        # A shell reaches a facade, followed by a collapse and another blast.
        x=blank(6.517)
        cue(x,'Pass',k,.0)
        cue(x,'Shell',k,.86)
        cue(x,'Stone',k,.86,.88)
        cue(x,'Glass',k,.86,.757)
        cue(x,'Steel',k,.86,.617)
        cue(x,'Cave',k,.86)
        cue(x,'Far',k,.343,.9)
        cue(x,'Wreck',k,1.569,.78)
        results.append(db(true_peak(x)))
        # Rapid impacts from a distant volley and a nearer coastal pair.
        x=blank(6.317)
        for j in range(9):cue(x,'Far',k+j,.489*j,.777)
        cue(x,'Water',k,1.59)
        cue(x,'Wash',k,2.38)
        cue(x,'Wash',k+1,3.239,.77)
        cue(x,'Distant',k,1.393,.717)
        cue(x,'Blast',k,2.01)
        cue(x,'Earth',k,2.01)
        results.append(db(true_peak(x)))
        # Local water pressure followed by two columns at different ranges.
        x=blank(6.875)
        cue(x,'Water',k,.046)
        cue(x,'Wash',k,.817+.061*k)
        cue(x,'Water',k+1,1.719,.763)
        cue(x,'Wash',k+1,2.633,.763)
        results.append(db(true_peak(x)))
        # Break and debris layers during a burst of cannon fire.
        x=blank(5.491)
        for j in range(6):
            cue(x,'Blast',j+k,j*.236,.734)
            cue(x,('Steel','Wood','Stone','Glass')[(j+k)%4],j,j*.236,.871)
        cue(x,'Cave',k,.944,.845)
        results.append(db(true_peak(x)))
    print(f'{len(results)} overlapping destruction mixes, highest true peak {max(results):.2f} dBTP')
    assert max(results)<-.35,results

def main():
    source_audit()
    verify()
    stress()

if __name__=='__main__':main()
