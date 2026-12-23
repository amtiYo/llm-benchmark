"""Silent QA for source and output integrity, loop joins and game mixes."""
from atmosphere import *
from reports import VOICES
from thunder import NAMES,PROFILES
from wind import SKY,GALE,PINES,RIG,GUSTS
from rain import RAIN,POUR,ROOF

def cues():
    for k,name in enumerate(NAMES):
        group=('near lightning' if k<2 else 'midrange thunder' if k<4 else 'distant thunder')
        yield name,group,False,(.56,.54,.49,.45,.36,.33,.32)[k],PROFILES[k][0]
    for name,group,gain,span in (
        ('WRain','light rain',.14,RAIN),
        ('WDownpour','heavy rain',.19,POUR),
        ('WRoof','sheltered rain',.15,ROOF),
        ('WOvercast','light wind',.11,SKY),
        ('WGale','strong wind',.16,GALE),
        ('WLeaves','wind in pines',.10,PINES),
        ('WLines','wind in rigging',.09,RIG)):
        yield name,group,True,gain,span
    for i,span in enumerate(GUSTS):yield 'WGust'+str(i),'passing gust',False,.22,span

GAIN={k:g for k,_,_,g,_ in cues()}

def source_audit():
    entries=catalog.donors()
    assert {p.stem for p in RAW.glob('*.mp3')}==set(entries)
    for name,data in entries.items():
        assert catalog.digest(RAW/(name+'.mp3'))==data['sha256']
        assert data['license']==catalog.LICENSE
        assert data['id'] in data['file'] and data['id'] in data['page']
    print(f'{len(entries)} CC0 recordings passed file and source checks')

