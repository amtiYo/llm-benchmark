"""Silent sample, timing and rapid-fire mix verification."""
from kitmix import *
from cove import STYLE
from hardware import MOUNTS
from support import CUES
import json

NEAR=.42
FAR=.29
LOCAL={
    'muted':'Two isolated near transients. Treated separately from their outdoor returns. The repeating effect in the source is excluded.',
    'press':'Only the initial impact from a pneumatic tool. Shortened and filtered for a compact report and the beginning of GSmokePop.',
    'optic':'Fourteen short, separate lens-mount contacts. Re-timed and layered with modal resonance, impacts and cloth.',
    'pawl':'Short groups of socket-wrench teeth. Slowed and filtered underneath accessory motion.',
    'push':'A switch attack and its much quieter return. Added rubber damping and housing vibration. Also used for the optical relay.',
    'release':'The alternate mechanical switch pulse, retimed and layered for the off gesture and optical relay.'
}
OTHER={
    'close':'Brief microphone onset for the Kestrel, Marlin and Atlas.',
    'range':'Air texture on the Vela and P-45 plus separate outdoor returns.',
    'bird':'Short bright onset underneath the Gannet.',
    'long':'An isolated leading edge under the Peregrine.',
    'field':'Filtered delayed outdoor energy for heavier and distant reports.',
    'gear':'Fine latch and carrier contacts synchronized to each action.',
    'bolt':'Small travel and closure sounds for mechanical layers.',
    'slide':'Movement and grip sounds, including Gannet and Peregrine actions.',
    'lift':'Independent lever, shell and gate contacts in the Gannet and Peregrine.'
}

TEXTILE={
    'coat':'Isolated jacket movement layered into the Carrick lift, contact and return.',
    'fabric':'A soft pad sliding under a heavier shell. Filtered to keep the textile detail.',
    'rip':'Two short portions of fastening tape retimed beneath the webbing during the initial lift.'
}

def sources():
    rows=catalog.donors()
    assert set(LOCAL)==set(rows)=={p.stem for p in RAW.glob('*.mp3')}
    text=['# Equipment sound sources','',
        'Each listing carries the [CC0 1.0 dedication](https://creativecommons.org/publicdomain/zero/1.0/). The excerpts come from public high-quality preview files. Both source indexes include the exact contributor links, media URLs and SHA-256 digests. The generated signal layers are original to this project.','']
    cloth=ROOT.parent/'Foley'/'Raw'
    textiles=json.loads((cloth/'sources.json').read_text())
    for title,link,table,manifest,raw in [('Equipment donors','Raw/sources.json',LOCAL,rows,RAW),('Shared weapon donors','../Arms/Raw/sources.json',OTHER,existing(),studio.RAW),('Shared fabric donors','../Foley/Raw/sources.json',TEXTILE,textiles,cloth)]:
        text+=['## '+title,'','[Source index]('+link+')','',
            '|Key|Contributor|Recording|Processing|','|---|---|---|---|']
        for key,description in table.items():
            entry=manifest[key]
            assert entry['license']==catalog.LICENSE and entry['id'] in entry['page'] and entry['id'] in entry['file']
            assert catalog.digest(raw/(key+'.mp3'))==entry['sha256']
            text.append('|%s|%s|[%s](%s)|%s|'%(key,entry['author'],entry['title'],entry['page'],description))
        text.append('')
    text+=['The contributor qubodup identifies U.S. government material as the source for the isolated rifle report. Additional original-source details for the shared recordings appear in the [weapon credits](../Arms/SOURCES.md).','']
    (ROOT/'SOURCES.md').write_text('\n'.join(text))
    print(len(LOCAL),'equipment donors and',len(OTHER)+len(TEXTILE),'shared donors verified.')

