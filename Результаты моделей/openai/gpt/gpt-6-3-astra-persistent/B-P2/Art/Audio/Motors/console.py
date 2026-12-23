"""Signal utilities for cyclic recordings and weighted mechanical layers."""
import os,sys,pathlib
for key in ('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS'):os.environ[key]='1'
sys.path.append(str(pathlib.Path(__file__).resolve().parent.parent/'Arms'))
from acoustics import *
import sources
ROOT=sources.ROOT
WORK=sources.WORK
RAW=sources.RAW
READY=sources.READY
WORK.mkdir(exist_ok=True)
READY.mkdir(exist_ok=True)

@lru_cache(maxsize=8)
def decode(name,chunk=0):
    """Read a 36-second window with 12 seconds of overlap for long recordings."""
    path=RAW/(name+'.mp3')
    assert sources.digest(path)==sources.donors()[name]['sha256']
    env={**os.environ,'TMPDIR':str(WORK)}
    opts=['-ss',str(chunk*24.)] if chunk>0 else []
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-threads','1']+opts+['-i',str(path),'-vn','-sn',
         '-t','36','-ac','1','-ar',str(RATE),'-f','f32le','-']
    raw=subprocess.check_output(cmd,env=env)
    return np.frombuffer(raw,dtype='<f4').astype(np.float64)

