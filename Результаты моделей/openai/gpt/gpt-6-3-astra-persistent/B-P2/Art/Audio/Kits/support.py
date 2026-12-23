"""Lark and Carrick game Foley. Offline sample construction, no audio devices."""
from hardware import contact,cloth_move
from kitmix import *
import json

# Seconds, suggested gain and playback category.
CUES={
    'GSmokeDraw':(.567,.35,'draw'),
    'GSmokeThrow':(.347,.36,'release'),
    'GSmokeBounce0':(.284,.405,'shell'),
    'GSmokeBounce1':(.293,.405,'shell'),
    'GSmokePop':(.795,.51,'bloom'),
    'GSmokeHiss':(4.64,.286,'loop'),
    'GPackPlant':(1.14,.36,'plant'),
    'GPackToss':(.87,.36,'toss'),
    'GPackClick':(.69,.367,'remote'),
    'GPackStick':(.418,.48,'touch'),
}

def new(name):
    return random(name),blank(CUES[name][0])

@lru_cache(maxsize=3)
def textile(name):
    source=ROOT.parent/'Foley'/'Raw'
    row=json.loads((source/'sources.json').read_text())[name]
    path=source/(name+'.mp3')
    assert row['license']==catalog.LICENSE and catalog.digest(path)==row['sha256']
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-threads','1','-i',str(path),'-vn','-sn',
         '-ac','1','-ar',str(RATE),'-f','f32le','-']
    raw=subprocess.check_output(cmd,env={**os.environ,'TMPDIR':str(WORK)})
    return np.frombuffer(raw,dtype='<f4').astype(np.float64)

def weave(name,at,span,speed=.876,low=264.,high=12980.,head=.018,tail=.046):
    raw=textile(name)
    src=raw[count(at):count(at+span*speed+.013)]
    x=eq(color(bend(src,speed)[:count(span)],low,high),(1740.,1.26,.79),(3963.,-1.11,.83))
    return setlevel(fade(x,head,tail),-6.,16.)

def air(r,span,speed,peak_at=.488):
    """Velocity-dependent cloth swish with cuff movement beneath it."""
    x=blank(span)
    t=clock(span)/span
    arc=ease(t,0.,peak_at)*ease(t,1.,peak_at)
    rush=(grain(r,span,154.*speed,486.*speed,2)*.841+
          grain(r,span,449.*speed,1336.*speed,2)*.536+
          grain(r,span,1544.*speed,3266.*speed,2)*.303)
    rush*=arc*drift(r,span,28.,2.15)
    play(x,.0,setlevel(rush,-7.77))
    play(x,.02*span,cloth_move(r,span*.963,speed*.87,.93),-4.1)
    return setlevel(fade(x,.001,.012),-6.)

def ring(r,base,release,shade=1.):
    """Uneven metal overtones for a light painted shell and lid."""
    partials=[(1.,-.7,1.),(1.063,-6.8,.91),(1.593,-3.3,.723),
              (2.337,-4.26,.838),(3.119,-6.8,.561),(3.223,-10.,.771),
              (4.791,-5.3,.6),(6.234,-8.6,.47),(8.961,-11.,.379),
              (10.13,-13.1,.283)]
    x=modes(r,release*7.31,[(base*k,g+db(shade)*min(3.,k*.47),t) for k,g,t in partials],
            release,.014,.000051)
    x+=.34*grain(r,duration(x),432.,10200.)*np.exp(-clock(duration(x))/(release*.39))
    return setlevel(fade(x,.00008,.019),-6.,5.)

def tin(r,speed=.97,sustain=.017):
    x=blank(.215)
    play(x,.00012,contact(r,int(r.choice([7,9,10,12])),speed*1.193,901.,.194,.087),-1.621)
    play(x,.00037,ring(r,814.*speed,sustain,.938),-1.27)
    play(x,.00119,foley.dull(r,237.*speed,.0083,.221),-2.37)
    return setlevel(fade(x,.00007,.019),-6.,7.)

