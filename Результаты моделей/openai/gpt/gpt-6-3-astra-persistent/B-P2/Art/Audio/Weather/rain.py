"""Rain curtains, discrete close splashes, roof and window resonances."""
from atmosphere import *
from scipy.ndimage import uniform_filter1d

RAIN=9.581
POUR=8.791
ROOF=9.227

def droplets(r,s,surface,density,shower):
    """Populate an inhomogeneous rain field around the listener. Thin sheets
    bend drops in clusters. Surface scale couples transient pitch, decay and
    the size of the short reflected splash. All contacts wrap into the bed.
    """
    y=blank(s)
    n=r.poisson(s*density)
    t=clock(.073)
    candidates=r.uniform(0.,s,n)
    for at in candidates:
        drift_amt=shower[count(at)%len(shower)]
        if r.random()>min(1.,.817*drift_amt):continue
        size=np.clip(np.exp(r.normal(0.,.327)),.593,1.938)
        d=np.sqrt(r.uniform(.27,4.27))
        # One packet for the impact, one for the splash crown, a few
        # small tapping contacts as the drop breaks apart on the surface.
        sparkle=r.normal(size=len(t))
        q0=r.uniform(.00022,.00074)*size
        ripple=np.exp(-t/q0)
        air=sparkle*ripple
        q1=r.uniform(.0021,.0087)*size
        wet=sparkle*(1.-ripple)*np.exp(-t/q1)
        if surface=='puddle':
            frequency=r.uniform(840.,2440.)/size
            wave=np.sin(tau*frequency*t*(1.+4.33*t)+.18)
            contact=np.sin(tau*frequency*t*2.319-.63)
            tone=(wave*.491+contact*.314)*np.exp(-t/(.00317*size))
            hit=air+.761*wet+tone
        if surface=='leaf':
            frequency=r.uniform(510.,1690.)/size
            wave=np.sin(tau*frequency*t-.097)
            tone=wave*np.exp(-t/(.00417*size))
            hit=air+.487*wet+.534*tone
            hit+=.233*np.sin(tau*frequency*t*2.67+.817)*np.exp(-t/(.0027*size))
        if surface=='glass':
            # Small changes in strike point excite different modes of the same pane.
            hit=air+.377*wet
            for hz,level,life in ((374.,.69,.019),(597.,.51,.017),(884.,.33,.012),
                                  (1581.,.216,.009),(2760.,.193,.007)):
                phase=tau*hz*t*r.uniform(.992,1.009)
                hit+=np.sin(phase+.117)*np.exp(-t/life)*level*r.uniform(.31,1.24)
        if surface=='roof':
            tone=np.sin(tau*181.*t*r.uniform(.94,1.07))*np.exp(-t/.0156)
            tone+=.41*np.sin(tau*386.*t*r.uniform(.93,1.11))*np.exp(-t/.0083)
            hit=air+.611*wet+tone
            hit+=.316*np.sin(tau*807.*t*r.uniform(.89,1.13))*np.exp(-t/.0069)
        hit*=ease(t,.0,.000117)*ease(t,.073,.047)
        effect=hit/(np.sqrt(np.mean(hit*hit))+.00001)
        gain=-1.24+db(size**.82/d)+r.uniform(-3.,2.)
        periodic_play(y,at,effect,gain)
        if surface in ('leaf','puddle'):
            # Split the splash between the audible water body and bright edge.
            for j in range(r.integers(1,4)):
                off=.0017+r.exponential(.0042)*size
                periodic_play(y,at+off,wet,gain+5.33-j*.81)
    if surface in ('leaf','puddle'):
        return unit(cycle_color(y,263.,12300.,3))
    return unit(cycle_color(y,126.,5890.,3))

def protect(x,ratio,rise=.0031,decay=.017):
    """Gentle control of isolated, otherwise highly recognizable loop accents."""
    q=maximum_filter1d(np.abs(x),count(decay),mode='wrap')
    over=np.maximum(0.,db(q/(ratio*rms(x))))
    return x*amp(-.886*uniform_filter1d(over,count(rise),mode='wrap'))

