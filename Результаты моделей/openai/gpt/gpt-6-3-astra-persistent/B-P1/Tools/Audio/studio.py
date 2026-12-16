"""Original Riptide sound bank. All excitation, foley, ambience and music
are synthesized from oscillators, seeded noise and resonant filters here."""
from pathlib import Path
import struct
import numpy as np
from scipy import signal
from scipy.ndimage import gaussian_filter1d
from functools import lru_cache

R=32000
TWO=np.pi*2
rng=np.random.default_rng(86471)
U=rng.uniform
out=Path(__file__).resolve().parents[2]/'Content'/'Raw'/'sound.tide'
bank={}
def timeline(d):
    return np.arange(round(d*R),dtype=float)/R
def atone(t,start,end,rate=24,phase=0):
    return np.sin(phase+TWO*(end*t+(start-end)/rate*(1-np.exp(-t*rate))))
def swing(t,a,b,d,phase=0):
    return np.sin(phase+TWO*(a*t+.5*(b-a)*t*t/d))
def shape(t,attack,decay):
    return np.minimum(1,t/max(.000001,attack))*np.exp(-t/decay)
def pulse(t,a,hold,r):
    return np.clip(t/max(.000001,a),0,1)*np.exp(-np.maximum(0,t-a-hold)/r)
def lp(x,f,order=2):
    return signal.sosfilt(signal.butter(order,f,fs=R,btype='lowpass',output='sos'),x,axis=0)
def hp(x,f,order=2):
    return signal.sosfilt(signal.butter(order,f,fs=R,btype='highpass',output='sos'),x,axis=0)
def noise(t,l=0,h=15750,order=2):
    x=rng.standard_normal(len(t))
    if h<15600:x=lp(x,h,order)
    if l>0:x=hp(x,l,order)
    return x/(np.std(x)+1e-10)*.33
def put(buf,x,sec,gain=1):
    i=round(sec*R);n=min(len(buf)-i,len(x))
    if n<=0:return
    buf[i:i+n]+=x[:n]*gain
def rndhits(buf,span,n,level,hard=False,delay=0):
    t=timeline(.086)
    for i in range(n):
        pos=U(0,span)
        tick=atone(t,U(800,2800),U(300,1200),U(48,180))*.52+noise(t,1000,8900)
        if hard: tick+=atone(t,1473,1708,73)*.29+atone(t,3260,3520)*.16
        put(buf,tick*shape(t,.00016,U(.0012,.013)),delay+pos,level*U(.25,1)*np.exp(-pos/span))
def echo(x,space=.19,mix=.31):
    t=timeline(space)
    ir=(noise(t,110,5500)*shape(t,.004,space*.175))*(t>.007)
    ir/=np.linalg.norm(ir)+1e-10
    for at,v in [(.014,.52),(.039,.44),(.081,.28),(.121,-.21)]:
        if at<space:ir[int(at*R)]+=v
    return x+mix*signal.fftconvolve(x,ir)[:len(x)]
def loop(x,fade=.25):
    count=round(R*fade)
    w=np.linspace(0,1,count)
    if x.ndim==2:w=w[:,None]
    res=x[count:].copy()
    res[-count:]=res[-count:]*np.cos(w*np.pi*.5)+x[:count]*np.sin(w*np.pi*.5)
    return res
def phase_noise(n,speed,amount=1):
    count=max(4,int(n/R*speed))
    return np.interp(np.linspace(0,count-1,n),np.arange(count),rng.normal(size=count))*amount