def fabric(r,speed=.816,bias=.9):
    """The small hard edge comes through two mostly soft layers of cloth."""
    x=blank(.183)
    play(x,.0023,foley.dull(r,179.*speed,.0134,.398),-1.73)
    play(x,.00047,contact(r,int(r.choice([1,4,8,11])),speed,647.*speed,.717,.109),-2.83)
    play(x,.0081,foley.spring(r,783.*speed,.0069,.083),-8.68)
    play(x,.004,cloth_move(r,.129,.923,1.321),-5.77)
    play(x,.016,stipple(r,.085,21,(921,6574),.00084),-12.31)
    return setlevel(eq(x,(2491.,-2.1*bias,.69),(7338.,-3.1*bias,.5)),-6.,6.)

def draw():
    name='GSmokeDraw';r,x=new(name)
    play(x,.008,air(r,.239,.81,.418),-2.07)
    play(x,.039,foley.click(r,28,.791,7180.,.062),-8.76)
    play(x,.111,tin(r,.894,.013),-3.476)
    play(x,.134,foley.dull(r,192.,.00917,.161),-4.57)
    play(x,.167,cloth_move(r,.143,.893),-6.257)
    play(x,.206,foley.click(r,34,1.139,11300.,.074),-2.388)
    play(x,.222,tin(r,1.041,.0193))
    play(x,.228,ring(r,1097.,.0138,.987),-5.991)
    play(x,.236,foley.click(r,13,1.17,12800.,.063),-5.12)
    play(x,.256,contact(r,6,1.212,1187.,.156,.098),-4.89)
    play(x,.287,air(r,.206,.898,.449),-5.16)
    play(x,.39,cloth_move(r,.158,1.196,.721),-3.7)
    play(x,.454,contact(r,2,.817,623.,.418,.09),-8.73)
    return bounce(name,microspace(x,r,-20.4),target=-6.17,rms10=-17.76,highpass=89.,drive=.67,end=.028)

def release():
    name='GSmokeThrow';r,x=new(name)
    play(x,.0001,foley.click(r,26,1.176,12260.,.055),-1.28)
    play(x,.001,tin(r,1.122,.023))
    play(x,.004,ring(r,1733.,.018,1.),-9.314)
    play(x,.002,air(r,.193,1.169,.276),-1.9)
    play(x,.059,contact(r,8,.846,792.,.289,.085),-8.61)
    play(x,.117,cloth_move(r,.202,.746,.972),-4.281)
    play(x,.228,foley.dull(r,167.,.00831,.211),-7.9)
    return bounce(name,microspace(x,r,-20.6),target=-6.24,rms10=-17.86,highpass=88.,drive=.57,end=.023)

def scatter(i):
    name='GSmokeBounce'+str(i);r,x=new(name)
    speed=.978 if i else .913
    body=foley.dull(r,183.*speed,.0116,.52)
    play(x,.00007,body,-.68)
    play(x,.0004,tin(r,speed,.029),-.8)
    play(x,.00074,ring(r,589.*speed,.025 if i else .041,.942),-4.28)
    play(x,.0013,foley.click(r,23 if i else 15,1.078,9160.,.093),-5.224)
    play(x,.0071,contact(r,7 if i else 9,.897,824.,.31,.108),-4.95)
    play(x,.023 if i else .046,ring(r,1078.*speed,.013,.819),-8.79)
    grit=stipple(r,.19,32,(650.,6700.),.00217)
    play(x,.006,setlevel(grit,-16.97))
    return bounce(name,microspace(x,r,-16.6),target=-6.21,rms10=-16.21,highpass=92.,drive=.68,end=.029)

