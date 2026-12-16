"""Compose and render Breaker's original stereo PCM bank.

Requires Python 3 and NumPy. No sample files, external instruments or playback.
Build from the project directory with python3 Art/sound.py.
"""
from pathlib import Path
import math
import struct
import sys
import gc
sys.path.insert(0,str(Path(__file__).parent/'packages'))
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
SR=32000
TAU=math.tau
rng=np.random.default_rng(4139071)
r=rng.uniform


def timeline(duration):
    return np.arange(round(duration*SR))/SR


def power(x):
    return np.sqrt(np.mean(x*x))+1e-10


def wave(cycles):
    return np.sin(TAU*cycles)


def envelope(t, rise, decay):
    return (-np.expm1(-t/rise))*np.exp(-t/decay)


def pulse(t, center, width):
    return np.exp(-.5*((t-center)/width)**2)


def slide(t, target, offset, duration):
    return wave(target*t+offset*duration*(-np.expm1(-t/duration)))


def smooth(t, offset, length):
    x=np.clip((t-offset)/length,0,1)
    return x*x*(3-2*x)


def filtered(t,low,high,periodic=False):
    """Synthesize band-limited noise. Exact length keeps ambience periodic."""
    n=len(t)
    size=n if periodic else 1<<(n-1).bit_length()
    f=np.fft.rfftfreq(size,1/SR)
    spectrum=np.fft.rfft(rng.standard_normal(size))
    spectrum[0]=0
    f[0]=1
    spectrum/=np.sqrt((1+(f/high)**6)*(1+(low/f)**6))
    x=np.fft.irfft(spectrum,n=size)[:n]
    return x/power(x)


def place(dst,when,src,gain=1,periodic=False):
    p=round(when*SR)
    if periodic:
        p%=len(dst)
    count=min(len(dst)-p,len(src))
    if count>0:
        dst[p:p+count]+=gain*src[:count]
    if periodic and count<len(src):
        dst[:len(src)-count]+=gain*src[count:]


def scene(length,minimum,first,far):
    """Synthetic early and diffuse reflection fields for each stereo channel."""
    t=timeline(length)
    ref=[]
    taps=r(minimum,length*.72,60)
    strength=r(-1,1,len(taps))*np.exp((minimum-taps)/(length*.23))
    for channel in range(2):
        x=np.zeros(len(t))
        for at,level in zip(taps,strength):
            index=round(SR*(at+r(-.004,.004)))
            x[index]=level
        x[round((minimum+.0015*channel)*SR)]=first
        h=filtered(t,100,far)*smooth(t,minimum,.078)*np.exp(-t/(length*.188))
        x+=h*math.sqrt(np.sum(x*x)/np.sum(h*h))*.98
        freq=np.fft.rfftfreq(len(x),1/SR)
        response=1/np.sqrt(1+(freq/far)**4)
        x=np.fft.irfft(np.fft.rfft(x)*response,n=len(x))
        ref.append(x/np.sqrt(np.sum(x*x)))
    return ref


outside=scene(1.74,.026,1.31,3450)
close=scene(.432,.007,1.8,5310)
hall=scene(4.,.038,.78,4100)


def room(x,ir,wet,periodic=False):
    n=len(x)
    size=n if periodic else 1<<(n+len(ir[0])-1).bit_length()
    src=np.fft.rfft(x,size)
    channels=[]
    for h in ir:
        tail=np.fft.irfft(src*np.fft.rfft(h,size),n=size)[:n]
        channels.append(x+wet*tail)
    return np.stack(channels)


def clink(pitch=1,damp=.042):
    t=timeline(max(.09,damp*6))
    x=filtered(t,1350,9700)*envelope(t,.0001,.0018)
    for partial,weight in zip((740,1211,2160,3580,4820),(.71,.55,.44,.28,.21)):
        x+=weight*slide(t,pitch*partial,97,.0021)*envelope(t,.00015,damp*r(.3,1.2))
    return x


def rasp(d,lo=270,hi=3800):
    t=timeline(d)
    gate=np.abs(filtered(t,17,125))
    return filtered(t,lo,hi)*np.sin(np.pi*t/d)**2*(.55+.45*gate)


