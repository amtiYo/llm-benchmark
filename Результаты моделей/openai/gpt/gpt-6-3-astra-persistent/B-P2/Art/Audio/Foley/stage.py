"""Offline pass for Breakwater movement and kit. Nothing opens a speaker."""
import sys
import sources
sys.path.append(str(sources.ROOT.parent/'Motors'))
from console import *
from foley import dull, sleeve, click, spring
from impacts import rinse,plate
from scipy.ndimage import uniform_filter1d

def put(name,y):
    if not name[0]=='F' or not name.isalnum():raise ValueError(name)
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

def master(name,x,level=-16.,limit=-3.1,hpf=53.,high=15700.,head=.00031,end=.054,drive=.46):
    """Align the strongest 31 ms of each contact. Keep crest and room tone."""
    y=setlevel(color(x,hpf,high),level,31.)
    if drive:y=dirt(y,drive)
    y=contain(y,amp(limit),release=.018)
    y=signal.lfilter([1.,-1.],[1.,-.9985],fade(y,head,0.))
    y=fade(y,0.,end)
    y*=min(1.,amp(limit)/true_peak(y))
    put(name,y)
    return y

def ambience(name,x,level=-18.7,limit=-3.5,hpf=61.,high=15400.):
    y=steady(cycle_color(x,hpf,high),1.71)
    y=unit(y)*amp(level+.16)
    y=dirt(np.pad(y,173,mode='wrap'),.88)[173:-173]
    y=contain(np.pad(y,6144,mode='wrap'),amp(limit-.29),release=.016)[6144:-6144]
    y=cycle_color(y,12.,0.,1)
    y-=np.mean(y)
    y=unit(y)*amp(level)
    y*=min(1.,amp(limit)/true_peak(np.pad(y,256,mode='wrap')))
    y=start_at_quiet_crossing(y)
    put(name,y)
    return y

def layer(x,at,y,dbv,ms=17.):
    """Place by loudness over a given integration time."""
    return play(x,at,setlevel(y,dbv,ms))

def bed(x,at,y,dbv,a=.009,b=.042,ms=17.):
    return layer(x,at,fade(y,a,b),dbv,ms)

def track(name,start,secs,speed=1.,low=60.,high=14900.,head=.001,tail=.05):
    return grab(name,start,secs,speed,low,high,head,tail)
