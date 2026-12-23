"""Outdoor acoustic field and approaching shell cues."""
from stage import *
from dataclasses import dataclass

def envelope(y,attack=.0,hold=.0,life=.2,shape=1.):
    t=np.arange(len(y))/RATE
    g=np.exp(-(np.maximum(t-hold,0.)/life)**shape)
    if attack:g*=ease(t,.0,attack)
    return y*g

def mist(r,seconds,lo,hi,rise,hold,life,grain_db=2.,noise_hz=47.):
    x=grain(r,seconds,lo,hi,2)
    x*=drift(r,seconds,noise_hz,grain_db)*drift(r,seconds,12.,grain_db*.56)
    return fade(envelope(x,rise,hold,life,.94),.00007,min(.121,seconds*.14))

def throws(r,seconds,width,frequency,bounce):
    """Time-varying scattering from one cluster of walls or foliage.
    Later arrivals are more numerous. Shorter paths retain brighter edges.
    """
    x=blank(seconds)
    n=max(24,int(width*6200.))
    t=r.gamma(1.43,width,n)
    i=np.rint(t*RATE).astype(int)
    ok=i<len(x)
    w=r.standard_normal(n)*np.exp(-.42*t/width)
    np.add.at(x,i[ok],w[ok])
    x*=bounce/max(np.sqrt(np.sum(x*x)),1.e-12)
    x[0]+=r.choice([-1.,1.])*np.sqrt(1.-bounce*bounce)
    return color(x,41.,frequency,2)

def distance_ir(r,seconds,scale=1.,far=False):
    """Impulse of an open area with near structures, middle ground and distant slopes.
    All times include only the excess path over the direct arrival.
    """
    ir=blank(seconds)
    t=clock(seconds)
    size=scale*r.uniform(.889,1.139)
    # delay, time spread, gain, upper cutoff in Hz, diffuse energy fraction
    faces=(
        (.0091,.0013,-.6,12300.,.39),(.0188,.0018,-2.5,11810.,.57),
        (.0324,.0026,-3.1,10100.,.59),(.0521,.0039,-4.8,9340.,.61),
        (.0773,.0061,-5.7,7710.,.683),(.1017,.0086,-6.8,7410.,.718),
        (.1372,.0113,-6.7,6640.,.752),(.1681,.0169,-9.6,6090.,.781),
        (.2216,.0195,-9.8,5530.,.813),(.2831,.0277,-9.5,4780.,.827),
        (.3927,.0397,-11.2,4260.,.858),(.5231,.0449,-13.1,3810.,.886),
        (.6459,.0584,-14.5,3700.,.904),(.7487,.0692,-16.3,2730.,.938),
        (.9038,.0781,-18.7,1980.,.974),(1.064,.0831,-21.2,1690.,.991),
        (1.292,.0933,-23.9,1380.,.997),(1.491,.0934,-27.5,1270.,.999),
        (1.837,.1378,-32.1,992.,.999),(2.173,.1791,-36.,835.,.999))
    for j,(at,width,dbv,hz,diffuse) in enumerate(faces):
        if far:
            dbv+=min(7.,j*1.13)
            width*=1.33
            hz*=.678
        at*=size*r.uniform(.883,1.115)
        if at>=seconds:continue
        width*=size*r.uniform(.811,1.312)
        signal_length=min(seconds-at,.018+width*6.)
        if signal_length<.004:continue
        src=throws(r,signal_length,width,hz*r.uniform(.841,1.069),diffuse)
        play(ir,at,src,dbv+r.uniform(-2.6,2.1))
    # A distant wash comes from elevated terrain and the waterline. The lower
    # bands remain coherent longer than the fine upper band fluctuations.
    span=seconds
    for lo,hi,hold,rise,life,gain in (
        (47.,281.,.171,.156,.514,-54.4),
        (249.,1050.,.128,.104,.356,-53.6),
        (970.,3190.,.076,.071,.241,-58.1),
        (2630.,8800.,.045,.036,.154,-63.7)):
        wash=mist(r,span,lo,hi,rise*size,hold*size,life*size,1.3,26.)
        wash*=ease(t,.011*size,.036*size)
        play(ir,0.,wash,gain+(3.8 if far else 0.))
    return fade(ir,.001,min(.316,seconds*.24))

def terrain(r,y,seconds,scale=1.,far=False,full=False):
    src=fade(y[:count(seconds if full else min(seconds,.223*scale))],end=.061)
    src=color(src,39.,10100. if not far else 5420.)
    field=distance_ir(r,seconds,scale,far)
    x=signal.fftconvolve(src,field)[:count(seconds)]
    x=eq(x,(96.,1.1,.74),(353.,-2.1,.78),(1480.,1.2,.73))
    return fade(x,.001,min(.234,seconds*.19))

