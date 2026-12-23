"""Verify every staged sound and run silent firing and reload sequences."""
from studio import *
from foley import PORTABLE, RELOAD, ACTIONS
from reports import VOICES
from impacts import SURFACES

def bank():
    for weapon in VOICES:
        for i in range(4):yield 'G'+weapon+str(i),'near shot',.62
        for i in range(2):yield 'GF'+weapon+str(i),'distant report',.50
    for i in range(2):yield 'GBoltLast'+str(i),'near shot',.62
    for i in range(3):yield 'GHull'+str(i),'spent hull',.25
    for weapon in PORTABLE:
        for i in range(5):yield 'GR'+weapon+str(i),'reload',.39
        yield 'GS'+weapon,'switch',.39
    for surface in SURFACES:
        for i in range(3):yield 'GI'+surface+str(i),'material impact',.41
    for head,n,group,mix in (
        ('GDry',3,'empty',.41),('GAim',2,'shoulder movement',.34),
        ('GCase',4,'brass',.25),('GBounce',4,'grenade contact',.37),
        ('GFrag',3,'fragmentation blast',.55),('GSnap',6,'passing round',.42),
        ('GWhiz',3,'passing heavy round',.42)):
        for i in range(n):yield head+str(i),group,mix
    yield 'GPin','grenade draw',.39
    yield 'GThrow','grenade release',.39

def verify(paths=READY,write=True):
    names=set()
    hashes=set()
    table=[]
    count_bytes=0
    seconds=0.
    for name,group,mix in bank():
        assert name not in names,name
        names.add(name)
        path=paths/(name+'.wav')
        count_bytes+=path.stat().st_size
        checksum=file_hash(path.read_bytes())
        assert checksum not in hashes,name
        hashes.add(checksum)
        x=wav(name)
        hi=db(true_peak(x))
        tail=db(rms(x[-count(.005):]))
        seconds+=duration(x)
        assert np.isfinite(x).all() and -25.<hi< -1.32,(name,hi)
        assert abs(x.mean())<.00014,(name,x.mean())
        assert x[0]==0. and x[-1]==0. and tail< -41.,(name,tail)
        assert db(loudest(x))> -28.,name
        if group in ('near shot','passing round','fragmentation blast'):
            assert db(peak(x[:count(.003)]))> -24.,name
        table.append((name,group,'%.4f'%duration(x),'%.2f'%mix,'%.2f'%hi,'%.2f'%db(loudest(x)),'%.2f'%db(rms(x)),checksum))
    assert {p.stem for p in paths.glob('*.wav')}==names
    print('%d unique mono PCM16 clips, %.2f seconds, %.2f MiB'%(len(names),seconds,count_bytes/1048576.))
    if write:
        with (ROOT/'Clips.csv').open('w',newline='') as f:
            w=csv.writer(f)
            w.writerow(('key','group','seconds','suggested_gain','true_peak_dBTP','max_10ms_dBFS','rms_dBFS','sha256'))
            w.writerows(table)
    return table

def sources():
    data=existing()
    paths={p.stem for p in RAW.glob('*.mp3')}
    assert set(data)==paths
    for name,entry in data.items():
        assert file_hash((RAW/(name+'.mp3')).read_bytes())==entry['sha256']
        assert entry['license']=='https://creativecommons.org/publicdomain/zero/1.0/'
        assert entry['id'] in entry['page'] and entry['id'] in entry['file']
    print('%d source recordings, hashes validated'%len(data))

def rapid():
    print('Silent burst test at game cadence, over six timing grids')
    for name,v in VOICES.items():
        sources=[wav('G'+name+str(i)) for i in range(4)]
        r=random('test:'+name)
        tests=[]
        for fps in (0,24,30,45,60,120):
            for count_shots in (4,8):
                idx=r.permutation([0,1,2,3])
                x=blank(count_shots*v.cadence+v.duration)
                for k in range(count_shots):
                    t=k*v.cadence
                    if fps:t=round(t*fps)/fps
                    play(x,t,sources[idx[k%4]])
                tests.append((peak(x),x))
        loudest_mix=max(tests,key=lambda p:p[0])[1]
        dbtp=db(true_peak(loudest_mix*.62))
        assert dbtp<-.35,(name,dbtp)
        print('%9s  peak %5.2f dBTP    100 ms RMS %6.2f dBFS'%(name,dbtp,db(loudest(.62*loudest_mix,100.))))
    for name in PORTABLE:
        for speed in (.94,1.):
            length=ACTIONS[name].seconds*speed
            x=blank(length+.19)
            for i,t in enumerate(RELOAD[:-1]):play(x,length*t,wav('GR'+name+str(i)))
            assert db(true_peak(x*.39))< -3.,name
            assert db(rms(x[count(length+.08):]))< -37.,name
    print('Full and accelerated reload overlaps passed')
    # On a dry chamber the breech remains open after extraction. Check the
    # metallic transients separately from the sustained low field return.
    for empty,n in ((False,4),(True,2)):
        for i in range(n):
            key='GBolt'+('Last' if empty else '')+str(i)
            x=color(wav(key),1510.,8400.,3)
            def metal(a,b):return db(loudest(x[count(a):count(b)],5.))
            assert metal(.26,.33)>-31. and metal(.46,.53)>-31.,key
            if empty:
                assert metal(.922,.97)<-43. and metal(.776,.832)<-29.,key
            else:
                assert metal(.922,.97)>-37. and metal(.776,.832)>-29.,key
    print('Bolt lift, extraction, lock and empty-chamber checks passed')

def main():
    sources()
    verify()
    rapid()
if __name__=='__main__':main()