def pressure(r,span):
    """Periodic turbulence with a slow wandering pitch, stochastic bursts,
    and tiny pressure ripples. The FFT bins enforce a continuous waveform
    without a repeating gain dip at the splice.
    """
    t=clock(span);n=len(t)
    f=np.fft.rfftfreq(n,1./RATE)
    def noise(low,high,steep=3.):
        a,b=f/max(high,.001),low/np.maximum(f,.001)
        w=1./np.sqrt((1.+a**(steep*2.))*(1.+b**(steep*2.)))
        w[0]=0.
        return unit(np.fft.irfft(w*(r.standard_normal(len(f))+1j*r.standard_normal(len(f))),n))
    def haze(low,high,target,slow):
        turbulence=noise(.269,slow)
        scatter=noise(13.,64.)
        return noise(low,high)*amp(target+.469*slow**.18*turbulence+.471*scatter)
    x=haze(219.,473.,-15.91,3.8)
    x+=haze(565.,1219.,-10.65,4.87)
    x+=haze(1218.,3171.,-5.59,7.17)
    x+=haze(2943.,7958.,-2.19,9.66)
    x+=haze(7280.,15161.,-4.87,15.77)
    # A corroded seam damps the whistle more at the end of each narrow puff.
    breath=noise(.34,2.4)
    for k,target,band in ((1474.,-33.,24.),(2170.,-32.1,43.),(3521.,-26.,87.)):
        center=round(k*span)/span
        phase=noise(.25,1.07)*11.9+noise(4.7,band)*.153
        x+=np.sin(2.*pi*center*t+phase)*amp(target+1.692*breath)
    x*=amp(.784*breath+.374*noise(4.64,16.3)+.299*noise(43.,171.))
    # Vary individual speck brightness and the number of grains per cluster.
    bubbles=np.zeros_like(t)
    for j in range(round(129*span)):
        onset=int(r.uniform(0.,n))
        amount=int(r.integers(1,5))
        for p in range(amount):
            size=r.uniform(.00049,.00241)
            ticks=count(size*6.71)
            a=r.uniform(629.,2112.)
            b=r.uniform(3860.,11429.)
            g=grain(r,ticks/RATE,a,b,2)*np.exp(-np.arange(ticks)/(RATE*size))
            g*=amp(r.uniform(-15.,-2.87)-p*1.23)
            indices=(onset+np.arange(ticks))%n
            bubbles[indices]+=fade(g,.000097,.001)
            onset+=int(r.integers(14,167))
    x+=.611*bubbles
    # Close exterior reflections, including a dark return from the ground.
    for delay,atten in ((.00231,-14.1),(.00436,-17.5),(.01129,-19.),(.02647,-24.3)):
        x+=np.roll(x,count(delay))*amp(atten)
    x=color(np.pad(x,8000,mode='wrap'),376.,15700.,3)
    x=eq(x,(638.,-2.37,1.12),(1763.,.78,1.),(3826.,-2.22,.81),(7863.,1.37,.82),(11720.,-1.41,.79))[8000:-8000]
    return unit(x-np.mean(x))

def hiss():
    name='GSmokeHiss';r,x=new(name)
    x=pressure(r,duration(x))
    # Drive a wrapped oversampled buffer and find the gentlest zero crossing.
    x=dirt(np.pad(x,256,mode='wrap'),.279)[256:-256]
    x=unit(x-np.mean(x))*amp(-18.319)
    x*=min(1.,amp(-5.371)/true_peak(np.pad(x,244,mode='wrap')))
    d=np.diff(x,prepend=x[-1])
    q=np.roll(x,1)*x<=0.
    curvature=d-np.roll(d,1)
    score=(d/rms(d))**2+.32*((curvature/rms(curvature))**2+(np.roll(curvature,-1)/rms(curvature))**2)
    j=int(np.argmin(np.where(q,score,1.e9)))
    y=np.roll(x,-j)
    dither=r.uniform(-.5,.5,len(y))+r.uniform(-.5,.5,len(y))
    out=np.rint(y*32767+dither).astype('<i2')
    stage=WORK/(name+'.wav')
    with wave.open(str(stage),'wb') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(out.tobytes())
    stage.replace(READY/stage.name)
    return y