def local(name,at,secs):
    assert at>=0.
    k=int(at//24.)
    if at+secs<=k*24.+36.+1.e-6:
        x=decode(name,k)
        lo=count(at-k*24.)
        return x[lo:lo+count(secs)].copy()
    head=k*24.+24.-at
    return np.concatenate([local(name,at,head),local(name,at+head,secs-head)])

def grab(name,at,secs,pitch=1.,low=60.,high=14700.,head=.001,tail=.04):
    x=local(name,at,secs*pitch+.011)
    assert len(x)>40,(name,at)
    return fade(color(bend(x,pitch)[:count(secs)],low,high),head,tail)

def cycle_color(x,low=0.,high=0.,order=2):
    if not (low or high):return x
    # Long warmup removes filter-start artifacts at the wrap point.
    pad=min(len(x),count(max(.18,5./max(4.,low if low else high))))
    return color(np.concatenate([x[-pad:],x]),low,high,order)[pad:]

def cycle_eq(x,*nodes):
    pad=min(len(x),count(.26))
    return eq(np.concatenate([x[-pad:],x]),*nodes)[pad:]

def cyc_noise(r,secs,low,high,order=2):
    return unit(cycle_color(r.standard_normal(count(secs)),low,high,order))

def variation(r,secs,hz,lo=0.):
    """Periodic slow motion with bounded harmonic bandwidth."""
    n=count(secs)
    hi=max(1,int(secs*hz))
    low=min(hi,max(1,int(np.ceil(secs*lo))))
    cn=np.zeros(n//2+1,dtype=np.complex128)
    idx=np.arange(low,hi+1)
    spectrum=1./np.sqrt(1.+(idx/(.62*hi))**4)
    cn[low:hi+1]=(r.standard_normal(len(idx))+1j*r.standard_normal(len(idx)))*spectrum
    z=np.fft.irfft(cn,n=n)
    return unit(z)

def flutter(r,secs,hz,amount=1.,lo=0.):
    return amp(variation(r,secs,hz,lo)*amount)

def wind(r,secs,low,high,hz=3.,depth=1.2,order=2):
    x=cyc_noise(r,secs,low,high,order)*flutter(r,secs,hz,depth)
    return unit(x)

def osc(t,f,phase=0.):
    """Periodic unit oscillator with the nearest integral number of cycles."""
    return np.sin((tau*round(duration(t)*f)/duration(t))*t+phase)

def periodic_play(out,when,sound,dbv=0.):
    x=round(when*RATE)%len(out)
    n=min(len(out)-x,len(sound))
    out[x:x+n]+=sound[:n]*amp(dbv)
    if n<len(sound):out[:len(sound)-n]+=sound[n:]*amp(dbv)
    return out

def mix(out,x,dbv=0.):
    assert len(out)==len(x),(len(out),len(x))
    out+=unit(x)*amp(dbv)
    return out

def seam(raw,seconds,blend=.512,tolerance=.016):
    """Phase-align the overlap by a small rate adjustment, then crossfade in place.
    Power correction uses measured correlation between the two overlapping windows.
    """
    n=count(seconds)
    q=min(count(blend),n//3)
    margin=min(count(tolerance),max(0,len(raw)-n-q))
    assert len(raw)>=n+q,(len(raw),n,q)
    head=raw[:q]
    tail=raw[n-margin:n+q+margin]
    if margin:
        a=signal.correlate(tail,head,mode='valid',method='fft')
        energy=np.cumsum(np.append([0.],tail**2))
        normed=a/np.sqrt((energy[q:]-energy[:-q])*np.sum(head**2)+1.e-21)
        offset=int(np.argmax(normed))-margin
    else:offset=0
    xx=np.arange(n+q,dtype=np.float64)
    x=np.interp(xx*(1.+offset/n),np.arange(len(raw)),raw)
    a=x[:q].copy()
    b=x[n:n+q]
    correlation=np.clip(np.mean(a*b)/max(1.e-11,rms(a)*rms(b)),-.62,.994)
    angle=easestep(np.linspace(0.,1.,q))*pi*.5
    u,v=np.sin(angle),np.cos(angle)
    x[:q]=(a*u+b*v)/np.sqrt(1.+2.*correlation*u*v)
    return x[:n].copy()

def tiled(r,name,at,avail,seconds,pitch=1.,lo=45.,hi=13700.,blend=.42):
    """Multiply short donors by fitting overlapping grains around a closed path."""
    donor=local(name,at,avail)
    donor=color(bend(donor,pitch),lo,hi)
    # Stabilize the level of field recordings before joining their endpoints.
    # The low-level start of a distant flyby can be 20 dB below its ending.
    from scipy.ndimage import uniform_filter1d
    power=uniform_filter1d(donor*donor,size=count(.244),mode='reflect')
    offset=db(np.sqrt(np.maximum(1.e-14,power))/rms(donor))
    correction=np.clip(offset-np.clip(offset,-1.85,1.85),-14.,14.)
    donor*=amp(-.897*uniform_filter1d(correction,size=count(.149),mode='reflect'))
    length=duration(donor)
    x=blank(seconds)
    # Whole-recording path when a single stable section covers the loop.
    if length>seconds+blend+.041:
        return unit(seam(donor,seconds,blend))
    # Fit an even number of half grains to close without a raised seam.
    pairs=max(2,int(np.ceil(seconds/(max(.17,length-.089)*.46))))
    hop=len(x)/pairs
    width=round(2.*hop)
    assert len(donor)>width,(name,length,seconds,pairs,width)
    weight=np.zeros_like(x)
    w=np.sin(np.linspace(0,pi,width))**2
    for i in range(pairs):
        start=int(r.integers(0,len(donor)-width))
        q=donor[start:start+width]
        offset=(i*hop-width*.5)/RATE
        periodic_play(x,offset,unit(q)*w)
        periodic_play(weight,offset,w*w)
    return unit(x/np.maximum(np.sqrt(weight),.375))

def steady(x,maximum=1.84,window=.253):
    """Subtle control of large changes in amplitude, preserving smaller microdynamics."""
    from scipy.ndimage import uniform_filter1d
    energy=uniform_filter1d(x*x,size=count(window),mode='wrap')
    energy=np.sqrt(np.maximum(1.e-13,energy))
    current=db(energy/rms(x))
    over=current-np.clip(current,-maximum,maximum)
    correction=uniform_filter1d(over,size=count(window*.72),mode='wrap')
    return x*amp(-correction*.82)

def write(name,y):
    if not name.startswith(('V','GTank','GFTank')):raise ValueError(name)
    assert peak(y)<.999 and np.isfinite(y).all(),name
    r=random('finish'+name)
    dither=r.uniform(-.5,.5,len(y))+r.uniform(-.5,.5,len(y))
    output=np.rint(y*32767+dither).astype('<i2')
    if y[0]==0. and y[-1]==0.:output[[0,-1]]=0
    stage=WORK/(name+'.wav')
    with wave.open(str(stage),'wb') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(output.tobytes())
    stage.replace(READY/stage.name)

def start_at_quiet_crossing(y):
    """Keep the original cyclic samples intact. Select a start with little
    change in pressure or level, which also makes an un-faded start gentler.
    """
    a=np.diff(np.r_[y[-1],y])
    b=np.diff(np.r_[a[-1],a])
    assert abs(a[0])<5.7*rms(a) and abs(b[0])<5.7*rms(b)
    n=count(.103)
    q=np.flatnonzero(y[:n]*np.roll(y,1)[:n]<=0.)
    if not len(q):return y
    index=(q+len(y))%len(y)
    slope=(a[index]/rms(a))**2
    turn=((b[index]/rms(b))**2+(b[index+1]/rms(b))**2)*.44
    continuity=np.zeros_like(slope)
    for secs in (.019,.053):
        size=count(secs)
        p=np.cumsum(np.r_[0.,y[-size:]**2,y[:n+size]**2])
        diff=db((p[q+size]-p[q])/(p[q+2*size]-p[q+size]))
        continuity+=.093*diff*diff
    k=int(index[np.argmin(slope+turn+continuity)])
    return np.roll(y,-k)

def loop(name,x,level=-17.4,max_db=-2.9,hpf=30.,high=16100.,drive=.68,slow=2.1):
    y=cycle_color(x,hpf,high)
    y=steady(y,slow)
    y=unit(y)*amp(level+.16)
    if drive:
        y=dirt(np.pad(y,173,mode='wrap'),drive)[173:-173]
    y=cycle_color(y,12.,0.,1)
    y-=np.mean(y)
    y=unit(y)*amp(level)
    y*=min(1.,amp(max_db)/true_peak(np.pad(y,256,mode='wrap')))
    y=start_at_quiet_crossing(y)
    write(name,y)
    return y

def one(name,x,level=-14.3,max_db=-3.1,hpf=42.,high=16700.,head=.00031,end=.054,drive=.64):
    y=setlevel(color(x,hpf,high),level,31.)
    if drive:y=dirt(y,drive)
    y=contain(y,amp(max_db),release=.017)
    y=signal.lfilter([1.,-1.],[1.,-.9985],fade(y,head,0.))
    y=fade(y,0.,end)
    y*=min(1.,amp(max_db)/true_peak(y))
    write(name,y)
    return y

def sound(name):
    with wave.open(str(READY/(name+'.wav')),'rb') as f:
        assert f.getframerate()==RATE and f.getsampwidth()==2 and f.getnchannels()==1
        return np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(np.float64)/32768.

def peaks(x,n=10):
    frame=min(48000,len(x))
    freq,p=signal.welch(x,fs=RATE,nperseg=frame)
    idx=signal.find_peaks(p,distance=4)[0]
    return [(round(freq[i],1),round(db(np.sqrt(p[i])))) for i in sorted(idx,key=lambda i:-p[i])[:n]]

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('clips',nargs='*')
    args=parser.parse_args()
    for key in args.clips or sources.donors().keys():
        name,_,at=key.partition(':')
        x=sound(name) if name.startswith(('V','GTank','GFTank')) else local(name,float(at or '0'),24.)
        print('%s %.3f pk%5.1f rms%5.1f'%(key,duration(x),db(peak(x)),db(rms(x))),[int(f) for f,p in peaks(x)])
        print(' '.join(str(int(-db(rms(x[j:j+count(.5)])))) for j in range(0,len(x),count(.5))))


def shared_file(album,name):
    """Reuse a credited recording from a sibling bank after validating its digest."""
    folder=ROOT.parent/album/'Raw'
    info=sources.json.loads((folder/'sources.json').read_text())[name]
    assert info['license']==sources.LICENSE
    path=folder/(name+'.mp3')
    assert sources.digest(path)==info['sha256']
    return path


def borrow(album,name,at,secs,pitch=1.,low=60.,high=14700.,head=.001,tail=.04):
    path=shared_file(album,name)
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-threads','1',
         '-ss',str(at),'-i',str(path),'-vn','-sn','-t',str(secs*pitch+.011),
         '-ac','1','-ar',str(RATE),'-f','f32le','-']
    raw=subprocess.check_output(cmd,env={**os.environ,'TMPDIR':str(WORK)})
    x=np.frombuffer(raw,dtype='<f4').astype(np.float64)
    assert len(x)>40,(name,at)
    return fade(color(bend(x,pitch)[:count(secs)],low,high),head,tail)
