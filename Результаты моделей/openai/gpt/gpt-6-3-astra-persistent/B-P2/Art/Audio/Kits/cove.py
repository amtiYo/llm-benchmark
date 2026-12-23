"""Close and mid-distance reports with a softer exterior and distinctly audible actions."""
from dataclasses import dataclass
from kitmix import *
from airdrop import BIRD,LONG

@dataclass(frozen=True)
class Character:
    span:float
    speed:float
    note:float
    bottom:float
    high:float
    edge:float
    core:float
    seat:float
    field:float
    peak:float
    loud:float

# Colour, mass and microphone response per fictional weapon. These are sound
# editing parameters, independent of any weapon or projectile implementation.
STYLE={
    # seconds, rate, focus and low shoulder (Hz), high cut, front, chest, action, field, dBTP, 10 ms RMS
    'Carbine': Character(.611, .947,423.,136.,7480.,-16.2,-16.3,-17.6,-34.9,-4.73,-13.93),
    'DMR':     Character(.923, .849,327.,112.,8170.,-15.1,-15.0,-18.3,-32.6,-4.29,-12.63),
    'SMG':     Character(.438,1.116,519.,187.,4940.,-18.7,-18.8,-15.1,-35.43,-5.51,-15.47),
    'Pistol':  Character(.539,1.018,411.,168.,5640.,-17.9,-18.2,-14.5,-33.95,-5.26,-14.58),
    'LMG':     Character(.732, .888,377.,118.,6880.,-16.8,-16.8,-15.8,-34.7,-4.44,-13.32),
    'Shotgun': Character(.869, .761,243.,113.,6280.,-19.7,-14.4,-15.6,-33.5,-4.31,-12.31),
    'Bolt':    Character(1.307,.802,307., 92.,9290.,-14.3,-14.1,-16.6,-31.2,-3.84,-11.97)
}
FIRST=(1.01591,3.02292)
CLOSE=(.05932,4.62571,10.15509,14.76876,19.64391,21.66534,24.1156,26.32918,29.00803)
RANGE=(.62419,6.87301,10.74736,15.31911,20.29478)
KEYS=list(STYLE)

def untreated(r,name,i,c):
    """Two natural impulses with their individual saturation and outdoor
    timing. Keep the leading air and control the microphone's upper mids.
    """
    s=c.speed*r.uniform(.953,1.054)
    body=part('muted',FIRST[(i+KEYS.index(name))%2],.109,s,132.,c.high,.000074,.052)
    body=eq(body,(382.*s,2.411,.956),(1406.*s,1.76,.73),(3400.*s,-3.91,.854),
            (6650.*s,-1.93,.89))
    t=np.arange(len(body))/RATE
    body*=np.exp(-t/(.03231/s))
    body=dirt(setlevel(body,-9.),.73)
    return setlevel(body,-13.94 if name not in ('SMG','Pistol') else -15.36)

def live_detail(r,name,i,c):
    """A sliver of a second microphone fixes the shape of the short front.
    Keep it quiet on the two small weapons, where the slide drives the sound.
    """
    j=i+KEYS.index(name)
    if name in ('Pistol','SMG'):
        donor,at='range',RANGE[j%len(RANGE)]
    elif name=='Bolt':donor,at='long',LONG[i%4]
    elif name=='Shotgun':donor,at='bird',BIRD[i%3]
    else:donor,at='close',CLOSE[(2*i+KEYS.index(name)*3)%len(CLOSE)]
    rate=r.uniform(.945,1.086)*c.speed
    z=take(donor,at,.044,rate,531.,c.high*1.531,.000061,.019)
    t=np.arange(len(z))/RATE
    z*=np.exp(-t/(.00567/rate))
    z=eq(z,(2170.,-1.42,.84),(4980.,1.61,.71))
    return setlevel(z,c.edge+.11,3.7)

