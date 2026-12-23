"""Signal utilities for weather synthesis and silent PCM rendering."""
import os,sys,pathlib
for tag in ('VECLIB_MAXIMUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS'):os.environ[tag]='1'
sys.path.append(str(pathlib.Path(__file__).resolve().parent.parent/'Motors'))
from console import *
import weather_sources as catalog
ROOT=catalog.ROOT
WORK=catalog.WORK
RAW=catalog.RAW
READY=catalog.READY
WORK.mkdir(exist_ok=True)
READY.mkdir(exist_ok=True)

@lru_cache(maxsize=5)
def field(name,chunk=0):
    """Decode a bounded 32 second window. The overlap permits any first
    cut through 12 s to span a block boundary without restarting FFmpeg.
    """
    path=RAW/(name+'.mp3')
    assert catalog.digest(path)==catalog.donors()[name]['sha256']
    loc=['-ss',str(chunk*20.)] if chunk>0 else []
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-threads','1']+loc+[
         '-i',str(path),'-vn','-sn','-t','32','-ac','1','-ar',str(RATE),'-f','f32le','-']
    raw=subprocess.check_output(cmd,env={**os.environ,'TMPDIR':str(WORK)})
    return np.frombuffer(raw,dtype='<f4').astype(np.float64)

def strip(name,at,s):
    assert at>=0. and s>0.
    k=int(at//20.)
    if at+s>20.*k+32.+.00001:
        start=20.*k+20.-at
        return np.concatenate([strip(name,at,start),strip(name,at+start,s-start)])
    source=field(name,k)
    i=count(at-20.*k)
    return source[i:i+count(s)].copy()

def cycle(name,at,s,speed=1.,low=42.,high=16100.,blend=.62,order=2):
    # Small velocity offsets decorrelate neighboring layers. Preserve real
    # turbulence and leaf/droplet timing instead of repeating short grains.
    source=strip(name,at,(s+blend+.061)*speed+.031)
    donor=color(bend(source,speed),low,high,order)
    return unit(seam(donor,s,blend,.021))

def fragment(name,at,s,speed=1.,low=35.,high=16100.,head=.001,tail=.063,order=2):
    source=strip(name,at,s*speed+.031)
    y=bend(source,speed)[:count(s)]
    assert len(y)==count(s),(name,at,s,speed,duration(y))
    return fade(color(y,low,high,order),head,tail)

def store(name,x):
    assert name.startswith('W') and x.ndim==1 and peak(x)<.999 and np.isfinite(x).all()
    r=random(name+'Master')
    dither=r.uniform(-.5,.5,len(x))+r.uniform(-.5,.5,len(x))
    output=np.rint(x*32767+dither).astype('<i2')
    if x[0]==0. and x[-1]==0.:output[[0,-1]]=0
    stage=WORK/(name+'.wav')
    with wave.open(str(stage),'wb') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(output.tobytes())
    stage.replace(READY/stage.name)

def bed(name,x,level=-18.7,low=28.,high=16300.,drive=.32,smooth=3.47,max_db=-3.11):
    y=cycle_color(x,low,high,3)
    y=steady(y,smooth,.419)
    y=unit(y)*amp(level+.16)
    if drive:y=dirt(np.pad(y,173,mode='wrap'),drive)[173:-173]
    y=cycle_color(y,12.,0.,1)
    y-=np.mean(y)
    y=unit(y)*amp(level)
    y*=min(1.,amp(max_db)/true_peak(np.pad(y,256,mode='wrap')))
    y=start_at_quiet_crossing(y)
    store(name,y)
    return y

def event(name,x,level=-12.3,limit=-2.56,lo=26.,hi=16900.,head=.00031,end=.381,drive=.46,ms=51.):
    y=setlevel(color(x,lo,hi,3),level,ms)
    if drive:y=dirt(y,drive)
    y=contain(y,amp(limit),release=.043)
    y=signal.lfilter([1.,-1.],[1.,-.9991],fade(y,head,0.))
    y=fade(y,0.,end)
    y*=min(1.,amp(limit)/true_peak(y))
    store(name,y)
    return y

def pcm(key,directory=READY):
    path=directory/(key+'.wav')
    with wave.open(str(path),'rb') as f:
        assert f.getframerate()==RATE and f.getsampwidth()==2 and f.getnchannels()==1
        return np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(np.float64)/32768.
