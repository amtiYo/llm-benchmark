"""Offline pass for Breakwater ambient sound pockets. Nothing opens a speaker."""
import sys
import sources
sys.path.append(str(sources.ROOT.parent/'Motors'))
from console import *
from scipy.ndimage import uniform_filter1d

def put(name,y):
    if not name[0]=='P' or not name.isalnum():raise ValueError(name)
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

def ambience(name,x,level=-20.8,limit=-4.5,hpf=61.,high=14600.,motion=2.16):
    y=steady(cycle_color(x,hpf,high),motion)
    y=unit(y)*amp(level+.16)
    y=dirt(np.pad(y,173,mode='wrap'),.39)[173:-173]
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

def cycle(name,start,seconds,pitch=1.,low=60.,high=14900.,cross=.631,order=2):
    # A small fractional resampling adjustment aligns tonal or resonant
    # crossings. Correlated overlaps preserve loudness at the join.
    z=local(name,start,(seconds+cross+.034)*pitch+.017)
    g=bend(color(z,low*pitch,high*pitch,order),pitch)
    assert len(g)>=count(seconds)+count(cross),(name,duration(g))
    return seam(g,seconds,cross)

def resonant(x,f,q=4.,cyclic=False):
    b,a=signal.iirpeak(f,q,fs=RATE)
    size=min(len(x),count(max(.18,5.*q/f))) if cyclic else 0
    y=signal.lfilter(b,a,np.r_[x[-size:],x] if size else x)
    return unit(y[size:])

def swept(f,r):
    """Integrate instantaneous acoustic frequency with periodic phase."""
    phase=np.cumsum(f,dtype=np.float64)/RATE
    phase+=(round(phase[-1])-phase[-1])*np.arange(1.,len(f)+1)/len(f)
    return tau*phase+r.uniform(-pi,pi)

def shaped(r,s,lo,hi,rise,hold,life,grain_db=1.6,rate=36.):
    y=grain(r,s,lo,hi,2)*drift(r,s,rate,grain_db)
    t=clock(s)
    y*=ease(t,.0,rise)*np.exp(-np.maximum(.0,t-hold)/life)
    return fade(y,.0004,min(.19,s*.17))

SPACES={
    # Direct path differences in metres, late decay in seconds, HF loss.
    'quay':((3.17,9.34,11.72,22.64,38.71,54.46),.661,5730.),
    'yard':((5.37,8.13,13.43,17.92,34.07,42.57),.516,5480.),
    'chapel':((3.87,6.14,10.76,16.81,31.43,43.18),1.268,5840.),
    'alley':((1.57,2.64,5.62,8.78,13.46,24.31,29.28),.744,6210.),
    'stone':((.96,2.13,3.54,5.63,9.14,12.36,20.44),1.174,7310.),
    'bluff':((7.74,16.16,25.79,37.28,49.57),.892,4720.),
    'grove':((4.83,6.71,13.43,20.86,32.17),.54,4510.),
    'hall':((.91,2.27,3.56,6.21,8.37,12.14),.739,6140.),
}

def room(r,place,scale=1.):
    """Short impulse response for local identity, leaving the direct path dry.

    The first arrivals reflect off hard faces. Their short tails feed a
    diffuse return with a longer low-frequency decay. A mild density ramp
    avoids a sharp second onset at the transition.
    """
    metres,life,treble=SPACES[place]
    life*=scale
    ir=blank(life)
    for k,m in enumerate(metres):
        at=m/343.*scale*r.uniform(.953,1.061)
        width=(.00023+.00039*k)*scale
        packet=blank(width*9.)
        packet[0]=1.
        t=np.arange(len(packet))/RATE
        packet+=r.normal(0.,.157,len(packet))*np.exp(-t/width)
        packet=color(packet,79.,min(16400.,treble*1.71/(1.+.179*k)),2)
        play(ir,at,packet*r.choice([-1.,1.]),-1.6*k+r.uniform(-1.4,.62))
    t=clock(life)
    tail=blank(life)
    onset=scale*metres[2]/343.
    for lo,hi,ratio,dbv in ((92.,527.,1.096,-1.7),(466.,1860.,.88,.0),(1550.,treble,.584,-3.3),(treble,12900.,.363,-8.4)):
        y=grain(r,life,lo,hi)*ease(t,onset,onset+.028*scale)
        y*=np.exp(-6.91*np.maximum(.0,t-onset)/(life*ratio))
        play(tail,.0,y,dbv)
    mix(ir,tail,db(rms(ir))-1.8)
    return fade(ir,.00063,.138*scale)

def space(x,r,place,dbv=-14.,scale=1.,wrap=False):
    ir=room(r,place,scale)
    y=signal.oaconvolve(x,ir)
    n=len(x)
    if wrap:y[:len(y)-n]+=y[n:]
    w=y[:n]
    return x+w*amp(dbv)*rms(x)/max(.0000001,rms(w))

def wrapped(x,y,at,dbv,ms=41.):
    return periodic_play(x,at,setlevel(y,dbv,ms))
