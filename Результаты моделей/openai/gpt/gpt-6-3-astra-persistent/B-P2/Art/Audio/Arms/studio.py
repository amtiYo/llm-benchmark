"""Signal processing shared by the Breakwater one-shots. No speakers are opened."""
from functools import lru_cache
import argparse, csv, hashlib, json, os, subprocess, wave, zlib
import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d
from fetch import ROOT, RAW, existing, file_hash
from math import pi, tau

RATE=48000
WORK=ROOT/'work'
READY=ROOT/'Ready'
WORK.mkdir(exist_ok=True)
READY.mkdir(exist_ok=True)

def count(seconds):return max(0,round(seconds*RATE))
def clock(secs):return np.arange(count(secs),dtype=np.float64)/RATE
def duration(x):return len(x)/RATE
def blank(secs):return np.zeros(count(secs),dtype=np.float64)
def amp(db):return 10.**(db*.05)
def db(amp):return 20*np.log10(np.maximum(amp,1.e-12))
def rms(x):return np.sqrt(np.mean(np.square(x)))
def peak(x):return np.max(np.abs(x))
def unit(x):return x/max(1.e-10,rms(x))
def norm(x):return x/max(1.e-10,peak(x))
def clamp(x):return np.clip(x,0.,1.)
def easestep(x):
    t=clamp(x)
    return t*t*(3.-2.*t)
def ease(t,a,b):return easestep((t-a)/(b-a))
def random(key):
    return np.random.default_rng(zlib.crc32(('Breakwater/2/'+str(key)).encode()))

def loudest(x,ms=10.):
    """High-energy RMS over a moving window, for mixing signals of different lengths."""
    w=min(len(x),max(1,count(ms*.001)))
    energy=np.empty(len(x)+1)
    energy[0]=0
    np.cumsum(x*x,out=energy[1:])
    return max(1.e-10,float(np.sqrt((energy[w:]-energy[:-w]).max()/w)))

def setlevel(x,value,time=10.):
    return x*(amp(value)/loudest(x,time))

def fade(x,start=0.,end=.01):
    out=x.copy()
    if start>0:
        k=min(len(out),count(start))
        out[:k]*=easestep(np.arange(k)/max(1,k-1))
    if end>0:
        k=min(len(out),max(1,count(end)))
        out[-k:]*=easestep(np.arange(k-1,-1,-1)/max(1,k-1))
    return out

def play(out,when,sound,level=0.):
    offset=round(when*RATE)
    dest=max(0,offset)
    src=dest-offset
    n=min(len(sound)-src,len(out)-dest)
    if n>0:out[dest:dest+n]+=sound[src:src+n]*amp(level)
    return out

def snip(x,start,secs,end=.01,head=.0002):
    return fade(x[count(start):count(start+secs)],head,end)

def color(x,low=0,high=0,order=2):
    """Minimum-phase Butterworth. Low and high are cutoffs in Hz."""
    if low:x=signal.sosfilt(signal.butter(order,low,'highpass',fs=RATE,output='sos'),x)
    if high:x=signal.sosfilt(signal.butter(order,min(.475*RATE,high),'lowpass',fs=RATE,output='sos'),x)
    return x

def bell(x,freq,gain,q=.9):
    a=10**(gain/40.)
    w=tau*freq/RATE
    alpha=np.sin(w)/(2.*q)
    c=-2.*np.cos(w)
    return signal.lfilter([1.+alpha*a,c,1.-alpha*a],[1.+alpha/a,c,1.-alpha/a],x)

def eq(x,*nodes):
    for args in nodes:x=bell(x,*args)
    return x

def bend(x,speed):
    """High-quality fixed rate transposition."""
    if abs(speed-1.)<.0005:return x.copy()
    return signal.resample_poly(x,1000,round(speed*1000),window=('kaiser',9.))

def grain(r,secs,low,high,order=2):
    x=r.standard_normal(count(secs)+count(.055))
    return unit(color(x,low,high,order)[-count(secs):])

def drift(r,secs,hz,amount=1.):
    """Smooth random gain shape interpolated at an irregular natural rate."""
    return amp(grain(r,secs,max(hz*.09,2.),hz,3)*amount)

def modes(r,secs,frequencies,ring,spread=.016,attack=.00005):
    """Damped, inharmonic material modes with weakly coupled decay."""
    t=clock(secs);x=t*0.
    for i,mode in enumerate(frequencies):
        f,dbv,hold=mode if isinstance(mode,tuple) else (mode,-3.*i,1.)
        f*=r.uniform(1-spread,1+spread)
        if f>.455*RATE:continue
        speed=r.uniform(.87,1.14)/(hold*ring)
        x+=np.sin(t*tau*f+r.uniform(-.63,.63))*np.exp(-speed*t)*amp(dbv+r.uniform(-1.3,1.3))
    return fade(x,attack,min(.02,secs*.15))

