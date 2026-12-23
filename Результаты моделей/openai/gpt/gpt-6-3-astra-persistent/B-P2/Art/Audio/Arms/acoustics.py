"""Offline exterior scattering, transient synthesis and microphone coloration."""
from studio import *

def resound(x,r,length,direct_db=-18.,scale=1.,size=1.,far=False):
    """Build an isolated wet signal from a short source event.
    Each delayed path models the nearest visible face and a cloud of returns
    from its neighbors. Scattered high frequencies die earlier than rumble.
    """
    s=max(.04,length)
    ir=blank(s)
    src=fade(x[:count(.091*size)],end=.017*size)
    src=color(src,55/size,13600)
    src=setlevel(src,-6.)
    # Time in seconds, packet width, relative pressure, lowpass, scatter.
    glints=[
        (.0143,.0013,-1.7,10600,.38),
        (.0248,.0019,-3.3,8960,.48),
        (.0395,.0041,-5.7,8650,.56),
        (.0572,.0054,-5.4,7530,.61),
        (.0797,.0079,-7.3,7230,.65),
        (.1061,.0103,-9.6,5940,.74),
        (.1445,.0147,-7.2,5320,.71),
        (.1831,.0152,-10.,4730,.72),
        (.2316,.0195,-13.,4530,.76),
        (.3097,.0247,-11.,4110,.81),
        (.4081,.0375,-14.,3730,.82),
        (.5477,.0473,-18.,3100,.83),
        (.6631,.0419,-19.,2860,.87),
        (.8107,.0572,-22.,2230,.91),
        (1.004,.0952,-29.,1850,.95),
        (1.271,.1277,-36.,1460,.98),
        (1.589,.1841,-41.,1320,.99),
    ]
    apparent=scale*r.uniform(.957,1.043)
    for k,(at,width,level,cut,spread) in enumerate(glints):
        at*=apparent
        at+=r.uniform(-.041,.041)*at
        level+=r.uniform(-2.2,2.2)
        if far:
            level+=min(7.,k*1.16)
            cut*=.73
            width*=1.32
        if at>s:break
        width*=apparent*r.uniform(.78,1.24)
        t=clock(.014+4.41*width)
        e=np.zeros_like(t)
        count_paths=int(12.+width*17800.)
        offsets=r.exponential(width,count_paths)
        ticks=np.rint(offsets*RATE).astype(int)
        ticks=ticks[ticks<len(e)]
        w=r.standard_normal(len(ticks))*np.exp(-.59*ticks/(RATE*width))
        np.add.at(e,ticks,w)
        e*=spread/np.sqrt(1.e-9+np.sum(e**2))
        e[0]+=np.sqrt(1.-spread*spread)*r.choice([-1.,1.])
        e=color(e,45.,cut*r.uniform(.88,1.12),2)
        play(ir,at,e,level)
    # Distant cliff faces and rolling ground arrive as a continuous diffuse bed.
    t=clock(s)
    distance=ease(t,.039*apparent,.12*apparent)
    bed=(.31+.69*distance)*ease(t,.029*apparent,.073*apparent)*np.exp(-t/(.239*apparent*size))
    bed*=drift(r,s,8./apparent,1.9)
    air=grain(r,s,96.,1160.,2)+.184*grain(r,s,1120.,4680.,2)*np.exp(-t/.38)
    ir+=air*bed*(.0034 if far else .0044)
    wet=signal.fftconvolve(src,ir)[:len(ir)]
    wet=eq(wet,(267.,-1.6,.7),(1940.,1.1,.88))
    return setlevel(fade(wet,.0004,min(.104,s*.22)),direct_db,14.)

def microspace(x,r,amount=-21.,size=1.):
    """Very short exterior returns on Foley. No long interior wash."""
    early=blank(.084*size+.008)
    for delay,level,hz in ((.00268,0,12500),(.00579,-2,8730),(.01271,-5,7740),(.02417,-8,5310),(.0378,-14,4600),(.057,-22,3140)):
        impulse=blank(.009)
        impulse[0]=1.
        for j in range(14):
            impulse[r.integers(1,count(.0028))]+=r.uniform(-.17,.17)
        impulse=color(impulse,90,hz)
        play(early,delay*size*r.uniform(.91,1.07),impulse,level)
    return x+signal.fftconvolve(x,early)[:len(x)]*amp(amount)