def report(index):
    """Fictional impact timbres. Each has a dry crack, body and receding tail."""
    size,root,harsh,tail,ring=[
        (1.21,142,.97,.061,1.12),
        (1.56,99,1.,.092,.94),
        (1.12,181,.86,.046,1.26),
        (2.43,72,1.05,.148,.69),
    ][index]
    root*=r(.94,1.06)
    t=timeline(size)
    root2=root*r(1.43,1.73)
    x=slide(t,root,root*2.7,.009)*envelope(t,.00042,.040)
    x+=.62*slide(t,root*.56,root*.89,.014)*envelope(t,.0013,tail)
    x+=.47*slide(t,root2,1230,.0027)*envelope(t,.00015,.018)
    x+=1.24*filtered(t,260,1220)*envelope(t,.00021,.024)
    x+=harsh*1.52*filtered(t,880,9400)*envelope(t,.000087,.009)
    x+=.54*filtered(t,127,431)*envelope(t,.00081,tail)
    x+=.34*filtered(t,720,3540)*envelope(t,.002,tail*.72)
    x+=.19*filtered(t,2370,10110)*envelope(t,.002,.025)
    x=np.tanh(x*1.19)
    place(x,.013,clink(ring,.015),.15)
    place(x,r(.044,.064),clink(ring*.64,.021),.214)
    place(x,r(.072,.093),clink(ring*1.22,.034),.104)
    if index==3:
        place(x,.048,filtered(t,34,205)*envelope(t,.001,.205),.51)
        place(x,.197,clink(.56,.044),.191)
        place(x,.318,clink(.89,.043),.28)
    if index in (0,1,3):
        place(x,r(.30,.37),clink(r(1.6,1.9),.056),.06)
    # Large separated valley returns, then a soft outdoor diffuse field.
    bounce=np.tanh(filtered(t,89,1550)*2.1)*envelope(t,.0019,tail*1.48)
    place(x,r(.088,.136),bounce,.24)
    place(x,r(.172,.25),bounce,.119)
    place(x,r(.282,.37),bounce,.066)
    return room(x,outside,.213 if index<3 else .275)


def explosion():
    t=timeline(3.43)
    x=slide(t,r(36,49),141,.058)*envelope(t,.0017,.34)
    x+=.75*slide(t,69,279,.024)*envelope(t,.00045,.223)
    for start,low,hi,strength,decay in [
        (0,780,7410,1.32,.018),(0,195,1910,1.47,.077),(.005,55,279,1.8,.202),
        (.057,45,177,1.18,.427),(.165,299,1470,.32,.27),(.285,30,137,.64,.463),
        (.412,68,470,.28,.31),(.536,24,89,.38,.515)]:
        place(x,start,filtered(t,low,hi)*envelope(t,.0013,decay),strength)
    x=np.tanh(x*1.24)
    stereo=room(x,outside,.227)
    for ear in stereo:
        for i in range(21):
            place(ear,r(.143,1.591),clink(r(.22,1.44),r(.013,.083)),r(.015,.127))
            place(ear,r(.095,.69),rasp(r(.014,.081),336,3460),r(.018,.079))
        ear+=.104*filtered(t,103,920)*envelope(t,.106,.76)
    return stereo


def hurt():
    t=timeline(.862)
    x=slide(t,58,214,.028)*envelope(t,.001,.09)
    x+=.77*filtered(t,81,490)*envelope(t,.0012,.063)
    x+=.59*filtered(t,493,2810)*envelope(t,.001,.027)
    x+=.052*wave(t*r(1910,2470))*envelope(t,.021,.275)
    place(x,.085,rasp(.157,121,981),.178)
    place(x,.178,slide(t,59,96,.045)*envelope(t,.0011,.05),.452)
    return room(np.tanh(x),close,.173)


def strike(i):
    t=timeline(.859)
    x=filtered(t,751,9654)*envelope(t,.00009,.0074)
    x+=.78*filtered(t,183,1400)*envelope(t,.0003,.023)
    x+=.62*slide(t,r(151,213),391,.005)*envelope(t,.00015,.02)
    if i%2:
        x+=clipped_ring(t)
        x+=.091*slide(t,r(818,1303),1130,.118)*envelope(t,.006,.071)
    for k in range(6):
        place(x,r(.016,.201),clink(r(.41,1.63),.016),r(.04,.13))
    return room(x,outside,.221)


def clipped_ring(t):
    return .29*wave(t*r(1410,2240))*envelope(t,.00037,.071)