def dirt(x,push=1.):
    """Oversampled soft saturation at a specified gain."""
    y=signal.resample_poly(x,3,1,window=('kaiser',9.))
    y=np.tanh(y*push)/push
    return signal.resample_poly(y,1,3,window=('kaiser',9.))

def contain(x,ceiling=.85,look=.0007,hold=.0005,release=.013):
    """Transparent offline gain rider. Handles a few over-target peaks without clipping."""
    env=np.abs(x)
    rise=max(1,count(look));wait=max(1,count(hold))
    env=maximum_filter1d(env,2*max(rise,wait)+1,mode='nearest')
    gain=np.minimum(1.,ceiling/np.maximum(env,1.e-9))
    # Smooth reduction only, with a much longer recovery than attack.
    recovery=np.arange(len(x))/max(1,count(release))
    gain=np.minimum.accumulate(gain-recovery)+recovery
    kernel=signal.windows.hann(2*rise+1)
    padded=np.pad(gain,rise,mode='edge')
    gain=np.convolve(padded,kernel/kernel.sum(),mode='valid')
    return x*gain

def true_peak(x):return peak(signal.resample_poly(x,4,1,window=('kaiser',9.)))

def export(name,x,target=-2.2,rms10=-11.,highpass=34.,drive=0.,end=.032):
    """Normalize by both early RMS and true peak. Apply dither only at the PCM boundary."""
    assert name.isalnum() and len(x)>400 and np.isfinite(x).all()
    y=color(x,highpass,19400.,2)
    y=setlevel(y,rms10)
    if drive>0:y=dirt(y,drive)
    y=contain(y,amp(target))
    # Saturation and peak control can introduce a tiny DC offset on one-sided
    # impulses. A final first-order blocker removes it before the end fade.
    y=signal.lfilter([1.,-1.],[1.,-.9985],fade(y,.00008,0.))
    y=fade(y,0.,end)
    y=y*min(amp(target)/true_peak(y),amp(rms10+.15)/loudest(y))
    assert np.isfinite(y).all() and peak(y)<.999
    rng=random('dither'+name)
    dither=rng.uniform(-.5,.5,len(y))+rng.uniform(-.5,.5,len(y))
    output=np.rint(y*32767+dither).astype('<i2')
    output[[0,-1]]=0
    stage=WORK/(name+'.wav')
    with wave.open(str(stage),'wb') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(output.tobytes())
    stage.replace(READY/stage.name)
    return y

def wav(name):
    with wave.open(str(READY/(name+'.wav')),'rb') as f:
        assert f.getframerate()==RATE and f.getsampwidth()==2 and f.getnchannels()==1
        return np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(np.float64)/32768.

@lru_cache(maxsize=10)
def read(source):
    """Decode a local CC0 donor to a float mono signal, retaining source phase."""
    path=RAW/(source+'.mp3')
    assert existing()[source]['sha256']==file_hash(path.read_bytes())
    env={**os.environ,'TMPDIR':str(WORK)}
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-threads','1','-i',str(path),'-vn','-sn',
         '-ac','1','-ar',str(RATE),'-f','f32le','-']
    raw=subprocess.check_output(cmd,env=env)
    return np.frombuffer(raw,dtype='<f4').astype(np.float64)

def take(key,start,seconds,speed=1.,low=70.,high=15200.,head=.0003,end=.014):
    x=read(key)
    sel=snip(x,start,seconds*speed,.004,.00008)
    return fade(color(bend(sel,speed),low,high),head,end)

def onsets(x,minimum=-30.,distance=.06,block=.002,low=140.):
    """List salient events in source audio, aligned to first audible edge."""
    s=count(block)
    n=len(x)//s
    v=norm(color(x,low,0))
    p=np.max(np.abs(v[:n*s].reshape(n,s)),axis=1)
    p=np.concatenate(([0.],p,[0.]))
    ids=signal.find_peaks(p,distance=round(distance/block),height=amp(minimum),prominence=amp(minimum)*.64)[0]
    starts=[]
    for i in ids:
        j=i
        while j>1 and i-j<.018/block and p[j-1]>p[i]*.05:j-=1
        a=max(0,(j-1)*s)
        first=np.where(np.abs(v[a:a+s])>.036*p[i])[0]
        if first.size:a+=first[0]
        starts.append((a/RATE,float(db(p[i]))))
    return starts

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('sources',nargs='*')
    parser.add_argument('--distance',type=float,default=.1)
    parser.add_argument('--minimum',type=float,default=-22.)
    args=parser.parse_args()
    for source in args.sources or existing().keys():
        x=read(source)
        print('%s %.3fs pk %.1f rms %.1f'%(source,duration(x),db(peak(x)),db(rms(x))))
        print(' '.join('%.5f/%d'%(t,d) for t,d in onsets(x,args.minimum,args.distance)))
