"""Original score, played by a small sample ensemble, metal, skin and air.
Note numbers are chromatic at A=440. The opening period is tuned to the
cleared-for-jump light. Unaligned jump times leave a sustained tail in air.
"""
from edit import *
from orchestra import chosen,pit
from functools import lru_cache

roots=dict(cello=50,cello2=43,spicc=40,spicc2=43,spicc3=50,viola=69,violin=72,high=62,
           vibrato=57,horn=50,tenor=50,bass=28,brass=57,drum=0,log=0,timpani=35,snare=0,snare2=0,swell=0)
@lru_cache(maxsize=24)
def instrument(part):
    record,r=sf.read(pit/(part+'.wav'),always_2d=True)
    lo=82 if part.startswith('snare') else 24
    record=signal.sosfilt(signal.butter(2,lo,'high',fs=r,output='sos'),record,axis=0)
    # Room tone is already present in the recordings. Leave gain headroom
    # according to each note's loudest 80 ms, including the initial attack.
    step=int(.08*r)
    power=np.sqrt(np.mean(record[:len(record)//step*step].reshape(-1,step*2)**2,axis=1))
    return record/power.max(),r

class Orchestra:
    def __init__(self,beat,beats,loop):
        self.beat=beat;self.loop=loop
        self.n=round(sr*beat*beats)
        self.x=np.zeros((self.n,2))
    def place(self,b,voice,amp,p=0):
        i=round(sr*b*self.beat)%self.n
        if not self.loop and b<0:i=0
        if voice.ndim==1:voice=pan(voice,0)
        voice=voice*amp*np.sqrt(np.array([[1.-p,1.+p]]))
        d=min(self.n-i,len(voice))
        self.x[i:i+d]+=voice[:d]
        if self.loop and d<len(voice):self.x[:len(voice)-d]+=voice[d:]
    def play(self,b,part,note,v,dur=None,p=0,a=.001,tail=.21,detune=0,start=0):
        clip,rate=instrument(part)
        shift=(note-roots[part] if note is not None else 0)+detune
        ratio=rate/sr*2**(shift/12.)
        clip=clip[round(start*rate):]
        n=min(int((len(clip)-1)/ratio),round(dur*self.beat*sr) if dur else 20*sr)
        t=np.arange(n)/sr
        read=np.arange(n)*ratio
        j=np.floor(read).astype(int)
        voice=clip[j]+(clip[j+1]-clip[j])*(read-j)[:,None]
        envelope=ease(0,a,t)*ease(t[-1],t[-1]-min(t[-1]*.51,tail),t)
        self.place(b,voice*envelope[:,None],v,p)
    def drone(self,b,note,v,d,opening=.32):
        t=seconds(self.beat*d)
        f=440*2**((note-69)/12.)
        shape=ease(0,opening,t)*ease(t[-1],t[-1]-.65,t)
        y=sine(t,f)+sine(t,2*f+.1)*.39+sine(t,3*f-.24)*.16
        self.place(b,y*shape,v)
    def boom(self,b,note,v):
        self.play(b,'drum',None,v,3.8,.07,detune=-3.6)
        self.play(b,'timpani',note+12,v*.57,3.4,-.23,detune=.04)
        t=seconds(2.4)
        pulse=sine(t,440*2**((note-69)/12.)+64*np.exp(-t*47)+11*np.exp(-t*7))
        y=(pulse+.207*air(t,33,91))*np.exp(-3.56*t)*ease(0,.007,t)
        self.place(b,y,.85*v)
    def pattern(self,b,notes,v,openstrings=False):
        for i,n in enumerate(notes):
            if n==0:continue
            velocity=v*[1,.48,.76,.58,.85,.55,.72,.69][i]*rng.uniform(.86,1.08)
            at=b+i*.5+rng.uniform(-.015,.009)
            if not self.loop:at=max(0,at)
            part='spicc3' if n>=47 else 'spicc2' if i%3==0 else 'spicc'
            self.play(at,part,n,velocity,.93,.27,tail=.14,detune=rng.uniform(-.043,.037))
            if openstrings or i in [0,3,6]:
                self.play(at+.015,'high',n+12,velocity*.32,.81,-.43,tail=.17,detune=.031)
    def pads(self,b,root,chord,v,d=4):
        # The upper voices alternate bow direction on an overlapping beat.
        self.drone(b,root,.48*v,d+.43,.5)
        self.play(b,'bass',root,v*.39,d+.28,.08,a=.13,tail=.57)
        self.play(b+.051,'cello2',chord[0],v*.48,d+.13,.34,a=.44,tail=.52)
        self.play(b+.13,'cello',chord[1],v*.32,d+.15,-.38,a=.69,tail=.57)
        for k,n in enumerate(chord[2:]):
            self.play(b+.03*k,'viola' if k==0 else 'violin',n,v*.17/(1+.38*k),d+.29,
                      -.53 if k==0 else .44,a=.95,tail=.89,detune=.027*k)
    def beatline(self,b,v,fast=False):
        self.play(b,'drum',None,v*1.17,2.7,.04,detune=rng.uniform(-2.87,-1.62))
        for i in [0,1.5,2.5,3.75] if fast else [0,2.5]:
            self.play(b+i,'log',None,v*rng.uniform(.36,.6),.82,.38-.22*i,detune=-4.5+rng.uniform(-.51,.44))
        for i,w in [(1,.44),(1.72,.09),(2.83,.083),(2.94,.106),(3,.54),(3.48,.142)]:
            if not fast and w<.17:continue
            self.play(b+i,'snare' if w>.19 else 'snare2',None,v*w,1.13,-.29,detune=-3+rng.uniform(-.31,.31))
    def finish(self,name,db=-17):
        # Convolution with a generated stereo hall response, cross-coupled
        # low-mid early reflections and an asymmetric late decay.
        t=seconds(4.21)
        x=self.x
        y=x*.99
        for ear in range(2):
            h=(.57*air(t,103,6881)+air(t,84,1080))*np.exp(-t*2.74)*ease(.025,.069,t)
            h*=.342/np.linalg.norm(h)
            for k,delay in enumerate([.019,.037,.053,.087,.118]):
                h[round((delay+.004*rng.random())*sr)]+=(.188-.022*k)*(-1 if ear==1 and k==3 else 1)
            wet=signal.fftconvolve(.71*x[:,ear]+.29*x[:,1-ear],h)
            y[:,ear]+=wet[:len(x)]
            if self.loop:y[:len(wet)-len(x),ear]+=wet[len(x):]
        # Gentle low shelf, rolling high reduction and headroom on drums.
        y+=.233*filter(y,37,96)
        y=filter(y,28,12587)
        p=ndimage.maximum_filter1d(np.max(abs(y),axis=1),int(sr*.062))
        p=signal.lfilter([.00037],[1,-.99963],p)
        y/=np.maximum(1,(p*.31)**.52)[:,None]
        if self.loop:y[:32]+=np.linspace(1,0,32)[:,None]*(y[-1]-y[0])
        save(name,y,db,-3,not self.loop,32000,tail=.67)

def depart():
    a=Orchestra(.725,48,True)
    # Eight beats to the green signal. A two-note brass call over D is
    # answered by a falling cello figure as the ramp lowers.
    for b,n,stack,vol in [
        (0,26,[45,50,64,69],.52),(4,26,[41,48,65,69],.74),(8,26,[38,45,65,72],.89),
        (12,22,[41,50,65,69],.82),(16,29,[41,48,64,69],.73),(20,24,[43,50,64,67],.78),
        (24,26,[38,45,62,69],.74),(28,29,[41,48,60,67],.62),(32,31,[43,50,62,70],.58),
        (36,22,[41,50,65,72],.6),(40,24,[43,52,62,67],.55),(44,26,[45,52,62,69],.41)]:
        a.pads(b,n,stack,vol)
    for b,n,v,d in [(0,50,.42,3.6),(2.75,57,.49,2.6),(5.,53,.39,1.83),(6.5,52,.35,1.52),
                   (8,50,.73,3.6),(11.,57,.41,1.46),(12,60,.62,3.5),(15,57,.41,1.2),(16,55,.52,3.62),
                   (19,53,.38,1.26),(20,52,.53,3.84),(24,50,.5,3.61),(31.5,55,.37,4.2),(36,53,.29,3.48),(40,52,.34,4.16)]:
        a.play(b,'horn',n,v,d,-.22,.136,.39)
        a.play(b+.042,'cello',n,v*.39,d,.29,.097,.41,detune=.044)
    for b,n,v in [(0,26,.76),(8,26,1.35),(12,22,.86),(16,29,1.07),(20,24,.91),(24,26,.82),(32,31,.7),(40,24,.52)]:
        a.boom(b,n,v)
    a.play(3.2,'swell',None,.39,6.52,.07,start=1.48)
    a.play(4,'vibrato',57,.32,4.44,.55,.52,.33)
    a.pattern(4,[38,0,38,38,0,38,41,40],.37)
    for b,root in [(8,38),(12,34),(16,41),(20,36),(24,38)]:
        a.pattern(b,[root,root,root+7,root,0,root+12,root,root+7],.52 if b<24 else .33,True)
        a.beatline(b,.39 if b<24 else .22,b<20)
        a.play(b,'tenor',root+12,.35,1.49,.113,.065,.42)
        a.play(b+2.5,'brass',root+19,.31,.83,-.25)
    for i in range(10):
        a.play(6.75+.125*i,'snare2',None,.057+.013*i,.54,-.27,detune=rng.uniform(-3.1,-1.57))
    for k,n in enumerate([69,72,76,77,74,72]):
        a.play(24+2*k,'violin',n,.14,2.77,-.44,.51,.68)
    a.finish('MDepart',-16.8)
def final():
    a=Orchestra(.5,48,True)
    for k in range(12):
        b=k*4
        low=[26,26,26,27,26,26,22,25,26,26,24,25][k]
        alt=k%4 in [1,3]
        a.drone(b,low,.5,4.51,.14)
        a.play(b,'bass',low,.45,4.25,.04,a=.123,tail=.31)
        a.play(b,'vibrato',[57,57,58,56][k%4],.26,4.53,.21,.23,.49)
        a.play(b,'cello',50 if k%4!=3 else 49,.32,4.27,-.32,.16,.29)
        a.pattern(b, [low+12,0,low+12,low+19,low+12,low+12,low+19,0] if alt else [low+12,low+12,0,low+12,low+19,0,low+12,low+24],.67,k>5)
        if k%2==0:a.boom(b,low,1.06)
        a.beatline(b,.36,k>3)
        if k>2:a.play(b+3.46,'brass',50 if k%4!=3 else 49,.34,1.1,-.17)
        if k in [3,7,11]:a.play(b+.52,'viola',69,.26,3.7,-.61,.91,.26)
    a.finish('MFinal',-18)
def verdict(win):
    a=Orchestra(.637,18,False)
    if win:
        a.pads(0,26,[38,45,65,69],.94,4)
        a.pads(4,22,[41,50,65,69],.89,3)
        a.pads(7,26,[42,50,66,69],.86,7)
        a.boom(0,26,1.68);a.boom(4,22,.92);a.boom(7,26,1.5)
        a.beatline(0,.62,True)
        a.pattern(4,[41,41,50,53,57,53,50,0],.46,True)
        for b,n,d in [(0,50,2.47),(2,57,2.37),(4,60,1.72),(5.5,57,1.63),(7,62,5.61)]:
            a.play(b,'horn',n,.75,d,-.28,.071,.54)
            a.play(b+.05,'tenor',n-12,.39,d,.17,.046,.68)
            a.play(b+.08,'violin',n+12,.25,d+.97,-.39,.225,.88)
    else:
        a.pads(0,26,[41,45,65,69],.94,5)
        a.pads(5,22,[41,45,62,69],.67,7)
        a.boom(0,26,1.34)
        a.play(.024,'snare',None,.48,1.54,.22,detune=-6.1)
        for b,n,d in [(0,57,3.84),(3.3,53,2.41),(5,52,3),(7.7,50,4.4)]:
            a.play(b,'cello',n,.78,d,-.15,.16,.672)
            a.play(b+.044,'viola',n+12,.29,d+.23,.44,.42,.71)
    a.finish('UWin' if win else 'UOut',-16)
if __name__=='__main__':
    depart()
    final()
    verdict(False)
    verdict(True)
