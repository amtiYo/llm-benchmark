"""Small offline editor for the island's environments and score. Never plays audio."""
from pathlib import Path
import math,subprocess
import numpy as np
from scipy import signal,ndimage
import soundfile as sf
home=Path(__file__).absolute().parent
raw=home/'Raw'
ready=home/'Ready'
ready.mkdir(exist_ok=True)
sr=48000
rng=np.random.default_rng(99844)
tau=2*np.pi
def seconds(d):return np.arange(int(d*sr))/sr
def noise(n):return rng.standard_normal(n)
def sat(m):return np.clip(m,0.,1.)
def ease(a,b,m):
    v=sat((m-a)/(b-a))
    return v*v*(3.-2.*v)
def gain(x,dB):return np.multiply(x,10**(dB*.05))
def rms(x):return np.sqrt(np.mean(np.square(x))+1.e-12)
def unit(x):return x/rms(x)
def limit(x):return np.tanh(.98*x)
def filter(x,lo=None,hi=None,order=3):
    mode='bandpass' if lo and hi else 'highpass' if lo else 'lowpass'
    freq=(lo,hi) if lo and hi else (lo or hi)
    return signal.sosfilt(signal.butter(order,freq,fs=sr,btype=mode,output='sos'),x,axis=0)
def air(t,lo=None,hi=None):return unit(filter(noise(len(t)),lo,hi))
def sine(t,f):return np.sin(t*(tau*f)) if np.ndim(f)==0 else np.sin(np.cumsum(f)*(tau/sr))
def pan(mono,p):return np.column_stack((mono*np.sqrt(1-p),mono*np.sqrt(1+p)))
def add(x,at,y,level=1.,p=0):
    i=round(at*sr);d=min(len(y),len(x)-i)
    if d<=0:return
    q=y[:d]*level
    if y.ndim==1 and x.ndim==2:q=pan(q,p)
    x[i:i+d]+=q
def load(name,start=0,duration=None,stereo=True):
    chans=2 if stereo else 1
    args=['ffmpeg','-loglevel','error','-ss',str(start),'-i',str(raw/(name+'.mp3'))]
    if duration:args+=['-t',str(duration)]
    args+=['-ac',str(chans),'-ar',str(sr),'-f','f32le','-']
    y=np.frombuffer(subprocess.check_output(args),dtype='<f4').astype(float)
    if chans==2:y=y.reshape(-1,2)
    return y
def seam(y,cross=1.):
    n=min(round(cross*sr),len(y)//3)
    mix=np.linspace(0,np.pi/2,n)
    if y.ndim==2:mix=mix[:,None]
    return np.concatenate([y[n:-n],y[-n:]*np.cos(mix)+y[:n]*np.sin(mix)])
def warp(x,freq,tgt,roll=0):
    return signal.resample_poly(x,tgt,freq,axis=0)
def save(name,x,db=-19,peak=-3,once=True,rate=48000,head=.003,tail=.041):
    if once:
        x=filter(x,25)
        if rate!=48000:x=warp(x,48000,rate)
        t=np.arange(len(x))/rate
        env=ease(0,head,t)*ease(t[-1],t[-1]-tail,t)
        x*=env if x.ndim==1 else env[:,None]
    else:
        n=int(sr*.19)
        x=filter(np.concatenate([x[-n:],x]),25)[n:]
        if rate!=48000:x=signal.resample_poly(x,rate,48000,axis=0,padtype='wrap')
    v=unit(x)*10**(db*.05)
    v=limit(v/.86)*.86
    mx=np.max(abs(signal.resample_poly(v,3,1,axis=0)))
    if mx>10**(peak*.05):v*=10**(peak*.05)/mx
    v+=(rng.random(v.shape)-rng.random(v.shape))/65536.
    sf.write(ready/(name+'.wav'),v,rate,'PCM_16')
    print(f'{name:12s} {len(v)/rate:6.2f}s {20*np.log10(abs(v).max()):5.1f} dB    {20*np.log10(rms(v)):5.1f} RMS',flush=True)