def shock(r,width=.00062,breach=.000055,lip=.18):
    """An asymmetric compression pulse with rarefaction and a small secondary edge."""
    s=max(.012,width*14.)
    t=clock(s)
    w=t/width
    x=(1.-w)*np.exp(-1.07*w)
    x*=ease(t,0.,breach)
    # Turbulence rides on the impulse front.
    x*=1.+grain(r,s,410.,12600.)*lip
    edge=r.uniform(.31,.53)
    v=np.maximum(0,(w-edge)*1.51)
    x+=.34*(1.-v)*np.exp(-v)*ease(t,width*edge,width*edge+breach*.7)
    return fade(x,.00004,.0012)

def gas(r,seconds,frequency,life,grain_db=0.,power=.69):
    """Noisy expansion with a sharp front and a coupled lower body."""
    t=clock(seconds)
    body=grain(r,seconds,.54*frequency,1.73*frequency,2)
    upper=grain(r,seconds,1.64*frequency,4.4*frequency,2)
    low=grain(r,seconds,.33*frequency,.86*frequency,3)
    x=body+amp(grain_db-.5)*upper*np.exp(-t/(life*1.32))+.43*low
    x*=np.exp(-np.power(t/life,power))
    x*=ease(t,0.,min(life*.081,.00125))
    return fade(x,.00008,.012)

def mass(r,center=104.,length=.18,weight=1.):
    """Pulse-driven pressure energy below small-speaker rolloff plus a short warm shoulder."""
    t=clock(length)
    event=shock(r,.00334*weight,.00021,.037)
    source=blank(length)
    play(source,.0,event)
    play(source,.0034*weight,r.uniform(-.54,-.22)*event)
    play(source,.0087*weight,r.uniform(.22,.37)*event)
    play(source,.0159*weight,r.uniform(-.33,.17)*event)
    source+=grain(r,length,62.,360.)*.206*np.exp(-t/(weight*.013))
    x=blank(length)
    for ratio,q,scale in ((.68,2.7,.61),(1.,2.8,1.),(1.59,2.41,.84),(2.24,2.63,.43),(3.31,1.64,.26)):
        f=center*ratio*r.uniform(.959,1.041)
        b,a=signal.iirpeak(f,q,fs=RATE)
        x+=signal.lfilter(b,a,source)*scale
    x=norm(x)
    x+=.29*norm(gas(r,length,center*.88,.0135*weight,-9.8,.85))
    return dirt(fade(x,.00019,.022),1.27)

def roll(r,seconds,life=.075,base=112.):
    """Exterior low-end turbulence. Keeps a heavy shot from behaving like a pitched drum."""
    t=clock(seconds)
    foundation=grain(r,seconds,.48*base,1.8*base,2)
    debris=grain(r,seconds,1.62*base,3.8*base,2)
    air=grain(r,seconds,3.9*base,8.2*base,1)
    flow=drift(r,seconds,14.,2.)
    x=foundation+.77*debris*np.exp(-t/(1.31*life))+.52*air*np.exp(-t/(.97*life))
    x*=ease(t,0.,min(.007,life*.07))*np.exp(-t/life)*flow
    return fade(x,.0002,min(.12,.2*seconds))

def stipple(r,secs,amount=22,hz=(450,10200),ring=.0021):
    """Small impacts against a surface, with decaying density and clustered tails."""
    x=blank(secs)
    for j in range(amount):
        at=r.uniform(0.,max(.004,secs-.015))**1.6*secs**(-.6)
        level=r.uniform(-9.,0.)-19.*at/secs
        dur=r.uniform(2.7,6.1)*ring
        noise=grain(r,dur,hz[0]*r.uniform(.74,1.26),hz[1]*r.uniform(.71,1.07),1)
        t=clock(dur)
        e=np.exp(-t/(ring*r.uniform(.51,1.23)))
        play(x,at,fade(noise*e,.00008,min(.002,dur*.1)),level)
    return fade(x,.0001,.008)