def bloom():
    name='GSmokePop';r,x=new(name)
    t=clock(duration(x))
    # Prompt, contained snap. A short breath of air swells around it.
    prefix=part('press',.0411,.078,.816,132.,9667.,.000113,.032)
    play(x,.00031,setlevel(prefix,-7.53,4.))
    play(x,.0,foley.dull(r,236.,.0181,.391),-1.38)
    play(x,.0001,setlevel(mass(r,123.,.162,.716),-6.66,6.))
    play(x,.003,tin(r,1.119,.038),-4.16)
    play(x,.007,setlevel(gas(r,.284,719.,.0411,-3.67,.796),-9.47))
    play(x,.016,foley.click(r,32,.845,8550.,.067),-8.1)
    cloud=pressure(r,duration(x))
    env=ease(t,.014,.068)*ease(t,.738,.213)*np.exp(-t/.392)
    x+=cloud*env*amp(-13.11)
    tail=grain(r,duration(x),217.,1576.)*drift(r,duration(x),26.,2.38)
    tail*=ease(t,.004,.064)*np.exp(-t/.132)
    x+=setlevel(tail,-13.41)
    crackles=stipple(r,.544,99,(1319.,8641.),.00159)
    play(x,.043,setlevel(crackles,-18.96))
    y=microspace(x,r,-15.31,1.179)
    for delay,level,hz in ((.081,-19.3,7147.),(.142,-21.1,3411.),(.233,-24.3,2210.)):
        play(y,delay,color(x,148.,hz,2),level)
    return bounce(name,y,target=-4.14,rms10=-14.32,highpass=67.,drive=.732,end=.067)

def apply_case(toss):
    name='GPackToss' if toss else 'GPackPlant';r,x=new(name)
    scale=duration(x)
    def place(t,y,g=0.):play(x,t*scale,y,g)
    place(.004,air(r,scale*.236,.736,.411),-4.2)
    place(.004,weave('coat',1.112 if toss else 3.022,scale*.367,.839,147.,13411.,.013,.071),-1.04)
    place(.093,weave('fabric',.807 if toss else 2.179,scale*.271,1.143,382.,14516.),-2.93)
    place(.123,weave('rip',12.548 if toss else 3.083,scale*.131,1.241,478.,10740.,.019,.067),-6.73)
    place(.056,foley.click(r,22,.819,6750.,.081),-6.85)
    place(.103,fabric(r,.874),-5.68)
    place(.119,foley.dull(r,141.,.0173,.341),-8.776)
    place(.141,air(r,scale*.217,.898,.636),-1.7)
    place(.208,contact(r,12,.791,627.,.861,.123),-5.87)
    place(.229,fabric(r,.933),-6.779)
    place(.252,foley.click(r,26,.819,7911.,.049),-7.17)
    place(.298,cloth_move(r,scale*.187,.861,1.387),-6.94)
    place(.339,weave('coat',5.651 if toss else 8.311,scale*.267,.768,192.,11146.,.037,.053),-.77)
    if toss:
        place(.343,contact(r,8,.823,737.,.47,.118),-5.48)
        place(.393,air(r,scale*.298,1.012,.547),-.81)
        place(.542,fabric(r,1.14,.631),-7.28)
        place(.517,weave('fabric',6.431,scale*.367,.816,336.,13716.),-2.46)
        place(.666,weave('coat',2.719,scale*.314,.913,283.,12606.),-3.17)
        place(.571,foley.click(r,13,1.018,8273.,.065),-.73)
        place(.581,ring(r,1337.,.0126,.716),-8.71)
        place(.614,cloth_move(r,scale*.177,.976,.935),-3.82)
        place(.722,foley.dull(r,219.,.0088,.131),-6.28)
        place(.74,air(r,scale*.221,.839,.48),-4.58)
    else:
        place(.388,contact(r,4,.744,643.,.764,.121),-5.39)
        place(.423,air(r,scale*.202,.897,.632),-1.19)
        place(.51,foley.click(r,31,.812,6490.,.083),-5.37)
        # Clear the local foley just before contact. The separate world event
        # can then play without suggesting a second surface hit.
        place(.656,cloth_move(r,scale*.178,.721,1.161),-5.022)
        place(.652,weave('fabric',4.501,scale*.219,.974,282.,13110.),-3.89)
        place(.754,weave('coat',.141,scale*.206,.844,333.,13101.),-2.23)
        place(.684,contact(r,10,.829,651.,.34,.116),-5.566)
        place(.719,fabric(r,.861),-8.71)
        place(.761,air(r,scale*.204,.842,.347),-1.932)
        place(.846,foley.click(r,24,.867,6970.,.094),-6.472)
    return bounce(name,microspace(x,r,-21.8),target=-6.67,rms10=-17.293,highpass=86.,drive=.62,end=.031)