def drops(r,s,where,n,motion):
    """Scatter selected, recorded drips and taps around a continuous loop."""
    sources={
        'drip':(2.654,19.378,7.328,13.416,6.865,14.304,12.991,1.991,24.796,3.391,11.488,14.57,22.848,24.473,5.526,2.412,16.313,7.747,1.488),
        'glass':(16.542,8.027,4.326,26.882,13.823,11.662,12.477,16.769,6.625,11.244,18.327,16.009,7.371,10.683,12.024,21.55,13.377,19.187),
        'paving':(.52,17.449,30.512,29.392,30.012,3.431,26.827,20.255,6.465,21.29,15.844,12.282,21.062,18.954,4.139,13.462,8.459,13.912,25.181)}
    bank=[]
    for stamp in sources[where]:
        p=r.uniform(.714,1.223)
        if where=='drip':
            y=fragment(where,stamp-.006,.072,p,370.,11700.,.002,.044)
        elif where=='glass':
            y=fragment(where,stamp-.009,.107,p,230.,7960.,.003,.061)
        else:
            y=fragment(where,stamp-.005,.043,p,371.,13700.,.001,.031)
        bank.append(setlevel(y,-5.4,6.))
    x=blank(s)
    indexes=np.resize(np.arange(len(bank)),n)
    r.shuffle(indexes)
    for i in indexes:
        at=r.uniform(0.,s)
        gain=r.uniform(-8.63,.67)+db(motion[count(at)%len(motion)])
        periodic_play(x,at,bank[i],gain)
    return protect(x,12.73)

def light():
    """The first thin front. Widely spaced large impacts are closer than
    the gentle continuous veil. Keep space around them for footsteps.
    """
    name='WRain'
    r=random(name)
    s=RAIN
    x=blank(s)
    sheet=flutter(r,s,1.47,.913)
    verge=flutter(r,s,.906,1.41)
    grass=cycle('drops',1.731,s,.917,530.,14200.,.719)
    water=cycle('paving',42.671,s,.927,163.,12300.,.561)
    mist=cycle('pour',11.24,s,.823,369.,11400.,.677)
    # Different transpositions preserve fine detail at the front and spread
    # the softer background across both the road and rain-darkened canopy.
    grass=protect(grass,18.3)
    water=protect(water,11.31)
    mist=protect(mist,5.81)
    mix(x,grass*verge,-.31)
    mix(x,water*sheet,-.77)
    mix(x,mist*sheet,-6.74)
    mix(x,cycle('woods',71.341,s,.823,172.,2810.,.743)*verge,-8.71)
    mix(x,wind(r,s,87.,317.,1.72,.91),-7.33)
    mix(x,wind(r,s,369.,1333.,3.18,1.14)*sheet,-8.33)
    mix(x,wind(r,s,2410.,8270.,5.73,1.17)*sheet,-9.41)
    mix(x,protect(droplets(r,s,'leaf',19.,verge),17.184),-5.181)
    mix(x,protect(droplets(r,s,'puddle',29.,sheet),16.741),-7.37)
    mix(x,drops(r,s,'drip',29,verge),-6.161)
    mix(x,drops(r,s,'paving',37,sheet),-8.661)
    x=cycle_eq(x,(301.,.96,.79),(1170.,-.93,.68),(3320.,-1.11,.79),(9610.,-.84,.66))
    x=protect(x,8.317,.0011,.0036)
    return bed(name,x,-20.71,61.,13600.,.696,3.417)