def mark(success):
    t=timeline(.67)
    x=.28*filtered(t,951,7660)*envelope(t,.0002,.0061)
    x+=.47*slide(t,121,301,.013)*envelope(t,.0002,.037)
    for i,f in enumerate((880,1174.66) if success else (440,659.255)):
        tone=(.47*wave(t*f)+.17*wave(t*f*2.003)+.075*wave(t*f*3.018))*envelope(t,.003,.071)
        place(x,.011+.052*i,tone)
    if not success:
        place(x,0,clink(.69,.049),.43)
        place(x,.116,clink(.91,.028),.18)
    return room(x,close,.25)


def gear():
    x=np.zeros(round(SR*1.302))
    place(x,.001,rasp(.226,340,3506),.139)
    place(x,.29,rasp(.341,165,1616),.143)
    place(x,.52,rasp(.206,235,3700),.119)
    place(x,.909,rasp(.121,967,5308),.169)
    for when,pitch,gain in ((.049,1.09,.47),(.074,.92,.35),(.181,.47,.34),(.226,.64,.19),
                            (.489,.42,.27),(.501,.63,.36),(.69,.51,.51),(.707,.8,.42),
                            (.724,1.17,.23),(.94,.57,.53),(1.022,.86,.45),(1.041,.41,.38)):
        place(x,when,clink(pitch*r(.91,1.075),r(.023,.037)),gain)
    return room(x,close,.157)


def canopy():
    t=timeline(1.834)
    x=filtered(t,207,5510)*pulse(t,.099,.034)*.301
    for start,gain in ((.113,.62),(.196,.96),(.359,.39)):
        y=filtered(t,51,291)*envelope(t,.002,.104)
        y+=.77*slide(t,60,159,.043)*envelope(t,.001,.077)
        y+=.61*filtered(t,493,3071)*envelope(t,.001,.063)
        place(x,start,y,gain)
    place(x,.231,clink(.69,.036),.24)
    place(x,.264,clink(.56,.044),.22)
    stereo=room(np.tanh(x),outside,.139)
    for ear in stereo:
        for i in range(17):
            start=r(.183,1.37)
            place(ear,start,rasp(r(.038,.157),r(100,300),r(500,2401)),.136*(1.55-start))
        ear+=.18*filtered(t,73,1147)*pulse(t,.488,.192)
    return stereo


def boot(i):
    t=timeline(.47)
    x=slide(t,r(66,92),131,.019)*envelope(t,.0017,.042)
    x+=filtered(t,107,365)*envelope(t,.001,.039)
    x+=.49*filtered(t,235,1150)*envelope(t,.0017,.051)
    x+=.231*filtered(t,711,6100)*envelope(t,.005,.056)
    for j in range(24):
        start=min(.238,rng.exponential(.041))
        place(x,start,rasp(r(.002,.021),r(550,2100),r(3460,9600)),r(.083,.251))
    place(x,.081,rasp(.147,203,2190),r(.052,.126))
    if i%3==1:
        place(x,.133,clink(1.28,.027),.097)
    x=np.tanh(x)
    stereo=room(x,close,.095)
    stereo[i%2]*=.84
    return stereo


def warning():
    t=timeline(2.51)
    x=np.zeros(len(t))
    for i,pitch in enumerate((293.66,293.66,220)):
        y=slide(t,pitch,-23,.007)
        y+=.39*wave(t*(pitch*1.992))
        y+=.27*wave(t*(pitch*3.014))
        y+=.17*wave(t*(pitch*4.011))
        y+=.074*filtered(t,331,1780)
        y*=smooth(t,0,.009)*(1-smooth(t,.196+.085*i,.034))
        place(x,.056+i*.36,y,.57)
    return room(x,outside,.341)


def splash():
    t=timeline(.925)
    x=filtered(t,66,424)*envelope(t,.014,.078)
    x+=filtered(t,447,3311)*envelope(t,.002,.041)
    x+=.36*filtered(t,2250,9750)*envelope(t,.017,.106)
    for i in range(44):
        u=timeline(.049)
        f=r(340,2710)
        drop=wave(f*u+f*10*u*u)*envelope(u,.00054,.007)
        place(x,r(.026,.327),drop,r(.058,.17))
    return room(x,close,.191)


def leap():
    t=timeline(.576)
    x=filtered(t,61,237)*envelope(t,.002,.079)
    x+=.34*filtered(t,220,2310)*envelope(t,.009,.12)
    place(x,.051,rasp(.162,215,3450),.22)
    place(x,.106,clink(.98,.024),.173)
    return room(x,close,.119)


def period(t,lo,hi):
    return filtered(t,lo,hi,True)