def volume(r,c):
    """Noisy, rapidly cooling mid-band impact. A broad voice falls across
    short time scales under the leading shock rather than ringing on a pitch.
    """
    s=.191/c.speed
    t=clock(s)
    f=c.note*r.uniform(.94,1.07)
    hot=grain(r,s,.92*f,3.17*f,3)
    warm=grain(r,s,.66*f,1.8*f,3)
    cold=grain(r,s,.417*f,1.271*f,3)
    decay=(.01137+r.uniform(-.0014,.00113))/c.speed
    core=hot*np.exp(-t/(.735*decay))+.781*warm*np.exp(-t/(1.006*decay))+.541*cold*np.exp(-t/(1.381*decay))
    core*=ease(t,.0,.000731)*drift(r,s,131.,1.87)
    core+=.77*gas(r,s,c.note,.00977/c.speed,-.371,.894)
    air=grain(r,s,f*2.7,c.high)*drift(r,s,173.,3.033)
    core+=.317*air*ease(t,.00038,.00191)*np.exp(-t/(.93*decay))
    return setlevel(fade(core,.000091,.041),-14.93)

def front(r,name,i,c):
    x=blank(c.span)
    k=name in ('SMG','Pistol')
    big=name in ('DMR','Bolt','Shotgun')
    play(x,.00004,untreated(r,name,i,c))
    play(x,.00019,live_detail(r,name,i,c))
    # Air-compression transient, with a shorter tool recording supplying
    # the sharp hollow knock. No motor tail from the mechanical donor.
    s=c.speed*r.uniform(.97,1.117)
    knock=part('press',.04123,.065,s,239.,5280.,.00024,.031)
    t=np.arange(len(knock))/RATE
    knock*=np.exp(-t/.0156)
    play(x,.00141,setlevel(knock,-17.741 if k else -20.932))
    pulse=shock(r,.001061/c.speed,.000131,.27)
    play(x,.00019,setlevel(pulse,-12.096,3.1))
    play(x,.00051,setlevel(shock(r,.000187,.000045,.47),c.edge-.577,2.7))
    play(x,.00122,volume(r,c))
    play(x,.00211,setlevel(mass(r,c.bottom,.157/c.speed,.967/c.speed),c.core))
    # Gloved fore-end and stock produce two highly damped contacts.
    play(x,.00541,foley.dull(r,c.note*.773,.0097/c.speed,.243),-14.56)
    play(x,.01841,foley.dull(r,c.bottom*1.277,.0058/c.speed,.177),-19.37)
    if name=='Shotgun':
        # The heavy action has a broader, ragged envelope.
        world=gas(r,.191,366.,.0168,-5.29,.879)*drift(r,.191,78.,2.74)
        play(x,.00391,setlevel(world,-16.77))
        play(x,.01723,setlevel(roll(r,.237,.027,159.),-21.07,18.))
    elif name in ('DMR','Bolt'):
        lip=grain(r,.088,710.,10410.,2)
        t=clock(.088)
        lip*=ease(t,0.,.00037)*np.exp(-t/.00621)
        play(x,.00071,setlevel(lip,-19.26))
        play(x,.01093,setlevel(roll(r,.279,.042,138.),-22.636,22.))
    elif name=='LMG':
        play(x,.00437,foley.spring(r,526.,.0067),-17.23)
    elif k:
        # Compact receivers transmit a dry, distinct top-end click.
        play(x,.00147,foley.spring(r,1138.*s,.00416,.179),-14.12)
        play(x,.00678,setlevel(roll(r,.09,.0093,213.),-21.36))
    # A short, irregular return over hard ground.
    ground=color(fade(x[:count(.047)],.00007,.019),175.,4040.)
    play(x,r.uniform(.0042,.0074),ground,-12.63 if big else -15.21)
    # Separate weight, hollow upper mids and the initial tick.
    x=eq(x,(c.bottom,2.22,.911),(c.note,1.46,1.137),(c.note*2.43,-1.71,.812),
         (c.high*.872,-2.131,.846),(10630.,-1.687,.78))
    return setlevel(x,-10.03)