def downpour():
    """Sheets of dense rain, broad wet ground and flowing surface water."""
    name='WDownpour'
    r=random(name)
    s=POUR
    x=blank(s)
    motion=flutter(r,s,1.319,1.51)
    close=flutter(r,s,3.183,.937)
    strong=cycle('paving',25.523,s,1.029,91.,14800.,.73)
    side=cycle('paving',73.101,s,.751,126.,8370.,.613)
    wash=cycle('pour',2.176,s,1.037,159.,15230.,.917)
    closeup=cycle('ledge',11.042,s,.913,1140.,13700.,.961)
    mix(x,protect(strong,7.713)*motion,2.117)
    mix(x,protect(side,6.71)*close,-1.47)
    mix(x,wash*motion,-2.81)
    mix(x,closeup*close,-6.53)
    # The moving skirt of the squall drives lower frequencies than the
    # curtain itself. A few wet crowns still read over the dense wash.
    mix(x,wind(r,s,51.,176.,3.47,1.217)*motion,-4.333)
    mix(x,wind(r,s,148.,439.,5.73,1.07),-6.731)
    mix(x,wind(r,s,616.,2010.,3.67,1.171),-6.63)
    mix(x,wind(r,s,2810.,7820.,4.981,.83),-7.97)
    mix(x,wind(r,s,7170.,13700.,4.227,.73),-11.69)
    mix(x,protect(droplets(r,s,'puddle',153.,close),11.23),-5.01)
    mix(x,drops(r,s,'paving',79,motion),-5.17)
    x=cycle_eq(x,(186.,.69,.977),(820.,-.77,.839),(3170.,-1.671,.763),(10190.,-.536,.773))
    x=protect(x,6.373,.0021,.007)
    return bed(name,x,-18.36,42.,16300.,.539,3.337)

def interior():
    """Filtered weather pressure from behind glass, under a low tile roof."""
    name='WRoof'
    r=random(name)
    s=ROOF
    x=blank(s)
    roof=flutter(r,s,1.167,1.41)
    pane=flutter(r,s,2.377,1.073)
    knock=cycle('glass',6.841,s,.911,173.,6540.,.716,3)
    ledge=cycle('ledge',34.331,s,.793,129.,6710.,.738)
    ledge=cycle_eq(ledge,(369.,-2.67,3.8),(691.,-1.26,3.1))
    bura=cycle('bura',45.74,s,.896,47.,393.,.79,4)
    street=cycle('paving',57.941,s,.814,213.,5840.,.673,3)
    wash=cycle('pour',9.311,s,1.036,147.,2730.,.731,3)
    mix(x,protect(knock,11.79)*pane,-1.583)
    mix(x,protect(ledge,7.31)*roof,-1.843)
    mix(x,bura,-5.11)
    mix(x,wash*roof,-4.33)
    mix(x,protect(street,9.81)*pane,.27)
    mix(x,drops(r,s,'glass',58,pane),-5.47)
    mix(x,drops(r,s,'drip',39,roof),-8.67)
    mix(x,drops(r,s,'paving',43,pane),-6.913)
    mix(x,protect(cycle('drops',4.131,s,.823,940.,6760.,.61),13.3)*roof,-7.96)
    mix(x,protect(droplets(r,s,'roof',38.,roof),10.361),-6.37)
    mix(x,protect(droplets(r,s,'glass',39.,pane),9.636),-9.16)
    mix(x,wind(r,s,113.,397.,3.614,1.44),-9.31)
    # Subtle diffuse reflections from the hard floor and nearby walls.
    h=clock(.147)
    ir=grain(r,.147,183.,4460.)*ease(h,.004,.014)*np.exp(-h/.027)
    ir/=np.sqrt(np.sum(ir*ir))
    echo=signal.fftconvolve(np.r_[x[-len(ir):],x],ir)[len(ir):len(ir)+len(x)]
    x+=echo*amp(-15.084)
    x=cycle_eq(x,(191.,.81,.936),(334.,-1.163,1.83),(913.,-.683,.713),
               (2590.,-1.13,.91),(6350.,-2.61,.836))
    x=protect(x,6.713,.0021,.006)
    return bed(name,x,-19.237,46.,7960.,.561,3.47)

def build():
    for method in (light,downpour,interior):
        x=method()
        print(f'{method.__name__:12s} {duration(x):.3f}s {db(rms(x)):.2f} dBFS',flush=True)

if __name__=='__main__':build()