def wind():
    t=timeline(24)
    slow=.94+.15*wave(t/12)+.12*wave(t/8+.15)+.09*wave(7*t/24-.1)
    gust=np.maximum(0,period(t,.09,.43))
    shared=period(t,42,205)*(.19+.067*gust)
    shared+=.095*period(t,151,511)
    whistle=wave(452*t+.24*wave(11*t/24)+2*wave(3*t/24))
    shared+=.024*whistle*gust
    channels=[]
    for i in range(2):
        x=shared+.131*period(t,54,402)
        x+=.125*period(t,228,1080)*(.77+.225*gust)
        x+=.057*period(t,632,3720)*(.61+.23*gust)
        x+=.019*period(t,2107,8000)*(.81+.18*period(t,.16,.71))
        channels.append(x*slow)
    return np.stack(channels)


def surf():
    t=timeline(24)
    low=period(t,63,254)
    stereo=[]
    sets=(.71,4.92,9.276,14.427,17.102,21.737)
    for i in range(2):
        wash=.13*period(t,77,280)
        wash+=.091*period(t,271,1754)
        wash+=.031*period(t,1910,7100)
        for j,start in enumerate(sets):
            u=timeline(5.92)
            depth=r(.73,1.08)
            swell=filtered(u,57,171)*envelope(u,.137,.821)
            surge=filtered(u,161,521)*envelope(u,.089,.852)
            spray=filtered(u,517,3350)*envelope(u,.207,1.165)
            glitter=filtered(u,2520,9090)*envelope(u,.341,1.212)
            surface=swell+.73*surge+.69*spray+.267*glitter
            surface*=1+.097*filtered(u,2,17)
            place(wash,start+r(-.1,.1)+i*.142*(-1)**j,surface,depth,True)
        wash+=.166*low
        stereo.append(wash)
    # Distant seabirds follow a descending pitch contour, mixed far behind the wash.
    for sec in (4.426,5.037,16.321):
        u=timeline(.75)
        hz=r(712,904)
        bird=wave(hz*u+221*u*u-336*u**3+.038*wave(32*u))
        bird+=.254*wave(2*hz*u+442*u*u-672*u**3)
        bird*=smooth(u,0,.053)*(1-smooth(u,.241,.287))
        for i in range(2):
            place(stereo[i],sec+.017*i,bird,.026 if i==1 else .018)
    return np.stack(stereo)


def engine(tag):
    duration=8
    t=timeline(duration)
    body=0
    if tag==21:
        # Four detuned fans with a gently beating pressure resonance inside the cabin.
        for f in (47.,47.25,46.875,47.375):
            cycles=f*t+.047*wave(3*t/8+r())+.014*wave(17*t/8+r())
            for j,gain in enumerate((.253,.164,.102,.056,.031,.011,.014,.032),1):
                body+=gain*wave(cycles*j+r())
        body+=.221*period(t,52,153)+.196*period(t,143,405)
        body+=.067*wave(t*822+.83*wave(t*.5))
        body+=.043*wave(t*1697+.57*wave(t*.625))
    elif tag==22:
        # Loping idle. The game interpolates playback rate with movement.
        shaft=17*t+.022*wave(t*1.25)+.028*wave(t*.625)+.053*wave(t*3.5)
        for k,g in ((2,.58),(3,.43),(4,.74),(5,.29),(6,.32),(7,.22),(8,.16),
                    (9,.087),(11,.099),(13,.057),(18,.038),(25,.016),(36,.014)):
            body+=g*wave(k*shaft+r())
        firing=(.5+.5*wave(4*shaft))**4
        body+=.51*period(t,61,195)
        body+=.37*period(t,203,651)*(.44+.74*firing)
        body+=.191*period(t,491,1770)*firing
        body=np.tanh(.94*body)
    elif tag==23:
        shaft=23*t+.037*wave(2*t/8)+.018*wave(11*t/8)
        pair=23.375*t+.03*wave(3*t/8)+.011*wave(9*t/8+.12)
        for f in (shaft,pair):
            for k,g in ((2,.35),(3,.44),(4,.12),(6,.23),(9,.11),(12,.07),(24,.031)):
                body+=g*wave(k*f+r())
        body+=.27*period(t,77,285)
        body+=.143*period(t,197,612)
        body=np.tanh(body)
    else:
        shaft=4.75*t+.013*wave(t*.5)+.003*wave(13*t/8)
        slap=(.5+.5*wave(4*shaft))**6
        for k,g in ((7,.21),(8,.291),(12,.359),(16,.321),(20,.226),(22,.14),
                    (24,.205),(28,.179),(32,.16),(48,.098),(56,.051)):
            body+=g*wave(k*shaft+r())
        body+=.369*period(t,41,137)
        body+=.817*period(t,86,268)*slap
        body+=.291*period(t,161,673)*slap
        body+=.18*period(t,215,591)
        body+=.114*wave(t*388+1.6*wave(t*.5))
        body+=.056*wave(t*1242+.31*wave(t*1.25))
        body=np.tanh(body*.86)
    stereo=[]
    for i in range(2):
        x=body+.106*np.roll(body,i*56+66)
        if tag==21:
            x+=.13*period(t,265,851)+.084*period(t,683,2611)+.049*period(t,1418,6384)
            x+=.15*period(t,63,238)
            for k in range(18):
                where=r(0,duration)
                gain=r(.008,.04)
                for j in range(3):
                    place(x,where+j*.024,clink(.421,.009),gain,True)
        elif tag==22:
            x+=.116*period(t,79,736)+.027*period(t,763,5220)
            x+=.039*period(t,379,1891)*period(t,3,14)
        elif tag==23:
            x+=.191*period(t,89,697)
            wash=.132*period(t,342,2744)+.061*period(t,2391,6980)
            x+=wash*(1+.18*period(t,.276,2.1))
        else:
            x+=.132*period(t,71,653)
            x+=.079*period(t,510,1984)+.031*period(t,1791,6490)
        stereo.append(x)
    return np.stack(stereo)