def around(r,x,c,i,far=False):
    """Fine exterior energy away from the contact mic. Only the reflections
    of the report reach this bus, preserving a closer sense of the action.
    """
    secs=duration(x)
    w=1./c.speed
    level=c.field if not far else -21.76
    y=resound(x,r,secs,level,.747 if not far else .966,w,far=far)
    a=take('range',RANGE[(i+1)%5]+.062,min(secs,.63),r.uniform(.76,1.06),233.,4610.,.023,.102)
    a*=np.exp(-np.arange(len(a))/(RATE*(.187*w)))
    play(y,.046,setlevel(a,level-3.63,24.))
    if far or w>1.17:
        a=take('field',.943,min(secs,.727),r.uniform(.681,.811),126.,3740.,.031,.127)
        a*=np.exp(-np.arange(len(a))/(RATE*(.224*w)))
        play(y,.061,setlevel(a,level-3.1,33.))
    return fade(y,.001,.079)

CONTOUR={
    'Carbine':((437.,2.07,.931),(2210.,-.871,.991),(8810.,-1.81,.647)),
    'DMR':((182.,2.36,.951),(843.,-1.34,.961),(3180.,1.431,1.153)),
    'SMG':((678.,2.096,.884),(1420.,1.23,.897),(5370.,-1.232,.662)),
    'Pistol':((864.,2.141,.879),(2980.,-1.318,.724),(9310.,-3.247,.604)),
    'LMG':((131.,1.44,.967),(732.,1.74,.886),(10100.,-1.94,.711)),
    'Shotgun':((236.,1.54,.772),(637.,-1.62,.889),(4270.,1.231,.893)),
    'Bolt':((223.,.911,.814),(1650.,1.41,.892),(4930.,1.16,.911))
}

def report(name,i,empty=False):
    key='GQuiet'+name+('Last' if empty else '')+str(i)
    c=STYLE[name]
    r=random(key)
    x=front(r,name,i,c)
    x+=around(r,x,c,i+3*KEYS.index(name))
    local=foley.mechanism(r,name,empty)
    # Hardware remains local and brighter than the direct report.
    local=eq(local,(328.,1.31,.949),(1330.,.786,.76),(5020.,-1.76,.78))
    play(x,.0001,setlevel(local,c.seat,7.))
    # Short palm movement between the main report and closure.
    play(x,.0163,foley.sleeve(r,.107/c.speed,c.speed,.343),-21.04)
    x=eq(x,*CONTOUR[name])
    return bounce(key,x,target=c.peak,rms10=c.loud,highpass=43.,drive=.75,end=.073)

def distant(i):
    key='GQFar'+str(i)
    # The third take uses a broader reflection field to keep a low ring out of its late decay.
    r=random(key+('/d6' if i==2 else ''))
    c=STYLE[('Carbine','LMG','DMR')[i]]
    src=front(r,('Carbine','LMG','DMR')[i],i,c)
    x=blank(.756+.042*i)
    d=color(src,157.,3890.,3)
    d=eq(d,(1176.,2.34,.97),(311.,-2.147,.838))
    play(x,.00131,setlevel(d,-12.64))
    distant_edge=part('muted',FIRST[(i+1)%2],.067,.911,720.,3540.,.00024,.028)
    play(x,.00291,setlevel(distant_edge,-18.54,8.))
    play(x,.0027,around(r,x,c,i,True))
    # The field microphone buries the nearby moving parts under a faint return.
    ridge=take('range',RANGE[4-i]+.118,.526,r.uniform(.873,1.092),193.,4310.,.036,.143)
    ridge*=np.exp(-np.arange(len(ridge))/(RATE*.212))
    play(x,.038,setlevel(ridge,-21.6,31.))
    play(x,.0068,setlevel(roll(r,.291,.051,117.),-21.12,26.))
    x=eq(x,(2780.,-2.37,1.3),(439.,1.617,.899),(6400.,-5.73,.748))
    return bounce(key,x,target=-6.44,rms10=-16.14,highpass=116.,drive=.6,end=.137)
