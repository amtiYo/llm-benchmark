"""Two short pilot-only warning cycles for the Skua T.9."""
from controls import *

PULL=.5
STALL=.55
PULSES=(.015,.143,.272)
HORN=(.018,.454)

def transducer(r,x):
    """Slightly compressed, band-limited cockpit transducer and short reflections."""
    y=color(x,247.,6710.,2)
    y=eq(y,(440.,-1.18,.719),(1281.,1.61,.74),(2630.,2.23,.628),(3630.,-3.63,.93))
    y=np.tanh(.94*unit(y))
    y=color(y,219.,6080.,3)
    y=eq(y,(1420.,-1.78,1.176),(2890.,-3.96,1.773))
    room=wet(r,y,.49)
    for lag,gain in ((.00183,-18.04),(.00537,-13.21),(.00713,-15.71),(.01476,-22.11)):
        play(room,lag,y,gain)
    return room

def chirp(r,seconds,frequency,boost=.98):
    """Fast attack from the driver, a short hold and a decaying cone."""
    s=seconds+.042
    t=clock(s)
    f=frequency*(1.+.017*np.exp(-t/.0031)+.00031*grain(r,s,24.,57.,2))
    p=tau*np.cumsum(f)/RATE
    phase=np.sin(p-.041)+.0168*np.sin(2.*p+.223)
    y=np.tanh(phase*2.15)+.097*np.sin(p*2.-.587)+.061*np.sin(p*3.+.24)
    y*=ease(t,.0,.0036)*(1.-.137*ease(t,.006,.031))*ease(t,seconds+.002,seconds-.0016)
    y+=.168*np.sin(p+.08)*ease(t,seconds-.004,seconds)*np.exp(-np.maximum(t-seconds,0.)/.0067)
    tick=grain(r,s,791.,5730.,2)
    tick*=.084*np.exp(-t/.0117)+.096*np.exp(-np.abs(t-seconds)/.009)
    return (y+.49*tick)*boost

def altitude():
    key='VAltitude'
    r=random(key)
    x=blank(PULL)
    t=clock(PULL)
    # Three pulses. The longer last pulse has a faster second oscillator
    # sharing the same small loudspeaker. Keep space between repeat cycles.
    for j,(at,length,freq) in enumerate(zip(PULSES,(.078,.078,.147),(934.,934.,1222.))):
        play(x,at,chirp(r,length,freq),3.7 if j==2 else -.37*j)
        if j==2:play(x,at+.002,chirp(r,length-.002,934.),-9.074)
    x+=.018*grain(r,PULL,471.,4850.,2)*ease(t,.003,.008)*ease(t,.428,.421)
    play(x,.003,spring(r,807.,.0049,.273),-11.21)
    play(x,.424,click(r,26,1.38,4650.,.043),-17.11)
    return one(key,transducer(r,x),level=-12.81,max_db=-5.4,hpf=192.,high=6710.,head=.0005,end=.046,drive=.39)

def stall():
    key='VStall'
    r=random(key)
    x=blank(STALL)
    t=clock(STALL)
    a,b=HORN
    # A physical buzzer has two similar but unequal reeds. The second
    # starts later and bleeds away a little earlier when power falls off.
    phase=2.*pi*np.cumsum(28.7+.591*grain(r,STALL,5.,12.))/RATE
    for j,hz in enumerate((428.,639.)):
        gate=ease(t,a+.011*j,a+.021+.017*j)*ease(t,b+.014-.01*j,b-.009-.013*j)
        f=hz*(.941+.062*gate+.0041*grain(r,STALL,13.,26.))
        p=tau*np.cumsum(f)/RATE+.243*np.sin(phase+.471*j)
        reed=np.sin(p+.306*np.sin(2.*p-.746))+.134*np.sin(p*2.-.133)+.221*np.sin(p*3.+.447)
        reed+=.059*grain(r,STALL,410.,3410.,3)
        x+=np.tanh(1.471*reed)*gate*(1.-.22*j)*(.789+.137*np.cos(phase-.47*j))
    x+=.072*grain(r,STALL,687.,4710.,3)*ease(t,.011,.028)*ease(t,.485,.44)
    play(x,.002,click(r,26,.917,6740.,.046),-9.61)
    play(x,.012,dull(r,242.,.00813,.17),-11.041)
    play(x,.458,spring(r,811.,.00917,.23),-14.17)
    play(x,.467,click(r,35,.918,6120.,.061),-13.31)
    return one(key,transducer(r,x),level=-12.26,max_db=-5.67,hpf=183.,high=6730.,head=.00061,end=.043,drive=.477)

def build():
    altitude()
    stall()

if __name__=='__main__':build()