def finish(key,x,gain,drive=1.5,repeat=False,limit=24):
    assert key not in bank
    if limit:x=hp(x,limit)
    if not repeat:
        fade=min(round(R*.048),len(x)//4)
        x[-fade:]*=np.linspace(1.,0.,fade).reshape((-1,)+(1,)*(x.ndim-1))
        x[:12]*=np.linspace(0.,1.,12).reshape((-1,)+(1,)*(x.ndim-1))
    peak=max(1e-8,np.percentile(np.abs(x),99.988))
    x=np.tanh(x*drive/peak)
    x=x/(np.max(abs(x))+1e-8)
    assert np.isfinite(x).all()
    bank[key]=np.int16(x*31986),gain

def impulses():
    # Separate envelopes make a clean initial crack, a pitched body and a broad wake.
    for j,key in enumerate(('surge','breaker','prism','vortex','pulse')):
        t=timeline([.69,1.26,1.74,1.85,1.67][j])
        def env(a,d):return shape(t,a,d)
        timbre=[1800,2320,4100,1450,1890][j]
        end=[89,59,107,49,67][j]
        d=[.049,.103,.069,.151,.117][j]
        snap=noise(t,860,10700)*env(.00028,.012)*2.65
        snap+=noise(t,470,4570)*env(.0018,d*.67)*1.46
        snap+=noise(t,160,1690)*env(.0021,d*1.14)*1.04
        snap+=atone(t,2450,670,164)*env(.00032,.010)*.52
        low=atone(t,end*4.85,end*.87,2.4/d)*env(.00094,d*1.02)
        low+=atone(t,end*2.7,end*1.02,1.3/d)*env(.0028,d*.91)*.62
        low+=noise(t,66,270)*env(.005,d*1.72)*1.47
        resonant=atone(t,timbre,163+j*49,35.-3.2*j)*env(.0012,d*.83)
        ringing=np.sin(t*2*np.pi*(380+j*241)+5.24*np.cos(TWO*49*t)*np.exp(-t*41))*env(.003,d*1.53)
        if j==0:
            s=snap+low+resonant*.48+ringing*.19
            put(s,atone(t,1126,244,68)*env(.0007,.021)+noise(t,1920,7270)*env(.0005,.016),.036,.49)
        elif j==1:
            s=snap*1.4+low*1.15+ringing*.16+resonant*.45
            for dt in [.009,.019,.027,.067]:
                put(s,noise(t,87,6500)*env(.0009,.055),dt,1.17)
            s+=lp(np.tanh(s*2.6),1350)*.74
            put(s,atone(t,911,141,55)*env(.003,.051)+noise(t,860,5200)*env(.002,.055),.249,.6)
            rndhits(s,.112,14,.32,True,.272)
        elif j==2:
            s=snap*1.1+low*1.21+ringing*.22+resonant*.47
            for p in (1,1.012,1.497,2.25):
                s+=atone(t,1958*p,717*p,11)*env(.004,.134)*.126
            s+=noise(t,2700,6900)*env(.014,.17)*.37
            put(s,hp(s.copy(),590),.093,.26)
            put(s,hp(s.copy(),590),.164,.16)
        elif j==3:
            s=snap*.9+low*1.5+resonant*.43+ringing*.11
            s+=atone(t,69,443,7.3)*env(.039,.143)*.53+noise(t,42,780)*env(.012,.28)*.91
            s+=noise(t,435,1780)*env(.11,.145)*.63
        else:
            s=low*1.3+snap*.65+resonant*.51
            for p in (1,1.33,2,2.652):
                s+=atone(t,139*p,690*p,19)*env(.019,.12)*.28
            s+=noise(t,187,3170)*env(.057,.158)*1.32
        s=np.tanh(s*.94)
        s=echo(s,[.36,.63,.95,.89,1.13][j],[.25,.39,.45,.37,.45][j])
        finish(key,s,[.78,.93,.97,.99,.92][j],1.18)

def blast():
    for key,span in [('blast',2.2),('thunder',4.6),('collapse',2.86),('crash',.98),('tree',1.64)]:
        t=timeline(span)
        dur=span*.145
        burst=noise(t,34,168)*shape(t,.006,dur)*1.72
        burst+=noise(t,94,550)*shape(t,.006,dur*.84)*1.22
        burst+=noise(t,420,6510)*shape(t,.001,dur*.17)
        burst+=noise(t,730,2360)*shape(t,.024,dur*.59)*.72
        burst+=atone(t,157,48,29)*shape(t,.002,dur*.59)*.73
        b=np.zeros_like(t)
        if key=='blast':
            b=burst*1.33
            for dt in [.016,.032,.069,.139,.243,.553]:
                put(b,noise(t,31,850)*shape(t,.001,.109),dt,1.35)
            rndhits(b,.88,40,.34,True,.057)
        elif key=='thunder':
            b=lp(burst,1400)*1.1
            for k in range(13):
                dt=U(.12,2.75)
                put(b,noise(t,32,118)*shape(t,U(.012,.129),U(.22,.63)),dt,U(.41,2.1)*np.exp(-dt*.57))
            b+=noise(t,68,4700)*shape(t,.008,.156)
        elif key=='collapse':
            b=.8*burst
            for k in range(16):
                dt=U(.02,1.39)
                put(b,noise(t,75,1800)*shape(t,.004,.167),dt,U(.55,1.4)*(1.-dt/2))
            rndhits(b,1.76,113,.57,True)
        elif key=='crash':
            b=burst*.99
            for f,m in [(150,1.),(455,.31),(1020,.18),(2247,.17)]:
                b+=np.sin(TWO*f*t+np.sin(97*t)*4.)*shape(t,.006,.14)*m
            rndhits(b,.52,31,.65,True)
        else:
            b=burst*.68
            b+=noise(t,120,1640)*shape(t,.02,.28)
            for i in [.02,.14,.23,.27,.39,.66]:
                put(b,atone(t,627,102,134)*shape(t,.001,.041)+noise(t,210,6800)*shape(t,.002,.058),i,.92)
            rndhits(b,.77,51,.76)
        finish(key,echo(np.tanh(b*1.28),.75,.34),dict(blast=.98,collapse=.88,tree=.65,crash=.73,thunder=.72)[key],1.41,False,31)

def foley():
    for key,length in [('step_metal',.378),('step_dirt',.34),('jump',.39),('land',.71),('slide',.83),('dust',.32),('splash',.71),('metal',.56),('launch',1.29),('canopy',1.63),('hurt',.49),('shield',.61)]:
        t=timeline(length)
        def env(a,b):return shape(t,a,b)
        thud=atone(t,142,58,46)*env(.005,.061)*.91+noise(t,46,207)*env(.008,.066)
        grit=noise(t,1460,7600)*env(.008,.062)*.29+noise(t,200,1190)*env(.003,.068)*.85
        crunch=noise(t,1680,7310)*env(.01,.069)*np.clip(.18+phase_noise(len(t),310,.36),0,1)
        if key.startswith('step'):
            x=thud+grit
            put(x,grit,.068,.62)
            put(x,thud,.041,.32)
            x+=crunch
            if key=='step_metal':
                x+=np.sin(TWO*178*t)*env(.002,.076)*.47
                x+=np.sin(TWO*896*t)*env(.001,.043)*.21
                put(x,noise(t,1200,3800)*env(.004,.031),.067,.51)
            else:
                x+=crunch*1.53
                rndhits(x,.119,14,.125)
        elif key=='jump':
            x=thud*.64+grit*.54+noise(t,310,2300)*env(.061,.083)+noise(t,62,490)*env(.067,.082)
        elif key=='land':
            x=thud*1.2+grit+crunch*1.27
            put(x,thud+grit,.067,.83)
            put(x,thud,.121,.22)
            rndhits(x,.206,13,.31,True,.064)
        elif key=='slide':
            x=thud*.73+grit
            x+=noise(t,176,920)*pulse(t,.069,.34,.133)*1.23
            x+=noise(t,1180,5800)*pulse(t,.043,.38,.106)*np.clip(.29+phase_noise(len(t),76,.2),0,1)
            rndhits(x,.62,32,.21)
        elif key=='splash':
            x=noise(t,94,1290)*env(.011,.108)*1.7+noise(t,720,7650)*env(.017,.187)
            x+=thud*.43
            for _ in range(51):
                f=U(740,2610)
                put(x,atone(t,f*.52,f,67)*env(.003,U(.007,.026)),U(.0,.44),U(.055,.19))
        elif key=='metal':
            x=(np.sin(TWO*732*t)+np.sin(TWO*1380*t)*.46+np.sin(TWO*3453*t)*.17)*env(.0004,.081)
            x+=atone(t,1980,520,36)*env(.001,.075)*.49+noise(t,366,9200)*env(.0002,.017)*3.
            put(x,noise(t,790,4840)*env(.001,.029),.025,.8)
        elif key=='dust':
            x=noise(t,360,3820)*env(.001,.035)+noise(t,136,380)*env(.002,.043)
            rndhits(x,.108,14,.36)
        elif key=='canopy':
            x=thud*1.21+noise(t,88,760)*env(.022,.206)+noise(t,1100,5600)*env(.023,.247)*.72
            put(x,grit+thud,.093,1.)
            put(x,grit,.151,.9)
            x+=noise(t,240,2400)*env(.093,.206)*(.63+.27*np.sin(t*97)+.19*np.sin(t*146))
            put(x,atone(t,780,1160,11)*env(.021,.069),.137,.22)
        elif key=='launch':
            x=noise(t,66,410)*env(.136,.218)+noise(t,753,4370)*env(.132,.195)*.61
            x+=atone(t,372,54,10)*env(.032,.15)*.37
            put(x,grit+thud,.019,.71)
        elif key=='hurt':
            x=(noise(t,71,560)*1.27+atone(t,264,58,78))*env(.002,.091)+grit*.89
        elif key=='shield':
            x=thud*.91+grit
            for f in [392,590,1293,882]:
                x+=atone(t,f*1.6,f,59)*env(.003,.101)*.27
        finish(key,echo(x,min(length*.8,.32),.17),dict(step_metal=.65,step_dirt=.69,land=.76,slide=.62,metal=.62,dust=.51,splash=.67).get(key,.64),1.23,False,47)

def mechanisms():
    for key,seq,length in [
        ('cell',[(.0,1.1),(.083,.65),(.25,.79),(.95,.74),(1.095,1.24),(1.32,.82)],1.49),
        ('lock',[(.0,.76),(.026,1.28)],.31),
        ('equip',[(.0,.55),(.072,.91),(.156,1.28),(.227,.79)],.46),
        ('board',[(.0,1.),(.101,1.32),(.138,.87),(.21,.6)],.9),
        ('dry',[(.0,.65),(.035,.41)],.14),
        ('case',[(.0,.87),(.087,1.06),(.153,.87),(.255,1.28)],.9),
        ('aid',[(.0,1),(.17,.55),(.58,.8),(.709,.57)],2.03)
    ]:
        x=timeline(length)*0
        for offset,amt in seq:
            t=timeline(.215)
            tone=U(1.,1.62)/amt
            s=noise(t,740,7200)*shape(t,.0009,.011)*1.5
            s+=noise(t,178,1800)*shape(t,.0007,.026)*1.44
            s+=atone(t,940*tone,270*tone,132)*shape(t,.001,.012)*.51
            s+=np.sin(TWO*125*t*tone)*shape(t,.002,.025)*.54
            s+=np.sin(TWO*1151*t*tone)*shape(t,.001,.024)*.17
            put(x,s,offset,amt)
        t=timeline(length)
        if key=='cell':
            h=timeline(.79)
            put(x,noise(h,360,5400)*pulse(h,.104,.42,.072)*.39,.31)
            put(x,swing(h,115,769,.79)*pulse(h,.136,.37,.056)*.19,.25)
            put(x,noise(h,248,790)*shape(h,.045,.099),.817,.91)
        if key=='aid':
            x+=noise(t,1100,6000)*pulse(t,.31,.89,.24)*.54
            put(x,atone(t,560,842,9.)*pulse(t,.063,.17,.15),1.27,.182)
            put(x,noise(t,373,2270)*shape(t,.001,.028),.710,.61)
            for at,note in ((.81,826.),(1.271,1099.)):
                put(x,atone(t,note*1.07,note,73)*shape(t,.003,.054),at,.23)
        if key=='equip':
            x+=noise(t,250,1090)*shape(t,.071,.074)*1.27
        if key=='board':
            x+=atone(t,64,33,12)*shape(t,.054,.23)*.78
            x+=atone(t,110,573,3.)*shape(t,.16,.18)*.21
        if key=='case':
            put(x,noise(t,210,6300)*shape(t,.04,.12),.12,.91)
            for i,f in enumerate((370,554,740,1110)):
                put(x,atone(t,f*.95,f,310)*shape(t,.003,.164),.217+i*.051,.44)
        finish(key,echo(x,min(length*.65,.35),.19),.54 if key!='dry' else .42,1.14,False,49)

def cues():
    for key,notes,spacing,decay,gain in (
        ('tick',[1160],.02,.022,.25),
        ('hit',[1384,1920],.017,.026,.55),
        ('confirm',[695,1042,1390],.056,.129,.56),
        ('mark',[915,1371],.055,.084,.49),
        ('pickup',[576,857,1152],.062,.081,.44),
        ('supply',[415,555,831],.166,.259,.59),
        ('zone',[370,440,554,370],.162,.217,.59),
        ('out',[880,521,349],.065,.169,.63),
        ('break',[1360,1720,2160,855],.031,.126,.52),
        ('victory',[293.66,349.23,440,523.25,587.33,880],.172,.683,.79),
        ('defeat',[329.63,293.66,220,146.83],.209,.713,.71)
    ):
        t=timeline(len(notes)*spacing+decay*5.+.026)
        x=np.zeros_like(t)
        for i,f in enumerate(notes):
            s=atone(t,f*1.07,f,170.)+.27*atone(t,f*2.08,f*2.004,127.)+.105*np.sin(TWO*t*3.01*f)
            s*=shape(t,.002,decay)
            put(x,s,i*spacing,1.-.042*i)
        if key in ['out','zone','supply','confirm','break']:
            x+=atone(t,410,73,28)*shape(t,.002,.15)*.71
        if key in ['hit','break']:
            x+=noise(t,775,7100)*shape(t,.00023,.029)*2.5
            x+=atone(t,751,194,71)*shape(t,.0003,.031)*1.04
        if key=='break':
            rndhits(x,.18,25,.66,True)
            x+=noise(t,1800,10200)*shape(t,.004,.094)*1.81
        if key in ['defeat','victory']:
            x+=atone(t,109,49,11)*shape(t,.006,.42)*1.15
            x+=noise(t,170,3800)*shape(t,.019,.32)*1.38
            for i,f in enumerate([73.415,110,146.83,174.614,220,293.66,440]):
                s=np.sin(TWO*f*t)+np.sin(TWO*1.0064*f*t)
                x+=s*shape(t,.19,.91)*(.46 if i<4 else .18)
        finish(key,echo(x,min(decay*3.5,1.7),.38 if decay>.1 else .13),gain,1.19,False,48)

def loops():
    t=timeline(8.7)
    for name in ('air','wash','canopy_rush','storm_wind','cabin','breeze','foliage'):
        w=.89+.097*np.sin(t*5.4)+.09*np.sin(t*2.55+2.6)
        g=np.clip(phase_noise(len(t),2.52,.11)+.83,.21,1.)
        if name=='air':
            x=noise(t,33,105)*w*.76+noise(t,160,590)*g+noise(t,620,3510)*w*.41
            x+=noise(t,3970,6800)*w*.11
        if name=='wash':
            tide=np.sin(t*1.31+1.86*np.sin(t*.72))*.5+.5
            x=(noise(t,48,310)*.67+noise(t,215,1810)+noise(t,990,7710)*.62)*(.24+tide*.7)
            x+=noise(t,114,2000)*g*.54
            for _ in range(72):
                b=timeline(.23)
                f=U(530,2080)
                put(x,atone(b,f*.57,f*1.07,29)*shape(b,.001,.029),U(.04,8.52),U(.06,.18))
        if name=='canopy_rush':
            x=noise(t,68,400)*w+noise(t,400,4800)*g*.51
            x+=noise(t,116,704)*np.sin(TWO*t*(17+np.sin(t*1.67)*.31))*.21
        if name=='storm_wind':
            x=noise(t,40,310)*g+noise(t,580,5200)*w*.53
            x+=noise(t,67,170)*.72
            x+=np.sin(TWO*t*294+np.cos(t*2.31)*8.)*g*.061
        if name=='cabin':
            x=noise(t,38,195)*.62+noise(t,230,1900)*.38+noise(t,3500,7700)*.066
            for f,m in [(52,.27),(103.91,.191),(154.62,.079),(224,.047),(310,.071),(570,.035)]:
                x+=np.sin(TWO*t*f+.32*np.cos(t*2.1))*m*np.clip(phase_noise(len(t),6,.064)+.93,.77,1.3)
            x+=noise(t,59,193)*(.39+.11*np.sin(t*40.48))
            x+=np.sin(t*3941+np.sin(t*3.)*4)*.021
        if name=='breeze':
            x=noise(t,77,541)*g*.82+noise(t,730,2150)*w*.57+noise(t,3800,7600)*w*.21
            for start in [1.73,2.1,5.75]:
                b=timeline(.47); f=U(1500,2250)
                y=np.sin(TWO*b*f+np.sin(29*b)*31+np.sin(108*b)*1.2)
                put(x,y*shape(b,.072,.089),start,.24)
        if name=='foliage':
            x=noise(t,450,2390)*w+noise(t,2630,8800)*g*.61
            x*=np.clip(.62+phase_noise(len(t),3.2,.22),0.,1.2)
            x+=np.sin(TWO*t*4910+np.sin(t*23.4)*4)*np.sin(t*171)*.029
            rndhits(x,8.51,67,.057)
        # Filtering before loop overlap avoids a DC discontinuity on the wrap.
        finish(name,loop(hp(x,32),.7),1.,1.35,True,0)
    t=timeline(3.57)
    for name,f in [('jackal',57.),('manta',52.),('kite',41.)]:
        jet=name=='kite'
        x=(noise(t,26,178)*.64+noise(t,112,920)*.27+noise(t,2700,5380)*.063)
        x*=.75+.27*np.sin(TWO*t*f*1.67)+.17*np.sin(TWO*t*f)
        for j,k in enumerate([1.,2.,2.01,3.,4.51,6.,7.,8.,11.]):
            x+=np.sin(TWO*t*f*k+U(-1,1)+.57*np.sin(87*t))*(.145/(j+1)**.69)
        if jet:
            x+=np.sin(TWO*t*610+.22*np.sin(20*t))*.026
            x+=noise(t,52,481)*(.46+.36*np.sin(142*t))
        elif name=='manta':x+=noise(t,311,2900)*.21
        else:x+=noise(t,166,638)*.17
        finish(name,loop(hp(x,36),.57),1.,1.48,True,0)
    # A quiet rolling contact layer with a paired electric motor whine.
    f=106.
    comm=TWO*t*f+.34*np.sin(TWO*t*2.7)+.02*np.sin(TWO*t*41.)
    x=noise(t,31,205)*.49+noise(t,142,710)*.16+noise(t,1400,4740)*.057
    x+=np.sin(comm)*.23+np.sin(comm*1.5)*.11+np.sin(comm*2.001)*.081
    x+=np.sin(comm*5.003+.27*np.sin(comm))*.042+np.sin(comm*8.01)*.014
    x*=.97+.1*np.sin(comm/3)+.025*np.sin(comm/11)
    finish('dart',loop(hp(x,43),.57),1.,1.43,True,0)
    # Stagger the four blade-passing envelopes to make a rolling beat.
    t=timeline(5.47)
    x=noise(t,31,151)*.48+noise(t,240,1100)*.087
    for i,f in enumerate((24.4,24.83,25.19,24.36)):
        phase=TWO*t*f+.32*np.sin((4.3+i*.31)*t)
        x+=noise(t,84,451)*(.18+.118*np.cos(phase))
        x+=.091*np.sin(phase*2.)+.047*np.sin(phase*3.)+.04*np.sin(phase*4.)
        x+=noise(t,531,1170)*np.maximum(0.,np.cos(phase))**3*.114
    finish('halcyon',loop(hp(x,31),.69),1.,1.24,True,0)
def score():
    # "Crossing" in D minor. Two sample-locked stems play for sixteen bars.
    beat=.6
    size=round(64*beat*R)
    t=timeline(64*beat)
    def note(m):return 440.*2**((m-69)/12)
    music=np.zeros((size,2)); rhythm=np.zeros(size)
    def mix(buf,clip,at,level,pan=0):
        i=int(round(beat*at*R))%size
        n=min(size-i,len(clip))
        if buf.ndim==2:
            clip=clip[:,None]*np.array([np.sqrt(.5-.5*pan),np.sqrt(.5+.5*pan)])[None,:]
        buf[i:i+n]+=level*clip[:n]
        if n<len(clip):buf[:len(clip)-n]+=level*clip[n:]
    changes=[(38,45,50,53,57,64),(34,41,46,53,57,62),(41,48,53,57,60,67),(36,43,48,52,55,62),
             (38,45,50,53,57,65),(34,41,46,50,53,60),(43,50,55,58,62,69),(36,43,50,55,60,64)]
    for bar,chord in enumerate(changes):
        start=bar*8
        times=timeline(6.72)
        for i,m in enumerate(chord):
            f=note(m)
            for layer in [-1,1]:
                a=f*(1.+layer*U(.001,.0035))
                p=TWO*times*a+phase_noise(len(times),3,.133)+U(0,6.28)
                x=np.sin(p)+.31*np.sin(p*2)+.18*np.sin(p*3)+.076*np.sin(p*4)+.036*np.sin(p*5)
                e=pulse(times,U(.19,.62),3.7,U(.57,1.15))
                e*=.827+.088*np.sin(times*1.52+U(0,6.28))+.062*np.sin(times*2.7+U(0,6.28))
                e[-16000:]*=np.linspace(1.,0.,16000)
                mix(music,x*e,start+.007*i-.112,.102*(1.31 if i<2 else .65),layer*(.08+i*.13))
        root=note(chord[0])
        b=timeline(.76)
        for i in range(16):
            p=TWO*b*root
            v=1. if i%4==0 else .44 if i%4==3 else .65
            wave=(np.sin(p)+np.sin(p*2.01)*.39+np.sin(p*3.003)*.13)*shape(b,.015,.122)
            mix(rhythm,wave,start+i*.5,.41*v)
        for k,m in enumerate([chord[2],chord[4],chord[3],chord[4],chord[5],chord[4],chord[3],chord[4]]):
            f=note(m+12)
            b=timeline(1.43)
            seq=np.sin(TWO*f*b)+.29*np.sin(TWO*f*2*b)+.12*np.sin(TWO*f*3.016*b)
            seq*=shape(b,.012,.162)
            spot=start+k+.49
            for n in range(3):mix(music,seq,spot+n*.75,.076*.48**n,(-1.)**(n+k)*.5)
    tune=[(0.,74),(1.5,72),(2.,69),(4.5,65),(7.,67),(8.,69),(11.,62),(14.5,65),
          (17.,69),(18.,72),(19.5,74),(21.,77),(24.,76),(26.,72),(29.5,67),
          (32.,74),(33.5,72),(34.,69),(36.,65),(39.,67),(40.,69),(42.,65),(44.5,62),
          (48.,67),(50.,70),(51.,74),(53.,77),(56.,76),(57.5,74),(59.,72),(62.,69)]
    for spot,m in tune:
        b=timeline(3.34)
        f=note(m)
        tone=(np.sin(TWO*b*f)+.44*np.sin(TWO*b*f*1.003)+.17*np.sin(TWO*b*f*2.004)*np.exp(-2.8*b)+.06*np.sin(TWO*b*f*4.129)*np.exp(-9.*b))
        tone*=shape(b,.009,.46)
        tone+=noise(b,1600,7900)*shape(b,.002,.037)*.43
        for n in range(4):mix(music,tone,spot+n*.75,.113*.49**n,(-1)**n*(.14+.16*n))
    b=timeline(1.45)
    kick=atone(b,185,51,37)*shape(b,.002,.116)+noise(b,90,678)*shape(b,.002,.068)*.93
    tom=atone(b,227,94,29)*shape(b,.002,.12)+noise(b,87,1350)*shape(b,.002,.061)
    hat=noise(b,7320,12630)*shape(b,.001,.031)
    snare=noise(b,580,5450)*shape(b,.004,.106)+atone(b,339,194,41)*shape(b,.002,.053)*.71
    for bar in range(16):
        time=bar*4
        mix(rhythm,kick,time,.91)
        mix(rhythm,kick,time+1.5,.51)
        mix(rhythm,snare,time+2,.65)
        if bar%2:mix(rhythm,tom,time+3.25,.44)
        if bar%4==3:mix(rhythm,kick,time+3.5,.53)
        for i in range(8):mix(rhythm,hat,time+i*.5,[.099,.19,.082,.135][i%4])
        if bar%4==0:
            mix(music,echo(kick,.81,.62),time,.61)
            b0=timeline(5.6)
            swell=noise(b0,254,3990)*shape(b0,1.92,1.54)
            mix(music,swell,time-3.2,.213)
        elif bar%4==2:
            mix(music,echo(tom,.71,.56),time+2.5,.22)
    for i in range(2):
        wet=echo(np.tile(music[:,i],2),1.46,.63)[size:]
        music[:,i]=wet
    rhythm=echo(np.tile(rhythm,2),.57,.23)[size:]
    duck=.86+.14*(1.-np.exp(-np.mod(t,1.2)*12))
    music*=duck[:,None]
    finish('crossing',hp(np.tile(music,(2,1)),37)[size:],.96,1.19,True,0)
    finish('drive',hp(np.tile(rhythm,2),41)[size:],.98,1.16,True,0)

def rookery():
    # A voiced descending cry. Separate moving formants soften the harmonics
    # while the much shorter reply breaks up the sound of the flock.
    for j,key in enumerate(('gull','gull_reply')):
        raw=timeline(1.71 if j==0 else .96)
        voice=np.zeros_like(raw)
        for k,pos in enumerate((0,.63,1.02) if j==0 else (0,.346)):
            d=.49 if k==0 and j==0 else .249
            t=timeline(d+.12)
            u=t/d
            pitch=np.interp(u,[0.,.135,.24,.55,.88,1.17],
                [624.,874.,962.,881.,582.,497.])*(1.-k*.071+j*.27)
            pitch+=15.*np.sin(TWO*(t*18.6+u*u)) + phase_noise(len(t),77,11.)
            ph=TWO*np.cumsum(pitch)/R
            breath=noise(t,779,4750)
            a=.68*np.sin(ph)+.52*np.sin(2*ph+.08*np.sin(ph))+.37*np.sin(3*ph)+.23*np.sin(4*ph)+.085*np.sin(5*ph)
            a*=1.+.11*phase_noise(len(t),160)+.063*np.sin(6.31*29.*t)
            a+=breath*(.18+.16*np.sin(ph))
            put(voice,a*pulse(t,.024,.31*d,.315*d)*np.clip(1.-u**6,0,1),pos,.71**k)
        finish(key,hp(echo(voice,.47,.23),410),.257,.86)
    t=timeline(.85)
    wings=np.zeros_like(t)
    for k in range(5):
        h=timeline(.143)
        a=noise(h,98,1180)*pulse(h,.028,.021,.029)
        b=noise(h,1830,6170)*shape(h,.013,.049)*.42
        put(wings,a+b,.139*k,.89**k)
    finish('flutter',wings,.368,1.27)

def acoustics():
    def bubbles(x,length,n,amp):
        s=timeline(.104)
        for _ in range(n):
            key=U(229,1780)
            pop=atone(s,key*.59,key,U(49,72))*shape(s,.002,U(.009,.028))
            put(x,pop,U(.01,length),amp*U(.24,1.))
    t=timeline(8.76)
    x=noise(t,31,132)*.72+noise(t,117,612)*.13+noise(t,711,2000)*.023
    x*=.75+.11*np.sin(t*1.6)+.14*np.sin(t*2.85+.9*np.cos(t*1.1))
    bubbles(x,8.69,211,.087)
    for i in [1.01,4.59]:
        s=timeline(2.45)
        air=noise(s,390,1321)*pulse(s,.27,.11,.21)
        valve=noise(s,162,560)*pulse(s,.42,.49,.35)
        put(x,lp(air,997),i,.43)
        put(x,lp(valve,601),i+.39,.29)
    finish('deep',loop(hp(x,32.),.7),1.,1.24,True,0)
    for key in ['submerge','resurface']:
        t=timeline(1.37)
        x=noise(t,75,271)*shape(t,.058,.27)*.73
        x+=noise(t,330,3500)*shape(t,.032,.17)*.32
        bubbles(x,.7,56,.172)
        x+=noise(t,750,2500)*pulse(t,.064,.061,.28)*.14
        if key=='resurface':x+=noise(t,2220,7100)*pulse(t,.11,.036,.16)*.136
        else:x+=atone(t,124.,46.,5.)*.062*shape(t,.074,.47)
        finish(key,echo(x,.16,.13),.79,1.21,False,31)
    t=timeline(4.21)
    slam=noise(t,31,104)*shape(t,.047,.46)*.89
    wash=noise(t,119,711)*pulse(t,.144,.45,.89)*.56
    splash=noise(t,820,5730)*pulse(t,.14,.12,.58)*.28
    wake=lp(noise(t,95,1151),422)*pulse(t,.64,.19,1.08)*.61
    finish('breach',echo(slam+wash+splash+wake,.34,.29),1.1,1.25,False,30)
    t=timeline(1.92)
    puff=noise(t,248,2550)*pulse(t,.049,.06,.36)*.66
    puff+=noise(t,47,249)*pulse(t,.17,.13,.61)*.71
    puff+=atone(t,73.,43.,6.)*pulse(t,.069,.056,.42)*.16
    finish('spout',echo(puff,.23,.22),.78,1.19,False,34)
def skyline():
    # A two-note announcement and the rolling cable at the lower suspension pin.
    t=timeline(2.42)
    ring=np.zeros_like(t)
    for lag,f0 in [(.0,622.254),(.335,830.609)]:
        u=timeline(2.01)
        mark=np.zeros_like(u)
        for partial,wt in [(1.,.51),(2.003,.14),(2.997,.051),(4.26,.023)]:
            mark+=wt*np.sin(TWO*f0*partial*u)*shape(u,.013,.638/(partial**.48))
        put(ring,mark,lag)
    finish('sky_chime',echo(ring,.17,.19),.54,1.31,False,115)
    t=timeline(5.27)
    roll=noise(t,61,237)*(.39+.09*np.cos(23.3*t))
    roll+=noise(t,478,1160)*(.11+.044*np.cos(63.*t))
    for f,level in [(67.,.145),(134.12,.069),(342.,.034),(670.,.012),(1004.,.009)]:
        roll+=level*np.sin(TWO*f*t+np.sin(t*7.1)*.52+np.sin(t*24.6)*.18)
    k=timeline(.13)
    for i in np.arange(0.,5.2,.1063):
        if i%1.71<.33:
            put(roll,(noise(k,86.,577.)+atone(k,142.,81.))*shape(k,.013,.019),i,U(.27,.44))
    finish('sky_rail',loop(hp(roll,33.),.49),.93,1.23,True,0)

def orbital():
    # Steam first rises inside a tiled shaft, then blows out into open air.
    t=timeline(6.7)
    roll=noise(t,67,251)*(.48+phase_noise(len(t),2.3,.063))
    roll+=noise(t,475,2867)*(.29+phase_noise(len(t),4.6,.03))
    roll+=noise(t,1670,7400)*(.056+phase_noise(len(t),2.6,.015))
    for f,level in [(56.11,.16),(84.17,.094),(112.3,.053),(265.,.035),(317.2,.027)]:
        roll+=level*np.cos(TWO*f*t+phase_noise(len(t),2.8,.26))
    finish('steamloop',loop(hp(roll,37),.68),.84,1.14,True,0)
    t=timeline(3.43)
    air=noise(t,49,375)*pulse(t,.048,.31,.47)*.98
    air+=noise(t,471,3102)*pulse(t,.013,.149,.52)*.64
    air+=noise(t,1370,7600)*pulse(t,.23,.3,.38)*.17
    air+=atone(t,149.,37.,19.)*shape(t,.003,.238)*.53
    for a,b,w in [(97.,234.,.12),(146.,351.,.067),(233.,471.,.03)]:
        air+=atone(t,a,b,1.7)*pulse(t,.2,.29,.71)*w
    finish('geyser',echo(air,.49,.37),1.16,1.46,False,28)
    # A short sweeping pulse, followed by two oscillators coming into tune.
    t=timeline(1.09)
    disc=noise(t,740,8270)*shape(t,.0016,.034)*1.46
    disc+=noise(t,184,1010)*shape(t,.004,.119)*.97
    disc+=atone(t,233.,57.,49.)*shape(t,.001,.114)*.81
    disc+=atone(t,2317.,219.,11.)*shape(t,.0009,.091)*.31
    for f0,f1,w in [(716.,368.,.26),(413.,370.,.29),(979.,739.,.09)]:
        disc+=atone(t,f0,f1,13.)*pulse(t,.004,.023,.127)*w
    disc+=noise(t,1123.,4813.)*shape(t,.041,.19)*(.26+.16*np.sin(TWO*21.*t))
    finish('loop',echo(disc,.25,.29),1.16,1.55)
    t=timeline(.61)
    bend=atone(t,873.,1760.,43.)*shape(t,.003,.059)*.24
    bend+=atone(t,421.,1320.,19.)*shape(t,.001,.051)*.5
    bend+=noise(t,760,9610)*shape(t,.0014,.086)*.63
    bend+=noise(t,337,1670)*shape(t,.003,.042)
    finish('skip',echo(bend,.16,.17),.61,1.23)
    t=timeline(.55)
    catch=noise(t,246.,991.)*shape(t,.006,.047)
    catch+=noise(t,2311.,8010.)*shape(t,.0016,.014)*1.24
    catch+=atone(t,203.,100.,47.)*shape(t,.002,.071)*.68
    catch+=atone(t,1146.,738.,67.)*shape(t,.004,.093)*.29
    catch+=atone(t,1464.,1108.,57.)*shape(t,.005,.14)*.19
    finish('catch',echo(catch,.113,.1),.59,1.26)
    t=timeline(.4)
    incoming=atone(t,813.,368.,8.)*shape(t,.05,.058)*.27
    incoming+=noise(t,76.,3490.)*pulse(t,.036,.011,.036)*.69
    finish('flyby',incoming,.48,1.26)

def cushion():
    # Two independent rotating ducts, the beat between them and the
    # low turbulent air that leaks all the way around the flexing skirt.
    t=timeline(4.79)
    bed=noise(t,31,168)*.54+noise(t,220,2200)*.087
    for i,f in enumerate((30.74,31.29)):
        rotor=TWO*t*f+.21*np.sin(t*(4.4+i*.73))
        blade=rotor*5+.073*np.sin(rotor*2.)
        bed+=np.sin(2*rotor)*.165+np.sin(blade)*.056+np.sin(blade*2.013)*.032
        bed+=noise(t,81,510)*(.20+.11*np.sin(rotor))
        bed+=noise(t,440,2190)*(.069+.033*np.cos(blade))
    finish('ray',loop(hp(bed,33),.61),.95,1.26,True,0)
    t=timeline(.96)
    bellows=noise(t,45.,2890.)*pulse(t,.028,.056,.136)*.89
    bellows+=atone(t,306.,88.,18.)*shape(t,.008,.15)*.64
    bellows+=atone(t,211.,765.,6.)*shape(t,.042,.148)*.205
    bellows+=noise(t,82,334)*shape(t,.123,.23)*.69
    finish('rayhop',echo(bellows,.12,.19),1.23,1.65)

def squall():
    # A moving column of wind. The centre is almost mono below 125 Hz, with
    # asymmetric surges of air spinning past on either side of the listener.
    t=timeline(11.98)
    scatter=phase_noise(len(t),2.6,.6)+phase_noise(len(t),13.,.11)
    v=.62+.24*np.sin(1.33*t+.78*np.cos(1.92*t))+.14*np.tanh(scatter)
    swirl=2.24*t+.39*np.sin(1.6*t+.19)+.15*scatter
    infra=noise(t,31,74,3)*.74+noise(t,47,181,4)*1.12
    infra*=.77+.37*v+.16*np.sin(10.43*t+scatter)
    reed=lp(noise(t,160,511)*.31,331)
    for k in (89,178,327):
        f=k*(.91+.14*v)+phase_noise(len(t),13.1,.003*k)
        reed+=np.sin(np.cumsum(f)*TWO/R)*(.052+.058*v)*(.81+.19*np.sin(t*.015*k))
    stereo=[]
    for sign in (-1,1):
        passing=.52+.48*sign*np.sin(swirl)
        heat=.87+.24*np.sin(.8*t+2.7*sign)+.21*np.tanh(phase_noise(len(t),7.6,.91))
        body=noise(t,104,642,3)*.86+noise(t,540,1840,3)*.44+noise(t,1720,5900,3)*.136
        x=infra+reed+body*heat*(.47+.93*passing)*(.69+.26*v)
        x+=noise(t,58,224)*passing*.48
        for i in range(14):
            a=timeline(U(.32,1.52))
            fc=U(881,1840)
            whoosh=noise(a,216,fc,4)*.84+noise(a,376,4890)*.24
            whoosh+=swing(a,fc*.59,fc*.34,a[-1])*.094
            put(x,whoosh*np.sin(np.pi*a/a[-1])**2,U(.03,10.48),U(.24,1.))
        stereo.append(x)
    finish('whirlwind',loop(hp(np.stack(stereo,axis=1),32.,3),1.2),.93,1.02,True,0)
    # Rain close to the camera. Each hit has its own resonant air pocket,
    # surface brightness, diameter and envelope.
    t=timeline(6.91)
    drops=[]
    for side in (-1,1):
        y=noise(t,1340,9630)*.111+noise(t,301,2861)*.142
        y*=1.+phase_noise(len(t),8,.062)+.184*np.sin(.7*t+.69*side)
        for i in range(2274):
            h=timeline(U(.007,.044))
            f=U(387,2961)
            p=U(.3,1.)
            x=noise(h,1300,8820)*.99+atone(h,f,f*1.53,U(45,236))*.31
            x+=noise(h,117,1661)*.7
            put(y,x*shape(h,.0007,h[-1]*.151),U(.01,6.85),p**8*.67+.018)
        drops.append(y)
    finish('splatter',loop(hp(np.stack(drops,axis=1),147.),.75),.71,1.17,True,0)
    t=timeline(2.26)
    lift=(noise(t,54,486)*1.42+noise(t,422,2870)*.83)*shape(t,.191,.43)
    lift+=atone(t,481,59,12)*shape(t,.042,.17)*.72
    for i in range(3):
        q=timeline(1.57)
        whine=atone(q,89+47*i,203+72*i,2.1)*pulse(q,.4,.15,.25)
        whine+=noise(q,46,2428)*pulse(q,.24,.0,.13)*2.
        put(lift,whine,.21*i,.11+.13*i)
    lift+=noise(t,974,9840)*shape(t,.036,.31)*.92
    finish('thermal',echo(lift,.39,.18),.89,1.27,False,31)

def tactile():
    # Short stereo contacts travelling with the moving instrument parts.
    # Kept separate from the distant action so these stay close and dry.
    def contact(length,seq,tone,rise=1.,cloth=.0):
        t=timeline(length)
        x=noise(t,142,1430)*shape(t,.028,.065)*cloth
        pair=[x.copy(),x.copy()]
        for n,(delay,power) in enumerate(seq):
            a=timeline(.185)
            base=tone*U(.96,1.05)*rise**n
            snap=noise(a,1680,7190)*shape(a,.0008,.008)*1.46
            snap+=noise(a,217,2480)*shape(a,.0012,.012)*1.7
            body=atone(a,base*1.47,base*.46,170)*.69+np.sin(TWO*base*2.7*a)*.12
            body+=np.sin(TWO*base*.28*a)*.48
            body*=shape(a,.0016,.018)
            bell=np.zeros_like(a)
            for ratio,amp in [(1,.125),(1.57,.097),(2.32,.052)]:
                bell+=np.sin(TWO*base*ratio*a)*shape(a,.002,.048)*amp
            for j in (0,1):
                pan=.29 if (j+n)%2 else -.29
                put(pair[j],snap+body+bell,delay+.00034*j,power*(1.+pan))
        return np.stack(pair,axis=1)
    for i,(name,duration,seq,tone,rise) in enumerate([
        ('surge',.147,[(.036,.91),(.053,.44)],674,1.32),
        ('breaker',.466,[(.09,.6),(.117,.91),(.249,1.),(.269,.46)],362,.83),
        ('prism',.361,[(.093,.68),(.164,.97)],1283,1.50),
        ('vortex',.657,[(.11,.61),(.139,.32),(.38,1.),(.421,.49)],407,.78),
        ('loop',.306,[(.12,.87),(.142,.47)],773,1.28)]):
        x=contact(duration,seq,tone,rise)
        h=timeline(duration)
        if i==3:
            pull=swing(h,109,263,.35)*pulse(h,.137,.1,.049)*.163
            pull+=noise(h,242,2190)*pulse(h,.09,.06,.054)*.27
            x+=pull[:,None]
        if i==2:
            x+=atone(h,1100,2113,12)[:,None]*shape(h,.098,.111)[:,None]*.108
        finish('tick_'+name,x,.66,1.24,False,121.)
        ix=contact(.411,[(.0,.38),(.034,.65),(.137,.87),(.194,.51)],tone*1.24,rise,.64)
        u=timeline(.411)
        ping=atone(u,tone*1.94,tone*1.45,47)*shape(u,.014,.134)*.22
        ping+=noise(u,396,1890)*pulse(u,.08,.033,.048)*.31
        if i in (0,2,4):ping+=np.sin(TWO*(tone*2.17)*u)*shape(u,.084,.085)*.112
        finish('view_'+name,ix+ping[:,None],.59,1.1,False,114.)
    finish('adjust',contact(.32,[(.036,.41),(.088,.77)],671,1.41,1.19),.49,1.26,False,99.)
    finish('settle',contact(.34,[(0.,.61),(.061,.94),(.131,.38)],404,.76,1.38),.53,1.11,False,98.)
    t=timeline(1.42)
    charge=contact(1.42,[(.0,.42),(.093,.51),(.25,.91),(.29,.26),(.949,.99),(1.095,.74),(1.26,.47)],411,1.07,.62)
    h=timeline(.78)
    slide=np.zeros_like(t)
    put(slide,noise(h,344,2480)*pulse(h,.052,.194,.079),.399,.51)
    put(slide,atone(h,108,833,3.8)*pulse(h,.151,.22,.043),.345,.128)
    put(slide,atone(h,511,119,23)*shape(h,.004,.046),.935,.37)
    finish('transfer',charge+slide[:,None],.61,1.19,False,81.)

def climbing():
    t=timeline(.34)
    pad=atone(t,251.,83.,97.)*shape(t,.0013,.036)*.79
    pad+=noise(t,711,7110)*shape(t,.001,.012)*.92
    pad+=noise(t,184,795,4)*shape(t,.0039,.057)*.83
    rubber=atone(t,715.,326.,19.)*pulse(t,.046,.006,.029)
    put(pad,rubber,.015,.142)
    finish('grip',echo(pad,.11,.21),.64,1.24,False,67)
    t=timeline(.57)
    strap=noise(t,560,3113)*pulse(t,.092,.062,.105)*.71
    strap+=noise(t,127,550)*pulse(t,.067,.06,.114)*.62
    rope=phase_noise(len(t),26.,.17)+np.sin(TWO*t*27.)*.21
    strap*=.94+rope
    strap+=atone(t,169,427,6.1,.37)*shape(t,.124,.138)*.29
    strap+=atone(t,114,311,7.2,.37)*shape(t,.174,.098)*.31
    rndhits(strap,.27,13,.27,False)
    finish('pull',strap,.55,1.04,False,95.)

def survey_ship():
    # The long blade pass and the higher pitched electro-hydraulic pump
    # run at slightly different rates, creating a beat that drifts in and
    # out. Use mono close to the engine room for a stable moving source.
    t=timeline(8.7)
    phase=phase_noise(len(t),2.1,.19)+.23*np.sin(TWO*.466*t)
    drive=np.zeros_like(t)
    for f,level in [(36,.19),(48,.32),(72,.52),(97.57,.14),(144.3,.09),(169.32,.08),(216.,.074),(433.,.023)]:
        drive+=np.sin(TWO*f*t+phase*f/72+U(0,6.28))*level
    drive+=.89*noise(t,42,247,4)+.52*noise(t,88,684)+.10*noise(t,521,6150)
    drive*=.81+.12*np.sin(TWO*6.01*t+phase)+.064*np.sin(TWO*12*t+.71)+.045*phase_noise(len(t),13)
    finish('survey',loop(hp(drive,31.,4),.84),.78,1.31,True,0)
    # The pressure step briefly overblows the first overtone before both
    # bells settle. The reflected sound crosses the bay after the air stops.
    t=timeline(5.41)
    air=noise(t,117,1661,4)
    call=np.zeros_like(t)
    for start,length,level in ((.013,.44,.74),(.807,1.41,1.)):
        s=t-start
        active=(s>=0.)
        s=np.maximum(0.,s)
        valve=pulse(s,.047,length,.069)*active
        reed=phase_noise(len(s),23,.028)
        pitch=TWO*(s-.031*(1-np.exp(-s*29.))/29.-.009*np.maximum(.0,s-length)**1.39)
        for f,ratio in ((116.54,1.),(174.86,.64),(233.21,.154)):
            wave=pitch*f+reed+np.sin(17*s)*.017
            res=np.sin(wave)+.71*np.sin(wave*2.002)+.37*np.sin(wave*3.017)+.18*np.sin(wave*4.004)
            bite=np.sin(wave*5+.09)*.15+np.sin(wave*8.01)*.11+np.sin(wave*12.01)*.039
            call+=(res+bite*(.48+np.exp(-s*7.)))*valve*ratio*level
        call+=air*(valve*.21+shape(s,.016,.083)*active*.58)
    far=lp(echo(call,.84,.79),1330,3)
    for at,v in [(.37,.26),(.64,.13),(1.21,.093),(1.76,.051),(2.64,.018)]:
        put(call,far,at,v)
    finish('horn',echo(call,.46,.31),.83,1.1,False,57)
    # Turbulence close to each hull. A slowly varying bed of noise under
    # several staggered crests gives the near field a sense of motion.
    t=timeline(9.46)
    water=.48*noise(t,84,886)
    for i in range(32):
        u=timeline(U(.48,2.1))
        wave=noise(u,347,7447)*.56+noise(u,211,2133)*.65
        wave*=pulse(u,.136,.011,U(.123,.52))
        put(water,wave,U(0,8.94),U(.21,1.))
    water*=.83+.18*np.sin(TWO*.641*t)+.13*phase_noise(len(t),3.14)
    finish('bow_spray',loop(hp(water,81.,3),1.4),.62,1.21,True,0)

def save():
    temp=out.with_suffix('.partial')
    with temp.open('wb') as fp:
        fp.write(struct.pack('<4sI',b'RTA2',len(bank)))
        for key,(a,gain) in bank.items():
            n=len(a)
            channels=1 if a.ndim==1 else a.shape[1]
            fp.write(struct.pack('<24sIIIf',key.encode(),R,channels,n,gain))
            fp.write(a.astype('<i2').tobytes())
            print(f'{key:<14} {n/R:5.2f}s {20*np.log10(gain*np.mean((a/32768)**2)**.5):5.1f} dB')
    temp.replace(out)
    print(f'{len(bank)} sounds  {out.stat().st_size/1048576:.1f} MiB')
if __name__=='__main__':
    impulses()
    blast()
    foley()
    mechanisms()
    cues()
    loops()
    score()
    rookery()
    acoustics()
    skyline()
    orbital()
    cushion()
    squall()
    tactile()
    survey_ship()
    climbing()
    save()