def catch():
    name='GPackStick';r,x=new(name)
    play(x,.00014,foley.dull(r,152.,.0168,.233),-.866)
    play(x,.00024,setlevel(mass(r,109.,.224,1.192),-6.56))
    play(x,.00087,foley.click(r,10,.688,9411.,.087),-3.73)
    play(x,.00221,fabric(r,.76,1.121),-1.78)
    play(x,.00471,contact(r,2,.671,643.,.81,.116),-3.48)
    play(x,.018,ring(r,701.,.0163,.677),-7.25)
    play(x,.031,contact(r,13,.863,727.,.41,.144),-5.847)
    play(x,.037,foley.dull(r,247.,.0092,.316),-4.533)
    play(x,.047,cloth_move(r,.121,.867,1.183),-6.31)
    play(x,.083,foley.click(r,27,.811,6720.,.072),-9.61)
    play(x,.013,setlevel(stipple(r,.281,63,(453.,7420.),.00121),-14.761))
    y=microspace(x,r,-16.4,1.19)
    play(y,.073,color(x,124.,5624.,2),-19.581)
    return bounce(name,y,target=-4.66,rms10=-14.93,highpass=63.,drive=.734,end=.042)

def button():
    name='GPackClick';r,x=new(name)
    play(x,.008,air(r,.206,.891,.48),-4.77)
    play(x,.047,foley.click(r,32,.881,7430.,.079),-8.151)
    play(x,.116,fabric(r,.938,.621),-5.672)
    play(x,.162,cloth_move(r,.162,1.042,1.13),-6.312)
    play(x,.241,contact(r,7,1.056,1024.,.367,.068),-8.272)
    play(x,.292,foley.dull(r,341.,.00814,.42),-4.58)
    at=.69*.46
    play(x,at-.00016,setlevel(part('push',.0,.049,.714,409.,13310.,.000032,.019),-5.65,2.7))
    play(x,at,contact(r,0,1.117,1091.,.521,.096),-.163)
    play(x,at+.0018,foley.spring(r,907.,.0124,.307),-3.085)
    play(x,at+.0038,foley.dull(r,287.,.0109,.153),-2.283)
    # Subtle, short confirmation from the small earpiece.
    tone=clock(.069)
    z=np.sin(2*pi*1958.*tone)+.216*np.sin(2*pi*3916.*tone+.762)
    z*=ease(tone,.0,.003)*ease(tone,.066,.032)*np.exp(-tone/.058)
    play(x,at+.016,setlevel(z,-24.741))
    play(x,.397,setlevel(part('release',.15364,.073,.806,607.,13825.,.00004,.026),-11.21,4.))
    play(x,.398,foley.spring(r,1138.,.0071,.143),-6.131)
    play(x,.406,foley.dull(r,331.,.0067,.087),-6.263)
    play(x,.433,cloth_move(r,.203,1.013,1.047),-4.571)
    play(x,.516,contact(r,6,.899,841.,.512,.114),-8.77)
    play(x,.542,air(r,.14,.839,.387),-7.237)
    return bounce(name,microspace(x,r,-21.73),target=-6.411,rms10=-17.827,highpass=114.,drive=.654,end=.027)

def build():
    draw()
    release()
    scatter(0)
    scatter(1)
    bloom()
    hiss()
    apply_case(False)
    apply_case(True)
    catch()
    button()

if __name__=='__main__':build()