def pitch(note):
    return 440*2**((note-69)/12)


def strings(note,length,force=1):
    """A small detuned section with slow bow pressure and free vibrato."""
    t=timeline(length)
    f=pitch(note)
    shape=smooth(t,0,min(.68,length*.23))*(1-smooth(t,length*.65,length*.35))
    x=np.zeros(len(t))
    for j in range(3):
        agent=f*2**(r(-7,7)/1200)
        p=agent*t+.029*wave(r(.51,1.14)*t+r())+.009*wave(r(4.5,5.6)*t+r())
        p+=.0023*filtered(t,15,151)
        tone=0
        for k in range(1,10):
            g=(1+.91*math.exp(-((f*k-734)/213)**2))/k**1.48
            tone+=g*wave(k*p+r())
        x+=tone*(.91+.09*wave(r(.29,.88)*t+r()))
    x+=.038*filtered(t,215,1444)
    return x*shape*force/2.6


def felt(note,length):
    t=timeline(length)
    f=pitch(note)
    x=np.zeros(len(t))
    for partial,g in ((1.,1),(1.003,.24),(2.003,.33),(3.007,.145),
                      (4.012,.154),(5.031,.076),(7.096,.037),(9.147,.018)):
        tone=wave(f*t*partial+.032*wave(2*f*t)*np.exp(-t*11))
        x+=g*tone*envelope(t,.006,length*.343/math.sqrt(partial))
    x+=filtered(t,277,1901)*envelope(t,.002,.013)*.096
    return x*(1-smooth(t,.72*length,.28*length))


def drum(f=48,hard=.64):
    t=timeline(2.4)
    x=slide(t,f,73,.039)*envelope(t,.004,.364)
    x+=.46*slide(t,f*1.5,66,.021)*envelope(t,.002,.167)
    x+=hard*filtered(t,66,182)*envelope(t,.004,.142)
    x+=.164*hard*filtered(t,312,1308)*envelope(t,.002,.082)
    return np.tanh(x)