def vista(r,seconds,weight=1.,far=False):
    """Long exterior decay with two separate channels of return from the field."""
    x=blank(seconds)
    speed=r.uniform(.725,.966)*weight
    a=track('cannon',.237,min(4.65/speed,seconds),speed,54.,4870.,.054,.211)
    a=envelope(a,.028,.019,.517/speed,.93)
    layer(x,.021,a,-7.,51.)
    b=track('distant',.361,min(seconds,3.8/speed),speed*.912,51.,3710.,.031,.207)
    b=envelope(b,.021,.113,.693/speed,.89)
    layer(x,.033,b,-8.7,49.)
    c=track('factory',1.597,min(seconds,2.231/speed),speed*.881,73.,1740.,.133,.263)
    c=envelope(c,.116,.172,.434/speed,.92)
    layer(x,.107,c,-13.2,74.)
    if far:
        y=track('blast',.142,min(seconds,1.66/speed),speed*.76,45.,2670.,.056,.297)
        layer(x,.103,y,-9.1,51.)
    return fade(x,.005,min(.281,seconds*.19))

@dataclass(frozen=True)
class Path:
    center:float
    spread:float
    arrival:float
    bend:float
    strength:float
    air:float

PATHS=(
    Path(1017.,.108,.681,.466,-8.6,1.11),
    Path( 843.,.142,.629,.428,-9.4, .94),
    Path(1304.,.093,.611,.509,-10.,1.23),
    Path( 943.,.151,.714,.353,-8.,1.04))

def shear(r,seconds,path):
    """Listener-relative pressure history. Smooth distance and radial speed
    produce a curved pitch change with noisy wind concentrated at closest pass.
    """
    t=clock(seconds)
    p=path
    u=(t-p.arrival)/p.spread
    dist=np.sqrt(1.+u*u)
    doppler=1./(1.+p.bend*u/dist)
    motion=1./dist**.924
    mist_gain=motion*drift(r,seconds,24.,.56)
    lead=ease(t,.0,.214)
    x=blank(seconds)
    # Inharmonic wake modes are noisy and unstable, never a pure descending tone.
    n=blank(seconds)
    for scale,gain,depth in ((1.,-.7,.056),(.697,-9.8,.079),(1.492,-8.7,.061),(2.123,-14.,.053)):
        f=p.center*scale*r.uniform(.969,1.032)*doppler*(1.026-.163*t/seconds)
        f*=1.+grain(r,seconds,6.,28.,2)*depth*.173+grain(r,seconds,17.,124.,2)*depth*.114
        ph=np.cumsum(f)*(tau/RATE)
        # Quadrature noise broadens each mode without a fixed vibrato period.
        band=p.center*scale*depth*.449
        a=grain(r,seconds,2.,band,3)
        b=grain(r,seconds,2.,band,3)
        carrier=a*np.cos(ph)+b*np.sin(ph)
        carrier+=1.238*np.sin(ph+r.uniform(.0,tau))
        carrier*=drift(r,seconds,19.,1.42)
        play(n,.0,carrier,gain)
    n*=motion**.494*lead
    layer(x,.0,n,p.strength+4.3,67.)
    # Time-warp prefiltered wake noise through the same path.
    offset=np.cumsum(doppler)*.914
    for lo,hi,level,power in (
        (76.,317.,-8.2,1.091),(288.,963.,-8.1,.923),
        (913.,2740.,-12.8,.794),(2160.,5390.,-14.5,.963),(4890.,7890.,-18.7,1.51)):
        q=grain(r,(offset[-1]+8.)/RATE,lo*p.air,hi*p.air,3)
        wake=np.interp(offset,np.arange(len(q)),q)
        wake*=mist_gain**power*lead*drift(r,seconds,39.,.731)
        layer(x,.0,wake,level,41.)
    low=roll(r,.352,.133,123.)
    layer(x,p.arrival-.049,fade(low,.063,.078),-9.1,43.)
    v=track('cannon',.722,.534,.946,112.,2180.,.163,.086)
    layer(x,p.arrival-.282,v,-12.1,47.)
    return fade(x,.069,.059)

def passing(k):
    key='DPass'+str(k)
    r=random(key)
    seconds=.86
    x=shear(r,seconds,PATHS[k])
    # The ground scatters the high side of the wake just behind its front.
    x=microspace(x,r,-16.8,1.794)
    return master(key,x,-16.6,-3.4,99.,12100.,.086,.034,.36)

if __name__=='__main__':
    for i in range(4):passing(i)