def names():
    for k,c in STYLE.items():
        for i in range(4):yield 'GQuiet'+k+str(i),c.span,NEAR,'near'
    for i in range(2):yield 'GQuietBoltLast'+str(i),STYLE['Bolt'].span,NEAR,'last round'
    for i in range(3):yield 'GQFar'+str(i),.756+.042*i,FAR,'distant'
    for i in range(2):yield 'GShove'+str(i),.568,.39,'strike'
    for k,d in MOUNTS.items():yield 'GFit'+k,d,.36,'installation'
    yield 'GFlipUp',.365,.37,'flip'
    yield 'GFlipDown',.365*1.071,.37,'flip'
    yield 'GLampOn',.204,.32,'button'
    yield 'GLampOff',.215,.32,'button'
    for suffix in ('Down','Up'):yield 'GNV'+suffix,.76,.34,'night'
    for key,(secs,gain,tag) in CUES.items():yield key,secs,gain,tag

def timing(x,at,span=.021,minimum=-31.):
    y=x[count(at-.003):count(at+span)]
    p=db(loudest(y,6.))
    assert p>minimum,(at,span,p)
    return p

def verify():
    hashes=set()
    keys=set()
    size=0
    seconds=0.
    columns=['key','group','seconds','suggested_gain','true_peak_dBTP','max_10ms_dBFS','rms_dBFS','sha256']
    rows=[]
    for name,length,mix,group in names():
        path=READY/(name+'.wav')
        digest=catalog.digest(path)
        x=clip(name)
        assert np.isfinite(x).all() and len(x)==count(length)
        assert digest not in hashes and name not in keys
        hashes.add(digest)
        keys.add(name)
        size+=path.stat().st_size
        seconds+=duration(x)
        pk=db(true_peak(np.pad(x,192,mode='wrap') if group=='loop' else x))
        tail=db(rms(x[-count(.005):]))
        assert -20.<pk<-3.41 and abs(x.mean())<.00014
        if group=='loop':
            step=abs(x[0]-x[-1])/rms(np.diff(x))
            bend=max(abs(x[1]-2.*x[0]+x[-1]),abs(x[0]-2.*x[-1]+x[-2]))/rms(np.diff(x,2))
            assert max(step,bend)<.32,(step,bend)
            blocks=x.reshape(-1,count(.01))
            q=db(np.sqrt(np.mean(blocks**2,axis=1)))
            assert np.percentile(q,99)-np.percentile(q,1)<6.4
            print(f'{name} join. Step {step:.3f}, curvature {bend:.3f} in RMS units.')
        else:assert x[0]==0. and x[-1]==0. and tail< -47.,(name,tail)
        if group=='draw':
            timing(x,.218,.019,-24.)
        if group in ('release','shell','touch','bloom'):
            assert db(loudest(x[:count(.012)],6.))> -24.,name
        if group=='plant':
            pull=timing(x,.521,.063,-27.)
            gap=db(loudest(x[count(.703):count(.721)],6.))
            assert gap<pull-15.,(gap,pull)
            timing(x,.81,.061,-28.)
        if group=='toss':
            timing(x,.87*.57,.031,-24.)
        if group=='remote':
            timing(x,.69*.46,.031,-24.)
            timing(x,.397,.018,-30.)
        assert db(loudest(x))> -24.,name
        if group in ('near','last round'):
            assert db(peak(x[:count(.003)]))> -19.,name
        if name.startswith('GQuietBolt'):
            timing(x,.277,.034,-32.)
            timing(x,.502,.031,-32.)
            if group=='near':timing(x,.776,.028,-31.)
        if group=='installation':
            for t in (.571,.65):timing(x,t*length,.023,-27.)
            if name=='GFitMX':timing(x,.926*length,.027,-28.)
        if group=='strike':
            rush=timing(x,.116,.061,-28.)
            return_sweep=timing(x,.403,.054,-30.)
            hit=db(loudest(x[count(.191):count(.205)],6.))
            assert hit<rush-6. and hit<return_sweep-2.,(name,rush,return_sweep,hit)
        if group=='night':
            phases=(.227,.704) if name=='GNVDown' else (.296,.773)
            opening,closing=(timing(x,at*length,.027,-28.) for at in phases)
            sweep=timing(x,.446*length,.039,-36.)
            assert closing>sweep+3. and opening>sweep+1.,(name,opening,sweep,closing)
        if group=='flip':
            timing(x,.011,.021,-27.)
            timing(x,.277 if name=='GFlipUp' else .293,.018,-26.)
        if group=='button':
            timing(x,.013,.024,-28.)
            timing(x,.109 if name=='GLampOn' else .139,.021,-31.)
        rows.append((name,group,'%.4f'%duration(x),'%.3f'%mix if round(mix,2)!=mix else '%.2f'%mix,'%.2f'%pk,'%.2f'%db(loudest(x)),'%.2f'%db(rms(x)),digest))
    assert keys=={p.stem for p in READY.glob('*.wav')}
    assert len(keys)==54
    print(len(rows),'unique mono PCM16 48k cues, %.4f s, %.3f MiB'%(seconds,size/(1024**2)))
    with (ROOT/'Clips.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(columns)
        writer.writerows(rows)

def action_mix():
    peaks=[]
    for keys in ((('GPackPlant',0.),('GPackStick',1.14*.63)),
                 (('GPackToss',0.),('GPackStick',.602)),
                 (('GPackClick',0.),('GPackStick',.69*.46)),
                 (('GSmokeDraw',0.),('GSmokeThrow',.906*.62),('GSmokeBounce0',.844)),
                 (('GSmokePop',0.),('GSmokeBounce1',.004),('GSmokeHiss',.0))):
        x=blank(1.54)
        for name,t in keys:play(x,t,clip(name),db(CUES[name][1]))
        peaks.append(db(true_peak(x)))
    assert max(peaks)<-5.,peaks
    print('Five complete action mixes. Peak %.2f dBTP.'%max(peaks))

def rapid():
    count_patterns=0
    peak_max=-120.
    dips=[]
    for name,c in STYLE.items():
        a=[clip('GQuiet'+name+str(i))*NEAR for i in range(4)]
        b=[wav('G'+name+str(i))*.62 for i in range(4)]
        r=random('assessment'+name)
        tests=[]
        cadence=VOICES[name].cadence
        variants=[]
        for i in range(4):
            for j in range(i):
                t=count(.057)
                corr=signal.fftconvolve(a[i][:t],a[j][:t][::-1])
                variants.append(peak(corr)/np.sqrt(np.dot(a[i][:t],a[i][:t])*np.dot(a[j][:t],a[j][:t])))
        assert max(variants)<.781,(name,variants)
        drops=np.array([db(loudest(bj[:count(.065)],38.)/loudest(aj[:count(.065)],38.)) for aj,bj in zip(a,b)])
        assert np.min(drops)>4.1 and np.max(drops)<12.,(name,drops)
        dips.extend(drops)
        for fps in (0,24,30,45,60,120):
            for n in (4,8):
                idx=r.permutation([0,1,2,3])
                y=blank(n*cadence+c.span+.223)
                for j in range(n):
                    t=j*cadence
                    if fps:t=round(t*fps)/fps
                    play(y,t,a[idx[j%4]])
                tests.append((peak(y),y))
                count_patterns+=1
        worst=max(tests,key=lambda p:p[0])[1]
        dbtp=db(true_peak(worst))
        assert dbtp<-3.2,(name,dbtp)
        peak_max=max(peak_max,dbtp)
        print('%8s %.2f dBTP    %.2f dB mean attenuation    %.3f maximum early correlation'%(name,dbtp,np.mean(drops),max(variants)))
    print('%d patterns, peak %.2f dBTP. Matched 38 ms differences %.2f–%.2f dB.'%(count_patterns,peak_max,min(dips),max(dips)))

if __name__=='__main__':
    sources()
    verify()
    action_mix()
    rapid()