def score():
    # "Soundings" in D minor. Sixteen bars at 80 bpm.
    beat=.75
    x=np.zeros(48*SR)
    def add(when,src,gain):
        place(x,when*beat,src,gain,True)
    chords=[
        (38,45,53,64), (34,48,53,62), (31,46,53,57), (33,45,52,62),
        (38,48,53,57), (36,43,52,62), (34,41,50,57), (33,43,52,61)
    ]
    for bar,notes in enumerate(chords):
        level=.87+.21*math.sin(math.pi*bar/8)
        for j,note in enumerate(notes):
            add(bar*8-.7+r(-.19,.13),strings(note,7.36),(.44,.248,.18,.148)[j]*level)
        for k in range(4):
            add(bar*8+k*2,drum(pitch(notes[0]),.41),.247 if k==0 else .13)
        for offset in (1.5,3.5,5.5,6.75,7.5):
            n=notes[1]+(12 if offset in (3.5,7.5) else 0)
            add(bar*8+offset,felt(n,1.67),.081 if bar<4 else .127)
    # A distant call and reply, with the last note hanging into the pickup.
    for at,note,dyn in (
        (1,74,.68),(2.5,69,.65),(5.5,64,.55),(8,65,.71),(12,62,.44),
        (17,69,.55),(18.5,65,.48),(21,62,.42),(24,64,.67),(27.5,61,.38),
        (32,74,.87),(33.5,69,.72),(35,76,.58),(37.5,77,.61),(40,74,.63),
        (43.5,72,.41),(48,69,.72),(49.5,65,.46),(53,62,.63),(56,64,.57),
        (58.5,67,.4),(61.5,61,.63)):
        add(at,felt(note,5.8),.356*dyn)
    for when in (0,16,24,32,40,44,48,56):
        add(when,drum(46,.91),.402)
        add(when-1.955,drum(57,.36)[::-1],.21)
    for when in (6,14,30,38,46,54,62):
        add(when,rasp(1.43,130,2820),.038)
    x+=.039*period(timeline(48),113,412)
    return room(x,hall,.74,True)


def coda(win):
    length=6.9 if win else 5.13
    x=np.zeros(round(length*SR))
    chords=[(0,(38,45,53,62)),(1.65,(34,41,50,57)),(3.21,(38,45,54,64))]
    if not win:
        chords=[(0,(34,41,52,57)),(1.21,(33,40,48,53))]
    for j,(at,chord) in enumerate(chords):
        place(x,at,drum(pitch(chord[0]),1.),.92 if j==0 else .473)
        for k,note in enumerate(chord):
            place(x,at,strings(note,2.55+j*.38),.358 if k<2 else .217)
    melody=((.06,69),(.46,74),(1.251,76),(1.67,77),(2.471,74),(3.23,78),(4.03,81))
    if not win:
        melody=((.084,69),(.621,65),(1.262,64),(1.831,57))
    for at,note in melody:
        place(x,at,felt(note,3.74),.379)
    place(x,0,filtered(timeline(1.5),77,331)*envelope(timeline(1.5),.004,.321),.39)
    return room(x,hall,.617)


def render():
    for index in range(4):
        for i in range(4):
            yield index,report(index),(.81,.88,.79,.96)[index]
    for i in range(3):
        yield 4,explosion(),.97
        yield 5,hurt(),.69
        yield 9,gear(),.59
    for i in range(6):
        yield 6,strike(i),.71
        yield 11,boot(i),.71
    yield 7,mark(True),.52
    yield 8,mark(False),.51
    yield 10,canopy(),.89
    yield 12,warning(),.49
    yield 13,coda(True),.81
    yield 14,coda(False),.73
    for i in range(4):
        yield 15,splash(),.64
        yield 16,leap(),.58
    gc.collect()
    yield 20,wind(),.18
    for index in range(21,25):
        yield index,engine(index),(.197,.199,.19,.201)[index-21]
    yield 25,score(),.161
    yield 26,surf(),.163


def write_bank(path):
    count=0
    stage=path.with_suffix('.partial')
    with stage.open('wb') as bank:
        bank.write(struct.pack('<III',0x324b5242,SR,0))
        for index,x,level in render():
            n=x.shape[1]
            assert x.shape==(2,n) and np.isfinite(x).all()
            x-=np.mean(x,axis=1,keepdims=True)
            if index>=20:
                # Loops are RMS matched at mix time. Keep peaks comfortably below clipping.
                x*=level/power(x)
                x=.93*np.tanh(x/.93)
            else:
                fade=min(int(n*.08),round(.094*SR))
                x[:,-fade:]*=np.linspace(1,0,fade)
                x[:,:5]*=np.linspace(0,1,5)
                peak=np.quantile(abs(x),.99976)
                x=np.tanh(x/(1.37*peak))
                x*=level/np.max(abs(x))
            pcm=np.round(x.T*32767).astype('<i2')
            bank.write(struct.pack('<II',index,n))
            bank.write(pcm.tobytes())
            print(f'id {index:02}  {n/SR:5.2f}s  peak {np.max(abs(x)):.3f}  rms {power(x):.3f}',flush=True)
            count+=1
        bank.seek(8)
        bank.write(struct.pack('<I',count))
    stage.replace(path)
    print(f'{count} stereo clips   {path.stat().st_size/1e6:.2f} MB')


if __name__=='__main__':
    write_bank(ROOT/'Content'/'Breaker.pcm')