def activity(x,msec=20.):
    m=count(.001*msec)
    return 10.*np.log10(1.e-14+np.mean(x[:(len(x)//m)*m].reshape(-1,m)**2,axis=1))

def verify():
    hashes=set()
    rows=[]
    total=0.
    size=0
    seams=[]
    seen=set()
    for name,kind,cycle,gain,seconds in cues():
        assert name not in seen,name
        seen.add(name)
        path=READY/(name+'.wav')
        size+=path.stat().st_size
        checksum=catalog.digest(path)
        assert checksum not in hashes,name
        hashes.add(checksum)
        x=pcm(name)
        assert len(x)==count(seconds),(name,duration(x),seconds)
        assert np.isfinite(x).all() and abs(np.mean(x))<.00014,name
        total+=duration(x)
        tp=db(true_peak(np.pad(x,288,mode='wrap') if cycle else x))
        assert -16.<tp<-2.47,(name,tp)
        seam=''
        if cycle:
            first=abs(x[0]-x[-1])/rms(np.diff(x))
            bend=abs(x[-1]+x[1]-2.*x[0])/rms(np.diff(x,2))
            seams.append(max(first,bend))
            seam='%.4f'%seams[-1]
            assert max(first,bend)<1.9,(name,first,bend)
            assert max(abs(x[0]),abs(x[-1]))<.017,name
            assert -23.6<db(rms(x))<-16.8,(name,db(rms(x)))
            quiet=activity(x,131.).min()
            assert quiet>db(rms(x))-14.,(name,quiet)
        else:
            assert x[0]==0. and x[-1]==0. and db(rms(x[-count(.005):]))<-48.,name
            assert db(loudest(x,31.))>-23.,name
            if name in NAMES:
                assert db(rms(x[count(.71):count(2.61)]))>-34.,name
                assert db(rms(x[count(3.41):count(4.31)]))>-44.,name
                assert db(rms(x[count(.0):count(.119)]))<(-26. if 'Far' in name else 0.),name
                if 'Far' not in name:
                    assert db(loudest(x[:count(.137)],16.))>-22.,name
                else:
                    assert db(rms(color(x,2500.,0.,4))/rms(x))<-38.,name
        rows.append((name,kind,'loop' if cycle else 'once',f'{duration(x):.6f}',f'{gain:.2f}',f'{tp:.2f}',
                     f'{db(loudest(x,31.)):.2f}',f'{db(rms(x)):.2f}',seam,checksum))
    assert {p.stem for p in READY.glob('*.wav')}==seen
    print(f'{len(rows)} unique PCM16 mono clips at 48 kHz, {total:.3f} seconds, {size/1048576:.3f} MiB')
    print(f'{len(seams)} loop seams, largest boundary slope or curvature {max(seams):.3f} x typical RMS')
    with (ROOT/'Clips.csv').open('w',newline='') as f:
        out=csv.writer(f)
        out.writerow(('key','group','play','seconds','suggested_gain','true_peak_dBTP','max_31ms_dBFS','rms_dBFS','seam_ratio','sha256'))
        out.writerows(rows)

def texture():
    # The light curtain should carry distinct near droplets. A heavier
    # shower should have a denser floor and stronger low-frequency runoff.
    light=pcm('WRain')
    heavy=pcm('WDownpour')
    roof=pcm('WRoof')
    texture=[]
    for x in (light,heavy,roof):
        hiss=activity(color(x,1900.,13400.,4),7.31)
        low=db(rms(color(x,57.,186.,4))/rms(x))
        edge=db(rms(color(x,5610.,12000.,3))/rms(x))
        texture.append((np.std(hiss),low,edge))
    assert texture[0][0]>texture[1][0]+.31
    assert texture[1][1]>texture[0][1]+3.
    assert texture[2][2]<texture[0][2]-5.
    # No hidden common waveform when wind or rain pairs crossfade.
    for a,b in (('WRain','WDownpour'),('WOvercast','WGale'),('WLeaves','WLines')):
        x,y=pcm(a),pcm(b)
        corr=signal.fftconvolve(unit(x),unit(y)[::-1])/min(len(x),len(y))
        assert peak(corr)<.093,(a,b,peak(corr))
    print('Rain density, low-frequency runoff, roof damping and loop independence verified')

def storm(seconds,seed,where='pines',strike=0,when=1.41):
    x=blank(seconds)
    t=clock(seconds)
    r=random(seed)
    force=.83+.17*np.sin(.44+t*1.67)
    angle=force*pi*.5
    def add(key,weight):
        layer=pcm(key)
        x[:]+=GAIN[key]*weight*np.resize(np.roll(layer,r.integers(len(layer))),len(x))
    add('WOvercast',np.cos(angle))
    add('WGale',np.sin(angle))
    add('WRain',np.cos(angle))
    add('WDownpour',np.sin(angle))
    add('WLeaves' if where=='pines' else 'WLines',.871)
    gust='WGust'+str(strike%4)
    play(x,.0,pcm(gust)*GAIN[gust])
    key=NAMES[strike]
    play(x,when,pcm(key)*GAIN[key])
    return x

def transitions():
    t=clock(18.81)
    x=blank(duration(t))
    pressure=ease(t,1.2,5.31)-ease(t,13.43,18.64)
    inside=ease(t,5.73,6.26)-ease(t,10.94,11.31)
    for key,amount in (
        ('WOvercast',np.cos(pressure*pi*.5)*(1.-.77*inside)),
        ('WGale',np.sin(pressure*pi*.5)*(1.-.77*inside)),
        ('WRain',np.cos(pressure*pi*.5)*(1.-.88*inside)),
        ('WDownpour',np.sin(pressure*pi*.5)*(1.-.88*inside)),
        ('WRoof',inside),('WLines',.87*pressure*(1.-inside))):
        x+=np.resize(pcm(key),len(x))*GAIN[key]*amount
    for key,at in (('WGust0',.77),('WGust1',3.13),('WGust2',11.68),('WGust3',13.37),
                   ('WThunderFar1',.46),('WThunder1',4.071),('WThunder3',9.734),('WThunderFar2',12.46)):
        y=blank(duration(t))
        play(y,at,pcm(key)*GAIN[key])
        x+=y+inside*(.67*color(y,36.,1360.)-y)
    tp=db(true_peak(x))
    assert tp<-.91,tp
    print(f'Front and shelter transition {tp:.2f} dBTP')

def overlaps():
    tests=[]
    for name,voice in list(VOICES.items())+[('Tank',None)]:
        path=ROOT.parent/('Arms' if voice else 'Motors')/'Ready'
        count_shots=min(9,int(1.11/voice.cadence)+1) if voice else 1
        interval=voice.cadence if voice else 4.27
        clips=[pcm('G'+name+str(k),path) for k in range(min(count_shots,4))]
        for i in (0,1,2,3):
            x=storm(4.327,name+str(i),'pines' if i%2 else 'port',i,1.137)
            for k in range(count_shots):
                at=1.147+.033*i+k*interval
                play(x,at,clips[k%len(clips)]*.62)
            tests.append((db(true_peak(x)),name,i))
    peak_db,source,index=max(tests)
    assert peak_db<-.17,(source,index,peak_db)
    print(f'{len(tests)} silent firing overlaps, highest {peak_db:.2f} dBTP with {source} and thunder {index}')

def airlift():
    t=clock(10.)
    path=ROOT.parent/'Motors'/'Ready'
    x=storm(duration(t),'Transport','port',2,5.273)
    opened=ease(t,1.684,5.484)
    x*=.23+.61*opened
    x+=np.resize(pcm('VCabin',path),len(x))*.22*np.sqrt(1.-opened*.68)
    x+=np.resize(pcm('VAirlift',path),len(x))*.26*opened*.81
    for name,at,gain in (('VRamp',1.684,.46),('VGreen',5.484,.35),('VJet0',6.023,.48),('VJet1',7.283,.48)):
        play(x,at,pcm(name,path)*gain)
    tp=db(true_peak(x))
    assert tp<-.46,tp
    print(f'Transport weather overlap {tp:.2f} dBTP')

def main():
    source_audit()
    verify()
    texture()
    transitions()
    overlaps()
    airlift()

if __name__=='__main__':main()
